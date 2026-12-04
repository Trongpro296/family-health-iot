# 01_cover

Kính chào hội đồng. Nhóm xin trình bày Signal Lab, hệ thống IoT thu thập, lưu trữ và phân tích tín hiệu theo phiên. Bản hiện tại còn bổ sung giám sát chuyển động, nút SOS và luồng cảnh báo. Nội dung trình bày tập trung vào kiến trúc, bảo toàn dữ liệu, phân tích và các bằng chứng kiểm thử thực sự có trong dự án.

---

# 02_problem

Hệ thống có hai nhịp hoạt động khác nhau. PPG và nhiệt độ được thu thành phiên để lưu, xem lại và phân tích; MPU cùng nút SOS được giám sát liên tục khi thiết bị đang hoạt động. Khi có cảnh báo, thiết bị báo tại chỗ và giữ sự kiện để gửi lại nếu mạng gián đoạn. Giao diện bên phải chạy ở nguồn Minh họa, không phải dữ liệu đo người. Phạm vi hiện tại vẫn là nguyên mẫu nghiên cứu: cả ước tính sinh lý và thuật toán nghi ngã đều chưa được thẩm định thực tế.

---

# 03_architecture

Toàn tuyến vẫn gồm ESP32, broker MQTT với TLS, Collector Python, MongoDB và Streamlit. Điểm mới là thiết bị giữ hai loại dữ liệu bằng hai cơ chế lưu: phiên raw trong LittleFS và nhật ký cảnh báo trong NVS. Nhánh raw sử dụng raw và ack; nhánh sự kiện sử dụng event và event_ack, còn lệnh từ web đi qua command. Collector chỉ xác nhận sau bước lưu tương ứng. Phía web có phân tích PPG và panel cảnh báo độc lập. Các sơ đồ mô tả hành vi được triển khai trong code, chưa chứng minh các dịch vụ hoặc thiết bị đang online.

---

# 04_hardware

Ba cảm biến dùng chung bus I2C với SDA ở GPIO 21, SCL ở GPIO 22 và tốc độ một trăm kilohertz. MAX30102 cung cấp RED và IR; MLX90614 đo nhiệt độ vật thể và môi trường; MPU cung cấp gia tốc và tốc độ góc. MPU nằm ở địa chỉ 0x68. Code kiểm tra WHO_AM_I để nhận các profile MPU6050, MPU6500 hoặc MPU6515, không bỏ qua định danh tùy ý. Nút SOS nối GPIO 33 về GND với kéo lên nội. Còi ở GPIO 25 kích LOW; LED đỏ, xanh lá và xanh dương lần lượt ở 26, 27, 32. Sơ đồ suy từ code; nguồn cấp và board thực vẫn cần đối chiếu mô hình.

---

# 05_session

Định dạng phiên PPG được giữ nguyên: một nghìn năm trăm cặp RED và IR ở đầu ra danh định một trăm hertz, tương ứng khoảng mười lăm giây. Khi truyền, phiên được chia ba mươi gói, mỗi gói năm mươi cặp, đánh số wire từ một đến ba mươi. Cấu hình bốn trăm chuyển đổi mỗi giây và averaging bốn cho đầu ra danh định một trăm hertz. Nhiệt độ được đọc khoảng một lần mỗi giây. Các con số timing là suy từ cấu hình, chưa phải kết quả đo timing thực tế trên mạch.

---

# 06_lifecycle

Vòng đời bản mới đã thay đổi so với cơ chế kết thúc bằng deep sleep. Khi boot, thiết bị khởi động giám sát và kết nối mạng. Phiên cũ phải được gửi hết trước khi thu phiên mới; nếu chưa gửi được thì giữ flash và tự thử lại, trong khi SOS và MPU tiếp tục hoạt động. RESET tạo yêu cầu một lượt đo PPG và nhiệt độ. Khi đủ mẫu, thiết bị lưu rồi truyền và quay lại giám sát liên tục, không deep sleep. Báo động hoặc MPU lỗi, đọc trễ sẽ hủy phiên RAM đang thu, không lưu một phiên thiếu. Wi-Fi không còn bị tắt trong giai đoạn thu; truy cập I2C và MQTT được điều phối bằng mutex.

---

# 07_parallel_monitoring

