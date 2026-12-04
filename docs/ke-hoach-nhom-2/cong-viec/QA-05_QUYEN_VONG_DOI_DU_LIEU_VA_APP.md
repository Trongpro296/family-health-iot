# QA-05 — Quyền, vòng đời dữ liệu và app

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D14–17. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D14 và D17. **Phụ thuộc:** [DATA-06](DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md), [UI-01](UI-01_HO_SO_VA_XAC_THUC.md), [UI-05](UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md).

- [ ] 1. Tạo hai site thử và tài khoản operator/admin để kiểm tra đọc/ghi/export bằng ID ngoài quyền; khách chưa đăng nhập không xem hồ sơ, không chỉ ẩn nút.
- [ ] 2. Thử logout, hết phiên, refresh và dữ liệu cache còn từ người trước.
- [ ] 3. Sửa gán với/sai quyền; phải có lý do, audit và đánh dấu tính lại.
- [ ] 4. Thử xóa/ẩn theo chính sách và bảo đảm kết quả không còn truy cập trái phép từ ID cũ.
- [ ] 5. Nhập ghi chú có HTML/script rồi xuất phiếu: nội dung phải được escape.
- [ ] 6. Kiểm tra log/repo/export không chứa secret; chỉ dùng hồ sơ giả.
- [ ] 7. Thử màn hình trống, lỗi mạng, thông báo bận, quay lại form và tải/in trên điện thoại.

**Hoàn thành khi:** không có lỗ hổng scope đã biết, dữ liệu sau logout không rò qua cache, phiếu đúng người và không thực thi HTML nhập.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../07_KIEM_THU_VA_MINH_CHUNG.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: chưa ghi nhận.
- Ngày hoàn thành thực tế: chưa ghi nhận.
- Commit / build / môi trường: chưa ghi nhận.
- Đầu ra và đường dẫn bằng chứng: chưa ghi nhận.
- Kiểm tra đã chạy và kết quả: chưa ghi nhận.
- Lỗi / phần bị chặn / bước tiếp theo: chưa ghi nhận.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
