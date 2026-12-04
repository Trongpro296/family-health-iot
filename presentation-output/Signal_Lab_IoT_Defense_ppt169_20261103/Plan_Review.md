# Signal Lab — Kế hoạch bài bảo vệ đã duyệt và cập nhật

Ngày phân tích: **03/11/2026**. Mã nguồn được kiểm tra: **commit `2d28146`**, không có thay đổi tracked khi bắt đầu.

**Trạng thái sản xuất: người dùng đã xác nhận phương án A. Đã dựng 18 slide, nhúng 18 speaker notes, render bằng PowerPoint và xuất PDF preview ngày 03/11/2026.** Các phần phân tích và câu ghi “chưa” ở dưới là bản ghi của thời điểm duyệt kế hoạch; trạng thái bàn giao cuối nằm trong [QA_Report.md](QA_Report.md), tài nguyên hiện tại nằm trong [Missing_Assets.md](Missing_Assets.md).

## 1. Mục tiêu truyền đạt đã duyệt

| Nội dung | Kế hoạch cập nhật |
|---|---|
| Tên đề tài | SIGNAL LAB — HỆ THỐNG IoT THU THẬP VÀ PHÂN TÍCH TÍN HIỆU PPG, NHIỆT ĐỘ THEO PHIÊN |
| Ngôn ngữ | Tiếng Việt, `vi-VN`; giữ thuật ngữ kỹ thuật cần thiết |
| Người nghe | Giảng viên và hội đồng đánh giá đồ án IoT/CNTT |
| Mục đích | Giải thích lựa chọn thiết kế và chứng minh mức độ hiện thực bằng code, test; làm rõ phần chưa kiểm chứng |
| Kết quả mong muốn | Hội đồng hiểu được toàn tuyến, cơ chế lưu trước ACK, hai nhánh phân tích và giới hạn của ước tính |
| Thông điệp trung tâm | Thu và bảo toàn dữ liệu theo phiên; phân tích có điều kiện chất lượng; mức độ khẳng định đi theo bằng chứng |
| Bối cảnh | Thuyết trình trực tiếp 12–15 phút; phụ lục để trả lời phản biện |
| Sử dụng sau buổi trình bày | Lưu cùng mã nguồn để bàn giao và giải thích phiên bản được bảo vệ |
| Canvas | 16:9, `ppt169`, 1280 × 720 |
| Cách dùng mẫu | `free_design`: tạo bài mới theo phong cách nhìn thấy của PPTX; không dùng workspace template, không giữ nguyên 31 trang |
| Phạm vi thay đổi nội dung | Tổ chức lại kiến thức từ repository, giữ đúng tính năng và giới hạn; không kế thừa nội dung quản lý thư viện |
| Nội dung | 18 slide chính, tổng 13 phút 25 giây, trong mục tiêu 12–15 phút; chưa chuyển thành Design Spec sản xuất |

Phạm vi và các điều chỉnh dưới đây được ghi nhận từ xác nhận trực tiếp của người dùng trong chat. Lượt cập nhật này chỉ sửa tài liệu kế hoạch và tham chiếu; chưa tạo slide, notes sản xuất hoặc PPTX. Các gate sản xuất còn lại của workflow chưa được coi là đã hoàn tất.

## 2. Những gì code hiện tại thực hiện

Hệ thống gồm ESP32 với MAX30102 và GY-906/MLX90614, truyền MQTT/TLS đến Collector Python, lưu MongoDB và xem qua Streamlit. Mỗi phiên danh định 1.500 cặp RED/IR ở đầu ra 100 Hz, chia 30 gói × 50 cặp; nhiệt độ đọc khoảng mỗi giây.

Thiết bị ưu tiên gửi phiên tồn trước khi thu mới, ghi phiên hoàn tất vào LittleFS, gửi lại gói chưa ACK và chỉ xóa tệp sau đủ xác nhận. Collector lưu `raw_inbox` với `w=1, j=True`, phát ACK rồi mới projection sang `raw_timeseries`. Mô hình hiện tại yêu cầu một Collector.