Firmware chia công việc để việc chờ mạng không chiếm toàn bộ luồng giám sát. Tác vụ wearable chạy trên core một, ưu tiên hai, theo tick mười mili giây để đọc nút, MPU và điều khiển LED, còi. Tác vụ mạng chạy trên core không, ưu tiên một, xử lý kết nối và gửi sự kiện đang chờ ACK. Luồng chính xử lý yêu cầu đo, LittleFS và truyền raw. Bus I2C được chia sẻ qua sensor mutex, MQTT qua mqtt mutex. Ưu tiên đầu ra là báo động, rồi gửi dữ liệu, rồi chờ hoặc đo. LED đỏ dành cho chờ hủy hoặc báo động; xanh lá thể hiện gửi; xanh dương thể hiện chờ hoặc đo. Các đèn là trạng thái vận hành, không chứng minh sức khỏe hay thiết bị đang online trên web.

---

# 08_fall_sos

Thuật toán nghi ngã xét một chuỗi thời gian thay vì chỉ một lần vượt ngưỡng. Code theo dõi dấu hiệu chuyển động, va chạm trong cửa sổ cho phép, sau đó là thay đổi hướng hoặc quay và một đoạn tương đối đứng yên. Gián đoạn đọc MPU trên một trăm mili giây làm reset chuỗi để không nối dữ liệu cũ. Khi nhận dạng hoàn tất, thiết bị vào trạng thái chờ hủy sáu giây: LED đỏ nháy và còi im; hết hạn mới bật còi cùng sự kiện active. Nhấn thả SOS kích hoạt trực tiếp; giữ nút hai giây hủy hoặc tắt báo động. Các ngưỡng là điểm khởi đầu kỹ thuật cho thử nghiệm, chưa được hiệu chuẩn cho thiết bị đeo cổ. Kiểm thử chuỗi tổng hợp không cung cấp tỷ lệ phát hiện ngã hoặc báo nhầm trên người.

---

# 09_event_journal

Cảnh báo được lưu vào NVS bằng journal V3 mã hóa rõ từng trường, có CRC trên dữ liệu byte thay vì phụ thuộc padding của struct. Hàng đợi giữ tối đa ba mươi hai bản ghi chờ, tách biệt với phiên PPG trong LittleFS. Journal cũ hợp lệ được chuyển đổi và bản gốc vẫn giữ lại. Thiết bị gửi sự kiện qua event và chỉ bỏ bản ghi khi nhận event_ack khớp ID cùng revision. Phía Collector lưu lịch sử bất biến vào alert_events và trạng thái mới nhất vào alert_states với write concern w bằng một, journal bằng true trước ACK. Active dùng revision một, cleared dùng revision hai; sự kiện cũ hoặc gửi lại không được mở lại báo động đã tắt. Đây là logic đã kiểm thử bằng phần mềm, chưa thay thế thử cắt nguồn thật.

---

# 10_remote_clear

Panel cảnh báo trên web xuất hiện trước phần chọn phiên nên vẫn sử dụng được khi thiết bị chưa có dữ liệu PPG. Khi bấm yêu cầu tắt, web ghi một lệnh vào alert_commands; Collector gửi qua topic command với QoS một và không retain. Lệnh có thời hạn sáu mươi giây. ESP32 kiểm tra thiết bị, event ID và thời hạn, ghi trạng thái cleared rồi gửi lại sự kiện có command ID. Chỉ khi máy chủ nhận được phản hồi tương ứng mới đánh dấu confirmed. Queued là chờ gửi, sent là đã phát lệnh nhưng còn chờ thiết bị; quá hạn chưa xác nhận là unconfirmed. Vì vậy, bấm nút hoặc publish thành công chưa có nghĩa còi đã tắt. Luồng này cần Collector hoạt động, đồng hồ hợp lệ và tài khoản web có quyền ghi cơ sở dữ liệu.

---

# 11_recovery

Phiên raw vẫn được thu đủ trong RAM rồi ghi ra tệp tạm. Commit thực hiện ghi, flush, đóng tệp, đọc lại, kiểm tra CRC và cấu trúc trước khi đổi sang ready. Khi khởi động, tệp tạm hoàn chỉnh có thể được phục hồi và các phiên hợp lệ được replay. Cơ chế này bảo vệ dữ liệu đã ghi hợp lệ; RAM dở vẫn có thể mất khi cắt nguồn hoặc bị bỏ khi ưu tiên báo động. Với cảnh báo, cơ chế NVS riêng vừa trình bày bổ sung khả năng giữ trạng thái và bản ghi chờ. Chưa có thử nghiệm cắt nguồn trên phần cứng ở từng thời điểm nên không khẳng định an toàn tuyệt đối khi mất điện.

