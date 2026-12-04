# Minh chứng kỹ thuật R04 — Khởi tạo React/Tailwind và môi trường demo riêng

Nhiệm vụ: [R04](../../tasks/R04_KHOI_TAO_REACT_TAILWIND.md) · Trạng thái đề xuất: **REVIEW** (chờ người dùng kiểm tra trực quan `http://127.0.0.1:5175` ở `1440px` và `390px` trước khi chốt `DONE`).

## 1. Phạm vi đã thực hiện

1. Khởi tạo dự án React JSX + Vite + Tailwind CSS v4 (`@tailwindcss/vite`, không dùng Tailwind v3) trong `D:/Project/IOT/health_portal/frontend/` mà không ghi đè thư mục `docs/`:
   - [package.json](../../../package.json) (`engines`: `node >=22.0.0`, `npm >=10.0.0`) và [package-lock.json](../../../package-lock.json).
   - Môi trường kiểm chứng: Node `v24.16.0`, npm `11.13.0`; phiên bản khóa trong `package-lock.json`: `react` `19.3.1`, `react-dom` `19.3.1`, `react-router-dom` `7.18.7`, `@tanstack/react-query` `5.108.4`, `tailwindcss` `4.3.5`, `@tailwindcss/vite` `4.3.5`, `vite` `8.4.1`, `@vitejs/plugin-react` `6.3.1`, `vitest` `5.1.2`, `eslint` `10.16.0`, `@testing-library/react` `16.3.3`, `jsdom` `31.0.1`.
   - Giao diện khởi đầu: [index.html](../../../index.html) (không script/style inline), [src/styles/theme.css](../../../src/styles/theme.css) (token R02 đã chốt, vùng chạm tối thiểu `44×44px`, focus ring `3px`, `prefers-reduced-motion`), [src/main.jsx](../../../src/main.jsx), [src/app/App.jsx](../../../src/app/App.jsx), [public/mark.svg](../../../public/mark.svg), [eslint.config.js](../../../eslint.config.js). Đã bỏ 3 file README placeholder ở `src/`, `public/`, `tests/`.
2. Cấu hình môi trường dev `127.0.0.1:5175 → 127.0.0.1:8601` cách ly tuyệt đối:
   - [vite.config.js](../../../vite.config.js) (`host: '127.0.0.1'`, `port: 5175`, `strictPort: true`, `cors: false`) và [src/dev/proxyOrigin.js](../../../src/dev/proxyOrigin.js): proxy `/api` tới `http://127.0.0.1:8601` (`changeOrigin: true`), chỉ rewrite header `Origin` khi khớp đúng `http://127.0.0.1:5175`; mọi `Origin` khác bị giữ nguyên để backend `8601` từ chối `403`.
   - [dev_fixture.py](../../../../dev_fixture.py): server RAM `127.0.0.1:8601`, `demo_only=True`, `cookie_name='antam_dev_sid'`, tự xóa biến `ANTAM_*` và trỏ `ANTAM_ENV_FILE` tới đường dẫn rỗng trước khi nạp `server.py` để chặn kết nối Atlas/MQTT và chặn `POST /api/login`.
   - [server.py](../../../../server.py): thêm tham số `cookie_name='antam_sid'` và `demo_only=False` trên `Portal`; giữ nguyên toàn bộ mặc định production ở cổng `8600`.
3. Kiểm thử tự động & tài liệu vận hành:
   - [tests/setup.js](../../../tests/setup.js), [tests/App.test.jsx](../../../tests/App.test.jsx), [test_server.py](../../../../test_server.py) (`test_dev_fixture_cookie_isolation_and_login_blocked`), và hướng dẫn trong [README.md](../../../README.md).

## 2. Kết quả kiểm thử đã chạy

### A. Kiểm tra cô lập cấu hình fixture (`--check`)

```powershell
& "D:\Project\IOT\iot_lab\.venv-home\Scripts\python.exe" -B "D:\Project\IOT\health_portal\dev_fixture.py" --check
```

- Kết quả: thoát `0`, in `ISOLATED_OK cookie=antam_dev_sid demo_only=True`.

