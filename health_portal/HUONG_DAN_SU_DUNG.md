# An Tâm — hướng dẫn sử dụng và bàn giao

Bản React gia đình, cập nhật 04/12/2026. Thiết kế INFINITY v3, font Roboto Slab. [Biên bản R18](frontend/docs/evidence/R18/README.md) · [Khởi chạy và rollback](FRONTEND_SWITCH.md).

Bản cập nhật trải nghiệm có thanh **Website / Bộ kết nối / ESP32**. Nếu bộ kết nối chưa có tín hiệu, kiểm tra cửa sổ `run_collector.bat`; không mở thêm nếu đã chạy. Collector thứ hai sẽ được từ chối để tránh tranh MQTT. ESP32 báo cần kiểm tra lại thì bấm **Kiểm tra kết nối** trong mục Thiết bị; việc này chưa bắt đầu đo.

## Mở website hằng ngày

1. Mở `D:/Project/IOT/health_portal/run.bat` (React). Nếu website đã chạy thì chỉ mở [An Tâm](http://127.0.0.1:8600/login), không chạy thêm server.
2. Đăng nhập `antam_operator` để dùng hằng ngày hoặc tài khoản admin được cấp. Dùng mật khẩu website đã đặt, khác mật khẩu MongoDB/MQTT.
3. Chọn thành viên, đối chiếu **tên + năm sinh + mã HS**. Hai người trùng tên có mã khác nhau. Mã HS chỉ là mã hiển thị rút gọn; liên kết vẫn dùng ID đầy đủ.
4. Giữ cửa sổ máy chủ và collector HOME hiện hành đang chạy trong khi đo. Mở website không tự khởi động collector. Không chạy hai collector cùng client ID.
5. Đăng xuất khi xong, nhất là trên máy dùng chung. Khởi động lại server yêu cầu đăng nhập lại; hồ sơ đã lưu thật trong Atlas vẫn còn.

Website hiện chỉ mở trên máy này qua loopback. Chưa có triển khai Internet hoặc đường dẫn cho điện thoại khác máy.

## Tám mục trên website

| Mục | Việc chính |
|---|---|
| Tổng quan | Chọn người, xem lần đo gần nhất hoặc tiếp tục lượt đang mở |
| Thành viên | Thêm/sửa tên, năm/ngày sinh, đồng ý lưu; đối chiếu người trùng tên |
| Lần theo dõi | Đo định kỳ hoặc ghi nhận tình trạng, điều phối ESP32 |
| Kết quả & lịch sử | Xem theo từng người, lọc ngày UTC+7, 5 phiên/trang, đồ thị xu hướng |
| Thiết bị | Xem HOME/đồng hồ/khóa, Query xác nhận phản hồi mới |
| Lịch nhắc đo | Lưu lịch theo từng thành viên; hoãn 15 phút hoặc bỏ hôm nay |
| Hiểu kết quả | Đọc ý nghĩa chỉ số, chất lượng và cách đặt tay |
| Dữ liệu & quyền | Xuất JSON, gửi yêu cầu xóa; admin phê duyệt và xem công việc |

## Đo định kỳ

1. Trong **Lần theo dõi**, giữ nhánh **Đo định kỳ**. Ghi chú/hoàn cảnh có thể để trống.
2. Tích đã đối chiếu đúng người, bấm **Chuẩn bị đo định kỳ**. Bước này chưa yêu cầu ESP32 bắt đầu đo.
3. Bấm **Bắt đầu yêu cầu đo trên ESP32**. Website tự kiểm tra phản hồi thiết bị mới; nếu đang bận/chưa đồng bộ giờ/mất kết nối thì xử lý thông báo trước, không bấm liên tục.
4. Đặt thiết bị chắc trên mặt phẳng. **Cố định ngón tay trước** trên MAX30102, hướng MLX90614 vào vùng da cần đo và giữ khoảng cách cố định.
5. Khi đèn xanh dương nháy kép, dùng tay còn lại **bấm ngắn nút rời nối GPIO33**. Đây không phải BOOT hoặc EN trên bo ESP32. Giữ nút lâu có thể là thao tác hủy.
6. Giữ yên qua kiểm tra tiếp xúc và thu mẫu khoảng 15 giây. Chỉ nhấc tay khi thiết bị/web báo thu xong và chuyển gửi dữ liệu.
7. Chờ lưu/phân tích hoàn tất. Không coi đã gửi raw là đã có kết quả đạt chất lượng.
8. Bổ sung **Nhật ký sau đo**, bấm lưu. Nhật ký không sửa các chỉ số đã đo.

F5 hoặc mở lại URL lượt đang chạy khôi phục lượt cũ; không tạo lượt mới để tiếp tục lượt đang thu. **Hủy yêu cầu** phải chờ thiết bị xác nhận; “đang yêu cầu hủy” chưa có nghĩa đã hủy. Sau lỗi, dùng đo lại để tạo yêu cầu mới, giữ lịch sử thử cũ.

## Ghi nhận tình trạng

Chọn nhánh riêng **Ghi nhận tình trạng**, nhập mô tả ban đầu và tạo nháp. Chọn thời điểm khởi phát (chưa rõ/ngày/ngày & giờ UTC+7), trả lời rồi **Lưu nháp** hoặc **Kiểm tra lại thông tin**. Phải lưu trước khi đóng/tải lại nếu chưa qua bước kiểm tra lại.

**Có**, **Không**, **Chưa rõ** và **chưa trả lời** khác nhau. Đổi câu cha làm nhánh phụ ẩn đi thì đáp án nhánh đó được bỏ. Màn rà soát liệt kê câu còn thiếu; chỉ xác nhận khi đủ câu bắt buộc. Đã xác nhận vẫn chưa tự gửi START.

Bảng hỏi hô hấp đang là bản dự thảo theo phiên bản. Hồ sơ thật chỉ ghi nhận thông tin, không đưa ra chẩn đoán, phân loại sức khỏe hoặc chỉ định điều trị.

## Xem kết quả và biểu đồ

- Ngay sau đo có ba thẻ nhịp mạch, SpO₂ và nhiệt bề mặt. **—** là thiếu dữ liệu/chất lượng, không phải 0. Có số nhiệt trung vị nhưng nhãn chưa ổn định vẫn chưa phải đạt kỹ thuật.
- Lịch sử chính chỉ hiện phiên đủ ba chỉ số theo quy tắc hiện hành. Phiên thiếu vẫn giữ trong lượt và bản xuất để đối chiếu/đo lại; không bị xóa khỏi dữ liệu gốc.
- Lịch sử thuộc một thành viên, **5 kết quả/trang**. Lọc Từ/Đến theo ngày Việt Nam. Bấm **Xem** đưa chi tiết lên đầu; quay lại danh sách giữ bộ lọc/trang.
- **Biểu đồ tín hiệu và nhiệt độ** mở khi cần: IR, RED, nhiệt bề mặt, nhiệt cảm biến/môi trường. Chuyển Đã lọc/Tín hiệu gốc hoặc xem toàn phiên không tính lại chỉ số đã lưu.
- Raw có thể hết hạn trong khi kết quả còn; khi đó waveform báo không có raw. Không xóa kết quả chỉ vì không tải được đồ thị.
- Xu hướng chỉ nối số đủ chất lượng kỹ thuật, để khoảng ngắt khi không đạt. Không so sánh hoặc gộp đường nhiều người.

SpO₂ là ước tính nguyên mẫu chưa hiệu chuẩn; MLX90614 đo **nhiệt bề mặt**, không phải thân nhiệt để kết luận sốt. Không tự điều chỉnh thuốc/oxy theo các số này. Khi không khỏe, tìm hỗ trợ phù hợp, không chờ thiết bị đo được mới xử lý.

## Lịch nhắc, xuất và yêu cầu xóa

Lịch nhắc dùng giờ Việt Nam, lưu theo người. Lời nhắc **chỉ hiện khi đã đăng nhập và đang mở web**, không phải thông báo đẩy, không phát còi và không tự đo. Đã đo hôm nay thì nhắc hôm nay được tạm ẩn.

Trong **Dữ liệu & quyền**, đối chiếu tên/mã rồi xác nhận để tải JSON. Tệp có thể chứa ghi chú/lời khai/kết quả; ứng dụng không thu hồi được bản đã tải. Nếu bản xuất báo bị cắt bớt, đó chưa phải bản sao lưu toàn bộ.

Operator được gửi yêu cầu xóa; admin mới có phê duyệt. **Requested/pending không có nghĩa đã xóa**. Khi bộ xử lý lifecycle tắt, công việc có thể tiếp tục chờ. Không tự bật cờ hoặc xóa tay DB để làm trạng thái thành hoàn tất. Phê duyệt/xử lý xóa dữ liệu thật không dùng làm thao tác thử.

Hiện operator/admin cùng không gian được xem các thành viên theo quyền hiện hành; **chưa có phân quyền riêng từng người**. Danh sách tổng quan tối đa 100 thành viên; lịch sử/export tối đa 100 lượt và 500 kết quả trước quy tắc gom phiên/lọc hiển thị. Ngày lọc chỉ áp dụng tập đã được máy chủ trả về, không mở rộng giới hạn đó.

## Khi gặp lỗi

| Hiện tượng | Xử lý |
|---|---|
| Cổng 8600 bận | Mở website đã chạy; đối chiếu PID trước khi dừng, không đóng mọi Python/node |
| Chưa có build/build lỗi | Người bảo trì chạy các lệnh build trong hướng dẫn chuyển; không tự bỏ guard |
| Thiết bị stale/chưa có phản hồi | Query, kiểm tra nguồn/mạng/collector và đồng hồ; không suy ready từ đèn Wi-Fi |
| Mất mạng khi gửi lệnh | Giữ lượt, dùng cập nhật trạng thái; chưa xác minh thì không tạo START khác |
| Phiên hết hạn | Đăng nhập lại, mở lượt đã lưu. Nội dung chưa lưu có thể đã được dọn |
| Lỗi version 409 | Tải phiên bản mới, đối chiếu lại trước khi lưu; không ghi đè mù |
| Thiếu chỉ số/nhiệt chưa ổn định | Xem lý do, chỉnh vị trí cảm biến và đo lại; không hạ chuẩn để biến số thành đạt |
| Lỗi flash/NVS hoặc reboot ESP32 | Giữ log/mã yêu cầu, dừng thử lặp; không FORMAT/erase flash |
| Waveform không có raw | Đọc thông báo riêng của raw; chỉ số đã lưu vẫn được giữ |

Muốn quay lại giao diện HTML gia đình: làm đúng [quy trình rollback](FRONTEND_SWITCH.md), mở `run_legacy.bat`. Không khôi phục Signal Lab, không reset DB hay nạp lại firmware.

## Phạm vi đã bàn giao

Bản build React/Python và luồng phần mềm đã được chạy trên dữ liệu RAM ở R18. Đăng nhập tài khoản thật, một lượt HOME có người giữ tay và zoom trình duyệt 200% thật còn được theo dõi tại [backlog nghiệm thu](frontend/docs/11_BAN_GIAO_VA_BACKLOG.md). Các bằng chứng RAM không thay cho các mục đó.
