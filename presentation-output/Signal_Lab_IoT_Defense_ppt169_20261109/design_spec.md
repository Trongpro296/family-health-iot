<!-- ppt-master-schema: design-spec/v1 -->
# Signal Lab IoT Defense - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | Signal_Lab_IoT_Defense |
| Canvas Format | PPT 16:9, 1280 × 720 |
| Page Count | 22 |
| Primary Language | vi-VN |
| Target Audience | Giảng viên và hội đồng đồ án IoT/CNTT |
| Communication Intent | Giải thích thiết kế và mức độ hiện thực bằng mã nguồn, test; nêu giới hạn bằng chứng |
| Desired Audience Outcome | Hiểu toàn tuyến, lưu trước ACK, hai nhánh phân tích và giới hạn ước tính |
| Core Message / Ask / Action | Thu, bảo toàn và phân tích dữ liệu theo phiên; mức khẳng định theo bằng chứng |
| Delivery Context | Bảo vệ trực tiếp 12–15 phút mục tiêu; walkthrough35giây, chưa live demo |
| Artifact Afterlife | Bàn giao cùng mã nguồn commit 1fde7f0 |
| Reading Mode | presentation |
| Content Strategy | Cập nhật nội dung theo code mới; người dùng cho phép thêm trang ngày09/11; giữ bìa/font/phong cách; rút gọn diễn đạt trên trang, chi tiết ở notes |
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
- **Mode Behavior**: Mỗi trang trả lời một câu hỏi hội đồng; liên hệ thiết kế, hành vi code và giới hạn. Giữ thứ tự 18 trang cũ, bổ sung4trang cảnh báo sau trang6.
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
| dashboard-demo.png | 1440 × 900 | 1.6 | Giới thiệu ứng dụng ở trang 2 và 19 | Screenshot | Hiển thị trọn khung ứng dụng cạnh chú thích native | no-crop | user | Existing | Screenshot web.py local đã chụp ngày 03/11; nguồn Minh họa, không phải phép đo người | none | local |

## IX. Content Outline

#### Slide 01 - Signal Lab
- **Audience move**: Chưa rõ vai trò → hiểu thu thập, lưu trữ và phân tích tín hiệu theo phiên.
- **Relationships**: membership: PPG và nhiệt độ thuộc phạm vi Signal Lab
- **Composition**: bìa mảng đỏ gợi mẫu, tên chính lớn, nhánh cảm biến → dữ liệu thu gọn; ảnh mạch chỉ khi có ảnh thật.
- **Title**: Signal Lab
- **Core message**: thu thập, lưu trữ và phân tích tín hiệu theo phiên.
- **Content**: tên đề tài đầy đủ; hook “Thu thập, lưu trữ và phân tích tín hiệu theo phiên”; `[Nhóm/thành viên]`, `[Giảng viên]`, `[Trường/học phần]`. ACK dành cho phần kỹ thuật. Giới hạn: tính năng có code; thông tin học thuật chưa có.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 02 - Bài toán, mục tiêu và phạm vi
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở bài toán, mục tiêu và phạm vi
- **Relationships**: link: thu tín hiệu dẫn đến lưu, đọc và quan sát theo phiên; contrast: nguyên mẫu nghiên cứu và phạm vi y khoa
- **Composition**: đặt một ảnh dashboard hoặc mô hình thật cạnh phần bài toán/mục tiêu để giới thiệu sản phẩm sớm; chỉ giữ 2–3 ý và một dòng ranh giới phạm vi. Nếu dùng ảnh nguồn Minh họa, ghi rõ nguồn dữ liệu; khi chưa có ảnh, ghi “Cần bổ sung ảnh dashboard/mô hình”.
- **Title**: Bài toán, mục tiêu và phạm vi
- **Core message**: Thu PPG và nhiệt độ theo phiên
- **Content**: Thu PPG và nhiệt độ theo phiên; giám sát MPU/SOS liên tục; báo tại chỗ và lưu/gửi cảnh báo; phạm vi nguyên mẫu, chưa xác nhận y khoa hoặc nhận dạng ngã thực tế.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.
- **Images**: dashboard-demo.png hiển thị đầy đủ, nhãn nguồn Minh họa đặt cạnh hình.

