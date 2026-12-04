from pathlib import Path
from lxml import etree as E
import json,re,hashlib,shutil,sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
SVG=ROOT/'authoring-svg-flat'
NS={'s':'http://www.w3.org/2000/svg'}
ORDER=[1,2,3,4,6,8,13,10,15,19,20,21]

REPLACE={
2:{'Ứng dụng thật • Nguồn Minh họa, không phải phép đo người':'Web hiện tại, nguồn Minh họa; không phải phép đo người'},
6:{
 'Vòng đời thiết bị hiện tại':'Vòng đời và dữ liệu phiên',
 'RESET yêu cầu một lượt PPG / nhiệt độ; giám sát MPU / SOS tiếp tục sau lượt đo.':'Mỗi RESET: 1.500 cặp RED/IR, 100 Hz danh định, 30 gói × 50 cặp; nhiệt độ khoảng 1 Hz.',
 'Cảm biến hợp lệ':'≈15 giây / phiên',
 'Ưu tiên báo động: SOS / nghi ngã hoặc MPU lỗi, trễ → hủy phiên RAM dở.':'Ưu tiên báo động: SOS / nghi ngã hoặc MPU lỗi → hủy phiên RAM dở.',
 'Bản mới không tắt Wi-Fi khi thu; I2C và MQTT được bảo vệ bằng mutex.':'Đỏ: báo động; lá: gửi; lam: đo. Giám sát và mạng chạy trên hai task.'},
10:{
 'Yêu cầu tắt báo động từ web':'Cảnh báo và tắt từ web',
 'Panel cảnh báo xuất hiện cả khi chưa có phiên đo PPG • Luồng thể hiện theo code.':'NVS giữ sự kiện đến event_ack. active=1, cleared=2; revision cũ không mở lại.',
 'Lệnh không retain; cần Collector, đồng hồ hợp lệ và quyền ghi DB của web.':'event_ack xác nhận lưu; lệnh tắt không retain và cần đồng hồ hợp lệ.'},
13:{
 'Gửi lại an toàn nhờ lưu trước ACK':'Lưu phiên và gửi lại có ACK',
 'Raw: retry 2 giây • Chờ ACK 120 giây sau lần gửi đầu thành công • Ngân sách 300 giây.':'LittleFS: RAM → .tmp → CRC → .ready. MQTT/TLS xác minh CA và hostname.',
 'raw / retry':'raw / QoS 0',
 '2. Phát ACK':'2. ACK, QoS 1'},
15:{
 'Giữ dữ liệu gốc để phân tích và đối chiếu':'Dữ liệu gốc và phân tích',
 'Hai nhánh dùng chung raw; kết quả xử lý được tách khỏi nguồn.':'Tái dựng, loại trùng, kiểm tra gap; thiếu mẫu PPG thì không nội suy.',
 'Đánh dấu ngoại lệ, làm trơn và chuẩn hóa.':'IQR, rolling mean, sai phân, Min–Max.',
 'Lưu processed riêng, có phiên bản và hash đầu vào.':'Lưu processed riêng, giữ raw để đối chiếu.',
 'Ước tính từ raw khi xem':'Ước tính khi đạt chất lượng',
 'BPM, SpO₂ thử nghiệm, nhiệt độ bề mặt.':'BPM: đỉnh + tự tương quan. SpO₂: tỷ số AC/DC.',
 'Không tự ghi ước tính vào MongoDB.':'Nhiệt độ: trung vị mẫu phân biệt, hợp lệ.',
 'Min–Max dùng khảo sát; không đưa vào phép tính AC/DC.':'SpO₂ chưa hiệu chuẩn; nhiệt độ bề mặt không phải thân nhiệt.'},
19:{
 'Dashboard và trải nghiệm sử dụng':'Dashboard từ code hiện tại',
 'Chọn một phiên, xem chỉ số và lý do chất lượng, rồi xuất dữ liệu.':'Web vừa chạy lại: chọn phiên, xem ước tính và lý do chất lượng, xuất dữ liệu.',
 'Panel hiện cả khi chưa có phiên.':'Panel có cả khi chưa có PPG.'},
20:{
 'Quy trình kiểm chứng toàn tuyến':'Kiểm thử và kiểm chứng',
 'Đối chiếu session_id cho PPG; event_id + revision và command_id cho cảnh báo.':'Phần mềm đã kiểm tra; phần cứng cần log cùng phiên và cùng sự kiện.',
 'Quy trình dự kiến — chưa xác minh phần cứng':'33 kiểm thử tự động đạt; UI chạy riêng đạt',
 'Cần bổ sung ảnh mạch, Serial, Collector và dữ liệu cùng một phiên thật.':'Chưa có bằng chứng toàn tuyến phần cứng hoặc đánh giá sai số trên người.'}
}

