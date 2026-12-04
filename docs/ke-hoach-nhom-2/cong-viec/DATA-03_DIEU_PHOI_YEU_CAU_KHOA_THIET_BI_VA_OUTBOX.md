# DATA-03 — Điều phối yêu cầu, khóa thiết bị và outbox

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D04–06. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D04–D06. **Phụ thuộc:** [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md), [DATA-02](DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md).

**File dự kiến:** `measurement.py` hoặc `measurement_service.py`, worker tích hợp collector.

- [x] 1. Có kiểm tra site/role/consent/assessment/device và operation_id + intent digest chống thao tác lặp.
- [x] 2. CAS lease trong transaction, fence tăng và token riêng; kiểm tra cạnh tranh trên Atlas test.
- [x] 3. Dùng transaction DATA-02 để tạo request/lease/outbox/assessment/audit; embedded copy phục hồi projection thiếu hoặc request mất ở trạng thái reconciling, không fallback ghi rời không an toàn.
- [x] 4. Worker ghi lần thử trước I/O, retry 2/4/8/10 s, giữ nguyên payload và expiry; hook collector opt-in mặc định tắt.
- [x] 5. Hết hạn start vào reconciling; query nonce mới phân biệt đang active, chưa bắt đầu hoặc cần DATA-04, không unlock chỉ vì expiry.
- [x] 6. Worker không phụ thuộc web; maintenance vẫn chạy khi MQTT offline. Lease timeout cần bằng chứng mới, không tự lấy người đang mở UI.
- [x] 7. Service không đọc/sửa raw hoặc chọn session mới nhất; ghép dữ liệu muộn nằm ở DATA-04.
- [x] 8. Giữ một collector, có test restart/claim chết/duplicate publish/fast reply; chưa chạy control trên ESP32 thật.

**Đầu ra:** hàng đợi request/outbox và quản lý lease.

**Đầu ra thực tế:** [biên bản DATA-03/API/kiểm thử](../minh-chung/DATA-03/DIEU_PHOI_YEU_CAU_V1.md), [service](../../../iot_lab/measurement_service.py), [unit test](../../../iot_lab/tests/test_measurement_service.py), [Atlas test](../../../iot_lab/tests/run_data03_atlas.py). Không bật control trên firmware hiện tại.

Thiết kế đã chốt tại [DATA-01 v1](../minh-chung/DATA-01/HOP_DONG_V1.md): CAS trên device_leases kèm embedded start outbox, sau đó project idempotent; fence tăng bền vững. Phải có terminal đã finalized và query idle mới, không backlog trước release; deadline 600 s chỉ chuyển đối soát. Mục này là yêu cầu triển khai, chưa có runtime trong DATA-01.

**Hoàn thành khi:** hai trình duyệt chỉ một request thắng; request lặp không phát sinh phiên mới; crash không để khóa vĩnh viễn hoặc thả khóa sai.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../04_DU_LIEU_BACKEND_GIAO_THUC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 30/11/2026. REVIEW về phần backend đã triển khai.
- Ngày hoàn thành thực tế: chưa đóng DONE do DATA-01/02 còn REVIEW và tích hợp thiết bị chưa thực hiện.
- Commit / môi trường: codex/home-assessment, HEAD 25787c08e7a31d6e296beb55bd17a2042a29cca0; Python .venv-home; DB signal_lab_home_test; publisher giả lập.
- Đầu ra/bằng chứng: biên bản và source phía trên; log local data/data03-tests.log, data/data03-atlas-check.json.
- Kiểm tra: 23 test DATA-03 và 124 test toàn suite PASS; 6 nhóm Atlas integration PASS; pip check và liên kết/diff sạch. Deadline dùng clock mô phỏng, không tuyên bố đã đo realtime trên mạch.
- Giới hạn/bước tiếp theo: config control vẫn false, .env và process đang chạy không đổi; chưa phát lệnh MQTT thật/nạp ESP32. DATA-04 nhận status/gắn phiên/finalized ACK; FW-01…05 triển khai HOME và chống lặp bền vững. Không coi fake publisher là thử broker/ACL/phần cứng.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Phần backend áp dụng đã triển khai, phần tích hợp thiết bị còn chờ được ghi rõ.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kiểm thử và bằng chứng.
- [x] Đã cập nhật REVIEW/ngày bắt đầu; không ghi DONE khi phụ thuộc còn mở.
