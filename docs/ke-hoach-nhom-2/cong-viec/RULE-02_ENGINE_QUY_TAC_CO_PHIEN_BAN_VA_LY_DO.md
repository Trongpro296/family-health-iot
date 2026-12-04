# RULE-02 — Engine quy tắc có phiên bản và lý do

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D12. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P1. **Lịch:** D12. **Phụ thuộc:** [RULE-01](RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md).

- [ ] 1. Chọn biểu diễn quy tắc dễ kiểm tra, ví dụ cấu hình JSON được validate + hàm thuần; không dùng `eval()` từ nội dung nhập.
- [ ] 2. Mỗi quy tắc có `rule_id`, version, scope, điều kiện, missing fields, outcome, explanation, source, review status.
- [ ] 3. Trình tự: kiểm tra phạm vi → xem điều kiện cần chú ý từ bảng hỏi → kiểm tra dữ liệu đo/quality/calibration → tổng hợp lý do.
- [ ] 4. Chỉ cho quy tắc sử dụng chỉ số khi đáp ứng điều kiện nguồn/chất lượng/hiệu chuẩn đã chốt. SpO₂ nguyên mẫu không được dùng để trấn an hoặc quyết định điều trị.
- [ ] 5. Không cho số đo có vẻ bình thường hạ mức cần chú ý đã xác định từ câu trả lời theo quy tắc được rà soát.
- [ ] 6. Trả dữ liệu có cấu trúc: outcome, matched rule IDs, reasons, missing, scope status, versions và review status.
- [ ] 7. Kết quả không đủ dữ liệu/ngoài phạm vi là trạng thái hợp lệ, không phải lỗi buộc phải ép ra một mức sức khỏe.
- [ ] 8. Tách câu chữ hiển thị khỏi công thức; giữ trace đủ để tái lập. Không gọi mô hình ngôn ngữ để tự bổ sung chẩn đoán/thuốc.

**Đầu ra:** engine, cấu hình versioned và bộ ca quyết định mong đợi.

**Hoàn thành khi:** cùng input/version cho cùng output; mỗi kết quả truy ngược được quy tắc và nguồn; unknown không được hiểu là false.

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
