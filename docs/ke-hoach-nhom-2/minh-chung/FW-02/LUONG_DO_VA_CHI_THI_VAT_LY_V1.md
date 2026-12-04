# FW-02 — Kiểm tra và hoàn thiện luồng đo, xử lý lỗi và chỉ thị vật lý (v1)

Ngày: **01/12/2026**, UTC+7. Trạng thái: **REVIEW** — đã rà soát toàn bộ mã FW-01, vá các lỗ hổng phát hiện khi phân tích luồng lỗi/chỉ thị, chuẩn hóa LED/còi/log cho người vận hành, biên dịch cả hai cấu hình ESP32 và kiểm thử bằng host C++17 + backend Python parity; **chưa nạp lên mạch thật (`COM7`)**.

## 1. Kết quả rà soát mã FW-01 (đã có vs còn thiếu)

| Hạng mục | Đã có ở FW-01 | Phần thiếu / lỗi phát hiện & đã xử lý ở FW-02 |
|---|---|---|
| Kiểm tra flash trước lệnh | Kiểm tra `!flashProblem && filesystemReady` ở lệnh `start` và check dung lượng trống trước `acquireSession` | `handleCommand` chưa kiểm tra trước dung lượng LittleFS trống -> đã thêm `homeFlashSpaceOK()` (dùng tính toán không tràn số `total > used`) ngay khi nhận `start` để từ chối `rejected / storage_error` trước khi bắt người dùng bấm nút |
| Lỗi cảm biến khi chờ đo | Đếm 3.000 ms không có mẫu MAX30102 | Chưa fail ngay khi `measurementSensorsOK` chuyển `false` lúc vào `loop()` và chưa ngắt khi MLX90614 đọc lỗi liên tiếp -> đã thêm fail-fast `sensor_error` ở đầu `acquireSession` và ngưỡng `5` lần lỗi nhiệt độ liên tiếp |
| Bỏ tay giữa chừng | `resetCapture` reset RAM mẫu về `0`, giữ nguyên `session_id` | LED ở `ACQUIRING` vẫn giữ một kiểu xanh; nay tách `homeCapturingActive` để khi bỏ tay giữa chừng LED quay về `waiting_contact_blink_blue` (nhắc đặt lại tay, không phát chuyển pha lùi trái hợp đồng trên MQTT) kèm log `CAPTURE RETRY (giu session ...)` |
| Hủy sau khi đã lưu raw | `cancelButton` đổi `phase = cancelled` và giữ `rawCommitted = 1` | `homeNotifyRawUploaded` có thể lặp lại xử lý khi không ở `UPLOADING` -> siết `markRawUploaded()` chỉ chuyển `UPLOADING → COMPLETE`, giữ nguyên `CANCELLED` không ghi đè; khi reboot đã có `terminalAcked=1`, bỏ qua re-upload để dọn `.ready` ngay |
| Chống ghi đè cache lệnh | `CommandCache` 16 slot CRC32 | Nếu có >= 16 lệnh `query` trong lúc người dùng đang đo lâu hơn TTL 30s, slot `command_id` đang chạy có thể bị ghi đè -> bổ sung tham số `protectedCommandId` trong `CommandCache::record()` bảo vệ `manifest.commandId` cho đến khi request kết thúc |
| Chỉ thị LED / còi / hàng đợi | Outbox `6` phần tử; `IDLE` tắt hết LED; `WAITING_CONTACT` giống `ACQUIRING`; chưa có tín hiệu còi thao tác | Nâng `HOME_OUTBOX_CAP = 12`; chuẩn hóa bộ chính sách thuần C++ `HomeIndicator` cho toàn bộ 11 trạng thái LED + 5 âm báo còi ngắn `CueKind` (tương thích `Reminder.h`), đồng thời cập nhật `homeNetStage`/`homeNetOnline` |

## 2. Bảng chuyển trạng thái chuẩn & xử lý tình huống lỗi

### 2.1 Luồng bình thường

`idle` → nhận `start` (`measurement_control`, kiểm tra schema + NTP + `boot_id` + `fence` + cảm biến + flash + backlog) → `accepted` (`rev=1`, cấp `session_id` duy nhất và ghi `fence_v1` + `manifest_v1` vào NVS) → `waiting_confirmation` (`rev=2`, TTL 120s, còi báo có yêu cầu) → bấm ngắn `GPIO33` → `waiting_contact` (`rev=3`, TTL 60s) → đặt tay ổn định 1s → `acquiring` (`rev=4`, tối thiểu 30s cửa sổ bảo vệ cho lượt thu `1500` cặp / `100 Hz` ~15s) → lưu `.tmp` → CRC → `.ready` & tính `samples_sha256` `SLRAW1` → `uploading` (`rev=5`, còi báo xong 15s) → gửi đủ 30 batch `raw`/`ack` → `complete` (`rev=6`) → nhận `measurement_status_ack` `finalized=true` → xóa `.ready` & xóa manifest → latch xanh lá 2s → `idle`.

