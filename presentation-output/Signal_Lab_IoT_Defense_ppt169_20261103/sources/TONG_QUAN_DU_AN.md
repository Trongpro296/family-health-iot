# Signal Lab — Tài liệu tổng quan và bàn giao dự án

Cập nhật ngày **03/11/2026**, đối chiếu mã nguồn tại commit **`2d28146`**.

Tài liệu dành cho người mới tiếp nhận dự án, người vận hành, người phát triển và người cần nắm bối cảnh trước khi đọc mã nguồn. Các giá trị cấu hình bên dưới là giá trị của phiên bản này; ví dụ không chứa tài khoản hoạt động hoặc dữ liệu người đo thật.

**Cách đọc:** đọc mục 1–4 để hiểu hệ thống; mục 5–10 để hiểu cách hoạt động và tính toán; mục 11–15 để cài đặt, vận hành, kiểm thử; mục 16–19 để bảo trì và phát triển tiếp.

## 1. Dự án làm gì?

Signal Lab là mô hình IoT thu thập **tín hiệu PPG hai kênh IR/RED và nhiệt độ theo phiên**, truyền qua Internet, lưu MongoDB và quan sát bằng dashboard Streamlit.

Một lượt hoạt động thông thường:

1. ESP32 kiểm tra dữ liệu còn chờ trong flash và gửi các phiên tồn trước.
2. Người đo đặt ngón tay lên MAX30102; GY-906 hướng vào bề mặt cần đo nhiệt độ.
3. ESP32 thu 1.500 cặp IR/RED, đầu ra danh định 100 Hz, tương đương khoảng 15 giây; nhiệt độ đọc khoảng mỗi giây.
4. Thiết bị lưu phiên hoàn tất vào LittleFS rồi gửi thành 30 gói MQTT.
5. Collector Python kiểm tra, lưu dữ liệu gốc đã chuẩn hóa vào MongoDB và trả ACK cho từng gói.
6. ESP32 chỉ xóa tệp sau đủ 30 ACK, báo hoàn tất rồi deep sleep.
7. Dashboard đọc phiên đã lưu, hiển thị raw và tính nhịp mạch, SpO₂ thử nghiệm, trung vị nhiệt độ bề mặt khi người dùng xem.

### Những gì đã hiện thực

- Firmware đọc cảm biến, kiểm tra tiếp xúc và lỗi thu, lưu flash, gửi lại, chờ ACK, điều khiển còi và deep sleep.
- MQTT Internet qua TLS, có kiểm tra CA và hostname.
- Collector xác thực cấu trúc dữ liệu, nhận diện bản gửi lại, xử lý xung đột nội dung và lưu MongoDB.
- Năm collection phục vụ dữ liệu gốc, Time-Series, tiền xử lý và báo cáo lỗi.
- Dashboard chọn thiết bị/phiên, xem sóng, phân tích, đặt ngưỡng đồ thị, xuất CSV và JSON.
- Thuật toán nghiên cứu `ppg-research-v1` với các cổng chất lượng tín hiệu.
- Tiền xử lý riêng bằng IQR, rolling mean, sai phân, Min–Max và resample nhiệt độ.
- Dữ liệu minh họa, chương trình phát MQTT mô phỏng và bộ kiểm thử phần mềm.

### Phạm vi và giới hạn

- Đây là **nguyên mẫu nghiên cứu**, chưa xác nhận độ chính xác y khoa hoặc khả năng chẩn đoán bệnh.
- SpO₂ là ước tính **chưa hiệu chuẩn** theo module và phép lọc hiện tại.
- Nhịp mạch từ PPG không phải ECG; chưa có số liệu đối chiếu trên người trong tài liệu bàn giao này.
- GY-906 đo nhiệt độ vật thể/bề mặt, không mặc định là thân nhiệt trung tâm.
- Thiết bị thu theo phiên rồi ngủ, không theo dõi liên tục giữa hai phiên.
- MQTT cloud và MongoDB Atlas có thể truy cập qua Internet; **dashboard mặc định vẫn chạy local**, chưa phải website công khai.
- Không có tài khoản người dùng và phân quyền bên trong dashboard ở phiên bản hiện tại.

## 2. Kiến trúc tổng thể và trách nhiệm từng thành phần

```mermaid
flowchart LR
    MAX[MAX30102<br/>IR và RED] -->|I2C| ESP[ESP32]
    MLX[GY-906 / MLX90614<br/>Nhiệt độ] -->|SMBus trên bus dùng chung| ESP
    ESP <--> FS[LittleFS<br/>Phiên chờ gửi]
    ESP -->|raw MQTT/TLS| BROKER[Broker MQTT Cloud]
    BROKER -->|raw| COL[Collector Python]
    COL -->|Lưu gốc trước ACK| INBOX[MongoDB raw_inbox]
    INBOX -->|Projection qua Collector| TS[MongoDB raw_timeseries]
    COL -->|ACK ứng dụng| BROKER
    BROKER -->|ACK| ESP
    TS --> WEB[Dashboard Streamlit]
    WEB --> PHY[Phân tích khi xem<br/>physiology.py]
    TS --> PRE[Tiền xử lý riêng<br/>preprocess.py]
    PRE --> PTS[processed_timeseries]
    PTS --> WEB
```

| Thành phần | Trách nhiệm | Điều không nên hiểu nhầm |
|---|---|---|
| ESP32 | Thu cảm biến, giữ phiên, truyền và xác nhận | Không tính BPM/SpO₂ trong firmware hiện tại |
| Broker MQTT | Chuyển thông điệp giữa thiết bị và Collector | Nhận thông điệp chưa đồng nghĩa dữ liệu đã vào MongoDB |
| Collector | Kiểm tra, lưu raw, loại trùng, trả ACK và projection | Không thực hiện thuật toán sinh lý |
| MongoDB | Giữ lịch sử theo chính sách lưu giữ | Mặc định có TTL, không phải lưu vĩnh viễn |
| Streamlit | Đọc, trực quan hóa và tính ước tính khi xem | Không tự ghi các ước tính mới vào MongoDB |
| `preprocess.py` | Tạo bản biến đổi lưu riêng | Là luồng khác với phân tích trên dashboard |

Máy tính và ESP32 không cần cùng Wi-Fi nếu đều truy cập được broker Internet. Trong phương án Atlas, máy Collector và máy người xem cũng không cần chung mạng nội bộ.

## 3. Cấu trúc mã nguồn và thứ tự đọc

```text
IOT/
├── README.md
├── TONG_QUAN_DU_AN.md                       # Tài liệu này
├── HUONG_DAN_CAI_DAT_VA_NAP_CODE.md          # Hướng dẫn vận hành chi tiết
├── firmware/HealthRawDirect/
│   ├── HealthRawDirect.ino                 # Điều khiển toàn bộ lượt chạy ESP32
│   ├── FirmwareTypes.h                     # Cấu trúc phiên, hằng số, CRC
│   ├── WiFiConfig.example.h                # Mẫu Wi-Fi
│   └── MqttCloud.example.h                 # Mẫu broker/TLS
├── iot_lab/
│   ├── config.py                          # Đọc .env
│   ├── model.py                           # Kiểm tra, chuẩn hóa, định danh và digest
│   ├── collector.py                       # Nhận MQTT, lưu, ACK và projection
│   ├── storage.py                         # MongoDB và truy vấn loại trùng
│   ├── frames.py                          # Tái dựng phiên, khoảng thiếu, mốc nhiệt độ
│   ├── physiology.py                      # Ước tính nghiên cứu khi xem
│   ├── preprocess.py                      # Tiền xử lý lưu riêng
│   ├── web.py                             # Dashboard
│   ├── demo.py                            # Sinh dữ liệu minh họa trong bộ nhớ
│   ├── simulate.py                        # Phát dữ liệu giả qua MQTT thật
│   ├── configure_mqtt_cloud.py             # Ghi cấu hình broker cho Python và ESP32
│   ├── check_connection.py                # Kiểm tra MongoDB, tùy chọn khởi tạo schema
│   ├── check_mqtt.py                      # Kiểm tra kết nối và subscribe broker
│   ├── run.bat / run_collector.bat         # Lệnh chạy Windows
│   ├── .env.example                       # Mẫu cấu hình Python
│   ├── requirements.txt                   # Khoảng phiên bản dependency hỗ trợ
│   ├── requirements.lock.txt              # Phiên bản môi trường được ghi nhận
│   ├── ANALYSIS.md                         # Cách tính và giới hạn bản nghiên cứu
│   ├── MQTT_INTERNET.md                    # Hướng dẫn MQTT; có phần viết cho MongoDB local
│   └── tests/                             # Kiểm thử phần mềm và script kiểm tra UI
└── docs/
    ├── RESEARCH_PPG_MAX30102_MLX90614.md
    └── THUAT_TOAN_BPM_SPO2_VA_NGUONG_THAM_KHAO.md
```

