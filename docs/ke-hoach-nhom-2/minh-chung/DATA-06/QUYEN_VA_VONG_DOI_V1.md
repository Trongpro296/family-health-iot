# DATA-06 — Quyền, sửa gán, export và vòng đời dữ liệu

Ngày triển khai: **01/12/2026**. Trạng thái **REVIEW phần backend**. Chưa đóng DONE: UI-01/03/05, firmware HOME/ACL và cấp tài khoản DB/custom role thật còn cần tích hợp. Không tuyên bố web đo legacy hiện tại đã có màn hình đăng nhập hoặc toàn hệ thống đã được bảo vệ để công khai Internet.

## 1. Đầu ra

- [health_auth.py](../../../../iot_lab/health_auth.py): password hash, login, session idle/absolute timeout, logout, đổi quyền/mật khẩu, thu hồi phiên, bootstrap tách khỏi API.
- [health_api.py](../../../../iot_lab/health_api.py): allowlist API cho UI nghiệp vụ, token → Actor/site phía server; không nhận Actor hoặc site client tự khai.
- [health_governance.py](../../../../iot_lab/health_governance.py): sửa gán có audit/CAS, yêu cầu xóa, theo dõi/retry job và HTML escape.
- [health_lifecycle.py](../../../../iot_lab/health_lifecycle.py): purge có trạng thái, dọn metadata terminal 30 ngày và graph assessment/kết quả 90 ngày.
- [data_tombstones.py](../../../../iot_lab/data_tombstones.py): chống replay tái tạo dữ liệu đã purge; nối vào storage/status/monitor/preprocess.
- [security_roles.py](../../../../iot_lab/security_roles.py), [ma trận DB](../../../../contracts/security-v1/mongodb-role-matrix.json), [provision_health.py](../../../../iot_lab/provision_health.py): tách app/service/schema credential, provisioning rõ ràng.

Không sửa `.env`, không restart collector/web, không nạp firmware, không tạo tài khoản hoặc purge trên database đo thật. `MEASUREMENT_CONTROL_ENABLED=false` và `HEALTH_LIFECYCLE_ENABLED=false` giữ mặc định. Các kiểm thử cloud chỉ dùng `signal_lab_home_test`, tài khoản/profile/raw DEMO riêng của lần chạy.

## 2. Xác thực và scope

HealthAPI được server khởi tạo bằng DB app credential và **site_id cấu hình phía server**. `login(login,password)` không nhận site từ browser. `call(token,operation,**arguments)` resolve phiên trước khi dispatch, mỗi repository lại kiểm tra user/site/role và đối tượng. Không có route bootstrap, setup, run worker, sửa raw hoặc truyền actor/site override.

Password dài 12–128 ký tự, lưu scrypt N=32768/r=8/p=1, salt ngẫu nhiên 16 byte, output 32 byte; không strip mật khẩu. Verify dùng compare_digest. Token opaque 32 byte entropy, chỉ SHA256 ID được lưu DB, không đưa password/hash/token vào audit. Đây là cấu hình kỹ thuật v1, không phải tuyên bố đã kiểm định an ninh toàn hệ thống.

- Idle timeout **15 phút**, absolute timeout **8 giờ**, kiểm ở backend không chờ TTL daemon.
- 5 lần sai trong cửa sổ 15 phút khóa tạm 15 phút; lỗi trả chung không xác nhận tài khoản tồn tại. Chưa có lớp rate limit theo IP/reverse proxy, v1 chưa công khai Internet.
- Logout thu hồi token; Actor đã resolve vẫn bị từ chối ở lần gọi sau. Đổi mật khẩu/quyền, disable hoặc redact user tăng auth_version và thu hồi phiên.
- Không được bỏ/disable admin cuối cùng. Account nhiều site không được admin một site thay đổi; yêu cầu provisioner để tránh ảnh hưởng site khác.
- Redact tài khoản bỏ login cũ/hash/memberships, disable đăng nhập; giữ pseudonymous user ID cho audit. Không gọi hành vi này là hard-delete mọi dấu vết tài khoản.

