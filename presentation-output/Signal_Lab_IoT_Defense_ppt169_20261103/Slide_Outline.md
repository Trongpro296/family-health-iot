# Signal Lab — Dàn ý 18 slide đã cập nhật theo phê duyệt

Ngày 03/11/2026; commit `2d28146`. **Đã dựng 18 slide theo phương án A người dùng xác nhận, có notes và preview PowerPoint.** Giữ tổng thời lượng phân bổ 805 giây = 13 phút 25 giây, trong mục tiêu 12–15 phút, không tính Q&A; cần luyện nói để xác nhận thời lượng thực. Mã E tham chiếu [Source_Evidence.md](Source_Evidence.md). Các mục “Thiếu” bên dưới lưu lại khoảng trống lúc lập kế hoạch; trạng thái tài nguyên hiện tại được cập nhật tại [Missing_Assets.md](Missing_Assets.md). Dashboard Minh họa đã được chụp và đặt ở slide 2,15.

## 01 — Signal Lab

- **Thông điệp:** thu thập, lưu trữ và phân tích tín hiệu theo phiên.
- **Nội dung:** tên đề tài đầy đủ; hook “Thu thập, lưu trữ và phân tích tín hiệu theo phiên”; `[Nhóm/thành viên]`, `[Giảng viên]`, `[Trường/học phần]`. ACK dành cho phần kỹ thuật.
- **Hình thức:** bìa mảng đỏ gợi mẫu, tên chính lớn, nhánh cảm biến → dữ liệu thu gọn; ảnh mạch chỉ khi có ảnh thật.
- **Nguồn:** E01, E10, E18; cấu hình phiên, Collector/lưu trữ và `dashboard()`.
- **Xác minh:** tính năng có code; thông tin học thuật chưa có.
- **Thiếu:** tên chính thức và thông tin bìa, ảnh mạch tùy chọn.
- **Thời gian:** 25 giây.

## 02 — Bài toán, mục tiêu và phạm vi

- **Thông điệp:** hệ thống giải quyết chuỗi thu–giữ–đọc dữ liệu, trong phạm vi nguyên mẫu nghiên cứu.
- **Nội dung:** thu PPG/nhiệt độ; gián đoạn làm phát sinh nhu cầu lưu và gửi lại; quan sát/ước tính theo phiên; chưa xác nhận y khoa hoặc giám sát liên tục.
- **Hình thức:** đặt một ảnh dashboard hoặc mô hình thật cạnh phần bài toán/mục tiêu để giới thiệu sản phẩm sớm; chỉ giữ 2–3 ý và một dòng ranh giới phạm vi. Nếu dùng ảnh nguồn Minh họa, ghi rõ nguồn dữ liệu; khi chưa có ảnh, ghi “Cần bổ sung ảnh dashboard/mô hình”.
- **Nguồn:** E01, E05, E16–E18, E20; firmware, `analyze()`, dashboard và kiểm tra UI. AppTest không thay thế screenshot.
- **Xác minh:** phạm vi đối chiếu code, chưa có số liệu nhu cầu xã hội hoặc khảo sát người dùng.
- **Thiếu:** ảnh dashboard/mô hình cho phần mở đầu; hiện chưa có. Có thể chụp giao diện nguồn Minh họa có nhãn ở bước lấy tài nguyên, không dùng làm bằng chứng cảm biến thật.
- **Thời gian:** 40 giây.

## 03 — Kiến trúc toàn hệ thống

- **Thông điệp:** dữ liệu, xác nhận và phân tích có vai trò riêng.
- **Nội dung:** ESP32/LittleFS → MQTT/TLS → Collector → inbox/projection/Time-Series → web; ACK quay về; hai nhánh xử lý ở phía Python.
- **Hình thức:** sơ đồ toàn tuyến, nhãn raw/ACK/projection; nhánh ACK nét đứt; nhánh phân tích đặt cạnh web. Có thể đặt thumbnail cùng ảnh sản phẩm ở đầu ra dashboard nếu phù hợp; ảnh mở đầu ưu tiên slide 2, không thêm trang.
- **Nguồn:** E03, E06–E11, E16, E18; `uploadSession()`, `received()`, `MongoStore`, `dashboard()`.
- **Xác minh:** có mã triển khai; sơ đồ không chứng minh dịch vụ hiện đang online.
- **Thiếu:** ảnh sản phẩm nếu dùng thumbnail; xác nhận môi trường MongoDB đang bảo vệ là Atlas hay local, hiện ghi MongoDB.
- **Thời gian:** 50 giây.

