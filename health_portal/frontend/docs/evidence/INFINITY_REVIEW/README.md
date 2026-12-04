# Bản duyệt An Tâm theo INFINITY — 03/12/2026

Trạng thái: **APPROVED — người dùng đã duyệt ngày 03/12/2026**. Đây là yêu cầu bổ sung thiết kế,
không đánh dấu hoàn tất nghiệp vụ R05–R20.

## Đã áp dụng

Đọc App/SideBar/Navbar/Dashboard/Users và index.css của INIFINITY admin, cùng index.css
frontend. Chuyển hệ màu đen/trắng/xám, sidebar có viền, header ngang, thẻ bo nhỏ,
bốn ô thống kê, bảng, biểu đồ và phân trang sang nội dung An Tâm.
Outfit/Roboto được đóng gói bằng @fontsource và tự phục vụ cùng ứng dụng.

Có thể bấm tám mục, chọn thành viên mẫu, tìm bảng, xem phiên khác, mở biểu đồ,
thay giờ/lịch nhắc, mở hộp thoại thêm hồ sơ và yêu cầu xóa mẫu. Các thao tác nghiệp vụ
chỉ xem trước. Không kết nối dữ liệu thật hoặc phát lệnh ESP32. Hộp thoại tài khoản
vẫn mở/thoát được phiên API RAM bằng cookie `antam_dev_sid`.

## Kiểm tra

- `npm run lint`: PASS.
- `npm run test -- --run`: 2/2 PASS sau cập nhật vị trí mở hộp thoại tài khoản;
  test vẫn xác nhận CSRF khi logout.
- `npm run build`: PASS sau thay đổi cuối.
- Trình duyệt: mở đủ tám mục desktop; tổng quan/lịch sử 390px không tràn ngang gốc
  trang ở các trạng thái ghi trong [browser-review.json](browser-review.json).
- UI: menu mobile, chuyển mục, mở demo qua API, logout, Escape đóng dialog.
  Không ghi nhận console error. Không thay thế kiểm thử đầy đủ R16.

## Ảnh

| Màn hình | Desktop | Điện thoại |
|---|---|---|
| Tổng quan | [Ảnh](overview-desktop.jpg) | [Ảnh](overview-mobile.jpg) |
| Thành viên | [Ảnh](members-desktop.jpg) | — |
| Lần theo dõi | [Ảnh](tracking-desktop.jpg) | [Ảnh](tracking-mobile.jpg) |
| Kết quả & lịch sử | [Ảnh](history-desktop.jpg) | [Ảnh](history-mobile.jpg) |
| Thiết bị | [Ảnh](devices-desktop.jpg) | — |
| Lịch nhắc | [Ảnh](reminders-desktop.jpg) | — |
| Hiểu kết quả | [Ảnh](help-desktop.jpg) | — |
| Dữ liệu & quyền | [Ảnh](privacy-desktop.jpg) | — |

## Chạy và phạm vi

Bản duyệt `http://127.0.0.1:5175/`, fixture RAM `127.0.0.1:8601` đã giữ chạy để người dùng
xem. Lệnh mở như README frontend. Website thật 8600 không được chỉnh sửa.
Số liệu, tên và mã ngắn trong prototype là minh họa; dashboard chưa dùng hồ sơ API.
ID/schema, lưu, điều khiển, quyền, cache và routing vẫn phải triển khai theo R05–R20.

## Quyết định duyệt

Người dùng xác nhận: “được rồi tôi duyệt bản này”. INFINITY v3 là hướng thiết kế chính thức để triển khai các bước React tiếp theo. Việc duyệt áp dụng cho giao diện; các chức năng dùng dữ liệu mẫu chưa được nghiệm thu nghiệp vụ hoặc chuyển sang production.
