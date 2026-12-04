# Minh chứng R02 — Thiết kế React/Tailwind cho gia đình

Nguồn đối chiếu: [frontend/DESIGN.md](../../../DESIGN.md), [02_THAM_KHAO_INFINITY.md](../../02_THAM_KHAO_INFINITY.md), [baseline R01](../R01/baseline.md), [visual review R01](../R01/visual-review.md) và mã nguồn `D:/Project/INIFINITY/` (`admin/package.json`, `App.jsx`, `SideBar.jsx`, `Dashboard.jsx`, `Users.jsx`, `index.css`, `frontend/src/components/Navbar.jsx`, `frontend/src/index.css`). Ngày kiểm tra UTC+7: **03/12/2026**.

## 1. Mục tiêu và đầu ra đã tạo

- Chốt hệ thống thiết kế React/Tailwind v4 tại [frontend/DESIGN.md](../../../DESIGN.md) mà **không** ghi đè `health_portal/DESIGN.md` của bản HTML/JS cũ.
- Xuất đặc tả token Tailwind v4 tại [tokens-v4.css](tokens-v4.css) và đặc tả đầy đủ component gia đình tại [components.md](components.md).
- Tạo bộ mẫu xem được trực tiếp [preview.html](preview.html) + [preview.css](preview.css) có banner `MINH HỌA · MẪU THIẾT KẾ R02`, dữ liệu giả, tuân thủ CSP `style-src 'self'`.

## 2. Thao tác & kiểm tra đã thực hiện

1. **Kiểm toán tương phản WCAG 2.1 bằng Python** trên toàn bộ các cặp màu chữ/nền và viền điều khiển (kết quả **24/24 cặp đạt chuẩn**):
   - Phát hiện `#A86528` (`4,20:1` trên `#FFF2E8`, `4,26:1` trên `#F5F6F8`) và `#7961BE` (`4,24:1` trên `#F0ECFB`) chưa đủ `4,5:1` cho chữ nhãn nhỏ trên nền pha màu; bổ sung cặp token chữ đậm `--color-temperature-text: #8F521A` (`5,64:1` trên `#FFF2E8`, `6,20:1` trên trắng) và `--color-oxygen-text: #5D46A3` (`6,30:1` trên `#F0ECFB`, `7,32:1` trên trắng), đồng thời tách `--color-pulse-text: #B32446` (`5,84:1` trên `#FFF0F3`, `6,45:1` trên trắng).
   - Bổ sung `--color-border-control: #7B899D` đạt `3,55:1` trên trắng và `3,29:1` trên `#F5F6F8` (WCAG 1.4.11 Non-text Contrast `>= 3,0:1` cho input/select/button viền).
   - Toàn bộ chữ chính `ink` (`#22252C`: `13,22–15,34:1`), `muted` (`#596579`: `5,08–5,90:1`), `primary` (`#1768CE`: `5,37:1`), `warning` (`#92580B`: `5,44–5,80:1`), `error` (`#B4233C`: `5,93–6,47:1`), `tech-ok` (`#1B6842`: `6,26–6,76:1`) đều đạt `>= 4,5:1`.
2. **Kiểm tra tĩnh HTML/CSS & CSP** qua Python `html.parser` trên [preview.html](preview.html), [preview.css](preview.css) và [tokens-v4.css](tokens-v4.css):
   - **PASS**: không thẻ chưa đóng; `0` `<style>`/`style=`/`<script>`; `0` URL ngoài/Google Fonts/CDN; không ẩn scrollbar; mọi control đều áp `min-height: 44px`; có `@media (max-width: 800px)` xếp 1 cột cho mobile `390px` và `overflow-wrap: anywhere` cho tên tiếng Việt dài.
3. **Kiểm tra bảo toàn baseline**: không chỉnh sửa `health_portal/DESIGN.md`, `health_portal/public/`, `health_portal/server.py` hoặc website thật đang chạy tại `127.0.0.1:8600`.

## 3. Phân biệt loại kiểm chứng

- **Kiểm toán toán học (WCAG 2.1) & kiểm tra tĩnh HTML/CSS/CSP**: Đã chạy và đạt `24/24` cặp tương phản.
- **Lint / build / unit test React**: **Chưa chạy** vì chưa có `package.json`/ứng dụng React (theo kế hoạch, khởi tạo tại `R04`). Không dùng kết quả của bản HTML/JS cũ làm bằng chứng React.
- **Trình duyệt trực quan cho `preview.html` ở `1440px` và `390px`**: **ĐÃ KIỂM TRA** qua trình duyệt tích hợp; [ảnh, số đo, lỗi đã sửa và giới hạn](visual-review.md).

## 4. Kết luận cập nhật

**R02 = DONE** sau kiểm tra trực quan ngày 03/12/2026. Đã sửa chiều rộng nút phân trang từ 43,64px lên tối thiểu 44px trong mẫu và token; đo lại cả hai viewport đạt yêu cầu. Xem [minh chứng](visual-review.md).

Chưa có ứng dụng React: các trạng thái chỉ được đặc tả chưa được xem như đã kiểm thử React. Tiếp theo là **R03 — Bố cục và hành trình theo dõi gia đình**.
