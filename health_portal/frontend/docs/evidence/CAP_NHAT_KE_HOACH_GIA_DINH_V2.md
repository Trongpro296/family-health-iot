# Minh chứng cập nhật kế hoạch React gia đình v2

Ngày 02/12/2026. Đã đối chiếu bộ kế hoạch trước, server.py/family_tracking.py và minh chứng tám nhóm chức năng gia đình đang có. Cập nhật trực tiếp các tài liệu chính, task/step/tracker và thêm hai nhiệm vụ riêng; không chỉ thêm ghi chú ưu tiên.

Giữ file nhiệm vụ/bước cũ để các liên kết bên ngoài không gãy. Mã R19/R20 mới được xếp trước R14–R18. Tất cả thực thi React vẫn TODO; không dùng 236/16 test bản HTML làm bằng chứng React.

Chỉ sửa tài liệu, không cài package, không sửa source website đang dùng hoặc gọi Atlas/MQTT.

## Kiểm tra sau cập nhật

- 53 file Markdown trong bộ kế hoạch; 20 task, 8 step.
- 362 liên kết nội bộ được kiểm tra sau cập nhật mục lục evidence: không có đích thiếu.
- Mỗi task có ít nhất 5 bước, phụ thuộc/đầu ra/tiêu chí hoàn thành. Không có mã phụ thuộc lạ hoặc vòng phụ thuộc.
- Thứ tự tracker đứng sau toàn bộ phụ thuộc, R19/R20 thực hiện trước kiểm thử/bàn giao.
- Tổng công sức từ từng task = 104–151 giờ, khớp bảng tám chặng.
- Không có code fence chưa đóng; `git diff --check` cho thư mục kế hoạch PASS.
- Không chạy test React/backend vì lượt này chỉ cập nhật Markdown, ứng dụng React chưa được khởi tạo.
