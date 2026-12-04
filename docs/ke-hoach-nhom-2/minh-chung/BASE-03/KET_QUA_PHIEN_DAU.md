# Phiên raw đầu tiên — 29/11/2026

- Thiết bị: esp32-01; session `esp32-01-2dac18008007115d-1`.
- Collector/Atlas nhận đủ **30 gói duy nhất**, batch 1–30, **1.500 cặp mẫu**.
- Tái dựng complete=true, không phát hiện thiếu/chồng mẫu; 30 gói đã được projection.
- Có 16 lần đọc nhiệt độ; chất lượng nhiệt độ chưa ổn định. Không suy thân nhiệt hoặc tình trạng sức khỏe từ phép đo bề mặt.
- Thuật toán từ chối BPM/SpO2 vì **tính tuần hoàn yếu**. Không nới cổng chất lượng hoặc ép kết quả ra số.
- Giờ máy chủ nhận từ 19:31:52 đến 19:32:01 UTC+7; không dùng khoảng này làm thời gian thu mẫu hoặc giờ đo đã xác minh.
- Chi tiết kết quả đo chỉ lưu cục bộ trong PHIEN_DO_DAU_TIEN.json, được Git bỏ qua; không đưa số đo cá nhân lên repository.

Đạt bước thu/truyền/lưu/tái dựng raw cho phiên này. Chưa đạt phép đo PPG đủ chất lượng, chưa xác minh trên giao diện thực tế và chưa hoàn thành các ca tiếp xúc/offline của BASE-03. Cần đo lại với tiếp xúc ổn định, không di chuyển mạch/ngón tay, đối chiếu session trên app.
