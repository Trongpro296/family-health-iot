from pathlib import Path
from copy import deepcopy
import sys, json, re, zipfile, hashlib, math
from lxml import etree as E
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
FIG=ROOT/'figures'; FIG.mkdir(exist_ok=True)
SRC=Path('D:/Project/IOT/bao-cao-IoT-cap-nhat-code-02-11-2026.docx')
OUT=Path('D:/Project/IOT/bao-cao-IoT-cap-nhat-code-09-11-2026.docx')
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS={'w':W}

# Diagrams are explanatory drawings from the current source, never hardware photos.
FONT='C:/Windows/Fonts/times.ttf'
BOLD='C:/Windows/Fonts/timesbd.ttf'
BLUE='#E9F0F7'; GREY='#F2F2F2'; INK='#182B40'
class Canvas:
 def __init__(self,name,h):
  self.name=name;self.im=Image.new('RGB',(1600,h),'white');self.d=ImageDraw.Draw(self.im)
 def text(self,xy,s,size=34,bold=False,fill=INK,anchor='mm'):
  self.d.multiline_text(xy,s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=fill,anchor=anchor,align='center',spacing=10)
 def box(self,xy,s,size=34,fill=BLUE):
  self.d.rounded_rectangle(xy,radius=12,fill=fill,outline=INK,width=3)
  self.text(((xy[0]+xy[2])/2,(xy[1]+xy[3])/2),s,size)
 def arrow(self,pts,label=None,at=None):
  self.d.line(pts,fill=INK,width=4,joint='curve')
  x,y=pts[-1];a=math.atan2(y-pts[-2][1],x-pts[-2][0]);r=16
  self.d.polygon([(x,y),(x-r*math.cos(a-.5),y-r*math.sin(a-.5)),(x-r*math.cos(a+.5),y-r*math.sin(a+.5))],fill=INK)
  if label:self.text(at,label,28)
 def save(self):self.im.save(FIG/(self.name+'.png'),dpi=(240,240))

def diagrams():
 c=Canvas('architecture',880)
 c.box((45,90,430,285),'ESP32\nPPG • nhiệt độ\nMPU • SOS')
 c.box((610,90,990,285),'Broker MQTT\nKết nối TLS')
 c.box((1170,90,1555,285),'Collector Python\nKiểm tra • lưu • ACK')
 c.arrow([(430,175),(610,175)],'raw / event',(520,135));c.arrow([(990,175),(1170,175)])
 c.box((1170,450,1555,635),'MongoDB\nDữ liệu gốc và cảnh báo')
 c.arrow([(1360,285),(1360,450)],'Ghi trước ACK',(1360,368))
 c.box((610,450,990,635),'Streamlit\nXem phiên • yêu cầu tắt')
 c.arrow([(1170,500),(990,500)],'Đọc',(1080,465))
 c.arrow([(990,590),(1130,590),(1130,630),(1170,630)])
 c.box((45,450,430,635),'Lưu trên thiết bị\nLittleFS: phiên PPG\nNVS: cảnh báo và outbox',32,GREY)
 c.arrow([(235,285),(235,450)])
 c.arrow([(1280,285),(1280,350),(800,350),(800,285)])
 c.arrow([(610,245),(430,245)],'ACK / command',(520,320))
 c.text((800,775),'Hai luồng độc lập: dữ liệu theo phiên và sự kiện SOS / nghi ngã',35,True)
 c.text((800,835),'ACK xác nhận lưu trữ; lệnh tắt chỉ hoàn tất khi có sự kiện cleared từ ESP32',30)
 c.save()
 c=Canvas('wiring',950)
 c.box((60,275,560,750),'ESP32\n\nGPIO21 — SDA\nGPIO22 — SCL\nGPIO25 — còi LOW\nGPIO26/27/32 — LED\nGPIO33 — SOS',38)
 for y,t in [(65,'MAX30102\nI2C 0x57'),(255,'GY-906 / MLX90614\nI2C 0x5A'),(445,'MPU6050 / 6500 / 6515\nBus 0x68; AD0 nối GND')]:
  c.box((920,y,1540,y+145),t,36);c.arrow([(560,370),(735,370),(735,y+72),(920,y+72)])
 c.text((733,220),'SDA / SCL\n100 kHz',30)
 c.box((920,650,1540,790),'SOS: GPIO33 ↔ GND\nLED: mỗi nhánh một R 330 Ω\nCòi: GPIO25 điều khiển module',32,GREY)
 c.arrow([(560,650),(920,720)])
 c.text((800,855),'GND chung • logic SDA/SCL 3,3 V • kiểm tra nguồn theo module thực tế',32,True)
 c.text((800,910),'Sơ đồ kết nối logic; không thay thế sơ đồ nguồn và mạch đệm của module còi',30)
 c.save()
 c=Canvas('lifecycle',1050)
 for xy,t in [((80,45,650,175),'BOOT / RESET: yêu cầu một lượt đo'),((80,245,650,375),'Kiểm tra LittleFS và NVS\nKhôi phục báo động nếu còn'),((80,445,650,575),'Gửi backlog; chờ ACK\nBáo động phải được hủy / tắt'),((80,645,650,775),'Chờ tiếp xúc → thu 1.500 cặp\nLưu .tmp → kiểm tra → .ready'),((80,845,650,995),'Gửi đủ 30 gói → xóa tệp\nTiếp tục giám sát; không deep sleep')]:c.box(xy,t,33)
 for y in [175,375,575,775]:c.arrow([(365,y),(365,y+70)])
 c.box((900,70,1530,265),'Task wearable, chu kỳ danh định 10 ms\nMPU + nút SOS + LED / còi\nƯu tiên báo động',34)
 c.box((900,385,1530,580),'Nghi ngã: chờ hủy 6 giây\nSOS: báo động ngay\nGiữ SOS 2 giây: hủy / tắt',34)
 c.arrow([(1215,265),(1215,385)])
 c.box((900,740,1530,960),'Báo động hoặc lỗi MPU:\nhủy phiên đang thu trong RAM\nSau xử lý, kiểm tra backlog lại',34,GREY)
 c.arrow([(1215,580),(1215,740)]);c.arrow([(900,850),(770,850),(770,510),(650,510)])
 c.save()
 c=Canvas('fall_sequence',840)
 for xy,t in [((40,70,470,240),'IDLE\nTheo dõi nền gia tốc'),((585,70,1015,240),'MOVEMENT\nGia tốc thấp / quay / va chạm'),((1130,70,1560,240),'POST_IMPACT\nĐã vượt ngưỡng va chạm')]:c.box(xy,t,34)
 c.arrow([(470,155),(585,155)]);c.arrow([(1015,155),(1130,155)],'≤ 1.000 ms',(1070,295))
 c.box((910,425,1560,610),'Trong cửa sổ 3.000 ms:\nTĩnh liên tục ≥ 800 ms\nvà đổi hướng ≥ 45° hoặc quay đủ lớn',34)
 c.arrow([(1345,240),(1345,425)])
 c.box((40,425,690,610),'NGHI NGÃ → chờ hủy 6 giây\nHết hạn: báo còi + LED đỏ\nLưu và gửi sự kiện active',34)
 c.arrow([(910,515),(690,515)])
 c.text((800,710),'Gián đoạn mẫu > 100 ms hoặc hết cửa sổ: hủy chuỗi nhận diện',34,True)
 c.text((800,780),'Ngưỡng thử nghiệm cho mô hình; chưa có đánh giá độ nhạy hoặc báo nhầm trên người',30)
 c.save()
 c=Canvas('raw_ack',920)
 xs=[160,690,1290]
 for x,t in zip(xs,['ESP32 + LittleFS','Collector','MongoDB']):
  c.box((x-145,20,x+145,115),t,32)
  c.d.line([(x,115),(x,865)],fill='#A0A0A0',width=3)
 c.arrow([(160,195),(690,195)],'1. raw: cùng định danh gói',(430,160))
 c.arrow([(690,310),(1290,310)],'2. save_raw → raw_inbox',(980,275))
 c.arrow([(1290,415),(690,415)],'3. Hoàn tất w=1, j=True',(980,380))
 c.arrow([(690,535),(160,535)],'4. ACK saved=true',(430,500))
 c.arrow([(690,665),(1290,665)],'5. Projection → raw_timeseries',(980,630))
 c.text((790,765),'Mất ACK: gửi lại cùng gói; cùng ID và digest → ACK lại',32,True)
 c.text((790,835),'Xóa tệp LittleFS chỉ khi đủ 30 ACK; projection lỗi vẫn có raw_inbox để phục hồi',29)
 c.save()
 c=Canvas('clear_command',1000)
 labels=['Streamlit','MongoDB / Collector','ESP32']
 xs=[170,800,1425]
 for x,t in zip(xs,labels):
  c.box((max(10,x-170),20,min(1590,x+170),120),t,30);c.d.line([(x,120),(x,950)],fill='#AAA',width=3)
 steps=[(170,800,215,'1. Tạo command_id; queued; hạn 60 giây'),(800,1425,350,'2. Gửi command, QoS 1, retain=false'),(1425,800,535,'3. Lưu NVS → tắt → event cleared + command_id'),(800,1425,675,'4. Lưu lịch sử / trạng thái → event_ack'),(800,170,830,'5. confirmed khi khớp phản hồi ESP32')]
 for a,b,y,t in steps:c.arrow([(a,y),(b,y)],t,((a+b)/2,y-40))
 c.text((800,950),'queued / sent chưa xác nhận tắt; hết hạn chưa có phản hồi → unconfirmed',31,True)
 c.save()
 c=Canvas('analysis_branches',760)
 c.box((545,30,1055,160),'Dữ liệu gốc theo phiên\nraw_inbox → raw_timeseries',36)
 c.box((45,290,745,510),'Nhánh khảo sát: preprocess.py\nIQR • rolling mean • sai phân • Min–Max\nLưu processed_timeseries',34)
 c.box((855,290,1555,510),'Nhánh phân tích: physiology.py\nTái dựng → kiểm tra chất lượng → lọc\nBPM • SpO₂ thử nghiệm • nhiệt độ',34)
 c.arrow([(700,160),(700,220),(395,220),(395,290)])
 c.arrow([(900,160),(900,220),(1205,220),(1205,290)])
 c.text((800,610),'Hai nhánh cùng đọc raw; không ghi đè dữ liệu gốc',36,True)
 c.text((800,690),'Phân tích khi xem: không lấy Min–Max làm đầu vào AC/DC; không tự lưu ước tính',31)
 c.save()