`frames.py` tái dựng và kiểm tra cấu trúc phiên. `preprocess.py` tạo bản IQR/rolling/delta/Min–Max và lưu riêng. `physiology.py` dùng raw để tính nhịp mạch bằng đỉnh + tự tương quan, SpO₂ theo RMS ratio và đa thức tham khảo; chạy khi xem, không tự ghi các ước tính vào MongoDB. Nhiệt độ bề mặt được tổng hợp bằng trung vị các lần đọc phân biệt.

Những giới hạn phải xuất hiện trên slide: phiên RAM có thể mất khi cắt nguồn; không theo dõi liên tục; SpO₂ chưa hiệu chuẩn; nhiệt độ bề mặt không phải thân nhiệt trung tâm; dashboard local chưa phải website công khai; chưa có bằng chứng đo người hoặc thử lỗi phần cứng trong nguồn được cung cấp.

## 3. Đối chiếu tài liệu và code

| Điểm đối chiếu | Kết quả và ảnh hưởng lên slide |
|---|---|
| Phiên bản repository | HEAD vẫn `2d28146`, trùng mốc của tài liệu tổng quan; đã kiểm tra lại, không chỉ mặc định theo tài liệu |
| Nội dung tổng quan | Không thấy khác biệt chức năng chính so với code được kiểm tra |
| Thứ tự ACK và projection | Docstring đầu `collector.py` viết projection trước ACK, nhưng callback thực tế gọi `save_raw` → publish ACK → `project_pending`. Sơ đồ dùng thứ tự thực tế |
| MongoDB local/Atlas | Một số hướng dẫn backend/MQTT mô tả local, README chính và hướng dẫn tổng hợp có phương án Atlas. Code chọn qua URI. Slide ghi MongoDB; môi trường thực tế chờ xác nhận, không đọc cấu hình bí mật |
| Tài liệu nghiên cứu cũ | Có các thuật toán/phương án đề xuất chưa phải triển khai. Slide chỉ mô tả baseline trong `physiology.py`, không nhận đã dùng Elgendi/MSPTD |
| Kết quả test ngày 02/11 | Là kết quả lịch sử. Lần này chạy lại ngày 03/11, có log mới: 25 unittest và script UI đều đạt |
| Gói nhận hợp lệ và chỉ số hợp lệ | Validator kiểm tra cấu trúc không đồng nghĩa quality gate PPG đạt. Slide 11 giới thiệu giữ raw/hai nhánh; slide 12–14 tách tái dựng, BPM và SpO₂/nhiệt độ |

## 4. Phân tích thiết kế mẫu bằng dữ liệu và preview

Đã thực hiện attribution guard của PPT Master thành công, chuyển PPTX sang Markdown, chạy intake và render 31 trang mẫu bằng PowerPoint mở chỉ đọc, không hiện cửa sổ. Đã xem hai contact sheet và mở riêng các slide 1, 7, 19, 27 để kiểm tra bìa, quy trình, sơ đồ và ảnh giao diện.

### 4.1. Ngôn ngữ trình bày thực tế

- 31 slide, 16:9, intake đo được 1280 × 720 px.
- Mẫu dùng nền trắng; tiêu đề và nhãn nhấn đỏ; phần chuyển chương có mảng đỏ lớn, chữ trắng. Trang chuyển phần xuất hiện ở slide 8, 16 và 22.
- Phần lớn trang có nhãn đánh số ở trái tiêu đề, logo góc phải, footer đường mảnh và số trang.
- Các dạng bố cục gồm chỉ số lớn, quy trình ngang, hai cột so sánh, ba khối kiến trúc, bảng, sơ đồ lớn và ảnh giao diện có chú thích.
- Mẫu có các trang sơ đồ chữ nhỏ cần phóng to; bài mới cần giản lược sơ đồ hoặc đưa chi tiết sang phụ lục thay vì giữ mật độ đó.

### 4.2. Theme không phản ánh định dạng trực tiếp

