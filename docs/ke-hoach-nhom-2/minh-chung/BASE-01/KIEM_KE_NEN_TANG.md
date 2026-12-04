# BASE-01 — Kiểm kê nền tảng và môi trường

Ngày ghi nhận: **29/11/2026**, UTC+7. Đây là kết quả kiểm kê, chưa phải kết quả thử mạch hoặc kiểm tra kết nối dịch vụ.

## 1. Mã nguồn và mốc kế thừa

| Mục | Kết quả |
|---|---|
| Workspace | `D:\Project\IOT` |
| HEAD khi bắt đầu | `25787c08e7a31d6e296beb55bd17a2042a29cca0` |
| Commit gần nhất | `25787c0`, ngày 09/11/2026, merge PR #3 |
| Nhánh ban đầu | `main` |
| Nhánh phát triển đã tạo | `codex/home-assessment` |
| Tracked files tại mốc kiểm kê | 67 |
| Thay đổi tracked/staged trước kiểm kê | 0 / 0 |
| Commit dùng báo cáo giữa kỳ | **Chưa xác nhận**; đang chờ ngày/tên báo cáo hoặc commit từ người dùng |

`TONG_QUAN_DU_AN.md` tham chiếu `2d28146` ngày 02/11/2026; đây chỉ là mốc của tài liệu đó. Không đủ căn cứ để chọn nó hoặc HEAD làm mốc giữa kỳ.

Các nhóm file chưa theo dõi có sẵn: hai đề xuất nhóm, `GIAI_THICH_DU_AN_CHO_NGUOI_MOI.md`, `TONG_QUAN_DU_AN.md`, bộ kế hoạch `docs/ke-hoach-nhom-2/`, `presentation-output/`, `report-work/`. Không reset, dọn, di chuyển hoặc tự commit chúng. Một số thư mục preview trong presentation-output báo từ chối truy cập khi liệt kê sâu; snapshot dùng trạng thái Git tổng hợp và không tuyên bố đã kiểm kê toàn bộ nội dung các thư mục đó.

Xem [snapshot Git](GIT_KHI_BAT_DAU.txt). Snapshot không chứa nội dung cấu hình bí mật.

## 2. Python và dependency

| Mục | Quan sát thực tế |
|---|---|
| Python độc lập chạy được | `C:\Users\Admin\AppData\Local\Programs\Python\Python313\python.exe`, Python **3.13.7** |
| Lệnh `python` trên PATH | WindowsApps alias; lần thử trước không khởi động được, không dùng làm căn cứ có Python hoạt động |
| `py -0p` | Liệt kê Python Store 3.11; chưa xác minh runtime đó |
| `iot_lab/.venv` | Có nhưng **không chạy được** |
| Python ghi trong `.venv/pyvenv.cfg` | 3.11.9; đường executable cũ qua WindowsApps không khởi động được |
| `requirements.txt` | Khoảng phiên bản dependency của dự án |
| `requirements.lock.txt` | Môi trường được ghi nhận trước đây, không đồng nhất hoàn toàn với metadata trong .venv hiện có |

Đọc metadata package bằng Python 3.13 từ thư mục `iot_lab/.venv/Lib/site-packages`; **không import hoặc chạy các package cũ bằng Python 3.13**:

| Package | Metadata .venv hiện có | Lock trong repo |
|---|---|---|
| streamlit | 1.66.1 | 1.66.1 |
| paho-mqtt | 2.1.0 | 2.1.0 |
| pymongo | 4.19.0 | 4.19.0 |
| pandas | 3.1.0 | 3.1.0 |
| numpy | 2.4.6 | 2.5.4 |
| scipy | 1.17.1 | 1.18.1 |
| scikit-learn | 1.9.1 | 1.9.1 |
| altair | 6.3.0 | 6.3.0 |
| python-dotenv | 1.2.4 | 1.2.4 |

Chưa sửa/xóa .venv cũ, chưa cài package hoặc cập nhật lock. Cần tạo môi trường riêng từ Python khả dụng, cài dependency và chạy kiểm tra trước khi gọi là môi trường tái lập được. Không sao chép site-packages của Python 3.11 sang 3.13.

## 3. Arduino và firmware

