# UI-02 — Tạo đánh giá và khai triệu chứng

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D07–12. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D07 form cơ bản, D11–D12 hoàn thiện bảng hỏi. **Phụ thuộc:** [UI-01](UI-01_HO_SO_VA_XAC_THUC.md), [DATA-02](DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md), [RULE-01](RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md) để đóng nhiệm vụ.

- [ ] 1. Tạo assessment nháp có ID ngay khi bắt đầu, gắn patient ID cố định.
- [ ] 2. Thu lý do đánh giá, thời điểm bắt đầu hoặc “không nhớ”, diễn biến, mức ảnh hưởng, hoàn cảnh và ghi chú.
- [ ] 3. Render bảng hỏi từ schema có version; hỗ trợ yes/no/unknown và lựa chọn cần thiết.
- [ ] 4. Đi tới/quay lại không mất dữ liệu; câu thuộc nhánh bị ẩn không được tính như câu trả lời hiện hành. Giữ lịch sử thay đổi nếu cần audit.
- [ ] 5. Kiểm tra phạm vi và nhánh cần chú ý trước đo theo [RULE-02](RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md), [RULE-03](RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md). Chưa có quy tắc được rà soát thì dùng chế độ minh họa có nhãn.
- [ ] 6. Màn hình rà lại thông tin trước submit; chống double click/rerun tạo nhiều assessment.
- [ ] 7. Hủy/thoát giữ trạng thái nháp hoặc cancelled rõ ràng; không để request nền gán sang người khác.

**Đầu ra:** assessment có triệu chứng và câu trả lời versioned.

**Tiêu chí hoàn thành:** unknown khác no, onset không biết khác hiện tại, sửa câu trả lời tính lại đúng nhánh; reload không tạo bản trùng.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../05_APP_VA_TRAI_NGHIEM.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026.
- Ngày hoàn thành thực tế: chưa đóng (REVIEW; chờ kiểm tra trình duyệt trực tiếp và cấu hình tài khoản/site thật).
- Commit / build / môi trường: nhánh `codex/home-assessment`, website An Tâm (`health_portal/server.py`, cổng 8600).
- Đầu ra và đường dẫn bằng chứng: `iot_lab/health_records.py`, `health_portal/server.py`, `health_portal/public/{app.js,style.css,index.html}`, [minh-chung/UI-02/KHAI_TRIEU_CHUNG_VA_BANG_HOI_V1.md](../minh-chung/UI-02/KHAI_TRIEU_CHUNG_VA_BANG_HOI_V1.md).
- Kiểm tra đã chạy và kết quả: `node --check health_portal/public/app.js` PASS; `health_portal/test_server.py` 11/11 PASS; `test_questionnaire_rules.py` 5/5 PASS.
- Lỗi / phần bị chặn / bước tiếp theo: Chrome DevTools chưa kết nối được (`DevToolsActivePort` ENOENT); chờ mở Chrome remote debugging hoặc kiểm thử trực tiếp và hoàn tất RULE-01 rà soát / cấu hình thật.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
