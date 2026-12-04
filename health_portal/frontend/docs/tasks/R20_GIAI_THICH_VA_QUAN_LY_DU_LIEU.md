# R20 — Hiểu kết quả, xuất lịch sử và yêu cầu xóa

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R07](R07_DANG_NHAP_VA_PHAN_QUYEN.md), [R08](R08_HO_SO_NGUOI_DEN.md), [R11](R11_KET_QUA_VA_PHAN_TRANG.md). Ước lượng: **6–9 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần hiểu kết quả, xuất lịch sử và yêu cầu xóa từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Tạo HelpPage giải thích bpm/SpO₂/nhiệt bề mặt, dấu —/chưa ổn định, cách giữ tay và phạm vi theo dõi; không chẩn đoán hoặc kê thuốc.
2. [x] Tạo PrivacyPage nói đúng operator/admin cùng site có thể xem, chưa có quyền riêng mỗi member hoặc chia sẻ công khai; không tạo nút cấp quyền giả.
3. [x] Xuất JSON qua family export sau xác nhận đúng tên/mã, tải Blob, giữ notice/truncated; không tự tạo quyền truy cập hoặc tải vào dịch vụ ngoài.
4. [x] Operator gửi privacy-request, hiện requested và chờ admin; không ẩn hoặc báo đã xóa ngay, retry không tạo trùng.
5. [x] Admin mới có approve-deletion theo confirmed_patient_id/expected_version, còn active request thì chặn; hiển thị job pending/state/lifecycle_enabled và kiểm tra trạng thái.
6. [x] Không tự bật HEALTH_LIFECYCLE_ENABLED để làm demo; fixture purge ở RAM, site thật chỉ nghiệm thu yêu cầu theo thao tác đã được xác nhận.

## Đầu ra phải có

features/help/, privacy/, ExportConfirm, DeletionRequest/Status và role tests.

## Kiểm tra và điều kiện hoàn thành

Download đúng member; operator không phê duyệt được; pending không được trình bày thành done, lifecycle tắt được nói rõ và bản tải về không được hứa thu hồi.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R20/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

Minh chứng triển khai, test và review trực quan: [R20/README.md](../evidence/R20/README.md).
