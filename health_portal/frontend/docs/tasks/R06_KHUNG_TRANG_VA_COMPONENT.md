# R06 — Khung trang tám mục và component dùng chung

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R04](R04_KHOI_TAO_REACT_TAILWIND.md), [R02](R02_HE_THONG_THIET_KE.md). Ước lượng: **5–7 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần khung trang tám mục và component dùng chung từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Tạo AppShell/Sidebar/Topbar/MobileNavigation cho Tổng quan, Thành viên, Lần theo dõi, Lịch sử, Thiết bị, Lịch nhắc, Hiểu kết quả, Dữ liệu & quyền.
2. [x] Tạo Button, Field, Dialog, Badge, Skeleton, Empty/Error, Pagination và SelectedMemberStrip với ID rõ.
3. [x] Tạo MemberCard, MetricCard và DetailsPanel cho phần kỹ thuật/waveform; dùng token chung, không copy nguyên HTML string vào JSX.
4. [x] Chuẩn hóa dialog focus trap/return focus, Escape, label, aria-current, aria-live và reduced-motion.
5. [x] Kiểm tra chiều cao sidebar với tám mục ở desktop/mobile; không che nút logout, không ẩn scrollbar hoặc cắt tên dài.

## Đầu ra phải có

src/components/ui/, layout/, trang component mẫu và router skeleton.

## Kiểm tra và điều kiện hoàn thành

Điều hướng tám mục hoạt động bằng chuột/bàn phím; state đang tải không làm trắng toàn bộ khung trang.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R06/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi ([minh chứng kỹ thuật](../evidence/R06/README.md)).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ (đã kiểm tra ảnh 1440px/390px, Dialog và drawer mobile; giới hạn ghi trong visual-review.md).
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

Kiểm tra trực quan bổ sung ngày 03/12/2026: [minh chứng](../evidence/R06/visual-review.md), khung và component đạt điều kiện đóng R06.
