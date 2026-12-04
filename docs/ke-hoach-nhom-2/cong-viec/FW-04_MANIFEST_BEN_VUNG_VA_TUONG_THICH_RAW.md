# FW-04 — Manifest bền vững và tương thích raw

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D05. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D05. **Phụ thuộc:** [FW-03](FW-03_NHAN_LENH_DO_VA_CHONG_LAP.md), [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md).

- [x] 1. Giữ nguyên `RawSession` version 1, kích thước 12.632 byte; không thêm patient ID vào struct.
- [x] 2. Thiết kế manifest riêng: schema version, device/request/session ID, boot ID, thời gian/độ tin cậy, trạng thái, revision và checksum.
- [x] 3. Ghi manifest chuẩn bị → kiểm tra lại → thu → raw `.tmp` → xác minh CRC/rename → cập nhật manifest. Mọi khoảng reset phải có quy tắc khôi phục.
- [x] 4. Raw có mà thiếu manifest: giữ raw, đánh dấu chưa gán; không đoán từ thời gian hoặc hồ sơ app.
- [x] 5. Manifest có mà raw chưa hoàn tất: báo lượt bị gián đoạn; không khai là có kết quả.
- [x] 6. Manifest hỏng: giữ bằng chứng, báo lỗi; không format hoặc tự gán.
- [x] 7. HOME chỉ dọn raw/metadata sau đủ raw ACK và terminal metadata ACK `finalized=true` khớp request/revision/digest theo [hợp đồng DATA-01 v1](../minh-chung/DATA-01/HOP_DONG_V1.md). ACK `saved=true, finalized=false` chưa cho phép dọn; wearable cũ giữ nghĩa riêng.
- [x] 8. Chốt giới hạn flash, dọn tombstone sau hạn và cách từ chối an toàn khi đầy.

**Đầu ra:** schema manifest, mã ghi/khôi phục và bảng xử lý reset.

**Hoàn thành khi:** mọi điểm mất nguồn chính có kết quả xác định; backlog version cũ vẫn đọc/gửi được; raw không bị đổi nội dung để đổi hồ sơ.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026.
- Ngày hoàn thành thực tế: chưa hoàn tất nghiệm thu mạch thật (đang ở trạng thái **REVIEW**).
- Commit / build / môi trường: nhánh `codex/home-assessment`; biên dịch ESP32 qua `arduino-cli` cho cả `WEARABLE_EMERGENCY` (1.125.622B flash = 85%, 71.964B RAM = 21%) và `HOME_ASSESSMENT` (1.136.726B flash = 86%, 94.964B RAM = 28%); kiểm thử host C++17 và `.venv-home` Python với `mongomock`.
- Đầu ra và đường dẫn bằng chứng:
  - Mã firmware: `firmware/HealthRawDirect/HomeMeasurement.h`, `firmware/HealthRawDirect/HomeRuntime.h`, `firmware/HealthRawDirect/HealthRawDirect.ino`
  - Kiểm thử: `iot_lab/tests/cpp/home_measurement_test.cpp` (`testFw04ManifestRecoveryAndCompatibility`), `iot_lab/tests/test_home_firmware.py` (`test_fw04_crash_recovery_raw_compatibility_and_orphan_isolation`)
  - Báo cáo & bảng xử lý reset: [MANIFEST_VA_KHOI_PHUC_V1.md](../minh-chung/FW-04/MANIFEST_VA_KHOI_PHUC_V1.md)
- Kiểm tra đã chạy và kết quả:
  - Biên dịch 2 cấu hình `arduino-cli` PASS (`HOME_ASSESSMENT` 0 cảnh báo ở các file mới).
  - Cụm firmware/contract/worker: **67/67 PASS** (`test_home_firmware` 8/8 PASS).
  - Portal `health_portal.test_server`: **11/11 PASS**.
  - Hồi quy `iot_lab/tests/run_data06_regression.py`: **226/226 PASS**; `git diff --check` PASS.
- Lỗi / phần bị chặn / bước tiếp theo: chưa nạp ESP32 (`COM7`), chưa bật `MEASUREMENT_CONTROL_ENABLED=true`, chờ kiểm chứng mất nguồn thật trên phần cứng ở `FW-05`.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết (chờ thử mất nguồn trên phần cứng thật ở FW-05).
- [x] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [x] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
