# An Tâm React — Theo dõi sức khỏe gia đình

Bản chạy hiện hành 04/12/2026: **055cbca68987185a**, cùng Python/API ở 8600. [Tinh chỉnh trải nghiệm và kết nối](docs/evidence/USABILITY_2026_12_04/README.md): chữ phụ 14px, tổng quan/kết quả gọn hơn, heartbeat collector, chống chạy trùng. Các mốc R17/R18 bên dưới được giữ như lịch sử nghiệm thu.

Thư mục: `D:/Project/IOT/health_portal/frontend/`. **Kế hoạch v2**, bản bàn giao React cập nhật 03/12/2026 theo tám nhóm chức năng gia đình.

Xây bằng React JS + Vite + Tailwind, tham khảo cách tổ chức giao diện INIFINITY và giữ API Python, Atlas, collector, ESP32 hiện hành. Sản phẩm là công cụ theo dõi tại gia, không phải bác sĩ hoặc ứng dụng chẩn đoán.

## Bắt đầu

1. [Hướng dẫn bắt đầu](docs/00_BAT_DAU.md), [phạm vi](docs/01_PHAM_VI.md).
2. [Phân tích INIFINITY](docs/02_THAM_KHAO_INFINITY.md), [thiết kế](DESIGN.md).
3. [Kiến trúc/dev fixture](docs/03_KIEN_TRUC.md), [API hiện có](docs/04_HOP_DONG_API.md).
4. [Lịch tám chặng](docs/05_LICH_TRIEN_KHAI.md), [tracker 20 nhiệm vụ](docs/06_THEO_DOI.md).
5. [Mỗi nhiệm vụ một file](docs/tasks/README.md), [làm theo từng bước](docs/steps/README.md).
6. [Kiểm thử/nghiệm thu](docs/07_KIEM_THU_VA_NGHIEM_THU.md), [chuyển đổi/rollback](docs/08_CHUYEN_DOI_VA_ROLLBACK.md), [quyết định/rủi ro](docs/09_RUI_RO_VA_QUYET_DINH.md).

Thứ tự chính: **R01 → R02 → R03 → R04 → R05 → R06 → R07 → R08 → R09 → R10 → R11 → R12 → R13 → R19 → R20 → R14 → R15 → R16 → R17 → R18**. Mã cũ được giữ để không gãy tham chiếu; R19/R20 là nhiệm vụ bổ sung, không phải làm sau bàn giao.

## Những chức năng phải chuyển đầy đủ

- Thẻ thành viên đầu tổng quan và dải Đang theo dõi.
- Đo định kỳ không cần bảng hỏi; ghi nhận tình trạng là nhánh riêng.
- Màn hình đo tập trung, kết quả gọn và waveform mở khi cần.
- Nhật ký sau đo, lịch sử cả thành viên, lọc ngày/5 phiên mỗi trang/trend có khoảng thiếu dữ liệu.
- Lịch nhắc theo từng người, chỉ khi mở web, có hoãn/tắt.
- Hiểu kết quả; quyền thực tế theo site, xuất JSON, request xóa/admin phê duyệt và trạng thái xử lý.

## Trạng thái và chạy môi trường dev (từ R04)

- **Chặng 1 (`R01–R03`)**: **DONE** ([tracker](docs/06_THEO_DOI.md)).
- **Chặng 2 (`R04`)**: **DONE** ([nhiệm vụ R04](docs/tasks/R04_KHOI_TAO_REACT_TAILWIND.md), [minh chứng](docs/evidence/R04/README.md)). Đã khởi tạo React 19 (JSX) + Vite 8 + Tailwind CSS v4 (`@tailwindcss/vite`), Router 7, TanStack Query 5, ESLint 10 và Vitest 5 (lockfile `package-lock.json`, `engines`: Node `>=22.0.0`, npm `>=10.0.0`).
- Các module R05–R13/R19/R20 và tối ưu R15 đã hoàn thành; R14 còn zoom thật, R16 còn HOME thật, R17/R18 giữ REVIEW vận hành. Bản build React đã phục vụ tại `http://127.0.0.1:8600`; xem [tracker hiện hành](docs/06_THEO_DOI.md). Không đổi Atlas schema, MQTT/firmware hoặc tự bật lifecycle.

### Khởi động môi trường dev cách ly (`5175 → 8601`)

Mở hai terminal riêng; chỉ dùng dữ liệu minh họa trong RAM và cookie `antam_dev_sid` (không ghi đè `antam_sid` của cổng `8600`):

1. Backend fixture RAM (`127.0.0.1:8601`, `demo_only=True`, chặn `/api/login` thật và chặn kết nối Atlas/MQTT):

   ```powershell
   & "D:\Project\IOT\iot_lab\.venv-home\Scripts\python.exe" -B "D:\Project\IOT\health_portal\dev_fixture.py" --port 8601
   ```

2. Frontend React + Vite (`127.0.0.1:5175`, `strictPort: true`, `cors: false`, `/api` proxy tới `http://127.0.0.1:8601` và chỉ rewrite `Origin` đúng từ `http://127.0.0.1:5175`):

   ```powershell
   Set-Location "D:\Project\IOT\health_portal\frontend"
   npm ci
   npm run dev
   ```

### Lệnh kiểm tra kỹ thuật

