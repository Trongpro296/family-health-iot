# Telegram trong hồ sơ — 04/12/2026

Đưa kết nối Telegram vào chi tiết thành viên và tùy chọn khi tạo hồ sơ. Lưu hồ sơ trước, sau đó mở QR; lỗi Telegram không tạo trùng hồ sơ. Lịch nhắc vẫn cấu hình riêng.

## Kiểm tra kỹ thuật

- React: 92 kiểm thử đạt; lint và build đạt.
- Backend setup/link/scheduler/web/server: 36 kiểm thử đạt.
- Build triển khai: `4741e31c16772638`, entry `index-BBpwJnhn.js`; HTTP `/login` cổng 8600 xác nhận đúng entry.
- Bộ Telegram nhận liên kết và gửi lịch trong cùng tiến trình, dùng khóa tránh hai bộ nghe đồng thời.

## Kiểm tra trình duyệt

Toàn bộ thao tác trên fixture RAM: tạo hồ sơ có chọn Telegram, QR sau lưu, mô phỏng xác nhận, gửi thử, ngắt kết nối. Không gửi tin thật hoặc đổi liên kết thật.

- [Kết quả kiểm tra](telegram-browser-review.json): không có lỗi console; viewport/scrollWidth đều 390px.
- [Desktop](telegram-profile-desktop.jpg)
- [Mobile](telegram-profile-mobile.jpg)
- [Backend tests](telegram-backend-tests.log)
- [React tests](telegram-web-tests.log)
- [Build](telegram-web-build.log)

Giới hạn: chưa cài tự khởi động cùng Windows; máy và `run_telegram.bat` cần chạy để nhận liên kết/gửi nhắc. QR trên ảnh minh họa không phải liên kết bot thật.
