# DATA-04 — Nhận trạng thái và gắn phiên đúng người

Ngày triển khai: **30/11/2026**. Trạng thái **REVIEW**: backend đã kiểm thử; DATA-01…03 còn REVIEW, firmware HOME/manifest và MQTT ACL chưa tích hợp. Chưa đánh dấu DONE hoặc đạt mốc phần cứng.

## Đầu ra và cách tích hợp

- [measurement_status.py](../../../../iot_lab/measurement_status.py): `MeasurementStatus(service)` dùng transaction của `HealthRecords`; `setup()` provision collection/index rõ ràng, gọi lặp an toàn.
- [collector.py](../../../../iot_lab/collector.py): route `measurement_status` và `device_status` riêng, worker nền đối soát và gửi metadata ACK; chỉ hoạt động khi `MEASUREMENT_CONTROL_ENABLED=true`. Giá trị hiện tại vẫn **false**, chưa restart collector/app, chưa đổi `.env` hoặc upload ESP32.
- [measurement_service.py](../../../../iot_lab/measurement_service.py): release request terminal không có session theo chứng cứ âm mới; ghi request cùng transaction thả lease để tuần tự hóa với status conflict.
- [Unit test](../../../../iot_lab/tests/test_measurement_status.py), [Atlas integration](../../../../iot_lab/tests/run_data04_atlas.py).

Các API nhận status/raw chỉ dành cho collector/worker tin cậy sau MQTT ACL, không phải API public hoặc phân quyền UI. Assignment lấy site/patient/assessment từ request đã được DATA-03 kiểm quyền; payload thiết bị không được chọn hồ sơ.

## Luồng dữ liệu

1. `ingest_status(topic,payload,retained=False)` kiểm schema v1, topic/device, ID, size, enum, revision và digest bằng DATA-01. Retained bị từ chối.
2. Transaction lưu payload và digest vào `measurement_status_inbox` có unique device/request/revision; đối chiếu request/device/token/fence, lease hiện tại, site và liên kết assessment/patient.
3. Tạo `session_assignments` duy nhất theo device/session và theo request, kèm bằng chứng digest, assignment_version=1 và audit hệ thống. Không dùng người đang mở UI, phiên mới nhất hoặc thứ tự nhận.
4. Cập nhật request và tạo `measurement_metadata_acks` trong cùng transaction. Commit xong mới publish ACK. DB lỗi: không ACK ứng dụng, reconnect MQTT để chờ giao lại.
5. `flush_acks(publisher)` dùng claim 5 s và version, QoS1/retain=false, retry 2/4/8/10 s. Publish được xếp hàng không chứng minh firmware đã nhận; thiết bị gửi lại status sẽ được ACK lại. Worker chết sau claim được claim lại khi hết hạn.

ACK có hai ý nghĩa khác nhau:

| Trường | Điều kiện |
|---|---|
| `saved=true` | Payload status đã nằm bền vững trong inbox; có thể còn chờ request/reference/raw. |
| `finalized=false` | Chưa được phép xóa metadata manifest cuối phiên. |
| `finalized=true` | Đúng terminal revision/digest; backend đã đóng request, không conflict. Complete thành công còn phải qua DATA-05 lưu kết quả. |

Failed/cancelled/rejected không có raw dự kiến được đóng để đo lại. Nếu đã cam kết 1500 mẫu thì vẫn chờ xác minh đủ raw trước final ACK, kể cả hủy. Lỗi/hủy giữ lịch sử và raw; không coi là kết quả đo thành công.

ACK finalized không tự thả lease: DATA-03 vẫn cần query nonce mới, snapshot idle đúng fence và không backlog. Trường hợp rejected/failed/cancelled trước khi có session và chưa accepted, thiết bị chưa commit fence: phải chờ start hết hạn và query tạo sau hạn để xác minh not_started; giữ nguyên lý do terminal. Không thả khóa chỉ từ timeout hoặc MQTT publish thành công.

## Đảo thứ tự và khôi phục

