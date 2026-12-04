from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import re,json,hashlib
P=Path(__file__).resolve().parents[1];f=P/'Signal_Lab_IoT_Defense.pptx'
N={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
with ZipFile(f) as z:
 names=z.namelist(); slides=sorted([n for n in names if re.fullmatch(r'ppt/slides/slide\d+.xml',n)],key=lambda n:int(re.search(r'(\d+)\.xml',n).group(1)))
 stats=[]
 for n in slides:
  r=E.fromstring(z.read(n));stats.append({'page':int(re.search(r'(\d+)\.xml',n).group(1)),'text_frames':len(r.findall('.//p:sp/p:txBody',N)),'pictures':len(r.findall('.//p:pic',N)),'shapes':len(r.findall('.//p:sp',N)),'notes_present':f'ppt/notesSlides/notesSlide{len(stats)+1}.xml' in names})
 assert len(slides)==18 and all(s['notes_present'] for s in stats)
 assert all(s['text_frames']>=8 for s in stats)
 assert sum(s['pictures'] for s in stats)==2
 for n in [x for x in names if x.startswith('ppt/theme/theme') and x.endswith('.xml')]:
  root=E.fromstring(z.read(n))
  assert root.find('.//a:majorFont/a:font[@script="Viet"]',N).get('typeface')=='Arial Narrow'
 assert z.testzip() is None
 result={'file':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'slide_count':18,'notes_count':18,'text_frames':sum(s['text_frames'] for s in stats),'native_shapes':sum(s['shapes'] for s in stats),'pictures':sum(s['pictures'] for s in stats),'editable_text_every_slide':True,'viet_theme_verified':True,'pages':stats}
(P/'validation/final-package-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='pages'}))