`Actor` không có session vẫn tồn tại cho **provisioner/worker tin cậy và test cũ**; bản thân nó không phải chứng cứ đăng nhập. HealthAPI dùng HealthRecords(require_sessions=True), nên client không thể tạo Actor để vượt login. Không expose trực tiếp repository/service object thành HTTP RPC tùy ý.

API gồm patients/assessments create/get/list/update, archive, submit; request create/get/cancel; results get/list/reanalyze; assignments.correct; patients/assessments.delete; deletions.get/retry; assessments.export; users.create/change. Operator có quyền nghiệp vụ trong site; thao tác quản trị yêu cầu admin ở backend. Khách chưa có tài khoản tự tra cứu.

UI-01 còn phải giữ token ở phiên server, không đưa DB URI cho browser, xóa form/lựa chọn/cache cá nhân khi logout/hết phiên/chuyển người. DATA-06 chưa thay web legacy thành UI hồ sơ; không thể coi token API là đã hoàn thành thao tác logout trên giao diện.

## 3. Sửa gán

`correct_assignment(actor,device,session,target_assessment,expected_version,reason,evidence_ref)`:

1. Admin cùng site; reason là operator_identification_error hoặc verified_record_mismatch; evidence_ref dạng opaque `evd_` + 32 hex, không ghi tên/lời khai vào audit.

Evidence_ref là tham chiếu chứng cứ do admin cung cấp sau khi kiểm tra người/lượt thực tế; code không tự xác minh nội dung chứng cứ bên ngoài.
2. Assignment version khớp; request đã final và đối soát, device không còn owner; request không conflict. Origin/target assessment không active, target đã submit/needs_remeasure và chưa có result. Origin/target patient active, có consent; không sửa xuyên site.
3. Cùng transaction: lưu correction event IDs/version/actor/reason; đổi assignment và request binding, giữ origin_binding; giữ nguyên raw và metric/input snapshot cũ; đánh dấu các kết quả cũ superseded_by_assignment; bỏ pointer cũ; target needs_remeasure.
4. Job phân tích đang tính từ binding cũ bị stale; claim/version/context DATA-05 ngăn chốt lại cho người cũ. Nếu raw còn hợp lệ thì tạo job recompute trong transaction, assignment_version tăng làm input digest/revision mới.
5. Raw hết hoặc request lỗi không thể tính lại: không chuyển chỉ số cũ sang người mới, giữ needs_remeasure và lý do recompute không thực hiện được. Thiếu request context đã hết retention thì từ chối sửa bằng API này.

Operator không đọc trực tiếp snapshot đã xác nhận gán sai; list lịch sử bỏ các bản superseded_by_assignment, export chỉ dùng bản current đúng assignment. Admin vẫn có thể xem snapshot cũ với nhãn không current để kiểm tra audit. Raw legacy chưa có request/manifest xác minh **không được tự tạo request/ACK giả để gán**; luồng import thủ công cần đặc tả riêng, không lấy “phiên mới nhất” thay chứng cứ.

## 4. HTML và dữ liệu đã export

`export_assessment` yêu cầu xác nhận đúng patient_id, role/site/consent và result/assignment hiện hành. Thực hiện trong transaction có chạm parent/assignment để serialize với xóa/sửa gán. Tên, notes, reason, typed answers và mọi giá trị render đều escape. Ghi audit chỉ actor/action/ID/reason/time; không lưu nguyên HTML hoặc lời khai vào audit.

Ứng dụng không giữ bản HTML export trên server ở DATA-06. Phiếu đã tải/in/sao chép ra ngoài **không thể thu hồi tự động**; footer và trạng thái purge nêu rõ giới hạn này. Chưa có màn hình export mới của UI-05.

## 5. Lưu giữ và xóa