## 04 — Phần cứng và kết nối

- **Thông điệp:** hai cảm biến dùng bus chung, ESP32 điều khiển còi và thu theo phiên.
- **Nội dung:** MAX30102 `0x57`; MLX90614 `0x5A`; SDA21/SCL22, bus 100 kHz; còi GPIO25 kích LOW theo cấu hình.
- **Hình thức:** sơ đồ kết nối suy từ firmware; nhãn rõ đây là sơ đồ, không phải ảnh mô hình thực. Nếu có ảnh mạch, đặt cạnh phần kết nối chính.
- **Nguồn:** E02; hằng GPIO và `setup()`.
- **Xác minh:** chân/địa chỉ có code; điện áp cấp và cách lắp module thực chưa được ảnh xác nhận.
- **Thiếu:** ảnh mạch, model board và module cụ thể; không tự chốt VIN của mọi module.
- **Thời gian:** 40 giây.

## 05 — Một phiên dữ liệu

- **Thông điệp:** phiên là đơn vị bảo toàn; gói chỉ là đơn vị truyền.
- **Nội dung:** 1.500 cặp, 100 Hz đầu ra danh định, khoảng 15 giây; 30 × 50; 400 chuyển đổi/giây với averaging 4; nhiệt độ khoảng 1 Hz.
- **Hình thức:** một dải phiên phân thành gói; bốn con số trọng tâm, quan hệ 400/4 → 100 có nhãn cấu hình.
- **Nguồn:** E01; `FirmwareTypes.h:5–10`, `maxSensor.setup()`.
- **Xác minh:** giá trị danh định từ cấu hình; chưa đo timing thực trên mạch trong lượt này.
- **Thiếu:** số liệu timing nếu muốn trình bày như kết quả đo.
- **Thời gian:** 45 giây.

## 06 — Vòng đời thiết bị

- **Thông điệp:** thiết bị vận hành theo lượt, xử lý dữ liệu tồn trước lượt thu mới và kết thúc bằng sleep.
- **Nội dung:** boot/kiểm tra backlog; chờ tiếp xúc và thu; chuyển sang lưu/truyền; thu lại khi lỗi hoặc kết thúc lượt bằng sleep.
- **Hình thức:** luồng trạng thái có nhánh quay lại ở lỗi thu và nhánh kết thúc khi backlog chưa hết.
- **Ranh giới:** chỉ giải thích thứ tự trạng thái; định dạng tệp/CRC chuyển slide 7, topic/TLS slide 8, timeout/retry/ACK slide 9.
- **Nguồn:** E03, E05; `setup()`, `acquireSession()`, `resetCapture()`, `sleepWithSignal()`.
- **Xác minh:** đã triển khai; hành vi trên mạch cần log thực.
- **Thiếu:** ảnh/log các nhánh nếu dùng làm bằng chứng demo.
- **Thời gian:** 50 giây.

## 07 — LittleFS và phục hồi phiên

- **Thông điệp:** dữ liệu chỉ được bảo vệ qua mất nguồn sau bước ghi phiên hợp lệ.
- **Nội dung:** RAM → `.tmp` → kiểm tra CRC/cấu trúc → `.ready`; khôi phục tệp hoàn chỉnh khi khởi động; giữ phiên hợp lệ để replay; RAM dở có thể mất.
- **Hình thức:** vòng đời tệp, một ranh giới “đã ghi hoàn tất”; không dùng biểu tượng bảo đảm mất điện mọi thời điểm.
- **Ranh giới:** tập trung vào trạng thái dữ liệu trên flash và phạm vi phục hồi; điều kiện xác nhận trước xóa được giải thích ở slide 9, không lặp sequence truyền.
- **Nguồn:** E04; `sessionValid()`, `commitSession()`, `recoverTemporaryFiles()`.
- **Xác minh:** code và test định danh replay; chưa kiểm thử cắt nguồn phần cứng.
- **Thiếu:** log trước/sau mất nguồn và tệp tương ứng.
- **Thời gian:** 45 giây.