#### Slide 03 - Kiến trúc toàn hệ thống
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở kiến trúc toàn hệ thống
- **Relationships**: order: ESP32 → MQTT/TLS → Collector → MongoDB → Streamlit; link: ACK từ Collector về thiết bị sau lưu inbox
- **Composition**: sơ đồ toàn tuyến, nhãn raw/ACK/projection; nhánh ACK nét đứt; nhánh phân tích đặt cạnh web. Có thể đặt thumbnail cùng ảnh sản phẩm ở đầu ra dashboard nếu phù hợp; ảnh mở đầu ưu tiên slide 2, không thêm trang.
- **Title**: Kiến trúc toàn hệ thống
- **Core message**: ESP32 LittleFS/NVS → MQTT/TLS → Collector → MongoDB → Streamlit
- **Content**: ESP32 LittleFS/NVS → MQTT/TLS → Collector → MongoDB → Streamlit; hai hợp đồng raw/ack và event/event_ack; command chiều về; phân tích PPG và cảnh báo độc lập.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 04 - Phần cứng và kết nối
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở phần cứng và kết nối
- **Relationships**: link: MAX30102 và MLX90614 dùng chung I2C tới ESP32; ESP32 điều khiển còi
- **Composition**: sơ đồ kết nối suy từ firmware; nhãn rõ đây là sơ đồ, không phải ảnh mô hình thực. Nếu có ảnh mạch, đặt cạnh phần kết nối chính.
- **Title**: Phần cứng và kết nối
- **Core message**: Ba cảm biến chung I2C SDA21/SCL22,100kHz: MAX30102 0x57, MLX90614 0x5A, MPU 0x68. GPIO25 còi LOW
- **Content**: Ba cảm biến chung I2C SDA21/SCL22,100kHz: MAX30102 0x57, MLX90614 0x5A, MPU 0x68. GPIO25 còi LOW; SOS33 kéo lên nội; LED đỏ26/xanh lá27/xanh dương32. WHO_AM_I hỗ trợ6050/6500/6515; chưa xác minh board thực.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 05 - Một phiên dữ liệu
- **Audience move**: Chưa rõ vai trò → hiểu phiên là đơn vị bảo toàn; gói chỉ là đơn vị truyền.
- **Relationships**: parent: phiên gồm 1500 cặp RED/IR; membership: 30 gói mỗi gói 50 cặp; link: 400 chuyển đổi và averaging 4 tạo đầu ra danh định 100 Hz
- **Composition**: một dải phiên phân thành gói; bốn con số trọng tâm, quan hệ 400/4 → 100 có nhãn cấu hình.
- **Title**: Một phiên dữ liệu
- **Core message**: phiên là đơn vị bảo toàn; gói chỉ là đơn vị truyền.
- **Content**: 1.500 cặp, 100 Hz đầu ra danh định, khoảng 15 giây; 30 × 50; 400 chuyển đổi/giây với averaging 4; nhiệt độ khoảng 1 Hz. Giới hạn: giá trị danh định từ cấu hình; chưa đo timing thực trên mạch trong lượt này.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 06 - Vòng đời thiết bị hiện tại
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở vòng đời thiết bị hiện tại
- **Relationships**: order: boot → giám sát; backlog → replay trước thu mới; thu đủ → lưu/truyền → giám sát; link: báo động hoặc lỗi MPU hủy thu dở
- **Composition**: luồng trạng thái có nhánh quay lại ở lỗi thu và nhánh kết thúc khi backlog chưa hết.
- **Title**: Vòng đời thiết bị hiện tại
- **Core message**: Khởi động giám sát
- **Content**: Khởi động giám sát; xử lý phiên tồn trước thu mới, mạng lỗi tự thử lại; RESET yêu cầu một lượt PPG/nhiệt độ; sau ghi/gửi quay lại giám sát, không deep sleep. Khi báo động hoặc MPU lỗi/trễ, hủy phiên RAM dở, không ghi phiên thiếu.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 07 - Giám sát song song và ưu tiên báo động
- **Audience move**: Chưa rõ chức năng mới → hiểu cơ chế và giới hạn cảnh báo.
- **Relationships**: membership: wearable/network/loop chia sẻ thiết bị; contrast: ưu tiên báo động, gửi và đo
- **Composition**: Sơ đồ có nhãn và phần giới hạn, cùng màu/font/trang chrome với bản cũ.
- **Title**: Giám sát song song và ưu tiên báo động
- **Core message**: wearableTask core1 ưu tiên2 theo tick10ms, networkTask core0 ưu tiên1, loop thu/lưu raw
- **Content**: wearableTask core1 ưu tiên2 theo tick10ms, networkTask core0 ưu tiên1, loop thu/lưu raw; sensorMutex chia sẻ I2C, mqttMutex chia sẻ MQTT; ưu tiên báo động→gửi→đo. Cảnh báo ngắt thu; LED và còi là trạng thái vận hành, không kết luận sức khỏe.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 08 - Phát hiện nghi ngã và thao tác SOS
- **Audience move**: Chưa rõ chức năng mới → hiểu cơ chế và giới hạn cảnh báo.
- **Relationships**: order: chuyển động → va chạm → đổi hướng/quay và đứng yên → chờ hủy → active; contrast: SOS trực tiếp và fall có thời gian hủy
- **Composition**: Sơ đồ có nhãn và phần giới hạn, cùng màu/font/trang chrome với bản cũ.
- **Title**: Phát hiện nghi ngã và thao tác SOS
- **Core message**: MPU danh định100Hz, ±8g, ±1000dps
- **Content**: MPU danh định100Hz, ±8g, ±1000dps; chuỗi chuyển động→va chạm→đổi hướng/quay và tương đối đứng yên; ngắt lấy mẫu>100ms làm reset chuỗi. Nghi ngã chờ hủy6s, giữSOS2s hủy/tắt; nhấn thảSOS kích hoạt ngay. Ngưỡng thử nghiệm, chưa hiệu chuẩn cho thiết bị đeo cổ.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 09 - Lưu cảnh báo và xác nhận sự kiện
- **Audience move**: Chưa rõ chức năng mới → hiểu cơ chế và giới hạn cảnh báo.
- **Relationships**: order: NVS → event → lưu MongoDB → event_ack; contrast: active revision1 và cleared revision2
- **Composition**: Sơ đồ có nhãn và phần giới hạn, cùng màu/font/trang chrome với bản cũ.
- **Title**: Lưu cảnh báo và xác nhận sự kiện
- **Core message**: NVS Preferences journal_v3, CRC trên bytes mã hóa, capacity32 bản ghi chờ
- **Content**: NVS Preferences journal_v3, CRC trên bytes mã hóa, capacity32 bản ghi chờ; chuyển journal cũ hợp lệ và giữ bản gốc. event/event_ack, active revision1 và cleared revision2; Collector lưu alert_events và alert_states bền vững rồi ACK; cùngID/revision/digest idempotent, revision cũ không mở lại báo động đã tắt.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 10 - Yêu cầu tắt báo động từ web
- **Audience move**: Chưa rõ chức năng mới → hiểu cơ chế và giới hạn cảnh báo.
- **Relationships**: order: web queue → Collector command → ESP32 clear → cleared event → confirmed; contrast: gửi lệnh và xác nhận thiết bị
- **Composition**: Sơ đồ có nhãn và phần giới hạn, cùng màu/font/trang chrome với bản cũ.
- **Title**: Yêu cầu tắt báo động từ web
- **Core message**: Panel cảnh báo hiện trước bộ chọn phiên và hoạt động khi chưa có dữ liệu PPG. Web tạo clear_alarm trong alert_commands
- **Content**: Panel cảnh báo hiện trước bộ chọn phiên và hoạt động khi chưa có dữ liệu PPG. Web tạo clear_alarm trong alert_commands; Collector gửi command QoS1 retainfalse; hạn60s. ESP32 chỉ xử lý event_id khớp và thời gian hợp lệ, ghi cleared và gửi sự kiện. queued/sent chưa là confirmed; chưa có xác nhận thì giữ trạng thái chờ/hết hạn.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 11 - LittleFS và phục hồi phiên
- **Audience move**: Chưa rõ vai trò → hiểu dữ liệu chỉ được bảo vệ qua mất nguồn sau bước ghi phiên hợp lệ.
- **Relationships**: order: RAM → tệp .tmp → kiểm tra CRC/cấu trúc → tệp .ready; contrast: RAM dở và phiên đã ghi hợp lệ
- **Composition**: vòng đời tệp, một ranh giới “đã ghi hoàn tất”; không dùng biểu tượng bảo đảm mất điện mọi thời điểm.
- **Title**: LittleFS và phục hồi phiên
- **Core message**: dữ liệu chỉ được bảo vệ qua mất nguồn sau bước ghi phiên hợp lệ.
- **Content**: RAM → `.tmp` → kiểm tra CRC/cấu trúc → `.ready`; khôi phục tệp hoàn chỉnh khi khởi động; giữ phiên hợp lệ để replay; RAM dở có thể mất. Giới hạn: code và test định danh replay; chưa kiểm thử cắt nguồn phần cứng.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 12 - MQTT/TLS và hợp đồng gói tin
- **Audience move**: Chưa rõ vai trò → hiểu hợp đồng gói tin quy định nội dung trao đổi, topic, QoS và bảo mật từng chiều.
- **Relationships**: link: raw từ thiết bị tới Collector qua broker; ACK từ Collector trở về thiết bị; membership: identity và dữ liệu thuộc payload
- **Composition**: hai chiều topic + đoạn payload rút gọn; không dán toàn bộ mảng 50 mẫu.
- **Title**: MQTT/TLS và hợp đồng gói tin
- **Core message**: hợp đồng gói tin quy định nội dung trao đổi, topic, QoS và bảo mật từng chiều.
- **Content**: `iot/<id>/raw`, `iot/<id>/ack`; device/session/batch/sample_count; raw QoS0, ACK publish QoS1; TLS xác minh CA và cần đồng hồ. Giới hạn: có triển khai; không vẽ cả pipeline QoS1; không suy NTP thành timestamp UTC của mẫu.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 13 - Gửi lại an toàn nhờ lưu trước ACK
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở gửi lại an toàn nhờ lưu trước ack
- **Relationships**: order: kiểm tra → lưu inbox → phát ACK → projection; link: ACK mất dẫn tới retry; contrast: cùng digest và xung đột digest
- **Composition**: sequence ESP32–Broker–Collector–MongoDB, đánh dấu vị trí dữ liệu được lưu và ACK bị mất; nhánh retry quay về.
- **Title**: Gửi lại an toàn nhờ lưu trước ACK
- **Core message**: Lưu raw_inbox với w=1,j=True → phát ACK → projection. Raw retry2s, cửa sổ ACK120s tính từ lần publish đầu thành công
- **Content**: Lưu raw_inbox với w=1,j=True → phát ACK → projection. Raw retry2s, cửa sổ ACK120s tính từ lần publish đầu thành công; ngân sách replay/upload300s. Hết lượt vẫn giữ file và tự replay sau ít nhất30s; không thu phiên mới khi backlog còn. Xóa sau30ACK khớp.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 14 - MongoDB và đường đọc dữ liệu
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở mongodb và đường đọc dữ liệu
- **Relationships**: link: raw_inbox → raw_timeseries; membership: processed_timeseries, processed_registry và quarantine có vai trò tách biệt
- **Composition**: mô hình collection với nhãn vai trò; không ERD SQL, không vẽ khóa ngoại.
- **Title**: MongoDB và đường đọc dữ liệu
- **Core message**: Năm collection PPG cộng ba collection cảnh báo: alert_events, alert_states, alert_commands. TTL7ngày mặc định áp dụng nhánh raw/processed/quarantine tương ứng
- **Content**: Năm collection PPG cộng ba collection cảnh báo: alert_events, alert_states, alert_commands. TTL7ngày mặc định áp dụng nhánh raw/processed/quarantine tương ứng; không khai báo TTL cho3collection cảnh báo. Một Collector, không exactly-once toàn tuyến.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 15 - Giữ dữ liệu gốc để phân tích và đối chiếu
- **Audience move**: Chưa rõ vai trò → hiểu giữ raw làm nguồn chung để quan sát, biến đổi và đối chiếu ước tính mà không ghi đè.
- **Relationships**: parent: raw là nguồn của nhánh khảo sát và nhánh ước tính; contrast: lưu processed riêng và phân tích khi xem
- **Composition**: raw ở điểm xuất phát, hai nhánh có nhãn mục đích và nơi nhận kết quả; chữ ngắn, ưu tiên quan hệ thay cho danh sách phép biến đổi.
- **Title**: Giữ dữ liệu gốc để phân tích và đối chiếu
- **Core message**: giữ raw làm nguồn chung để quan sát, biến đổi và đối chiếu ước tính mà không ghi đè.
- **Content**: dữ liệu gốc đi vào hai nhánh; tiền xử lý khảo sát lưu riêng; ước tính khi xem dùng raw và không tự lưu; Min–Max không đưa vào AC/DC. Giới hạn: có triển khai; test giữ raw đã chạy ở lượt phân tích ngày 03/11.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 16 - Tái dựng và kiểm tra chất lượng phiên
- **Audience move**: Chưa rõ vai trò → hiểu đủ số mẫu là điều kiện cấu trúc, chưa đủ để báo chỉ số.
- **Relationships**: order: sắp index → loại trùng → phát hiện gap → kiểm tra tín hiệu; contrast: đủ mẫu và đạt chất lượng
- **Composition**: so sánh chuỗi đủ và chuỗi có khoảng trống, dẫn sang cổng chất lượng. Nếu có sóng, gắn nhãn tổng hợp.
- **Title**: Tái dựng và kiểm tra chất lượng phiên
- **Core message**: đủ số mẫu là điều kiện cấu trúc, chưa đủ để báo chỉ số.
- **Content**: sắp theo index; loại trùng, phát hiện gap/segment; không nội suy PPG thiếu; quality gate sau tái dựng. Giới hạn: ca bỏ 50 mẫu còn 1.450, phát hiện gap đã chạy; không gọi là lỗi cảm biến thực.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 17 - Ước tính nhịp mạch
- **Audience move**: Chưa rõ vai trò → hiểu báo nhịp khi phát hiện đỉnh và tự tương quan đồng thuận.
- **Relationships**: order: lọc → dò đỉnh và tự tương quan → đối chiếu → báo nhịp hoặc lý do từ chối
- **Composition**: sơ đồ xử lý và một công thức; waveform minh họa chỉ được gắn là tổng hợp hoặc dữ liệu thực có nguồn.
- **Title**: Ước tính nhịp mạch
- **Core message**: báo nhịp khi phát hiện đỉnh và tự tương quan đồng thuận.
- **Content**: bỏ nền/lọc; dò đỉnh và tự tương quan để đối chiếu; BPM = 60/median(IBI); không đồng thuận thì trả lý do thay vì báo số. Giới hạn: baseline code hiện có, test 45/80/120/150 bpm đã chạy; không gọi là Elgendi/MSPTD hoặc độ chính xác trên người.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.
- **Mathematical content**: BPM = 60 / median(IBI)

