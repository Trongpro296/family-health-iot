# Phương án chia bài cho hai người — đã xác nhận và thực hiện

Nguồn là bản người dùng tự chỉnh font và bìa, còn 21 trang. Số nguồn dưới đây là vị trí thực trong PowerPoint hiện tại; trang cuối còn nhãn cũ22. Slide kiểm thử cũ21 đã được người dùng bỏ và không được đưa trở lại.

Đã backup nguyên trạng tại `D:/Project/IOT/presentation-output/backups/Signal_Lab_TruocKhiChia2Nguoi_20261109_221039.pptx`.

## Phần 1: người 1, tổng quan và cơ sở phân tích

| Trang mới dự kiến | Trang nguồn | Nội dung |
|---|---:|---|
| 1 | 1 | Bìa do người dùng đã sửa |
| 2 | 2 | Bài toán, mục tiêu và phạm vi |
| 3 | 3 | Kiến trúc toàn hệ thống |
| 4 | 5 | Một phiên dữ liệu |
| 5 | 15 | Giữ dữ liệu gốc để phân tích và đối chiếu |
| 6 | 16 | Tái dựng và kiểm tra chất lượng phiên |
| 7 | 17 | Ước tính nhịp mạch |
| 8 | 18 | SpO₂ thử nghiệm và nhiệt độ bề mặt |
| 9 | 20 | Quy trình kiểm chứng toàn tuyến |

## Phần 2: người 2, phần cứng và hiện thực phần mềm

| Trang mới dự kiến | Trang nguồn | Nội dung |
|---|---:|---|
| 10 | 4 | Phần cứng và kết nối |
| 11 | 6 | Vòng đời thiết bị hiện tại |
| 12 | 7 | Giám sát song song và ưu tiên báo động |
| 13 | 8 | Phát hiện nghi ngã và thao tác SOS |
| 14 | 9 | Lưu cảnh báo và xác nhận sự kiện |
| 15 | 10 | Yêu cầu tắt báo động từ web |
| 16 | 11 | LittleFS và phục hồi phiên |
| 17 | 12 | MQTT/TLS và hợp đồng gói PPG |
| 18 | 13 | Gửi lại an toàn nhờ lưu trước ACK |
| 19 | 14 | MongoDB và đường đọc dữ liệu |
| 20 | 19 | Dashboard và trải nghiệm sử dụng |
| 21 | 21 | Kết luận và hướng phát triển — đề xuất người 2 kết thúc để chỉ chuyển lượt một lần |

Người dùng đã xác nhận: “chắc chắn rồi, phần kết luận vẫn để người 2”. Đã áp dụng thứ tự trên để mỗi người trình bày một phần liên tục.

## Phạm vi sửa sau khi chốt

- Giữ 21 trang, font Inter/Roboto Condensed và các font khác đúng từng đối tượng hiện có; giữ bìa, hình, màu, nội dung và kích thước.
- Chỉ sắp thứ tự và sửa nhãn số/footer cho khớp vị trí1–21. Không tự khôi phục slide đã bỏ, thêm trang hoặc đổi font.
- Notes nguồn đi cùng trang; không tạo audio, không đổi animation/transition. Bản xuất phải giữ native source cho các đối tượng không sửa.
- Kiểm tra cùng-deck links và quan hệ notes sau reorder; render bản cuối để xác minh.
- Xuất file hai người riêng và hướng dẫn phân công; bản người dùng đang mở cùng bản backup được giữ nguyên.

Trạng thái: đã backup, sắp thứ tự, cập nhật số trang và xuất `Signal_Lab_2_Nguoi.pptx`. Đã đối chiếu native XML và ảnh render PowerPoint với bản người dùng sửa. Xem `QA_Report.md` và `PhanCong_ThuyetTrinh.md`.
