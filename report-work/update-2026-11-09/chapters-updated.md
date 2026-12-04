# CƠ SỞ LÝ THUYẾT



## Tín hiệu PPG và cảm biến MAX30102

Quang thể tích đồ (Photoplethysmography – PPG) ghi nhận sự thay đổi hấp thụ ánh sáng liên quan đến biến thiên thể tích máu tại vùng mô khảo sát. Tín hiệu gồm thành phần nền biến thiên chậm (DC) và thành phần dao động (AC). Chuyển động, lực tiếp xúc, vị trí cảm biến và ánh sáng môi trường có thể làm biến dạng sóng.

Theo tài liệu MAX30102 của Analog Devices, cảm biến tích hợp LED đỏ, LED hồng ngoại, bộ thu quang, bộ chuyển đổi tương tự–số và FIFO. Vi điều khiển đọc dữ liệu qua I2C và cấu hình tốc độ chuyển đổi, dòng LED, độ rộng xung cùng số mẫu lấy trung bình. Tốc độ đầu ra sau lấy trung bình cần được phân biệt với tốc độ chuyển đổi bên trong.

Nhịp mạch có thể ước tính từ khoảng thời gian giữa các đỉnh PPG. Với tần số mẫu Fs và hai chỉ số đỉnh liên tiếp ni, ni+1, khoảng nhịp IBIi = (ni+1 − ni)/Fs, tính bằng giây. Giá trị tổng hợp được tính theo BPM = 60/median(IBIi). Tự tương quan cung cấp cách đối chiếu chu kỳ độc lập với vị trí đỉnh, nhưng cả hai cách đều có thể bị ảnh hưởng bởi nhiễu hoặc nhận nhầm hài.

Ước tính SpO₂ sử dụng tỷ số R = (ACRED/DCRED)/(ACIR/DCIR), sau đó áp dụng đường hiệu chuẩn. Theo hướng dẫn SpO₂ của Analog Devices, hệ số cần phù hợp với cấu trúc quang học và điều kiện thiết kế. Công thức tham khảo có trong mã MAX30102_by_RF là SpO₂ = −45,060R² + 30,354R + 94,845; việc dùng lại hệ số chưa chứng minh độ chính xác của module trong đề tài.

Phiên bản hiện tại thu dữ liệu RED/IR thô và thực hiện ước tính tại dashboard khi xem phiên. Nhịp mạch từ PPG không phải kết quả ECG; SpO₂ được ghi rõ là giá trị thử nghiệm chưa hiệu chuẩn. Dữ liệu gốc vẫn được giữ để kiểm tra và đối chiếu.

## Đo nhiệt độ hồng ngoại với GY-906/MLX90614

GY-906 sử dụng cảm biến hồng ngoại MLX90614 để thu nhận bức xạ từ đối tượng và xác định nhiệt độ không tiếp xúc. Theo tài liệu Melexis, cảm biến cung cấp nhiệt độ đối tượng và nhiệt độ cảm biến qua SMBus. Giá trị thứ hai được hệ thống hiển thị dưới tên nhiệt độ môi trường, nhưng có thể chịu ảnh hưởng của nguồn nhiệt xung quanh module.

Kết quả phụ thuộc vào độ phát xạ bề mặt, điều kiện môi trường và mức độ đối tượng bao phủ vùng nhìn. Thực nghiệm cần giữ ổn định vị trí, khoảng cách và bề mặt đo. Nhiệt độ bề mặt không được mặc định là nhiệt độ trung tâm cơ thể.

Để biểu diễn một phiên, hệ thống sử dụng trung vị các lần đọc nhiệt độ hợp lệ. Trung vị giảm ảnh hưởng của một số giá trị lệch; số lần đọc, min, max, trung bình và IQR vẫn được giữ để kiểm tra. Các lần đọc trùng temperature_at_ms chỉ được tính một lần. Thống kê này không thay thế hiệu chuẩn và không tự chuyển nhiệt độ bề mặt thành thân nhiệt.

## Cảm biến quán tính và cơ sở nhận diện nghi ngã

MPU tích hợp gia tốc kế ba trục và con quay ba trục. Gia tốc có thể biểu diễn theo g, tốc độ góc theo độ/giây. Độ lớn a = √(ax² + ay² + az²) và ω = √(gx² + gy² + gz²) giúp quan sát biến đổi chuyển động; khi đứng yên, độ lớn gia tốc thường gần 1 g do trọng lực. Gia tốc đo được không chỉ là gia tốc tịnh tiến.

Một ngưỡng va chạm đơn lẻ không đủ xác định ngã. Hệ thống dùng chuỗi dấu hiệu: chuyển động bất thường → va chạm trong cửa sổ → tĩnh sau va chạm cùng đổi hướng hoặc tốc độ quay đủ lớn. Chuỗi có thời gian giúp loại một số tình huống nhiễu; vị trí đeo lỏng vẫn có thể tạo báo nhầm hoặc bỏ sót.

Trong code, MPU được cấu hình ±8 g, con quay ±1.000 độ/giây và lấy mẫu danh định 100 Hz. Việc chấp nhận biến thể MPU dựa trên WHO_AM_I và đọc lại cấu hình thanh ghi trong MpuProfile.h. Các ngưỡng ở WearableConfig.h là giá trị thử nghiệm, chưa được hiệu chuẩn hay xác nhận trên người.

## Giao tiếp I2C

I2C sử dụng hai đường SDA và SCL để kết nối nhiều thiết bị có địa chỉ khác nhau trên cùng bus. Các đường tín hiệu cần điện trở kéo lên phù hợp. ACK/NACK trong giao dịch byte của I2C khác với ACK tầng ứng dụng xác nhận dữ liệu đã lưu trong hệ thống.

ESP32 sử dụng SDA tại GPIO21 và SCL tại GPIO22, tốc độ bus 100 kHz. MAX30102 ở địa chỉ 0x57, MLX90614 ở 0x5A và MPU ở 0x68 khi AD0 nối GND. Ba module dùng chung bus, nguồn logic SDA/SCL 3,3 V và GND. Nguồn cấp phải được đối chiếu với từng module thực tế.

Firmware dùng sensorMutex để tuần tự hóa truy cập Wire giữa vòng thu PPG và task MPU. Giải pháp này tránh hai task đồng thời thay đổi một giao dịch I2C; nó không tự bảo đảm không có lỗi bus hoặc gián đoạn mẫu.

## MQTT, TLS, NTP; gửi lại, loại trùng và ACK tầng ứng dụng

MQTT là giao thức truyền thông theo mô hình xuất bản–đăng ký. Bên gửi xuất bản thông điệp lên topic tại broker; broker chuyển thông điệp đến các bên đã đăng ký topic phù hợp. Mô hình này giúp tách thiết bị thu nhận khỏi chương trình xử lý dữ liệu.

Đặc tả MQTT 3.1.1 quy định QoS 0 gửi tối đa một lần, QoS 1 giao ít nhất một lần và có thể trùng lặp, còn QoS 2 thực hiện giao đúng một lần trong phạm vi trao đổi MQTT giữa hai đầu kết nối. QoS không tự xác nhận giao dịch lưu vào cơ sở dữ liệu của chương trình phía sau broker. Mức QoS ở từng chặng cũng phụ thuộc mức xuất bản và đăng ký thực tế.

TLS bảo vệ kết nối bằng mã hóa, kiểm tra tính toàn vẹn và xác thực máy chủ qua chứng chỉ. ESP32 cần có thời gian hệ thống phù hợp để kiểm tra hiệu lực chứng chỉ. NTP/SNTP hỗ trợ đồng bộ đồng hồ qua mạng trước khi thiết lập kết nối bảo mật.

