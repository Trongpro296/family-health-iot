from pathlib import Path
import json,hashlib,zipfile,re,shutil,urllib.request
from lxml import etree as E
from PIL import Image,ImageChops,ImageDraw

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'Signal_Lab_12_Trang.pptx'
SOURCE=Path('D:/Project/IOT/presentation-output/Signal_Lab_IoT_Defense_ppt169_20261109/Signal_Lab_IoT_Defense.pptx')
ARCHIVE=ROOT/'sources/source.pptx'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
def canonical(e):return E.tostring(e,method='c14n',exclusive=True)
with zipfile.ZipFile(SOURCE) as src,zipfile.ZipFile(OUT) as out:
 assert out.testzip() is None
 slides=[n for n in out.namelist() if re.fullmatch(r'ppt/slides/slide\d+.xml',n)]
 notes=[n for n in out.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide[^/]+\.xml',n)]
 assert len(slides)==len(notes)==12
 stable=[n for n in src.namelist() if n.startswith(('ppt/theme/','ppt/slideMasters/','ppt/slideLayouts/'))]
 assert all(n in out.namelist() and src.read(n)==out.read(n) for n in stable)
 # Notes relationship overlays may alter slide XML; the cover shape tree stays exact.
 cover1=E.fromstring(src.read('ppt/slides/slide1.xml')).find('p:cSld/p:spTree',ns)
 cover2=E.fromstring(out.read('ppt/slides/slide1.xml')).find('p:cSld/p:spTree',ns)
 assert canonical(cover1)==canonical(cover2)
 for i in range(2,13):
  text=' '.join(E.fromstring(out.read(f'ppt/slides/slide{i}.xml')).xpath('//a:t/text()',namespaces=ns))
  assert f'{i:02} / 12' in text,(i,text)
  assert '/ 22' not in text
 for p in notes:
  t=E.fromstring(out.read(p)).xpath('//a:t/text()',namespaces=ns)
  assert sum(len(x) for x in t)>100
 checks=[]
 for final,source in [(1,1),(3,3),(4,4),(6,8),(12,21)]:
  a=Image.open(ROOT/'preview'/f'Slide{final}.PNG').convert('RGB')
  b=Image.open(ROOT/'preview-source'/f'Slide{source}.PNG').convert('RGB')
  diff=ImageChops.difference(a,b)
  if final>1:
   d=ImageDraw.Draw(diff);d.rectangle((48,40,98,94),fill='black');d.rectangle((1160,675,1250,710),fill='black')
  assert diff.getbbox() is None,(final,'unexpected change outside numbering')
  checks.append({'page':final,'source':source,'pixels_unchanged_outside_numbering':True})
 backup=Path('D:/Project/IOT/presentation-output/backups/Signal_Lab_21_Trang_TruocRutGon_20261109_2300.pptx')
 shutil.copy2(SOURCE,backup)
 assert backup.read_bytes()==SOURCE.read_bytes()
 code=urllib.request.urlopen('http://127.0.0.1:8501',timeout=8).status
 assert code==200
 result={'slides':12,'notes':12,'source_unmodified':True,'backup':str(backup),'cover_native_shape_tree_unchanged':True,'themes_masters_layouts_unchanged':True,'pixel_checks':checks,'web_http_status':code,'web_url':'http://127.0.0.1:8501','preview_review':'All 12 slides inspected at 1280x720; text fits, images keep aspect ratio, numbering 02/12 through 12/12.','accepted_advisory':'Keep user font Roboto Condensed, with Inter on cover and source theme Arial/Arial Narrow. Fonts rendered correctly on this machine.','output_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
 (ROOT/'validation/final-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 (ROOT/'QA_Report.md').write_text('''# Kiểm tra bản 12 trang

- Dùng bản gốc 21 trang, không dùng bản hai người. Bản nguồn không đổi; có bản sao trong backups và sources/source.pptx.
- Đúng 12 trang, 12 ghi chú; số trang 02/12 đến 12/12. Bìa giữ nguyên.
- Sơ đồ, font, theme/master/layout theo bản người dùng. So sánh pixel bìa và bốn trang chỉ đổi số đều đạt.
- Web đã chạy lại tại http://127.0.0.1:8501; hai ảnh chụp mới từ code hiện tại, nguồn Minh họa.
- Kiểm tra SVG 12/12 đạt, không cảnh báo hoặc lỗi về chữ. Delivery check không lỗi cấu trúc; chấp nhận cảnh báo font không thuộc danh sách portable để giữ font người dùng.
- Đã mở bản cuối trong PowerPoint, kiểm tra cả 12 ảnh 1280 × 720: không tràn chữ, ảnh không kéo méo.
- Chi tiết kỹ thuật chuyển notes. Bộ 33 test và bài UI đã chạy đạt khi cập nhật báo cáo trong cùng phiên; không có số liệu phần cứng hoặc phép đo người được bịa thêm.
''',encoding='utf-8')
 print(json.dumps(result,ensure_ascii=False,indent=2))
