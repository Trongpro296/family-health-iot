# DATA-03 — Điều phối yêu cầu, khóa thiết bị và outbox

Ngày thực hiện: **30/11/2026**. Đã triển khai backend và kiểm thử database; **chưa điều khiển ESP32 thật hoặc có nút đo mới trên app**. Cờ `MEASUREMENT_CONTROL_ENABLED` hiện false; chưa đổi `.env`, raw, thuật toán hoặc firmware.

## 1. Đầu ra và API

| File | Nội dung |
|---|---|
| [measurement_service.py](../../../../iot_lab/measurement_service.py) | Tạo request, idempotency, lease/fence, worker, query, cancel và đối soát |
| [collector.py](../../../../iot_lab/collector.py) | Hook worker nền và query snapshot, chỉ bật theo cấu hình |
| [config.py](../../../../iot_lab/config.py) / [.env.example](../../../../iot_lab/.env.example) | Cờ điều khiển mới mặc định tắt |
| [test_measurement_service.py](../../../../iot_lab/tests/test_measurement_service.py) | 23 test mới, không dùng thiết bị/broker thật |
| [run_data03_atlas.py](../../../../iot_lab/tests/run_data03_atlas.py) | Kiểm tra CAS/transaction trên Atlas test với publisher giả |

API dùng từ backend có phiên đăng nhập đã xác thực:

```python
from measurement_service import MeasurementService

service = MeasurementService(store.health_records())
# Provisioning riêng: service.setup(); admin đăng ký đúng thiết bị HOME.
service.register_device(admin_actor, device_id)
query = service.probe_device(operator_actor, device_id)
# Collector gửi query và lưu phản hồi đúng nonce trước khi thiết bị sẵn sàng.
request = service.create_request(
    operator_actor, assessment_id, device_id, operation_id)
service.get_request(operator_actor, request['_id'])
service.cancel_request(operator_actor, request['_id'])
```

`operation_id` dạng `op_<32 hex>` được tạo/giữ trong server UI state của một thao tác; rerun/double click dùng lại token, không sinh lại mỗi lần render. Unique index `(site_id, actor_id, operation_id)` và intent digest cố định assessment/device: cùng token cùng ý định trả request cũ, khác ý định báo conflict. ID không thay cho xác thực. Operator hủy request của mình; admin trong site hủy được request khác. Khách chưa đăng nhập không có API Actor tự phục vụ.

## 2. Điều kiện nhận yêu cầu

- Assessment cùng site, đã submitted hoặc needs_remeasure và chưa có active_request. Parent patient vẫn active, consent=true; site/user/membership được kiểm tra lại.
- Device cùng site, enabled, mode HOME_ASSESSMENT, protocol_version=1; query mới nhận trong 15 giây, clock_synced=true và boot ID hợp lệ. Đăng ký device không mặc nhiên làm nó sẵn sàng.
- Lease idle, owner=null. CAS kiểm version/state/owner, tăng fence và cấp lease token mới. Fence tối đa không quay vòng; counter cạn thì từ chối.
- Tạo request/claim lease/outbox/assessment waiting_measurement/audit trong cùng transaction DATA-02. Parent activity guard giữ nhất quán với archive/rút consent. Một request thắng; yêu cầu khác báo busy, không âm thầm xếp hàng người tiếp theo.

Request có snapshot digest thông tin đã khai, `patient_id/assessment_id/site_id/actor_id` chỉ ở backend. Payload gửi ESP32 chỉ có ID kỹ thuật, token/fence/boot và thời hạn theo [DATA-01](../DATA-01/HOP_DONG_V1.md). `request.input_digest` ở bước này đóng băng lời khai; `assessment_results.input_digest` ở DATA-05 còn phải kết hợp raw và assignment theo hợp đồng.

## 3. Outbox, retry và worker restart

Lease giữ `embedded_start` nguyên lệnh và request_snapshot. Bản projected trong measurement_outbox phục vụ dispatch. Mã hiện dùng transaction thật khi tạo các bản ghi; embedded copy vẫn cho phép sửa projection thiếu sau commit. Không fallback từ transaction lỗi sang ghi từng bước không kiểm soát.

