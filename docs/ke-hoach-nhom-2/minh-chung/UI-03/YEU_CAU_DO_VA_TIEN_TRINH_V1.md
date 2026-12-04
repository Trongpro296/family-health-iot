# UI-03 — Kết nối website An Tâm với điều phối đo ESP32 v1

Ngày thực hiện: **01/12/2026 (UTC+7)**. Trạng thái **REVIEW**: đã nối website An Tâm với `MeasurementService`/`MeasurementStatus`/`MeasurementResults` và có mô phỏng ESP32 cô lập trong bản minh họa; chưa bật `MEASUREMENT_CONTROL_ENABLED`, chưa tách firmware `HOME_ASSESSMENT` (FW-01…05) và chưa thử trên mạch thật.

## Đầu ra

- [measurement_service.py](../../../../iot_lab/measurement_service.py): thêm `list_devices` (hiển thị `last_seen`/`observed_at`, cảnh báo stale >15s, không lộ danh tính người khác khi bận), `list_requests` (lịch sử các lần đo của assessment), và cho phép đo lại với kết quả `partial` hoặc `quality_failed`.
- [measurement_status.py](../../../../iot_lab/measurement_status.py): lưu `device_reason` từ status thiết bị vào `measurement_requests` để UI hiển thị lý do lỗi/hủy mà không cấp quyền đọc `measurement_status_inbox` cho vai trò `app`.
- [health_api.py](../../../../iot_lab/health_api.py): mở allowlist `devices.list`, `devices.probe`, `measurements.list`, `assessments.cancel`.
- [server.py](../../../../health_portal/server.py), [demo_device.py](../../../../health_portal/demo_device.py), [app.js](../../../../health_portal/public/app.js): các API `/api/devices`, `/api/devices/<id>/probe`, `/api/measurements`, `/api/measurements/<id>/cancel`; UI hiển thị tiến trình từng pha, dịch mã lỗi, kiểm tra bận/hủy chưa xác minh, khôi phục trạng thái khi mở lại lượt, đo lại giữ lượt cũ, không có nút tự gán phiên mới nhất; và mô phỏng `TEST-HOME-DEMO` chỉ cho phiên minh họa.

## Kiểm thử và phần còn thiếu

- `health_portal/test_server.py` (`test_ui03_probe_busy_cancel_remeasure_and_result_flow`): **PASS** (11/11 test HTTP PASS).
- Hồi quy `iot_lab/tests/run_data06_regression.py`: **217/217 PASS** (không chạy `test_adaptive_ppg.py` và chưa chạy `run_system_test.py` riêng trong lượt này).
- Còn thiếu để vận hành thật (chưa chuyển DONE): firmware `HOME_ASSESSMENT` (FW-01…05), cấu hình `MONGO_APP_URI`/`MONGO_SERVICE_URI`/`HEALTH_SITE_ID`, tài khoản HealthAuth, bật `MEASUREMENT_CONTROL_ENABLED=true` với broker ACL và kiểm tra trình duyệt/ESP32 thật.
