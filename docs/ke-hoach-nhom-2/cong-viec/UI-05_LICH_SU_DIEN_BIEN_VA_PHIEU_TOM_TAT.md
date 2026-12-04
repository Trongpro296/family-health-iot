# UI-05 — Lịch sử, diễn biến và phiếu tóm tắt

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D13–15. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P1. **Lịch:** D13–D15. **Phụ thuộc:** [UI-04](UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md), [DATA-06](DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md).

- [ ] 1. Lọc lịch sử theo patient ID và quyền; sắp theo thời gian đã xác minh, ghi rõ nếu chỉ có giờ nhận.
- [ ] 2. Một assessment hiển thị tất cả lượt đo, trạng thái lỗi, lượt dùng cho kết quả và bản tính lại.
- [ ] 3. Biểu đồ chỉ nối các dữ liệu đủ điều kiện và cùng loại nguồn; điểm thiếu không thành 0, không trộn °C bề mặt với thân nhiệt tham chiếu.
- [ ] 4. Cho so với lần trước kèm hoàn cảnh; chưa làm mức nền hoặc suy diễn xu hướng lâm sàng trong bản đầu.
- [ ] 5. Phiếu HTML gồm: định danh, thời gian/nguồn, triệu chứng/câu trả lời, chỉ số/đơn vị/quality, lý do, dữ liệu thiếu, phiên bản và giới hạn.
- [ ] 6. Escape tên/ghi chú; kiểm tra quyền và xác nhận người trước xuất; không nhúng secret hoặc URL database.
- [ ] 7. Nếu raw đã hết hạn, lịch sử vẫn đọc snapshot kết quả nhưng không hứa xem/tính lại waveform.

**Đầu ra:** dòng thời gian, biểu đồ và HTML in được.

**Tiêu chí hoàn thành:** A/B có lịch sử riêng; phiếu khớp assessment/session/version trên web; đọc được trên điện thoại và bản in không cắt mất nội dung quan trọng.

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
