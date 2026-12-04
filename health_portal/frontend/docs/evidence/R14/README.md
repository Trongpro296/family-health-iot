# R14 — Responsive và truy cập

Ngày 03/12/2026. **REVIEW**: mã nguồn và kiểm thử đã hoàn tất; còn kiểm tra browser zoom 200% thật. Giữ INFINITY v3 và font Roboto Slab. Chỉ thao tác trên fixture RAM `127.0.0.1:5175 → 8601`; không thay firmware, Atlas, MQTT hoặc production 8600.

## Thay đổi

- `modalFocus.js` dùng chung cho Dialog và drawer: bỏ qua điều khiển ẩn/nhánh details đóng; Tab/Shift+Tab giữ focus bên trong; Escape đóng; khôi phục focus và cuộn body. Các nhánh ngoài modal được đặt `inert` tạm thời, giữ nguyên trạng thái inert có sẵn. Không đặt inert lên tổ tiên chứa dialog.
- Drawer có nút Đóng menu, phủ đủ chiều cao `100dvh`, cuộn riêng. Đăng xuất/đăng nhập đóng drawer trước khi chuyển phiên. Ở 720×450, Shift+Tab đi tới Đăng xuất và tự cuộn để nút nằm trong viewport.
- Chuyển mục menu đưa focus tới H1; cập nhật dữ liệu cùng mục không giật focus khỏi form. Skip link giữ hiển thị khi focus-visible.
- Tab biểu đồ xu hướng có roving tabindex, ArrowLeft/Right/Home/End, liên kết tabpanel. Có select native đọc từng điểm thay cho thao tác chỉ bằng chuột lên chấm SVG. Bỏ inline style của chấm.
- Trục SVG giữ cỡ chữ 13px, khung tối thiểu 520px và **cuộn cục bộ bằng bàn phím** khi cần; không ép nhỏ chữ theo màn hình. Slider waveform cung cấp `aria-valuetext` gồm giây/IR/RED.
- Lịch sử chuyển thành thẻ có nhãn từng chỉ số ở mobile; desktop/tablet giữ bảng và vùng cuộn có tên, caption. Sửa overflow do nhãn cột dành cho screen reader có vị trí tuyệt đối thoát khỏi vùng cuộn trên tablet.
- Vùng bấm button/select/summary và nhãn checkbox tối thiểu 44px; control border #7B899D, focus 3px #1768CE; cỡ chữ metadata chính 12px; tên dài, số đo, output mẫu xuống dòng. Không ẩn scrollbar. Checkbox xác nhận xuất dùng nhãn flex, bấm cả phần chữ.
- Live region coach chỉ chứa tiêu đề và hướng dẫn pha. Poll cùng pha không thay text/node trong vùng đọc; không đọc lại toàn bộ thẻ/metadata. Giữ reduced-motion và các nhãn chất lượng bằng chữ.

## Kiểm tra kỹ thuật

Tại `health_portal/frontend`:

- `npm run lint`: PASS.
- `npm run test -- --run`: **14 file, 71/71 PASS**, 5.43s sau sửa cuối.
- `npm run build`: PASS; JS `index-bhKF2RAf.js` **512.71kB**, gzip 152.30kB; CSS 48.36kB. Cảnh báo chunk >500kB vẫn tồn tại, chuyển R15 xử lý; không tăng ngưỡng để che cảnh báo.
- `git diff --check -- health_portal/frontend`: PASS; kiểm tra 114 liên kết tài liệu, không thiếu đích.

Năm test mới trong `tests/accessibility.test.jsx`: modal bỏ qua hidden/details đóng và khôi phục inert/scroll/focus; drawer giữ Tab/Escape và H1 không giật focus khi refresh; drawer đóng khi logout; tab xu hướng/point selector bằng bàn phím; poll cùng pha không mutate live region. Các suite trước vẫn đạt. Không thay backend nên không chạy lại Atlas/phần cứng hoặc suy kết quả từ mock thành nghiệm thu thiết bị thật.

## Review trực tiếp trong in-app browser

Dữ liệu thử gồm hai Nguyễn Minh An và hồ sơ RAM tên dài “Minh họa Nguyễn Trần Phương Thảo Minh Ngọc Khánh Linh”, mã HS rút gọn, URL giữ pat_/asm_ đầy đủ. Tạo một lượt định kỳ qua UI, mô phỏng ESP32 hoàn tất, mở waveform và lịch sử có đủ ba chỉ số. Không bật thiết bị thật.

[Ma trận ảnh](visual-matrix.md) · [Số đo DOM gốc](matrix.json) · [Checklist truy cập](accessibility.md).

- **32/32** tổ hợp tám mục × bốn viewport không tràn ngang tài liệu (`scrollWidth == clientWidth`). Không có button/select/summary đang hiện có chiều rộng hoặc cao dưới 44px (sai số đo 0.5px). Không tính nội dung ẩn trong details và native checkbox 16–20px; nhãn checkbox là vùng chạm được đo riêng.
- Ba viewport mục tiêu: **1440×900**, **768×1024**, **390×844**. Thêm **720×450** để kiểm tra reflow tương đương không gian CSS khi zoom 200% từ 1440×900. Đây **không phải** chứng cứ native browser zoom.
- Đã thao tác thật: menu → Shift+Tab tới Đăng xuất → Tab về Đóng → Escape trả về Mở menu; dialog giữ focus/AX chỉ thấy nội dung modal; tab xu hướng ArrowRight chọn SpO₂; date field nhận nhập/ArrowUp; time 08:00 → 09:00 bằng ArrowUp (không lưu thay đổi giờ).
- Waveform: ArrowRight cuộn khung IR (245px/520px, scrollLeft=34), slider ArrowRight đổi mẫu; có đủ bốn kênh. Kết quả lưu và thuật toán giữ nguyên.
- Focus ring khi Tab vào checkbox xác nhận: 3px, rgb(23,104,206); Escape khôi phục focus về nút mở.
- Trang components: dấu —, nhãn Chưa ổn định, số trung vị và mô tả lỗi/aria-describedby; không dùng màu đơn độc để nói chất lượng.

## Phần chưa xác minh

Lệnh Ctrl+plus trong IAB không làm đổi `innerWidth` hoặc `devicePixelRatio`; không ghi nhận là zoom đã đạt. Cần kiểm tra zoom 200% trên Chrome/Edge có UI zoom thật trước chốt DONE (có thể cùng R16). Chưa chạy NVDA/VoiceOver hoặc thiết bị cảm ứng thật; kiểm tra focus/AX/DOM không thay thế chứng nhận WCAG toàn bộ. Reduced-motion được kiểm tra quy tắc CSS và cấu trúc; chưa có bộ đọc màn hình thật để nghe live region.

R15 có thể tiếp tục phần hiệu năng; giữ rõ mốc REVIEW của R14 cho đến khi kiểm tra zoom thật xong.