def blocks():
 text=Path('D:/Project/IOT/report-work/update-2026-11-02/chapters-final.txt').read_text(encoding='utf-8')
 out=[]
 for line in text.splitlines():
  if line.startswith('# '):out.append({'level':1,'title':line[2:],'lines':[]})
  elif line.startswith('## '):out.append({'level':2,'title':line[3:],'lines':[]})
  elif line.strip():out[-1]['lines'].append(line)
 return out

UPDATES={
'Giao tiếp I2C':'''I2C sử dụng hai đường SDA và SCL để kết nối nhiều thiết bị có địa chỉ khác nhau trên cùng bus. Các đường tín hiệu cần điện trở kéo lên phù hợp. ACK/NACK trong giao dịch byte của I2C khác với ACK tầng ứng dụng xác nhận dữ liệu đã lưu trong hệ thống.
ESP32 sử dụng SDA tại GPIO21 và SCL tại GPIO22, tốc độ bus 100 kHz. MAX30102 ở địa chỉ 0x57, MLX90614 ở 0x5A và MPU ở 0x68 khi AD0 nối GND. Ba module dùng chung bus, nguồn logic SDA/SCL 3,3 V và GND. Nguồn cấp phải được đối chiếu với từng module thực tế.
Firmware dùng sensorMutex để tuần tự hóa truy cập Wire giữa vòng thu PPG và task MPU. Giải pháp này tránh hai task đồng thời thay đổi một giao dịch I2C; nó không tự bảo đảm không có lỗi bus hoặc gián đoạn mẫu.''',
'Kiến trúc tổng thể':'''Hệ thống gồm ESP32, broker MQTT/TLS, Collector Python, MongoDB và Streamlit. ESP32 thực hiện hai nhiệm vụ: thu PPG và nhiệt độ theo phiên; giám sát chuyển động và nút SOS liên tục khi thiết bị đang hoạt động. Broker chuyển tiếp dữ liệu, sự kiện, xác nhận và lệnh giữa ESP32 với Collector.
Đường dữ liệu phiên là ESP32 → raw → Collector → raw_inbox → raw_timeseries → dashboard. ACK được phát sau khi dữ liệu gốc đã lưu bền vững, trước bước projection sang Time-Series. Dashboard đọc các gói của phiên, tái dựng mẫu và phân tích trong bộ nhớ.
Đường cảnh báo là ESP32 → event → Collector → alert_events và alert_states. Phản hồi event_ack xác nhận lưu trữ, không tắt còi tại thiết bị. Khi người dùng yêu cầu tắt trên web, lệnh được lưu vào alert_commands, Collector gửi qua topic command; chỉ sự kiện cleared khớp từ ESP32 mới xác nhận thao tác hoàn tất.
Wi-Fi được duy trì để chuyển sự kiện và nhận lệnh; firmware không còn chuyển sang deep sleep sau phiên. Task cảm biến/nút và task mạng được tách để tác vụ DNS, TLS hoặc replay không phải là một vòng chờ duy nhất chặn xử lý SOS. Không suy ra giám sát không gián đoạn qua RESET, mất nguồn, ghi flash hoặc lỗi bus.
{{FIG:architecture|Hình 3.1 Kiến trúc hệ thống và hai luồng dữ liệu}}
Nhánh preprocess.py lưu bản biến đổi riêng. Nhánh physiology.py chạy khi xem, giữ nguyên dữ liệu gốc và chưa tự ghi lịch sử ước tính vào MongoDB.''',
'Thiết kế phần cứng':'''Phần cứng gồm ESP32, MAX30102, GY-906/MLX90614, module MPU, nút SOS thường hở, ba LED báo trạng thái, còi chủ động và dây kết nối. MAX30102 và MLX90614 phục vụ phép đo theo phiên; MPU và nút SOS phục vụ nhánh cảnh báo.
{{FIG:wiring|Hình 3.2 Sơ đồ kết nối logic giữa ESP32 và các module}}
{{TABLE:wiring|Bảng 3.1 Phân bố chân và điều kiện kết nối}}
Mỗi LED sử dụng điện trở hạn dòng riêng, ví dụ 330 Ω, mắc theo chiều GPIO → điện trở → anode LED; cathode nối GND. Cấu hình hiện tại dùng LED active HIGH. Nút SOS nối GPIO33 với GND, dùng INPUT_PULLUP nên mức nhấn là LOW. Còi điều khiển GPIO25, active LOW; module dòng lớn cần tầng điều khiển phù hợp.
Firmware kiểm tra WHO_AM_I để nhận dạng MPU6050 (0x68), MPU6500 (0x70) hoặc MPU6515 (0x74). Đây là giá trị thanh ghi nhận dạng, không phải địa chỉ I2C: địa chỉ bus vẫn là 0x68. Không khẳng định module đang lắp là MPU6050 chỉ dựa trên nhãn bán hàng.
MAX30102 cần vị trí đặt ngón tay ổn định; MLX90614 phải hướng về bề mặt đo. Với mô hình đeo, thao tác cầm thiết bị để đo có thể ảnh hưởng chuyển động MPU, vì vậy cần khảo sát ảnh hưởng bố trí vỏ và vị trí đeo khi đánh giá báo nhầm.''',
'Thiết kế luồng hoạt động và các trạng thái thiết bị':'''Mỗi BOOT/RESET tạo yêu cầu một lượt đo. Thiết bị khôi phục LittleFS và journal cảnh báo, gửi phiên cũ trước khi thu mới. Yêu cầu đo chỉ được thực hiện khi không còn phiên chờ, sự kiện chưa ACK hoặc báo động đang hoạt động; các cảm biến và lưu trữ phải sẵn sàng.
Khi đủ điều kiện, thiết bị chờ tiếp xúc ổn định rồi thu đủ 1.500 cặp RED/IR và các lần đọc nhiệt độ hợp lệ. Phiên hoàn tất được lưu .tmp, kiểm tra và đổi tên .ready. Sau khi nhận đủ 30 ACK, tệp mới bị xóa. Thiết bị tiếp tục giám sát MPU/SOS; người dùng nhấn RESET để yêu cầu phiên mới.
{{FIG:lifecycle|Hình 3.3 Vòng đời một yêu cầu đo và nhánh giám sát độc lập}}
Khi xuất hiện SOS hoặc nghi ngã, báo động có ưu tiên cao hơn gửi dữ liệu và đo. Phiên đang thu trong RAM bị hủy; sau khi hủy/tắt báo động và xử lý hết backlog, yêu cầu đo chưa hoàn tất có thể được thử lại. Lỗi MPU hoặc tuổi mẫu vượt 100 ms cũng làm mất tính hợp lệ của chuỗi chuyển động và ngắt phiên thu.
SOS nhấn rồi thả ngắn tạo báo động ngay. Nghi ngã mở cửa sổ hủy sáu giây, LED đỏ nhấp nháy nhưng chưa phát còi; hết hạn mới kích hoạt còi và sự kiện active. Giữ SOS hai giây để hủy hoặc tắt báo động. Giữ nút ở trạng thái bình thường không tạo SOS khi thả; thao tác giữ không cắt nguồn.
Khi đã có phiên .ready nhưng truyền thất bại trong ngân sách 300 giây, thiết bị giữ tệp và thử replay lại sau khoảng 30 giây. Trạng thái này chặn phiên đo mới nhưng nhánh giám sát vẫn được lập lịch hoạt động.''',
'Thiết kế cơ sở dữ liệu':'''Cơ sở dữ liệu mặc định là signal_lab. Tám collection được chia thành nhóm dữ liệu đo và nhóm cảnh báo. Khóa, nguồn thời gian và cơ chế lưu giữ khác nhau theo vai trò từng collection.
{{TABLE:collections|Bảng 3.3 Các collection và vai trò lưu trữ}}
raw_inbox lưu gói gốc đã chuẩn hóa, digest và trạng thái projected, là căn cứ phát ACK. raw_timeseries dùng timeField=ts, metaField=meta, mỗi document chứa một gói mẫu; batch_id nối với inbox. Khi đọc phải loại trùng batch_id trước khi tái dựng theo vị trí mẫu.
alert_events giữ từng revision bất biến, khóa thiết bị–sự kiện–revision và digest nội dung. alert_states giữ trạng thái mới nhất của cùng sự kiện; điều kiện cập nhật revision ngăn bản active đến muộn mở lại sự kiện đã cleared. alert_commands giữ lệnh và tiến trình queued, sent, confirmed hoặc unconfirmed.
RETENTION_DAYS mặc định bảy ngày được áp dụng cho raw_inbox, hai collection Time-Series và processed_registry. quarantine có thời hạn bảy ngày cố định trong code. Ba collection cảnh báo hiện chưa có TTL tự động. TTL xóa bất đồng bộ; dữ liệu cần đối chiếu dài hạn phải được xuất hoặc cấu hình lưu giữ phù hợp.
Các kết quả BPM, SpO₂, cổng chất lượng và thống kê nhiệt độ được tính khi xem. Chúng chưa có collection lưu lịch sử riêng; không được nhầm với processed_timeseries.''',
'Firmware ESP32':'''Firmware chính là HealthRawDirect.ino, phối hợp với FirmwareTypes.h, Wearable.h, WearableConfig.h, FallDetector.h, MpuProfile.h và AlertJournal.h. Thư viện gồm Arduino-ESP32, SparkFun MAX3010x, Adafruit MLX90614/BusIO, PubSubClient và ArduinoJson. MPU được đọc thanh ghi qua Wire, không bổ sung thư viện MPU riêng.
wearableTask chạy core 1, ưu tiên 2, chu kỳ lập lịch danh định 10 ms để xử lý MPU, nút SOS, LED và còi. networkTask chạy core 0, ưu tiên 1, phục vụ kết nối và sự kiện. sensorMutex bảo vệ Wire, mqttMutex tuần tự hóa client MQTT, alertMutex bảo vệ trạng thái và hàng đợi cảnh báo. Chu kỳ lập lịch không phải số đo bảo đảm thời gian thực trong mọi tình huống.
MAX30102 được cấu hình RED/IR, tốc độ chuyển đổi 400 mẫu/giây, trung bình bốn mẫu, tạo đầu ra danh định 100 cặp/giây. Cấu hình được đọc kiểm tra lại. Ngưỡng IR tiếp xúc là 50.000, yêu cầu ổn định một giây. Mỗi phiên có 1.500 cặp, chia 30 gói × 50 cặp, thời gian mẫu danh định 15 giây.
Nhiệt độ được đọc khoảng mỗi giây, tối đa 16 lần trong cấu trúc phiên và cần ít nhất năm lần hợp lệ. Phiên bị hủy/thu lại khi mất tiếp xúc, lỗi FIFO hoặc I2C, gián đoạn phục vụ FIFO trên 100 ms; báo động hoặc MPU lỗi/mẫu quá cũ cũng ngắt phiên. Wi-Fi không bị tắt như luồng cũ.
RawSession giữ định dạng nhị phân cũ, kích thước theo static_assert là 12.632 byte. LittleFS giữ tối đa tám phiên, không ghi đè phiên chưa ACK và không tự format khi lỗi mount. Khi commit, firmware ghi .tmp, flush/close, đọc kiểm tra cấu trúc và CRC32 rồi đổi tên .ready. Tệp lỗi được giữ để chẩn đoán và chặn thu mới.
PubSubClient xuất bản raw bằng publish mặc định QoS 0. Nếu chưa có ACK, gói được gửi lại khoảng hai giây/lần. ACK_WAIT_MS hiện là 120.000 ms, tính từ lần publish thành công đầu tiên của gói; tổng ngân sách replay/upload là 300.000 ms. Chỉ khi đủ ACK cho cả phiên mới xóa tệp. Đăng ký QoS 1 của Collector không nâng mức xuất bản QoS 0 của thiết bị.
LED xanh dương sáng khi chờ/thu; LED xanh lá nháy 150 ms sáng và 850 ms tắt khi gửi raw hoặc còn sự kiện chờ. LED đỏ dành cho nghi ngã/báo động. Còi chỉ phát khi báo động active, không còn các tiếng bíp đo/gửi/hoàn tất của phiên bản cũ. Thứ tự hiển thị ưu tiên là báo động → gửi → đo.
NVS lưu snapshot journal_v3 gồm trạng thái nghi ngã/báo động và outbox tối đa 32 bản ghi. AlertJournal.h mã hóa byte tường minh, kiểm tra CRC và schema, tránh ghi trực tiếp phần đệm của struct. Journal cũ 16/32 bản ghi hợp lệ được chuyển sang khóa mới, giữ nguyên khóa gốc; journal V3 lỗi không tự quay về bản cũ.
Khi RESET, báo động active được khôi phục; nếu đang chờ hủy thì cửa sổ sáu giây bắt đầu lại. ACK chỉ loại bản ghi đầu hàng đợi đúng event_id/revision sau khi trạng thái loại bỏ đã được lưu. ACK không xóa trạng thái báo động hiện hành. Queue đầy không được ghi đè sự kiện chưa ACK; lỗi journal được báo và chặn đo mới.
Chẩn đoán qua Serial 9600 baud gồm I2C SCAN, WHO_AM_I, MPU ERROR, LED OUT, EVENT SENT và EVENT ACK. LED_TEST hỗ trợ kiểm tra ánh sáng từng chân. SIM_FALL/SIM_SOS mặc định tắt; khi bật chỉ dùng để kiểm thử luồng trạng thái, không chứng minh nhận diện ngã từ cảm biến.''',
'Cấu hình broker MQTT Cloud':'''Broker MQTT Cloud chuyển tiếp raw, ACK, sự kiện và lệnh. Với EMQX Cloud, cấu hình hostname, cổng TLS, tài khoản và CA theo dịch vụ sử dụng. Không đưa thông tin đăng nhập hoặc địa chỉ riêng vào báo cáo.
configure_mqtt_cloud.py tạo/cập nhật .env cho Python và MqttCloud.h cho ESP32, giữ cấu hình MongoDB hiện có. check_mqtt.py kiểm tra kết nối broker; WiFiConfig.h quản lý mạng Wi-Fi. Chỉ chạy một Collector tương ứng triển khai hiện tại.
ACL của thiết bị phải cho phép publish raw và event; subscribe ack, event_ack và command. Collector cần quyền ngược lại. ACL chỉ có raw/ack của phiên bản cũ phải được bổ sung; ACK và command dùng retain=False để tránh phát lại bản lưu cũ.
ESP32 đồng bộ thời gian trước TLS và vẫn kiểm tra CA/hostname. Nếu NTP không khả dụng, lệnh Serial TIME có thể đặt Unix time mới từ máy tin cậy; đây là đặt giờ thủ công, không chứng minh NTP đã hoạt động. Timeout phản hồi MQTT hiện là 15 giây, backoff kết nối lại 10 giây sau khi kết thúc lần thử. Kiểm tra DNS/TCP hỗ trợ tìm lỗi nhưng TCP thành công chưa xác nhận TLS/MQTT thành công.''',
'Collector Python: kiểm tra gói, lưu bền vững, loại trùng, phát ACK':'''collector.py sử dụng Paho MQTT và PyMongo, khởi tạo collection trước khi nhận dữ liệu và xử lý inbox còn chờ projection. Nếu MongoDB chưa sẵn sàng, chương trình chờ và thử lại. Collector đăng ký raw và event, phân nhánh kiểm tra theo topic.
Với raw, model.py kiểm tra topic/device_id, schema, kiểu số nguyên, độ dài RED/IR, chỉ số mẫu và gói. ADC hợp lệ nằm trong khoảng 0–262.143. _id là SHA-256 theo thiết bị–phiên–gói; digest được tính từ nội dung chuẩn hóa. Cùng khóa và digest là retry hợp lệ; cùng khóa nhưng digest khác bị từ chối.
save_raw ghi raw_inbox với WriteConcern(w=1, j=True). Sau khi ghi thành công hoặc xác nhận bản giống hệt đã có, Collector phát ACK QoS 1, retain=False. Theo tài liệu MongoDB, đây là xác nhận của một thành viên kèm journal, chưa phải majority và vẫn có giới hạn trước failover replica set.
{{FIG:raw_ack|Hình 4.1 Thứ tự lưu dữ liệu gốc và phát ACK tầng ứng dụng}}
Projection sang raw_timeseries được thử sau ACK. Nếu lỗi, raw_inbox vẫn giữ gói để phục hồi. Crash có thể tạo bản Time-Series lặp; phía đọc loại trùng batch_id. Khi ghi gốc thất bại, Collector không phát application ACK và kết nối lại; ESP32 tiếp tục giữ tệp.
Với event, validate_event giới hạn payload 1.024 byte, kiểm tra topic/thiết bị, event_id, schema_version=1, kind fall/sos, revision active=1 hoặc cleared=2 và các mốc thời gian. save_event ghi alert_events bất biến và cập nhật alert_states bằng write concern có journal trước khi trả event_ack. Digest khác trên cùng revision bị từ chối; active cũ không ghi đè cleared mới.
Worker lệnh chạy khoảng hai giây/lần, chuyển các yêu cầu còn hạn sang topic command bằng QoS 1, không retain. Publish thành công chỉ đổi thành sent. Sự kiện cleared khớp device_id, event_id và command_id mới đổi lệnh thành confirmed; lệnh hết hạn chưa được xác nhận chuyển unconfirmed.
{{FIG:clear_command|Hình 4.2 Quy trình yêu cầu tắt báo động và xác nhận từ thiết bị}}
ESP32 kiểm tra định danh lệnh, đúng báo động đang active và thời hạn với đồng hồ hợp lệ. Sau khi lưu trạng thái cleared vào NVS, thiết bị tắt báo động và gửi sự kiện phản hồi. Một ACK lưu trữ hoặc một thông báo sent trên server không thay thế xác nhận này.''',
'Môi trường, kịch bản và tiêu chí đánh giá':'''Nội dung hiện thực được đối chiếu tại commit 1fde7f0922181ff1e33b64a37bf2461ed1f48242, ngày cập nhật báo cáo 09/11/2026. Môi trường phần mềm gồm Python, các dependency của iot_lab và trình biên dịch C++ dùng cho kiểm thử native. Các thay đổi cấu hình riêng không được công bố.
Phần cứng thiết kế gồm ESP32, MAX30102, MLX90614, MPU, ba LED, SOS và còi. Bộ kiểm thử tự động dùng dữ liệu tổng hợp, mock cơ sở dữ liệu và Streamlit AppTest. Không kết nối phần cứng hoặc ghi dịch vụ dữ liệu thật trong các ca tự động.
Tiêu chí cho dữ liệu đo là đủ 30 gói duy nhất/1.500 cặp, giữ định danh khi retry, nhận biết khoảng thiếu và chỉ xóa tệp sau đủ ACK. Tiêu chí cảnh báo là không ACK khi ghi lỗi, không mở lại cleared bởi active cũ, không báo tắt thành công chỉ từ queued/sent và không ghi đè hàng đợi chưa ACK.
Các kịch bản trên mạch thật được trình bày như quy trình cần kiểm chứng. Đánh giá độ nhạy phát hiện ngã, báo nhầm, sai số sinh lý, độ trễ và pin cần số liệu thực nghiệm riêng; không suy ra từ kết quả mock hoặc sóng tổng hợp.''',
'Kiểm thử tích hợp end-to-end trên phần cứng':'''Kiểm chứng dữ liệu đo cần theo dõi cùng device_id/session_id từ Serial đến Collector, raw_inbox, raw_timeseries và dashboard. Sau BOOT/RESET, phải xử lý backlog/báo động trước; kết quả đạt là 30 ACK, xóa đúng tệp và tái dựng 1.500 cặp. Nhấc tay giữa thu hoặc kích SOS phải hủy phiên RAM, không tạo phiên hoàn chỉnh giả.
Kiểm chứng cảnh báo cần nhấn/thả SOS ngắn, quan sát LED đỏ/còi và đối chiếu cùng event_id trong log, alert_events, alert_states và web. Giữ SOS hai giây phải tắt cục bộ, lưu cleared và đồng bộ trạng thái; RESET khi đang báo động phải khôi phục cảnh báo đã lưu.
Kiểm chứng tắt từ web cần ghi command_id. queued hoặc sent chỉ thể hiện tiến trình; điều kiện hoàn tất là ESP32 thực sự tắt, lưu NVS, gửi cleared khớp lệnh rồi web hiện confirmed. Cần thử lệnh hết hạn, sai event_id và thiết bị offline.
Với nghi ngã, SIM_FALL chỉ kiểm tra cửa sổ sáu giây, còi/LED, lưu và truyền. Kiểm thử chuyển động phải dùng log mẫu MPU và điều kiện bố trí thực tế; không yêu cầu người cao tuổi thực hiện động tác ngã. Chưa có hồ sơ thử nghiệm phần cứng cùng phiên/sự kiện đủ để công bố các kịch bản này đã đạt.''',
'Kiểm thử khả năng phục hồi và toàn vẹn dữ liệu':'''Mất mạng sau khi có .ready phải giữ tệp, thử replay trong ngân sách giới hạn rồi thử lại sau khoảng 30 giây, vẫn giám sát MPU/SOS. Backlog raw và sự kiện chưa ACK chặn lượt đo mới. Mất ACK phải tạo retry cùng nội dung; khóa/digest gốc không tăng bản ghi raw_inbox.
Mất nguồn cần tách thời điểm thu RAM, ghi .tmp, đã có .ready và đang xóa sau ACK. RAM chưa commit có thể mất; tệp tạm chỉ phục hồi nếu đủ cấu trúc/CRC. CRC sai, lỗi mount hoặc flash gần đầy phải báo lỗi, giữ dữ liệu và không tự format.
Với cảnh báo, thử offline → SOS → RESET → kết nối lại, đối chiếu alarm snapshot và hàng đợi NVS. Gửi lại active sau cleared không được mở lại trạng thái trên web. ACK sự kiện sai revision hoặc sai ID không được loại đầu hàng đợi; ACK lưu thành công không làm tắt còi.
Các ca journal phải gồm CRC sai, journal V3 không đọc được, chuyển đổi legacy 16/32 bản ghi và hàng đợi đầy. Khi đầy, không loại sự kiện chưa ACK để nhường chỗ; lệnh tắt có thể phải chờ có chỗ và thao tác giữ nút cần thử lại. Các ca codec native chỉ xác nhận logic mã hóa, chưa kiểm chứng tính nguyên tử khi mất nguồn trên flash thực.
Nếu projection raw bị ngắt sau khi phát ACK, kiểm tra raw_inbox vẫn còn, có thể chiếu lại sang Time-Series và phía đọc không đếm mẫu lặp. Việc phục hồi phụ thuộc thời hạn lưu giữ; TTL không phải cơ chế sao lưu dài hạn.''',
'Đánh giá dữ liệu thu nhận và hiệu năng':'''Kết quả tự động cho thấy các ca công thức, từ chối dữ liệu lỗi, hợp đồng ACK, chống rollback sự kiện và trạng thái yêu cầu tắt đã thiết kế hoạt động trong phạm vi kiểm thử. Chưa có dữ liệu đối chứng trên người để công bố MAE/RMSE của BPM hoặc SpO₂; spo2_valid=true chỉ thể hiện vượt cổng kỹ thuật.
Thời gian mẫu danh định là 1.500/100 = 15 giây, chưa gồm chờ tiếp xúc, lưu flash và truyền. Các mốc start_read_us/end_read_us là thời điểm đọc theo uptime; clock=device_uptime và clock_synced=false của payload raw không cho phép suy ra độ trễ UTC. occurred_at của sự kiện có thể bằng 0 khi thiết bị chưa có giờ hợp lệ; web hiển thị received_at của server.
Collector ghi db_ms và collector_ms cho raw; publish_to_python_ms chỉ có ý nghĩa khi timestamp đáp ứng điều kiện đồng bộ trong model. Chu kỳ task MPU 10 ms, thử lại event hai giây và làm mới web hai giây là cấu hình, không phải số đo độ trễ cảnh báo toàn tuyến.
Firmware đã bỏ deep sleep để duy trì giám sát, nên không thể tiếp tục dùng nhận định tiết kiệm pin của phiên bản cũ. Cần đo dòng khi giám sát, thu, TLS, gửi lại và báo còi. Chưa có số đo thời lượng pin, thử tải nhiều thiết bị hoặc độ trễ end-to-end phần cứng.
Đối với ngã, cần dữ liệu hoạt động hằng ngày và tình huống thử có kiểm soát để tính tỷ lệ phát hiện, bỏ sót và báo nhầm theo vị trí đeo. Bộ native chỉ kiểm tra một số chuỗi tổng hợp; không cung cấp độ nhạy hay độ đặc hiệu thực tế.''',
'Hạn chế và thảo luận':'''Thuật toán PPG sử dụng baseline lọc, tìm đỉnh và tự tương quan. Ngưỡng chất lượng là tham số kỹ thuật ban đầu, chưa tối ưu bằng tập kiểm chứng theo người. SpO₂ chưa hiệu chuẩn theo module/quang học và nhiệt độ đo là bề mặt, chưa có phép chuyển sang nhiệt độ trung tâm.
Nhận diện ngã dựa trên chuỗi gia tốc–quay–tĩnh và ngưỡng thử nghiệm. Thiết bị đeo lỏng có thể chuyển động khác cơ thể; rơi thiết bị có thể gây báo nhầm, ngã chậm/trượt có thể bị bỏ sót. Chưa có kiểm chứng để sử dụng như thiết bị bảo vệ an toàn hoặc chẩn đoán.
Giám sát liên tục ở đây là thiết bị duy trì task khi còn hoạt động, không ngủ sâu sau phiên. Mất nguồn/RESET, ghi flash, lỗi bus hoặc MPU quá cũ vẫn có thể tạo khoảng mù. SOS và cảnh báo cục bộ không bảo đảm sự kiện đã tới web khi mạng hoặc Collector ngừng.
LittleFS và NVS có dung lượng hữu hạn; phiên RAM chưa lưu có thể mất. Queue cảnh báo đầy không ghi đè, nhưng có thể làm chậm việc ghi sự kiện chuyển trạng thái. Lưu MongoDB dùng w=1, j=True có giới hạn trước failover và không được diễn giải là sao lưu nhiều bản đạt majority.
Backend hiện dùng một Collector, chưa có phân quyền người dùng tích hợp trong dashboard. Nhánh raw có TTL; cảnh báo chưa có TTL; ước tính khi xem chưa có lịch sử bất biến. Các giới hạn về công suất, sai số, phục hồi nguồn và tải nhiều thiết bị vẫn cần đo.''',
'Kết quả đạt được so với mục tiêu':'''Đề tài đã hiện thực chuỗi thu PPG/nhiệt độ theo phiên bằng ESP32, truyền MQTT/TLS, ghi MongoDB và phân tích qua Streamlit. LittleFS, CRC, retry, định danh/digest và ACK sau lưu dữ liệu gốc hỗ trợ phục hồi phiên đã commit. Hai nhánh khảo sát và phân tích giữ nguyên raw để đối chiếu.
Hệ thống bổ sung giám sát MPU/SOS, LED/còi, cửa sổ hủy nghi ngã, snapshot/outbox NVS và giao thức sự kiện có revision. Lệnh tắt từ web có thời hạn và chỉ được xác nhận khi ESP32 phản hồi cleared khớp. Firmware chuyển từ đo–gửi–deep sleep sang đo một lượt và tiếp tục giám sát.
Ngày 09/11/2026, 33 kiểm thử unittest và script kiểm tra dashboard chạy lại đều đạt; kiểm thử native C++ được thực thi, không bị bỏ qua. Kết quả này xác nhận phạm vi logic phần mềm đã kiểm tra, chưa chứng minh nhận diện ngã trên người, sai số cảm biến, thời lượng pin hoặc phục hồi mất nguồn trên mạch thật.
Mô hình phù hợp nghiên cứu thu thập, lưu trữ, phân tích tín hiệu theo phiên và thử nghiệm cơ chế cảnh báo. Các ước tính sinh lý và nhận diện nghi ngã đều chưa có xác nhận sử dụng y tế.''',
'Hướng phát triển':'''Ưu tiên tiếp theo là hồ sơ kiểm chứng trên phần cứng, đồng bộ log theo session_id/event_id/command_id. Cần thử mất mạng, mất ACK, RESET và ngắt nguồn ở các thời điểm lưu; đồng thời đo độ trễ toàn tuyến và dòng tiêu thụ trong chế độ giám sát liên tục.
Với phát hiện ngã, cần đánh giá độ nhiễu/bias MPU, hình học vỏ và vị trí đeo, thu dữ liệu hoạt động bình thường trước khi điều chỉnh ngưỡng. Tham số phải được chọn và đánh giá trên các tập dữ liệu tách biệt; công bố cả báo nhầm và bỏ sót thay vì chỉ trình diễn chuỗi kích hoạt.
Với PPG/nhiệt độ, cần dữ liệu có tham chiếu và phương pháp hiệu chuẩn phù hợp, báo đồng thời sai số và tỷ lệ phiên bị từ chối. SpO₂ và chuyển đổi nhiệt độ bề mặt sang thân nhiệt là các bài toán cần nghiên cứu riêng.
Về vận hành, có thể lưu kết quả phân tích kèm phiên bản/đầu vào, bổ sung sao lưu, phân quyền giao diện, quản lý thiết bị và cấu hình. Khi tăng số Collector/người xem phải thiết kế phối hợp projection, cache và kiểm thử tải. Tối ưu năng lượng phải giữ yêu cầu giám sát, không đưa thiết bị vào deep sleep làm mất nhiệm vụ cảnh báo.'''
}

