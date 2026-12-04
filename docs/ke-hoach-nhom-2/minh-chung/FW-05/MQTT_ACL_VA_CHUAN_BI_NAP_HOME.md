# Kiểm tra MQTT và chuẩn bị nạp HOME — 02/12/2026

Người dùng đã tạo hai tài khoản MQTT và cấu hình Authorization trên EMQX.

## Đã xác minh

- Profile An Tâm dùng đúng tài khoản service; header firmware dùng tài khoản
  thiết bị riêng. Không in mật khẩu. TLS bật, CA riêng tồn tại, site đã cấu hình.
- `manage.py mqtt --home`: kết nối TLS và subscribe bốn topic collector PASS.
- Kiểm tra MQTT v5 bằng client ID ngẫu nhiên, clean session, **không publish**:
  - Service: subscribe raw/control_ack/event/measurement_status dạng `iot/+/…`
    được cấp QoS 1; ngoài namespace và subscribe measurement_control bị từ chối.
  - Thiết bị: subscribe ack/control/measurement_control/measurement_status_ack
    của esp32-01 được cấp QoS 1; ngoài namespace, subscribe raw (sai chiều) và
    topic thiết bị khác đều bị từ chối, SUBACK 135.
  - Tổng 7 nhóm kiểm tra subscribe PASS. Client kiểm tra đã disconnect.
- Đọc registry `antam_home.devices` bằng tài khoản service PASS: quyền thiếu trước
  đó đã được bổ sung; esp32-01 đăng ký mode HOME_ASSESSMENT.
- Arduino CLI nhận USB-Serial **COM7**, VID 1A86/PID 7523.

## Giới hạn

Chưa kiểm tra quyền publish, chặn retained hoặc hoạt động trên firmware/mạch
thật. Kiểm tra SUBACK v5 không thay thế thử thiết bị MQTT 3.1.1 trên phần cứng.
Không phát lệnh đo, không nạp firmware, không bật control/lifecycle hoặc chạy
collector HOME trong lần kiểm tra này.

Header credential mới làm hai build trước đó không còn fresh. Cần biên dịch lại
HOME bằng -DFIRMWARE_MODE=2 và wearable mặc định trước khi nạp/khôi phục.

## Build cập nhật và đường khôi phục

- HOME `.build/fw01-home`: compile PASS, 1.136.726 byte flash (86%),
  94.964 byte RAM (28%), dùng credential thiết bị HOME mới.
- Wearable `.build/fw01-wearable` cũng compile PASS (85% flash, 21% RAM), nhưng
  build này dùng header credential HOME hiện hành nên **không dùng nó làm bản
  khôi phục SOS** với ACL HOME chỉ có bảy topic.
- Chuẩn bị nguồn khôi phục riêng trong `.build/fw05-wearable-restore-source/HealthRawDirect`,
  chỉ thay credential MQTT trong bản sao bằng account cũ; không sửa header HOME
  đang dùng. Build khôi phục chuyên dụng là `.build/fw05-wearable-restore`.
  Bản khôi phục đã compile PASS (exit 0); kiểm tra subscribe bốn topic wearable
  bằng tài khoản MQTT cũ PASS, không publish.
- Các bản sao chứa credential đều nằm dưới `.build` đã được Git ignore.
  Không dùng Erase All Flash/format hoặc nạp bất kỳ binary nào trong bước chuẩn bị.

Log ignored: `iot_lab/data/fw05-mqtt-subscription-acl-check.json`,
`fw05-home-new-mqtt-build.log`, `fw05-wearable-new-mqtt-build.log`.
FW-05 vẫn DOING, chờ nạp HOME, kiểm tra nút/cảm biến và nghiệm thu E2E/lỗi thật.

## Bước nạp thủ công tiếp theo

1. Đóng Serial Monitor để giải phóng COM7.
2. Chạy `firmware/HealthRawDirect/upload_home.bat`, nhấn phím để nạp binary
   `.build/fw01-home` đã biên dịch ở mode HOME_ASSESSMENT.
3. Không bật Erase All Flash hoặc format. File hỗ trợ không bật điều khiển đo.
4. Sau upload thành công, mở Serial Monitor COM7, 9600 baud, kiểm tra log BOOT
   và gửi `STATUS`. Chưa bật collector/control trong bước này.

Không dùng Upload mặc định trong Arduino IDE cho bước này: nguồn vẫn mặc định
mode wearable; file hỗ trợ chọn đúng binary HOME đã chuẩn bị.
