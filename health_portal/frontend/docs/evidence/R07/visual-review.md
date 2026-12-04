# Kiểm tra trực quan R07 — 03/12/2026 (UTC+7)

Trình duyệt tích hợp, dev 5175 → fixture RAM 8601. Không đăng nhập tài khoản thật,
không đổi cấu hình hoặc khởi chạy production 8600.

## Đã xác minh bằng giao diện

1. Mở trực tiếp `/privacy` khi chưa đăng nhập: URL chuyển `/login`, không có tên/thông số
   của thành viên, có thông tin trang quay lại `/privacy`.
2. Bấm mở demo: URL trở về đúng `/privacy`, hiển thị phiên RAM và vai trò Operator.
   Không có nút phê duyệt xóa admin (số nút phù hợp bằng 0).
3. Reload `/privacy`: giữ phiên và trang quyền, không yêu cầu mở demo lại.
4. Đăng xuất qua sidebar: trở về `/login`, thông báo đã đăng xuất, không còn hồ sơ
   hoặc chỉ số trong nội dung trang. Lặp lại mở demo/logout sau sửa vẫn đạt.
5. Login và trang quyền đọc được ở desktop 1440×900, mobile 390×844, không tràn ngang
   gốc trang theo [số đo DOM](browser-review.json). Không có console error ghi nhận.

## Sửa hồi quy khi rà soát

Tiêu đề/ô chọn/xác nhận của InfinityPreview từng dùng lại ID gốc dài trong thay đổi R07.
Đã khôi phục dùng `formatShortMemberId()` theo yêu cầu người dùng (HS-xxxx-xxxx).
SelectedMemberStrip vẫn dùng đúng mã HS; URL/API giữ ID gốc. Kiểm tra nội dung trang
quyền sau sửa không còn chuỗi pat_ 32 hex hiển thị.

Sau sửa chạy mới: **lint PASS, 5 file / 23 test PASS (4,74s), build PASS** (JS 375,26 kB).
Không sửa backend nên không chạy lại Python suite.

## Ảnh

| Trạng thái | Desktop | Mobile |
|---|---|---|
| Login sau chặn trang quyền | [Ảnh](login-1440.jpg) | [Ảnh](login-390.jpg) |
| Quyền Operator | [Ảnh](privacy-operator-1440.jpg) | [Ảnh](privacy-operator-390.jpg) |

[Sau đăng xuất](logout.jpg).

## Giới hạn

Fixture tắt login thật; form tài khoản/mật khẩu, tài khoản Admin, sai mật khẩu,
lỗi mạng, open-redirect và hết phiên 401 được xác minh bằng mock/tests đã ghi trong README,
không báo đã kiểm tra trực tiếp bằng tài khoản production. Tiếp tục đối chiếu khi R17–R18.
Đây là mốc R07, chưa nghiệm thu nghiệp vụ hồ sơ/đo/xóa R08–R20.

**R07 = DONE**. Tiếp theo R08 — quản lý thành viên gia đình.
Đã đóng tab tạm và reset viewport; giữ nguyên dev server có sẵn.
