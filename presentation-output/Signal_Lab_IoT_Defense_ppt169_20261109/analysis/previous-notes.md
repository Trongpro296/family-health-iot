# 01_cover

Kính chào hội đồng. Nhóm xin trình bày Signal Lab, hệ thống IoT thu thập và phân tích tín hiệu PPG cùng nhiệt độ theo phiên. Trọng tâm của đề tài là nối chuỗi thu thập, lưu trữ và phân tích, từ cảm biến trên ESP32 đến giao diện xem lại dữ liệu. Bài trình bày lần lượt giải thích kiến trúc, cơ chế bảo toàn dữ liệu, hai nhánh phân tích và bằng chứng kiểm thử hiện có.

---

# 02_problem

Bài toán của đề tài bắt đầu từ một yêu cầu đơn giản: dữ liệu đã thu cần được giữ lại và có thể đọc, kiểm tra về sau. Nếu thiết bị chỉ gửi trực tiếp, một lần gián đoạn kết nối có thể làm thiếu dữ liệu ở phía nhận. Vì vậy, hệ thống tổ chức quá trình thu theo phiên, giữ phiên đã ghi và cho phép gửi lại. Giao diện bên phải là ứng dụng đang chạy ở nguồn Minh họa, dùng dữ liệu mô phỏng để giải thích sản phẩm; đây không phải phép đo người. Trong phạm vi hiện tại, hệ thống phục vụ nghiên cứu tín hiệu, chưa được xác nhận y khoa và không phải thiết bị giám sát liên tục.

---

# 03_architecture

Kiến trúc gồm năm thành phần chính. ESP32 thu dữ liệu và lưu phiên vào LittleFS. Dữ liệu đi qua broker MQTT với TLS đến Collector Python. Collector kiểm tra và lưu vào MongoDB, còn Streamlit đọc dữ liệu để hiển thị theo phiên. Chiều nét đứt là ACK tầng ứng dụng từ Collector về thiết bị sau khi lưu inbox. Trong MongoDB, inbox và dữ liệu Time-Series có vai trò khác nhau; projection thực hiện sau ACK. Phía phân tích cũng có hai nhánh: tiền xử lý khảo sát được lưu riêng, còn ước tính các chỉ số được chạy khi xem. Sơ đồ này phản ánh mã nguồn đã triển khai, chưa phải bằng chứng các dịch vụ cloud đang trực tuyến hoặc toàn tuyến đã chạy trên phần cứng.

---

# 04_hardware

Phần cứng sử dụng ESP32 làm bộ điều khiển. MAX30102 cung cấp hai kênh RED và IR phục vụ quan sát PPG; GY-906 sử dụng MLX90614 để đọc nhiệt độ vật thể và môi trường. Theo firmware, hai cảm biến dùng chung I2C với SDA ở GPIO 21, SCL ở GPIO 22, tốc độ bus 100 kilohertz. Địa chỉ cấu hình tương ứng là 0x57 và 0x5A. Còi được điều khiển qua GPIO 25 với mức kích LOW. Hình trên là sơ đồ kết nối suy từ code, chưa phải ảnh mô hình thực. Khi lắp mạch, điện áp cấp và chân của module phải đối chiếu đúng board sử dụng; nguồn hiện có chưa đủ để khẳng định cách cấp nguồn của mọi biến thể module.

---

# 05_session

Đơn vị thu và bảo toàn của thiết bị là một phiên gồm một nghìn năm trăm cặp RED và IR. Đầu ra danh định là một trăm hertz, nên thời gian phiên tương ứng khoảng mười lăm giây. Đây là giá trị suy từ cấu hình, chưa phải kết quả đo timing trên mạch trong lượt chuẩn bị này. MAX30102 được cấu hình bốn trăm chuyển đổi mỗi giây và averaging bằng bốn để có đầu ra danh định một trăm hertz. Khi truyền, một phiên được chia thành ba mươi gói, mỗi gói năm mươi cặp. Các gói chia sẻ định danh thiết bị và phiên, đồng thời có vị trí mẫu để tái dựng thứ tự. Nhiệt độ được đọc khoảng mỗi giây, nên không được xem là có một phép đo nhiệt độ độc lập cho mỗi mẫu PPG.

---

# 06_lifecycle

