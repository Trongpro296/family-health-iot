from pathlib import Path
from PIL import Image,ImageDraw
import re,json,html
P=Path(__file__).resolve().parents[1]
notes=(P/'notes/total.md').read_text(encoding='utf-8')
outline=(P/'Slide_Outline.md').read_text(encoding='utf-8')
blocks=re.findall(r'^# (\d{2})_(.*?)\n(.*?)(?=^# |\Z)',notes,re.M|re.S)
sources=re.findall(r'## (\d{2}) — (.*?)\n(.*?)(?=\n## |\Z)',outline,re.S)
source_map={i:(title,re.search(r'\*\*Nguồn:\*\* (.*)',b).group(1),re.search(r'\*\*Thời gian:\*\* (.*)',b).group(1)) for i,title,b in sources if int(i)<=18}
out=['# Signal Lab — Lời thuyết trình và ghi chú phản biện\n\n18 slide; phân bổ mục tiêu 13 phút 25 giây. Cần luyện nói để xác nhận thời lượng thực tế. Phần lời nói đã được nhúng vào từng slide PPTX. Các phần tra cứu cuối tài liệu không tính trong phần nói chính.\n']
for idx,slug,body in blocks:
 title,source,seconds=source_map[idx]
 out.append(f'\n## Slide {idx} — {title}\n\nPhân bổ: {seconds}\n\n{body.strip().rstrip("-").strip()}\n\nNguồn đối chiếu: {source}\n')
out.append('''
## Tra cứu kỹ thuật khi phản biện

Các chi tiết sau phục vụ hỏi đáp, không cần đọc toàn bộ trong phần nói chính. Đối chiếu với `Source_Evidence.md` tại commit 2d28146.

- Slide 7: một phiên raw trong RAM có kích thước struct 12.632 byte theo khai báo; số phiên giữ tối đa 8. Chưa ACK thì chưa ghi đè. CRC kiểm tra tính toàn vẹn tệp theo thiết kế, chưa thay thử lỗi nguồn thật.
- Slide 8: payload dùng `batch_index` từ 1 đến 30, `batch_total`, `sample_start_index`, `sample_count`, `sample_rate_hz`, `device_id`, `session_id`, `red`, `ir`; không gọi trường wire là `batch_id`. `batch_id` ở đường đọc là định danh chuẩn hóa của gói lưu. ACK cũng đối chiếu batch và số mẫu.
- Slide 9: identity đầu vào là device, session, batch; digest tính trên nội dung chuẩn hóa, không tính thời điểm gửi lại. Retry 2 giây, chờ tối đa 30 giây/gói, ngân sách lượt upload/replay 300 giây. `w=1,j=True` không phải majority. Sau reset có thể gửi lại toàn phiên vì bitmap ACK chưa được lưu bền vững.
- Slide 10: TTL mặc định 7 ngày, dọn bất đồng bộ. Collection gồm `raw_inbox`, `raw_timeseries`, `processed_timeseries`, `processed_registry`, `quarantine`. Mô hình hiện tại dành cho một Collector.
- Slide 11: `lab-preprocess-v1` gồm đánh dấu IQR, rolling 5, delta theo segment và Min–Max; không xóa dữ liệu gốc. Nhiệt độ resample 1 giây và chỉ nội suy một khoảng trống nội bộ đơn lẻ theo code. `ppg-research-v1` phân tích trực tiếp raw khi xem, không dùng Min–Max để tính AC/DC và không tự ghi ước tính vào database.
- Slide 12–13: nhánh ước tính cần ít nhất 8 giây liên tục, dữ liệu hữu hạn, không bão hòa/phẳng; xét plateau kéo dài 0,2 giây. Butterworth bậc 3, 0,5–5 Hz, `sosfiltfilt`, bỏ biên 0,75 giây mỗi phía. Dò đỉnh hai cực tính; ít nhất 5 đỉnh; đối chiếu nhịp đỉnh và tự tương quan với chênh lệch không quá `max(5, 0.1 × BPM)` và CV khoảng nhịp không quá 0,25.
- Slide 14: AC là RMS của phần lọc; DC là trung bình raw. `R=(ACred/DCred)/(ACir/DCir)`; `SpO₂=-45.060R²+30.354R+94.845`. Gate hiện có gồm BPM hợp lệ, tương quan RED/IR ≥0,8, `0.02<R<1.84`, kết quả trong `(0,100]`. Không ép về 95–100%. Hệ số chưa được hiệu chuẩn cho cụm quang học và module thực.
- Slide 14: nhiệt độ trung vị lấy từ các lần đọc phân biệt theo `temperature_at_ms`, loại giá trị không hữu hạn/ngoài miền kỹ thuật. Nhãn ổn định cần ít nhất 5 lần đọc, IQR ≤0,3 °C và khoảng dao động ≤1 °C; đây là điều kiện kỹ thuật, không phải ngưỡng chẩn đoán.
- Slide 15: screenshot `images/dashboard-demo.png` chụp ngày 03/11 từ `web.py`, default Minh họa. Số hiển thị là dữ liệu tổng hợp. Mức màu tham khảo của UI không phải kết luận sức khỏe.
- Slide 17: 25 unittest gồm 2 cloud, 3 cấu hình, 3 hợp đồng firmware, 8 pipeline, 9 physiology; UI script chạy riêng. Thời gian 1,279 giây trong log là thời gian bộ test, không phải độ trễ xử lý một phiên.
''')
(P/'Speaker_Notes.md').write_text(''.join(out),encoding='utf-8')
files=sorted((P/'preview').glob('Slide*.PNG'),key=lambda f:int(re.search(r'\d+',f.stem).group()))
for b in range(3):
 c=Image.new('RGB',(1600,1410),'#e8e8e8');d=ImageDraw.Draw(c)
 for j,f in enumerate(files[b*6:b*6+6]):
  x=j%2*800;y=j//2*470;im=Image.open(f).convert('RGB');im.thumbnail((800,450));c.paste(im,(x,y));d.text((x+8,y+452),f.name,fill='black')
 c.save(P/f'preview/Contact_{b+1}.png')
