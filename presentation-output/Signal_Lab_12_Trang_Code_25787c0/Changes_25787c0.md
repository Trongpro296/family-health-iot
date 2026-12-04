# Cập nhật theo lần pull 25787c0

- Giữ bộ 12 trang, bìa, font và phong cách hiện có; cập nhật 9 trang, giữ nguyên 1/6/7.
- Bổ sung Monitor chạy nền, lịch theo thiết bị/giờ/ngày/khoảng chờ, nhắc đến giờ/bỏ lịch và thông báo vượt ngưỡng.
- Phân biệt control/control_ack của lời nhắc với command/cleared của tắt báo động và ACK lưu raw/sự kiện.
- Lời nhắc lưu cache 16 ID NVS, còi tối đa 10 giây, không tự đo, không chứng minh đã nghe/đã đo. SOS/ngã vẫn ưu tiên.
- Hai ảnh web mới, bốn tab Tổng quan/Lịch đo/Thông báo/Dữ liệu; nguồn Minh họa được ghi rõ.
- Notes cập nhật 14 collection theo vai trò, tóm tắt chất lượng phiên, ngưỡng cấu hình tách khỏi thuật toán và đường đồ thị; khớp lịch theo giờ gói đầu đến máy chủ.
- Đã chạy đạt 52 unittest, 13 ca MQTT tích hợp và 3 script UI. Tích hợp là loopback thật + MongoDB/thiết bị giả lập, không xác nhận phần cứng hoặc Atlas/cloud.
- Kiểm tra SVG 12/12 đạt và delivery không lỗi cấu trúc; kiểm tra toàn bộ ảnh PowerPoint. Giữ cảnh báo portable-font để bảo toàn font người dùng.
- Giữ bản cũ, lưu backup và bản nguồn nguyên vẹn. Không sửa code dự án.
