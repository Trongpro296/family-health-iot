# FW-01 — Tách cấu hình tại nhà khỏi wearable

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D03. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D03. **Phụ thuộc:** [BASE-02](BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md), [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md) bản hợp đồng đầu; [HW-01](HW-01_KIEM_TRA_MACH_DE_BAN_VA_DIEU_KIEN_DO.md) để thử thật.

**File rà soát:** `HealthRawDirect.ino`, `Wearable.h`, `WearableConfig.h`, `FirmwareTypes.h`, `Reminder.h`. Dự kiến thêm cấu hình build chung, không sao chép nguyên sketch.

- [x] 1. Thêm chọn `HOME_ASSESSMENT`/`WEARABLE_EMERGENCY` với mặc định và lỗi cấu hình rõ ràng (`BuildMode.h`).
- [x] 2. Rà toàn bộ `mpuHealthy`, `mpuLastSample`, `captureInterrupted`, `wearableFault`, `pendingAlerts`, task output và khởi tạo wearable.
- [x] 3. Home không chờ/đọc MPU, không chạy fall detector, không phụ thuộc journal SOS để đo (`HomeRuntime.h`).
- [x] 4. Giữ phần đọc MAX/MLX, mutex, kiểm tra FIFO/gap, flash, MQTT/TLS và ACK dùng chung.
- [x] 5. Điều chỉnh LED/nút/còi của home, bỏ tên SOS ở thao tác đã đổi nghĩa (`HOME_ACTION_PIN`, `homeIoTask`).
- [x] 6. Boot ở home vào idle/recovery; không mặc định tạo lượt có người.
- [ ] 7. Compile cả hai cấu hình (đã PASS) và thử home trên mạch không MPU (chưa nạp lên mạch).

**Đầu ra:** cấu hình build và bảng hành vi hai bản.

**Hoàn thành khi:** home đo được khi MPU vắng mặt; không giả `mpuHealthy=true`; wearable vẫn giữ SOS/ngã và các test liên quan đạt.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: **01/12/2026**.
- Ngày hoàn thành thực tế: chưa đánh dấu DONE (đang **REVIEW** — hoàn thành phần mã, biên dịch 2 chế độ và test host/parity; chưa nạp mạch).
- Commit / build / môi trường: nhánh `codex/home-assessment`; Arduino CLI 1.5.1 / ESP32 core 3.3.12 (`esp32:esp32:esp32`); MinGW-W64 C++17 (`c++ -std=c++17 -Wall -Wextra -Werror`).
- Đầu ra và đường dẫn bằng chứng: `firmware/HealthRawDirect/BuildMode.h`, `HomeSha256.h`, `HomeMeasurement.h`, `HomeRuntime.h`, `HealthRawDirect.ino`; `iot_lab/tests/cpp/home_measurement_test.cpp`, `iot_lab/tests/test_home_firmware.py`; tài liệu [TACH_HOME_ASSESSMENT_V1.md](../minh-chung/FW-01/TACH_HOME_ASSESSMENT_V1.md).
- Kiểm tra đã chạy và kết quả: compile `WEARABLE_EMERGENCY` PASS (85% flash, 21% RAM); compile `HOME_ASSESSMENT` PASS (86% flash, 26% RAM); `tests.test_home_firmware` 4/4 PASS; cụm firmware+contract+worker 63/63 PASS; `health_portal.test_server` 11/11 PASS; `iot_lab/tests/run_data06_regression.py` 221/221 PASS.
- Lỗi / phần bị chặn / bước tiếp theo: chưa nạp lên mạch thật (COM7) và chưa bật `MEASUREMENT_CONTROL_ENABLED=true`; bước tiếp theo là thử trên mạch ESP32 + collector thật (FW-02…FW-05) khi được yêu cầu.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
