# FW-03 — Nhận lệnh đo, chống lặp và phân quyền topic MQTT (v1)

Ngày: **01/12/2026**, UTC+7. Trạng thái: **REVIEW** — đã rà soát, gia cố cache chống lặp + rollback NVS khi ghi lỗi và đối soát toàn bộ cơ chế không `retained` / đúng topic / quyền ACL giữa firmware `HOME_ASSESSMENT`, worker (`measurement_service.py`) và collector (`collector.py`, `measurement_status.py`); **chưa nạp lên mạch (`COM7`)** và **chưa bật `MEASUREMENT_CONTROL_ENABLED=true`**.

## 1. Đối soát các yêu cầu FW-03

| Yêu cầu | Cài đặt thực tế | Mã lỗi / kết quả |
|---|---|---|
| Lệnh sai JSON / schema / sai thiết bị | `JsonWire::parseCommand(..., DEVICE_ID, cmd)` từ chối khóa lạ, khóa trùng, bool thay integer, identity nửa vời, TTL ngoài `(0, 30]`s, sai `device_id` hoặc vượt `1024` byte | `false` (`REJECTED_WIRE` / `HOME CONTROL REJECTED`), không đổi `fence`/`manifest`/`cache` |
| Chưa đồng bộ giờ | `!clockSynced \|\| nowS < MIN_TRUSTED_EPOCH_S` với `START`; `QUERY` vẫn được phép trước NTP để đọc trạng thái | `rejected` / `clock_untrusted` (`START`), `fence` giữ nguyên |
| Hết hạn / sai boot / fence cũ | `nowS < issuedAtS \|\| nowS >= expiresAtS`; `expectedBootId != bootId`; `fence <= fence.lastFence` | `rejected` / `expired`, `boot_mismatch`, `stale_fence`; không cấp `session_id` |
| Gửi lại cùng yêu cầu (cả sau RESET / quá TTL) | `CommandCache::findById()` + `commandDigest` kiểm tra trước kiểm tra TTL/boot; `fence_v1`, `manifest_v1`, `cache_v1` nạp lại từ NVS `"slab-home"` | Trả nguyên bản status/device_status đã lưu (`duplicate=true`), **không tạo phiên thứ hai** |
| Cùng `command_id` khác nội dung | So sánh `strcmp(entry.commandDigest, cmdDig) != 0` cho mọi lệnh có ID trong cache (`START`, `CANCEL`, `QUERY`, kể cả đã reject) | `out.conflict = true`, tăng `conflictCount`, log `HOME CONTROL CONFLICT`, không đổi state |
| Yêu cầu mới khi thiết bị bận | Kiểm tra `hasUnfinalizedMetadata() \|\| rawBacklogCount > 0` trước khi nhận `START` mới (ưu tiên báo `busy` trước thiếu flash) | `rejected` / `busy`; giữ nguyên request đang chạy và `fence`; `cancel` lệch token/request/fence bị bỏ qua |
| Cache đầy (`CMD_CACHE_CAPACITY = 16`) | `CommandCache::selectSlot()` không bao giờ đẩy bản ghi `STATUS` còn hiệu lực (`expiresAtS > nowS`) hay `protectedCommandId` của request đang chạy; `QUERY` chỉ xoay vòng trên slot `DEVICE_STATUS` khi không còn slot trống/hết hạn | Đủ 16 slot `STATUS` còn hạn → `cacheFull=true`, từ chối `rejected / busy`, không tăng `fence` hay xóa cache cũ |
| Lỗi ghi NVS | `StateBackup` lưu `fence`, `manifest`, CRC + 1 slot cache bị chạm; các hàm chuyển pha lưu `prevMf`; nếu `persistHomeState()` thất bại → gọi `rollbackCommand()` / hoàn nguyên `manifest` | Đặt `storageFault=true`, giữ dữ liệu NVS gốc, **không** phát `accepted`/`rejected` giả ra MQTT; `QUERY` báo `phase=fault` |
| Tách biệt nhắc đo `control`/`control_ack` | `receiveReminder()` nhận riêng `iot/<device>/control` vào NVS `"slab-reminder"` chỉ phát còi; `JsonWire::parseCommand` từ chối payload reminder | `REJECTED_WIRE`, không bao giờ bắt đầu lượt đo |

## 2. Hợp đồng MQTT không retained, topic và quyền ACL

### 2.1 Hành vi phía worker / collector hiện tại

- **Worker gửi lệnh (`iot_lab/measurement_service.py` dòng 396):** publish lên đúng `iot/<device_id>/measurement_control` với `qos=1`, `retain=False`, UTF-8 ASCII JSON canonical qua `validate_message('command', ...)`.
- **Collector/worker trả ACK trạng thái (`iot_lab/measurement_status.py` dòng 283):** publish lên đúng `iot/<device_id>/measurement_status_ack` với `qos=1`, `retain=False`.
- **Collector nhận trạng thái (`iot_lab/collector.py` dòng 33, 38–53):** chỉ subscribe `iot/+/measurement_status` ở `qos=1` khi bật `MEASUREMENT_CONTROL_ENABLED`; kiểm tra `validate_topic(..., retained=getattr(msg, "retain", False))`, từ chối mọi gói `retained=True` hoặc lệch `device_id` giữa topic và JSON.
- **Công cụ kiểm tra broker (`iot_lab/check_mqtt.py --home`):** ngoài `raw`, `control_ack`, `event`, cho phép kiểm tra trước quyền subscribe `iot/+/measurement_status` khi cấu hình broker.
- **Giới hạn đã ghi nhận ở tầng thư viện ESP32:** `PubSubClient` 2.8 không truyền bit `retained` của MQTT fixed header vào `callback(topic, bytes, length)`, nên broker/ACL phải chặn quyền publish retained lên các topic `measurement_*`, kết hợp lớp bảo vệ `expected_boot_id` (đổi mỗi lần boot) + `issued_at_s <= now_s < expires_at_s` (TTL ≤ 30s) + `CommandCache` trên ESP32.

