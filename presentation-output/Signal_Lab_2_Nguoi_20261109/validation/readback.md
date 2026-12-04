# Signal_Lab_2_Nguoi_20261109_20261109_221416

- Source: `Signal_Lab_2_Nguoi_20261109_20261109_221416.pptx`
- Total slides: 21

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

## Slide 2

Bài toán, mục tiêu và phạm vi

02

Từ tín hiệu tại thiết bị đến dữ liệu có thể xem lại.

![Slide 2 Image 2](readback_files/image2.png)

Thu dữ liệu và cảnh báo

PPG / nhiệt độ theo phiên
MPU / SOS giám sát liên tục.

Giữ phiên và sự kiện để
gửi lại khi gián đoạn.

Xem ước tính và yêu cầu
tắt báo động từ web.

Ứng dụng thật • Nguồn Minh họa, không phải phép đo người

Nguyên mẫu nghiên cứu • Ngã và chỉ số sinh lý chưa được thẩm định thực tế

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

02 / 21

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

03 / 21

## Slide 4

Một phiên dữ liệu

04

Phiên là đơn vị bảo toàn; gói là đơn vị truyền.

1.500

100 Hz

≈15 s

cặp RED / IR

đầu ra danh định

mỗi phiên

Gói 1

Gói 2

Gói 3

…

Gói 30

30 gói × 50 cặp • Cùng device_id và session_id

Cấu hình: 400 chuyển đổi/giây ÷ averaging 4 → 100 Hz.

Nhiệt độ đọc khoảng 1 Hz • Các thời lượng là danh định, chưa đo trên mạch.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

04 / 21

## Slide 5

Giữ dữ liệu gốc để phân tích và đối chiếu

05

Hai nhánh dùng chung raw; kết quả xử lý được tách khỏi nguồn.

Tiền xử lý để khảo sát

Đánh dấu ngoại lệ, làm trơn và chuẩn hóa.

Lưu processed riêng, có phiên bản và hash đầu vào.

DỮ LIỆU GỐC

Giữ để đối chiếu

Ước tính từ raw khi xem

BPM, SpO₂ thử nghiệm, nhiệt độ bề mặt.

Không tự ghi ước tính vào MongoDB.

Min–Max dùng khảo sát; không đưa vào phép tính AC/DC.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

05 / 21

## Slide 6

Tái dựng và kiểm tra chất lượng phiên

06

Đủ số mẫu là điều kiện cấu trúc; chỉ số còn cần chất lượng tín hiệu.

Sắp theo index

Loại trùng

Phát hiện gap / segment

Phiên đầy đủ

Ca thử thiếu một gói

1.500 / 1.500

1.450 / 1.500

Phủ đủ chỉ số mẫu, không có gap.

Phát hiện khoảng thiếu 50 mẫu.

Tiếp tục kiểm tra chất lượng PPG.

Ca thử phần mềm, không phải lỗi mạch.

Không nội suy PPG thiếu để làm phiên có vẻ đầy đủ.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

06 / 21

## Slide 7

Ước tính nhịp mạch

07

Phát hiện đỉnh và tự tương quan phải đồng thuận trước khi báo nhịp.

Dò đỉnh

Khoảng giữa các nhịp

Đối chiếu

Bỏ nền

Đạt → báo nhịp

và lọc

Không đạt → nêu lý do

Tự tương quan

Chu kỳ lặp của tín hiệu

BPM = 60 / median(IBI)

IBI tính bằng giây.

Đã kiểm tra với sóng tổng hợp; chưa có đánh giá sai số trên người.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

07 / 21

## Slide 8

SpO₂ thử nghiệm và nhiệt độ bề mặt

08

Giá trị tính được luôn đi cùng phương pháp và giới hạn.

SpO₂ thử nghiệm

Nhiệt độ bề mặt

R = (ACred/DCred) / (ACir/DCir)

GY-906 / MLX90614

Trung vị các lần đọc
phân biệt, hợp lệ.

R → đa thức tham khảo.

Chỉ tính khi PPG đạt điều kiện.

Chưa hiệu chuẩn

Không phải thân nhiệt

Không thay máy đo y tế.

Độ ổn định là tiêu chí kỹ thuật.

Công thức, hệ số và ngưỡng chất lượng chi tiết được ghi trong speaker notes.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

08 / 21

## Slide 9

Quy trình kiểm chứng toàn tuyến

09

Đối chiếu session_id cho PPG; event_id + revision và command_id cho cảnh báo.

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

Quy trình dự kiến — chưa xác minh phần cứng

Cần bổ sung ảnh mạch, Serial, Collector và dữ liệu cùng một phiên thật.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

09 / 21

## Slide 10

Phần cứng và kết nối

10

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

10 / 21

## Slide 11

Vòng đời thiết bị hiện tại

11

RESET yêu cầu một lượt PPG / nhiệt độ; giám sát MPU / SOS tiếp tục sau lượt đo.

Khởi động

Gửi dữ liệu tồn

Chờ / thu phiên

Lưu → truyền

Giám sát / kết nối

Chưa hết → chưa thu

Cảm biến hợp lệ

Giữ đến đủ ACK

Tồn chưa gửi hết → tự thử lại, vẫn giám sát

Đo xong → giám sát liên tục • Không deep sleep

Ưu tiên báo động: SOS / nghi ngã hoặc MPU lỗi, trễ → hủy phiên RAM dở.

Bản mới không tắt Wi-Fi khi thu; I2C và MQTT được bảo vệ bằng mutex.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

11 / 21

