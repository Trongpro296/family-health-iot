# Kiểm tra trực quan R05 — 03/12/2026 (UTC+7)

Trình duyệt tích hợp, dev `127.0.0.1:5175 → 8601`, dữ liệu RAM cô lập.
Không mở hoặc khởi chạy production 8600, không đọc cookie/token ra công cụ.

## Hành vi đã quan sát

- Mở bản minh họa qua hộp thoại phiên; tài khoản `nguoi_van_hanh` xuất hiện.
- Tổng quan đổi từ mẫu tĩnh sang ba hồ sơ thật của fixture, có mã `pat_...`.
- Chọn hai Nguyễn Minh An sinh 1998 và 1985 trong biểu đồ/lịch sử: tên, năm sinh,
  mã hồ sơ thay đúng người; lịch sử rỗng hiện trạng thái chưa có phiên, không hiện số mẫu.
- Reload khôi phục phiên đăng nhập; dialog hiển thị nút logout. Chưa nghiệm thu
  giữ route/người đang chọn qua F5 vì routing thuộc giai đoạn tiếp theo.
- Logout đưa dialog về nút mở demo. Không có console error được công cụ ghi nhận.

## Hai lỗi đã phát hiện và sửa

1. Khi phiên đã khôi phục nhưng danh sách API còn chờ, `memberWithLatestMetrics`
   từng fallback về hồ sơ mẫu đầu tiên, thoáng hiện 80/97.5/34.8. Đã thay bằng hồ sơ
   rỗng với dấu —. Có kiểm thử giữ phản hồi `/api/family` chưa hoàn tất rồi trả danh sách
   rỗng, xác nhận không hiện tên/số mẫu trong phiên đã đăng nhập.
2. API thiết bị trả `_id`, `ready_for_request`, `busy`, không phải `device_id`/`status`.
   Đã dùng đúng trường, không hiện `undefined` hoặc tự coi thiết bị là sẵn sàng.
   Fixture hiện `TEST-HOME-DEMO · Đang bận / đang đối soát` đúng phản hồi backend.

## Kiểm tra mới sau sửa

- `npm run lint`: PASS.
- `npm run test -- --run`: **3 file / 13 test PASS** (3,17s).
- `npm run build`: PASS, JS 341,39 kB; không thay backend nên không chạy lại Python suite.
- Desktop 1440px và điện thoại 390px không tràn ngang gốc trang ở tổng quan đã ghi:
  [số đo DOM](browser-review.json).

| Minh chứng | Ảnh |
|---|---|
| Tổng quan API desktop | [Ảnh](api-overview-1440.jpg) |
| Tổng quan API 390px | [Ảnh](api-overview-390.jpg) |
| Lịch sử người sinh 1985 | [Ảnh](member-1985-history.jpg) |
| Lịch sử người sinh 1998 | [Ảnh](member-1998-history.jpg) |
| Phiên sau reload | [Ảnh](restored-session.jpg) |

## Giới hạn và kết luận

Fixture của phiên này chưa có kết quả đo; kiểm tra không lẫn hai tập kết quả khác nhau
vẫn dựa trên test response đến muộn A/B. Lỗi mạng, 401 và idempotency được kiểm chứng
bằng suite tự động, không giả lập mất mạng trong trình duyệt ở lượt này.
Lịch nhắc, form và các nghiệp vụ chưa tích hợp vẫn là prototype theo R07–R20,
không coi mọi thành phần trên dashboard đã dùng dữ liệu thật.

**R05 = DONE** cho API client, phiên/CSRF và cache theo thành viên. Tiếp theo R06.
Đã đóng tab tạm và reset viewport; giữ các server dev có sẵn để người dùng tiếp tục làm việc.
