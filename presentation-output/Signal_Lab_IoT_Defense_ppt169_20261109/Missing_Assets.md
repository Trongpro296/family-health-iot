# Tài nguyên còn thiếu — 09/11/2026

- Bìa: giữ nguyên placeholder trường/học phần, nhóm/thành viên, lớp/mãSV, giảng viên; không có thông tin mới được cung cấp.
- Trang4,20: chưa có ảnh mô hình MPU/SOS/LED đã đấu và log phần cứng cùng session/event/command. Sơ đồ ghi rõ suy từ code.
- Trang8,21: chưa có dữ liệu chuyển động đeo cổ thực, độ nhạy/đặc hiệu/báo nhầm. Ngưỡng thử nghiệm và test C++ tổng hợp không thay kết quả này.
- Trang9,11,20: cần thử nguồn/NVS/LittleFS và fullqueue/replay trên ESP32 thực; không tạo log giả.
- Trang10,19: panel cảnh báo có code và AppTest mock; chưa có ảnh MongoDB cảnh báo từ một thiết bị thật. Ảnh Minh họa PPG được giữ và gắn nhãn nguồn.
- Trang17,18,21: chưa có hiệu chuẩn SpO₂, đối chiếu nhịp/nhiệt độ người, pin hoặc latency toàn tuyến.
- Triển khai: chưa xác nhận môi trường MongoDB Atlas/local; không đọc mật khẩu hoặc thay ACL/dịch vụ. Lệnh từ web cần quyền ghi DB theo code, chưa có hệ thống tài khoản/ủy quyền ứng dụng được chứng minh.

Các phần thiếu đều được nêu trong slide hoặc notes; không ngăn cập nhật tài liệu dựa trên code. Chưa bố trí live demo. Nguồn hướng dẫn thử không được nhận thành kết quả thực nghiệm.