MPU_THEORY='''MPU tích hợp gia tốc kế ba trục và con quay ba trục. Gia tốc có thể biểu diễn theo g, tốc độ góc theo độ/giây. Độ lớn a = √(ax² + ay² + az²) và ω = √(gx² + gy² + gz²) giúp quan sát biến đổi chuyển động; khi đứng yên, độ lớn gia tốc thường gần 1 g do trọng lực. Gia tốc đo được không chỉ là gia tốc tịnh tiến.
Một ngưỡng va chạm đơn lẻ không đủ xác định ngã. Hệ thống dùng chuỗi dấu hiệu: chuyển động bất thường → va chạm trong cửa sổ → tĩnh sau va chạm cùng đổi hướng hoặc tốc độ quay đủ lớn. Chuỗi có thời gian giúp loại một số tình huống nhiễu; vị trí đeo lỏng vẫn có thể tạo báo nhầm hoặc bỏ sót.
Trong code, MPU được cấu hình ±8 g, con quay ±1.000 độ/giây và lấy mẫu danh định 100 Hz. Việc chấp nhận biến thể MPU dựa trên WHO_AM_I và đọc lại cấu hình thanh ghi trong MpuProfile.h. Các ngưỡng ở WearableConfig.h là giá trị thử nghiệm, chưa được hiệu chuẩn hay xác nhận trên người.'''

