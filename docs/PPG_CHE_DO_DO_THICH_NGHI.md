# Chế độ đo thích nghi — adaptive-window-v1

Ngày triển khai: 30/11/2026. Áp dụng cho phiên mới do firmware HealthRawDirect đã cập nhật gửi lên. Chưa xác nhận hiệu quả trên mạch thực trước khi người dùng upload và đo thử.

## Hành vi mới

1. Một yêu cầu đo có thời gian tìm tín hiệu tối đa 60 giây, tính từ lúc bật cảm biến. Thời gian chờ Wi-Fi/MQTT và gửi dữ liệu nằm ngoài 60 giây này.
2. Trước khi thu, xem vùng ADC của cả RED/IR theo từng 50 mẫu. Giảm mã LED từng 8 khi tín hiệu quá cao, tăng từng 4 khi thấp; giới hạn mã 8–100. Mục tiêu kỹ thuật ban đầu: cả hai kênh trong 60.000–180.000 và dao động đỉnh–đáy không quá 1/7 mức cực đại trong từng nửa giây, liên tục khoảng 3 giây. Đây là điều kiện ổn định nền, chưa chứng minh đã có sóng mạch.
3. Giữ nguyên hai mã LED trong đoạn thu. Nếu mất tiếp xúc, FIFO lỗi hoặc ADC chạm trần, bỏ đoạn đang thu và quay lại chuẩn bị. Không nối mẫu hai đoạn qua mất tiếp xúc.
4. Bộ đệm chứa 15 giây thật, trượt 1 giây/lần. Kiểm tra sơ bộ tính tuần hoàn trên ESP32 với dữ liệu giảm mẫu dùng riêng cho kiểm tra; raw lưu vẫn nguyên giá trị và 100 Hz. Hai lần kiểm tra liên tiếp phải có ứng viên tương đồng để dừng sớm. Kiểm tra này không phải thuật toán Elgendi và không phải xác nhận BPM/SpO₂.
5. Khi hết thời gian, gửi cửa sổ đầy đủ gần nhất nếu đã có; app có thể tiếp tục từ chối. Nếu chưa có cửa sổ đầy đủ thì dừng, yêu cầu đặt lại ngón tay và RESET. Không tự chạy lại 60 giây vô hạn. SOS/MPU vẫn ưu tiên và có thể hủy đo như trước.

## Phân tích trên máy tính

- Chỉ phiên có `analysis_mode=adaptive-window-v1` mới dùng phương pháp mới. Phiên cũ giữ thuật toán trước đây. Không tự tính lại lịch sử bằng phương pháp khác.
- Trong raw 15 giây nhận được, xét các cửa sổ 10 giây, dịch 1 giây. Dùng Elgendi/NeuroKit2 0.3.0 và các kiểm tra cố định đã mô tả tại [quy trình đối chiếu](PPG_DOI_CHIEU_THAM_CHIEU.md).
- Nhịp phải được chấp nhận trên hai cửa sổ kề nhau, lệch không quá max(5 BPM, 10% nhịp trung bình). Lấy trung bình cặp. Cửa sổ có chồng lấp nên đây là kiểm tra tính nhất quán, không phải hai phép đo độc lập.
- Nhịp từ IR có thể hiển thị riêng khi RED không đạt. Nếu cả RED và IR đạt nhưng hai kênh bất đồng thì không lấy nhịp của cửa sổ đó.
- SpO₂ cần RED cũng đạt, tương quan RED/IR ≥0,8, tỉ số AC/DC hợp lệ và hai cửa sổ có SpO₂ lệch ≤2 điểm phần trăm. Công thức vẫn chưa hiệu chuẩn cho module. Không ép về 95–100%.
- Ưu tiên cặp đạt cả hai chỉ số, nếu không có thì chọn cặp chỉ đạt nhịp; lấy cặp gần cuối nhất trong các cặp hợp lệ. App chỉ rõ đoạn thời gian được chọn.
- Số trên app xuất hiện sau khi ESP32 kết thúc chọn cửa sổ và gửi dữ liệu. Chưa có stream hiển thị BPM trực tiếp trong lúc cảm biến đang thu; Serial Monitor cung cấp tiến trình cục bộ.

