# Kịch Bản Thuyết Trình Báo Cáo Bài Tập Lớn IoT (12 Trang)
**Đề tài:** Hệ thống IoT thu thập và phân tích tín hiệu Signal Lab (PPQ & Nhiệt độ)  
**Giảng viên hướng dẫn:** TS. Nguyễn Tài Tuyên  
**Học viện Công nghệ Bưu chính Viễn thông — Khoa CNTT 1**  
**Tổng thời lượng dự kiến:** 10 – 12 phút (trung bình ~1 phút/slide)

---

## Slide 01 — Trang Bìa
*(Thời lượng: ~40 giây)*

> **[Lời chào & Giới thiệu ban đầu]**
> 
> "Kính thưa thầy TS. Nguyễn Tài Tuyên cùng toàn thể các bạn sinh viên có mặt trong buổi báo cáo hôm nay.
> 
> Đại diện cho nhóm, em xin phép được trình bày báo cáo bài tập lớn môn **IoT và ứng dụng**, mã học phần INT14149, với đề tài: **'Hệ thống IoT thu thập và phân tích tín hiệu Signal Lab — Thu thập, lưu trữ và phân tích tín hiệu PPG & nhiệt độ theo phiên'**.
> 
> Hệ thống của chúng em được xây dựng trên nền tảng phần cứng **ESP32**, truyền thông bảo mật qua giao thức **MQTT mã hóa TLS**, lưu trữ dữ liệu bền vững trên cơ sở dữ liệu thời gian thực **MongoDB**, và trực quan hóa phân tích thông qua giao diện web **Streamlit**.
> 
> Sau đây, em xin phép được đi thẳng vào bài toán thực tế và mục tiêu thiết kế của nhóm."

---

## Slide 02 — Bài Toán, Mục Tiêu và Phạm Vi
*(Thời lượng: ~1 phút)*

> **[Đặt vấn đề & Điểm nhấn cốt lõi]**
> 
> "Thưa thầy và các bạn, trong các bài toán đo tín hiệu sinh hiệu IoT hiện nay, thách thức lớn nhất không chỉ là đọc cảm biến, mà là: **Làm sao bảo toàn được dữ liệu thô nguyên bản khi đường truyền mạng chập chờn, và làm sao phân biệt rõ ràng giữa tín hiệu thật với nhiễu?**
> 
> Xuất phát từ thực tế đó, mục tiêu của Signal Lab tập trung vào ba trọng tâm:
> 1. **Thu thập tín hiệu quang học PPG và nhiệt độ theo từng phiên đo độc lập**: Đảm bảo toàn vẹn dữ liệu từ lúc lấy mẫu cho đến khi lưu trữ.
> 2. **Giám sát an toàn chuyển động liên tục**: Tích hợp cảm biến quán tính MPU và nút bấm khẩn cấp SOS để phát hiện sự cố nguy hiểm như ngã hoặc người dùng cần trợ giúp.
> 3. **Theo dõi và tương tác chủ động trên Web**: Người dùng có thể đặt lịch nhắc đo theo giờ, nhận thông báo cảnh báo tức thì, và kiểm tra biểu đồ trực quan như hình ảnh giao diện thực tế mà nhóm đang chiếu ở bên phải.
> 
> Em cũng xin làm rõ phạm vi: Hệ thống được xây dựng dưới góc độ **kỹ thuật thu thập và phân tích dữ liệu IoT**. Các chỉ số nhịp tim hay SpO₂ ước tính là số liệu tham khảo nghiên cứu, hệ thống không đóng vai trò chẩn đoán y tế lâm sàng.
> 
> Để hiện thực hóa mục tiêu này, nhóm đã thiết kế kiến trúc hệ thống như ở slide tiếp theo."

---

## Slide 03 — Kiến Trúc Toàn Hệ Thống
*(Thời lượng: ~1 phút 15 giây)*