---

# 12_protocol

Nhánh PPG giữ hợp đồng raw và ack theo định danh thiết bị. Payload có device ID, session ID, batch index, chỉ số mẫu bắt đầu, số mẫu cùng mảng RED và IR. Firmware publish raw ở QoS không; ACK ứng dụng từ Collector được publish QoS một và không retain. Subscription QoS một không nâng mức của bản tin raw ban đầu. Nhánh cảnh báo bổ sung event, event_ack và command như các trang trước. Kết nối TLS kiểm tra CA và hostname, cần thời gian hợp lệ từ NTP hoặc nguồn giờ được tin cậy. Điều này không biến trục mẫu PPG thành timestamp UTC: payload raw hiện vẫn dùng thời gian uptime và cờ clock_synced false.

---

# 13_ack

Luồng raw vẫn là kiểm tra, lưu inbox, phát ACK rồi projection. Write concern w bằng một và journal bằng true không phải majority hay exactly-once toàn tuyến. Mất ACK dẫn đến gửi lại; cùng identity và digest được xác nhận lại, còn cùng identity nhưng khác nội dung bị từ chối. Điểm thay đổi là cửa sổ chờ ACK raw tăng lên một trăm hai mươi giây, bắt đầu từ lần publish đầu thành công. Nhịp retry vẫn hai giây, ngân sách một lượt upload hoặc replay là ba trăm giây. Khi lượt truyền chưa hoàn tất, tệp vẫn giữ và hệ thống tự thử replay lại sau khoảng nghỉ ít nhất ba mươi giây. Thiết bị chưa thu mới khi còn backlog và chỉ xóa phiên sau đủ ba mươi ACK khớp. Reset có thể làm gửi lại cả phiên vì bitmap ACK chưa được lưu bền vững.

---

# 14_database

Nhánh PPG tiếp tục có năm collection: raw inbox, raw Time-Series, processed Time-Series, processed registry và quarantine. Inbox là nguồn phục hồi projection; Time-Series chứa document theo gói; đường đọc loại trùng batch ID. Kết quả khảo sát được lưu riêng, registry theo dõi phiên bản và hash. Bản mới bổ sung alert_events cho lịch sử sự kiện, alert_states cho trạng thái mới nhất và alert_commands cho lệnh tắt. TTL mặc định bảy ngày vẫn áp dụng các collection raw, processed và quarantine theo cấu hình tương ứng; code hiện chưa đặt TTL cho ba collection cảnh báo. Projection có thể được thử lại và thiết kế vẫn giả định một Collector.

---

# 15_raw_branches

Hai nhánh phân tích PPG vẫn cùng lấy raw làm nguồn. Tiền xử lý khảo sát đánh dấu ngoại lệ, làm trơn và chuẩn hóa rồi lưu kết quả riêng cùng phiên bản, hash đầu vào. Nhánh ước tính dùng raw để tính BPM, SpO₂ thử nghiệm và nhiệt độ khi xem, không tự ghi các ước tính vào MongoDB. Giữ nguyên raw giúp đối chiếu biến đổi và kết quả về sau. Dữ liệu Min–Max của nhánh khảo sát không được đưa vào phép tính AC trên DC vì sẽ làm đổi tương quan biên độ và nền.

---

# 16_quality

Tái dựng dữ liệu sắp theo chỉ số mẫu, loại trùng và phát hiện khoảng trống để xác định các đoạn liên tục. Phiên đầy đủ danh định có một nghìn năm trăm cặp. Ca thử bỏ một gói còn một nghìn bốn trăm năm mươi cặp và phát hiện thiếu năm mươi mẫu; đây là ca phần mềm. Hệ thống không nội suy PPG thiếu để làm phiên có vẻ đầy đủ. Sau điều kiện cấu trúc còn có kiểm tra chất lượng: thời lượng, tính hữu hạn, bão hòa, đoạn phẳng và mức dao động. Do đó, đủ mẫu vẫn chưa đủ để báo chỉ số.

---

# 17_bpm