FALL_IMPL='''FallDetector.h tổ chức ba trạng thái IDLE, MOVEMENT và POST_IMPACT. Ứng viên được mở khi gia tốc thấp hơn 0,65 g, tốc độ quay lớn hơn 150 độ/giây hoặc gia tốc vượt 2,5 g. Sau đó phải có va chạm vượt 2,5 g trong 1.000 ms; không bắt buộc có rơi tự do trước va chạm.
Trong 3.000 ms sau va chạm, cần tĩnh liên tục ít nhất 800 ms với |a − 1 g| < 0,20 g và ω < 25 độ/giây. Đồng thời hướng trọng lực phải thay đổi ít nhất 45° hoặc đỉnh tốc độ quay đạt ngưỡng. Nếu chuỗi đạt, thiết bị chuyển sang nghi ngã và bắt đầu cửa sổ hủy sáu giây.
{{FIG:fall_sequence|Hình 3.4 Chuỗi nhận diện nghi ngã theo máy trạng thái}}
Khoảng mẫu trên 100 ms, dữ liệu không hữu hạn hoặc hết cửa sổ làm hủy chuỗi. Sau hủy/tắt, thời gian chờ kích hoạt lại là sáu giây để hạn chế lặp cùng chuyển động. Đây là logic thử nghiệm; rơi riêng thiết bị có thể kích hoạt và ngã chậm có thể không đạt điều kiện.'''

