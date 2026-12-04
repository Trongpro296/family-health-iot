# Quyết định và rủi ro — kế hoạch gia đình v2

| Mục | Quyết định | Kiểm tra/giảm rủi ro |
|---|---|---|
| Sản phẩm | Theo dõi gia đình, không bác sĩ | Không chẩn đoán/kê thuốc hoặc bịa số khỏe mạnh |
| Backend | Giữ API nghiệp vụ gia đình đã có | R01 đối chiếu source, không làm lại MERN |
| React/JS/Tailwind | JSX JavaScript, Vite, Tailwind4 | Version/engines/lockfile chốt ở R04; không trộn config3 |
| Dev | Fixture RAM, chỉ demo, cookie riêng | Port không tách cookie; test không làm mất session production |
| Proxy | Host/Origin đúng nguồn dev | Rewrite đúng origin đã cho phép, không wildcard CORS |
| Scope | Session/site/member/visit/result | Abort/cache clear và guard response muộn, cả schema/waveform |
| Routine/intake | Hai schema tách biệt | Routine trống hợp lệ; intake vẫn chặn thiếu câu |
| Mutation | Event + stable operation_id/version | Không từ effect; lỗi reload sau commit không tạo ý định mới |
| History | Toàn thành viên, dataset giới hạn | Truncated rõ, 5/client page, request TTL không xóa result |
| Chart | Waveform lazy, trend gap | Không nối giá trị invalid/observed temp hoặc tải toàn bộ raw |
| Reminder | Chỉ khi mở web, UTC+7 | Snooze/ack/disable, không server query kéo dài idle |
| Privacy | Quyền site hiện có | Không giả quyền riêng/member; operator request khác admin approve |
| Deletion | Requested/pending/done riêng | Không tự bật lifecycle, không thử purge trên dữ liệu thật |
| Export | JSON có xác nhận/audit | Đúng member, không hứa thu hồi bản đã tải |
| Chuyển đổi | Switch React/HTML gia đình tại 8600 | Giữ public và API, kiểm tra active request/lease trước restart |
| Tiến độ | 20 nhiệm vụ, không chia người | Theo thứ tự tracker, R19/R20 trước kiểm thử cuối |
| Ước lượng | 104–151 giờ sơ bộ | Chốt lại sau R03/R10, không cam kết ngày |

Mọi thay đổi quyết định cần ngày/lý do/ảnh hưởng/evidence; không dùng phụ lục để giữ chỉ dẫn chính mâu thuẫn. Không reset source hoặc sửa .env đang hoạt động khi chỉ cập nhật kế hoạch.

## 03/12/2026 — Duyệt thiết kế INFINITY v3

Người dùng đã duyệt bản React theo INFINITY: màu đen/trắng/xám, Outfit/Roboto, sidebar viền, dashboard và bảng/form gọn. Đây là thiết kế chính thức, thay hướng thị giác v2; dùng [DESIGN.md](../DESIGN.md) khi triển khai R05–R20. [Minh chứng và xác nhận](evidence/INFINITY_REVIEW/README.md). Các nhiệm vụ nghiệp vụ giữ trạng thái riêng, không chuyển DONE do duyệt thiết kế.
