# Phạm vi, quyết định và mốc nghiệm thu

## 1. Yêu cầu đầu vào và cách đáp ứng

| Yêu cầu giảng viên được cung cấp | Cách đáp ứng | Minh chứng |
|---|---|---|
| Nhóm lớn tách thành hai nhóm nhỏ | Nhánh sản phẩm tại nhà, tên nhóm theo nhóm gốc | Trang bìa và phạm vi đề tài |
| Phát triển trên nền tảng đã làm | Kế thừa ESP32/cảm biến, raw, flash, MQTT/TLS, MongoDB, phân tích và Streamlit | Commit bàn giao, sơ đồ trước/sau |
| Dùng lại 30–70% nội dung | Lập bảng kế thừa có căn cứ, thống nhất cách tính | DOC-01; không tự ước lượng theo số dòng |
| Ưu tiên nguyên mẫu phần cứng + nhúng + app | Một thiết bị thật, firmware tại nhà, web app điều phối và lưu hồ sơ | Video và thử đầu cuối |

Phạm vi dưới đây là lựa chọn triển khai của nhóm, không diễn giải thành yêu cầu bổ sung của giảng viên. Chưa có quy định rằng app phải là ứng dụng di động native; bản đầu dùng Streamlit trên máy tính và trình duyệt điện thoại trong mạng thử nghiệm.

## 2. Phạm vi bản tối thiểu

**Điều chỉnh BASE-02 ngày 30/11/2026:** theo yêu cầu mới, sản phẩm phục vụ người đến tại một điểm đo dùng chung; người vận hành nhập/quản lý hồ sơ. Không giới hạn theo hộ gia đình. [Quyết định sản phẩm v1, hành trình và nghiệm thu](minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md) là nguồn thiết kế chi tiết; đề xuất gốc được giữ để đối chiếu lịch sử.

- Một thiết bị để bàn ESP32 + MAX30102 + MLX90614; tối thiểu hai hồ sơ giả để chứng minh dùng chung.
- Firmware `HOME_ASSESSMENT` hoạt động không cần MPU. Phần dùng chung được kiểm tra với `WEARABLE_EMERGENCY`.
- App tạo/chọn/sửa hồ sơ; lưu đồng ý, triệu chứng, hoàn cảnh, bảng hỏi theo nhánh.
- Một luồng triệu chứng ban đầu: **hô hấp ở người trưởng thành trong phạm vi được rà soát**, theo đề xuất hiện có. Chốt lại ở BASE-02.
- Một assessment có nhiều request đo lại; mỗi request được chấp nhận tạo tối đa một session. Nếu thu thất bại thì đo lại bằng request mới.
- Khóa thiết bị, chống lặp, trạng thái rõ ràng, xử lý phiên cũ và phiên chưa gán.
- Kết quả có chỉ số, chất lượng, nguồn, trạng thái hiệu chuẩn, lý do và phiên bản.
- Lịch sử theo người; phiếu HTML in/tải được; audit sửa ánh xạ.
- Xác thực operator/admin theo điểm đo (`site_id`), thời gian lưu rõ ràng và dữ liệu demo riêng; người đến không tự xem danh sách hồ sơ.
- Đo mới có gán người yêu cầu online. Offline chỉ phục hồi phiên đã nhận hoặc ghi chưa gán; bản đầu không có quy trình khám offline đầy đủ.

## 3. Ngoài phạm vi bản tối thiểu

- GNSS, Telegram/Zalo, định vị và vòng đời hỗ trợ khẩn cấp của nhánh nhóm 1.
- Chatbot, AI chẩn đoán, phần trăm mắc bệnh, kê thuốc hoặc suy huyết áp từ PPG.
- Hiệu chuẩn lâm sàng, chứng nhận thiết bị y tế, ECG, huyết áp hoặc NEWS2 đầy đủ.
- App Android/iOS riêng, triển khai Internet công khai, nhiều collector hoặc nhiều thiết bị đồng thời.
- Luồng triệu chứng thứ hai, PDF, mức nền thống kê cá nhân và nhắc đo theo từng hồ sơ là mở rộng.

Các chức năng lịch/nhắc theo thiết bị đã có vẫn được hồi quy; chưa được giới thiệu là lịch theo người. Không dùng việc một thiết bị có raw mới để hoàn tất lịch của một người.

## 4. Quyết định BASE-02

