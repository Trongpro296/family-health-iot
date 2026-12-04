# Signal Lab — Lời thuyết trình và ghi chú phản biện

18 slide; phân bổ mục tiêu 13 phút 25 giây. Cần luyện nói để xác nhận thời lượng thực tế. Phần lời nói đã được nhúng vào từng slide PPTX. Các phần tra cứu cuối tài liệu không tính trong phần nói chính.

## Slide 01 — Signal Lab

Phân bổ: 25 giây.

Kính chào hội đồng. Nhóm xin trình bày Signal Lab, hệ thống IoT thu thập và phân tích tín hiệu PPG cùng nhiệt độ theo phiên. Trọng tâm của đề tài là nối chuỗi thu thập, lưu trữ và phân tích, từ cảm biến trên ESP32 đến giao diện xem lại dữ liệu. Bài trình bày lần lượt giải thích kiến trúc, cơ chế bảo toàn dữ liệu, hai nhánh phân tích và bằng chứng kiểm thử hiện có.

Nguồn đối chiếu: E01, E10, E18; cấu hình phiên, Collector/lưu trữ và `dashboard()`.

## Slide 02 — Bài toán, mục tiêu và phạm vi

Phân bổ: 40 giây.

Bài toán của đề tài bắt đầu từ một yêu cầu đơn giản: dữ liệu đã thu cần được giữ lại và có thể đọc, kiểm tra về sau. Nếu thiết bị chỉ gửi trực tiếp, một lần gián đoạn kết nối có thể làm thiếu dữ liệu ở phía nhận. Vì vậy, hệ thống tổ chức quá trình thu theo phiên, giữ phiên đã ghi và cho phép gửi lại. Giao diện bên phải là ứng dụng đang chạy ở nguồn Minh họa, dùng dữ liệu mô phỏng để giải thích sản phẩm; đây không phải phép đo người. Trong phạm vi hiện tại, hệ thống phục vụ nghiên cứu tín hiệu, chưa được xác nhận y khoa và không phải thiết bị giám sát liên tục.

Nguồn đối chiếu: E01, E05, E16–E18, E20; firmware, `analyze()`, dashboard và kiểm tra UI. AppTest không thay thế screenshot.

## Slide 03 — Kiến trúc toàn hệ thống

Phân bổ: 50 giây.

Kiến trúc gồm năm thành phần chính. ESP32 thu dữ liệu và lưu phiên vào LittleFS. Dữ liệu đi qua broker MQTT với TLS đến Collector Python. Collector kiểm tra và lưu vào MongoDB, còn Streamlit đọc dữ liệu để hiển thị theo phiên. Chiều nét đứt là ACK tầng ứng dụng từ Collector về thiết bị sau khi lưu inbox. Trong MongoDB, inbox và dữ liệu Time-Series có vai trò khác nhau; projection thực hiện sau ACK. Phía phân tích cũng có hai nhánh: tiền xử lý khảo sát được lưu riêng, còn ước tính các chỉ số được chạy khi xem. Sơ đồ này phản ánh mã nguồn đã triển khai, chưa phải bằng chứng các dịch vụ cloud đang trực tuyến hoặc toàn tuyến đã chạy trên phần cứng.

Nguồn đối chiếu: E03, E06–E11, E16, E18; `uploadSession()`, `received()`, `MongoStore`, `dashboard()`.

## Slide 04 — Phần cứng và kết nối

Phân bổ: 40 giây.

Phần cứng sử dụng ESP32 làm bộ điều khiển. MAX30102 cung cấp hai kênh RED và IR phục vụ quan sát PPG; GY-906 sử dụng MLX90614 để đọc nhiệt độ vật thể và môi trường. Theo firmware, hai cảm biến dùng chung I2C với SDA ở GPIO 21, SCL ở GPIO 22, tốc độ bus 100 kilohertz. Địa chỉ cấu hình tương ứng là 0x57 và 0x5A. Còi được điều khiển qua GPIO 25 với mức kích LOW. Hình trên là sơ đồ kết nối suy từ code, chưa phải ảnh mô hình thực. Khi lắp mạch, điện áp cấp và chân của module phải đối chiếu đúng board sử dụng; nguồn hiện có chưa đủ để khẳng định cách cấp nguồn của mọi biến thể module.

