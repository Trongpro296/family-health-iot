# Cấu hình riêng An Tâm — 02/12/2026

Theo yêu cầu người dùng, website và collector HOME chuyển sang
`health_portal/.env`. File `iot_lab/.env` của công cụ cũ không bị chỉnh sửa;
không sao chép database/MQTT password, URI hoặc mã site cũ.

## Thay đổi

- `iot_lab/config.py`: profile `legacy` giữ cách nạp cũ. Profile `antam` chỉ đọc
  file riêng bằng dotenv_values (không interpolation), bỏ qua các biến chung
  `MONGO_*`/`MQTT_*` được kế thừa. Chỉ override có tiền tố `ANTAM_` mới được dùng.
- `health_portal/bootstrap.py` chọn profile trước khi import backend. Từ chối
  chạy chung tiến trình đã nạp config legacy, tránh thay config toàn cục âm thầm.
- `server.py` tự chọn profile An Tâm; `worker.py`/`run_collector.bat` là entry
  riêng cho HOME. Collector HOME luôn cần service credential, kể cả khi control
  tắt, và không tự provision schema. Cách chạy collector cũ không thay đổi.
- `manage.py config/readiness/mqtt/provision` chạy công cụ dùng đúng profile.
  Readiness thêm thông tin profile/file để phân biệt kết quả của hai hệ thống.
- Đã tạo `.env` riêng (Git ignore), mẫu `.env.example`, copy CA công khai sang
  `health_portal/certs/mqtt-ca.pem`. CA tương đối tính từ thư mục file cấu hình.

## Trạng thái file mới

- Database mặc định `antam_home`, client ID `antam-collector-01`.
- MONGO_APP_URI/MONGO_SERVICE_URI/MONGO_SCHEMA_URI, HEALTH_SITE_ID và credential
  MQTT chưa điền. MONGO_URI để trống, không fallback qua công cụ cũ.
- MEASUREMENT_CONTROL_ENABLED=false; HEALTH_LIFECYCLE_ENABLED=false.
- Không sửa header firmware, không flash, không tạo tài khoản/quyền cloud hoặc
  ghi MongoDB. Collector HOME chưa được khởi chạy.
- Không có listener cổng 8600 khi kiểm tra; đã khởi chạy website riêng lại trên
  127.0.0.1:8600 bằng profile mới. Các phiên demo trước restart cần đăng nhập lại.

## Kiểm tra

- `test_config_profiles.py`: **6/6 PASS**, chạy tiến trình riêng, credential giả.
  Phủ chống kế thừa credential/cờ legacy, CA tương đối, password nguyên văn,
  prefix override, mặc định legacy và bootstrap website/worker, chặn trộn process.
- `health_portal/test_server.py`: **11/11 PASS**, DB RAM và HTTP loopback.
- `run_data06_regression.py`: **233/233 PASS**. Không chạy Atlas test/broker thật;
  dòng log MQTT connected trong suite do FakeCheckClient của test firmware.
- `manage.py config` xác nhận profile/file/database mới, credential/site chưa đặt.
- `manage.py readiness --device-id esp32-01` không dùng --mongo: exit 1,
  ready=false với 7 blocker, đúng vì cấu hình riêng còn trống; không coi là lỗi mã.
- Log ignored: `iot_lab/data/antam-config-tests.log`,
  `antam-profile-portal-tests.log`, `antam-profile-regression.log`.

Hướng dẫn điền/chạy: [health_portal/README.md](../../../../health_portal/README.md).
FW-05 vẫn DOING; chưa nghiệm thu credential/site/schema, ACL hoặc phần cứng thật.
