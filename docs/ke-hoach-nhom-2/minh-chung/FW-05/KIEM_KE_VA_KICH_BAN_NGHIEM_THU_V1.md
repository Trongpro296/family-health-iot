# FW-05 — Kiểm kê cấu hình và kịch bản tích hợp / nghiệm thu thiết bị thật (v1)

Ngày kiểm kê: **01/12/2026**, UTC+7. Trạng thái hiện tại: **DOING** (giai đoạn chuẩn bị kiểm kê và kịch bản — **chưa nạp ESP32 (`COM7`)** và **chưa bật `MEASUREMENT_CONTROL_ENABLED=true`**).

---

## 1. Kết quả kiểm kê cấu hình thực tế (01/12/2026)

Nguồn kiểm tra: chạy [check_fw05_readiness.py](../../../../iot_lab/check_fw05_readiness.py) (`--mongo`), [check_mqtt.py](../../../../iot_lab/check_mqtt.py) (`--home`), kiểm tra cổng COM (`arduino-cli board list`) và tiến trình Python nền. Mọi bí mật/mật khẩu được ẩn hoàn toàn khỏi báo cáo.

| Hạng mục | Cấu hình hiện tại quan sát được | Đạt / Chặn | Hành động cần xử lý trước khi chạy thật |
|---|---|---|---|
| `DEVICE_ID` firmware | `"esp32-01"` tại [HealthRawDirect.ino](../../../../firmware/HealthRawDirect/HealthRawDirect.ino#L35), hợp lệ 1..31 ký tự | **ĐẠT** | Giữ nguyên `esp32-01` khi đăng ký vào collection `devices` trên MongoDB |
| `WiFiConfig.h` | Đã cấu hình khác mẫu (`wifi_configured=true`) | **ĐẠT** | Giữ nguyên theo Wi-Fi điểm thử nghiệm |
| Bản build `HOME` & `WEARABLE` | Đã có cả `.build/fw01-home/HealthRawDirect.ino.bin` (`-DFIRMWARE_MODE=2`, SHA-256 `49F492...`) và `.build/fw01-wearable/HealthRawDirect.ino.bin` (`1125776` B, SHA-256 `4CF02B...`) | **ĐẠT** (cập nhật timestamp sau compile mới nhất) | Không chỉnh sửa `BuildMode.h` giữ mặc định wearable |
| Broker MQTT & TLS | Host `m22f6ff1.ala.asia-southeast1.emqxsl.com`, port `8883`, `MQTT_TLS=true`; CA trong `MqttCloud.h` khớp 100% `iot_lab/data/certs/mqtt-ca.pem`; `check_mqtt.py --home` kết nối & subscribe thành công | **ĐẠT** | Giữ nguyên TLS + CA |
| **Tài khoản MQTT thiết bị vs service & ACL** | `iot_lab/.env` (`MQTT_USER`) và `MqttCloud.h` (`CLOUD_USER`) đang **trùng cùng một tài khoản** (hash tag `013567ac`), và tài khoản này subscribe được wildcard `iot/+/*` | **CHẶN** | Tạo 2 tài khoản MQTT riêng trên EMQX Cloud: (1) tài khoản riêng `esp32-01` khóa đúng `iot/esp32-01/*` và chặn `retain=True`; (2) tài khoản `collector/service` chạy `iot/+/*` và chặn `retain=True` (xem mục 2.1) |
| **MongoDB cluster & DB mục tiêu** | Atlas cluster `iot-home.rng9s6g.mongodb.net` (`ping=true`); `.env` đang trỏ `MONGO_DB=signal_lab_home` hiện có **4.680** bản ghi `raw_inbox` wearable và **chưa có** 11 collection DATA-02..06 (`sites`, `users`, `devices`, `patients`, `assessments`, `measurement_requests`, `device_leases`, `measurement_outbox`, `measurement_status_inbox`, `assessment_results`, `unassigned_sessions`) | **CHẶN** | Quyết định DB mục tiêu (tách DB riêng thử nghiệm FW-05 như `signal_lab_home_test` / staging hoặc cấp schema mới trên `signal_lab_home`) rồi chạy `provision_health.py --apply` |
| **Tài khoản MongoDB phân quyền & `HEALTH_SITE_ID`** | `MONGO_APP_URI`, `MONGO_SERVICE_URI`, `MONGO_SCHEMA_URI` và `HEALTH_SITE_ID` trong `.env` đang **để trống**; `esp32-01` chưa có trong `devices`; chưa có tài khoản `admin`/`operator` hoạt động ở site thật | **CHẶN** | Tạo 3 DB user trên Atlas (`schema`, `service`, `app` theo `security_roles.role_matrix()`), điền vào `.env`, bootstrap 1 `site_id`, 1 `admin`, 1 `operator` và `register_device("esp32-01")` |
| **Cờ điều khiển worker** | `MEASUREMENT_CONTROL_ENABLED=false`, `HEALTH_LIFECYCLE_ENABLED=false` | **GIỮ AN TOÀN** | Chỉ bật `MEASUREMENT_CONTROL_ENABLED=true` sau khi các mục CHẶN phía trên và nạp mạch xong |
| **Tiến trình nền đang chạy** | Đang có 1 `collector.py` cũ (PID `2928 -> 21848`, chạy từ `11:39:54 AM` trước các bản sửa FW-01..05 với flag `false`), `web.py` (`8501`), `reception.py` (`8502`), `server.py` (`8600`) | **CẦN DỌN TRƯỚC KHI CHẠY** | Dừng `collector.py` cũ và `server.py` (`8600`) trước khi khởi động lại bản dùng cấu hình mới; chỉ chạy duy nhất 1 `collector.py` |
| **Phần cứng ESP32 trên cổng USB** | `arduino-cli board list` chỉ thấy `COM3..COM6` (`Bluetooth link`), chưa cắm ESP32 USB-UART (`COM7`) | **CHƯA CẮM MẠCH** | Cắm cáp USB ESP32 trước khi bước sang mục 3 |

---

## 2. Chốt cấu hình chuẩn trước khi bật điều khiển & nạp mạch

### 2.1 Tách 2 tài khoản MQTT và kiểm soát ACL trên EMQX Cloud

Theo [MQTT_INTERNET.md](../../../../iot_lab/MQTT_INTERNET.md) và bảng ACL từ `FW-03`:

1. **Tài khoản thiết bị (`MqttCloud.h`):**
   - **Publish (`retain = deny`):** `iot/esp32-01/raw`, `iot/esp32-01/measurement_status`, `iot/esp32-01/control_ack`, `iot/esp32-01/event`.
   - **Subscribe:** `iot/esp32-01/ack`, `iot/esp32-01/measurement_control`, `iot/esp32-01/measurement_status_ack`, `iot/esp32-01/control`, `iot/esp32-01/event_ack`, `iot/esp32-01/command`.
   - **Từ chối mọi topic `+`, `#` hoặc `esp32-02`**.
2. **Tài khoản backend collector/worker (`iot_lab/.env`):**
   - **Publish (`retain = deny`):** `iot/+/ack`, `iot/+/measurement_control`, `iot/+/measurement_status_ack`, `iot/+/control`, `iot/+/event_ack`, `iot/+/command`.
   - **Subscribe:** `iot/+/raw`, `iot/+/measurement_status`, `iot/+/control_ack`, `iot/+/event`.
3. Xác nhận trước khi nạp: chạy `.\.venv-home\Scripts\python.exe -B check_mqtt.py --home` → `OK: MQTT connected and subscribed`.

### 2.2 Tách 3 role MongoDB & bootstrap site/tài khoản An Tâm

1. Tạo 3 user riêng trong Atlas (`Database Access`) tương ứng [security_roles.py](../../../../iot_lab/security_roles.py):
   - `schema`: quyền `createCollection`, `createIndex`, `collMod` trên DB mục tiêu (`MONGO_SCHEMA_URI`). Không dùng để chạy web/collector.
   - `service`: đọc/ghi runtime collector/worker (`MONGO_SERVICE_URI`).
   - `app`: quyền tối thiểu cho web An Tâm (`MONGO_APP_URI`; chỉ đọc `device_observations`/`raw_inbox`/`sites`/`devices`, không đọc collection cảnh báo wearable hay mật khẩu collector).
2. Điền `MONGO_DB`, `MONGO_SCHEMA_URI`, `MONGO_SERVICE_URI`, `MONGO_APP_URI` vào `iot_lab/.env` (giữ `MEASUREMENT_CONTROL_ENABLED=false` cho bước khởi tạo).
3. Chạy khởi tạo schema:
   ```powershell
   cd d:\Project\IOT\iot_lab
   .\.venv-home\Scripts\python.exe -B provision_health.py --site-id site_<32hex> --database <MONGO_DB> --apply
   ```
4. Tạo bản ghi site (`sites._id = HEALTH_SITE_ID`), gọi `HealthAuth.bootstrap_admin(...)`, đăng nhập admin để gọi `users.create(..., role="operator")` và `measurements.register_device(admin, "esp32-01")`.
5. Điền `HEALTH_SITE_ID` vào `iot_lab/.env` rồi chạy lại kiểm tra trước bay:
   ```powershell
   .\.venv-home\Scripts\python.exe -B check_fw05_readiness.py --mongo --device-id esp32-01
   ```
   Bắt buộc mọi hạng mục (trừ `measurement_control_flag_enabled` nếu bật sau cùng) đều xanh trước khi nạp.

---

## 3. Chốt bản `HOME` cần nạp và quy trình khôi phục `WEARABLE_EMERGENCY`

### 3.1 Bản `HOME_ASSESSMENT` cần nạp

- **Nguồn:** `d:\Project\IOT\firmware\HealthRawDirect\HealthRawDirect.ino` (cùng `BuildMode.h`, `HomeMeasurement.h`, `HomeRuntime.h`, `HomeSha256.h`, `FirmwareTypes.h`, `Reminder.h`, `WearableConfig.h`, `WiFiConfig.h`, `MqttCloud.h`).
- **Biên dịch bằng `arduino-cli`** (luôn truyền `compiler.*.extra_flags`, tuyệt đối không ghi đè `build.extra_flags`):
  ```powershell
  & 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' --config-file 'C:\Users\Admin\.arduinoIDE\arduino-cli.yaml' compile --fqbn esp32:esp32:esp32 --build-path 'D:\Project\IOT\.build\fw01-home' --jobs 2 --warnings more --build-property 'compiler.cpp.extra_flags=-DFIRMWARE_MODE=2' --build-property 'compiler.c.extra_flags=-DFIRMWARE_MODE=2' 'D:\Project\IOT\firmware\HealthRawDirect'
  ```
- **Nạp lên đúng cổng COM của ESP32 (`COMx`)** với **Erase All Flash = Disabled**:
  ```powershell
  & 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' --config-file 'C:\Users\Admin\.arduinoIDE\arduino-cli.yaml' upload -p COM<X> --fqbn esp32:esp32:esp32 --input-dir 'D:\Project\IOT\.build\fw01-home'
  ```
- **Pre-check trước khi chuyển sang HOME:** nếu mạch đang chạy bản `WEARABLE_EMERGENCY` và còn phiên/cảnh báo cũ, giữ cho `collector` nhận hết 30/30 ACK và tắt báo động trước khi nạp. Không `FORMAT` LittleFS và không xóa NVS.

### 3.2 Quy trình khôi phục nguyên trạng bản `WEARABLE_EMERGENCY`

1. Xả sạch phiên HOME: trên An Tâm kiểm tra không còn `measurement_request` đang mở; trên Serial gõ `STATUS` xác nhận `active=0 phase=idle raw_pending=0`.
2. Nếu không còn thử An Tâm: đặt `MEASUREMENT_CONTROL_ENABLED=false` trong `iot_lab/.env` và khởi động lại duy nhất 1 `collector.py`.
3. Biên dịch & nạp bản mặc định (`FIRMWARE_MODE=1`, không đổi `BuildMode.h`):
   ```powershell
   & 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' --config-file 'C:\Users\Admin\.arduinoIDE\arduino-cli.yaml' compile --fqbn esp32:esp32:esp32 --build-path 'D:\Project\IOT\.build\fw01-wearable' --jobs 2 --warnings more 'D:\Project\IOT\firmware\HealthRawDirect'
   & 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.yaml' upload -p COM<X> --fqbn esp32:esp32:esp32 --input-dir 'D:\Project\IOT\.build\fw01-wearable'
   ```
4. Kiểm tra Serial `9600`: xuất hiện `BOOT: WEARABLE_CONTINUOUS_V1`, `IMU g=... dps=...`, `READY: RESET yeu cau 1 luot do...`; thử nhấn giữ `GPIO33` / đọc nhật ký `"slab-alerts"` để chắc chắn chế độ wearable cũ hoạt động bình thường.

---

## 4. Kịch bản nghiệm thu FW-05 trên phần cứng thật (Mục 3, 4, 5)

### Mục 3 — Kiểm tra phần cứng tại chỗ sau khi nạp `HOME_ASSESSMENT`

1. Mở Serial Monitor (`9600` baud, Newline). Ghi log và xác minh đủ các dòng:
   - `BOOT: HOME_ASSESSMENT_V1`
   - `HOME STATE: boot=boot_... last_fence=... active=0 phase=idle`
   - `MEASUREMENT INIT: MAX=1 MLX=1 config100Hz=1`
   - `READY: HOME_ASSESSMENT cho lenh measurement_control tu MQTT.`
   - `MQTT connected=1` (sau khi Wi-Fi + NTP đồng bộ).
2. Gửi `LED_TEST` trên Serial: quan sát đúng thứ tự 5 giây: `ALL_OFF` → **đỏ (GPIO26)** → **xanh lá (GPIO27)** → **xanh dương (GPIO32)** → `ALL_OFF`.
3. Gửi `STATUS` trên Serial: xác nhận `net=online sensors=1 flash=1 raw_pending=0 conflicts=0`.
4. Kiểm tra còi `GPIO25` và nhắc đo `Reminder.h` (nếu thử nhắc qua `iot/esp32-01/control`): còi kêu đúng mẫu, `control_ack` được ghi nhận, và không kích nhầm máy trạng thái `HOME_ASSESSMENT`.

### Mục 4 — Luồng chuẩn: An Tâm → Yêu cầu đo → ESP32 → Collector → MongoDB → Kết quả

1. Dừng `collector.py` cũ và `server.py` (`8600`) cũ. Bật `MEASUREMENT_CONTROL_ENABLED=true` trong `.env`. Chạy lại **duy nhất 1 `collector.py`** và `health_portal/server.py --port 8600`.
2. Trên trình duyệt vào An Tâm (`http://127.0.0.1:8600`), đăng nhập tài khoản `operator` thật (màn hình không còn banner preview/demo).
3. Tạo/chọn **Bệnh nhân A** và **Bệnh nhân B**; với Bệnh nhân A hoàn tất khai triệu chứng (`UI-02`), lưu nháp, rà soát và xác nhận.
4. Sang bước đo (`UI-03`): bấm thăm dò thiết bị `esp32-01` → xác nhận `device_observations` cho thấy `phase="idle"`, `raw_pending=0`, `clock_synced=true`.
5. Bấm **Yêu cầu đo**:
   - Xác minh `collector` phát `measurement_control` (`type="start"`, `retain=False`, `qos=1`) chứa đúng `request_id`, `lease_token`, `fence`, `expected_boot_id`.
   - Serial ESP32 in `HOME TRANSITION: phase=waiting_confirmation ...`, LED xanh dương nháy nhanh + 2 bíp ngắn; web An Tâm chuyển trạng thái chờ bấm nút trên mạch.
6. Bấm ngắn nút `GPIO33`: Serial in `waiting_contact` (xanh dương nháy chậm), đặt ngón tay giữ yên ~15 giây (`acquiring`, xanh dương sáng giữ) đến khi có 1 tiếng bíp + Serial `FLASH SAVED` (`uploading`, xanh lá nháy). Nhấc tay ra.
7. Theo dõi Serial & log `collector`:
   - `ACK <session_id> 1/30 ... 30/30` (30 gói khớp SHA-256 `samples_sha256` trong `measurement_status`).
   - Collector lưu kết quả (`MeasurementResults.tick()`) vào `assessment_results` đúng `patient_id` & `assessment_id` của Bệnh nhân A, phát `measurement_status_ack` `saved=true, finalized=true`.
   - ESP32 log `HOME STATUS ACK: ... finalized=1`, xóa `.ready` (`Da xac nhan du 1500 cap + finalized ACK; xoa file da gui.`), phát 2 bíp hoàn tất + LED xanh lá sáng 2 giây rồi về `idle`.
8. Trên web An Tâm kiểm tra kết quả hiển thị đúng **Bệnh nhân A**, tuyệt đối không lẫn sang Bệnh nhân B.

### Mục 5 — Kiểm thử lặp, hủy, mất mạng, ACL và reset / mất nguồn

| STT | Kịch bản thử nghiệm | Thao tác thực tế | Kết quả kỳ vọng (tiêu chí PASS) |
|---|---|---|---|
| 5.1 | **Gửi lặp cùng `command_id`** | Giữ hoặc phát lại nguyên JSON `start` cùng `command_id` (lúc đang chờ, cả sau RESET, hoặc đã xong) | Serial trả reply cache cũ (`duplicate`), `session_id` và `last_fence` **không** tăng; DB không có phiên thứ hai |
| 5.2 | **Từ chối khi đang bận** | Khi `esp32-01` đang ở `waiting_confirmation`/`acquiring`, gửi `start` mới cho Bệnh nhân B | Thiết bị trả `rejected / busy`, không ghi đè lượt của Bệnh nhân A; lease A giữ nguyên |
| 5.3 | **Hết hạn / không đặt tay / bỏ tay giữa chừng** | (a) Không bấm nút quá 120s; (b) bấm nút nhưng không đặt tay quá 60s; (c) bỏ tay ở giây thứ 6 rồi đặt lại | (a) `failed / confirmation_timeout`; (b) `failed / contact_timeout`; (c) tự reset bộ đếm về `waiting_contact` nháy xanh giữ nguyên `session_id`, đặt lại vẫn thu đủ 15s thành công |
| 5.4 | **Hủy tại thiết bị & hủy từ An Tâm** | Giữ `GPIO33` 2 giây khi đang `waiting_confirmation` hoặc đang đo; thử bấm Hủy từ web ở cả trước và sau `FLASH SAVED` | Trạng thái chuyển `cancelled` (`cancelled_on_device` / `cancelled_by_operator`); nếu đã có `.ready` thì vẫn gửi/đối soát xong mới xóa sau `finalized=true`; không gán kết quả cho Bệnh nhân B |
| 5.5 | **Mất mạng / tắt collector giữa lúc gửi** | Tắt Wi-Fi hoặc dừng `collector.py` khi mới tới `ACK 15/30`, chờ 30s rồi bật lại | ESP32 giữ `.ready` trên LittleFS, thử gửi lại an toàn; `raw_inbox` không trùng batch; nhận đủ 30 ACK + `finalized=true` mới xóa flash |
| 5.6 | **Reset / mất nguồn ở `waiting_confirmation` & đang đo <15s** | Nhấn nút EN hoặc rút nguồn khi đang chờ nút hoặc ở giây 7 | Khi bật lại: `boot_id` mới, `manifest` báo `failed / interrupted` giữ nguyên `session_id` cũ; web cho phép tạo yêu cầu đo lại |
| 5.7 | **Reset / mất nguồn ngay sau capture / khi `uploading` / trước `finalized=true`** | Rút nguồn ngay khi thấy `FLASH SAVED` hoặc ngay sau `30/30` trước lúc nhận `finalized=true` | Bật lại không tạo phiên mới, không đo lại: tự re-upload / đợi `finalized=true` từ worker rồi mới xóa `.ready` và gắn kết quả đúng Bệnh nhân A |
| 5.8 | **ACL & `retained` trên EMQX thật** | Dùng tài khoản `esp32-01` thử publish `retain=True` hoặc publish lên `iot/esp32-02/measurement_status` | Broker EMQX **từ chối** ngay lập tức; test negative `collector.py` từ chối mọi gói `retained=True` |
| 5.9 | **Raw không chủ / thiếu manifest** | Nếu còn 1 file `.ready` từ bản wearable trước khi xóa manifest và chuyển sang HOME | Thiết bị báo `phase="recovering", raw_pending=1`, đẩy batch lên `iot/esp32-01/raw`; MongoDB đưa vào `unassigned_sessions`, **không** tự gán cho Bệnh nhân A hay B |

---

## 5. Tài liệu tham chiếu và công cụ đi kèm

- Script kiểm kê trước bay: `.\.venv-home\Scripts\python.exe -B iot_lab\check_fw05_readiness.py --mongo --device-id esp32-01`
- Kiểm tra broker & ACL `--home`: `.\.venv-home\Scripts\python.exe -B iot_lab\check_mqtt.py --home`
- Hướng dẫn tách broker & TLS: [MQTT_INTERNET.md](../../../../iot_lab/MQTT_INTERNET.md)
- Tài liệu FW-01..FW-04 liên quan: [FW-01](../FW-01/TACH_HOME_ASSESSMENT_V1.md), [FW-02](../FW-02/LUONG_DO_VA_CHI_THI_VAT_LY_V1.md), [FW-03](../FW-03/CHONG_LAP_VA_NHAN_LENH_V1.md), [FW-04](../FW-04/MANIFEST_VA_KHOI_PHUC_V1.md)