| Thuộc tính | Trong theme | Trên đối tượng/preview |
|---|---|---|
| Font | Calibri | Inter và Roboto Condensed |
| Màu nhấn | Xanh `#4F81BD` | Đỏ `#CF2444` |
| Chữ chính | Theme mặc định | Đậm `#263444` |
| Nền phụ/đường | Theme Office cũ | `#EAD8DE`, `#FFF4F5`, `#F8F9FB` |

Thống kê trực tiếp: Inter xuất hiện 300 lần, Roboto Condensed 267; các màu đỏ/chữ đậm/hồng nhạt được intake và XML trực tiếp cùng ghi nhận. Cỡ chữ trực tiếp thường thấy 16–18 pt, tiêu đề nhiều trang 30 pt; bài mới đề xuất tăng nội dung chính lên 20–22 pt cho thuyết trình.

Windows InstalledFontCollection hiện thấy Arial và Arial Narrow, không thấy Inter/Roboto Condensed. Trong gói mẫu cũng không có phần nhúng `ppt/fonts/`. Preview PowerPoint có thể đã dùng font thay thế; không coi preview là bằng chứng font gốc có trên máy hoặc đã nhúng.

### 4.3. Thiết kế kế thừa và điều chỉnh đã duyệt

| Thành phần | Kế hoạch cập nhật |
|---|---|
| Màu | Nền `#FFFFFF`; đỏ nhấn `#CF2444`; chữ `#263444`; chữ phụ `#65727E`; nền phụ `#FFF4F5`/`#F8F9FB`; đường `#EAD8DE` |
| Font | Đã duyệt Arial Narrow Bold cho tiêu đề và Arial cho nội dung |
| Cỡ chữ | Tiêu đề 30–34 pt, nội dung 20–22 pt, nhãn sơ đồ 16–18 pt; chú thích ngắn tách biệt với nội dung chính |
| Bìa | Mảng đỏ theo mẫu, SIGNAL LAB là điểm nhìn chính; hook “Thu thập, lưu trữ và phân tích tín hiệu theo phiên”; tên đề tài đầy đủ ở phụ đề native. Nội dung ACK chuyển vào phần kỹ thuật |
| Hình sản phẩm đầu bài | Ưu tiên ảnh dashboard hoặc mô hình thật ở slide 2; slide 3 giải thích kiến trúc và có thể dùng thumbnail cùng nguồn nếu phù hợp. Chưa có ảnh: đánh dấu “Cần bổ sung ảnh dashboard/mô hình” ngay vị trí dự kiến, không thêm slide |
| Tiêu đề/footer | Giữ nhịp tiêu đề, đường mảnh và số trang; footer mới “SIGNAL LAB • IoT PPG & NHIỆT ĐỘ” |
| Logo/thông tin trường | Chỉ dùng khi được cung cấp/xác nhận; hiện dùng placeholder văn bản, không mang logo PTIT từ mẫu |
| Nhịp bài | Bìa → bài toán có hình sản phẩm → toàn tuyến → thiết bị/bảo toàn/truyền/ACK → giữ raw và hai nhánh → tái dựng → BPM → SpO₂/nhiệt độ → giao diện/bằng chứng → kết luận. Giữ 18 trang chính |
| Sơ đồ | Hướng raw và ACK có nhãn, ACK nét đứt; projection và nhánh phân tích có tên, không chỉ phân biệt bằng màu |
| Hình ảnh | Ảnh được cung cấp hoặc screenshot ứng dụng thật có nhãn nguồn; không cần ảnh AI để thay chứng cứ |
| Mức chỉnh sửa | Văn bản, hộp, mũi tên, timeline và sequence ưu tiên native. Ảnh mạch/screenshot giữ dạng raster; icon SVG tùy khả năng exporter |
| Hiệu ứng | Chưa đề xuất hiệu ứng đối tượng phức tạp hoặc âm thanh; ưu tiên trình bày rõ ở trạng thái tĩnh |

Các hình trích từ mẫu (logo, sơ đồ lớp, mockup thư viện) chỉ phục vụ phân tích mẫu. Chúng không phải tài nguyên được chọn cho bài Signal Lab, dù công cụ intake đã sao chép vào thư mục images.