#### Slide 18 - SpO₂ thử nghiệm và nhiệt độ bề mặt
- **Audience move**: Chưa rõ vai trò → hiểu giá trị tính được phải đi kèm phương pháp và giới hạn.
- **Relationships**: contrast: SpO₂ thử nghiệm và nhiệt độ bề mặt; link: AC/DC red và IR tạo R; lần đọc nhiệt độ phân biệt tạo trung vị
- **Composition**: hai vùng nội dung với một công thức R; trạng thái “chưa hiệu chuẩn” đặt cạnh SpO₂, không chôn trong footer.
- **Title**: SpO₂ thử nghiệm và nhiệt độ bề mặt
- **Core message**: giá trị tính được phải đi kèm phương pháp và giới hạn.
- **Content**: R = (ACred/DCred)/(ACir/DCir); SpO₂ chỉ khi đạt gate, chưa hiệu chuẩn; nhiệt độ là trung vị lần đọc phân biệt; không thay thế thân nhiệt. Giới hạn: test công thức và median đạt; `spo2_valid` không phải clinical valid; chưa hiệu chuẩn.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.
- **Mathematical content**: R = (ACred/DCred)/(ACir/DCir)

#### Slide 19 - Dashboard và trải nghiệm sử dụng
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở dashboard và trải nghiệm sử dụng
- **Relationships**: order: chọn nguồn/thiết bị/phiên → xem chỉ số và dữ liệu → xuất kết quả
- **Composition**: screenshot ứng dụng thật, crop vào ba chỉ số + sóng, chỉ 2–3 chú thích; nếu dùng demo ghi lớn “Nguồn Minh họa — không phải phép đo người”.
- **Title**: Dashboard và trải nghiệm sử dụng
- **Core message**: Ảnh nguồn Minh họa cũ vẫn phù hợp nhánh PPG. MongoDB có thêm panel SOS/nghi ngã trước lựa chọn thiết bị/phiên, cập nhật2s
- **Content**: Ảnh nguồn Minh họa cũ vẫn phù hợp nhánh PPG. MongoDB có thêm panel SOS/nghi ngã trước lựa chọn thiết bị/phiên, cập nhật2s; tạo yêu cầu tắt cần quyền ghi. Không có sự kiện không chứng minh thiết bị online; chưa có screenshot cảnh báo từ phiên thật.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.
- **Images**: dashboard-demo.png hiển thị đầy đủ, nhãn nguồn Minh họa đặt cạnh hình.