| Thành phần | Kết quả |
|---|---|
| Arduino IDE | **2.3.10**, đọc từ package metadata trong thư mục cài |
| Arduino CLI đi kèm | **1.5.1**, chạy lệnh version thành công |
| ESP32 core | **3.3.12**; đã compile firmware nền thành công với header placeholder, chưa upload |
| Board chọn trong IDE | Người dùng xác nhận **ESP32 Dev Module**; chưa đọc nhận dạng chip trên thiết bị |
| COM chọn trong IDE | Người dùng xác nhận **COM7 — Serial Port (USB)**; registry cũng đã xuất hiện COM7 khi kiểm tra lại |
| Flash size / partition / Erase All Flash | Chưa xác nhận từ board/IDE; giữ cấu hình cũ khi có dữ liệu cần giữ |
| Firmware hiện có | Wearable; yêu cầu MPU khỏe để thu; chưa có HOME_ASSESSMENT |
| Serial | 9600 baud theo mã nguồn |
| Raw layout | Version 1, 12.632 byte theo static_assert |

Thư viện tìm thấy trong `C:\Users\Admin\Documents\Arduino\libraries`: Adafruit BusIO **1.17.4**, GFX **1.13.0**, seesaw **1.7.9**, ST7735/ST7789 **1.12.0**, SD **1.3.0**.

Ban đầu chưa thấy đủ thư viện. Sau khi người dùng cài đặt, đã kiểm tra lại `library.properties` trong sketchbook được cấu hình tại `C:\Users\Admin\Documents\Arduino`, xác nhận:

| Thư viện cần cho firmware | Phiên bản đã tìm thấy |
|---|---|
| SparkFun MAX3010x Pulse and Proximity Sensor Library | 1.1.2 |
| Adafruit MLX90614 Library | 2.1.7 |
| Adafruit BusIO | 1.17.4 |
| PubSubClient | 2.8 |
| ArduinoJson | 7.4.3 |

Đã đủ danh mục thư viện theo hướng dẫn. [Kết quả biên dịch](KET_QUA_BIEN_DICH.md): PASS, sketch 82%, global variables 21%, chỉ compile với cấu hình mẫu; chưa upload hoặc thử kết nối.

## 4. Phần cứng

Người dùng xác nhận có đầy đủ bộ thiết bị vào 29/11/2026; sau đó xác nhận đã cắm USB, mở Arduino IDE và chọn ESP32 Dev Module / COM7 — Serial Port (USB). Chưa xác minh model chip, ảnh đấu nối hoặc tình trạng hoạt động cảm biến.

| Hạng mục | Theo source/tài liệu | Xác minh thật |
|---|---|---|
| ESP32 | Dev Module/WROOM dự kiến | Chưa biết model/flash |
| MAX30102 | I2C 0x57, SDA21/SCL22 | Chưa scan |
| MLX90614 | I2C 0x5A, SDA21/SCL22 | Chưa scan |
| MPU | Địa chỉ 0x68, ID hỗ trợ theo firmware | Chưa đọc WHO_AM_I |
| LED | Đỏ26, xanh lá27, xanh dương32 | Chưa đối chiếu dây |
| Nút | GPIO33, active LOW | Chưa thử |
| Còi | GPIO25, active LOW | Chưa thử |
| Nguồn/cáp/gá | Cần xác minh USB dữ liệu và nguồn thực tế | Chưa kiểm tra |

Lần kiểm tra đầu registry có COM3/COM4/COM5/COM6; lần kiểm tra sau khi người dùng cắm mạch đã có thêm **COM7**. Cổng ESP32 được xác định dựa trên xác nhận trong IDE của người dùng, chưa mở Serial hoặc đọc chip. Truy vấn Win32_SerialPort qua CIM trước đó không thực hiện được. Không mở các COM khác để đoán thiết bị.

## 5. Cấu hình và vị trí dịch vụ

