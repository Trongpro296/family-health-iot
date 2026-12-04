from pathlib import Path
import zipfile
from lxml import etree as E
from copy import deepcopy
r=Path(__file__).resolve().parent
src=Path('D:/Project/IOT/BTL-IoT-11-bo-sung-trich-dan.docx')
with zipfile.ZipFile(src) as z,zipfile.ZipFile(r/'qa-no-update.docx','w',zipfile.ZIP_DEFLATED) as out:
 for item in z.infolist():
  b=z.read(item.filename)
  if item.filename=='word/settings.xml':
   xml=E.fromstring(b);ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
   u=xml.find(ns+'updateFields')
   if u is not None:u.set(ns+'val','false')
   b=E.tostring(xml,encoding='utf-8',xml_declaration=True,standalone=True)
  out.writestr(deepcopy(item),b)
