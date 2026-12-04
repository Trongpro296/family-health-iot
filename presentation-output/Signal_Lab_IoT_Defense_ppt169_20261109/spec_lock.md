<!-- ppt-master-schema: spec-lock/v1 -->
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
- mode_behavior: Mỗi trang giải quyết một câu hỏi hội đồng và liên hệ hành vi code với giới hạn; giữ thứ tự trang cũ và thêm4trang cảnh báo theo code mới.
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
- P01: anchor
- P02: breathing
- P03: anchor
- P04: breathing
- P05: breathing
- P06: breathing
- P07: breathing
- P08: dense
- P09: dense
- P10: dense
- P11: breathing
- P12: breathing
- P13: dense
- P14: dense
- P15: anchor
- P16: breathing
- P17: breathing
- P18: dense
- P19: breathing
- P20: breathing
- P21: dense
- P22: anchor
## pptx_structure
- mode: flat
## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
