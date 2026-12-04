# Kiểm tra trực quan baseline R01 — 03/12/2026 (UTC+7)

## Môi trường và phạm vi

Trình duyệt tích hợp ChatGPT, fixture RAM `127.0.0.1:8609`, cookie riêng
`antam_r01_demo_sid`, cấu hình trống. [visual_fixture.py](visual_fixture.py)
khóa đăng nhập thật và xác nhận không có URI MongoDB/MQTT trước khi mở cổng.
Đây là dữ liệu giả: ba thành viên, một lượt nháp hô hấp của người sinh 1985,
một lượt định kỳ hoàn tất của người sinh 1998 qua `TEST-HOME-DEMO`.
Không gửi lệnh tới ESP32, Atlas hay broker thật.

Có thể chạy lại từ gốc workspace bằng
`iot_lab/.venv-home/Scripts/python.exe -B health_portal/frontend/docs/evidence/R01/visual_fixture.py`.
Fixture chỉ phục vụ baseline HTML/JS, chưa phải môi trường React R04.

## Ảnh đã ghi

Viewport desktop 1440×900, điện thoại 390×844. Ảnh toàn trang có chiều cao lớn hơn viewport;
scrollbar có thể làm vùng nội dung nhỏ hơn 15px. Đã lưu 24 ảnh của 12 trạng thái,
cộng ảnh landing desktop và [menu điện thoại](mobile-navigation.jpg).

| Màn hình | Desktop | Điện thoại |
|---|---|---|
| Tổng quan | [Ảnh desktop](overview-1440.jpg) | [Ảnh 390px](overview-390.jpg) |
| Thành viên | [Ảnh desktop](members-1440.jpg) | [Ảnh 390px](members-390.jpg) |
| Đo định kỳ | [Ảnh desktop](routine-1440.jpg) | [Ảnh 390px](routine-390.jpg) |
| Bảng hỏi tình trạng | [Ảnh desktop](intake-1440.jpg) | [Ảnh 390px](intake-390.jpg) |
| Đo tập trung | [Ảnh desktop](measurement-1440.jpg) | [Ảnh 390px](measurement-390.jpg) |
| Kết quả sau đo | [Ảnh desktop](completed-1440.jpg) | [Ảnh 390px](completed-390.jpg) |
| Biểu đồ mở theo yêu cầu | [Ảnh desktop](waveform-1440.jpg) | [Ảnh 390px](waveform-390.jpg) |
| Kết quả & lịch sử | [Ảnh desktop](history-1440.jpg) | [Ảnh 390px](history-390.jpg) |
| Thiết bị | [Ảnh desktop](devices-1440.jpg) | [Ảnh 390px](devices-390.jpg) |
| Lịch nhắc | [Ảnh desktop](reminders-1440.jpg) | [Ảnh 390px](reminders-390.jpg) |
| Hiểu kết quả | [Ảnh desktop](help-1440.jpg) | [Ảnh 390px](help-390.jpg) |
| Dữ liệu & quyền | [Ảnh desktop](privacy-1440.jpg) | [Ảnh 390px](privacy-390.jpg) |

[Landing desktop](landing-desktop.jpg). [Số đo chiều rộng DOM](visual-metrics.json).
Cả 24 trạng thái có `scrollWidth <= clientWidth`: không phát hiện tràn ngang ở gốc trang.
Đây không thay thế kiểm tra mọi phần tử, trình duyệt và công nghệ hỗ trợ ở R14/R16.

## Hành vi đã quan sát

- Mở đủ tám mục điều hướng, chọn đúng hồ sơ giữa hai người trùng tên và khác năm sinh.
- Đo định kỳ chỉ cần xác nhận đúng người; nhánh tình trạng tạo nháp và hiện bảng hỏi có phiên bản.
- Luồng mô phỏng nhận lệnh chuyển sang màn hình đo tập trung, sau hoàn tất hiện đủ ba chỉ số.
- Mở phần biểu đồ mới tải được IR/RED và hai đường nhiệt độ; lịch sử hiện đúng phiên của người sinh 1998,
  bộ lọc ngày, trạng thái phân trang 1/1 và nhật ký. Không chứng minh chuyển trang nhiều phiên bằng dataset một phiên;
  trường hợp đó đã có kiểm thử frontend/API baseline và còn phải kiểm tra React sau này.
- Thiết bị stale được ghi rõ; trang lịch nhắc nói rõ chỉ hoạt động khi mở website.
- Trang giải thích phân biệt giá trị ước tính và nhiệt độ bề mặt; trang quyền không hiện nút admin cho operator.
- Menu 390px mở/đóng và chuyển về Tổng quan thành công. Không có console error được công cụ ghi nhận.
- Đã xem trực tiếp ảnh Tổng quan desktop, Đo tập trung 390px, Lịch sử 390px và Dữ liệu/quyền desktop;
  các trạng thái khác kiểm tra cây accessibility, lưu ảnh và đo chiều rộng DOM.

## Số đo tải trang bổ sung

Ba lần reload landing đến khi nút mở minh họa hiển thị: **171 / 128 / 101 ms**.
[Dữ liệu gốc](browser-timings.json). Thời gian đồng hồ của công cụ tự động, có overhead;
không phải DOMContentLoaded, FCP, LCP hoặc số đo riêng thời gian render.
`performance.getEntriesByType` không được cung cấp trong phạm vi evaluate chỉ đọc của công cụ,
nên không ghi số Navigation Timing giả. Mốc HTTP/API ba lượt trước giữ nguyên tại [baseline.md](baseline.md).
R15 cần đo Web Vitals bằng môi trường kiểm thử phù hợp khi ứng dụng React đã tồn tại.

## Điểm cần đưa vào thiết kế React

1. Bảng hỏi và lịch sử trên điện thoại rất dài; chia nhịp nội dung, giữ hành động chính dễ tìm.
2. Các nhãn trục đồ thị trên điện thoại nhỏ; cần cải thiện khả năng đọc và tương tác chọn mẫu.
3. Một số ảnh khi đổi viewport/focus còn hiện skip-link và toast phủ nội dung; cần kiểm tra vòng đời thông báo,
   quản lý focus và vị trí skip-link ở R14/R16. Không coi ảnh baseline là nghiệm thu accessibility.
4. URL vẫn là `/` ở mọi màn hình; routing/deep-link thuộc phần React chưa triển khai.

## Dọn môi trường

Đã đóng tab tạm và reset viewport. Đã dừng đúng fixture PID 27616 sau khi đối chiếu command line;
cổng 8609 không còn lắng nghe. Website thật `127.0.0.1:8600`, PID 12320 vẫn lắng nghe.
Không chỉnh sửa source giao diện/backend đang dùng; không chạy lại bộ hồi quy vì lượt này chỉ bổ sung minh chứng
và helper RAM độc lập. Kết quả test baseline trước đó được giữ nguyên, không gán thành kết quả test mới.

R01 hoàn tất thu thập baseline (**DONE**). Đây không phải nghiệm thu React hoặc phần cứng.
Vướng mắc Chrome remote debugging đã được thay bằng kiểm tra trình duyệt tích hợp;
Web Vitals chuyên biệt vẫn chưa đo và được ghi rõ ở trên.