> **[Trình bày luồng dữ liệu — Chỉ tay vào sơ đồ từ trái sang phải]**
> 
> "Nhìn trên sơ đồ tổng thể, dữ liệu sẽ chảy tuần tự qua 5 tầng:
> 
> 1. **Bắt đầu từ phía thiết bị ESP32**: Thiết bị trực tiếp đọc cảm biến. Khi mất kết nối Internet, ESP32 sẽ ghi tạm dữ liệu an toàn vào bộ nhớ nội bộ LittleFS hoặc NVS.
> 2. **Tầng truyền thông MQTT qua Internet**: Sử dụng đường truyền bảo mật TLS, xác thực chứng chỉ CA nghiêm ngặt để chống giả mạo gói tin.
> 3. **Python Collector đóng vai trò Backend**: Đây là hạt nhân điều phối. Collector tiếp nhận gói tin, kiểm tra tính toàn vẹn (checksum, thứ tự gói), và thực hiện quy tắc then chốt: **Chỉ phản hồi ACK cho ESP32 sau khi đã ghi bền vững vào MongoDB với xác nhận ghi `w=1, j=True`**. Nhờ đó, nếu server chưa lưu đĩa thành công, ESP32 tuyệt đối không xóa dữ liệu gốc.
> 4. **MongoDB đóng vai trò lưu trữ**: Phân tách rõ ràng giữa bảng nhận thô `raw_inbox`, bảng chuỗi thời gian `timeseries`, và bảng quản lý sự kiện/lịch đo.
> 5. **Streamlit Web App**: Đọc dữ liệu từ MongoDB để phục vụ người dùng cuối.
> 
> Đặc biệt, bên trong Collector có một tiến trình chạy nền độc lập, quét định kỳ mỗi 15 giây để kiểm tra lịch hẹn đo và phát thông báo. Vì vậy, ngay cả khi người dùng tắt trình duyệt Web, toàn bộ hệ sinh thái nhắc nhở và ghi nhận cảnh báo vẫn chạy ngầm 24/7."

---

## Slide 04 — Phần Cứng và Kết Nối
*(Thời lượng: ~1 phút)*

> **[Giới thiệu phần cứng chi tiết]**
> 
> "Về phần cứng, trung tâm xử lý là vi điều khiển **ESP32**.
> 
> Phía bên trái là cụm 3 cảm biến dùng chung một đường bus liên lạc **I2C**: chân dữ liệu SDA nối GPIO 21, chân xung SCL nối GPIO 22, chạy ở tần số chuẩn 100 kHz. Ba cảm biến được định danh bằng các địa chỉ phần cứng riêng biệt:
> - Cảm biến nhịp mạch và oxy máu **MAX30102** ở địa chỉ `0x57`.
> - Cảm biến nhiệt độ hồng ngoại không tiếp xúc **GY-906** (MLX90614) ở địa chỉ `0x5A`.
> - Cảm biến đo chuyển động và gia tốc **MPU** ở địa chỉ `0x68`.
> 
> Ở phía bên phải là các ngoại vi tương tác người dùng:
> - Nút nhấn khẩn cấp **SOS** nối chân GPIO 33, sử dụng điện trở kéo lên nội bộ, nhấn nối đất GND.
> - **Còi buzzer** nối chân GPIO 25, kích hoạt ở mức tích cực LOW, dùng để báo động và nhắc nhở theo lịch.
> - Cùng hệ thống **3 đèn LED** đỏ, xanh lá, xanh lam (GPIO 26, 27, 32) kích hoạt mức HIGH để phản hồi trực quan trạng thái hoạt động của máy."

---

## Slide 05 — Vòng Đời và Dữ Liệu Phiên
*(Thời lượng: ~1 phút 15 giây)*