Ước tính nhịp mạch loại xu hướng nền và lọc dải rồi so sánh hai cách: tìm đỉnh để lấy khoảng giữa các nhịp và tự tương quan để tìm chu kỳ lặp. Nhịp từ đỉnh bằng sáu mươi chia trung vị khoảng nhịp tính bằng giây. Baseline dùng Butterworth bậc ba, dải không phẩy năm đến năm hertz, lọc hai chiều và bỏ biên không phẩy bảy mươi lăm giây mỗi phía. Code xét cả hai cực tính đỉnh, yêu cầu đủ đỉnh và độ biến thiên phù hợp. Không đồng thuận thì nêu lý do từ chối. Test tín hiệu tổng hợp biết trước kiểm tra được logic, chưa xác nhận sai số trên người.

---

# 18_oxygen_temperature

SpO₂ là giá trị thử nghiệm. R được tính bằng tỷ số AC trên DC của kênh đỏ chia tỷ số tương ứng của IR. AC là RMS phần dao động sau lọc, DC là trung bình raw; sau đó áp dụng đa thức tham khảo. Kết quả chỉ được xét khi nhịp hợp lệ và tương quan cùng miền giá trị đạt điều kiện. Trạng thái valid trong code không phải xác nhận lâm sàng; hệ số chưa hiệu chuẩn cho cụm cảm biến thực. Nhiệt độ dùng trung vị các lần đọc phân biệt, hợp lệ. Tiêu chí dao động đánh giá ổn định kỹ thuật; nhiệt độ bề mặt từ MLX90614 không được đồng nhất với thân nhiệt trung tâm hoặc kết luận sốt.

---

# 19_dashboard

Dashboard giữ phần chọn nguồn, thiết bị và phiên để xem ba chỉ số nghiên cứu, ba tab và xuất CSV hoặc JSON. Ảnh ở đây vẫn là nguồn Minh họa của nhánh PPG. Thay đổi của bản mới nằm ở nguồn MongoDB: panel SOS và nghi ngã xuất hiện cả khi chưa có phiên đo, có trạng thái yêu cầu tắt và cơ chế cập nhật. Chưa có sự kiện không chứng minh thiết bị đang online; một sự kiện đã nhận cũng không thay thế thông tin kết nối tức thời. Screenshot chỉ giải thích ứng dụng, không chứng minh chuỗi phần cứng hoặc các giá trị đo người.

---

# 20_verification

Kiểm chứng toàn tuyến cần theo dõi đúng định danh. Với PPG, đối chiếu cùng session ID từ Serial, Collector, đủ ba mươi gói trong MongoDB đến một nghìn năm trăm cặp trên web. Với cảnh báo, đối chiếu event ID cùng revision ở trạng thái active và cleared; lệnh tắt cần thêm command ID. Các tình huống bổ sung gồm offline, reset phục hồi journal, hủy tại chỗ và lệnh hết hạn. Hiện chưa có bộ ảnh hoặc log phần cứng nối đầy đủ các điểm này. Trang này là quy trình cần kiểm chứng, không phải báo cáo đã chạy toàn tuyến thành công.

---

# 21_tests

Đợt đối chiếu ngày chín tháng mười một trên commit hiển thị đã chạy ba mươi ba unittest và đều đạt; script UI PPG chạy riêng cũng đạt. So với bản cũ, bộ test thêm hợp đồng sự kiện, loại trùng và chống lùi revision, lỗi lưu không được phát ACK, đối chiếu phản hồi lệnh và UI cảnh báo khi chưa có phiên đo. Kiểm thử C++ chạy được với compiler native để kiểm tra chuỗi ngã tổng hợp, profile MPU và codec journal, gồm CRC cùng chuyển định dạng cũ. Các kiểm tra này chưa chạy ESP32 thực. Tác vụ song song, ưu tiên báo động, ngắt đo và phục hồi nguồn còn cần thử trên mạch. Chưa có tỷ lệ nhận dạng ngã, sai số người, thời lượng pin hay độ trễ toàn tuyến.

---

# 22_conclusion

Signal Lab hiện có mã nguồn cho thu và phân tích PPG theo phiên cùng giám sát MPU, SOS và vòng xác nhận tắt báo động. Dữ liệu đo và sự kiện có cơ chế lưu, gửi lại và ACK riêng; kết quả phần mềm đã được kiểm tra trong phạm vi các ca thử. Bước tiếp theo là thử lỗi mạng và nguồn trên mạch, ghi hoạt động thường ngày để hiệu chỉnh nghi ngã, đối chiếu chỉ số với tham chiếu rồi đánh giá vận hành. Nhóm xin cảm ơn hội đồng và sẵn sàng trao đổi về các lựa chọn thiết kế cùng giới hạn hiện tại.