### 2.2 Ma trận lỗi, hủy, mất mạng, đầy flash, reset & chống đo trùng

| Tình huống | Điều kiện kích hoạt | Trạng thái / lý do phát về server | Hành vi thiết bị & dữ liệu |
|---|---|---|---|
| Không đặt tay | Quá `SEARCH_BUDGET_S` (`60s`) từ lúc bấm nút chưa thu xong | `failed` / `contact_timeout` | Dừng MAX30102, xóa RAM tạm, giữ nguyên `session_id` (`sample_count=0`), chờ `finalized=true`, đo lại phải dùng request mới |
| Không bấm nút | Quá `CONFIRM_BUDGET_S` (`120s`) từ lúc `accepted` | `failed` / `confirmation_timeout` | Hủy yêu cầu ở RAM, giữ nguyên `session_id`, chờ `finalized=true` |
| Bỏ tay giữa chừng | `ir <= FINGER_THRESHOLD` khi đang thu | Giữ pha `acquiring` nội bộ (log `CAPTURE RETRY`) | Reset buffer mẫu về 0, giữ nguyên `session_id` để đặt tay lại trong hạn `searchDeadlineS`; hết hạn → `failed` / `contact_timeout` |
| Cảm biến không trả mẫu | MAX30102 > 3.000 ms không có mẫu mới hoặc MLX90614 lỗi `5` chu kỳ liên tiếp hoặc `!measurementSensorsOK` | `rejected` / `sensor_error` (lúc `start`) hoặc `failed` / `sensor_error` (khi đang thu) | Tắt MAX30102, bật cảnh báo cảm biến, giữ nguyên `session_id` nếu đã cấp |
| Mất mạng | Mất Wi-Fi / NTP / MQTT trước hoặc trong khi thu/gửi | Giữ manifest trong NVS và `.ready` trong LittleFS | Pre-NTP cho phép `query`, từ chối `start` (`clock_untrusted`). Khi đã lưu `.ready`, replay mỗi 30s (`REPLAY_BUDGET_MS`); khi có mạng trở lại mới gửi status/raw và chỉ xóa sau `finalized=true` |
| Đầy flash | LittleFS còn ít hơn `sizeof(RawSession) + 16384` byte hoặc `commitSession()`/`NVS` lỗi | `rejected` / `storage_error` hoặc `failed` / `storage_error` | Từ chối lệnh mới không tăng `fence`; giữ file hiện có để không mất dữ liệu |
| Hủy | Giữ `GPIO33` 2 giây hoặc nhận `cancel` từ web khớp request/token/fence | `cancelled` / `cancelled_on_device` hoặc `cancelled_by_operator` | Nếu chưa commit raw: dừng MAX30102 và hủy RAM. Nếu đã commit `.ready`: **giữ nguyên `.ready` (`sample_count=1500`)** đến khi nhận `finalized=true` |
| Reset / mất nguồn | Mất điện ở các pha giữa chừng | `failed` / `interrupted` (nếu chưa có `.ready`) hoặc nâng `uploading` (nếu `.ready` khớp `manifest.sessionId`) | Boot mới sinh `boot_id` mới, gửi lại với `session_id` gốc và `revision` tăng; từ chối `start` mới (`busy`) cho tới khi đối soát xong |
| Chống đo trùng | Phát lại `command_id` cũ (kể cả đã hết TTL), gửi `start` khi `busy`, gửi `fence <= last_fence`, hoặc bấm thêm GPIO33 | Trả cached reply / `busy` / `stale_fence` hoặc bỏ qua nút | Chỉ duy nhất `1` `session_id` được tạo cho mỗi `request_id`; đo lại bắt buộc backend tạo request mới với `fence` tăng |

## 3. Bảng LED, còi và log cho người vận hành (`HomeIndicator`)

