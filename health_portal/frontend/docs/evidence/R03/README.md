# Minh chứng R03 — Bố cục và hành trình theo dõi gia đình

Nguồn đối chiếu: [03_KIEN_TRUC.md](../../03_KIEN_TRUC.md), [01_PHAM_VI.md](../../01_PHAM_VI.md), [04_HOP_DONG_API.md](../../04_HOP_DONG_API.md), [frontend/DESIGN.md](../../../DESIGN.md), [R01 baseline](../R01/baseline.md), [R02 components](../R02/components.md). Ngày kiểm tra UTC+7: **03/12/2026**.

## 1. Mục tiêu và đầu ra đã tạo

- [navigation-matrix.md](navigation-matrix.md): sitemap 8 mục điều hướng, bảng 11 route chuẩn (chỉ chứa ID, không chứa tên/triệu chứng/token), route fallback khi chưa chọn thành viên, và ma trận đổi người / dọn scope / refresh / back.
- [wireframes.md](wireframes.md): wireframe desktop `1440×900` và mobile `390×844` cho toàn bộ màn hình: `/login`, `/overview` (thẻ thành viên ở đầu), `/members`, hai nhánh `/members/:memberId/tracking` (`Đo định kỳ` không bảng hỏi vs `Ghi nhận tình trạng`), màn hình đo tập trung 8 pha + nút `GPIO33`, kết quả gọn + nhật ký sau đo + 4 waveform thu gọn mặc định, lịch sử toàn thành viên (lọc ngày UTC+7, 5 phiên/trang, mở detail ở đầu, back giữ ngày/trang), `/devices`, `/members/:memberId/reminders`, `/help`, và `/privacy` (tách nút operator vs admin).
- [wireframes-preview.html](wireframes-preview.html) + [wireframes-preview.css](wireframes-preview.css): bản xem trước wireframe tĩnh tuân thủ CSP `style-src 'self'`, áp dụng bộ token R02 và vùng chạm `>= 44×44px`.

## 2. Thao tác & kiểm tra đã thực hiện

- Kiểm tra tĩnh HTML/CSS/CSP trên `wireframes-preview.html` và `wireframes-preview.css` qua Python `html.parser`:
  - **PASS**: không thẻ chưa đóng, `0` `<style>`/`style=`/`<script>`, `0` URL ngoài/CDN, `min-height: 44px` và `min-width: 44px` trên điều khiển, breakpoint `@media (max-width: 800px)` chuyển 1 cột cho `390px`.
- Kiểm tra toàn bộ liên kết nội bộ và `git diff --check`: **PASS** (`0` lỗi).
- Không chỉnh sửa `health_portal/public/`, `server.py` hoặc website thật cổng `8600`.

## 3. Phân biệt loại kiểm chứng & hạn chế

- **Kiểm tra tĩnh & đối chiếu hợp đồng API/kiến trúc**: Đã hoàn tất.
- **Lint / build / unit test React**: **Chưa chạy** vì `package.json`/ứng dụng React được khởi tạo ở `R04`.
- **Kiểm tra trực quan trình duyệt của `wireframes-preview.html` ở `1440px` và `390px`**: **ĐÃ KIỂM TRA** bằng trình duyệt tích hợp; [ảnh, số đo và giới hạn](visual-review.md).

## 4. Kết luận và bước tiếp theo

**R03 = DONE** sau kiểm tra trực quan desktop/390px ngày 03/12/2026. Xem [minh chứng](visual-review.md). Chặng 1 hoàn tất; tiếp theo **R04 — Khởi tạo React/Tailwind và fixture RAM riêng 5175 → 8601**.
