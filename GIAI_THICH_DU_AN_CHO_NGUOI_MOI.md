# SIGNAL LAB — GIẢI THÍCH DỰ ÁN CHO NGƯỜI MỚI BẮT ĐẦU (TỪ ZERO ĐẾN NẮM RÕ)

> **Thông tin đề tài:** Báo cáo Bài tập lớn • Mã học phần: **INT14149 (IoT và ứng dụng)**  
> **Khoa:** Công nghệ Thông tin 1 — **Học viện Công nghệ Bưu chính Viễn thông (PTIT)**  
> **Giảng viên hướng dẫn:** TS. Nguyễn Tài Tuyên  
> **Thời gian:** Hà Nội • 11/2026  
> **Dành cho:** Người mới tiếp nhận dự án, thành viên nhóm, hoặc bất kỳ ai muốn hiểu dự án này làm gì mà không cần có sẵn kiến thức chuyên sâu về IoT hay lập trình nhúng.

---

## 1. Nói ngắn gọn: Dự án này là cái gì?

Hãy tưởng tượng bạn đang chăm sóc một người lớn tuổi hoặc một bệnh nhân ở nhà:
- Bạn muốn theo dõi sức khỏe của họ định kỳ (nhịp tim, nồng độ oxy trong máu SpO₂, nhiệt độ cơ thể).
- Bạn lo lắng họ có thể bị té ngã hoặc đột quỵ, gặp sự cố nguy cấp khi ở một mình.
- Bạn muốn hẹn giờ: cứ 8 giờ sáng là thiết bị kêu còi nhắc họ đặt tay vào đo.
- Mọi dữ liệu đo và cảnh báo khẩn cấp đều được tự động gửi qua Internet về máy tính của bác sĩ hoặc người thân để xem biểu đồ và theo dõi.

👉 **Signal Lab** chính là hệ thống giải quyết trọn vẹn bài toán đó: bao gồm **một chiếc máy cầm tay/đeo cổ (ESP32 kèm cảm biến)** kết nối với **một máy chủ đám mây** và **một trang web theo dõi trực quan**.

---

## 2. Hệ thống gồm những thành phần nào?

Hệ thống được chia làm 3 khối chính cực kỳ dễ hình dung:

```
+-------------------------------------------------------------+
|  1. THIẾT BỊ CẦM TAY / ĐEO CỔ (ESP32)                        |
|  - Cảm biến tim mạch (MAX30102)                              |
|  - Cảm biến nhiệt độ không tiếp xúc (GY-906)                 |
|  - Cảm biến chuyển động & ngã (MPU6050)                      |
|  - Nút bấm SOS, Còi Buzzer, Hệ thống 3 đèn LED trạng thái    |
+------------------------------+------------------------------+
                               |  Gửi dữ liệu qua WiFi / Internet (MQTT TLS)
                               v
+------------------------------+------------------------------+
|  2. MÁY CHỦ TRUNG TÂM (Backend)                             |
|  - Python Collector (Bộ thu nhận & bảo vệ dữ liệu)           |
|  - MongoDB (Kho lưu trữ đĩa bền vững)                        |
|  - Background Worker (Bộ quét lịch chạy ngầm 15s/lần)        |
+------------------------------+------------------------------+
                               |  Hiển thị & Điều khiển
                               v
+------------------------------+------------------------------+
|  3. TRANG WEB THEO DÕI (Streamlit Web Dashboard)             |
|  - Tab 1: Tổng quan (Nhịp tim, SpO2, Nhiệt độ)               |
|  - Tab 2: Lịch đo (Tạo lịch nhắc hẹn)                        |
|  - Tab 3: Thông báo (Cảnh báo ngã, SOS khẩn cấp)             |
|  - Tab 4: Dữ liệu (Biểu đồ sóng mạch đập, xuất CSV/JSON)     |
+-------------------------------------------------------------+
```

### Chi tiết các linh kiện phần cứng (Cực kỳ trực quan):
1. **Bộ não trung tâm — ESP32:** Một vi điều khiển nhỏ bằng bao diêm nhưng có sẵn WiFi, Bluetooth và chip xử lý 2 nhân mạnh mẽ.
2. **Cảm biến nhịp tim & Oxy máu — MAX30102:** Chính là cái đèn đỏ chớp chớp giống như chiếc kẹp ngón tay bạn thường thấy trong bệnh viện. Nó chiếu tia sáng xuyên qua da đầu ngón tay để bắt nhịp đập của mạch máu (gọi là tín hiệu quang học **PPG**).
3. **Cảm biến nhiệt độ không tiếp xúc — GY-906 (MLX90614):** Giống như chiếc súng đo nhiệt kế hồng ngoại bắn vào trán thời Covid. Bạn chỉ cần hướng cảm biến vào da là đo được nhiệt độ mà không cần chạm trực tiếp.
4. **Cảm biến chuyển động — MPU (MPU6050):** Giống cảm biến xoay màn hình trên điện thoại, nhận biết được góc nghiêng, gia tốc chuyển động và cú va chạm khi người đeo bị ngã.
   > **Vị trí đeo:** Thiết bị được thiết kế tối ưu khi **đeo trước ngực/cổ (Pendant)** giúp đo gia tốc rơi tự do và lật góc cơ thể chính xác nhất, tránh báo động giả khi vung tay như vòng đeo tay.
