from pathlib import Path
from lxml import etree as E
import json,re,hashlib

P=Path(__file__).resolve().parent
order=[1,2,3,5,15,16,17,18,20,4,6,7,8,9,10,11,12,13,14,19,21]
assert sorted(order)==list(range(1,22))
# The user approved this exact roster and the second presenter taking conclusion.
(P/'page_plan.json').write_text(json.dumps({'schema':'ppt-master.roundtrip-page-plan.v1','pages':[{'source_slide':i} for i in order]},indent=2),encoding='utf-8')
ns={'s':'http://www.w3.org/2000/svg'}
changes=[]
for new,src in enumerate(order,1):
 f=P/'authoring-svg-flat'/f'slide_{src:02}.svg'
 root=E.fromstring(f.read_bytes());changes_here=[]
 for t in root.findall('.//s:text',ns):
  text=''.join(t.itertext()).strip()
  if re.fullmatch(r'\d{1,2}\s*/\s*\d{1,2}',text):
   assert not len(t),'Unexpected nested page number; preserve source runs'
   t.text=f'{new:02} / 21';changes_here.append({'before':text,'after':t.text,'type':'footer'})
  elif re.fullmatch(r'\d{2}',text) and float(t.get('x','999'))<100 and float(t.get('y','999'))<110:
   assert not len(t),'Unexpected nested badge number'
   if text!=f'{new:02}':t.text=f'{new:02}';changes_here.append({'before':text,'after':t.text,'type':'badge'})
 if changes_here:f.write_bytes(E.tostring(root,encoding='utf-8'))
 changes.append({'output':new,'source':src,'presenter':1 if new<=9 else 2,'changes':changes_here})
(P/'validation/numbering-changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
print('Applied approved 21-page order; only number labels edited. Presenter 1:1–9; presenter 2:10–21.')
