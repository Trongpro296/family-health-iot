# DATA-05 — Kết quả kỹ thuật có phiên bản

Ngày triển khai: **01/12/2026**. Trạng thái **REVIEW**: backend đã triển khai và có kiểm thử; chưa đóng DONE vì DATA-01…04/FW chưa nghiệm thu đầu cuối, UI hồ sơ và RULE-02 còn theo kế hoạch.

## 1. Đầu ra và phạm vi

- [measurement_results.py](../../../../iot_lab/measurement_results.py): `MeasurementResults(statuses)` tạo job, tính từ raw, lưu kết quả bất biến, đọc lịch sử theo site và yêu cầu tính lại có quyền admin.
- [collector.py](../../../../iot_lab/collector.py): worker nền gọi `results.tick()` sau đối soát DATA-04, trước gửi metadata ACK và điều phối DATA-03. Không đặt xử lý trong vòng render web.
- [Unit test](../../../../iot_lab/tests/test_measurement_results.py), [Atlas integration](../../../../iot_lab/tests/run_data05_atlas.py).

Tái sử dụng `frames()` và `analyze_windows()` của bộ dò web v2, **profile strict** cho worker lưu kết quả. Không sử dụng rolling mean/MinMax hoặc sửa ADC. Checkbox nới lỏng trên web không đổi profile của worker; khi có UI kết quả lưu, UI phải hiển thị snapshot và phiên bản, không thay bằng kết quả tính thử hiện thời.

Hiện `MEASUREMENT_CONTROL_ENABLED=false`, không đổi `.env`, không restart collector/web, không upload firmware. Runtime tiếp tục luồng raw cũ. Các phiên raw chưa có assignment đã xác minh không tự được gán hồ sơ hoặc chuyển thành kết quả DATA-05. Không provision hoặc ghi kết quả vào database đo thật trong lần triển khai này.

## 2. Job và ranh giới transaction

`setup()` provision `analysis_jobs`, `assessment_results` và index. Đây là bước rõ ràng trước tích hợp; collector không tự tạo nghiệp vụ/index khi khởi động.

1. `enqueue_pending()` tìm request complete/raw_verified đang analyzing hoặc reconciling, chưa final và chưa hủy. Kiểm tra site bật, người còn active/consent, liên kết request/assessment/assignment, lease owner/token/fence và active_request đúng.
2. Đọc `raw_inbox`, kiểm đúng 30 batch ×50 cặp/Fs100/liên tục, SHA ADC theo manifest DATA-04; tính lại cả digest nội dung từng batch, kiểm raw chưa hết TTL. Không phân tích chỉ dựa vào số thông điệp nhận được.
3. Job được lưu bền vững theo request/input digest/algorithm version/rule version. Worker claim 60 giây; job đang chạy có claim hết hạn được lấy lại. Job cũ khác fingerprint thuật toán không bị worker phiên bản mới thực thi ngầm.
4. Tính ngoài transaction; kiểm budget tính 30 giây sau khi hàm trả về. Đây không phải hard-kill CPU. Lỗi dependency/thuật toán/DB không biến thành kết quả chất lượng kém: retry lùi dần tối đa 300 giây, lưu loại lỗi không chứa secret. Job stale được chuẩn bị lại khi context hợp lệ.
5. Trước commit, transaction đọc lại input/context và kiểm claim còn hạn, request/assessment/patient version, assignment version và status digest. Hủy, đổi consent, đổi assignment, raw sai hoặc mất giữa chừng không được chốt đầu ra đã tính từ snapshot cũ.
6. Cùng transaction: insert kết quả → chạm assignment/patient để serialize với sửa gán/consent → CAS request và assessment pointer → audit → ghi ACK `finalized=true` → job done. Lỗi ở bất cứ bước nào rollback toàn bộ. Publish ACK nằm ngoài transaction, dùng outbox DATA-04.

Hoàn thành DATA-05 không tự unlock. DATA-03 còn cần query mới với snapshot idle đúng fence và không backlog. Nếu lease đã hết deadline trong thời gian backend offline, request complete/raw_verified ở reconciling vẫn được khôi phục phân tích khi owner/identity còn hợp lệ; không tự giải phóng bằng timeout.

## 3. Snapshot và định danh tái lập

Kết quả có ID ổn định theo job, revision tăng trong từng request; unique theo device/session/input_digest/algorithm_version/rule_version/assignment_version và unique request/revision.

`input_manifest` theo DATA-01 v1: các `{batch_index,digest}` xếp theo index, patient_id, assignment_version, typed answers, questionnaire_version, scope, temperature_reference=null. Hash không chứa thời gian nhận/vận chuyển. False/unknown/chưa trả lời khác nhau. Nguồn nhiệt độ hiện chỉ từ raw MLX; chưa có API nhập nguồn đo ngoài.

`algorithm_manifest` lưu detector version, quality profile/các giới hạn, SHA256 source của detector/physiology/frames/reference/worker và phiên bản NumPy/Pandas/SciPy/NeuroKit2. `algorithm_version` chứa fingerprint đầy đủ; thay code/profile/dependency tạo khóa phiên bản khác. Worker kiểm NeuroKit2 đúng bản đóng băng, dependency lỗi thì retry.