5. **Nút nhấn khẩn cấp SOS (GPIO 33):** Nút bấm vật lý dành cho người dùng bấm một cái là hệ thống phát báo động ngay lập tức.
6. **Còi Buzzer (GPIO 25):** Phát ra tiếng kêu bíp bíp để nhắc lịch đo hoặc hú to khi có báo động ngã/SOS.
7. **Hệ thống 3 đèn LED báo trạng thái:**
   - **LED Đỏ (GPIO 26):** Cảnh báo nguy hiểm / nhấp nháy trong 6 giây chờ hủy khi nghi ngã.
   - **LED Xanh lá (GPIO 27):** Thiết bị sẵn sàng, kết nối mạng tốt.
   - **LED Xanh lam (GPIO 32):** Đang truyền dữ liệu qua Internet.

---

## 3. Một ngày hoạt động của hệ thống diễn ra như thế nào?

Để hiểu dự án, hãy theo dõi 3 tình huống đời thực sau:

### Tình huống A: Một ca đo sức khỏe bình thường (15 giây)
1. **Nhắc nhở:** Đúng 8h00 sáng, trang web kích hoạt lịch hẹn. Còi trên thiết bị cầm tay kêu *"bíp... bíp..."* trong 10 giây để nhắc: *"Bác ơi đến giờ đo rồi!"*.
2. **Tiến hành đo:** Người dùng bấm nút RESET trên mạch, đặt ngón tay lên cảm biến MAX30102.
3. **Thu thập dữ liệu:** Trong vòng đúng **15 giây**, thiết bị sẽ đo liên tục **1.500 điểm dữ liệu ánh sáng** (tần số 100 Hz) và nhiệt độ bề mặt cơ thể.
4. **Gửi lên máy chủ:** ESP32 gom 1.500 điểm này chia làm 30 gói nhỏ gửi qua WiFi lên máy chủ.
5. **Xem kết quả trên Web:** Người thân mở web sẽ thấy ngay:
   - **Nhịp mạch:** ví dụ `72 bpm` (nhịp/phút).
   - **SpO₂ (Oxy máu):** ví dụ `98%`.
   - **Nhiệt độ:** ví dụ `36.5 °C`.
   - Cùng đồ thị sóng mạch đập nhấp nhô theo thời gian thực.

---

### Tình huống B: Người già bị trượt chân ngã trong nhà
1. **Phát hiện cú ngã:** Cảm biến MPU trên thiết bị nhận diện được chuỗi 4 chuyển động bất thường liên tiếp:
   *(1) Rơi tự do rất nhanh → (2) Va chạm mạnh xuống sàn → (3) Cơ thể lật nghiêng → (4) Nằm bất động.*
2. **Cơ chế chống báo động giả (6 giây chờ):** 
   - Đèn LED đỏ trên máy nhấp nháy liên tục trong 6 giây.
   - *Nếu chỉ vô tình làm rơi máy xuống giường:* Người dùng chỉ việc bấm giữ nút SOS trong 2 giây để hủy báo động, không làm phiền ai.
   - *Nếu ngã thật và bị ngất:* Sau 6 giây không ai bấm hủy, còi sẽ tự động hú to hết cỡ, đồng thời thiết bị lập tức gửi tin nhắn khẩn cấp lên máy chủ: **"CẢNH BÁO: PHÁT HIỆN NGHI NGÃ TẠI THIẾT BỊ 01!"**.
3. **Cảnh báo trên Web:** Màn hình web của bác sĩ/người thân lập tức hiện thông báo đỏ rực kèm chuông cảnh báo để kịp thời đến cứu hộ.

---

### Tình huống C: Người dùng bấm nút cứu nạn SOS
- Bất cứ khi nào cảm thấy khó thở, đau tim hoặc gặp nguy hiểm, người dùng chỉ cần **nhấn nút SOS** trên máy.
- Hệ thống sẽ phát báo động khẩn cấp ngay tức khắc (không cần chờ 6 giây như phát hiện ngã).
- **Đặc biệt:** Nếu lúc đó máy đang bận đo nhịp tim dở dang, máy sẽ **hủy ngay việc đo tim** để nhường 100% quyền ưu tiên phát tín hiệu cầu cứu SOS.