> **[Nhấn mạnh quy trình đo & cơ chế ưu tiên an toàn]**
> 
> "Ở slide này, em xin trình bày cách một phiên đo vận hành từ lúc bật nguồn:
> 
> - **Khi khởi động hoặc bấm nút RESET**: Thiết bị không đo ngay mà kiểm tra xem trong bộ nhớ flash có dữ liệu tồn đọng từ phiên trước chưa kịp gửi không. Nếu có, nó ưu tiên gửi hết và nhận đủ ACK từ máy chủ rồi mới cho phép bắt đầu phiên mới.
> - **Tiến hành đo**: Khi ngón tay đặt ổn định lên cảm biến quang, ESP32 thu thập đúng **1.500 cặp mẫu quang học RED và IR** ở tần số lấy mẫu 100 Hz danh định. Quá trình này diễn ra trong đúng khoảng 15 giây, đồng thời lấy mẫu nhiệt độ bề mặt mỗi giây 1 lần.
> - **Chia gói và truyền tải**: Toàn bộ 1.500 cặp mẫu được đóng gói chặt chẽ thành **30 gói nhỏ**, mỗi gói gồm 50 cặp mẫu để tối ưu hóa kích thước truyền qua MQTT.
> - **Giám sát liên tục**: Sau khi hoàn thành phiên đo và nhận đủ 30 ACK, thiết bị **không ngủ sâu (deep sleep)** mà lập tức chuyển sang chế độ giám sát ngã và nút SOS liên tục.
> 
> **Một điểm thiết kế cực kỳ quan trọng:** Nếu trong 15 giây đang đo dở mà người dùng bấm SOS, hoặc cảm biến phát hiện nghi ngã, thiết bị sẽ **hủy ngay phiên đo trong RAM** để nhường toàn bộ tài nguyên cho tác vụ cảnh báo khẩn cấp. Tính mạng và an toàn của người dùng luôn được ưu tiên cao nhất."

---

## Slide 06 — Phát Hiện Nghi Ngã và Thao Tác SOS
*(Thời lượng: ~1 phút)*

> **[Giải thích thuật toán chống báo giả]**
> 
> "Về chức năng an toàn, chúng em xây dựng thuật toán phát hiện nghi ngã dựa trên chuỗi điều kiện thời gian từ cảm biến MPU lấy mẫu 100 Hz:
> 
> Để tránh báo động giả khi người dùng chỉ vô tình vung tay hay ngồi mạnh xuống ghế, thuật toán yêu cầu thỏa mãn đồng thời 4 pha liên tiếp trong các cửa sổ thời gian nghiêm ngặt:
> 1. Xuất hiện **chuyển động bất thường** (gia tốc rơi tự do).
> 2. Kế tiếp là một cú **va chạm mạnh**.
> 3. Sau va chạm là sự **thay đổi góc quay hoặc tư thế**.
> 4. Và cuối cùng là trạng thái **gần như bất động** của nạn nhân sau cú ngã.
> 
> *(Chỉ vào sơ đồ)* Nếu luồng đọc cảm biến bị ngắt quãng quá 100 mili-giây, toàn bộ chuỗi nhận dạng sẽ bị reset lại từ đầu để không ghép nhầm tín hiệu rời rạc.
> 
> Khi hội tụ đủ 4 điều kiện nghi ngã, thiết bị kích hoạt trạng thái **chờ hủy trong 6 giây**: LED đỏ sáng nhấp nháy. Nếu là ngã thật và người dùng bất tỉnh, sau 6 giây còi sẽ rú liên tục và bản tin khẩn cấp được đẩy lên máy chủ. Nếu chỉ là sơ ý làm rơi thiết bị, người dùng có 6 giây để giữ nút hủy.
> 
> Đối với **nút SOS**: Nhấn nhả tức thì sẽ phát cảnh báo khẩn cấp ngay lập tức; còn giữ nút 2 giây dùng để tắt hoặc hủy báo động."

---

## Slide 07 — Lưu Phiên và Gửi Lại Theo ACK
*(Thời lượng: ~1 phút 15 giây)*