NOTES={
1:'Đề tài Signal Lab xây dựng hệ thống IoT thu thập, lưu trữ và phân tích tín hiệu theo phiên, đồng thời thử nghiệm nhánh cảnh báo SOS và nghi ngã. Phần trình bày đi từ mô hình thiết bị đến dữ liệu, giao diện và phạm vi đã kiểm chứng.',
2:'Hệ thống thu PPG và nhiệt độ theo phiên, còn MPU và nút SOS được giám sát khi thiết bị đang hoạt động. Khi mạng gián đoạn, phiên đã lưu và sự kiện chưa ACK được giữ để gửi lại. Dashboard hỗ trợ xem ước tính và yêu cầu tắt báo động, nhưng các chỉ số sinh lý và thuật toán nghi ngã đều chưa được thẩm định trên người. Ảnh là tab dữ liệu thô của web hiện tại ở nguồn Minh họa, sử dụng dữ liệu tổng hợp.',
3:'ESP32 lưu phiên PPG trong LittleFS và cảnh báo trong NVS, sau đó truyền qua broker MQTT sử dụng TLS đến Collector Python. Collector kiểm tra, loại trùng và ghi MongoDB trước khi phát ACK tầng ứng dụng. MongoDB có năm collection cho nhánh đo và ba collection cảnh báo là alert_events, alert_states, alert_commands; dashboard đọc phiên và trạng thái cảnh báo từ đó. Nhánh raw/processed có thời hạn lưu mặc định bảy ngày, ba collection cảnh báo chưa có TTL; mô hình hiện tại sử dụng một Collector.',
4:'MAX30102, MLX90614 và MPU dùng chung SDA GPIO21, SCL GPIO22 ở 100 kHz, tương ứng địa chỉ bus 0x57, 0x5A và 0x68. Firmware chấp nhận WHO_AM_I của MPU6050, MPU6500 hoặc MPU6515 sau khi kiểm tra cấu hình; không nhầm mã nhận dạng với địa chỉ I2C. SOS nối GPIO33 xuống GND dùng kéo lên nội, còi GPIO25 active LOW, ba LED đỏ, xanh lá và xanh dương ở GPIO26, 27, 32 active HIGH. Mỗi LED cần điện trở riêng, nguồn và mạch điều khiển phải phù hợp module thực tế; hình này là sơ đồ từ code, chưa phải ảnh mạch đã kiểm chứng.',
6:'Mỗi BOOT hoặc RESET yêu cầu một lượt đo, chỉ bắt đầu khi đã xử lý dữ liệu tồn, sự kiện chưa ACK và báo động đang hoạt động. MAX30102 chuyển đổi 400 mẫu mỗi giây và trung bình bốn mẫu để có đầu ra danh định 100 cặp mỗi giây, mỗi phiên 1.500 cặp chia 30 gói, nhiệt độ khoảng một lần mỗi giây. Task wearable chạy core 1 ưu tiên 2 với tick danh định 10 ms, task mạng chạy core 0 ưu tiên 1; sensorMutex và mqttMutex bảo vệ các tài nguyên chia sẻ. SOS, nghi ngã hoặc MPU lỗi/quá cũ hủy phiên RAM đang thu; sau đo thiết bị vẫn giám sát và không deep sleep.',
8:'Nhận diện nghi ngã dùng chuỗi chuyển động, va chạm và tĩnh sau va chạm cùng đổi hướng hoặc quay đủ lớn, không bắt buộc có rơi tự do. Tham số thử nghiệm là gia tốc thấp 0,65 g, va chạm 2,5 g, tốc độ quay 150 độ mỗi giây, đổi hướng 45 độ, cửa sổ va chạm một giây và sau va chạm ba giây với tĩnh ít nhất 800 ms; khoảng đọc trên 100 ms hủy chuỗi. Sau nhận diện, thiết bị mở sáu giây cho người dùng hủy; hết hạn mới phát còi và sự kiện active. Nhấn thả SOS báo ngay, giữ hai giây hủy hoặc tắt, và các ngưỡng này chưa có tỷ lệ báo nhầm hoặc bỏ sót trên người.',
13:'Phiên đủ mẫu được ghi LittleFS qua tệp tạm, flush và close, đọc lại cấu trúc và CRC rồi đổi thành ready; phần RAM chưa commit vẫn có thể mất khi ngắt nguồn. Thiết bị gửi raw QoS 0 qua MQTT/TLS, còn Collector phát ACK QoS 1 sau khi raw_inbox đã được ghi với w=1, j=True; projection sang raw_timeseries diễn ra sau ACK. Mất ACK tạo retry cùng định danh và digest, xung đột nội dung bị từ chối, chỉ đủ 30 ACK mới xóa tệp; đây không phải cam kết exactly-once toàn hệ thống hoặc majority của replica set. Retry khoảng hai giây, chờ ACK tối đa 120 giây từ lần publish đầu thành công, ngân sách lượt gửi 300 giây, chưa xong thì giữ tệp và thử lại sau khoảng 30 giây.',
10:'Cảnh báo dùng journal V3 có CRC và outbox NVS tối đa 32 bản ghi; trạng thái active và cleared tương ứng revision 1 và 2, bản cũ không được mở lại trạng thái đã tắt. Collector lưu lịch sử bất biến alert_events và trạng thái mới nhất alert_states trước event_ack, ACK này chỉ xác nhận lưu trữ. Trên web, nút yêu cầu tắt tạo alert_commands có thời hạn 60 giây, Collector chuyển lệnh QoS 1 không retain và ESP32 kiểm tra thiết bị, sự kiện, thời hạn. Chỉ khi ESP32 lưu cleared, tắt cục bộ và phản hồi command_id khớp thì server đánh dấu confirmed; queued hoặc sent chưa chứng minh đã tắt.',
15:'Dữ liệu được tái dựng theo vị trí mẫu, loại trùng và kiểm tra gián đoạn trước khi phân tích; thiếu một gói còn 1.450 trên 1.500 mẫu và không được nội suy PPG để làm đủ phiên. Nhánh khảo sát đánh dấu IQR, rolling mean, sai phân và Min–Max, lưu processed riêng, còn nhánh ước tính chạy từ raw khi xem và không tự ghi kết quả vào MongoDB. Nhịp mạch dùng tín hiệu IR bỏ xu hướng và lọc Butterworth 0,5–5 Hz, đối chiếu đỉnh với tự tương quan, BPM bằng 60 chia trung vị IBI tính bằng giây. SpO₂ dùng R=(ACred/DCred)/(ACir/DCir) và đa thức tham khảo −45,060R²+30,354R+94,845, chưa hiệu chuẩn; không đưa hai kênh Min–Max vào AC/DC, còn nhiệt độ là trung vị các lần đọc phân biệt và không được coi là thân nhiệt.',
19:'Web được chạy lại từ mã hiện tại và ảnh này được chụp ở nguồn Minh họa, không phải phiên đo người. Người xem chọn nguồn, thiết bị và phiên, xem ba thẻ ước tính, cổng chất lượng, dữ liệu thô rồi xuất CSV hoặc JSON. Ở nguồn MongoDB, panel cảnh báo được dựng trước bộ chọn phiên nên vẫn hoạt động khi chỉ có sự kiện SOS hoặc ngã mà chưa có PPG. Việc xem chỉ cần quyền đọc, còn tạo lệnh tắt cần quyền ghi alert_commands và Collector đang hoạt động; không có sự kiện không chứng minh thiết bị online.',
20:'Ngày 09/11/2026, bộ unittest chạy 33 ca đạt, không có ca bị bỏ qua, có biên dịch và chạy C++ native cho chuỗi nghi ngã cùng journal; script giao diện chạy riêng cũng đạt. Các ca dùng dữ liệu tổng hợp và mock kiểm tra hợp đồng gói, cấu hình, tái dựng, cổng chất lượng, chống rollback sự kiện và việc bấm nút chưa báo tắt giả. Kiểm chứng phần cứng vẫn cần đối chiếu cùng session_id, event_id/revision và command_id qua Serial, Collector, MongoDB, dashboard. Chưa có bộ log toàn tuyến thực, đo độ trễ, pin, sai số trên người hoặc tỷ lệ phát hiện ngã để công bố.',
21:'Hệ thống đã có mã nguồn cho thu và giữ dữ liệu theo phiên, giám sát SOS/nghi ngã, truyền có ACK và phân tích qua dashboard. Các bước tiếp theo là thử phục hồi mạng/nguồn trên mạch, đánh giá ngưỡng chuyển động và sai số chỉ số với nguồn tham chiếu, sau đó đo hiệu năng cùng mức tiêu thụ điện khi giám sát liên tục.'
}