## 08 — MQTT/TLS và hợp đồng gói tin

- **Thông điệp:** hợp đồng gói tin quy định nội dung trao đổi, topic, QoS và bảo mật từng chiều.
- **Nội dung:** `iot/<id>/raw`, `iot/<id>/ack`; device/session/batch/sample_count; raw QoS0, ACK publish QoS1; TLS xác minh CA và cần đồng hồ.
- **Hình thức:** hai chiều topic + đoạn payload rút gọn; không dán toàn bộ mảng 50 mẫu.
- **Ranh giới:** mô tả giao thức và trường dữ liệu; lập luận lưu trước ACK, retry và đối chiếu digest dành cho slide 9.
- **Nguồn:** E07–E09; `makePayload()`, `networkReady()`, `validate()`, `acknowledgement()`.
- **Xác minh:** có triển khai; không vẽ cả pipeline QoS1; không suy NTP thành timestamp UTC của mẫu.
- **Thiếu:** không cần hostname/tài khoản thật cho slide.
- **Thời gian:** 40 giây.

## 09 — Gửi lại an toàn nhờ lưu trước ACK

- **Thông điệp:** ACK ứng dụng chỉ phát sau lưu inbox; gửi lại được nhận diện theo nội dung.
- **Nội dung:** save → ACK → projection; timeout/retry; cùng identity/digest ACK lại; cùng identity khác digest bị từ chối.
- **Hình thức:** sequence ESP32–Broker–Collector–MongoDB, đánh dấu vị trí dữ liệu được lưu và ACK bị mất; nhánh retry quay về.
- **Ranh giới:** chỉ đi sâu vào lưu trước ACK, retry, loại trùng/xung đột và điều kiện xóa; không vẽ lại vòng đời thiết bị hoặc giải thích CRC.
- **Nguồn:** E06–E11; `received()`, `save_raw()`, `validate()` và test retry.
- **Xác minh:** thứ tự lưu/ACK theo code, test định danh đã chạy; chưa xác nhận lỗi journal/replication thật. `w=1,j=True` không gọi là majority.
- **Thiếu:** log nhận/gửi lại cùng session nếu muốn minh họa sự kiện thực.
- **Thời gian:** 60 giây.

## 10 — MongoDB và đường đọc dữ liệu

- **Thông điệp:** inbox bảo toàn nguồn, Time-Series phục vụ truy vấn, kết quả xử lý được tách riêng.
- **Nội dung:** năm collection; inbox → projection → raw TS; processed TS/registry/quarantine; TTL 7 ngày và một Collector.
- **Hình thức:** mô hình collection với nhãn vai trò; không ERD SQL, không vẽ khóa ngoại.
- **Nguồn:** E10–E12; `MongoStore.setup()`, `project_pending()`, `packets()`, config.
- **Xác minh:** có triển khai; reader loại trùng `batch_id`; không tuyên bố exactly-once toàn hệ thống.
- **Thiếu:** ảnh collection thật được che thông tin riêng, nếu có.
- **Thời gian:** 45 giây.

## 11 — Giữ dữ liệu gốc để phân tích và đối chiếu

- **Thông điệp:** giữ raw làm nguồn chung để quan sát, biến đổi và đối chiếu ước tính mà không ghi đè.
- **Nội dung:** dữ liệu gốc đi vào hai nhánh; tiền xử lý khảo sát lưu riêng; ước tính khi xem dùng raw và không tự lưu; Min–Max không đưa vào AC/DC.
- **Hình thức:** raw ở điểm xuất phát, hai nhánh có nhãn mục đích và nơi nhận kết quả; chữ ngắn, ưu tiên quan hệ thay cho danh sách phép biến đổi.
- **Nguồn:** E14, E16, E18; `transform()`, `preprocess.main()`, `analyze()`, `dashboard()`.
- **Xác minh:** có triển khai; test giữ raw đã chạy ở lượt phân tích ngày 03/11.
- **Notes/phụ lục:** tên `lab-preprocess-v1`, `ppg-research-v1`, IQR/rolling/delta/Min–Max và chi tiết lưu processed; không đưa tên phiên bản thành nội dung chính trên slide.
- **Thiếu:** không có tài nguyên bắt buộc.
- **Thời gian:** 35 giây.

