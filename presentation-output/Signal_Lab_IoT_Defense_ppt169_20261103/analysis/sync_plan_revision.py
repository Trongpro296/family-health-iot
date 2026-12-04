from pathlib import Path
import re, json

project=Path(__file__).resolve().parents[1]
outline=(project/'Slide_Outline.md').read_text(encoding='utf-8')
blocks=re.split(r'^## (\d{2}) — ',outline,flags=re.M)
mapping={f'E{i:02}':set() for i in range(1,23)}
durations=[];titles=[]
for i in range(1,len(blocks),2):
    number=int(blocks[i]);body=blocks[i+1]
    titles.append((number,body.splitlines()[0]))
    for line in body.splitlines():
        if line.startswith('- **Nguồn:**'):
            def expand(m):
                return ' '.join(f'E{v:02}' for v in range(int(m[1]),int(m[2])+1))
            expanded=re.sub(r'E(\d{2})[–-]E(\d{2})',expand,line)
            for eid in re.findall(r'E\d{2}',expanded):
                assert eid in mapping,eid
                mapping[eid].add(number)
        if line.startswith('- **Thời gian:**'):
            durations.append(int(re.search(r':\*\* (\d+)',line)[1]))
assert [n for n,_ in titles]==list(range(1,19)),titles
assert len(durations)==18 and sum(durations)==805,durations
assert [t for _,t in titles][10:14]==[
    'Giữ dữ liệu gốc để phân tích và đối chiếu',
    'Tái dựng và kiểm tra chất lượng phiên',
    'Ước tính nhịp mạch',
    'SpO₂ thử nghiệm và nhiệt độ bề mặt']

path=project/'Source_Evidence.md';text=path.read_text(encoding='utf-8')
rows=[]
for line in text.splitlines():
    match=re.match(r'^\| (E\d{2}) \|',line)
    if match:
        cells=line.split('|');eid=match[1]
        claim=re.sub(r';\s*slide\s+[\d,–\- ]+$','',cells[2].strip())
        claim+='; slide '+', '.join(map(str,sorted(mapping[eid])))
        cells[2]=' '+claim+' '
        line='|'.join(cells)
        if eid=='E21':
            line=line.replace('Dùng nhãn “kế hoạch demo”',
                'Slide 16 dùng “Quy trình kiểm chứng toàn tuyến”, walkthrough40s; ưu tiên ảnh/log cùng phiên thật, chưa live demo')
    rows.append(line)
text='\n'.join(rows)+'\n'
revision='''
## Đồng bộ theo phê duyệt kế hoạch ngày 03/11/2026

- Slide cũ 14 → slide mới 11: giữ dữ liệu gốc và hai nhánh xử lý.
- Slide cũ 11 → slide mới 12: tái dựng và kiểm tra chất lượng phiên.
- Slide cũ 12 → slide mới 13: ước tính nhịp mạch.
- Slide cũ 13 → slide mới 14: SpO₂ thử nghiệm và nhiệt độ bề mặt.
- Các bảng slide của E01–E22 được tái tạo từ dòng Nguồn trong outline mới, gồm phần mở đầu có ảnh sản phẩm. Mã E, đường dẫn code, số dòng và trạng thái bằng chứng không đổi theo việc đánh số slide.
- ACK được trình bày ở phần kỹ thuật, không còn là hook bìa. Cổng chất lượng và giới hạn thiết yếu vẫn trên slide; tên phiên bản, tham số dài và hệ số chi tiết chuyển notes/phụ lục.
- Không có phép thử mới trong lần sửa tài liệu này; log kiểm thử giữ nguyên lần phân tích đã ghi nhận. Chưa có ảnh/log cùng phiên thật để nâng trạng thái slide 16 thành demo đã kiểm chứng.
'''
if '## Đồng bộ theo phê duyệt kế hoạch' not in text:text+='\n'+revision.lstrip()
path.write_text(text,encoding='utf-8')

plan=(project/'Plan_Review.md').read_text(encoding='utf-8')
table={int(m[1]):int(m[2]) for m in re.finditer(r'^\| (\d+) \| [^\n|]+ \| (\d+) \|$',plan,re.M)}
assert table==dict(zip(range(1,19),durations)),(table,durations)
assert 'Mỗi phiên chỉ xóa sau đủ ACK' not in plan+outline
assert '## 16 — Quy trình kiểm chứng toàn tuyến' in outline
assert outline.count('Thu thập, lưu trữ và phân tích tín hiệu theo phiên')==1
for name in ['Plan_Review.md','Slide_Outline.md','Source_Evidence.md','Missing_Assets.md']:
    s=(project/name).read_text(encoding='utf-8')
    for link in re.findall(r'\]\(([^)]+)\)',s):
        if not re.match(r'https?://|#',link):assert (project/link.split('#')[0]).exists(),(name,link)

check_path=project/'analysis/planning-check.json'
check=json.loads(check_path.read_text(encoding='utf-8'))
check.update({'stage1':'confirmed_in_user_chat',
    'content_plan':'approved_with_six_adjustments',
    'confirmation_surface':'chat',
    'stage2':'not_marked_complete_by_document_revision',
    'slide_draft_count':18,'duration_seconds':805,
    'revision_date':'2026-11-03',
    'slide_renumbering':{'14':11,'11':12,'12':13,'13':14},
    'slide16':'walkthrough_40s_no_live_demo',
    'source_slide_mapping':{k:sorted(v) for k,v in mapping.items()}})
check_path.write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 18 slides, 805 seconds; titles/timings agree; E01-E22 slide references regenerated; local links valid.')
print('11-14:',[t for _,t in titles][10:14])
