# DATA-02 — Tầng lưu hồ sơ và lượt đánh giá

Ngày thực hiện: **30/11/2026**. Theo [phạm vi điểm đo/operator](../BASE-02/PHAM_VI_SAN_PHAM_V1.md) và [hợp đồng DATA-01](../DATA-01/HOP_DONG_V1.md). Tầng lưu đã có mã và kiểm thử; **chưa có form mới, đăng nhập hoặc điều khiển đo trên app**.

## 1. Đầu ra

| File | Chức năng |
|---|---|
| [health_records.py](../../../../iot_lab/health_records.py) | Repository hồ sơ/lượt đánh giá, kiểm tra quyền, validation, CAS và transaction/audit |
| [storage.py](../../../../iot_lab/storage.py) | Factory `MongoStore.health_records()`, không tự setup khi collector chạy |
| [health_records_demo.py](../../../../iot_lab/health_records_demo.py) | Hai hồ sơ A/B giả trùng tên, hai lượt đánh giá riêng, seed không ghi đè chỉnh sửa cũ |
| [seed_health_records.py](../../../../iot_lab/seed_health_records.py) | Chạy seed mock hoặc Atlas test qua cờ tường minh |
| [test_health_records.py](../../../../iot_lab/tests/test_health_records.py) | Kiểm thử nghiệp vụ/quyền/validation bằng mongomock |
| [run_data02_atlas.py](../../../../iot_lab/tests/run_data02_atlas.py) | Kiểm tra transaction/CAS/rollback trên database Atlas thử |

## 2. API và hành vi đã có

- `create_patient`: backend tạo `pat_<uuid>`, yêu cầu đồng ý lưu dữ liệu rõ ràng; tên hiển thị không unique. Lưu birth theo năm/ngày hoặc null, trạng thái active và version. `is_demo` cố định khi tạo, không có trường chỉnh đổi thành demo sau này.
- `get_patient`, `list_patients`: phạm vi site lấy từ Actor server, đọc user/site/membership từ DB mỗi thao tác. Tìm tên chuẩn hóa là tìm khớp, không tự gộp hồ sơ. Danh sách có giới hạn 1–100 và mặc định ẩn archived.
- `update_patient`: whitelist tên/birth/consent, bắt buộc expected_version. Một người sửa trước làm lần sửa với version cũ nhận `RecordConflict`; không âm thầm ghi đè.
- `archive_patient`: chỉ admin trong site, dùng CAS; ngừng nhận lượt mới, vẫn giữ lịch sử. **Đây là archive, chưa phải xóa vĩnh viễn**; purge/khôi phục/đồng bộ với request đang chạy tiếp tục ở DATA-06 và DATA-03.
- `create_assessment`: một ID mới độc lập mỗi lần đánh giá, tham chiếu patient cùng site đang active và đồng ý; không tạo request đo hoặc tự lấy raw mới nhất. Cùng người có nhiều lượt; hai người cùng tên không chung lịch sử.
- `get_assessment`, `list_assessments`: kiểm tra site và parent patient; không có truy vấn lịch sử chỉ theo tên hay thiết bị.
- `update_assessment`: chỉ draft, có CAS; sửa answers/onset/reason/notes, không cho đổi patient/site bằng payload tùy ý. Answers được cung cấp là thay toàn bộ map; bỏ tham số thì giữ map cũ, truyền `{}` là xóa câu trả lời ở bản nháp.
- `submit_assessment`: draft→submitted, snapshot birth/consent_version/patient_version và age_group được cập nhật ở lúc gửi. Sau submit không sửa câu trả lời bằng API draft. Chưa tạo yêu cầu đo: phần đó thuộc DATA-03.

Các lỗi có lớp riêng: InvalidRecord, AccessDenied, RecordNotFound, RecordConflict, InvalidState. ID hợp lệ nhưng thuộc site khác trả not found; actor không có quyền/đã bị vô hiệu hóa trả access denied. Tài liệu schema version khác bị từ chối, không migrate ngầm. Version CAS nằm trong miền số nguyên dương dưới 2147483647 để không tràn BSON.

## 3. Xác thực và ranh giới quyền

