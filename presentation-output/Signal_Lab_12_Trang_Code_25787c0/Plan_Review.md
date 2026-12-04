# Cập nhật theo code 25787c0

Giữ nguyên phương án 12 trang đã được người dùng duyệt, font, bìa và thứ tự. Yêu cầu mới cho phép cập nhật nội dung theo code vừa pull; không xin lại phê duyệt bố cục đã có.

- Trang 1, 6, 7 giữ nguyên hình và chữ, cùng notes tương ứng.
- Trang 2 thay ảnh web và bổ sung mục tiêu lịch/nhắc.
- Trang 3 bổ sung Monitor chạy nền, trang 4 nhắc vai trò mới của còi, trang 5 nhấn mạnh nhắc không tự đo.
- Trang 8 dùng sơ đồ ba bước hiện có cho lịch/control/control_ack, giữ phân biệt command/cleared và ưu tiên SOS/ngã.
- Trang 9 cập nhật tóm tắt phiên, thông báo vượt ngưỡng hợp lệ; thuật toán không đổi.
- Trang 10 thay ảnh và giới thiệu bốn tab hiện tại.
- Trang 11 cập nhật kết quả test thực chạy lại và phạm vi giả lập.
- Trang 12 kết luận có lịch/nhắc/thông báo.

Sửa notes của các trang thay đổi, giữ notes các trang còn lại. Không thêm animation, narration, auto-advance; giữ transition nguồn. Không có trang thêm/bớt nên dùng roster identity, không cần page_plan.json mới.

Nguồn code: HealthRawDirect.ino, Reminder.h, Wearable.h, collector.py, monitoring.py, overview_state.py, web.py, dashboard_ui.py, dashboard.css; so với 1fde7f0. Hai ảnh từ nguồn Minh họa của web vừa chạy tại localhost:8523. Test: 52 unittest, 13 tích hợp MQTT và ba script giao diện riêng, kết quả trong validation.
