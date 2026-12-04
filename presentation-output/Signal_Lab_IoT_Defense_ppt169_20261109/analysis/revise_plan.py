from pathlib import Path
import re,json,hashlib
P=Path(__file__).resolve().parents[1]
old=P.parent/'Signal_Lab_IoT_Defense_ppt169_20261103'
mapping={i:(i if i<=6 else i+4) for i in range(1,19)}
# Preserve inherited page geometry. Only renumber files and their labels first.
for f in sorted((P/'svg_output').glob('*.svg'),reverse=True):
 i=int(f.name[:2]);n=mapping[i];s=f.read_text(encoding='utf-8')
 s=s.replace(f'>{i:02} / 18<',f'>{n:02} / 22<')
 s=s.replace(f'fill="#CF2444">{i:02}</text>',f'fill="#CF2444">{n:02}</text>')
 f.write_text(s,encoding='utf-8')
 if n!=i:f.rename(f.with_name(f'{n:02}'+f.name[2:]))

titles={1:'Signal Lab',2:'Bài toán, mục tiêu và phạm vi',3:'Kiến trúc toàn hệ thống',4:'Phần cứng và kết nối',5:'Một phiên dữ liệu',6:'Vòng đời thiết bị hiện tại',7:'Giám sát song song và ưu tiên báo động',8:'Phát hiện nghi ngã và thao tác SOS',9:'Lưu cảnh báo và xác nhận sự kiện',10:'Yêu cầu tắt báo động từ web',11:'LittleFS và phục hồi phiên',12:'MQTT/TLS và hợp đồng gói tin',13:'Gửi lại an toàn nhờ lưu trước ACK',14:'MongoDB và đường đọc dữ liệu',15:'Giữ dữ liệu gốc để phân tích và đối chiếu',16:'Tái dựng và kiểm tra chất lượng phiên',17:'Ước tính nhịp mạch',18:'SpO₂ thử nghiệm và nhiệt độ bề mặt',19:'Dashboard và trải nghiệm sử dụng',20:'Quy trình kiểm chứng toàn tuyến',21:'Kiểm thử, kết quả và giới hạn bằng chứng',22:'Kết luận và hướng phát triển'}
seconds=[20,30,40,40,30,45,40,45,40,45,35,35,50,35,30,35,40,40,35,35,50,30]
content={
2:'Thu PPG và nhiệt độ theo phiên; giám sát MPU/SOS liên tục; báo tại chỗ và lưu/gửi cảnh báo; phạm vi nguyên mẫu, chưa xác nhận y khoa hoặc nhận dạng ngã thực tế.',
3:'ESP32 LittleFS/NVS → MQTT/TLS → Collector → MongoDB → Streamlit; hai hợp đồng raw/ack và event/event_ack; command chiều về; phân tích PPG và cảnh báo độc lập.',
4:'Ba cảm biến chung I2C SDA21/SCL22,100kHz: MAX30102 0x57, MLX90614 0x5A, MPU 0x68. GPIO25 còi LOW; SOS33 kéo lên nội; LED đỏ26/xanh lá27/xanh dương32. WHO_AM_I hỗ trợ6050/6500/6515; chưa xác minh board thực.',
6:'Khởi động giám sát; xử lý phiên tồn trước thu mới, mạng lỗi tự thử lại; RESET yêu cầu một lượt PPG/nhiệt độ; sau ghi/gửi quay lại giám sát, không deep sleep. Khi báo động hoặc MPU lỗi/trễ, hủy phiên RAM dở, không ghi phiên thiếu.',
7:'wearableTask core1 ưu tiên2 theo tick10ms, networkTask core0 ưu tiên1, loop thu/lưu raw; sensorMutex chia sẻ I2C, mqttMutex chia sẻ MQTT; ưu tiên báo động→gửi→đo. Cảnh báo ngắt thu; LED và còi là trạng thái vận hành, không kết luận sức khỏe.',
8:'MPU danh định100Hz, ±8g, ±1000dps; chuỗi chuyển động→va chạm→đổi hướng/quay và tương đối đứng yên; ngắt lấy mẫu>100ms làm reset chuỗi. Nghi ngã chờ hủy6s, giữSOS2s hủy/tắt; nhấn thảSOS kích hoạt ngay. Ngưỡng thử nghiệm, chưa hiệu chuẩn cho thiết bị đeo cổ.',
9:'NVS Preferences journal_v3, CRC trên bytes mã hóa, capacity32 bản ghi chờ; chuyển journal cũ hợp lệ và giữ bản gốc. event/event_ack, active revision1 và cleared revision2; Collector lưu alert_events và alert_states bền vững rồi ACK; cùngID/revision/digest idempotent, revision cũ không mở lại báo động đã tắt.',
10:'Panel cảnh báo hiện trước bộ chọn phiên và hoạt động khi chưa có dữ liệu PPG. Web tạo clear_alarm trong alert_commands; Collector gửi command QoS1 retainfalse; hạn60s. ESP32 chỉ xử lý event_id khớp và thời gian hợp lệ, ghi cleared và gửi sự kiện. queued/sent chưa là confirmed; chưa có xác nhận thì giữ trạng thái chờ/hết hạn.',
13:'Lưu raw_inbox với w=1,j=True → phát ACK → projection. Raw retry2s, cửa sổ ACK120s tính từ lần publish đầu thành công; ngân sách replay/upload300s. Hết lượt vẫn giữ file và tự replay sau ít nhất30s; không thu phiên mới khi backlog còn. Xóa sau30ACK khớp.',
14:'Năm collection PPG cộng ba collection cảnh báo: alert_events, alert_states, alert_commands. TTL7ngày mặc định áp dụng nhánh raw/processed/quarantine tương ứng; không khai báo TTL cho3collection cảnh báo. Một Collector, không exactly-once toàn tuyến.',
19:'Ảnh nguồn Minh họa cũ vẫn phù hợp nhánh PPG. MongoDB có thêm panel SOS/nghi ngã trước lựa chọn thiết bị/phiên, cập nhật2s; tạo yêu cầu tắt cần quyền ghi. Không có sự kiện không chứng minh thiết bị online; chưa có screenshot cảnh báo từ phiên thật.',
20:'Đối chiếu session_id qua Serial/Collector/MongoDB/web cho PPG; đối chiếu event_id+revision cho active/cleared và command_id cho yêu cầu tắt. Cần thêm thử offline/reset/hết hạn và CRC. Quy trình chưa có bộ bằng chứng phần cứng.',
21:'33/33 unittest đạt09/11/2026 commit1fde7f0 gồm C++ fall/journal tổng hợp, event ordering/dedup/command và UI cảnh báo không có phiên đo. Script UI PPG chạy riêng. Chưa có thử mất nguồn phần cứng, nhận dạng ngã thực, độ chính xác người/pin/latency.',
22:'Có chuỗi PPG theo phiên và cảnh báo MPU/SOS theo code; lưu trướcACK, yêu cầu tắt được thiết bị xác nhận. Tiếp theo: thực nghiệm nguồn/mạng, ghi hoạt động thường ngày và hiệu chỉnh ngã, tham chiếu chỉ số và đánh giá vận hành.'
}
relations={6:'order: boot → giám sát; backlog → replay trước thu mới; thu đủ → lưu/truyền → giám sát; link: báo động hoặc lỗi MPU hủy thu dở',7:'membership: wearable/network/loop chia sẻ thiết bị; contrast: ưu tiên báo động, gửi và đo',8:'order: chuyển động → va chạm → đổi hướng/quay và đứng yên → chờ hủy → active; contrast: SOS trực tiếp và fall có thời gian hủy',9:'order: NVS → event → lưu MongoDB → event_ack; contrast: active revision1 và cleared revision2',10:'order: web queue → Collector command → ESP32 clear → cleared event → confirmed; contrast: gửi lệnh và xác nhận thiết bị'}
spec=(P/'design_spec.md').read_text(encoding='utf-8')
head=spec.split('## IX. Content Outline')[0]
head=head.replace('| Page Count | 18 |','| Page Count | 22 |').replace('2d28146','1fde7f0').replace('Giữ chính xác hàng đợi 18 trang và sáu điều chỉnh đã duyệt','Cập nhật nội dung theo code mới; người dùng cho phép thêm trang ngày09/11; giữ bìa/font/phong cách').replace('Giữ 18 trang đúng thứ tự.','Giữ thứ tự 18 trang cũ, bổ sung4trang cảnh báo sau trang6.').replace('ở trang 2 và 15','ở trang 2 và 19').replace('12–15 phút; walkthrough 40 giây','12–15 phút mục tiêu; walkthrough35giây')
oldblocks={int(i):b for i,b in re.findall(r'#### Slide (\d{2}) - (.*?)(?=\n#### Slide |\n## X\.|\Z)',spec,re.S)}
inverse={v:k for k,v in mapping.items()}
roster=[]
for n in range(1,23):
 if n in inverse:
  b=oldblocks[inverse[n]]
  b=b.split('\n',1)[1]
  b=re.sub(r'- \*\*Title\*\*: .*',f'- **Title**: {titles[n]}',b)
  if n in content:
   b=re.sub(r'- \*\*Content\*\*: .*',f'- **Content**: {content[n]}',b)
   b=re.sub(r'- \*\*Core message\*\*: .*',f'- **Core message**: {content[n].split(";")[0]}',b)
   b=re.sub(r'- \*\*Audience move\*\*: .*',f'- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở {titles[n].lower()}',b)
   b=re.sub(r'- \*\*Fact IDs\*\*: .*','- **Fact IDs**: N01–N12 trong Source_Evidence.md, cùng các module PPG không thay đổi.',b)
  if n in relations:b=re.sub(r'- \*\*Relationships\*\*: .*',f'- **Relationships**: {relations[n]}',b)
 else:
  b=f'\n- **Audience move**: Chưa rõ chức năng mới → hiểu cơ chế và giới hạn cảnh báo.\n- **Relationships**: {relations[n]}\n- **Composition**: Sơ đồ có nhãn và phần giới hạn, cùng màu/font/trang chrome với bản cũ.\n- **Title**: {titles[n]}\n- **Core message**: {content[n].split(";")[0]}\n- **Content**: {content[n]}\n- **Fact IDs**: N01–N12 trong Source_Evidence.md.\n'
 roster.append(f'\n#### Slide {n:02} - {titles[n]}\n'+b.strip()+'\n')
