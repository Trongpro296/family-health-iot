# DATA-02 — Tầng lưu hồ sơ và đánh giá

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D03. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D03. **Phụ thuộc:** [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md).

**File dự kiến:** mở rộng `storage.py`; thêm repository cho assessment nếu cần, tránh dồn toàn bộ logic vào web.

- [x] 1. Setup collection/index idempotent trong DB test, không drop/collMod hoặc thay raw hiện hữu.
- [x] 2. Có create/get/list/update/archive theo site/operator/admin, validation tên/birth/consent và CAS; archive là ngừng sử dụng, purge vĩnh viễn thuộc DATA-06.
- [x] 3. Assessment độc lập, answers typed phân biệt false/null/unknown/missing; draft update/submit có version, không tự tạo request đo.
- [x] 4. Lưu UTC có timezone, unknown measured_at/received_at giữ null; onset theo ngày giữ precision. Hiển thị UTC+7 trên form mới thuộc UI-01/02, chưa tuyên bố đã có UI.
- [x] 5. Có seed A/B giả trùng tên, hai assessment riêng; chỉ cho DB test và không ghi đè chỉnh sửa khi seed lại.
- [x] 6. Unit và integration Atlas kiểm tra idempotence, site/role, typed/time, CAS cạnh tranh thật, rollback transaction và archive giữ lịch sử.

**Đầu ra:** tầng lưu dữ liệu và fixture giả.

**Đầu ra thực tế:** [biên bản DATA-02/API/cách chạy](../minh-chung/DATA-02/TANG_LUU_HO_SO_VA_DANH_GIA.md), [repository](../../../iot_lab/health_records.py), [seed](../../../iot_lab/seed_health_records.py), [unit test](../../../iot_lab/tests/test_health_records.py), [Atlas test](../../../iot_lab/tests/run_data02_atlas.py).

**Hoàn thành khi:** hai người trùng tên vẫn có lịch sử riêng; query không thiếu scope; raw cũ không bị thay đổi.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../04_DU_LIEU_BACKEND_GIAO_THUC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 30/11/2026; REVIEW về phần triển khai độc lập.
- Ngày hoàn thành thực tế: chưa đóng DONE khi DATA-01/BASE-02 còn REVIEW.
- Commit / môi trường: codex/home-assessment, HEAD 25787c08e7a31d6e296beb55bd17a2042a29cca0, Python .venv-home, MongoDB Atlas database test signal_lab_home_test.
- Đầu ra/bằng chứng: liên kết phía trên; log local data/data02-tests.log và data/data02-atlas-check.json, không đưa cấu hình bí mật vào repo.
- Kiểm tra: 17 unit DATA-02; 101 test toàn suite PASS; 6 nhóm integration Atlas PASS (setup/seed, CAS thật, hai ca rollback, BSON/UTC/submit, archive/phân quyền). Liên kết và diff được kiểm tra.
- Ranh giới/bước tiếp theo: không đổi DB đo thật, collector/web, firmware, MQTT hoặc thuật toán. Actor là context đã xác thực của server, chưa là login; UI-01/02 nối form. DATA-03 làm request/lease/outbox, DATA-06 làm quyền dịch vụ/purge đầy đủ.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Các bước áp dụng đã thực hiện; UI/login/purge và thử phần cứng thuộc nhiệm vụ khác đã ghi rõ.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kiểm thử và bằng chứng.
- [x] Đã cập nhật REVIEW/ngày bắt đầu; không ghi DONE khi phụ thuộc còn mở.