TABLES={
'wiring':(['Thành phần','Kết nối ESP32','Ghi chú'],[
 ['MAX30102','SDA21, SCL22','I2C 0x57; nguồn theo module'],['GY-906/MLX90614','SDA21, SCL22','I2C 0x5A; nguồn theo module'],['MPU','SDA21, SCL22; AD0 → GND','I2C 0x68; module đang mô tả cấp 3V3'],['SOS','GPIO33 ↔ GND','INPUT_PULLUP, nhấn LOW'],['LED đỏ / xanh lá / xanh dương','GPIO26 / 27 / 32','Mỗi LED một R 330 Ω; active HIGH'],['Còi chủ động','GPIO25','Active LOW; kiểm tra mạch đệm'],['GND','GND chung','Logic SDA/SCL 3,3 V']],[1.4,1.6,2.7]),
'topics':(['Topic iot/<device>/…','Chiều truyền','Mức gửi / xác nhận'],[
 ['raw','ESP32 → Collector','QoS 0; ACK ứng dụng theo gói'],['ack','Collector → ESP32','QoS 1; saved=true sau lưu raw'],['event','ESP32 → Collector','QoS 0; retry cùng event/revision'],['event_ack','Collector → ESP32','QoS 1; sau lưu sự kiện/trạng thái'],['command','Collector → ESP32','QoS 1; không retain; lệnh có hạn']],[2,1.5,2.2]),
'collections':(['Collection','Vai trò','Lưu giữ hiện tại'],[
 ['raw_inbox','Gói gốc, digest, trạng thái projection','TTL cấu hình'],['raw_timeseries','Gói raw để truy vấn theo thời gian','TTL cấu hình'],['processed_timeseries','Bản tiền xử lý riêng','TTL cấu hình'],['processed_registry','Phiên bản và digest đầu vào xử lý','TTL cấu hình'],['quarantine','Báo cáo lỗi cấu trúc, không giữ payload tùy ý','TTL 7 ngày'],['alert_events','Lịch sử bất biến theo revision','Chưa có TTL'],['alert_states','Trạng thái mới nhất theo sự kiện','Chưa có TTL'],['alert_commands','Yêu cầu tắt và trạng thái xác nhận','Chưa có TTL']],[1.6,2.7,1.4]),
'tests':(['Nhóm kiểm thử','Số ca','Phạm vi đã thực thi'],[
 ['Cloud và kết nối','5','Giữ URI, escape mật khẩu, từ chối cấu hình mẫu'],['Hợp đồng firmware–Collector','3','30 gói; định danh replay; ACK theo số mẫu'],['Pipeline','8','Tái dựng, khoảng thiếu, loại trùng, raw bất biến'],['Physiology','9','Sóng tổng hợp, tỷ số, chất lượng, nhiệt độ'],['Wearable','7','Schema, replay, chống rollback, command; có native C++'],['Giao diện cảnh báo','1','Có nút yêu cầu khi chưa có phiên; chưa báo tắt giả'],['Tổng unittest','33','Đạt 33; không skip; không có phần cứng thật']],[1.5,.6,3.6])
}

