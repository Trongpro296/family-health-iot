# RULE-03 — Tích hợp sàng lọc trước đo và giới hạn sản phẩm

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D12–14. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0 đối với giới hạn; P1 đối với nhánh minh họa. **Lịch:** D12–D14. **Phụ thuộc:** [RULE-02](RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md), [UI-02](UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md), [UI-04](UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md).

- [ ] 1. Đánh giá câu trả lời trước khi tạo request; nếu điều kiện cần hỗ trợ đã được rà soát khớp thì hiển thị ngay, không chờ đủ raw.
- [ ] 2. Nếu chưa có quy tắc reviewed, kiểm thử nhánh này với hồ sơ giả có nhãn, không bật như dịch vụ tư vấn cho người thật.
- [ ] 3. Hồ sơ ngoài phạm vi vẫn có thể lưu thông tin; không áp bộ quy tắc người trưởng thành thông thường một cách tự động.
- [ ] 4. Xác định phản ứng khi sửa câu trả lời sau đo: tính bản kết quả mới, giữ version cũ/audit; không xóa dấu vết.
- [ ] 5. Nhãn giới hạn thống nhất trên form, kết quả, lịch sử, phiếu và video.
- [ ] 6. Không suy sốt từ MLX, rối loạn nhịp từ PPG hoặc tổng điểm cần dữ liệu chưa có.
- [ ] 7. Kiểm thử ma trận: ngoài phạm vi, dữ liệu thiếu, chất lượng kém, câu trả lời đáng chú ý nhưng số đo có vẻ bình thường, phiên bản cũ.

**Đầu ra:** nhánh trước đo, thông điệp giới hạn và chứng cứ test quy tắc.

**Hoàn thành khi:** trạng thái cần chú ý không bị trì hoãn/hạ bởi dữ liệu nguyên mẫu; kết quả và phiếu ghi đúng trạng thái rà soát; không có tuyên bố vượt khả năng cảm biến.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../06_BANG_HOI_VA_QUY_TAC.md)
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