Worker `tick(publisher)` chạy ngoài render Streamlit:

1. Repair từ lease authoritative, kiểm owner/site/device/token/fence, không đọc “phiên mới nhất”. Mất projection outbox thì phục hồi **đúng lệnh, ID, digest, expiry cũ**. Mất request thì phục hồi thận trọng ở reconciling, không tự start lại từ snapshot cũ.
2. Hết hạn start, lease, có ý định hủy hoặc request terminal thì tạo query để đối soát. Không TTL xóa lease và không tự unlock chỉ vì qua 600 giây.
3. Claim một outbox bằng claim_token, hạn claim 5 giây; worker chết thì lần sau có thể nhận lại sau hạn. Duplicate publish vẫn có thể xảy ra ở biên DB/MQTT; thiết bị phải chống lặp theo request/command/fence.
4. Kiểm schema/digest/topic identity, quyền/consent và quyền sở hữu hiện tại trước start. Lệnh bị sửa hoặc sai identity chuyển conflict, không publish. Start bị hủy/đã accepted/không còn quyền bị suppressed.
5. Lưu lần thử **trước** I/O để phản hồi rất nhanh có thể đối chiếu query. Publish QoS1, retain=false; `.rc=0` chỉ là transport nhận lệnh, chưa là ESP32 accepted. Retry nguyên payload với khoảng 2/4/8/10 giây tới expiry 30 giây.
6. Cập nhật sau publish chỉ khi claim còn thuộc worker và job vẫn inflight; phản hồi đến ngay trong publish không bị ghi lùi thành retry.

`tick(None)` vẫn đối soát deadline và chuẩn bị query khi MQTT offline, nhưng không claim, không ghi như đã gửi và không giả first_attempt_at. Database mất kết nối thì giữ bản ghi bền vững, lần sau retry. Hàng đợi không phụ thuộc việc browser còn mở.

Cancel lưu ý định/audit trước gửi; lệnh cancel được giữ và thử lại trong budget, hết hạn tạo command cancel mới cho cùng request. Không tự báo cancelled chỉ vì publish thành công, và không xóa raw/kết quả. Start có thể đã nằm trên đường mạng trước cancel; fence/request/expiry và phản hồi thiết bị phải giải quyết race, không giả định có transaction bao trùm MQTT.

## 4. Query và thả khóa

`record_device_observation(topic,payload,retained)` chỉ dành cho collector tin cậy sau MQTT ACL. Nó kiểm schema/topic/retained, query đã được worker thử gửi, thời gian phản hồi <15 s, query hiện tại đúng device, cùng owner/fence lúc query được tạo, last_fence không lùi. Duplicate cùng digest không cập nhật lại freshness; cùng query khác payload báo conflict. Không nhận snapshot unsolicited hoặc query đã bị thay thế.

- Snapshot busy đúng active_request/fence xác nhận thiết bị đã nhận request và dừng retry start; **chưa tạo session_assignment** hoặc suy session từ raw.
- Request đã accepted: chỉ release sau trạng thái backend terminal, finalized và metadata_finalized do DATA-04/05 xác minh, device_state terminal và snapshot idle mới với fence phù hợp, không raw/metadata backlog. Test nhánh này dùng dữ liệu DB giả định DATA-04 đã xử lý, không phải đã kiểm thử gán người đầu cuối.
- Request **chưa từng accepted**: có thể đóng not_started khi start hết hạn, query tạo sau hạn, snapshot mới idle/không backlog/clock đáng tin, last_fence nhỏ hơn fence chỉ mới backend cấp và không lùi so với lịch sử device; backend chưa có device_state/session/accepted. Đóng expired hoặc cancelled, ghi closure_query_id, audit hệ thống và release trong transaction. Chi tiết đã bổ sung vào DATA-01; không giả ACK metadata của một lượt không tồn tại trên thiết bị.
- Thiếu chứng cứ: giữ reconciling, không gán máy cho người khác. Request có raw/status gửi muộn vẫn phải vào DATA-04 để đối chiếu ID gốc; service này không đọc/sửa/gán raw.

