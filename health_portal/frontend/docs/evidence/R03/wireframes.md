# Wireframe Desktop (1440px) & Điện thoại (390px) — R03

Dùng chung hệ thống token & component từ [DESIGN.md](../../../DESIGN.md) và [components.md](../R02/components.md). Mọi nút/ô nhập/tab giữ vùng chạm tối thiểu `44×44px`, không dùng chữ bịa khỏe mạnh, không ẩn thanh cuộn.

---

## 1. Khung trang chung (`AppShell`) & Trang đăng nhập (`/login`)

### Desktop `1440×900` — AppShell 8 mục
```text
+-----------------------+---------------------------------------------------------------+
| SIDEBAR (240px)       | TOPBAR (64px): [Gia đình / Tên màn hình]      [Avatar | Role] |
| [Mark] An Tâm         +---------------------------------------------------------------+
| GIA ĐÌNH CỦA BẠN      | [Banner MINH HỌA nếu demo=true]                               |
| > 1. Tổng quan        | [Banner Lịch nhắc đến giờ (nhẹ nhàng, chỉ khi mở web)]        |
|   2. Thành viên       | [SelectedMemberStrip: Đang theo dõi: Tên · Sinh · …Mã | Đổi]  |
|   3. Lần theo dõi     |                                                               |
|   4. Kết quả & lịch sử| VÙNG NỘI DUNG CHÍNH (max-width 1440px, padding 24–32px)       |
|   5. Thiết bị         |                                                               |
|   6. Lịch nhắc đo     |                                                               |
|   7. Hiểu kết quả     |                                                               |
|   8. Dữ liệu & quyền  |                                                               |
| --------------------- |                                                               |
| [Site / Không gian]   | [ToastRegion cố định góc dưới phải, không đè textarea]        |
| [Đăng xuất (>=44px)]  | Footer: An Tâm · Hỗ trợ theo dõi, không phải chẩn đoán y khoa |
+-----------------------+---------------------------------------------------------------+
```

### Mobile `390×844` — AppShell & Mobile Drawer
```text
+-----------------------------------+   Khi bấm nút [≡] (44×44px, Escape đóng):
| [≡]  An Tâm     [Avatar | Role]   |   +-------------------------+
+-----------------------------------+   | [×] Đóng menu (44×44px) |
| [SelectedMemberStrip xếp gọn]     |   | 1. Tổng quan            |
| Đang theo dõi: Nguyễn Minh An     |   | 2. Thành viên gia đình  |
| Sinh năm 1998 · …289c2247 [Đổi]   |   | 3. Lần theo dõi          |
+-----------------------------------+   | 4. Kết quả & lịch sử    |
| Nội dung 1 cột (padding 16px)     |   | 5. Thiết bị             |
| (không tràn ngang scrollWidth)    |   | 6. Lịch nhắc đo         |
|                                   |   | 7. Hiểu kết quả         |
|                                   |   | 8. Dữ liệu & quyền      |
+-----------------------------------+   | [Đăng xuất (>=44px)]    |
                                        +-------------------------+
```

### `/login` — Desktop & Mobile
- **Desktop**: 2 cột — trái giới thiệu hành trình gia đình (chọn thành viên → theo dõi → đo → xem lịch sử, tuyên bố không chẩn đoán); phải form đăng nhập (`login_ready=true`) + ghi chú nếu chưa cấu hình + nút **"Mở bản minh họa gia đình"** (`POST /api/demo`).
- **Mobile (`390px`)**: Xếp 1 cột — khối form đăng nhập/minh họa ưu tiên gọn gàng, không có thẻ trang trí thừa gây tràn.

---

## 2. Tổng quan (`/overview`) & Thành viên (`/members`)

