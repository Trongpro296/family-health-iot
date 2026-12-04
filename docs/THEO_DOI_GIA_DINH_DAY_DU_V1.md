# Theo dõi sức khỏe gia đình — triển khai đầy đủ v1

Ngày: 02/12/2026. Áp dụng cho website HTML/CSS/JS đang dùng tại localhost:8600, chưa phải triển khai React.

## Tám nhóm thay đổi

1. **Chọn thành viên từ tổng quan:** thẻ tên/năm sinh/lần đo hoàn tất gần nhất, chọn để mở theo dõi. Luôn có dải “Đang theo dõi” kèm mã hồ sơ. Không bịa ảnh, quan hệ hoặc chỉ số cho thành viên.
2. **Hai cách theo dõi:** Đo định kỳ là mặc định, chỉ xác nhận đúng người; hoàn cảnh/ghi chú tùy chọn. Nhánh Ghi nhận tình trạng giữ schema hô hấp hiện có cho ai muốn điền. Không sửa các lượt cũ hoặc điền sẵn câu trả lời Có/Không thay người dùng.
3. **Màn hình đo tập trung:** hướng dẫn theo pha thực tế, giữ yên/bấm nút/được nhấc tay, tiến trình và nút hủy rõ ràng. Chi tiết thiết bị và mã kỹ thuật nằm trong phần mở rộng. Không giả đếm ngược khi firmware không cung cấp số mẫu tiến độ.
4. **Kết quả gọn:** các thẻ chỉ số, chất lượng kỹ thuật, đo mới/đo lại khi backend cho phép, ghi chú và lịch sử. Đồ thị vẫn có tại trang sau đo và lịch sử, mặc định thu gọn, chỉ tải waveform khi mở.
5. **Nhật ký sau đo:** buổi sáng/chiều/tối, nghỉ/sau vận động/khác và cảm nhận. Lưu riêng `assessments.family_journal`, có version/audit, không sửa kết quả hoặc input snapshot của phân tích; chặn sửa khi còn active_request_id.
6. **Lịch sử theo thành viên:** lọc ngày UTC+7, 5 kết quả/trang trên các lần theo dõi; chọn phiên khác lần theo dõi vẫn tải đúng visit/result. Biểu đồ ngày cho từng chỉ số chỉ nối giá trị technical_valid, ngắt tại phiên thiếu chất lượng. Nhiệt trung vị chưa ổn định vẫn xem được trong chi tiết. Giới hạn trả về là 100 lượt / 500 kết quả gần nhất, có cờ truncated và hiển thị giới hạn khi chạm ngưỡng. Mỗi request chọn revision mới nhất còn được assignment hiện hành cho phép; kết quả không mất chỉ vì request hết TTL.
7. **Nhắc đo:** lưu giờ/ngày theo thành viên ở `patients.family_reminder`, UTC+7. Chỉ hiện khi trang đang mở và có phiên đăng nhập, không push khi đóng trang, không MQTT/còi/START tự động. Có để sau 15 phút, bỏ nhắc hôm nay, tắt lịch; hôm nay đã có lần đo hoàn tất thì ẩn nhắc. Timer kiểm tra ở browser, không liên tục gọi API để kéo dài thời hạn phiên khi người dùng không thao tác.
8. **Giải thích và quản lý dữ liệu:** trang Hiểu kết quả giải thích đơn vị, chất lượng và giới hạn. Trang Dữ liệu & quyền nói rõ operator/admin cùng site có thể xem, chưa có phân quyền từng thành viên. Xuất JSON có xác nhận và audit; dữ liệu được đọc trong transaction cùng guard hồ sơ. Yêu cầu xóa được lưu trước, admin phê duyệt thành job chờ xóa, có kiểm tra trạng thái; không báo đã xóa khi chưa done.

## Backend và hợp đồng mới

Biểu mẫu đóng băng mới: `contracts/questionnaire-v1/family-routine-v1.json`. `evaluate_intake()` không áp phạm vi quy tắc hô hấp/người trưởng thành cho phiên bản routine này; vẫn trả clinical_conclusion=None. Các schema hô hấp cũ không đổi.

`FamilyTracking` dùng patients/assessments/results/assignments/audit hiện có, theo actor/site và quyền HealthAPI. Không gọi setup, cấp quyền hoặc tạo collection mới trong request. App URI hiện có đã có quyền find/update/insert cần dùng cho các collection đó.

