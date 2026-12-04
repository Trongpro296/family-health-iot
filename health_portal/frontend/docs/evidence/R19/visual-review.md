# R19 — Review trực quan ngày 03/12/2026

Kết luận: **DONE trong phạm vi R19**. Môi trường IAB, fixture RAM `5175 → 8601`, cookie demo riêng; không truy cập 8600, Atlas, MQTT hay firmware.

## Kiểm tra trên giao diện

- Ban đầu cả Trần Ngọc Mai và Nguyễn Minh An (1998) chưa bật nhắc. Không tự bật khi reminder chưa cấu hình; form gợi ý 08:00 nhưng enabled=false.
- Bật nhắc 08:00 cho Mai, toàn bộ ngày: lưu tăng version 1→2; banner đến giờ hiển thị đúng tên, HS và UTC+7.
- Bấm Mở đo: điều hướng đúng `/members/:id/tracking`; danh sách lượt vẫn 0, không tạo lượt hay START ngầm.
- Để sau 15 phút: banner biến mất; hồ sơ tăng version 3, trạng thái tạm hoãn. F5 giữ lịch đã bật và không hiện lại banner ngay.
- Đổi sang An (1998): lịch vẫn chưa bật; không lấy cấu hình của Mai. Bật nhưng bỏ hết ngày rồi lưu: chặn với thông báo chọn ít nhất một ngày.
- Chọn T5 (ngày kiểm tra là thứ Năm), lưu lịch 08:00: banner xuất hiện đúng cho An. Bỏ nhắc hôm nay: banner biến mất, trạng thái “Đã chọn Bỏ nhắc hôm nay”; F5 giữ trạng thái.
- Sửa giờ 08:00→09:00 bằng phím ArrowUp trên native time control, lưu thành công, tóm tắt và form cập nhật đúng. Thay lịch là một cấu hình mới nên trạng thái nhắc được tính lại theo máy chủ.
- Desktop 1440×900, mobile 390×844: các nút banner xuống dòng, checkbox ngày chọn được, form không tràn ngang (`clientWidth = scrollWidth = 375px` sau trừ scrollbar).
- Tắt lịch ở cả hai hồ sơ thử và đăng xuất khi kết thúc; không tạo yêu cầu đo hoặc thông báo bên ngoài.

## Minh chứng

- [Banner đến giờ desktop](reminder-due-desktop.jpg)
- [Banner đến giờ mobile](reminder-due-mobile.jpg)
- [Form sửa giờ mobile](reminder-form-mobile.jpg)

## Kiểm thử chạy mới

- Lint và build: **PASS**.
- Chạy test cùng lúc lint/build: **58/59**, một benchmark trend R12 đo 157.17ms so với ngưỡng 150ms.
- Chạy lại toàn bộ test độc lập sau khi lint/build kết thúc: **12 file / 59 test PASS**, 5.65s. Không nới ngưỡng hoặc sửa test để bỏ qua lỗi; ghi nhận benchmark nhạy với tải máy.
- useReminderClock được đọc lại: timer 60s chỉ cập nhật Date.now trong RAM, không gọi API. Các ca đổi ngày UTC+7, đo trong ngày, snooze hết hạn, 409 và response save trả muộn được test tại reminders.test.jsx; không chờ thực tế 15 phút hoặc thay đồng hồ máy để giả lập trong review này.

Không phát hiện lỗi chức năng cần sửa ở R19. Đây là lịch nhắc mềm khi đăng nhập/mở web, không phải push nền hay còi ESP32.
