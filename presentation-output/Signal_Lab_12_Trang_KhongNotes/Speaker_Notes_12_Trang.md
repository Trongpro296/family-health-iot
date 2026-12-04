# Ghi chú thuyết trình Signal Lab

Bộ 12 slide cập nhật theo code `25787c0`.

## Slide 01 — Bìa

Đề tài Signal Lab xây dựng hệ thống IoT thu thập, lưu trữ và phân tích tín hiệu theo phiên, đồng thời thử nghiệm nhánh cảnh báo SOS và nghi ngã. Phần trình bày đi từ mô hình thiết bị đến dữ liệu, giao diện và phạm vi đã kiểm chứng.

## Slide 02 — Bài toán, mục tiêu và phạm vi

Hệ thống giữ PPG và nhiệt độ theo phiên, giám sát MPU/SOS khi thiết bị hoạt động và gửi lại dữ liệu chưa được ACK. Code mới bổ sung đặt lịch theo thiết bị, ngày trong tuần và khoảng chờ, nhắc đến giờ hoặc bỏ lịch, cùng thông báo chỉ số vượt ngưỡng. Người dùng có thể xem dữ liệu, xuất tệp và yêu cầu tắt báo động từ web; lời nhắc chỉ phát còi, không tự mở lượt đo. Ảnh chụp từ tab Dữ liệu của web mới, nguồn Minh họa với sóng tổng hợp, không phải phép đo người.

## Slide 03 — Kiến trúc toàn hệ thống

Kiến trúc vẫn gồm ESP32, MQTT/TLS, Collector, MongoDB và Streamlit, cùng hai luồng raw và sự kiện SOS/ngã có ACK sau lưu. Collector bổ sung Monitor chạy nền, quét mỗi khoảng 15 giây để phân tích phiên đã lưu, cập nhật lịch và chuyển lời nhắc; không cần mở trình duyệt để worker chạy. Ngoài tám collection cũ, nhánh này dùng schedules, occurrences, notifications, session_summaries, monitor_settings và monitor_state; heartbeat này chỉ cho biết worker máy chủ, không chứng minh ESP32 online. Nhánh raw/processed giữ TTL cũ, không mặc định các collection mới có TTL vì code chưa cấu hình.

## Slide 04 — Phần cứng và kết nối

Kết nối cảm biến, nút SOS, ba LED và chân còi không thay đổi: SDA21, SCL22, SOS33, còi25 active LOW, LED26/27/32 active HIGH. MPU vẫn kiểm tra WHO_AM_I để hỗ trợ 6050, 6500 hoặc 6515, địa chỉ bus 0x68 khác với giá trị nhận dạng. Cùng task wearable hiện là nơi duy nhất ghi còi cho báo động và nhắc đo, SOS/nghi ngã có ưu tiên hơn lời nhắc. Mỗi LED cần điện trở riêng, nguồn và tầng điều khiển còi phải phù hợp module thật; sơ đồ chưa thay thế kiểm chứng đấu dây.

## Slide 05 — Vòng đời và dữ liệu phiên

Mỗi BOOT hoặc RESET vẫn yêu cầu một lượt đo, chỉ thu khi đã xử lý backlog raw, sự kiện và báo động, không có lời nhắc nào tự đặt measurementRequested. Mỗi phiên gồm 1.500 cặp ở đầu ra danh định 100 Hz, 30 gói và nhiệt độ khoảng một lần mỗi giây; sau đo thiết bị tiếp tục giám sát, không deep sleep. Task giám sát và mạng, mutex cùng cách ưu tiên báo động/hủy phiên RAM giữ nguyên như trước. Nhắc đến giờ hoặc bỏ lịch chỉ phát một mẫu còi giới hạn mười giây, có thể bị ưu tiên SOS/ngã che, không xác nhận người dùng thực sự nghe.

## Slide 06 — Phát hiện nghi ngã và thao tác SOS

Nhận diện nghi ngã dùng chuỗi chuyển động, va chạm và tĩnh sau va chạm cùng đổi hướng hoặc quay đủ lớn, không bắt buộc có rơi tự do. Tham số thử nghiệm là gia tốc thấp 0,65 g, va chạm 2,5 g, tốc độ quay 150 độ mỗi giây, đổi hướng 45 độ, cửa sổ va chạm một giây và sau va chạm ba giây với tĩnh ít nhất 800 ms; khoảng đọc trên 100 ms hủy chuỗi. Sau nhận diện, thiết bị mở sáu giây cho người dùng hủy; hết hạn mới phát còi và sự kiện active. Nhấn thả SOS báo ngay, giữ hai giây hủy hoặc tắt, và các ngưỡng này chưa có tỷ lệ báo nhầm hoặc bỏ sót trên người.

## Slide 07 — Lưu phiên và gửi lại có ACK

Phiên đủ mẫu được ghi LittleFS qua tệp tạm, flush và close, đọc lại cấu trúc và CRC rồi đổi thành ready; phần RAM chưa commit vẫn có thể mất khi ngắt nguồn. Thiết bị gửi raw QoS 0 qua MQTT/TLS, còn Collector phát ACK QoS 1 sau khi raw_inbox đã được ghi với w=1, j=True; projection sang raw_timeseries diễn ra sau ACK. Mất ACK tạo retry cùng định danh và digest, xung đột nội dung bị từ chối, chỉ đủ 30 ACK mới xóa tệp; đây không phải cam kết exactly-once toàn hệ thống hoặc majority của replica set. Retry khoảng hai giây, chờ ACK tối đa 120 giây từ lần publish đầu thành công, ngân sách lượt gửi 300 giây, chưa xong thì giữ tệp và thử lại sau khoảng 30 giây.

