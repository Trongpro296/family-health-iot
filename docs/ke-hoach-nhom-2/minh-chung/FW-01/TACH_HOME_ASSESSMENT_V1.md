# FW-01 — Tách cấu hình `HOME_ASSESSMENT` khỏi `WEARABLE_EMERGENCY` (v1)

Ngày: **01/12/2026**, UTC+7. Trạng thái: **REVIEW** — đã tách cấu hình, cài đặt giao thức/máy trạng thái/lưu NVS cho `HOME_ASSESSMENT`, biên dịch sạch cả hai bản cho ESP32 và chạy kiểm thử C++ <-> backend; **chưa nạp lên mạch (`COM7`)** và **chưa bật `MEASUREMENT_CONTROL_ENABLED=true`** theo giới hạn bước hiện tại.

## 1. Cấu trúc mã đã tách

| Thành phần | Vai trò | Phạm vi chế độ |
|---|---|---|
| `BuildMode.h` | Chọn `FIRMWARE_MODE_WEARABLE_EMERGENCY (1)` hoặc `FIRMWARE_MODE_HOME_ASSESSMENT (2)`; mặc định là `1` để giữ nguyên bản hiện tại | Dùng chung |
| `HomeSha256.h` | SHA-256 thuần C++17 (FIPS 180-4) và `computeSamplesSha256` (`"SLRAW1\0"` + uint16 LE `Fs=100` + uint16 LE `count=1500` + 1500 cặp `red, ir` uint32 LE) | `HOME_ASSESSMENT` |
| `HomeMeasurement.h` | Parser phẳng chặt cho `measurement_control` / `measurement_status_ack`, `Controller`, `FenceJournal` / `Manifest` / `CommandCache` có CRC32, tính digest chuẩn DATA-01 | `HOME_ASSESSMENT` + test host C++ |
| `HomeRuntime.h` | Tác vụ `homeIoTask` trên core 1 (`HOME_ACTION_PIN = GPIO33`, RGB LED, còi `Reminder.h`), NVS namespace `"slab-home"`, outbox FIFO và khôi phục sau boot | `HOME_ASSESSMENT` |
| `Wearable.h`, `WearableConfig.h`, `FallDetector.h`, `MpuProfile.h`, `AlertJournal.h` | Toàn bộ chuỗi phát hiện ngã MPU6050, SOS, `event`/`event_ack`/`command` giữ nguyên | `WEARABLE_EMERGENCY` |
| `HealthRawDirect.ino` | Chia nhánh qua `#if FIRMWARE_MODE == FIRMWARE_MODE_WEARABLE_EMERGENCY`; giữ nguyên thu MAX30102 + MLX90614, `RawSession` (`12.632` byte), LittleFS `.tmp`→`.ready`, MQTT TLS, `raw`/`ack` và `Reminder.h` (`control`/`control_ack`) | Dùng chung |

## 2. So sánh hành vi hai cấu hình

| Hạng mục | `WEARABLE_EMERGENCY` (mặc định `1`) | `HOME_ASSESSMENT` (`2`) |
|---|---|---|
| Tự đo khi boot / RESET | Có (`measurementRequested = true`) | **Không**; vào `idle` (hoặc `recovering` nếu còn manifest/raw) chờ lệnh MQTT |
| Phụ thuộc `MPU6050` / SOS / `AlertJournal` | Có (`mpuHealthy`, `emergency`, `pendingAlerts`) | **Không**; đo không cần MPU trên mạch |
| Topic MQTT điều khiển | `<device>/event_ack`, `<device>/command` | `<device>/measurement_control`, `<device>/measurement_status`, `<device>/measurement_status_ack` |
| Nút `GPIO33` + LED | Bấm ngắn SOS, giữ 2s tắt báo động; LED đỏ ưu tiên báo động | Bấm ngắn xác nhận lượt chờ; giữ 2s hủy lượt đang chờ/đo; LED phản ánh chờ xác nhận / chờ tay / gửi / lỗi |
| `RawSession` 12.632 byte & `raw`/`ack` v2 | Giữ nguyên | Giữ nguyên |
| Điều kiện xóa file `.ready` | Sau đủ 30 batch `ack` | Sau đủ 30 batch `ack` **và** `measurement_status_ack` có `finalized=true` |
| Timeout / lỗi cảm biến khi thu | `fatal(...)` giữ task SOS/MPU | Báo trạng thái terminal `failed` (`confirmation_timeout`, `contact_timeout`, `sensor_error`, `storage_error`) cho backend |

