# R10 — Review trực quan

Ngày 03/12/2026. Kết luận: **DONE trong phạm vi chuyển giao diện R10**.

## Phạm vi và kết quả

Kiểm tra trên trình duyệt tại `127.0.0.1:5175` → fixture RAM `8601`, thiết bị `TEST-HOME-DEMO`, font Roboto Slab. Không thay firmware, không truy cập website 8600 hoặc đo trên ESP32 thật.

- Tạo lượt định kỳ trống, bấm START lúc thiết bị còn bận/chưa sẵn sàng: hiển thị lỗi, chưa tạo yêu cầu.
- Mô phỏng thiết bị sẵn sàng rồi START: tạo một yêu cầu, vào màn hình tập trung; chi tiết mặc định thu gọn.
- Tiến pha: accepted → waiting_confirmation (hướng dẫn cố định tay, bấm nút GPIO33) → waiting_contact (giữ tiếp xúc) → acquiring (giữ yên ~15 giây, không giả đếm ngược).
- F5 tại acquiring: giữ đúng URL lượt, request `YC-F598-29BB`, pha đang thu và số lần thử 1, không phát START mới.
- Demo hiện xử lý uploading → complete trong cùng thao tác tiến từ acquiring nên pha uploading không đứng lại để chụp trên live demo. Coach uploading / cho nhấc tay / chờ lưu được kiểm chứng trong `measurements.test.jsx`; không coi ảnh hoàn tất là ảnh pha uploading.
- Tạo lượt thử thứ hai rồi hủy: UI giữ “Đang đối soát trạng thái”, cảnh báo đang chờ ESP32 xác nhận. Sau “Xác nhận hủy từ ESP32” mới hiện “Đã xác nhận hủy”.
- Đo lại sau hủy tạo request mới; hoàn tất tín hiệu tốt cho kết quả “Đủ 3 chỉ số”; lịch sử thử giữ 2 lần.
- Desktop 1440×900 và mobile 390×844: bố cục tiến trình và thao tác đọc được, không tràn ngang; mobile `clientWidth = scrollWidth = 375px` (trừ scrollbar).

## Sửa trong review

`TrackingPage.jsx` trước đây vẫn đặt `VisitReadyPanel` riêng bên ngoài `MeasurementFocus`, gây lặp tóm tắt và nút khi đang tập trung. Đã truyền khối này vào `visitSummaryContent` (DetailsPanel), chỉ render riêng nếu lượt không thuộc điều phối đo. Kiểm tra lại trên trình duyệt: khối “Thông tin lần theo dõi hiện tại” không hiện khi details đang đóng.

## Ảnh

- [Màn hình tập trung desktop sau sửa](focus-desktop.jpg)
- [Màn hình tập trung mobile sau sửa](focus-mobile.jpg)
- [Tiến trình chờ GPIO33 desktop](waiting-confirmation-desktop.jpg)
- [Hủy đang chờ xác nhận mobile](cancel-pending-mobile.jpg)
- [Hoàn tất demo mobile](completed-mobile.jpg)

## Kiểm tra sau sửa

- `npm run test -- --run`: **8 file / 40 test PASS**.
- `npm run lint`: **PASS**.
- `npm run build`: **PASS**, JS `index-C0GzmlhW.js`.

Đã hoàn tất các yêu cầu đo minh họa và đăng xuất; giữ nguyên dev server. Kiểm chứng phần cứng thật còn thuộc R16/R18, không bị coi là đã hoàn thành bởi review này.
