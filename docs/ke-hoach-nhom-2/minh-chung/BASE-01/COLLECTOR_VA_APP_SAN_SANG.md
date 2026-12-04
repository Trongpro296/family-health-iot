# Chuẩn bị thử mạch — 29/11/2026

## Kết quả kiểm tra

- MQTT: TLS bật, đăng nhập và subscribe raw thành công bằng check_mqtt.py. Không phát dữ liệu cảm biến mô phỏng trong lần kiểm tra này.
- Atlas: kết nối đúng cluster mới và database signal_lab_home; kiểm tra trước chạy cho thấy 0 raw packet, 0 schedule và 0 lệnh báo động pending/published.
- Đã bật một collector và một Streamlit trên máy Windows bằng .venv-home, chạy nền với cửa sổ ẩn.
- URL app: http://127.0.0.1:8501 — chỉ bind loopback.
- Health endpoint: HTTP 200, body `ok`.
- Collector log ghi đã yêu cầu subscribe `iot/+/raw`, event và control_ack theo callback hiện có. Check MQTT riêng xác nhận raw subscription; chưa kiểm chứng đầy đủ mọi topic trên mạch thật.
- Chưa upload/reset ESP32 trong lần này; chưa có phiên đo mới hoặc minh chứng cảm biến thật.

## Vận hành

- PID và thời điểm khởi chạy lưu tại `iot_lab/data/runtime-home.json` (Git bỏ qua), không dùng số PID cố định trong tài liệu để dừng tiến trình về sau.
- Log tại `iot_lab/data/collector-home.err.log`, `collector-home.out.log`, `web-home.err.log`, `web-home.out.log` (Git bỏ qua).
- Collector đang chạy: không mở thêm run_collector.bat trong lúc thử. App cũng đã chạy, mở URL để dùng.
- Phải giữ máy hoạt động; đây chưa phải Windows service tự khởi động sau reboot.
- Việc khởi chạy/health không chứng minh toàn bộ giao diện đã được xem bằng trình duyệt. Người dùng mở app và chọn MongoDB để kiểm tra dữ liệu thật.

## Bước vật lý tiếp theo

1. Giữ nguyên mạch và MPU của firmware nền. Kiểm tra ESP32 Dev Module / COM7 đang là thiết bị đúng.
2. Giữ flash partition đang dùng; Erase All Flash = Disabled, không FORMAT dữ liệu cũ.
3. Upload firmware cấu hình thật bằng Arduino IDE.
4. Mở Serial Monitor 9600 baud, quan sát Wi-Fi/MQTT/MPU/MEASUREMENT. Nếu còn backlog hoặc alarm, theo log để xử lý, không suy là cảm biến hỏng.
5. Khi thiết bị sẵn sàng, đặt tay và thu một phiên, đối chiếu device/session/ACK với collector và web. Đây là phần BASE-03 còn chờ thực hiện.
