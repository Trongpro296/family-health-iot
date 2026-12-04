# DOC-02 — Hướng dẫn cài đặt, vận hành và xử lý lỗi

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D01–18. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P1. **Lịch:** ghi từ tuần 1, hoàn thiện D18. **Phụ thuộc:** [HW-02](HW-02_HOAN_THIEN_GA_HOP_VA_HUONG_DAN_THAO_TAC.md), [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md), [DATA-06](DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md), [UI-05](UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md).

- [ ] 1. Ghi phiên bản Python/dependency, ESP32 core/thư viện, board, chân nối và flash partition.
- [ ] 2. Hướng dẫn tạo môi trường, cấu hình mẫu, init schema bằng quyền phù hợp, ACL mới và chạy một collector + app.
- [ ] 3. Hướng dẫn chọn build home/wearable; ghi rõ home không MPU, layout flash tương thích và không erase khi còn dữ liệu cần giữ.
- [ ] 4. Hướng dẫn đăng nhập, tạo hồ sơ giả, đánh giá, đo lại, xem lịch sử và xuất phiếu.
- [ ] 5. Hướng dẫn nhận biết bận/offline/chờ đối soát/cảm biến lỗi/thiếu raw; không khuyên format để sửa mạng.
- [ ] 6. Ghi quy trình backup/restore dữ liệu thử và chính sách retention/xóa.
- [ ] 7. Thử theo hướng dẫn từ môi trường sạch hoặc profile cấu hình riêng; xác nhận không cần thao tác ngầm ngoài tài liệu.

**Đầu ra:** runbook, cấu hình mẫu không secret, sơ đồ hoàn công và FAQ lỗi.

**Hoàn thành khi:** chạy lại được luồng chính bằng tài liệu, không phải xin file cấu hình chứa mật khẩu từ máy cũ.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../08_BAO_CAO_DEMO_VA_BAN_GIAO.md)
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
