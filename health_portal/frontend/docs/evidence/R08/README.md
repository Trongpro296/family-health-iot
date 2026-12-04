# Minh chứng kỹ thuật R08 — Thành viên gia đình và chọn đúng hồ sơ

Nhiệm vụ: [R08](../../tasks/R08_HO_SO_NGUOI_DEN.md) · Thiết kế tham chiếu: [DESIGN.md](../../../DESIGN.md) (INFINITY v3) · Trạng thái đề xuất: **REVIEW** (chờ kiểm tra trực quan desktop `1440px` / điện thoại `390px` cho màn hình Thành viên, tạo/sửa hồ sơ, bỏ chọn và đổi người tại `http://127.0.0.1:5175/` trước khi chốt `DONE`).

## 1. Thành phần đã triển khai

1. **Module quản lý thành viên (`src/features/members/`)**:
   - [memberUtils.js](../../../src/features/members/memberUtils.js): `normalizeMember` (đọc chính xác `consent.granted`, chuẩn hóa `HS-xxxx-xxxx`), `findDuplicateNameSet`, `validateAndBuildBirth` (hỗ trợ 3 chế độ `unknown` / `year` / `date`), và hằng số giới hạn API `API_OVERVIEW_LIMIT = 100`, `API_SEARCH_LIMIT = 50`.
   - [MemberFormDialog.jsx](../../../src/features/members/MemberFormDialog.jsx): tạo mới (`POST /api/patients` qua `runWithIdempotentIntent` giữ nguyên `operation_id` nếu lỗi mạng hoặc reload sau commit) và chỉnh sửa (`PATCH /api/patients/:id` bắt buộc truyền `expected_version` nguyên), có nút `Tải lại phiên bản mới` khi gặp xung đột `409`. Không thêm nhãn quan hệ gia đình giả hay avatar chứng khoán.
   - [MemberDetailPanel.jsx](../../../src/features/members/MemberDetailPanel.jsx): trình bày tên, sinh năm/ngày, mã rút gọn `HS-xxxx-xxxx`, version hiện hành (`v1`, `v2`…), trạng thái đồng ý lưu hồ sơ; khóa nút `Mở lần theo dõi` khi `consent_granted === false`; có `Chỉnh sửa hồ sơ`, `Mở lần theo dõi`, `Xem lịch sử`, `Bỏ chọn`.
   - [MembersPage.jsx](../../../src/features/members/MembersPage.jsx) & [index.js](../../../src/features/members/index.js): tổng quan thẻ từ `GET /api/family` (tối đa `100`), tìm kiếm theo submit form tới `GET /api/patients` (tối đa `50`), nút `Xóa bộ lọc`, phân biệt hồ sơ trùng tên bằng mã `HS-...` và năm sinh.
2. **Đồng bộ chọn người, xóa state & làm mới cache (`src/app/`, `src/styles/`)**:
   - [SessionProvider.jsx](../../../src/app/SessionProvider.jsx): bổ sung `selectionCleared` và `clearSelectedMember` cho thao tác `Bỏ chọn` để chặn thao tác nhầm khi chưa chọn hồ sơ.
   - [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx) & [infinity.css](../../../src/styles/infinity.css):
     - Sau tạo/sửa hồ sơ (`handleMemberSaved`), xóa bộ lọc tìm kiếm (khi tạo mới), cập nhật `memberDetail`, invalidate `familyOverview` + `members` + `memberScope` để tổng quan, chi tiết và lịch nhắc nhận ngay `version` mới.
     - Khi đổi người hoặc `Bỏ chọn`: hủy/dọn cache thành viên cũ (`switchMemberCache`), xóa `detailKey`, tắt biểu đồ `chart`, xóa `trackingNote`, xóa query `page`/`from`/`to` trên URL và re-key container theo `activeMemberId`.
     - Hiển thị đồng nhất mã ngắn `HS-xxxx-xxxx` (`formatShortMemberId`), không để lộ `pat_` 32 hex trên giao diện.

## 2. Kết quả kiểm thử đã chạy

### A. Lint, unit/integration test & build JS (`health_portal/frontend`)

```powershell
Set-Location "D:\Project\IOT\health_portal\frontend"
npm run lint
npm run test -- --run
npm run build
```

- `npm run lint` (`eslint .`): thoát `0` (**0 lỗi, 0 cảnh báo**).
- `npm run test -- --run` (`vitest v5.1.2`): thoát `0`, **6/6 file, 27/27 test đạt** (`3.53s`):
  - [members.test.jsx](../../../tests/members.test.jsx) (4 test): kiểm tra `validateAndBuildBirth` (`year`/`date`/`unknown` + biên lỗi), `normalizeMember` (`consent.granted`, trùng tên, `HS-xxxx-xxxx`), tìm kiếm chỉ gửi API khi bấm `Tìm`, tạo mới giữ nguyên `operation_id` qua lỗi mạng và tự chọn hồ sơ mới, sửa hồ sơ gửi đúng `expected_version` và khóa nút theo dõi khi bỏ đồng ý, xử lý xung đột `409` tải lại version mới `v3 → v4`, bỏ chọn (`Bỏ chọn`) và đổi người xóa query `history` cũ.
  - [App.test.jsx](../../../tests/App.test.jsx) (5 test), [authAndPermissions.test.jsx](../../../tests/authAndPermissions.test.jsx) (4 test), [componentsAndShell.test.jsx](../../../tests/componentsAndShell.test.jsx) (6 test), [apiClient.test.js](../../../tests/apiClient.test.js) (4 test), [cacheAndIdempotency.test.js](../../../tests/cacheAndIdempotency.test.js) (4 test): xanh 100%.
- `npm run build` (`vite v8.4.1`): thoát `0`, `116 modules transformed`, `dist/index.html` (`0.53 kB`), CSS `33.60 kB`, JS `388.26 kB` (`331ms`).

### B. Kiểm thử trực tiếp trên fixture `127.0.0.1:5175 → 127.0.0.1:8601`

- Phục vụ 4 file mới (`MembersPage.jsx`, `MemberDetailPanel.jsx`, `MemberFormDialog.jsx`, `memberUtils.js`) qua Vite → HTTP `200`.
- `POST /api/patients` gửi 2 lần cùng `operation_id` → trả cùng 1 `patient._id` (`...02f2c92e`), không tạo trùng.
- `GET /api/patients?query=Phạm%20Minh%20Châu` → tìm thấy `1` hồ sơ khớp.
- `PATCH /api/patients/:id` (`expected_version: 1`, đổi sang sinh năm + tắt consent) → `200`, `version: 2`, `consent.granted: false`; gửi lại `expected_version: 1` → `409` (`version_conflict`).
- `POST /api/logout` → `200`.

## 3. Kiểm tra trực quan bổ sung và kết luận

Đã kiểm tra tạo hồ sơ năm sinh, sửa ngày sinh/chưa rõ, tắt/bật đồng ý và khóa/mở nút theo dõi, tìm/xóa lọc, Bỏ chọn, đổi hai hồ sơ trùng tên. [Ảnh và giới hạn](visual-review.md).

**R08 = DONE**. Không thay source hoặc chạy lại bộ test trong lượt bổ sung ảnh; mốc 27/27 test ở trên giữ nguyên. Tiếp theo R09.
