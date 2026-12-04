# R19 — Lịch nhắc đo theo từng thành viên

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**. Đã [review trực quan](../evidence/R19/visual-review.md) desktop/mobile.
Phụ thuộc: [R08](R08_HO_SO_NGUOI_DEN.md), [R05](R05_API_SESSION_VA_CACHE.md), [R06](R06_KHUNG_TRANG_VA_COMPONENT.md). Ước lượng: **4–6 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần lịch nhắc đo theo từng thành viên từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Tạo RemindersPage chọn đúng member và dùng dữ liệu family_reminder đã lưu, không tạo lịch mặc định bật sẵn.
2. [x] Form enabled, giờ HH:MM, ngày T2–CN, timezone UTC+7; lưu qua preferences với expected_version và invalidate profile đúng.
3. [x] Due reminder dùng server_time offset, ngày trong tuần/thời điểm địa phương, snoozed_until, acknowledged_date và last_measurement_at.
4. [x] Banner nhẹ nhàng có mở đo/để sau 15 phút/bỏ hôm nay; thao tác mở chỉ vào màn hình đo, không START ngầm.
5. [x] Hiển thị rõ chỉ nhắc khi đang đăng nhập/mở web; reload khôi phục từ server, không tạo Codex automation/push/còi hoặc persist PHI localStorage.
6. [x] Kiểm thử đổi ngày UTC+7, đủ ngày/ngoài ngày, disable/snooze/đã đo hôm nay, version conflict và đổi người khi save trả muộn.

## Đầu ra phải có

features/reminders/, useReminderClock, ReminderBanner và test thời gian.

## Kiểm tra và điều kiện hoàn thành

Mỗi thành viên có lịch riêng, bật/tắt/hoãn hoạt động; đóng trang không được quảng cáo vẫn nhắc, timer không kéo dài idle session.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R19/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
