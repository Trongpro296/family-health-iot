# R15 — Số đo hiệu năng trước/sau

Ngày 03/12/2026. Loopback trên cùng máy, cùng fixture RAM 8601. Bản trước R15 giữ ở `.build/r15-before`, preview 5176; bản sau trong `dist`, preview 5177. Không dùng server 8600.

Ghi chú 04/12/2026: snapshot tạm `.build/r15-before` đã được dọn sau khi chốt số đo. Các bảng/log/JSON dưới đây vẫn giữ nguyên; muốn chạy lại A/B cần dựng lại bản trước, không dùng build hiện hành để giả lập số đo cũ.

## HTTP tuần tự: ba lượt, không phải render

`tests/benchmark_http.py` tải HTML, CSS, entry JS, favicon và font khai báo trong CSS, sau đó bootstrap/session chưa đăng nhập. Không tính dynamic chunks chưa mở. Không gửi PHI vào artifact; chỉ lưu đường dẫn synthetic, status, số byte và thời gian.

| Kịch bản | Request | Byte chưa nén | Lượt 1 / 2 / 3 (ms) | Trung vị (ms) |
|---|---:|---:|---|---:|
| legacy_same_fixture | 6 | 153647 | 100.46 / 62.01 / 76.61 | 76.61 |
| react_before | 7 | 814001 | 61.2 / 10.53 / 50.73 | 50.73 |
| react_after | 7 | 673834 | 61.76 / 77.84 / 36.75 | 61.76 |
| demo_legacy_overview | 5 | — | 714.54 / 748.1 / 702.54 | 714.54 |
| demo_react_overview | 4 | — | 709.87 / 731.68 / 745.48 | 731.68 |

Legacy được đo lại đúng giao thức R01 trên cùng fixture, payload 153.647 byte bằng baseline R01. Số đo R01 lưu trước đây 14,41 / 52,55 / 171,47ms chỉ là tham khảo lịch sử, không dùng như phép A/B cùng thời điểm. React còn lớn hơn legacy do runtime và font local 251.880 byte; không tuyên bố migration nhẹ hơn HTML/JS cũ.

Before/after React đều 7 request cho probe khởi đầu, byte giảm 814.001 → 673.834 (~17,2%). Timing loopback dao động mạnh; bản sau có trung vị HTTP cao hơn ở lượt chốt này. Không kết luận giảm độ trễ từ ba số đó; kết quả chắc chắn là giảm payload và giảm tải mã ban đầu.

## Bundle

| Chỉ số | Trước R15 | Sau R15 |
|---|---:|---:|
| Entry JS chưa nén | 512,711 B | 372,544 B |
| Gzip mức 9 cùng Python | 150,339 B | 115,616 B |

Entry giảm khoảng 27,3%. Gzip do Vite báo dùng phép nén khác: trước 152,30kB, sau 117,14kB; không trộn hai cách đo. Tổng JS mọi trang không giảm tương ứng: mã đã chuyển sang chunks tải khi dùng. Không có chunk >500kB, không tăng ngưỡng cảnh báo. Danh sách chunks và byte nằm trong [http.json](http.json).

## CPU thuần, ba lượt cùng script

Script `node tests/benchmark_charts.mjs <output>`: 500 kết quả có 450 điểm đạt, 1500 mẫu IR/RED mỗi kênh. Đo tính series/path, không gồm layout DOM/SVG hoặc GPU. Trước/sau khác ở việc tái sử dụng Intl formatter; memo có test riêng.

| Phép đo | Trước (ms) | Sau (ms) |
|---|---|---|
| Xu hướng 500 phiên | 66.84 / 50.78 / 48.77 | 3.73 / 1.89 / 1.84 |
| Series/path IR/RED 1500 mẫu | 11.61 / 13.05 / 2.10 | 3.73 / 2.11 / 1.69 |

Giữ nguyên UTC+7, thứ tự/revision, điểm ngắt và chất lượng. Với cursor waveform, test thay 20 mẫu và số lần computeSignalSeries không tăng; đổi chế độ/toàn phiên vẫn tính lại đúng.

## Giao diện trình duyệt

[ui-ready.json](ui-ready.json): reload → tab xu hướng có dữ liệu, tính bằng thời gian công cụ; có cache trình duyệt, RPC và overhead automation. Trước: 208 / 195 / 177ms; sau: 211 / 194 / 170ms. Trung vị 195 / 194ms gần như ngang nhau. Không phải Navigation Timing, FCP hay LCP. Tám trang build đã kiểm tra tải chunk, mở waveform, chọn mẫu, giữ ghi chú khi refetch.

## Request/cache/timer

- Trang Members không tìm kiếm: bootstrap + session + family = 3 GET trong test; không patients.list/history/questionnaire/raw. Submit tìm kiếm mới gọi patients.list.
- Tổng quan sau mở demo: 4 API (demo + family + devices + history của người đang chọn); baseline legacy 5 API với questionnaire và patients.list. Giao thức hai giao diện có khác biệt; không so request như thể chức năng hoàn toàn giống nhau.
- Lọc ngày/trang history dùng cùng metadata cache, không tải raw. Waveform đóng mặc định 0 request; lần mở đầu 1; đóng/mở lại trong 60s vẫn 1; cache già 61s mở lại thành 2; inactive 120s bị GC. Đổi thành viên/đăng xuất xóa scope theo session/site/member.
- Poll đo/probe ~3s chỉ khi hoạt động, có khóa chống overlap. Session peek 30s không overlap, reminder 60s chỉ tick RAM. Idle 401 dọn CSRF/cache và dừng poll; không tự reconnect-refetch toàn bộ dữ liệu.

## Tách lớp chậm để tránh kết luận sai

- Khởi tạo demo/login: API demo chủ yếu nằm ở scrypt và seed mongomock; file HTTP ghi riêng thời gian POST /api/demo. Không đổi hàm băm, chính sách mật khẩu hoặc xác thực để giảm benchmark. Login thật tắt ở fixture, chưa đo Atlas.
- API khác: đo trực tiếp loopback; không đại diện DB cloud.
- Render: chỉ có CPU thuần và thời gian UI quan sát qua công cụ; chưa có số paint trình duyệt.
- Upload/ACK ESP32: chưa đo trong R15. Không kết luận việc gửi gói lên MongoDB đã nhanh hơn, không đổi collector.
- R16/R18 cần đo trên hệ thống thật trước khi đặt ngân sách latency DB/upload/ACK.

## Tái lập

```powershell
node tests/benchmark_charts.mjs docs/evidence/R15/cpu-after.json
& ../../iot_lab/.venv-home/Scripts/python.exe -B tests/benchmark_http.py --output docs/evidence/R15/http.json
npm run test -- --run
npm run lint
npm run build
```

Chạy HTTP benchmark sau khi build hoàn tất, không chạy cùng build/test CPU. Cần preview loopback tạm 5176 (snapshot trước) và 5177 (sau), fixture 8601; snapshot không thay thế được bằng dev Vite để so dung lượng. Cookie được tạo và logout trong RAM, không in token/CSRF. Socket sandbox bị chặn thì chạy với quyền loopback phù hợp; không tắt kiểm tra Origin/CSRF.

Kiểm tra cuối: 15 file / 77 test React PASS; portal 24/24 PASS; lint/build PASS. [Tổng hợp triển khai](README.md).
