# Chạy React và rollback giao diện gia đình

R17 đã ghép build React vào Python, cùng origin `http://127.0.0.1:8600`. Không cần Vite/proxy khi dùng website thật. Backend/API, tài khoản, cookie `antam_sid`, CSRF và dữ liệu hiện hành giữ cùng hợp đồng. Từ R18, **run.bat/run_react.bat mở React**; mặc định CLI không truyền `--frontend` vẫn legacy để tương thích script cũ. [Hướng dẫn người dùng](HUONG_DAN_SU_DUNG.md).

## Build và kiểm tra trước chuyển

Từ `D:/Project/IOT/health_portal/frontend`, khi không có Vite/test runner đang giữ node_modules:

```powershell
npm ci
npm run lint
npm run test -- --run
npm run build
```

Nếu Windows báo EPERM ở mô-đun `.node`, dừng đúng Vite của dự án trước `npm ci`, sau đó mở lại nếu cần. Không dừng toàn bộ node/python hoặc collector.

Từ gốc `D:/Project/IOT`:

```powershell
& iot_lab/.venv-home/Scripts/python.exe -B health_portal/prepare_frontend.py
& iot_lab/.venv-home/Scripts/python.exe -B health_portal/frontend_switch.py
```

`prepare_frontend.py` chỉ đọc build và sao chép file đã kiểm tra sang `health_portal/frontend/releases/<build_id>`; không đọc DB hoặc .env. Manifest được chép cuối; bản sao thiếu/sai file không thể khởi động. Không đổi tên thư mục đang bị Windows theo dõi. Không ghi đè bản release khác. `dist/` có thể được build lại mà không thay file của release đang phục vụ.

Preflight site dùng tài khoản app, chỉ đọc. Site phải tồn tại và enabled, `active_requests=0`, `owned_leases=0`, `non_idle_leases=0`, `live_outbox=0`. Nếu bị chặn, giữ server cũ và giải quyết/đối soát lượt đo trước. Không xóa request/lease hoặc bật lifecycle để vượt guard. Kiểm tra này là ảnh chụp trạng thái; phải chạy ngay trước dừng/chuyển, tránh bắt đầu lượt mới trong thời gian chuyển.

## Chuyển đúng tiến trình

1. Chạy preflight, thông báo cho người đang dùng để lưu nháp; không bắt đầu đo mới.
2. Xác định PID đang listen 8600: `Get-NetTCPConnection -State Listen -LocalPort 8600`. Đối chiếu command line của PID với Python/server.py thuộc **D:/Project/IOT**, đúng port/mode. Metadata `iot_lab/data/antam-runtime.json` ghi instance hiện hành trong lượt R17; sau lần restart khác phải đối chiếu lại, không dùng PID cũ hoặc PID đã tái sử dụng.
3. Dừng bằng Ctrl+C trong đúng cửa sổ server. Nếu cần Stop-Process, chỉ dùng PID đã đối chiếu đầy đủ ở bước trên. Không đóng collector, firmware/Serial Monitor hoặc backend dev 8601.
4. Mở `health_portal/run_react.bat`, hoặc:

```powershell
& iot_lab/.venv-home/Scripts/python.exe -B health_portal/server.py --port 8600 --frontend react --snapshot --require-idle
```

Lệnh kiểm tra build và idle trước bind. Cổng bận/build lỗi/không xác minh được site sẽ bị từ chối, không tự dừng tiến trình hoặc chuyển ngầm sang HTML. Thông báo console ghi `frontend=react build=<id>`. `/api/bootstrap` chỉ công bố tên frontend/build ID, không đường dẫn hoặc PID.

5. Mở `/login`, đăng nhập tài khoản An Tâm hiện hành, đối chiếu đúng người rồi mở lịch sử/lượt đang lưu. F5 URL sâu phải giữ đúng trang. **Restart server làm mất phiên HTTP trong RAM, cần đăng nhập lại**, không làm mất hồ sơ thật trong Atlas. Demo RAM mất khi server/phiên kết thúc là hành vi dự kiến.

Từ R18, dùng **run.bat** hoặc **run_react.bat** cho React, **run_legacy.bat** cho rollback. Không thay .env/control flag/ACL hoặc tự khởi động collector khi chuyển frontend. Cổng độc quyền trên Windows từ chối server thứ hai, không cho hai process cùng phục vụ 8600.

## Rollback

Chạy preflight và dừng đúng server React như trên, rồi mở **run_legacy.bat**, hoặc:

```powershell
& iot_lab/.venv-home/Scripts/python.exe -B health_portal/server.py --port 8600 --frontend legacy --require-idle
```

Rollback chỉ đổi tệp giao diện sang **public/ gia đình hiện có**: routine, intake, nhật ký, lịch sử, nhắc đo và quản lý dữ liệu vẫn còn. Không khôi phục Signal Lab hoặc schema cũ, không migrate/xóa DB, không nạp firmware. Đăng nhập lại sau restart. Không xóa release React; có thể chuyển lại bằng run_react.bat.

Đã thử thực tế `legacy → react → legacy → react` trên 8600; checksum HTML hai lần legacy trùng nhau. [Minh chứng R17](frontend/docs/evidence/R17/README.md).

## Phục vụ static

- React: chỉ UI route đã chốt có SPA fallback GET. `/api/*` vẫn JSON/status riêng, asset thiếu hoặc route không thuộc allowlist trả 404.
- JS/CSS/font dùng MIME cố định, asset phải có trong manifest và có hash; ETag/304 và immutable cache chỉ áp dụng asset hash. HTML/mark/API không cache.
- Không phục vụ `.env`, source, test controls, manifest riêng, đường dẫn traversal, file ngoài root hoặc file đã bị thay so với release.
- CSP giữ `script-src 'self'; style-src 'self'`, không thêm unsafe-inline/CDN/CORS. Build thiếu không bị che bằng fallback legacy.

## Mốc vận hành thật còn mở

R18 đã kiểm tra tám mục và hai nhánh trên release Python/RAM cùng origin 8604; ở 8600 kiểm tra GET/login/API guard, chưa nhập tài khoản thật hay đo HOME. R16 HOME thật đã được người dùng hoãn; R14 zoom thật vẫn theo dõi riêng. [Biên bản R18](frontend/docs/evidence/R18/README.md) và [backlog](frontend/docs/11_BAN_GIAO_VA_BACKLOG.md) giữ các mốc này trước khi tuyên bố vận hành phần cứng đã đạt.
