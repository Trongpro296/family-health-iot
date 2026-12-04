# Signal Lab — Dàn ý cập nhật09/11/2026

Commit `1fde7f0`;22trang. Giữ bìa, Arial/Arial Narrow và phong cách bản03/11. Bổ sung4trang7–10. Thời lượng mục tiêu825giây =13phút45giây, cần luyện nói xác nhận.

| Trang | Nội dung | Giây |
|---|---|---:|
| 01 | Signal Lab | 20 |
| 02 | Bài toán, mục tiêu và phạm vi | 30 |
| 03 | Kiến trúc toàn hệ thống | 40 |
| 04 | Phần cứng và kết nối | 40 |
| 05 | Một phiên dữ liệu | 30 |
| 06 | Vòng đời thiết bị hiện tại | 45 |
| 07 | Giám sát song song và ưu tiên báo động | 40 |
| 08 | Phát hiện nghi ngã và thao tác SOS | 45 |
| 09 | Lưu cảnh báo và xác nhận sự kiện | 40 |
| 10 | Yêu cầu tắt báo động từ web | 45 |
| 11 | LittleFS và phục hồi phiên | 35 |
| 12 | MQTT/TLS và hợp đồng gói tin | 35 |
| 13 | Gửi lại an toàn nhờ lưu trước ACK | 50 |
| 14 | MongoDB và đường đọc dữ liệu | 35 |
| 15 | Giữ dữ liệu gốc để phân tích và đối chiếu | 30 |
| 16 | Tái dựng và kiểm tra chất lượng phiên | 35 |
| 17 | Ước tính nhịp mạch | 40 |
| 18 | SpO₂ thử nghiệm và nhiệt độ bề mặt | 40 |
| 19 | Dashboard và trải nghiệm sử dụng | 35 |
| 20 | Quy trình kiểm chứng toàn tuyến | 35 |
| 21 | Kiểm thử, kết quả và giới hạn bằng chứng | 50 |
| 22 | Kết luận và hướng phát triển | 30 |

## 01 — Signal Lab

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 02 — Bài toán, mục tiêu và phạm vi

Thu PPG và nhiệt độ theo phiên; giám sát MPU/SOS liên tục; báo tại chỗ và lưu/gửi cảnh báo; phạm vi nguyên mẫu, chưa xác nhận y khoa hoặc nhận dạng ngã thực tế.

## 03 — Kiến trúc toàn hệ thống

ESP32 LittleFS/NVS → MQTT/TLS → Collector → MongoDB → Streamlit; hai hợp đồng raw/ack và event/event_ack; command chiều về; phân tích PPG và cảnh báo độc lập.

## 04 — Phần cứng và kết nối

Ba cảm biến chung I2C SDA21/SCL22,100kHz: MAX30102 0x57, MLX90614 0x5A, MPU 0x68. GPIO25 còi LOW; SOS33 kéo lên nội; LED đỏ26/xanh lá27/xanh dương32. WHO_AM_I hỗ trợ6050/6500/6515; chưa xác minh board thực.

## 05 — Một phiên dữ liệu

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 06 — Vòng đời thiết bị hiện tại

Khởi động giám sát; xử lý phiên tồn trước thu mới, mạng lỗi tự thử lại; RESET yêu cầu một lượt PPG/nhiệt độ; sau ghi/gửi quay lại giám sát, không deep sleep. Khi báo động hoặc MPU lỗi/trễ, hủy phiên RAM dở, không ghi phiên thiếu.

## 07 — Giám sát song song và ưu tiên báo động

wearableTask core1 ưu tiên2 theo tick10ms, networkTask core0 ưu tiên1, loop thu/lưu raw; sensorMutex chia sẻ I2C, mqttMutex chia sẻ MQTT; ưu tiên báo động→gửi→đo. Cảnh báo ngắt thu; LED và còi là trạng thái vận hành, không kết luận sức khỏe.

## 08 — Phát hiện nghi ngã và thao tác SOS