## 5. Nội dung 18 slide và thời lượng

Chi tiết thông điệp, ý chính, hình thức, nguồn và phần thiếu của từng slide nằm trong [Slide_Outline.md](Slide_Outline.md).

| Slide | Tiêu đề rút gọn | Giây |
|---|---|---:|
| 1 | Signal Lab — tên đề tài | 25 |
| 2 | Bài toán, mục tiêu và phạm vi | 40 |
| 3 | Kiến trúc toàn hệ thống | 50 |
| 4 | Phần cứng và kết nối | 40 |
| 5 | Một phiên dữ liệu | 45 |
| 6 | Vòng đời thiết bị | 50 |
| 7 | LittleFS và phục hồi | 45 |
| 8 | MQTT/TLS và hợp đồng gói | 40 |
| 9 | Gửi lại an toàn nhờ lưu trước ACK | 60 |
| 10 | MongoDB và đường đọc dữ liệu | 45 |
| 11 | Giữ dữ liệu gốc để phân tích và đối chiếu | 35 |
| 12 | Tái dựng và chất lượng phiên | 45 |
| 13 | Ước tính nhịp mạch | 55 |
| 14 | SpO₂ thử nghiệm và nhiệt độ | 55 |
| 15 | Dashboard và trải nghiệm | 45 |
| 16 | Quy trình kiểm chứng toàn tuyến | 40 |
| 17 | Kiểm thử và giới hạn bằng chứng | 55 |
| 18 | Kết luận và hướng phát triển | 35 |
| **Tổng** | **13 phút 25 giây** | **805** |

Slide 16 ưu tiên ảnh/log từ cùng một phiên thật. Hiện chưa có bộ bằng chứng này nên dùng tên “Quy trình kiểm chứng toàn tuyến”, walkthrough 40 giây và nhãn chưa xác minh phần cứng. Chưa bố trí live demo; không tạo log hoặc ghép các phiên khác nhau làm bằng chứng toàn tuyến.

### Phân vai slide 6–9 để tránh lặp

| Slide | Câu hỏi riêng cần trả lời | Nội dung dành cho trang khác |
|---|---|---|
| 6 — Vòng đời thiết bị | Thiết bị đi qua các trạng thái nào trong một lượt chạy? | Định dạng tệp/CRC ở slide 7; topic/QoS ở slide 8; retry/ACK chi tiết ở slide 9 |
| 7 — Lưu và phục hồi | Phiên đi từ RAM sang tệp hợp lệ và được giữ qua khởi động lại như thế nào? | Không giải thích lại giao thức truyền hoặc sequence ACK |
| 8 — Giao thức truyền | Các bên trao đổi gì qua topic nào, QoS và TLS ra sao? | Không lặp lập luận lưu trước ACK hoặc cơ chế loại trùng |
| 9 — Gửi lại và ACK | Sau lỗi truyền/ACK, điều gì cho phép thử lại và xác nhận lưu? | Không vẽ lại toàn bộ vòng đời thiết bị hoặc giải thích CRC |

Trong cụm slide 11–14, tên phiên bản thuật toán, hệ số/ngưỡng chi tiết và danh sách biến đổi dài chuyển sang notes/phụ lục. Slide chính giữ mục đích hai nhánh, nguyên tắc giữ raw, luồng xử lý và giới hạn thiết yếu.

Phụ lục đề xuất 3–4 trang ngoài 18 trang chính: payload/ACK; công thức và quality gates; collection/index/TTL; bảng ca thử và câu hỏi phản biện. Chưa đóng băng số trang phụ lục.

Gợi ý chia phần theo cụm chuyên môn, chưa gán tên: phần cứng/firmware; truyền và lưu; thuật toán; dashboard/kiểm thử. Không suy ra ai đã viết module nào.

## 6. Kiểm thử được thực hiện ở lượt phân tích ngày 03/11/2026

