# Signal_Lab_12_Trang_CapNhat_25787c0

- Source: `Signal_Lab_12_Trang_CapNhat_25787c0.pptx`
- Total slides: 12

## Slide 1

![logo_right.png](readback_files/image1.png)

HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG

KHOA CÔNG NGHỆ THÔNG TIN 1

BÁO CÁO BÀI TẬP LỚN • INT14149

HỆ THỐNG IoT THU THẬP
VÀ PHÂN TÍCH TÍN HIỆU

PTIT

SIGNAL LAB — PPG & NHIỆT ĐỘ

THU THẬP, LƯU TRỮ VÀ PHÂN TÍCH THEO PHIÊN

ESP32 / MQTT–TLS / MongoDB / Streamlit

IOT và ứng dụng

Giảng viên hướng dẫn: TS. Nguyễn Tài Tuyên

Hà Nội • 11/2026

### Speaker Notes

Đề tài Signal Lab xây dựng hệ thống IoT thu thập, lưu trữ và phân tích tín hiệu theo phiên, đồng thời thử nghiệm nhánh cảnh báo SOS và nghi ngã. Phần trình bày đi từ mô hình thiết bị đến dữ liệu, giao diện và phạm vi đã kiểm chứng.

## Slide 2

Bài toán, mục tiêu và phạm vi

02

Từ tín hiệu tại thiết bị đến dữ liệu có thể xem lại.

![Slide 2 Image 2](readback_files/image_ac88be4a7ae8f390.png)

Thu dữ liệu và cảnh báo

PPG / nhiệt độ theo phiên
MPU / SOS giám sát liên tục.

Giữ phiên và sự kiện để
gửi lại khi gián đoạn.

Đặt lịch và nhắc đo,
xem cảnh báo trên web.

Web hiện tại, nguồn Minh họa; không phải phép đo người

Nguyên mẫu nghiên cứu • Ngã và chỉ số sinh lý chưa được thẩm định thực tế

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

02 / 12

### Speaker Notes

Hệ thống giữ PPG và nhiệt độ theo phiên, giám sát MPU/SOS khi thiết bị hoạt động và gửi lại dữ liệu chưa được ACK. Code mới bổ sung đặt lịch theo thiết bị, ngày trong tuần và khoảng chờ, nhắc đến giờ hoặc bỏ lịch, cùng thông báo chỉ số vượt ngưỡng. Người dùng có thể xem dữ liệu, xuất tệp và yêu cầu tắt báo động từ web; lời nhắc chỉ phát còi, không tự mở lượt đo. Ảnh chụp từ tab Dữ liệu của web mới, nguồn Minh họa với sóng tổng hợp, không phải phép đo người.

## Slide 3

Kiến trúc toàn hệ thống

03

Dữ liệu, xác nhận và phân tích có vai trò riêng.

MQTT

Collector

MongoDB

Streamlit

ESP32

TLS

Python

Raw / cảnh báo

Phiên / cảnh báo

LittleFS / NVS

Collector xử lý nền

ACK raw / event sau lưu

Lịch đo / thông báo / ngưỡng

Kiểm tra mỗi 15 giây

Worker chạy khi đóng web; raw và SOS/ngã vẫn dùng luồng ACK hiện có.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

03 / 12

### Speaker Notes

Kiến trúc vẫn gồm ESP32, MQTT/TLS, Collector, MongoDB và Streamlit, cùng hai luồng raw và sự kiện SOS/ngã có ACK sau lưu. Collector bổ sung Monitor chạy nền, quét mỗi khoảng 15 giây để phân tích phiên đã lưu, cập nhật lịch và chuyển lời nhắc; không cần mở trình duyệt để worker chạy. Ngoài tám collection cũ, nhánh này dùng schedules, occurrences, notifications, session_summaries, monitor_settings và monitor_state; heartbeat này chỉ cho biết worker máy chủ, không chứng minh ESP32 online. Nhánh raw/processed giữ TTL cũ, không mặc định các collection mới có TTL vì code chưa cấu hình.

## Slide 4

Phần cứng và kết nối

04

Bổ sung MPU, nút SOS và ba LED • Sơ đồ suy từ code, chưa phải ảnh mô hình thật.

SDA 21 / SCL 22

MAX30102

SOS • GPIO 33

RED / IR • 0x57

Nút về GND, kéo lên nội

GY-906 / MLX90614

ESP32

Còi • GPIO 25

Nhiệt độ • 0x5A

100 kHz

Báo động / nhắc; LOW

Thu / giám sát

LED đỏ 26 / lá 27 / lam 32

MPU • địa chỉ 0x68

Mức bật HIGH

Gia tốc / tốc độ góc

WHO_AM_I hỗ trợ MPU6050 / 6500 / 6515; không bỏ kiểm tra định danh.