Để xác nhận kết quả lưu trữ, hệ thống sử dụng ACK tầng ứng dụng do Collector tạo sau khi ghi dữ liệu gốc bền vững. Nếu chưa nhận được ACK phù hợp, thiết bị gửi lại cùng gói dữ liệu. Collector nhận diện gói theo thiết bị, phiên và chỉ số gói; nội dung được đối chiếu để phân biệt bản gửi lại hợp lệ với xung đột dữ liệu.

Đồng bộ NTP phục vụ TLS không đồng nghĩa các mốc lấy mẫu đã được chuyển sang UTC. Thời gian hoạt động của thiết bị và thời điểm nhận tại máy chủ cần được lưu, diễn giải riêng. Không suy ra tốc độ lấy mẫu PPG từ khoảng thời gian các gói MQTT đến máy chủ.

## MongoDB và Time-Series

MongoDB tổ chức dữ liệu thành document trong các collection. Một document có thể chứa thông tin thiết bị, định danh phiên, mảng mẫu và metadata. Cấu trúc này phù hợp với gói dữ liệu cảm biến được truyền dưới dạng JSON.

Theo tài liệu MongoDB, Time-Series collection hỗ trợ tổ chức dữ liệu gắn với thời gian. Trường timeField xác định thời điểm của document, còn metaField chứa thông tin mô tả chuỗi như định danh thiết bị. MongoDB nhóm các document phù hợp để tối ưu lưu trữ và truy vấn theo thời gian.

Trong đề tài, collection tiếp nhận dữ liệu gốc được tách khỏi Time-Series. Dữ liệu gốc là căn cứ phát ACK và phục hồi bước đưa dữ liệu sang collection phục vụ truy vấn. Collection thông thường sử dụng khóa định danh duy nhất để ngăn bản ghi trùng; quá trình đọc Time-Series tiếp tục loại trùng theo định danh gói.

Nhánh cảnh báo dùng collection thông thường cho lịch sử revision và trạng thái mới nhất, không dùng Time-Series để thay thế khóa duy nhất. Snapshot NVS trên ESP32 tách với LittleFS: NVS giữ trạng thái và outbox nhỏ, LittleFS giữ tệp phiên lớn hơn. Theo tài liệu Espressif, NVS tổ chức dữ liệu dạng khóa–giá trị trong flash.

## Cơ sở tiền xử lý và đánh giá dữ liệu

Tiền xử lý tạo các đại lượng hỗ trợ phân tích và không ghi đè dữ liệu gốc. IQR = Q3 − Q1 được dùng để đánh dấu giá trị nằm ngoài khoảng Q1 − 1,5 × IQR đến Q3 + 1,5 × IQR. Cờ này thể hiện ngoại lệ tiềm năng, không khẳng định mẫu sai. Trung bình trượt làm trơn biến động; sai phân thể hiện thay đổi giữa các mẫu; Min–Max đưa dữ liệu về thang đo chung.

Nhánh ước tính nhịp mạch và SpO₂ cần giữ quan hệ biên độ hai kênh. DC được tính từ trung bình dữ liệu thô; AC được tính bằng RMS của phần tín hiệu đã bỏ xu hướng và lọc. Không lấy DC từ tín hiệu đã band-pass, cũng không dùng hai kênh đã chuẩn hóa Min–Max riêng để tính R.

Bộ lọc thông dải giữ vùng tần số cần khảo sát và giảm nền cùng nhiễu ngoài dải. Lọc hai chiều được sử dụng cho phân tích cả phiên để tránh dịch pha, nhưng cần xem xét hiệu ứng biên. Các tiêu chí tuần hoàn, tính nhất quán giữa hai cách tính nhịp và tương quan RED/IR là cổng chất lượng kỹ thuật, chưa phải tiêu chuẩn xác nhận đúng lâm sàng.

Tính đầy đủ được kiểm tra bằng số gói duy nhất, tập chỉ số mẫu và tính liên tục. Tỷ lệ đầy đủ có thể tính bằng số mẫu hợp lệ duy nhất chia số mẫu kỳ vọng. Dữ liệu thiếu không được nội suy thành PPG quan sát. Một phiên đủ mẫu vẫn có thể bị từ chối ước tính nếu tín hiệu phẳng, bão hòa hoặc thiếu tính tuần hoàn.

Chất lượng phép đo và vị trí chỉ số so với khoảng tham khảo là hai nội dung riêng. Giá trị không tính được được biểu diễn bằng null, không thay bằng 0 hoặc suy thành bình thường. Nhãn màu của giao diện chỉ mô tả quy tắc đối chiếu trên các ước tính, không xác nhận tình trạng sức khỏe.

## Streamlit

Streamlit là framework mã nguồn mở xây dựng ứng dụng dữ liệu bằng Python, hỗ trợ biểu đồ, bảng, bộ lọc và tải tệp. Công cụ phù hợp với dashboard thực nghiệm có nhu cầu truy xuất và phân tích dữ liệu theo phiên.

Trong đề tài, Streamlit đọc dữ liệu MongoDB, tái dựng phiên và gọi module physiology.py để ước tính nhịp mạch, SpO₂ thử nghiệm cùng thống kê nhiệt độ. Ba tab Phân tích, Dữ liệu thô và Tiền xử lý giúp quan sát riêng kết quả tính toán, nguồn dữ liệu và bản biến đổi đã lưu. Dashboard phân tích phiên đã thu, không phải truyền trực tiếp từng mẫu trong khi thiết bị đang đo.

# PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG



## Yêu cầu chức năng và phi chức năng

Hệ thống phải thu hai kênh PPG theo cặp, dữ liệu nhiệt độ và tổ chức thành phiên. Thiết bị kiểm tra tiếp xúc, nhận biết lỗi thu, thông báo trạng thái và lưu phiên hoàn tất vào LittleFS trước khi gửi. Dữ liệu chưa được ACK phải được giữ để gửi lại.

Backend kiểm tra gói tin, lưu dữ liệu gốc, nhận diện bản gửi lại và phát ACK sau khi lưu thành công. Dashboard cho phép chọn thiết bị, chọn phiên, xem dữ liệu và xuất CSV. Nhánh phân tích mới cần kiểm tra chất lượng trước khi báo số, đồng thời cung cấp lý do khi không thể ước tính.

Nhánh cảnh báo phải đọc MPU và SOS khi thiết bị còn hoạt động, ưu tiên LED/còi báo động hơn đo/gửi. Trạng thái và sự kiện phải lưu để gửi lại sau RESET; bản active cũ không được mở lại cleared mới. Lệnh tắt từ web cần đúng định danh, còn hạn và phản hồi của thiết bị; chỉ ghi lệnh chưa được coi là tắt thành công.

Các kết quả gồm nhịp mạch ước tính, SpO₂ chưa hiệu chuẩn và trung vị nhiệt độ bề mặt. Giao diện phải phân biệt dữ liệu mô phỏng, kết quả đạt cổng kỹ thuật và các mức đối chiếu tham khảo. Việc tính toán khi xem không được làm thay đổi dữ liệu thô hoặc yêu cầu tài khoản chỉ đọc có quyền ghi MongoDB.

Yêu cầu phi chức năng tập trung vào tính toàn vẹn, khả năng phục hồi và bảo mật kết nối. Gói gửi lại giữ định danh ổn định; dữ liệu chưa xác nhận không bị ghi đè. Kết nối MQTT sử dụng TLS kiểm tra chứng chỉ. Triển khai hiện tại sử dụng một Collector, chưa cam kết khả năng mở rộng lớn hoặc giữ phiên đang thu trong RAM khi mất nguồn.

