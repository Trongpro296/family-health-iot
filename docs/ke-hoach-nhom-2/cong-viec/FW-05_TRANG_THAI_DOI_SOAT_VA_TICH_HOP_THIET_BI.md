# FW-05 — Trạng thái, đối soát và tích hợp thiết bị

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D06–16. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D06; kiểm chứng tiếp D10/D16. **Phụ thuộc:** [FW-04](FW-04_MANIFEST_BEN_VUNG_VA_TUONG_THICH_RAW.md), [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md).

- [ ] 1. Phát status có request/session ID, boot ID, revision tăng và lý do lỗi.
- [ ] 2. Khi status chưa được xác nhận, lưu/gửi lại bản cần thiết; backend loại trùng và trả ACK lưu bền vững.
- [ ] 3. Hỗ trợ truy vấn trạng thái theo request để khôi phục khi accepted/status mất.
- [ ] 4. Backend ACK trạng thái không thay ACK raw. ESP32 hoàn tất gửi không đồng nghĩa kết quả phân tích sẵn sàng.
- [ ] 5. Reset/đứt mạng không tạo ID mới cho phiên đã có; phục hồi từ manifest.
- [ ] 6. Thử cùng collector thật với database thử; đối chiếu ID ở mọi tầng.
- [ ] 7. Ghi log vừa đủ để truy vết, không in secret hoặc tên/bệnh sử trên ESP32.

**Đầu ra:** luồng trạng thái end-to-end và log đối soát.

**Hoàn thành khi:** mất một status hoặc restart không làm mất ánh xạ; phiên cũ không nhập vào request mới; raw/ACK và nhắc còi cũ vẫn hoạt động theo cấu hình.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026 (bước kiểm kê cấu hình & lập kịch bản; **chưa nạp mạch và chưa bật `MEASUREMENT_CONTROL_ENABLED=true`**).
- Ngày hoàn thành thực tế: chưa hoàn thành (đang ở trạng thái **DOING**).
- Commit / build / môi trường: nhánh `codex/home-assessment`; kiểm kê trên `iot_lab/.env`, `firmware/HealthRawDirect/HealthRawDirect.ino` (`DEVICE_ID="esp32-01"`), `MqttCloud.h`, broker EMQX TLS `m22f6ff1.ala.asia-southeast1.emqxsl.com:8883`, Atlas `iot-home.rng9s6g.mongodb.net` (`DB=signal_lab_home`); chưa cắm ESP32 trên USB-Serial (`arduino-cli board list` chỉ có `COM3..COM6` Bluetooth).
- Đầu ra và đường dẫn bằng chứng:
  - Công cụ kiểm kê không lộ secret: [check_fw05_readiness.py](../../../iot_lab/check_fw05_readiness.py) (kèm unit test trong [test_home_firmware.py](../../../iot_lab/tests/test_home_firmware.py))
  - Báo cáo kiểm kê, chốt bản nạp/khôi phục wearable & kịch bản nghiệm thu mục 3–5: [KIEM_KE_VA_KICH_BAN_NGHIEM_THU_V1.md](../minh-chung/FW-05/KIEM_KE_VA_KICH_BAN_NGHIEM_THU_V1.md)
- Kiểm tra đã chạy và kết quả:
  - `check_fw05_readiness.py --mongo --device-id esp32-01`: `firmware_device_id_valid=true`, `firmware_wearable_default_preserved=true`, `firmware_wifi_configured=true`, `firmware_builds_fresh=true`, `mqtt_tls_and_ca_match=true`, `mqtt_broker_match=true`, `mongo_ping=true`; liệt kê rõ các điểm chặn còn thiếu (`mqtt_separate_device_and_service_accounts`, `mongo_app_uri_set`, `mongo_service_uri_set`, `mongo_distinct_role_credentials`, `health_site_id_valid`, `measurement_control_flag_enabled`, `mongo_schema_ready`, `mongo_site_enabled`, `mongo_device_registered`, `mongo_site_users_ready`).
  - `check_mqtt.py --home`: `OK: MQTT connected and subscribed`.
  - Cụm firmware/contract/worker: **68/68 PASS** (`tests.test_home_firmware` **9/9 PASS**); `health_portal.test_server` **11/11 PASS**; `run_data06_regression.py` **227/227 PASS**; `git diff --check` PASS (lưu ý: các ca trên là giả lập host/mock, chưa thay thế nghiệm thu phần cứng/broker/Atlas thật).
- Lỗi / phần bị chặn / bước tiếp theo: hoàn tất tách 2 tài khoản MQTT + ACL trên EMQX, tạo 3 DB role + chạy `provision_health.py`, bootstrap site + admin/operator + `register_device esp32-01`, dừng `collector.py` cũ, rồi cắm ESP32 (`COM7`) để chạy mục 3–5.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