| Dữ liệu | Chính sách v1 và thực thi |
|---|---|
| Raw/processed | TTL cấu hình hiện hữu, mặc định code 7 ngày; DATA-06 không đổi TTL production. Explicit purge chỉ xóa các session hiện được assignment liên kết đúng người/lượt. |
| Request/status/outbox/job terminal | Sau 30 ngày từ updated_at terminal, chỉ dọn nếu final/đối soát, không lease owner/conflict, job/ACK/outbox pending và không live raw cần context. Giữ assignment/result snapshot và tombstone kỹ thuật. |
| Assessment/result/assignment | 90 ngày sau hoạt động/kết quả cuối, không active/recovery. Nếu raw/processed đang được giữ lâu hơn thì giữ graph/assignment tương ứng, không để raw gắn người mất kiểm soát. |
| Audit/correction/deletion history | Tối thiểu 90 ngày, không chứa password, token hoặc nguyên nội dung sức khỏe. |
| Profile | Giữ đến khi admin archive hoặc yêu cầu purge. Archive chỉ ẩn/ngừng dùng, không xóa raw/kết quả. |
| Auth session/attempt | Session absolute 8 giờ; attempt 1 ngày. Thực thi timeout/logout không phụ thuộc daemon TTL. |
| Tombstone | Giữ 90 ngày các ID kỹ thuật để từ chối replay; không chứa tên/lời khai/chỉ số. Không hứa điều khiển mọi bản sao ngoại tuyến bên ngoài ứng dụng. |

Không đặt TTL độc lập lên lease hoặc bản ghi đang recovery. Assessment expires_at trước đây vẫn null; worker chủ động xóa graph có kiểm tra, không giao Mongo TTL xóa parent trước con.

### Job purge và khôi phục lỗi

`request_delete_patient`/`request_delete_assessment` cần admin, expected_version và reason privacy_request/duplicate_record/admin_cleanup. Việc lập job không được báo như đã xóa xong:

1. Transaction đánh dấu deletion_pending; backend từ chối đọc/export/tạo lượt mới cho phạm vi đó. Với patient pending, cả các lượt của người đó bị chặn; xóa một assessment không khóa các lượt độc lập của cùng người.
2. Worker ở waiting_reconciliation nếu có request chưa final, conflict hoặc lease owner. Explicit yêu cầu xóa lưu ý định cancel; DATA-03/04 vẫn phải xác minh thiết bị. Retention tự động không hủy lượt đang chạy.
3. Tạo child purge theo session và tombstone trong transaction, khóa binding. Assignment hiện hành là nguồn xác định raw: xóa hồ sơ A sau khi session đã sửa sang B **không được xóa raw của B**.
4. Xóa raw_timeseries/processed_timeseries **ngoài transaction**, vì time-series không thể đặt trong chuỗi transaction nghiệp vụ này. Sau đó transaction dọn raw_inbox, registry/summary/threshold notification đúng session và assignment; child done.
5. Khi mọi child done, transaction dọn kết quả/assessment/request/status/outbox/jobs liên quan và profile nếu được yêu cầu; audit và parent done cùng commit. Lỗi giữa chừng giữ retry/blocked và vẫn ẩn dữ liệu; không báo done sớm. Claim 5 phút hết hạn được worker sau lấy lại. Admin có API retry job.

Tombstone được storage/status/monitor/preprocess kiểm cả ở điểm nhận và các bước sau ghi để giảm race replay/project đang chạy. Không gửi ACK saved=true cho raw đã bị policy xóa. Session chưa xác định được chủ bằng assignment theo raw legacy không bị suy đoán/xóa theo device; tiếp tục raw TTL và được nêu trong báo cáo job. Không xóa lịch/SOS của người khác chỉ vì dùng cùng thiết bị.

## 6. Tách credential và provisioning

[Ma trận quyền](../../../../contracts/security-v1/mongodb-role-matrix.json) là **provider-neutral**, không phải payload gọi Atlas API. App được find raw_inbox để kiểm availability, không được ghi/xóa raw; service được xử lý các collection được liệt kê; schema/account provisioner không dùng làm runtime. Site scope vẫn kiểm ở app, collection role MongoDB không thay thế kiểm quyền từng document.

