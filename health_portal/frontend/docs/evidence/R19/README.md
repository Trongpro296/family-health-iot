# Minh chứng kỹ thuật R19 — Lịch nhắc đo theo từng thành viên

- Nhiệm vụ: [R19_LICH_NHAC_THEO_THANH_VIEN.md](../../tasks/R19_LICH_NHAC_THEO_THANH_VIEN.md)
- Trạng thái: **DONE** — đã [review trực quan desktop/mobile](visual-review.md).

## 1. Thành phần đã triển khai

- [src/features/reminders/reminderUtils.js](../../../src/features/reminders/reminderUtils.js):
  - Quy đổi thời gian theo UTC+7 (`toVnClockParts`, `toVnDayFromIso`, `0 = T2 .. 6 = CN`) khớp backend `iot_lab/family_tracking.py`.
  - Mặc định `enabled: false` (`DEFAULT_REMINDER_PREF` / `formatReminderFormState(null)`) — không tự bật lịch cho thành viên chưa cấu hình.
  - Kiểm tra đầu vào `validateReminderInput` (`HH:MM`, ít nhất một ngày `0..6` duy nhất) và điều kiện đến giờ `isReminderDue` / `computeDueReminders` (cân nhắc `enabled`, `weekdays`, `hhmm >= time`, `snoozed_until`, `acknowledged_date`, và `lastMeasurementAt` trong cùng ngày UTC+7).
- [src/features/reminders/useReminderClock.js](../../../src/features/reminders/useReminderClock.js):
  - Đồng hồ 60 giây thuần trong bộ nhớ (`REMINDER_TICK_INTERVAL_MS = 60_000`) cộng `serverTimeOffsetMs`, không gọi `/api/session` hay API nền nên không kéo dài thời hạn phiên nhàn rỗi (`idle session`).
- [src/features/reminders/RemindersPage.jsx](../../../src/features/reminders/RemindersPage.jsx):
  - Chọn đúng thành viên, hiển thị cảnh báo phạm vi rõ ràng (chỉ nhắc khi đã đăng nhập và đang mở website; không push, không còi ESP32, không tự động đo, không lưu PHI vào `localStorage`).
  - Lưu qua `POST /api/family/:patient/preferences` kèm `expected_version`; xử lý xung đột `409` bằng nút tải lại hồ sơ mới nhất; chặn response về muộn ghi đè khi người dùng đã chuyển thành viên hoặc đổi phiên (`latestContextRef` + `savingMemberId`).
- [src/features/reminders/ReminderBanner.jsx](../../../src/features/reminders/ReminderBanner.jsx):
  - Banner nhẹ nhàng hiển thị các thành viên đang đến giờ với `Mở đo` (chỉ điều hướng `/members/:id/tracking`, không gửi `POST /api/measurements`), `Để sau 15 phút` (`action: 'snooze'`) và `Bỏ nhắc hôm nay` (`action: 'done'`).
- [src/features/members/memberUtils.js](../../../src/features/members/memberUtils.js), [src/app/InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx), [src/styles/infinity.css](../../../src/styles/infinity.css):
  - Nối `lastMeasurementAt`, `useReminderClock`, `dueReminderMembers`, `ReminderBanner`, `RemindersPage` và đồng bộ cache thành viên sau khi lưu/hoãn/bỏ qua.

## 2. Kết quả kiểm thử tự động (sau thay đổi mã nguồn cuối)

Thực hiện tại `D:/Project/IOT/health_portal/frontend`:

- `npm run lint`: PASS (`eslint .`, 0 lỗi / 0 cảnh báo).
- `npm run test -- --run`: PASS (`12/12` file test, `59/59` test case, gồm `4/4` test mới trong [tests/reminders.test.jsx](../../../tests/reminders.test.jsx) cho đổi ngày UTC+7 `23:55` vs `00:05`, `0=T2..6=CN`, `snoozed_until`, `acknowledged_date`, `last_measurement_at` hôm nay UTC+7, timer 60s không gọi `fetch`, mặc định tắt khi `null`, `409` conflict reload, đổi thành viên giữa lúc save trả muộn, và `Mở đo` / `Để sau 15 phút` / `Bỏ nhắc hôm nay` không tự `START`).
- `npm run build`: PASS (`vite build`, 151 modules, build sạch ra `dist/`).

## 3. Kiểm chứng HTTP trên dev proxy (`5175 -> 8601`)

Kiểm tra trực tiếp qua `http://127.0.0.1:5175` nối backend demo RAM tại `8601` (với header `Origin: http://127.0.0.1:5175` và cookie phiên demo + `X-CSRF-Token`, không chạm cổng `8600`):

- 5 module Vite `/src/features/reminders/*` (`index.js`, `reminderUtils.js`, `useReminderClock.js`, `RemindersPage.jsx`, `ReminderBanner.jsx`): đều trả `HTTP 200`.
- `POST /api/demo` → `200`; `GET /api/family` → `200` (`members=3`, cả thành viên đầu và thứ hai đều `ver=1`, `family_reminder=None`).
- `POST /api/family/:id/preferences` (`enabled: true`, `time: "08:00"`, `weekdays: [0..6]`) → `200` (`new_ver=2`, `timezone: "Asia/Ho_Chi_Minh"`, `delivery: "website_open"`). Thành viên khác vẫn giữ nguyên `family_reminder=None`, `ver=1`.
- `POST /api/family/:id/reminder-action` với `action: "snooze"` → `200` (`snoozed_until` cộng thêm 15 phút); `action: "done"` → `200` (`acknowledged_date="2026-12-03"`).
- `POST /api/family/:id/preferences` tắt lại (`enabled: false`) → `200`; `POST /api/logout` → `200`.

## 4. Hạn chế và phần cần kiểm tra trực quan

- Bộ test Vitest chạy trên jsdom với `fetch` mô phỏng cho nhánh UI/timer; phần kiểm chứng live HTTP xác nhận API và module trên demo RAM.
- Chưa chốt **DONE** cho tới khi người dùng kiểm tra trực quan desktop/390px và xác nhận luồng thực tế trên trình duyệt (`5175 -> 8601`).

Review ngày 03/12/2026 đã hoàn tất. Kết quả mới và ghi nhận benchmark nhạy tải máy xem [visual-review.md](visual-review.md).
