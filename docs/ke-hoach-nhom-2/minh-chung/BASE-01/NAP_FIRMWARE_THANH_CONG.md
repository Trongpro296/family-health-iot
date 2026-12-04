# Xác nhận nạp firmware — 29/11/2026

Nguồn: log Upload do người dùng gửi và log collector hiện có. Không lưu lại MAC hoặc thông tin kết nối bí mật.

## Đã xác nhận

- Upload qua COM7 thành công, không còn lỗi wrong boot mode.
- Chip được esptool nhận diện: **ESP32-D0WD-V3, revision v3.1**, crystal 40 MHz.
- Sketch: 1.125.598 byte (85%); global variables: 71.972 byte (21%).
- Log ghi đủ firmware, có `Hash of data verified` và kết thúc bằng `Hard resetting via RTS pin...`.
- Các dòng erase trong log là các vùng được ghi khi upload; không phải bằng chứng có thao tác erase toàn bộ flash.
- Collector/app đang chạy; Streamlit health HTTP 200.
- Collector đã nhận một sự kiện `fall active` và sau đó `fall cleared` từ esp32-01. Điều này cho thấy đường ESP32 → broker → collector → lưu sự kiện đã hoạt động theo callback hiện tại. Đây là nhãn nghi ngã của thiết bị, không khẳng định có người ngã thật.

## Chưa xác nhận

- Chưa có bằng chứng một phiên raw đủ 30 gói/1.500 cặp trong lần đọc log này.
- Chưa kiểm tra chất lượng, chỉ số hoặc đối chiếu session ở Serial/database/dashboard.
- Chưa thử lỗi tiếp xúc hoặc offline/reset theo ma trận BASE-03.

## Tiếp tục

Mở Serial Monitor 9600 baud; nếu cần xem từ đầu, nhấn EN/RST một lần. Giữ mạch ổn định, kiểm tra trạng thái cảm biến/báo động/backlog trước đặt tay và thu phiên. Không coi Upload thành công hoặc có event là đã hoàn thành luồng raw.