`WiFiConfig.h`, `MqttCloud.h` và `iot_lab/.env` là các tệp riêng trên máy, không đi theo Git. `iot_lab/data/` được tạo khi cần lưu CA và ngưỡng đồ thị; nó **không phải thư mục lưu database MongoDB**. Các bản báo cáo Word và `report-work/` là sản phẩm làm tài liệu/kiểm thử cục bộ, không phải thành phần cần chạy hệ thống.

Thứ tự đọc code được đề xuất: `FirmwareTypes.h` → firmware → `model.py` → `storage.py` → `collector.py` → `frames.py` → `physiology.py` → `web.py` → `preprocess.py` → tests.

Một số tài liệu nghiên cứu cũ chứa phương án đề xuất chưa triển khai. Khi có khác biệt, đối chiếu code hiện tại, `ANALYSIS.md` và hướng dẫn cài đặt tổng hợp; không coi mọi phương án trong `docs/` là tính năng đang chạy.

## 4. Phần cứng và thông số thu nhận

### 4.1. Linh kiện và đấu nối

| Linh kiện | Vai trò | Kết nối trong firmware |
|---|---|---|
| ESP32 Dev Module/WROOM | Điều khiển, Wi-Fi, flash và sleep | Board cần phù hợp cấu hình Arduino |
| MAX30102 | PPG đỏ và hồng ngoại | SDA GPIO21, SCL GPIO22, địa chỉ `0x57` |
| GY-906/MLX90614 | Nhiệt độ vật thể và cảm biến | Chung SDA/SCL, địa chỉ `0x5A` |
| Còi chủ động | Báo trạng thái | IO GPIO25, mức bật hiện tại `LOW` |
| Nguồn, cáp USB dữ liệu, dây nối | Cấp nguồn, nạp và kết nối | Các module dùng GND chung |

GPIO I2C của ESP32 dùng logic 3,3 V. Điện áp cấp, điện trở kéo lên và khả năng điều khiển còi phải đúng module thực tế; không mặc định mọi GY-906/MAX30102 dùng cùng sơ đồ nguồn. Không kéo SDA/SCL lên 5 V hoặc cấp tải còi dòng lớn trực tiếp từ GPIO. Chân INT của MAX30102 không được firmware hiện tại sử dụng.

### 4.2. Thông số hiện tại

| Thông số | Giá trị | Nơi định nghĩa |
|---|---|---|
| Bus I2C | 100 kHz | `setup()` trong firmware |
| Kênh quang học | RED + IR | Cấu hình MAX30102 |
| Tốc độ chuyển đổi cấu hình | 400 mẫu/giây | `maxSensor.setup(...)` |
| Số mẫu lấy trung bình FIFO | 4 | Cấu hình MAX30102 |
| Tốc độ đầu ra danh định | 100 cặp/giây | `SAMPLE_HZ` |
| Số cặp mỗi phiên | 1.500 | `SESSION_PAIRS` |
| Số cặp mỗi gói | 50 | `PAIRS_PER_BATCH` |
| Số gói mỗi phiên | 30 | `SESSION_BATCHES` |
| Thời gian thu danh định | Khoảng 15 giây | 1.500 / 100, chưa tính chờ và truyền |
| Chu kỳ đọc nhiệt độ | Khoảng 1 giây | Vòng thu |
| Số lần nhiệt độ hợp lệ trong tệp | Tối thiểu 5, tối đa 16 | `FirmwareTypes.h` |
| Ngưỡng IR tiếp xúc | Lớn hơn 50.000 | `FINGER_THRESHOLD` |
| Thời gian tiếp xúc ổn định | 1.000 ms | `CONTACT_STABLE_MS` |
| Gián đoạn phục vụ FIFO tối đa | 100 ms | `MAX_DRAIN_GAP_US` |
| Serial Monitor | 9.600 baud | Firmware |

“Raw” trong dự án là đầu ra số của cảm biến sau cấu hình lấy trung bình phần cứng, chưa qua xử lý PPG của backend. Đó không phải tín hiệu trước mọi hình thức lọc/lấy trung bình của chip.

Ngưỡng IR chỉ hỗ trợ nhận biết tiếp xúc. Vượt ngưỡng không chứng minh tín hiệu có dạng sóng tốt. Nhiệt độ thực tế không nhất thiết có đúng 15 lần đọc dù thời gian thu danh định là 15 giây.

## 5. Firmware và một lượt hoạt động

```text
BOOT
  → kiểm tra cấu hình, mount LittleFS, kiểm tra/khôi phục tệp
  → nếu có backlog: gửi trước
      → chưa hết backlog: giữ tệp → báo offline/lỗi → SLEEP
      → hết backlog: tiếp tục
  → tắt Wi-Fi, khởi tạo cảm biến
  → chờ tiếp xúc ổn định và nhiệt độ hợp lệ
  → thu 1.500 cặp vào RAM
      → mất tiếp xúc/lỗi thu: bỏ phiên RAM dở và chờ thu lại
  → dừng MAX30102
  → ghi .tmp → đóng → kiểm tra cấu trúc và CRC → đổi thành .ready
  → gửi từng gói, chờ ACK và gửi lại nếu cần
      → đủ 30 ACK: xóa tệp → còi hoàn tất → SLEEP
      → chưa đủ: giữ tệp → còi offline/lỗi → SLEEP
```

### 5.1. Những điều cần biết khi vận hành

- Không bật mạng hoặc ghi flash trong giai đoạn thu mẫu. Cách này giảm việc cạnh tranh với vòng đọc FIFO nhưng không bảo toàn phiên RAM nếu mất điện.
- Firmware kiểm tra FIFO tràn, lỗi I2C, thời gian phục vụ FIFO và mất tiếp xúc; các lỗi này làm phiên đang thu bị khởi tạo lại.
- Mỗi phiên có `session_id` gồm thiết bị, phần ngẫu nhiên và số lượt thu. Tệp giữ nguyên ID khi replay.
- `RawSession` có kích thước 12.632 byte, chứa mẫu, nhiệt độ, metadata và CRC32.
- Tệp có dạng `/raw_<session_id>.tmp` và `/raw_<session_id>.ready`.
- Tệp tạm đầy đủ, đúng CRC và cấu trúc có thể được đổi sang `.ready`. Tệp sai được giữ để kiểm tra; lỗi flash ngăn bắt đầu phiên mới.
- LittleFS không tự format khi mount lỗi. Firmware chờ lệnh `FORMAT` qua Serial; chỉ dùng khi chắc chắn không có dữ liệu cần giữ.
- Giữ tối đa tám phiên; không ghi đè phiên chưa xác nhận. Có backlog chưa gửi hết thì không thu thêm, kể cả flash còn chỗ.

### 5.2. Gửi lại và sleep

| Tham số | Giá trị |
|---|---|
| Thử gửi lại gói chưa ACK | Sau khoảng 2 giây |
| Giới hạn chờ một gói | 30 giây |
| Ngân sách một lượt replay/upload | 300 giây; có thể dừng sớm ở giới hạn gói |
| Đánh thức bằng timer | Không có |
| Chạy lượt tiếp | RESET/EN hoặc tắt/bật nguồn |