## Kiến trúc tổng thể

Hệ thống gồm ESP32, broker MQTT/TLS, Collector Python, MongoDB và Streamlit. ESP32 thực hiện hai nhiệm vụ: thu PPG và nhiệt độ theo phiên; giám sát chuyển động và nút SOS liên tục khi thiết bị đang hoạt động. Broker chuyển tiếp dữ liệu, sự kiện, xác nhận và lệnh giữa ESP32 với Collector.

Đường dữ liệu phiên là ESP32 → raw → Collector → raw_inbox → raw_timeseries → dashboard. ACK được phát sau khi dữ liệu gốc đã lưu bền vững, trước bước projection sang Time-Series. Dashboard đọc các gói của phiên, tái dựng mẫu và phân tích trong bộ nhớ.

Đường cảnh báo là ESP32 → event → Collector → alert_events và alert_states. Phản hồi event_ack xác nhận lưu trữ, không tắt còi tại thiết bị. Khi người dùng yêu cầu tắt trên web, lệnh được lưu vào alert_commands, Collector gửi qua topic command; chỉ sự kiện cleared khớp từ ESP32 mới xác nhận thao tác hoàn tất.

Wi-Fi được duy trì để chuyển sự kiện và nhận lệnh; firmware không còn chuyển sang deep sleep sau phiên. Task cảm biến/nút và task mạng được tách để tác vụ DNS, TLS hoặc replay không phải là một vòng chờ duy nhất chặn xử lý SOS. Không suy ra giám sát không gián đoạn qua RESET, mất nguồn, ghi flash hoặc lỗi bus.

{{FIG:architecture|Hình 3.1 Kiến trúc hệ thống và hai luồng dữ liệu}}

Nhánh preprocess.py lưu bản biến đổi riêng. Nhánh physiology.py chạy khi xem, giữ nguyên dữ liệu gốc và chưa tự ghi lịch sử ước tính vào MongoDB.

## Thiết kế phần cứng

Phần cứng gồm ESP32, MAX30102, GY-906/MLX90614, module MPU, nút SOS thường hở, ba LED báo trạng thái, còi chủ động và dây kết nối. MAX30102 và MLX90614 phục vụ phép đo theo phiên; MPU và nút SOS phục vụ nhánh cảnh báo.

{{FIG:wiring|Hình 3.2 Sơ đồ kết nối logic giữa ESP32 và các module}}

{{TABLE:wiring|Bảng 3.1 Phân bố chân và điều kiện kết nối}}

Mỗi LED sử dụng điện trở hạn dòng riêng, ví dụ 330 Ω, mắc theo chiều GPIO → điện trở → anode LED; cathode nối GND. Cấu hình hiện tại dùng LED active HIGH. Nút SOS nối GPIO33 với GND, dùng INPUT_PULLUP nên mức nhấn là LOW. Còi điều khiển GPIO25, active LOW; module dòng lớn cần tầng điều khiển phù hợp.

Firmware kiểm tra WHO_AM_I để nhận dạng MPU6050 (0x68), MPU6500 (0x70) hoặc MPU6515 (0x74). Đây là giá trị thanh ghi nhận dạng, không phải địa chỉ I2C: địa chỉ bus vẫn là 0x68. Không khẳng định module đang lắp là MPU6050 chỉ dựa trên nhãn bán hàng.

MAX30102 cần vị trí đặt ngón tay ổn định; MLX90614 phải hướng về bề mặt đo. Với mô hình đeo, thao tác cầm thiết bị để đo có thể ảnh hưởng chuyển động MPU, vì vậy cần khảo sát ảnh hưởng bố trí vỏ và vị trí đeo khi đánh giá báo nhầm.

## Thiết kế luồng hoạt động và các trạng thái thiết bị

Mỗi BOOT/RESET tạo yêu cầu một lượt đo. Thiết bị khôi phục LittleFS và journal cảnh báo, gửi phiên cũ trước khi thu mới. Yêu cầu đo chỉ được thực hiện khi không còn phiên chờ, sự kiện chưa ACK hoặc báo động đang hoạt động; các cảm biến và lưu trữ phải sẵn sàng.

Khi đủ điều kiện, thiết bị chờ tiếp xúc ổn định rồi thu đủ 1.500 cặp RED/IR và các lần đọc nhiệt độ hợp lệ. Phiên hoàn tất được lưu .tmp, kiểm tra và đổi tên .ready. Sau khi nhận đủ 30 ACK, tệp mới bị xóa. Thiết bị tiếp tục giám sát MPU/SOS; người dùng nhấn RESET để yêu cầu phiên mới.

{{FIG:lifecycle|Hình 3.3 Vòng đời một yêu cầu đo và nhánh giám sát độc lập}}

Khi xuất hiện SOS hoặc nghi ngã, báo động có ưu tiên cao hơn gửi dữ liệu và đo. Phiên đang thu trong RAM bị hủy; sau khi hủy/tắt báo động và xử lý hết backlog, yêu cầu đo chưa hoàn tất có thể được thử lại. Lỗi MPU hoặc tuổi mẫu vượt 100 ms cũng làm mất tính hợp lệ của chuỗi chuyển động và ngắt phiên thu.

SOS nhấn rồi thả ngắn tạo báo động ngay. Nghi ngã mở cửa sổ hủy sáu giây, LED đỏ nhấp nháy nhưng chưa phát còi; hết hạn mới kích hoạt còi và sự kiện active. Giữ SOS hai giây để hủy hoặc tắt báo động. Giữ nút ở trạng thái bình thường không tạo SOS khi thả; thao tác giữ không cắt nguồn.

Khi đã có phiên .ready nhưng truyền thất bại trong ngân sách 300 giây, thiết bị giữ tệp và thử replay lại sau khoảng 30 giây. Trạng thái này chặn phiên đo mới nhưng nhánh giám sát vẫn được lập lịch hoạt động.

## Thiết kế nhận diện nghi ngã và điều khiển báo động

FallDetector.h tổ chức ba trạng thái IDLE, MOVEMENT và POST_IMPACT. Ứng viên được mở khi gia tốc thấp hơn 0,65 g, tốc độ quay lớn hơn 150 độ/giây hoặc gia tốc vượt 2,5 g. Sau đó phải có va chạm vượt 2,5 g trong 1.000 ms; không bắt buộc có rơi tự do trước va chạm.

Trong 3.000 ms sau va chạm, cần tĩnh liên tục ít nhất 800 ms với |a − 1 g| < 0,20 g và ω < 25 độ/giây. Đồng thời hướng trọng lực phải thay đổi ít nhất 45° hoặc đỉnh tốc độ quay đạt ngưỡng. Nếu chuỗi đạt, thiết bị chuyển sang nghi ngã và bắt đầu cửa sổ hủy sáu giây.

{{FIG:fall_sequence|Hình 3.4 Chuỗi nhận diện nghi ngã theo máy trạng thái}}

Khoảng mẫu trên 100 ms, dữ liệu không hữu hạn hoặc hết cửa sổ làm hủy chuỗi. Sau hủy/tắt, thời gian chờ kích hoạt lại là sáu giây để hạn chế lặp cùng chuyển động. Đây là logic thử nghiệm; rơi riêng thiết bị có thể kích hoạt và ngã chậm có thể không đạt điều kiện.

## Thiết kế giao thức dữ liệu

Hệ thống sử dụng năm loại topic theo từng thiết bị. Bảng 3.2 phân biệt chiều và mức xuất bản thực tế; mọi ACK/lệnh từ Collector đều không retain.

