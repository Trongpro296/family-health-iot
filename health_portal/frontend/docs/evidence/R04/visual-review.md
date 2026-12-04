# Kiểm tra trực quan React R04 — 03/12/2026 (UTC+7)

Đã chạy `health_portal/dev_fixture.py --port 8601` và Vite trong frontend,
mở `http://127.0.0.1:5175/` bằng trình duyệt tích hợp. Không bật Chrome debugging.

## Kết quả quan sát

- Landing hiển thị đúng tiếng Việt, logo, ba nhóm chỉ số và banner môi trường dev.
- Desktop 1440×900: nội dung hai cột; điện thoại 390×844: một cột, các thẻ xuống dòng.
- Cả landing và phiên demo không tràn ngang: desktop DOM/cuộn 1440/1440px,
  điện thoại 375/375px (scrollbar chiếm 15px).
- Bấm “Mở bản minh họa gia đình” hiện trạng thái đang mở rồi hiển thị
  `nguoi_van_hanh`, vai trò `operator`, không gian minh họa.
- Reload trang giữ được phiên và nút “Đăng xuất minh họa”.
- Đăng xuất trở về nút mở minh họa, không còn thông tin tài khoản trên giao diện.
- Không có console error được công cụ ghi nhận trong lượt kiểm tra.

## Minh chứng

| Trạng thái | Desktop | Điện thoại |
|---|---|---|
| Chưa mở demo | [Ảnh](landing-1440.jpg) | [Ảnh](landing-390.jpg) |
| Phiên demo sau reload | [Ảnh](demo-session-1440.jpg) | [Ảnh](demo-session-390.jpg) |

[Ảnh sau đăng xuất](logout-390.jpg) · [Số đo DOM](browser-review.json).

## Phạm vi kiểm chứng

Lượt này chỉ kiểm tra trang khởi đầu R04 và luồng demo, không nghiệm thu các màn hình
gia đình R06–R20 hoặc Playwright E2E R16. Không sửa mã React/backend trong lượt này,
không chạy lại lint/build/test đã có kết quả trong README; không gán các số cũ thành lần chạy mới.

Đã đọc cấu hình fixture: cookie `antam_dev_sid`, `demo_only=True`, kiểm tra từ chối
URI/cờ vận hành thật trước khi bind. Kiểm chứng cookie/Origin/CSRF chi tiết đã nằm trong
test API của R04. Không đọc hoặc xuất giá trị cookie/token của người dùng trong trình duyệt.
Không đăng nhập/đăng xuất hay thao tác trên phiên thật cổng 8600, nên không kiểm chứng lại
nội dung phiên thật đang đăng nhập bằng UI.

Đã đóng tab tạm, reset viewport và dừng đúng fixture PID 34348 / Vite PID 30796 sau đối chiếu
command line. Cổng 5175 và 8601 không còn lắng nghe; 8600 vẫn chạy PID 12320, bootstrap phản hồi.

**R04 = DONE** cho khởi tạo nền React/Tailwind và môi trường dev cách ly.
Tiếp theo: **R05 — API, cookie, CSRF và cache đúng thành viên**.