Không có bitmap ACK được ghi bền vững cho từng gói. Sau reset, một phiên còn tệp có thể gửi lại từ đầu; backend phải chấp nhận các bản gửi lại giống nhau. Mất nguồn sau đủ ACK nhưng trước xóa tệp cũng dẫn đến gửi lại thay vì mất phiên.

Deep sleep không cắt nguồn vật lý toàn bộ mạch. MAX30102 được shutdown; GY-906 có thể vẫn có nguồn. Chưa có kết quả đo dòng để suy ra thời lượng pin.

### 5.3. Nhịp còi

| Trạng thái | Nhịp |
|---|---|
| Chờ tiếp xúc hoặc đang thu | 100 ms bật → 100 ms nghỉ → 100 ms bật → 1.000 ms nghỉ, lặp |
| Gửi/chờ ACK | 150 ms mỗi 1.000 ms |
| Hoàn tất | Kêu dài 2 giây rồi tắt và sleep |
| Offline/còn phiên chờ | Hai tiếng ngắn rồi sleep |
| Lỗi | Ba tiếng ngắn rồi sleep |

Task còi chạy riêng bằng FreeRTOS. Module kích HIGH cần đổi `BUZZER_ON_LEVEL`; trạng thái tắt GPIO được giữ trước khi sleep.

## 6. Giao thức dữ liệu và ý nghĩa thời gian

### 6.1. Topic và QoS

| Hướng | Topic | Thiết lập hiện tại |
|---|---|---|
| ESP32 → Collector | `iot/<device_id>/raw` | ESP32 dùng `publish()` QoS 0 |
| Collector đăng ký dữ liệu | `iot/+/raw` | Yêu cầu QoS 1; không nâng gói QoS 0 thành QoS 1 |
| Collector → ESP32 | `iot/<device_id>/ack` | Publish QoS 1, `retain=False` |
| ESP32 đăng ký ACK | Topic ACK của phiên đang gửi | Yêu cầu QoS 1 |
| Simulator → Collector | `iot/simulator/raw` | Publish QoS 1 |

Độ tin cậy của firmware dựa trên **flash + retry + ACK ứng dụng**, không dựa vào nhận định rằng mọi chặng đều QoS 1. ACK của MQTT và ACK ứng dụng là hai lớp khác nhau.

### 6.2. Các trường gói firmware hiện tại

| Trường | Ý nghĩa |
|---|---|
| `schema_version` | Firmware phát giá trị `2`; validator chưa thực hiện kiểm tra schema version chặt |
| `device_id`, `session_id` | Nhận diện thiết bị và phiên |
| `batch_index`, `batch_total` | Gói 1–30, tổng 30 |
| `sample_start_index` | Vị trí mẫu đầu, từ 0; phiên chuẩn: `(batch_index - 1) * 50` |
| `sample_count` | 50 với firmware hiện tại |
| `sample_rate_hz` | 100, là đầu ra danh định |
| `ir`, `red` | Hai mảng cùng chiều dài, số đếm ADC |
| `object_temp`, `ambient_temp` | Nhiệt độ vật thể và cảm biến, đơn vị °C |
| `temperature_at_ms` | Mốc lần đọc nhiệt độ theo uptime thiết bị |
| `start_read_us`, `end_read_us` | Mốc đọc đầu/cuối của gói theo `micros()` |
| `clock` | `device_uptime` |
| `clock_synced` | `false` trong payload firmware hiện tại |
| `gap_detected` | `false` cho phiên đã hoàn tất; lỗi thu làm firmware thu lại |

Ví dụ dưới đây là **gói tổng hợp để minh họa cấu trúc**, không phải dữ liệu đo. Mảng có đủ 50 phần tử nhưng dạng sóng này không dùng để xác nhận thuật toán sinh lý.

```json
{
  "schema_version": 2,
  "device_id": "esp32-01",
  "session_id": "esp32-01-aabbccdd11223344-1",
  "batch_index": 1,
  "batch_total": 30,
  "sample_start_index": 0,
  "sample_count": 50,
  "sample_rate_hz": 100,
  "object_temp": 34.2,
  "ambient_temp": 28.0,
  "temperature_at_ms": 5000,
  "start_read_us": 5000000,
  "end_read_us": 5490000,
  "clock": "device_uptime",
  "clock_synced": false,
  "gap_detected": false,
  "ir": [
    81000, 81001, 81002, 81003, 81004, 81005, 81006, 81007, 81008, 81009,
    81010, 81011, 81012, 81013, 81014, 81015, 81016, 81017, 81018, 81019,
    81020, 81021, 81022, 81023, 81024, 81025, 81026, 81027, 81028, 81029,
    81030, 81031, 81032, 81033, 81034, 81035, 81036, 81037, 81038, 81039,
    81040, 81041, 81042, 81043, 81044, 81045, 81046, 81047, 81048, 81049
  ],
  "red": [
    70000, 70001, 70002, 70003, 70004, 70005, 70006, 70007, 70008, 70009,
    70010, 70011, 70012, 70013, 70014, 70015, 70016, 70017, 70018, 70019,
    70020, 70021, 70022, 70023, 70024, 70025, 70026, 70027, 70028, 70029,
    70030, 70031, 70032, 70033, 70034, 70035, 70036, 70037, 70038, 70039,
    70040, 70041, 70042, 70043, 70044, 70045, 70046, 70047, 70048, 70049
  ]
}
```

ACK tương ứng:

```json
{
  "device_id": "esp32-01",
  "session_id": "esp32-01-aabbccdd11223344-1",
  "batch_index": 1,
  "sample_count": 50,
  "saved": true
}
```

Firmware đối chiếu topic, phiên, chỉ số gói, số mẫu và `saved=true` khi đã gửi gói. Nếu `device_id` có trong ACK và là chuỗi thì phải khớp; Collector hiện luôn gửi trường này. Nhận ACK không đúng không làm hoàn tất gói.

### 6.3. Thời gian không được đánh đồng

- `sample_start_index / sample_rate_hz` tạo trục thời gian **tương đối tái dựng**, không phải timestamp độc lập của mỗi mẫu.
- `millis()`/`micros()` thuộc uptime thiết bị; có thể reset khi khởi động và không phải giờ UTC.
- `ts` trong bản ghi MongoDB là thời điểm Collector tiếp nhận và chuẩn hóa gói theo UTC.
- Một lần nhiệt độ có thể đi cùng nhiều gói PPG. Giá trị được chọn theo vị trí mẫu; biểu đồ nhiệt độ không có độ phân giải thời gian như từng mẫu PPG.
- ESP32 đồng bộ NTP để kiểm tra chứng chỉ TLS, nhưng vẫn phát `clock_synced=false` cho phiên. Không suy ra timestamp UTC cho lần lấy mẫu từ việc TLS đã kết nối.
- Collector chỉ tính `e2e_ms` khi có `sent_at_ms`, cờ đồng bộ và độ tuổi không âm. Firmware hiện chưa cung cấp điều kiện đó; Simulator có cung cấp. Chỉ số này không bao gồm toàn bộ quá trình thu hoặc vòng ACK.

## 7. Collector, kiểm tra và cơ chế lưu trước ACK

### 7.1. Đường đi của một gói

```text
MQTT callback
  → model.validate(payload, topic)
  → storage.save_raw(record)
      → lưu mới thành công hoặc đã tồn tại cùng nội dung
  → phát ACK ứng dụng
  → xác nhận MQTT nhận nếu gói có QoS
  → project_pending(): đưa dữ liệu từ inbox sang Time-Series
  → ghi log thời gian xử lý
```

Collector khởi tạo schema, xử lý projection còn chờ rồi đăng ký topic. Chương trình dùng Paho MQTT callback API v2, `clean_session=False`, `manual_ack=True` và có vòng kết nối lại.

