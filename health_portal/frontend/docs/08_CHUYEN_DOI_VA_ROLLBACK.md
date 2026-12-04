# Chuyển React và quay lại bản HTML/JS gia đình

**Đã triển khai R17/R18:** xem [lệnh vận hành thật](../../FRONTEND_SWITCH.md), [hướng dẫn người dùng](../../HUONG_DAN_SU_DUNG.md), [biên bản R18](evidence/R18/README.md). `run.bat`/`run_react.bat` chọn React từ R18; `run_legacy.bat` quay HTML gia đình, CLI không truyền frontend vẫn legacy. Phần bên dưới giữ nguyên tiêu chí chuyển và các mốc HOME/zoom còn mở.

## Trong lúc xây

Giữ `health_portal/public/` và backend gia đình hiện tại. Legacy ở đây là bản gia đình đã có routine/journal/reminder/history/privacy, không phải bản tiếp nhận trước đó. React source nằm frontend/src, build ở frontend/dist. Chỉ chọn chế độ phục vụ frontend ở R17 sau khi R16 đạt. Không ghi đè public bằng bản build và không xóa file nguồn cũ.

Dev/fixture RAM chạy riêng 5175→8601 với cookie dev riêng, không dùng cookie/DB/broker production. Nhắc, export và thử purge chỉ dùng dữ liệu giả khi tự động kiểm thử.

## Trước chuyển

1. Có build được tạo bằng lockfile, đầy đủ test và ảnh kiểm chứng.
2. Kiểm tra không còn request đo đang hoạt động trước khi restart; việc restart có thể làm mất session web trong RAM.
3. Ghi cấu hình/chế độ frontend và PID đúng của server; không in .env hoặc secret vào evidence.
4. Công tắc `--frontend legacy|react` đã có; launcher chính chọn React kèm `--snapshot --require-idle`, rollback chọn legacy. Không bỏ idle guard để chuyển khi đang đo.
5. Test static handler: deep route, JS/CSS MIME, path traversal, /api JSON 401/403/404, CSP và cookie path.

## Chuyển

Cho Python phục vụ dist đã kiểm tra; giữ API, Atlas, collector, MQTT và firmware. Đăng nhập lại nếu server đã restart; chạy đủ routine/intake, journal/history/reminder/help/export/privacy bằng minh họa rồi một lượt đo thật có người hỗ trợ đo. Không xóa hồ sơ thật để nghiệm thu. Ghi thời gian/result/request đối chiếu.

Cờ lifecycle giữ cấu hình hiện có, không tự bật để làm cho nút xóa có vẻ hoạt động. Cần nói rõ phải đăng nhập lại nếu session RAM mất khi restart.

## Rollback

Khi lỗi nghiêm trọng: không tạo thêm yêu cầu đo; xác minh và xử lý request đang chạy trước khi dừng server. Chọn lại legacy, restart đúng dịch vụ theo cấu hình đã ghi; dùng lại public cũ. Không reset DB, erase flash, nạp lại firmware, đổi tài khoản hoặc xóa kết quả để quay giao diện.

Nếu chỉ lỗi asset/browser cache, xác định mã lỗi và build version trước; Ctrl+F5 không thay cho sửa bản build thiếu file. Sau rollback lưu lỗi để sửa, không đánh dấu React đã bàn giao.
