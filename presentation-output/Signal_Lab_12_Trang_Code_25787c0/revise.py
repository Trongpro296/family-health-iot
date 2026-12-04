from pathlib import Path
from lxml import etree as E
import json,re,shutil,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent;S=R/'authoring-svg-flat';NS={'s':'http://www.w3.org/2000/svg'}
UPDATES={
2:{'Xem ước tính và yêu cầutắt báo động từ web.':'Đặt lịch và nhắc đo,\nxem cảnh báo trên web.'},
3:{'PPG và cảnh báo độc lập':'Collector xử lý nền',
   'Raw: khảo sát / ước tính':'Lịch đo / thông báo / ngưỡng',
   'Event: SOS / nghi ngã':'Kiểm tra mỗi 15 giây',
   'Tuyến dữ liệu có code triển khai; trạng thái cloud online cần kiểm chứng riêng.':'Worker chạy khi đóng web; raw và SOS/ngã vẫn dùng luồng ACK hiện có.'},
4:{'Mức kích LOW':'Báo động / nhắc; LOW'},
5:{'Đỏ: báo động; lá: gửi; lam: đo. Giám sát và mạng chạy trên hai task.':'Lời nhắc chỉ phát còi; RESET vẫn yêu cầu một lượt đo.'},
8:{'Cảnh báo và tắt từ web':'Lịch đo, nhắc còi và cảnh báo',
   'NVS giữ sự kiện đến event_ack. active=1, cleared=2; revision cũ không mở lại.':'Collector kiểm tra lịch 15 giây/lượt; nhắc đến giờ hoặc bỏ lịch qua control/control_ack.',
   'Streamlit':'Lịch đo',
   'Tạo alert_commands':'Giờ / ngày / khoảng chờ',
   'command • QoS 1':'control • QoS 1',
   'Khớp event + lệnh còn hạn':'16 ID NVS / còi tối đa 10 giây',
   'Ghi cleared → gửi event có command_id → máy chủ xác nhận':'control_ack: thiết bị chấp nhận lời nhắc, chưa xác nhận đã đo',
   'queued → sent → confirmed':'pending → published → confirmed',
   'Hết 60 giây chưa xác nhận → unconfirmed':'Broker nhận ≠ ESP32 nhận',
   'Bấm nút chưa có nghĩa đã tắt; chỉ xác nhận khi nhận sự kiện từ ESP32.':'Nhắc còi không tự bắt đầu đo; ACK chưa chứng minh người dùng đã nghe hoặc đã đo.',
   'event_ack xác nhận lưu; lệnh tắt không retain và cần đồng hồ hợp lệ.':'SOS/ngã ưu tiên; tắt báo động vẫn dùng command → cleared khớp.'},
9:{'Lưu processed riêng, giữ raw để đối chiếu.':'Lưu processed; Monitor ghi tóm tắt phiên.',
   'SpO₂ chưa hiệu chuẩn; nhiệt độ bề mặt không phải thân nhiệt.':'SpO₂ chưa hiệu chuẩn; Monitor chỉ cảnh báo chỉ số hợp lệ.'},
10:{'Dashboard từ code hiện tại':'Dashboard bốn tab',
    'Web vừa chạy lại: chọn phiên, xem ước tính và lý do chất lượng, xuất dữ liệu.':'Tổng quan, Lịch đo, Thông báo và Dữ liệu; giao diện chụp từ code mới.',
    'Phiên và cảnh báo':'Theo dõi trên web',
    '01 Nguồn / thiết bị / phiên':'01 Tổng quan / chỉ số',
    '02 Ba thẻ chỉ số nghiên cứu':'02 Lịch đo theo thiết bị',
    '03 Panel SOS / nghi ngã':'03 Thông báo / SOS / ngã',
    '04 Tắt từ web / xuất dữ liệu':'04 Dữ liệu / CSV / JSON',
    'Panel có cả khi chưa có PPG.':'Ngưỡng cảnh báo cấu hình riêng.'},
11:{'Phần mềm đã kiểm tra; phần cứng cần log cùng phiên và cùng sự kiện.':'Đã chạy lại tại commit 25787c0: có kiểm thử lịch đo, nhắc còi và giao diện mới.',
    '33 kiểm thử tự động đạt; UI chạy riêng đạt':'Đạt: 52 test tự động, 13 ca MQTT tích hợp và các bài UI',
    'Chưa có bằng chứng toàn tuyến phần cứng hoặc đánh giá sai số trên người.':'MQTT loopback thật; MongoDB và thiết bị giả lập. Chưa kiểm chứng mạch thật.'},
12:{'Giám sát liên tục, phân tích theo phiên.':'Giám sát, lịch đo và phân tích theo phiên.',
    'Có mã nguồn và kiểm thử; cần kiểm chứng phần cứng, hiệu chỉnh ngã và chỉ số.':'Có lịch đo, thông báo và nhắc còi; cần kiểm chứng phần cứng và các chỉ số.'}
}