MPU danh định100Hz, ±8g, ±1000dps; chuỗi chuyển động→va chạm→đổi hướng/quay và tương đối đứng yên; ngắt lấy mẫu>100ms làm reset chuỗi. Nghi ngã chờ hủy6s, giữSOS2s hủy/tắt; nhấn thảSOS kích hoạt ngay. Ngưỡng thử nghiệm, chưa hiệu chuẩn cho thiết bị đeo cổ.

## 09 — Lưu cảnh báo và xác nhận sự kiện

NVS Preferences journal_v3, CRC trên bytes mã hóa, capacity32 bản ghi chờ; chuyển journal cũ hợp lệ và giữ bản gốc. event/event_ack, active revision1 và cleared revision2; Collector lưu alert_events và alert_states bền vững rồi ACK; cùngID/revision/digest idempotent, revision cũ không mở lại báo động đã tắt.

## 10 — Yêu cầu tắt báo động từ web

Panel cảnh báo hiện trước bộ chọn phiên và hoạt động khi chưa có dữ liệu PPG. Web tạo clear_alarm trong alert_commands; Collector gửi command QoS1 retainfalse; hạn60s. ESP32 chỉ xử lý event_id khớp và thời gian hợp lệ, ghi cleared và gửi sự kiện. queued/sent chưa là confirmed; chưa có xác nhận thì giữ trạng thái chờ/hết hạn.

## 11 — LittleFS và phục hồi phiên

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 12 — MQTT/TLS và hợp đồng gói tin

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 13 — Gửi lại an toàn nhờ lưu trước ACK

Lưu raw_inbox với w=1,j=True → phát ACK → projection. Raw retry2s, cửa sổ ACK120s tính từ lần publish đầu thành công; ngân sách replay/upload300s. Hết lượt vẫn giữ file và tự replay sau ít nhất30s; không thu phiên mới khi backlog còn. Xóa sau30ACK khớp.

## 14 — MongoDB và đường đọc dữ liệu

Năm collection PPG cộng ba collection cảnh báo: alert_events, alert_states, alert_commands. TTL7ngày mặc định áp dụng nhánh raw/processed/quarantine tương ứng; không khai báo TTL cho3collection cảnh báo. Một Collector, không exactly-once toàn tuyến.

## 15 — Giữ dữ liệu gốc để phân tích và đối chiếu

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 16 — Tái dựng và kiểm tra chất lượng phiên

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 17 — Ước tính nhịp mạch

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 18 — SpO₂ thử nghiệm và nhiệt độ bề mặt

Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.

## 19 — Dashboard và trải nghiệm sử dụng

Ảnh nguồn Minh họa cũ vẫn phù hợp nhánh PPG. MongoDB có thêm panel SOS/nghi ngã trước lựa chọn thiết bị/phiên, cập nhật2s; tạo yêu cầu tắt cần quyền ghi. Không có sự kiện không chứng minh thiết bị online; chưa có screenshot cảnh báo từ phiên thật.

## 20 — Quy trình kiểm chứng toàn tuyến

Đối chiếu session_id qua Serial/Collector/MongoDB/web cho PPG; đối chiếu event_id+revision cho active/cleared và command_id cho yêu cầu tắt. Cần thêm thử offline/reset/hết hạn và CRC. Quy trình chưa có bộ bằng chứng phần cứng.

## 21 — Kiểm thử, kết quả và giới hạn bằng chứng

33/33 unittest đạt09/11/2026 commit1fde7f0 gồm C++ fall/journal tổng hợp, event ordering/dedup/command và UI cảnh báo không có phiên đo. Script UI PPG chạy riêng. Chưa có thử mất nguồn phần cứng, nhận dạng ngã thực, độ chính xác người/pin/latency.

## 22 — Kết luận và hướng phát triển

Có chuỗi PPG theo phiên và cảnh báo MPU/SOS theo code; lưu trướcACK, yêu cầu tắt được thiết bị xác nhận. Tiếp theo: thực nghiệm nguồn/mạng, ghi hoạt động thường ngày và hiệu chỉnh ngã, tham chiếu chỉ số và đánh giá vận hành.
