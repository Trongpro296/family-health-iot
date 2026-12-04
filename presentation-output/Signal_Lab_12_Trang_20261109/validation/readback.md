# Signal_Lab_12_Trang

- Source: `Signal_Lab_12_Trang.pptx`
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

![Slide 2 Image 2](readback_files/image_f9ccb3b2081b4ef5.png)

Thu dữ liệu và cảnh báo

PPG / nhiệt độ theo phiên
MPU / SOS giám sát liên tục.

Giữ phiên và sự kiện để
gửi lại khi gián đoạn.

Xem ước tính và yêu cầu
tắt báo động từ web.

Web hiện tại, nguồn Minh họa; không phải phép đo người

Nguyên mẫu nghiên cứu • Ngã và chỉ số sinh lý chưa được thẩm định thực tế

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

02 / 12

### Speaker Notes

Hệ thống thu PPG và nhiệt độ theo phiên, còn MPU và nút SOS được giám sát khi thiết bị đang hoạt động. Khi mạng gián đoạn, phiên đã lưu và sự kiện chưa ACK được giữ để gửi lại. Dashboard hỗ trợ xem ước tính và yêu cầu tắt báo động, nhưng các chỉ số sinh lý và thuật toán nghi ngã đều chưa được thẩm định trên người. Ảnh là tab dữ liệu thô của web hiện tại ở nguồn Minh họa, sử dụng dữ liệu tổng hợp.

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

PPG và cảnh báo độc lập

ACK raw / event sau lưu

Raw: khảo sát / ước tính

Event: SOS / nghi ngã

Tuyến dữ liệu có code triển khai; trạng thái cloud online cần kiểm chứng riêng.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

03 / 12

### Speaker Notes

ESP32 lưu phiên PPG trong LittleFS và cảnh báo trong NVS, sau đó truyền qua broker MQTT sử dụng TLS đến Collector Python. Collector kiểm tra, loại trùng và ghi MongoDB trước khi phát ACK tầng ứng dụng. MongoDB có năm collection cho nhánh đo và ba collection cảnh báo là alert_events, alert_states, alert_commands; dashboard đọc phiên và trạng thái cảnh báo từ đó. Nhánh raw/processed có thời hạn lưu mặc định bảy ngày, ba collection cảnh báo chưa có TTL; mô hình hiện tại sử dụng một Collector.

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

Mức kích LOW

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

MAX30102, MLX90614 và MPU dùng chung SDA GPIO21, SCL GPIO22 ở 100 kHz, tương ứng địa chỉ bus 0x57, 0x5A và 0x68. Firmware chấp nhận WHO_AM_I của MPU6050, MPU6500 hoặc MPU6515 sau khi kiểm tra cấu hình; không nhầm mã nhận dạng với địa chỉ I2C. SOS nối GPIO33 xuống GND dùng kéo lên nội, còi GPIO25 active LOW, ba LED đỏ, xanh lá và xanh dương ở GPIO26, 27, 32 active HIGH. Mỗi LED cần điện trở riêng, nguồn và mạch điều khiển phải phù hợp module thực tế; hình này là sơ đồ từ code, chưa phải ảnh mạch đã kiểm chứng.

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

Đỏ: báo động; lá: gửi; lam: đo. Giám sát và mạng chạy trên hai task.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

05 / 12

### Speaker Notes

Mỗi BOOT hoặc RESET yêu cầu một lượt đo, chỉ bắt đầu khi đã xử lý dữ liệu tồn, sự kiện chưa ACK và báo động đang hoạt động. MAX30102 chuyển đổi 400 mẫu mỗi giây và trung bình bốn mẫu để có đầu ra danh định 100 cặp mỗi giây, mỗi phiên 1.500 cặp chia 30 gói, nhiệt độ khoảng một lần mỗi giây. Task wearable chạy core 1 ưu tiên 2 với tick danh định 10 ms, task mạng chạy core 0 ưu tiên 1; sensorMutex và mqttMutex bảo vệ các tài nguyên chia sẻ. SOS, nghi ngã hoặc MPU lỗi/quá cũ hủy phiên RAM đang thu; sau đo thiết bị vẫn giám sát và không deep sleep.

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

Cảnh báo và tắt từ web

08

NVS giữ sự kiện đến event_ack. active=1, cleared=2; revision cũ không mở lại.

Streamlit

Collector

ESP32

Tạo alert_commands

command • QoS 1

Khớp event + lệnh còn hạn

Ghi cleared → gửi event có command_id → máy chủ xác nhận

queued → sent → confirmed

Hết 60 giây chưa xác nhận → unconfirmed

Bấm nút chưa có nghĩa đã tắt; chỉ xác nhận khi nhận sự kiện từ ESP32.

event_ack xác nhận lưu; lệnh tắt không retain và cần đồng hồ hợp lệ.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

08 / 12

### Speaker Notes

Cảnh báo dùng journal V3 có CRC và outbox NVS tối đa 32 bản ghi; trạng thái active và cleared tương ứng revision 1 và 2, bản cũ không được mở lại trạng thái đã tắt. Collector lưu lịch sử bất biến alert_events và trạng thái mới nhất alert_states trước event_ack, ACK này chỉ xác nhận lưu trữ. Trên web, nút yêu cầu tắt tạo alert_commands có thời hạn 60 giây, Collector chuyển lệnh QoS 1 không retain và ESP32 kiểm tra thiết bị, sự kiện, thời hạn. Chỉ khi ESP32 lưu cleared, tắt cục bộ và phản hồi command_id khớp thì server đánh dấu confirmed; queued hoặc sent chưa chứng minh đã tắt.

