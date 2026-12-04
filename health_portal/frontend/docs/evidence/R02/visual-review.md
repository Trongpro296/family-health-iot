# Kiểm tra trực quan R02 — 03/12/2026 (UTC+7)

Đã mở mẫu tĩnh bằng trình duyệt tích hợp tại `127.0.0.1:8610/preview.html`.
Server chỉ phục vụ thư mục minh chứng R02, không mở backend, cookie đăng nhập,
MongoDB hoặc MQTT. Không cần Chrome remote debugging.

## Kết quả

| Kiểm tra | 1440×900 | 390×844 |
|---|---|---|
| Chiều rộng DOM nội dung / chiều rộng cuộn | 1425 / 1425 px | 375 / 375 px |
| Kích thước nhỏ nhất của các button/input/select trong mẫu | 44×44 px | 44×44 px |
| Bố cục thẻ và tên tiếng Việt dài | Nhiều cột, tên xuống dòng | Một cột, tên xuống dòng |
| Mã phân biệt hai thành viên trùng tên | Hiển thị | Hiển thị |
| Thiếu chỉ số / nhiệt chưa ổn định / lỗi tải | Dấu —, lý do, cảnh báo hiện rõ | Dấu —, lý do, cảnh báo hiện rõ |

Scrollbar chiếm 15px, không phải lỗi viewport. Không phát hiện tràn ngang gốc trang.
Đã xem trực tiếp ảnh toàn trang ở hai kích thước. Tab từ nút “Đo định kỳ mới”
chuyển sang “Ghi nhận tình trạng”, có vòng focus rõ trong ảnh điện thoại.
Không có console error được công cụ ghi nhận trong lượt kiểm tra.

- [Ảnh desktop](preview-1440.jpg)
- [Ảnh điện thoại](preview-390.jpg)
- [Focus bàn phím điện thoại](focus-390.jpg)
- [Số đo DOM sau sửa](browser-review.json)

## Lỗi đã sửa khi rà soát

Nút số trang “1” ban đầu rộng 43,640625px dù cao đủ 44px.
Đã thêm `min-width: 44px` cho `.btn` trong `preview.css` và cho button/role-button
trong `tokens-v4.css`, cập nhật đặc tả Button ở `components.md`.
Đo lại sau sửa: mọi button/input/select hiện trong mẫu đạt ít nhất 44px cả hai chiều.

## Giới hạn và kết luận

Đây là mẫu HTML/CSS để chốt thiết kế, các nút không thực hiện nghiệp vụ thật.
Trạng thái empty/loading của MetricCard được đặc tả trong `components.md`, chưa có
mẫu render riêng trong preview; không coi các trạng thái đó đã được kiểm chứng trực quan.
SkipLink, ToastRegion, dialog và toàn bộ luồng bàn phím cần kiểm thử khi dựng React.
Không khẳng định đạt toàn bộ WCAG chỉ từ kiểm tra màu và lượt xem này.
Chưa chạy npm lint/build/test vì React/package.json được tạo ở R04.

**R02 → DONE** cho phạm vi tài liệu, token và mẫu thiết kế. Tiếp theo là R03.
Tab tạm đã đóng và viewport đã reset; server tĩnh tạm được dừng sau kiểm tra.
