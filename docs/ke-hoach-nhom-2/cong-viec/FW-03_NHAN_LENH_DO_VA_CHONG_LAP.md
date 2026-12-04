# FW-03 — Nhận lệnh đo và chống lặp

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D04–05. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D04–D05. **Phụ thuộc:** [FW-02](FW-02_MAY_TRANG_THAI_DO_VA_THAO_TAC_VAT_LY.md), [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md); tích hợp [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md).

- [x] 1. Nhận `measurement_control`, kiểm tra version, loại lệnh, device ID, ID hợp lệ, kích thước và hạn dùng (`JsonWire::parseCommand`).
- [x] 2. Chỉ nhận yêu cầu mới khi thời gian thiết bị đủ tin cậy để kiểm tra hạn; nếu chưa có thì từ chối có lý do (`clock_untrusted`). Chưa nhận lệnh mới không cản replay dữ liệu cũ.
- [x] 3. Kiểm tra request đang chạy, trạng thái flash và backlog (`busy`, `storage_error`, `sensor_error`). Thiết bị báo bận khi chưa sẵn sàng.
- [x] 4. Tạo session ID duy nhất, lưu metadata bền vững trước khi phát accepted hoặc thu (`StateBackup` / `rollbackCommand` hoàn nguyên nếu ghi NVS lỗi).
- [x] 5. Lặp cùng request/cùng nội dung trả trạng thái đã biết; cùng ID nhưng khác nội dung báo conflict (`conflictCount`, `HOME CONTROL CONFLICT`); request khác khi bận không thay thế request cũ.
- [x] 6. Cache chống lặp bền vững có dung lượng/retention hữu hạn được chốt (`CMD_CACHE_CAPACITY=16`); không loại request còn hiệu lực hoặc chưa được backend xác nhận (`protectedCommandId`). Đầy thì từ chối an toàn (`cacheFull`).
- [x] 7. Không tái sử dụng `control/control_ack` của nhắc còi thành lệnh bắt đầu đo (`Reminder.h` tách biệt, `REJECTED_WIRE` trong test).

**Đầu ra:** parser, chống lặp và trạng thái accepted/busy/rejected.

**Hoàn thành khi:** lệnh sai/hết hạn bị từ chối; gửi lại kể cả sau reset không tạo lượt thứ hai.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: **01/12/2026**.
- Ngày hoàn thành thực tế: chưa đánh dấu DONE (đang **REVIEW** — hoàn thành phần mã firmware, kiểm thử host C++/parity worker-collector-ACL và biên dịch 2 chế độ; chưa thử broker/ACL thật cùng bo mạch).
- Commit / build / môi trường: nhánh `codex/home-assessment`; Arduino CLI 1.5.1 / ESP32 core 3.3.12 (`esp32:esp32:esp32`); MinGW-W64 C++17 (`c++ -std=c++17 -Wall -Wextra -Werror`).
- Đầu ra và đường dẫn bằng chứng: `firmware/HealthRawDirect/HomeMeasurement.h`, `HomeRuntime.h`, `iot_lab/check_mqtt.py`, `iot_lab/MQTT_INTERNET.md`, `iot_lab/tests/cpp/home_measurement_test.cpp`, `iot_lab/tests/test_home_firmware.py`; [CHONG_LAP_VA_NHAN_LENH_V1.md](../minh-chung/FW-03/CHONG_LAP_VA_NHAN_LENH_V1.md).
- Kiểm tra đã chạy và kết quả: compile `WEARABLE_EMERGENCY` PASS (85% flash, 21% RAM); compile `HOME_ASSESSMENT` PASS (86% flash, 28% RAM, 0 cảnh báo ở các file mới); cụm firmware+contract+worker 66/66 PASS (`tests.test_home_firmware` 7/7 PASS); `health_portal.test_server` 11/11 PASS; `run_data06_regression.py` 211/224 PASS (13 ca lỗi ở `test_health_security.py` có sẵn do `self.now = 2026-12-01T07:00Z` + 8h TTL hết hạn sau `22:00 UTC+7` theo `datetime.utcnow()` trong `mongomock`); `git diff --check` PASS.
- Lỗi / phần bị chặn / bước tiếp theo: chưa nạp lên ESP32 (`COM7`) và chưa bật `MEASUREMENT_CONTROL_ENABLED=true` trên collector thật để nghiệm thu ACL hai tài khoản trực tiếp ở **FW-05**.

## Kiểm tra trước khi đánh dấu hoàn thành

**Cập nhật sau bàn giao:** đã sửa đồng hồ TTL chỉ trong `test_health_security.py`,
giữ nguyên TTL và cơ chế hết phiên production. Cụm bảo mật **14/14 PASS**;
`run_data06_regression.py` chạy lại **225/225 PASS** (thêm một ca kiểm tra TTL).
Kết quả 211/224 ở ghi nhận trước là lịch sử lần chạy trước sửa test.
FW-03 vẫn REVIEW, chờ kiểm chứng broker/ACL và phần cứng thật.

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