- **LED (`RED26`, `GREEN27`, `BLUE32`):**
  - `idle_online_ready_green`: xanh lá chớp ngắn (`120ms / 3000ms`) khi rảnh, online, cảm biến OK.
  - `idle_net_connecting_blue`: xanh dương chớp ngắn (`120ms / 3000ms`) khi rảnh, đang nối Wi-Fi/NTP/MQTT.
  - `idle_sensor_warn_red`: đỏ chớp ngắn (`120ms / 3000ms`) khi rảnh nhưng cảm biến MAX/MLX lỗi.
  - `waiting_confirm_double_blue`: xanh dương nháy kép (`1400ms` chu kỳ) khi có yêu cầu chờ bấm `GPIO33`.
  - `waiting_contact_blink_blue`: xanh dương nháy đều (`400ms / 400ms`) khi chờ đặt hoặc đặt lại ngón tay.
  - `acquiring_solid_blue`: xanh dương sáng liên tục khi đang giữ tay thu 15 giây.
  - `uploading_fast_green`: xanh lá nháy nhanh (`200ms / 300ms`) khi đang gửi 30 batch raw.
  - `reconciling_slow_green`: xanh lá nháy chậm (`200ms / 800ms`) khi đã gửi xong và chờ `finalized=true`.
  - `finalized_solid_green`: xanh lá sáng liên tục `2` giây sau khi hoàn tất đối soát `complete`.
  - `cancelled_slow_red`: đỏ nháy chậm (`200ms / 800ms`) khi vừa hủy và chờ `finalized=true`.
  - `fault_fast_red`: đỏ nháy nhanh (`250ms / 250ms`) khi lỗi hệ thống / timeout / cảm biến / lưu trữ.
- **Còi (`GPIO25`, ≤ 400 ms mỗi sự kiện, dùng chung không cản `Reminder.h`):**
  - `REQUEST_ARRIVED` (2 tiếng bíp ngắn), `CONFIRMED` (1 tiếng bíp gọn), `CAPTURE_DONE` (2 tiếng báo xong 15s để nhấc tay), `FINALIZED` (1 tiếng xác nhận hoàn tất), `ERROR_OR_CANCEL` (3 tiếng ngắn cảnh báo lỗi/hủy).
- **Serial log (`9600` baud):** boot banner `PINOUT HOME`, chuyển pha `HOME TRANSITION: ...`, retry đặt lại tay `CAPTURE RETRY (giu session ...)`, log định kỳ 5s `HOME STATUS: net=... sensors=... flash=... phase=... led=... R=.. G=.. B=.. raw_pending=...` và lệnh `STATUS` / `LED_TEST` / `TIME` / `HELP`.

## 4. Kết quả biên dịch và kiểm thử (01/12/2026)

- **Biên dịch ESP32 `WEARABLE_EMERGENCY` (mặc định `FIRMWARE_MODE=1`):** PASS (exit `0`) — Sketch `1.125.622 / 1.310.720` byte (`85%`), Global variables `71.964 / 327.680` byte (`21%`, còn `255.716` byte).
- **Biên dịch ESP32 `HOME_ASSESSMENT` (`-DFIRMWARE_MODE=2`):** PASS (exit `0`, **0 cảnh báo trên các file mới**) — Sketch `1.133.222 / 1.310.720` byte (`86%`), Global variables `94.964 / 327.680` byte (`28%`, còn `232.716` byte).
- **Kiểm thử C++17 (`c++ -std=c++17 -Wall -Wextra -Werror`) + Python parity (`tests.test_home_firmware`):** **5/5 PASS**, bổ sung các ca `testFw02ErrorPathsAndDuplicates`, `testFw02LedAndBuzzerPolicy`, `test_fw02_faults_timeout_flash_cancel_and_reboot_parity` (chạy trực tiếp `Controller` C++ qua `MeasurementService`, `MeasurementStatus`, `MeasurementResults` cho đủ chuỗi bình thường, `contact_timeout`, `sensor_error`, `REBOOT -> interrupted`, hủy lúc `UPLOADING` giữ raw tới khi `finalized=true`, và đo lại với request mới).
- **Cụm firmware + contract + worker (`test_home_firmware`, `test_reminder_firmware`, `test_measurement_contract`, `test_measurement_service`, `test_measurement_status`):** **64/64 PASS**.
- **Website portal (`health_portal.test_server`):** **11/11 PASS**.
- **Bộ hồi quy DATA-06 (`iot_lab/tests/run_data06_regression.py`):** **222/222 PASS**.
- **`git diff --check`:** PASS.

## 5. Phần còn mở trước khi chuyển `DONE`

- Chưa nạp firmware lên bo mạch thật (`COM7`) và chưa chạy kiểm thử vật lý trực tiếp với nút `GPIO33`, 3 LED, còi, MAX30102/MLX90614, rút dây/rút nguồn thật và MQTT broker/collector thật (thực hiện cùng `HW-01` / `FW-05` khi sẵn sàng).
