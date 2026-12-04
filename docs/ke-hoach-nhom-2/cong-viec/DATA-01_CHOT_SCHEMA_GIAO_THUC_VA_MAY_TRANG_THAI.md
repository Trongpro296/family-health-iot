# DATA-01 — Chốt schema, giao thức và máy trạng thái

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D02. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D02. **Phụ thuộc:** [BASE-02](BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md); tham chiếu [BASE-03](BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md).

- [x] 1. Chốt định dạng ID, version, enum, trường bắt buộc, kích thước payload và cách báo lỗi trong schema v1.
- [x] 2. Tách trạng thái thiết bị, request, assessment và outcome kết quả; complete thiết bị không thay hoàn tất đánh giá.
- [x] 3. Chốt collection/index và trường thời gian theo nguồn/độ tin cậy, không thay giờ đo bằng giờ nhận.
- [x] 4. Chốt mặc định từng pha từ budget code và log đã đo; đánh dấu chưa nghiệm thu timeout điều khiển trên phần cứng.
- [x] 5. Chốt manifest/replay/revision, metadata ACK saved/finalized, expiry/reconciling và phiên chưa gán.
- [x] 6. Chốt quyền service/web theo site/operator/admin, CAS lease, policy sửa/xóa và retention.
- [x] 7. Có ví dụ hợp lệ/sai và kiểm thử hợp đồng độc lập, không gọi broker/Atlas hoặc thay phần đo.

**Đầu ra:** hợp đồng v1 đủ để firmware và backend triển khai độc lập.

**Hoàn thành khi:** mọi ID/trạng thái/lỗi đều có nơi tạo, lưu, nhận và xử lý; không có đường gán bằng “phiên mới nhất”.

**Hợp đồng v1 chính thức cho bước triển khai:** [ID/schema/MQTT/trạng thái/manifest/recovery/quyền](../minh-chung/DATA-01/HOP_DONG_V1.md). [JSON Schema](../../../contracts/measurement-v1/schema.json), [ví dụ](../../../contracts/measurement-v1/examples.json), [mã tham chiếu](../../../iot_lab/measurement_contract.py), [kiểm thử](../../../iot_lab/tests/test_measurement_contract.py).

Mã tham chiếu chưa được import vào collector/web/firmware. Không tuyên bố đã có nút điều khiển đo, khóa DB hoặc phục hồi manifest thật chỉ từ việc kiểm thử đặc tả thành công.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../04_DU_LIEU_BACKEND_GIAO_THUC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 30/11/2026; trạng thái REVIEW về đặc tả.
- Ngày hoàn thành thực tế: chưa đóng DONE vì BASE-02 đang REVIEW và BASE-01 còn mở.
- Commit / build / môi trường: codex/home-assessment, HEAD 25787c08e7a31d6e296beb55bd17a2042a29cca0; Python .venv-home; không build/nạp ESP32 trong DATA-01.
- Đầu ra và bằng chứng: hợp đồng v1, schema JSON, fixture giả và kiểm thử liên kết ở trên; timeout/CAS/ACK và điều kiện thực tế chưa kiểm chứng đã phân biệt trong hợp đồng.
- Kiểm tra đã chạy và kết quả: kiểm thử schema/định danh/digest/replay/race/trạng thái bằng dữ liệu giả, hồi quy baseline và kiểm tra liên kết tài liệu; kết quả cụ thể ghi trong biên bản hợp đồng.
- Phần còn mở / bước tiếp theo: DATA-02 tầng lưu; DATA-03/04 điều phối và ghép phiên; FW-01…05 nhúng HOME/manifest. Atomic lease thật, ACL, reset phần cứng và timeout cần kiểm tra khi triển khai, không nằm trong PASS unit đặc tả.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Các bước thiết kế đã thực hiện; mục cần phần cứng được ghi là chưa kiểm chứng.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kiểm thử và bằng chứng.
- [x] Đã cập nhật REVIEW/ngày bắt đầu; chưa ghi ngày DONE khi phụ thuộc còn mở.
