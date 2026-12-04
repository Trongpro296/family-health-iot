# Signal Lab — Thông tin và tài nguyên còn thiếu

Ngày 03/11/2026; cập nhật sau khi dựng và render đủ 18 slide. Đã chụp dashboard local ở nguồn Minh họa; các tài nguyên phần cứng còn thiếu được ghi rõ dưới đây.

| Tài nguyên/thông tin | Trạng thái | Slide liên quan | Phương án hiện tại |
|---|---|---|---|
| Tên đề tài | Đã duyệt kế hoạch dùng tên Signal Lab đề xuất, không có tên thay thế | 1,18 | Giữ tên trong Plan_Review.md; hook bìa mới “Thu thập, lưu trữ và phân tích tín hiệu theo phiên” |
| Trường/khoa/học phần | Chưa được xác nhận cho bài IoT | 1 | Placeholder; không chép PTIT hoặc INT1342 từ mẫu |
| Giảng viên, nhóm, thành viên, mã SV | Chưa có | 1 | Placeholder dễ thay; không gán tác giả module |
| Logo được phép sử dụng | Chưa có | 1/footer nếu cần | Dùng chữ Signal Lab; logo trong mẫu không được mặc định kế thừa |
| Ảnh mạch/mô hình thật | Chưa có ảnh dự án trong nguồn đã kiểm kê | 4,16 | Slide 2 đã có ảnh dashboard Minh họa; slide 4 dùng sơ đồ kết nối đúng code và ghi rõ chưa có ảnh mô hình |
| Model board/module thực tế và nguồn cấp | Firmware hướng đến ESP32/WROOM, chưa có ảnh xác nhận module | 4 | Chỉ ghi GPIO/bus/địa chỉ có code; không tự chốt VIN mọi module |
| Screenshot dashboard | Đã chụp ứng dụng local ngày 03/11, 1440 × 900 | 2,15 | `images/dashboard-demo.png`, nguồn Minh họa có nhãn; không phải phiên cảm biến thật |
| Screenshot raw/processed của phiên thật | Chưa có | 11,12,15 | Sơ đồ hoặc dữ liệu tổng hợp ghi nhãn; không coi là số đo người |
| Serial/Collector/MongoDB/dashboard cùng session | Chưa có gói bằng chứng | 16 | Ưu tiên bộ ảnh/log cùng một phiên thật; hiện dùng “Quy trình kiểm chứng toàn tuyến”, walkthrough40s, nhãn chưa xác minh phần cứng |
| Kết quả cắt nguồn, mất ACK, mạng, CRC | Có code và kịch bản, chưa có thực nghiệm trong lượt này | 7,9,16,17 | Ghi phạm vi cần thử; không tạo log hay tỷ lệ thành công |
| Độ chính xác BPM/SpO₂/nhiệt độ | Chưa có dữ liệu đối chiếu người/thiết bị tham chiếu | 13,14,17 | Trình bày thuật toán và giới hạn; không báo MAE/RMSE/bias tự tạo |
| Dòng điện, pin, timing thực, e2e latency | Chưa có phép đo | 5,6,17 | Dùng thông số danh định từ code, không dùng như kết quả đo |
| Deployment MongoDB thực tế | Repo hỗ trợ URI local hoặc Atlas, chưa đọc cấu hình riêng | 3,10,16 | Ghi MongoDB; bổ sung Atlas/local khi người dùng xác nhận |
| Font | Đã duyệt Arial/Arial Narrow đang có; Inter/Roboto Condensed không còn là tài nguyên chờ | Toàn bài | Arial nội dung, Arial Narrow tiêu đề, giữ phong cách mẫu |
| Phương án trình bày toàn tuyến | Đã duyệt walkthrough40s, chưa bố trí live demo | 16,thời lượng | Dùng bộ ảnh/log cùng phiên khi có; nếu chưa có, trình bày quy trình kiểm chứng có nhãn |

## Có thể tiếp tục mà không cần chờ ảnh thật

- Phân tích code, viết nội dung và bảng bằng chứng.
- Đã dựng sơ đồ đúng code và bổ sung ảnh giao diện cục bộ có nhãn.
- Giữ placeholder thông tin bìa.
- Dùng slide 16 “Quy trình kiểm chứng toàn tuyến” khi chưa có log phần cứng; walkthrough40s, chưa live demo.

## Tài nguyên từ PPTX mẫu không dùng làm bằng chứng dự án

`image1.png` là logo trường; các ảnh còn lại là sơ đồ/mockup quản lý thư viện. Chúng hiện tồn tại do công cụ intake sao chép, chỉ phục vụ phân tích mẫu. Không đưa chúng vào hình IoT hoặc nhận là screenshot/ảnh mạch Signal Lab.

## Nội dung người dùng có thể bổ sung sau

Ưu tiên thông tin bìa, ảnh toàn mạch và một bộ ảnh/log cùng session cho slide 16. Ảnh dashboard Minh họa đã có ở slide 2 và 15. Mọi ảnh/log bổ sung cần che thông tin riêng; chỉ cần xác nhận Atlas/local, không cần gửi mật khẩu hay file cấu hình riêng.