### B. Unit test backend & fixture Python

```powershell
& "D:\Project\IOT\iot_lab\.venv-home\Scripts\python.exe" -B -m unittest discover -s "D:\Project\IOT\health_portal" -p "test_*.py" -v
```

- Kết quả: thoát `0`, `Ran 24 tests in 31.769s` (và lần xác minh thứ hai `53.610s`) — `OK`, gồm `test_dev_fixture_cookie_isolation_and_login_blocked` và toàn bộ suite `test_initialize.py` + `test_server.py`.

### C. Kiểm tra proxy trực tiếp `127.0.0.1:5175 → 127.0.0.1:8601` và an toàn `8600`

Chạy tạm `dev_fixture.py --port 8601` và `npm run dev` (`127.0.0.1:5175`), kiểm tra HTTP trực tiếp rồi tắt cả hai tiến trình tạm:

- `GET http://127.0.0.1:5175/` → `200` (`687B`), `GET /mark.svg` → `200`, `GET /src/main.jsx` → `200`, `GET /src/styles/theme.css` → `200`.
- `GET http://127.0.0.1:5175/api/bootstrap` → `200`, `name: "An Tâm"`, `login_ready: false`, `control_enabled: false`, không có header `Access-Control-Allow-Origin`.
- `POST http://127.0.0.1:5175/api/login` (`Origin: http://127.0.0.1:5175`) → `409` (`code: "not_configured"`).
- Từ chối nguồn sai (`POST /api/demo`): `Origin: https://foreign.example` → `403`; `Origin: http://127.0.0.1:8600` → `403`; thiếu `Origin` → `403`; gọi thẳng `http://127.0.0.1:8601/api/demo` mang `Origin: http://127.0.0.1:5175` → `403`.
- `POST http://127.0.0.1:5175/api/demo` (`Origin: http://127.0.0.1:5175`) → `200`, `Set-Cookie` chỉ đặt `antam_dev_sid=...; HttpOnly` (không có `antam_sid=`), không có header `Access-Control-Allow-Origin`, `demo: true`, `control_enabled: true`.
- `GET /api/session` kèm `Cookie: antam_dev_sid=...` → `200`; `POST /api/logout` sai `X-CSRF-Token` → `403`; đúng `X-CSRF-Token` → `200`, sau đó `GET /api/session` → `401`.
- Website production `http://127.0.0.1:8600/` → `200`, `GET http://127.0.0.1:8600/api/bootstrap` → `200` (`login_ready: true`, `control_enabled: true`).
- Sau kiểm thử đã đóng sạch cổng tạm (`port_8601_closed=True`, `port_5175_closed=True`).

### D. Lệnh JS/Vite (`npm ci`, `lint`, `test`, `build`)

Chạy sau chỉnh sửa cuối cùng của cấu hình Vite (`vite.config.js` bổ sung `cors: false`):

```powershell
Set-Location "D:\Project\IOT\health_portal\frontend"
npm ci
npm run lint
npm run test -- --run
npm run build
```

- `npm ci`: thoát `0`, `added 222 packages, and audited 229 packages in 20s`, `found 0 vulnerabilities`.
- `npm run lint` (`eslint .`): thoát `0`.
- `npm run test -- --run` (`vitest v5.1.2`): thoát `0`, `Test Files 1 passed (1)`, `Tests 2 passed (2)` (`1.61s`).
- `npm run build` (`vite v8.4.1`): thoát `0`, `68 modules transformed`, `dist/index.html` (`0.53 kB`), `dist/assets/index-8ew-Q7bc.css` (`15.45 kB`), `dist/assets/index-BWNpg5-b.js` (`290.29 kB`) trong `244ms`.

## 3. Kiểm tra trực quan bổ sung

Đã kiểm tra qua trình duyệt tích hợp tại 1440px/390px, mở demo, reload giữ phiên và đăng xuất thành công. Xem [ảnh, số đo và giới hạn](visual-review.md). Không cần Chrome DevTools để thực hiện bước này.

**R04 = DONE**. Playwright E2E toàn ứng dụng vẫn thuộc R16; tiếp theo R05.