`Actor(user_id,site_id)` là **context từ phiên đăng nhập backend đã xác thực**, không phải API chứng minh danh tính. Không lấy trực tiếp user_id/site_id/role từ form/browser rồi tin là người dùng đó. Repository đọc lại enabled/membership/role trong DB; admin cũng bị giới hạn site. Đăng nhập, logout, session timeout và cách cấp context thật vẫn nằm ở UI-01/DATA-06.

Fixture có admin/operator giả với `password_hash=!disabled`, `login_enabled=false`; không có tài khoản/mật khẩu đăng nhập demo được công khai. Các Actor trong script là context kiểm thử, không phải một đường đăng nhập dành cho khách. Khách đến không tự duyệt hồ sơ.

`setup()` chỉ tạo khi thiếu các collection `sites/users/patients/assessments/assessment_audit` và index tương ứng. Nó không drop collection, không collMod dữ liệu cũ, không tạo patient từ raw. Index tên hồ sơ là **không unique**; trường site+patient+created_at phục vụ lịch sử. Validation document hiện do repository thực hiện; không tuyên bố MongoDB đã cài JSON Schema validator để chặn mọi ghi trực tiếp. Service role/ACL được triển khai tại DATA-06.

## 4. Dữ liệu typed, thời gian và phạm vi quy tắc

| Ý nghĩa | Cách lưu |
|---|---|
| Trả lời không | `{"type":"boolean","value":false}` |
| Trả lời số 0 | `{"type":"number","value":0}` |
| Null tường minh | `{"type":"null","value":null}` |
| Không biết | `{"type":"unknown","value":null}` |
| Chưa trả lời | Không có key câu hỏi trong answers |

Các type khác: text, choice, datetime. Tên câu hỏi có dạng khóa kỹ thuật không chứa dấu chấm/$; tối đa 100 câu. Từ chối bool giả number, NaN/vô cực/số quá lớn, datetime không có múi giờ, birth không hợp lệ hoặc trong tương lai, field extra trong ô trả lời. Không tự chuyển chuỗi "false" thành false.

Datetime đủ giờ chuẩn hóa UTC có timezone, độ chính xác millisecond phù hợp BSON. Onset khai theo ngày giữ chuỗi `YYYY-MM-DD` và precision=date, không tự đặt giờ đo; instant khai có múi giờ được đổi UTC. UI sau này hiển thị UTC+7 bằng helper đang có, không lưu giờ địa phương thiếu offset vào DB. `measured_at=null`, `received_at=null`, `time_confidence=unknown` khi chưa có measurement; không lấy giờ tạo assessment giả làm giờ đo. DATA-05 phải chuyển BSON datetime sang ISO UTC chuẩn khi canonical hóa input_digest.

Biết riêng năm sinh mà chưa xác định chắc đủ 18 tuổi thì age_group=unknown. Đây là metadata tuổi để ghi nhận, không phải bộ phân loại bệnh. Mọi lượt đều có `scope.rules=unreviewed`; hồ sơ thật dùng review_mode=record_only, hồ sơ giả dùng demo_only. Không có chẩn đoán hoặc quy tắc thử chạy cho người thật trong DATA-02.

## 5. Transaction, CAS và audit

Ghi hồ sơ/lượt đánh giá và audit cùng transaction MongoDB với read concern snapshot, write concern majority, read preference primary. Không tự fallback sang ghi không transaction nếu server không hỗ trợ. IDs tạo trước callback để retry driver không tạo lượt thứ hai.

Khi tạo/sửa/submit assessment, repository ghi chạm `patient.activity_version` trong cùng transaction sau khi kiểm tra active+consent+version. Việc này tạo xung đột ghi với thao tác archive/rút consent đồng thời; driver retry sẽ đọc trạng thái parent mới. `activity_version` không làm tăng version chỉnh thông tin cá nhân. Snapshot parent ở create/submit giữ ngữ cảnh của lượt đánh giá; không tính lại lịch sử từ birth mới của hồ sơ.

Audit lưu actor/site/action/target/time/versions, không sao chép tên/triệu chứng/câu trả lời. Lỗi audit phải rollback ghi nghiệp vụ. Xóa vĩnh viễn và audit sửa gán là DATA-06, chưa có thao tác sửa raw ở đây.

Mongomock chạy với transaction runner đơn giản phục vụ unit test, **không chứng minh isolation/rollback**. Constructor mặc định dùng session/transaction thật; không dùng runner giả lập cho deployment. Integration Atlas đã kiểm tra rollback và cạnh tranh CAS thực tế.

