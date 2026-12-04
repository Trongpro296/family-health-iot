# DOC-01 — Bảng kế thừa khởi tạo từ BASE-01

Ngày: 29/11/2026. Mốc kiểm kê: `25787c08e7a31d6e296beb55bd17a2042a29cca0`. **Chưa xác nhận commit giữa kỳ**, nên bảng này mô tả nền tại HEAD; sẽ đối chiếu lại sau khi chốt mốc. Chưa có tỷ lệ kế thừa được tính hoặc duyệt.

| Khối | Nền hiện có tại HEAD | Phần dự kiến phát triển | Trạng thái |
|---|---|---|---|
| Phần cứng | ESP32, MAX30102, MLX90614, MPU, LED/nút/còi theo source | Thiết bị để bàn, gá/hộp và bố trí đo lặp lại | Người dùng có bộ thiết bị; chưa thử/đối chiếu dây |
| Firmware | Thu raw, flash, MQTT/TLS/ACK, wearable, reminder | Home không MPU, request/session, manifest và recovery | Chưa sửa code |
| Backend | Validator, raw inbox, projection, phân tích, lịch/nhắc | Hồ sơ, assessment, lease/request, assignment, kết quả/audit | Chưa triển khai |
| App | Streamlit bốn tab, đồ thị, thông báo và dữ liệu | Hồ sơ, bảng hỏi, tiến trình, lịch sử và phiếu | Chưa triển khai |
| Quy tắc | Quality gate và mức đối chiếu nghiên cứu | Bảng hỏi có phạm vi, engine có nguồn/version | Chưa triển khai/rà soát |
| Thực nghiệm | Test phần mềm và tài liệu kết quả có sẵn | A/B, tranh thiết bị, reset/replay, quyền và nguyên mẫu | Chưa chạy lại baseline |

Khối lượng/căn cứ tỷ lệ: **chưa xác định**. Chỉ điền sau khi chốt commit giữa kỳ, phương pháp tính và đầu ra thực tế. Tạo tài liệu kế hoạch hoặc nhánh Git không được ghi thành chức năng sản phẩm đã hoàn thành.
