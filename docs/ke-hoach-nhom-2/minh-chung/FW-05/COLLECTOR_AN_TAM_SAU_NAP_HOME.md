# Collector sau nạp HOME — 02/12/2026

Người dùng xác nhận HOME boot không crash: net=online sensors=1 flash=1,
phase=idle, raw_pending=0, LED idle_online_ready_green.

- Website localhost:8600 có bootstrap login_ready=true, control_enabled=false.
- Collector riêng health_portal/worker.py đã chạy ẩn, dùng profile antam,
  database antam_home. PID/log tại iot_lab/data/antam-collector-runtime.json
  (ignored). Không tạo yêu cầu đo hoặc gửi measurement_control trong bước này.
- Kiểm tra Atlas theo service: ping/schema/site/device/admin/operator PASS,
  raw_inbox hiện trống. Sửa kiểm kê listCollections dùng authorizedCollections
  để phù hợp quyền theo collection, không cần tăng quyền service.
- Lần chạy đầu phát hiện scheduler wearable ghi monitor_state không có quyền.
  Collector profile antam nay không khởi chạy scheduler hay dispatch alert
  commands của legacy; pipeline HOME riêng và callback ACK vẫn giữ nguyên.
- test_combined_collector 1/1 PASS, test_config_profiles 6/6 PASS.
- Collector cũ Signal Lab vẫn chạy, chưa dừng; cần dừng trước phép đo HOME E2E
  để tránh hai collector cùng nhận raw và gửi ACK vào hai database khác nhau.
- Control/lifecycle vẫn false. Chưa kiểm chứng publish ACL/chặn retained,
  chưa làm E2E hay chốt FW-05 DONE.

Tiếp theo: đăng nhập localhost:8600 bằng antam_operator, chuẩn bị hồ sơ thử và
lượt đánh giá; sau đó chuyển collector, bật control và nghiệm thu phép đo thật
theo checklist FW-05. Không dùng nút mô phỏng để kết luận ESP32 thật đã đo.

## Chuyển sang điều khiển HOME lúc 15:01 UTC+7

Sau khi người dùng xác nhận khai báo và gửi màn hình chờ đo:

- Kiểm tra không có outbox pending/retry/inflight còn hiệu lực: 0 lệnh.
- Bật MEASUREMENT_CONTROL_ENABLED=true trong health_portal/.env; lifecycle
  vẫn false. Dừng đúng collector.py cũ thuộc workspace và tiến trình con.
- Khởi động lại worker.py và server.py An Tâm, lưu PID mới trong metadata
  ignored. Kiểm tra không còn collector.py cũ; worker kết nối MQTT, chưa thấy
  lỗi trong log khởi động. Bootstrap HTTP 200, control_enabled=true.
- Chưa tự publish probe/START, chưa tạo request/phiên đo thay người dùng.
  Người dùng cần đăng nhập lại, mở lượt đã lưu, Query rồi tạo yêu cầu đo.
- Chưa nghiệm thu E2E, publish ACL/retain hoặc độ bền NVS trên chuỗi đo thật;
  FW-05 giữ DOING. Khởi động thành công không thay thế các kiểm chứng này.
