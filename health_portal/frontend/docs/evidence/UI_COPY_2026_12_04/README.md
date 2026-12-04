# Làm gọn chú thích — 04/12/2026

Release `b73aeb2d3ee637a8` phục vụ tại cổng 8600.

- Thành viên: bỏ chú thích API/giới hạn mặc định, footer danh sách, nhãn phiên bản, đoạn đối chiếu lặp lại và đoạn giải thích thiếu ngày sinh. Giữ tên, năm sinh, mã HS, đồng ý lưu, phân biệt trùng tên. Cảnh báo giới hạn chỉ hiện khi danh sách đạt ngưỡng.
- Khung chung: tên tài khoản ngắn; bỏ nhãn không gian, tên site, role lặp trên header/sidebar, breadcrumb và footer. Vai trò vẫn xem được trong hộp tài khoản và trang quyền. Sidebar còn 8 mục và đăng xuất.
- Lịch nhắc, lịch sử, nhật ký, dữ liệu & quyền: bỏ phiên bản/nhãn phụ lặp. Lời nhắc chỉ còn một câu về điều kiện mở website. Đăng nhập bỏ ba đoạn giới thiệu quyền; giữ nhắc đăng xuất khi dùng máy chung.
- Lần theo dõi: schema/version nằm trong mục kỹ thuật đóng mặc định. Bỏ thông báo thành công thường trực, ghi chú rỗng và phiên bản nháp ở tiêu đề. Không đổi API, kiểm tra phiên bản, quyền hoặc điều phối đo.

Kiểm tra: lint/build PASS; 87/87 React tests. Các test sửa theo nhãn mới vẫn xác minh expected_version, retry/idempotency, consent, conflict reload, đăng nhập/quyền và không tự START.

IAB trên build Python RAM: Members desktop 1440px/mobile 390px, không tràn ngang; menu Escape trả focus; hộp tài khoản còn vai trò; kiểm tra lịch nhắc và console không lỗi. Ảnh dùng dữ liệu minh họa, không chứa dữ liệu thật.

- [Ảnh desktop](members-desktop.jpg)
- [Ảnh mobile](members-mobile.jpg)
- [Kiểm tra trình duyệt](browser-review.json)
- [Kết quả kiểm tra](checks.json)

Trước cập nhật cổng 8600: site idle, 0 active request/lease/outbox. Chỉ restart website, giữ collector hiện hành; xác minh HTTP 200 và asset mới, IAB reload trang đăng nhập thật. Không phát START hoặc sửa dữ liệu Atlas.

Bổ sung theo ảnh lịch sử: bỏ dòng cảnh báo trung vị nhiệt lặp dưới mỗi giá trị; giữ nhãn cột Chất lượng. Lint, 6/6 results tests, build PASS. Release c61f1565e320803c đã cập nhật 8600, HTTP/asset đã xác minh.

Bổ sung: bỏ khung hiển thị URL sẽ quay lại sau đăng nhập. Logic returnTo giữ nguyên, 4/4 auth tests PASS (gồm quay về URL sâu và query sau login), lint/build PASS. Release 5f9c0b560e2bb6d5 đã cập nhật 8600.

Bổ sung bỏ mã ở giao diện chính: bỏ HS trên thẻ/strip/selector và phần kết quả, bỏ LS ở danh sách lượt/lịch sử, bỏ KQ và badge thành công ở đầu ResultDetail, bỏ dòng chú thích chung dưới MetricCards. Tên/năm sinh/ngày giờ thay cho mã; giữ ID dữ liệu, URL và chi tiết kỹ thuật, xác nhận phê duyệt xóa hiện hành. Query thông báo không hiện command_id. Không sửa phép tính/chất lượng hoặc chỉ số lưu. Lint/build PASS, 87/87 tests PASS (no-codes-tests.json), release 5bd52621919e657e đã phục vụ 8600 và xác minh HTTP/asset. Collector không restart.

Bổ sung: xóa cột Chất lượng khỏi bảng lịch sử; bỏ eyebrow, đếm điểm đạt chuẩn/ngắt đường, UTC+7 trên nhãn hiển thị lặp và chú thích khoảng trống trong TrendChart. Không đổi quy đổi giờ Việt Nam, lọc technical_valid hoặc ngắt đường. Lint/build PASS; 17/17 tests results/charts/accessibility PASS. Release 03f2ab809dcb4256 đã phục vụ 8600, HTTP/asset xác minh; chỉ restart web khi site idle.

Hoàn thiện hướng dẫn đo: bỏ badge pha trên coach; chỉ thanh 6 bước đánh số và đánh dấu bước hiện hành. Coach bỏ HS; nhấc tay chỉ nói một lần ở tiêu đề uploading, không lặp ở badge/description/safe note. Bỏ ID request/session/result/algorithm và schema/version ở chi tiết người dùng, lịch sử chỉ thời gian/thứ tự/trạng thái. Giữ dữ liệu và API ID nội bộ. 87/87 tests, lint/build PASS. IAB RAM xác minh bước thu mẫu số 4, coach không mã/badge, kết quả và lịch sử mở không mã; mô phỏng tự hoàn tất khi chuyển qua uploading. Ảnh final-result.jpg, final-uploading.jpg. Release 00de49c134a990ad đã phục vụ 8600, asset xác minh, restart chỉ web sau idle preflight.

Lịch nhắc: bỏ thông báo mở web/đăng nhập và trạng thái đo hôm nay; không tự ẩn sau khi đo. Ngày/giờ, snooze/done chủ động giữ nguyên. 4/4 reminder React tests, lint/build PASS. Release fd68eaeadeed8804 đã phục vụ 8600, HTTP/asset xác minh.

Mở đo từ ReminderBanner nay gọi reminder-action done, làm mới cache rồi chuyển đúng hồ sơ; không tự START. Khi lỗi mạng giữ banner, cho retry; khóa bấm lặp trong khi xử lý. Giữ lịch nhắc ngày sau, không tự ẩn vì đã đo. Bỏ nền vàng/is-observed, badge Chưa ổn định và chú thích trung vị trên MetricCards; giữ phép tính và số đã lưu, ẩn số thiếu dữ liệu như trước. Bỏ badge outcome tại ResultDetail. Shared MetricCard bỏ badge/note nhiệt chưa ổn định. 88/88 React tests, lint/build PASS; release f0fb632afe52ea78 cập nhật 8600 khi site idle; HTTP/asset xác minh. Không restart collector/Telegram worker.
