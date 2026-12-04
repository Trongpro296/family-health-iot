# Chẩn đoán PPG và thử thời gian ổn định — 29/11/2026

## Dữ liệu quan sát

- Ba phiên gần nhất của esp32-01 đều đủ 30 gói/1.500 cặp, bị từ chối với lý do tính tuần hoàn yếu.
- Phiên theo ảnh Serial: `esp32-01-a204f907d904a7f3-1`.
- Metadata thời gian đọc của phiên mới: khoảng 15,019 giây cho 1.500 cặp, phù hợp Fs danh định 100 Hz; không thấy thiếu mẫu từ cơ chế hiện có. Thời gian service FIFO không thay thế đo timing điện tử độc lập.
- Không chạm biên ADC và không có flatline kéo dài theo cổng hiện tại; IR vượt ngưỡng nhận ngón tay trong phiên.
- Autocorrelation cực đại khoảng 0,201, dưới cổng 0,50. IR/RED tương quan cao nhưng điều này không chứng minh có xung mạch tốt.
- Dạng sóng có biến động nền lớn ở đầu/giữa; phần cuối biên độ nhỏ hơn. Các đoạn phân tích phụ cũng không đạt. Không chọn một đoạn ngắn để ép kết quả.
- Chưa xác định chắc nguyên nhân: thay đổi tiếp xúc/áp lực, bố trí quang học, nguồn/module hoặc vấn đề thu/xử lý cần kiểm tra tiếp. Không suy nguyên nhân sức khỏe từ tín hiệu này.
- Chưa thấy bằng chứng lỗi truyền hoặc thiếu gói gây ra lần từ chối này.

Raw và đồ thị chỉ lưu cục bộ ở `iot_lab/data/ppg-diagnostics/` (Git bỏ qua). Cài matplotlib vào .venv-home để vẽ chẩn đoán; không thêm matplotlib thành dependency bắt buộc cho collector.

## Điều chỉnh thử đã chuẩn bị

- Trong HealthRawDirect.ino: tăng CONTACT_STABLE_MS từ 1.000 lên 10.000 ms để chờ sau đặt ngón tay trước bắt đầu phiên raw.
- Khoảng chờ chỉ kiểm tra tiếp xúc liên tục qua ngưỡng IR; **không phải cổng xác nhận chất lượng PPG mới**.
- Serial có hướng dẫn chờ 10 giây + giữ thêm khoảng 15 giây và log CONTACT SETTLING đếm ngược.
- Không thay cổng physiology.py, công thức SpO2, số mẫu, Fs, raw layout, MQTT/ACK hoặc dữ liệu đã lưu.

## Kiểm chứng phần mềm

- Compile FQBN esp32:esp32:esp32/core 3.3.12: PASS, sketch 1.125.586 byte (85%), global variables 71.972 byte (21%).
- test_firmware_contract: 3 PASS; test_physiology: 9 PASS.
- git diff --check: PASS.
- **Chưa upload bản điều chỉnh**, chưa có phiên mới để chứng minh cải thiện.

## Thử trên mạch tiếp theo

1. Upload bản điều chỉnh bằng IDE, giữ partition và không erase toàn flash.
2. Đặt cảm biến/mạch cố định; dùng vị trí đặt tay có điểm tựa, tì nhẹ, không nắn/chỉnh áp lực trong lúc chờ/thu.
3. Chờ CONTACT SETTLING về hết, sau đó CAPTURE và samples tăng tới 1.500; tổng sau tiếp xúc liên tục khoảng 25 giây.
4. Đối chiếu session mới, waveform, autocorrelation và lý do từ chối với phiên trước. Ghi cả lượt đạt và không đạt.
5. Nếu tiếp tục không đạt, lấy ảnh mặt cảm biến/module và dây nguồn để xác minh phần cứng; cân nhắc sketch chẩn đoán MAX riêng trước thay thuật toán.