```powershell
Set-Location "D:\Project\IOT\health_portal\frontend"
npm run lint
npm run test -- --run
npm run build
& "D:\Project\IOT\iot_lab\.venv-home\Scripts\python.exe" -B -m unittest discover -s "D:\Project\IOT\health_portal" -p "test_*.py" -v
```

Tài liệu nền giữ trong [docs/10_CAP_NHAT_PHAM_VI_GIA_DINH.md](docs/10_CAP_NHAT_PHAM_VI_GIA_DINH.md) và [mục lục](docs/00_BAT_DAU.md). React/API cùng origin `127.0.0.1:8600`; dev `5175→8601` vẫn RAM. [Hướng dẫn bàn giao](../HUONG_DAN_SU_DUNG.md) và [các mốc còn mở](docs/11_BAN_GIAO_VA_BACKLOG.md).

## Thiết kế INFINITY đã được duyệt (03/12/2026)

React dùng thiết kế INFINITY v3 và Roboto Slab. [Thiết kế hiện hành](DESIGN.md) · [Ảnh bản duyệt](docs/evidence/INFINITY_REVIEW/README.md). Các module nghiệp vụ đã nối API; môi trường dev mặc định vẫn là demo RAM. Bản build thật phục vụ bằng Python 8600, trạng thái nghiệm thu theo [tracker](docs/06_THEO_DOI.md).

## R20 — Dữ liệu & quyền

Đã nối trang Hiểu kết quả, xuất JSON sau xác nhận đúng hồ sơ, gửi yêu cầu xóa và phê duyệt admin/trạng thái công việc. Xem [minh chứng và giới hạn](docs/evidence/R20/README.md). Không bật bộ xử lý vòng đời hoặc xóa dữ liệu thật khi triển khai frontend.

## R14 — Responsive và truy cập

Đã triển khai focus modal/drawer, bàn phím biểu đồ, lịch sử dạng thẻ mobile và sửa overflow. [32 ảnh/viewport và checklist](docs/evidence/R14/README.md); 71/71 test, lint/build đạt. R14 giữ REVIEW do chưa xác minh browser zoom 200% thật trong IAB.

## R15 — Hiệu năng và phiên

Đã tách mã theo route, giảm entry JS 27,3%, tối ưu xử lý trend/curve, bỏ query thừa, giới hạn cache waveform và passive session peek; giữ bản nháp nhật ký khi có bản cập nhật mới. [Số đo và giới hạn](docs/evidence/R15/performance.md). Không suy latency Atlas/ESP32 từ benchmark loopback.

## R16 — Hồi quy và E2E

[Kết quả và giới hạn](docs/evidence/R16/README.md): **phần mềm hoàn tất**, React 83/83, API E2E RAM 13/13, portal 24/24, DATA-06 236/236. [IAB](docs/evidence/R16/iab-review.md) đã kiểm tra các ca còn thiếu và sửa lỗi phát hiện được. [Chạy lại](tests/e2e/README.md). R16 giữ REVIEW riêng cho HOME thật người dùng đã hoãn; không tự chuyển production.

## R17 — Build Python và rollback

[Minh chứng R17](docs/evidence/R17/README.md) · [Cách chạy](../FRONTEND_SWITCH.md). Đã kiểm tra URL sâu/F5, CSP, cookie/API và legacy→React→legacy→React trên snapshot R17 c3b05f84249fb5fc; snapshot này vẫn được giữ. R18 thay bản chạy bằng release mới bên dưới.

## R18 — Bản bàn giao hiện hành

Release **dc2acf2fb62d6238** tại [8600](http://127.0.0.1:8600/login). **run.bat/run_react.bat mở React**, `run_legacy.bat` rollback HTML gia đình; CLI không truyền frontend vẫn legacy. [Hướng dẫn dùng](../HUONG_DAN_SU_DUNG.md) · [Biên bản và log](docs/evidence/R18/README.md) · [Backlog](docs/11_BAN_GIAO_VA_BACKLOG.md).

Tám mục/hai nhánh đã kiểm tra IAB trên build Python RAM; tải JSON về máy đã parse/đối chiếu scope. Lint/build PASS, 83/83 React, 13/13 HTTP API RAM, 37 PASS + 1 SKIP portal/static. Phần mềm/tài liệu hoàn tất; REVIEW còn đăng nhập/HOME thật và zoom 200% thật.

### Nghiệm thu build Python bằng RAM, không dùng Vite

Từ gốc dự án, sau build:

```powershell
& iot_lab/.venv-home/Scripts/python.exe -B health_portal/dev_fixture.py --port 8604 --cookie-name antam_r18_sid --frontend react --dist-dir health_portal/frontend/dist
```

Mở `http://127.0.0.1:8604/login`, chọn minh họa. Không đăng nhập Atlas/tài khoản thật tại fixture. Dừng terminal đó bằng Ctrl+C; dữ liệu RAM biến mất. Đừng rebuild dist khi fixture đang phục vụ dist; dừng fixture trước hoặc dùng đường dẫn release đã snapshot. Dev `5175→8601` là lựa chọn riêng, không phải bằng chứng bản build Python.

## Làm gọn chú thích (04/12/2026)

Release `b73aeb2d3ee637a8` đang phục vụ cổng 8600. Bỏ chú thích API, phiên bản và thông tin lặp trên Thành viên/khung chung; rút gọn lịch nhắc, lịch sử, nhật ký và lần theo dõi. [Ảnh và kiểm tra](docs/evidence/UI_COPY_2026_12_04/README.md).
