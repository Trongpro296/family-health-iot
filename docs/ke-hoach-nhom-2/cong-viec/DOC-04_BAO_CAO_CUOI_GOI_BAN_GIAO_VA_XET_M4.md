# DOC-04 — Báo cáo cuối, gói bàn giao và xét M4

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D19–20. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D19–D20. **Phụ thuộc:** [DOC-01](DOC-01_CHUNG_MINH_PHAN_KE_THUA_VA_PHAN_PHAT_TRIEN_MOI.md), [DOC-02](DOC-02_HUONG_DAN_CAI_DAT_VAN_HANH_VA_XU_LY_LOI.md), [DOC-03](DOC-03_KICH_BAN_DEMO_VA_QUAY_MINH_CHUNG.md), [QA-01](QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md), [QA-02](QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md), [QA-03](QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md), [QA-04](QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md), [QA-05](QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md), [QA-06](QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md), mọi chức năng cam kết.

- [ ] 1. Viết báo cáo theo vấn đề, mục tiêu, nền kế thừa, thiết kế mới, triển khai, thực nghiệm, kết quả và giới hạn.
- [ ] 2. Có sơ đồ khối, dây, sequence đo, state machine, schema/index, manifest/recovery và quyền dữ liệu.
- [ ] 3. Báo số lượt thử, mẫu số, thời gian, tỷ lệ thành công/từ chối, lỗi và tình huống chưa thử; ghi commit/build.
- [ ] 4. Tách phần thực thi quy tắc khỏi tính đúng chuyên môn; không suy độ chính xác y khoa từ test tổng hợp.
- [ ] 5. Chốt bảng kế thừa và đóng góp mới; bảng việc chưa hoàn thành không được lẫn với tính năng đã có.
- [ ] 6. Chuẩn bị slide nếu cần ở nhiệm vụ triển khai sau; bộ kế hoạch này không tạo slide/báo cáo hoàn chỉnh thay sản phẩm.
- [ ] 7. Kiểm tra gói source không có `.env`, secret, dữ liệu người thật hoặc file build không cần thiết.
- [ ] 8. Chạy demo tổng, xét M4 bằng checklist dưới; ghi ngày bàn giao thực tế và lỗi còn lại.

### Checklist bàn giao

- [ ] Mốc nền và phiên bản cuối xác định được.
- [ ] Source, cấu hình mẫu, dependency và hướng dẫn chạy đầy đủ.
- [ ] Home build đo thật không MPU; wearable hồi quy phần dùng chung.
- [ ] Có nguyên mẫu, BOM, sơ đồ dây và ảnh hoàn công.
- [ ] Luồng A/B, đồng thời, request trùng, offline và reset có bằng chứng.
- [ ] Bảng hỏi/quy tắc có nguồn, version và trạng thái rà soát.
- [ ] Kết quả/phiếu/lịch sử đúng hồ sơ và giữ dữ liệu thiếu rõ ràng.
- [ ] Quyền, audit, retention và sửa/xóa theo chính sách được thử.
- [ ] QA có báo cáo pass/fail/skip, không còn lỗi Chặn/Cao.
- [ ] Bảng kế thừa 30–70% có phương pháp/căn cứ hoặc ghi rõ điểm chưa được thống nhất.
- [ ] Video, ảnh, số liệu, báo cáo và giới hạn được đóng gói.
- [ ] Nhật ký file 09 phản ánh thực tế, không đánh dấu việc chưa làm là xong.

**Đầu ra:** gói bàn giao có manifest nội dung, báo cáo, video và biên bản xét M4 nội bộ.

**Hoàn thành khi:** toàn bộ cam kết có thể kiểm tra lại từ gói bàn giao; không còn phụ thuộc thao tác chưa được ghi.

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
