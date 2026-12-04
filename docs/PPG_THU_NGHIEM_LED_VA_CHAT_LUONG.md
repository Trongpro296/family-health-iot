# Thử nghiệm tăng LED và nới ngưỡng PPG

Ngày: 29/11/2026. Thực hiện theo yêu cầu người dùng sau các phiên raw đủ mẫu nhưng không đạt BPM/SpO2. Chỉ chỉnh trên HealthRawDirect và pipeline hiện có; không tạo lại sketch chẩn đoán riêng.

## 1. Phần thu trên ESP32

- `PPG_RED_LED_CURRENT` và `PPG_IR_LED_CURRENT` trong HealthRawDirect.ino: **80**, thay cho mức cũ **60**.
- Đây là mã cường độ LED, không phải giá trị ADC hoặc chỉ số sức khỏe. Điều chỉnh ánh sáng thu thật, không nhân/cộng vào raw để làm số lớn hơn.
- Giữ 400 mẫu/s, average 4, RED+IR, pulse width 411, ADC range 4096; đầu ra danh định 100 cặp/s, 1.500 cặp/phiên.
- Giữ thời gian tiếp xúc nền 1 giây theo yêu cầu khôi phục trước đó. Không đưa lại bản chờ 10 giây hoặc sketch MAX30102Diagnostic.
- Serial thêm `PPG LED DRIVE: RED=80 IR=80` để nhận diện cấu hình yêu cầu. Đây chưa phải xác nhận đọc lại thanh ghi LED trên mạch.
- Tăng mức LED không bảo đảm tăng chất lượng; nếu ADC chạm biên, thuật toán vẫn từ chối. Chưa có phép đo mới với LED80 tại thời điểm lập tài liệu.

## 2. Hai profile trong physiology.py

Phiên bản thuật toán/đầu ra hiện tại: **ppg-research-v3** (bổ sung kiểm tra chu kỳ đôi ở mục 7). Mặc định hàm `estimate_ppg`/`analyze` vẫn là `strict` để giữ hành vi nền.

| Điều kiện kỹ thuật | strict | experimental |
|---|---|---|
| Autocorrelation tối thiểu | 0,50 | 0,30 |
| CV khoảng nhịp tối đa | 0,25 | 0,35 |
| Sai khác peak/autocorrelation | max(5 bpm, 10%) | max(8 bpm, 15%) |
| Tương quan RED/IR cho SpO2 | 0,80 | 0,75 |

Đây là cấu hình thử kỹ thuật, chưa được xác nhận bằng dữ liệu tham chiếu. Không phải thay đổi ngưỡng nhịp mạch/SpO2 để phân loại tình trạng sức khỏe.

Giữ nguyên cổng phiên đủ/liên tục, thời lượng tối thiểu, dữ liệu hữu hạn, ADC clipping, flatline, biên độ tối thiểu, số đỉnh, khoảng mô hình và miền hợp lệ công thức. Giữ hệ số SpO2 và calibration_status=unvalidated, clinical_level=null. Không ép ra chỉ số khi vẫn không đạt profile thử.

## 3. Giao diện và dữ liệu

- `.env`: `PPG_VIEW_PROFILE=experimental` bật chế độ thử trên web, không thay URI/tài khoản.
- Kết quả JSON có `quality_profile`, `quality_thresholds`, `used_relaxed_quality` để biết cấu hình đã dùng.
- Chỉ số được chấp nhận nhờ điều kiện nới lỏng phải có nhãn ước tính thử nghiệm, reference_level=null, không hiện cảnh báo ngưỡng sức khỏe cho chính kết quả này.
- Background monitoring vẫn gọi `analyze()` mặc định strict; kết quả nới lỏng trên web không tự được tính là lượt chất lượng tốt hoặc dùng tạo cảnh báo nền.
- Raw/phiên đã lưu không đổi. Phiên cũ xem lại có thể được tính lại bằng profile hiển thị mới; điều đó không có nghĩa cảm biến trước đây đã thu tốt hơn. Xuất JSON để giữ provenance.
- Khôi phục hiển thị nền: đặt PPG_VIEW_PROFILE=strict và khởi động lại app. Khôi phục LED: đặt hai hằng số về 60 rồi nạp lại firmware.

## 4. Kiểm chứng đã thực hiện

- ESP32 compile PASS: sketch 1.125.482 byte (85%), global RAM 71.972 byte (21%). Chưa upload bản LED80.
- 23 unit test PASS: physiology 12, pipeline 8, firmware contract 3. Kiểm tra thêm fixture nhiễu có cấu trúc: kết quả nới lỏng phải có nhãn, không có phân loại sức khỏe và không sửa raw; clipping/gap/NaN/flatline/incomplete/nhiễu ngẫu nhiên vẫn bị từ chối.
- Script test_ui.py PASS: ba thẻ, bốn tab, chế độ minh họa và thông tin giới hạn. Đây chưa phải quan sát trực tiếp mọi trạng thái trên trình duyệt thật.
- Phiên cũ gần nhất thử lại bằng experimental vẫn bị từ chối do các cách tính nhịp bất đồng/biến thiên khoảng nhịp; không báo thành công giả.
- Đã bật profile hiển thị và khởi động lại web, giữ nguyên collector. Lượt đo thật tiếp theo cần người dùng Upload đúng HealthRawDirect mới và xác minh dòng LED80.

## 5. Căn cứ kỹ thuật

