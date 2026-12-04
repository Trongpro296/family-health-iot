# FW-02 — Máy trạng thái đo và thao tác vật lý

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D04. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D04. **Phụ thuộc:** [FW-01](FW-01_TACH_CAU_HINH_TAI_NHA_KHOI_WEARABLE.md), [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md).

- [x] 1. Xây các trạng thái nội bộ: idle, waiting_contact, acquiring, saving, uploading, awaiting_confirmation, failed/reconciling.
- [x] 2. Định nghĩa chuyển trạng thái, timeout chờ tay, lỗi cảm biến, đầy flash, hủy và reset.
- [x] 3. Không tạo session thứ hai dưới cùng request khi phiên thu thất bại. Một lượt đo lại dùng request mới.
- [x] 4. Không bắt đầu thu mới khi backlog/chốt trạng thái cũ chưa xử lý xong.
- [x] 5. Nút xác nhận chỉ áp dụng request đang chờ; nhấn hủy khi đang thu phải kết thúc rõ ràng. Phiên đã ghi bền vững vẫn giữ để đối soát, không xóa như thao tác hủy RAM.
- [x] 6. LED biểu thị chờ/thu/gửi/lỗi; tác vụ không chặn xử lý mạng hoặc thu FIFO (`HomeIndicator` trong `HomeMeasurement.h` và `homeIoTask` trong `HomeRuntime.h`).

**Đầu ra:** bảng chuyển trạng thái và log mẫu cho từng nhánh.

**Hoàn thành khi:** không có đường tự đo ngoài request hợp lệ; hủy và lỗi không để thiết bị mắc kẹt; trạng thái máy chủ phân biệt được.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: **01/12/2026**.
- Ngày hoàn thành thực tế: chưa đánh dấu DONE (đang **REVIEW** — hoàn thành phần mã, kiểm thử host C++/parity và biên dịch 2 chế độ; chưa nạp lên mạch).
- Commit / build / môi trường: nhánh `codex/home-assessment`; Arduino CLI 1.5.1 / ESP32 core 3.3.12 (`esp32:esp32:esp32`); MinGW-W64 C++17 (`c++ -std=c++17 -Wall -Wextra -Werror`).
- Đầu ra và đường dẫn bằng chứng: `firmware/HealthRawDirect/HomeMeasurement.h`, `HomeRuntime.h`, `HealthRawDirect.ino`; `iot_lab/tests/cpp/home_measurement_test.cpp`, `iot_lab/tests/test_home_firmware.py`; [LUONG_DO_VA_CHI_THI_VAT_LY_V1.md](../minh-chung/FW-02/LUONG_DO_VA_CHI_THI_VAT_LY_V1.md).
- Kiểm tra đã chạy và kết quả: compile `WEARABLE_EMERGENCY` PASS (85% flash, 21% RAM); compile `HOME_ASSESSMENT` PASS (86% flash, 28% RAM, 0 cảnh báo ở các file mới); `tests.test_home_firmware` 5/5 PASS; cụm firmware+contract+worker 64/64 PASS; `health_portal.test_server` 11/11 PASS; `iot_lab/tests/run_data06_regression.py` 222/222 PASS; `git diff --check` PASS.
- Lỗi / phần bị chặn / bước tiếp theo: chưa nạp lên mạch ESP32 (`COM7`) để thử vật lý MAX30102/MLX90614/LED/GPIO33/NVS thật; bước tiếp theo là thử tích hợp trên mạch cùng `HW-01`/`FW-05` khi sẵn sàng.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
