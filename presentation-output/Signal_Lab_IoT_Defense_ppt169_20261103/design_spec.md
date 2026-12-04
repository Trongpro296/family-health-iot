<!-- ppt-master-schema: design-spec/v1 -->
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
| dashboard-demo.png | 1440 × 900 | 1.6 | Giới thiệu ứng dụng ở trang 2 và 15 | Screenshot | Hiển thị trọn khung ứng dụng cạnh chú thích native | no-crop | user | Existing | Screenshot web.py local đã chụp ngày 03/11; nguồn Minh họa, không phải phép đo người | none | local |

## IX. Content Outline

#### Slide 01 - Signal Lab

- **Audience move**: Chưa rõ vai trò → hiểu thu thập, lưu trữ và phân tích tín hiệu theo phiên.
- **Relationships**: membership: PPG và nhiệt độ thuộc phạm vi Signal Lab
- **Composition**: bìa mảng đỏ gợi mẫu, tên chính lớn, nhánh cảm biến → dữ liệu thu gọn; ảnh mạch chỉ khi có ảnh thật.
- **Title**: Signal Lab
- **Core message**: thu thập, lưu trữ và phân tích tín hiệu theo phiên.
- **Content**: tên đề tài đầy đủ; hook “Thu thập, lưu trữ và phân tích tín hiệu theo phiên”; `[Nhóm/thành viên]`, `[Giảng viên]`, `[Trường/học phần]`. ACK dành cho phần kỹ thuật. Giới hạn: tính năng có code; thông tin học thuật chưa có.
- **Fact IDs**: E01, E10, E18; cấu hình phiên, Collector/lưu trữ và `dashboard()`.

#### Slide 02 - Bài toán, mục tiêu và phạm vi

- **Audience move**: Chưa rõ vai trò → hiểu hệ thống giải quyết chuỗi thu–giữ–đọc dữ liệu, trong phạm vi nguyên mẫu nghiên cứu.
- **Relationships**: link: thu tín hiệu dẫn đến lưu, đọc và quan sát theo phiên; contrast: nguyên mẫu nghiên cứu và phạm vi y khoa
- **Composition**: đặt một ảnh dashboard hoặc mô hình thật cạnh phần bài toán/mục tiêu để giới thiệu sản phẩm sớm; chỉ giữ 2–3 ý và một dòng ranh giới phạm vi. Nếu dùng ảnh nguồn Minh họa, ghi rõ nguồn dữ liệu; khi chưa có ảnh, ghi “Cần bổ sung ảnh dashboard/mô hình”.
- **Title**: Bài toán, mục tiêu và phạm vi
- **Core message**: hệ thống giải quyết chuỗi thu–giữ–đọc dữ liệu, trong phạm vi nguyên mẫu nghiên cứu.
- **Content**: thu PPG/nhiệt độ; gián đoạn làm phát sinh nhu cầu lưu và gửi lại; quan sát/ước tính theo phiên; chưa xác nhận y khoa hoặc giám sát liên tục. Giới hạn: phạm vi đối chiếu code, chưa có số liệu nhu cầu xã hội hoặc khảo sát người dùng.
- **Fact IDs**: E01, E05, E16–E18, E20; firmware, `analyze()`, dashboard và kiểm tra UI. AppTest không thay thế screenshot.
- **Images**: dashboard-demo.png hiển thị đầy đủ, nhãn nguồn Minh họa đặt cạnh hình.

#### Slide 03 - Kiến trúc toàn hệ thống

- **Audience move**: Chưa rõ vai trò → hiểu dữ liệu, xác nhận và phân tích có vai trò riêng.
- **Relationships**: order: ESP32 → MQTT/TLS → Collector → MongoDB → Streamlit; link: ACK từ Collector về thiết bị sau lưu inbox
- **Composition**: sơ đồ toàn tuyến, nhãn raw/ACK/projection; nhánh ACK nét đứt; nhánh phân tích đặt cạnh web. Có thể đặt thumbnail cùng ảnh sản phẩm ở đầu ra dashboard nếu phù hợp; ảnh mở đầu ưu tiên slide 2, không thêm trang.
- **Title**: Kiến trúc toàn hệ thống
- **Core message**: dữ liệu, xác nhận và phân tích có vai trò riêng.
- **Content**: ESP32/LittleFS → MQTT/TLS → Collector → inbox/projection/Time-Series → web; ACK quay về; hai nhánh xử lý ở phía Python. Giới hạn: có mã triển khai; sơ đồ không chứng minh dịch vụ hiện đang online.
- **Fact IDs**: E03, E06–E11, E16, E18; `uploadSession()`, `received()`, `MongoStore`, `dashboard()`.

