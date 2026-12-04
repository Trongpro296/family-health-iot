# R16 — HOME thật

**Chưa đo; người dùng chủ động hoãn sang lần sau.** Không phát START, không thu raw mới, không sửa firmware/ngưỡng/.env, không xóa dữ liệu.

## Đã kiểm tra chỉ đọc

- [Readiness](hardware-readiness.json): profile `antam`, DB `antam_home`, đủ schema/site/tài khoản; tách app/service/schema và MQTT device/service; TLS/CA khớp, control flag đã bật từ cấu hình hiện hành. Không in URI/mật khẩu.
- [Cổng serial](serial-ports.json): nhận USB-Serial **COM7**.
- DB: không có yêu cầu đang mở cho esp32-01; lease idle, owner_request null; outbox còn hạn bằng 0.
- Trạng thái thiết bị lưu trên registry còn từ `2026-12-02T12:14:20.478Z` (19:14 UTC+7 hôm trước), không đủ mới để START. Không thấy collector An Tâm đang chạy khi kiểm kê tiến trình.

Đã mở tạm `5181→8603`, cookie `antam_r16_home_sid`, để chuẩn bị đăng nhập nghiệm thu thủ công. Người dùng chọn **“Để lượt đo thật sang lần sau”** trước khi đăng nhập/đo. Hai tiến trình này đã dừng. Bộ duyệt tự động từ chối khởi động collector sau khi nhận lựa chọn hoãn; collector nghiệm thu chưa khởi động. Không thử cách khác để vượt quyết định này.

## Lần tiếp theo

1. Người vận hành sẵn sàng; kiểm tra lại COM7, trạng thái HOME/sensor/flash, site/lease và outbox không có lượt khác.
2. Chạy duy nhất collector An Tâm theo cấu hình riêng; không bật lifecycle trong nghiệm thu. Chạy helper HOME thủ công theo [hướng dẫn](../../../tests/e2e/README.md).
3. Đăng nhập, chọn đúng hồ sơ có đồng ý; Query mới phải phản hồi đúng command và không stale; không suy ready từ MQTT hoặc preflight.
4. Tạo routine, START một lần từ click; cố định tay trước, bấm nút GPIO33, giữ đến thu xong. Ghi request/session/30 ACK raw/finalized/result, F5 và số lần thử.
5. Xem kết quả/journal/history/waveform cùng hồ sơ; ghi thời gian login/upload/ACK thật. Nếu lỗi, giữ nguyên minh chứng và request, không đổi ngưỡng để làm đẹp.

Chỉ chốt mục này sau lượt thật có log đối chiếu đầy đủ. Preflight đạt không chứng minh firmware đang chạy đúng hoặc độ chính xác y tế.
