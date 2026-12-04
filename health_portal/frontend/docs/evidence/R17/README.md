# R17 — React build cùng Python và chuyển có rollback

Ngày **03/12/2026 (UTC+7)**. Trạng thái **REVIEW**. Đã triển khai và thử chuyển/rollback; giữ mốc người dùng duyệt và đăng nhập thật/nghiệm thu vận hành ở R18. Không bật collector/lifecycle, không thay DB schema, .env hoặc firmware. HOME thật vẫn hoãn theo lựa chọn của người dùng.

## Đã triển khai

- `static_frontend.py`: mặc định legacy; React dùng manifest Vite, allowlist UI route/asset, chặn traversal/double encoding/drive/backslash/null và symlink ra ngoài root. MIME cố định, checksum mỗi asset, ETag/304; immutable chỉ cho asset hash. Không fallback HTML cho `/api`, asset thiếu hoặc route ngoài allowlist.
- `server.py`: chọn `--frontend legacy|react`, `--dist-dir`, `--snapshot`, `--require-idle`. API/auth/cookie/CSRF/CSP giữ nguyên; bootstrap thêm tên frontend/build ID. Cấu hình thật luôn kiểm tra site idle trước bind.
- `prepare_frontend.py`: snapshot đầy đủ 18 file, manifest ghi cuối; không đọc DB. Partial copy không được phục vụ và chỉ tiếp tục khi file khớp, không ghi đè file lạ. Tránh rename thư mục bị Windows khóa.
- `frontend_switch.py`: chỉ đọc site và counts request/lease/outbox, không publish MQTT hoặc sửa trạng thái để mở guard.
- `run_react.bat`/`run_legacy.bat`; `run.bat` giữ legacy. Giữ nguyên public gia đình hiện hành.

## Build và tự động

| Kiểm tra | Kết quả |
|---|---|
| npm ci | PASS từ lockfile, audit 0 vulnerabilities · [log](npm-ci.log) |
| npm run build | PASS; manifest, JS entry 372,89kB · [log](build.log) |
| npm run lint | PASS · [log](lint.log) |
| Vitest | **17 file, 83/83 PASS**, 5,63s · [log](react-tests.log) |
| HTTP E2E RAM | **13/13 PASS**, 20,957s · [log](api-e2e.log) |
| Portal + static/router/release | **37 ca: 36 PASS, 1 SKIP**, 29,748s · [log](portal-tests.log) |

Ca SKIP là tạo symlink thực do quyền Windows không cho phép. Traversal/allowlist/path containment, file ngoài manifest và checksum sai được kiểm thử độc lập; không ghi ca symlink này là PASS. Các test mới còn kiểm tra deep routes, query/F5, MIME font binary, 304, API JSON/401/403/404/405, dev cookie không thay cookie production, rollback giữ dữ liệu family và khôi phục partial release an toàn.

Lần npm ci đầu gặp EPERM do Vite 5175 giữ lightningcss. Đã xác minh/dừng đúng PID 26032, cài lại thành công, mở lại dev 5175 PID 35240; backend RAM 8601 PID 11792 giữ nguyên. Không dừng tất cả node/python. Không chạy lại DATA-06 trong R17 vì không sửa module nghiệp vụ/worker/firmware; mốc 236/236 R16 không được coi là lần chạy mới R17.

## Trình duyệt trên build thật, dữ liệu RAM

Python tại **8604**, không Vite/proxy: [DOM từng bước](browser-steps.json), [ảnh kết quả/waveform](python-react-result.jpg), [console](browser-console-errors.json).

Đã mở demo, tạo routine không tự START, F5 URL `/members/pat_.../tracking/asm_...` giữ đúng lượt, đo mô phỏng, mở lịch sử/detail, F5 `/history/res_...`, tải dynamic chunks/bốn kênh waveform, logout/Back về login. Cookie riêng `antam_r17_sid`, Origin 8604 trùng API, CSP thực của Python, **0 console error**. Không làm các mutation này trên Atlas/site thật.

## Chuyển và rollback trên 8600

- Ban đầu 8600 trống; chỉ dừng các server do tôi tạo qua đúng exec session.
- Preflight thật đạt cả bốn count bằng 0, site enabled; [báo cáo chỉ đọc](site-preflight.json).
- Đã chạy **legacy → react → legacy → react**, mỗi lần start/stop đều kiểm lại idle; [GET-only smoke](switch-smoke.json). HTML legacy trước/sau cùng checksum `9e3032ba30bfc5004f2290c3d771a6e3b2dfee0bbabf8dc7abf3843f2881a6c6`.
- Hiện React build **c3b05f84249fb5fc**, snapshot [metadata](release.json), PID **31812**, port **8600**. [Runtime](runtime.json) và metadata `iot_lab/data/antam-runtime.json` đã cập nhật; phải xác minh PID/port/script lại trước lần dừng sau.
- Trang login thật đã hiện form tài khoản hiện hành: [DOM](production-login-dom.txt), [ảnh](react-8600-login.jpg), [0 lỗi console](production-console-errors.json). Chưa nhập credentials, chưa gửi START. Không biến phiên demo thành phiên thật.

## Chạy và quay lại

[Hướng dẫn chi tiết](../../../../FRONTEND_SWITCH.md). React: `health_portal/run_react.bat`; rollback HTML gia đình: `health_portal/run_legacy.bat`. Mặc định CLI/run.bat vẫn legacy tới nghiệm thu chuyển giao. Server restart yêu cầu đăng nhập lại; dữ liệu thật không bị sửa/xóa, demo RAM không được hứa giữ qua restart.

R14 zoom 200% và R16 HOME thật chưa được chốt trong R17. Không dùng luồng RAM hoặc login_ready=true để khẳng định đã nghiệm thu đăng nhập thật, thiết bị thật hay độ chính xác y tế.

Kiểm tra bàn giao cuối: đã bổ sung SO_EXCLUSIVEADDRUSE trên Windows để từ chối hai server cùng cổng (test loopback đạt). Lượt chạy trong sandbox bị chặn socket WinError 10013; đã chạy lại toàn bộ 37 ca ngoài sandbox với dữ liệu RAM, 36 PASS + 1 SKIP. Đã xác minh duy nhất PID 31812 phục vụ 8600, cổng thử 8604 đóng; dev 5175/8601 giữ nguyên. GET-only cuối xác nhận cùng build/checksum.