Nguồn cấp, board thực và đấu dây cần kiểm chứng trên mô hình sử dụng.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

04 / 12

### Speaker Notes

Kết nối cảm biến, nút SOS, ba LED và chân còi không thay đổi: SDA21, SCL22, SOS33, còi25 active LOW, LED26/27/32 active HIGH. MPU vẫn kiểm tra WHO_AM_I để hỗ trợ 6050, 6500 hoặc 6515, địa chỉ bus 0x68 khác với giá trị nhận dạng. Cùng task wearable hiện là nơi duy nhất ghi còi cho báo động và nhắc đo, SOS/nghi ngã có ưu tiên hơn lời nhắc. Mỗi LED cần điện trở riêng, nguồn và tầng điều khiển còi phải phù hợp module thật; sơ đồ chưa thay thế kiểm chứng đấu dây.

## Slide 5

Vòng đời và dữ liệu phiên

05

Mỗi RESET: 1.500 cặp RED/IR, 100 Hz danh định, 30 gói × 50 cặp; nhiệt độ khoảng 1 Hz.

Khởi động

Gửi dữ liệu tồn

Chờ / thu phiên

Lưu → truyền

Giám sát / kết nối

Chưa hết → chưa thu

≈15 giây

Giữ đến đủ ACK

Tồn chưa gửi hết → tự thử lại, vẫn giám sát

Đo xong → giám sát liên tục • Không deep sleep

Ưu tiên báo động: SOS / nghi ngã hoặc MPU lỗi → hủy phiên RAM dở.

Lời nhắc chỉ phát còi; RESET vẫn yêu cầu một lượt đo.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

05 / 12

### Speaker Notes

Mỗi BOOT hoặc RESET vẫn yêu cầu một lượt đo, chỉ thu khi đã xử lý backlog raw, sự kiện và báo động, không có lời nhắc nào tự đặt measurementRequested. Mỗi phiên gồm 1.500 cặp ở đầu ra danh định 100 Hz, 30 gói và nhiệt độ khoảng một lần mỗi giây; sau đo thiết bị tiếp tục giám sát, không deep sleep. Task giám sát và mạng, mutex cùng cách ưu tiên báo động/hủy phiên RAM giữ nguyên như trước. Nhắc đến giờ hoặc bỏ lịch chỉ phát một mẫu còi giới hạn mười giây, có thể bị ưu tiên SOS/ngã che, không xác nhận người dùng thực sự nghe.

## Slide 6

Phát hiện nghi ngã và thao tác SOS

06

MPU 100 Hz danh định • Chuỗi tín hiệu có điều kiện, chưa thẩm định cho đeo cổ.

Chuyển động

Va chạm

Đổi hướng / quay

Nghi ngã

Gia tốc / quay

Trong cửa sổ

+ tương đối đứng yên

Chờ hủy 6 giây

Gián đoạn đọc MPU >100 ms → reset chuỗi nhận dạng, không nối dữ liệu cũ.

Nhấn thả SOS → báo ngay • Giữ 2 giây → hủy / tắt báo động

Nghi ngã: LED đỏ khi chờ hủy; hết 6 giây mới còi + sự kiện active.

Ngưỡng thử nghiệm; chưa có tỷ lệ phát hiện hoặc báo nhầm trên người.

Chuỗi C++ tổng hợp kiểm tra logic; không thay thế dữ liệu chuyển động thực.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

06 / 12

### Speaker Notes

Nhận diện nghi ngã dùng chuỗi chuyển động, va chạm và tĩnh sau va chạm cùng đổi hướng hoặc quay đủ lớn, không bắt buộc có rơi tự do. Tham số thử nghiệm là gia tốc thấp 0,65 g, va chạm 2,5 g, tốc độ quay 150 độ mỗi giây, đổi hướng 45 độ, cửa sổ va chạm một giây và sau va chạm ba giây với tĩnh ít nhất 800 ms; khoảng đọc trên 100 ms hủy chuỗi. Sau nhận diện, thiết bị mở sáu giây cho người dùng hủy; hết hạn mới phát còi và sự kiện active. Nhấn thả SOS báo ngay, giữ hai giây hủy hoặc tắt, và các ngưỡng này chưa có tỷ lệ báo nhầm hoặc bỏ sót trên người.

## Slide 7

Lưu phiên và gửi lại có ACK

07

LittleFS: RAM → .tmp → CRC → .ready. MQTT/TLS xác minh CA và hostname.

ESP32

Broker

Collector

MongoDB

raw / QoS 0

kiểm tra gói

1. Lưu raw_inbox

w=1, j=True hoàn tất

2. ACK, QoS 1

3. Projection sau ACK

Mất ACK → gửi lại • Cùng identity + digest → ACK lại • Khác digest → từ chối.

Thiết bị chỉ xóa phiên sau đủ 30 ACK khớp.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