### 7.2. Validator thực hiện gì?

`model.py` hỗ trợ payload trực tiếp, wrapper `raw_batch` và định dạng cũ `ppg_raw`. Các dạng này được chuyển về một cấu trúc chung.

- Topic phải đúng `iot/<device_id>/raw`; định danh thiết bị trong nội dung phải phù hợp topic.
- IR/RED phải là hai mảng cùng chiều dài, từ 1 đến 500 mẫu/gói theo validator tổng quát.
- Mẫu ADC là số nguyên 0–262.143; không nhận bool, số âm, số thực hoặc NaN.
- `sample_count`, nếu gửi, phải khớp chiều dài mảng.
- Tần số nhận trong khoảng 1–3.200 Hz; chỉ số gói và tổng gói từ 1 đến 200.
- `sample_start_index` phải phù hợp chỉ số gói và chiều dài mảng; thứ tự đến qua mạng không bắt buộc tăng dần.
- Nhiệt độ, nếu có, phải hữu hạn và trong miền kiểm tra: vật thể −70 đến 380 °C, môi trường −40 đến 125 °C. Đây là miền chấp nhận dữ liệu, không phải khoảng sinh lý.
- Giới hạn payload đầu vào dạng chuỗi/bytes là 64.000 đơn vị chiều dài theo code.

Validator chưa kiểm tra chặt mọi trường metadata, chưa bắt buộc mọi gói đúng cấu hình 30 × 50 và chưa xác nhận chất lượng PPG. Không gọi gói JSON hợp lệ là phép đo sinh lý đạt chất lượng.

### 7.3. Nhận diện trùng và xung đột

```text
identity = device_id + "|" + session_id + "|" + batch_index
_id      = SHA-256(identity)
digest   = SHA-256(JSON dữ liệu đã chuẩn hóa với thứ tự khóa cố định)
```

- Cùng định danh và cùng `digest`: bản gửi lại hợp lệ, có thể ACK tiếp.
- Cùng định danh nhưng `digest` khác: xung đột, bị từ chối, không phát ACK thành công.
- Thời điểm gửi lại `sent_at_ms` không làm đổi digest nội dung.
- Hash và CRC phục vụ kiểm tra/nhận diện; chúng không thay thế xác thực người gửi hoặc mã hóa dữ liệu.

`raw_inbox` giữ dữ liệu **đã chuẩn hóa**, không lưu nguyên byte JSON. Trường ngoài cấu trúc chuẩn không nhất thiết được giữ lại.

### 7.4. Ý nghĩa chính xác của “lưu bền vững”

`save_raw()` dùng `WriteConcern(w=1, j=True)`: xác nhận từ một thành viên và yêu cầu journal. Nó **không phải xác nhận majority**; write concern đặt tại collection này có thể khác `w=majority` trong URI kết nối.

ACK được phát sau khi inbox đã có gói. Projection sang `raw_timeseries` diễn ra sau đó, nên dashboard có thể chưa thấy dữ liệu ngay lúc ESP32 nhận ACK. Bước projection không phải một giao dịch nguyên tử cùng ACK.

Nếu projection bị gián đoạn, inbox là nguồn phục hồi khi Collector xử lý lại. Một crash có thể gây bản Time-Series lặp vật lý; reader loại trùng bằng `batch_id`. Đây không phải cam kết exactly-once cho mọi document trong mọi tình huống.

**Chỉ chạy một Collector** cho pipeline hiện tại. Không nhân bản tiến trình để tăng tải nếu chưa thiết kế cơ chế phối hợp và kiểm thử đồng thời.

## 8. MongoDB và chính sách lưu giữ

| Collection | Kiểu/vai trò | Nội dung đáng chú ý |
|---|---|---|
| `raw_inbox` | Collection thông thường, nguồn phục hồi | `_id`, `digest`, `ts`, `meta`, `session_id`, `data`, `projected`, `expires_at` |
| `raw_timeseries` | Time-Series dữ liệu gốc chuẩn hóa | `timeField=ts`, `metaField=meta`, `granularity=seconds`, `batch_id` |
| `processed_timeseries` | Time-Series kết quả tiền xử lý | Bảng mẫu biến đổi, nhiệt độ resample, quality, phiên bản và input hash |
| `processed_registry` | Registry tiền xử lý | Khóa theo thiết bị/phiên/phiên bản, `input_hash`, thời điểm hết hạn |
| `quarantine` | Báo cáo thông điệp bị từ chối | Topic, lý do tối đa 300 ký tự, số byte, timestamp; không giữ nguyên payload |

Một document raw Time-Series tương ứng **một gói có mảng mẫu**, không phải một document cho từng mẫu.

`RETENTION_DAYS` mặc định 7 và hợp lệ từ 1 đến 3.650 ngày:

- Time-Series dùng `expireAfterSeconds`; `setup()` có thể cập nhật chính sách này nếu có quyền.
- Inbox và registry dùng `expires_at` được tính lúc ghi.
- Báo cáo quarantine có thời hạn bảy ngày cố định trong code.
- Xóa TTL diễn ra bất đồng bộ. Không coi TTL là xóa tức thì đúng từng giây.
- Đổi `RETENTION_DAYS` không tự tính lại `expires_at` của mọi document inbox/registry cũ.

Đổi `MONGO_URI` từ local sang Atlas chỉ đổi nơi kết nối, không tự chuyển lịch sử cũ. Dashboard chủ yếu đọc `raw_timeseries` và `processed_timeseries`; inbox tồn tại chưa đồng nghĩa danh sách thiết bị đã cập nhật.

**Các ước tính từ `physiology.py` chưa được lưu vào collection nào.** Muốn giữ kết quả cần tải JSON hoặc phát triển cơ chế lưu riêng có phiên bản.

## 9. Tái dựng, tiền xử lý và phân tích chỉ số

### 9.1. `frames.py`: tái dựng một phiên

- Sắp xếp gói theo vị trí mẫu, mở rộng mảng IR/RED thành bảng có `index`, `t`, `ir`, `red`, `segment`.
- Không đếm lại chỉ số mẫu đã gặp; ghi cảnh báo chồng mẫu.
- Tách `segment` khi thiếu vị trí hoặc có cờ gián đoạn.
- Phân biệt lần đọc nhiệt độ theo mốc `temperature_at_ms` để hạn chế đếm lặp.
- Trả bảng mẫu, bảng nhiệt độ và quality gồm `expected`, `count`, `complete`, `rate`, `warnings`.
- `complete=true` đòi hỏi đúng tập chỉ số kỳ vọng, có dữ liệu và không có cảnh báo; chưa đánh giá dạng sóng.

### 9.2. `preprocess.py`: tiền xử lý lưu riêng

Phiên bản `lab-preprocess-v1`, chỉ chạy khi người vận hành gọi lệnh, cần quyền ghi database.

| Phép xử lý | Cách hiện thực |
|---|---|
| IQR | Gắn cờ ngoại lệ, không tự xóa đỉnh PPG |
| Rolling mean | Cửa sổ 5 mẫu, theo từng segment |
| Delta | Sai phân theo từng segment |
| Min–Max | Chuẩn hóa từng kênh để khảo sát |
| Nhiệt độ | Resample 1 giây; chỉ nội suy một ô thiếu đơn lẻ bên trong, giữ cờ thiếu |
| Lưu kết quả | `processed_timeseries`, kèm quality, version và input hash |

Nếu registry đã có cùng phiên bản và input hash, script bỏ qua lần xử lý lặp. Raw không bị sửa. Bản Min–Max/rolling này **không được dùng làm đầu vào AC/DC** của nhánh SpO₂.

### 9.3. `physiology.py`: điều kiện trước khi ước tính

Phiên bản **`ppg-research-v1`**, chạy tại dashboard trên dữ liệu raw đã tái dựng.