#### Slide 04 - Phần cứng và kết nối

- **Audience move**: Chưa rõ vai trò → hiểu hai cảm biến dùng bus chung, ESP32 điều khiển còi và thu theo phiên.
- **Relationships**: link: MAX30102 và MLX90614 dùng chung I2C tới ESP32; ESP32 điều khiển còi
- **Composition**: sơ đồ kết nối suy từ firmware; nhãn rõ đây là sơ đồ, không phải ảnh mô hình thực. Nếu có ảnh mạch, đặt cạnh phần kết nối chính.
- **Title**: Phần cứng và kết nối
- **Core message**: hai cảm biến dùng bus chung, ESP32 điều khiển còi và thu theo phiên.
- **Content**: MAX30102 `0x57`; MLX90614 `0x5A`; SDA21/SCL22, bus 100 kHz; còi GPIO25 kích LOW theo cấu hình. Giới hạn: chân/địa chỉ có code; điện áp cấp và cách lắp module thực chưa được ảnh xác nhận.
- **Fact IDs**: E02; hằng GPIO và `setup()`.

#### Slide 05 - Một phiên dữ liệu

- **Audience move**: Chưa rõ vai trò → hiểu phiên là đơn vị bảo toàn; gói chỉ là đơn vị truyền.
- **Relationships**: parent: phiên gồm 1500 cặp RED/IR; membership: 30 gói mỗi gói 50 cặp; link: 400 chuyển đổi và averaging 4 tạo đầu ra danh định 100 Hz
- **Composition**: một dải phiên phân thành gói; bốn con số trọng tâm, quan hệ 400/4 → 100 có nhãn cấu hình.
- **Title**: Một phiên dữ liệu
- **Core message**: phiên là đơn vị bảo toàn; gói chỉ là đơn vị truyền.
- **Content**: 1.500 cặp, 100 Hz đầu ra danh định, khoảng 15 giây; 30 × 50; 400 chuyển đổi/giây với averaging 4; nhiệt độ khoảng 1 Hz. Giới hạn: giá trị danh định từ cấu hình; chưa đo timing thực trên mạch trong lượt này.
- **Fact IDs**: E01; `FirmwareTypes.h:5–10`, `maxSensor.setup()`.

#### Slide 06 - Vòng đời thiết bị

- **Audience move**: Chưa rõ vai trò → hiểu thiết bị vận hành theo lượt, xử lý dữ liệu tồn trước lượt thu mới và kết thúc bằng sleep.
- **Relationships**: order: khởi động → xử lý tồn → chờ tiếp xúc → thu → lưu/truyền → sleep; link: lỗi thu quay lại chờ, tồn chưa hết chuyển sleep
- **Composition**: luồng trạng thái có nhánh quay lại ở lỗi thu và nhánh kết thúc khi backlog chưa hết.
- **Title**: Vòng đời thiết bị
- **Core message**: thiết bị vận hành theo lượt, xử lý dữ liệu tồn trước lượt thu mới và kết thúc bằng sleep.
- **Content**: boot/kiểm tra backlog; chờ tiếp xúc và thu; chuyển sang lưu/truyền; thu lại khi lỗi hoặc kết thúc lượt bằng sleep. Giới hạn: đã triển khai; hành vi trên mạch cần log thực.
- **Fact IDs**: E03, E05; `setup()`, `acquireSession()`, `resetCapture()`, `sleepWithSignal()`.

#### Slide 07 - LittleFS và phục hồi phiên

- **Audience move**: Chưa rõ vai trò → hiểu dữ liệu chỉ được bảo vệ qua mất nguồn sau bước ghi phiên hợp lệ.
- **Relationships**: order: RAM → tệp .tmp → kiểm tra CRC/cấu trúc → tệp .ready; contrast: RAM dở và phiên đã ghi hợp lệ
- **Composition**: vòng đời tệp, một ranh giới “đã ghi hoàn tất”; không dùng biểu tượng bảo đảm mất điện mọi thời điểm.
- **Title**: LittleFS và phục hồi phiên
- **Core message**: dữ liệu chỉ được bảo vệ qua mất nguồn sau bước ghi phiên hợp lệ.
- **Content**: RAM → `.tmp` → kiểm tra CRC/cấu trúc → `.ready`; khôi phục tệp hoàn chỉnh khi khởi động; giữ phiên hợp lệ để replay; RAM dở có thể mất. Giới hạn: code và test định danh replay; chưa kiểm thử cắt nguồn phần cứng.
- **Fact IDs**: E04; `sessionValid()`, `commitSession()`, `recoverTemporaryFiles()`.