BASE-03 vẫn DOING; điều chỉnh thử này không được ghi thành giải pháp đã khắc phục thành công.

## Kiểm tra phiên tiếp theo lúc 19:45 UTC+7

- Session `esp32-01-05c62f89aba81abb-1`: đủ 30 gói/1.500 cặp, complete=true, không có cảnh báo thiếu/chồng mẫu.
- Autocorrelation cực đại khoảng 0,177; vẫn dưới cổng 0,50, chưa cải thiện so với phiên trước khoảng 0,201.
- BPM/SpO2 vẫn bị từ chối vì tính tuần hoàn yếu. Chưa thay ngưỡng hoặc ép chỉ số.
- Schema raw hiện chưa có firmware build ID; cần đối chiếu Serial CONTACT SETTLING để xác nhận mạch thật đã chạy bản chờ 10 giây trước khi quy kết kết quả cho thay đổi firmware.
- Bước tiếp theo: lấy ảnh mặt module MAX30102 và dây nguồn/I2C để đối chiếu; xác minh log CONTACT SETTLING. Chưa có căn cứ kết luận cảm biến hỏng hoặc quy tắc phần mềm đúng cho mọi tín hiệu thực.

## Đối chiếu bản đang được dùng

Người dùng xác nhận bộ thiết bị từng đo được và yêu cầu tự xác minh log. Truy cập UI qua computer-use hiện không khả dụng (native pipe unavailable); không mở COM7 để tranh cổng Serial Monitor.

- Cached source của Arduino IDE tại sketch AA3BB4896F102DF5484E0F036D95A6DF ghi CONTACT_STABLE_MS=1000, không chứa CONTACT SETTLING; source cache lúc 19:20:42, binary lúc 19:21:55 ngày 29/11/2026.
- Binary do CLI biên dịch trong .build/base01-verify lúc 19:42:32 có CONTACT SETTLING; nguồn workspace hiện có thời gian chờ 10.000 ms.
- Session 05c62f89aba81abb bắt đầu thu ở uptime khoảng 3,877 giây; session f17f3a8e0493cbfc bắt đầu ở khoảng 3,531 giây. Đây không phù hợp với lần thu mới phải chờ tiếp xúc đủ 10 giây kể từ boot trong điều kiện không wrap uptime.
- Các bằng chứng cho thấy thiết bị vẫn chạy bản trước điều chỉnh. Kết quả các phiên này chưa thể dùng để kết luận thay đổi chờ 10 giây không có tác dụng.
- Ưu tiên mở lại đúng source trên đĩa, xác minh hằng số/log mới và upload lại; chưa cần tháo dây hoặc yêu cầu lặp lại thao tác đặt tay trên bản cũ.
- Chưa kết luận nguyên nhân mất chất lượng đã được giải quyết; cần xác nhận một phiên mới chạy đúng firmware rồi đánh giá tiếp code/cấu hình thu và phần cứng nếu cần.

## Phiên 19:58 — kiểm chứng sau bản chờ 10 giây

- Session `esp32-01-0b044da8a7d695db-1`: đủ 30 gói/1.500 cặp, complete=true; thời gian thu khoảng 15,015 giây.
- Arduino IDE cached source lúc 19:54:50 có CONTACT_STABLE_MS=10000 và CONTACT SETTLING. Phiên bắt đầu ở uptime khoảng 13,996 giây, phù hợp bản chờ 10 giây; khắc phục sự lệch bản ở các lượt trước.
- Autocorrelation cực đại khoảng 0,246, vẫn dưới cổng 0,50; BPM/SpO2 chưa đạt. Tăng thời gian chờ chưa giải quyết được vấn đề chất lượng của lượt này.
- Không khẳng định module hỏng hoặc nguyên nhân chắc chắn là đặt tay. Cần đối chiếu bằng bài thử MAX30102 độc lập/thuần thư viện để tách ảnh hưởng thu mẫu, tác vụ dùng chung và xử lý backend.
- Chưa sửa cổng chất lượng hoặc công thức chỉ để sinh số. BASE-03 vẫn DOING.