| Mã | Quyết định | Phương án v1 | Trạng thái |
|---|---|---|---|
| DEC-01 | Mốc bàn giao và tên nhóm nhỏ | Dùng nhánh hiện tại; chưa xác nhận commit giữa kỳ/tên nhóm, không suy tỷ lệ kế thừa | Tạm thời; BASE-01 còn mở |
| DEC-02 | Luồng triệu chứng và đối tượng | Điểm đo dùng chung, operator tiếp nhận mọi người đến; luồng đầu hô hấp, quy tắc dự kiến người trưởng thành | Mô hình đã xác nhận; luồng hỏi là mặc định |
| DEC-03 | Cách rà soát nội dung | Chưa có rà soát: quy tắc chỉ demo trên hồ sơ giả; hồ sơ thực chỉ ghi nhận/tổng hợp | Chốt fallback; RULE-01 tiếp tục rà soát |
| DEC-04 | Thiết bị thử và thời gian dùng mạch | Một ESP32 hiện có; một request hoạt động; tách HOME khỏi phụ thuộc MPU tại FW-01 | Mặc định; lịch dùng mạch dài hạn chưa xác nhận |
| DEC-05 | Nút vật lý và khởi động | HOME boot idle; app tạo request; nút ngắn xác nhận, giữ khoảng 2 giây hủy request đang có | Chốt thiết kế; chưa triển khai |
| DEC-06 | Xác thực | Operator/admin đăng nhập theo site_id và quyền đối tượng; khách không tự duyệt hồ sơ | Operator do người dùng chọn; chi tiết là mặc định v1 |
| DEC-07 | Lưu giữ/xóa | Raw giữ cấu hình; kết quả/assessment/assignment 90 ngày, terminal request 30 ngày, audit ít nhất 90 ngày; xóa khác ngừng sử dụng | Mặc định nội bộ; chưa đổi TTL |
| DEC-08 | Thân nhiệt tham chiếu | Tùy chọn nhập tay có nguồn riêng, MLX vẫn nhiệt độ bề mặt | Chốt thiết kế; chưa triển khai |
| DEC-09 | Broker và database thử | Giữ baseline hiện tại; dự kiến DB signal_lab_home_test, site TEST-SITE-01, device TEST-HOME-01 cho test | Chốt tên dự kiến; chưa khởi tạo |

Chi tiết, phạm vi quyền và các giả định: [biên bản BASE-02](minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md). Đây là quyết định thiết kế, không phải xác nhận tính năng đã chạy.

Không cần dừng toàn bộ phát triển khi chưa có rà soát chuyên môn: tiếp tục luồng đo/hồ sơ và dùng quy tắc mô phỏng có nhãn. Chưa được bật kết luận sức khỏe cho người thật từ quy tắc chưa rà soát.

## 5. Mốc và cổng nghiệm thu

| Mốc | Ngày mục tiêu | Điều kiện |
|---|---|---|
| M0 — nền tảng | 01/12/2026, D02 | Có mốc nguồn, thử baseline, hợp đồng/schema và phạm vi |
| M1 — đo tại nhà | 04/12/2026, D05 | Bản không MPU đo thật được; manifest và lưu trữ có kiểm tra; có hợp đồng backend |
| M2 — đúng người/phiên | 11/12/2026, D10 | Luồng A/B, yêu cầu lặp/đồng thời/replay cơ bản đạt trên thiết bị |
| M3 — trải nghiệm đầy đủ | 18/12/2026, D15 | Bảng hỏi, kết quả, đo lại, lịch sử, phiếu và quyền cơ bản đạt |
| M4 — bàn giao | 25/12/2026, D20 | Không còn lỗi chặn; đủ test, video, báo cáo, bảng kế thừa và hướng dẫn |

Mốc là mục tiêu nội bộ, chưa phải hạn nộp chính thức. Không đánh dấu đạt chỉ vì đến ngày.

## 6. Đường công việc quyết định tiến độ

`BASE-01/02 → BASE-03 + DATA-01 → FW-01/02/03/04 → FW-05 + DATA-02/03/04 → DATA-05 + UI-01/02/03 → QA-02/03 → RULE-01/02/03 + UI-04/05 → QA cuối → DOC-04`.

Phần schema, giao diện khung và chuẩn bị bảng hỏi có thể tiến hành đồng thời; tích hợp hoàn chỉnh cần thỏa phụ thuộc trong từng nhiệm vụ.

## 7. Rủi ro và cách xử lý

| Rủi ro | Dấu hiệu cần xử lý | Hành động |
|---|---|---|
| Bộ mạch chưa ổn định | Baseline chưa thu/lưu/gửi được | Ưu tiên HW-01/BASE-03; dùng mô phỏng cho UI, ghi rõ chưa đạt mạch |
| Thiếu toolchain ESP32 | Chưa compile được cả hai cấu hình | Hoàn thiện môi trường sớm; không suy từ test Python rằng sketch build được |
| Luồng định danh trễ | Cuối D08 chưa ghép được request/session | Dừng mở rộng bảng hỏi và trang trí; tập trung M2 |
| Thiếu nguồn/rà soát quy tắc | Chưa xác định phạm vi áp dụng | Demo bằng dữ liệu giả, giữ chức năng lưu/đo thật |
| TTL làm mất bằng chứng | Raw gần hết hạn | Xuất bản sao dữ liệu demo được phép; giữ kết quả/version riêng |
| Lease hết hạn khi ESP32 còn đo | Backend cho yêu cầu mới nhưng thiết bị đang chạy | Chuyển `reconciling`; chưa giao thiết bị cho request khác khi chưa xác minh idle |
| Khối lượng vượt thời gian | Hai ngày liên tiếp lệch đầu ra | Cập nhật lịch; bỏ mở rộng; dùng tuần dự phòng |

Không cắt: định danh bền vững, chống lặp, kiểm tra chất lượng, quyền truy cập, thử mạch thật. Có thể giảm: số câu hỏi phụ, số loại biểu đồ, trang trí, tính năng mở rộng.
