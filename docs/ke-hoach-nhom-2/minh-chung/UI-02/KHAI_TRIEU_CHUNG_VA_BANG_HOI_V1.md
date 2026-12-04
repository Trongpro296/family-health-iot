# UI-02 — Nhập triệu chứng, bảng hỏi và hoàn thiện lượt đánh giá v1

Ngày thực hiện: **01/12/2026 (UTC+7)**. Trạng thái **REVIEW**: đã triển khai đầy đủ backend + giao diện trên website An Tâm (`http://127.0.0.1:8600/`); chờ kiểm tra trình duyệt trực tiếp và cấu hình tài khoản/điểm đo thật để nghiệm thu.

## Đầu ra

- [health_records.py](../../../../iot_lab/health_records.py): bổ sung `strict_questionnaire` trong `create_assessment`/`update_assessment`/`submit_assessment` (cắt nhánh ẩn, chặn xác nhận khi thiếu câu bắt buộc, lưu `scope.in_scope` và `out_of_scope_reasons`), `operation_id` idempotent cho cập nhật/xác nhận nháp, và `cancel_assessment` (chặn hủy khi còn `active_request_id`).
- [server.py](../../../../health_portal/server.py): thêm `GET /api/questionnaire`, `GET/PATCH /api/visits/<id>`, `POST /api/visits/<id>/submit`, `POST /api/visits/<id>/cancel`.
- [app.js](../../../../health_portal/public/app.js), [style.css](../../../../health_portal/public/style.css), [index.html](../../../../health_portal/public/index.html): luồng 2 bước trong lượt nháp (nhập lý do, khởi phát `unknown`/`date`/`UTC+7 instant`, ghi chú, bảng hỏi Có/Không/Chưa rõ theo nhánh, lưu nháp quay lại không mất dữ liệu, màn hình rà soát trước xác nhận, hộp thoại xác nhận hủy).

## Kiểm thử đã chạy

- `node --check health_portal/public/app.js`: PASS (0 lỗi cú pháp).
- `test_questionnaire_rules.py`: **5/5 PASS**.
- `health_portal/test_server.py` (`test_ui02_intake_draft_branch_pruning_idempotence_and_submit`): **PASS** cùng toàn bộ 11 test HTTP.
- Chrome DevTools chưa kết nối được trong phiên này (`DevToolsActivePort` ENOENT do Chrome chưa bật remote debugging); chưa xác minh render trực quan UI-02 trên trình duyệt thật.