gallery='''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Signal Lab — 18 slide</title><style>body{margin:0;background:#f2f3f5;color:#263444;font:16px Arial}header,main{max-width:1440px;margin:auto;padding:24px}h1{color:#cf2444}section{margin:24px 0;background:white;padding:12px;border-radius:8px}img{width:100%;height:auto}a{color:#cf2444}nav{display:flex;gap:24px;flex-wrap:wrap}</style><header><h1>Signal Lab — Bản bảo vệ 18 slide</h1><nav><a href="../Signal_Lab_IoT_Defense.pptx">PowerPoint</a><a href="../Signal_Lab_IoT_Defense_Preview.pdf">PDF preview</a><a href="../Speaker_Notes.md">Lời thuyết trình</a><a href="../QA_Report.md">Kiểm tra chất lượng</a></nav><p>Preview render trực tiếp từ file PPTX cuối bằng Microsoft PowerPoint. Screenshot ứng dụng sử dụng nguồn Minh họa.</p></header><main>'''
for i,f in enumerate(files,1):gallery+=f'<section id="slide-{i}"><p>Slide {i:02} / 18</p><img loading="lazy" src="{html.escape(f.name)}" alt="Slide {i}"></section>'
(P/'preview/index.html').write_text(gallery+'</main></html>',encoding='utf-8')
# Keep stage artifacts as history, with authoritative final status in QA.
evidence=P/'Source_Evidence.md';s=evidence.read_text(encoding='utf-8')
s=s.replace('chưa chụp screenshot hoặc chạy MongoDB thật','đã chụp screenshot Minh họa local khi sản xuất; chưa chạy MongoDB thật')
s+='\n## Bằng chứng tài nguyên sản xuất\n\nE23 — Slide 2,15: `images/dashboard-demo.png`, 1440 × 900, chụp ngày 03/11/2026 từ ứng dụng `iot_lab/web.py` chạy local, nguồn Minh họa mặc định. Script: `analysis/capture_dashboard.cjs`. Chỉ xác minh giao diện hiển thị; không xác minh cảm biến, MongoDB hoặc phép đo người.\n'
evidence.write_text(s,encoding='utf-8')
state=json.loads((P/'analysis/planning-check.json').read_text(encoding='utf-8'));state['production']='18 slides exported; native PowerPoint render verified; see QA_Report.md'
(P/'analysis/planning-check.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared Speaker_Notes.md, source evidence update, final PNG contacts and HTML preview.')