---

## 4. Những điểm "ăn tiền" nhất về kỹ thuật của dự án là gì?

Nếu ai đó hỏi bạn: *"Dự án này có gì hay hơn các mạch Arduino đo nhịp tim đơn giản trên mạng?"*, đây là 4 điểm kỹ thuật xuất sắc nhất bạn có thể tự hào trả lời:

### 1. Cơ chế "Lưu trước — Xác nhận sau" (Không bao giờ mất dữ liệu)
- Các dự án thông thường: Đo xong gửi bừa qua mạng, nếu rớt WiFi là mất vĩnh viễn dữ liệu phiên đo đó.
- **Signal Lab làm khác:** Đo xong, ESP32 ghi ngay dữ liệu vào bộ nhớ Flash nội bộ của con chip (LittleFS). Sau đó gửi từng gói lên máy chủ. Máy chủ nhận được, lưu an toàn vào ổ cứng cơ sở dữ liệu (`w=1, j=True`) xong xuôi mới gửi giấy biên nhận (gọi là mã **ACK**) về cho ESP32. Đủ 30 mã ACK thì ESP32 mới xóa file trong máy. Nếu đang gửi mà mất mạng, dữ liệu vẫn nằm nguyên trong máy, khi có mạng lại nó sẽ tự động gửi bù (Replay)!

### 2. Tôn trọng dữ liệu gốc (Raw Data)
- Hệ thống không vội vàng làm tròn số hay đoán mò. 1.500 điểm ánh sáng từ mạch máu được giữ nguyên bản 100% trong cơ sở dữ liệu. Nhờ đó, các bác sĩ hay nhà khoa học dữ liệu sau này có thể tải file CSV về để chạy các thuật toán AI phức tạp hơn mà không sợ dữ liệu bị bóp méo.

### 3. Thuật toán phát hiện ngã 4 pha thông minh
- Rất nhiều thiết bị trên thị trường bị lỗi "vung tay mạnh cũng kêu ngã, ngồi phịch xuống ghế cũng kêu ngã". Signal Lab bắt buộc phải trải qua đủ 4 pha (Rơi → Va đập → Đổi hướng → Bất động) và cho 6 giây đệm để hủy báo động giả.

### 4. Hệ thống chạy ngầm độc lập (Background Worker)
- Bạn không cần phải mở web 24/24. Phần mềm Backend chạy ngầm trên máy chủ cứ 15 giây lại kiểm tra lịch hẹn một lần và tự động đánh thức còi trên thiết bị của người bệnh đúng giờ hẹn.

---

## 5. Bảng tra cứu thuật ngữ (Dịch từ "tiếng kỹ thuật" sang "tiếng đời thường")

| Thuật ngữ | Tiếng kỹ thuật là gì? | Hiểu nôm na là gì? |
|---|---|---|
| **ESP32** | Vi điều khiển SoC tích hợp WiFi/BLE | "Bộ não" của chiếc máy cầm tay. |
| **PPG (Photoplethysmography)** | Quang thể tích đồ | Cách đo mạch máu bằng ánh sáng (đèn LED chiếu qua da, máu chảy nhiều hay ít sẽ hấp thụ ánh sáng khác nhau). |
| **SpO₂** | Độ bão hòa oxy trong máu ngoại vi | Tỷ lệ phần trăm hồng cầu đang chở oxy. Người khỏe mạnh thường từ 95% - 100%. |
| **MQTT + TLS** | Giao thức truyền tin có mã hóa bảo mật | Giống như gửi thư bảo đảm qua bưu điện có dán tem niêm phong chống nhìn trộm. |
| **LittleFS** | Hệ thống tệp trên chip nhớ Flash | Chiếc "thẻ nhớ mini" gắn liền bên trong ESP32 để lưu dữ liệu khi mất mạng. |
| **ACK (Acknowledgement)** | Bản tin báo nhận tầng ứng dụng | Giống như "tin nhắn đã nhận" hoặc "chữ ký nhận hàng" của shiper. |
| **MongoDB** | Cơ sở dữ liệu NoSQL lưu dạng tài liệu | "Ngăn tủ hồ sơ" điện tử trên máy tính, lưu trữ dữ liệu đo và lịch hẹn. |
| **Streamlit** | Thư viện Python tạo giao diện web nhanh | Phần mềm giúp vẽ ra trang web đẹp mắt có biểu đồ và nút bấm mà không cần học lập trình web phức tạp (HTML/CSS/JS). |

---

## 6. Hướng dẫn trải nghiệm nhanh trong 1 phút (Không cần phần cứng)