- Raw đến trước status: `note_raw(device,session)` ghi `unassigned_sessions`; không sửa raw hoặc suy người. Khi status hợp lệ đến, assignment được tạo và marker chuyển bound.
- Status đến trước raw: giữ assignment với waiting_manifest/waiting_raw. `reconcile_pending()` chạy độc lập browser, thử lại inbox thiếu request/reference và assignment chưa đủ dữ liệu.
- Mất accepted: status complete có đầy đủ identity vẫn khôi phục assignment. Revision thấp không làm lùi state; duplicate cùng digest ACK lại. Cùng revision khác digest, session bị đổi hoặc session đã thuộc request khác sẽ báo conflict và ngừng ACK liên quan.
- Đủ raw nghĩa là đúng 30 batch, mỗi batch 50 cặp, index 1…30, Fs=100 Hz, tổng 1500 cặp và SHA256 đúng manifest. Hash dùng RED/IR nguyên bản theo DATA-01. Thiếu batch chờ; sai hash/cấu trúc vào reconciling, không ép nhận.
- Raw legacy chưa có status xác minh tiếp tục unassigned khi được thông báo; không tự backfill toàn bộ lịch sử. Gán/sửa thủ công thuộc DATA-06, không ghi đè assignment đã được sửa.
- Worker chỉ đọc `raw_inbox`, không đổi ADC/nhiệt độ/timestamp và không tự đặt measured_at từ reported_at. Kiểm tra hash nhận dạng dữ liệu không chứng minh chất lượng sinh lý.

Complete đủ raw chuyển request `analyzing`, assessment `evaluating`, raw_verified=true. **Chưa có phân tích/kết quả mới trong DATA-04.** Hook `queue_current_ack(request_id)` dành cho DATA-05 sau transaction lưu kết quả và finalized; hook không tự đặt finalized hoặc tạo kết quả. Raw gửi lại không được kéo request đã có kết quả về analyzing.

## Kiểm thử

Chạy từ `iot_lab`:

```powershell
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p test_measurement_status.py -v
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -v
# Chỉ ghi dữ liệu giả vào signal_lab_home_test; không mở kết nối MQTT:
.\.venv-home\Scripts\python.exe -B tests/run_data04_atlas.py --run
```

**22 test DATA-04, 146 test toàn suite PASS.** Bao gồm raw/status đảo thứ tự; batch thiếu/hash sai; duplicate/stale/conflict; thiếu request rồi khôi phục; wrong token/topic/retained; session dùng lại cho người khác; raw legacy; DB lỗi không ACK; publish lỗi retry; terminal replay sau thả lease; terminal không session; dữ liệu đến muộn sau lỗi; bảo toàn kết quả đã final.

**5 nhóm Atlas thật PASS**, trên `signal_lab_home_test`, hồ sơ DEMO và thiết bị TEST-D04:

1. Gây lỗi audit giữa transaction: inbox, assignment, request và ACK rollback toàn bộ.
2. Complete trước raw; 29 batch chưa đủ, 30 batch/hash khớp mới sang analyzing.
3. Duplicate/stale không gán lặp hoặc lùi state; ACK không final sớm.
4. Hủy lượt giả đang chờ DATA-05, final ACK bền vững, query idle mới thả lease; replay terminal vẫn ACK.
5. Người thứ hai giữ assignment riêng; raw người trước không đổi/gắn sang người sau; đóng lease thiết bị thử.

Script cố định hostname và database test; dùng publisher Python giả, không phát MQTT thật. Hồ sơ/raw DEMO được giữ trong DB test làm bằng chứng. Đồng hồ dependency được tiêm cho deadline; không phải benchmark realtime. Log local được Git bỏ qua: `iot_lab/data/data04-tests.log`, `data04-atlas-check.json` (có thời gian UTC của lần chạy).

Chưa kiểm chứng MQTT thật/ACL, NVS/manifest trên mạch, restart toàn tiến trình trong lúc mất mạng, đăng nhập/UI hoặc kết quả DATA-05. Không thay firmware/cấu hình PPG hiện tại. Bước tiếp theo: **DATA-05 — phân tích và lưu kết quả tái lập được**, sau đó tích hợp FW/UI theo kế hoạch.