Nguồn đối chiếu: E02; hằng GPIO và `setup()`.

## Slide 05 — Một phiên dữ liệu

Phân bổ: 45 giây.

Đơn vị thu và bảo toàn của thiết bị là một phiên gồm một nghìn năm trăm cặp RED và IR. Đầu ra danh định là một trăm hertz, nên thời gian phiên tương ứng khoảng mười lăm giây. Đây là giá trị suy từ cấu hình, chưa phải kết quả đo timing trên mạch trong lượt chuẩn bị này. MAX30102 được cấu hình bốn trăm chuyển đổi mỗi giây và averaging bằng bốn để có đầu ra danh định một trăm hertz. Khi truyền, một phiên được chia thành ba mươi gói, mỗi gói năm mươi cặp. Các gói chia sẻ định danh thiết bị và phiên, đồng thời có vị trí mẫu để tái dựng thứ tự. Nhiệt độ được đọc khoảng mỗi giây, nên không được xem là có một phép đo nhiệt độ độc lập cho mỗi mẫu PPG.

Nguồn đối chiếu: E01; `FirmwareTypes.h:5–10`, `maxSensor.setup()`.

## Slide 06 — Vòng đời thiết bị

Phân bổ: 50 giây.

Thiết bị vận hành theo từng lượt. Khi khởi động, firmware kiểm tra dữ liệu tồn và ưu tiên gửi lại trước khi thu phiên mới. Nếu chưa giải quyết hết backlog, thiết bị kết thúc lượt bằng sleep, tránh tiếp tục tạo dữ liệu tồn. Khi được phép thu, thiết bị chờ tiếp xúc ổn định và nhiệt độ hợp lệ rồi bắt đầu lấy mẫu. Trong giai đoạn thu, Wi-Fi tắt và chưa ghi flash để giảm công việc cạnh tranh với việc đọc cảm biến. Nếu mất tiếp xúc hoặc gặp lỗi thu, phần dữ liệu RAM dở bị bỏ và thiết bị quay lại chờ. Khi đủ phiên, thiết bị chuyển sang lưu rồi truyền. Deep sleep hiện không đặt timer thức dậy; cần reset hoặc cấp nguồn lại. Sleep cũng không có nghĩa nguồn mọi module đã bị cắt hoàn toàn, và chưa có số liệu đo điện năng để kết luận thời lượng pin.

Nguồn đối chiếu: E03, E05; `setup()`, `acquireSession()`, `resetCapture()`, `sleepWithSignal()`.

## Slide 07 — LittleFS và phục hồi phiên

Phân bổ: 45 giây.

Trang này tập trung vào trạng thái dữ liệu. Phiên được thu đủ trong RAM trước khi ghi ra tệp tạm. Quá trình commit ghi, flush, đóng tệp, đọc lại và kiểm tra cấu trúc cùng CRC. Khi hợp lệ, tệp được đổi sang trạng thái ready để gửi lại khi cần. Khi khởi động, firmware có thể khôi phục tệp tạm đã hoàn chỉnh và kiểm tra các phiên trước khi replay. Điều cần phân biệt là ranh giới bảo toàn: RAM đang thu có thể mất khi cắt nguồn, còn cơ chế phục hồi áp dụng cho dữ liệu đã ghi hợp lệ. Tệp hỏng không được tự coi là phiên tốt hoặc âm thầm xóa để tiếp tục. Vì chưa có thử nghiệm cắt nguồn phần cứng trong bộ nguồn hiện tại, nhóm chỉ khẳng định cơ chế có trong code, chưa khẳng định an toàn ở mọi thời điểm mất điện.

Nguồn đối chiếu: E04; `sessionValid()`, `commitSession()`, `recoverTemporaryFiles()`.

## Slide 08 — MQTT/TLS và hợp đồng gói tin

Phân bổ: 40 giây.

