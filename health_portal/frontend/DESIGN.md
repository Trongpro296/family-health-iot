# An Tâm React — Thiết kế INFINITY (v3 đã duyệt)

Ngày 03/12/2026: theo yêu cầu trực tiếp của người dùng, **thay hướng thị giác R02 bên dưới bằng thiết kế INFINITY**. Trạng thái v3: **APPROVED — người dùng đã duyệt ngày 03/12/2026** tại `http://127.0.0.1:5175/`.

## Thiết kế hiện hành v3 — thay thế bảng màu/bố cục cũ

**Tinh chỉnh trải nghiệm 04/12/2026 theo yêu cầu người dùng:** giữ màu/font INFINITY, tăng chữ phụ lên 14px/nhập liệu 16px, bỏ thẻ thống kê và giải thích kỹ thuật thừa, kết quả toàn chiều ngang, thu gọn xu hướng/lượt cũ, có thanh kết nối Website/collector/ESP32. Nguồn hiện hành và [minh chứng](docs/evidence/USABILITY_2026_12_04/README.md) thay các mô tả preview chưa tích hợp bên dưới.

- Đối chiếu trực tiếp `D:/Project/INIFINITY/admin/src/App.jsx`, `components/SideBar.jsx`, `components/Navbar.jsx`, `pages/Dashboard.jsx`, `pages/Users.jsx` và `index.css`.
- Màu: nền `#F9FAFB`, header/sidebar/thẻ trắng, chữ `#1F2937`, chữ phụ `#6B7280`, viền `#E5E7EB`, control `#9CA3AF`; active sidebar nền `#E5E7EB`, viền đen. Nút chính `#111827`; biểu đồ `#2563EB`.
- Typography **Roboto Slab**, người dùng chọn ngày 03/12/2026 thay Decalotype VN. Dùng font variable từ ZIP người dùng, đã xác nhận trục `wght` 100–900; phục vụ tại chỗ trong `src/assets/fonts/roboto-slab/`, kèm LICENSE. Các mức 400/500/600/700 dùng đúng trọng lượng trong font. Giữ wordmark An Tâm, icon nét đơn sắc; không dùng logo INFINITY.
- Header ngang 88px, sidebar 226px có viền, padding nội dung 28–38px, thẻ bo 7–8px, nút bo 4px. Bốn ô thống kê, bảng thành viên, biểu đồ và cột bên phải theo Dashboard INFINITY.
- Tám màn hình dùng cùng hệ thống bảng/form/thẻ. Mobile dưới 760px có nút menu, thống kê hai cột, nội dung một cột, bảng cuộn trong container. Giữ scrollbar, focus rõ và nút 44px; dialog có Escape/vòng Tab/trả focus.
- Bản duyệt dùng dữ liệu mẫu và state trong `InfinityPreview.jsx`, chưa phải tích hợp R05–R20. Chỉ hộp thoại phiên minh họa gọi API RAM; lưu/đo/xóa chỉ xem trước.
- Không chỉnh sửa website đang dùng tại 8600. [Ảnh và kiểm tra v3](docs/evidence/INFINITY_REVIEW/README.md).

---

## Tài liệu R02 dưới đây là lịch sử v2, không còn là hướng thị giác hiện hành

- **Tài liệu đặc tả token**: [tokens-v4.css](docs/evidence/R02/tokens-v4.css)
- **Tài liệu đặc tả component**: [components.md](docs/evidence/R02/components.md)
- **Mẫu xem trực tiếp (CSP-strict)**: [preview.html](docs/evidence/R02/preview.html) + [preview.css](docs/evidence/R02/preview.css)

---

## 1. Bố cục chuẩn & responsive

