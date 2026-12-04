# Đo lại, lịch sử và biểu đồ An Tâm — 02/12/2026

## Thay đổi

- Nút bắt đầu/đo lại tự gửi Query, chờ đúng command_id có state responded,
  kiểm tra ready_for_request rồi mới POST tạo yêu cầu. Timeout 22s không tạo
  request; bận/sai đồng hồ/hồ sơ đổi thì dừng. Backend vẫn giữ guard 15s,
  lease/fence/idempotency. Minh họa tiếp tục dùng nút phản hồi thiết bị giả.
- loadDevices nhận assessment_id đang tải, tránh dùng lượt trước. Lỗi cũ được
  dọn khi render lại tiến trình kiểm tra, không còn bắt người dùng Query riêng
  mỗi lần đo lại trên thiết bị thật.
- Kết quả hiển thị danh sách mọi result của lượt, chọn từng phiên/revision,
  giữ lựa chọn trong cùng lượt. Đổi hồ sơ/lượt/logout dọn lựa chọn và waveform;
  phản hồi cũ không được render sang hồ sơ mới.
- API results.waveform và GET /api/results/<result_id>/waveform dùng cùng
  HealthAPI session/role/site/patient/assessment guard. Chỉ trả mảng IR/RED,
  tần số, chuỗi nhiệt độ và định danh phiên, không trả lease/credential.
  Assignment đổi/raw không còn đủ, hết hạn hoặc digest sai thì từ chối.
- Bốn SVG chart responsive: IR, RED ADC gốc, nhiệt độ bề mặt và cảm biến.
  Thanh trượt đọc từng mẫu. Nhiệt độ chưa đạt vẫn xem được chuỗi raw, thẻ
  chỉ số không thay tiêu chuẩn. Không sửa raw hay tính lại kết quả đã lưu.

## Kiểm chứng

- node --check app.js PASS, test_frontend.cjs PASS: Query → phản hồi mới →
  START, bận không START, trạng thái cũ sẵn sàng không thay phản hồi Query mới,
  timeout không START, chọn kết quả cũ, cô lập dữ liệu khi đổi người.
- Portal HTTP + DB giả: 11/11 PASS, bổ sung đọc cả kết quả tốt/kém trước và
  sau đo lại, đủ 1500 cặp, không lộ lease, khác site 404, thiếu raw 409.
- Trình duyệt IAB, phiên minh họa RAM riêng: tạo hai phép đo qua UI (partial,
  usable), danh sách giữ cả hai; chọn phiên đầu cập nhật đúng thẻ và bốn chart.
  Screenshot kiểm tra bố cục hai cột; slider End hiển thị 14.99 s và raw cuối.
  Đây không phải phép đo thật hoặc thử auto Query với ESP32 thật.
- Kiểm tra component đọc bằng credential app với Actor tin cậy trên ba result
  Atlas thật: mỗi phiên 1500 cặp @100Hz, lần lượt 16/16/15 nhiệt độ. Không tạo
  session, không thay chính sách HealthAPI production. HTTP auth kiểm thử RAM.
- git diff --check PASS. Không chạy lại toàn hồi quy firmware cho đổi web này.

## Vận hành

Đã restart riêng server.py tại localhost:8600 để nạp API mới. Collector, cờ
control và ESP32 không đổi. Người dùng F5/đăng nhập lại, mở hồ sơ/lượt cũ,
Xem kết quả rồi chọn từng dòng. Đo lại tự kiểm tra, nếu thiết bị bận/offline
vẫn phải đợi/khắc phục; không bỏ qua điều kiện an toàn để ép đo.
# Bổ sung ngày 02/12/2026: đồ thị ngay tại lượt tiếp nhận

Sau khi phiên mới có kết quả, mục tiến trình tự tải và hiển thị bốn đồ thị ngay bên dưới các thẻ chỉ số: IR, RED, nhiệt độ bề mặt và nhiệt độ cảm biến/môi trường. Vẫn dùng endpoint waveform có kiểm tra quyền và dữ liệu đúng phiên; dùng chung chế độ đã lọc/ADC gốc và thanh xem mẫu với trang lịch sử.

Không lấy phiên cũ để hiển thị dưới yêu cầu đo mới chưa có kết quả. Dữ liệu waveform được giữ trong trạng thái trang theo mã kết quả, tránh tải lại mỗi lần cập nhật tiến trình; phản hồi cũ bị loại khi đổi người/lượt/phiên đang xem. Có nút tải lại nếu yêu cầu waveform thất bại.

Kiểm tra: Node syntax, frontend behavioral suite và `git diff --check` đều PASS. Frontend suite bổ sung tự tải trong trang lượt tiếp nhận, cache một lần và chặn đồ thị phiên trước khi tạo yêu cầu mới. Chưa kiểm chứng trực quan hoặc bằng lượt đo phần cứng mới trong thay đổi này. Chỉ cần Ctrl+F5, không cần nạp firmware.