## 3. Cách biên dịch hai cấu hình

Yêu cầu giữ `WiFiConfig.h` và `MqttCloud.h` cục bộ bên cạnh `HealthRawDirect.ino` (không commit hai file này). Khi truyền flag cho `arduino-cli`, dùng `compiler.cpp.extra_flags` và `compiler.c.extra_flags` (không ghi đè `build.extra_flags` vì sẽ làm mất `-DESP32=ESP32` của core 3.3.12).

```powershell
# 1) WEARABLE_EMERGENCY (mặc định, khôi phục bản đang dùng)
& 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' `
  --config-file 'C:\Users\Admin\.arduinoIDE\arduino-cli.yaml' compile `
  --fqbn esp32:esp32:esp32 --build-path 'D:\Project\IOT\.build\fw01-wearable' --jobs 2 --warnings more `
  'D:\Project\IOT\firmware\HealthRawDirect'

# 2) HOME_ASSESSMENT (nạp qua Arduino IDE có thể đổi dòng #define FIRMWARE_MODE trong BuildMode.h)
& 'C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' `
  --config-file 'C:\Users\Admin\.arduinoIDE\arduino-cli.yaml' compile `
  --fqbn esp32:esp32:esp32 --build-path 'D:\Project\IOT\.build\fw01-home' `
  --build-property 'compiler.cpp.extra_flags=-DFIRMWARE_MODE=2' `
  --build-property 'compiler.c.extra_flags=-DFIRMWARE_MODE=2' --jobs 2 --warnings more `
  'D:\Project\IOT\firmware\HealthRawDirect'
```

## 4. Kết quả biên dịch và kiểm thử (01/12/2026)

- **Biên dịch `WEARABLE_EMERGENCY` (mặc định `FIRMWARE_MODE=1`):** PASS (mã thoát `0`). Sketch: `1.125.622 / 1.310.720` byte (`85%`); Global variables: `71.964 / 327.680` byte (`21%`, còn `255.716` byte).
- **Biên dịch `HOME_ASSESSMENT` (`FIRMWARE_MODE=2`):** PASS (mã thoát `0`). Sketch: `1.129.578 / 1.310.720` byte (`86%`); Global variables: `85.724 / 327.680` byte (`26%`, còn `241.956` byte).
- **Host C++17 & Python contract parity (`iot_lab/tests/test_home_firmware.py` + `tests/cpp/home_measurement_test.cpp`):**
  - Biên dịch với `c++ -std=c++17 -Wall -Wextra -Werror` không warning/lỗi.
  - **4/4 PASS**: test lựa chọn `BuildMode.h`, toàn bộ unit test `HomeSha256`/`HomeMeasurement`, end-to-end C++ `Controller` <-> `MeasurementService` + `MeasurementStatus` + `MeasurementResults` (`SLRAW1` SHA-256, `status_digest`, chặn xóa raw trước `finalized=true`, mở khóa sau `finalized=true`, `query` idle xả lease), và luồng hủy từ xa bằng `cancel`.
- **Nhóm firmware & giao thức đo (`test_home_firmware`, `test_reminder_firmware`, `test_measurement_contract`, `test_measurement_service`, `test_measurement_status`):** **63/63 PASS**.
- **Website portal (`health_portal.test_server`):** **11/11 PASS**.
- **Bộ hồi quy DATA-06 (`iot_lab/tests/run_data06_regression.py`):** **221/221 PASS**.
- **`git diff --check`:** PASS.

## 5. Phần mở trước khi bật vận hành thực tế

- Chưa nạp firmware lên mạch ESP32 (`COM7`) và chưa chạy kiểm thử trực tiếp với MAX30102/MLX90614/LED/GPIO33/NVS thật.
- `PubSubClient` hiện không truyền cờ MQTT `retained` của broker xuống `callback`, nên broker/ACL và worker phía gửi vẫn phải bảo đảm không publish retained lên `measurement_control` / `measurement_status` / `measurement_status_ack` (ESP32 vẫn kiểm tra chặt schema, TTL ≤ 30s và `expected_boot_id`).
- Khi sẵn sàng chạy thật (các bước kế tiếp FW-02…FW-05 trên mạch), cần cấu hình `DEVICE_ID`, broker ACL cho nhánh `measurement_control` / `measurement_status` / `measurement_status_ack`, tài khoản site thật và bật `MEASUREMENT_CONTROL_ENABLED=true`.