Giao thức có hai topic theo định danh thiết bị: raw để gửi dữ liệu và ack để nhận xác nhận tầng ứng dụng. Gói raw chứa identity của thiết bị, phiên, gói, số mẫu và chỉ số bắt đầu, cùng hai mảng RED, IR và thông tin nhiệt độ. Không cần đưa toàn bộ năm mươi mẫu lên slide để giải thích hợp đồng này. Chiều raw của firmware hiện publish ở QoS không; Collector yêu cầu subscription QoS một cũng không nâng mức của bản tin gốc. ACK được Collector publish ở QoS một và không retain. Với TLS, thiết bị xác minh CA và hostname, đồng thời cần đồng hồ hợp lệ qua NTP. Tuy nhiên, đồng bộ NTP phục vụ kết nối TLS không có nghĩa từng mẫu PPG mang thời gian UTC; trục mẫu vẫn được tái dựng theo chỉ số và tần số danh định.

Nguồn đối chiếu: E07–E09; `makePayload()`, `networkReady()`, `validate()`, `acknowledgement()`.

## Slide 09 — Gửi lại an toàn nhờ lưu trước ACK

Phân bổ: 60 giây.

Điểm chính của cơ chế gửi lại nằm ở thời điểm phát ACK. Sau khi nhận raw, Collector kiểm tra cấu trúc và gọi lưu vào raw inbox với write concern w bằng một và journal bằng true. Khi lệnh lưu thành công, Collector mới phát ACK ứng dụng; projection sang Time-Series diễn ra sau đó. Đây không phải write concern majority và cũng không phải cam kết exactly-once cho toàn hệ thống. Nếu ACK bị mất, ESP32 có thể gửi lại. Collector dùng identity chuẩn hóa và digest nội dung để nhận diện: cùng identity và cùng digest thì xác nhận lại; cùng identity nhưng khác nội dung thì từ chối xác nhận. Firmware gửi lại theo nhịp hai giây, có giới hạn chờ ba mươi giây cho gói và giới hạn thời gian toàn lượt. Thiết bị chỉ xóa tệp sau đủ ba mươi ACK khớp. Khi reset, phiên có thể được gửi lại toàn bộ vì bitmap ACK theo gói chưa được lưu bền vững.

Nguồn đối chiếu: E06–E11; `received()`, `save_raw()`, `validate()` và test retry.

## Slide 10 — MongoDB và đường đọc dữ liệu

Phân bổ: 45 giây.

Cơ sở dữ liệu có năm collection với các nhiệm vụ tách biệt. Raw inbox là nguồn để đối chiếu và phục hồi projection. Raw Time-Series phục vụ đường đọc, mỗi document tương ứng một gói chứ không phải một mẫu. Khi projection thất bại, công việc còn pending được thử lại; đường đọc loại trùng theo batch identity. Processed Time-Series giữ kết quả tiền xử lý khảo sát, còn processed registry theo dõi phiên, phiên bản và hash đầu vào để tránh xử lý lại nội dung không đổi. Quarantine dành cho dữ liệu lỗi cần kiểm tra. TTL mặc định là bảy ngày và việc dọn dữ liệu diễn ra bất đồng bộ, không phải xóa chính xác tại một giây định trước. Thiết kế hiện tại hướng tới một Collector. Các đặc điểm này giúp giải thích khả năng phục hồi, nhưng chưa đủ để tuyên bố một cơ chế exactly-once trên toàn tuyến.

Nguồn đối chiếu: E10–E12; `MongoStore.setup()`, `project_pending()`, `packets()`, config.

## Slide 11 — Giữ dữ liệu gốc để phân tích và đối chiếu

Phân bổ: 35 giây.

Trước khi đi vào thuật toán, cần phân biệt hai nhánh cùng sử dụng dữ liệu gốc. Nhánh tiền xử lý phục vụ khảo sát: đánh dấu ngoại lệ, làm trơn, tạo đặc trưng và chuẩn hóa; kết quả được lưu riêng, có phiên bản cùng hash đầu vào. Nhánh còn lại lấy raw để ước tính nhịp mạch, SpO₂ thử nghiệm và nhiệt độ khi người dùng xem phiên, không tự ghi các ước tính này vào MongoDB. Điểm quan trọng là không ghi đè raw. Đặc biệt, dữ liệu Min–Max của nhánh khảo sát không được đưa vào phép tính AC trên DC, vì sẽ thay đổi quan hệ biên độ và nền vốn cần cho nhánh ước tính.

Nguồn đối chiếu: E14, E16, E18; `transform()`, `preprocess.main()`, `analyze()`, `dashboard()`.

## Slide 12 — Tái dựng và kiểm tra chất lượng phiên

