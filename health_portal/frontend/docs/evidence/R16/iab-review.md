# R16 — Hoàn tất kiểm tra trong in-app browser

Ngày **03/12/2026, UTC+7**. Sau khi IAB kết nối lại, kiểm tra trực tiếp React trên **5180→8602**, cookie **antam_r16_sid**, mongomock riêng từng phiên. Không dùng tài khoản thật, Atlas, MQTT hoặc ESP32. Website dev 5175→8601 giữ nguyên.

## Kết quả đã quan sát

[69 bản chụp DOM](iab-browser-steps.json) ghi các bước thực tế, gồm cả các lần thử chưa đạt để giữ dấu vết. Các nhãn viewport là kích thước **yêu cầu**, không phải kích thước được áp dụng. Một số quan sát sau lần lưu giữa chừng bị mất biến RAM khi công cụ khởi tạo lại; kết quả đã nhìn thấy được ghi riêng trong [tóm tắt quan sát](iab-post-recovery-observations.json), không giả thành DOM tự động.

| Ca | Kết quả |
|---|---|
| Routine trống hoàn cảnh | Tạo/xác nhận được, lịch sử thử 0 trước START; không tự đo |
| Thiết bị bận | Chặn START; giải phóng/ready rồi chỉ có một yêu cầu |
| F5 acquiring | Cùng URL/mã YC, lịch sử vẫn một lần thử |
| F5 uploading | Giữ đúng request; hướng dẫn đã thu xong/có thể nhấc tay; chưa báo kết quả cuối |
| Hủy chưa ACK và F5 | Vẫn đang đối soát/chờ thiết bị, không tự cancelled |
| Hủy sau raw commit | Phát hiện lỗi simulator mất sample_count/checksum; đã sửa và thử lại: cancelled, giữ manifest. API bổ sung cũng PASS |
| Cancel → partial → usable | Ba lần thử giữ nguyên dấu vết; partial có — không xuất hiện ở lịch sử; cuối cùng chỉ một kết quả đủ ba chỉ số |
| Nhật ký | Lưu, mở lại đúng phiên còn ghi chú; không thay metrics |
| History 7 phiên | Trang 1 có 5; trang 2 có 2; lọc từ 01/12 đến 03/12 UTC+7, detail/back giữ nguyên from/to/page=2 |
| Waveform | Bốn kênh IR/RED/nhiệt bề mặt/môi trường, ADC/đã lọc và slider đọc mẫu hoạt động |
| Hai Nguyễn Minh An | Đối chiếu 1998/1985 và HS khác nhau, đều không hiện kết quả của người trước; chọn lại hồ sơ ban đầu có đúng một phiên đủ chỉ số |
| Intake thiếu câu | Bảy câu bắt buộc còn thiếu, xác nhận bị khóa |
| Intake thay nhánh | Có ho mở câu phụ; Chưa rõ ẩn; chọn Có lại không khôi phục câu trả lời cũ. Không/Chưa rõ/chưa trả lời riêng biệt |
| Intake lưu/F5/submit | Còn đúng schema respiratory-intake-draft-v1, câu trả lời đã lưu; submit được khi hợp lệ và chưa START |
| 403/409 | Lỗi HTTP từ fixture, không mock fetch trong browser; giữ form/phiên; 409 có nút tải lại rõ ràng |
| Đứt kết nối | Middleware RAM cắt socket PATCH trước commit tới khi khôi phục; fetch báo mất kết nối, giữ tên đang sửa và Operator; khôi phục rồi lưu đúng version mới |
| 401/revoked/logout/Back | Xóa dữ liệu khỏi UI, quay login; Back vẫn login |
| Export | Trước đối chiếu đúng hồ sơ nút tải bị khóa; sau xác nhận UI báo đã chuẩn bị JSON và notice phạm vi. Chờ sự kiện download làm công cụ gián đoạn nên **không xác nhận đường dẫn tệp tải**, không coi là đã kiểm tra tệp trên đĩa. Payload đúng người/cross-site/CSRF được kiểm chứng bằng HTTP E2E |
| Operator/admin | Operator không thấy phê duyệt; gửi yêu cầu chưa xóa. Chỉ đổi vai trò của người dùng RAM qua công cụ fixture, không cấp quyền thật |
| Admin pending | Đúng mã HS + checkbox mới phê duyệt; job pending, lifecycle tắt, không báo đã purge |
| Pending sau sửa cache | Bỏ chọn hồ sơ vừa bị khóa, không truy vấn lặp hồ sơ đó hoặc hiện cảnh báo kết nối sai; F5 URL job cũng không gắn tên thành viên khác |

Ô date của IAB không nhận chuỗi ISO đúng qua `fill`; thao tác accessibility `setValue` trên date field hoạt động, URL và giá trị DOM được đối chiếu. Không sửa sản phẩm chỉ để phù hợp hành vi công cụ.

## Lỗi tìm được và đã khắc phục

1. Fixture: cô lập môi trường phải có **trước** import dev_fixture/server; thêm assert dừng ngay nếu còn cấu hình thật. Fixture không thể chạy trên Portal thật hoặc database ngoài mongomock.
2. Simulator: trạng thái tiếp theo/hủy giữ sample_count và expected_samples_sha256 sau raw commit; tiếp tục từ uploading gửi complete trước phân tích. Có test HTTP cho cả hoàn tất và hủy.
3. Phê duyệt xóa: bỏ chọn trước dọn cache; trang job dùng ngữ cảnh trung tính cả sau F5, không tự gán người đầu danh sách.

## Hình ảnh và giới hạn

[Ảnh pending sau sửa](iab-pending-desktop.jpg), viewport thực tế **1280×720**, tài liệu không tràn ngang (`scrollWidth == clientWidth == 1265`). [Lần thử viewport](iab-viewport-attempts.json) yêu cầu 1440/390 nhưng công cụ không đổi kích thước tab, nên không tính là nghiệm thu responsive mới. [R14](../R14/README.md) giữ bằng chứng viewport trước đó và mốc zoom 200% riêng; không dùng ảnh 1280 làm ảnh 390 hoặc zoom thật.

Phần mềm R16 đã hoàn tất các ca trên. **HOME thật vẫn REVIEW theo yêu cầu hoãn của người dùng**; xem [hardware](hardware.md). Không đổi tiêu chí, firmware hoặc bật điều khiển để tự đóng mốc này. Tích hợp build/static handler/deep route Python thuộc R17.