Thiết bị vận hành theo từng lượt. Khi khởi động, firmware kiểm tra dữ liệu tồn và ưu tiên gửi lại trước khi thu phiên mới. Nếu chưa giải quyết hết backlog, thiết bị kết thúc lượt bằng sleep, tránh tiếp tục tạo dữ liệu tồn. Khi được phép thu, thiết bị chờ tiếp xúc ổn định và nhiệt độ hợp lệ rồi bắt đầu lấy mẫu. Trong giai đoạn thu, Wi-Fi tắt và chưa ghi flash để giảm công việc cạnh tranh với việc đọc cảm biến. Nếu mất tiếp xúc hoặc gặp lỗi thu, phần dữ liệu RAM dở bị bỏ và thiết bị quay lại chờ. Khi đủ phiên, thiết bị chuyển sang lưu rồi truyền. Deep sleep hiện không đặt timer thức dậy; cần reset hoặc cấp nguồn lại. Sleep cũng không có nghĩa nguồn mọi module đã bị cắt hoàn toàn, và chưa có số liệu đo điện năng để kết luận thời lượng pin.

---

# 07_recovery

Trang này tập trung vào trạng thái dữ liệu. Phiên được thu đủ trong RAM trước khi ghi ra tệp tạm. Quá trình commit ghi, flush, đóng tệp, đọc lại và kiểm tra cấu trúc cùng CRC. Khi hợp lệ, tệp được đổi sang trạng thái ready để gửi lại khi cần. Khi khởi động, firmware có thể khôi phục tệp tạm đã hoàn chỉnh và kiểm tra các phiên trước khi replay. Điều cần phân biệt là ranh giới bảo toàn: RAM đang thu có thể mất khi cắt nguồn, còn cơ chế phục hồi áp dụng cho dữ liệu đã ghi hợp lệ. Tệp hỏng không được tự coi là phiên tốt hoặc âm thầm xóa để tiếp tục. Vì chưa có thử nghiệm cắt nguồn phần cứng trong bộ nguồn hiện tại, nhóm chỉ khẳng định cơ chế có trong code, chưa khẳng định an toàn ở mọi thời điểm mất điện.

---

# 08_protocol

Giao thức có hai topic theo định danh thiết bị: raw để gửi dữ liệu và ack để nhận xác nhận tầng ứng dụng. Gói raw chứa identity của thiết bị, phiên, gói, số mẫu và chỉ số bắt đầu, cùng hai mảng RED, IR và thông tin nhiệt độ. Không cần đưa toàn bộ năm mươi mẫu lên slide để giải thích hợp đồng này. Chiều raw của firmware hiện publish ở QoS không; Collector yêu cầu subscription QoS một cũng không nâng mức của bản tin gốc. ACK được Collector publish ở QoS một và không retain. Với TLS, thiết bị xác minh CA và hostname, đồng thời cần đồng hồ hợp lệ qua NTP. Tuy nhiên, đồng bộ NTP phục vụ kết nối TLS không có nghĩa từng mẫu PPG mang thời gian UTC; trục mẫu vẫn được tái dựng theo chỉ số và tần số danh định.

---

# 09_ack

Điểm chính của cơ chế gửi lại nằm ở thời điểm phát ACK. Sau khi nhận raw, Collector kiểm tra cấu trúc và gọi lưu vào raw inbox với write concern w bằng một và journal bằng true. Khi lệnh lưu thành công, Collector mới phát ACK ứng dụng; projection sang Time-Series diễn ra sau đó. Đây không phải write concern majority và cũng không phải cam kết exactly-once cho toàn hệ thống. Nếu ACK bị mất, ESP32 có thể gửi lại. Collector dùng identity chuẩn hóa và digest nội dung để nhận diện: cùng identity và cùng digest thì xác nhận lại; cùng identity nhưng khác nội dung thì từ chối xác nhận. Firmware gửi lại theo nhịp hai giây, có giới hạn chờ ba mươi giây cho gói và giới hạn thời gian toàn lượt. Thiết bị chỉ xóa tệp sau đủ ba mươi ACK khớp. Khi reset, phiên có thể được gửi lại toàn bộ vì bitmap ACK theo gói chưa được lưu bền vững.

---

# 10_database