- `MONGO_APP_URI`: backend HealthAPI.
- `MONGO_SERVICE_URI`: collector/worker mới khi MEASUREMENT_CONTROL_ENABLED=true; không fallback credential cũ.
- `MONGO_SCHEMA_URI`: provision collection/index, không dùng cho web/collector.

Tài khoản/custom role Atlas thật cần provisioner có quyền quản trị Atlas; chưa có API key/quyền provision Atlas trong phiên làm việc, nên **chưa tạo hoặc xác nhận những account/role này trên production**. Không yêu cầu gửi password qua chat. Khi UI-01 tích hợp, khởi tạo HealthAPI bằng `role_store('app').db` và site_id server đã cấu hình.

Provision schema rõ ràng, sau khi admin tự cấu hình credential/site/database:

```powershell
cd iot_lab
.\.venv-home\Scripts\python.exe -B provision_health.py --site-id site_<32_hex> --database <database> --apply
```

Lệnh này không tạo tài khoản người dùng, không enable control/purge và không tự chạy trong collector. Bootstrap admin là method tin cậy của HealthAuth, chỉ dùng bởi provisioner trên site enabled chưa có admin đăng nhập; không có route client. Collector mới chỉ ping khi khởi động, không dùng service credential để tạo index/collMod. Luồng legacy với các flag false vẫn dùng cấu hình hiện tại.

Chỉ sau provisioning, UI/FW/ACL và chính sách được kiểm tra mới bật MEASUREMENT_CONTROL_ENABLED; HEALTH_LIFECYCLE_ENABLED là cờ **riêng** cho worker purge/retention. Hai cờ hiện đều false.

## 7. Kiểm thử và bằng chứng

```powershell
cd iot_lab
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p "test_health_*.py" -v
.\.venv-home\Scripts\python.exe -B tests/run_data06_regression.py
# Chỉ database thử, DEMO accounts/raw, fake publisher; có purge đúng dữ liệu test:
.\.venv-home\Scripts\python.exe -B tests/run_data06_atlas.py --run
```

Hồi quy dùng baseline hiện tại + DATA-01…06 + detector/web v2; bài thử adaptive firmware/UI cũ được giữ riêng vì luồng đó đã được khôi phục theo yêu cầu người dùng. AppTest cần localhost sockets.

Kết quả: **196 test hồi quy PASS**, trong đó **28 test DATA-06 mới** (13 Auth/API, 15 Governance/Lifecycle). Dependency check, diff whitespace và liên kết tài liệu PASS. Hai feature flag đã được xác nhận false.

Atlas thật: **7 nhóm PASS** trên signal_lab_home_test: login/logout/token hash; cách ly site/token; correction audit rollback; recompute đúng B + HTML escape; xóa A không mất raw B; time-series thật + lỗi metadata + retry/replay; metadata 30 ngày/graph 90 ngày và timeout không chờ TTL daemon. Clock retention được mô phỏng, không phải benchmark realtime. Password/token không in log; tài khoản DEMO được disable và hash thay bằng !disabled khi kết thúc test, cả khi test lỗi. Không phát MQTT thật hoặc tác động ESP32.

Bằng chứng local được Git bỏ qua: `iot_lab/data/data06-tests.log`, `data06-regression.log`, `data06-atlas-check.json`. Các ca unit bổ sung kiểm tra version conflict, admin cuối, account shared-site, consent, hết raw, nhiều lượt, archive/purge riêng, không sửa raw khi correction, retry/claim expiry và giữ assignment khi raw còn live.

Phần còn chờ để DONE: màn hình/clear state UI-01/05; provision account/custom role Atlas thật; tích hợp firmware và ACL; nghiệm thu lỗi/mất mạng/xóa với thiết bị thật. Các hạn lưu là chính sách nội bộ nguyên mẫu, không phải tuyên bố tuân thủ pháp luật hoặc chẩn đoán.
