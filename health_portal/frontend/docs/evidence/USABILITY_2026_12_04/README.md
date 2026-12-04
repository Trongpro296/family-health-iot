# Cải thiện trải nghiệm gia đình — 04/12/2026

Thực hiện toàn bộ bảy điểm người dùng đã duyệt và giảm chữ phụ. Giữ INFINITY v3, Roboto Slab, cookie/CSRF, quy tắc chất lượng và dữ liệu đo. Release **055cbca68987185a**, 18 asset, đã chạy ở Python **8600**. [Kết nối thật](live-connection.json) · [Runtime tại thời điểm bàn giao](runtime.json).

## Thay đổi

| Điểm duyệt | Đã thực hiện |
|---|---|
| Phân biệt kết nối | Thanh Website/Bộ kết nối/ESP32; heartbeat HOME local 3s, quá 15s không khẳng định online. Phân biệt MQTT chưa nối, không nhận heartbeat và lỗi website. Chỉ dẫn kiểm tra run.bat/run_collector.bat. |
| Trạng thái rỗng | Chưa đặt lịch không bịa 20:00; chưa có kết quả không mở chi tiết, có nút Đo lần đầu. Không hiển thị thẻ số rỗng trên tổng quan. |
| Thông báo cũ | Bỏ toast tạo request vốn trùng màn tiến trình; thông báo thao tác khác tự hết sau 6s. Cảnh báo lỗi/chờ hủy trong coach vẫn giữ đến xác nhận. |
| Chữ quá nhỏ | Chữ phụ 14px, điều khiển nhập 16px, kết quả 36px. Giữ font và màu sắc, focus/44px và reduced motion. |
| Tổng quan dài | Bỏ bốn thẻ đếm/API/cache; giữ chọn người → lượt đang mở → kết quả gần nhất. Xu hướng thu gọn khi chưa cần. Bỏ dòng tên/mã lặp dưới H1. |
| Kết quả hẹp | Khi có kết quả, khối chính toàn chiều ngang, ba chỉ số một hàng desktop/một cột mobile; danh sách lượt cũ thu gọn phía dưới. |
| Thuật ngữ/chữ phụ | Nút đo rời, Kiểm tra kết nối, Tín hiệu gốc; cấu hình giao thức/khóa/raw trong phần chi tiết. Bỏ giải thích lặp về API/firmware/TTL, giữ cảnh báo số thiếu, SpO₂ chưa hiệu chuẩn, nhiệt bề mặt, xác nhận đúng hồ sơ và quyền xóa. |

Trong kiểm tra double-click, đã củng cố chốt request đã commit: không cấp operation ID mới hoặc tạo START khác trước khi request đó kết thúc. Khi reload sau commit lỗi, bấm lại chỉ đồng bộ trạng thái. Không đổi chuẩn nhận dữ liệu hoặc thuật toán tính số.

## Kết nối và chạy trùng collector

- `iot_lab/connection_health.py` ghi file `iot_lab/data/antam-worker-health.json` (đã gitignore), không chứa hồ sơ/password/raw. Ghi tạm rồi replace; thiếu/hỏng/sai site/timestamp tương lai được báo chưa rõ. API không trả PID/path/site ID từ file.
- `GET /api/connection` cần phiên hợp lệ, dùng auth.peek nên không kéo dài phiên; demo trả trạng thái minh họa, không đọc file worker thật. API no-store/CSRF/cookie/CSP giữ nguyên.
- Poll 5s chỉ khi đang mở overview/devices/tracking, không poll nền khi tab bị ẩn; cùng key cache thiết bị và AbortSignal, không tự QUERY hoặc START. Readiness ESP32 dựa phản hồi gần nhất, không suy ra từ MQTT.
- Phát hiện hai collector cũ cùng cấu hình. Sau preflight idle bốn count bằng 0, đã dừng đúng PID đã đối chiếu và mở lại **một** worker. Khóa OS giữ suốt đời worker ngăn mở collector thứ hai; đã thử thực tế nhận thông báo từ chối trước khi nối broker.
- Kiểm tra thật: website 200, collector/MQTT online, esp32-01 QUERY responded. **Không gửi START**. Không đổi .env, firmware, ACL, schema hoặc lifecycle.

## Kiểm chứng

| Lớp | Kết quả |
|---|---|
| ESLint | PASS |
| React/Vitest | **18 file, 87/87 PASS**, 7,32s · [log](react-tests.log) |
| Build | PASS, 588ms; JS entry 375 kB · [log](build.log) |
| Portal/heartbeat/static | **41 ca: 40 PASS + 1 SKIP**, 42,786s · [log](portal-tests.log) |
| Collector/profile | **9/9 PASS**, 3,161s · [log](collector-tests.log) |
| HTTP E2E RAM | **13/13 PASS**, 20,299s · [log](api-e2e.log) |
| IAB | Desktop và viewport thật 390×844; đủ luồng chọn người/định kỳ/bấm đúp/hoàn tất/kết quả/đăng xuất. [DOM từng bước](browser-steps.json), [0 lỗi console](console-errors.json). |

Ca SKIP do Windows không cho tạo symlink test. Bốn ca React mới kiểm tra không bịa trạng thái collector/ESP32, phân biệt website mất mạng và MQTT chưa nối, hủy query khi unmount, không bịa giờ nhắc/nút kết quả rỗng. Backend thêm freshness/site/JSON, auth/demo isolation và khóa worker thứ hai. Các test đổi nhãn vẫn giữ assertion probe command mới, không tự START, chống đo trùng và giữ đúng người.

Ảnh bản cuối: [Tổng quan desktop](overview-desktop.jpg) · [Kết quả desktop](result-desktop.jpg) · [Kết quả mobile](result-mobile.jpg). Mobile `innerWidth=390`, `scrollWidth=clientWidth=375`; chữ p hiển thị 14px, ba thẻ một cột. Đã reset viewport sau thử. [Số đo](mobile-layout.json) thuộc lần kiểm tra layout trước tinh chỉnh thanh kết nối; DOM/ảnh final-mobile-390 xác nhận bản cuối cùng chiều rộng đó.

Test browser dùng fixture RAM 8604/cookie antam_usability_sid; đã logout/đóng tab và dừng fixture. Không dùng hồ sơ thật để tạo/sửa/xóa thử. Các giới hạn HOME thật/zoom 200% trong R18 không được chốt thay bằng lần mô phỏng này. Snapshot cũ vẫn giữ để rollback; phiên đăng nhập web cần mở lại sau restart.
