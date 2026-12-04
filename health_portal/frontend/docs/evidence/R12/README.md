# R12 — Minh chứng kỹ thuật: Waveform mở khi cần & xu hướng theo ngày

Ngày cập nhật: 2026-12-03
Trạng thái: **DONE** — đã [review trực quan desktop/mobile](visual-review.md), hồi quy 55/55 test, lint/build đạt.

## 1. Thành phần đã triển khai

- [chartUtils.js](../../../src/features/charts/chartUtils.js): xử lý `buildSegmentedPath` (tự ngắt đoạn `M...L...` tại điểm `null`/không hợp lệ, không nội suy qua khoảng trống), `computeSignalSeries` (tách `Đã lọc · xem nhịp` theo `selected_window`/toàn phiên và `ADC gốc`, kèm 2 kênh nhiệt độ), `formatSampleReadout` theo mẫu và `buildTrendSeries` cho 1 thành viên theo thứ tự **UTC+7**, gom revision mới nhất theo `request_id` và chỉ nối các điểm `technical_valid === true`.
- [SignalChart.jsx](../../../src/features/charts/SignalChart.jsx) & [TemperatureChart.jsx](../../../src/features/charts/TemperatureChart.jsx): 4 biểu đồ SVG đáp ứng CSP (không cần thư viện ngoài, không thay đổi thuật toán phân tích), có trục X thời gian (giây), thang Y và đơn vị đúng (`AC (ADC)`, `ADC`, `°C`).
- [WaveformPanel.jsx](../../../src/features/charts/WaveformPanel.jsx): gắn trong `DetailsPanel` đóng mặc định ở [ResultDetail.jsx](../../../src/features/results/ResultDetail.jsx). Chỉ gọi `GET /api/results/:id/waveform` khi người dùng mở khối đồ thị VÀ `raw_available === true`; cache theo `(sessionGeneration, siteId, memberId, resultId)` kèm `AbortSignal` hủy phản hồi cũ khi đổi phiên/thành viên/đăng xuất; hiển thị thông báo rõ kèm nút `Thử tải lại` nếu raw hết hạn (`raw_unavailable`) hoặc lệch checksum (`raw_changed`) mà vẫn giữ nguyên các chỉ số đã lưu. Có nút chuyển `Đã lọc · xem nhịp` / `ADC gốc`, `Xem đoạn đánh giá` / `Xem toàn phiên` và thanh trượt xem giá trị từng mẫu.
- [TrendChart.jsx](../../../src/features/charts/TrendChart.jsx) & [MemberHistoryPage.jsx](../../../src/features/results/MemberHistoryPage.jsx): hiển thị xu hướng theo ngày của **1 thành viên** (`Nhịp mạch (bpm)`, `SpO₂ (%)`, `Nhiệt bề mặt (°C)` — mỗi tab một chỉ số), dùng timestamp **UTC+7**, tự ngắt đường tại điểm thiếu chất lượng hoặc trung vị nhiệt chưa ổn định (`technical_valid: false`), không gộp nhiều thành viên hay nhiều revision của cùng request.
- [infinity.css](../../../src/styles/infinity.css) & [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx): bố cục lưới 2 cột (desktop) / 1 cột (mobile `<= 960px`) cho 4 biểu đồ, nút chạm tối thiểu `44px`.

## 2. Kết quả kiểm tra tự động & benchmark sau chỉnh sửa cuối

Chạy tại `D:/Project/IOT/health_portal/frontend`:

- `npm run lint`: **PASS** (`eslint .`, exit code `0`).
- `npm run test -- --run`: **PASS 10/10 file, 52/52 test** (`3.99s`), gồm 6 test mới tại [charts.test.jsx](../../../tests/charts.test.jsx):
  - `buildSegmentedPath`, tách 2 chế độ `filtered`/`raw` trên `selected_window` vs toàn phiên, giữ 4 kênh IR/RED/bề mặt/môi trường.
  - `buildTrendSeries` gom revision cùng `request_id` và **ngắt đường** tại điểm trung vị nhiệt chưa ổn định (`technical_valid: false`).
  - Benchmark thực tế trên Vitest (`R12 chartUtils segmentation, trend validation & 1500/500 benchmark`): `computeSignalSeries` + `buildSegmentedPath` cho `1500` mẫu × 2 kênh (`< 200ms`) và `buildTrendSeries` cho `500` kết quả (`< 150ms`) hoàn tất tổng ca test trong **96ms**.
  - Đóng mặc định `WaveformPanel` phát **0 request** `/waveform`; mở tải đủ 4 biểu đồ; đổi từ `res_w1` sang `res_w2` **abort** `AbortSignal` phản hồi cũ và không ghi đè; xử lý `raw_unavailable` và lỗi checksum (`raw_changed`) có nút `Thử tải lại` và giữ nguyên chỉ số; `TrendChart` đổi tab độc lập cho BPM/SpO₂/Nhiệt.
- `npm run build`: **PASS** (`vite build`, `dist/assets/index-DGDyYKqh.js`, `dist/assets/index-DOrOzdVX.css`).

## 3. Kiểm tra HTTP & dữ liệu waveform thật trong demo (`5175 -> 8601`)

- 5 module mới dưới `src/features/charts/` trả HTTP `200` qua Vite.
- Sau hoàn tất `complete_good` trong phiên demo RAM, `GET /api/results/:id/waveform` trả HTTP `200`: `count=1500`, `sample_rate_hz=100`, `len(ir)=1500`, `len(red)=1500`, `len(filtered)=1500`, `len(temperatures)=20`, `filter_label="Bandpass 0.5–3.5 Hz · khử xu hướng DC"`, sau đó `POST /api/logout` (`200`).

## 4. Hạn chế và hạng mục cần REVIEW trực quan

1. Chưa chụp ảnh / duyệt trực quan desktop (`1440px`) và mobile (`390px`) trong trình duyệt cho R12; cần duyệt trước khi chốt `R12 -> DONE`.
2. Quyết định giữ SVG thuần tự dựng (đối chiếu HTML baseline và tuân thủ CSP, <100ms cho 1500 điểm/500 phiên), chưa thêm thư viện chart ngoài như Recharts.
3. Gợi ý kiểm tra nhanh tại `http://127.0.0.1:5175` (bản demo RAM):
   - Đo xong (hoặc mở 1 phiên trong **Kết quả & lịch sử**): kiểm tra tab **Xu hướng** theo từng chỉ số `Nhịp mạch` / `SpO₂` / `Nhiệt bề mặt` và xác nhận khối `Xem biểu đồ tín hiệu & nhiệt độ (Waveform)` mặc định đóng.
   - Mở khối Waveform: kiểm tra đủ 4 biểu đồ (`Tín hiệu IR`, `Tín hiệu RED`, `Nhiệt độ bề mặt`, `Nhiệt độ cảm biến / môi trường`), bấm đổi `Đã lọc · xem nhịp` ↔ `ADC gốc`, `Xem toàn phiên` ↔ `Xem đoạn đánh giá`, kéo thanh trượt xem giá trị mẫu.

Lưu ý: các mục chưa review trực quan được mô tả trong báo cáo triển khai cũ bên trên đã được giải quyết theo [visual-review.md](visual-review.md).