Nếu bạn chưa có sẵn mạch ESP32 trên bàn nhưng muốn xem dự án hoạt động ra sao:
1. Mở thư mục `d:\Project\IOT\iot_lab`
2. Nhấp đúp chuột vào file [**`run.bat`**](file:///d:/Project/IOT/iot_lab/run.bat)
3. Trình duyệt web sẽ tự động mở lên tại địa chỉ `http://localhost:8501`.
4. Ở cột bên trái, mục **Nguồn dữ liệu**, chọn **"Minh họa"**:
   - Bạn có thể khám phá cả 4 Tab: xem nhịp tim đập, xem thử bảng lịch đo, xem cảnh báo SOS mô phỏng và bấm tải thử file dữ liệu CSV!

---

## 7. Cấu trúc thư mục dự án (Để biết file nào nằm ở đâu)

Khi mở thư mục dự án `d:\Project\IOT`, bạn sẽ thấy các phần chính sau:

```text
d:\Project\IOT
│
├── firmware/                       # Chứa mã nguồn nạp vào con chip ESP32
│   └── HealthRawDirect/
│       ├── HealthRawDirect.ino     # File code chính của ESP32 (viết bằng C++/Arduino)
│       ├── WiFiConfig.h            # Nơi điền tên WiFi và mật khẩu nhà bạn
│       └── MqttCloud.h             # Cấu hình địa chỉ máy chủ gửi dữ liệu
│
├── iot_lab/                        # Chứa toàn bộ chương trình chạy trên máy tính (Python)
│   ├── web.py                      # Trang web hiển thị biểu đồ và chỉ số (Streamlit)
│   ├── collector.py                # Chương trình chạy ngầm nhận dữ liệu từ ESP32 lưu vào DB
│   ├── physiology.py               # Thuật toán tính nhịp tim BPM và SpO2 từ tín hiệu thô
│   ├── storage.py                  # Các hàm kết nối và lưu vào MongoDB
│   ├── simulate.py                 # File giả lập phát tín hiệu (để test khi không có mạch thật)
│   ├── run.bat                     # Nhấp đúp vào đây để bật Web nhanh
│   └── run_collector.bat           # Nhấp đúp vào đây để bật bộ thu dữ liệu Collector
│
└── presentation-output/            # Chứa slide thuyết trình (.pptx) và kịch bản thuyết trình
    └── Signal_Lab_12_Trang_KhongNotes/
        └── Speaker_Notes_12_Trang_VanNoi.md   # Lời thoại thuyết trình 12 slide
```

---

## 8. Các câu hỏi thường gặp khi bảo vệ đồ án (FAQ)

**Câu 1: Dự án này có dùng được trong bệnh viện để chữa bệnh không?**
> *Trả lời:* Chưa. Đây là nguyên mẫu nghiên cứu kỹ thuật IoT. Các công thức tính SpO₂ và nhịp tim được xây dựng theo lý thuyết quang học và cần được hiệu chuẩn (calibrate) với các máy y tế chuyên dụng tiền tỷ trước khi được phép dùng trong lâm sàng y tế.

**Câu 2: Tại sao ESP32 không dùng chế độ ngủ sâu (Deep Sleep) để tiết kiệm pin?**
> *Trả lời:* Vì hệ thống có chức năng **phát hiện ngã liên tục** và **nút bấm khẩn cấp SOS**. Nếu cho ESP32 ngủ sâu, nó sẽ ngắt điện cảm biến MPU và không thể bắt kịp cú ngã tức thì của người bệnh. Do đó, thiết bị luôn ở trạng thái trực chiến (Active Monitoring).

**Câu 3: Nếu mất điện hoặc mất WiFi thì dữ liệu có bị mất không?**
> *Trả lời:* Hoàn toàn không mất. Dữ liệu đo xong được ghi bền vững vào chip nhớ Flash của ESP32. Khi có mạng trở lại, nó sẽ tự động gửi bù lên server rồi mới xóa trong máy.

**Câu 4: Làm sao phân biệt được việc người dùng làm rơi máy với người dùng bị ngã thật?**
> *Trả lời:* Nhờ vào **cơ chế 6 giây chờ hủy**. Khi phát hiện nghi ngã, đèn đỏ chớp 6 giây. Nếu chỉ làm rơi máy, người dùng nhấn giữ nút SOS 2 giây là hủy báo động ngay. Nếu sau 6 giây bất tỉnh không ai hủy, còi mới hú và phát tín hiệu cứu hộ lên web.

---

*Tài liệu này được biên soạn ngắn gọn, chuẩn xác theo slide và mã nguồn mới nhất (commit `25787c0`), giúp bạn tự tin nắm bắt toàn bộ dự án chỉ sau 10 phút đọc!*
