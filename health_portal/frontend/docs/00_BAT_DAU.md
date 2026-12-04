# Bắt đầu thực hiện kế hoạch React v2

**Trạng thái bàn giao 03/12/2026:** React đã chạy trên Python 8600, `health_portal/run.bat` mở React. Người dùng bắt đầu tại [hướng dẫn sử dụng](../../HUONG_DAN_SU_DUNG.md); người bảo trì xem [chạy/rollback](../../FRONTEND_SWITCH.md), [R18](evidence/R18/README.md) và [mốc còn mở](11_BAN_GIAO_VA_BACKLOG.md). Các bước bên dưới mô tả trình tự đã thực hiện, không yêu cầu tạo lại dự án hoặc DB.

1. Đọc [phạm vi gia đình](01_PHAM_VI.md) và [nguồn baseline](10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
2. Mở [tracker](06_THEO_DOI.md), chọn R01, đối chiếu website HTML/JS hiện có và ghi mốc mới.
3. R02/R03 làm thiết kế và wireframe hai nhánh theo dõi, không dựng lại luồng tiếp nhận cũ.
4. R04 mới tạo React/dependency và backend fixture RAM có cookie riêng; giữ thư mục tài liệu này.
5. Đi theo [tám chặng](steps/README.md), làm R19/R20 trước khâu hoàn thiện/kiểm thử cuối.

## Chuẩn bị môi trường

Node/npm hiện có phải kiểm tra lại ở R04 (lần kiểm tra trước là Node v24.16.0, npm 11.13.0); phiên bản dependency chốt bằng lockfile, không mặc định package của Infinity là mới nhất. Không cần tạo lại Atlas/MQTT/tài khoản. ESP32 chỉ bắt buộc ở mốc kiểm chứng thật R16/R18.

Dev đã có 127.0.0.1:5175 → fixture RAM 127.0.0.1:8601. Xem lệnh trong [frontend README](../README.md); không thay fixture bằng server thường kết nối cấu hình thật. Không nối dev/E2E vào 8600 để tạo/sửa/xóa hoặc START thử.

Cookie cùng hostname không tách theo port: dev phải có tên cookie riêng để không ghi đè antam_sid. Proxy cần xử lý Origin đúng nguồn dev, không làm yếu Host/Origin/CSRF của production. Xem kiến trúc.

## Cách quản lý mỗi nhiệm vụ

TODO → DOING → REVIEW → DONE theo phụ thuộc/đầu ra; ghi lỗi và giới hạn nếu vướng. Dùng evidence/Rxx và mẫu nhật ký, không lưu secret/hồ sơ thật. Các mốc 236 backend/16 portal của website cũ là số tham khảo đã chạy trước đây, không sao chép thành kết quả React.

Người dùng muốn từng việc một file, không chia người; giữ cách tổ chức này. Bản HTML/JS gia đình tiếp tục dùng trong lúc triển khai React.