### `/overview` — Thẻ thành viên ngay đầu trang
```text
+-------------------------------------------------------------------+
| Hôm nay, ai cần theo dõi?                        [+ Thêm thành viên]|
| +--------------------+ +--------------------+ +------------------+|
| | [N] Đang chọn      | | [N] Trùng tên      | | [T]              ||
| | Nguyễn Minh An     | | Nguyễn Minh An     | | Trần Ngọc Mai    ||
| | Sinh năm 1998      | | Sinh năm 1985      | | Chưa rõ năm sinh ||
| | Mã: …289c2247      | | Mã: …6104a91b      | | Mã: …8f19c201    ||
| | Đo gần nhất: 00:09 | | Đo gần nhất: Chưa  | | Đo gần nhất: Chưa||
| | [Tiếp tục đo ->]   | | [Chọn theo dõi ->] | | [Chọn ->]        ||
| +--------------------+ +--------------------+ +------------------+|
| Tối đa 100 thành viên trong phạm vi tài khoản                     |
+-------------------------------------------------------------------+
| [Tiếp tục lần theo dõi đang mở] (nếu người đang chọn có draft/req)|
| [Thẻ giới thiệu An Tâm gia đình + Tóm tắt 3 thẻ (Thành viên, Lượt,|
|  Thiết bị)] — Không bịa tổng toàn DB hay chỉ số sức khỏe gia đình |
+-------------------------------------------------------------------+
```
- **Mobile (`390px`)**: Các `MemberCard` xếp 1 cột dọc; nút `+ Thêm thành viên` và nút chọn trong thẻ đều `min-height: 44px`.

### `/members` — Tìm & quản lý hồ sơ
- **Desktop**: 2 cột — Trái: form tìm theo submit (`Tên đầy đủ hoặc mã pat_...`, ghi chú giới hạn tối đa 50 hồ sơ tìm kiếm) + danh sách; Phải: chi tiết hồ sơ đang chọn (mã đầy đủ, consent, version, nút `Chỉnh sửa`, `Mở lần theo dõi`, `Bỏ chọn`). Tạo/sửa qua `<Dialog>` native có `consent_granted` bắt buộc.
- **Mobile (`390px`)**: 1 cột — danh sách thành viên ở trên, chi tiết người đang chọn ngay bên dưới (cuộn mượt tới chi tiết khi chọn).

---

## 3. Hai nhánh theo dõi (`/members/:memberId/tracking` & `/:visitId`)

### Nhánh A (Mặc định): Đo định kỳ (`family-routine-v1`)
```text
[SelectedMemberStrip: Đang theo dõi Nguyễn Minh An · …289c2247 | Đổi hồ sơ]

+-------------------------------------------------------------------+
| Mode picker:  [* Đo định kỳ (Mặc định)]   [Ghi nhận tình trạng]   |
+-------------------------------------------------------------------+
| Đo định kỳ cùng Nguyễn Minh An                                    |
| Không cần bảng hỏi hô hấp. Có thể để trống mọi ghi chú.           |
|                                                                   |
| Mục đích: [Đo định kỳ                                           ] |
| > Thêm hoàn cảnh đo (tùy chọn, mặc định thu gọn):                 |
|   - Thời điểm (Chưa ghi nhận / Sáng / Chiều / Tối)                |
|   - Hoàn cảnh (Chưa ghi nhận / Đang nghỉ / Sau vận động / Khác)   |
|   - Cảm nhận / ghi chú (tùy chọn, <= 500 ký tự)                   |
| [x] Đã chọn đúng Nguyễn Minh An · mã …289c2247                    |
|                                                                   |
| [Chuẩn bị đo định kỳ ->]  (Chỉ tạo & xác nhận lượt; chưa START)   |
+-------------------------------------------------------------------+
| Tiếp tục hoặc xem lần theo dõi đã có (5 lượt gần nhất):          |
| - Đo định kỳ · 00:08 03/12/2026 [Đã có kết quả]                  |
| - Khó thở nhẹ (Tình trạng) · 02/12 [Bản nháp]                    |
+-------------------------------------------------------------------+
```