- **Desktop (`>= 1024px`)**: sidebar cố định `240px` (`overflow-y: auto` để đủ 8 mục + Đăng xuất ở màn hình thấp), topbar `64px`, vùng chính tối đa `1440px`, padding `24–32px`.
- **Tablet & Mobile (`< 800px`, kiểm chuẩn `390×844`)**: sidebar thu gọn thành drawer có nút mở `>= 44px`, phím `Escape` đóng và trả focus; padding `16px`; toàn bộ form, lưới `MemberCard`, `MetricCard` và `WaveformChart` xếp `1` cột; **không** ẩn thanh cuộn toàn trang.
- **Nhịp trang & sửa điểm vướng R01**:
  - `SkipLink` ẩn khỏi luồng nhìn cho tới khi `:focus-visible` (không hiện lệch khi đổi view bằng chuột).
  - `ToastRegion` cố định gọn ở vùng an toàn và có nút đóng `>= 44px`, không đè lên `JournalForm` hoặc nút trên `MemberCard` di động.
  - Route chi tiết phiên đặt `MetricCard` + chất lượng + hành động ở đầu; khối 4 đồ thị waveform mặc định thu gọn, chỉ fetch khi mở.

---

## 2. Token Tailwind v4 & kiểm toán tương phản WCAG 2.1

Bảng dưới đây sử dụng giá trị đã kiểm toán toán học bằng script WCAG (`>= 4.5:1` cho chữ thường, `>= 3.0:1` cho chữ lớn / viền control):

| Token | Hex | Vai trò | Tương phản đã kiểm chứng |
|---|---|---|---|
| `canvas` | `#F5F6F8` | Nền ứng dụng | Nền sáng chính |
| `surface` | `#FFFFFF` | Panel / card | Nền thẻ chính |
| `surface-selected` | `#EDF4FC` | Thẻ đang chọn / `SelectedMemberStrip` / `MeasurementCoach` | Chữ `ink` `13.84:1`, `muted` `5.32:1` |
| `surface-hero` | `#EDF5F2` | Khối giới thiệu gia đình đầu trang | Chữ `ink` `13.84:1`, `muted` `5.32:1` |
| `ink` | `#22252C` | Chữ chính | `15.34:1` (`surface`), `14.19:1` (`canvas`) |
| `muted` | `#596579` | Chữ phụ / metadata | `5.90:1` (`surface`), `5.45:1` (`canvas`), `5.32:1` (`selected`) |
| `border` | `#E3E8EF` | Viền thẻ trang trí | Phân tách nhẹ |
| `border-control` | `#7B899D` | Viền `Input`/`Select`/`Button secondary` | **`3.55:1`** (`surface`), **`3.29:1`** (`canvas`) — đạt WCAG 1.4.11 |
| `primary` / `hover` | `#1768CE` / `#125BB8` | CTA chính, liên kết, trạng thái chọn, focus ring | `5.37:1` / `6.53:1` trên trắng & chữ trắng trên nền primary |
| `pulse` / `pulse-text` | `#CE3155` / `#B32446` | Nhóm nhịp mạch (icon/chart vs chữ) | `pulse-text`: `6.45:1` (`surface`), `5.84:1` (`#FFF0F3`) |
| `oxygen` / `oxygen-text` | `#7961BE` / `#5D46A3` | Nhóm SpO₂ (icon/chart vs chữ) | `oxygen-text`: `7.32:1` (`surface`), `6.30:1` (`#F0ECFB`) |
| `temperature` / `temperature-text` | `#A86528` / `#8F521A` | Nhóm nhiệt độ bề mặt (icon/chart vs chữ) | `temperature-text`: `6.20:1` (`surface`), `5.64:1` (`#FFF2E8`) |
| `warning` | `#92580B` | Nhãn nhiệt chưa ổn định / nhắc nhẹ / demo banner | `5.80:1` (`surface`), `5.44:1` (`#FFF7E8`) |
| `error` | `#B4233C` | Lỗi form / từ chối kỹ thuật | `6.47:1` (`surface`), `5.93:1` (`#FFF2F4`) |
| `tech-ok` | `#1B6842` | **Chỉ** báo hoàn thành kỹ thuật khi backend cho phép | `6.76:1` (`surface`), `6.26:1` (`#EDF9F2`) |