#### Slide 20 - Quy trình kiểm chứng toàn tuyến
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở quy trình kiểm chứng toàn tuyến
- **Relationships**: order: Serial → Collector → MongoDB → dashboard; link: cùng session_id liên kết bốn điểm kiểm chứng
- **Composition**: ưu tiên bộ ảnh/log cùng phiên thật; hiện chưa có nên dùng checklist bốn điểm và walkthrough, nhãn “Quy trình dự kiến — chưa xác minh phần cứng”.
- **Title**: Quy trình kiểm chứng toàn tuyến
- **Core message**: Đối chiếu session_id qua Serial/Collector/MongoDB/web cho PPG
- **Content**: Đối chiếu session_id qua Serial/Collector/MongoDB/web cho PPG; đối chiếu event_id+revision cho active/cleared và command_id cho yêu cầu tắt. Cần thêm thử offline/reset/hết hạn và CRC. Quy trình chưa có bộ bằng chứng phần cứng.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 21 - Kiểm thử, kết quả và giới hạn bằng chứng
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở kiểm thử, kết quả và giới hạn bằng chứng
- **Relationships**: contrast: kết quả kiểm thử phần mềm đã chạy, nhánh có trong code, thực nghiệm chưa đánh giá
- **Composition**: bảng ba hàng “đã chạy phần mềm / code có nhánh / chưa đánh giá”, có ngày và commit.
- **Title**: Kiểm thử, kết quả và giới hạn bằng chứng
- **Core message**: 33/33 unittest đạt09/11/2026 commit1fde7f0 gồm C++ fall/journal tổng hợp, event ordering/dedup/command và UI cảnh báo không có phiên đo. Script UI PPG chạy riêng. Chưa có thử mất nguồn phần cứng, nhận dạng ngã thực, độ chính xác người/pin/latency.
- **Content**: 33/33 unittest đạt09/11/2026 commit1fde7f0 gồm C++ fall/journal tổng hợp, event ordering/dedup/command và UI cảnh báo không có phiên đo. Script UI PPG chạy riêng. Chưa có thử mất nguồn phần cứng, nhận dạng ngã thực, độ chính xác người/pin/latency.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