Cơ sở dữ liệu có năm collection với các nhiệm vụ tách biệt. Raw inbox là nguồn để đối chiếu và phục hồi projection. Raw Time-Series phục vụ đường đọc, mỗi document tương ứng một gói chứ không phải một mẫu. Khi projection thất bại, công việc còn pending được thử lại; đường đọc loại trùng theo batch identity. Processed Time-Series giữ kết quả tiền xử lý khảo sát, còn processed registry theo dõi phiên, phiên bản và hash đầu vào để tránh xử lý lại nội dung không đổi. Quarantine dành cho dữ liệu lỗi cần kiểm tra. TTL mặc định là bảy ngày và việc dọn dữ liệu diễn ra bất đồng bộ, không phải xóa chính xác tại một giây định trước. Thiết kế hiện tại hướng tới một Collector. Các đặc điểm này giúp giải thích khả năng phục hồi, nhưng chưa đủ để tuyên bố một cơ chế exactly-once trên toàn tuyến.

---

# 11_raw_branches

Trước khi đi vào thuật toán, cần phân biệt hai nhánh cùng sử dụng dữ liệu gốc. Nhánh tiền xử lý phục vụ khảo sát: đánh dấu ngoại lệ, làm trơn, tạo đặc trưng và chuẩn hóa; kết quả được lưu riêng, có phiên bản cùng hash đầu vào. Nhánh còn lại lấy raw để ước tính nhịp mạch, SpO₂ thử nghiệm và nhiệt độ khi người dùng xem phiên, không tự ghi các ước tính này vào MongoDB. Điểm quan trọng là không ghi đè raw. Đặc biệt, dữ liệu Min–Max của nhánh khảo sát không được đưa vào phép tính AC trên DC, vì sẽ thay đổi quan hệ biên độ và nền vốn cần cho nhánh ước tính.

---

# 12_quality

Tái dựng bắt đầu bằng việc sắp gói theo chỉ số mẫu, loại các phần trùng và phát hiện khoảng thiếu để chia thành những đoạn liên tục. Phiên danh định đầy đủ có một nghìn năm trăm cặp mẫu và không có cảnh báo cấu trúc. Trong ca thử phần mềm bỏ một gói năm mươi mẫu, chỉ còn một nghìn bốn trăm năm mươi cặp và hệ thống phát hiện khoảng trống. Đây là kiểm chứng logic tái dựng, không phải sự cố cảm biến đã quan sát trên mạch. Hệ thống không nội suy PPG bị thiếu để tạo vẻ đầy đủ. Sau tái dựng vẫn còn một lớp kiểm tra khác: tín hiệu có đủ thời lượng, hữu hạn, không bão hòa, không phẳng và có biên độ dao động thích hợp hay không. Vì vậy, đủ số lượng mẫu chưa đủ để báo một chỉ số sinh lý.

---

# 13_bpm

Nhánh ước tính nhịp mạch dùng tín hiệu raw đủ điều kiện, loại xu hướng nền rồi lọc dải trước khi tìm nhịp. Baseline hiện tại sử dụng Butterworth bậc ba, dải không phẩy năm đến năm hertz và lọc hai chiều; bỏ phần biên không phẩy bảy mươi lăm giây ở hai đầu. Hai cách ước tính được đối chiếu: dò đỉnh để lấy khoảng giữa các nhịp và tự tương quan để tìm chu kỳ lặp. Nhịp từ đỉnh bằng sáu mươi chia trung vị khoảng nhịp tính bằng giây. Code xét cả hai cực tính đỉnh, yêu cầu đủ đỉnh và kiểm soát độ biến thiên khoảng nhịp. Khi hai cách không đồng thuận, hệ thống trả lý do từ chối thay vì buộc phải hiện một con số. Test với sóng tổng hợp biết trước đã chạy ở các mức bốn mươi lăm, tám mươi, một trăm hai mươi và một trăm năm mươi nhịp mỗi phút. Những test này chưa thay thế đánh giá sai số trên người.

---

# 14_oxygen_temperature

SpO₂ được đặt rõ trong phạm vi thử nghiệm. Code tính R từ tỷ số AC trên DC của kênh đỏ chia cho tỷ số tương ứng của IR; AC dùng RMS phần dao động đã lọc, còn DC là trung bình của raw. Đa thức tham khảo đang dùng là trừ bốn mươi lăm phẩy không sáu nhân R bình phương, cộng ba mươi phẩy ba năm bốn nhân R, cộng chín mươi tư phẩy tám bốn năm. Kết quả chỉ được xét khi nhịp hợp lệ, tương quan RED và IR đạt điều kiện cùng các miền giá trị phù hợp. Trạng thái hợp lệ trong code không phải xác nhận lâm sàng; chưa có hiệu chuẩn cho thiết bị thực tế. Với nhiệt độ, hệ thống lấy trung vị các lần đọc phân biệt và hợp lệ. Số lần đọc, khoảng dao động và IQR phục vụ đánh giá ổn định kỹ thuật. GY-906 đo bề mặt vật thể, nên không được đồng nhất giá trị đó với thân nhiệt trung tâm hoặc dùng trực tiếp để kết luận sốt.

