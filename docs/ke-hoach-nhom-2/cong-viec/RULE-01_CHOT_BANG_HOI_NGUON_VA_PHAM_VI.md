# RULE-01 — Chốt bảng hỏi, nguồn và phạm vi

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D02–11. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0 cho phạm vi; P1 cho nội dung đầy đủ. **Lịch:** khởi động D02, chốt D11. **Phụ thuộc:** [BASE-02](BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md), [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md).

- [ ] 1. Lập danh mục nguồn cho một luồng triệu chứng hô hấp: URL, tiêu đề, đối tượng, hoàn cảnh áp dụng, ngày kiểm tra và phần dùng.
- [ ] 2. Đọc nguồn gốc, không lấy mô tả trong file đề xuất làm bằng chứng đã xác nhận. Khởi đầu từ nguồn được đề xuất: NICE NG237; giới hạn pulse oximeter từ FDA.
- [ ] 3. Xây schema câu hỏi: question ID, version, câu chữ, kiểu dữ liệu, lựa chọn, điều kiện hiện, bắt buộc/không và nguồn.
- [ ] 4. Có nhánh lý do đánh giá, thời điểm/diễn biến, ảnh hưởng sinh hoạt và câu hỏi xác định ngoài phạm vi; nội dung cụ thể cần rà soát.
- [ ] 5. Lập bảng luồng: đầu vào → câu tiếp → điều kiện dừng/chuyển → dữ liệu còn thiếu.
- [ ] 6. Phân biệt `no`, `unknown`, `not_answered`, `not_applicable`; không mặc định không có triệu chứng khi bỏ trống.
- [ ] 7. Ghi trạng thái `draft/reviewed/demo_only`, ngày/người rà soát khi có và phạm vi rà soát. Nếu chưa có rà soát, dùng câu hỏi/quy tắc như mô hình minh họa, không giới thiệu là tư vấn đã kiểm chứng.
- [ ] 8. Đóng băng phiên bản bảng hỏi dùng cho assessment; đổi bản không làm câu trả lời cũ đổi nghĩa.

**Đầu ra:** schema bảng hỏi v1, sơ đồ nhánh, danh mục nguồn và bảng phạm vi.

**Hoàn thành khi:** mỗi câu/nhánh có lý do sử dụng; có unknown; xác định được dữ liệu nào dùng thật và nội dung nào chỉ demo.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../06_BANG_HOI_VA_QUY_TAC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026.
- Ngày hoàn thành thực tế: chưa đóng (REVIEW; chờ rà soát chuyên môn).
- Commit / build / môi trường: làm việc trên nhánh `codex/home-assessment`, Python `.venv-home`.
- Đầu ra và đường dẫn bằng chứng: `contracts/questionnaire-v1/respiratory-intake-draft-v1.json`, `iot_lab/health_questionnaire.py`, [minh-chung/RULE-01/BANG_HOI_VA_PHAM_VI_V1.md](../minh-chung/RULE-01/BANG_HOI_VA_PHAM_VI_V1.md).
- Kiểm tra đã chạy và kết quả: `test_questionnaire_rules.py` 5/5 PASS; hồi quy `run_data06_regression.py` 217/217 PASS.
- Lỗi / phần bị chặn / bước tiếp theo: giữ trạng thái `demo_only` / `unreviewed` vì chưa có người rà soát chuyên môn và NICE NG237 trả HTTP 403 khi truy cập tự động.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
