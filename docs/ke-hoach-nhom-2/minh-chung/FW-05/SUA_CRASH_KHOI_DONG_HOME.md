# Sửa crash khởi động HOME — 02/12/2026

## Bằng chứng trên mạch

Người dùng nạp được HOME nhưng báo `HOME NVS ERROR`, đèn đỏ và reboot với
`LoadProhibited`, EXCVADDR `0xa6675088`. Backtrace được giải mã bằng đúng ELF
HOME trước khi sửa; đã giữ bản ELF cũ trong thư mục data được Git ignore.

- `0x400dd305`: setup(), HealthRawDirect.ino:843, tạo task network.
- Các frame trước đó đi qua pvPortMalloc/multi_heap_malloc/spinlock_acquire.
- Mã máy loadHomeControlState(): `entry a1, 0x3100` = **12.544 byte** cho riêng
  frame hàm, vượt stack loopTask **12.288 byte**, chưa tính caller và NVS.
- Biến CommandCache cục bộ lớn được cấp stack ngay khi vào hàm, kể cả nhánh
  chưa có khóa cache_v1. Có căn cứ xác định lỗi tràn stack; chưa đủ dữ liệu
  kết luận lỗi NVS riêng là thiếu chỗ hay do bộ nhớ đã bị ghi đè.

## Thay đổi

- Đọc cache qua unique_ptr/nothrow trên heap, validate CRC/schema trước khi
  thay cache hoạt động; tự giải phóng bộ đệm khi rời hàm.
- Thiếu RAM trả storageFault, giữ nguyên NVS; không tăng stack để che lỗi.
- Lỗi ghi NVS in tên khóa, số byte ghi/yêu cầu và free_entries để chẩn đoán
  nếu còn lỗi sau khi sửa stack. Không in credential hay raw/patient data.
- Không xóa/format hoặc thay đổi partition, RawSession và giao thức MQTT.

## Kiểm chứng

- Compile ESP32 HOME_ASSESSMENT: **PASS**, exit 0. Binary mới nằm tại
  `.build/fw01-home`, file upload_home.bat hiện có chọn đúng thư mục này.
  Log ignored: `iot_lab/data/fw05-home-stack-fix-build.log`.
- test_home_firmware: **9/9 PASS** (gồm C++ host và parity backend).
- Báo cáo compiler -fstack-usage sau sửa: loadHomeControlState **1.024 byte**,
  startHomeIo 48 byte, setup 320 byte (stack loopTask 12.288 byte).
  Đây là kích thước từng frame, không phải mức dùng lớn nhất của toàn call chain.
- Chưa nạp bản sửa hoặc xác minh hết reboot trên phần cứng; FW-05 vẫn DOING.

Nếu sau nạp vẫn có HOME NVS WRITE ERROR, lấy đầy đủ key/written/expected/
free_entries để xử lý tiếp; không mặc định xóa flash hoặc reset NVS.