#### Slide 22 - Kết luận và hướng phát triển
- **Audience move**: Hiểu bản cũ → hiểu hành vi hiện tại ở kết luận và hướng phát triển
- **Relationships**: order: kết quả hiện tại → kiểm chứng lỗi → tham chiếu/hiệu chuẩn → mở rộng vận hành
- **Composition**: một câu kết luận mạnh, ba bước tiếp theo, dòng cảm ơn ngắn; không dùng trang chỉ có “Cảm ơn”.
- **Title**: Kết luận và hướng phát triển
- **Core message**: Có chuỗi PPG theo phiên và cảnh báo MPU/SOS theo code
- **Content**: Có chuỗi PPG theo phiên và cảnh báo MPU/SOS theo code; lưu trướcACK, yêu cầu tắt được thiết bị xác nhận. Tiếp theo: thực nghiệm nguồn/mạng, ghi hoạt động thường ngày và hiệu chỉnh ngã, tham chiếu chỉ số và đánh giá vận hành.
- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: Lời nói bám slide hoàn thiện; tách phần nói khỏi nguồn/chi tiết phản biện. Giữ thuật toán, QoS, write concern đúng code; không invent thực nghiệm. Không có script literal đầu vào.
- **Total duration**: 825 giây, 13 phút45giây, phần nói chính.
- **Notes style**: Trang trọng vừa phải, tiếng Việt dễ trình bày.
- **Presentation purpose**: Giải thích thiết kế và mức độ hiện thực bằng code và test; nêu rõ giới hạn.
