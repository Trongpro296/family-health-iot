from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import re,json,hashlib
P=Path(__file__).resolve().parent
order=[p['source_slide'] for p in json.loads((P/'page_plan.json').read_text())['pages']]
output=max((P/'exports').glob('*.pptx'),key=lambda f:f.stat().st_mtime)
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
def shapes(z,idx):
 root=E.fromstring(z.read(f'ppt/slides/slide{idx}.xml'))
 return {s.find('p:nvSpPr/p:cNvPr',ns).get('id'):s for s in root.findall('.//p:sp',ns)}
def is_number(s):
 t=''.join(s.findall('.//a:t',ns)[i].text or '' for i in range(len(s.findall('.//a:t',ns))))
 return re.fullmatch(r'\d{2}(?:\s*/\s*\d{2})?',t.strip()) is not None
record=[]
with ZipFile(P/'sources/source.pptx') as src,ZipFile(output) as dst:
 for new,old in enumerate(order,1):
  before=shapes(src,old);after=shapes(dst,new)
  assert set(before)==set(after),(new,'shape ids changed')
  kept=0
  for sid,s in before.items():
   if is_number(s):continue
   assert E.tostring(s,method='c14n',exclusive=True)==E.tostring(after[sid],method='c14n',exclusive=True),(new,old,sid,'native content/font changed')
   kept+=1
  assert src.read('ppt/slides/slide1.xml')==dst.read('ppt/slides/slide1.xml') if new==1 else True
  record.append({'output':new,'source':old,'unchanged_native_text_shapes':kept})
 for part in [n for n in src.namelist() if re.fullmatch(r'ppt/(?:theme|slideMasters|slideLayouts)/.*\.xml',n)]:
  assert src.read(part)==dst.read(part),(part,'theme/master/layout changed')
 source_notes=[n for n in src.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+.xml',n)]
 target_notes=[n for n in dst.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+.xml',n)]
 report={'pages':len(order),'person1':'1–9','person2':'10–21','source_notes_parts':len(source_notes),'target_notes_parts':len(target_notes),'body_shapes_and_fonts_preserved':True,'cover_identical':True,'themes_masters_layouts_identical':True,'slides':record}
 (P/'validation/native-preservation-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:v for k,v in report.items() if k!='slides'},ensure_ascii=True))
final=P/'Signal_Lab_2_Nguoi.pptx';final.write_bytes(output.read_bytes())
print('Final PPTX:',final)