## Dữ liệu và khả năng gửi lại

RawSession vẫn version 1, kích thước 12.632 byte; 1.500 cặp, 30 gói ×50, CRC và ACK sau lưu bền vững giữ nguyên. Hai byte reserved lưu mã LED RED/IR cho phiên mới; phiên cũ reserved=0 vẫn gửi payload cũ. Payload mới thêm analysis_mode, led_red, led_ir; collector giữ các trường này và từ chối nếu cấu hình thay đổi giữa phiên. Không đổi LED giữa các gói của cùng raw.

Trượt cửa sổ giữ nguyên giá trị cặp và điều chỉnh vị trí nhiệt độ/batch timestamp theo đoạn còn lại. Các đoạn đi qua bộ đệm nhưng không được chọn không được lưu thành lịch sử riêng. Cửa sổ đầy đủ gần nhất được giữ trong RAM để không mất vì timeout khi đang lấp phần cuối một cửa sổ mới. Mất điện khi đang thu vẫn có thể mất đoạn chưa commit; file đã commit tiếp tục gửi lại như trước.

## Cách thử trên mạch

1. Mở lại đúng `firmware/HealthRawDirect/HealthRawDirect.ino` từ ổ đĩa, để Arduino IDE nhận file vừa sửa. Nếu IDE hỏi tải lại thay đổi bên ngoài, chọn tải lại; không lưu đè bản cũ lên file mới.
2. Board ESP32 Dev Module; cổng đang dùng của thiết bị (trước đây COM7); Serial Monitor 9600 baud; giữ partition hiện tại và Erase All Flash Disabled.
3. Upload. Nếu gặp lỗi boot mode đã biết, giữ BOOT khi Connecting, nhấn/thả EN và thả BOOT khi bắt đầu Writing.
4. Sau khi upload, mở Serial Monitor, nhấn EN nếu cần. Phải xuất hiện `PPG ADAPTIVE`; đặt tay lên mặt bàn và phủ cảm biến bằng đầu ngón tay, giữ lực tiếp xúc ổn định trong lúc thiết bị tìm cửa sổ.
5. Theo dõi `PPG TUNE`, `PPG SEARCH`, `PPG WINDOW`. Mã LED có thể khác nhau giữa các lượt. `candidate` ở Serial chỉ là sàng lọc trên ESP32, chưa phải số kết quả.
6. Sau `FLASH SAVED`, chờ ACK đủ 30 gói rồi xem phiên mới trên app. App phải có dòng “Chế độ đo thích nghi”. Phiên cũ sẽ không có dòng này.
7. Nếu hết 60 giây, đọc thông báo. Có cửa sổ đầy đủ vẫn được gửi để kiểm tra, nhưng chưa bảo đảm có số. Nếu không có cửa sổ, đặt lại tay rồi RESET để thử lại.

Nghiệm thu thực tế: ghi ít nhất 5 lượt liên tiếp cùng điều kiện, thời gian chờ, mức LED, kết quả và lý do thất bại. Chỉ kết luận cải thiện khi tỷ lệ nhận kết quả lặp lại tăng; cần số đo đồng thời bằng thiết bị đối chiếu để kiểm tra sai lệch. Không coi một lượt có số là đã ổn định.

## Quay về chế độ trước

Chế độ mới gắn theo metadata phiên, không đổi cấu hình strict/experimental cho lịch sử. Muốn quay lại cách thu cũ phải khôi phục firmware trước thay đổi từ bản sao/commit đã lưu, giữ các file cấu hình riêng. Không xóa flash hoặc database để khôi phục. Chưa có nút đổi chế độ thu từ app.

## Kết quả kiểm tra trước khi upload