07 / 12

### Speaker Notes

Phiên đủ mẫu được ghi LittleFS qua tệp tạm, flush và close, đọc lại cấu trúc và CRC rồi đổi thành ready; phần RAM chưa commit vẫn có thể mất khi ngắt nguồn. Thiết bị gửi raw QoS 0 qua MQTT/TLS, còn Collector phát ACK QoS 1 sau khi raw_inbox đã được ghi với w=1, j=True; projection sang raw_timeseries diễn ra sau ACK. Mất ACK tạo retry cùng định danh và digest, xung đột nội dung bị từ chối, chỉ đủ 30 ACK mới xóa tệp; đây không phải cam kết exactly-once toàn hệ thống hoặc majority của replica set. Retry khoảng hai giây, chờ ACK tối đa 120 giây từ lần publish đầu thành công, ngân sách lượt gửi 300 giây, chưa xong thì giữ tệp và thử lại sau khoảng 30 giây.

## Slide 8

Lịch đo, nhắc còi và cảnh báo

08

Collector kiểm tra lịch 15 giây/lượt; nhắc đến giờ hoặc bỏ lịch qua control/control_ack.

Lịch đo

Collector

ESP32

Giờ / ngày / khoảng chờ

control • QoS 1

16 ID NVS / còi tối đa 10 giây

control_ack: thiết bị chấp nhận lời nhắc, chưa xác nhận đã đo

pending → published → confirmed

Broker nhận ≠ ESP32 nhận

Nhắc còi không tự bắt đầu đo; ACK chưa chứng minh người dùng đã nghe hoặc đã đo.

SOS/ngã ưu tiên; tắt báo động vẫn dùng command → cleared khớp.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

08 / 12

### Speaker Notes

Lịch đo lưu theo thiết bị, giờ địa phương UTC+7, ngày lặp và khoảng chờ; Monitor chạy trong một Collector, tạo lần hẹn và nhắc đến giờ hoặc bỏ lịch. Collector gửi control QoS 1 không retain, thử lại sau khoảng 30 giây khi chưa ACK và chưa hết hạn; ESP32 kiểm tra đúng thiết bị, ID, loại sự kiện, đồng hồ và hạn lệnh, lưu cache NVS 16 ID kèm checksum trước còi và control_ack, bản trùng trả ACK mà không kêu lại kể cả sau RESET. pending là chờ gửi, published là broker đã nhận, confirmed là thiết bị chấp nhận lời nhắc, không chứng minh đã nghe hoặc đã đo; bản nhận trùng không tự mở phiên PPG, còn SOS/ngã và cửa sổ hủy có ưu tiên. Lịch được khớp bằng thời điểm máy chủ nhận gói đầu trong khoảng hẹn đến hạn, nên replay offline có thể khớp theo giờ gửi lại; đủ phiên và BPM/SpO₂ hợp lệ được coi là đo đạt chất lượng kỹ thuật, phiên kém được ghi cần đo lại chứ không tính bỏ lịch. Nhánh tắt báo động vẫn dùng command với hạn 60 giây, chỉ confirmed khi sự kiện cleared khớp command_id được lưu; không nhầm nó với control/control_ack của nhắc đo.

## Slide 9

Dữ liệu gốc và phân tích

09

Tái dựng, loại trùng, kiểm tra gap; thiếu mẫu PPG thì không nội suy.

Tiền xử lý để khảo sát

IQR, rolling mean, sai phân, Min–Max.

Lưu processed riêng, có phiên bản và hash.

DỮ LIỆU GỐC

Giữ để đối chiếu

Ước tính khi đạt chất lượng

BPM: đỉnh + tự tương quan. SpO₂: tỷ số AC/DC.

Nhiệt độ: trung vị mẫu phân biệt, hợp lệ.

SpO₂ chưa hiệu chuẩn; Monitor chỉ cảnh báo chỉ số hợp lệ.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

09 / 12

### Speaker Notes

Các thuật toán PPG, cổng chất lượng và ngưỡng phát hiện ngã không đổi trong lần pull này. Nhánh khảo sát vẫn lưu processed riêng; nhánh xem vẫn tính BPM, SpO₂ và trung vị nhiệt độ từ raw, đồng thời Monitor nay đọc raw_inbox và lưu tóm tắt phiên gồm độ đầy đủ, chất lượng, lý do cùng thời điểm nhận vào session_summaries. Chỉ phiên hoàn tất và chỉ số hợp lệ mới được xét vượt ngưỡng cấu hình, thông báo chống trùng theo thiết bị, phiên và chỉ số; nhiệt độ bề mặt mặc định tắt cảnh báo và phải ổn định nếu bật. BPM dùng đỉnh đối chiếu tự tương quan, SpO₂ dùng tỷ số AC/DC với đa thức chưa hiệu chuẩn, không dùng Min–Max độc lập cho hai kênh và không coi nhiệt độ bề mặt là thân nhiệt. Cấu hình cảnh báo mới tách khỏi đường ngưỡng đồ thị raw và không đổi thuật toán ước tính.