Phân bổ: 45 giây.

Tái dựng bắt đầu bằng việc sắp gói theo chỉ số mẫu, loại các phần trùng và phát hiện khoảng thiếu để chia thành những đoạn liên tục. Phiên danh định đầy đủ có một nghìn năm trăm cặp mẫu và không có cảnh báo cấu trúc. Trong ca thử phần mềm bỏ một gói năm mươi mẫu, chỉ còn một nghìn bốn trăm năm mươi cặp và hệ thống phát hiện khoảng trống. Đây là kiểm chứng logic tái dựng, không phải sự cố cảm biến đã quan sát trên mạch. Hệ thống không nội suy PPG bị thiếu để tạo vẻ đầy đủ. Sau tái dựng vẫn còn một lớp kiểm tra khác: tín hiệu có đủ thời lượng, hữu hạn, không bão hòa, không phẳng và có biên độ dao động thích hợp hay không. Vì vậy, đủ số lượng mẫu chưa đủ để báo một chỉ số sinh lý.

Nguồn đối chiếu: E13, E15, E19; `frames()` và test thiếu một gói.

## Slide 13 — Ước tính nhịp mạch

Phân bổ: 55 giây.

Nhánh ước tính nhịp mạch dùng tín hiệu raw đủ điều kiện, loại xu hướng nền rồi lọc dải trước khi tìm nhịp. Baseline hiện tại sử dụng Butterworth bậc ba, dải không phẩy năm đến năm hertz và lọc hai chiều; bỏ phần biên không phẩy bảy mươi lăm giây ở hai đầu. Hai cách ước tính được đối chiếu: dò đỉnh để lấy khoảng giữa các nhịp và tự tương quan để tìm chu kỳ lặp. Nhịp từ đỉnh bằng sáu mươi chia trung vị khoảng nhịp tính bằng giây. Code xét cả hai cực tính đỉnh, yêu cầu đủ đỉnh và kiểm soát độ biến thiên khoảng nhịp. Khi hai cách không đồng thuận, hệ thống trả lý do từ chối thay vì buộc phải hiện một con số. Test với sóng tổng hợp biết trước đã chạy ở các mức bốn mươi lăm, tám mươi, một trăm hai mươi và một trăm năm mươi nhịp mỗi phút. Những test này chưa thay thế đánh giá sai số trên người.

Nguồn đối chiếu: E15; `estimate_ppg()` và các test sóng biết trước.

## Slide 14 — SpO₂ thử nghiệm và nhiệt độ bề mặt

Phân bổ: 55 giây.

SpO₂ được đặt rõ trong phạm vi thử nghiệm. Code tính R từ tỷ số AC trên DC của kênh đỏ chia cho tỷ số tương ứng của IR; AC dùng RMS phần dao động đã lọc, còn DC là trung bình của raw. Đa thức tham khảo đang dùng là trừ bốn mươi lăm phẩy không sáu nhân R bình phương, cộng ba mươi phẩy ba năm bốn nhân R, cộng chín mươi tư phẩy tám bốn năm. Kết quả chỉ được xét khi nhịp hợp lệ, tương quan RED và IR đạt điều kiện cùng các miền giá trị phù hợp. Trạng thái hợp lệ trong code không phải xác nhận lâm sàng; chưa có hiệu chuẩn cho thiết bị thực tế. Với nhiệt độ, hệ thống lấy trung vị các lần đọc phân biệt và hợp lệ. Số lần đọc, khoảng dao động và IQR phục vụ đánh giá ổn định kỹ thuật. GY-906 đo bề mặt vật thể, nên không được đồng nhất giá trị đó với thân nhiệt trung tâm hoặc dùng trực tiếp để kết luận sốt.

Nguồn đối chiếu: E16, E17; `estimate_ppg()`, `temperature_summary()`.

## Slide 15 — Dashboard và trải nghiệm sử dụng

Phân bổ: 45 giây.