### Nhánh B: Ghi nhận tình trạng (`respiratory-intake-draft-v1`)
- Không trộn vào lượt Đo định kỳ; giữ đủ 3 bước:
  1. **Soạn nháp**: `reason`, `onset` (`Chưa rõ` / `Ngày` / `Ngày & giờ UTC+7`), `notes`, 15 câu hỏi `Có / Không / Chưa rõ / Bỏ chọn`, tự động ẩn/cắt câu phụ thuộc `show_if`. Nút `[Lưu nháp]`, `[Kiểm tra lại ->]`, `[Hủy lần theo dõi nháp]`.
  2. **Rà soát trước xác nhận**: tóm tắt câu trả lời hiện hành (không hiển thị `demo_attention_flags` ở gia đình), danh sách câu bắt buộc còn thiếu (nếu có), nút `[<- Quay lại chỉnh sửa]` và `[Xác nhận & tiếp tục đo]`.
  3. **Chờ đo**: khi `submitted` hoặc `needs_remeasure`, chuyển sang khung đo ESP32.
- **Mobile (`390px`)**: các nhóm nút `Có / Không / Chưa rõ` đủ rộng `>= 44px`, thanh hành động chính luôn rõ ở cuối form, giữ dữ liệu khi mạng lỗi hoặc refresh.

---

## 4. Màn hình đo tập trung & Kết quả gọn sau đo

### Màn hình đo tập trung (khi có request chưa terminal)
```text
[SelectedMemberStrip: Đang theo dõi Nguyễn Minh An · …289c2247]
[Toggle: Xem toàn bộ lần theo dõi]
+-------------------------------------------------------------------+
| [Pulse] ĐANG ĐO CHO NGUYỄN MINH AN                                |
| Cố định tay, rồi bấm nút                                          |
| Đặt ngón tay lên MAX30102, hướng MLX90614 vào vùng da cần đo.     |
| Khi đèn xanh dương nháy kép, bấm ngắn nút rời GPIO33.             |
| (Không có đếm ngược giả nếu firmware chưa cung cấp số mẫu)        |
+-------------------------------------------------------------------+
| Tiến trình 8 pha (Desktop 8 cột / Mobile 2 cột × 4 hàng):         |
| (1)Gửi -> (2)Nhận -> [3 Bấm nút] -> (4)Tiếp xúc -> (5)Thu 15s ->  |
| (6)Gửi 30 gói -> (7)Phân tích -> (8)Hoàn tất                      |
| [Hủy yêu cầu đo]  (nếu đã bấm hủy -> hiện "Đã gửi lệnh hủy, chờ   |
|                    xác nhận thiết bị", chưa ghi Đã hủy)           |
+-------------------------------------------------------------------+
| > Thiết bị & chi tiết kỹ thuật (Mặc định thu gọn <details>)       |
| [Nếu demo=true: Bảng mô phỏng ESP32 TEST-HOME-DEMO]               |
+-------------------------------------------------------------------+
```

### Kết quả gọn sau đo (`completed` / `partial` / `quality_failed`)
```text
+-------------------------------------------------------------------+
| KẾT QUẢ ĐÃ LƯU · 00:09 03/12/2026                [Đủ 3 chỉ số]    |
| +-----------------+ +-----------------+ +-----------------------+ |
| | Nhịp mạch       | | SpO2 ước tính   | | Nhiệt độ bề mặt       | |
| | 80.0 bpm        | | —               | | 35.55 °C              | |
| | Từ lượt đã lưu  | | Thiếu chất lượng| | [! Trung vị 15 lần ·  | |
| |                 | | (không ghi 0)   | |  Chưa đạt ổn định]    | |
| +-----------------+ +-----------------+ +-----------------------+ |
| [Đo định kỳ mới]  [Đo lại phiên chưa đạt*]  [Thêm ghi chú] [Lịch sử]
| (*chỉ hiện khi partial hoặc quality_failed và backend cho phép)   |
+-------------------------------------------------------------------+
| > Xem biểu đồ tín hiệu & nhiệt độ (Thu gọn mặc định; mở mới fetch)|
+-------------------------------------------------------------------+
| Nhật ký lần theo dõi (JournalForm - khóa nếu có active_request)   |
| Thời điểm [Sáng/Chiều/Tối] | Hoàn cảnh [Nghỉ/Sau vận động/Khác]   |
| Cảm nhận / ghi chú (max 1000 ký tự)              [Lưu nhật ký]   |
+-------------------------------------------------------------------+
| > Thông tin kỹ thuật & các lần thử (Thu gọn mặc định <details>)   |
+-------------------------------------------------------------------+
```