def content():
 b=blocks()
 for q in b:
  if q['title'] in UPDATES:q['lines']=UPDATES[q['title']].splitlines()
 # Add IMU theory before I2C; existing heading numbering updates through the source list.
 idx=next(i for i,q in enumerate(b) if q['title']=='Giao tiếp I2C')
 b.insert(idx,{'level':2,'title':'Cảm biến quán tính và cơ sở nhận diện nghi ngã','lines':MPU_THEORY.splitlines()})
 idx=next(i for i,q in enumerate(b) if q['title']=='Thiết kế giao thức dữ liệu')
 b.insert(idx,{'level':2,'title':'Thiết kế nhận diện nghi ngã và điều khiển báo động','lines':FALL_IMPL.splitlines()})
 # Protocol: keep correct raw schema details, add event and command contract.
 q=next(q for q in b if q['title']=='Thiết kế giao thức dữ liệu')
 q['lines'][0]='Hệ thống sử dụng năm loại topic theo từng thiết bị. Bảng 3.2 phân biệt chiều và mức xuất bản thực tế; mọi ACK/lệnh từ Collector đều không retain.'
 q['lines'].insert(1,'{{TABLE:topics|Bảng 3.2 Các topic và mức giao nhận thực tế}}')
 q['lines']+=['Sự kiện có schema_version=1, device_id, event_id, revision, kind, state, uptime_ms, occurred_at, command_id và detector. kind nhận fall hoặc sos; active dùng revision 1, cleared dùng revision 2. occurred_at bằng 0 khi chưa có UTC hợp lệ; thời điểm server nhận được lưu riêng.',
 'event_ack gồm device_id, event_id, revision và saved=true. ESP32 chỉ nhận ACK khớp phần tử đầu outbox. Lệnh command gồm device_id, event_id, command_id, action=clear_alarm và expires_at; thời hạn do server tạo là 60 giây. Không gửi stream mẫu gia tốc lên MongoDB: dữ liệu IMU hiện dùng tại thiết bị và log Serial.']
 q['lines']=[q['lines'][0],q['lines'][1],
 'Gói raw gồm schema_version, device_id, session_id, batch_index, batch_total, sample_start_index, sample_count, sample_rate_hz và hai mảng ir/red bằng chiều dài. Phiên hiện có 30 gói × 50 cặp; batch_index bắt đầu từ 1, sample_start_index từ 0.',
 'object_temp, ambient_temp và temperature_at_ms mô tả lần đọc nhiệt độ gắn với gói; cùng mốc nhiệt độ có thể lặp ở nhiều gói. start_read_us/end_read_us là mốc đọc theo uptime, không phải UTC từng mẫu.',
 'ACK raw gồm device_id, session_id, batch_index, sample_count và saved=true. Thiết bị chỉ nhận ACK khớp gói đang chờ. Bộ thiết bị–phiên–gói xác định khóa; digest phân biệt retry giống hệt với xung đột nội dung. ACK chỉ xác nhận lưu gốc, không xác nhận chất lượng tín hiệu.',
 q['lines'][-2],q['lines'][-1]]
 q=next(q for q in b if q['title']=='MongoDB và Time-Series')
 q['lines']+=['Nhánh cảnh báo dùng collection thông thường cho lịch sử revision và trạng thái mới nhất, không dùng Time-Series để thay thế khóa duy nhất. Snapshot NVS trên ESP32 tách với LittleFS: NVS giữ trạng thái và outbox nhỏ, LittleFS giữ tệp phiên lớn hơn. Theo tài liệu Espressif, NVS tổ chức dữ liệu dạng khóa–giá trị trong flash.']
 q=next(q for q in b if q['title']=='Yêu cầu chức năng và phi chức năng')
 q['lines'].insert(2,'Nhánh cảnh báo phải đọc MPU và SOS khi thiết bị còn hoạt động, ưu tiên LED/còi báo động hơn đo/gửi. Trạng thái và sự kiện phải lưu để gửi lại sau RESET; bản active cũ không được mở lại cleared mới. Lệnh tắt từ web cần đúng định danh, còn hạn và phản hồi của thiết bị; chỉ ghi lệnh chưa được coi là tắt thành công.')
 q=next(q for q in b if q['title']=='Tiền xử lý, phân tích tín hiệu và bảo toàn dữ liệu thô')
 q['lines'].insert(0,'{{FIG:analysis_branches|Hình 4.3 Hai nhánh xử lý từ dữ liệu gốc}}')
 q=next(q for q in b if q['title']=='Dashboard Streamlit')
 q['lines']=[s.replace('Khi bật tự cập nhật, dashboard làm mới theo chu kỳ hai giây. Phân tích chạy với quyền đọc, chưa có hệ thống tài khoản riêng trong ứng dụng và không phải giám sát cấp cứu liên tục.', 'Khi bật tự cập nhật, dữ liệu và bảng cảnh báo được làm mới theo chu kỳ hai giây. Việc đọc/phân tích phiên không cần quyền ghi; điều khiển cảnh báo cần quyền riêng phù hợp.') for s in q['lines']]
 q['lines'].insert(1,'{{FIG:dashboard-demo|Hình 4.4 Dashboard phân tích chạy từ code hiện tại với nguồn Minh họa}}')
 q['lines']+=['Ở nguồn MongoDB, render_alert_panel được gọi trước bộ chọn thiết bị/phiên. Vì vậy thiết bị chỉ có SOS/ngã, chưa có gói PPG, vẫn có thể xuất hiện để xem và gửi yêu cầu tắt. Không có sự kiện không chứng minh thiết bị đang online.',
 'Bảng cảnh báo hiển thị loại SOS/nghi ngã, thời điểm server nhận, trạng thái và tiến trình lệnh tắt. Nút Yêu cầu tắt báo động tạo bản ghi lệnh, không kết luận thiết bị đã tắt. confirmed chỉ xuất hiện sau phản hồi khớp; hết hạn khi chưa có phản hồi hiện unconfirmed. Thiết bị không gửi heartbeat không-ngã định kỳ.',
 '{{FIG:dashboard-raw|Hình 4.5 Tab dữ liệu thô với phiên tổng hợp để minh họa giao diện}}',
 'Hai ảnh giao diện được chụp từ web.py ngày 09/11/2026 ở nguồn Minh họa. Các chỉ số và đường sóng trong ảnh là dữ liệu tổng hợp, không phải kết quả đo người hay bằng chứng end-to-end phần cứng.']
 q=next(q for q in b if q['title']=='Quản lý cấu hình và bảo mật')
 q['lines'][-1]='Máy chỉ xem có thể dùng tài khoản MongoDB chỉ đọc. Người gửi lệnh tắt cần quyền ghi alert_commands; Collector cần ghi dữ liệu đo và cảnh báo, ESP32 cần ACL đúng năm topic. Dashboard chưa có cơ chế đăng nhập/phân quyền riêng: quyền cơ sở dữ liệu và bảo vệ nơi triển khai phải được cấu hình ở hạ tầng.'
 q['lines'][-1]+=' Khi nâng cấp cần giữ phân vùng, Erase All Flash=Disabled; không format LittleFS/NVS để sửa lỗi mạng.'
 q['lines']=['Python đọc .env; firmware đọc WiFiConfig.h và MqttCloud.h. Các tệp riêng được Git bỏ qua. configure_mqtt_cloud.py phải giữ cấu hình MongoDB khi cập nhật broker; thông tin đăng nhập không đưa vào báo cáo hoặc ảnh chụp.',
 'TLS kiểm tra CA/hostname; firmware không dùng setInsecure, Python bật tls_set khi cấu hình TLS. Máy chỉ xem có thể dùng MongoDB chỉ đọc; thao tác tắt cần quyền ghi alert_commands. Collector cần quyền ghi và ACL tương ứng năm topic. Dashboard chưa có phân quyền người dùng riêng.',
 'Khi nâng cấp cần giữ phân vùng và Erase All Flash=Disabled; không format LittleFS/NVS để sửa lỗi mạng. Bảo vệ quyền truy cập dịch vụ và nơi triển khai web, tránh công khai mật khẩu hoặc URI có credential.']
 q=next(q for q in b if q['title']=='Kiểm thử tự động và mô phỏng')
 q['lines'][0]='Ngày 09/11/2026, unittest discover chạy lại 33 kiểm thử: tất cả đạt, không có ca bị bỏ qua. Trình biên dịch C++ khả dụng nên test_native_fall_sequence đã biên dịch và chạy các header dùng chung với firmware. Script tests/test_ui.py chạy riêng cũng đạt.'
 q['lines'].insert(1,'{{TABLE:tests|Bảng 5.1 Kết quả kiểm thử tự động tại commit 1fde7f0}}')
 q['lines']+=['Bảy ca WearableProtocolTests kiểm tra schema/topic, retry bất biến, xung đột digest, không ACK khi DB lỗi, confirmed theo đúng phản hồi, publish lệnh không retain và kiểm thử native. Native kiểm tra chuỗi chuyển động, khoảng mẫu lỗi, mã hóa/CRC journal V3, migration legacy 16/32 bản ghi và nhận dạng MPU.',
 'AlertUITests chạy AppTest với MongoStore giả lập không có phiên đo nhưng có cảnh báo. Nút yêu cầu tắt vẫn hiển thị; sau thao tác chỉ xuất hiện thông báo chờ Collector, chưa có thông báo ESP32 đã tắt. Ca này không xác nhận đường truyền thật hoặc thời gian đáp ứng của thiết bị.']
 return b