## Slide 10

Dashboard bốn tab

10

Tổng quan, Lịch đo, Thông báo và Dữ liệu; giao diện chụp từ code mới.

![Slide 10 Image 3](readback_files/image_6cd5422a3a4cee19.png)

Theo dõi trên web

01 Tổng quan / chỉ số

02 Lịch đo theo thiết bị

03 Thông báo / SOS / ngã

04 Dữ liệu / CSV / JSON

Ngưỡng cảnh báo cấu hình riêng.

NGUỒN MINH HỌA

Không phải phép đo người.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

10 / 12

### Speaker Notes

Web mới có bốn tab Tổng quan, Lịch đo, Thông báo và Dữ liệu, hiển thị giờ Việt Nam UTC+7. Tổng quan đưa kết quả đo, lịch sắp tới và thông báo cần chú ý lên cùng màn hình; các trạng thái thiếu kết quả, đang nhận hoặc cần đo lại được phân biệt. Tab Lịch đo hỗ trợ thêm, sửa, bật/tắt, xóa, còn tab Thông báo hiển thị nhắc, bỏ lịch, vượt ngưỡng và SOS/ngã, cho đánh dấu đã đọc cũng như xem mức xác nhận MQTT. Dữ liệu giữ biểu đồ raw, bản processed riêng và xuất CSV/JSON; cấu hình cảnh báo thật cần quyền ghi MongoDB, dữ liệu Minh họa không tạo lịch thật. Ảnh được chụp từ code tại commit 25787c0 đang chạy local, không phải dữ liệu người hoặc kiểm chứng cloud.

## Slide 11

Kiểm thử và kiểm chứng

11

Đã chạy lại tại commit 25787c0: có kiểm thử lịch đo, nhắc còi và giao diện mới.

1

2

3

4

Serial

Collector

MongoDB

Dashboard

Raw / NVS

Raw / sự kiện

Gói / revision

Phiên / cảnh báo

Trạng thái ACK

Lưu rồi phát ACK

Identity / digest

Cờ / xác nhận tắt

Thử thêm offline, reset, hủy tại chỗ và hết hạn lệnh; cần log thật để xác nhận.

Đạt: 52 test tự động, 13 ca MQTT tích hợp và các bài UI

MQTT loopback thật; MongoDB và thiết bị giả lập. Chưa kiểm chứng mạch thật.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

11 / 12

### Speaker Notes

Lần cập nhật này đã chạy lại 52 test qua unittest discover, không skip, gồm các test native C++ cho chuỗi nghi ngã, cache nhắc và chính sách còi, cùng logic worker, trạng thái tổng quan và giao diện. Mười ba ca tích hợp riêng chạy đạt với broker MQTT TCP loopback thật, callback Collector thật, MongoDB mongomock và thiết bị Python giả lập, dùng giờ điều khiển, không ghi Atlas hoặc gửi thiết bị thật. Các bài UI cơ bản, MongoDB giả lập và mở rộng đều đạt, kiểm tra lịch, thông báo đã đọc, ngưỡng, xuất dữ liệu và trạng thái lỗi kết nối trong phạm vi đã viết. Kết quả phần mềm không chứng minh sketch Arduino đầy đủ biên dịch/nạp được, lưu bền vững MongoDB thật, broker cloud TLS/ACL, còi thực, mất nguồn hoặc độ chính xác y tế.

## Slide 12

Kết luận và hướng phát triển

12

Giữ dữ liệu đo và sự kiện cảnh báo.

Giám sát, lịch đo và phân tích theo phiên.

Có lịch đo, thông báo và nhắc còi; cần kiểm chứng phần cứng và các chỉ số.

Ưu tiên tiếp theo

01 Thử lỗi mạng / nguồn

02 Hiệu chỉnh ngã / chỉ số

03 Đánh giá vận hành

Các bước phát triển đề xuất, chưa phải kết quả đã đạt.

Cảm ơn thầy và các bạn đã lắng nghe.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

12 / 12

### Speaker Notes

Hệ thống có thu và giữ dữ liệu theo phiên, giám sát SOS/nghi ngã, truyền ACK, dashboard phân tích cùng lịch đo, thông báo và nhắc còi từ Collector. Lời nhắc không tự yêu cầu đo và xác nhận nhận lời nhắc không thay kết quả phép đo. Các bước tiếp theo vẫn là kiểm chứng trên mạch và cloud thật, đánh giá phục hồi nguồn/mạng, sai số thuật toán và mức tiêu thụ điện khi giám sát liên tục.