| Nhóm dữ liệu | Nội dung |
|---|---|
| Định danh | site/patient/assessment/request/device/session và assignment_version |
| Chỉ số | bpm, spo2, surface_temperature; mỗi chỉ số có value hoặc null, unit, technical_valid, source |
| Chất lượng | cửa sổ/cực tính/ứng viên, selected_window, cờ nới lỏng, nhiệt độ count/stability, rejection_reasons, missing |
| Phiên bản | input_version/input_digest/input_manifest, algorithm manifest/version, questionnaire/rule version |
| Thời gian | received_at/last_received_at từ backend, computed_at UTC; measured_at=null/time_confidence=unknown |
| Phạm vi | mode=record_only, rule_status=not_applied, clinical_level/reference_level=null, calibration_status=unvalidated |

Nhiệt độ bề mặt cần ≥5 lần đọc phân biệt và đạt kiểm tra stable của `temperature_summary`; không đổi thành thân nhiệt. Outcome usable khi cả ba chỉ số đạt, partial khi chỉ một phần đạt, quality_failed khi không chỉ số nào đạt. Lượt quality_failed vẫn lưu kết quả/lý do và final ACK, assessment chuyển needs_remeasure; không coi hỏng chất lượng là lỗi hạ tầng phải thử tính vô hạn.

## 4. Lịch sử, chọn kết quả và quyền

`get_result(actor,result_id)` và `list_results(actor,assessment_id)` kiểm Actor phiên server, user/site bật, role và patient/assessment cùng site. Không nhận role do browser tự khai.

Kết quả đã lưu không bị ghi đè. `request_reanalysis(admin,request_id,reason=...)` cần admin cùng site; reason chỉ nhận algorithm_update/input_correction/retry_error và có audit. Cùng input/version trả lại bản cũ; input hoặc fingerprint mới tạo revision mới, giữ previous_result_id. Sửa assignment khác người/site phải đi DATA-06, không dùng API này để gán lại.

`is_current` là bản hiện tại của request; `selected_for_assessment` là bản được assessment chọn. Lượt đang active hoàn thành sẽ thay pointer lượt cũ. Tính lại lượt cũ không được lấy pointer khỏi một lượt mới hơn; lý do chọn được lưu trên assessment. Snapshot cũ vẫn truy xuất được, và sửa assignment làm nó không còn current. Chưa có màn hình hồ sơ/lịch sử/UI-03…05 mới trong DATA-05.

Raw hết TTL: snapshot chỉ số/phiên bản vẫn đọc được; trả `raw_available=false`, `can_recompute=false`. Không tái tạo waveform hoặc giả tính lại từ chỉ số. Kết quả chưa có TTL tự động ở DATA-05; thời hạn lưu/xóa chi tiết chờ DATA-06. Quyền admin sửa/xóa/gán không được mở thêm trong nhiệm vụ này.

## 5. Kiểm thử và vận hành

Từ `iot_lab`:

```powershell
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p test_measurement_results.py -v
.\.venv-home\Scripts\python.exe -B tests/run_data05_regression.py
# Atlas thật, chỉ signal_lab_home_test; hồ sơ/raw DEMO, publisher Python giả:
.\.venv-home\Scripts\python.exe -B tests/run_data05_atlas.py --run
```

Unit DATA-05: **22 test PASS**. Bao gồm complete/partial/quality_failed, raw thiếu/không gán/digest sai/hết hạn, không đổi raw, transport timestamp không đổi input, typed answers, claim chết/hết hạn, lỗi tính retry, hủy/sửa assignment/consent khi đang tính, phục hồi sau deadline, revision giữ bản cũ, tính lại lượt cũ không lấy pointer lượt mới, scope site/role/admin.

Hồi quy nền hiện tại + DATA-01…05 + detector/web v2: **168 test PASS**, gồm 22 test DATA-05. Bài thử adaptive firmware/UI cũ được giữ riêng và loại khỏi tập này vì người dùng đã khôi phục luồng nền; không tuyên bố chúng đạt. Streamlit AppTest cần socket localhost: lần chạy trong sandbox bị kẹt tại Python socketpair trước khi render; đã dừng và chạy lại ngoài hạn chế socket, PASS. Không sửa web/thuật toán để né test.

Atlas thật: **5 nhóm PASS**, database cố định `signal_lab_home_test`, thiết bị TEST-D05 và hồ sơ DEMO:

1. 29 batch không được tạo kết quả hoặc final ACK.
2. Gây lỗi audit sau khi đã ghi result/pointer/ACK trong transaction: tất cả rollback, assignment activity cũng rollback.
3. Hai worker cạnh tranh chỉ một claim/kết quả; retry không trùng; final ACK có QoS1/retain=false sau lưu, query idle mới release lease.
4. Tính lại explicit profile experimental tạo revision 2 và giữ nguyên snapshot strict revision 1.
5. Raw không đổi trong xử lý; sau đó xóa đúng 30 batch **giả của device/session thử này** để mô phỏng TTL, snapshot vẫn đọc được và không tuyên bố tính lại được.

Không mở MQTT thật, không chạm raw đo thật. Đồng hồ được tiêm trong bài thử deadline; không phải benchmark realtime. Log Git bỏ qua: `iot_lab/data/data05-tests.log`, `data05-regression.log`, `data05-atlas-check.json` (thời gian chạy UTC, database và các nhóm PASS). Các bài thử firmware/luồng adaptive cũ không được dùng làm bằng chứng luồng đã khôi phục về bản nền.

Phần còn chờ: provisioning production có kiểm soát; FW HOME/manifest/ACL; UI đăng nhập/hồ sơ/tiến trình/đọc snapshot; DATA-06 quyền/sửa gán/lưu giữ; RULE-02 nếu bộ quy tắc được rà soát. DATA-05 chưa tạo AI hoặc chẩn đoán sức khỏe.