def fit(t,right=1232):
 g=t.getparent()
 if not g.get('data-pptx-frame'):return
 x,y,w,h=map(float,g.get('data-pptx-frame').split())
 if t.get('text-anchor')=='start':w=right-x
 elif t.get('text-anchor')=='middle':
  cx=float(t.get('x'))
  if abs(cx-194)<1:x=cx-140;w=280
  elif abs(cx-1034)<1:x=cx-185;w=370
  else:return
 else:return
 g.set('data-pptx-frame',f'{x:g} {y:g} {w:g} {h:g}')
 p=g.find('s:path',NS)
 if p is not None and p.get('fill')=='none' and p.get('stroke')=='none':p.set('d',f'M {x:g} {y:g} L {x+w:g} {y:g} L {x+w:g} {y+h:g} L {x:g} {y+h:g} Z')

def replace(t,s):
 for x in list(t):t.remove(x)
 t.text=None
 for k in ['data-pptx-text-model','data-paragraph-line-height']:t.attrib.pop(k,None)
 if '\n' in s:
  for i,line in enumerate(s.splitlines()):
   span=E.SubElement(t,'{'+NS['s']+'}tspan');span.set('x',t.get('x'));span.set('dy','0' if i==0 else '38');span.text=line
 else:t.text=s
 fit(t)

changes=[]
for page,updates in UPDATES.items():
 p=S/f'slide_{page:02}.svg';doc=E.parse(str(p));done=set()
 for t in doc.findall('.//s:text',NS):
  old=''.join(t.itertext())
  if old in updates:
   replace(t,updates[old]);done.add(old);changes.append({'slide':page,'before':old,'after':updates[old]})
 assert done==set(updates),(page,set(updates)-done)
 if page in (2,10):
  images=doc.findall('.//s:image',NS);assert len(images)==1
  images[0].set('href','../images/'+('web-data-25787c0.png' if page==2 else 'web-overview-25787c0.png'))
  images[0].set('preserveAspectRatio','xMidYMid meet')
 doc.write(str(p),encoding='utf-8',xml_declaration=True)

