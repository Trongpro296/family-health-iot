# Kiểm tra trực quan R08 — 03/12/2026 (UTC+7)

Trình duyệt tích hợp tại 5175 → fixture RAM 8601. Tất cả thao tác tạo/sửa thực hiện trên
phiên minh họa mới, không dùng tài khoản/database thật, không gửi lệnh ESP32.

## Đã xác minh bằng giao diện

1. `/members` chuyển `/login`, mở demo quay lại danh sách ba thành viên.
2. Tạo **Minh họa kiểm tra R08**, sinh năm 1990: danh sách tăng lên bốn, hồ sơ vừa tạo
   tự được chọn, mã **HS-5F19-3D07**, phiên bản v1.
3. Sửa sang ngày **12/06/1990** và tắt đồng ý lưu: lưu được v2, tên/ngày và trạng thái
   cập nhật; nút “Mở lần theo dõi” bị disabled. Điều khiển date đã được nhập/xác nhận
   qua bàn phím; lần nhập chưa commit giá trị trước đó bị validation chặn, không ghi sai hồ sơ.
4. Sửa về **chưa rõ năm sinh**, bật lại đồng ý: lưu v3, nút theo dõi được bật lại.
5. Tìm chính xác **Minh họa kiểm tra R08** bằng nút Tìm: chỉ một kết quả. Xóa bộ lọc
   trở về bốn hồ sơ. Không tạo request tìm kiếm bằng cách sửa state nội bộ.
6. Bỏ chọn: dải và panel đều báo chưa chọn, không tự chọn lại người trước.
7. Chọn Nguyễn Minh An sinh 1998 rồi 1985: dải và panel hiện đúng năm sinh và hai mã
   **HS-00D1-7105 / HS-AE2B-E977** tương ứng, không lẫn hồ sơ.
8. Desktop 1440×900, mobile 390×844 không tràn ngang ở danh sách được đo:
   [số đo DOM](browser-review.json). Không có console error được công cụ ghi nhận.

## Minh chứng

| Trạng thái | Ảnh |
|---|---|
| Danh sách desktop ban đầu | [Ảnh](members-desktop.jpg) |
| Tạo hồ sơ theo năm | [Ảnh](create-year-desktop.jpg) |
| Form ngày sinh/validation trên mobile | [Ảnh](edit-date-mobile.jpg) |
| Đã lưu v2, tắt đồng ý, khóa theo dõi | [Ảnh](consent-disabled-mobile.jpg) |
| Bỏ chọn trên mobile | [Ảnh](clear-selection-mobile.jpg) |
| Hồ sơ trùng tên sinh 1998 | [Ảnh](selected-1998.jpg) |
| Hồ sơ trùng tên sinh 1985 | [Ảnh](selected-1985.jpg) |

## Giới hạn và kết luận

Giữ nguyên source trong lượt bổ sung ảnh; không chạy lại lint/test/build và không lấy
27/27 test ở README làm số chạy mới. Xung đột version 409, idempotency khi mất mạng,
hủy response đến muộn và dọn cache vẫn được kiểm chứng bằng test/API đã ghi trong README,
không giả lập các lỗi đó trực tiếp trong trình duyệt ở lượt này.

Hồ sơ kiểm tra chỉ ở RAM của phiên demo; đã đăng xuất và đóng tab, không thực hiện
xóa/purge hồ sơ thật. Viewport đã reset, giữ nguyên các server dev có sẵn.

**R08 = DONE** cho quản lý thành viên và chọn đúng hồ sơ. Tiếp theo R09 — lượt theo dõi
định kỳ và bảng hỏi tình trạng tách biệt.
