# Trình bày phiên, đồ thị và độ trễ An Tâm — 02/12/2026

## Trình bày và tín hiệu

- Giữ hướng Apple/Apple Health của An Tâm, tham chiếu awesome-design-md.
  Hàng phiên mới có vùng nhận diện, ba cột chỉ số/đơn vị, trạng thái thiếu chỉ
  số cụ thể và dấu Đang xem. CSS có bố cục ba cột đọc trên màn hình nhỏ.
- Mặc định đồ thị PPG đã detrend, bandpass Butterworth bậc 3, 0.5–3.5Hz,
  cùng hàm plot_curve dùng bởi window_ppg trước đây. Nút ADC gốc giữ dữ liệu
  nguyên và thanh xem từng mẫu. Chọn đoạn đánh giá/toàn phiên; nhiệt độ không lọc.
- Lý do đồ thị trước trông phẳng: DC RED/IR lớn và bước nhảy đầu phiên kéo
  thang trục Y, trong khi dao động mạch nhỏ. Không thêm sóng hoặc thay raw.
- plot_curve trả rỗng khi nonfinite/ngoài miền ADC, không lọc qua lỗi ADC.
  Không tính lại các kết quả đã lưu. Fingerprint mã thuật toán của các kết quả
  mới có thể đổi do tách hàm dùng chung, không đổi tiêu chuẩn nhận chỉ số.

## Đăng nhập và đọc lịch sử

- Route HTTP đã đi qua HealthAPI.call không gọi lại api.peek trước cùng một
  validation. HealthAPI vẫn resolve session/role; mutation vẫn giữ transaction
  và parent/consent guards. Logout/demo vẫn validate context; session.get peek.
- Không cache quyền giữa các request, không bỏ scrypt, giảm TTL hay mở quyền.
  Test session bị revoke đọc /api/patients vẫn trả 401.
- Khởi động server làm ấm kết nối app DB trong nền; không provision/migrate.
  UI chuyển vào app sau login thành công rồi tải danh sách, có trạng thái đang
  đăng nhập/đang tải. Header Server-Timing có thời gian backend cho lần đo sau.
- list_results gom query request/assignment/raw theo toàn bộ danh sách, giữ
  kiểm tra digest/input manifest/TTL từng result; không cache raw qua request.
- Component đọc Atlas thật, cùng 7 kết quả và credential app:
  trước **896/848ms**, sau **324/249ms**, hai lần mỗi bản. Đây là thời gian đọc
  lịch sử, không phải thời gian login hoặc trang đầy đủ. Không biết password
  người dùng để tự benchmark đăng nhập thật, chưa khẳng định % tăng login.

## Collector và ACK

- Log cũ cho thấy save_raw thường 80–95ms, callback tổng thường 500–900ms.
  Paho publish ACK mới chỉ xếp hàng trong callback; callback cũ còn projection
  và note_raw nên giữ vòng mạng lâu trước khi gửi được ACK ra socket.
- HOME defer hậu xử lý sang raw-maintenance thread. Callback chỉ validate,
  save_raw với WriteConcern(w=1,j=True), queue ACK, MQTT ack và return.
- projected=False là queue bền vững. Worker note_raw theo session trước khi
  project_pending đánh dấu projected, giới hạn projection đúng tập session vừa
  đối soát. Lỗi DB trước note/project để queue nguyên; restart tự retry.
- Legacy giữ callback cũ. Không ACK trước lưu, không đổi raw, giảm durability
  hoặc bỏ kiểm tra tombstone. Log mới có ack_queued_ms và collector_ms.
- Chưa có phiên đo thật mới sau restart để đo thời gian upload end-to-end;
  số liệu log cũ chỉ dùng xác định điểm nghẽn, không giả làm benchmark sau sửa.

## Kiểm chứng và vận hành

- Hồi quy DATA-06 cuối: **236/236 PASS** (thêm 2 ca collector).
- Portal: **12/12 PASS**, gồm waveform, quyền site, raw thiếu và revoke session.
- Node syntax + behavioral frontend + git diff --check PASS.
- Browser IAB: fixture RAM cô lập ba phiên partial/quality_failed/usable,
  kiểm tra desktop hàng mới, đồ thị có dao động AC và đổi về ADC gốc; viewport
  390px đồ thị xếp một cột, đã reset viewport và đóng tab test. Fixture tự đóng
  sau 180s; không coi thông báo mất kết nối của fixture hết hạn là lỗi production.
- Kiểm tra trên Atlas thật có 1500 raw và 1500 điểm filtered, không ghi lại raw.
- Không có request active trước áp dụng (0). Đã restart worker/server production
  riêng của An Tâm. MQTT kết nối, log startup không thấy lỗi. Cần đăng nhập lại.
- Không sửa/nạp firmware. Ctrl+F5, xem phiên cũ rồi đo một lượt mới để đối chiếu
  log ACK/upload, login Server-Timing và trải nghiệm thực tế.

Log/benchmark ignored: antam-performance-before.json, antam-performance-after.json,
antam-collector-before-performance.log, antam-perf-full-regression.log,
antam-perf-portal-tests.log trong iot_lab/data.
