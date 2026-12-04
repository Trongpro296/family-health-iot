# Minh chứng kỹ thuật R06 — Khung trang tám mục và component dùng chung

Nhiệm vụ: [R06](../../tasks/R06_KHUNG_TRANG_VA_COMPONENT.md) · Thiết kế tham chiếu: [DESIGN.md](../../../DESIGN.md) (INFINITY v3 đã duyệt) · Trạng thái đề xuất: **REVIEW** (chờ kiểm tra trực quan desktop `1440px` / điện thoại `390px` trên `http://127.0.0.1:5175/` trước khi chốt `DONE`).

## 1. Thành phần đã triển khai

1. **Khung layout 8 mục & điều hướng (`src/components/layout/`)**:
   - [navigationConfig.js](../../../src/components/layout/navigationConfig.js): định nghĩa 8 mục chuẩn (`Tổng quan`, `Thành viên`, `Lần theo dõi`, `Kết quả & lịch sử`, `Thiết bị`, `Lịch nhắc đo`, `Hiểu kết quả`, `Dữ liệu & quyền`) và ánh xạ URL `/overview`, `/members`, `/members/:memberId/tracking`, `/members/:memberId/history`, `/devices`, `/members/:memberId/reminders`, `/help`, `/privacy`, `/login`, `/components`.
   - [Topbar.jsx](../../../src/components/layout/Topbar.jsx), [Sidebar.jsx](../../../src/components/layout/Sidebar.jsx), [AppShell.jsx](../../../src/components/layout/AppShell.jsx), [index.js](../../../src/components/layout/index.js):
     - Sidebar dùng `aria-current="page"` cho mục đang mở, `overflow-y: auto` với chiều cao tính toán theo viewport ở cả desktop (`calc(100vh - 88px)`) và drawer mobile (`calc(100vh - 94px)`), giữ hiển thị thanh cuộn, có nút `Đăng xuất` / `Mở phiên làm việc` riêng dưới footer sidebar để không bị che ở màn hình thấp.
     - Drawer mobile có backdrop, phím `Escape` đóng và trả focus đúng về nút toggle `Mở menu`; `SkipLink` chỉ hiện khi `:focus-visible`; `overflow-wrap: anywhere` tránh tràn/cắt tên dài.
2. **Kho component UI dùng chung (`src/components/ui/`)**:
   - [Button.jsx](../../../src/components/ui/Button.jsx) (`dark`/`outline`/`danger`/`text`, `min-height/min-width: 44px`), [Badge.jsx](../../../src/components/ui/Badge.jsx) (`neutral`/`info`/`warning`/`error`/`techOk`), [Icon.jsx](../../../src/components/ui/Icon.jsx), [Field.jsx](../../../src/components/ui/Field.jsx) (nhãn bền vững, `aria-describedby` và `role="alert"` khi lỗi), [Dialog.jsx](../../../src/components/ui/Dialog.jsx) (focus trap vòng `Tab`/`Shift+Tab`, `Escape` đóng, trả focus về nút mở), [Skeleton.jsx](../../../src/components/ui/Skeleton.jsx) (tôn trọng `prefers-reduced-motion`), [EmptyError.jsx](../../../src/components/ui/EmptyError.jsx) (`EmptyState`, `ErrorBanner`), [Pagination.jsx](../../../src/components/ui/Pagination.jsx) (nút `>= 44×44px`), [DetailsPanel.jsx](../../../src/components/ui/DetailsPanel.jsx) (`<details>` đóng mặc định, `<summary>` `>= 44px`), [MemberCard.jsx](../../../src/components/ui/MemberCard.jsx) + [memberFormat.js](../../../src/components/ui/memberFormat.js) (hiện mã hồ sơ rút gọn, phân biệt trùng tên, tên dài và thiếu đồng ý/năm sinh), [MetricCard.jsx](../../../src/components/ui/MetricCard.jsx) (`MetricsStrip` & `MetricCard` hiện `—` khi thiếu chất lượng, không thay `0`, badge `Chưa ổn định` cho nhiệt độ bề mặt khi có `observedTemp`), [SelectedMemberStrip.jsx](../../../src/components/ui/SelectedMemberStrip.jsx), và [index.js](../../../src/components/ui/index.js).