| Cổng kỹ thuật | Điều kiện trong code |
|---|---|
| Tính đầy đủ | `info.complete=true` |
| Tần số | 20–3.200 Hz |
| Độ dài | Tối thiểu 8 giây |
| Liên tục | Chỉ số liên tiếp, đúng một segment |
| Dữ liệu số | IR/RED hữu hạn, lớn hơn 0 và nhỏ hơn 262.143 |
| Dao động raw | Độ lệch chuẩn mỗi kênh ít nhất 1 |
| Chuỗi phẳng | Không có đoạn giá trị bằng nhau kéo dài từ 0,2 giây |
| Biên độ AC | RMS hai kênh ít nhất 1; `AC_IR/DC_IR` ít nhất 0,0001 |

Đầu vào không đạt trả chỉ số `None`/`null` cùng lý do. Đây là các ngưỡng kỹ thuật khởi đầu; chưa có bằng chứng chúng tối ưu cho mọi người hoặc mọi tín hiệu.

### 9.4. Lọc và ước tính nhịp mạch

```text
raw IR/RED
  → giữ DC bằng trung bình raw
  → bỏ xu hướng tuyến tính
  → Butterworth bậc 3, band-pass 0,5–5 Hz, sosfiltfilt hai chiều
  → bỏ 0,75 giây mỗi biên khi tính đại lượng ước tính
  → tự tương quan IR và dò đỉnh ở cả hai cực tính
  → đối chiếu để chấp nhận hoặc từ chối nhịp
```

Các công thức:

```text
IBI_i = (peak[i+1] - peak[i]) / Fs
BPM_peak = 60 / median(IBI)
BPM_auto = 60 * Fs / lag
```

Code tìm chu kỳ trong miền 30–240 bpm. Tự tương quan chọn cực đại sớm nhất trong các ứng viên đạt ít nhất `max(0,5; 0,9 × cực đại tốt nhất)`. Dò đỉnh kiểm tra cả tín hiệu và tín hiệu đảo dấu, yêu cầu ít nhất năm đỉnh và chọn phương án gần kết quả tự tương quan hơn.

Nhịp được chấp nhận khi trong miền mô hình, sai khác hai cách không quá `max(5 bpm; 10% BPM_peak)` và CV của IBI không quá 0,25. Biến thiên khoảng nhịp có thể liên quan đến tín hiệu hoặc nhịp thực; chương trình không xác định nguyên nhân.

Đây là baseline peaks + autocorrelation của dự án, không phải tuyên bố đã triển khai nguyên thuật toán Elgendi hoặc MSPTD. Lọc cả phiên hai chiều không phải xử lý streaming từng mẫu.

### 9.5. SpO₂ thử nghiệm

```text
DC_c = mean(raw_c)
AC_c = RMS(tín hiệu đã detrend/lọc, sau bỏ biên)
R = (AC_RED / DC_RED) / (AC_IR / DC_IR)
SpO2_estimate = -45.060 * R² + 30.354 * R + 94.845
```

