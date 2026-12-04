# Ma trận điều hướng, Route & Quản lý Scope — R03

Tham chiếu từ [03_KIEN_TRUC.md](../../03_KIEN_TRUC.md), [01_PHAM_VI.md](../../01_PHAM_VI.md), [04_HOP_DONG_API.md](../../04_HOP_DONG_API.md) và [R01 baseline](../R01/baseline.md).

---

## 1. Sitemap tám mục điều hướng chính

```mermaid
flowchart LR
    LOGIN["/login<br/>Đăng nhập / Bản minh họa"] --> OVR["1. /overview<br/>Tổng quan gia đình<br/>(Thẻ thành viên ở đầu)"]
    OVR --> MEM["2. /members<br/>Thành viên gia đình"]
    OVR --> TRK["3. /members/:memberId/tracking<br/>Lần theo dõi (Đo định kỳ / Tình trạng)"]
    TRK --> TRKV["/members/:memberId/tracking/:visitId<br/>Nháp / Rà soát / Đo tập trung / Kết quả sau đo"]
    OVR --> HIS["4. /members/:memberId/history<br/>Kết quả & lịch sử (Lọc ngày, 5 phiên/trang)"]
    HIS --> HISD["/members/:memberId/history/:resultId<br/>Chi tiết phiên ở đầu + Waveform thu gọn"]
    OVR --> DEV["5. /devices<br/>Thiết bị & kiểm tra (Probe)"]
    OVR --> REM["6. /members/:memberId/reminders<br/>Lịch nhắc đo theo thành viên"]
    OVR --> HLP["7. /help<br/>Hiểu kết quả"]
    OVR --> PRV["8. /privacy?member=:memberId<br/>Dữ liệu & quyền (Export / Xóa)"]
```

### Quy tắc URL & Bảo mật định tuyến
- **Chỉ dùng ID trong URL** (`pat_...`, `asm_...`, `res_...`), **tuyệt đối không** đưa họ tên, năm sinh, triệu chứng, ghi chú hoặc token vào URL path/query.
- **Không coi deep-link là vượt quyền**: mọi route dữ liệu nằm trong `<ProtectedRoute>` xác thực bằng `GET /api/session`; mọi API đều đi qua guard `site_id` và `patient_id` phía server Python.
- **Fallback khi mở menu theo thành viên mà chưa chọn người**: nếu người dùng bấm mục `Lần theo dõi`, `Kết quả & lịch sử` hoặc `Lịch nhắc đo` khi chưa có `selectedMemberId`, điều hướng tới route hướng dẫn (`/tracking`, `/history`, `/reminders`) hiển thị `EmptyState` + danh sách chọn thành viên từ `GET /api/family` (không báo 404 cụt).

---

## 2. Bảng Route đầy đủ & Mục tiêu dữ liệu

| STT | Route | Mục menu active | Thành viên đang chọn | API tải chính | Hành vi đặc biệt |
|---|---|---|---|---|---|
| 1 | `/login` | — | Không | `GET /api/bootstrap`, `GET /api/session` | Nếu đã có session hợp lệ → chuyển `/overview`; khi `login_ready=false` chỉ bật nút Bản minh họa |
| 2 | `/overview` | `Tổng quan` | Tùy chọn | `GET /api/family`, `GET /api/devices`, nếu đã chọn thêm `GET /api/visits?patient_id=` | Thẻ thành viên nằm **ngay đầu trang**; có lối tắt tiếp tục lần theo dõi đang mở |
| 3 | `/members` | `Thành viên gia đình` | Tùy chọn | `GET /api/family`, `GET /api/patients?query=` | Tìm theo tên đầy đủ (`name_key` chuẩn hóa) hoặc mã `pat_...`; mở modal tạo/sửa |
| 4 | `/members/:memberId/tracking` | `Lần theo dõi` | Bắt buộc (`memberId`) | `GET /api/patients/:id`, `GET /api/visits?patient_id=` | Mặc định mở tab **Đo định kỳ** (`family-routine-v1`, không cần bảng hỏi); có nút chuyển nhánh **Ghi nhận tình trạng** + danh sách lượt gần đây |
| 5 | `/members/:memberId/tracking/:visitId` | `Lần theo dõi` | Bắt buộc (`memberId`, `visitId`) | `GET /api/visits/:id`, `GET /api/measurements?assessment_id=`, `GET /api/results?assessment_id=`, `GET /api/devices?assessment_id=` | Tự điều phối hiển thị theo `visit.status` & `active_request`: `draft` (Editor/Review), đang đo (`MeasurementCoach` tập trung), hoàn tất (`MetricCard` gọn + `JournalForm` + Waveform thu gọn) |
| 6 | `/members/:memberId/history?from=YYYY-MM-DD&to=YYYY-MM-DD&page=N` | `Kết quả & lịch sử` | Bắt buộc (`memberId`) | `GET /api/patients/:id`, `GET /api/family/:id/history` | Lọc ngày UTC+7, hiển thị cảnh báo nếu `truncated=true`, `TrendChart` theo ngày (ngắt tại điểm kém), danh sách **5 phiên/trang** |
| 7 | `/members/:memberId/history/:resultId?from=...&to=...&page=N` | `Kết quả & lịch sử` | Bắt buộc (`memberId`, `resultId`) | `GET /api/family/:id/history` → tra `assessment_id` → `GET /api/visits/:aid`, `GET /api/results?assessment_id=`, `GET /api/measurements?assessment_id=` | Đặt `ResultDetail` (`MetricCard` + `JournalForm` + `WaveformPanel` mặc định đóng) **ngay đầu trang** để không phải cuộn hết bảng lịch sử; nút Back giữ nguyên `from`/`to`/`page` |
| 8 | `/devices` | `Thiết bị` | Không bắt buộc | `GET /api/devices` | Hiển thị mode, `clock_synced`, `observed_at`, stale >15s, `busy`, `control_enabled` và nút Probe |
| 9 | `/members/:memberId/reminders` | `Lịch nhắc đo` | Bắt buộc (`memberId`) | `GET /api/patients/:id` (hoặc đồng bộ từ `GET /api/family`) | Bật/tắt, giờ `HH:MM` UTC+7, ngày T2–CN (`0..6`); banner nhắc kiểm tra bằng `server_time` offset |
| 10 | `/help` | `Hiểu kết quả` | Không bắt buộc | Không gọi API riêng | Giải thích BPM, SpO₂ ước tính, nhiệt bề mặt, dấu `—`, nhiệt chưa ổn định, thao tác giữ tay & giới hạn |
| 11 | `/privacy?member=:memberId` | `Dữ liệu & quyền` | Tùy chọn | `GET /api/patients/:id` (nếu có `member`) | Giải thích quyền theo site, nút Export JSON có modal xác nhận đúng `patient_id`, `privacy-request`; chỉ `admin` mới thấy `approve-deletion` & kiểm tra `GET /api/deletions/:job` |