## Slide 12

Giám sát song song và ưu tiên báo động

12

Tác vụ độc lập giữ nút SOS và giám sát chuyển động hoạt động khi mạng chờ.

Giám sát / SOS

Kết nối / cảnh báo

Luồng đo PPG

Core 1 • ưu tiên 2 • tick 10 ms

Core 0 • ưu tiên 1

Chờ yêu cầu / dữ liệu tồn

MPU, nút, LED, còi

Wi-Fi, NTP, MQTT

Thu → LittleFS → gửi raw

Báo động có thể ngắt lượt đo

Gửi lại sự kiện chờ ACK

Không lưu phiên bị ngắt

sensorMutex chia sẻ bus I2C • mqttMutex chia sẻ MQTT

Báo động → Gửi dữ liệu → Chờ / đo

Đỏ: chờ hủy / báo động • Xanh lá: gửi • Xanh dương: chờ / đo

LED là trạng thái vận hành; không phải chỉ báo sức khỏe hay bằng chứng online.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

12 / 21

## Slide 13

Phát hiện nghi ngã và thao tác SOS

13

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

13 / 21

## Slide 14

Lưu cảnh báo và xác nhận sự kiện

14

Hàng đợi cảnh báo dùng NVS, tách khỏi tệp phiên PPG trong LittleFS.

MongoDB

ESP32 / NVS

event

Collector

alert_events: lịch sử bất biến

CRC • tối đa 32 bản ghi

Kiểm tra / loại trùng

alert_states: revision mới nhất

Giữ đến event_ack khớp

w=1, j=True trước event_ack

event_ack sau lưu bền vững

active: revision 1 → cleared: revision 2

Cùng ID + revision + digest → nhận lại an toàn; revision cũ không mở lại báo động.

Journal V3 có CRC; chuyển bản cũ hợp lệ và giữ bản gốc, không ghi đè hàng đợi đầy.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

14 / 21

## Slide 15

Yêu cầu tắt báo động từ web

15

Panel cảnh báo xuất hiện cả khi chưa có phiên đo PPG • Luồng thể hiện theo code.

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

Lệnh không retain; cần Collector, đồng hồ hợp lệ và quyền ghi DB của web.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

15 / 21

## Slide 16

LittleFS và phục hồi phiên

16

Ranh giới bảo toàn nằm ở bước ghi phiên hợp lệ.

CRC + cấu trúc hợp lệ

RAM

Tệp .tmp

Tệp .ready

Thu đủ phiên

Flush / close / đọc lại

Phiên hoàn tất để replay

Đã ghi hợp lệ vào flash

Khi khởi động lại

Phạm vi phục hồi

Khôi phục .tmp hoàn chỉnh;
kiểm tra rồi gửi lại phiên hợp lệ.

RAM dở có thể mất khi cắt nguồn.
Chưa thử cắt nguồn trên phần cứng.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

16 / 21

## Slide 17

MQTT/TLS và hợp đồng gói PPG

17

Nhánh PPG giữ raw/ack; nhánh cảnh báo có event, event_ack và command riêng.

iot/<id>/raw • raw publish QoS 0

ESP32

Collector

qua broker

iot/<id>/ack • ACK publish QoS 1, retain=false

Gói raw rút gọn

TLS và đồng bộ giờ

device_id · session_id · batch_index

Xác minh CA và hostname.

sample_count · sample_start_index

NTP phục vụ đồng hồ TLS.

RED / IR · nhiệt độ · cờ đồng hồ

Mẫu PPG không mang timestamp UTC.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

17 / 21

## Slide 18

Gửi lại an toàn nhờ lưu trước ACK

18

Raw: retry 2 giây • Chờ ACK 120 giây sau lần gửi đầu thành công • Ngân sách 300 giây.

ESP32

Broker

Collector

MongoDB

raw / retry

kiểm tra gói

1. Lưu raw_inbox

w=1, j=True hoàn tất

2. Phát ACK

3. Projection sau ACK

Mất ACK → gửi lại • Cùng identity + digest → ACK lại • Khác digest → từ chối.

Thiết bị chỉ xóa phiên sau đủ 30 ACK khớp.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

18 / 21

## Slide 19

MongoDB và đường đọc dữ liệu

19

5 collection PPG + 3 collection cảnh báo: alert_events, alert_states, alert_commands.

raw_timeseries

Đường đọc web

raw_inbox

Mỗi document = một gói

Loại trùng batch_id

Nguồn để khôi phục

quarantine

processed_timeseries

processed_registry

Kết quả khảo sát

Theo dõi phiên / hash

Lưu gói lỗi để kiểm tra

Raw / processed: TTL 7 ngày • Cảnh báo chưa có TTL.

Mô hình hiện tại: một Collector; không khẳng định exactly-once toàn hệ thống.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

19 / 21

## Slide 20

Dashboard và trải nghiệm sử dụng

20

Chọn một phiên, xem chỉ số và lý do chất lượng, rồi xuất dữ liệu.

![Slide 20 Image 3](readback_files/image2.png)

Phiên và cảnh báo

01 Nguồn / thiết bị / phiên

02 Ba thẻ chỉ số nghiên cứu

03 Panel SOS / nghi ngã

04 Tắt từ web / xuất dữ liệu

Panel hiện cả khi chưa có phiên.

NGUỒN MINH HỌA

Không phải phép đo người.

SIGNAL LAB • IoT PPG & NHIỆT ĐỘ

20 / 21

## Slide 21

Kết luận và hướng phát triển

21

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

21 / 21
