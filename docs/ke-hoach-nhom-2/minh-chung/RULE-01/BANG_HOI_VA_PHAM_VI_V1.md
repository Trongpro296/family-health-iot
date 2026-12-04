# RULE-01 — Bảng hỏi hô hấp có phiên bản, nguồn và phạm vi v1

Ngày thực hiện: **01/12/2026 (UTC+7)**. Trạng thái **REVIEW**: đã có lược đồ versioned, validator cắt nhánh ẩn, phân biệt `no`/`unknown`/`not_answered` và kiểm tra phạm vi; chưa có rà soát chuyên môn nên mặc định `demo_only` / `unreviewed`.

## Đầu ra

- [respiratory-intake-draft-v1.json](../../../../contracts/questionnaire-v1/respiratory-intake-draft-v1.json): lược đồ `respiratory-intake-draft-v1` (15 câu hỏi theo nhánh hô hấp, mục tiêu người trưởng thành ≥18 tuổi, danh mục nguồn NICE NG237, FDA Pulse Oximeters, tài liệu nội bộ `ANALYSIS.md`).
- [health_questionnaire.py](../../../../iot_lab/health_questionnaire.py): `get_questionnaire()`, `list_questionnaires()`, `question_visible()`, `sanitize_answers()`, `evaluate_intake()`.
- [health_api.py](../../../../iot_lab/health_api.py): route `questionnaire.get`.
- [test_questionnaire_rules.py](../../../../iot_lab/tests/test_questionnaire_rules.py): kiểm tra tải schema, từ chối version lạ, cắt bỏ câu nhánh ẩn khi đổi câu trả lời, giữ tách biệt `boolean(false)` / `unknown` / thiếu câu trả lời, xác định ngoài phạm vi (`minor_under_18`, `age_unknown_or_boundary`, `pregnancy_or_postpartum`, `home_oxygen_therapy`), và khóa `clinical_conclusion=None`.

## Giới hạn còn mở

- NICE NG237 từng trả HTTP 403 qua công cụ tự động khi kiểm tra ngày 30/11/2026; cần người có chuyên môn đọc trực tiếp và ký duyệt trước khi đổi `rules_status` khỏi `unreviewed`.
- Hồ sơ thật (`review_mode='record_only'`) chỉ ghi nhận lời khai và lưu phạm vi, không bật quy tắc tự động.
