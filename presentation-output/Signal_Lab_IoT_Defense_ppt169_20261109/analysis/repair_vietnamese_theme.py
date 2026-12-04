"""Repair Office supplemental Vietnamese theme mapping after native SVG export.

All page content still originates in svg_output. This patch only aligns the
theme's Viet script with its already locked Latin title/body faces. The bundled
exporter patches latin/ea/cs but leaves the stock Viet supplemental entry.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
import json,hashlib
P=Path(__file__).resolve().parents[1]
src=max((P/'exports').glob('*.pptx'),key=lambda f:f.stat().st_mtime)
dst=P/'Signal_Lab_IoT_Defense.pptx'
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
changes=[]
with ZipFile(src) as zin, ZipFile(dst,'w',ZIP_DEFLATED) as zout:
 for info in zin.infolist():
  data=zin.read(info.filename)
  if info.filename.startswith('ppt/theme/') and info.filename.endswith('.xml'):
   root=E.fromstring(data)
   for slot in ('majorFont','minorFont'):
    coll=root.find(f'.//a:fontScheme/a:{slot}',ns)
    if coll is None:continue
    face=coll.find('a:latin',ns).get('typeface')
    for el in coll.findall('a:font',ns):
     if el.get('script')=='Viet':
      before=el.get('typeface');el.set('typeface',face)
      changes.append({'part':info.filename,'slot':slot,'before':before,'after':face})
   data=E.tostring(root,encoding='utf-8',xml_declaration=True)
  zout.writestr(info,data)
with ZipFile(src) as a,ZipFile(dst) as b:
 changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
 assert all(n.startswith('ppt/theme/') for n in changed),changed
 assert b.testzip() is None
record={'input':str(src),'output':str(dst),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'changes':changes,'changed_parts':changed,'all_slide_content_preserved':True}
(P/'validation/vietnamese-font-repair.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=True))
