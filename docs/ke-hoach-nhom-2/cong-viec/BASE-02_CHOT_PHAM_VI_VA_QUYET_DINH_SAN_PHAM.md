# BASE-02 — Chốt phạm vi và quyết định sản phẩm

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D01–02. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D01–D02. **Phụ thuộc:** [BASE-01](BASE-01_CHOT_MOC_KE_THUA_VA_MOI_TRUONG.md).

- [x] 1. Điền DEC-01…09 và phân biệt quyết định người dùng với mặc định kỹ thuật/tạm thời.
- [x] 2. Chốt mô hình điểm đo/người vận hành, tên đề tài làm việc, luồng triệu chứng đầu tiên và đối tượng; tên nhóm chính thức tạm chờ xác nhận, không chặn thiết kế.
- [x] 3. Chốt các màn hình: đăng nhập, tiếp nhận/hồ sơ, đánh giá, tiến trình, kết quả, lịch sử, phiếu và quản trị.
- [x] 4. Chốt nguồn dự kiến, ghi chưa có rà soát; bộ quy tắc thử chỉ chạy dữ liệu giả cho tới khi rà soát.
- [x] 5. Chốt điểm đo dùng chung thay cho hộ gia đình, operator/admin, site scope và chính sách lưu/xóa mặc định có nhãn chưa áp dụng.
- [x] 6. Chốt hành vi nút/boot và request; không gán người từ hồ sơ đang mở hoặc phiên mới nhất.
- [x] 7. Chốt nhiệt độ tham chiếu nhập tay tùy chọn, lưu nguồn riêng và không trộn MLX.

**Thay đổi được người dùng xác nhận ngày 30/11/2026:** tiếp nhận bất kỳ người đến tại điểm đo; người vận hành nhập/quản lý hồ sơ. Đây là thay đổi phạm vi sản phẩm, không phải bỏ phân quyền hồ sơ.

**Đầu ra thực tế:** [Phạm vi sản phẩm v1 — DEC, hành trình, màn hình, quyền/lưu giữ, ngoài phạm vi và ca nghiệm thu](../minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md).

**Đầu ra:** bảng quyết định, sơ đồ hành trình và danh sách ngoài phạm vi.

**Hoàn thành khi:** không còn câu hỏi chặn thiết kế schema/giao thức; các giả định chưa xác nhận có nhãn và cách xử lý tạm thời.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 30/11/2026. Trạng thái REVIEW: đầu ra thiết kế đã có, BASE-01 còn mở.
- Ngày hoàn thành thực tế: chưa đóng DONE do phụ thuộc BASE-01 chưa hoàn tất.
- Commit / build / môi trường: nhánh codex/home-assessment, HEAD 25787c08e7a31d6e296beb55bd17a2042a29cca0; chỉ thay tài liệu trong BASE-02, không build/flash hay sửa runtime.
- Đầu ra và đường dẫn bằng chứng: [biên bản v1](../minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md), mục quyết định tại file 01 và các nhiệm vụ DATA/UI/QA đã đồng bộ từ household sang site/operator.
- Kiểm tra đã chạy và kết quả: đối chiếu đề xuất, source về raw/định danh/MPU/nút, quy tắc và tracker; kiểm tra liên kết Markdown cục bộ và nội dung quyết định. Các ca nghiệm thu trong biên bản mới là thiết kế, chưa phải test sản phẩm đã PASS.
- Phần còn mở / bước tiếp theo: tên nhóm và commit giữa kỳ cần BASE-01 xác nhận; bảng hỏi chưa được rà soát có chế độ demo_only rõ ràng. Có thể làm phần thiết kế DATA-01 độc lập theo site_id; chưa đóng nhiệm vụ phụ thuộc hoặc M0 khi BASE-01 còn mở.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Các bước áp dụng đã thực hiện; thông tin chưa xác nhận có phương án tạm.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kết quả kiểm tra tài liệu và bằng chứng.
- [x] Đã cập nhật REVIEW và ngày bắt đầu trong bảng theo dõi; chưa ghi ngày DONE.