## 12 — Tái dựng và kiểm tra chất lượng phiên

- **Thông điệp:** đủ số mẫu là điều kiện cấu trúc, chưa đủ để báo chỉ số.
- **Nội dung:** sắp theo index; loại trùng, phát hiện gap/segment; không nội suy PPG thiếu; quality gate sau tái dựng.
- **Hình thức:** so sánh chuỗi đủ và chuỗi có khoảng trống, dẫn sang cổng chất lượng. Nếu có sóng, gắn nhãn tổng hợp.
- **Notes/phụ lục:** chi tiết trường quality và kiểm tra chỉ số; slide chính giữ nguyên tắc đủ cấu trúc khác với đạt chất lượng tín hiệu.
- **Nguồn:** E13, E15, E19; `frames()` và test thiếu một gói.
- **Xác minh:** ca bỏ 50 mẫu còn 1.450, phát hiện gap đã chạy; không gọi là lỗi cảm biến thực.
- **Thiếu:** waveform thật; có thể dùng sơ đồ chỉ số hoặc dữ liệu mô phỏng có nhãn sau duyệt.
- **Thời gian:** 45 giây.

## 13 — Ước tính nhịp mạch

- **Thông điệp:** báo nhịp khi phát hiện đỉnh và tự tương quan đồng thuận.
- **Nội dung:** bỏ nền/lọc; dò đỉnh và tự tương quan để đối chiếu; BPM = 60/median(IBI); không đồng thuận thì trả lý do thay vì báo số.
- **Hình thức:** sơ đồ xử lý và một công thức; waveform minh họa chỉ được gắn là tổng hợp hoặc dữ liệu thực có nguồn.
- **Notes/phụ lục:** Butterworth 0,5–5 Hz, bỏ biên 0,75 giây, hai cực tính, miền nhịp và các tiêu chí đồng thuận; tên phiên bản không đặt trên slide chính.
- **Nguồn:** E15; `estimate_ppg()` và các test sóng biết trước.
- **Xác minh:** baseline code hiện có, test 45/80/120/150 bpm đã chạy; không gọi là Elgendi/MSPTD hoặc độ chính xác trên người.
- **Thiếu:** dữ liệu tham chiếu trên người, chưa dùng số sai số y khoa.
- **Thời gian:** 55 giây.

## 14 — SpO₂ thử nghiệm và nhiệt độ bề mặt

- **Thông điệp:** giá trị tính được phải đi kèm phương pháp và giới hạn.
- **Nội dung:** R = (ACred/DCred)/(ACir/DCir); SpO₂ chỉ khi đạt gate, chưa hiệu chuẩn; nhiệt độ là trung vị lần đọc phân biệt; không thay thế thân nhiệt.
- **Hình thức:** hai vùng nội dung với một công thức R; trạng thái “chưa hiệu chuẩn” đặt cạnh SpO₂, không chôn trong footer.
- **Notes/phụ lục:** đa thức đầy đủ, hệ số, miền R, tương quan, tiêu chí dao động nhiệt độ và tên phiên bản. Giới hạn chưa hiệu chuẩn/không phải thân nhiệt vẫn ở slide chính.
- **Nguồn:** E16, E17; `estimate_ppg()`, `temperature_summary()`.
- **Xác minh:** test công thức và median đạt; `spo2_valid` không phải clinical valid; chưa hiệu chuẩn.
- **Thiếu:** kiểm chứng module/người đo. Đa thức đầy đủ, ngưỡng và mã nguồn tham khảo chuyển phụ lục.
- **Thời gian:** 55 giây.

## 15 — Dashboard và trải nghiệm sử dụng

