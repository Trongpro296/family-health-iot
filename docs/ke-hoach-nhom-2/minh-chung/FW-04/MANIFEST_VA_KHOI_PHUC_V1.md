# FW-04 — Manifest bền vững, khôi phục sau mất nguồn và tương thích raw (v1)

Ngày: **01/12/2026**, UTC+7. Trạng thái: **REVIEW** — đã hoàn tất phần mã, xác minh tính toàn vẹn `Manifest`/`RawSession` trên LittleFS + NVS `"slab-home"`, kiểm thử C++ đơn vị và kiểm thử tích hợp Python/C++; **chưa nạp lên mạch thật (`COM7`)** và **chưa bật `MEASUREMENT_CONTROL_ENABLED=true`**.

## 1. Cấu trúc dữ liệu bền vững và tương thích `RawSession`

### 1.1 Bảo toàn `RawSession` v1 (12.632 byte)

- File nhị phân raw tại [FirmwareTypes.h](../../../../firmware/HealthRawDirect/FirmwareTypes.h) giữ nguyên hoàn toàn giữa `WEARABLE_EMERGENCY` và `HOME_ASSESSMENT`:
  - `RawSession`: `sizeof(RawSession) == 12632` byte (`static_assert` tại cả [FirmwareTypes.h](../../../../firmware/HealthRawDirect/FirmwareTypes.h) và `testFw04ManifestRecoveryAndCompatibility()`).
  - `SESSION_MAGIC = 0x534C4142`, `SESSION_VERSION = 1`, `SAMPLE_HZ = 100`, `PAIRS_PER_BATCH = 50`, `SESSION_PAIRS = 1500`, `SESSION_BATCHES = 30`.
  - Tuyệt đối không lưu `patient_id`, `assessment_id` hay `request_id` trong file raw; việc gắn người chỉ diễn ra trên backend qua `session_id` + `samples_sha256` đã ký/khớp từ `measurement_status`.
- Quy trình ghi nguyên tử trên LittleFS (`commitSession()` / `recoverTemporaryFiles()` tại [HealthRawDirect.ino](../../../../firmware/HealthRawDirect/HealthRawDirect.ino)):
  - Ghi vào `/raw_<session_id>.tmp`, `flush()`, đọc lại kiểm tra `CRC32` + schema qua `loadSession()`, rồi mới `LittleFS.rename(.tmp, .ready)`.
  - Nếu mất nguồn khi đang có `.tmp`: lúc boot `recoverTemporaryFiles()` nâng cấp `.tmp` hoàn chỉnh thành `.ready`; mọi `.tmp` dở dang/lỗi CRC được **giữ nguyên** và bật `flashProblem = true`, không tự xóa hoặc báo thành công giả.

### 1.2 Khóa NVS cố định dung lượng trong namespace `"slab-home"`

- Toàn bộ trạng thái điều phối lưu trong 3 POD cố định kích thước có `CRC32` ở cuối struct (`offsetof(..., crc)`), không cấp phát động và không sinh tombstone phình NVS:
  - `fence_v1` (`FenceJournal`, ≤ 64 byte): `lastFence` đơn điệu tăng.
  - `manifest_v1` (`Manifest`, ≤ 2048 byte): `active`, `rawCommitted`, `rawUploaded`, `lastStatusSaved`, `terminalAcked`, `deviceId`, `requestId`, `commandId`, `commandDigest`, `leaseToken`, `fence`, `sessionId`, `originBootId`, `phase`, `revision`, `confirmDeadlineS`, `searchDeadlineS`, `sampleCount`, `samplesSha256`, `reason`, `lastStatus`.
  - `cache_v1` (`CommandCache`, `16` slot, ≤ 12288 byte): bộ nhớ chống lặp + xoay vòng an toàn chỉ trên slot hết hạn hoặc `DEVICE_STATUS`.
- `validateManifest()` tại [HomeMeasurement.h](../../../../firmware/HealthRawDirect/HomeMeasurement.h) kiểm tra đầy đủ:
  - `magic == MANIFEST_MAGIC`, `version == 1`, `CRC32` khớp.
  - Khi `!active`: bắt buộc `phase == IDLE && !rawCommitted && !rawUploaded && !terminalAcked`.
  - Khi `active`: kiểm tra `deviceId`, `requestId` (`req_...`), `commandId` (`cmd_...`), `commandDigest` (64 hex), `leaseToken` (32 hex), `fence >= 1`, `originBootId` (`boot_...`), `sessionId`, `revision >= 1`; ràng buộc `rawUploaded -> rawCommitted`, `rawCommitted <-> (sampleCount == 1500 && hex64(samplesSha256))`, `UPLOADING/COMPLETE -> rawCommitted`, `COMPLETE -> rawUploaded`, và đối chiếu khớp hoàn toàn `lastStatus` (`deviceId`, `requestId`, `leaseToken`, `fence`, `revision`, `state`, `sessionId`, `sampleCount`, `samplesSha256`).

