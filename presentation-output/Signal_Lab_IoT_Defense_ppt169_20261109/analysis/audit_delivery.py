from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from pypdf import PdfReader
from PIL import Image,ImageChops,ImageDraw
import re,json,hashlib
P=Path(__file__).resolve().parents[1];old=P.parent/'Signal_Lab_IoT_Defense_ppt169_20261103'
pdf=P/'Signal_Lab_IoT_Defense_CapNhat_09-11-2026.pdf'
reader=PdfReader(pdf);assert len(reader.pages)==22
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
with ZipFile(P/'Signal_Lab_IoT_Defense.pptx') as z:
 slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+.xml',n)]
 notes=[n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+.xml',n)]
 assert len(slides)==len(notes)==22 and z.testzip() is None
 roots=[E.fromstring(z.read(n)) for n in slides]
 texts=sum(len(r.findall('.//p:sp/p:txBody',ns)) for r in roots)
 for part in [n for n in z.namelist() if n.startswith('ppt/theme/theme') and n.endswith('.xml')]:
  theme=E.fromstring(z.read(part));assert theme.find('.//a:majorFont/a:font[@script="Viet"]',ns).get('typeface')=='Arial Narrow'
# Compare cover source exactly except the total count; fonts, positions and all other text stay equal.
parser=E.XMLParser(remove_blank_text=True)
before=E.fromstring((old/'svg_output/01_cover.svg').read_bytes(),parser)
after=E.fromstring((P/'svg_output/01_cover.svg').read_bytes(),parser)
for node in before.iter():
 if node.text:node.text=node.text.replace('01 / 18','01 / 22')
cover_equal=E.tostring(before,method='c14n')==E.tostring(after,method='c14n')
assert cover_equal,'Cover changed beyond total page count'
font_sets=[]
for page in reader.pages:
 fonts=page['/Resources'].get('/Font',{})
 font_sets+= [str(v.get_object().get('/BaseFont','')) for v in fonts.values()]
assert not any('Times' in f for f in font_sets)
text='\n'.join(p.extract_text() or '' for p in reader.pages)
assert '33 / 33' in text and '120' in text
assert len(re.findall(r'^# \d{2}_',(P/'notes/total.md').read_text(encoding='utf-8'),re.M))==22
record={'date':'2026-11-09','commit':'1fde7f0922181ff1e33b64a37bf2461ed1f48242','pdf_pages':22,'pptx_pages':22,'notes':22,'editable_text_frames':texts,'cover_equal_except_page_total':cover_equal,'fonts':sorted(set(font_sets)),'no_times_font_in_pdf':True,'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()}
(P/'validation/final-delivery-audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=True))
files=sorted((P/'pdf-render').glob('page-*.png'))
if len(files)==22:
 for batch in range(4):
  c=Image.new('RGB',(1600,1410),'#E8E8E8');d=ImageDraw.Draw(c)
  for j,f in enumerate(files[batch*6:batch*6+6]):
   x=j%2*800;y=j//2*470;im=Image.open(f).convert('RGB');im.thumbnail((800,450));c.paste(im,(x,y));d.text((x+8,y+452),f.stem,fill='black')
  c.save(P/f'preview/PDF_Contact_{batch+1}.png')
 print('Created four final PDF contact sheets.')