def paragraph(d,text,style):
 p=d.add_paragraph(style=style)
 # Reuse source paragraph-formatting examples instead of introducing styles.
 p.paragraph_format.keep_together=False
 links={
 'tài liệu MAX30102 của Analog Devices':'https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf',
 'hướng dẫn SpO₂ của Analog Devices':'https://www.analog.com/en/resources/technical-articles/2022/07/16/12/29/guidelines-for-spo2-measurement--maxim-integrated.html',
 'mã MAX30102_by_RF':'https://github.com/aromring/MAX30102_by_RF/blob/master/algorithm_by_RF.cpp',
 'mã tham khảo MAX30102_by_RF':'https://github.com/aromring/MAX30102_by_RF/blob/master/algorithm_by_RF.cpp',
 'tài liệu Melexis':'https://www.melexis.com/-/media/files/documents/datasheets/mlx90614-datasheet-melexis.pdf',
 'Đặc tả MQTT 3.1.1':'https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html',
 'tài liệu MongoDB':('https://www.mongodb.com/docs/manual/core/timeseries-collections/' if 'Time-Series collection' in text else 'https://www.mongodb.com/docs/manual/reference/write-concern/'),
 'tài liệu Espressif':'https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/storage/nvs_flash.html',
 'AHA':'https://www.heart.org/en/health-topics/high-blood-pressure/the-facts-about-high-blood-pressure/all-about-heart-rate-pulse',
 'RCP NEWS2 (2017)':'https://www.rcp.ac.uk/media/a4ibkkbf/news2-final-report_0_0.pdf',
 'NHS England (2022)':'https://www.england.nhs.uk/coronavirus/wp-content/uploads/sites/52/2020/12/C1634-suspected-Coronavirus-important-information-to-keep-you-safe-at-home-V8_210422.pdf'}
 while text:
  candidates=[(text.find(k),k,v) for k,v in links.items() if k in text]
  if not candidates:p.add_run(text);break
  at,label,url=min(candidates,key=lambda v:(v[0],-len(v[1])))
  p.add_run(text[:at]);h=OxmlElement('w:hyperlink')
  rid=d.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
  h.set(qn('r:id'),rid);r=OxmlElement('w:r');t=OxmlElement('w:t');t.text=label;r.append(t);h.append(r);p._p.append(h)
  text=text[at+len(label):]
 if style.startswith('CTDT-H') and style not in ('CTDT-Hinh',):p.paragraph_format.keep_with_next=True
 return p

def fig(d,key,caption):
 p=d.add_paragraph(style='CTDT-Text');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 p.paragraph_format.first_line_indent=Inches(0);p.paragraph_format.space_before=Pt(8);p.paragraph_format.space_after=Pt(0)
 p.paragraph_format.keep_with_next=True;p.paragraph_format.line_spacing=1
 p.add_run().add_picture(str(FIG/(key+'.png')),width=Inches(5.55))
 docpr=p._p.xpath('.//wp:docPr')[0];docpr.set('descr',caption)
 c=d.add_paragraph(caption,style='CTDT-Hinh')
 c.alignment=WD_ALIGN_PARAGRAPH.CENTER;c.paragraph_format.first_line_indent=Inches(0)
 num=OxmlElement('w:numPr');nid=OxmlElement('w:numId');nid.set(qn('w:val'),'0');num.append(nid);c._p.get_or_add_pPr().append(num)
 c.paragraph_format.keep_with_next=False;c.paragraph_format.keep_together=True
 c.paragraph_format.space_after=Pt(8)