---

## 5. Lịch sử toàn thành viên, Biểu đồ, Lịch nhắc, Hiểu kết quả & Quyền

### `/members/:memberId/history/:resultId?from=YYYY-MM-DD&to=YYYY-MM-DD&page=2`
- **Thứ tự dọc (để không phải cuộn hết lịch sử mới thấy số)**:
  1. `SelectedMemberStrip`
  2. **(Khi đang chọn `:resultId`)**: `ResultDetail` ngay đầu trang — nút `[← Quay lại danh sách Trang 2]`, 3 `MetricCard`, `JournalForm`, `<details>` 4 SVG chart (thu gọn mặc định, mở ra mới tải `GET /api/results/:id/waveform`, trên `390px` xếp `1` cột và tăng cỡ chữ nhãn trục `>= 12px`), `<details>` metadata kỹ thuật.
  3. Bộ lọc ngày UTC+7 (`Từ ngày` — `Đến ngày`, `[Xóa lọc]`, `[Tải lại]`) + banner cảnh báo nếu `truncated=true` (tối đa `100` lượt / `500` kết quả).
  4. `TrendChart`: 3 tab chọn chỉ số (`Nhịp mạch` / `SpO₂` / `Nhiệt độ`), chỉ nối các điểm `technical_valid=true`, ngắt nét tại phiên thiếu chất lượng / nhiệt observed.
  5. Danh sách lịch sử **5 phiên/trang** + `Pagination` (`← Trước | Trang | Sau →`, các nút tối thiểu `44×44px`). Bấm vào phiên cập nhật `:resultId` trong URL và giữ nguyên `?from=&to=&page=2`; bấm Back giữ nguyên đúng bộ lọc & trang.

### `/members/:memberId/reminders`
- Ghi chú rõ: **chỉ hiện banner nhắc khi đang đăng nhập và mở website (UTC+7)**; không push nền, không tự phát còi/START ESP32.
- Form: `[x] Bật nhắc cho <Tên>`, `Giờ nhắc (HH:MM)`, `Ngày trong tuần (T2..CN, tối thiểu 1 ngày)`, `[Lưu lịch nhắc]` (`expected_version`). Đã đo hoàn tất hôm nay → tự ẩn nhắc.

### `/help`
- 3 thẻ giải thích (`Nhịp mạch bpm`, `SpO₂ % ước tính`, `Nhiệt độ bề mặt °C`), mục giải thích dấu `—` / `"chưa ổn định"`, hướng dẫn cố định tay & bấm `GPIO33`, và phạm vi sử dụng (không chẩn đoán/kê thuốc/khẳng định khỏe mạnh).

### `/privacy?member=:memberId`
- Thẻ **"Ai có thể xem?"**: nêu rõ tài khoản `operator` và `admin` cùng không gian (`site_id`) xem được hồ sơ, chưa có chia sẻ công khai hay quyền riêng từng thành viên.
- Thẻ **"Xuất lịch sử"**: nút `Xuất JSON` mở `<Dialog>` xác nhận đúng tên & `patient_id` (`confirmed_patient_id`), tải Blob JSON và ghi chú không thể thu hồi bản đã tải.
- Thẻ **"Yêu cầu xóa dữ liệu"**:
  - `operator` & `admin`: gửi `privacy-request` (xác nhận qua `<Dialog>`), trạng thái chuyển `requested` ("Đã ghi nhận yêu cầu xóa, đang chờ admin"), **hồ sơ vẫn còn active, chưa xóa**.
  - **Chỉ `admin`**: hiện nút `Phê duyệt chuyển sang chờ xóa` (`approve-deletion`, chặn nếu còn active measurement request) và khối kiểm tra trạng thái job (`GET /api/deletions/:job`: phân biệt `requested` / `pending` / `done` và nói rõ trạng thái cờ `HEALTH_LIFECYCLE_ENABLED`).