| Mục | Hiện trạng | Việc cần làm |
|---|---|---|
| Collector | `iot_lab/collector.py`, dự kiến chạy trên máy Windows này | Khôi phục môi trường trước chạy |
| App | `iot_lab/web.py`, launcher run.bat, URL mặc định localhost:8501 | Chưa mở hoặc kiểm tra |
| MongoDB | .env có URI không phải loopback; chưa kiểm tra kết nối/quyền | Xác minh DB thử riêng trước ghi |
| MQTT | .env vẫn có placeholder host/user/password/client ID; người dùng chưa rõ broker cũ vì do người khác cấu hình | Cần lấy lại thông tin broker và xác minh quyền/cách ly trước chạy |
| `iot_lab/.env` | Có; chỉ kiểm tra trạng thái trường, không xuất giá trị | Không tự ghi đè |
| `WiFiConfig.h` | Đã tạo bản riêng từ WiFiConfig.example.h, chỉ chứa placeholder | Điền SSID/password Wi-Fi tại máy trước chạy thật |
| `MqttCloud.h` | Đã tạo bản riêng từ MqttCloud.example.h, chỉ chứa placeholder | Điền broker/user/password/CA thật trước chạy; chưa dùng để kết nối |
| .gitignore | Có rule bỏ qua cả .env và hai header riêng | Giữ secret ngoài Git |

Lần kiểm kê đầu chưa quan sát thấy tiến trình có tên python/arduino/mongod/mosquitto qua Get-Process; sau đó người dùng xác nhận đã mở Arduino IDE. Chưa kiểm tra lại tiến trình. Chưa kết nối broker/Atlas, chưa phát MQTT, chưa điều khiển mạch.

## 6. Cách ly môi trường thử — đã chuẩn bị mẫu, chưa kích hoạt

- Mẫu: [CAU_HINH_THU_NGHIEM.env.example](CAU_HINH_THU_NGHIEM.env.example).
- Device ID dự kiến: `TEST-HOME-01`; source hiện vẫn là `esp32-01`, chưa sửa.
- Database dự kiến: `signal_lab_home_test`; chưa tạo trên server.
- Collector client ID dự kiến: `signal-lab-home-test-collector`; chỉ chạy một collector thử.
- Raw subscription dự kiến: `iot/TEST-HOME-01/raw`. Collector hiện còn subscribe event/control_ack dạng wildcard; cần broker/account/ACL thử riêng và xác minh toàn bộ subscription trước chạy. Không chỉ đổi raw topic rồi tuyên bố đã cách ly.
- Mẫu không được app tự đọc. `config.py` đang đọc `iot_lab/.env` và biến môi trường; cần quy trình nạp cấu hình thử được xác minh ở bước cấu hình tiếp theo.
- Không copy mẫu đè .env thật, không dùng credential sản xuất cho thử reset/replay và không đoán CA/host.

## 7. Việc tiếp theo để đóng BASE-01

1. Xác nhận commit hoặc ngày/tên tài liệu báo cáo giữa kỳ.
2. Đã xác nhận board chọn trong IDE là ESP32 Dev Module và COM7; còn ghi flash/partition và sketchbook từ IDE, chưa cần upload để kiểm kê.
3. Chuẩn bị Python runtime/venv mới hoạt động, dependency phù hợp; ghi kết quả kiểm tra.
4. Đã xác minh đủ thư viện Arduino sau cài đặt; kiểm tra kết quả biên dịch riêng.
5. Bổ sung cấu hình riêng và broker/DB thử đã cách ly; kiểm tra trước phát lệnh/ghi dữ liệu.
6. Hoàn thiện baseline rồi thực hiện BASE-03 thu một phiên thật. BASE-03 có tracker riêng, không đánh dấu xong từ hồ sơ kiểm kê này.

**Trạng thái BASE-01: DOING.** Đã có inventory và nhánh riêng; chưa đạt điều kiện dựng lại môi trường vì còn các mục trên.

## 8. Cập nhật sau kiểm kê ban đầu

Các mục Python/MQTT/MongoDB ở trên phản ánh lúc kiểm kê ban đầu. Sau đó đã tạo .venv-home hoạt động, cài dependency, đồng bộ MQTT từ firmware và kết nối/khởi tạo database Atlas mới `signal_lab_home` thành công. Xem [kết quả cập nhật](KET_NOI_ATLAS_MOI.md). Không còn coi Python bị hỏng là phần chưa xử lý; .venv cũ chỉ được giữ nguyên làm hiện trạng cũ.