Sau release, fence backend không giảm; request kế tiếp có token khác và fence tăng. Assessment bỏ active_request; lượt chưa chạy chuyển needs_remeasure, giữ request lỗi trong lịch sử. Audit worker dùng actor `service:measurement_worker`, không gán hành động khôi phục cho operator.

## 5. Tích hợp collector và giới hạn hiện tại

`MEASUREMENT_CONTROL_ENABLED=false` là mặc định và đã xác nhận trên máy. Khi được bật ở giai đoạn tích hợp sau, collector thêm subscription `iot/+/measurement_status`, worker chạy mỗi vòng nền. Các topic raw/ACK, SOS, nhắc đo giữ nguyên.

**Cập nhật sau DATA-04:** collector đã nhận `type=measurement_status` qua [inbox/assignment/metadata ACK](../DATA-04/STATUS_VA_GAN_PHIEN_V1.md); `type=device_status` vẫn đi query của DATA-03. MQTT transport ACK không thay metadata finalized. Complete chờ DATA-05 lưu kết quả; **chưa bật cờ chạy lượt thật** trước FW-01…05 và ACL. `setup()` không tự chạy trong collector; cần provisioning collection/index/tài khoản và device registry trước.

DATA-04 bổ sung trường hợp terminal rejected/failed/cancelled chưa có session/accepted, metadata đã final nhưng thiết bị chưa commit fence: vẫn cần start hết hạn và query sau hạn để release not_started, giữ nguyên state terminal. Transaction release chạm version request để không race với status conflict.

Chưa có UI nút bắt đầu/hủy, chưa có đăng nhập operator, chưa tách HOME khỏi MPU trong firmware. Đây là ranh giới nhiệm vụ, không phải xác nhận phần cứng đã hỗ trợ các lệnh mới. `.env`, PID tiến trình đang chạy và broker ACL không đổi trong lần triển khai này; không cần upload ESP32.

## 6. Kiểm thử và bằng chứng

Tại `iot_lab`:

```powershell
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p test_measurement_service.py -v
# Ghi dữ liệu giả vào DB test; publisher là đối tượng Python giả, không mở MQTT:
.\.venv-home\Scripts\python.exe -B tests/run_data03_atlas.py --run
```

Unit: 23 test DATA-03 PASS. Toàn suite: **124 test PASS**, pip check PASS. Bao gồm idempotency, tranh thiết bị, quyền/consent, retry, projection mất, worker chết sau claim, expiry không tự release, deadline lease với request accepted, hủy lặp, snapshot cũ/mâu thuẫn/fence lùi, phản hồi nhanh, lệnh bị sửa, bảo toàn raw và hook collector opt-in. Mongomock không chứng minh atomic transaction.

Atlas thật, DB **signal_lab_home_test**: 6 nhóm PASS — provision/query và lượt đánh giá độc lập; hai thread cạnh tranh chỉ một lease thắng; publish giả đúng QoS/retain/không PII; cancel/expiry/query mới đóng lượt chưa bắt đầu; lỗi audit rollback request+lease+assessment; fence tăng và đóng thiết bị thử. Dùng đồng hồ mô phỏng cho hạn lệnh, **không phải benchmark realtime**. Lần cuối 30/11/2026 06:10 UTC (13:10 UTC+7). Device test có tiền tố TEST-D03, hồ sơ giả và request được giữ làm bằng chứng; không điều khiển thiết bị thật.

Log local `iot_lab/data/data03-tests.log`, `data03-atlas-check.json` được Git bỏ qua. Chưa kiểm chứng MQTT thật/ACL, NVS reset/manifest thật, firmware chống lặp và raw/session assignment đầu cuối. DATA-03 ở REVIEW do phụ thuộc DATA-01/02 còn REVIEW; chưa DONE hoặc M1/M2. **Tiếp theo DATA-04: lưu status, ACK metadata và gắn phiên đúng request/người.**