{{TABLE:topics|Bảng 3.2 Các topic và mức giao nhận thực tế}}

Gói raw gồm schema_version, device_id, session_id, batch_index, batch_total, sample_start_index, sample_count, sample_rate_hz và hai mảng ir/red bằng chiều dài. Phiên hiện có 30 gói × 50 cặp; batch_index bắt đầu từ 1, sample_start_index từ 0.

object_temp, ambient_temp và temperature_at_ms mô tả lần đọc nhiệt độ gắn với gói; cùng mốc nhiệt độ có thể lặp ở nhiều gói. start_read_us/end_read_us là mốc đọc theo uptime, không phải UTC từng mẫu.

ACK raw gồm device_id, session_id, batch_index, sample_count và saved=true. Thiết bị chỉ nhận ACK khớp gói đang chờ. Bộ thiết bị–phiên–gói xác định khóa; digest phân biệt retry giống hệt với xung đột nội dung. ACK chỉ xác nhận lưu gốc, không xác nhận chất lượng tín hiệu.

Sự kiện có schema_version=1, device_id, event_id, revision, kind, state, uptime_ms, occurred_at, command_id và detector. kind nhận fall hoặc sos; active dùng revision 1, cleared dùng revision 2. occurred_at bằng 0 khi chưa có UTC hợp lệ; thời điểm server nhận được lưu riêng.

event_ack gồm device_id, event_id, revision và saved=true. ESP32 chỉ nhận ACK khớp phần tử đầu outbox. Lệnh command gồm device_id, event_id, command_id, action=clear_alarm và expires_at; thời hạn do server tạo là 60 giây. Không gửi stream mẫu gia tốc lên MongoDB: dữ liệu IMU hiện dùng tại thiết bị và log Serial.

## Thiết kế cơ sở dữ liệu

Cơ sở dữ liệu mặc định là signal_lab. Tám collection được chia thành nhóm dữ liệu đo và nhóm cảnh báo. Khóa, nguồn thời gian và cơ chế lưu giữ khác nhau theo vai trò từng collection.

{{TABLE:collections|Bảng 3.3 Các collection và vai trò lưu trữ}}

raw_inbox lưu gói gốc đã chuẩn hóa, digest và trạng thái projected, là căn cứ phát ACK. raw_timeseries dùng timeField=ts, metaField=meta, mỗi document chứa một gói mẫu; batch_id nối với inbox. Khi đọc phải loại trùng batch_id trước khi tái dựng theo vị trí mẫu.

alert_events giữ từng revision bất biến, khóa thiết bị–sự kiện–revision và digest nội dung. alert_states giữ trạng thái mới nhất của cùng sự kiện; điều kiện cập nhật revision ngăn bản active đến muộn mở lại sự kiện đã cleared. alert_commands giữ lệnh và tiến trình queued, sent, confirmed hoặc unconfirmed.

RETENTION_DAYS mặc định bảy ngày được áp dụng cho raw_inbox, hai collection Time-Series và processed_registry. quarantine có thời hạn bảy ngày cố định trong code. Ba collection cảnh báo hiện chưa có TTL tự động. TTL xóa bất đồng bộ; dữ liệu cần đối chiếu dài hạn phải được xuất hoặc cấu hình lưu giữ phù hợp.

Các kết quả BPM, SpO₂, cổng chất lượng và thống kê nhiệt độ được tính khi xem. Chúng chưa có collection lưu lịch sử riêng; không được nhầm với processed_timeseries.

# HIỆN THỰC HỆ THỐNG



## Firmware ESP32

Firmware chính là HealthRawDirect.ino, phối hợp với FirmwareTypes.h, Wearable.h, WearableConfig.h, FallDetector.h, MpuProfile.h và AlertJournal.h. Thư viện gồm Arduino-ESP32, SparkFun MAX3010x, Adafruit MLX90614/BusIO, PubSubClient và ArduinoJson. MPU được đọc thanh ghi qua Wire, không bổ sung thư viện MPU riêng.

wearableTask chạy core 1, ưu tiên 2, chu kỳ lập lịch danh định 10 ms để xử lý MPU, nút SOS, LED và còi. networkTask chạy core 0, ưu tiên 1, phục vụ kết nối và sự kiện. sensorMutex bảo vệ Wire, mqttMutex tuần tự hóa client MQTT, alertMutex bảo vệ trạng thái và hàng đợi cảnh báo. Chu kỳ lập lịch không phải số đo bảo đảm thời gian thực trong mọi tình huống.

MAX30102 được cấu hình RED/IR, tốc độ chuyển đổi 400 mẫu/giây, trung bình bốn mẫu, tạo đầu ra danh định 100 cặp/giây. Cấu hình được đọc kiểm tra lại. Ngưỡng IR tiếp xúc là 50.000, yêu cầu ổn định một giây. Mỗi phiên có 1.500 cặp, chia 30 gói × 50 cặp, thời gian mẫu danh định 15 giây.

Nhiệt độ được đọc khoảng mỗi giây, tối đa 16 lần trong cấu trúc phiên và cần ít nhất năm lần hợp lệ. Phiên bị hủy/thu lại khi mất tiếp xúc, lỗi FIFO hoặc I2C, gián đoạn phục vụ FIFO trên 100 ms; báo động hoặc MPU lỗi/mẫu quá cũ cũng ngắt phiên. Wi-Fi không bị tắt như luồng cũ.

RawSession giữ định dạng nhị phân cũ, kích thước theo static_assert là 12.632 byte. LittleFS giữ tối đa tám phiên, không ghi đè phiên chưa ACK và không tự format khi lỗi mount. Khi commit, firmware ghi .tmp, flush/close, đọc kiểm tra cấu trúc và CRC32 rồi đổi tên .ready. Tệp lỗi được giữ để chẩn đoán và chặn thu mới.

PubSubClient xuất bản raw bằng publish mặc định QoS 0. Nếu chưa có ACK, gói được gửi lại khoảng hai giây/lần. ACK_WAIT_MS hiện là 120.000 ms, tính từ lần publish thành công đầu tiên của gói; tổng ngân sách replay/upload là 300.000 ms. Chỉ khi đủ ACK cho cả phiên mới xóa tệp. Đăng ký QoS 1 của Collector không nâng mức xuất bản QoS 0 của thiết bị.

LED xanh dương sáng khi chờ/thu; LED xanh lá nháy 150 ms sáng và 850 ms tắt khi gửi raw hoặc còn sự kiện chờ. LED đỏ dành cho nghi ngã/báo động. Còi chỉ phát khi báo động active, không còn các tiếng bíp đo/gửi/hoàn tất của phiên bản cũ. Thứ tự hiển thị ưu tiên là báo động → gửi → đo.

NVS lưu snapshot journal_v3 gồm trạng thái nghi ngã/báo động và outbox tối đa 32 bản ghi. AlertJournal.h mã hóa byte tường minh, kiểm tra CRC và schema, tránh ghi trực tiếp phần đệm của struct. Journal cũ 16/32 bản ghi hợp lệ được chuyển sang khóa mới, giữ nguyên khóa gốc; journal V3 lỗi không tự quay về bản cũ.

Khi RESET, báo động active được khôi phục; nếu đang chờ hủy thì cửa sổ sáu giây bắt đầu lại. ACK chỉ loại bản ghi đầu hàng đợi đúng event_id/revision sau khi trạng thái loại bỏ đã được lưu. ACK không xóa trạng thái báo động hiện hành. Queue đầy không được ghi đè sự kiện chưa ACK; lỗi journal được báo và chặn đo mới.

