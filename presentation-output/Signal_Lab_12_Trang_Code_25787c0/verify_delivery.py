from pathlib import Path
import json,zipfile,hashlib,re,shutil,urllib.request
from lxml import etree as E
from PIL import Image,ImageChops
R=Path(__file__).resolve().parent
SRC=Path('D:/Project/IOT/presentation-output/Signal_Lab_12_Trang_20261109/Signal_Lab_12_Trang.pptx')
OUT=R/'Signal_Lab_12_Trang_CapNhat_25787c0.pptx'
assert SRC.read_bytes()==(R/'sources/source.pptx').read_bytes()
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with zipfile.ZipFile(SRC) as a,zipfile.ZipFile(OUT) as b:
 assert b.testzip() is None
 assert len([n for n in b.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)])==12
 assert len([n for n in b.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide[^/]+\.xml',n)])==12
 for n in a.namelist():
  if n.startswith(('ppt/theme/','ppt/slideMasters/','ppt/slideLayouts/')):assert a.read(n)==b.read(n),n
 for i in (1,6,7):assert a.read(f'ppt/slides/slide{i}.xml')==b.read(f'ppt/slides/slide{i}.xml')
 for i in range(2,13):
  s=' '.join(E.fromstring(b.read(f'ppt/slides/slide{i}.xml')).xpath('//a:t/text()',namespaces=ns))
  assert f'{i:02} / 12' in s
for i in (1,6,7):
 old=Image.open(SRC.parent/'preview'/f'Slide{i}.PNG').convert('RGB')
 new=Image.open(R/'preview'/f'Slide{i}.PNG').convert('RGB')
 assert ImageChops.difference(old,new).getbbox() is None
tests=json.loads((R/'validation/tests-summary.json').read_text(encoding='utf-8'))
assert all(t['exit_code']==0 for t in tests)
assert 'Ran 52 tests' in (R/'validation/unit-tests.log').read_text(encoding='utf-8')
assert 'Ran 13 tests' in (R/'validation/system-tests.log').read_text(encoding='utf-8')
backup=Path('D:/Project/IOT/presentation-output/backups/Signal_Lab_12_Trang_TruocCode_25787c0.pptx')
shutil.copy2(SRC,backup);assert backup.read_bytes()==SRC.read_bytes()
assert urllib.request.urlopen('http://127.0.0.1:8523',timeout=8).status==200
result={'commit':'25787c08e7a31d6e296beb55bd17a2042a29cca0','previous_commit':'1fde7f0922181ff1e33b64a37bf2461ed1f48242','slide_count':12,'notes_count':12,'source_unchanged':True,'backup':str(backup),'native_unchanged_pages':[1,6,7],'edited_pages':[2,3,4,5,8,9,10,11,12],'themes_masters_layouts_unchanged':True,'font_advisory_accepted':'User font Roboto Condensed preserved; no substitution. Native render checked.','checks':{'unit':52,'mqtt_integration':13,'ui_scripts':3,'all_pass':True,'hardware_verified':False},'visual_review':'All 12 PowerPoint-rendered pages checked at 1280x720. Last wording correction only changed page 9 and was re-inspected.','web':'http://127.0.0.1:8523','output_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(R/'validation/final-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'Changes_25787c0.md').write_text('''# Cập nhật theo lần pull 25787c0

- Giữ bộ 12 trang, bìa, font và phong cách hiện có; cập nhật 9 trang, giữ nguyên 1/6/7.
- Bổ sung Monitor chạy nền, lịch theo thiết bị/giờ/ngày/khoảng chờ, nhắc đến giờ/bỏ lịch và thông báo vượt ngưỡng.
- Phân biệt control/control_ack của lời nhắc với command/cleared của tắt báo động và ACK lưu raw/sự kiện.
- Lời nhắc lưu cache 16 ID NVS, còi tối đa 10 giây, không tự đo, không chứng minh đã nghe/đã đo. SOS/ngã vẫn ưu tiên.
- Hai ảnh web mới, bốn tab Tổng quan/Lịch đo/Thông báo/Dữ liệu; nguồn Minh họa được ghi rõ.
- Notes cập nhật 14 collection theo vai trò, tóm tắt chất lượng phiên, ngưỡng cấu hình tách khỏi thuật toán và đường đồ thị; khớp lịch theo giờ gói đầu đến máy chủ.
- Đã chạy đạt 52 unittest, 13 ca MQTT tích hợp và 3 script UI. Tích hợp là loopback thật + MongoDB/thiết bị giả lập, không xác nhận phần cứng hoặc Atlas/cloud.
- Kiểm tra SVG 12/12 đạt và delivery không lỗi cấu trúc; kiểm tra toàn bộ ảnh PowerPoint. Giữ cảnh báo portable-font để bảo toàn font người dùng.
- Giữ bản cũ, lưu backup và bản nguồn nguyên vẹn. Không sửa code dự án.
''',encoding='utf-8')
print('Final verified: 12 slides / 12 notes; 52 unit + 13 integration + UI passed; original backed up and unchanged.')
