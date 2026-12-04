from pathlib import Path
import re,json
P=Path(__file__).resolve().parents[1]
outline=(P/'Slide_Outline.md').read_text(encoding='utf-8')
blocks=re.findall(r'## (\d{2}) — (.*?)\n(.*?)(?=\n## |\Z)',outline,re.S)
relations=[
'membership: PPG và nhiệt độ thuộc phạm vi Signal Lab',
'link: thu tín hiệu dẫn đến lưu, đọc và quan sát theo phiên; contrast: nguyên mẫu nghiên cứu và phạm vi y khoa',
'order: ESP32 → MQTT/TLS → Collector → MongoDB → Streamlit; link: ACK từ Collector về thiết bị sau lưu inbox',
'link: MAX30102 và MLX90614 dùng chung I2C tới ESP32; ESP32 điều khiển còi',
'parent: phiên gồm 1500 cặp RED/IR; membership: 30 gói mỗi gói 50 cặp; link: 400 chuyển đổi và averaging 4 tạo đầu ra danh định 100 Hz',
'order: khởi động → xử lý tồn → chờ tiếp xúc → thu → lưu/truyền → sleep; link: lỗi thu quay lại chờ, tồn chưa hết chuyển sleep',
'order: RAM → tệp .tmp → kiểm tra CRC/cấu trúc → tệp .ready; contrast: RAM dở và phiên đã ghi hợp lệ',
'link: raw từ thiết bị tới Collector qua broker; ACK từ Collector trở về thiết bị; membership: identity và dữ liệu thuộc payload',
'order: kiểm tra → lưu inbox → phát ACK → projection; link: ACK mất dẫn tới retry; contrast: cùng digest và xung đột digest',
'link: raw_inbox → raw_timeseries; membership: processed_timeseries, processed_registry và quarantine có vai trò tách biệt',
'parent: raw là nguồn của nhánh khảo sát và nhánh ước tính; contrast: lưu processed riêng và phân tích khi xem',
'order: sắp index → loại trùng → phát hiện gap → kiểm tra tín hiệu; contrast: đủ mẫu và đạt chất lượng',
'order: lọc → dò đỉnh và tự tương quan → đối chiếu → báo nhịp hoặc lý do từ chối',
'contrast: SpO₂ thử nghiệm và nhiệt độ bề mặt; link: AC/DC red và IR tạo R; lần đọc nhiệt độ phân biệt tạo trung vị',
'order: chọn nguồn/thiết bị/phiên → xem chỉ số và dữ liệu → xuất kết quả',
'order: Serial → Collector → MongoDB → dashboard; link: cùng session_id liên kết bốn điểm kiểm chứng',
'contrast: kết quả kiểm thử phần mềm đã chạy, nhánh có trong code, thực nghiệm chưa đánh giá',
'order: kết quả hiện tại → kiểm chứng lỗi → tham chiếu/hiệu chuẩn → mở rộng vận hành'
]
head='''<!-- ppt-master-schema: design-spec/v1 -->
# Signal Lab IoT Defense - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | Signal_Lab_IoT_Defense |
| Canvas Format | PPT 16:9, 1280 × 720 |
| Page Count | 18 |
| Primary Language | vi-VN |
| Target Audience | Giảng viên và hội đồng đồ án IoT/CNTT |
| Communication Intent | Giải thích thiết kế và mức độ hiện thực bằng mã nguồn, test; nêu giới hạn bằng chứng |
| Desired Audience Outcome | Hiểu toàn tuyến, lưu trước ACK, hai nhánh phân tích và giới hạn ước tính |
| Core Message / Ask / Action | Thu, bảo toàn và phân tích dữ liệu theo phiên; mức khẳng định theo bằng chứng |
| Delivery Context | Bảo vệ trực tiếp 12–15 phút; walkthrough 40 giây, chưa live demo |
| Artifact Afterlife | Bàn giao cùng mã nguồn commit 2d28146 |
| Reading Mode | presentation |
| Content Strategy | Giữ chính xác hàng đợi 18 trang và sáu điều chỉnh đã duyệt; rút gọn diễn đạt trên trang, chi tiết ở notes |
| Design Style | A — Sơ đồ kỹ thuật theo phong cách mẫu, free_design; người dùng xác nhận A trong chat |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — final Stage-2 user confirmation A |
| Custom Animations | disabled — final Stage-2 user confirmation A |
| Narration Audio | disabled — final Stage-2 user confirmation A |
| Created Date | 2026-11-03 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 × 720 px |
| viewBox | `0 0 1280 720` |
| Margins | 48 px |
| Content Area | x 48–1232; y 150–638; footer y 680 |

## III. Visual Theme

### Theme Style
- **Mode**: custom
- **Mode Behavior**: Mỗi trang trả lời một câu hỏi hội đồng; liên hệ thiết kế, hành vi code và giới hạn. Giữ 18 trang đúng thứ tự.
- **Visual style**: custom
- **Visual Style Behavior**: Bìa đỏ chữ trắng; nội dung nền trắng, nhãn số, tiêu đề đỏ và footer mảnh. Sơ đồ chiếm vùng chính khi có quan hệ; thay đổi cấu trúc giữa kiến trúc, trạng thái, sequence, hai nhánh, giao diện và bằng chứng.
- **Theme**: Ngôn ngữ mảng đỏ, đường mảnh và nhãn số kế thừa mẫu; continuity qua số trang và điểm nhấn đỏ, thay đổi quy mô theo mục đích trang.
- **Tone**: Kỹ thuật, rõ và thận trọng về bằng chứng.

### Color Scheme
| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Nền |
| Secondary background | #FFF4F5 | Nhấn vùng nội dung |
| Primary | #CF2444 | Tiêu đề, điểm trọng tâm |
| Accent | #CF2444 | Bìa và nhãn chính |
| Secondary accent | #587A89 | Đường và vùng xử lý phụ |
| Body text | #263444 | Nội dung |
| Secondary text | #65727E | Chú thích |
| Divider | #EAD8DE | Đường phân cách |

## IV. Typography System

### Font Plan
| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | Condensed bold | Arial Narrow | Arial Narrow | Arial, sans-serif |
| Body | Neutral | Arial | Arial | sans-serif |
- **Title stack**: Arial Narrow, Arial, sans-serif
- **Body stack**: Arial, sans-serif
- **Role rationale**: Hero cho con số/bìa; label cho node; caption cho nguồn và giới hạn; footer cho thông tin lặp. Tất cả kế thừa Arial trừ title.

### Font Size Hierarchy
| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 28 |
| Title | 44 |
| Subtitle | 32 |
| Label | 24 |
| Annotation | 22 |
| Caption | 20 |
| Footer | 16 |
| Hero | 64 |

## V. Layout Principles
- **Hierarchy direction**: Tiêu đề → sơ đồ hoặc hình chính → kết luận ngắn.
- **Composition tendency**: Sơ đồ rộng cho quan hệ; chia vùng theo nhiệm vụ; bìa và kết luận có mảng đỏ lớn.
- **Cross-page continuity**: Nhãn số, đường footer, màu đỏ và font; topology thay đổi theo nội dung.
- **Spacing posture**: Biến đổi theo trang, giữ vùng trống giữa quan hệ và nhãn.
- **Spacing anchors**: page margin 48; block gap 24; column gutter 36; corner radius 12; body leading 38 px.

## VI. Icon Usage Specification
- **Primary bundled library**: tabler-outline
- **Stroke Width**: 2
| Icon Path | Suitable Scenarios |
| --- | --- |
| icons/tabler-outline/cpu.svg | Thiết bị |
| icons/tabler-outline/database.svg | Lưu trữ |
| icons/tabler-outline/activity.svg | Tín hiệu |
| icons/tabler-outline/shield-check.svg | Kiểm chứng |

## VIII. Image Resource List
| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dashboard-demo.png | 1440 × 900 | 1.6 | Giới thiệu ứng dụng ở trang 2 và 15 | Screenshot | Hiển thị trọn khung ứng dụng cạnh chú thích native | no-crop | user | Pending | Screenshot web.py local, nguồn Minh họa; không phải phép đo người; chụp sau lock | none | local |

## IX. Content Outline
'''
out=[head]
for idx,title,body in blocks:
    i=int(idx)
    if i>18:continue
    message=re.search(r'\*\*Thông điệp:\*\* (.*)',body).group(1)
    content=re.search(r'\*\*Nội dung:\*\* (.*)',body).group(1)
    form=re.search(r'\*\*Hình thức:\*\* (.*)',body).group(1)
    facts=re.search(r'\*\*Nguồn:\*\* (.*)',body).group(1)
    verify=re.search(r'\*\*Xác minh:\*\* (.*)',body).group(1)
    out.append(f'\n#### Slide {idx} - {title}\n\n- **Audience move**: Chưa rõ vai trò → hiểu {message[0].lower()+message[1:]}\n- **Relationships**: {relations[i-1]}\n- **Composition**: {form}\n- **Title**: {title}\n- **Core message**: {message}\n- **Content**: {content} Giới hạn: {verify}\n- **Fact IDs**: {facts}\n')
    if i in (2,15):out.append('- **Images**: dashboard-demo.png hiển thị đầy đủ, nhãn nguồn Minh họa đặt cạnh hình.\n')
    if i==13:out.append('- **Mathematical content**: BPM = 60 / median(IBI)\n')
    if i==14:out.append('- **Mathematical content**: R = (ACred/DCred)/(ACir/DCir)\n')