### 2.2 Bảng phân quyền Broker ACL cho chế độ `HOME_ASSESSMENT`

| Thực thể / Tài khoản MQTT | Publish (chỉ `retain=False`) | Subscribe | Ghi chú |
|---|---|---|---|
| Thiết bị `esp32-01` (account thiết bị riêng) | `iot/esp32-01/raw`, `iot/esp32-01/measurement_status`, `iot/esp32-01/control_ack`, (`iot/esp32-01/event` nếu dùng chung wearable) | `iot/esp32-01/ack`, `iot/esp32-01/measurement_control`, `iot/esp32-01/measurement_status_ack`, `iot/esp32-01/control` | Khóa đúng nhánh `iot/esp32-01/*`; chặn wildcard `+`/`#` và chặn `retain=True` |
| Backend Collector + Worker | `iot/+/ack`, `iot/+/measurement_control`, `iot/+/measurement_status_ack`, `iot/+/control` | `iot/+/raw`, `iot/+/measurement_status`, `iot/+/control_ack`, `iot/+/event` | Không để trình duyệt web kết nối trực tiếp broker hoặc giữ thông tin đăng nhập MQTT |

## 3. Kết quả biên dịch và kiểm thử (01/12/2026)

- **Biên dịch ESP32 `WEARABLE_EMERGENCY` (mặc định `FIRMWARE_MODE=1`):** PASS (exit `0`) — Sketch `1.125.622 / 1.310.720` byte (`85%`), Global variables `71.964 / 327.680` byte (`21%`).
- **Biên dịch ESP32 `HOME_ASSESSMENT` (`-DFIRMWARE_MODE=2`):** PASS (exit `0`, 0 cảnh báo ở các file mới) — Sketch `1.135.210 / 1.310.720` byte (`86%`), Global variables `94.964 / 327.680` byte (`28%`).
- **Cụm firmware + contract + worker (`test_home_firmware`, `test_reminder_firmware`, `test_measurement_contract`, `test_measurement_service`, `test_measurement_status`):** **66/66 PASS** (trong đó `test_home_firmware` **7/7 PASS**, gồm `testFw03CommandDedupCacheAndRollback`, `test_fw03_worker_collector_non_retained_acl_and_reminder_isolation` và `test_check_mqtt_home_subscribes_measurement_status` cùng mock client).
- **Website portal (`health_portal.test_server`):** **11/11 PASS**.
- **Bộ hồi quy DATA-06 (`iot_lab/tests/run_data06_regression.py`):** **211/224 PASS** — 13 ca lỗi đều nằm ở file có sẵn `test_health_security.py` do test này đặt cố định `self.now = 2026-12-01T07:00:00Z` (`expires_at = +8h = 15:00Z = 22:00 UTC+7`), nên sau 22:00 UTC+7 ngày 01/12/2026 chỉ mục TTL `expireAfterSeconds=0` trong `mongomock` tự xóa bản ghi theo đồng hồ hệ thống `datetime.utcnow()`. Các bộ liên quan firmware/contract/portal đều 100% PASS.
- **`git diff --check`:** PASS.

## 4. Phần còn mở trước khi bật thật

### Sửa kiểm thử phụ thuộc giờ máy sau bàn giao FW-03

- `test_health_security.AuthTests` đã đóng băng riêng `mongomock.utcnow` tại mốc
  fixture trước khi tạo database. Patch được dọn bằng `addCleanup` sau từng test.
  Đồng hồ nghiệp vụ vẫn được tăng chủ động trong các ca idle/absolute expiry.
- Không tắt chỉ mục TTL, không tăng tuổi thọ session và không sửa mã xác thực
  production. Ca absolute expiry kiểm tra document còn tồn tại trước khi gọi
  API để xác nhận backend tự chặn dù TTL chưa dọn.
- Thêm ca tăng riêng đồng hồ TTL để xác nhận mongomock vẫn xóa phiên sau hạn.
  Cụm bảo mật **14/14 PASS**. Log ignored:
  `iot_lab/data/fw03-auth-clock-tests.log`.
- Chạy lại `run_data06_regression.py`: **225/225 PASS** (thêm một ca TTL so với
  224 ca trong lần bàn giao). Log ignored:
  `iot_lab/data/fw03-regression-clock-fix.log`. MQTT trong ca `check_mqtt --home`
  dùng `FakeCheckClient`, không phải nghiệm thu broker/ACL thật. Không chạy lại
  Atlas, không nạp ESP32 hoặc bật cờ điều khiển trong lần sửa test này.

- Kiểm tra ACL thực tế trên broker cloud (EMQX) với hai tài khoản tách biệt (thiết bị vs service) và cờ `MEASUREMENT_CONTROL_ENABLED=true` khi nối mạch thật ở **FW-05**.
