# R09 — Review trực quan và sửa lỗi

Ngày: 03/12/2026. Kết luận: **DONE** trong phạm vi R09.

## Luồng đã kiểm tra trên trình duyệt

Môi trường: Vite `127.0.0.1:5175` → fixture RAM `8601`, phiên minh họa riêng. Không truy cập Atlas/MQTT hoặc website thật 8600. Font Roboto Slab giữ nguyên.

- Đo định kỳ là lựa chọn mặc định; xác nhận đúng thành viên rồi tạo được lượt với mọi ghi chú/hoàn cảnh trống. Giao diện hiển thị `family-routine-v1`, “Đã ghi nhận · Chờ đo”, không có ghi chú.
- Reload URL lượt định kỳ giữ nguyên URL, mã lượt và danh sách đúng 1 lượt.
- Phát hiện nút “Tạo lượt theo dõi khác” truyền click event vào tham số member ID, tạo URL `/members/%5Bobject%20Object%5D/tracking`. Đã sửa ba đường quay về tạo lượt trong TrackingPage bằng callback truyền rõ `member.id`; kiểm tra lại URL đúng hồ sơ.
- Tạo nháp tình trạng: chọn Có ho → thời gian ho Chưa rõ → đổi Không. Câu thời gian ho và câu đờm bị ẩn; màn hình rà soát không còn các câu này.
- Kiểm tra khi còn thiếu 6 câu bắt buộc: danh sách thiếu rõ ràng, nút xác nhận bị khóa. Quay lại chỉnh sửa giữ đáp án Không ho.
- Điền Chưa rõ cho các câu bắt buộc còn lại, giữ một số câu tùy chọn chưa trả lời. Lưu nháp v3 rồi reload: giữ đúng lựa chọn Chưa rõ / Không / chưa trả lời và chỉ có 2 lượt trong danh sách (1 định kỳ, 1 tình trạng).
- Review hợp lệ cho phép xác nhận; submit thành công sang v4, “Đã ghi nhận · Chờ đo”, giữ `respiratory-intake-draft-v1`.
- Desktop 1440×900 và mobile 390×844: nội dung đọc được, nút không bị che; mobile document clientWidth = scrollWidth = 375px (trừ scrollbar), không tràn ngang.
- Đăng xuất phiên minh họa sau khi kiểm tra; giữ các dev server đang chạy.

## Minh chứng

- [Lượt định kỳ desktop](routine-desktop.jpg)
- [Rà soát thiếu câu desktop](review-missing-desktop.jpg)
- [Bản nháp mobile](draft-mobile.jpg)
- [Rà soát mobile](review-mobile.jpg)
- [Xác nhận thành công desktop](submitted-desktop.jpg)

## Kiểm tra sau sửa

- Bổ sung assertion URL đúng `/members/pat_alpha_001/tracking` vào test khôi phục lượt trong `tests/tracking.test.jsx`, ngăn hồi quy lỗi click event.
- `npm run test -- --run`: **7 file, 34/34 test PASS**.
- `npm run lint`: **PASS**.
- `npm run build`: **PASS**, JS `index-B8T5FkZg.js`.

R10 (gửi lệnh và đo ESP32), website thật và nghiệm thu phần cứng không nằm trong R09. Chưa triển khai các phần đó trong lượt review này.
