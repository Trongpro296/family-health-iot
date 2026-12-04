# Kiểm tra biên dịch firmware nền — 29/11/2026

**Kết quả: PASS**, mã thoát 0. Chỉ compile, **không upload**, không mở COM7 và không reset ESP32.

- Firmware: `firmware/HealthRawDirect`, source nền HEAD `25787c0`.
- Hai header riêng được tạo từ mẫu, chứa placeholder; chưa có cấu hình để kết nối thật.
- Arduino CLI 1.5.1; ESP32 core 3.3.12; FQBN `esp32:esp32:esp32`.
- Thư viện: MAX3010x 1.1.2, MLX90614 2.1.7, BusIO 1.17.4, PubSubClient 2.8, ArduinoJson 7.4.3.
- Dùng tùy chọn build mặc định cho FQBN để kiểm tra biên dịch; chưa xác nhận chúng khớp flash/partition thực tế của mạch. Không dùng kết quả này để tự đổi partition khi upload.
- Sketch: **1.080.482 / 1.310.720 byte (82%)**.
- Global variables: **70.540 / 327.680 byte (21%)**, còn 257.140 byte.
- Build directory: `.build/base01-verify` (được Git bỏ qua).
- Log cục bộ: `compile-placeholder.log` cùng thư mục này (được Git bỏ qua).

Lệnh đã chạy:

```powershell
& 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' --config-file 'C:\Users\Admin\.arduinoIDE\arduino-cli.yaml' compile --fqbn esp32:esp32:esp32 --build-path 'D:\Project\IOT\.build\base01-verify' --jobs 2 'D:\Project\IOT\firmware\HealthRawDirect'
```

Compile đạt xác nhận source và thư viện được trình biên dịch chấp nhận. Chưa xác nhận kết nối Wi-Fi, TLS/ACL, MongoDB, cảm biến, flash hoặc luồng đo thật. Firmware giữ điều kiện từ chối cấu hình MQTT mẫu; không upload bản mẫu để kỳ vọng vận hành.

## Bước tiếp theo

1. Điền Wi-Fi 2,4 GHz trong `WiFiConfig.h` trên máy, không gửi mật khẩu vào chat.
2. Người dùng chưa rõ broker cũ; lấy lại hostname, TLS port, tài khoản MQTT, CA và quyền topic từ người đã cấu hình.
3. Điền `MqttCloud.h` bằng cấu hình thật; đồng bộ backend khi chuẩn bị môi trường thử, không tự ghi đè `.env`.
4. Xác nhận flash/partition và điều kiện giữ dữ liệu trước upload có cấu hình thật.
