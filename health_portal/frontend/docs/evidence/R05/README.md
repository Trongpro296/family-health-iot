# Minh chứng kỹ thuật R05 — API, cookie, CSRF và cache đúng thành viên

Nhiệm vụ: [R05](../../tasks/R05_API_SESSION_VA_CACHE.md) · Trạng thái đề xuất: **REVIEW** (chờ kiểm tra trực quan luồng mở phiên, chuyển thành viên và cảnh báo mạng trên `http://127.0.0.1:5175` trước khi chốt `DONE`).

## 1. Thành phần đã triển khai

1. **Fetch client, quản lý phiên/CSRF và idempotency (`src/api/`)**:
   - [errors.js](../../../src/api/errors.js): `ApiError` phân biệt rõ `network` (`status: 0`), `auth` (`401`), `forbidden` (`403`), `conflict` (`409`), `validation` (`400`/`422`), `not_found` (`404`), `server` (`>=500`), `stale`; hàm kiểm tra bắt buộc `ensureExpectedVersion` (số nguyên `>= 1`) và `ensureOperationId` / `buildOperationId` (`op_` + 32 hex).
   - [idempotency.js](../../../src/api/idempotency.js): `createIntentStore` và `runWithIdempotentIntent` giữ nguyên `operation_id` trong RAM xuyên qua lỗi phản hồi lẫn lỗi reload sau khi backend đã commit (`committed_reload_pending`).
   - [client.js](../../../src/api/client.js): `createApiClient` dùng `credentials: 'same-origin'` (cookie `HttpOnly`), tự gắn `Content-Type: application/json` và `X-CSRF-Token` từ bộ nhớ, theo dõi `sessionGeneration` để hủy/chặn response cũ khi đổi phiên, và chỉ gọi `onUnauthorized` khi đang có phiên thật gặp `401` (không nhầm với `network` error).
   - Đầy đủ module theo [hợp đồng API](../../04_HOP_DONG_API.md): [session.js](../../../src/api/session.js), [members.js](../../../src/api/members.js), [tracking.js](../../../src/api/tracking.js), [devices.js](../../../src/api/devices.js), [measurements.js](../../../src/api/measurements.js) (`TERMINAL_MEASUREMENT_STATES`, `resolveConfirmedMeasurementState` không chuyển `cancel_requested`/mất mạng thành `cancelled`/`failed` khi backend chưa xác nhận), [results.js](../../../src/api/results.js), [family.js](../../../src/api/family.js), [privacy.js](../../../src/api/privacy.js), gộp tại [index.js](../../../src/api/index.js).
2. **React Query & Session Provider (`src/app/`, `src/hooks/`)**:
   - [queryClient.js](../../../src/app/queryClient.js): `queryKeys` gồm `sessionGeneration`, `siteId`, `memberId`, `visitId`, `resultId`, bộ lọc chuẩn hóa; `shouldRetryGet` chỉ retry tối đa 2 lần cho GET lỗi mạng/`429`/`>=500` (không retry `401`/`403`/`409`/`400`), `mutations.retry: false`; `switchMemberCache` hủy request đang bay và xóa cache thành viên cũ; `resetSessionCache` dọn toàn bộ cache `['scope']` khi logout/`401`/đổi phiên.
   - [sessionContext.js](../../../src/app/sessionContext.js), [useSession.js](../../../src/hooks/useSession.js), [SessionProvider.jsx](../../../src/app/SessionProvider.jsx), [providers.jsx](../../../src/app/providers.jsx), [main.jsx](../../../src/main.jsx): khôi phục `bootstrap` và `context`/`CSRF` từ `GET /api/session`, không dùng `localStorage`/`sessionStorage`; poll thụ động `GET /api/session` mỗi 30s (`auth.peek`, không kéo dài idle TTL) và không tự gọi mutation trong `useEffect`.
3. **Tích hợp trên giao diện đã duyệt R04**:
   - [App.jsx](../../../src/app/App.jsx) và [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx): giữ nguyên layout đã duyệt ở R04; nối `StarterWorkspace` với `SessionProvider` (hỗ trợ đăng nhập thật khi `login_ready=true`, mở/thoát bản minh họa `POST /api/demo`, nút `Kiểm tra lại phiên`), đọc `/api/family`, `/api/patients`, `/api/family/:id/history`, `/api/devices` theo `(sessionGeneration, siteId, activeMemberId)` qua React Query, bảo toàn dữ liệu nhập (`trackingNote`, ô đăng nhập) khi lỗi mạng và tách biệt rõ cảnh báo mạng với hết hạn phiên `401`.