## Chuẩn bị bài thử độc lập

- Đã tạo firmware/MAX30102Diagnostic/MAX30102Diagnostic.ino và README riêng, dùng thư viện SparkFun đã cài, gọi thuật toán Maxim tham chiếu.
- Output 25 Hz (sensor 100 / average 4), cửa sổ 100 cặp, cập nhật mỗi 25 cặp; có static_assert FreqS=25/BUFFER_SIZE=100 để tránh dùng nhầm Fs 100 Hz của firmware chính.
- Đọc cặp RED/IR cùng FIFO tail; cửa sổ lỗi do contact/gap/overflow bị bỏ. Log hiển thị HRvalid/SPO2Valid, chỉ in số tham chiếu khi cờ tương ứng hợp lệ và không clipping; không dùng các cờ này thay chất lượng backend.
- Giữ SDA21/SCL22 và nguồn đã dùng, Serial 115200; không khởi chạy MQTT/MLX/MPU/SOS hoặc truy cập flash/NVS.
- Compile core 3.3.12, FQBN esp32:esp32:esp32: PASS, 299.240 byte (22% sketch), 25.572 byte (7% global RAM).
- Chưa nạp vào mạch hoặc có kết quả reference trên thiết bị. Người dùng cần upload đúng sketch, giữ partition và erase Disabled, lấy 10 dòng REF liên tiếp để đối chiếu.
- Khôi phục firmware chính và Serial 9600 sau chẩn đoán theo README. BASE-03 vẫn DOING.

## Bản chẩn đoán V2 sau phản hồi còi/FIFO

- Người dùng báo còi kêu liên tục và gửi ảnh Serial lặp FIFO overflow từ V1. Chưa có bằng chứng REF hợp lệ trên mạch.
- V1 giữ GPIO25 HIGH theo giả định còi kích LOW của firmware chính. V2 thử LOW lúc khởi động và cho gửi B0/B1 để xác minh mức tắt thực tế; chưa sửa cực tính của firmware chính khi chưa có xác nhận.
- Thay đường thu V1 bằng giao dịch I2C có kiểm tra và đọc trực tiếp từng cặp FIFO; phân biệt lỗi đọc trạng thái, đọc mẫu, tràn và servicing gap.
- Dừng sensor trước xóa FIFO, đọc lại WR/RD/OVF để xác nhận reset; retry có khoảng nghỉ và log tối đa mỗi giây, cửa sổ có lỗi vẫn bị bỏ.
- Nguyên nhân tràn liên tục của V1 chưa được chứng minh; không gọi việc compile V2 đạt là đã giải quyết lỗi phần cứng.
- Compile V2 PASS: 300.024 byte (22%), global RAM 25.596 byte (7%); diff check PASS. Chưa upload V2, chờ CONFIG/RAW/REF và phản hồi mức còi từ mạch.

## Dừng thử nghiệm và khôi phục theo yêu cầu người dùng

- Người dùng yêu cầu bỏ sketch chẩn đoán, chỉ tiếp tục với HealthRawDirect.
- Đã khôi phục HealthRawDirect.ino về nội dung nền trước điều chỉnh chờ 10 giây (CONTACT_STABLE_MS=1000, bỏ log CONTACT SETTLING).
- Đã xóa hai file sketch/README MAX30102Diagnostic do trợ lý tạo. Các mô tả V1/V2 ở trên chỉ còn là lịch sử thử nghiệm, không phải hướng dẫn tiếp tục.
- Giữ cấu hình riêng Wi-Fi/MQTT, MongoDB, dữ liệu và môi trường Python; không erase flash/NVS.
- Khôi phục file trên máy chưa thay firmware đang chạy trên ESP32. Cần nạp lại HealthRawDirect bằng Arduino IDE, giữ partition cũ, Erase All Flash Disabled và Serial 9600.
