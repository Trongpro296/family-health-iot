# R08 — Thành viên gia đình và chọn đúng hồ sơ

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R07](R07_DANG_NHAP_VA_PHAN_QUYEN.md). Ước lượng: **5–7 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần thành viên gia đình và chọn đúng hồ sơ từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Chuyển MemberCard/MemberList và tạo/sửa hồ sơ: tên, sinh ngày/năm/chưa rõ, consent; không thêm quan hệ gia đình hoặc ảnh giả.
2. [x] Lấy thẻ tổng quan từ GET family, tìm theo API patients; ghi rõ giới hạn 100 thẻ/50 kết quả tìm, không giả tổng toàn DB.
3. [x] Chọn thành viên để mở đo hoặc lịch sử; dải Đang theo dõi luôn có tên và mã hồ sơ.
4. [x] Đổi người phải dọn visit/result/date/page/nhật ký/waveform; giữ hồ sơ trùng tên phân biệt bằng mã.
5. [x] Giữ version/idempotency/consent; sau tạo/sửa làm mới đúng cache để thẻ tổng quan và form nhắc dùng profile version mới.

## Đầu ra phải có

features/members/, MemberCard/List/Form, SelectedMemberStrip và test đổi người.

## Kiểm tra và điều kiện hoàn thành

A/B phản hồi ngược không ghi đè; không lưu nhầm người; danh sách và thẻ mới đồng bộ sau mutation.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R08/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi ([minh chứng kỹ thuật](../evidence/R08/README.md)).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ (chưa kiểm tra trực quan trình duyệt ở 1440px/390px cho luồng tạo/sửa và tìm thành viên).
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

Kiểm tra trực quan bổ sung ngày 03/12/2026: [minh chứng](../evidence/R08/visual-review.md). Tạo/sửa, consent, tìm kiếm và chọn/bỏ chọn đạt điều kiện đóng R08.
