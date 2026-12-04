# R13 — Review trực quan 03/12/2026

Kết luận: **DONE** trong phạm vi R13. IAB hoạt động lại, dùng fixture RAM 5175 → 8601, font Roboto Slab. Không thay firmware, cấu hình hay website thật 8600.

## Tổng quan

- Thẻ thành viên ở đầu: 3 hồ sơ; hai Nguyễn Minh An phân biệt bằng 1998/1985 và HS khác nhau, badge Trùng tên; Trần Ngọc Mai chưa rõ năm sinh.
- Khi chưa đo: “Chưa có lần đo hoàn tất”, không dựng chỉ số giả. Danh sách ghi rõ giới hạn 100 và không tổng toàn site.
- Tạo lượt định kỳ, về Tổng quan có “Lần theo dõi đang mở”; F5 rồi bấm Tiếp tục trả đúng URL lượt cũ (không tạo lượt mới).
- Hoàn tất đo cập nhật thời gian đo gần nhất, bộ chỉ số và trend của đúng thành viên. Đổi thành viên sang Nguyễn Minh An (1998) không có số liệu: xóa các chỉ số và trend cũ, hiện trạng thái trống.

## Thiết bị

- Trang Devices hiển thị HOME_ASSESSMENT v1, clock đã đồng bộ, lease idle/held, thời điểm quan sát và cảnh báo stale >15s riêng biệt.
- Bấm Query hiện command suffix mới và trạng thái chờ phản hồi; mô phỏng sẵn sàng cập nhật snapshot.
- Giả lập bận: hiển thị held / Đang phục vụ một lượt đo khác; không lộ hồ sơ của người khác. Giải phóng bận được thực hiện trước kết thúc.
- Desktop 1440×900 và mobile 390×844 không tràn ngang; mobile clientWidth = scrollWidth = 375px (trừ scrollbar).

## Ảnh và kiểm tra

- [Tổng quan desktop](overview-desktop.jpg)
- [Tổng quan mobile](overview-mobile.jpg)
- [Thiết bị stale desktop](devices-stale-desktop.jpg)
- [Thiết bị bận mobile](devices-busy-mobile.jpg)

Hồi quy chạy mới: **55/55 test (11 file), lint/build PASS**. Tên dài, retry mạng, control_enabled=false, probe polling có kiểm thử tại `overviewAndDevices.test.jsx`; không coi chúng là thao tác đã giả lập trực quan trong lượt này. Không nghiệm thu phần cứng ESP32 thật. Lịch nhắc vẫn thuộc R19.

Đã hoàn tất yêu cầu đo minh họa và đăng xuất. Không giữ phiên demo hoặc yêu cầu đo hoạt động sau review.
