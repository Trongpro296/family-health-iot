# Minh chứng kỹ thuật R07 — Đăng nhập và quyền theo không gian hiện hành

Nhiệm vụ: [R07](../../tasks/R07_DANG_NHAP_VA_PHAN_QUYEN.md) · Thiết kế tham chiếu: [DESIGN.md](../../../DESIGN.md) (INFINITY v3 đã duyệt) · Trạng thái đề xuất: **REVIEW** (chờ kiểm tra trực quan `/login`, redirect khi chưa đăng nhập, badge vai trò và đăng xuất ở desktop `1440px` / điện thoại `390px` tại `http://127.0.0.1:5175/` trước khi chốt `DONE`).

## 1. Thành phần đã triển khai

1. **Module xác thực & phân quyền (`src/features/auth/`)**:
   - [permissions.js](../../../src/features/auth/permissions.js): `getRoleMeta(session)` ánh xạ đúng vai trò server (`operator` / `admin`), `canApproveDeletion(session)` và `canViewDeletionJobs(session)` chỉ bật cho `admin`; `sanitizeReturnTo(target)` chặn open-redirect ngoài origin và chặn vòng lặp `/login`.
   - [ProtectedRoute.jsx](../../../src/features/auth/ProtectedRoute.jsx): khi `isRestoring === true` hiển thị skeleton khôi phục phiên và **chặn hoàn toàn** dữ liệu gia đình; khi `!isAuthenticated` chuyển hướng sang `/login` và lưu lại đường dẫn đích (`state.from` gồm pathname + query) để quay đúng trang sau khi đăng nhập.
   - [LoginPage.jsx](../../../src/features/auth/LoginPage.jsx) & [index.js](../../../src/features/auth/index.js): form đăng nhập tài khoản thật (`bootstrap.login_ready === true`, giữ tên đăng nhập khi sai mật khẩu hoặc lỗi mạng, xóa mật khẩu khi thành công, không dùng `localStorage`/`sessionStorage`), tách biệt rõ chế độ fixture `demo_only` và nút `Mở bản minh họa gia đình`, có nút thử kết nối lại nếu `GET /api/bootstrap` gặp lỗi mạng.
2. **Bảo vệ route, hiển thị vai trò & dọn dữ liệu nhạy cảm khi hết phiên/đăng xuất**:
   - [SessionProvider.jsx](../../../src/app/SessionProvider.jsx): bổ sung `sessionNotice` phân biệt thông báo hết phiên `401` / đăng xuất khỏi lỗi form đăng nhập, thêm `retryBootstrap`, xóa `serverTimeOffsetMs`, dừng poll thụ động `/api/session` 30s khi `!session` và xóa sạch cache `['scope']` + `intentStore`.
   - [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx), [App.jsx](../../../src/app/App.jsx), [Topbar.jsx](../../../src/components/layout/Topbar.jsx), [Sidebar.jsx](../../../src/components/layout/Sidebar.jsx), [AppShell.jsx](../../../src/components/layout/AppShell.jsx), [infinity.css](../../../src/styles/infinity.css):
     - Tách `<AuthenticatedRoutes key={\`auth-\${sessionGeneration}\`}>` khỏi `PublicWorkspace` nhưng giữ chung `<AppShell>`: toàn bộ tuyến dữ liệu (`/`, `/overview`, `/members`, `/tracking`, `/history`, `/devices`, `/reminders`, `/privacy`, `*`) đi qua `ProtectedRoute`; `/login`, `/help`, `/components` mở được trước đăng nhập.
     - Hiện badge vai trò `Operator` / `Admin` từ server ở Topbar, Sidebar và trang `/privacy`; banner riêng cho phiên minh họa RAM cookie `antam_dev_sid`; ẩn hoàn toàn khối `Phê duyệt xóa hồ sơ (Admin)` đối với `operator`.
     - Khi đăng xuất hoặc gặp `401`: hủy toàn bộ query đang chạy, tăng `sessionGeneration` để unmount ngay form nhập tạm (`trackingNote`, `memberDraftName`, `memberDraftBirth`, tìm kiếm, hộp thoại), xóa cache/CSRF và chuyển về `/login`. Khi lỗi mạng tạm thời giữ nguyên phiên và giữ nguyên nội dung đang nhập.

## 2. Kết quả kiểm tra đã chạy

### A. Lint, unit/integration test & build JS (`health_portal/frontend`)

```powershell
Set-Location "D:\Project\IOT\health_portal\frontend"
npm run lint
npm run test -- --run
npm run build
```

- `npm run lint` (`eslint .`): thoát `0` (**0 lỗi, 0 cảnh báo**).
- `npm run test -- --run` (`vitest v5.1.2`): thoát `0`, **5/5 file, 23/23 test đạt** (`3.39s`):
  - [authAndPermissions.test.jsx](../../../tests/authAndPermissions.test.jsx) (4 test): kiểm tra `sanitizeReturnTo` / phân quyền `operator` vs `admin`, chặn route sâu `/members/pat_b/history?page=2` khi đang khôi phục và chưa đăng nhập, giữ `username` khi sai mật khẩu, quay lại đúng `/members/pat_b/history?page=2` sau đăng nhập thành công, ẩn nút `Phê duyệt xóa hồ sơ (Admin)` cho `operator` và chỉ hiện cho `admin`, thu hồi phiên `401` xóa ghi chú nhạy cảm + xóa cache `['scope']` + chuyển về `/login`.
  - [App.test.jsx](../../../tests/App.test.jsx) (5 test), [componentsAndShell.test.jsx](../../../tests/componentsAndShell.test.jsx) (6 test), [apiClient.test.js](../../../tests/apiClient.test.js) (4 test), [cacheAndIdempotency.test.js](../../../tests/cacheAndIdempotency.test.js) (4 test): xanh 100%.
- `npm run build` (`vite v8.4.1`): thoát `0`, `111 modules transformed`, `dist/index.html` (`0.53 kB`), CSS `33.12 kB`, JS `375.23 kB` (`305ms`).

### B. Kiểm tra trực tiếp trên dev server `127.0.0.1:5175 → 127.0.0.1:8601`

- Xác minh Vite trả HTTP `200` cho `/login`, `/overview`, `/privacy` và 3 file auth JSX mới (`LoginPage.jsx`, `ProtectedRoute.jsx`, `permissions.js`).
- `POST /api/login` trên fixture RAM → `409` (`not_configured`).
- `POST /api/demo` (`Origin: http://127.0.0.1:5175`) → `200`, đặt cookie `antam_dev_sid`, `role: "operator"`.
- Operator gửi `POST /api/family/:id/privacy-request` → `200`, sau đó gọi `POST /api/family/:id/approve-deletion` → bị backend từ chối `401`, khớp với việc giao diện ẩn thao tác ngoài quyền đối với `operator`.

## 3. Kiểm tra trực quan bổ sung

Đã kiểm tra login, quay lại `/privacy`, quyền Operator, F5 giữ phiên và logout ở desktop/mobile. Đã khôi phục mã HS trong tiêu đề/ô chọn/xác nhận sau khi phát hiện hồi quy ID dài. Chạy lại sau sửa: lint/build PASS, 23/23 test PASS. [Ảnh và giới hạn](visual-review.md).

**R07 = DONE**. Login thật và Admin vẫn kiểm qua mock, cần đối chiếu production R17–R18. Tiếp theo R08.
