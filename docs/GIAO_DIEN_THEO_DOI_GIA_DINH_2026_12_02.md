# An Tâm — giao diện theo dõi sức khỏe gia đình

Theo yêu cầu ngày 02/12/2026, sửa **website hiện có** tại localhost:8600 để người dùng xem thử phạm vi gia đình trước khi triển khai React.

## Đã thay đổi

- Nhận diện, tiêu đề, đăng nhập và footer thành “Theo dõi sức khỏe gia đình”.
- Trang tổng quan có thông điệp theo dõi người thân, nút chọn/thêm thành viên, thẻ số hồ sơ hiện có và số lần theo dõi của người đang chọn; không thống kê số giả.
- Menu “Thành viên gia đình”, “Lần theo dõi”, “Kết quả & lịch sử”, “Thiết bị”. Các form/dialog, hướng dẫn và thông báo dùng cùng cách gọi.
- Trình bày bảng hỏi là thông tin tự ghi nhận, không hiển thị panel `demo_attention_flags` trên màn hình review. Giữ kiểm tra câu bắt buộc, nhánh ẩn, lưu nháp, version và idempotency.
- Ghi rõ giá trị ước tính và nhiệt độ bề mặt; không chẩn đoán/kê thuốc. Giữ cảnh báo chất lượng, giá trị thiếu và trung vị nhiệt chưa ổn định.

## Giới hạn của thay đổi

Đây là thay đổi frontend HTML/CSS/JavaScript; chưa triển khai React, chưa tạo schema hộ gia đình, quan hệ cha/mẹ/con hoặc tài khoản chia sẻ mới. Site/phân quyền/credential/DB/firmware/collector không thay đổi. Hồ sơ cũ vẫn hiển thị theo quyền đã có; không tự đổi tên, xóa hoặc gán quan hệ cho các hồ sơ này. Bảng hỏi hiện hành vẫn cần hoàn thành để xác nhận lần theo dõi; muốn rút thành ghi chú tùy chọn cần thay đổi hợp đồng backend riêng.

## Kiểm tra

- Node syntax và frontend behavioral suite: PASS; gồm đổi copy gia đình, không trình bày demo triage, escape tên thành viên, đo/lịch sử/phân trang/waveform có sẵn.
- Kiểm tra trực quan trên in-app browser với **phiên minh họa RAM**, trang đăng nhập, tổng quan và thành viên; viewport mặc định và 390×844. Màn hình di động không tràn ngang; menu mở và chuyển trang hoạt động. Đã reset viewport sau kiểm tra.
- Không tạo yêu cầu đo thật, không sửa hồ sơ Atlas và không restart dịch vụ trong lượt đổi giao diện.
- Portal HTTP regression (`health_portal/test_server.py`, loopback + mongomock): **12/12 PASS**, 15,539 giây.

Xem tại `http://127.0.0.1:8600/`; Ctrl+F5 để nhận giao diện mới. Không cần nạp lại ESP32. Tab minh họa đã được mở để người dùng xem tổng quan gia đình, dữ liệu ở đó là giả.