out.append('''
## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: Lời nói bám slide hoàn thiện; tách phần nói khỏi nguồn/chi tiết phản biện. Giữ thuật toán, QoS, write concern đúng code; không invent thực nghiệm. Không có script literal đầu vào.
- **Total duration**: 805 giây, 13 phút 25 giây, phần nói chính.
- **Notes style**: Trang trọng vừa phải, tiếng Việt dễ trình bày.
- **Presentation purpose**: Giải thích thiết kế và mức độ hiện thực bằng code và test; nêu rõ giới hạn.
''')
(P/'design_spec.md').write_text(''.join(out),encoding='utf-8')
lock='''<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock
## canvas
- viewBox: 0 0 1280 720
- format: ppt169
## communication
- primary_language: vi-VN
- audience: Giảng viên và hội đồng đồ án IoT/CNTT
- objective: Giải thích thiết kế bằng code và test để hội đồng hiểu toàn tuyến và giới hạn.
- core_message: Thu, bảo toàn và phân tích tín hiệu theo phiên; khẳng định theo bằng chứng.
- consumption_mode: presentation
## mode
- mode: custom
- mode_behavior: Mỗi trang giải quyết một câu hỏi hội đồng và liên hệ hành vi code với giới hạn; giữ thứ tự 18 trang.
## visual_style
- visual_style: custom
- visual_style_behavior: Bìa đỏ chữ trắng; nội dung trắng, tiêu đề đỏ, nhãn số và footer mảnh. Sơ đồ chính rộng; trạng thái, sequence, hai nhánh và screenshot có cấu trúc riêng.
## colors
- background: #FFFFFF
- secondary_bg: #FFF4F5
- primary: #CF2444
- accent: #CF2444
- secondary_accent: #587A89
- body_text: #263444
- secondary_text: #65727E
- divider: #EAD8DE
## typography
- font_family: Arial, sans-serif
- title_family: Arial Narrow, Arial, sans-serif
- body_family: Arial, sans-serif
- body: 28
- title: 44
- subtitle: 32
- label: 24
- annotation: 22
- caption: 20
- footer: 16
- hero: 64
## icons
- library: tabler-outline
- stroke_width: 2
- inventory: tabler-outline/cpu, tabler-outline/database, tabler-outline/activity, tabler-outline/shield-check
## images
- dashboard: images/dashboard-demo.png | source=user | crop=no-crop
## page_rhythm
'''
for i in range(1,19):lock+=f'- P{i:02}: '+('anchor' if i in [1,3,11,18] else 'dense' if i in [9,10,14,17] else 'breathing')+'\n'
lock+='''## pptx_structure
- mode: flat
## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
'''
(P/'spec_lock.md').write_text(lock,encoding='utf-8')
state=json.loads((P/'analysis/planning-check.json').read_text(encoding='utf-8'))
state['stage2']='confirmed_in_user_chat: A; Production_Review.md; continuous; complete; refine_spec=false'
(P/'analysis/planning-check.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print('Complete spec and lock: 18 pages, Stage 2 confirmed A')
