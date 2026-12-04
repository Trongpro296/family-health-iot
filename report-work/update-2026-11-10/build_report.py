from pathlib import Path
from copy import deepcopy
import importlib.util,json,hashlib,zipfile,re,shutil,sys
from lxml import etree as E
from docx import Document
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent
SRC=Path('D:/Project/IOT/bao-cao-IoT-cap-nhat-code-09-11-2026.docx')
OUT=Path('D:/Project/IOT/bao-cao-IoT-cap-nhat-code-va-thuc-nghiem-10-11-2026.docx')
spec=importlib.util.spec_from_file_location('report_helpers','D:/Project/IOT/report-work/update-2026-11-09/build_update.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.ROOT=R;b.FIG=R/'figures';b.FIG.mkdir(exist_ok=True)
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

def diagrams():
 oldtext=b.Canvas.text
 def friendly(self,xy,s,*a,**k):
  s=s.replace('Task wearable, chu kỳ danh định 10 ms','Luồng giám sát, chu kỳ danh định 10 ms')
  s=s.replace('Ngưỡng thử nghiệm cho mô hình; chưa có đánh giá độ nhạy hoặc báo nhầm trên người','Đã thử chuyển động trên người; cần đánh giá tỷ lệ phát hiện và báo nhầm')
  return oldtext(self,xy,s,*a,**k)
 b.Canvas.text=friendly;b.diagrams()
 c=b.Canvas('architecture',920)
 xs=[45,365,685,1005,1325]
 labels=['ESP32\nLittleFS / NVS','Broker MQTT\nKết nối TLS','Collector\nKiểm tra / lưu\nPhát ACK','MongoDB\nPhiên / lịch\nSự kiện','Streamlit\nXem dữ liệu\nTạo yêu cầu']
 for x,t in zip(xs,labels):c.box((x,80,x+235,260),t,28)
 for x in xs[:-1]:c.arrow([(x+235,170),(x+320,170)])
 c.arrow([(800,260),(800,350),(162,350),(162,260)])
 c.text((470,315),'ACK sau khi lưu dữ liệu gốc',30)
 c.box((560,455,1040,660),'Luồng xử lý lịch chạy nền\nQuét phiên / lịch mỗi 15 giây\nTạo thông báo và nhắc đo',32)
 c.arrow([(800,350),(800,455)])
 c.arrow([(1040,560),(1122,560),(1122,260)])
 c.text((1320,565),'Đọc dữ liệu phiên\nCập nhật lịch / thông báo',29)
 c.arrow([(560,555),(482,555),(482,260)])
 c.text((265,565),'control / control_ack\nLời nhắc có thời hạn',29)
 c.text((800,770),'raw / ack: phiên đo     event / event_ack / command: báo động',31,True)
 c.text((800,840),'Luồng xử lý lịch tiếp tục khi đóng web, miễn là Collector còn hoạt động',31)
 c.save()
 c=b.Canvas('analysis_branches',780)
 c.box((450,35,1150,180),'Dữ liệu gốc\nraw_inbox / raw_timeseries',36)
 for x,t in [(40,'Khảo sát: preprocess.py\nIQR / làm trơn / Min–Max\nLưu processed riêng'),(560,'Xem phiên: Streamlit\nKiểm tra chất lượng / ước tính\nKhông ghi đè dữ liệu gốc'),(1080,'Xử lý nền: Monitor\nTóm tắt độ đầy đủ / chất lượng\nĐối chiếu lịch / ngưỡng')]:
  c.box((x,350,x+480,570),t,31)
  c.arrow([(800,180),(800,265),(x+240,265),(x+240,350)])
 c.text((800,665),'Mỗi nhánh đọc dữ liệu gốc theo vai trò, không lấy bản Min–Max để tính AC/DC',31,True)
 c.text((800,735),'Tóm tắt phiên hỗ trợ lịch đo; ước tính đầy đủ vẫn được tính lại khi xem',31)
 c.save()
 c=b.Canvas('reminder',980)
 for x,t in [(40,'Web / MongoDB'),(620,'Collector / Monitor'),(1200,'ESP32')]:
  c.box((x,30,x+350,150),t,32);c.d.line([(x+175,150),(x+175,890)],fill='#AAAAAA',width=3)
 for pts,label,at in [([(215,230),(795,230)],'1. Lưu lịch: giờ / ngày / khoảng chờ',(505,195)),([(795,365),(1375,365)],'2. control: lời nhắc còn hạn',(1085,325)),([(1375,545),(795,545)],'3. Lưu mã NVS → control_ack',(1085,505)),([(795,720),(215,720)],'4. Cập nhật trạng thái trên web',(505,680))]:c.arrow(pts,label,at)
 c.text((800,845),'pending: chờ gửi     published: broker nhận     confirmed: thiết bị chấp nhận',31,True)
 c.text((800,925),'Lời nhắc chỉ phát còi, không tự mở phiên đo; báo động SOS/ngã có ưu tiên',31)
 c.save()

def tables():
 b.TABLES['topics']=(['Topic iot/<device>/…','Chiều truyền','Vai trò'],[
 ['raw','ESP32 → Collector','QoS 0; gói dữ liệu phiên'],['ack','Collector → ESP32','QoS 1; xác nhận lưu raw'],['event','ESP32 → Collector','Sự kiện SOS/ngã, có revision'],['event_ack','Collector → ESP32','QoS 1; xác nhận lưu sự kiện'],['command','Collector → ESP32','QoS 1; yêu cầu tắt báo động'],['control','Collector → ESP32','QoS 1; nhắc đến giờ/bỏ lịch'],['control_ack','ESP32 → Collector','Xác nhận chấp nhận lời nhắc']],[1.8,1.6,2.3])
 b.TABLES['collections']=(['Collection','Vai trò','Lưu giữ'],[
 ['raw_inbox','Gói gốc, mã băm, trạng thái chuyển dữ liệu','TTL cấu hình'],['raw_timeseries','Gói để truy vấn theo thời gian','TTL cấu hình'],['processed_timeseries','Bản tiền xử lý riêng','TTL cấu hình'],['processed_registry','Phiên bản và mã băm đầu vào','TTL cấu hình'],['quarantine','Báo cáo gói không hợp lệ','TTL 7 ngày'],['alert_events','Lịch sử sự kiện theo revision','Chưa có TTL'],['alert_states','Trạng thái mới nhất của sự kiện','Chưa có TTL'],['alert_commands','Yêu cầu tắt và trạng thái xác nhận','Chưa có TTL'],['schedules','Cấu hình lịch theo thiết bị','Chưa có TTL'],['occurrences','Lần hẹn và kết quả đối chiếu','Chưa có TTL'],['notifications','Thông báo và tiến trình gửi nhắc','Chưa có TTL'],['session_summaries','Độ đầy đủ, chất lượng, mốc nhận','Chưa có TTL'],['monitor_settings','Ngưỡng cảnh báo được cấu hình','Chưa có TTL'],['monitor_state','Mốc hoạt động của luồng nền','Chưa có TTL']],[1.7,2.65,1.35])
 b.TABLES['tests']=(['Nhóm kiểm tra','Số lượng','Kết quả và phạm vi'],[
 ['unittest discover','52 ca','Đạt; dữ liệu, thuật toán, lịch, giao diện, logic C++'],['Tích hợp MQTT','13 ca','Đạt; broker loopback thật, DB/thiết bị giả lập'],['Script giao diện riêng','3 bộ','Đạt; cơ bản, MongoDB giả lập và mở rộng']],[1.7,.8,3.2])
 b.TABLES['hardware']=(['Nhóm chức năng','Nội dung đã thử trên mô hình thật'],[
 ['PPG và nhiệt độ','Thu tín hiệu, theo dõi phiên và xem dữ liệu trên web'],['SOS và nghi ngã','Thao tác nút, chuyển động thực, LED/còi và thời gian chờ hủy'],['Nhắc theo lịch','Lịch đến giờ, nhắc còi và trạng thái nhận lời nhắc'],['Tắt từ web','Yêu cầu tắt, phản hồi của thiết bị và trạng thái trên web'],['Mất mạng / gửi lại','Ngắt kết nối, kết nối lại và đối chiếu dữ liệu gửi lại']],[1.6,4.1])

def canonical(e):return E.tostring(e,method='c14n',exclusive=True)

def build():
 diagrams();tables()
 assets=Path('D:/Project/IOT/presentation-output/Signal_Lab_12_Trang_Code_25787c0/images')
 for key,name in [('dashboard-demo','web-overview-25787c0.png'),('dashboard-raw','web-data-25787c0.png')]:shutil.copy2(assets/name,b.FIG/(key+'.png'))
 d=Document(SRC);body=d._element.body;children=list(body)
 def text(e):return ''.join(e.xpath('.//w:t/text()')) if e.tag==qn('w:p') else ''
 start=next(i for i,e in enumerate(children) if text(e)=='GIỚI THIỆU ĐỀ TÀI')
 end=next(i for i,e in enumerate(children) if text(e)=='TÀI LIỆU THAM KHẢO')
 if not text(children[end-1]) and children[end-1].tag==qn('w:p'):end-=1
 prefix=children[:start];tail=children[end:]
 for e in children[start:end]:body.remove(e)
 for e in tail:
  if e.tag!=qn('w:sectPr'):body.remove(e)
 count=0;figs=[];tabs=[]
 for s in (R/'chapters.md').read_text(encoding='utf-8').splitlines():
  if not s.strip():continue
  if s.startswith('# '):
   p=b.paragraph(d,s[2:],'CTDT-H1');p.paragraph_format.page_break_before=count>0;count+=1
  elif s.startswith('## '):b.paragraph(d,s[3:],'CTDT-H2')
  elif s.startswith('{{FIG:'):
   m=re.fullmatch(r'\{\{FIG:([^|]+)\|(.+)\}\}',s);b.fig(d,m[1],m[2]);figs.append(m[2])
  elif s.startswith('{{TABLE:'):
   m=re.fullmatch(r'\{\{TABLE:([^|]+)\|(.+)\}\}',s);b.table(d,m[1],m[2]);tabs.append(m[2])
   if m[1]=='collections':
    for ri,row in enumerate(d.tables[-1].rows):
     for cell in row.cells:
      for p in cell.paragraphs:p.paragraph_format.keep_with_next=ri==0
  else:b.paragraph(d,s,'CTDT-Text')
 for e in tail:
  if e.tag!=qn('w:sectPr'):body.insert(len(body)-1,e)
 assert count==6
 d.save(R/'assembled.docx')
 with zipfile.ZipFile(SRC) as z,zipfile.ZipFile(R/'assembled.docx') as a:
  doc=E.fromstring(a.read('word/document.xml'));dbody=doc.find('w:body',N)
  assert [canonical(x) for x in list(dbody)[:start]]==[canonical(x) for x in prefix]
  assert [canonical(x) for x in list(dbody)[-len(tail):]]==[canonical(x) for x in tail]
  original=E.fromstring(z.read('word/document.xml'))
  assert [canonical(x) for x in original.findall('.//w:sectPr',N)]==[canonical(x) for x in doc.findall('.//w:sectPr',N)]
  settings=E.fromstring(z.read('word/settings.xml'));u=settings.find('w:updateFields',N)
  if u is None:u=E.SubElement(settings,qn('w:updateFields'))
  u.set(qn('w:val'),'true')
  allowed={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'}
  with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as out:
   for item in z.infolist():
    if item.filename=='word/settings.xml':data=E.tostring(settings,encoding='utf-8',xml_declaration=True,standalone=True)
    elif item.filename in allowed:data=a.read(item.filename)
    else:data=z.read(item.filename)
    out.writestr(deepcopy(item),data)
   for name in a.namelist():
    if name not in z.namelist():
     assert name.startswith('word/media/'),name
     out.writestr(name,a.read(name))
  with zipfile.ZipFile(OUT) as out:
   assert out.testzip() is None
   for name in ('word/styles.xml','word/numbering.xml'):assert out.read(name)==z.read(name)
  chapter_text=(R/'chapters.md').read_text(encoding='utf-8')
  for stale in ['33 kiểm thử','Tab Phân tích','ba tab','chưa có thử nghiệm trên người','chưa xác minh phần cứng','chưa có hồ sơ thử nghiệm phần cứng']:
   assert stale not in chapter_text,stale
 audit={'source':str(SRC),'output':str(OUT),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'commit':'25787c08e7a31d6e296beb55bd17a2042a29cca0','date':'2026-11-10','styles_numbering_sections_preserved':True,'front_matter_and_references_preserved':True,'chapters':6,'figures_in_chapters':len(figs),'tables_in_chapters':len(tabs),'software_checks':{'unit':52,'integration':13,'ui_scripts':3,'run_date':'2026-11-09'},'physical_testing':'User confirmed all functional groups tested on real hardware, including human testing; no sample size, rates, error, latency or battery figures invented.'}
 (R/'verification.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(audit,ensure_ascii=False,indent=2))

if __name__=='__main__':build()
