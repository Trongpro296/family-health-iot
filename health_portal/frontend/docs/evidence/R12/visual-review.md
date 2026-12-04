# R12 — Review trực quan 03/12/2026

Kết luận: **DONE** trong phạm vi R12. IAB đã kết nối lại thành công; kiểm tra trên fixture RAM `127.0.0.1:5175 → 8601`, không truy cập dữ liệu thật 8600 hay thay firmware.

## Kết quả trực tiếp

- Hoàn tất lượt demo tín hiệu tốt; waveform mặc định đóng. Mở panel hiển thị đúng session demo, 1500 mẫu / 100 Hz và đủ 4 biểu đồ IR, RED, nhiệt bề mặt, nhiệt cảm biến/môi trường.
- Chuyển Đã lọc → Xem toàn phiên → ADC gốc → Đã lọc → Xem đoạn đánh giá: đường và đơn vị AC (ADC)/ADC đổi tương ứng. Các chỉ số đã lưu giữ nguyên.
- Thanh trượt bằng ArrowRight chuyển mẫu 0 sang 1: từ `0.00 s · IR 80002 · RED 70001` sang `0.01 s · IR 80004 · RED 70002`.
- Hai phiên tốt và một partial được tạo trong phiên demo: lịch sử/xu hướng đúng 2 phiên đủ số liệu, không hiện partial theo yêu cầu mới của người dùng. Vì partial bị lọc khỏi lịch sử, không dùng live demo này để tuyên bố thấy ngắt đường tại partial; logic ngắt tại điểm không hợp lệ vẫn được kiểm thử riêng.
- Tab BPM/SpO₂/nhiệt bề mặt đổi đúng chỉ số và đơn vị, thời gian UTC+7. Đổi sang thành viên chưa có kết quả xóa trend của người trước.
- Desktop 1440×900 có 2 cột waveform; mobile 390×844 có 1 cột, nút xuống dòng, thanh trượt thao tác được; document clientWidth = scrollWidth = 375px (trừ scrollbar).

## Ảnh

- [Waveform desktop](waveform-desktop.jpg)
- [Waveform mobile](waveform-mobile.jpg)
- [Xu hướng lịch sử desktop](trend-history-desktop.jpg)
- [Xu hướng mobile](trend-mobile.jpg)
- [Xu hướng tổng quan](trend-overview-desktop.jpg)

## Kiểm thử

Chạy lại sau review: **55/55 test (11 file), lint và build PASS**. Các ca 0 waveform request khi đóng, đổi result hủy AbortSignal, raw_unavailable/raw_changed giữ metrics, ngắt path và benchmark nằm trong `charts.test.jsx`; không mô phỏng phá raw trực tiếp trên DB trong lượt này. Các đường nhiệt demo phẳng do dữ liệu mô phỏng cố định, không phải bằng chứng lỗi cảm biến hay đo phần cứng thật.
