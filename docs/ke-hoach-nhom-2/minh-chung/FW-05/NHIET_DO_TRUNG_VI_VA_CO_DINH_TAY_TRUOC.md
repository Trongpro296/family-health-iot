# Hiển thị nhiệt độ và cố định tay trước khi bấm nút

Ngày: 02/12/2026.

## Nhiệt độ trên An Tâm

Thẻ kết quả và từng dòng lịch sử hiển thị trung vị nhiệt độ bề mặt đã lưu ở `quality.temperature.object.value`, kể cả khi chưa đạt kiểm tra ổn định, theo cách hiển thị của Signal Lab. Trường hợp này có ghi số lần đọc và cảnh báo “Chưa đạt kiểm tra ổn định”. Không có lần đọc hợp lệ thì vẫn hiện dấu gạch ngang.

Không sửa raw, không tính bù sang thân nhiệt và không ghi lại kết quả lịch sử. `metrics.surface_temperature.technical_valid`, `outcome` và lý do từ chối đã lưu vẫn giữ nguyên. Vì vậy một phiên có số nhiệt độ hiển thị vẫn có thể mang trạng thái chỉ đạt một phần về kỹ thuật.

## Thao tác đo

1. Gửi yêu cầu đo trên web; chờ ESP32 nhận lệnh và đèn xanh dương nháy kép.
2. Đặt ngón tay lên MAX30102, cố định bàn tay và hướng MLX90614 vào vùng da cần đo.
3. Dùng tay còn lại bấm ngắn nút rời GPIO33. Không bấm BOOT hoặc EN, không giữ nút hủy.
4. Giữ nguyên tay trong lúc kiểm tra tiếp xúc khoảng một giây và thu 15 giây. Nếu tiếp xúc chưa đạt hoặc bị mất, thời gian chờ có thể dài hơn. Nhấc tay khi có tiếng báo thu xong.

Firmware hiện hành đã chặn đường thu mẫu ở `WAITING_CONFIRMATION`: `homeWaitingForCapture()` chỉ cho phép `WAITING_CONTACT` hoặc `ACQUIRING`. Vì vậy không cần nạp lại firmware cho thay đổi này. Giao diện đổi bước “Chờ đặt tay” thành “Kiểm tra tiếp xúc” và bổ sung hướng dẫn cố định tay trước khi bấm nút.

## Kiểm tra

- `node --check health_portal/public/app.js`: PASS.
- `node health_portal/test_frontend.cjs`: PASS; kiểm tra hiển thị trung vị chưa ổn định, không sửa kết quả, không tạo số khi thiếu dữ liệu và hướng dẫn thao tác mới, cùng các ca điều phối/lịch sử có sẵn.
- `git diff --check`: PASS.

Chưa có phiên đo phần cứng mới trong lượt thay đổi giao diện này. Tải lại trang bằng Ctrl+F5 để nhận mã giao diện mới.