- [MAX30102 datasheet — Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/max30102.pdf): thanh ghi LED Pulse Amplitude điều chỉnh dòng LED; mã LED không phải số ADC.
- [Analog Devices — Improve Sensor Performance and SNR](https://www.analog.com/en/resources/technical-articles/2022/07/16/10/51/tutorial-improve-sensor-performance-and-snr-in-pulse-oximeter-designs.html): cần phân biệt tín hiệu quang nền và phần dao động có ích.

Các nguồn không xác nhận các ngưỡng nới lỏng do dự án chọn. Hiệu quả và sai số phải đánh giá bằng phép thử riêng.

## 6. Kiểm tra phiên sau Upload lúc 22:28 UTC+7

- Session `esp32-01-945827a922b458cb-1`: đủ 30 gói/1.500 cặp, complete=true, không có cảnh báo thiếu/chồng mẫu hoặc clipping ADC.
- Cached source Arduino IDE lúc 22:25:26 đã chứa hai hằng LED80 và log PPG LED DRIVE. Raw schema chưa có firmware version/LED metadata; không suy đây là phép đo readback trực tiếp dòng LED.
- Giá trị ADC RED/IR cao hơn phiên trước, còn dự phòng biên ADC. Không suy chỉ từ tăng DC rằng SNR hoặc độ chính xác đã cải thiện.
- Strict: từ chối do autocorrelation khoảng 0,440 < 0,50.
- Experimental: đạt cổng autocorrelation 0,30 nhưng vẫn từ chối vì CV khoảng nhịp khoảng 0,533 > 0,35 và sai khác hai cách tính khoảng 51,9 bpm, vượt giới hạn nới lỏng.
- BPM/SpO2 vẫn null, chưa công bố phép đo đạt. Không hạ tiếp các cổng chỉ để tạo số; cần xem dạng sóng và thuật toán chọn chu kỳ/dò đỉnh trước chỉnh thêm.
- Dữ liệu/kết quả đầy đủ chỉ lưu cục bộ trong iot_lab/data/ppg-diagnostics (Git bỏ qua).

## 7. Phiên 22:35 và xử lý mơ hồ chu kỳ đôi trong experimental

- Session `esp32-01-dca37c772f2cb4ec-1`: đủ 30 gói/1.500 cặp, không có cảnh báo thiếu mẫu hoặc clipping.
- Autocorrelation chu kỳ 1,39 giây khoảng 0,597; chu kỳ gần một nửa (0,70 giây) có score IR khoảng 0,469 và RED khoảng 0,350. Bộ dò đỉnh gần ứng viên chu kỳ ngắn hơn, trong khi v2 chọn chu kỳ dài và từ chối vì bất đồng.
- V3 chỉ trong experimental: khi bộ dò đỉnh bất đồng với ứng viên hiện tại, xét local maximum gần nửa chu kỳ (sai số vị trí tối đa 10%), yêu cầu score IR đạt profile và ít nhất 75% score tốt nhất, score RED cùng lag đạt profile, CV và sai khác peak/candidate cùng đạt profile. Không tự nhân đôi nhịp khi thiếu các điều kiện đó.
- Kết quả có period_selection=half_period_crosschecked, lưu original_bpm_autocorrelation và half_period_red_autocorrelation; luôn gắn used_relaxed_quality=true, clinical_level/reference_level=null khi dùng nhánh này.
- Phiên 22:35 được chấp nhận theo nhánh thử nghiệm sau đối chiếu; strict vẫn từ chối. Kết quả số chi tiết chỉ lưu cục bộ ở iot_lab/data/ppg-diagnostics/latest-v3-result.json; không đưa số đo cá nhân lên Git.
- Kiểm thử: 25 unit test PASS (physiology 14, pipeline 8, firmware contract 3) và UI script PASS. Ca thêm kiểm tra tín hiệu hai xung xen kẽ, từ chối sửa chu kỳ khi RED không hỗ trợ, không nhân đôi một sóng nhịp chậm sạch và không sửa raw.
- Đã restart web, giữ collector; không cần nạp firmware hoặc đo lại để xem bản tính v3 của cùng raw.
- Đây là cách chọn ứng viên thử nghiệm, chưa có kiểm định đối chiếu trên người. Chấp nhận theo profile experimental không chứng minh các giá trị đúng thực tế hoặc giải quyết mọi trường hợp chất lượng thấp. Không thay cổng strict hoặc cơ chế cảnh báo nền.

## 8. Tắt hiển thị thử nghiệm theo yêu cầu giá trị được kiểm chứng

- Người dùng yêu cầu kết quả đo thực tế đáng tin cậy thay vì số được tính lại bằng quy tắc nới lỏng sau khi xem dữ liệu.
- Đã chuyển .env về PPG_VIEW_PROFILE=strict và restart app; không đổi raw, URI/MQTT, LED80 hoặc collector. Nhánh sửa chu kỳ thử nghiệm vẫn có trong source nhưng không hoạt động khi xem strict.
- Các số từ v3 experimental của phiên cũ không được coi là phép đo đã kiểm chứng. Cần cố định phương pháp trước lượt thử, thu mới, đối chiếu thiết bị tham chiếu và ghi sai số/tỷ lệ từ chối; không tiếp tục điều chỉnh theo một người/một phiên để khớp số mong muốn.
- MAX30102 cung cấp tín hiệu quang số; BPM/SpO2 cần thuật toán. Chuẩn hóa/kiểm chứng thuật toán và hiệu chuẩn SpO2 là công việc riêng; so sánh vài lượt với máy kẹp ngón chỉ là kiểm tra ban đầu, không phải xác nhận lâm sàng.
