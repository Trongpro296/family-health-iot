from pathlib import Path
from lxml import etree as E
import zipfile,posixpath,re

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'Signal_Lab_12_Trang_Code_25787c0/Signal_Lab_12_Trang_CapNhat_25787c0.pptx'
OUT=ROOT/'Speaker_Notes_12_Trang.md'
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/package/2006/relationships'}
chunks=['# Ghi chú thuyết trình Signal Lab','Bộ 12 slide cập nhật theo code `25787c0`.']
with zipfile.ZipFile(SOURCE) as z:
 for i in range(1,13):
  slide=f'ppt/slides/slide{i}.xml'
  tree=E.fromstring(z.read(slide))
  texts=tree.xpath('//a:t/text()',namespaces=NS)
  title='Bìa' if i==1 else next(t for t in texts if not re.fullmatch(r'\d+',t.strip()))
  rel=E.fromstring(z.read(f'ppt/slides/_rels/slide{i}.xml.rels'))
  notes=[x for x in rel if x.get('Type','').endswith('/notesSlide')]
  assert len(notes)==1
  target=posixpath.normpath(posixpath.join('ppt/slides',notes[0].get('Target')))
  note=E.fromstring(z.read(target))
  paragraphs=[]
  for shape in note.findall('.//p:sp',NS):
   ph=shape.find('p:nvSpPr/p:nvPr/p:ph',NS)
   if ph is not None and ph.get('type') in ('sldNum','hdr','ftr','dt','sldImg'):continue
   for p in shape.findall('p:txBody/a:p',NS):
    text=''.join(p.xpath('.//a:t/text()',namespaces=NS)).strip()
    if text:paragraphs.append(text)
  assert sum(map(len,paragraphs))>100,(i,paragraphs)
  chunks+= [f'## Slide {i:02} — {title}','\n\n'.join(paragraphs)]
OUT.write_text('\n\n'.join(chunks)+'\n',encoding='utf-8')
assert OUT.read_text(encoding='utf-8').count('## Slide ')==12
print(f'Exported 12 complete notes sections: {OUT}')
