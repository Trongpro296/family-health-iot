# MongoDB Atlas mới và môi trường collector — 29/11/2026

## Kết quả thực hiện

- Host do người dùng cung cấp: `iot-home.rng9s6g.mongodb.net`.
- Database đã kết nối và khởi tạo: **`signal_lab_home`**.
- Tài khoản được người dùng điền trực tiếp trong `iot_lab/.env`; không ghi credential vào báo cáo/output.
- Đã sao lưu .env trước khi đổi sang cluster mới bằng file `.env.before-atlas-*`, được Git bỏ qua.
- Đã kiểm tra host/database chính xác trước khi init. Không thay đổi project hoặc database cũ.
- `MongoStore.ping()` đạt; `MongoStore.setup()` đã khởi tạo collection/index nền, gồm Time-Series và TTL theo cấu hình.
- Chưa có phiên cảm biến thật được thu trong lần này. Các collection lịch/thông báo được Monitor.setup() tạo khi collector chạy; chưa coi toàn bộ chức năng nhóm 2 đã có.

Lần kết nối đầu trong sandbox báo ConfigurationError chung; chạy lại với quyền mạng đã kết nối thành công. Không kết luận URI sai từ thông báo lỗi chung của lần đầu.

## Môi trường Python mới

- Python **3.13.7**, venv **`iot_lab/.venv-home`**, không xóa/sửa .venv cũ.
- Đã cài requirements.txt từ PyPI vào venv riêng; thêm .venv-home vào .gitignore.
- Các launcher `run.bat`, `run_collector.bat`, `check_connection.bat` ưu tiên .venv-home nếu có, giữ fallback .venv.
- pip check: **No broken requirements found**.
- 20 test nền đạt: pipeline 8, physiology 9, connection_config 3. Không gọi các test này là bằng chứng mạch thật hoặc kiểm chứng y khoa.

| Package chính | Phiên bản mới |
|---|---|
| streamlit | 1.67.0 |
| paho-mqtt | 2.2.0 |
| pymongo | 4.20.2 |
| pandas | 3.1.1 |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| scikit-learn | 1.9.1 |
| altair | 6.3.0 |
| python-dotenv | 1.2.4 |

## MQTT và cấu hình riêng

- Đã đọc các khai báo cấu hình từ MqttCloud.h và đồng bộ host/port/user/password/CA sang cấu hình Python, không in giá trị bí mật.
- CA được lưu tại `iot_lab/data/certs/mqtt-ca.pem` (Git bỏ qua).
- Client ID collector: `signal-lab-home-collector`.
- Chưa kiểm tra MQTT auth/ACL trong nhiệm vụ MongoDB này; chưa khởi chạy collector lâu dài hoặc upload/reset ESP32.
- Chưa đổi device ID của firmware; vẫn cần kiểm tra cách ly broker/topic và backlog trước thu thử.

## Bước tiếp theo

1. Trong Atlas, chọn đúng project/cluster mới → Data Explorer/Browse Collections để xem `signal_lab_home`.
2. Kiểm tra kết nối MQTT từ Python bằng môi trường .venv-home, không in credential.
3. Chạy một collector bằng run_collector.bat và app bằng run.bat khi chuẩn bị thử mạch.
4. Xác minh partition/flash và giữ dữ liệu trước upload COM7; thu phiên thật là BASE-03 riêng.

BASE-01 còn cần chốt mốc giữa kỳ và cấu hình board/flash thực tế. Chưa đánh dấu DONE từ việc kết nối database.
