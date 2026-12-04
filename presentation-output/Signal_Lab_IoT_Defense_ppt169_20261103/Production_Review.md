# Signal Lab — Phương án sản xuất slide

Trạng thái: **người dùng đã xác nhận “A” trong chat; Stage 2 hoàn tất**. Các thông số của phương án A dưới đây là đầu vào sản xuất, giữ kế hoạch nội dung đã duyệt. Không tạo biên nhận Confirm UI thay cho xác nhận trong chat.

## Những quyết định đã giữ nguyên

- 18 slide chính, đúng thứ tự trong `Slide_Outline.md`; tổng lời trình bày mục tiêu 805 giây (13 phút 25 giây).
- Tiếng Việt, thuyết trình trực tiếp, khung 16:9 1280 × 720.
- Bìa giữ hook “Thu thập, lưu trữ và phân tích tín hiệu theo phiên” và placeholder thông tin trường, môn, nhóm, giảng viên.
- Slide 2 ưu tiên hình dashboard; ảnh minh họa ứng dụng phải ghi rõ nguồn Minh họa. Thiếu ảnh thì ghi rõ tại vị trí hình, không thêm trang.
- Slide 6–9 phân vai vòng đời → lưu/phục hồi → giao thức → gửi lại/ACK.
- Slide 11–14 theo thứ tự giữ raw/hai nhánh → tái dựng → BPM → SpO₂/nhiệt độ; phiên bản và ngưỡng dài nằm trong notes.
- Slide 16 là “Quy trình kiểm chứng toàn tuyến”, walkthrough 40 giây; chưa có bộ bằng chứng cùng phiên thật, chưa bố trí live demo.
- Dựa trên mã nguồn và kết quả test đã lưu; không tạo số liệu phần cứng hoặc số liệu lâm sàng.

## Ba cách thể hiện trong cùng phong cách đã duyệt

Ba phương án dưới đây giữ cùng nội dung, thứ tự, palette và font. Khác biệt nằm ở cách tổ chức hình, dẫn hướng và phân cấp thông tin. Cả ba là thiết kế custom suy từ bài toán và mẫu người dùng; không dùng cơ sở catalog bổ sung.

### A. Sơ đồ kỹ thuật theo phong cách mẫu — đề xuất chọn

- `mode: custom`: mỗi trang giải quyết một câu hỏi của hội đồng, nối thiết kế với hành vi trong code và giới hạn bằng chứng. Tuân thủ nguyên trạng hàng đợi 18 trang đã duyệt.
- `visual_style: custom`: bìa có mảng đỏ lớn và chữ trắng; trang nội dung nền trắng, nhãn số nhỏ, tiêu đề đỏ, đường footer mảnh. Sơ đồ chiếm vùng chính khi cần diễn tả quan hệ, có chú thích ngắn ở cạnh dưới; không đóng mọi đơn vị vào cùng một kiểu hộp. Các trang waveform, sequence và đối chiếu dùng cấu trúc riêng phù hợp nội dung.
- `image_strategy.rendering: custom`: screenshot thật đặt trong khung giao diện nhẹ, giữ nguyên nội dung ứng dụng và có nhãn nguồn; sơ đồ phần cứng suy từ code phải ghi là sơ đồ kết nối. Ảnh vắng được để placeholder rõ ràng. Không dùng hình tạo sinh làm bằng chứng.
- Nhịp thị giác: sơ đồ toàn tuyến lớn ở trang 3; trạng thái ở trang 6; tuyến lưu tệp ở trang 7; sequence ở trang 9; phân nhánh ở trang 11; xử lý tín hiệu ở trang 12–14; ảnh giao diện ở trang 15; bảng bằng chứng ở trang 17.
- Lý do đề xuất: gần mẫu người dùng, đủ diện tích cho chữ tiếng Việt và sơ đồ kỹ thuật, thuận tiện chỉnh sửa và bảo vệ trước hội đồng.

### B. Tuyến dữ liệu xuyên suốt

- `mode: custom`: giữ 18 trang nhưng dẫn chuyện bằng vị trí của một phiên dữ liệu trong hệ thống; câu chuyển trang nhấn mạnh phiên đi đâu và điều kiện để chuyển bước.
- `visual_style: custom`: bìa đỏ như mẫu; trang kỹ thuật có thanh tuyến thu → lưu → truyền → phân tích ở cạnh trên, vị trí hiện tại được đánh dấu. Vùng nội dung chính dùng tuyến ngang, nhánh và chú thích gắn trực tiếp vào đối tượng; trang 11 tách thành hai làn xử lý. Thanh tuyến không thay thế tiêu đề và số slide.
- `image_strategy.rendering: custom`: screenshot được đặt ở điểm cuối tuyến để đối chiếu với đầu vào; một ảnh được cắt theo chức năng đang giải thích, luôn có nhãn Minh họa khi nguồn là demo. Hình thiếu có placeholder.
- Khác biệt thực tế: dẫn hướng liên tục trên nhiều trang và ưu tiên sơ đồ các làn, thay vì nhịp tiêu đề/sơ đồ độc lập của A. Có thể làm chật vùng trên của các trang nhiều quan hệ.