def table(d,key,caption):
 cap=d.add_paragraph(caption,style='CTDT-Bang');cap.paragraph_format.keep_with_next=True
 num=OxmlElement('w:numPr');nid=OxmlElement('w:numId');nid.set(qn('w:val'),'0');num.append(nid);cap._p.get_or_add_pPr().append(num)
 headers,rows,widths=TABLES[key]
 t=d.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.autofit=False
 for i,s in enumerate(headers):t.rows[0].cells[i].text=s
 for data in rows:
  for c,s in zip(t.add_row().cells,data):c.text=s
 for rowidx,row in enumerate(t.rows):
  trpr=row._tr.get_or_add_trPr()
  cant=OxmlElement('w:cantSplit');trpr.append(cant)
  if rowidx==0:trpr.append(OxmlElement('w:tblHeader'))
  for j,c in enumerate(row.cells):
   c.width=Inches(widths[j]);c.vertical_alignment=1
   tcpr=c._tc.get_or_add_tcPr()
   borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');borders.append(el)
   tcpr.append(borders)
   sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E8E8E8' if rowidx==0 else 'FFFFFF');tcpr.append(sh)
   mar=OxmlElement('w:tcMar')
   for side in ['top','bottom','left','right']:
    e=OxmlElement('w:'+side);e.set(qn('w:w'),'80');e.set(qn('w:type'),'dxa');mar.append(e)
   tcpr.append(mar)
   for p in c.paragraphs:
    p.style=d.styles['CTDT-Text'];p.paragraph_format.first_line_indent=Inches(0)
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=1
    p.paragraph_format.keep_with_next=rowidx<len(t.rows)-1
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    for r in p.runs:r.font.size=Pt(11);r.bold=rowidx==0
 # Keep grid and cell widths consistent.
 for col,w in zip(t.columns,widths):col.width=Inches(w)
 d.add_paragraph().paragraph_format.space_after=Pt(2)

def build():
 diagrams()
 for k in ['dashboard-demo','dashboard-raw']:
  assert (FIG/(k+'.png')).exists(),k
 d=Document(SRC)
 body=d._element.body
 children=list(body)
 start=next(i for i,e in enumerate(children) if ''.join(e.itertext()) and e.tag==qn('w:p') and ''.join(e.xpath('.//w:t/text()'))=='GIỚI THIỆU ĐỀ TÀI')
 end=next(i for i,e in enumerate(children) if e.tag==qn('w:p') and ''.join(e.xpath('.//w:t/text()'))=='TÀI LIỆU THAM KHẢO')
 prefix=[E.tostring(e) for e in children[:start]]
 # Keep the blank paragraph/section immediately before references in original tail.
 if children[end-1].tag==qn('w:p') and not ''.join(children[end-1].xpath('.//w:t/text()')):end-=1
 tail=children[end:]
 for e in children[start:end]:body.remove(e)
 # Temporarily detach tail so API appends chapters before reference section, preserving sections.
 for e in tail:
  if e.tag!=qn('w:sectPr'):body.remove(e)
 chapter1=[
 ('CTDT-H1','GIỚI THIỆU ĐỀ TÀI'),('CTDT-H2','Đặt vấn đề'),
 ('CTDT-Text','Thu nhận tín hiệu cảm biến qua Internet giúp lưu trữ và phân tích dữ liệu theo thời gian. Tuy nhiên, kết nối gián đoạn, mất nguồn hoặc gửi lại có thể gây mất và trùng dữ liệu. Với một mô hình đeo, việc đo PPG theo phiên còn phải phối hợp với giám sát chuyển động và thao tác SOS.'),
 ('CTDT-Text','Đề tài xây dựng hệ thống ESP32 kết hợp MAX30102, GY-906/MLX90614 và MPU, truyền MQTT/TLS đến Collector Python, lưu MongoDB và hiển thị bằng Streamlit. Trọng tâm là bảo toàn dữ liệu phiên, phân tích tín hiệu có kiểm tra chất lượng và thử nghiệm cảnh báo SOS/nghi ngã.'),
 ('CTDT-H2','Mục tiêu và phạm vi đề tài'),
 ('CTDT-Text','Mục tiêu gồm thu PPG/nhiệt độ theo phiên; lưu cục bộ và gửi lại an toàn; kiểm tra, loại trùng và ACK sau lưu bền vững; trực quan hóa và ước tính nhịp mạch, SpO₂ thử nghiệm, nhiệt độ bề mặt. Nhánh MPU/SOS bổ sung báo động cục bộ, lưu sự kiện và yêu cầu tắt từ web có xác nhận thiết bị.'),
 ('CTDT-Text','Mỗi phiên thu 1.500 cặp RED/IR ở đầu ra danh định 100 Hz, kèm nhiệt độ khoảng mỗi giây. LittleFS giữ phiên đã commit; NVS giữ trạng thái và outbox cảnh báo. Mỗi BOOT/RESET yêu cầu một lượt đo; sau đó thiết bị tiếp tục giám sát, không deep sleep. Dữ liệu gốc tách khỏi tiền xử lý và ước tính khi xem.'),
 ('CTDT-Text','Đề tài chưa xác nhận độ chính xác y khoa, hiệu quả bảo vệ người dùng hoặc độ nhạy nhận diện ngã. SpO₂ chưa hiệu chuẩn; nhiệt độ bề mặt không mặc định là thân nhiệt. Chưa có đánh giá lâm sàng, thời lượng pin, thử tải quy mô lớn hoặc kết quả end-to-end phần cứng có log đầy đủ.'),
 ('CTDT-H2','Phương pháp thực hiện'),
 ('CTDT-Text','Phương pháp gồm nghiên cứu tài liệu cảm biến/giao thức; phân tích yêu cầu và thiết kế kiến trúc, phần cứng, trạng thái và dữ liệu; lập trình, tích hợp firmware với backend/dashboard; kiểm thử tự động bằng dữ liệu tổng hợp và mock. Các kịch bản phần cứng được xây dựng để đối chiếu Serial, log Collector, MongoDB và dashboard theo cùng định danh phiên/sự kiện.')]
 for st,txt in chapter1:paragraph(d,txt,st)
 for q in content():
  p=paragraph(d,q['title'],'CTDT-H1' if q['level']==1 else 'CTDT-H2')
  if q['level']==1:p.paragraph_format.page_break_before=True
  for s in q['lines']:
   m=re.fullmatch(r'\{\{(FIG|TABLE):([^|]+)\|(.+)\}\}',s)
   if m:
    (fig if m[1]=='FIG' else table)(d,m[2],m[3])
   else:paragraph(d,s,'CTDT-Text')
 for e in tail:
  if e.tag!=qn('w:sectPr'):body.insert(len(body)-1,e)
 d.save(ROOT/'assembled.docx')
 # Restrict package modifications to authored body, settings, relationships and new media.
 with zipfile.ZipFile(SRC) as z,zipfile.ZipFile(ROOT/'assembled.docx') as a:
  doc=E.fromstring(a.read('word/document.xml'))
  assert [E.tostring(e) for e in list(doc.find('w:body',NS))[:start]]==prefix
  before=E.fromstring(z.read('word/document.xml'))
  assert [E.tostring(e) for e in before.findall('.//w:sectPr',NS)]==[E.tostring(e) for e in doc.findall('.//w:sectPr',NS)]
  settings=E.fromstring(z.read('word/settings.xml'))
  uf=settings.find('w:updateFields',NS)
  if uf is None:uf=E.SubElement(settings,qn('w:updateFields'))
  uf.set(qn('w:val'),'true')
  allowed={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'}
  with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
   for item in z.infolist():
    if item.filename=='word/settings.xml':data=E.tostring(settings,encoding='utf-8',xml_declaration=True,standalone=True)
    elif item.filename in allowed:data=a.read(item.filename)
    else:data=z.read(item.filename)
    o.writestr(deepcopy(item),data)
   for name in a.namelist():
    if name not in z.namelist():
     assert name.startswith('word/media/'),name
     o.writestr(name,a.read(name))
  with zipfile.ZipFile(OUT) as o:
   assert o.testzip() is None
   assert o.read('word/styles.xml')==z.read('word/styles.xml')
   assert o.read('word/numbering.xml')==z.read('word/numbering.xml')
  alltext=' '.join(doc.xpath('//w:t/text()',namespaces=NS))
  for stale in ['2d28146','25 kiểm thử tự động','Wi-Fi được tắt','rồi deep sleep','chuyển sang deep sleep.','ACK_WAIT_MS = 30000']:
   assert stale not in alltext,stale
  audit={'source':str(SRC),'output':str(OUT),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'commit':'1fde7f0922181ff1e33b64a37bf2461ed1f48242','styles_unchanged':True,'numbering_unchanged':True,'sections_unchanged':True,'front_matter_unchanged':True,'references_unchanged':True,'new_figures':9,'new_tables':4,'unittest':{'run':33,'passed':33,'skipped':0},'hardware_verified':False}
  (ROOT/'verification.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
 (ROOT/'chapters-updated.md').write_text('\n\n'.join([('#' * q['level'])+' '+q['title']+'\n\n'+'\n\n'.join(q['lines']) for q in content()]),encoding='utf-8')
 print(json.dumps(audit,ensure_ascii=False,indent=2))

if __name__=='__main__':build()