notes={
2:'Hệ thống giữ PPG và nhiệt độ theo phiên, giám sát MPU/SOS khi thiết bị hoạt động và gửi lại dữ liệu chưa được ACK. Code mới bổ sung đặt lịch theo thiết bị, ngày trong tuần và khoảng chờ, nhắc đến giờ hoặc bỏ lịch, cùng thông báo chỉ số vượt ngưỡng. Người dùng có thể xem dữ liệu, xuất tệp và yêu cầu tắt báo động từ web; lời nhắc chỉ phát còi, không tự mở lượt đo. Ảnh chụp từ tab Dữ liệu của web mới, nguồn Minh họa với sóng tổng hợp, không phải phép đo người.',
3:'Kiến trúc vẫn gồm ESP32, MQTT/TLS, Collector, MongoDB và Streamlit, cùng hai luồng raw và sự kiện SOS/ngã có ACK sau lưu. Collector bổ sung Monitor chạy nền, quét mỗi khoảng 15 giây để phân tích phiên đã lưu, cập nhật lịch và chuyển lời nhắc; không cần mở trình duyệt để worker chạy. Ngoài tám collection cũ, nhánh này dùng schedules, occurrences, notifications, session_summaries, monitor_settings và monitor_state; heartbeat này chỉ cho biết worker máy chủ, không chứng minh ESP32 online. Nhánh raw/processed giữ TTL cũ, không mặc định các collection mới có TTL vì code chưa cấu hình.',
4:'Kết nối cảm biến, nút SOS, ba LED và chân còi không thay đổi: SDA21, SCL22, SOS33, còi25 active LOW, LED26/27/32 active HIGH. MPU vẫn kiểm tra WHO_AM_I để hỗ trợ 6050, 6500 hoặc 6515, địa chỉ bus 0x68 khác với giá trị nhận dạng. Cùng task wearable hiện là nơi duy nhất ghi còi cho báo động và nhắc đo, SOS/nghi ngã có ưu tiên hơn lời nhắc. Mỗi LED cần điện trở riêng, nguồn và tầng điều khiển còi phải phù hợp module thật; sơ đồ chưa thay thế kiểm chứng đấu dây.',
5:'Mỗi BOOT hoặc RESET vẫn yêu cầu một lượt đo, chỉ thu khi đã xử lý backlog raw, sự kiện và báo động, không có lời nhắc nào tự đặt measurementRequested. Mỗi phiên gồm 1.500 cặp ở đầu ra danh định 100 Hz, 30 gói và nhiệt độ khoảng một lần mỗi giây; sau đo thiết bị tiếp tục giám sát, không deep sleep. Task giám sát và mạng, mutex cùng cách ưu tiên báo động/hủy phiên RAM giữ nguyên như trước. Nhắc đến giờ hoặc bỏ lịch chỉ phát một mẫu còi giới hạn mười giây, có thể bị ưu tiên SOS/ngã che, không xác nhận người dùng thực sự nghe.',
8:'Lịch đo lưu theo thiết bị, giờ địa phương UTC+7, ngày lặp và khoảng chờ; Monitor chạy trong một Collector, tạo lần hẹn và nhắc đến giờ hoặc bỏ lịch. Collector gửi control QoS 1 không retain, thử lại sau khoảng 30 giây khi chưa ACK và chưa hết hạn; ESP32 kiểm tra đúng thiết bị, ID, loại sự kiện, đồng hồ và hạn lệnh, lưu cache NVS 16 ID kèm checksum trước còi và control_ack, bản trùng trả ACK mà không kêu lại kể cả sau RESET. pending là chờ gửi, published là broker đã nhận, confirmed là thiết bị chấp nhận lời nhắc, không chứng minh đã nghe hoặc đã đo; bản nhận trùng không tự mở phiên PPG, còn SOS/ngã và cửa sổ hủy có ưu tiên. Lịch được khớp bằng thời điểm máy chủ nhận gói đầu trong khoảng hẹn đến hạn, nên replay offline có thể khớp theo giờ gửi lại; đủ phiên và BPM/SpO₂ hợp lệ được coi là đo đạt chất lượng kỹ thuật, phiên kém được ghi cần đo lại chứ không tính bỏ lịch. Nhánh tắt báo động vẫn dùng command với hạn 60 giây, chỉ confirmed khi sự kiện cleared khớp command_id được lưu; không nhầm nó với control/control_ack của nhắc đo.',
9:'Các thuật toán PPG, cổng chất lượng và ngưỡng phát hiện ngã không đổi trong lần pull này. Nhánh khảo sát vẫn lưu processed riêng; nhánh xem vẫn tính BPM, SpO₂ và trung vị nhiệt độ từ raw, đồng thời Monitor nay đọc raw_inbox và lưu tóm tắt phiên gồm độ đầy đủ, chất lượng, lý do cùng thời điểm nhận vào session_summaries. Chỉ phiên hoàn tất và chỉ số hợp lệ mới được xét vượt ngưỡng cấu hình, thông báo chống trùng theo thiết bị, phiên và chỉ số; nhiệt độ bề mặt mặc định tắt cảnh báo và phải ổn định nếu bật. BPM dùng đỉnh đối chiếu tự tương quan, SpO₂ dùng tỷ số AC/DC với đa thức chưa hiệu chuẩn, không dùng Min–Max độc lập cho hai kênh và không coi nhiệt độ bề mặt là thân nhiệt. Cấu hình cảnh báo mới tách khỏi đường ngưỡng đồ thị raw và không đổi thuật toán ước tính.',
10:'Web mới có bốn tab Tổng quan, Lịch đo, Thông báo và Dữ liệu, hiển thị giờ Việt Nam UTC+7. Tổng quan đưa kết quả đo, lịch sắp tới và thông báo cần chú ý lên cùng màn hình; các trạng thái thiếu kết quả, đang nhận hoặc cần đo lại được phân biệt. Tab Lịch đo hỗ trợ thêm, sửa, bật/tắt, xóa, còn tab Thông báo hiển thị nhắc, bỏ lịch, vượt ngưỡng và SOS/ngã, cho đánh dấu đã đọc cũng như xem mức xác nhận MQTT. Dữ liệu giữ biểu đồ raw, bản processed riêng và xuất CSV/JSON; cấu hình cảnh báo thật cần quyền ghi MongoDB, dữ liệu Minh họa không tạo lịch thật. Ảnh được chụp từ code tại commit 25787c0 đang chạy local, không phải dữ liệu người hoặc kiểm chứng cloud.',
11:'Lần cập nhật này đã chạy lại 52 test qua unittest discover, không skip, gồm các test native C++ cho chuỗi nghi ngã, cache nhắc và chính sách còi, cùng logic worker, trạng thái tổng quan và giao diện. Mười ba ca tích hợp riêng chạy đạt với broker MQTT TCP loopback thật, callback Collector thật, MongoDB mongomock và thiết bị Python giả lập, dùng giờ điều khiển, không ghi Atlas hoặc gửi thiết bị thật. Các bài UI cơ bản, MongoDB giả lập và mở rộng đều đạt, kiểm tra lịch, thông báo đã đọc, ngưỡng, xuất dữ liệu và trạng thái lỗi kết nối trong phạm vi đã viết. Kết quả phần mềm không chứng minh sketch Arduino đầy đủ biên dịch/nạp được, lưu bền vững MongoDB thật, broker cloud TLS/ACL, còi thực, mất nguồn hoặc độ chính xác y tế.',
12:'Hệ thống có thu và giữ dữ liệu theo phiên, giám sát SOS/nghi ngã, truyền ACK, dashboard phân tích cùng lịch đo, thông báo và nhắc còi từ Collector. Lời nhắc không tự yêu cầu đo và xác nhận nhận lời nhắc không thay kết quả phép đo. Các bước tiếp theo vẫn là kiểm chứng trên mạch và cloud thật, đánh giá phục hồi nguồn/mạng, sai số thuật toán và mức tiêu thụ điện khi giám sát liên tục.'
}
for i,n in notes.items():(R/'notes'/f'slide_{i:02}.md').write_text(n+'\n',encoding='utf-8')
(R/'validation/authored-changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'Plan_Review.md').write_text('''# Cập nhật theo code 25787c0

Giữ nguyên phương án 12 trang đã được người dùng duyệt, font, bìa và thứ tự. Yêu cầu mới cho phép cập nhật nội dung theo code vừa pull; không xin lại phê duyệt bố cục đã có.

- Trang 1, 6, 7 giữ nguyên hình và chữ, cùng notes tương ứng.
- Trang 2 thay ảnh web và bổ sung mục tiêu lịch/nhắc.
- Trang 3 bổ sung Monitor chạy nền, trang 4 nhắc vai trò mới của còi, trang 5 nhấn mạnh nhắc không tự đo.
- Trang 8 dùng sơ đồ ba bước hiện có cho lịch/control/control_ack, giữ phân biệt command/cleared và ưu tiên SOS/ngã.
- Trang 9 cập nhật tóm tắt phiên, thông báo vượt ngưỡng hợp lệ; thuật toán không đổi.
- Trang 10 thay ảnh và giới thiệu bốn tab hiện tại.
- Trang 11 cập nhật kết quả test thực chạy lại và phạm vi giả lập.
- Trang 12 kết luận có lịch/nhắc/thông báo.

Sửa notes của các trang thay đổi, giữ notes các trang còn lại. Không thêm animation, narration, auto-advance; giữ transition nguồn. Không có trang thêm/bớt nên dùng roster identity, không cần page_plan.json mới.

Nguồn code: HealthRawDirect.ino, Reminder.h, Wearable.h, collector.py, monitoring.py, overview_state.py, web.py, dashboard_ui.py, dashboard.css; so với 1fde7f0. Hai ảnh từ nguồn Minh họa của web vừa chạy tại localhost:8523. Test: 52 unittest, 13 tích hợp MQTT và ba script giao diện riêng, kết quả trong validation.
''',encoding='utf-8')
print('Updated 9 pages in existing 12-slide design; notes and two fresh screenshots mapped.')