Chẩn đoán qua Serial 9600 baud gồm I2C SCAN, WHO_AM_I, MPU ERROR, LED OUT, EVENT SENT và EVENT ACK. LED_TEST hỗ trợ kiểm tra ánh sáng từng chân. SIM_FALL/SIM_SOS mặc định tắt; khi bật chỉ dùng để kiểm thử luồng trạng thái, không chứng minh nhận diện ngã từ cảm biến.

## Cấu hình broker MQTT Cloud

Broker MQTT Cloud chuyển tiếp raw, ACK, sự kiện và lệnh. Với EMQX Cloud, cấu hình hostname, cổng TLS, tài khoản và CA theo dịch vụ sử dụng. Không đưa thông tin đăng nhập hoặc địa chỉ riêng vào báo cáo.

configure_mqtt_cloud.py tạo/cập nhật .env cho Python và MqttCloud.h cho ESP32, giữ cấu hình MongoDB hiện có. check_mqtt.py kiểm tra kết nối broker; WiFiConfig.h quản lý mạng Wi-Fi. Chỉ chạy một Collector tương ứng triển khai hiện tại.

ACL của thiết bị phải cho phép publish raw và event; subscribe ack, event_ack và command. Collector cần quyền ngược lại. ACL chỉ có raw/ack của phiên bản cũ phải được bổ sung; ACK và command dùng retain=False để tránh phát lại bản lưu cũ.

ESP32 đồng bộ thời gian trước TLS và vẫn kiểm tra CA/hostname. Nếu NTP không khả dụng, lệnh Serial TIME có thể đặt Unix time mới từ máy tin cậy; đây là đặt giờ thủ công, không chứng minh NTP đã hoạt động. Timeout phản hồi MQTT hiện là 15 giây, backoff kết nối lại 10 giây sau khi kết thúc lần thử. Kiểm tra DNS/TCP hỗ trợ tìm lỗi nhưng TCP thành công chưa xác nhận TLS/MQTT thành công.

## Collector Python: kiểm tra gói, lưu bền vững, loại trùng, phát ACK

collector.py sử dụng Paho MQTT và PyMongo, khởi tạo collection trước khi nhận dữ liệu và xử lý inbox còn chờ projection. Nếu MongoDB chưa sẵn sàng, chương trình chờ và thử lại. Collector đăng ký raw và event, phân nhánh kiểm tra theo topic.

Với raw, model.py kiểm tra topic/device_id, schema, kiểu số nguyên, độ dài RED/IR, chỉ số mẫu và gói. ADC hợp lệ nằm trong khoảng 0–262.143. _id là SHA-256 theo thiết bị–phiên–gói; digest được tính từ nội dung chuẩn hóa. Cùng khóa và digest là retry hợp lệ; cùng khóa nhưng digest khác bị từ chối.

save_raw ghi raw_inbox với WriteConcern(w=1, j=True). Sau khi ghi thành công hoặc xác nhận bản giống hệt đã có, Collector phát ACK QoS 1, retain=False. Theo tài liệu MongoDB, đây là xác nhận của một thành viên kèm journal, chưa phải majority và vẫn có giới hạn trước failover replica set.

{{FIG:raw_ack|Hình 4.1 Thứ tự lưu dữ liệu gốc và phát ACK tầng ứng dụng}}

Projection sang raw_timeseries được thử sau ACK. Nếu lỗi, raw_inbox vẫn giữ gói để phục hồi. Crash có thể tạo bản Time-Series lặp; phía đọc loại trùng batch_id. Khi ghi gốc thất bại, Collector không phát application ACK và kết nối lại; ESP32 tiếp tục giữ tệp.

Với event, validate_event giới hạn payload 1.024 byte, kiểm tra topic/thiết bị, event_id, schema_version=1, kind fall/sos, revision active=1 hoặc cleared=2 và các mốc thời gian. save_event ghi alert_events bất biến và cập nhật alert_states bằng write concern có journal trước khi trả event_ack. Digest khác trên cùng revision bị từ chối; active cũ không ghi đè cleared mới.

Worker lệnh chạy khoảng hai giây/lần, chuyển các yêu cầu còn hạn sang topic command bằng QoS 1, không retain. Publish thành công chỉ đổi thành sent. Sự kiện cleared khớp device_id, event_id và command_id mới đổi lệnh thành confirmed; lệnh hết hạn chưa được xác nhận chuyển unconfirmed.

{{FIG:clear_command|Hình 4.2 Quy trình yêu cầu tắt báo động và xác nhận từ thiết bị}}

ESP32 kiểm tra định danh lệnh, đúng báo động đang active và thời hạn với đồng hồ hợp lệ. Sau khi lưu trạng thái cleared vào NVS, thiết bị tắt báo động và gửi sự kiện phản hồi. Một ACK lưu trữ hoặc một thông báo sent trên server không thay thế xác nhận này.

## Tiền xử lý, phân tích tín hiệu và bảo toàn dữ liệu thô

{{FIG:analysis_branches|Hình 4.3 Hai nhánh xử lý từ dữ liệu gốc}}

frames.py sắp xếp gói theo sample_start_index, mở rộng thành bảng mẫu và tạo thời gian tương đối bằng chỉ số chia tần số danh định. Chương trình phát hiện thiếu hoặc chồng mẫu, tách đoạn để không nối biểu đồ qua gián đoạn. Mốc đọc FIFO và thời điểm nhận MQTT không được coi là timestamp phần cứng của từng mẫu.

preprocess.py là nhánh xử lý riêng, gắn cờ IQR, tính trung bình trượt năm mẫu, sai phân và Min–Max. Trung bình trượt và sai phân chỉ tính trong từng đoạn liên tục. Nhiệt độ được resample một giây, chỉ nội suy một ô thiếu đơn lẻ bên trong chuỗi và giữ cờ thiếu. Kết quả lưu riêng cùng phiên bản lab-preprocess-v1, không sửa raw.

Module physiology.py bổ sung nhánh ppg-research-v1, được dashboard gọi trực tiếp khi xem phiên. Nhánh này không dùng dữ liệu đã Min–Max. Đầu vào phải đủ phiên, liên tục, dài ít nhất tám giây, với Fs trong khoảng 20–3.200 Hz; trường hợp sai điều kiện trả kết quả không hợp lệ và lý do.

Các cổng đầu vào từ chối giá trị không hữu hạn, ADC chạm 0 hoặc 262.143, độ lệch chuẩn nhỏ hơn 1 và đoạn giá trị bằng nhau kéo dài ít nhất 0,2 giây. Hệ thống bỏ xu hướng tuyến tính, áp dụng Butterworth bậc ba thông dải 0,5–5 Hz bằng sosfiltfilt cho cả hai kênh, rồi bỏ 0,75 giây ở mỗi biên khi tính các đại lượng ước tính.

DC là trung bình toàn chuỗi raw; AC là RMS của phần lọc sau khi bỏ biên. Bộ xử lý yêu cầu RMS hai kênh không nhỏ hơn 1 và ACIR/DCIR không nhỏ hơn 0,0001. Đây là các mốc khởi đầu kỹ thuật, chưa được tối ưu bằng dữ liệu người đo.

Nhịp mạch được tìm trên hai cực tính của IR và đối chiếu tự tương quan trong khoảng mô hình 30–240 bpm. Cần tối thiểu năm đỉnh; BPM = 60/median(IBI). Nhịp được chấp nhận nếu chênh lệch với kết quả tự tương quan không vượt max(5 bpm, 10% BPM), CV của IBI không vượt 0,25 và đáp ứng điều kiện tuần hoàn của chương trình.