> **[Làm rõ kỹ thuật chịu lỗi & chống mất mát dữ liệu]**
> 
> "Đây là slide thể hiện tính tin cậy cao của hệ thống: **Cơ chế xác nhận ứng dụng hai chiều**.
> 
> Phía ESP32: Dữ liệu đo xong từ RAM được ghi tạm vào file `.tmp`, sau đó tính toán mã băm kiểm tra **CRC** toàn vẹn. Khi file hoàn toàn hợp lệ, nó mới được đổi tên thành đuôi `.ready` sẵn sàng phát tán.
> 
> Phía đường truyền:
> 1. ESP32 đẩy các gói dữ liệu thô `raw` lên MQTT Broker.
> 2. Collector nhận gói, xác thực cấu trúc và ghi ngay vào MongoDB tại bộ sưu tập `raw_inbox`. Collector yêu cầu database xác nhận ghi thành công xuống đĩa (`w=1, j=True`).
> 3. Ngay sau khi lưu thành công, Collector mới publish ngược lại một bản tin **ACK** (với mức QoS 1) về topic riêng của thiết bị.
> 4. Sau khi gửi ACK, Collector mới tính toán và ghi sang bảng biểu phục vụ hiển thị web (`projection`).
> 
> Nếu đường truyền bị đứt hoặc mất ACK, ESP32 sẽ gửi lại gói tin đó. Collector so khớp định danh và mã băm `digest`: Nếu trùng nội dung, nó sẽ trả lại ACK xác nhận mà không ghi đúp dữ liệu; nếu sai lệch mã băm, gói tin sẽ bị từ chối để chống sửa đổi trái phép.
> 
> **Chỉ khi nhận đủ 30 mã ACK khớp hoàn toàn, ESP32 mới chính thức xóa phiên đo khỏi bộ nhớ Flash.**"

---

## Slide 08 — Lịch Đo, Nhắc Còi và Cảnh Báo
*(Thời lượng: ~1 phút)*

> **[Trình bày cơ chế điều khiển & tương tác 2 chiều]**
> 
> "Bên cạnh việc đẩy dữ liệu từ dưới lên, Signal Lab còn có luồng điều khiển ngược từ máy chủ xuống thiết bị:
> 
> - Người dùng có thể vào Web để đặt lịch đo: ví dụ hẹn 8 giờ sáng hàng ngày.
> - Collector quét lịch mỗi 15 giây. Đến giờ hẹn, nó gửi lệnh điều khiển qua topic `control` với QoS 1.
> - ESP32 khi nhận lệnh sẽ lưu mã định danh lịch vào bộ nhớ NVS (lưu tối đa 16 ID gần nhất để chống kêu lặp lại nếu nhận đúp gói tin), sau đó bật còi buzzer kêu trong tối đa 10 giây để nhắc bệnh nhân đo và phản hồi `control_ack`.
> 
> Ở đây nhóm phân định rất rạch ròi 3 trạng thái:
> - **Pending**: Lệnh đang nằm trong hàng đợi máy chủ.
> - **Published**: Broker đã nhận gói tin.
> - **Confirmed**: ESP32 đã tiếp nhận và phát còi.
> 
> Việc thiết bị phát còi nhắc nhở không tự ý bắt đầu phép đo; người dùng vẫn cần chủ động đặt tay và nhấn nút thực hiện. Và dĩ nhiên, nếu có cảnh báo SOS hoặc nghi ngã xảy ra cùng lúc, còi báo động khẩn cấp sẽ lập tức ghi đè lên tiếng còi nhắc lịch."

---

## Slide 09 — Dữ Liệu Gốc và Phân Tích
*(Thời lượng: ~1 phút)*