#### Slide 08 - MQTT/TLS và hợp đồng gói tin

- **Audience move**: Chưa rõ vai trò → hiểu hợp đồng gói tin quy định nội dung trao đổi, topic, QoS và bảo mật từng chiều.
- **Relationships**: link: raw từ thiết bị tới Collector qua broker; ACK từ Collector trở về thiết bị; membership: identity và dữ liệu thuộc payload
- **Composition**: hai chiều topic + đoạn payload rút gọn; không dán toàn bộ mảng 50 mẫu.
- **Title**: MQTT/TLS và hợp đồng gói tin
- **Core message**: hợp đồng gói tin quy định nội dung trao đổi, topic, QoS và bảo mật từng chiều.
- **Content**: `iot/<id>/raw`, `iot/<id>/ack`; device/session/batch/sample_count; raw QoS0, ACK publish QoS1; TLS xác minh CA và cần đồng hồ. Giới hạn: có triển khai; không vẽ cả pipeline QoS1; không suy NTP thành timestamp UTC của mẫu.
- **Fact IDs**: E07–E09; `makePayload()`, `networkReady()`, `validate()`, `acknowledgement()`.

#### Slide 09 - Gửi lại an toàn nhờ lưu trước ACK

- **Audience move**: Chưa rõ vai trò → hiểu aCK ứng dụng chỉ phát sau lưu inbox; gửi lại được nhận diện theo nội dung.
- **Relationships**: order: kiểm tra → lưu inbox → phát ACK → projection; link: ACK mất dẫn tới retry; contrast: cùng digest và xung đột digest
- **Composition**: sequence ESP32–Broker–Collector–MongoDB, đánh dấu vị trí dữ liệu được lưu và ACK bị mất; nhánh retry quay về.
- **Title**: Gửi lại an toàn nhờ lưu trước ACK
- **Core message**: ACK ứng dụng chỉ phát sau lưu inbox; gửi lại được nhận diện theo nội dung.
- **Content**: save → ACK → projection; timeout/retry; cùng identity/digest ACK lại; cùng identity khác digest bị từ chối. Giới hạn: thứ tự lưu/ACK theo code, test định danh đã chạy; chưa xác nhận lỗi journal/replication thật. `w=1,j=True` không gọi là majority.
- **Fact IDs**: E06–E11; `received()`, `save_raw()`, `validate()` và test retry.

#### Slide 10 - MongoDB và đường đọc dữ liệu

- **Audience move**: Chưa rõ vai trò → hiểu inbox bảo toàn nguồn, Time-Series phục vụ truy vấn, kết quả xử lý được tách riêng.
- **Relationships**: link: raw_inbox → raw_timeseries; membership: processed_timeseries, processed_registry và quarantine có vai trò tách biệt
- **Composition**: mô hình collection với nhãn vai trò; không ERD SQL, không vẽ khóa ngoại.
- **Title**: MongoDB và đường đọc dữ liệu
- **Core message**: inbox bảo toàn nguồn, Time-Series phục vụ truy vấn, kết quả xử lý được tách riêng.
- **Content**: năm collection; inbox → projection → raw TS; processed TS/registry/quarantine; TTL 7 ngày và một Collector. Giới hạn: có triển khai; reader loại trùng `batch_id`; không tuyên bố exactly-once toàn hệ thống.
- **Fact IDs**: E10–E12; `MongoStore.setup()`, `project_pending()`, `packets()`, config.

#### Slide 11 - Giữ dữ liệu gốc để phân tích và đối chiếu

- **Audience move**: Chưa rõ vai trò → hiểu giữ raw làm nguồn chung để quan sát, biến đổi và đối chiếu ước tính mà không ghi đè.
- **Relationships**: parent: raw là nguồn của nhánh khảo sát và nhánh ước tính; contrast: lưu processed riêng và phân tích khi xem
- **Composition**: raw ở điểm xuất phát, hai nhánh có nhãn mục đích và nơi nhận kết quả; chữ ngắn, ưu tiên quan hệ thay cho danh sách phép biến đổi.
- **Title**: Giữ dữ liệu gốc để phân tích và đối chiếu
- **Core message**: giữ raw làm nguồn chung để quan sát, biến đổi và đối chiếu ước tính mà không ghi đè.
- **Content**: dữ liệu gốc đi vào hai nhánh; tiền xử lý khảo sát lưu riêng; ước tính khi xem dùng raw và không tự lưu; Min–Max không đưa vào AC/DC. Giới hạn: có triển khai; test giữ raw đã chạy ở lượt phân tích ngày 03/11.
- **Fact IDs**: E14, E16, E18; `transform()`, `preprocess.main()`, `analyze()`, `dashboard()`.