SpO₂ được tính từ R = (ACRED/DCRED)/(ACIR/DCIR), theo đa thức −45,060R² + 30,354R + 94,845 lấy từ mã tham khảo MAX30102_by_RF. Chỉ báo số khi nhịp đạt điều kiện, tương quan RED/IR ít nhất 0,8, 0,02 < R < 1,84 và kết quả trong (0; 100]. Chương trình không ép kết quả về 95–100%. Bộ hệ số chưa được hiệu chuẩn lại với module và phép lọc hiện tại; spo2_valid chỉ thể hiện đạt cổng kỹ thuật, calibration_status vẫn là unvalidated và clinical_level là null.

Nhiệt độ được loại trùng theo temperature_at_ms, giữ các lần đọc hữu hạn trong miền được chương trình chấp nhận và tính trung vị riêng cho vật thể, môi trường. Tiêu chí dao động nhỏ là tối thiểu năm lần đọc, IQR không quá 0,3 °C và khoảng max − min không quá 1 °C. Các mẫu lệch trong miền hợp lệ không bị âm thầm xóa; min và max vẫn giúp kiểm tra chúng.

Toàn bộ nhánh phân tích làm việc trên bản sao dữ liệu hoặc các mảng mới. Ước tính không được ghi đè raw, không tự lưu MongoDB và không làm thay đổi firmware, giao thức ACK hay thời điểm thiết bị xóa tệp.

## Dashboard Streamlit

Dashboard có hai nguồn Minh họa và MongoDB. Nguồn Minh họa được gắn banner riêng và chỉ dùng dữ liệu tổng hợp; nguồn MongoDB đọc các phiên đã lưu. Người dùng chọn thiết bị, phiên và khoảng lịch sử. Giao diện hiển thị số mẫu, số gói và thời điểm nhận gần nhất, đồng thời ghi rõ đây là phiên đã thu.

{{FIG:dashboard-demo|Hình 4.4 Dashboard phân tích chạy từ code hiện tại với nguồn Minh họa}}

Ba thẻ chính gồm Nhịp mạch ước tính, SpO₂ ước tính và Nhiệt độ bề mặt. Khi không đạt cổng chất lượng, chỉ số quang học được để trống và nêu lý do. Thẻ nhiệt độ dùng trung vị các lần đọc phân biệt, kèm số lần đọc và min–max; không áp ngưỡng sốt cho số đo bề mặt.

Tab Phân tích hiển thị IR đã lọc, nhiệt độ và chi tiết công thức cùng các chỉ số chất lượng. Tab Dữ liệu thô giữ biểu đồ RED/IR, bảng mẫu, xuất CSV và JSON phân tích. Tab Tiền xử lý hiển thị kết quả preprocess.py đã lưu, tách biệt với các ước tính được tính ngay khi xem.

Giao diện đối chiếu nhịp mạch với khoảng 60–100 bpm và dùng hai mốc ≤40 hoặc ≥131 bpm cho nhãn lệch lớn. Tài liệu triển khai tham khảo AHA và RCP NEWS2 (2017), nhưng quy tắc này không phải tổng điểm NEWS2. Với SpO₂, nhãn được chia ≥95%, >92 đến <95% và ≤92%, tham khảo bối cảnh theo dõi tại nhà trong hướng dẫn NHS England (2022). Đây là quy tắc giao diện trên ước tính chưa hiệu chuẩn, không phải kết luận lâm sàng.

Nhận xét tổng hợp lấy mức đối chiếu cao hơn của các chỉ số hiện có theo logic chương trình. Khi thiếu một ước tính, hệ thống không tổng hợp thành Bình thường; thiếu năm lần nhiệt độ hợp lệ cũng chặn mức tổng hợp này. Chất lượng dữ liệu và mức đối chiếu vẫn được trình bày riêng; clinical_level giữ null.

Ngưỡng đồ thị raw do người dùng tùy chỉnh không thay đổi các mức đối chiếu trong physiology.py. Khi bật tự cập nhật, dữ liệu và bảng cảnh báo được làm mới theo chu kỳ hai giây. Việc đọc/phân tích phiên không cần quyền ghi; điều khiển cảnh báo cần quyền riêng phù hợp.

Ở nguồn MongoDB, render_alert_panel được gọi trước bộ chọn thiết bị/phiên. Vì vậy thiết bị chỉ có SOS/ngã, chưa có gói PPG, vẫn có thể xuất hiện để xem và gửi yêu cầu tắt. Không có sự kiện không chứng minh thiết bị đang online.

Bảng cảnh báo hiển thị loại SOS/nghi ngã, thời điểm server nhận, trạng thái và tiến trình lệnh tắt. Nút Yêu cầu tắt báo động tạo bản ghi lệnh, không kết luận thiết bị đã tắt. confirmed chỉ xuất hiện sau phản hồi khớp; hết hạn khi chưa có phản hồi hiện unconfirmed. Thiết bị không gửi heartbeat không-ngã định kỳ.

{{FIG:dashboard-raw|Hình 4.5 Tab dữ liệu thô với phiên tổng hợp để minh họa giao diện}}

Hai ảnh giao diện được chụp từ web.py ngày 09/11/2026 ở nguồn Minh họa. Các chỉ số và đường sóng trong ảnh là dữ liệu tổng hợp, không phải kết quả đo người hay bằng chứng end-to-end phần cứng.

## Quản lý cấu hình và bảo mật

Python đọc .env; firmware đọc WiFiConfig.h và MqttCloud.h. Các tệp riêng được Git bỏ qua. configure_mqtt_cloud.py phải giữ cấu hình MongoDB khi cập nhật broker; thông tin đăng nhập không đưa vào báo cáo hoặc ảnh chụp.

TLS kiểm tra CA/hostname; firmware không dùng setInsecure, Python bật tls_set khi cấu hình TLS. Máy chỉ xem có thể dùng MongoDB chỉ đọc; thao tác tắt cần quyền ghi alert_commands. Collector cần quyền ghi và ACL tương ứng năm topic. Dashboard chưa có phân quyền người dùng riêng.

Khi nâng cấp cần giữ phân vùng và Erase All Flash=Disabled; không format LittleFS/NVS để sửa lỗi mạng. Bảo vệ quyền truy cập dịch vụ và nơi triển khai web, tránh công khai mật khẩu hoặc URI có credential.

# KIỂM THỬ VÀ ĐÁNH GIÁ



## Môi trường, kịch bản và tiêu chí đánh giá

Nội dung hiện thực được đối chiếu tại commit 1fde7f0922181ff1e33b64a37bf2461ed1f48242, ngày cập nhật báo cáo 09/11/2026. Môi trường phần mềm gồm Python, các dependency của iot_lab và trình biên dịch C++ dùng cho kiểm thử native. Các thay đổi cấu hình riêng không được công bố.

Phần cứng thiết kế gồm ESP32, MAX30102, MLX90614, MPU, ba LED, SOS và còi. Bộ kiểm thử tự động dùng dữ liệu tổng hợp, mock cơ sở dữ liệu và Streamlit AppTest. Không kết nối phần cứng hoặc ghi dịch vụ dữ liệu thật trong các ca tự động.

Tiêu chí cho dữ liệu đo là đủ 30 gói duy nhất/1.500 cặp, giữ định danh khi retry, nhận biết khoảng thiếu và chỉ xóa tệp sau đủ ACK. Tiêu chí cảnh báo là không ACK khi ghi lỗi, không mở lại cleared bởi active cũ, không báo tắt thành công chỉ từ queued/sent và không ghi đè hàng đợi chưa ACK.