## Slide 9

Dữ liệu gốc và phân tích

09

Tái dựng, loại trùng, kiểm tra gap; thiếu mẫu PPG thì không nội suy.

Tiền xử lý để khảo sát

IQR, rolling mean, sai phân, Min–Max.

Lưu processed riêng, giữ raw để đối chiếu.

DỮ LIỆU GỐC

Giữ để đối chiếu

Ước tính khi đạt chất lượng

BPM: đỉnh + tự tương quan. SpO₂: tỷ số AC/DC.

Nhiệt độ: trung vị mẫu phân biệt, hợp lệ.

SpO₂ chưa hiệu chuẩn; nhiệt độ bề mặt không phải thân nhiệt.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

09 / 12

### Speaker Notes

Dữ liệu được tái dựng theo vị trí mẫu, loại trùng và kiểm tra gián đoạn trước khi phân tích; thiếu một gói còn 1.450 trên 1.500 mẫu và không được nội suy PPG để làm đủ phiên. Nhánh khảo sát đánh dấu IQR, rolling mean, sai phân và Min–Max, lưu processed riêng, còn nhánh ước tính chạy từ raw khi xem và không tự ghi kết quả vào MongoDB. Nhịp mạch dùng tín hiệu IR bỏ xu hướng và lọc Butterworth 0,5–5 Hz, đối chiếu đỉnh với tự tương quan, BPM bằng 60 chia trung vị IBI tính bằng giây. SpO₂ dùng R=(ACred/DCred)/(ACir/DCir) và đa thức tham khảo −45,060R²+30,354R+94,845, chưa hiệu chuẩn; không đưa hai kênh Min–Max vào AC/DC, còn nhiệt độ là trung vị các lần đọc phân biệt và không được coi là thân nhiệt.

## Slide 10

Dashboard từ code hiện tại

10

Web vừa chạy lại: chọn phiên, xem ước tính và lý do chất lượng, xuất dữ liệu.

![Slide 10 Image 3](readback_files/image_4f03ea7c147d277f.png)

Phiên và cảnh báo

01 Nguồn / thiết bị / phiên

02 Ba thẻ chỉ số nghiên cứu

03 Panel SOS / nghi ngã

04 Tắt từ web / xuất dữ liệu

Panel có cả khi chưa có PPG.

NGUỒN MINH HỌA

Không phải phép đo người.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

10 / 12

### Speaker Notes

Web được chạy lại từ mã hiện tại và ảnh này được chụp ở nguồn Minh họa, không phải phiên đo người. Người xem chọn nguồn, thiết bị và phiên, xem ba thẻ ước tính, cổng chất lượng, dữ liệu thô rồi xuất CSV hoặc JSON. Ở nguồn MongoDB, panel cảnh báo được dựng trước bộ chọn phiên nên vẫn hoạt động khi chỉ có sự kiện SOS hoặc ngã mà chưa có PPG. Việc xem chỉ cần quyền đọc, còn tạo lệnh tắt cần quyền ghi alert_commands và Collector đang hoạt động; không có sự kiện không chứng minh thiết bị online.

## Slide 11

Kiểm thử và kiểm chứng

11

Phần mềm đã kiểm tra; phần cứng cần log cùng phiên và cùng sự kiện.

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

33 kiểm thử tự động đạt; UI chạy riêng đạt

Chưa có bằng chứng toàn tuyến phần cứng hoặc đánh giá sai số trên người.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

11 / 12

### Speaker Notes

Ngày 09/11/2026, bộ unittest chạy 33 ca đạt, không có ca bị bỏ qua, có biên dịch và chạy C++ native cho chuỗi nghi ngã cùng journal; script giao diện chạy riêng cũng đạt. Các ca dùng dữ liệu tổng hợp và mock kiểm tra hợp đồng gói, cấu hình, tái dựng, cổng chất lượng, chống rollback sự kiện và việc bấm nút chưa báo tắt giả. Kiểm chứng phần cứng vẫn cần đối chiếu cùng session_id, event_id/revision và command_id qua Serial, Collector, MongoDB, dashboard. Chưa có bộ log toàn tuyến thực, đo độ trễ, pin, sai số trên người hoặc tỷ lệ phát hiện ngã để công bố.

## Slide 12

Kết luận và hướng phát triển

12

Giữ dữ liệu đo và sự kiện cảnh báo.

Giám sát liên tục, phân tích theo phiên.

Có mã nguồn và kiểm thử; cần kiểm chứng phần cứng, hiệu chỉnh ngã và chỉ số.

Ưu tiên tiếp theo

01 Thử lỗi mạng / nguồn

02 Hiệu chỉnh ngã / chỉ số

03 Đánh giá vận hành

Các bước phát triển đề xuất, chưa phải kết quả đã đạt.

Cảm ơn thầy và các bạn đã lắng nghe.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

12 / 12

### Speaker Notes

Hệ thống đã có mã nguồn cho thu và giữ dữ liệu theo phiên, giám sát SOS/nghi ngã, truyền có ACK và phân tích qua dashboard. Các bước tiếp theo là thử phục hồi mạng/nguồn trên mạch, đánh giá ngưỡng chuyển động và sai số chỉ số với nguồn tham chiếu, sau đó đo hiệu năng cùng mức tiêu thụ điện khi giám sát liên tục.