### 1.3 Kiểm soát giới hạn flash & điều kiện xóa

- Trước khi nhận `START` mới và ngay trước khi bắt đầu thu, `homeFlashSpaceOK()` kiểm tra `filesystemReady && !flashProblem` và tối thiểu còn trống `sizeof(session) + 16384` byte; `listPending(..., MAX_SAVED_SESSIONS)` đặt `flashProblem = true` nếu vượt giới hạn số tệp chờ.
- `Controller::canDeleteRaw(sessionId)` trong [HomeMeasurement.h](../../../../firmware/HealthRawDirect/HomeMeasurement.h):
  - Từ chối ngay (`false`) nếu `storageFault == true` hoặc thiếu `sessionId`.
  - Với phiên thuộc manifest hiện hành: chỉ trả `true` khi `isTerminalPhase(phase) && terminalAcked != 0` (tức chỉ sau khi nhận đủ 30 ACK raw **và** `measurement_status_ack` có `saved=true, finalized=true` khớp `request_id`/`revision`/`digest`). ACK `saved=true, finalized=false` giữ `terminalAcked = 0`, tuyệt đối không cho phép xóa `.ready`.
  - Chỉ xóa tệp và gọi `notifyRawDeleted()` sau khi `LittleFS.remove()` thành công; nếu mất nguồn trước `remove()`, lần boot kế tiếp tiếp tục dọn đúng tệp đã finalize rồi mới giải phóng `manifest`.

## 2. Bảng xử lý khôi phục qua từng điểm mất nguồn / reset

| Điểm mất nguồn / tình huống | Trạng thái NVS & LittleFS lúc boot | Hành vi `setup()` + `recoverAfterBoot()` / `loop()` | Dữ liệu & chống trùng |
|---|---|---|---|
| Reset ở `ACCEPTED` / `WAITING_CONFIRMATION` | `manifest` active, `rawCommitted=0`, chưa có `.ready` | `recoverAfterBoot()` chuyển sang `FAILED` (`reason="interrupted"`), tăng revision | Giữ nguyên `sessionId` và `fence`, không tạo phiên thứ hai |
| Reset ở `WAITING_CONTACT` / `ACQUIRING` trước `.tmp` | `manifest` active, `rawCommitted=0`, có `.tmp` dở hoặc không có file | `.tmp` dở bị `recoverTemporaryFiles()` giữ nguyên (`flashProblem=true`); nếu không hỏng flash, `recoverAfterBoot()` báo `FAILED / interrupted` | Không mất `.tmp` để kiểm tra, không báo có kết quả giả |
| Reset ở `ACQUIRING` ngay sau `.tmp -> .ready`, **trước** cập nhật `manifest` | `manifest` vẫn `ACQUIRING`, `rawCommitted=0`, nhưng có `/raw_<sessionId>.ready` hợp lệ | `setup()` khớp `deviceId` + `activeSid`; `recoverAfterBoot()` tính `samples_sha256`, bật `rawCommitted=1`, nâng lên `UPLOADING` và gửi `measurement_status` | Không đo lại, giữ nguyên `sessionId` gắn đúng `request_id` |
| Reset ở `UPLOADING` với `.ready` khớp SHA-256 | `manifest` `UPLOADING` (`rawCommitted=1`, `rawUploaded=0`), `.ready` hợp lệ | `recoverAfterBoot()` xác minh lại `computeSamplesSha256() == manifest.samplesSha256`; khớp → giữ `UPLOADING`, upload 30 gói + `verifyReadySession()` trước khi gửi | Không hỏng byte mẫu, collector nhận đủ 30 gói rồi chuyển `COMPLETE` |
| Reset / hỏng bit flash ở `UPLOADING` (lệch CRC hoặc lệch `samples_sha256`) | `.ready` lỗi CRC (`loadSession=false`) hoặc lệch SHA-256 so với `manifest.samplesSha256` | `setup()` / `recoverAfterBoot()` đặt `flashProblem=true` và `storageFault=true`; `QUERY` báo `phase="fault"`, `canDeleteRaw()` trả `false` | Giữ nguyên `.ready` + manifest để đối soát; không upload sai và không xóa raw |
| Reset ở `UPLOADING` khi `.ready` mất hoàn toàn | `manifest` `UPLOADING` (`rawCommitted=1`, `rawUploaded=0`), không có `.ready` | `recoverAfterBoot()` xóa cờ `rawCommitted`/`sampleCount` và chuyển `FAILED` (`reason="storage_error"`) với cùng `sessionId` | Backend biết lượt thất bại rõ lý do, không treo `uploading` vô hạn |
| Reset ở `COMPLETE` **trước** `finalized=true` | `manifest` `COMPLETE` (`rawUploaded=1`, `terminalAcked=0`), còn `.ready` | `recoverAfterBoot()` tái phát `lastStatus` giữ nguyên `originBootId` và `digest`; `canDeleteRaw()` vẫn `false`; `flushPending()` idempotent tới khi nhận `finalized=true` | Không mất kết quả, không dọn sớm raw |
| Reset ở `COMPLETE` **sau** `finalized=true`, **trước** `LittleFS.remove()` | `manifest` `COMPLETE` (`terminalAcked=1`), còn `.ready` | `recoverAfterBoot()` trả `false` (`NOOP`), `canDeleteRaw()` trả `true`; `flushPending()` bỏ qua upload lại, xóa ngay `.ready` và `notifyRawDeleted()` | Dọn sạch flash mà không phát lại trạng thái thừa hay tạo phiên mới |
| Còn raw `.ready` hợp lệ nhưng **thiếu manifest** (`active=0`, raw wearable cũ / orphan) | `manifest` IDLE (`!active`), còn `/raw_<sid>.ready` | `QUERY` báo `phase="recovering", raw_pending>=1, active_request_id=null`; mọi `START` bị `rejected / busy`; `flushPending()` gửi lên `iot/<dev>/raw` không kèm người, xóa sau 30 ACK | Backend (`MeasurementStatus::note_raw`) đưa vào `unassigned_sessions` (`state="unassigned"`), **không tự gán người** |
| **Hỏng manifest** trong NVS (`manifest_v1` sai CRC/schema) | `validateManifest()` false hoặc `getBytesLength` sai | `loadHomeControlState()` **không** ghi đè `manifest_v1`, đặt `storageFault=true`, `setup()` đồng bộ `flashProblem=true`; `canDeleteRaw()` = `false`; `loop()` dừng mọi thao tác thu/gửi/xóa | Giữ nguyên NVS và raw trên flash làm bằng chứng, báo `phase="fault"` |