---

# 15_dashboard

Dashboard tập trung vào việc xem lại một phiên. Khi sử dụng MongoDB, người dùng chọn nguồn, thiết bị và phiên; nguồn Minh họa tạo dữ liệu mô phỏng để xem giao diện mà không cần chuỗi phần cứng. Ba thẻ chính là nhịp mạch ước tính, SpO₂ ước tính và nhiệt độ bề mặt. Phần dưới tổ chức ba tab cho phân tích, dữ liệu thô và tiền xử lý; người dùng có thể xuất CSV và JSON để tiếp tục đối chiếu. Ảnh trên slide được chụp từ ứng dụng thật đang chạy local ở chế độ Minh họa. Các con số trong ảnh không phải phép đo người và không được dùng làm kết quả thực nghiệm. Ứng dụng hiện chưa được khẳng định là dịch vụ công khai có hệ thống tài khoản. Nhãn chất lượng và lời giải thích giúp người dùng biết khi nào một chỉ số bị từ chối hoặc chỉ có ý nghĩa tham khảo.

---

# 16_verification

Quy trình kiểm chứng toàn tuyến cần theo dõi cùng một session qua bốn điểm. Trước hết, Serial cho thấy quá trình thu, ghi flash và trạng thái ACK. Tiếp theo, log Collector phải khớp identity phiên và gói, đồng thời thể hiện lưu trước xác nhận. Trong MongoDB, cần đối chiếu đủ ba mươi gói đúng nội dung. Cuối cùng, dashboard phải tái dựng một nghìn năm trăm cặp và hiển thị cờ chất lượng tương ứng. Hiện chưa có bộ ảnh hoặc log phần cứng cùng phiên cho bốn điểm này, nên đây là walkthrough quy trình dự kiến, chưa phải báo cáo đã chạy end-to-end thành công. Không dùng ảnh khác phiên để ghép thành bằng chứng và chưa bố trí live demo.

---

# 17_tests

Bằng chứng hiện có được chia theo mức độ khẳng định. Ở mức đã chạy phần mềm, bộ hai mươi lăm unittest đều đạt và script kiểm tra giao diện riêng cũng đạt trong lượt ngày ba tháng mười một, trên commit hiển thị. Phạm vi gồm cấu trúc gói, định danh gửi lại, xử lý thiếu mẫu, tín hiệu tổng hợp, thống kê nhiệt độ và các thành phần UI. Ở mức có nhánh trong mã nguồn, firmware và Collector có CRC, replay, timeout và xử lý xung đột digest, nhưng các nhánh đó vẫn cần thử lỗi thực tế theo đúng môi trường triển khai. Ở mức chưa đánh giá, nhóm chưa có kết quả end-to-end phần cứng, cắt nguồn, sai số so với thiết bị tham chiếu trên người, thời lượng pin hoặc độ trễ toàn tuyến. Vì vậy, tỷ lệ test đạt chỉ phản ánh các ca thử đã chạy, không suy ra độ chính xác của cảm biến hay mức an toàn của một sản phẩm y tế.

---

# 18_conclusion

Kết quả chính của đề tài là một chuỗi mã nguồn thu, giữ và phân tích dữ liệu theo phiên, với cơ chế lưu trước ACK và nhánh ước tính có điều kiện chất lượng. Bộ kiểm thử phần mềm cung cấp bằng chứng cho một số hành vi quan trọng, còn phần cứng và hiệu chuẩn vẫn cần thực nghiệm. Hướng tiếp theo được ưu tiên theo thứ tự: thử lỗi mất mạng và mất nguồn; thu dữ liệu tham chiếu để đánh giá, hiệu chuẩn; sau đó đo tải, độ trễ và điện năng để mở rộng vận hành. Đây là các bước phát triển đề xuất. Nhóm xin cảm ơn hội đồng và sẵn sàng trao đổi về thiết kế cũng như giới hạn hiện tại.