## Slide 08 — Lịch đo, nhắc còi và cảnh báo

Lịch đo lưu theo thiết bị, giờ địa phương UTC+7, ngày lặp và khoảng chờ; Monitor chạy trong một Collector, tạo lần hẹn và nhắc đến giờ hoặc bỏ lịch. Collector gửi control QoS 1 không retain, thử lại sau khoảng 30 giây khi chưa ACK và chưa hết hạn; ESP32 kiểm tra đúng thiết bị, ID, loại sự kiện, đồng hồ và hạn lệnh, lưu cache NVS 16 ID kèm checksum trước còi và control_ack, bản trùng trả ACK mà không kêu lại kể cả sau RESET. pending là chờ gửi, published là broker đã nhận, confirmed là thiết bị chấp nhận lời nhắc, không chứng minh đã nghe hoặc đã đo; bản nhận trùng không tự mở phiên PPG, còn SOS/ngã và cửa sổ hủy có ưu tiên. Lịch được khớp bằng thời điểm máy chủ nhận gói đầu trong khoảng hẹn đến hạn, nên replay offline có thể khớp theo giờ gửi lại; đủ phiên và BPM/SpO₂ hợp lệ được coi là đo đạt chất lượng kỹ thuật, phiên kém được ghi cần đo lại chứ không tính bỏ lịch. Nhánh tắt báo động vẫn dùng command với hạn 60 giây, chỉ confirmed khi sự kiện cleared khớp command_id được lưu; không nhầm nó với control/control_ack của nhắc đo.

## Slide 09 — Dữ liệu gốc và phân tích

Các thuật toán PPG, cổng chất lượng và ngưỡng phát hiện ngã không đổi trong lần pull này. Nhánh khảo sát vẫn lưu processed riêng; nhánh xem vẫn tính BPM, SpO₂ và trung vị nhiệt độ từ raw, đồng thời Monitor nay đọc raw_inbox và lưu tóm tắt phiên gồm độ đầy đủ, chất lượng, lý do cùng thời điểm nhận vào session_summaries. Chỉ phiên hoàn tất và chỉ số hợp lệ mới được xét vượt ngưỡng cấu hình, thông báo chống trùng theo thiết bị, phiên và chỉ số; nhiệt độ bề mặt mặc định tắt cảnh báo và phải ổn định nếu bật. BPM dùng đỉnh đối chiếu tự tương quan, SpO₂ dùng tỷ số AC/DC với đa thức chưa hiệu chuẩn, không dùng Min–Max độc lập cho hai kênh và không coi nhiệt độ bề mặt là thân nhiệt. Cấu hình cảnh báo mới tách khỏi đường ngưỡng đồ thị raw và không đổi thuật toán ước tính.

## Slide 10 — Dashboard bốn tab

Web mới có bốn tab Tổng quan, Lịch đo, Thông báo và Dữ liệu, hiển thị giờ Việt Nam UTC+7. Tổng quan đưa kết quả đo, lịch sắp tới và thông báo cần chú ý lên cùng màn hình; các trạng thái thiếu kết quả, đang nhận hoặc cần đo lại được phân biệt. Tab Lịch đo hỗ trợ thêm, sửa, bật/tắt, xóa, còn tab Thông báo hiển thị nhắc, bỏ lịch, vượt ngưỡng và SOS/ngã, cho đánh dấu đã đọc cũng như xem mức xác nhận MQTT. Dữ liệu giữ biểu đồ raw, bản processed riêng và xuất CSV/JSON; cấu hình cảnh báo thật cần quyền ghi MongoDB, dữ liệu Minh họa không tạo lịch thật. Ảnh được chụp từ code tại commit 25787c0 đang chạy local, không phải dữ liệu người hoặc kiểm chứng cloud.

## Slide 11 — Kiểm thử và kiểm chứng

Lần cập nhật này đã chạy lại 52 test qua unittest discover, không skip, gồm các test native C++ cho chuỗi nghi ngã, cache nhắc và chính sách còi, cùng logic worker, trạng thái tổng quan và giao diện. Mười ba ca tích hợp riêng chạy đạt với broker MQTT TCP loopback thật, callback Collector thật, MongoDB mongomock và thiết bị Python giả lập, dùng giờ điều khiển, không ghi Atlas hoặc gửi thiết bị thật. Các bài UI cơ bản, MongoDB giả lập và mở rộng đều đạt, kiểm tra lịch, thông báo đã đọc, ngưỡng, xuất dữ liệu và trạng thái lỗi kết nối trong phạm vi đã viết. Kết quả phần mềm không chứng minh sketch Arduino đầy đủ biên dịch/nạp được, lưu bền vững MongoDB thật, broker cloud TLS/ACL, còi thực, mất nguồn hoặc độ chính xác y tế.

## Slide 12 — Kết luận và hướng phát triển

Hệ thống có thu và giữ dữ liệu theo phiên, giám sát SOS/nghi ngã, truyền ACK, dashboard phân tích cùng lịch đo, thông báo và nhắc còi từ Collector. Lời nhắc không tự yêu cầu đo và xác nhận nhận lời nhắc không thay kết quả phép đo. Các bước tiếp theo vẫn là kiểm chứng trên mạch và cloud thật, đánh giá phục hồi nguồn/mạng, sai số thuật toán và mức tiêu thụ điện khi giám sát liên tục.
