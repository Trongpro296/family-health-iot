# Cache HOME vượt dung lượng NVS — 02/12/2026

## Dữ liệu trên mạch

Sau sửa stack, mạch chạy ổn đến MQTT online, sensors=1 nhưng báo:
`key=cache_v1 written=0 expected=11536 free_entries=290`.
Blob 11.536 byte cần ít nhất 361 entry dữ liệu 32 byte, chưa tính metadata;
290 entry trống không đủ. Không có căn cứ coi đây là hỏng chip flash.

## Cách sửa

- Giữ 16 slot và toàn bộ CommandCache trong RAM, fence/manifest, CRC, giao thức
  MQTT, RawSession và partition. Không giảm bảo vệ chống lặp sau reset.
- Ghi cache_v1 dạng lossless zero-run, envelope HCC2 có độ dài và CRC payload;
  kiểm tra cả CRC của CommandCache sau giải mã. Không bỏ trường hay slot.
- Đọc được blob cache_v1 cũ; lần ghi kế tiếp thay bằng bản gọn qua putBytes
  trên cùng khóa. Không xóa trước khi ghi, không tự reset cache hỏng.
- Bộ đệm nằm trên heap, nothrow; thiếu RAM/ghi lỗi vẫn khóa đo an toàn và log
  rõ lỗi, không bỏ qua ghi bền vững để chấp nhận lệnh.
- Tách cờ lỗi NVS khỏi flashProblem: trước đây setup đặt flashProblem=true khi
  homeStorageFault(), khiến HOME BLOCKED báo cả hai dù chưa có lỗi raw riêng.
- Firmware cũ chỉ đọc blob nguyên sẽ từ chối cache dạng mới (fail closed).
  Nếu cần khôi phục HOME, dùng bản có HomeCacheStorage; không tự hạ cấp HOME
  sang bản trước sửa này. Wearable không đọc namespace HOME.

## Kiểm thử

- ESP32 HOME compile PASS (exit 0), báo cáo loadHomeControlState giữ **1.024
  byte stack**, persistHomeState 48 byte. Binary mới tại `.build/fw01-home`.
- test_home_firmware **9/9 PASS** sau lần sửa cuối; git diff --check PASS.
- Log ignored: `iot_lab/data/fw05-home-compact-cache-build.log` và
  `iot_lab/data/fw05-compact-cache-tests.log`.
- C++17 -Wall -Wextra -Werror: PASS toàn bộ suite firmware host.
- Cache trống: **119 byte**, so với 11.536 byte trên RAM/định dạng cũ.
- Đủ 16 query: **3.517 byte**, roundtrip byte-for-byte; sau reboot vẫn nhận ra
  command trùng kể cả quá TTL.
- Kiểm tra blob cũ, worst-case byte khác zero, giới hạn buffer, mọi điểm cắt
  cụt, bit flip và envelope CRC hợp lệ nhưng literal sai độ dài: PASS.
- Dung lượng cache có thể tăng khi đủ status; nén không bảo đảm NVS luôn đủ
  chỗ. Nếu putBytes thất bại, giữ nguyên lỗi và dữ liệu cũ để đối soát.
- Chưa nạp lên mạch; cần nghiệm thu khởi động, reset và chuỗi lệnh thật.

Nguồn về entry/chi phí blob và yêu cầu chỗ trống khi cập nhật:
https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/storage/nvs_flash.html