---

## 3. Ma trận chuyển đổi, Đổi người, Refresh & Back

| Tình huống thao tác | Thay đổi URL | Dọn state / hủy request | Giữ lại gì |
|---|---|---|---|
| **Chọn thành viên mới** từ Tổng quan, `SelectedMemberStrip` hoặc `/members` (A → B) | Cập nhật `:memberId` mới (vd `/members/B/tracking` hoặc `/members/B/history`), **xóa** `:visitId`, `:resultId`, `?from=&to=&page=` cũ | Hủy mọi fetch/poll đang chạy của A (`AbortController` + tăng `scopeGen`), xóa cache tạm `draft`, `waveform`, `journal`, `deletionJob` của A | Giữ `session`, `devices` và danh sách `family` |
| **Chuyển nhánh Đo định kỳ ↔ Ghi nhận tình trạng** tại `/members/:id/tracking` | Giữ nguyên `/members/:id/tracking` | Chỉ đổi mode form tạo mới; không sửa hoặc ghi đè các lượt cũ | Giữ `selectedMember` và danh sách `visits` |
| **Xác nhận Đo định kỳ** (`POST /api/visits/routine`) | Chuyển sang `/members/:id/tracking/:visitId` | Reset `routineOp` sau khi thành công; giữ nguyên `operation_id` nếu mạng lỗi/không rõ commit | **Không** tự gọi `POST /api/measurements` (START) |
| **F5 / Refresh trình duyệt khi đang sửa nháp tình trạng** | Giữ `/members/:id/tracking/:visitId` | Tải lại `GET /api/visits/:id` + schema; cảnh báo `beforeunload` nếu có sửa nháp chưa lưu | Giữ toàn bộ câu trả lời & onset đã `PATCH` lên server |
| **F5 / Refresh trình duyệt khi đang đo ESP32** (`waiting_confirmation`, `acquiring`, `uploading`, `reconciling`) | Giữ `/members/:id/tracking/:visitId` | Tải lại `visits/:id` + `measurements` + `devices`; tự khôi phục `MeasurementCoach` + poll `3s` | **Không** tạo `POST /api/measurements` thứ hai |
| **Chọn 1 phiên từ trang 2 lịch sử** | Push `/members/:id/history/:resultId?from=2026-12-01&to=2026-12-03&page=2` | Tải đúng `visit` + `results` theo `assessment_id`; `WaveformPanel` đặt đóng mặc định (chưa gọi API waveform) | Giữ `from`, `to`, `page=2` trong query string |
| **Bấm Back (trình duyệt hoặc nút `← Quay lại danh sách`) từ chi tiết phiên** | Quay về `/members/:id/history?from=2026-12-01&to=2026-12-03&page=2` | Dọn `waveform` đang mở nếu cần | **Giữ nguyên** `from`, `to` và đúng `page=2` |
| **Đổi bộ lọc ngày `from`/`to` tại lịch sử** | Cập nhật query `?from=...&to=...&page=1` | Clamp trang về `1`; nếu đang mở `:resultId` ngoài khoảng ngày mới → đóng detail (chuyển về `/members/:id/history?from=...&to=...&page=1`) | Giữ `selectedMember` |
| **Đăng xuất / Session 401 hết hạn** | Chuyển về `/login` | Dừng toàn bộ polling (`3s`, `30s`), hủy `AbortController`, `queryClient.clear()`, xóa CSRF & state form nhạy cảm | Chỉ giữ thông báo lý do đăng xuất/hết hạn ở trang `/login` |
| **Lỗi mạng (không phải 401)** khi đang lưu nháp / nhật ký / lịch nhắc / hủy đo | Giữ nguyên URL hiện tại | **Không** xóa session, **không** xóa dữ liệu người dùng vừa nhập, **không** đổi `cancel_requested` thành `cancelled` | Giữ `operation_id` + nội dung form để người dùng bấm thử lại |
