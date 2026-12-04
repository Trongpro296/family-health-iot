# R13 — Minh chứng kỹ thuật: Tổng quan gia đình và thiết bị

Ngày cập nhật: 2026-12-03
Trạng thái: **DONE** — đã [review trực quan desktop/mobile](visual-review.md), hồi quy 55/55 test, lint/build đạt.

## 1. Thành phần đã triển khai

- [OverviewPage.jsx](../../../src/features/overview/OverviewPage.jsx) & [overview/index.js](../../../src/features/overview/index.js):
  - Đặt khối thẻ thành viên (`Hôm nay, ai cần theo dõi?`) ngay đầu trang Tổng quan: hiển thị tên (`in-wrap-anywhere`), badge `Trùng tên` + `HS-…`, năm/ngày sinh, thời gian đo gần nhất UTC+7 (hoặc `Chưa có lần đo hoàn tất`) và nút `Chọn để theo dõi` / `Mở lần theo dõi`.
  - Khối `Lần theo dõi đang mở`: tự hiện các lượt `draft`/`submitted`/`waiting_measurement`/`evaluating`/`needs_remeasure` của thành viên đang chọn (ưu tiên lượt đang gắn lệnh đo trên ESP32) với nút `Tiếp tục lần theo dõi` dẫn thẳng `/members/:memberId/tracking/:visitId`, không ép tạo lượt trùng sau refresh.
  - Dải thống kê có phạm vi (`tối đa 100 thẻ · không tổng toàn site`, không dựng tổng sức khỏe gia đình), kết hợp `TrendChart` (ẩn số giả, dùng đúng dữ liệu `technical_valid` theo thành viên) và thẻ `Lần đo gần nhất` / `Thiết bị đo gia đình` / `Lịch nhắc sắp tới`.
- [DeviceListPage.jsx](../../../src/features/devices/DeviceListPage.jsx) & [devices/index.js](../../../src/features/devices/index.js):
  - Đọc `/api/devices` (`devices` + `control_enabled` từ máy chủ), hiển thị rõ `mode`, `protocol_version`, `clock_synced`, `observed_at` + `age_seconds` + nhãn `Quá hạn (>15s stale)`, `lease_state`, `busy` (**không lộ tên hay mã thành viên khác**) và `readiness_reasons`.
  - Ghi rõ trạng thái sẵn sàng đến từ Query thực tế, không suy từ kết nối MQTT; hỗ trợ nút `Kiểm tra thiết bị (Query)` (`POST /api/devices/:id/probe`) kèm poll ~3s khi có lệnh query đang chờ (`pending`/`retry`/`inflight`) và các nút mô phỏng chỉ bật trong phiên demo RAM.
- [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx) & [infinity.css](../../../src/styles/infinity.css): gỡ bỏ placeholder `Trend` tĩnh & bảng phụ cũ ở Tổng quan và `previewAction` ở Thiết bị, nối thẳng `OverviewPage` và `DeviceListPage`. Đồng bộ invalidation cache `familyOverview` / `memberHistory` / `memberVisits` sau khi lưu hồ sơ hoặc đo xong.

## 2. Bản đồ nguồn dữ liệu từng thẻ