Hệ số tham khảo từ [MAX30102_by_RF](https://github.com/aromring/MAX30102_by_RF/blob/master/algorithm_by_RF.cpp). Theo [hướng dẫn hiệu chuẩn của Analog Devices](https://www.analog.com/en/resources/technical-articles/2022/07/16/12/29/guidelines-for-spo2-measurement--maxim-integrated.html), thiết kế quang học và phương pháp xử lý ảnh hưởng đến hiệu chuẩn. Hệ số hiện chưa được hiệu chuẩn lại cho module và định nghĩa AC đang dùng.

Chỉ báo số khi:

- Nhịp mạch đã đạt điều kiện.
- Tương quan AC RED/IR ít nhất 0,8.
- `0,02 < R < 1,84`.
- Kết quả trong `(0; 100]`.

Không ép kết quả về 95–100%. Trong đối tượng kết quả:

- `spo2_valid=true`: chỉ đạt các cổng kỹ thuật trên.
- `calibration_status="unvalidated"`: chưa hiệu chuẩn.
- `clinical_level=null`: không có kết luận lâm sàng.
- Có thể có BPM trong khi SpO₂ vẫn `null`.

### 9.6. Thống kê nhiệt độ

`temperature_summary()` sao chép bảng, loại trùng mốc lần đọc nếu có, lọc giá trị không hữu hạn/ngoài miền và thống kê riêng vật thể, môi trường.

Kết quả gồm trung vị (`value`), trung bình, số mẫu hợp lệ/không hợp lệ, min, max, IQR và `stable`. `stable=true` khi có ít nhất năm lần đọc, IQR ≤0,3 °C và max−min ≤1 °C.

Không âm thầm loại mọi mẫu lệch bằng IQR. Ví dụ 14 lần 34,2 °C và một lần 80 °C cho trung vị 34,2 °C nhưng max vẫn 80 °C và không đạt điều kiện ổn định. Trung vị không chứng minh giá trị 80 °C đúng hoặc sai, cũng không biến nhiệt độ bề mặt thành thân nhiệt.

### 9.7. Quy tắc màu và nhận xét trên giao diện

Bảng dưới đây mô tả **hành vi code**, không phải hướng dẫn chẩn đoán hoặc xác nhận nguyên mẫu đủ độ chính xác để phân tầng nguy cơ.

| Chỉ số có kết quả kỹ thuật | Nhãn Bình thường | Nhãn Cảnh báo | Nhãn Nguy hiểm |
|---|---|---|---|
| Nhịp mạch | 60–100 bpm | Ngoài 60–100, trừ hai vùng lệch lớn | ≤40 hoặc ≥131 bpm |
| SpO₂ ước tính | ≥95% | >92 và <95% | ≤92% |
| Nhiệt độ bề mặt | Không phân loại bằng ngưỡng sốt | Không áp dụng | Không áp dụng |

Nguồn tham khảo và bối cảnh được mô tả trong [ANALYSIS.md](iot_lab/ANALYSIS.md): khoảng nhịp nghỉ từ AHA, mốc lệch lớn pulse từ RCP NEWS2 và mức SpO₂ từ tài liệu NHS theo dõi COVID tại nhà. Các nguồn có mục đích khác nhau; quy tắc dự án không phải tổng NEWS2 và không áp dụng chung cho mọi đối tượng.

Mức tổng hợp lấy mức cao hơn theo thứ tự nhãn khi đủ điều kiện. Nếu chỉ còn một chỉ số và chỉ số đó nằm trong khoảng bình thường, hệ thống không kết luận tổng hợp Bình thường. Nếu thiếu năm lần nhiệt độ vật thể hợp lệ, mức tổng hợp Bình thường cũng bị chặn. Thiếu một chỉ số vẫn có thể giữ mức đối chiếu cao hơn của chỉ số còn lại; mọi trường hợp vẫn không có kết luận y khoa.

## 10. Dashboard và các chức năng người dùng

| Khu vực | Chức năng |
|---|---|
| Thanh bên | Chọn Minh họa/MongoDB, khoảng 1/6/24/168 giờ, tự cập nhật, ngưỡng raw |
| Bộ chọn MongoDB | Chọn thiết bị, phiên đã lưu |
| Ba thẻ chính | Nhịp mạch, SpO₂ thử nghiệm, trung vị nhiệt độ bề mặt |
| Nhận xét tổng hợp | Mức đối chiếu, mô tả chỉ số, giới hạn và lý do từ chối |
| Tab Phân tích | IR đã lọc, nhiệt độ, chất lượng, công thức |
| Tab Dữ liệu thô | IR/RED raw, bảng mẫu, CSV và JSON phân tích |
| Tab Tiền xử lý | Kết quả `preprocess.py` đã lưu |

- Nguồn Minh họa dùng `demo.py`, không đọc cảm biến và không cần MongoDB/broker.
- Tự cập nhật thực hiện bằng Streamlit fragment, chu kỳ hai giây khi bật. Bộ chọn thiết bị/phiên nằm ngoài fragment; khi chưa thấy thiết bị mới, có thể cần tải lại cả trang.
- Danh sách phiên truy vấn theo **thời điểm nhận**, không phải thời điểm lấy mẫu UTC.
- Ngưỡng đồ thị raw lưu tại `iot_lab/data/thresholds.json`, không thay đổi ngưỡng trong `physiology.py`.
- CSV IR/RED có chỉ số, thời gian tương đối và segment; CSV nhiệt độ có các lần đọc đã tái dựng.
- JSON phân tích giữ phương pháp, phiên bản, chất lượng, đỉnh và kết quả; chức năng tải loại bỏ trường `curve` để giảm dữ liệu.
- Kết quả phân tích không tự lưu Atlas; người chỉ đọc database vẫn có thể xem và tải kết quả.

## 11. Cấu hình, dependency và quyền truy cập

### 11.1. Các biến môi trường Python

`config.py` đọc `.env` trong `iot_lab` với `interpolate=False`, không diễn giải nội suy biến trong mật khẩu. Bảng phân biệt mặc định code với mẫu cloud để tránh hiểu nhầm rằng clone xong đã kết nối dịch vụ.

| Biến | Mặc định trong code | Vai trò |
|---|---|---|
| `MONGO_URI` | `mongodb://127.0.0.1:27017` | Địa chỉ MongoDB; đổi sang Atlas nếu dùng cloud |
| `MONGO_DB` | `signal_lab` | Database dùng chung giữa writer và reader |
| `RETENTION_DAYS` | `7` | Thời gian giữ, trong miền 1–3.650 |
| `MQTT_HOST` | `127.0.0.1` | Host broker; phải thay cho phương án Internet |
| `MQTT_PORT` | `1883` | Mẫu cloud đặt 8883; dùng port thật từ dịch vụ |
| `MQTT_TOPIC` | `iot/+/raw` | Topic Collector đăng ký |
| `MQTT_USER`, `MQTT_PASSWORD` | Rỗng | Tài khoản MQTT riêng |
| `MQTT_TLS` | `false` | Mẫu cloud/script đặt `true` |
| `MQTT_CA_FILE` | Rỗng | CA tùy chọn; đường dẫn tương đối tính từ `iot_lab` |
| `MQTT_CLIENT_ID` | `signal-lab-collector` | ID Collector; script tạo giá trị riêng |

Ví dụ **chỉ đọc Atlas**; thay mọi placeholder bằng giá trị được cấp riêng:

```dotenv
MONGO_URI=mongodb+srv://READER_USER:URL_ENCODED_PASSWORD@CLUSTER_HOST/?retryWrites=true&w=majority
MONGO_DB=signal_lab
```

Tài khoản đọc không cần MQTT. Máy Collector cần URI có quyền ghi và cấu hình broker/TLS. Một số hướng dẫn cũ mô tả MongoDB local; **`MONGO_URI` thực tế quyết định local hay Atlas**. Không có bằng chứng cấu hình dịch vụ thật của một máy chỉ từ file mẫu.

### 11.2. Dependency

Python: Streamlit, Paho MQTT, PyMongo, Pandas, NumPy, **SciPy**, scikit-learn, Altair và python-dotenv. `requirements.txt` là danh sách cài đặt với khoảng phiên bản; lock file ghi một môi trường, không nên mặc định là kết quả khóa mới cho mọi lần thay dependency.

Arduino: ESP32 core, SparkFun MAX3010x (`MAX30105.h` dùng điều khiển MAX30102), Adafruit MLX90614, Adafruit BusIO, PubSubClient, ArduinoJson 7.x. Wi-Fi, TLS, Wire, LittleFS và FreeRTOS có sẵn trong ESP32 core. README firmware ghi nhận đã biên dịch với core 3.3.12; đó không phải kết quả biên dịch lại trong lần viết tài liệu này.

### 11.3. Tệp cấu hình và quyền

- `WiFiConfig.h`: SSID/password, tạo từ bản mẫu.
- `MqttCloud.h`: broker, port, tài khoản và CA, thường do script cấu hình sinh ra.
- `.env`: URI MongoDB và MQTT của Python.
- `.env.before-cloud`: bản sao trước thay cấu hình, cũng chứa thông tin riêng.
- CA trong `data/certs/mqtt-ca.pem`: chứng chỉ công khai, không phải mật khẩu.

Không chia sẻ các tệp chứa thông tin riêng. Chỉ đưa `.example` lên Git. Quyền database nên tách writer cho Collector và reader cho người xem; Atlas cần cho phép IP công khai của từng máy. Chỉ người quản lý schema chạy khởi tạo hoặc đổi TTL với quyền phù hợp.

## 12. Cài đặt và chạy nhanh

Các lệnh dưới đây dành cho PowerShell trên Windows. Thay `D:\Project\IOT` bằng thư mục clone thật. Không cần kích hoạt môi trường hoặc đổi Execution Policy.

### 12.1. Cài thư viện và xem chế độ Minh họa

```powershell
cd D:\Project\IOT\iot_lab
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run.bat
```

Chỉ tạo `.venv` nếu chưa có. Mở [dashboard local](http://127.0.0.1:8501), chọn Minh họa. Không cần nhập URI hoặc tài khoản MQTT để xem nguồn này.

### 12.2. Người chỉ xem dữ liệu thật

1. Cài dependency như trên.
2. Nhận URI MongoDB **chỉ đọc** qua kênh riêng; thêm IP máy vào Atlas nếu sử dụng Atlas.
3. Tạo `iot_lab/.env` với `MONGO_URI` và `MONGO_DB`; không ghi đè cấu hình đang đúng.
4. Chạy:

```powershell
.\.venv\Scripts\python.exe check_connection.py
.\run.bat
```

Chọn MongoDB, thiết bị và phiên. Không chạy `--init`, Collector, `preprocess.py` hoặc cấu hình MQTT với tài khoản reader. Người xem có thể phân tích trong web mà không cần ghi database.

### 12.3. Máy quản lý và thu dữ liệu

1. Chuẩn bị MongoDB local hoặc Atlas, quyền writer và quyền quản lý schema khi cần.
2. Tạo/cập nhật `.env` từ mẫu nếu chưa có, điền URI thật; giữ cấu hình đang hoạt động.
3. Chuẩn bị broker cloud riêng, hostname, port TLS, tài khoản MQTT, CA và quyền topic phù hợp.
4. Chạy tại `iot_lab`:

```powershell
.\.venv\Scripts\python.exe check_connection.py --init
.\.venv\Scripts\python.exe configure_mqtt_cloud.py
.\.venv\Scripts\python.exe check_mqtt.py
```

`configure_mqtt_cloud.py` hỏi thông tin thật tại máy, kiểm tra CA rồi tạo/cập nhật `.env`, `.env.before-cloud`, CA cục bộ và `MqttCloud.h`; giữ cấu hình MongoDB hiện có, không tự tạo tài khoản cloud hoặc đổi Wi-Fi. Thay đổi header cần nạp lại firmware; thay `.env` cần khởi động lại chương trình tương ứng.

5. Chạy **một Collector** trong terminal thứ nhất:

```powershell
.\run_collector.bat
```

6. Tùy chọn chạy web trong terminal thứ hai:

```powershell
.\run.bat
```

7. Bật/RESET ESP32, chờ replay rồi đo. Collector phải hoạt động để dữ liệu mới được lưu và ACK. Nếu Collector tắt, người xem vẫn đọc lịch sử còn trong MongoDB, còn ESP32 giữ phiên đã lưu chưa xác nhận.

Không cần Docker, ThingsBoard, Mosquitto local hay MongoDB Server local **khi chọn phương án broker cloud + Atlas**. Nếu chọn MongoDB local thì dịch vụ MongoDB local phải chạy.

### 12.4. Nạp ESP32

1. Cài Arduino IDE, core đúng dòng board và các thư viện nêu trên.
2. Đấu dây theo module thực tế, tạo `WiFiConfig.h`, tạo `MqttCloud.h` bằng script.
3. Mở đúng `firmware/HealthRawDirect/HealthRawDirect.ino`, giữ các header cùng thư mục.
4. Chọn đúng board, COM, kích thước flash và partition có filesystem.
5. Khi còn dữ liệu chờ, giữ nguyên partition và **Erase All Flash = Disabled**.
6. Verify rồi Upload; mở Serial 9.600 baud và RESET.
7. Chỉ `FORMAT` khi khởi tạo lần đầu và chắc chắn không có phiên cần giữ. Không format để sửa lỗi mạng.

Đọc quy trình đầy đủ tại [hướng dẫn cài đặt và nạp](HUONG_DAN_CAI_DAT_VA_NAP_CODE.md). Tài liệu này không thay thông số điện áp hoặc hướng dẫn riêng của board thực tế.

## 13. Vận hành, mô phỏng và xử lý lỗi

### 13.1. Dấu hiệu kiểm tra chuỗi dữ liệu

| Dấu hiệu | Có thể kết luận | Chưa thể kết luận |
|---|---|---|
| `MQTT connected=1` | Thiết bị kết nối broker | MongoDB đã có dữ liệu |
| `CAPTURE DONE` | Firmware đã thu đủ theo bộ đếm | Phiên đã ghi flash thành công |
| `FLASH SAVED` | Phiên đã qua bước lưu/kiểm tra | Backend đã nhận |
| ACK 1/30…30/30 | Từng gói có xác nhận lưu ứng dụng | Dạng sóng tốt hoặc SpO₂ chính xác |
| Thông báo xóa tệp | Firmware đã nhận đủ ACK và xóa được tệp | Lịch sử được giữ vĩnh viễn |
| Dashboard đủ 1.500 mẫu | Reader đã tái dựng đủ tập chỉ số | Thuật toán sẽ báo được chỉ số |
| `spo2_valid=true` | Ước tính đạt cổng kỹ thuật hiện tại | Đã hiệu chuẩn hoặc xác nhận lâm sàng |

### 13.2. Mô phỏng và tiền xử lý

Chạy tại `iot_lab`, sau khi đã cấu hình dịch vụ phù hợp:

```powershell
.\.venv\Scripts\python.exe simulate.py --realtime
.\.venv\Scripts\python.exe preprocess.py --device esp32-01 --session SESSION_ID_THAT
```

Đây là hai lệnh độc lập: chỉ chạy lệnh phù hợp mục đích. Thay `SESSION_ID_THAT` bằng ID thật; tiền xử lý cần quyền ghi.

- `demo.py`: dữ liệu tổng hợp trong bộ nhớ cho nguồn Minh họa; không ghi MongoDB.
- `simulate.py`: gửi dữ liệu tổng hợp thành phiên mới dưới thiết bị `simulator` qua broker thật; Collector đang chạy sẽ ghi vào database.
- `--realtime` làm simulator nghỉ khoảng 0,5 giây giữa gói, không biến mô phỏng thành phép đo thực.
- Simulator chờ xác nhận publish MQTT QoS 1, **không thực hiện vòng chờ ACK ứng dụng và lưu flash như firmware**. Nó không thay thế thử mất nguồn/replay trên ESP32.

### 13.3. Lỗi thường gặp

| Hiện tượng | Hướng kiểm tra |
|---|---|
| Thiếu module Python | Cài `requirements.txt` bằng đúng `.venv\Scripts\python.exe`, gồm SciPy cho bản mới |
| `check_mqtt` lỗi | Host không kèm scheme/port, đúng port TLS, CA, tài khoản, ACL và đường mạng |
| TLS/NTP trên ESP32 chưa xong | Internet, DNS, NTP và port broker; giữ xác minh chứng chỉ |
| `F=0` khi đặt tay | IR thực tế, vị trí, nguồn/dây và ngưỡng 50.000; không tự coi cảm biến hỏng |
| MAX chưa hoạt động lúc bật | Có thể đang gửi backlog trước khi khởi tạo cảm biến |
| Có flash nhưng không ACK | Collector đang chạy đúng broker, MongoDB có kết nối/quyền ghi, topic đúng |
| Có ACK nhưng web chưa thấy | Cùng URI/database, projection, nguồn MongoDB, phiên và khoảng giờ; tải lại cả trang |
| Có đủ mẫu nhưng BPM/SpO₂ trống | Xem lý do từ chối, clipping, đoạn phẳng, tuần hoàn, bất đồng hai kênh |
| Atlas timeout | URI, IP Access List, VPN/đường mạng, DNS SRV và trạng thái cluster |
| Reader bị từ chối quyền | Không chạy `--init`, Collector hoặc tiền xử lý bằng reader |
| Mất lịch sử sau vài ngày | Kiểm tra TTL; mặc định bảy ngày |
| Đổi sang Atlas không thấy dữ liệu local | Hai nơi lưu độc lập, chưa có bước migration |
| `LittleFS` mount/CRC lỗi | Giữ dữ liệu, kiểm tra partition/flash; không tự format phiên chờ |
| Web dừng khi đóng terminal | Streamlit chưa chạy như dịch vụ; terminal phải còn hoạt động |
| Cổng 8501 đang dùng | Dừng đúng bản web cũ hoặc dùng `--server.port 8502` |

Một số thông báo trong công cụ cũ nhắc MongoDB Windows Service. Với Atlas, cần kiểm tra mạng, URI, tài khoản và cluster thay vì tìm dịch vụ local không sử dụng.

## 14. Kiểm thử và bằng chứng hiện có

### 14.1. Chạy kiểm thử

Tại `iot_lab`:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B tests/test_ui.py
```

`test_ui.py` là script có `main()`, cần chạy riêng. Không suy ra UI đã được kiểm tra chỉ vì lệnh unittest discovery hoàn tất.

### 14.2. Kết quả đã chạy ngày 02/11/2026

Tại commit `2d28146`, trong lần chuẩn bị báo cáo ngay trước tài liệu này, **25 kiểm thử unittest và script kiểm tra UI đều đạt**. Đây là lần chạy được ghi nhận, không phải bảo đảm mọi môi trường tương lai đều đạt mà không chạy lại.

| Nhóm | Số ca unittest | Phạm vi |
|---|---|---|
| `test_cloud_config.py` | 2 | Giữ cấu hình MongoDB, round-trip mật khẩu, escape header |
| `test_connection_config.py` | 3 | Từ chối URI mẫu/rỗng, truyền URI tới driver |
| `test_firmware_contract.py` | 3 | 30 gói, ACK, định danh replay và sai số mẫu |
| `test_pipeline.py` | 8 | Tái dựng, validator, thiếu mẫu, legacy và giữ raw khi tiền xử lý |
| `test_physiology.py` | 9 | Sóng tổng hợp, ratio, từ chối tín hiệu, nhiệt độ và ranh giới mức |
| `test_ui.py` | Chạy riêng | Ba thẻ, ba tab, nguồn minh họa, giới hạn được hiển thị |

Các ca physiology gồm sóng 45/80/120/150 bpm, Fs 50 hoặc 100 Hz, đảo cực tính, R=0,5, nhiễu, gap, clipping, flatline, bất đồng kênh và nhiệt độ có mẫu lệch. Kiểm tra SpO₂ khoảng 98,757% với R=0,5 chỉ xác minh phép tính đa thức.

Log của lần chạy cục bộ được giữ trong `report-work/update-2026-11-02/unit-tests.log` và `ui-test.log` nếu thư mục làm báo cáo còn được giữ. Chúng không phải thành phần bắt buộc của repository được chia sẻ.

### 14.3. Chưa được chứng minh bằng các test trên

- Mạch thật thu đúng timing và nhiệt độ trong nhiều điều kiện.
- Journal/replication của dịch vụ MongoDB trong các lỗi vận hành thực.
- Phục hồi ở mọi thời điểm mất điện, mất mạng hoặc đầy flash.
- Sai số BPM/SpO₂/nhiệt độ trên người so với nguồn tham chiếu.
- Tỷ lệ từ chối, tỷ lệ phiên thành công, độ trễ hoặc thời lượng pin.
- Thử tải nhiều thiết bị, nhiều người xem hay nhiều Collector.

README firmware có ghi thông tin một bản từng biên dịch và nhấn mạnh các nhánh cần kiểm tra trên mạch. Compile thành công, MQTT kết nối được và test tổng hợp đạt là các bằng chứng khác nhau, không thay thế end-to-end phần cứng.

## 15. Quy trình kiểm tra end-to-end khi nhận bàn giao

1. Ghi lại commit, board, phiên bản thư viện, partition, cách đấu dây và điều kiện đo.
2. Kiểm tra MongoDB, schema và broker bằng tài khoản quản lý phù hợp; chạy đúng một Collector.
3. Bật ESP32 không backlog: xác nhận chờ tiếp xúc, thu, lưu flash, đủ ACK, xóa tệp và sleep.
4. Đối chiếu **cùng session_id** ở Serial, log Collector, `raw_inbox`, `raw_timeseries` và dashboard; kiểm tra 30 gói duy nhất và 1.500 cặp.
5. Nhấc tay giữa thu: xác nhận thu lại, không công bố phiên dở như hoàn chỉnh.
6. Ngắt mạng/Collector sau khi có `.ready`: xác nhận tệp còn và replay trước đo mới sau khi phục hồi.
7. Kiểm tra mất ACK, gửi trùng, cùng ID khác nội dung và ACK sai định danh bằng môi trường thử có kiểm soát.
8. Tách thử mất nguồn lúc thu RAM, ghi `.tmp`, đã có `.ready` và sau ACK trước xóa; ghi riêng kết quả từng thời điểm.
9. Đánh giá thuật toán bằng dữ liệu tham chiếu phù hợp; ghi cả phiên bị từ chối thay vì chỉ báo sai số ở phiên đẹp.

Không dùng dữ liệu Minh họa hoặc một gói hợp lệ làm bằng chứng cảm biến thật hoạt động chính xác. Khi thử lỗi, giữ bản sao dữ liệu quan trọng và không dùng FORMAT như thao tác khôi phục mạng.

## 16. Bảo trì và các điểm dễ làm hỏng tính tương thích

| Thay đổi | Các nơi cần rà soát cùng nhau |
|---|---|
| `device_id` hoặc topic | Firmware, header/tài khoản, ACL, validator, reader và tests |
| Fs hoặc số mẫu lấy trung bình | Cấu hình MAX, `SAMPLE_HZ`, metadata, trục thời gian, filter và tests |
| Kích thước gói/phiên | `FirmwareTypes.h`, payload, ACK `sample_count`, buffer MQTT, validator và tests hợp đồng |
| `RawSession` | Kích thước binary, version, CRC và phương án đọc các tệp flash cũ |
| Quy tắc digest | Khả năng nhận lại phiên cũ còn trong flash/inbox |
| Schema database | Writer, reader, index, TTL và quyền của tài khoản quản lý |
| Phương pháp AC/filter hoặc hệ số SpO₂ | Phiên bản thuật toán, cổng chất lượng, dữ liệu kiểm chứng và nguồn hệ số |
| Mức tham khảo | `physiology.py`, mô tả UI, test ranh giới và tài liệu |
| Dependency | `requirements.txt`, môi trường/lock tái lập và cả test UI |

Các nguyên tắc cần giữ:

- Không xóa tệp chỉ vì `publish()` trả thành công.
- Không phát ACK ứng dụng trước khi lưu gốc thành công.
- Không bật tự format khi mount lỗi.
- Không bỏ khoảng thiếu để làm phiên có vẻ liên tục.
- Không Min–Max hai kênh trước công thức AC/DC.
- Không coi ngưỡng raw người dùng chỉnh là ngưỡng chẩn đoán.
- Không sửa layout flash hoặc partition khi còn phiên chưa có phương án chuyển đổi.
- Không đưa mật khẩu/URI thật vào log, tài liệu hoặc Git.

## 17. Những việc có thể phát triển tiếp

Đây là các hướng phát triển, **chưa phải tính năng đã có**:

1. Hoàn thiện kiểm thử phần cứng và khả năng phục hồi có log theo phiên.
2. Thu dữ liệu kiểm chứng để đánh giá sai số và tỷ lệ từ chối, tách tập chọn tham số khỏi tập đánh giá theo người.
3. Hiệu chuẩn SpO₂/phép đo nhiệt độ cho phạm vi được xác định; không suy độ chính xác của chip thành độ chính xác toàn hệ thống.
4. Lưu kết quả phân tích riêng kèm đầu vào, phiên bản, tham số và trạng thái hiệu chuẩn để tái lập.
5. Đo thời gian xử lý, thêm cache phù hợp và kiểm thử nhiều người xem.
6. Thiết kế phối hợp trước khi chạy nhiều Collector hoặc mở rộng nhiều thiết bị.
7. Bổ sung tài khoản, kiểm soát truy cập và triển khai web nếu muốn chia sẻ bằng URL công khai.
8. Sao lưu dài hạn, migration dữ liệu, quản lý cấu hình thuận tiện và đánh thức theo lịch.

## 18. Từ vựng nhanh

| Từ | Nghĩa trong dự án |
|---|---|
| PPG | Tín hiệu quang thể tích đồ |
| IR / RED | Kênh hồng ngoại / đỏ của MAX30102 |
| Raw | Đầu ra cảm biến chưa qua thuật toán backend; có lấy trung bình phần cứng |
| Session / phiên | Một lượt thu 1.500 cặp cùng metadata và nhiệt độ |
| Batch / gói | Một phần phiên, hiện 50 cặp |
| Backlog / replay | Phiên còn trong flash / gửi lại phiên đã lưu |
| ACK ứng dụng | Collector xác nhận dữ liệu gốc đã lưu, khác ACK MQTT/I2C |
| Projection | Đưa document từ inbox sang Time-Series cho reader |
| Digest | Hash nội dung chuẩn hóa để kiểm tra bản gửi lại |
| CRC | Kiểm tra toàn vẹn tệp phiên trên flash |
| AC / DC | Dao động nhịp / mức nền dùng trong tỷ số quang học |
| IBI | Khoảng thời gian giữa hai nhịp được phát hiện |
| CV | Độ lệch chuẩn chia trung bình, ở đây dùng cho IBI |
| IQR | Khoảng tứ phân vị Q3−Q1 |
| TTL | Chính sách hết hạn dữ liệu, xóa bất đồng bộ |
| Quality gate | Điều kiện kỹ thuật để chấp nhận hoặc từ chối ước tính |

## 19. Tài liệu nguồn trong repository

- [README chính](README.md): điểm bắt đầu và kiến trúc rút gọn.
- [Hướng dẫn cài đặt, nạp và chạy](HUONG_DAN_CAI_DAT_VA_NAP_CODE.md): quy trình Windows, Atlas, broker và quyền reader/writer.
- [README firmware](firmware/HealthRawDirect/README.md): flash, backlog, còi, ACK và sleep.
- [README backend](iot_lab/README.md): collection, vận hành Python và tiền xử lý.
- [Phân tích hiện tại](iot_lab/ANALYSIS.md): thuật toán `ppg-research-v1`, mức tham khảo và giới hạn.
- [Khảo sát BPM/SpO₂](docs/THUAT_TOAN_BPM_SPO2_VA_NGUONG_THAM_KHAO.md): công thức, nguồn nghiên cứu, phân biệt đề xuất với triển khai.
- [Nghiên cứu cảm biến](docs/RESEARCH_PPG_MAX30102_MLX90614.md): tài liệu nền; có các phương án cũ cần đối chiếu phiên bản.

Khi chuyển tài liệu này cho người khác, có thể gửi riêng file để đọc tổng quan. Muốn chạy hoặc kiểm tra các liên kết nguồn nội bộ, cần gửi kèm repository và cấp quyền dịch vụ phù hợp qua kênh riêng; không gửi chung tệp chứa mật khẩu.
