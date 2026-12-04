# Kiểm tra trực quan R06 — 03/12/2026 (UTC+7)

Trình duyệt tích hợp tại `127.0.0.1:5175`, route `/components`, bản minh họa chưa đăng nhập.
Không tạo hồ sơ, mở phiên, gửi lệnh đo hoặc thao tác dữ liệu thật.

## Kết quả quan sát

- Xem toàn trang `/components` ở 1440×900 và 390×844: tên dài xuống dòng, hai hồ sơ
  trùng tên có mã khác nhau, MetricCard thiếu số hiện —, nhiệt độ có nhãn chưa ổn định,
  skeleton và lỗi/retry phân biệt rõ. Không tràn ngang gốc trang ở hai kích thước đã đo.
- DetailsPanel đóng mặc định trên trang mẫu.
- Dialog: focus ban đầu ở nút đóng; Shift+Tab vòng sang nút cuối “Xác nhận”, Tab từ
  nút cuối về nút đầu. Escape đóng và trả focus về “Mở Dialog mẫu”.
- Mobile drawer: mở bằng nút menu, hiện đủ tám mục và nút phiên. Escape đóng, focus
  trở về “Mở menu”. Nhãn nút đổi thành “Đóng menu” khi đang mở.
- Desktop chiều cao 620px: bấm nút “Mở phiên làm việc” ở cuối sidebar mở dialog thành công,
  không bị phần tử khác che mất. Đây là kiểm tra một chiều cao, không thay thế mọi mức zoom.
- Bấm đủ tám mục: URL thật thay đổi, từng nút đúng có `aria-current="page"`.
  [Danh sách URL và số đo DOM](browser-review.json).
- Không có console error được công cụ ghi nhận.

## Ảnh

| Minh chứng | Ảnh |
|---|---|
| Component desktop | [1440px](components-1440.jpg) |
| Component mobile | [390px](components-390.jpg) |
| Dialog mobile | [Ảnh](dialog-mobile.jpg) |
| Drawer mobile | [Ảnh](drawer-mobile.jpg) |
| Sidebar màn hình thấp | [620px](sidebar-620.jpg) |

## Phạm vi và kết luận

Các URL theo thành viên trong lượt chưa đăng nhập dùng mã mẫu `MA01`; chưa nghiệm thu
định tuyến hồ sơ thật, guard đăng nhập hay nghiệp vụ R07–R20. Field, lỗi, phân trang và
reduced-motion đã có test tự động theo README; không báo đã kiểm tra screen reader hoặc
toàn bộ WCAG. Không sửa source trong lượt bổ sung minh chứng này nên không chạy lại
lint/build/test; kết quả 19/19 của lượt triển khai được giữ nguyên, không gán thành lần chạy mới.

**R06 = DONE** cho khung tám mục và component dùng chung. Tiếp theo R07.
Đã đóng tab tạm, reset viewport; giữ nguyên các dev server đang có, không đụng cổng 8600.
