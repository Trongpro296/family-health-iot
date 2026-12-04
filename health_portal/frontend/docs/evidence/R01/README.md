# Minh chứng R01 — Kiểm kê baseline gia đình đang chạy

Nguồn/mốc git: `25787c0` (HTML/JS baseline trong `health_portal/public/` và backend `health_portal/` + `iot_lab/`); ngày kiểm tra UTC+7: **02–03/12/2026**; fixture: server RAM cô lập `127.0.0.1:8609` (`ANTAM_ENV_FILE` trống, cookie riêng `antam_r01_demo_sid`) và các suite test RAM/mongomock.

## 1. Mục tiêu kiểm tra và kết quả mong đợi

- Đối chiếu hành vi thực tế của website gia đình HTML/JS v1 và API Python hiện hành, lập ma trận parity đầy đủ 8 nhóm chức năng cho kế hoạch React v2.
- Chạy lại toàn bộ các kiểm thử baseline hiện có (không sao chép số cũ từ báo cáo HTML v1, và không coi đó là kết quả nghiệm thu React).
- Đo số API call và thời gian tải 3 lượt trên môi trường minh họa cô lập, kèm ảnh chụp desktop và 390px.

## 2. Thao tác / lệnh chính xác đã thực hiện

- Kiểm tra cú pháp và behavioral suite frontend HTML/JS:
  - `node --check "d:\Project\IOT\health_portal\public\app.js"`
  - `node "d:\Project\IOT\health_portal\test_frontend.cjs"`
- Kiểm thử tích hợp HTTP portal & initializer trên RAM/mongomock:
  - Từ `d:\Project\IOT\health_portal`: `..\iot_lab\.venv-home\Scripts\python.exe -B -m unittest discover -s . -p "test_*.py" -v`
- Kiểm thử quy tắc 2 bảng hỏi:
  - Từ `d:\Project\IOT\iot_lab`: `.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p "test_questionnaire_rules.py" -v`
- Hồi quy nền tảng backend & thu nhận dữ liệu (`DATA-06`):
  - Từ `d:\Project\IOT\iot_lab`: `.\.venv-home\Scripts\python.exe -B "d:\Project\IOT\iot_lab\tests\run_data06_regression.py"`
- Đo 3 lượt API call & thời gian tải qua loopback HTTP trên server RAM cô lập `127.0.0.1:8609` (đã dừng server tạm ngay sau khi đo, không ảnh hưởng cổng `8600` hay cookie `antam_sid`).
- Thử mở trình duyệt Chrome DevTools qua subagent `browser` để đi qua 8 màn hình demo và chụp ảnh `1440×900` / `390×844`.

## 3. Kết quả thực tế

| Hạng mục kiểm tra | Môi trường / fixture | Kết quả thực tế | Ghi chú |
|---|---|---|---|
| `node --check app.js` | Node v24.16.0 | **PASS** (exit `0`) | Kiểm tra cú pháp JS baseline |
| `node test_frontend.cjs` | Node VM + mock DOM/API | **PASS** (exit `0`) | Routine retry, reminder UTC+7/snooze, history date/gap/5-per-page, waveform, isolation |
| `unittest discover -s health_portal -p "test_*.py"` | Loopback HTTP + `mongomock` RAM | **23/23 PASS** (`31,393 s`, exit `0`) | Gồm 16 ca `test_server.py` + 7 ca `test_initialize.py` |
| `unittest discover -s iot_lab/tests -p "test_questionnaire_rules.py"` | `mongomock` RAM | **5/5 PASS** (`3,185 s`, exit `0`) | Branch pruning, unknown state, out-of-scope, strict submit |
| `iot_lab/tests/run_data06_regression.py` | `mongomock` + AMQTT loopback | **236/236 PASS** (`91,659 s`, exit `0`) | Kết quả chạy mới cho baseline Python hiện hành (không phải test React) |
| Đo 3 lượt tải & toàn bộ 8 luồng API | Server RAM cô lập `127.0.0.1:8609` | **3/3 lượt PASS** (tất cả `200`, trừ `/api/session` trước login `401`) | Landing 6 req (`14,41 / 52,55 / 171,47 ms`); mở demo 5 API (`1.162,59 / 1.217,65 / 1.374,26 ms`) — chi tiết ở [baseline.md](baseline.md) |
| Kiểm tra trực quan desktop/390px | Trình duyệt tích hợp, fixture RAM 8609 | **ĐÃ THỰC HIỆN** ngày 03/12/2026 | 26 ảnh, 24 số đo chiều rộng DOM; [minh chứng và giới hạn](visual-review.md) |

## 4. Phân biệt loại kiểm chứng

- **Tự động (Node / Python `unittest` / loopback + `mongomock`)**: toàn bộ 5 lệnh kiểm thử phần mềm ở mục 3 đã chạy mới và đạt.
- **Mô phỏng HTTP loopback**: toàn bộ 3 lượt đo thời gian & payload trên server demo RAM `8609` (dùng `DemoDeviceSimulator` và `preview_api()`).
- **Trình duyệt trực quan (desktop & 390px)**: bổ sung ngày 03/12 qua trình duyệt tích hợp, xem [visual-review.md](visual-review.md). Lần thử Chrome trước đó không thành công; không cần bật remote debugging để hoàn tất ảnh baseline.
- **ESP32 thật**: không chạy ở R01 (theo [Bước 01](../../steps/BUOC_01_KHAO_SAT_VA_THIET_KE.md), R01 chỉ dùng bản minh họa làm mốc).

## 5. Kết luận cập nhật ngày 03/12/2026

**R01 = DONE** sau khi bổ sung [minh chứng trực quan](visual-review.md), ảnh desktop/390px và số đo reload đến nút hiển thị ba lượt.
Số đo công cụ này không phải Navigation Timing/FCP/LCP; giới hạn và việc đo Web Vitals ở R15 được ghi rõ trong minh chứng.
Các kiểm thử ở mục 3 là kết quả baseline đã chạy trước lượt bổ sung ảnh, không phải test React mới.

Tiếp theo: **R02 — Thiết kế React/Tailwind cho gia đình**, rồi R03 trước khi khởi tạo ứng dụng ở R04.
