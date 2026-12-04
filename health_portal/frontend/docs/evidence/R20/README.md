# R20 — Hiểu kết quả, xuất lịch sử và quản lý dữ liệu

Ngày 03/12/2026. Trạng thái: **DONE trong phạm vi R20**.

## Đã triển khai

- `src/features/help/HelpPage.jsx`: trang công khai `/help` giải thích BPM, SpO₂ chưa hiệu chuẩn, nhiệt độ bề mặt, dấu —, trung vị chưa ổn định, cách cố định tay/GPIO33 và giới hạn nguyên mẫu. Không thêm chẩn đoán, ngưỡng điều trị hoặc kê thuốc.
- `src/features/privacy/PrivacyPage.jsx`: thay placeholder `/privacy`, chọn đúng tên/năm sinh/mã HS; nói rõ operator/admin cùng site xem hồ sơ, chưa có quyền riêng từng thành viên hoặc chia sẻ công khai.
- Xuất JSON: dialog bắt buộc đối chiếu hồ sơ; gọi API `family/:id/export` với `confirmed_patient_id`. `exportHistory.js` kiểm tra chéo `patient_id` và `member._id` rồi tạo Blob/tải xuống tại chỗ, giữ nguyên payload/notice/truncated/limits. Tệp có thể gồm cả kết quả thiếu chỉ số bị ẩn trên lịch sử. Không gửi sang dịch vụ ngoài, không hứa thu hồi bản tải về.
- Gửi privacy-request dùng expected_version, khóa bấm lặp trong lúc xử lý; khi đã requested không có nút gửi thêm. Backend hiện có trả cùng yêu cầu nếu retry sau commit, không tạo job xóa ở bước operator.
- Chỉ admin thấy approve; yêu cầu phải tồn tại, kiểm tra active_request_id và trạng thái tải trước khi mở. Dialog cần checkbox đúng người và nhập đúng mã HS. Backend vẫn là nơi kiểm tra quyền/phạm vi/active request/version tại thời điểm commit.
- `DeletionStatus.jsx`: chuyển về `/privacy?job=del_...` sau phê duyệt, GET theo query key session/site/job; F5 khôi phục mà không phát approve. Hiện pending/running/retry/blocked/waiting_reconciliation/done đúng contract backend (`done`, không dùng `completed` của measurement). Chỉ xác nhận hoàn tất khi state=done; hiển thị lifecycle_enabled=false riêng, không tự bật bộ xử lý.
- Đổi thành viên hoặc phiên unmount form, không dùng response xuất cũ để tải nhầm tệp. Cập nhật cache patient/scope khi có yêu cầu/phê duyệt. Job status không bị phụ thuộc vào việc hồ sơ đã bị loại khỏi danh sách active sau phê duyệt.
- Tích hợp vào InfinityPreview, giữ thiết kế Roboto Slab; không thay backend/firmware/cấu hình Atlas/MQTT/8600.

## Kiểm tra kỹ thuật

- `npm run test -- --run`: **13 file / 66 test PASS**, 5.83s.
- `npm run lint`: **PASS**.
- `npm run build`: **PASS**, `index-DojsKvmA.js`, 510.05kB (gzip 151.44kB). Có cảnh báo chunk >500kB; ghi nhận tách bundle cho R15, không tăng ngưỡng cảnh báo.
- Python `unittest discover -s health_portal -p "test_*.py" -q`: **24/24 PASS**, 23.133s. Lần chạy sandbox bị WinError 10013 khi mở socket loopback; đã chạy lại với quyền socket phù hợp, vẫn dùng DB mongomock cô lập. Không truy cập Atlas.
- `git diff --check -- health_portal/frontend`: PASS.

### Các ca React mới (privacy.test.jsx)

7 test phủ giải thích chỉ số, xác nhận xuất/Blob/payload sai hồ sơ/truncated, operator gửi yêu cầu không thấy approve, admin bị chặn khi còn đo và cần mã xác nhận/version, lifecycle tắt/pending→done, 409 + refresh, phản hồi xuất trả muộn khi đổi người, tích hợp admin với URL job và F5 không approve lần hai. Test R07 được cập nhật chờ dữ liệu family tải xong trước khi bấm nút.

## Review trực quan IAB

Môi trường `127.0.0.1:5175 → 8601`, demo RAM riêng, operator. Kiểm tra desktop 1440×900 và mobile 390×844:

- `/help` mở trước đăng nhập, nội dung đủ và không hiển thị dữ liệu thành viên.
- `/privacy` trước đăng nhập chuyển về login; mở demo trở lại đúng trang. Operator không thấy phần phê duyệt admin.
- Dialog xuất hiện đúng tên, mã HS; nút tải khóa khi chưa checkbox. Sau xác nhận trình duyệt phát sự kiện download thực tế; dialog đóng, hiện notice máy chủ và trạng thái không truncated.
- Gửi yêu cầu xóa trên hồ sơ demo Mai: version 1→2, hiện “Đã yêu cầu · Chờ admin”, không báo đã xóa. F5 giữ đúng trạng thái, hồ sơ vẫn còn. Đổi sang An (1998) vẫn chưa có yêu cầu, không lẫn dữ liệu.
- Mobile dialog và form không tràn ngang (`clientWidth = scrollWidth = 375px` sau trừ scrollbar). Đăng xuất kết thúc phiên demo; giữ nguyên dev server.

Ảnh: [Help desktop](help-desktop.jpg), [Help mobile](help-mobile.jpg), [Privacy operator desktop](privacy-operator-desktop.jpg), [Xác nhận yêu cầu mobile](request-confirm-mobile.jpg), [Hồ sơ sau yêu cầu mobile](requested-mobile.jpg).

## Giới hạn đã xác định

Nhánh admin được kiểm chứng qua React integration tests và HTTP backend fixture; không đổi vai trò phiên demo của người dùng để chạy purge thật trên trình duyệt. Không bật HEALTH_LIFECYCLE_ENABLED, không xóa hồ sơ thật, không kiểm thử thu hồi file đã tải (ứng dụng không có khả năng đó). Thao tác vận hành/xóa thật và build production thuộc R16–R18. Giới hạn này không chặn hoàn thành phần chuyển giao diện R20.
