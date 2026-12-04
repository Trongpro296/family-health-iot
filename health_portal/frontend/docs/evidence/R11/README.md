# R11 — Minh chứng kỹ thuật: Kết quả gọn, nhật ký và lịch sử thành viên

Ngày cập nhật: 2026-12-03

## Cập nhật theo yêu cầu sau review

Người dùng yêu cầu phiên có dấu `—` không nằm trong lịch sử. React hiện lọc các bản revision mới nhất bằng cùng quy tắc hiển thị MetricCards: chỉ đưa vào lịch sử khi cả BPM, SpO₂ và nhiệt bề mặt đều có số; trung vị nhiệt chưa ổn định vẫn được giữ số kèm cảnh báo như trước. Lọc trước đếm và phân trang, không phục hồi revision cũ nếu revision mới thiếu chỉ số. URL tới phiên thiếu số cũng không mở chi tiết trong lịch sử. Kết quả tức thời/lượt đo và dữ liệu gốc vẫn giữ để đối chiếu, đo lại; không xóa MongoDB.

Kiểm tra mới: **46/46 test**, lint/build PASS. Browser demo: partial → lịch sử 0 kết quả; đo lại tín hiệu tốt → lịch sử đúng 1 kết quả, không có dòng partial. Đây là hành vi mới thay thế việc hiển thị cả partial trong lịch sử ở `visual-review.md` trước đó.
Trạng thái: **DONE** — đã [review trực quan desktop/mobile](visual-review.md) và chạy lại 45/45 test, lint/build đạt.

## 1. Thành phần đã triển khai

- [resultsUtils.js](../../../src/features/results/resultsUtils.js): đọc chỉ số `bpm` / `spo2` / `surface_temperature` chặt chẽ theo `technical_valid === true` (`getMetricReading`), giữ trung vị nhiệt chưa ổn định từ `quality.temperature.object` (`count > 0`) kèm nhãn cảnh báo rõ ràng (không gọi là thân nhiệt), gom bản ghi trùng revision theo `request_id`, lọc ngày theo múi giờ **UTC+7** (`toVnDateKey`, `filterHistoryByVnDateRange`), phân trang `5` kết quả/trang (`paginateResults`) và kiểm tra điều kiện đo lại (`canRemeasureResult`).
- [MetricCards.jsx](../../../src/features/results/MetricCards.jsx): đặt 3 thẻ chỉ số gọn lên trước kèm lưu ý `SpO₂ chưa hiệu chuẩn`, `dấu — là thiếu dữ liệu/chất lượng (không phải 0)` và `nhiệt độ bề mặt không thay thế thân nhiệt`.
- [JournalForm.jsx](../../../src/features/results/JournalForm.jsx): ghi nhận nhật ký sau đo qua `POST /api/visits/:visitId/journal` với `expected_version` và `entry: { time_of_day, activity, note }` (tối đa 1000 ký tự), khóa thao tác khi đang có `active_request_id`, xử lý `409` bằng tải lại lượt mới nhất và giữ nguyên hoàn toàn `metrics` / `notes` / câu trả lời cũ.
- [ResultDetail.jsx](../../../src/features/results/ResultDetail.jsx) & [MeasurementFocus.jsx](../../../src/features/measurements/MeasurementFocus.jsx): ngay sau khi hoàn tất phiên đo (hoặc khi mở một kết quả trong lịch sử), hiển thị `MetricCards`, thời gian, outcome và nút đo lại (`Đo lại phiên chưa đạt`) / `Đo định kỳ mới` + `JournalForm` lên đầu, đồng thời thu gọn thông số kỹ thuật (`_id`, `session_id`, `algorithm_version`, `raw_available`, `rejection_reasons`, lịch sử các lần gửi lệnh) trong `DetailsPanel`.
- [MemberHistoryPage.jsx](../../../src/features/results/MemberHistoryPage.jsx), [router.jsx](../../../src/app/router.jsx), [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx), [infinity.css](../../../src/styles/infinity.css):
  - Đọc `/api/family/:patientId/history` cho toàn thành viên, hiển thị thông báo khi `truncated: true`, bảo đảm kết quả đã lưu vẫn hiện kể cả khi request đo quá hạn TTL.
  - Đồng bộ bộ lọc ngày `from`, `to` (UTC+7) và `page` vào URL (`/members/:memberId/history?from=...&to=...&page=...`); mở kết quả tải thêm `GET /api/visits/:assessmentId` & `GET /api/results?assessment_id=:assessmentId` đúng scope để có `raw_available` và assignment hiện hành; giữ nguyên bộ lọc & trang khi quay lại; tự ẩn / không giữ chi tiết nếu `resultId` rơi ra ngoài khoảng ngày vừa lọc.