### C. Hồ sơ bằng chứng của hệ thống

- `mode: custom`: giữ thứ tự đã duyệt; từng trang phân biệt điều code thực hiện, bằng chứng hiện có và giới hạn cần nêu khi bảo vệ.
- `visual_style: custom`: bìa đỏ như mẫu; nội dung tổ chức vùng sơ đồ lớn bên trái và vùng kết luận/bằng chứng hẹp bên phải, có nhãn chữ “Thiết kế”, “Đã kiểm tra” hoặc “Cần kiểm chứng” tùy trang. Tài liệu/nguồn chi tiết chuyển sang notes; không đưa danh sách file dài lên slide.
- `image_strategy.rendering: custom`: ảnh/log thật được trình bày như tài liệu đối chiếu, kèm nguồn và trạng thái; ảnh demo chỉ giải thích UI. Hình thiếu có placeholder rõ ràng.
- Khác biệt thực tế: ưu tiên đọc đối chiếu và mức độ khẳng định; ít bề ngang cho sơ đồ hơn A, phù hợp khi hội đồng cần xem bằng chứng lâu hơn thời lượng thuyết trình hiện tại.

## Thông số chung của cả ba phương án

| Thuộc tính | Giá trị đề xuất sản xuất |
|---|---|
| Background | `#FFFFFF` |
| Secondary background | `#FFF4F5`, vùng trung tính `#F8F9FB` |
| Primary | `#CF2444` |
| Accent | `#CF2444` |
| Secondary accent | `#587A89` |
| Body text | `#263444` |
| Secondary text / divider | `#65727E` / `#EAD8DE` |
| Font heading | Arial Narrow Bold, CSS `Arial Narrow, Arial, sans-serif` |
| Font body và tiếng Anh | Arial, CSS `Arial, sans-serif` |
| Typography fixed | `true`; giữ cả ba phương án như người dùng đã duyệt |
| Cỡ nền nội dung | 28 px = 21 pt; tiêu đề 40–45 px = 30–33,75 pt; nhãn sơ đồ 24 px = 18 pt; hiệu chỉnh đo chữ trước khi vẽ |
| Reading mode | `presentation`: ý chính trên trang, giải thích và chi tiết kỹ thuật trong notes |
| Icon | Thư viện `tabler-outline`, nét 2; chỉ hỗ trợ nhận dạng bộ phận, nhãn chữ luôn đủ nghĩa |
| Image sources | Screenshot local của ứng dụng ở chế độ Minh họa; hình người dùng cung cấp nếu có; placeholder cho tài nguyên thiếu. Không tải ảnh web hoặc tạo ảnh AI |

## Cơ chế sản xuất đề xuất

- `generation_mode: continuous`: sau xác nhận này, tiếp tục trọn quá trình tạo, kiểm tra và xuất, không chia phiên bắt buộc.
- `design_spec_depth: complete`: lưu đủ nội dung và quan hệ của toàn bộ 18 trang để đối chiếu với code.
- `refine_spec: false`: không yêu cầu một vòng duyệt Design Spec riêng.
- Speaker notes: bật, tiếng Việt, phân bổ theo thời lượng từng trang; nhúng vào PPTX và xuất `Speaker_Notes.md`. Tham chiếu nguồn/phiên bản/ngưỡng dài nằm trong notes.
- Custom animations: tắt. Narration audio: tắt. Không tạo video hoặc live demo.
- Sơ đồ, text, hình khối, mũi tên và bảng ưu tiên đối tượng PowerPoint chỉnh sửa được; ảnh dashboard là raster. Không biến toàn bộ slide thành ảnh phẳng.
- Chưa thêm phụ lục slide ở lần sản xuất này; chi tiết bổ trợ nằm trong notes và tài liệu nguồn, giữ đúng 18 slide.
- Kiểm tra đủ 18 trang: tràn/cắt chữ, dấu tiếng Việt, độ tương phản, thứ tự sơ đồ, nội dung bằng chứng, số trang, notes; render toàn bộ PPTX để xem và sửa trước bàn giao.
- Không chạy Collector, Simulator, khởi tạo dữ liệu MongoDB, nạp firmware hoặc đổi dịch vụ. Screenshot chỉ dùng UI local ở nguồn Minh họa.

## Đầu ra sau xác nhận

`Signal_Lab_IoT_Defense.pptx`, `Slide_Outline.md`, `Speaker_Notes.md`, `Source_Evidence.md`, `Missing_Assets.md`, `QA_Report.md` và preview trong workspace hiện tại. Những hạn chế QA thực tế sẽ được ghi rõ, không ghi đạt khi chưa kiểm tra.

**Đề xuất xác nhận: phương án A và các thông số sản xuất nêu trên.** Kế hoạch nội dung đã duyệt không được mở lại bởi bước này. Sau khi người dùng xác nhận Stage 2, mới tạo Design Spec, lock, tài nguyên và các trang slide.