- Chạy `-B -m unittest discover -s tests -v`: **25/25 đạt**, log ghi thời gian 1,279 giây cho bộ test, không phải thời gian xử lý một phiên.
- Chạy riêng `-B tests/test_ui.py`: **đạt**, kiểm tra ba thẻ, ba tab, nhãn minh họa và giới hạn lâm sàng hiển thị.
- Dùng Python 3.12.14 trong môi trường riêng đã tồn tại tại `report-work/report-test-env`; dependency được lưu trong analysis. Không nhận đây là môi trường firmware hay môi trường cloud triển khai.
- Không chạy Collector, Simulator, khởi tạo MongoDB, nạp firmware hoặc đổi cấu hình dịch vụ.
- Chưa chạy phần cứng, chưa đo độ trễ toàn tuyến, dòng điện, thời lượng pin hoặc độ chính xác trên người.

Log: [unittest](analysis/unit-tests-2026-11-03.log), [UI](analysis/ui-tests-2026-11-03.log), [metadata lần chạy](analysis/test-run.json), [dependency](analysis/test-environment.txt). Lượt chỉnh kế hoạch này không chạy lại bộ test hoặc phát sinh kết quả phần cứng mới.

## 7. Thông tin và tài nguyên cần bổ sung

Chi tiết nằm trong [Missing_Assets.md](Missing_Assets.md). Có thể tiếp tục với placeholder cho thông tin bìa và với sơ đồ suy từ code cho phần cứng. Không thể thay log phần cứng/ảnh thật bằng số liệu tự tạo.

Ưu tiên bổ sung: ảnh dashboard/mô hình cho slide 2–3; thông tin bìa; ảnh mạch; screenshot MongoDB/dashboard/Serial đã che thông tin riêng của cùng session và log chạy đầy đủ. Nguồn Minh họa có thể dùng làm ảnh giao diện có nhãn, không thay thế bằng chứng phiên thật. Khi thiếu bộ ảnh/log cùng phiên, slide 16 giữ quy trình kiểm chứng bằng walkthrough, chưa bố trí live demo.

## 8. Xác nhận của người dùng và sáu điều chỉnh đã áp dụng

1. Bìa dùng hook “Thu thập, lưu trữ và phân tích tín hiệu theo phiên”; nội dung ACK ở phần kỹ thuật.
2. Thêm ảnh dashboard hoặc mô hình ở phần mở đầu slide 2–3, ưu tiên slide 2; thiếu ảnh được ghi rõ, không tăng số trang.
3. Slide 6–9 lần lượt phụ trách vòng đời thiết bị → lưu và phục hồi → giao thức truyền → gửi lại và ACK, theo ranh giới ở mục 5.
4. Cụm mới: slide 11 “Giữ dữ liệu gốc để phân tích và đối chiếu” → slide 12 tái dựng → slide 13 BPM → slide 14 SpO₂/nhiệt độ. Thời lượng đi theo nội dung được chuyển; tên phiên bản và chi tiết dài dành cho notes/phụ lục.
5. Slide 16 ưu tiên bằng chứng cùng phiên thật; do chưa có, tên hiện tại là “Quy trình kiểm chứng toàn tuyến”, walkthrough 40 giây, chưa bố trí live demo.
6. Dùng Arial/Arial Narrow, giữ phong cách mẫu và placeholder thông tin bìa.

Đã ghi nhận gate giao tiếp/cách dùng tham chiếu được xác nhận trong chat; không tạo biên nhận Confirm UI. Không yêu cầu duyệt lại các lựa chọn đã được xác nhận ở trên. Việc cập nhật này chưa đồng nghĩa đã hoàn tất gate phương án sản xuất còn lại, Design Spec/lock hoặc QA deck.

## 9. Đầu ra ở giai đoạn sau

Sau các điểm duyệt: PPTX chỉnh sửa được, outline đã chốt, lời nói 12–15 phút và notes nếu workflow hỗ trợ, bảng bằng chứng hoàn thiện, danh sách phần thiếu, QA thực hiện thật và preview. Không có `QA_Report.md` kết luận kiểm tra deck cuối ở thời điểm hiện tại vì deck chưa được dựng.