tail=spec[spec.index('## X. Speaker Notes Requirements'):].replace('805 giây, 13 phút 25 giây','825 giây, 13 phút45giây')
(P/'design_spec.md').write_text(head+'## IX. Content Outline\n'+''.join(roster)+'\n'+tail,encoding='utf-8')
lock=(P/'spec_lock.md').read_text(encoding='utf-8').replace('giữ thứ tự 18 trang','giữ thứ tự trang cũ và thêm4trang cảnh báo theo code mới')
a,b=lock.split('## page_rhythm\n');_,c=b.split('## pptx_structure\n')
lock=a+'## page_rhythm\n'+''.join(f'- P{i:02}: '+('anchor' if i in [1,3,15,22] else 'dense' if i in [8,9,10,13,14,18,21] else 'breathing')+'\n' for i in range(1,23))+'## pptx_structure\n'+c
(P/'spec_lock.md').write_text(lock,encoding='utf-8')
outline='# Signal Lab — Dàn ý cập nhật09/11/2026\n\nCommit `1fde7f0`;22trang. Giữ bìa, Arial/Arial Narrow và phong cách bản03/11. Bổ sung4trang7–10. Thời lượng mục tiêu825giây =13phút45giây, cần luyện nói xác nhận.\n\n| Trang | Nội dung | Giây |\n|---|---|---:|\n'
for i in range(1,23):outline+=f'| {i:02} | {titles[i]} | {seconds[i-1]} |\n'
for i in range(1,23):outline+=f'\n## {i:02} — {titles[i]}\n\n'+(content.get(i,'Nội dung PPG giữ theo code không đổi; xem design_spec.md và Source_Evidence.md.'))+'\n'
(P/'Slide_Outline.md').write_text(outline,encoding='utf-8')
(P/'analysis/revision-roster.json').write_text(json.dumps({'commit':'1fde7f0','previous_commit':'2d28146','date':'2026-11-09','count':22,'mapping':mapping,'titles':titles,'seconds':seconds,'total_seconds':sum(seconds),'user_authorized_additional_pages':True},ensure_ascii=False,indent=2),encoding='utf-8')
print('Renumbered inherited pages and planned 22-page revision; cover geometry and font anchors unchanged.')
