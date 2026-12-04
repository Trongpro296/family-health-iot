from pathlib import Path
import pypdfium2 as p
from PIL import Image,ImageDraw
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
r=Path(__file__).resolve().parent;d=p.PdfDocument(str(r/'qa.pdf'))
(r/'render').mkdir(exist_ok=True)
pages=[]
for i,page in enumerate(d):
 im=page.render(scale=1.65).to_pil();im.save(r/'render'/f'page-{i+1}.png')
 txt=page.get_textpage().get_text_range()
 pages.append({'page':i+1,'characters':len(txt),'text':txt})
 print(i+1,len(txt),txt[:85].replace('\r\n',' | '))
for s in range(0,len(d),6):
 sheet=Image.new('RGB',(1260,1860),'#ddd');dr=ImageDraw.Draw(sheet)
 for j in range(s,min(s+6,len(d))):
  im=Image.open(r/'render'/f'page-{j+1}.png');im.thumbnail((610,575));x=(j-s)%2*630;y=(j-s)//2*620
  sheet.paste(im,(x+(630-im.width)//2,y+25));dr.text((x+12,y+8),f'PAGE {j+1}',fill='black')
 sheet.save(r/'render'/f'contact-{s//6+1}.jpg')
(r/'pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
