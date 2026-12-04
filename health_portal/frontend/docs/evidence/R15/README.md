# R15 — Hiệu năng, cache và thời hạn phiên

Ngày 03/12/2026. **DONE trong phạm vi frontend + fixture RAM**. Không thay collector, firmware, thông tin Atlas/MQTT hoặc website 8600. R14 vẫn REVIEW riêng cho zoom thật.

[Số đo trước/sau và giới hạn](performance.md) · [HTTP ba lượt](http.json) · [CPU trước](cpu-before.json) / [sau](cpu-after.json) · [Thời gian quan sát UI](ui-ready.json) · [Tám route build](build-routes.json).

## Đã triển khai

- Tải mã theo route bằng React.lazy/Suspense cho chín trang (tám mục và Components). Dùng import trực tiếp thay barrel import để Members/Reminders thực sự tách chunk. Shell, phiên, quyền, CSRF và điều hướng vẫn có sẵn. RouteLoadBoundary giữ menu/logout khi tải chunk thất bại, hiển thị lỗi và nút tải lại trang rõ ràng.
- Không gọi patients.list khi chưa submit tìm kiếm tại trang Thành viên; danh sách ban đầu dùng family overview. History ở shell chỉ bật tại Tổng quan, trang History có observer cùng scope/key nên được cache/dedupe. Không tải history trên Help/Privacy/Members/Reminders nếu không cần. Không tải raw để vẽ xu hướng.
- Bỏ refetch tự động khi mạng reconnect; giữ GET retry tối đa hai lần, không retry mutation tự động. Điều hướng/refetch rõ ràng và invalidation sau ghi vẫn hoạt động. Không biến cache thành bằng chứng thiết bị sẵn sàng; START vẫn cần probe mới đúng command_id.
- Waveform chỉ fetch khi mở và raw_available đã xác minh. Cache RAM fresh 60s, thu hồi sau 120s không có observer; đóng/mở lại trong thời gian fresh không fetch. Hết stale time mở lại có kiểm tra lại; không dùng Infinity và không lưu raw/PHI vào localStorage. Đổi người/đăng xuất vẫn hủy và dọn scope cũ.
- Memo hóa xử lý series và layout SVG: đổi cursor chỉ cập nhật giá trị mẫu, không tính lại bốn đường. Memo hóa trend và tái sử dụng hai Intl.DateTimeFormat UTC+7 thay vì tạo mới theo từng điểm; giữ nhãn, timestamp, giá trị, dữ liệu gốc và quy tắc chất lượng.
- Session peek 30s có khóa inFlight, interval phụ thuộc có/không có phiên thay vì object session thay đổi mỗi phản hồi. Không chồng request khi mạng chậm. Reminder clock 60s vẫn chỉ cập nhật RAM với server_time offset, không gọi API. Không thêm POST vào effect.
- Nhật ký không remount theo visit.version. Refetch nhận bản mới khi người dùng đang gõ vẫn giữ nội dung/focus, khóa lưu để tránh dùng version mới ghi đè bản cũ. Nút tải lại nói rõ sẽ thay bản nháp; lỗi mạng khi tải lại giữ nội dung. Lưu dùng phiên bản đã đối chiếu; các intent operation_id có sẵn vẫn được giữ khi chưa rõ commit.

## Kiểm thử

- `npm run lint`: PASS.
- `npm run test -- --run`: **15 file / 77 test PASS** sau các sửa logic; lượt cuối 6.26s.
- `npm run build`: PASS, không còn cảnh báo chunk >500kB, không tăng chunkSizeWarningLimit. Entry 372.54kB thay cho 512.71kB.
- Python portal: `iot_lab/.venv-home/Scripts/python.exe -B -m unittest discover -s health_portal -p "test_*.py" -q`: **24/24 PASS**, 21.240s. Bao gồm test_session_poll_does_not_extend_idle: peek ở +10 phút trả 200 mà last_seen không đổi, +16 phút trả 401. Kiểm tra auth thật trên DB giả/loopback, không suy từ mock React đơn lẻ.
- `git diff --check -- health_portal/frontend`: PASS; 101 liên kết tài liệu đều có đích, các artifact JSON đọc hợp lệ.
- Sáu test mới `tests/performance.test.jsx`: route lỗi vẫn có shell; không tải danh sách/history thừa và không refetch history theo filter; slow peek không overlap/dừng khi unmount; idle 401 dọn CSRF/cache và dừng poll; waveform lazy/cache/revalidate/GC và 20 lần đổi mẫu không recompute; bản nháp nhật ký và focus được giữ khi nhận version mới, chỉ reset sau thao tác tải lại.
- Hồi quy trước vẫn kiểm tra StrictMode không tự mutation, operation_id qua mất phản hồi/commit, lỗi mạng giữ phiên/form, poll active/probe dừng ở terminal, bỏ response người cũ, raw error và nhắc đo client-only. Test điều hướng R06/R08 được sửa để chờ nội dung lazy load, vẫn kiểm tra URL/quyền/state cũ.

## Review IAB

Bản build trước R15 ở 5176 và build sau ở 5177 cùng proxy GET tới RAM fixture 8601, dùng cookie demo sẵn có trên host loopback. Chỉ review đọc; không nới allowlist Origin 5175 và không thử POST từ preview. Môi trường dev 5175 tiếp tục dùng cấu hình ghi demo bình thường.

- Ba lượt reload mỗi build tới tab xu hướng có dữ liệu: trung vị công cụ 195ms trước / 194ms sau; **không chứng minh render nhanh hơn đáng kể**, không phải LCP.
- Tám route build tải thành công, console không có lỗi trong lượt rà; ảnh [Privacy build](build-privacy-desktop.jpg), [bốn kênh waveform build desktop](build-waveform-desktop.jpg).
- Điền nhật ký chưa lưu, bấm tải lại history rồi đưa focus về textarea trước phản hồi: nội dung và focus vẫn giữ. Đổi phiên bản từ backend được kiểm tra riêng trong test tích hợp ResultDetail.
- Mở/đóng/mở lại waveform, ArrowRight trên slider và khung IR hoạt động; số request/memo được xác minh bằng test đếm request, không suy từ việc ảnh xuất hiện nhanh.
- [Dev mobile 390px](dev-mobile.jpg): clientWidth=scrollWidth=375. Ảnh waveform build có viewport thực 1280px, được ghi là desktop; không nhận nhầm thành kiểm tra mobile.

Các tab preview/tiến trình tạm 5176/5177 được đóng sau kiểm tra. Giữ dev 5175 và fixture 8601. Việc build ghép Python và CSRF cùng origin production vẫn thuộc R17.

## Hạn chế và bước tiếp

Chưa đo FCP/LCP, mạng WAN, Atlas/DB thật hoặc thời gian upload/ACK thiết bị. HTTP loopback và CPU thuần không thay cho các số đo đó; ghi đầu vào R16/R18, không sửa collector để làm đẹp benchmark. Không giảm scrypt hoặc thời hạn phiên. Chưa có benchmark xóa/cache trên thiết bị RAM thấp thật; GC waveform được kiểm tra timer. R16 tiếp tục kiểm thử đủ luồng và các điểm chưa có bằng chứng trên hệ thống thật.