## 3. Kết quả biên dịch và kiểm thử (01/12/2026)

- **Biên dịch ESP32 `WEARABLE_EMERGENCY` (mặc định `FIRMWARE_MODE=1`):** PASS (exit `0`) — Sketch `1.125.622 / 1.310.720` byte (`85%`), Global variables `71.964 / 327.680` byte (`21%`).
- **Biên dịch ESP32 `HOME_ASSESSMENT` (`-DFIRMWARE_MODE=2`):** PASS (exit `0`, 0 cảnh báo tại `HomeMeasurement.h`, `HomeRuntime.h`, `HomeSha256.h`, `BuildMode.h`, `Reminder.h`) — Sketch `1.136.726 / 1.310.720` byte (`86%`), Global variables `94.964 / 327.680` byte (`28%`).
- **Cụm firmware + contract + worker (`tests.test_home_firmware`, `test_reminder_firmware`, `test_measurement_contract`, `test_measurement_service`, `test_measurement_status`):** **67/67 PASS** (trong đó `testFw04ManifestRecoveryAndCompatibility` và `test_fw04_crash_recovery_raw_compatibility_and_orphan_isolation` kiểm chứng toàn bộ 10 điểm mất nguồn/lệch SHA/thiếu `.ready`, tương thích `RawSession` 12.632 byte, dọn sau `finalized=true` và cô lập raw không chủ vào `unassigned_sessions` không tự gán cho `ASSESSMENT_A`).
- **Website portal (`health_portal.test_server`):** **11/11 PASS**.
- **Bộ hồi quy toàn cục (`iot_lab/tests/run_data06_regression.py`):** **226/226 PASS** (không còn lỗi nào).
- **`git diff --check`:** PASS.

## 4. Phần còn mở (chờ FW-05 / kiểm thử phần cứng thật)

- Kiểm thử rút nguồn / nhấn reset thật trên bo ESP32 (`COM7`), nạp thử với LittleFS & NVS thật và kết nối end-to-end cùng broker/MongoDB thật (`MEASUREMENT_CONTROL_ENABLED=true`) ở **FW-05**.
