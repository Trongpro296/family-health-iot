# UI-04 — Kết quả dễ hiểu và có giải thích

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D11–13. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D11–D13. **Phụ thuộc:** [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md), [RULE-02](RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md), [RULE-03](RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md); [UI-03](UI-03_YEU_CAU_DO_TIEN_TRINH_VA_DO_LAI.md) để tích hợp.

- [ ] 1. Hiển thị hồ sơ, assessment, thời gian và trạng thái độ tin cậy thời gian đo.
- [ ] 2. Hiển thị từng chỉ số với đơn vị, validity, nguồn số đo, quality và lý do thiếu.
- [ ] 3. Tách nhiệt độ bề mặt MLX khỏi nhiệt độ tham chiếu nhập tay nếu có. Không đổi null thành 0 hoặc dấu “bình thường”.
- [ ] 4. Hiển thị trạng thái SpO₂ chưa hiệu chuẩn; không sao chép mức màu tham khảo thành kết luận sức khỏe tự động.
- [ ] 5. Hiển thị lý do và câu trả lời làm căn cứ của quy tắc; dữ liệu còn thiếu, ngoài phạm vi và trạng thái rà soát.
- [ ] 6. Hiển thị nút đo lại, sửa thông tin theo quyền, xem lịch sử và xuất phiếu. Khi sửa dữ liệu đầu vào, kết quả cũ cần tính lại.
- [ ] 7. Giữ raw/công thức và tải CSV/JSON ở khu vực kỹ thuật, không bắt người dùng đọc để hiểu kết quả.

**Đầu ra:** màn hình kết quả đo và kết quả đánh giá tách bạch.

**Tiêu chí hoàn thành:** phiên thiếu/kém chất lượng không có số giả; không có nhãn an toàn dựa vào nguyên mẫu; người dùng hiểu cần đo lại vì lý do nào.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../05_APP_VA_TRAI_NGHIEM.md)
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
