# Bàn giao và backlog sau R18

Cập nhật 04/12/2026. [Hướng dẫn người dùng](../../HUONG_DAN_SU_DUNG.md) · [Vận hành/rollback](../../FRONTEND_SWITCH.md) · [Minh chứng R18](evidence/R18/README.md).

## Bản phần mềm hiện hành

React gia đình INFINITY v3 / Roboto Slab. Python phục vụ release có manifest và checksum, cùng origin API 8600; `run.bat` và `run_react.bat` mở React, `run_legacy.bat` quay HTML gia đình. CLI không truyền frontend vẫn legacy để giữ tương thích script cũ. Không thay schema, credential, firmware, collector hay cờ lifecycle.

## Còn phải nghiệm thu thực tế

| Mục | Việc còn lại | Bằng chứng cần có |
|---|---|---|
| Tài khoản thật | Người dùng đăng nhập 8600, mở đúng hồ sơ/lịch sử và F5, đăng xuất | Vai trò, đúng hồ sơ, không lỗi; không ghi mật khẩu/cookie vào evidence |
| HOME thật (R16/R18) | Một collector An Tâm, thiết bị sẵn sàng, người giữ tay, START từ click, GPIO33, raw/ACK/kết quả | Request/session đối chiếu, đủ gói/SHA, không gắn nhầm người, lý do chất lượng; không ép số phải đạt |
| Zoom thật (R14) | Chrome/Edge zoom 200%, tám mục và menu thấp | Ảnh/UI zoom thật; viewport CSS thu nhỏ không thay mục này |

R18 giữ REVIEW cho bàn giao vận hành; phần mềm/build và tài liệu đã hoàn tất. Không nói toàn bộ thiết bị/độ chính xác y tế đã được xác nhận. R17 vẫn giữ bằng chứng chuyển/rollback đã chạy; không xóa giới hạn cũ bằng kết quả mới ở RAM.

## Nâng cấp sau, ngoài phạm vi bản này

- Thông báo khi đóng web/PWA; hiện không có service worker push, còi nhắc hoặc START tự động.
- Phân quyền riêng từng thành viên, mời tài khoản, chia sẻ hồ sơ có kiểm soát.
- Phân trang phía server cho lịch sử lớn hơn giới hạn 100 lượt/500 kết quả và xuất toàn bộ; hiện có thông báo truncated.
- Hiệu chuẩn/đối chiếu thiết bị tham chiếu cho SpO₂ và quy trình đo nhiệt phù hợp; rà soát chuyên môn bảng hỏi trước bất kỳ kết luận y khoa nào.
- Kiểm thử người dùng thật, màn hình cảm ứng, NVDA/VoiceOver; không tuyên bố chứng nhận WCAG từ kiểm tra DOM.
- Triển khai ngoài loopback cần HTTPS, vận hành/backup và đánh giá quyền truy cập riêng; không mở cổng Internet trong R18.
- Giám sát latency Atlas, MQTT/raw ACK trên mạng thật; benchmark loopback không đo phần này.

Không bật lifecycle thật hoặc purge dữ liệu để nghiệm thu giao diện. Requested/pending phải hiện đúng chưa hoàn tất; bản JSON đã tải không thể thu hồi.
