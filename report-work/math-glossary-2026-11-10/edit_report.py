from pathlib import Path
from copy import deepcopy
import json, zipfile, sys
from lxml import etree as E
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
SRC=Path('D:/Project/IOT/bao-cao-IoT-cap-nhat-code-va-thuc-nghiem-10-11-2026.docx')
OUT=Path('D:/Project/IOT/bao-cao-IoT-bo-sung-tu-viet-tat-va-cong-thuc-10-11-2026.docx')
d=Document(SRC)

terms=[
('AC','Alternating Current component','Thành phần dao động của tín hiệu PPG'),
('ACK','Acknowledgment','Thông điệp xác nhận'),
('ACL','Access Control List','Danh sách kiểm soát truy cập'),
('ADC','Analog-to-Digital Converter','Bộ chuyển đổi tương tự sang số'),
('BPM','Beats Per Minute','Số nhịp mỗi phút'),
('CA','Certificate Authority','Tổ chức chứng thực chứng chỉ số'),
('CRC','Cyclic Redundancy Check','Mã kiểm tra lỗi dữ liệu'),
('CSV','Comma-Separated Values','Định dạng dữ liệu dạng bảng, phân tách bằng dấu phẩy'),
('DC','Direct Current component','Thành phần nền của tín hiệu PPG'),
('DNS','Domain Name System','Hệ thống phân giải tên miền'),
('FIFO','First In First Out','Bộ đệm vào trước, ra trước'),
('GND','Ground','Điểm tham chiếu điện áp chung của mạch'),
('GPIO','General-Purpose Input/Output','Chân vào/ra đa dụng'),
('I2C','Inter-Integrated Circuit','Giao tiếp nối tiếp hai dây SDA và SCL'),
('IBI','Inter-Beat Interval','Khoảng thời gian giữa hai nhịp liên tiếp'),
('IMU','Inertial Measurement Unit','Bộ đo lường quán tính'),
('IoT','Internet of Things','Internet vạn vật'),
('IQR','Interquartile Range','Khoảng tứ phân vị'),
('IR','Infrared','Hồng ngoại; kênh PPG hồng ngoại'),
('JSON','JavaScript Object Notation','Định dạng biểu diễn dữ liệu có cấu trúc'),
('LED','Light-Emitting Diode','Điốt phát quang'),
('MQTT','Message Queuing Telemetry Transport','Giao thức truyền thông theo mô hình xuất bản–đăng ký'),
('MPU','Motion Processing Unit','Bộ xử lý chuyển động; dòng cảm biến quán tính sử dụng trong mô hình'),
('NACK','Negative Acknowledgment','Phản hồi không xác nhận trong giao tiếp I2C'),
('NTP','Network Time Protocol','Giao thức đồng bộ thời gian qua mạng'),
('NVS','Non-Volatile Storage','Bộ lưu trữ không mất dữ liệu khi ngắt nguồn'),
('PPG','Photoplethysmography','Quang thể tích đồ'),
('QoS','Quality of Service','Mức chất lượng dịch vụ của MQTT'),
('RAM','Random Access Memory','Bộ nhớ truy cập ngẫu nhiên'),
('RMS','Root Mean Square','Căn bậc hai của trung bình bình phương'),
('SCL','Serial Clock','Đường xung nhịp của bus I2C'),
('SDA','Serial Data','Đường dữ liệu của bus I2C'),
('SOS','International distress signal','Tín hiệu yêu cầu trợ giúp khẩn cấp'),
('SpO₂','Peripheral oxygen saturation','Độ bão hòa oxy ngoại vi ước tính'),
('TCP','Transmission Control Protocol','Giao thức điều khiển truyền vận'),
('TLS','Transport Layer Security','Giao thức bảo mật tầng truyền tải'),
('TTL','Time To Live','Thời gian lưu giữ trước khi dữ liệu đủ điều kiện xóa'),
('URI','Uniform Resource Identifier','Định danh tài nguyên; dùng trong chuỗi kết nối MongoDB'),
('UTC','Coordinated Universal Time','Giờ phối hợp quốc tế'),
]
t=d.tables[0]
assert 'viết tắt' in t.cell(0,0).text
# Reuse the existing glossary table, including its style and header formatting.
for row in list(t.rows)[1:]:t._tbl.remove(row._tr)
for term,english,vietnamese in terms:
 cells=t.add_row().cells
 for cell,txt in zip(cells,(term,english,vietnamese)):cell.text=txt
