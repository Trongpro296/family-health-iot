# R11 — Review trực quan

Ngày 03/12/2026. Kết luận: **DONE trong phạm vi R11**.

## Môi trường

Trình duyệt tại `127.0.0.1:5175` → fixture RAM `8601`, phiên minh họa riêng, thiết bị `TEST-HOME-DEMO`, font Roboto Slab. Không truy cập Atlas/MQTT hay website thật cổng 8600.

## Các luồng đã kiểm tra

- Tạo lượt định kỳ rồi hoàn tất `partial`: BPM 80.0, SpO₂ `—`, nhiệt độ bề mặt 34.82°C; nhãn “Đủ một phần chỉ số”, không dùng 0 thay số thiếu. Ba thẻ kết quả ở đầu, metadata kỹ thuật đóng mặc định.
- Lưu nhật ký “Buổi sáng / Đang nghỉ / Minh họa R11 — ghi chú sau đo, giữ nguyên kết quả.”: hiện “Đã ghi nhật ký”, version tăng từ 6 lên 7, các chỉ số hiển thị không đổi. Reload giữ đúng toàn bộ nhật ký.
- Bấm đo lại khi snapshot stale bị chặn đúng trong demo; mô phỏng phản hồi sẵn sàng rồi đo lại tạo request mới. Hoàn tất tốt: lịch sử vẫn còn cả phiên partial và phiên tốt.
- Tạo thêm 4 lượt độc lập qua UI để có tổng cộng 6 kết quả của một thành viên. Trang 1 hiển thị `1–5 / 6`, trang 2 `6–6 / 6`; trang 2 chỉ có phiên partial cũ.
- Nhập bộ lọc bằng bàn phím trên date control, xác minh query `from=2026-01-02&to=2026-12-03&page=2`. Browser automation `fill()` riêng không phát cập nhật React với native date control trong phiên này; phím ArrowUp/ArrowDown cập nhật được giá trị và URL, không sửa mã để né thao tác.
- Mở phiên partial từ trang 2: chi tiết lên đầu, đúng mã `KQ-0BAB-045B`, đúng SpO₂ thiếu và nhật ký của lượt cũ, không lấy kết quả của lượt mới hơn.
- “Quay lại danh sách” khôi phục chính xác URL cùng from/to/page=2.
- Đổi Đến ngày thành 03/11/2026 khi đang mở phiên ngày 03/12: 0 kết quả, khối chi tiết biến mất và có thông báo ngoài khoảng lọc; không giữ các chỉ số cũ trên màn hình.
- Desktop 1440×900 và mobile 390×844: thẻ xếp cột, văn bản đọc được; document mobile `clientWidth = scrollWidth = 375px` (trừ scrollbar), không tràn ngang toàn trang.
- Đã hoàn tất yêu cầu đo minh họa và đăng xuất, giữ nguyên dev server.

## Minh chứng ảnh

- [Kết quả partial desktop](partial-desktop.jpg)
- [Lịch sử trang 2 desktop](history-page2-desktop.jpg)
- [Chi tiết phiên cũ desktop](history-detail-desktop.jpg)
- [Lịch sử mobile](history-page2-mobile.jpg)
- [Chi tiết mobile](history-detail-mobile.jpg)

## Kiểm tra kỹ thuật chạy lại

- `npm run test -- --run`: **9 file / 45 test PASS**.
- `npm run lint`: **PASS**.
- `npm run build`: **PASS** (`index-dlKi3Xob.js`).

Không phát hiện lỗi cần sửa trong review này. Nhiệt trung vị chưa ổn định, các biên 0/1/5/6/9/11, mốc ngày UTC+7, scope và khóa nhật ký lúc có active request được kiểm chứng bằng suite `results.test.jsx`; không coi đó là các phép đo thật trên phần cứng. Waveform và xu hướng ngày còn thuộc R12.
