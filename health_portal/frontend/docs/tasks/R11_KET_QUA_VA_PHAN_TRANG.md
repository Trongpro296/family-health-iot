# R11 — Kết quả gọn, nhật ký và lịch sử thành viên

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**. Đã [review trực quan](../evidence/R11/visual-review.md) trên fixture RAM.
Phụ thuộc: [R10](R10_DIEU_PHOI_DO_ESP32.md). Ước lượng: **7–10 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần kết quả gọn, nhật ký và lịch sử thành viên từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Sau đo đưa MetricCard/thời gian/chất lượng lên trước, nút đo mới/đo lại khi được phép, ghi chú và lịch sử; technical metadata thu gọn.
2. [x] Đọc family history cho toàn thành viên thay vì chỉ một visit; giữ giới hạn/truncated, bản ghi còn sau request TTL và chọn revision hợp lệ theo backend.
3. [x] Lọc ngày UTC+7, chia 5 kết quả/trang; đưa from/to/page vào URL; click mở detail ngay đầu, back giữ bộ lọc và vị trí trang.
4. [x] Khi mở result lấy assessment_id từ family history rồi tải visit và results đúng scope để có raw_available/assignment hiện hành; metadata history không đủ để tự vẽ waveform.
5. [x] Tạo JournalForm sau đo qua POST journal với expected_version, không sửa notes/input snapshot/kết quả; chặn lúc active_request_id tồn tại.
6. [x] BPM/SpO₂ chỉ hiện số theo technical_valid; nhiệt chưa ổn định hiện median/count đã lưu kèm cảnh báo; không biến thành thân nhiệt.

## Đầu ra phải có

features/results/ và journal; MemberHistory/ResultDetail/Pagination; test date/scope/TTL/notes.

## Kiểm tra và điều kiện hoàn thành

0/1/5/6/9/11 phiên đúng số trang; chọn result từ visit khác không lẫn dữ liệu; date filter không giữ chi tiết ngoài phạm vi; journal giữ nguyên metrics.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R11/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