- **Thông điệp:** chọn một phiên và xem dữ liệu, kết quả, lý do chất lượng cùng nhau.
- **Nội dung:** nguồn/thiết bị/phiên; ba thẻ; ba tab; xuất CSV/JSON và nhãn dữ liệu đã thu.
- **Hình thức:** screenshot ứng dụng thật, crop vào ba chỉ số + sóng, chỉ 2–3 chú thích; nếu dùng demo ghi lớn “Nguồn Minh họa — không phải phép đo người”.
- **Nguồn:** E18, E20; `dashboard()` và AppTest.
- **Xác minh:** script UI chạy được; chưa chụp screenshot, chưa có phiên MongoDB thật được cung cấp.
- **Thiếu:** screenshot. Sau duyệt có thể chụp nguồn Minh họa không ghi database; không ghép ảnh rồi gọi là ứng dụng thật.
- **Thời gian:** 45 giây.

## 16 — Quy trình kiểm chứng toàn tuyến

- **Thông điệp:** muốn kiểm chứng toàn tuyến phải đối chiếu cùng session_id qua bốn điểm.
- **Nội dung:** capture/flash/ACK trong Serial; batch/session trong Collector; 30 gói ở MongoDB; 1.500 cặp trên web.
- **Hình thức:** ưu tiên bộ ảnh/log cùng phiên thật; hiện chưa có nên dùng checklist bốn điểm và walkthrough, nhãn “Quy trình dự kiến — chưa xác minh phần cứng”.
- **Nguồn:** E21; hướng dẫn firmware và kế hoạch kiểm thử, chưa có log thực nghiệm.
- **Xác minh:** kịch bản đề xuất; không ghi đã chạy thành công.
- **Thiếu:** ảnh/log cùng một phiên thật và ảnh mạch. Khi có mới cập nhật trạng thái bằng chứng; không ghép ảnh khác phiên hoặc tạo log giả. Chưa bố trí live demo.
- **Thời gian:** 40 giây theo phương án walkthrough.

## 17 — Kiểm thử, kết quả và giới hạn bằng chứng

- **Thông điệp:** phần mềm có bằng chứng chạy lại; phần cứng và hiệu chuẩn còn cần đánh giá.
- **Nội dung:** 25 unittest + UI đạt ngày 03/11; kiểm tra cấu trúc/sóng tổng hợp/median; phần cứng chưa xác minh; không có số liệu sai số người, pin hoặc độ trễ toàn tuyến.
- **Hình thức:** bảng ba hàng “đã chạy phần mềm / code có nhánh / chưa đánh giá”, có ngày và commit.
- **Nguồn:** E19–E22, log mới trong analysis.
- **Xác minh:** kết quả thực của lượt này, không sao chép trạng thái 02/11 thành chạy mới.
- **Thiếu:** thực nghiệm phần cứng, tải và nguồn tham chiếu. Không dùng phần trăm pass để suy độ chính xác cảm biến.
- **Thời gian:** 55 giây.

## 18 — Kết luận và hướng phát triển

- **Thông điệp:** đã nối chuỗi thu–giữ–phân tích theo phiên; bước tiếp theo là kiểm chứng có hệ thống.
- **Nội dung:** giá trị lưu trước ACK; phân tích có lý do từ chối; ưu tiên thử lỗi/tham chiếu/hiệu chuẩn; mở rộng vận hành sau kiểm thử.
- **Hình thức:** một câu kết luận mạnh, ba bước tiếp theo, dòng cảm ơn ngắn; không dùng trang chỉ có “Cảm ơn”.
- **Nguồn:** E03–E21; kết luận theo phạm vi đã chứng minh. Các hướng phát triển được gắn nhãn đề xuất.
- **Xác minh:** tổng hợp code + test; không tuyên bố sản phẩm y tế hoàn thiện.
- **Thiếu:** không có tài nguyên bắt buộc.
- **Thời gian:** 35 giây.

## Phụ lục dự kiến, chưa chốt số trang

- Payload/ACK đầy đủ và kiểm tra định danh.
- Đa thức SpO₂, các quality gate và nguồn công thức hiện có trong repository.
- Collection, index, write concern và TTL.
- Test chi tiết, thử lỗi phần cứng và các câu phản biện thường gặp.
- Tên phiên bản hai nhánh, tham số lọc/bỏ biên, ngưỡng chất lượng và thống kê nhiệt độ chi tiết; có thể trình bày trong notes tương ứng thay vì phụ lục khi phù hợp.

Không thêm tên thành viên, phân công hoặc phép đo chưa có. Phụ lục không nằm trong 13:25 phần nói chính.