TTL assessment chỉ hoạt động khi có expires_at datetime: các draft/submitted hiện để null, không tự hết hạn trước khi workflow terminal. Worker DATA-03/05/06 sẽ đặt hạn 90 ngày theo chính sách khi đã đủ điều kiện. Audit có expires_at sau 90 ngày. Không TTL hồ sơ/site/user; không thay TTL raw hoặc tạo lease trong DATA-02.

## 6. Dữ liệu thử và cách chạy

Atlas đã được khởi tạo **database riêng `signal_lab_home_test`**, gồm site `TEST-SITE-DATA02`, admin/operator giả và A/B cùng tên “DEMO — Người trùng tên”, ID và assessment khác nhau. Integration test còn giữ vài bản ghi giả để kiểm tra cạnh tranh và archive. Không coi chúng là người thật hoặc thống kê phép đo. Không đổi MONGO_DB của app đang chạy và không sửa database `signal_lab_home`.

Tại thư mục `iot_lab`:

```powershell
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p test_health_records.py -v
.\.venv-home\Scripts\python.exe -B seed_health_records.py --mock
# Hai lệnh dưới ghi dữ liệu giả vào DB test cố định, không ghi DB đo thật:
.\.venv-home\Scripts\python.exe -B seed_health_records.py --atlas-test
.\.venv-home\Scripts\python.exe -B tests/run_data02_atlas.py --run
```

Script Atlas kiểm tra hostname đã cấu hình và cố định target DB. Không in URI/password. `seed_demo()` chỉ nhận database có hậu tố `_test`; seed lại không reset tên/consent/answers đã chỉnh và từ chối ID đụng dữ liệu không thuộc fixture. Không có bước drop/xóa/reset database.

Ví dụ dùng repository ở backend sau khi có session xác thực:

```python
from storage import MongoStore
from health_records import Actor

store = MongoStore()                         # cấu hình server hiện có
repository = store.health_records()          # chưa tự setup hoặc ghi dữ liệu
# Tại bước provisioning được kiểm soát: repository.setup()
actor = Actor(authenticated_user_id, authenticated_site_id)
patient = repository.create_patient(
    actor, display_name=entered_name, consent_granted=True, birth=None)
assessment = repository.create_assessment(
    actor, patient['_id'], reason=entered_reason,
    answers={'cough': {'type': 'boolean', 'value': False}})
```

Ví dụ trên chưa thay cho login/provisioning. Không chạy với các tên biến mẫu hoặc tự lấy actor ID từ browser. Bản đầu chỉ có tầng lưu, chưa có form nhập hồ sơ trên app để người vận hành dùng ngay.

## 7. Kiểm tra thực tế và phần tiếp theo

- Unit DATA-02: kiểm tra setup/seed lặp, bảo toàn raw, trùng tên, cách ly site, tài khoản/site bị vô hiệu, validation, CAS, archive/quyền, rút consent, typed answers, UTC/giờ chưa rõ, age metadata, submit/draft, audit, version không hỗ trợ và factory không tự provision.
- Atlas test: setup/seed hai lần; hai thread sửa cùng version chỉ một thắng; lỗi audit rollback patient; lỗi audit rollback assessment lẫn parent activity_version; roundtrip BSON typed values/UTC và submit; admin archive giữ lịch sử.
- **Kết quả cuối: 17 unit DATA-02 PASS; 101 test toàn suite PASS; 6 nhóm integration Atlas PASS.** Lần Atlas gần nhất ghi 30/11/2026 05:53 UTC (12:53 UTC+7). Log local `iot_lab/data/data02-tests.log` và `iot_lab/data/data02-atlas-check.json` được Git bỏ qua. Liên kết cục bộ và `git diff --check` không lỗi.
- Các kiểm tra này không xác nhận login UI, broker ACL, việc gắn request/session trên mạch, purge dữ liệu hoặc độ chính xác cảm biến.

DATA-02 để REVIEW do DATA-01/BASE-02 còn REVIEW, không đóng DONE khi phụ thuộc bắt buộc chưa hoàn tất. Phần triển khai độc lập đã có; DATA-03 tiếp tục request/lease/outbox, UI-01/02 nối form và phiên đăng nhập, DATA-06 hoàn thiện quyền/purge. Không thay thuật toán đo hay upload ESP32 trong công việc này.