3. **Router skeleton, trang component mẫu & tích hợp (`src/app/`, `src/features/showcase/`)**:
   - [router.jsx](../../../src/app/router.jsx), [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx) (dựng trên `AppShell`, `<Routes>`/`<Route>`, `SelectedMemberStrip`, `Dialog`, `DetailsPanel`, `Pagination`, `EmptyState`, `Skeleton`; bảo toàn 100% logic R05 không chớp số mẫu khi loading và trường thiết bị `_id`/`ready_for_request`/`busy`), [ComponentsShowcase.jsx](../../../src/features/showcase/ComponentsShowcase.jsx) (route `/components`), và style bổ sung tương thích INFINITY v3 trong [infinity.css](../../../src/styles/infinity.css).

## 2. Kết quả kiểm tra đã chạy

### A. Lint, unit test & build JS (`health_portal/frontend`)

```powershell
Set-Location "D:\Project\IOT\health_portal\frontend"
npm run lint
npm run test -- --run
npm run build
```

- `npm run lint` (`eslint .`): thoát `0` (**0 lỗi, 0 cảnh báo**).
- `npm run test -- --run` (`vitest v5.1.2`): thoát `0`, **4/4 file, 19/19 test đạt** (`3.48s`):
  - [componentsAndShell.test.jsx](../../../tests/componentsAndShell.test.jsx) (6 test): `MemberCard` trùng tên/tên dài/thiếu đồng ý, `MetricCard` số kỹ thuật vs `—` (không hiện `0`) vs nhiệt chưa ổn định & retry, `Field` `aria-describedby`/`role="alert"`, `DetailsPanel` đóng mặc định, `Pagination` đổi trang, `Dialog` focus trap `Tab` + `Escape` + trả focus, điều hướng đủ 8 mục cập nhật URL & `aria-current="page"`, `/components` showcase và drawer mobile `Escape` + trả focus.
  - [App.test.jsx](../../../tests/App.test.jsx) (5 test), [apiClient.test.js](../../../tests/apiClient.test.js) (4 test), [cacheAndIdempotency.test.js](../../../tests/cacheAndIdempotency.test.js) (4 test): giữ toàn bộ hợp đồng R04/R05 xanh 100%.
- `npm run build` (`vite v8.4.1`): thoát `0`, `107 modules transformed`, `dist/index.html` (`0.53 kB`), CSS `33.91 kB`, JS `366.52 kB` (`315ms`).

### B. Kiểm tra phục vụ route thực trên Vite (`127.0.0.1:5175`)

- Xác minh `GET` 13 đường dẫn (`/`, `/overview`, `/members`, `/tracking`, `/history`, `/devices`, `/reminders`, `/help`, `/privacy`, `/components`, và 3 module JSX mới `AppShell.jsx`, `Dialog.jsx`, `ComponentsShowcase.jsx`) qua Vite đang chạy trên `127.0.0.1:5175` → **13/13 phản hồi HTTP `200`** (`LIVE_R06_ROUTES_OK count=13`).

## 3. Kiểm tra trực quan bổ sung và kết luận

Đã kiểm tra `/components` ở 1440px/390px, Dialog Tab/Escape/trả focus, drawer mobile, sidebar chiều cao 620px và tám mục đổi URL + aria-current đúng. Xem [ảnh, số đo và giới hạn](visual-review.md).

**R06 = DONE**. Các route mẫu chưa thay thế kiểm thử hồ sơ thật/guard ở R07–R20. Không thay đổi backend, production hoặc chạy lại bộ test trong lượt bổ sung ảnh.
