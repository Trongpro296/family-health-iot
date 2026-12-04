# Hợp đồng API hiện có — React gia đình v2

Nguồn kiểm tra: `health_portal/server.py` ngày 02/12/2026. Các bảng là hợp đồng hiện hành cần đối chiếu lại ở R01, không phải đề xuất API mới. R01 đối chiếu lại nguồn trước triển khai; không dùng API của Infinity.

## Session

| Method / path | Dữ liệu | Trả về chính |
|---|---|---|
| GET /api/bootstrap | Không | login_ready, name, control_enabled |
| POST /api/login | login, password | context, csrf, demo, control_enabled + cookie |
| POST /api/demo | JSON {} | Như login, fixture RAM riêng cookie |
| GET /api/session | Cookie | context, csrf, demo, control_enabled |
| POST /api/logout | JSON {}, CSRF | ok + xóa cookie |

Cookie hiện tại `antam_sid`, HttpOnly, SameSite=Strict, Path=/api. Mọi mutation đã đăng nhập gửi JSON và `X-CSRF-Token`; bootstrap/login/demo theo handler riêng. Không cần và không thể đọc cookie HttpOnly bằng JS. Khi login mới phải hủy cache của phiên trước.

## API nền: hồ sơ, intake, thiết bị và kết quả

| Method / path | Query/body tối thiểu hoặc lưu ý | Response wrapper |
|---|---|---|
| GET /api/patients | query=tên hoặc pat_…; danh sách hiện giới hạn 50 | patients |
| POST /api/patients | display_name, birth, consent_granted, operation_id | patient |
| GET /api/patients/:id | Xác minh quyền | patient |
| PATCH /api/patients/:id | expected_version, display_name, birth, consent_granted | patient |
| GET /api/visits | patient_id | visits |
| POST /api/visits | patient_id, expected_patient_version, confirmed=true, reason, operation_id; onset/notes/answers nếu có | visit, evaluation |
| GET /api/visits/:id | — | visit, evaluation |
| PATCH /api/visits/:id | expected_version, operation_id nếu dùng; reason/onset/notes/answers | visit, evaluation |
| POST /api/visits/:id/submit | expected_version, operation_id | visit, evaluation |
| POST /api/visits/:id/cancel | expected_version, backend chặn active request | visit, evaluation |
| GET /api/questionnaire | version=respiratory-intake-draft-v1 | questionnaire |
| GET /api/devices | assessment_id khi đang mở lượt | devices, control_enabled |
| POST /api/devices/:id/probe | JSON {} | query.command_id, state, not_after |
| GET /api/measurements | assessment_id | requests |
| POST /api/measurements | assessment_id, device_id, operation_id | request |
| GET /api/measurements/:id | — | request |
| POST /api/measurements/:id/cancel | JSON {} | request |
| GET /api/results | assessment_id | results |
| GET /api/results/:id/waveform | Quyền, SHA/manifest và raw còn đủ | waveform |
| POST /api/demo/device/simulate | action, request_id nếu cần; chỉ demo | Đối chiếu handler/demo fixture |

Không có HTTP GET `/api/results/:id` thông tin chi tiết riêng, dashboard aggregate toàn site hoặc server paging total cho lịch sử. Có GET family cho overview có giới hạn và family history cho cả thành viên. Tránh dựng client theo API Infinity như `/api/user/list`.

## API gia đình đã triển khai

| Method / path | Request | Response/chú ý |
|---|---|---|
| POST /api/visits/routine | patient_id, expected_patient_version, confirmed=true, operation_id; reason/answers/notes tùy chọn | visit, evaluation; family-routine-v1, tạo và strict submit; không phát START |
| GET /api/family | Không | members, limit=100, server_time; member gồm last_measurement_at/family_reminder nếu có |
| GET /api/family/:patient/history | Không | patient_id, visits, results, truncated, limit_visits=100, limit_results=500, server_time |
| POST /api/family/:patient/preferences | expected_version, reminder {enabled:boolean,time:HH:MM,weekdays:[0..6]} | patient mới/version; 0=T2…6=CN, ít nhất một ngày, không trùng |
| POST /api/family/:patient/reminder-action | action=snooze hoặc done | patient; snoozed_until +15 phút hoặc acknowledged_date UTC+7 |
| POST /api/visits/:visit/journal | expected_version, entry {time_of_day,activity,note} | visit; chặn active_request_id, không sửa immutable result/input |
| POST /api/family/:patient/export | confirmed_patient_id đúng patient trong URL | export JSON antam-family-history-v1; dữ liệu snapshot có audit, notice/truncated |
| POST /api/family/:patient/privacy-request | expected_version | patient.family_privacy_request.state=requested; hồ sơ còn active, chưa xóa |
| POST /api/family/:patient/approve-deletion | confirmed_patient_id, expected_version | admin, có request xóa, không còn request đo chưa finalized; job_id/state/lifecycle_enabled |
| GET /api/deletions/:job | Không | admin: job + lifecycle_enabled; không lộ claim token |

Routine answers cho phép time_of_day (morning/afternoon/evening), activity_context (resting/after_activity/other), self_note; đều tùy chọn. Intake hô hấp vẫn theo schema cũ, không trộn câu hỏi hai phiên bản. Journal dùng time_of_day=''/morning/afternoon/evening, activity=''/resting/after_activity/other, note tối đa 1000 ký tự theo validation server. Preferences dùng time cố định UTC+7, delivery=website_open; không có API push/background START.

History là metadata đã kiểm tra assignment và chọn revision hiện hành theo request; không có raw_available đã xác minh như list results của visit. Để mở detail/waveform cần tải đúng visit và `/api/results?assessment_id=…`. Request TTL không có nghĩa kết quả đã bị xóa. Trend không dùng số technical_valid=false để nối đường; median nhiệt chưa ổn định chỉ hiển thị ở thẻ/chi tiết.

Quyền xóa cần admin; AccessDenied tại HTTP boundary hiện có thể trả 401 và xóa cookie, không mặc định mọi lỗi quyền đều là 403. CSRF/Origin sai là 403. UI vẫn ẩn nút admin cho operator, backend giữ quyền quyết định. Không tự bật lifecycle khi nhận pending; chỉ done mới là đã hoàn tất.

## Idempotency và lỗi

Một ý định tạo/submit/đo giữ một operation_id kiểu `op_` + UUID không dấu gạch. Retry do chưa rõ kết quả giữ ID, thao tác đo lại chủ ý mới tạo ID mới. expected_version là integer; 409 là xung đột cần reload/đối chiếu, không ghi đè mù. 401 xóa session UI; 403 báo thiếu quyền; network timeout giữ form và trạng thái chưa xác minh. Không đổi cancel_requested thành cancelled trước backend.

## Kết quả và waveform

Giá trị nhận chính thức trong metrics.*.value và technical_valid. Nhiệt chưa ổn định được hiển thị từ quality.temperature.object.value/count, có nhãn; giữ nguyên outcome/missing/rejection_reasons. Waveform có result_id từ context gọi, session_id, count, sample_rate_hz, ir/red, filtered, temperatures. Kiểm tra shape bằng fixture từ endpoint thực tế khi triển khai; không nhúng dữ liệu raw/hồ sơ thật vào mock commit.

## Môi trường React dev

Bảng trên là contract production hiện có; fixture RAM phải phản chiếu cùng shape nhưng cookie dev riêng và login thật tắt. Chưa có fixture đó trước R04. Xem [kiến trúc](03_KIEN_TRUC.md) về proxy Host/Origin và không dùng 8600 làm backend E2E mặc định.
