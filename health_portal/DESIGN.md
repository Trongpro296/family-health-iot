# An Tâm — nhận diện website dự án

Tên làm việc được chọn khi người dùng yêu cầu website riêng ngày 01/12/2026.
Frontend mới không dùng nhận diện/bố cục công cụ kỹ thuật trước đó.

Định hướng người dùng chọn: Apple Health. Áp dụng awesome-design-md với reference
Apple đã đọc, thích nghi cho theo dõi các thành viên gia đình: nền trung tính sáng, thẻ
trắng, nhịp chữ rõ, màu nhận diện nhịp/oxy/nhiệt độ; tên, icon và nội dung riêng.
Không sao chép logo Apple, ảnh, phông độc quyền hoặc đưa ra tuyên bố liên kết.

## Hệ thống

- Canvas #f5f6f8; surface white; primary #1768ce; ink #22252c; muted #69717f.
- Logo tim/đường mạch riêng #d73759. Màu nhịp #ce3155, oxy #7961be, nhiệt #a86528
  chỉ phân biệt nhóm, không xác nhận kết quả bình thường hoặc đo thành công.
- Font hệ thống, nội dung chính 16px, nhãn 14px; metadata phụ 12–13px.
- H1 32–54px, thẻ 17–25px radius, control ít nhất 44px, focus outline 3px.
- Không dùng chart/reading bịa để trang trí; hình ở welcome chỉ mô tả quy trình.
- Màn hình có dữ liệu giả phải gắn banner MINH HỌA. Không gộp trạng thái kết nối
  thật với thông tin mô tả phần cứng.

## Bố cục

Đăng nhập riêng. Sau xác thực: sidebar năm mục, topbar tài khoản hỗ trợ đo,
nội dung theo hành trình Thành viên gia đình → Lần theo dõi → Kết quả. Chi tiết người đang
chọn xuất hiện rõ trên các bước; đổi người dọn lựa chọn lượt/kết quả cũ.

Điện thoại: menu mở/đóng, stack một cột, dialog native, ID dài xuống dòng.
Tìm kiếm theo submit, không liên tục gửi tên hồ sơ mỗi phím. Nội dung động escape
HTML; keyboard/label/native form validation được giữ. Không lưu dữ liệu hồ sơ
hoặc token xác thực trong localStorage.

Chỉ triển khai chức năng backend có thật và trạng thái rỗng rõ ràng. Giữ bảng hỏi ghi
nhận theo phiên bản, gửi lệnh đo, tiến trình, kết quả và đồ thị đã tích hợp; không
hiển thị đánh giá dấu hiệu minh họa như kết luận bệnh.

## Điều chỉnh phạm vi ngày 02/12/2026

Nhận diện hiện tại: **An Tâm — Theo dõi sức khỏe gia đình**. Tổng quan dùng thẻ xanh
nhạt, biểu tượng ngôi nhà và lối vào chọn/thêm thành viên. Chỉ trình bày số liệu đã
có từ API; không bịa thành viên, số đo hay quan hệ gia đình. Lịch sử giữ 5 phiên/trang,
chọn phiên tới chi tiết; đồ thị hiện cả sau lần đo mới nhất. Nhiệt độ chưa ổn định
vẫn hiện trung vị kèm cảnh báo; không suy sang thân nhiệt hoặc tình trạng bệnh.

Đổi nhãn giao diện không tạo tenant hộ gia đình mới hoặc tự thay quyền truy cập.
Tài khoản, site và ID hồ sơ/lượt giữ nguyên. Các trường lịch nhắc và nhật ký được
bổ sung trong collection hiện có, không tạo tenant mới. Bảng hỏi cũ vẫn kiểm tra
bắt buộc trong nhánh ghi nhận tình trạng. Đo định kỳ dùng `family-routine-v1`, các
ghi chú đều tùy chọn. Chỉ số sau đo đứng trước chi tiết kỹ thuật, đồ thị thu gọn mặc
định và mở theo nhu cầu. Trang chủ đặt các thẻ chọn thành viên trước khối giới thiệu.
