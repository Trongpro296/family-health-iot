# Phạm vi website React — theo dõi sức khỏe gia đình

## Mục đích

An Tâm giúp gia đình chọn đúng thành viên, đo/ghi nhận chỉ số và hoàn cảnh, xem lịch sử và quản lý dữ liệu. Nhịp mạch/SpO₂ là ước tính; nhiệt là nhiệt độ bề mặt. Không chẩn đoán, kê thuốc, tự khẳng định khỏe mạnh hoặc thay thế bác sĩ.

Nguồn parity là website gia đình v1 trong `health_portal/public/`, API Python và [minh chứng triển khai](../../../docs/THEO_DOI_GIA_DINH_DAY_DU_V1.md). Bản React phải chuyển đủ hành vi dưới đây.

| Nhóm | Yêu cầu bắt buộc | Nhiệm vụ |
|---|---|---|
| Thành viên | Thẻ chọn ở đầu tổng quan; tên/sinh/mã/lần đo gần nhất; consent; Đang theo dõi luôn rõ; đổi người dọn scope | R08, R13 |
| Đo định kỳ | family-routine-v1, ghi chú đều tùy chọn, xác nhận đúng người; tạo theo dõi không tự START | R09 |
| Tình trạng | respiratory-intake-draft-v1 riêng; giữ bốn trạng thái trả lời, nhánh ẩn, lưu nháp/review/version; không bắt mọi lần đo qua nhánh này | R09 |
| Đo tập trung | Probe đúng command mới, mode/clock/busy/stale/control flag, operation_id, 8 pha, GPIO33, hủy có xác nhận, refresh tiếp tục | R10 |
| Kết quả | Đúng người/request/session/assignment; số thiếu là —; median nhiệt chưa ổn định có cảnh báo, technical_valid/outcome không đổi | R11 |
| Nhật ký | Hoàn cảnh/thời điểm/cảm nhận sau đo, version/audit, không sửa input/result và không lưu khi còn active request | R11 |
| Lịch sử | Toàn thành viên trong giới hạn API, lọc ngày UTC+7, 5 phiên/trang, mở đúng detail ở đầu, back giữ ngày/trang; kết quả còn sau request TTL | R11 |
| Biểu đồ | Waveform thu gọn/lazy, đủ 4 chart và raw/filtered; trend theo ngày chỉ nối số đủ kỹ thuật, ngắt tại phiên kém | R12 |
| Lịch nhắc | Theo người, giờ/ngày UTC+7, enabled/hoãn15phút/bỏhômnay; chỉ nhắc khi mở web, đã đo hoàn tất hôm nay thì ẩn | R19 |
| Hiểu kết quả | Giải thích đơn vị/ước tính/bề mặt/thiếu chất lượng, hướng dẫn thao tác và phạm vi | R20 |
| Dữ liệu/quyền | Nói đúng operator/admin cùng site; xuất JSON có xác nhận; request xóa khác job pending và done, admin phê duyệt | R20 |
| Nền chung | Cookie/CSRF, demo riêng, route/keyboard/mobile, chống race/đo trùng, form không mất do mạng lỗi | R04–R07, R14–R16 |

## Giới hạn hiện có cần giữ đúng

- GET family tối đa 100 hồ sơ, tìm patients hiện 50; không giả tổng toàn DB.
- Family history tối đa 100 lần theo dõi/500 hàng kết quả gần nhất trước chọn revision; đọc truncated/limit từ response. Không giả server pagination chưa có.
- Cùng site có quyền theo role hiện hành; chưa có chia sẻ/quyền riêng theo từng thành viên hoặc tenant hộ gia đình mới.
- Nhắc là banner trong website đang mở, không push/automation nền, không tự START/phát còi.
- Lifecycle theo cờ server; không bật để trình diễn hoặc báo đã xóa khi mới gửi yêu cầu.

## Ngoài phạm vi chuyển React

Không thay firmware, ngưỡng/thuật toán đo, schema cũ, ACL broker hoặc collector. Backend nghiệp vụ gia đình đã có, chỉ thêm fixture dev/integration phục vụ build nếu cần. Không chuyển sang MERN/Express, không public hosting, không thêm AI chẩn đoán/kê thuốc. Dark mode, PDF và push đóng trang có thể được xem xét bằng nhiệm vụ mới sau nghiệm thu, không trộn vào MVP.
