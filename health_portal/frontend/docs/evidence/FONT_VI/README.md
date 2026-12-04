# Font tiếng Việt — 03/12/2026

Theo yêu cầu người dùng, đổi font React từ Outfit/Roboto sang **Be Vietnam Pro**,
trọng lượng 400/500/600/700. Import các subset Latin, Latin-ext và Vietnamese từ
`@fontsource/be-vietnam-pro`; font đóng gói/serve nội bộ, không gọi Google Fonts.
Gỡ hai dependency font cũ. Giữ màu sắc và bố cục INFINITY đã duyệt.

- `npm run lint`: PASS.
- `npm run build`: PASS; build có font Be Vietnam Pro Vietnamese và Latin.
- Kiểm tra `/components` ở 1440×900 và 390×844, chữ có dấu và tên dài đọc được,
  không tràn ngang gốc trang theo [số đo](browser-review.json).
- [Ảnh desktop](components-1440.jpg), [ảnh mobile](components-390.jpg).
- Không có console error trong lượt xem. Không chạy lại unit test vì chỉ đổi font/CSS
  và dependency font, không thay logic nghiệp vụ.

Đã cập nhật DESIGN.md. Không đổi font của website HTML/JS ở cổng 8600.