def textval(e):return ''.join(e.itertext())
def settext(e,s):
 for child in list(e):e.remove(child)
 e.text=s
 for k in ['data-pptx-text-model','data-paragraph-line-height']:e.attrib.pop(k,None)

def widen(e,maxright=1232):
 # Edited text only: enlarge its transparent text frame within the existing content region.
 g=e.getparent()
 if g.tag!='{'+NS['s']+'}g' or not g.get('data-pptx-frame'):return
 x,y,w,h=map(float,g.get('data-pptx-frame').split())
 if e.get('text-anchor')!='start':return
 w=maxright-x
 g.set('data-pptx-frame',f'{x:g} {y:g} {w:g} {h:g}')
 p=g.find('s:path',NS)
 if p is not None and p.get('fill')=='none' and p.get('stroke')=='none':
  p.set('d',f'M {x:g} {y:g} L {x+w:g} {y:g} L {x+w:g} {y+h:g} L {x:g} {y+h:g} Z')

changes=[]
for page,source in enumerate(ORDER,1):
 path=SVG/f'slide_{source:02}.svg'
 if source==1:continue
 tree=E.parse(str(path));root=tree.getroot()
 applied=set()
 for t in root.findall('.//s:text',NS):
  old=textval(t)
  if old in REPLACE.get(source,{}):
   settext(t,REPLACE[source][old]);widen(t);applied.add(old)
   changes.append({'page':page,'source':source,'old':old,'new':textval(t)})
  elif re.fullmatch(r'\d{1,2}\s*/\s*\d{1,2}',old):settext(t,f'{page:02} / 12')
  elif re.fullmatch(r'\d{2}',old) and float(t.get('x','999'))<100 and float(t.get('y','999'))<110:settext(t,f'{page:02}')
 assert applied==set(REPLACE.get(source,{})),(source,applied,set(REPLACE.get(source,{})))
 if source in (2,19):
  pics=root.findall('.//s:image',NS)
  assert len(pics)==1
  pics[0].set('href','../images/'+('web-current-raw.png' if source==2 else 'web-current-overview.png'))
  pics[0].set('preserveAspectRatio','xMidYMid meet')
 tree.write(str(path),encoding='utf-8',xml_declaration=True)

(ROOT/'page_plan.json').write_text(json.dumps({'schema':'ppt-master.roundtrip-page-plan.v1','pages':[{'source_slide':s} for s in ORDER]},indent=2),encoding='utf-8')
(ROOT/'notes').mkdir(exist_ok=True)
for src,n in NOTES.items():(ROOT/'notes'/f'slide_{src:02}.md').write_text(n+'\n',encoding='utf-8')
(ROOT/'validation'/'authored-changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
plan=ROOT/'Plan_Review.md'
plan.write_text(plan.read_text(encoding='utf-8').replace('Trạng thái: chờ duyệt bố cục trước khi sửa slide theo Edit Native PPTX §4.3.','Trạng thái: người dùng đã duyệt phương án 12 trang trong chat ngày 09/11/2026.'),encoding='utf-8')
print('Prepared 12-page plan; preserved cover SVG; edited selected pages in place; authored 12 notes.')
