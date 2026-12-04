from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
import json
P=Path(__file__).resolve().parent
order=[p['source_slide'] for p in json.loads((P/'page_plan.json').read_text())['pages']]
records=[]
for n,src in enumerate(order,1):
 a=Image.open(P/'preview-source'/f'Slide{src}.PNG').convert('RGB')
 b=Image.open(P/'preview'/f'Slide{n}.PNG').convert('RGB')
 assert a.size==b.size==(1280,720)
 for im in (a,b):
  d=ImageDraw.Draw(im)
  d.rectangle((48,40,98,94),fill='white')
  d.rectangle((1160,675,1250,710),fill='white')
 diff=ImageChops.difference(a,b)
 pixels=sum(1 for p in diff.getdata() if p!=(0,0,0))
 records.append({'output':n,'source':src,'changed_pixels_outside_numbering':pixels})
assert all(x['changed_pixels_outside_numbering']==0 for x in records),records
(P/'validation/render-preservation.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
for batch in range(4):
 c=Image.new('RGB',(1280,1140),'#e8e8e8');d=ImageDraw.Draw(c)
 for j,n in enumerate(range(batch*6+1,min(batch*6+7,22))):
  x=j%2*640;y=j//2*380;im=Image.open(P/'preview'/f'Slide{n}.PNG').convert('RGB');im.thumbnail((640,360));c.paste(im,(x,y));d.text((x+8,y+362),f'{n:02} / 21',fill='black')
 c.save(P/'preview'/f'Contact_{batch+1}.png')
print('All 21 slides: 0 changed pixels outside number labels, compared against mapped source slides.')
