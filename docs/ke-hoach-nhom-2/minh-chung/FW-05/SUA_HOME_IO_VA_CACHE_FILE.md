# Sửa stack home_io và cache LittleFS — 02/12/2026

## Bằng chứng mới trên phần cứng

- Sau bấm GPIO33: `Stack canary watchpoint triggered (home_io)` khi đang
  waiting_confirmation. Mạch reboot, khôi phục manifest rồi báo interrupted.
- Cache nén trong NVS vẫn thất bại: expected=2645/2646, free_entries=164.
  Số free_entries không bảo đảm một lần cập nhật blob sẽ thành công; bản nén
  trước chỉ giảm kích thước khởi tạo, chưa giải quyết cập nhật NVS lâu dài.
- Không có bằng chứng người dùng bấm nhầm nút hoặc cảm biến bị hỏng.

## Sửa firmware

1. buildStatus tính digest trực tiếp từ JSON canonical, bỏ buffer kết quả JSON
   không dùng và lời gọi serialize lồng nhau. Canonical digest không thay đổi.
2. queueHomeStatusMsg dùng scratch toàn cục được bảo vệ bằng homeMutex; không
   thêm 1.5 KiB buffer trên stack home_io. Task này được cấp 12.288 byte thay vì
   6.144; HOME STATUS có io_stack_min để quan sát headroom sau thao tác thật.
3. Cache đủ 16 slot được ghi vào `/home_cache.bin` trên LittleFS. Fence/manifest
   vẫn ở NVS. NVS cache_v1 cũ chỉ đọc để migrate, giữ nguyên không tự xóa.
4. Cache ghi file tạm riêng, flush/close, đọc lại đối chiếu từng byte rồi rename
   thay file chính. Không unlink file chính trước khi rename; thất bại giữ bản
   cũ. File raw/session và partition không thay đổi.
5. Boot mount LittleFS trước khi load HOME state/start task nhận lệnh. File
   chính tồn tại thì CRC/độ dài phải hợp lệ, không fallback sang NVS cũ khi lỗi.
6. Marker NVS cache_fs_v1 sau commit cấm dùng bản NVS cũ nếu file chính bị mất.
   Mất nguồn trước marker vẫn dùng file mới nếu đã rename thành công; trước
   rename thì vẫn đọc file cũ. Temp không bao giờ tự nâng thành bản đã commit.

Nguồn về rename atomic và sync/close của LittleFS:
https://github.com/littlefs-project/littlefs#design

## Kiểm chứng

- Compile ESP32 HOME_ASSESSMENT PASS (exit 0), binary mới tại
  `.build/fw01-home` dùng bởi upload_home.bat. Log ignored:
  `iot_lab/data/fw05-home-io-cache-file-build.log`.
- Báo cáo stack compiler: queueHomeStatusMsg 32 byte (trước 1.584),
  loadHomeControlState 1.024 byte, homeIoTask 1.456 byte cho frame riêng;
  buildStatus không còn gọi finalizeAndSerializeStatus lồng thêm 1.600 byte.
  Chưa có high-water mark phần cứng sau khi bấm nút với binary mới.
- C++17 -Wall -Wextra -Werror: PASS, gồm codec legacy/compact.
- Test chính adapter file save/load: ghi thiếu, corrupt sau flush, lỗi mở file,
  lỗi rename giữ nguyên file chính, reload sau các lỗi, CRC file chính sai.
- 200 query liên tiếp qua Controller, save/load mỗi lần, 16 slot xoay vòng,
  reload và duplicate quá TTL sau reboot: PASS. Đây là host fake filesystem,
  không thay thế thử mất nguồn trên LittleFS thật.
- Cụm home/reminder/contract/service/status: 68/68 PASS; C++ suite sau bổ sung
  200 query thực tế cũng PASS.
- Chưa nạp bản sửa, chưa kết luận hết lỗi phần cứng; FW-05 vẫn DOING.

## Bước vận hành

Nạp HOME mới bằng upload_home.bat, không Erase/FORMAT. Xem log migration và
HOME STATE/STATUS. Query lại từ web, tạo yêu cầu mới, bấm ngắn GPIO33; mục tiêu
là thấy waiting_contact rồi acquiring, không xuất hiện canary hoặc BOOT mới.
Các lượt interrupted cũ giữ nguyên lịch sử; không gán raw mới vào lượt cũ.
