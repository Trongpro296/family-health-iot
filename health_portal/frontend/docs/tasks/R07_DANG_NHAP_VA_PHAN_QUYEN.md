# R07 — Đăng nhập và quyền theo không gian hiện hành

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R05](R05_API_SESSION_VA_CACHE.md), [R06](R06_KHUNG_TRANG_VA_COMPONENT.md). Ước lượng: **4–6 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần đăng nhập và quyền theo không gian hiện hành từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Làm login, lỗi/đang gửi, bootstrap login_ready; giữ tên tài khoản website hiện có khi chuyển production.
2. [x] Khôi phục phiên bằng GET session, chặn hiển thị dữ liệu trước xác thực; tách demo banner và cookie dev riêng.
3. [x] ProtectedRoute và điều khiển UI đọc role từ server; operator/admin giữ quyền hiện hành, không tự tạo quyền theo từng thành viên.
4. [x] Logout cancel poll/query và xóa cache/CSRF/form nhạy cảm; không lưu mật khẩu hoặc token vào browser storage.
5. [x] Kiểm thử sai mật khẩu, session revoked/hết hạn, lỗi mạng tạm thời, reload/back và dev/prod cookie cùng lúc.

## Đầu ra phải có

features/auth/, ProtectedRoute và test session/role.

## Kiểm tra và điều kiện hoàn thành

Không biến operator thành admin; 401 dọn dữ liệu, lỗi mạng giữ form; dev demo không dùng credential thật.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R07/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi ([minh chứng kỹ thuật](../evidence/R07/README.md)).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ (chưa kiểm tra trực quan trình duyệt desktop/390px cho `/login`, redirect, vai trò và luồng đăng xuất R07).
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

Kiểm tra trực quan bổ sung và kết luận DONE ngày 03/12/2026: [minh chứng](../evidence/R07/visual-review.md). Login thật/Admin vẫn có giới hạn đã ghi rõ.