widths=[.72,2.45,2.53]
t.autofit=False
for j,w in enumerate(widths):t.columns[j].width=Inches(w)
for ri,row in enumerate(t.rows):
 trpr=row._tr.get_or_add_trPr()
 for h in list(trpr.findall(qn('w:trHeight'))):trpr.remove(h)
 if trpr.find(qn('w:cantSplit')) is None:trpr.append(OxmlElement('w:cantSplit'))
 if ri==0:
  repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
 for j,cell in enumerate(row.cells):
  cell.width=Inches(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
  pr=cell._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
  for side in ['top','left','bottom','right']:
   x=OxmlElement('w:'+side);x.set(qn('w:w'),'60' if side in ['top','bottom'] else '85');x.set(qn('w:type'),'dxa');mar.append(x)
  old=pr.find(qn('w:tcMar'))
  if old is not None:pr.remove(old)
  pr.append(mar)
  for p in cell.paragraphs:
   p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
   p.paragraph_format.line_spacing=1.0;p.paragraph_format.keep_with_next=ri==0
   p.paragraph_format.widow_control=True
   p.alignment=WD_ALIGN_PARAGRAPH.CENTER if j==0 else WD_ALIGN_PARAGRAPH.LEFT
   for r in p.runs:
    r.font.name='Times New Roman';r.font.size=Pt(12)
    r.bold=ri==0
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')

# Native OMML: fractions, radicals, subscripts and powers remain editable in Word.
def mtag(tag,*children,**attrs):
 e=OxmlElement('m:'+tag)
 for k,v in attrs.items():e.set(qn('m:'+k),v)
 for c in children:e.append(c)
 return e
def mr(txt,roman=False):
 r=mtag('r')
 if roman:r.append(mtag('rPr',mtag('sty',val='p')))
 wp=OxmlElement('w:rPr');fonts=OxmlElement('w:rFonts')
 for k in ['ascii','hAnsi']:fonts.set(qn('w:'+k),'Cambria Math')
 wp.append(fonts);size=OxmlElement('w:sz');size.set(qn('w:val'),'26');wp.append(size);r.append(wp)
 tx=mtag('t');tx.text=txt
 if txt.startswith(' ') or txt.endswith(' '):tx.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 r.append(tx);return r
def seq(*x):return [mr(a) if isinstance(a,str) else a for a in x]
def sub(base,index):return mtag('sSub',mtag('e',*(seq(base) if isinstance(base,str) else [base])),mtag('sub',mr(index)))
def sup(base,index):return mtag('sSup',mtag('e',*(seq(base) if isinstance(base,str) else [base])),mtag('sup',mr(index)))
def frac(nu,de):return mtag('f',mtag('num',*nu),mtag('den',*de))
def sqrt(*x):return mtag('rad',mtag('radPr',mtag('degHide',val='1')),mtag('deg'),mtag('e',*x))
def after(p,text=None,equation=None):
 node=OxmlElement('w:p');p._p.addnext(node);new=Paragraph(node,p._parent);new.style='CTDT-Text'
 if text is not None:new.add_run(text)
 if equation is not None:
  new.paragraph_format.first_line_indent=Pt(0);new.alignment=WD_ALIGN_PARAGRAPH.CENTER
  new.paragraph_format.space_before=Pt(6);new.paragraph_format.space_after=Pt(6)
  new.paragraph_format.line_spacing=1.5
  mark=new._p.get_or_add_pPr();rp=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'26');rp.append(sz);mark.append(rp)
  new.paragraph_format.keep_with_next=True
  new._p.append(mtag('oMathPara',mtag('oMathParaPr',mtag('jc',val='center')),mtag('oMath',*equation)))
 return new
def find(start):return next(p for p in d.paragraphs if p.text.startswith(start))
def reset(p,text):p.clear();p.add_run(text)

p=find('Nhịp mạch được ước tính')
reset(p,'Nhịp mạch được ước tính từ khoảng cách giữa các đỉnh PPG. Với hai đỉnh liên tiếp có chỉ số mẫu nᵢ và nᵢ₊₁, khoảng thời gian giữa hai nhịp được tính như sau:')
p=after(p,equation=[sub('IBI','i'),mr(' = '),frac([sub('n','i+1'),mr(' − '),sub('n','i')],[sub('F','s')])])
p=after(p,text='Trong đó, Fₛ là tần số lấy mẫu, đơn vị Hz; IBI có đơn vị giây. Nhịp mạch tổng hợp được tính từ trung vị các khoảng nhịp:')
p=after(p,equation=[mr('BPM',True),mr(' = '),frac([mr('60')],[mr('median',True),mr('('),mr('IBI',True),mr(')')])])
after(p,text='Tự tương quan được dùng để đối chiếu chu kỳ, giảm việc báo số khi vị trí đỉnh chưa đáng tin cậy.')