Dashboard tập trung vào việc xem lại một phiên. Khi sử dụng MongoDB, người dùng chọn nguồn, thiết bị và phiên; nguồn Minh họa tạo dữ liệu mô phỏng để xem giao diện mà không cần chuỗi phần cứng. Ba thẻ chính là nhịp mạch ước tính, SpO₂ ước tính và nhiệt độ bề mặt. Phần dưới tổ chức ba tab cho phân tích, dữ liệu thô và tiền xử lý; người dùng có thể xuất CSV và JSON để tiếp tục đối chiếu. Ảnh trên slide được chụp từ ứng dụng thật đang chạy local ở chế độ Minh họa. Các con số trong ảnh không phải phép đo người và không được dùng làm kết quả thực nghiệm. Ứng dụng hiện chưa được khẳng định là dịch vụ công khai có hệ thống tài khoản. Nhãn chất lượng và lời giải thích giúp người dùng biết khi nào một chỉ số bị từ chối hoặc chỉ có ý nghĩa tham khảo.

Nguồn đối chiếu: E18, E20; `dashboard()` và AppTest.

## Slide 16 — Quy trình kiểm chứng toàn tuyến

Phân bổ: 40 giây theo phương án walkthrough.

Quy trình kiểm chứng toàn tuyến cần theo dõi cùng một session qua bốn điểm. Trước hết, Serial cho thấy quá trình thu, ghi flash và trạng thái ACK. Tiếp theo, log Collector phải khớp identity phiên và gói, đồng thời thể hiện lưu trước xác nhận. Trong MongoDB, cần đối chiếu đủ ba mươi gói đúng nội dung. Cuối cùng, dashboard phải tái dựng một nghìn năm trăm cặp và hiển thị cờ chất lượng tương ứng. Hiện chưa có bộ ảnh hoặc log phần cứng cùng phiên cho bốn điểm này, nên đây là walkthrough quy trình dự kiến, chưa phải báo cáo đã chạy end-to-end thành công. Không dùng ảnh khác phiên để ghép thành bằng chứng và chưa bố trí live demo.

Nguồn đối chiếu: E21; hướng dẫn firmware và kế hoạch kiểm thử, chưa có log thực nghiệm.

## Slide 17 — Kiểm thử, kết quả và giới hạn bằng chứng

Phân bổ: 55 giây.

Bằng chứng hiện có được chia theo mức độ khẳng định. Ở mức đã chạy phần mềm, bộ hai mươi lăm unittest đều đạt và script kiểm tra giao diện riêng cũng đạt trong lượt ngày ba tháng mười một, trên commit hiển thị. Phạm vi gồm cấu trúc gói, định danh gửi lại, xử lý thiếu mẫu, tín hiệu tổng hợp, thống kê nhiệt độ và các thành phần UI. Ở mức có nhánh trong mã nguồn, firmware và Collector có CRC, replay, timeout và xử lý xung đột digest, nhưng các nhánh đó vẫn cần thử lỗi thực tế theo đúng môi trường triển khai. Ở mức chưa đánh giá, nhóm chưa có kết quả end-to-end phần cứng, cắt nguồn, sai số so với thiết bị tham chiếu trên người, thời lượng pin hoặc độ trễ toàn tuyến. Vì vậy, tỷ lệ test đạt chỉ phản ánh các ca thử đã chạy, không suy ra độ chính xác của cảm biến hay mức an toàn của một sản phẩm y tế.

Nguồn đối chiếu: E19–E22, log mới trong analysis.

## Slide 18 — Kết luận và hướng phát triển

Phân bổ: 35 giây.

Kết quả chính của đề tài là một chuỗi mã nguồn thu, giữ và phân tích dữ liệu theo phiên, với cơ chế lưu trước ACK và nhánh ước tính có điều kiện chất lượng. Bộ kiểm thử phần mềm cung cấp bằng chứng cho một số hành vi quan trọng, còn phần cứng và hiệu chuẩn vẫn cần thực nghiệm. Hướng tiếp theo được ưu tiên theo thứ tự: thử lỗi mất mạng và mất nguồn; thu dữ liệu tham chiếu để đánh giá, hiệu chuẩn; sau đó đo tải, độ trễ và điện năng để mở rộng vận hành. Đây là các bước phát triển đề xuất. Nhóm xin cảm ơn hội đồng và sẵn sàng trao đổi về thiết kế cũng như giới hạn hiện tại.

Nguồn đối chiếu: E03–E21; kết luận theo phạm vi đã chứng minh. Các hướng phát triển được gắn nhãn đề xuất.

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
