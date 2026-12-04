# BASE-01 — Chốt mốc kế thừa và môi trường

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D01. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D01. **Phụ thuộc:** không.

Các bước:

- [ ] 1. Xác định commit thực tế dùng báo cáo giữa kỳ; phân biệt với HEAD đang làm việc.
- [x] 2. Liệt kê file đã theo dõi, file chưa theo dõi và thay đổi cục bộ. Không reset/xóa tài liệu hoặc cấu hình để làm sạch trạng thái.
- [ ] 3. Ghi phiên bản Python, dependency, Arduino/ESP32 core, thư viện, board, flash partition và chân mạch.
- [ ] 4. Ghi nơi chạy collector, broker, MongoDB và web; chỉ ghi tên cấu hình, không chép secret.
- [ ] 5. Chuẩn bị database/device ID thử riêng, ví dụ tiền tố `TEST-HOME-`; xác nhận không điều khiển thiết bị đang vận hành.
- [x] 6. Khi triển khai code, dùng nhánh `codex/home-assessment` hoặc tên được thống nhất; ghi commit mốc vào tài liệu bàn giao.

**Đầu ra:** bản inventory môi trường, mốc source và danh sách cấu hình cần thiết; khởi tạo [DOC-01](DOC-01_CHUNG_MINH_PHAN_KE_THUA_VA_PHAN_PHAT_TRIEN_MOI.md).

**Hoàn thành khi:** dựng lại được môi trường từ thông tin đã ghi; baseline và công việc mới phân biệt rõ; không công khai mật khẩu.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 29/11/2026. Trạng thái: DOING; đã xác nhận ESP32 Dev Module / COM7, còn xác nhận mốc giữa kỳ và hoàn thiện môi trường chạy.
- Ngày hoàn thành thực tế: chưa ghi nhận.
- Commit / build / môi trường: HEAD 25787c08e7a31d6e296beb55bd17a2042a29cca0; nhánh codex/home-assessment; [compile nền PASS với header placeholder](../minh-chung/BASE-01/KET_QUA_BIEN_DICH.md), chưa nạp firmware.
- Đầu ra và đường dẫn bằng chứng: [kiểm kê nền tảng](../minh-chung/BASE-01/KIEM_KE_NEN_TANG.md), [snapshot Git](../minh-chung/BASE-01/GIT_KHI_BAT_DAU.txt), [mẫu cấu hình thử](../minh-chung/BASE-01/CAU_HINH_THU_NGHIEM.env.example), [bảng kế thừa khởi tạo](../minh-chung/BASE-01/KE_THUA_KHOI_TAO.md).
- Kiểm tra đã chạy và kết quả: Git status/log, Python version và metadata, Arduino IDE/core/library inventory, trạng thái cấu hình không in secret; Arduino compile PASS (82% flash, 21% global RAM). .venv cũ không khởi động được; chưa chạy collector/test mạch.
- Lỗi / phần bị chặn / bước tiếp theo: đã xác nhận ESP32 Dev Module / COM7 và đủ thư viện; người dùng đã điền cấu hình firmware. Đã tạo .venv-home chạy được, đồng bộ MQTT và [kết nối/khởi tạo Atlas mới thành công](../minh-chung/BASE-01/KET_NOI_ATLAS_MOI.md). Còn xác nhận commit giữa kỳ, flash/partition, kiểm tra MQTT và thử mạch trước đóng các nhiệm vụ tương ứng.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