#### Slide 12 - Tái dựng và kiểm tra chất lượng phiên

- **Audience move**: Chưa rõ vai trò → hiểu đủ số mẫu là điều kiện cấu trúc, chưa đủ để báo chỉ số.
- **Relationships**: order: sắp index → loại trùng → phát hiện gap → kiểm tra tín hiệu; contrast: đủ mẫu và đạt chất lượng
- **Composition**: so sánh chuỗi đủ và chuỗi có khoảng trống, dẫn sang cổng chất lượng. Nếu có sóng, gắn nhãn tổng hợp.
- **Title**: Tái dựng và kiểm tra chất lượng phiên
- **Core message**: đủ số mẫu là điều kiện cấu trúc, chưa đủ để báo chỉ số.
- **Content**: sắp theo index; loại trùng, phát hiện gap/segment; không nội suy PPG thiếu; quality gate sau tái dựng. Giới hạn: ca bỏ 50 mẫu còn 1.450, phát hiện gap đã chạy; không gọi là lỗi cảm biến thực.
- **Fact IDs**: E13, E15, E19; `frames()` và test thiếu một gói.

#### Slide 13 - Ước tính nhịp mạch

- **Audience move**: Chưa rõ vai trò → hiểu báo nhịp khi phát hiện đỉnh và tự tương quan đồng thuận.
- **Relationships**: order: lọc → dò đỉnh và tự tương quan → đối chiếu → báo nhịp hoặc lý do từ chối
- **Composition**: sơ đồ xử lý và một công thức; waveform minh họa chỉ được gắn là tổng hợp hoặc dữ liệu thực có nguồn.
- **Title**: Ước tính nhịp mạch
- **Core message**: báo nhịp khi phát hiện đỉnh và tự tương quan đồng thuận.
- **Content**: bỏ nền/lọc; dò đỉnh và tự tương quan để đối chiếu; BPM = 60/median(IBI); không đồng thuận thì trả lý do thay vì báo số. Giới hạn: baseline code hiện có, test 45/80/120/150 bpm đã chạy; không gọi là Elgendi/MSPTD hoặc độ chính xác trên người.
- **Fact IDs**: E15; `estimate_ppg()` và các test sóng biết trước.
- **Mathematical content**: BPM = 60 / median(IBI)

#### Slide 14 - SpO₂ thử nghiệm và nhiệt độ bề mặt

- **Audience move**: Chưa rõ vai trò → hiểu giá trị tính được phải đi kèm phương pháp và giới hạn.
- **Relationships**: contrast: SpO₂ thử nghiệm và nhiệt độ bề mặt; link: AC/DC red và IR tạo R; lần đọc nhiệt độ phân biệt tạo trung vị
- **Composition**: hai vùng nội dung với một công thức R; trạng thái “chưa hiệu chuẩn” đặt cạnh SpO₂, không chôn trong footer.
- **Title**: SpO₂ thử nghiệm và nhiệt độ bề mặt
- **Core message**: giá trị tính được phải đi kèm phương pháp và giới hạn.
- **Content**: R = (ACred/DCred)/(ACir/DCir); SpO₂ chỉ khi đạt gate, chưa hiệu chuẩn; nhiệt độ là trung vị lần đọc phân biệt; không thay thế thân nhiệt. Giới hạn: test công thức và median đạt; `spo2_valid` không phải clinical valid; chưa hiệu chuẩn.
- **Fact IDs**: E16, E17; `estimate_ppg()`, `temperature_summary()`.
- **Mathematical content**: R = (ACred/DCred)/(ACir/DCir)

#### Slide 15 - Dashboard và trải nghiệm sử dụng

- **Audience move**: Chưa rõ vai trò → hiểu chọn một phiên và xem dữ liệu, kết quả, lý do chất lượng cùng nhau.
- **Relationships**: order: chọn nguồn/thiết bị/phiên → xem chỉ số và dữ liệu → xuất kết quả
- **Composition**: screenshot ứng dụng thật, crop vào ba chỉ số + sóng, chỉ 2–3 chú thích; nếu dùng demo ghi lớn “Nguồn Minh họa — không phải phép đo người”.
- **Title**: Dashboard và trải nghiệm sử dụng
- **Core message**: chọn một phiên và xem dữ liệu, kết quả, lý do chất lượng cùng nhau.
- **Content**: nguồn/thiết bị/phiên; ba thẻ; ba tab; xuất CSV/JSON và nhãn dữ liệu đã thu. Giới hạn: script UI chạy được; chưa chụp screenshot, chưa có phiên MongoDB thật được cung cấp.
- **Fact IDs**: E18, E20; `dashboard()` và AppTest.
- **Images**: dashboard-demo.png hiển thị đầy đủ, nhãn nguồn Minh họa đặt cạnh hình.

