# QA-06 — Thử nguyên mẫu, số liệu và nghiệm thu cuối

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D16–19. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D16–D19; demo tổng D20. **Phụ thuộc:** [HW-02](HW-02_HOAN_THIEN_GA_HOP_VA_HUONG_DAN_THAO_TAC.md), [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md), [UI-05](UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md); đóng sau [QA-01](QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md), [QA-02](QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md), [QA-03](QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md), [QA-04](QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md), [QA-05](QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md).

- [ ] 1. Build cả home và wearable với phiên bản toolchain ghi rõ; lưu kết quả compile.
- [ ] 2. Kiểm tra home thật không MPU; wearable giữ SOS/ngã/nhắc theo cấu hình, dùng cách thử an toàn.
- [ ] 3. Đặt mục tiêu nội bộ tối thiểu 10 lượt thử tuần tự ở điều kiện đo thông thường; ghi tất cả lượt, kể cả thất bại/từ chối.
- [ ] 4. Đo thời gian request→accepted, thu, truyền, phân tích và tổng; báo số lượt, trung vị, min/max, không tự gọi là SLA.
- [ ] 5. Báo tỷ lệ hoàn tất raw, tỷ lệ chỉ số đạt cổng, tỷ lệ cần đo lại, số gán sai. Tiêu chí gán sai: **0 trong bộ ca đã thực hiện**; không suy là đã chứng minh không bao giờ sai.
- [ ] 6. Kiểm tra nguồn, reset, dây/gá, LED/nút, trình duyệt điện thoại và phiếu.
- [ ] 7. Nếu có thiết bị tham chiếu phù hợp, ghi phương pháp/điều kiện/sai lệch riêng; không suy độ chính xác lâm sàng từ so sánh nhỏ hoặc sóng tổng hợp.
- [ ] 8. Chạy kịch bản [DOC-03](DOC-03_KICH_BAN_DEMO_VA_QUAY_MINH_CHUNG.md), ghi bug còn lại và quyết định go/no-go.

**Hoàn thành khi:** đủ bằng chứng mạch thật, không còn lỗi chặn, số liệu công bố có mẫu số/điều kiện và giới hạn.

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