Các kịch bản trên mạch thật được trình bày như quy trình cần kiểm chứng. Đánh giá độ nhạy phát hiện ngã, báo nhầm, sai số sinh lý, độ trễ và pin cần số liệu thực nghiệm riêng; không suy ra từ kết quả mock hoặc sóng tổng hợp.

## Kiểm thử tự động và mô phỏng

Ngày 09/11/2026, unittest discover chạy lại 33 kiểm thử: tất cả đạt, không có ca bị bỏ qua. Trình biên dịch C++ khả dụng nên test_native_fall_sequence đã biên dịch và chạy các header dùng chung với firmware. Script tests/test_ui.py chạy riêng cũng đạt.

{{TABLE:tests|Bảng 5.1 Kết quả kiểm thử tự động tại commit 1fde7f0}}

Các kiểm thử pipeline xác nhận phiên Minh họa được tái dựng thành 1.500 cặp PPG, 15 mốc nhiệt độ phân biệt và tốc độ danh định 100 Hz. Khi bỏ một gói 50 mẫu, kết quả còn 1.450 mẫu, có khoảng gián đoạn và không được nội suy thêm PPG. Dữ liệu ADC không hợp lệ, topic không khớp hoặc mảng khác chiều dài bị từ chối.

Kiểm thử gửi lại xác nhận thay đổi thời điểm gửi không làm đổi định danh và digest của cùng nội dung; thay một giá trị cảm biến làm digest khác đi trong khi định danh gói giữ nguyên. Nhóm hợp đồng firmware–Collector kiểm tra 30 gói và thông tin ACK tương ứng. Các ca cấu hình kiểm tra việc giữ URI, xử lý ký tự mật khẩu và không sử dụng cấu hình mẫu như kết nối hoạt động.

Nhóm PhysiologyTests sử dụng sóng tổng hợp ở 45, 80, 120 và 150 bpm, với tần số 50 hoặc 100 Hz và có trường hợp đảo cực tính. Các ca kiểm tra yêu cầu nhịp ước tính lệch không quá 2 bpm so với giá trị tạo sóng và dữ liệu raw không bị thay đổi. Đây là tiêu chí của tín hiệu tổng hợp, không phải sai số đã được đo trên người.

Với R tạo sóng bằng 0,5, kiểm thử yêu cầu tỷ số tính lại xấp xỉ 0,5 và SpO₂ từ đa thức xấp xỉ 98,757%, đồng thời giữ calibration_status=unvalidated và clinical_level=null. Bộ test còn kiểm tra phiên thiếu, khoảng trống, clipping, tín hiệu phẳng, nhiễu ngẫu nhiên và hai kênh không tương quan. Kết quả số trong ca này chỉ kiểm tra công thức, không xác nhận độ chính xác đo oxy.

Kiểm thử nhiệt độ giữ 15 lần đọc phân biệt sau khi loại một bản trùng. Với 14 giá trị 34,2 °C và một giá trị 80 °C, trung vị vẫn là 34,2 °C, max vẫn là 80 °C và cờ ổn định là false. Các ca khác kiểm tra dữ liệu không hữu hạn, ranh giới phân loại số thập phân và việc thiếu nhiệt độ không tạo mức tổng hợp Bình thường.

Script tests/test_ui.py được chạy riêng và đạt: dashboard khởi tạo không có exception, có ba thẻ đúng tên, nhịp mạch và nhiệt độ có giá trị trong nguồn Minh họa, ba tab đúng thứ tự, có banner dữ liệu mô phỏng và dòng chưa có kết luận y khoa. Ca này không xác nhận mọi nhánh giao diện với MongoDB hoặc hành vi tương tác trên mọi thiết bị.

Các kiểm thử nêu trên không mô phỏng đầy đủ giao dịch journal MongoDB, gián đoạn nguồn hay đáp ứng quang học của cảm biến thật. Kết quả đạt chỉ áp dụng cho phạm vi phần mềm được thực thi.

Bảy ca WearableProtocolTests kiểm tra schema/topic, retry bất biến, xung đột digest, không ACK khi DB lỗi, confirmed theo đúng phản hồi, publish lệnh không retain và kiểm thử native. Native kiểm tra chuỗi chuyển động, khoảng mẫu lỗi, mã hóa/CRC journal V3, migration legacy 16/32 bản ghi và nhận dạng MPU.

AlertUITests chạy AppTest với MongoStore giả lập không có phiên đo nhưng có cảnh báo. Nút yêu cầu tắt vẫn hiển thị; sau thao tác chỉ xuất hiện thông báo chờ Collector, chưa có thông báo ESP32 đã tắt. Ca này không xác nhận đường truyền thật hoặc thời gian đáp ứng của thiết bị.

## Kiểm thử tích hợp end-to-end trên phần cứng

Kiểm chứng dữ liệu đo cần theo dõi cùng device_id/session_id từ Serial đến Collector, raw_inbox, raw_timeseries và dashboard. Sau BOOT/RESET, phải xử lý backlog/báo động trước; kết quả đạt là 30 ACK, xóa đúng tệp và tái dựng 1.500 cặp. Nhấc tay giữa thu hoặc kích SOS phải hủy phiên RAM, không tạo phiên hoàn chỉnh giả.

Kiểm chứng cảnh báo cần nhấn/thả SOS ngắn, quan sát LED đỏ/còi và đối chiếu cùng event_id trong log, alert_events, alert_states và web. Giữ SOS hai giây phải tắt cục bộ, lưu cleared và đồng bộ trạng thái; RESET khi đang báo động phải khôi phục cảnh báo đã lưu.

Kiểm chứng tắt từ web cần ghi command_id. queued hoặc sent chỉ thể hiện tiến trình; điều kiện hoàn tất là ESP32 thực sự tắt, lưu NVS, gửi cleared khớp lệnh rồi web hiện confirmed. Cần thử lệnh hết hạn, sai event_id và thiết bị offline.

Với nghi ngã, SIM_FALL chỉ kiểm tra cửa sổ sáu giây, còi/LED, lưu và truyền. Kiểm thử chuyển động phải dùng log mẫu MPU và điều kiện bố trí thực tế; không yêu cầu người cao tuổi thực hiện động tác ngã. Chưa có hồ sơ thử nghiệm phần cứng cùng phiên/sự kiện đủ để công bố các kịch bản này đã đạt.

## Kiểm thử khả năng phục hồi và toàn vẹn dữ liệu

Mất mạng sau khi có .ready phải giữ tệp, thử replay trong ngân sách giới hạn rồi thử lại sau khoảng 30 giây, vẫn giám sát MPU/SOS. Backlog raw và sự kiện chưa ACK chặn lượt đo mới. Mất ACK phải tạo retry cùng nội dung; khóa/digest gốc không tăng bản ghi raw_inbox.

Mất nguồn cần tách thời điểm thu RAM, ghi .tmp, đã có .ready và đang xóa sau ACK. RAM chưa commit có thể mất; tệp tạm chỉ phục hồi nếu đủ cấu trúc/CRC. CRC sai, lỗi mount hoặc flash gần đầy phải báo lỗi, giữ dữ liệu và không tự format.

Với cảnh báo, thử offline → SOS → RESET → kết nối lại, đối chiếu alarm snapshot và hàng đợi NVS. Gửi lại active sau cleared không được mở lại trạng thái trên web. ACK sự kiện sai revision hoặc sai ID không được loại đầu hàng đợi; ACK lưu thành công không làm tắt còi.

