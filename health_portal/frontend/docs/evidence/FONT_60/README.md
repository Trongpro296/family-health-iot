# So sánh bộ 60 font của người dùng

Ngày: 03/12/2026.

**Ghi chú dọn 04/12/2026:** ứng dụng đã chốt Roboto Slab local trong `src/assets/`. Bộ thử `public/font-review` và bản sao build đã được xóa vì không còn dùng. URL thử và lệnh kiểm tra bên dưới là bằng chứng lịch sử, không còn là trang được phục vụ. Giữ ảnh lựa chọn font; ZIP gốc trong Downloads không bị sửa/xóa.

Nguồn: `C:/Users/Admin/Downloads/vfe-font-yeu-thich-60.zip`.

## Kết quả

- Tạo trang thử riêng tại `http://127.0.0.1:5175/font-review/index.html`, có danh sách 60 họ font, mẫu An Tâm và cỡ chữ 14/16/18 px.
- Các font được đọc từ ZIP và phục vụ tại chỗ, không cài vào Windows. Giữ kèm các tệp giấy phép trong thư mục font.
- Kiểm tra cmap của mặt chữ được chọn: cả 60 có các ký tự Đ/đ, Ă/ă, Â/â, Ê/ê, Ô/ô, Ơ/ơ, Ư/ư và U+1EA0–U+1EF9. Kiểm tra này xác nhận độ phủ ký tự, không thay thế rà soát hình dạng và khoảng cách chữ.
- Đã xem mẫu desktop của Rethink Sans VN, Decalotype VN và Roboto Condensed. Ưu tiên Rethink Sans VN cho giao diện; Decalotype VN là lựa chọn có cá tính hơn; Roboto Condensed phù hợp bảng cần tiết kiệm chiều ngang.
- Kiểm tra viewport di động 390px: chiều rộng nội dung và chiều rộng cuộn đều 375px (phần còn lại là scrollbar), không tràn ngang.
- Ảnh desktop: `rethink.jpg`, `decalotype.jpg`, `roboto-condensed.jpg`. Ảnh mobile: `rethink-mobile.jpg`.
- Trang chỉ dùng dữ liệu minh họa, không gửi lệnh đo hay kết nối dữ liệu thật. Font ứng dụng vẫn là Be Vietnam Pro, chưa đổi theo mẫu thử.

## Kiểm tra

- `node --check public/font-review/review.js`: PASS.
- Các thao tác chọn font trên trình duyệt cập nhật đúng mẫu chữ.
