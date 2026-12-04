# R10 — Minh chứng kỹ thuật: Màn hình đo tập trung & điều phối ESP32

Ngày cập nhật: 2026-12-03
Trạng thái: **DONE** — đã review trực quan và sửa bố cục tập trung. Xem [minh chứng mới nhất](visual-review.md).

## 1. Thành phần đã triển khai

- [measurementUtils.js](../../../src/features/measurements/measurementUtils.js): ánh xạ trạng thái thiết bị (`DEVICE_REASON_LABELS` gồm `stale > 15s`, `clock_untrusted`, `device_busy`, `wrong_mode`, `never_observed`), pha lệnh đo (`REQUEST_STATE_LABELS`, `PROGRESS_PHASES`), lý do dừng/lỗi (`ERROR_REASON_LABELS`), hướng dẫn theo pha (`getCoachContent`), kiểm tra điều kiện đo lại (`canCreateMeasurementForVisit`), rút gọn mã yêu cầu (`YC-…`). Không giả bộ đếm ngược JS khi firmware chưa cung cấp tiến độ từng giây.
- [useMeasurementPolling.js](../../../src/features/measurements/useMeasurementPolling.js): hook `useMeasurementPolling` poll mỗi `3000ms` **chỉ khi** đã đăng nhập và có yêu cầu đo chưa kết thúc hoặc probe đang chờ; tự dừng khi đạt trạng thái terminal (`completed`/`failed`/`cancelled`/`rejected`/`expired`), đổi phiên, đăng xuất hoặc unmount. Hàm `waitForFreshDeviceProbe` gửi `POST /api/devices/:id/probe` trước START và chỉ cho phép tạo yêu cầu khi chính `command_id` mới trả `state: 'responded'`, `ready_for_request: true`, `!busy`.
- [MeasurementCoach.jsx](../../../src/features/measurements/MeasurementCoach.jsx) & [MeasurementProgress.jsx](../../../src/features/measurements/MeasurementProgress.jsx): hiển thị hướng dẫn vật lý theo pha (cố định tay → bấm **GPIO33** → kiểm tra tiếp xúc → giữ yên thu mẫu → có thể nhấc tay khi `uploading` → chờ lưu & phân tích), thanh 6 bước tiến trình và cảnh báo `cancel_requested` phân biệt rõ với `cancelled` đã có xác nhận từ thiết bị.
- [MeasurementFocus.jsx](../../../src/features/measurements/MeasurementFocus.jsx): chế độ **Màn hình đo tập trung** mặc định khi có lượt đo đang chạy (đưa `MeasurementCoach`, `MeasurementProgress` và nút `Hủy yêu cầu đo` lên đầu; đưa thông số thiết bị, mã request/session đầy đủ, lịch sử các lần thử và tóm tắt lượt theo dõi vào `DetailsPanel` gập gọn). Hỗ trợ nút thao tác mô phỏng ESP32 khi chạy phiên demo RAM (`probe_ready`, `hold_busy`, `release_busy`, `step_next`, `complete_good`, `complete_partial`, `complete_poor`, `cancel_on_device`).
- [TrackingPage.jsx](../../../src/features/tracking/TrackingPage.jsx), [VisitReadyPanel.jsx](../../../src/features/tracking/VisitReadyPanel.jsx), [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx), [infinity.css](../../../src/styles/infinity.css): gắn điều phối R10 vào lượt theo dõi đã ghi nhận/chờ đo mà vẫn giữ callback truyền rõ `member.id` khi quay về tạo lượt.

## 2. Kết quả kiểm tra tự động sau chỉnh sửa cuối

Chạy tại `D:/Project/IOT/health_portal/frontend`:

- `npm run lint`: **PASS** (`eslint .`, exit code `0`).
- `npm run test -- --run`: **PASS 8/8 file, 40/40 test** (`3.72s`), gồm 6 test mới tại [measurements.test.jsx](../../../tests/measurements.test.jsx):
  - Unit rules: `formatShortRequestId`, 6 pha `computeProgressSteps` không giả đếm ngược, `getCoachContent` từ cố định tay/GPIO33 đến nhấc tay ở `uploading`, cảnh báo `observation_stale` & `clock_untrusted`.
  - Pre-START probe & chống trùng: thiết bị ban đầu có `pending_query` cũ (`cmd_stale_old`) không thể bỏ qua probe mới; probe 1 trả `busy` chặn `POST /api/measurements`; double-click khi `cmd_fresh_2` sẵn sàng chỉ phát **duy nhất 1** `START` từ thao tác người dùng.
  - Polling + Focus + Cancel ACK: `waiting_confirmation` → `uploading` → `Hủy yêu cầu đo` giữ `reconciling` + `cancel_requested` (chưa kết luận đã hủy) → xác nhận `cancelled` dừng hẳn polling.
  - Khóa nút bắt đầu đo khi `control_enabled=false`.
- `npm run build`: **PASS** (`vite build`, `dist/assets/index-Bblyl2Xy.js`, `dist/assets/index-C18cgNKD.css`).

## 3. Kiểm tra HTTP & pipeline demo sống (`5175 -> 8601`)

- Các module mới dưới `src/features/measurements/` đều trả HTTP `200`.
- `POST /api/demo` (`200`), tạo lượt định kỳ (`POST /api/visits/routine`), `GET /api/devices` trước probe (`ready_for_request: false`) và `POST /api/measurements` bị chặn `409`.
- `simulate` `hold_busy` -> `POST /api/measurements` bị chặn `409` (`BUSY_GUARD`).
- `release_busy` -> gửi `POST /api/measurements` lặp 2 lần với cùng `operation_id` hội tụ về **1** request (`200`/`200`).
- `POST /api/measurements/:id/cancel` trả `200` với `state: reconciling`, `cancel_requested: true`; sau `cancel_on_device` chuyển `cancelled`.
- Đo lại + `simulate` `complete_good` sinh đủ 1 bản ghi kết quả (`outcome: usable`, HTTP `200`), sau đó `POST /api/logout` (`200`).

## 4. Phạm vi review và giới hạn

1. Đã kiểm chứng desktop/mobile; xem [visual-review.md](visual-review.md). Demo đi từ acquiring qua uploading đến complete trong cùng thao tác; coach uploading được xác minh trong test, không phải ảnh live pha uploading.
2. Phần cứng ESP32 thật và `site` thật cổng `8600` chưa kiểm chứng trong R10 (thuộc R16/R18); không chỉnh sửa firmware hay động vào `8600`.
3. Gợi ý kiểm tra nhanh trên `http://127.0.0.1:5175`:
   - Mở bản minh họa RAM → chọn thành viên → tạo lượt **Đo định kỳ** → bấm `1. Phản hồi thiết bị sẵn sàng` → bấm `Bắt đầu yêu cầu đo trên ESP32` → xem **Màn hình đo tập trung** (Coach + 6 pha + nút Hủy lên trước, chi tiết kỹ thuật gập gọn).
   - Bấm `Tiến 1 pha trạng thái` để xem pha đổi từ **Bấm GPIO33** → **Kiểm tra tiếp xúc** → **Thu mẫu (~15s)** → hoàn tất (demo xử lý gửi dữ liệu thô ngay trong cùng thao tác), thử **Hủy yêu cầu đo** để kiểm chứng cảnh báo chờ ESP32 xác nhận trước khi bấm `Xác nhận hủy từ ESP32`.
   - Thử `F5` giữa lúc đo để kiểm chứng khôi phục đúng yêu cầu và pha đang chạy.