| Endpoint | Hành vi |
|---|---|
| POST /api/visits/routine | Create + strict submit idempotent, không tự tạo measurement_request |
| GET /api/family | Tối đa 100 hồ sơ hoạt động + lần hoàn tất gần nhất |
| GET /api/family/:patient/history | Lịch sử được kiểm tra assignment, không tải tất cả raw để vẽ xu hướng |
| POST /api/family/:patient/preferences | Lưu lịch nhắc có expected_version |
| POST /api/family/:patient/reminder-action | snooze 15 phút hoặc done trong ngày |
| POST /api/visits/:visit/journal | Lưu nhật ký riêng, chặn active request, expected_version |
| POST /api/family/:patient/export | Xuất JSON sau xác nhận đúng patient_id, có audit |
| POST /api/family/:patient/privacy-request | Ghi yêu cầu xóa, không xóa/ẩn hồ sơ ngay |
| POST /api/family/:patient/approve-deletion | Admin phê duyệt, không còn request chưa finalized |
| GET /api/deletions/:job | Trạng thái job và cờ lifecycle, chỉ admin |

Giữ CSRF, cookie HttpOnly, site scope, version conflict và operation_id. Retry đo định kỳ giữ cùng operation_id, kể cả lỗi tải lại giao diện sau khi backend đã tạo thành công. Không đổi firmware hoặc bật tự động purge; `HEALTH_LIFECYCLE_ENABLED` vẫn theo cấu hình đang có. Lịch nhắc không thêm service/công cụ lịch chạy nền của Codex.

## Kiểm chứng

- Node syntax và frontend behavioral suite PASS. Có kiểm tra retry routine không tạo ý định mới, giờ UTC+7/ngày trong tuần, snooze/ack/đã đo hôm nay, lọc ngày và khoảng thiếu dữ liệu, phân trang, đổi người/phiên, hiển thị nhiệt chưa ổn định và escape tên thành viên.
- Portal HTTP/mongomock **16/16 PASS**, lần cuối 24,085 giây. Có đo định kỳ trống câu hỏi, schema key lạ, idempotency, version conflict, journal khi đang đo, lịch nhắc, xuất đúng người, history sau request TTL, cross-site, CSRF/revocation và quyền admin phê duyệt xóa. Dữ liệu xóa thử chỉ ở RAM.
- Hồi quy DATA-06 **236/236 PASS**, 77,568 giây, log local `iot_lab/data/family-full-regression.log`. Không chạy lại biên dịch firmware vì không đổi firmware.
- Browser trên server thử 8601 bằng demo RAM: chọn thẻ thành viên, routine không bảng hỏi, START mô phỏng, complete, lưu nhật ký, lịch sử/trend, mở 4 waveform, lưu lịch nhắc, giải thích và quyền; tải JSON thành công và đọc lại xác nhận format + 1 result + journal.
- Visual ở viewport mặc định và 390×844; không tràn ngang trang, menu điện thoại chuyển được. Đã reset viewport, đóng tab/server thử sau kiểm tra.
- Trước cập nhật server thật: Atlas cho thấy active_requests=0, owned_leases=0. Chỉ restart server 8600, giữ collector; PID launcher mới 16316 ghi ở metadata runtime. Bootstrap sau cập nhật HTTP 200, login_ready=true, control_enabled=true, stderr trống.
- Không tạo lần đo thật, sửa hồ sơ thật, gửi lịch nhắc thật hay yêu cầu xóa thật trong lượt kiểm chứng. Chưa kiểm chứng thao tác vật lý ESP32 cho luồng mới; pipeline đo/firmware giữ nguyên.

## Dùng ngay

Mở `http://127.0.0.1:8600/`, Ctrl+F5 và đăng nhập lại vì server đã restart. Chọn thành viên → Đo định kỳ → xác nhận đúng người → Chuẩn bị đo → Bắt đầu yêu cầu → cố định tay và bấm GPIO33 khi thiết bị yêu cầu. Muốn tiếp tục lần cũ, dùng danh sách “Tiếp tục hoặc xem lần theo dõi đã có”.

Lịch nhắc: chọn thành viên rồi mở Lịch nhắc đo. Lịch sử: chọn thành viên, mở Kết quả & lịch sử, lọc ngày/chọn phiên. Muốn xem waveform, mở “Xem biểu đồ tín hiệu & nhiệt độ”. Không cần cài lại thư viện hoặc nạp lại ESP32.
