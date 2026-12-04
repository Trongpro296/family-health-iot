from pathlib import Path
from copy import deepcopy
import zipfile,json,hashlib,sys
from lxml import etree as E

sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent
SRC=Path('C:/Users/Admin/Desktop/BTL-IoT-11.docx')
OUT=Path('D:/Project/IOT/BTL-IoT-11-bo-sung-trich-dan.docx')
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
W='{'+NS['w']+'}'
with zipfile.ZipFile(SRC) as z:
 root=E.fromstring(z.read('word/document.xml'))
 body=root.find('w:body',NS);ps=body.findall('w:p',NS)
 def txt(p):return ''.join(p.xpath('.//w:t/text()',namespaces=NS))
 start=next(i for i,p in enumerate(ps) if txt(p).strip()=='GIỚI THIỆU ĐỀ TÀI')
 end=max(i for i,p in enumerate(ps) if txt(p).strip()=='TÀI LIỆU THAM KHẢO')
 chapter=ps[start:end]
 changes=[]
 def edit(p,needle,new):
  text=txt(p);assert text.count(needle)==1,(needle,text)
  a=text.index(needle);b=a+len(needle);pos=0;replacement_done=False
  for node in p.findall('.//w:t',NS):
   original=node.text or '';lo,hi=pos,pos+len(original);pos=hi
   if hi<=a or lo>=b:continue
   left=original[:max(0,a-lo)] if lo<a else ''
   right=original[max(0,b-lo):] if hi>b else ''
   node.text=left+(new if not replacement_done else '')+right
   replacement_done=True
   if node.text.startswith(' ') or node.text.endswith(' '):node.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
  changes.append({'paragraph':ps.index(p),'old':needle,'new':new})
 def target(prefix,needle,new):
  matches=[p for p in chapter if txt(p).startswith(prefix)]
  assert len(matches)==1,(prefix,len(matches))
  edit(matches[0],needle,new)
 # Cite only external theory and documented platform behavior, not project test results.
 target('Theo tài liệu MAX30102','Analog Devices','Analog Devices [1]')
 target('Trong mã hiện tại, AC','MAX30102_by_RF sử dụng đa thức','MAX30102_by_RF [7] sử dụng đa thức')
 target('GY-906 là module','Theo tài liệu Melexis','Theo tài liệu Melexis [2]')
 target('Đặc tả MQTT 3.1.1','Đặc tả MQTT 3.1.1','Đặc tả MQTT 3.1.1 [4]')
 target('MongoDB lưu dữ liệu','Theo tài liệu MongoDB','Theo tài liệu MongoDB [5]')
 target('NVS tổ chức dữ liệu','theo tài liệu Espressif','theo tài liệu Preferences của Espressif [3]')
 target('Streamlit hỗ trợ','Streamlit hỗ trợ','Streamlit [6] hỗ trợ')
 target('Firmware chính phối hợp','Arduino-ESP32,','Arduino-ESP32 [3],')
 target('raw_inbox được ghi với','Theo tài liệu MongoDB','Theo tài liệu MongoDB [5]')
 # The existing fifth reference must cover both MongoDB concepts cited in the text.
 refs=[p for p in ps[end+1:] if txt(p).strip()]
 assert len(refs)==7
 assert 'MongoDB' in txt(refs[4]) and 'Time Series' in txt(refs[4])
 edit(refs[4],'Time Series Collections - MongoDB Manual.','MongoDB Manual: Time Series Collections và Write Concern.')
 # Retain numbering and font; append the existing write-concern hyperlink to its bibliography entry.
 rel=E.fromstring(z.read('word/_rels/document.xml.rels'))
 rid=next(e.get('Id') for e in rel if e.get('Target')=='https://www.mongodb.com/docs/manual/reference/write-concern/')
 p=refs[4];run=E.SubElement(p,W+'r');tx=E.SubElement(run,W+'t');tx.text=' ';tx.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 h=E.SubElement(p,W+'hyperlink');h.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id',rid)
 run=E.SubElement(h,W+'r')
 template=p.find('w:r/w:rPr',NS)
 if template is not None:run.append(deepcopy(template))
 E.SubElement(run,W+'t').text='https://www.mongodb.com/docs/manual/reference/write-concern/'
 settings=E.fromstring(z.read('word/settings.xml'));u=settings.find('w:updateFields',NS)
 if u is None:u=E.SubElement(settings,W+'updateFields')
 u.set(W+'val','true')
 with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as out:
  for item in z.infolist():
   if item.filename=='word/document.xml':data=E.tostring(root,encoding='utf-8',xml_declaration=True,standalone=True)
   elif item.filename=='word/settings.xml':data=E.tostring(settings,encoding='utf-8',xml_declaration=True,standalone=True)
   else:data=z.read(item.filename)
   out.writestr(deepcopy(item),data)
 with zipfile.ZipFile(OUT) as out:
  assert out.testzip() is None
  for item in z.namelist():
   if item not in ['word/document.xml','word/settings.xml']:assert out.read(item)==z.read(item),item
 assert len(root.findall('.//m:oMathPara',NS))==7
 for i in range(1,8):assert f'[{i}]' in '\n'.join(txt(p) for p in chapter)
audit={'source':str(SRC),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'output':str(OUT),'citations_inserted':9,'source_numbers':[1,2,3,4,5,6,7],'changes':changes,'all_other_parts_preserved':True}
(R/'verification.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(audit,ensure_ascii=False,indent=2))
