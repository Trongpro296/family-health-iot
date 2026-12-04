# Đối chiếu thuật toán PPG trên máy tính

Ngày thực hiện: 29/11/2026. Firmware HealthRawDirect, dữ liệu raw, MongoDB và cấu hình app không bị thay đổi trong lần đối chiếu này. App tiếp tục dùng strict. BASE-03 vẫn DOING.

## Mục tiêu và cách thực hiện

Kiểm tra liệu bộ dò nhịp hiện tại có bỏ sót nhịp trong raw đã thu hay không, trước khi sửa app. MAX30102 cung cấp tín hiệu quang RED/IR; BPM và SpO₂ đều phải được suy ra bằng thuật toán. Có raw đầy đủ chưa đồng nghĩa với có hai chỉ số đáng tin cậy.

Phương pháp đối chiếu là Elgendi trong NeuroKit2 **0.3.0**, khóa phiên bản trong `iot_lab/requirements-analysis.txt`. Đây là phương pháp độc lập để so sánh, chưa phải giá trị chuẩn của người đang đo.

Nguồn phương pháp: [bài báo Elgendi 2013](https://doi.org/10.1371/journal.pone.0076585) và [tài liệu PPG NeuroKit2](https://neuropsychology.github.io/NeuroKit/functions/ppg.html). Tài liệu web có thể hiển thị phiên bản khác; mã chạy kiểm tra đúng phiên bản đã khóa.

## Quy trình cố định elgendi-comparison-v1

- Dùng Fs trong gói raw, không giả định Fs mặc định của thư viện.
- Làm sạch bằng `ppg_clean(method="elgendi")`, dò đỉnh bằng `ppg_findpeaks(method="elgendi")`.
- Tham số dò đỉnh: peakwindow 0,111 s; beatwindow 0,667 s; beatoffset 0,02; mindelay 0,3 s.
- Các kiểm tra bổ sung của dự án, không phải tuyên bố từ bài báo: phiên đủ và liên tục, dài ít nhất 8 s; không clipping, NaN, vô cực, tín hiệu phẳng hoặc đoạn bằng nhau liên tục 0,2 s; AC/DC sau lọc ít nhất 0,0001.
- Bỏ 0,75 s ở mỗi đầu khi đánh giá; ít nhất 5 đỉnh; ứng viên 30–200 BPM; CV khoảng nhịp ≤0,25; tương quan ở chu kỳ ứng viên ≥0,5.
- Kiểm tra hai chiều tín hiệu; từ chối nếu hai chiều đạt kiểm tra nhưng lệch nhau quá max(5 BPM, 10% trung vị). Chọn chiều có CV thấp hơn trong các ứng viên còn lại.
- Kiểm tra IR và RED riêng. IR đạt nhưng RED không đạt có thể cho ứng viên nhịp mạch riêng; không suy ra SpO₂. Nếu cả hai đạt nhưng lệch nhau quá max(5 BPM, 10% nhịp IR), từ chối.

Các tham số được cố định và kiểm thử bằng tín hiệu tổng hợp trước khi chạy trên raw của người dùng. Không nới ngưỡng để ép phiên cũ có số. Cờ `technical_accepted` chỉ biểu thị vượt kiểm tra kỹ thuật; `clinical_validated` luôn false.

## Kết quả kiểm thử và đối chiếu

30 tổ hợp tín hiệu xung có nhịp biết trước đã đạt: 40/60/80/120/150 BPM, Fs 50/100/200 Hz, hai chiều tín hiệu. Sai lệch trong giới hạn 3 BPM. Tín hiệu được tạo bằng hàm Gaussian độc lập với thư viện tham chiếu. Đây không phải kiểm chứng độ chính xác trên người.

Các ca dữ liệu thiếu, mất mẫu, clipping, NaN, vô cực, phẳng và nhiễu ngẫu nhiên đã bị từ chối. Ca IR tốt/RED phẳng vẫn trả ứng viên nhịp riêng và SpO₂ null. Ca hai kênh có nhịp tốt nhưng khác nhau bị từ chối. Kiểm thử xác nhận không sửa DataFrame raw.

Hai bản xuất raw đã lưu được đối chiếu, đều đủ 1.500 cặp. Phiên trong ảnh gần nhất: bộ dò hiện tại từ chối; phương pháp đối chiếu tìm được ứng viên từ IR, RED không đạt tính tuần hoàn. Phiên trước đó: phương pháp đối chiếu cũng từ chối. Kết quả chi tiết và vị trí đỉnh chỉ lưu trong thư mục local bị Git bỏ qua `iot_lab/data/ppg-diagnostics/`, không đưa dữ liệu cảm biến cá nhân vào tài liệu này.

Tổng 29 unit test được chạy thành công: 4 test phương pháp đối chiếu (bao gồm 30 tổ hợp trên), 14 physiology, 8 pipeline và 3 firmware contract. Không tuyên bố toàn bộ test của repository đã chạy.

## Chạy lại

Tại thư mục `iot_lab`:

```powershell
.\.venv-home\Scripts\python.exe -m pip install -r requirements-analysis.txt
.\.venv-home\Scripts\python.exe -B -m unittest discover -s tests -p test_ppg_reference.py -v
.\.venv-home\Scripts\python.exe -B compare_ppg.py --input data/ppg-diagnostics/screenshot-session.json
```

Mặc định báo cáo ghi vào `data/ppg-diagnostics/reference-comparison.json`. Công cụ chỉ đọc file, không kết nối broker/Atlas, không ghi lại raw, không cập nhật app. Không dùng chung đường dẫn input và output.

## Quyết định và bước tiếp theo

### Cập nhật sau các phiên đo lặp lại

Đọc 8 phiên gần nhất trên Atlas bằng truy vấn chỉ đọc: cả 8 đều đủ 1.500 cặp, nhưng chỉ 1 phiên có cả BPM/SpO₂ vượt cổng strict. Ba phiên mới sau phiên đạt đều bị từ chối: một phiên bất đồng chu kỳ giữa hai bộ dò, một phiên IR chạm trần ADC 262143, một phiên tính tuần hoàn yếu. Không ghi nhận được trường lost_events trong các gói đã đọc; không dùng việc đủ mẫu để kết luận timing/FIFO tuyệt đối không có lỗi.

Kết luận: truyền/lưu đủ dữ liệu, nhưng khả năng tạo kết quả lặp lại chưa ổn định. Không chuyển sang nghiệm thu chỉ vì một phiên đạt. Cấu hình LED80 có thể quá mạnh ở một số điều kiện tiếp xúc; số ADC lớn không chứng minh tín hiệu nhịp tốt. Mã hiện tại chỉ chờ IR vượt 50000 trong 1 giây rồi bắt đầu, chưa kiểm tra bão hòa hoặc độ ổn định hai kênh trước thu.

Ưu tiên sửa khâu thu có kiểm soát: kiểm tra vùng ADC và ổn định hai kênh trước thu; điều chỉnh LED khi chưa thu để tránh bão hòa, giữ nguyên LED trong phiên; reset thu khi tín hiệu chạm trần; hiển thị lý do cần đặt lại ngón tay. Đây là đề xuất bước sửa tiếp theo, chưa được triển khai hoặc upload. Giữ nguyên cổng chất lượng và raw. Tách việc này khỏi cải tiến chọn chu kỳ đôi của thuật toán; không tự chia đôi/nhân đôi nhịp để ép có số.

Chưa thay phương pháp đang chạy trong app: đã tìm được ứng viên IR, nhưng chưa có nhịp đo đồng thời bằng thiết bị đối chiếu để xác nhận. Sự khác biệt giữa hai bộ dò cho thấy cần xem lại cách chọn đỉnh/chu kỳ; chưa đủ bằng chứng kết luận chỉ có lỗi phần mềm hoặc phần cứng hoàn toàn tốt.

Lần xác nhận tiếp theo cần một phiên có nhịp từ máy đo ngón tay đo đồng thời, ghi lại thời gian và số đối chiếu. So sánh sai lệch BPM và kiểm tra các đỉnh trên waveform trước khi đưa phương pháp mới vào app. Không cần nạp lại firmware để chạy công cụ này.

SpO₂ chưa được giải quyết bởi thuật toán dò nhịp Elgendi. Giữ null khi RED/IR chưa đạt điều kiện; cần xác nhận chất lượng hai kênh và hệ số chuyển đổi phù hợp với phần cứng bằng phép đo đối chiếu riêng. Không ép kết quả về 95–100%.
