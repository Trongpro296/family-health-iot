# R10 — Màn hình đo tập trung và điều phối ESP32

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**. Đã [review trực quan](../evidence/R10/visual-review.md) trên fixture RAM; phần cứng thật thuộc R16/R18.
Phụ thuộc: [R09](R09_LUOT_VA_BANG_HOI.md), [R05](R05_API_SESSION_VA_CACHE.md). Ước lượng: **8–12 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần màn hình đo tập trung và điều phối esp32 từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Đọc readiness/mode/clock/stale/busy/control_enabled; trước START tự probe và đợi đúng command_id mới phản hồi.
2. [x] Tạo request từ event người dùng, giữ operation_id; không từ mount/effect/refetch, chặn bấm lặp.
3. [x] Tạo MeasurementCoach theo pha: cố định tay → GPIO33 → tiếp xúc → giữ yên → được nhấc tay → chờ lưu; không giả đếm ngược nếu firmware chưa cung cấp tiến độ.
4. [x] Màn hình tập trung đặt hướng dẫn/progress/hủy lên trước; thông số thiết bị, request/session và lịch sử thử nằm trong phần mở rộng.
5. [x] Poll khoảng 3s chỉ khi có active request/probe, dừng khi terminal/logout/unmount; refresh khôi phục đúng request và phase.
6. [x] Phân biệt cancel_requested/cancelled, lỗi/gián đoạn/retry; demo RAM đi qua pipeline; không tự sửa hoặc nạp firmware trong nhiệm vụ chuyển UI.

## Đầu ra phải có

features/measurements/, MeasurementCoach/Focus/Progress và useMeasurementPolling.

## Kiểm tra và điều kiện hoàn thành

START duy nhất, query cũ không đủ để bắt đầu, busy bị chặn; hủy chưa ACK không báo thành công; thiết bị thật chỉ kiểm chứng ở R16/R18.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R10/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