| Thẻ / Khu vực | Nguồn API | Trường hiển thị chính | Query Key / Cách đồng bộ | Ràng buộc riêng tư & phạm vi |
|---|---|---|---|---|
| **Thẻ thành viên đầu trang** (`/overview`) | `GET /api/family` | `_id` (→ `HS-…`), `display_name`, `birth`, `consent`, `last_measurement_at` | `queryKeys.familyOverview(gen, siteId)` — invalidate khi tạo/sửa hồ sơ, tạo/lưu lượt, hoàn tất đo | Giới hạn tối đa 100 thành viên trả về; không đọc toàn site; không lưu `localStorage` |
| **Lần theo dõi đang mở** (`/overview`) | `GET /api/family/:patientId/history` (mảng `visits`) | `_id` (→ `LS-…`), `reason`, `status`, `active_request_id`, `updated_at` | `queryKeys.memberHistory(gen, siteId, memberId)` — Abort khi đổi thành viên | Chỉ hiển thị lượt của `activeMember`; dẫn thẳng URL lượt đang mở |
| **4 ô đếm phạm vi** (`/overview`) | `GET /api/family`, `history`, `devices` | `members.length`, `visits.length`, `results.length`, `devices.length` | Đọc trực tiếp từ 3 queries theo `sessionGeneration` & `siteId` | Không tổng toàn DB; không chấm điểm tổng sức khỏe gia đình |
| **Xu hướng & Lần đo gần nhất** (`/overview`) | `GET /api/family/:patientId/history` (`results`) | `bpm`, `spo2`, `surface_temperature` (`technical_valid`), `computed_at` | `queryKeys.memberHistory(gen, siteId, memberId)` — hủy request cũ bằng `AbortSignal` | Không lấy số mẫu giả; không gộp nhiều thành viên |
| **Danh sách thiết bị & Query** (`/devices`) | `GET /api/devices` & `POST /api/devices/:id/probe` | `control_enabled`, `ready_for_request`, `mode`, `clock_synced`, `observed_at`, `age_seconds`, `busy`, `pending_query` | `queryKeys.devices(gen, siteId, null)` — poll ~3s chỉ khi `pending_query` đang chờ | Không gọi broker MQTT trực tiếp; khi `busy` không lộ thông tin người đang đo |

## 3. Kết quả kiểm tra tự động sau chỉnh sửa cuối

Chạy tại `D:/Project/IOT/health_portal/frontend`:

- `npm run lint`: **PASS** (`eslint .`, exit code `0`).
- `npm run test -- --run`: **PASS 11/11 file, 55/55 test** (`3.97s`), gồm 3 test mới tại [overviewAndDevices.test.jsx](../../../tests/overviewAndDevices.test.jsx):
  - Đặt thẻ thành viên đầu trang, hiển thị `Trùng tên`, tên dài không vỡ chữ, `Chưa có lần đo hoàn tất`, đếm phạm vi `03` và bấm `Tiếp tục lần theo dõi` dẫn thẳng `/members/:id/tracking/:visitId`.
  - Lỗi mạng `GET /api/family` hiển thị `ErrorBanner` + retry khôi phục sạch, không hiện dữ liệu giả.
  - `DeviceListPage` hiển thị `mode`, `clock`, `Quá hạn (>15s stale)`, `busy` không lộ thành viên khác, cảnh báo `MEASUREMENT_CONTROL_ENABLED=false` và `Kiểm tra thiết bị (Query)` phát probe.
- `npm run build`: **PASS** (`vite build`, `dist/assets/index-BwdjNKvw.js`, `dist/assets/index-7jpWZ-tx.css`).

## 4. Kiểm tra HTTP sống trên môi trường demo (`5175 -> 8601`)

- `/src/features/overview/OverviewPage.jsx` và `/src/features/devices/DeviceListPage.jsx` trả HTTP `200` từ Vite.
- `GET /api/family` trả `limit: 100`; `GET /api/devices` trả `control_enabled: true`, `TEST-HOME-DEMO`, `HOME_ASSESSMENT`; `POST /api/devices/TEST-HOME-DEMO/probe` trả `pending`; khi `hold_busy`, response thiết bị giữ `busy: true` và `('pat_' in raw) == False`; `POST /api/logout` (`200`).

## 5. Hạn chế và hạng mục cần REVIEW trực quan

1. Chưa duyệt ảnh desktop (`1440px`) / mobile (`390px`) trong trình duyệt cho R13; cần kiểm tra trực quan trước khi chuyển `R13 -> DONE`.
2. Trên `DeviceListPage`, không kết nối MQTT thật trong phiên demo RAM; thiết bị thật kiểm chứng tại R16/R18.
3. Gợi ý kiểm tra nhanh tại `http://127.0.0.1:5175`:
   - Ở `/overview`: kiểm tra thẻ thành viên đầu trang, thử tạo lượt đang mở rồi quay lại `/overview` kiểm tra nút `Tiếp tục lần theo dõi`.
   - Ở `/devices`: bấm `Kiểm tra thiết bị (Query)` và thử các nút mô phỏng sẵn sàng / bận trong phiên demo RAM.

Lưu ý: các mục chưa review trực quan được mô tả trong báo cáo triển khai cũ bên trên đã được giải quyết theo [visual-review.md](visual-review.md).
