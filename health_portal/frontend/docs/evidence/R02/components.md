# Đặc tả Component & Trạng thái React Gia đình — R02

Đối chiếu từ [INIFINITY admin](../../02_THAM_KHAO_INFINITY.md), [baseline R01](../R01/baseline.md) và [visual review R01](../R01/visual-review.md). Không sao chép asset thương mại, token auth `localStorage`, font CDN ngoài hay nhãn tăng trưởng/khỏe mạnh giả.

---

## 1. Tiếp thu từ INIFINITY vs Điều chỉnh An Tâm

| Thành phần INIFINITY | Cách tổ chức học tập | Điều chỉnh bắt buộc cho An Tâm |
|---|---|---|
| `admin/src/App.jsx` | Khung `Navbar` + `SideBar` + `Routes`, nền sáng `bg-gray-50` | Đổi thành `AppShell` (`Sidebar 240px` + `Topbar 64px` + `SelectedMemberStrip`), auth qua cookie `HttpOnly` + `GET /api/session`, không đọc `localStorage` |
| `admin/src/components/SideBar.jsx` | `NavLink` đánh dấu active rõ ràng | Bỏ `w-[18%]` và `hidden md:block` gây mất nhãn trên tablet; dùng `w-[240px]` cố định trên desktop, drawer trượt có focus trap/Escape trên `< 800px` |
| `admin/src/pages/Dashboard.jsx` | Card lưới 1/2/3/4 cột `bg-white border shadow-sm`, badge trạng thái | Bỏ màu xanh/đỏ tăng trưởng; dùng `MetricCard` hiển thị `—` khi thiếu chất lượng, cảnh báo nhiệt chưa ổn định, không kết luận khỏe mạnh |
| `admin/src/pages/Users.jsx` | Thanh tìm kiếm, bảng/danh sách, pagination Trước / Số trang / Sau | Giữ **5 phiên/trang** phân trang client trên dữ liệu từ `GET /api/family/:id/history`; tìm hồ sơ theo submit (`name_key` khớp chuẩn hóa hoặc mã `pat_...`), không debounce tự động gọi gây nhiễu |
| `admin/src/index.css` & `frontend/src/index.css` | CSS global | **Từ chối** `@import` Google Fonts (tránh vi phạm CSP `'self'`) và **từ chối** `::-webkit-scrollbar { display: none; }` |

---

## 2. Đặc tả Component lõi (ưu tiên mẫu trước R02)

### A. `MemberCard` (`features/members/MemberCard.jsx`)
- **Mục đích**: Chọn đúng thành viên gia đình ở đầu Tổng quan (`/overview`) và trang Thành viên (`/members`).
- **Khắc phục lỗi R01**: Ở HTML/JS v1 (`overview-1440.jpg`), thẻ tổng quan ẩn mã `pat_...`, khiến hai hồ sơ trùng tên khó phân biệt nếu trùng năm sinh hoặc cùng chưa rõ năm sinh. Trong React, **`MemberCard` luôn hiển thị mã hồ sơ rút gọn** (`…<id.slice(-8)>` với monospace) bên dưới thông tin sinh.
- **Props dự kiến**:
  - `member`: `{ _id, display_name, birth, last_measurement_at, consent }`
  - `selected`: `boolean`
  - `onSelect(memberId)`: callback
- **Trạng thái bắt buộc**:
  1. `default`: nền `#FFFFFF`, viền `#E3E8EF`, nút/hành động `"Chọn để theo dõi →"` (`min-height: 44px`).
  2. `selected`: nền `#EDF4FC`, viền `#8AB3EF`, badge `"Đang chọn"`, `aria-pressed="true"`.
  3. `duplicate-name`: hai thành viên cùng `display_name` (vd. `"Nguyễn Minh An"`) phân biệt rõ bằng `birth` + mã `…1985` / `…1998` (`pat_...`).
  4. `long-name`: hỗ trợ tên dài tiếng Việt (`overflow-wrap: anywhere` / tối đa 2–3 dòng không tràn ngang ở `390px`).
  5. `missing-birth` & `never-measured`: hiển thị `"Chưa rõ năm sinh"` và `"Lần đo gần nhất: Chưa có lần đo hoàn tất"`.
  6. `consent-missing`: hiển thị badge cảnh báo nhẹ `"Chưa có đồng ý lưu"` (`#92580B` trên `#FFF7E8`), không ẩn thẻ.
  7. `loading` (`Skeleton`): khối xám nhẹ giữ chiều cao, tránh nhảy bố cục.

### B. `MetricCard` (`components/ui/MetricCard.jsx`)
- **Mục đích**: Trình bày 1 trong 3 chỉ số đo (`bpm`, `spo2`, `surface_temperature`) sau đo và trong chi tiết lịch sử.
- **Props dự kiến**:
  - `metricKey`: `'bpm' | 'spo2' | 'surface_temperature'`
  - `reading`: `{ value, technical_valid }` từ `result.metrics[key]`
  - `observedTemp`: `{ value, count, stable }` từ `result.quality?.temperature?.object` (chỉ áp dụng cho `surface_temperature`)
  - `status`: `'ready' | 'loading' | 'error' | 'empty'`
  - `errorMessage?`, `onRetry?`
- **Quy tắc màu sắc & nhãn**:
  - Nhóm nhịp mạch: icon `#CE3155`, nhãn `#B32446`, nền icon `#FFF0F3`.
  - Nhóm SpO₂: icon `#7961BE`, nhãn `#5D46A3`, nền icon `#F0ECFB`.
  - Nhóm nhiệt độ bề mặt: icon `#A86528`, nhãn `#8F521A`, nền icon `#FFF2E8`.
  - **Không** tự tô xanh lá hay gắn chữ "Bình thường / Khỏe mạnh".