- 71 test trong `python -B -m unittest discover -s tests -v` PASS; bao gồm 10 test mới của adaptive (tín hiệu biết nhịp, loại đoạn xấu, không sửa raw, nhịp riêng khi RED phẳng, bất đồng hai kênh/hai cửa sổ, protocol và replay, UI chỉ có nhịp, chạy C++ thực của firmware cho chỉnh LED/trượt buffer/kiểm tra sơ bộ).
- Kiểm tra UI minh họa riêng PASS; `pip check` PASS.
- Arduino CLI 1.5.1, ESP32 core 3.3.12, board esp32:esp32:esp32: compile cuối PASS, flash 1.128.522 byte (86%), RAM tĩnh 84.636 byte (25%). Không thay partition.
- Collector/app đã restart, collector đăng ký MQTT thành công, web health HTTP 200. Chưa upload ESP32 trong bước này, chưa có phiên phần cứng xác nhận chế độ mới.
- Bản build và log cục bộ nằm trong `iot_lab/data/`; không đưa firmware binary chứa cấu hình riêng lên Git.

## Sửa vòng lặp lỗi FIFO sau đổi LED

Sau phiên đầu đạt, ảnh Serial cho thấy lost_events tăng hàng trăm lần/giây ngay sau LED 80→84, rồi không có mẫu 3 giây. Chỉ từ ảnh chưa phân biệt chắc lỗi I2C với overflow; firmware trước không in nguyên nhân khi chưa bắt đầu thu và dùng clearFIFO khi đang chạy, không xác minh kết quả ghi.

Bản sửa có dòng boot `PPG FIFO FIX: QUIESCE_VERIFY_V1`:

- Đọc WR/OVF/RD bằng một giao dịch I2C thay vì ba lần rời nhau.
- Khi bắt đầu đo, đổi LED hoặc phục hồi: kiểm tra mode SpO₂, tạm dừng chuyển đổi, chờ chuyển đổi đang dở hoàn tất, ghi LED/pointers, đọc lại xác nhận FIFO rỗng rồi mới tiếp tục.
- Nếu overflow còn giữ, đọc và bỏ một mẫu đủ 6 byte trong lúc dừng, xóa/kiểm tra lại. Mẫu bỏ này không vào raw. Không giả vờ thành công nếu ghi/đọc không xác nhận.
- Sau lỗi có backoff 250 ms; tối đa 3 lần lỗi liên tiếp không có mẫu hợp lệ. In WR/RD/OVF và loại lỗi, không tăng bộ đếm liên tục trong vòng lặp 1 ms. Hết khả năng phục hồi thì dừng lượt rõ ràng.
- Không còn kết luận dây/nguồn chỉ vì hết 3 giây không có mẫu, không rơi vào fatal vô hạn khi lỗi FIFO trong đo. Lỗi thu không tạo kết quả giả.
- Tránh kẹt SETTLING khi tín hiệu vẫn dưới mục tiêu 60.000 dù LED đã tới giới hạn 100: cho phép bắt đầu nếu cả hai kênh ổn định, kênh ở giới hạn LED có ADC tối thiểu 20.000 và vẫn dưới 180.000. Bộ kiểm tra chất lượng nhịp/SpO₂ trên máy tính không được nới theo điều kiện này.

Đã bổ sung kiểm thử C++ chạy đúng mã phục hồi với bus giả lập: trạng thái overflow giữ đến khi pop mẫu, thứ tự shutdown/clear/resume, xác nhận pointers bằng 0, từ chối giao tiếp lỗi/mode sai. 10 test adaptive PASS sau sửa. Cần upload và thử trên mạch để xác nhận nguyên nhân và hiệu quả thực tế.

Compile cuối của bản FIFO fix PASS: flash 1.130.018 byte (86%), RAM tĩnh 84.644 byte (25%). Đã kiểm tra source đi vào build có nhãn `PPG FIFO FIX: QUIESCE_VERIFY_V1` và bước xác nhận resume. Chưa upload mạch trong lần sửa này.

Cơ sở quy trình: [datasheet MAX30102, FIFO trang 13–14](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf). Datasheet nêu reset overflow khi đọc ra đủ mẫu và khuyến cáo xóa các con trỏ khi bắt đầu chuyển đổi mới; đây không phải bằng chứng mô phỏng đã tái hiện đúng phần cứng hiện có.