#### Slide 16 - Quy trình kiểm chứng toàn tuyến

- **Audience move**: Chưa rõ vai trò → hiểu muốn kiểm chứng toàn tuyến phải đối chiếu cùng session_id qua bốn điểm.
- **Relationships**: order: Serial → Collector → MongoDB → dashboard; link: cùng session_id liên kết bốn điểm kiểm chứng
- **Composition**: ưu tiên bộ ảnh/log cùng phiên thật; hiện chưa có nên dùng checklist bốn điểm và walkthrough, nhãn “Quy trình dự kiến — chưa xác minh phần cứng”.
- **Title**: Quy trình kiểm chứng toàn tuyến
- **Core message**: muốn kiểm chứng toàn tuyến phải đối chiếu cùng session_id qua bốn điểm.
- **Content**: capture/flash/ACK trong Serial; batch/session trong Collector; 30 gói ở MongoDB; 1.500 cặp trên web. Giới hạn: kịch bản đề xuất; không ghi đã chạy thành công.
- **Fact IDs**: E21; hướng dẫn firmware và kế hoạch kiểm thử, chưa có log thực nghiệm.

#### Slide 17 - Kiểm thử, kết quả và giới hạn bằng chứng

- **Audience move**: Chưa rõ vai trò → hiểu phần mềm có bằng chứng chạy lại; phần cứng và hiệu chuẩn còn cần đánh giá.
- **Relationships**: contrast: kết quả kiểm thử phần mềm đã chạy, nhánh có trong code, thực nghiệm chưa đánh giá
- **Composition**: bảng ba hàng “đã chạy phần mềm / code có nhánh / chưa đánh giá”, có ngày và commit.
- **Title**: Kiểm thử, kết quả và giới hạn bằng chứng
- **Core message**: phần mềm có bằng chứng chạy lại; phần cứng và hiệu chuẩn còn cần đánh giá.
- **Content**: 25 unittest + UI đạt ngày 03/11; kiểm tra cấu trúc/sóng tổng hợp/median; phần cứng chưa xác minh; không có số liệu sai số người, pin hoặc độ trễ toàn tuyến. Giới hạn: kết quả thực của lượt này, không sao chép trạng thái 02/11 thành chạy mới.
- **Fact IDs**: E19–E22, log mới trong analysis.

#### Slide 18 - Kết luận và hướng phát triển

- **Audience move**: Chưa rõ vai trò → hiểu đã nối chuỗi thu–giữ–phân tích theo phiên; bước tiếp theo là kiểm chứng có hệ thống.
- **Relationships**: order: kết quả hiện tại → kiểm chứng lỗi → tham chiếu/hiệu chuẩn → mở rộng vận hành
- **Composition**: một câu kết luận mạnh, ba bước tiếp theo, dòng cảm ơn ngắn; không dùng trang chỉ có “Cảm ơn”.
- **Title**: Kết luận và hướng phát triển
- **Core message**: đã nối chuỗi thu–giữ–phân tích theo phiên; bước tiếp theo là kiểm chứng có hệ thống.
- **Content**: giá trị lưu trước ACK; phân tích có lý do từ chối; ưu tiên thử lỗi/tham chiếu/hiệu chuẩn; mở rộng vận hành sau kiểm thử. Giới hạn: tổng hợp code + test; không tuyên bố sản phẩm y tế hoàn thiện.
- **Fact IDs**: E03–E21; kết luận theo phạm vi đã chứng minh. Các hướng phát triển được gắn nhãn đề xuất.

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: Lời nói bám slide hoàn thiện; tách phần nói khỏi nguồn/chi tiết phản biện. Giữ thuật toán, QoS, write concern đúng code; không invent thực nghiệm. Không có script literal đầu vào.
- **Total duration**: 805 giây, 13 phút 25 giây, phần nói chính.
- **Notes style**: Trang trọng vừa phải, tiếng Việt dễ trình bày.
- **Presentation purpose**: Giải thích thiết kế và mức độ hiện thực bằng code và test; nêu rõ giới hạn.