> **[Trình bày thuật toán xử lý tín hiệu]**
> 
> "Về mặt thuật toán, triết lý hàng đầu của nhóm là: **Tuyệt đối tôn trọng và bảo toàn dữ liệu gốc (Raw Data)**. Dữ liệu thô luôn được lưu nguyên bản để phục vụ đối chiếu và kiểm toán độc lập.
> 
> Từ tập dữ liệu gốc, hệ thống chia làm 2 nhánh:
> - **Nhánh 1 — Tiền xử lý phục vụ nghiên cứu**: Dữ liệu đi qua bộ lọc dải phần tư IQR để loại trừ mẫu ngoại lai, lọc trung bình trượt làm mịn, lấy sai phân bậc một để khử trôi đường nền quang học và chuẩn hóa Min-Max. Dữ liệu đã xử lý được lưu vào collection riêng kèm mã băm phiên bản giải thuật.
> - **Nhánh 2 — Ước tính các chỉ số sinh hiệu**:
>   - **Nhịp mạch (BPM)**: Được tính toán kết hợp giữa thuật toán tìm đỉnh cục bộ thích nghi và kiểm tra chéo bằng hàm tự tương quan (Autocorrelation) trên miền thời gian.
>   - **Nồng độ oxy SpO₂**: Tính thông qua tỷ số thành phần biến thiên AC trên thành phần một chiều DC giữa hai bước sóng ánh sáng Đỏ (Red) và Hồng ngoại (IR).
>   - **Nhiệt độ cơ thể**: Tính bằng trung vị (median) của các lần đọc nhiệt độ hợp lệ từ cảm biến hồng ngoại GY-906 nhằm triệt tiêu nhiễu giật cục bộ.
> 
> Mọi cảnh báo vượt ngưỡng đều chỉ được kích hoạt khi tín hiệu vượt qua cổng kiểm tra chất lượng (Quality Gate)."

---

## Slide 10 — Dashboard và Trải Nghiệm Sử Dụng
*(Thời lượng: ~1 phút)*

> **[Thuyết minh giao diện thực tế — Chỉ vào hình ảnh giao diện]**
> 
> "Hình ảnh trên màn hình là giao diện Dashboard hoàn chỉnh được xây dựng bằng Streamlit với 4 tab nghiệp vụ rõ ràng:
> 
> 1. **Tab 1: Tổng quan (như đang hiển thị)**: Cung cấp góc nhìn nhanh về các chỉ số sinh hiệu vừa đo: Nhịp mạch 69.8 bpm, SpO₂ ước tính 88.9% (hệ thống có badge cảnh báo vàng khi chỉ số xuống dưới ngưỡng tham khảo 95%), và nhiệt độ bề mặt 34.13 °C. Phía dưới là thẻ nhắc lịch đo tiếp theo và hộp thông báo cần chú ý.
> 2. **Tab 2: Lịch đo**: Cho phép người thân hoặc bác sĩ tạo mới, chỉnh sửa, bật/tắt lịch hẹn đo định kỳ cho từng mã thiết bị.
> 3. **Tab 3: Thông báo**: Nhật ký chi tiết các sự kiện: từ cảnh báo bỏ lỡ lịch đo, chỉ số vượt ngưỡng, cho đến các bản tin khẩn cấp SOS và cảnh báo ngã với nút xác nhận đã xử lý.
> 4. **Tab 4: Dữ liệu**: Nơi các nhà nghiên cứu có thể xem từng điểm mẫu đồ thị, quan sát tín hiệu lọc, và xuất file báo cáo định dạng **CSV** hoặc **JSON** để phân tích chuyên sâu trên các phần mềm như MATLAB hay Python notebook."

---

## Slide 11 — Kiểm Thử và Kiểm Chứng
*(Thời lượng: ~1 phút)*