## 2. Kết quả kiểm tra tự động sau chỉnh sửa cuối

Chạy tại `D:/Project/IOT/health_portal/frontend`:

- `npm run lint`: **PASS** (`eslint .`, exit code `0`).
- `npm run test -- --run`: **PASS 9/9 file, 45/45 test** (`3.90s`), gồm 5 test mới tại [results.test.jsx](../../../tests/results.test.jsx):
  - `getMetricReading` ẩn giá trị `technical_valid: false`, giữ trung vị nhiệt chưa ổn định (`Trung vị 4 lần đọc · Chưa đạt kiểm tra ổn định`).
  - Phân trang chính xác cho `0 / 1 / 5 / 6 / 9 / 11` phiên (`1 / 1 / 1 / 2 / 2 / 3` trang) và chuyển ngày UTC+7 chuẩn xác qua mốc 0h VN.
  - Lọc ngày + chuyển trang `?page=2` + mở chi tiết từ lượt khác (`asm_beta`) gọi đúng `GET /api/visits/asm_beta` & `GET /api/results?assessment_id=asm_beta`, lưu `JournalForm` giữ nguyên chỉ số, và lọc ngày loại `res_0006` lập tức đóng khung chi tiết ngoài phạm vi.
  - Khóa `JournalForm` khi đang tồn tại `active_request_id`.
- `npm run build`: **PASS** (`vite build`, `dist/assets/index-dlKi3Xob.js`, `dist/assets/index-B7mnsWsW.css`).

## 3. Kiểm tra HTTP & pipeline demo sống (`5175 -> 8601`)

- 5 module mới dưới `src/features/results/` đều trả HTTP `200` qua Vite.
- Khi đang có request đo hoạt động trên `TEST-HOME-DEMO`, `POST /api/visits/:id/journal` bị chặn `409` (`JOURNAL_BLOCKED_ACTIVE 409`).
- Sau `simulate` `complete_partial`, `GET /api/family/:id/history` (`200`) và `GET /api/results?assessment_id=:id` (`200`, `outcome: partial`, `raw_available: true`) trả về nhất quán; `POST /api/visits/:id/journal` thành công (`200`, `version` tăng) và giữ nguyên vẹn `metrics` (`METRICS_UNCHANGED True`), sau đó `logout` (`200`).

## 4. Phạm vi review và giới hạn

1. Đã review trực quan desktop/mobile; xem [visual-review.md](visual-review.md) cho các luồng, ảnh và giới hạn kiểm chứng.
2. Đồ thị waveform / xu hướng theo ngày sẽ được hoàn thiện ở **R12** (R11 hiện hiển thị trạng thái `raw_available` trong phần chi tiết kỹ thuật thu gọn và sẵn sàng nối waveform).
3. Gợi ý luồng kiểm tra nhanh tại `http://127.0.0.1:5175` (demo RAM):
   - Tạo lượt đo → mô phỏng **Hoàn tất thiếu SpO₂ (partial)** → kiểm tra 3 thẻ chỉ số (`bpm` có số, `SpO₂` là `—`, nhiệt độ hiện đúng giá trị hoặc trung vị chưa ổn định), lưu **Nhật ký sau đo** và bấm `Đo lại phiên chưa đạt`.
   - Sang **Kết quả & lịch sử**: thử lọc `Từ ngày` / `Đến ngày`, bấm xem chi tiết một phiên rồi quay lại (kiểm tra giữ bộ lọc và vị trí trang), và kiểm tra URL detail tự ẩn khi lọc ngày loại bỏ phiên đó.
