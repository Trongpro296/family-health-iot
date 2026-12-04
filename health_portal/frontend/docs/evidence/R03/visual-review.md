# Kiểm tra trực quan R03 — 03/12/2026 (UTC+7)

Đã mở wireframe bằng trình duyệt tích hợp, server tĩnh loopback 8610 chỉ phục vụ
thư mục R03. Không kết nối API, cookie đăng nhập, Atlas hoặc MQTT.

| Viewport | DOM / chiều rộng cuộn | Kết quả |
|---|---|---|
| 1440×900 | 1425 / 1425 px | Đủ tám section, không tràn ngang |
| 390×844 | 375 / 375 px | Xếp một cột, không tràn ngang |

Scrollbar chiếm 15px. Các button/input/select và link điều hướng/CTA được đo
đều đạt 44px hai chiều khi hiển thị. `Menu 8 mục` có kích thước 0 ở desktop
vì bị ẩn theo breakpoint, không phải vùng bấm nhỏ đang hiển thị.

- [Ảnh desktop](wireframe-1440.jpg)
- [Ảnh điện thoại](wireframe-390.jpg)
- [Ảnh lịch sử sau bấm liên kết](history-mobile.jpg)
- [Số đo DOM](browser-review.json)

Đã xem hai ảnh toàn trang: thẻ thành viên ở đầu phần Tổng quan, hai nhánh theo dõi
tách biệt, tám bước đo, chỉ số thiếu hiện —, cảnh báo nhiệt độ, chi tiết trước danh sách
lịch sử và hai nhóm quyền được minh họa riêng. Bấm menu Kết quả & lịch sử chuyển
đến `#wf-history`. Không có console error được công cụ ghi nhận.

## Giới hạn phải giữ khi triển khai

- Đây là bản trình bày liên tiếp các màn hình, không phải SPA có 11 route hoạt động.
  Trang login, guard, refresh, Back, cache và không gửi START trùng mới được đặc tả,
  chưa có kiểm thử hành vi React. Một dòng mẫu không chứng minh phân trang đủ năm phiên.
- Sidebar trên mobile hiện đầy đủ, nút Menu là anchor; chưa phải drawer đóng/mở,
  bẫy focus hoặc trả focus. Phần này cần triển khai theo DESIGN.md.
- Admin và operator đều được minh họa trên cùng trang tĩnh; đây không phải bằng chứng
  kiểm tra quyền. App thật phải kiểm tra quyền backend và ẩn thao tác đúng vai trò.
- Dòng “đổi người sẽ hủy request cũ” chỉ nói tới fetch/poll của giao diện qua
  AbortController theo navigation-matrix.md. Không tự gửi lệnh CANCEL phiên ESP32;
  hủy lượt đo là thao tác riêng có trạng thái đối soát.
- Chưa có npm/package.json tại R03; không báo lint/build/test React đạt.

Đã reset viewport, đóng tab và dừng server tĩnh tạm. Cổng 8600 vẫn chạy PID 12320.
**R03 = DONE** cho phạm vi wireframe/đặc tả điều hướng; hoàn tất Chặng 1.
Tiếp theo R04: khởi tạo React/Tailwind và fixture RAM riêng 5175 → 8601.