> **[Chứng minh độ tin cậy qua kết quả kiểm thử]**
> 
> "Để đảm bảo hệ thống vận hành chuẩn xác trước khi báo cáo, nhóm đã thực hiện quy trình kiểm thử toàn diện tại commit mã nguồn `25787c0`:
> 
> - **52 kịch bản kiểm thử tự động (Unit Tests)** trên Python và C++: bao quát từ kiểm tra logic xử lý gói tin, cấu trúc lưu trữ MongoDB, giải thuật tính BPM/SpO₂, cho đến thuật toán phát hiện nghi ngã trên MPU. Toàn bộ 52/52 bài test đều PASS.
> - **13 bài kiểm thử tích hợp truyền thông MQTT**: chạy kiểm tra đường truyền TCP thực tế với các tình huống giả lập mất kết nối, gửi lại gói tin và kiểm tra cơ chế chống trùng lặp.
> - **Kiểm thử giao diện UI**: xác nhận luồng thao tác người dùng, cập nhật ngưỡng cảnh báo và xuất file dữ liệu.
> 
> Nhóm cũng thiết lập chuỗi kiểm chứng 4 điểm khép kín từ: **Cổng Serial phần cứng → Bảng tin Collector → Bản ghi đĩa MongoDB → và Hiển thị trên Web Dashboard**, đảm bảo không có hiện tượng mất mát gói tin trên toàn bộ hành trình."

---

## Slide 12 — Kết Luận và Hướng Phát Triển
*(Thời lượng: ~45 giây)*

> **[Tổng kết & Lời cảm ơn]**
> 
> "Tóm lại, qua bài tập lớn này, nhóm em đã hoàn thành một hệ sinh thái IoT thu thập và phân tích tín hiệu hoàn chỉnh:
> - Hiện thực hóa thành công chuỗi truyền thông tin cậy theo phiên với cơ chế **'Lưu trước — Xác nhận sau'**.
> - Tích hợp song song giám sát an toàn (nghi ngã, nút SOS) và nhắc đo theo lịch.
> - Xây dựng giao diện trực quan, khoa học, bảo tồn dữ liệu gốc cho nghiên cứu.
> 
> **Hướng phát triển tiếp theo của nhóm:**
> 1. Thử nghiệm độ bền thực tế trong các kịch bản mạng yếu, mất nguồn đột ngột kéo dài.
> 2. Thu thập tập dữ liệu lớn trên người tình nguyện kết hợp thiết bị y tế chuẩn để hiệu chuẩn chính xác công thức SpO₂ và tối ưu hóa ngưỡng nhận diện ngã.
> 3. Tối ưu hóa mức tiêu thụ năng lượng của phần cứng ESP32 khi phải giám sát chuyển động liên tục.
> 
> Trên đây là toàn bộ phần trình bày của nhóm em. Em xin trân trọng cảm ơn thầy TS. Nguyễn Tài Tuyên và các bạn đã chú ý lắng nghe. Nhóm em rất mong nhận được những nhận xét, góp ý quý báu từ thầy để đề tài được hoàn thiện hơn nữa. 
> 
> Em xin chân thành cảm ơn!"

---

## Mẹo Nhỏ Khi Đứng Thuyết Trình
- **Tốc độ nói:** Vừa phải, nhấn mạnh vào các từ khóa kỹ thuật cốt lõi: *Phiên đo 1.500 cặp mẫu*, *Quy tắc w=1, j=True*, *Bảo toàn dữ liệu gốc*, *Chống báo giả 4 pha*.
- **Tương tác slide:** Khi nói đến Slide 2, 4, 10, hãy hướng tay hoặc con trỏ chuột về các hình ảnh biểu đồ, sơ đồ chân và giao diện Dashboard để tăng tính thuyết phục trực quan.
- **Tư thế sẵn sàng trả lời phản biện:** Nếu thầy hỏi sâu về y tế, hãy khẳng định ngay: *"Hệ thống của chúng em tập trung giải quyết bài toán kỹ thuật truyền thông và thu thập toàn vẹn dữ liệu IoT, các ngưỡng chỉ số hiện tại đóng vai trò là ngưỡng tham khảo và có cổng kiểm soát chất lượng tín hiệu thô."*
