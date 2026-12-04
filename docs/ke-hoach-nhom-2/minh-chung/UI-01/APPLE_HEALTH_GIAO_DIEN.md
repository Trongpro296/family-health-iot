# Đổi giao diện theo hướng Apple Health

## Điều chỉnh sau phản hồi còn giống giao diện cũ

Người dùng nhận xét bản đầu vẫn có dáng Signal Lab cũ. Đã thay cấu trúc:

- Bỏ workspace bar lớn; appbar Sức khỏe với tên dự án Signal Lab nhỏ bên dưới,
  tiêu đề Tóm tắt và ngày cập nhật. Có liên kết thật giữa trang đo và hồ sơ.
- Trang đo căn giữa, sidebar kỹ thuật mặc định thu gọn, tùy chọn phân tích vào
  expander; hai thẻ nhịp/SpO₂ cùng hàng, nhiệt độ thành nhóm rộng phía dưới.
- Trang hồ sơ chuyển thao tác tạo/kết thúc ra vùng chính; tài khoản/đăng xuất
  vào expander, không còn sidebar tiếp nhận thường trực.
- Đưa thông số thuật toán chi tiết vào phần biểu đồ/chi tiết; cảnh báo chất lượng,
  nguồn minh họa và giới hạn chỉ số vẫn hiện rõ.
- Đã reload trực tiếp tab đang chạy: thấy heading Tóm tắt, thẻ hai cột và appbar
  mới; trang hồ sơ cũng đã quan sát ở màn hình hẹp. Dashboard AppTest và 11
  reception AppTest PASS sau thay đổi. Các giới hạn kiểm thử phía dưới vẫn áp dụng.

**01/12/2026 — người dùng chọn Apple Health thay Mercury.**

Áp dụng skill awesome-design-md, reference Apple và điều chỉnh cho ứng dụng
sức khỏe: nền xám sáng, sidebar sáng, thẻ trắng, chữ/số rõ, nút xanh và màu nhận
diện từng nhóm chỉ số. Cả `web.py` (8501) và `reception.py` (8502) dùng chung
`iot_lab/health_theme.css`; chi tiết ở `iot_lab/DESIGN.md`.

## Phạm vi đã đổi

- Dashboard: header Tóm tắt sức khỏe, thanh tab, thẻ nhịp/SpO₂/nhiệt độ,
  lịch đo, thông báo, trạng thái trống, biểu mẫu, bảng dữ liệu và expander.
- Reception: đăng nhập, sidebar, tìm/chọn hồ sơ, form tạo/sửa, vùng xác nhận.
- Theme native Streamlit đồng bộ xanh #0066cc, nền #f2f2f7, chữ #1d1d1f.
- Dùng icon tim nét riêng của Signal Lab; không gắn logo Apple hoặc tải font riêng.

Không thay thuật toán PPG, raw, MQTT, database, firmware, control flags hay
quyền truy cập. Không thêm số đo/biểu đồ giả cho mục đích trang trí. Cảnh báo
thiếu dữ liệu, chất lượng, ước tính và nguồn minh họa vẫn hiển thị.

## Kiểm tra

- Dashboard AppTest: PASS, đủ ba thẻ, bốn tab, nhãn minh họa và giới hạn chỉ số.
- Reception: 11 AppTest kiểm tra đăng nhập, hồ sơ, consent, stale version,
  đổi người, logout/idle, scope, lỗi lưu và bản minh họa.
- Extended UI: kiểm tra nguồn/thiết bị/phiên, trạng thái rỗng, lịch đo, form
  ngưỡng, thông báo và lưu trạng thái bằng storage giả; không ghi production.
- Trình duyệt thực: dashboard 1280×840, reception 1105×840; cả hai đã xem ở
  390×844. Không tràn ngang ở breakpoint 390px. Các tab trên điện thoại và form
  tạo hồ sơ đã được quan sát; đã trả viewport về mặc định.
- Đây chưa phải audit WCAG toàn diện hoặc kiểm thử trên điện thoại vật lý.

Log ignored tại `iot_lab/data/apple-health-reception-tests.log` và
`iot_lab/data/apple-health-extended-tests.log`. Không cần chạy lại Atlas vì
lần thay đổi này chỉ tác động trình bày, không đổi logic lưu dữ liệu.

## Xem trên máy

- [Trang chỉ số](http://127.0.0.1:8501/) — tải lại trang nếu còn giao diện cũ.
- [Trang hồ sơ](http://127.0.0.1:8502/) — chọn Xem bản minh họa nếu chưa có
  cấu hình tài khoản ứng dụng thật. Trạng thái UI-01 vẫn REVIEW theo minh chứng
  trước; thay giao diện không đồng nghĩa đã cấp tài khoản/role production.
