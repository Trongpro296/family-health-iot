# R09 — Đo định kỳ và ghi nhận tình trạng tách biệt

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**. Review trực quan và sửa lỗi: [minh chứng](../evidence/R09/visual-review.md).
Phụ thuộc: [R08](R08_HO_SO_NGUOI_DEN.md). Ước lượng: **6–9 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần đo định kỳ và ghi nhận tình trạng tách biệt từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Tạo lựa chọn Đo định kỳ mặc định và Ghi nhận tình trạng; giải thích khác nhau bằng ngôn ngữ gia đình.
2. [x] Đo định kỳ gọi POST visits/routine với xác nhận đúng người, expected_patient_version và operation_id; có thể để trống mọi ghi chú, không tự điền câu trả lời hô hấp.
3. [x] Hiển thị hoàn cảnh buổi sáng/chiều/tối, nghỉ/sau vận động/khác và cảm nhận tùy chọn theo family-routine-v1.
4. [x] Nhánh tình trạng giữ respiratory-intake-draft-v1: Có/Không/Chưa rõ/bỏ trống, cắt nhánh ẩn, onset UTC+7, lưu nháp/review/submit có version.
5. [x] Cho tiếp tục lần đang mở sau tải lại; chuẩn bị routine chỉ tạo/xác nhận lần theo dõi, chưa phát START hoặc tự gọi MQTT.
6. [x] Kiểm thử retry sau commit và sau lỗi tải lại UI, ghi chú trống, schema lạ/hidden branch và trạng thái hủy có active request.

## Đầu ra phải có

features/tracking/, RoutineForm, IntakeEditor/Review, RecentTrackingList và tests hai schema.

## Kiểm tra và điều kiện hoàn thành

Routine trống câu hỏi submit được; respiratory vẫn chặn thiếu câu bắt buộc; không sửa các lượt cũ sang schema mới hoặc tạo measurement request ngầm.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R09/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
