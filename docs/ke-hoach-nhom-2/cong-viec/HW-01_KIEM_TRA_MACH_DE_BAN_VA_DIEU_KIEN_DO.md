# HW-01 — Kiểm tra mạch để bàn và điều kiện đo

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D03. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D03, chuẩn bị từ D01. **Phụ thuộc:** [BASE-02](BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md), [BASE-03](BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md).

- [ ] 1. Kiểm kê ESP32, MAX30102, MLX90614, LED/điện trở, còi, nút, cáp và nguồn thực tế.
- [ ] 2. Vẽ sơ đồ chân theo board đang dùng; xác minh logic I2C 3,3 V, nguồn module và GND chung.
- [ ] 3. Chụp ảnh trước tháo MPU; thay đổi đấu nối khi đã ngắt nguồn. Bản firmware hiện tại có thể chặn đo khi MPU vắng mặt; chỉ thử bản home sau [FW-01](FW-01_TACH_CAU_HINH_TAI_NHA_KHOI_WEARABLE.md).
- [ ] 4. Kiểm tra thiết bị I2C, cảm biến lỗi/vắng mặt và log khởi động.
- [ ] 5. Thiết kế chỗ đặt ngón tay để giảm xê dịch; ghi vị trí/khoảng cách đo MLX nhất quán.
- [ ] 6. Xác định nguồn USB là nguồn nghiệm thu bản đầu; pin là mở rộng nếu không có yêu cầu khác.
- [ ] 7. Ghi cách vệ sinh bề mặt tiếp xúc và hướng dẫn thao tác thông thường.

**Đầu ra:** BOM theo linh kiện thực tế, sơ đồ dây v1, ảnh mạch và quy trình đo ngắn.

**Hoàn thành khi:** không có chân xung đột, nguồn ổn định trong thu/gửi; nhận diện được lỗi từng cảm biến; thao tác đo có thể lặp lại.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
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