Các ca journal phải gồm CRC sai, journal V3 không đọc được, chuyển đổi legacy 16/32 bản ghi và hàng đợi đầy. Khi đầy, không loại sự kiện chưa ACK để nhường chỗ; lệnh tắt có thể phải chờ có chỗ và thao tác giữ nút cần thử lại. Các ca codec native chỉ xác nhận logic mã hóa, chưa kiểm chứng tính nguyên tử khi mất nguồn trên flash thực.

Nếu projection raw bị ngắt sau khi phát ACK, kiểm tra raw_inbox vẫn còn, có thể chiếu lại sang Time-Series và phía đọc không đếm mẫu lặp. Việc phục hồi phụ thuộc thời hạn lưu giữ; TTL không phải cơ chế sao lưu dài hạn.

## Đánh giá dữ liệu thu nhận và hiệu năng

Kết quả tự động cho thấy các ca công thức, từ chối dữ liệu lỗi, hợp đồng ACK, chống rollback sự kiện và trạng thái yêu cầu tắt đã thiết kế hoạt động trong phạm vi kiểm thử. Chưa có dữ liệu đối chứng trên người để công bố MAE/RMSE của BPM hoặc SpO₂; spo2_valid=true chỉ thể hiện vượt cổng kỹ thuật.

Thời gian mẫu danh định là 1.500/100 = 15 giây, chưa gồm chờ tiếp xúc, lưu flash và truyền. Các mốc start_read_us/end_read_us là thời điểm đọc theo uptime; clock=device_uptime và clock_synced=false của payload raw không cho phép suy ra độ trễ UTC. occurred_at của sự kiện có thể bằng 0 khi thiết bị chưa có giờ hợp lệ; web hiển thị received_at của server.

Collector ghi db_ms và collector_ms cho raw; publish_to_python_ms chỉ có ý nghĩa khi timestamp đáp ứng điều kiện đồng bộ trong model. Chu kỳ task MPU 10 ms, thử lại event hai giây và làm mới web hai giây là cấu hình, không phải số đo độ trễ cảnh báo toàn tuyến.

Firmware đã bỏ deep sleep để duy trì giám sát, nên không thể tiếp tục dùng nhận định tiết kiệm pin của phiên bản cũ. Cần đo dòng khi giám sát, thu, TLS, gửi lại và báo còi. Chưa có số đo thời lượng pin, thử tải nhiều thiết bị hoặc độ trễ end-to-end phần cứng.

Đối với ngã, cần dữ liệu hoạt động hằng ngày và tình huống thử có kiểm soát để tính tỷ lệ phát hiện, bỏ sót và báo nhầm theo vị trí đeo. Bộ native chỉ kiểm tra một số chuỗi tổng hợp; không cung cấp độ nhạy hay độ đặc hiệu thực tế.

## Hạn chế và thảo luận

Thuật toán PPG sử dụng baseline lọc, tìm đỉnh và tự tương quan. Ngưỡng chất lượng là tham số kỹ thuật ban đầu, chưa tối ưu bằng tập kiểm chứng theo người. SpO₂ chưa hiệu chuẩn theo module/quang học và nhiệt độ đo là bề mặt, chưa có phép chuyển sang nhiệt độ trung tâm.

Nhận diện ngã dựa trên chuỗi gia tốc–quay–tĩnh và ngưỡng thử nghiệm. Thiết bị đeo lỏng có thể chuyển động khác cơ thể; rơi thiết bị có thể gây báo nhầm, ngã chậm/trượt có thể bị bỏ sót. Chưa có kiểm chứng để sử dụng như thiết bị bảo vệ an toàn hoặc chẩn đoán.

Giám sát liên tục ở đây là thiết bị duy trì task khi còn hoạt động, không ngủ sâu sau phiên. Mất nguồn/RESET, ghi flash, lỗi bus hoặc MPU quá cũ vẫn có thể tạo khoảng mù. SOS và cảnh báo cục bộ không bảo đảm sự kiện đã tới web khi mạng hoặc Collector ngừng.

LittleFS và NVS có dung lượng hữu hạn; phiên RAM chưa lưu có thể mất. Queue cảnh báo đầy không ghi đè, nhưng có thể làm chậm việc ghi sự kiện chuyển trạng thái. Lưu MongoDB dùng w=1, j=True có giới hạn trước failover và không được diễn giải là sao lưu nhiều bản đạt majority.

Backend hiện dùng một Collector, chưa có phân quyền người dùng tích hợp trong dashboard. Nhánh raw có TTL; cảnh báo chưa có TTL; ước tính khi xem chưa có lịch sử bất biến. Các giới hạn về công suất, sai số, phục hồi nguồn và tải nhiều thiết bị vẫn cần đo.

# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN



## Kết quả đạt được so với mục tiêu

Đề tài đã hiện thực chuỗi thu PPG/nhiệt độ theo phiên bằng ESP32, truyền MQTT/TLS, ghi MongoDB và phân tích qua Streamlit. LittleFS, CRC, retry, định danh/digest và ACK sau lưu dữ liệu gốc hỗ trợ phục hồi phiên đã commit. Hai nhánh khảo sát và phân tích giữ nguyên raw để đối chiếu.

Hệ thống bổ sung giám sát MPU/SOS, LED/còi, cửa sổ hủy nghi ngã, snapshot/outbox NVS và giao thức sự kiện có revision. Lệnh tắt từ web có thời hạn và chỉ được xác nhận khi ESP32 phản hồi cleared khớp. Firmware chuyển từ đo–gửi–deep sleep sang đo một lượt và tiếp tục giám sát.

Ngày 09/11/2026, 33 kiểm thử unittest và script kiểm tra dashboard chạy lại đều đạt; kiểm thử native C++ được thực thi, không bị bỏ qua. Kết quả này xác nhận phạm vi logic phần mềm đã kiểm tra, chưa chứng minh nhận diện ngã trên người, sai số cảm biến, thời lượng pin hoặc phục hồi mất nguồn trên mạch thật.

Mô hình phù hợp nghiên cứu thu thập, lưu trữ, phân tích tín hiệu theo phiên và thử nghiệm cơ chế cảnh báo. Các ước tính sinh lý và nhận diện nghi ngã đều chưa có xác nhận sử dụng y tế.

## Hướng phát triển

Ưu tiên tiếp theo là hồ sơ kiểm chứng trên phần cứng, đồng bộ log theo session_id/event_id/command_id. Cần thử mất mạng, mất ACK, RESET và ngắt nguồn ở các thời điểm lưu; đồng thời đo độ trễ toàn tuyến và dòng tiêu thụ trong chế độ giám sát liên tục.

Với phát hiện ngã, cần đánh giá độ nhiễu/bias MPU, hình học vỏ và vị trí đeo, thu dữ liệu hoạt động bình thường trước khi điều chỉnh ngưỡng. Tham số phải được chọn và đánh giá trên các tập dữ liệu tách biệt; công bố cả báo nhầm và bỏ sót thay vì chỉ trình diễn chuỗi kích hoạt.

Với PPG/nhiệt độ, cần dữ liệu có tham chiếu và phương pháp hiệu chuẩn phù hợp, báo đồng thời sai số và tỷ lệ phiên bị từ chối. SpO₂ và chuyển đổi nhiệt độ bề mặt sang thân nhiệt là các bài toán cần nghiên cứu riêng.

Về vận hành, có thể lưu kết quả phân tích kèm phiên bản/đầu vào, bổ sung sao lưu, phân quyền giao diện, quản lý thiết bị và cấu hình. Khi tăng số Collector/người xem phải thiết kế phối hợp projection, cache và kiểm thử tải. Tối ưu năng lượng phải giữ yêu cầu giám sát, không đưa thiết bị vào deep sleep làm mất nhiệm vụ cảnh báo.