- **Trạng thái bắt buộc**:
  1. `valid`: `technical_valid === true` → số `tabular-nums` (`80.0` `bpm`, `97.5` `%`, `34.82` `°C`) + chú thích `"Kết quả từ lượt đã lưu"`.
  2. `missing` (`—`): `technical_valid === false` (và không có `observedTemp`) → hiển thị `—` (không thay bằng `0`, ẩn đơn vị) + lý do `"Chưa đủ chất lượng hoặc thiếu dữ liệu"`.
  3. `temp-observed-unstable`: `surface_temperature` có `technical_valid === false` nhưng `observedTemp.count > 0` → hiển thị số trung vị (vd. `35.55 °C`) kèm badge cảnh báo `#92580B` trên `#FFF7E8`: `"Trung vị 15 lần đọc · Chưa đạt kiểm tra ổn định"` (không đổi `outcome`, không gọi là thân nhiệt).
  4. `empty`: chưa có `result` → hiển thị `—` + `"Chưa có kết quả gắn với lượt này"`.
  5. `error`: hiển thị badge `#B4233C` trên `#FFF2F4` + thông báo lỗi rõ ràng + nút `"Thử tải lại"` (`min-height: 44px`).
  6. `loading`: skeleton card giữ kích thước ổn định.

---

## 3. Kho component dùng chung & quy ước sửa lỗi R01

| Component | Vai trò & trạng thái | Ghi chú sửa điểm vướng từ R01 |
|---|---|---|
| `AppShell`, `Sidebar`, `Topbar` | Khung 8 mục (`Tổng quan`, `Thành viên gia đình`, `Lần theo dõi`, `Kết quả & lịch sử`, `Thiết bị`, `Lịch nhắc đo`, `Hiểu kết quả`, `Dữ liệu & quyền`) + nút `Đăng xuất` | Chiều cao sidebar hỗ trợ `overflow-y: auto` để 8 mục + nút Đăng xuất không bị cắt ở màn hình thấp (`768px` hoặc zoom `200%`). `SkipLink` chỉ hiện khi `:focus-visible`. |
| `ToastRegion` | Vùng thông báo `aria-live="polite"` | Đặt cố định gọn ở góc dưới/trên phải với khoảng đệm an toàn và nút đóng `44px`, không che textarea `JournalForm` hoặc nút trong `MemberCard` như ở ảnh R01. |
| `SelectedMemberStrip` | Dải `"Đang theo dõi: <Tên> · <Sinh> · …<Mã>"` + nút `"Đổi hồ sơ"` | Hiện ở mọi trang theo thành viên; bấm đổi hồ sơ quay về chọn người hoặc dọn sạch scope cũ. |
| `Button` | Biến thể `primary`, `secondary`, `danger`, `ghost`, trạng thái `loading`/`disabled` | Luôn `min-height: 44px` và `min-width: 44px` (kể cả nút số trang), focus ring `3px solid #1768CE` offset `3px`, viền `secondary` dùng `#7B899D`. |
| `Field` (`Input`, `Select`, `Textarea`) | Label luôn hiện, mô tả trợ giúp, thông báo lỗi `role="alert"` gắn `aria-describedby` | Viền mặc định `#7B899D` (`3.55:1`), viền lỗi `#B4233C`. Stack 1 cột trên `< 800px`. |
| `Dialog` | Modal xác nhận thao tác nhạy cảm (hủy lượt, xuất JSON, phê duyệt xóa, form thành viên) | Native `<dialog>` hoặc portal có focus trap, phím `Escape` đóng và trả focus về nút mở. |
| `StatusBadge` | Nhãn trạng thái luôn có chữ (không dùng chấm màu đơn độc) | `neutral`, `info` (`#1768CE`), `warning` (`#92580B`), `error` (`#B4233C`), `tech-ok` (`#1B6842` chỉ cho hoàn thành kỹ thuật). |
| `DetailsPanel` | `<details>` mở rộng thông tin kỹ thuật & khối `WaveformPanel` | Mặc định đóng (`open={false}`), vùng bấm `<summary>` `>= 44px`. |
| `Pagination` | Phân trang 5 phiên/trang (`← Trước`, `Trang X/Y`, `Sau →`, khoảng `1–5 / N`) | Tham khảo `Users.jsx` của INIFINITY nhưng giữ `5` dòng/trang; giữ query `?from=&to=&page=` trong URL. |
| `MeasurementCoach` & `ProgressSteps` | Thẻ hướng dẫn theo 8 pha (`dispatched` → `completed`) | Nhấn mạnh cố định tay + bấm nút `GPIO33`; không đếm ngược giả; ở `390px` `ProgressSteps` xếp `2` cột × `4` hàng gọn gàng. |
| `WaveformPanel` & `TrendChart` | 4 biểu đồ SVG (IR, RED, nhiệt bề mặt, nhiệt cảm biến) + biểu đồ xu hướng | Trên `390px` tăng cỡ chữ nhãn trục SVG tối thiểu `12px` tương đương để không quá nhỏ (khắc phục điểm #2 của R01). |
| `ReminderBanner` | Banner nhắc đến giờ (giọng nhẹ, nền `#FFF7E8`) | Có `"Mở đo"`, `"Để sau 15 phút"`, `"Bỏ nhắc hôm nay"`; ghi rõ chỉ nhắc khi mở web. |
| `JournalForm` | Thời điểm, hoàn cảnh, ghi chú sau đo (`maxLength=1000`) | Chặn sửa khi có `active_request_id`, không sửa metrics/kết quả đã lưu. |
| `EmptyState` & `ErrorBanner` | Trạng thái rỗng/lỗi rõ nguyên nhân + CTA tiếp theo | Không dùng ảnh trang trí giả số liệu. |