## 2. Kết quả kiểm thử đã chạy

### A. Lint, unit test & build JS (`health_portal/frontend`)

```powershell
Set-Location "D:\Project\IOT\health_portal\frontend"
npm run lint
npm run test -- --run
npm run build
```

- `npm run lint` (`eslint .`): thoát `0` (0 cảnh báo, 0 lỗi).
- `npm run test -- --run` (`vitest v5.1.2`): thoát `0`, **3/3 file, 12/12 test đạt** (`2.08s`):
  - [App.test.jsx](../../../tests/App.test.jsx) (4 test): proxy origin, `<StrictMode>` mount chỉ gửi `GET` không phát mutation, luồng demo → CSRF → logout xóa sạch `['scope']` và không ghi `localStorage`/`sessionStorage`, hủy request lịch sử A đến muộn khi đổi nhanh sang B (`AbortSignal`), giữ nguyên phiên và nội dung ô ghi chú khi lỗi mạng so với xóa phiên khi `401`.
  - [apiClient.test.js](../../../tests/apiClient.test.js) (4 test): cookie `same-origin` + `X-CSRF-Token`, phân biệt mạng với `401`, chặn response cũ khi đổi `sessionGeneration`, bắt buộc `expected_version`/`expected_patient_version` nguyên và toàn bộ 26 endpoint, giữ `cancel_requested`/lỗi mạng trước xác nhận terminal từ backend.
  - [cacheAndIdempotency.test.js](../../../tests/cacheAndIdempotency.test.js) (4 test): tách biệt `queryKeys`, giới hạn retry GET và tắt retry mutation, hủy & xóa cache khi đổi người/logout, giữ `operation_id` qua cả lỗi mutation lẫn lỗi reload sau commit.
- `npm run build` (`vite v8.4.1`): thoát `0`, `86 modules transformed`, `dist/index.html` (`0.53 kB`), CSS `27.79 kB`, JS `341.04 kB` (`215ms`).

### B. Kiểm tra tích hợp trực tiếp `127.0.0.1:5175 → 127.0.0.1:8601`

Chạy trên fixture `dev_fixture.py --port 8601` và Vite dev server `127.0.0.1:5175` đang chạy sẵn:

- Phục vụ trực tiếp 5 module R05 (`client.js`, `idempotency.js`, `queryClient.js`, `SessionProvider.jsx`, `InfinityPreview.jsx`) qua Vite → `200`.
- `POST /api/demo` (`Origin: http://127.0.0.1:5175`) → `200`, chỉ đặt `antam_dev_sid` (không chạm `antam_sid`).
- `GET /api/family` → `200`, `members=3`, `server_time_present=True`; `GET /api/family/:id/history` cho 2 thành viên trùng tên trả về đúng 2 `patient_id` riêng biệt.
- `POST /api/visits/routine` gửi lặp 2 lần cùng `operation_id` và `expected_patient_version` → cùng trả về 1 `visit._id`, `GET /api/visits?patient_id=...` chỉ có đúng `1` lượt.
- `POST /api/logout` kèm `X-CSRF-Token` → `200`, `GET /api/session` sau đó → `401`. Ghi nhận cổng `8600` chưa bật tại thời điểm chạy sau khởi động lại máy chủ (`prod_8600=not_listening`).

### C. Kiểm tra Python backend suite

```powershell
& "D:\Project\IOT\iot_lab\.venv-home\Scripts\python.exe" -B -m unittest discover -s "D:\Project\IOT\health_portal" -p "test_*.py" -v
```

- Kết quả: thoát `0`, `Ran 24 tests in 24.930s` — `OK` (`test_initialize.py` + `test_server.py`).

## 3. Kiểm tra bổ sung và kết luận

Đã kiểm tra trình duyệt ở 1440px/390px, mở demo, đổi hai người trùng tên, reload giữ phiên và logout. Phát hiện/sửa lỗi fallback số mẫu khi API chưa tải xong và đọc sai trường thiết bị. **Lint/build PASS; 3 file / 13 test PASS** sau sửa. Kết quả 12 test ở mục 2 là mốc trước sửa, không phải số kiểm thử hiện tại.

Xem [minh chứng trực quan, hồi quy và giới hạn](visual-review.md). **R05 = DONE**. Các nghiệp vụ R07–R20 chưa được xem là hoàn tất.