> **Điều chỉnh quan trọng từ R02**: màu gốc `#A86528` (`4.20:1` trên `#FFF2E8`) và `#7961BE` (`4.24:1` trên `#F0ECFB`) không đạt `4.5:1` cho chữ nhãn nhỏ trên nền pha màu, nên R02 tách riêng token chữ đậm `temperature-text` (`#8F521A`) và `oxygen-text` (`#5D46A3`) để bảo toàn bảng màu An Tâm mà vẫn đạt chuẩn WCAG AA trên mọi nền.

### Hệ chữ, khoảng cách & điều khiển
- **Font**: hệ thống (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`) + monospace hệ thống cho ID `pat_...`/`asm_...`/`req_...`; `font-variant-numeric: tabular-nums` cho mọi trị số đo. Không nạp Google Fonts ngoài để giữ CSP `style-src 'self'`.
- **Cỡ chữ**: Body `16px`, Label/Control `14px`, Metadata/Helper `12–13px`, H1 `28–36px`, Số liệu `MetricCard` `30–40px`.
- **Spacing & Radius**: Bước `4 / 8 / 12 / 16 / 24 / 32px`; radius control `10–12px`, card `16–20px`, pill `9999px`; shadow rất nhẹ (`0 1px 3px rgba(34, 37, 44, 0.05)`).
- **Truy cập**: Focus ring `3px solid #1768CE`, `outline-offset: 3px`; vùng chạm tối thiểu `44×44px`; tuân thủ `prefers-reduced-motion`.

---

## 3. Component & nguyên tắc trình bày gia đình

- **Kho component chuẩn**: `AppShell`, `Sidebar`, `Topbar`, `ToastRegion`, `SelectedMemberStrip`, `MemberCard`, `MetricCard`, `Button`, `Field`, `Dialog`, `StatusBadge`, `DetailsPanel`, `MeasurementCoach`, `ProgressSteps`, `Pagination` (5 phiên/trang), `WaveformPanel`, `TrendChart`, `ReminderBanner`, `JournalForm`, `EmptyState`, `ErrorBanner`, `SkeletonCard`.
- **`MemberCard`**: luôn hiển thị **tên + thông tin sinh + mã hồ sơ rút gọn (`Mã: …xxxxxxxx`) + lần đo gần nhất**, bảo đảm phân biệt ngay cả khi hai thành viên trùng tên và cùng năm sinh (hoặc cùng chưa rõ năm sinh).
- **`MetricCard`**: số thiếu chất lượng luôn hiện dấu **`—`** kèm lý do (tuyệt đối không thay bằng `0`); nhiệt trung vị chưa ổn định hiện trị số từ `quality.temperature.object` kèm badge cảnh báo rõ ràng; không thêm nhãn "Khỏe mạnh / Bình thường" hoặc chẩn đoán/kê thuốc.
- **Tránh tuyệt đối**: không lấy logo/ảnh thương mại/token `localStorage`/API của INIFINITY; không ẩn scrollbar; không nhồi số demo giả trong chế độ production; không dùng animation làm sai lệch dạng sóng PPG.

## Mã hồ sơ hiển thị (03/12/2026)

Theo yêu cầu người dùng, hiển thị mã dạng `HS-89B8-B32D` thay chuỗi pat_ dài trong bảng, MemberCard, SelectedMemberStrip, tiêu đề, ô chọn và xác nhận đúng người. Mã dùng tám ký tự cuối ID, viết hoa, chia nhóm bốn để đọc; không phải mã tuần tự hoặc khóa định danh duy nhất mới. API, URL và liên kết dữ liệu vẫn dùng ID gốc đầy đủ. Giữ ID gốc trong tooltip mã nếu cần đối chiếu; không lặp lại chuỗi đầy đủ cạnh mã ngắn. Hàm dùng chung: src/components/ui/memberFormat.js.