p=find('Ước tính SpO₂ sử dụng')
reset(p,'Ước tính SpO₂ sử dụng tỷ số giữa phần dao động và mức nền của hai kênh RED và IR:')
p=after(p,equation=[mr('R = '),frac([frac([sub('AC','RED')],[sub('DC','RED')])],[frac([sub('AC','IR')],[sub('DC','IR')])])])
p=after(p,text='Trong mã hiện tại, AC được xác định bằng RMS của tín hiệu đã bỏ xu hướng và lọc, sau khi loại phần biên; DC là giá trị trung bình của tín hiệu gốc từng kênh. Mã tham khảo MAX30102_by_RF sử dụng đa thức:')
p=after(p,equation=[sub('SpO','2'),mr(' = −45,060'),sup('R','2'),mr(' + 30,354R + 94,845')])
after(p,text='Kết quả SpO₂ được biểu diễn theo %. Các hệ số phụ thuộc thiết kế quang học và hiệu chuẩn; dùng lại công thức chưa chứng minh độ chính xác của module đang lắp.')

p=find('MPU cung cấp gia tốc')
reset(p,'MPU cung cấp gia tốc và tốc độ góc trên ba trục. Độ lớn gia tốc được tính từ các thành phần aₓ, aᵧ và a_z:')
p=after(p,equation=[mr('a = '),sqrt(sup(sub('a','x'),'2'),mr(' + '),sup(sub('a','y'),'2'),mr(' + '),sup(sub('a','z'),'2'))])
p=after(p,text='Tương tự, độ lớn tốc độ góc được tính từ các thành phần ωₓ, ωᵧ và ω_z:')
p=after(p,equation=[mr('ω = '),sqrt(sup(sub('ω','x'),'2'),mr(' + '),sup(sub('ω','y'),'2'),mr(' + '),sup(sub('ω','z'),'2'))])
after(p,text='Gia tốc được quy đổi theo g, còn tốc độ góc có đơn vị độ/giây. Khi cảm biến đứng yên, độ lớn gia tốc thường gần 1 g do trọng lực; vì vậy giá trị đo không chỉ phản ánh chuyển động tịnh tiến.')

p=find('Trước khi phân tích, cần xác định')
reset(p,'Trước khi phân tích, cần xác định số mẫu duy nhất, thứ tự và khoảng gián đoạn. Tỷ lệ đầy đủ dữ liệu được biểu diễn theo phần trăm:')
p=after(p,equation=[mr('C = '),frac([sub('N','valid')],[sub('N','expected')]),mr(' × 100%')])
after(p,text='Trong đó, N_valid là số cặp mẫu hợp lệ, có chỉ số duy nhất nằm trong phạm vi phiên; N_expected là số cặp mẫu kỳ vọng, hiện bằng 1.500. Tỷ lệ này mô tả mức đầy đủ về số lượng. Đủ mẫu vẫn chưa bảo đảm tín hiệu có ích: sóng phẳng, bão hòa hoặc nhiễu có thể làm chương trình từ chối ước tính.')

p=find('Trong 3.000 ms sau va chạm')
txt=p.text;left,rest=txt.split('|a − 1 g| < 0,20 g và ω < 25 độ/giây')
reset(p,left)
p._p.append(mtag('oMath',mr('|a − 1 g| < 0,20 g')))
p.add_run(' và ')
p._p.append(mtag('oMath',mr('ω < 25°/s')))
p.add_run(rest)

# Replace the explanatory variable names with native inline math as well.
for prefix,replacements in [
 ('Nhịp mạch được ước tính',{'nᵢ':sub('n','i'),'nᵢ₊₁':sub('n','i+1')}),
 ('Trong đó, Fₛ',{'Fₛ':sub('F','s')}),
 ('MPU cung cấp gia tốc',{'aₓ':sub('a','x'),'aᵧ':sub('a','y'),'a_z':sub('a','z')}),
 ('Tương tự, độ lớn tốc độ góc',{'ωₓ':sub('ω','x'),'ωᵧ':sub('ω','y'),'ω_z':sub('ω','z')}),
 ('Trong đó, N_valid',{'N_valid':sub('N','valid'),'N_expected':sub('N','expected')})]:
 p=find(prefix);txt=p.text;p.clear()
 while txt:
  hits=[(txt.find(s),s) for s in replacements if s in txt]
  if not hits:p.add_run(txt);break
  pos,s=min(hits);p.add_run(txt[:pos]);p._p.append(mtag('oMath',deepcopy(replacements[s])));txt=txt[pos+len(s):]

d.save(ROOT/'assembled.docx')
with zipfile.ZipFile(SRC) as original,zipfile.ZipFile(ROOT/'assembled.docx') as edited,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as out:
 for item in original.infolist():out.writestr(deepcopy(item),edited.read(item.filename) if item.filename=='word/document.xml' else original.read(item.filename))
with zipfile.ZipFile(OUT) as z:
 root=E.fromstring(z.read('word/document.xml'))
 assert len(root.findall('.//'+qn('m:oMathPara')))==7
 assert z.testzip() is None
audit={'source':str(SRC),'output':str(OUT),'glossary_entries':len(terms),'display_equations':7,'native_editable_math':True,'scope':'Glossary, formula paragraphs and related symbol explanations only; existing styles, headings, images, cover and other chapter content retained.'}
(ROOT/'verification.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(audit,ensure_ascii=False,indent=2))
