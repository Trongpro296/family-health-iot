# Rà soát lượt đo và sửa đường thu mẫu HOME — 02/12/2026

## Bằng chứng thực tế

Atlas có 8 request trong lần kiểm tra: 3 interrupted, 5 sensor_error (2 failed
sau acquiring, 3 rejected), raw_inbox=0, assessment_results=0,
unassigned_sessions=0. Không sửa/xóa hoặc đổi nhãn lịch sử.

Lượt mới nhất lúc 16:51–16:52 UTC+7 đi qua accepted → waiting_confirmation →
waiting_contact → acquiring → failed/sensor_error. Các pha cùng boot_id,
acquiring đến failure khoảng 3 giây: không tái hiện crash nút trên lượt này.

Log Serial người dùng cung cấp cho lượt trước cho thấy:

- Vừa acquiring/CAPTURE thì `vong doc bi tre >100ms`.
- lost_events tăng 1 → 331 → 665, IR đứng 252676, mẫu 0/1500.
- Sau đó MAX30102 không trả mẫu → sensor_error.
- io_stack_min=7216, sensors=1 flash=1 trước lỗi: lỗi mới ở đường FIFO,
  không phải cache/stack cũ hay backend tự tính kết quả sai.

## Nguyên nhân trong mã

beginCapture được gọi trong drainFifo, khi MAX còn đang chuyển đổi, nhưng gọi
homeNotifyAcquiring để serialize/ghi NVS trước khi quay về drain. lastDrainUs
và available vẫn thuộc FIFO trước chuyển pha. Giới hạn 100ms không tính đến
độ sâu 32 cặp @100Hz, nên độ trễ khởi tạo/flash gây reset không cần thiết.
Reset dùng clearFIFO không kiểm tra kết quả, tiếp tục lặp tức thì; timeout mất
mẫu đánh dấu measurementSensorsOK=false và không bao giờ tự kiểm tra lại,
khiến các START sau bị rejected/sensor_error đến khi RESET.

## Sửa

1. Dừng MAX trước khi persist acquiring. Chỉ tiếp tục sau commit thành công;
   chuyển pha lỗi không được bật capturing hay nhận raw.
2. Khởi động FIFO bằng ghi/đọc kiểm chứng WR_PTR, OVF_COUNTER, RD_PTR lúc
   shutdown, wake và kiểm tra mode; đặt lại clock đọc sau wake.
3. Loại mẫu kích hoạt cũ, bỏ available cũ, bắt đầu lưu từ FIFO mới. Giữ
   session_id trong cùng request khi retry, không ghép mẫu qua lần reset.
4. Ngân sách drain HOME 250ms (25 cặp, dưới 32 cặp). Vẫn hủy toàn cửa sổ nếu
   quá ngân sách, OVF hoặc lỗi I2C, không giả liên tục hoặc bỏ qua mẫu mất.
   Wearable giữ ngân sách 100ms cũ.
5. Recovery có backoff 25ms; ghi/đọc lỗi retry cách 100ms tối đa 3 lần.
   Cửa sổ bị hỏng tối đa 3 lần mỗi request trước sensor_error, tránh bão reset.
   Timeout 3s không tái reset trong khi đang chờ phục hồi.
6. Khi rảnh và sensor không sẵn sàng, probe/config lại tối đa mỗi 5s. Không
   phục hồi request đã fail; phép đo tiếp theo vẫn là request mới.
7. measurementSensorsOK là atomic vì main/home_io/network cùng truy cập.
   Giữ cấu hình effective 100Hz, raw 1500 cặp, ngưỡng tiếp xúc và cách phân tích
   nhịp/SpO2 hiện hành; không tạo kết quả từ dữ liệu giả.

## Kiểm chứng đường cảm biến

test_home_acquisition_runtime.py lấy readRegister/resetCapture/beginCapture/
acceptPair/drainFifo trực tiếp từ sketch rồi compile với fake Wire/MAX và clock:

- Transition mất 350ms: assertion cảm biến đã shutdown trong lúc persist.
- Thu đủ 1500 cặp liên tục, RED/IR đúng thứ tự không thêm mẫu trigger cũ.
- Drain trễ 180ms vẫn thu 18 cặp, không reset vô lý.
- Gap 400ms loại cửa sổ, backoff không đọc lặp dồn dập, retry giữ session_id,
  sau đó thu được 1500 cặp mới.
- OVF kẹt và I2C NACK kết thúc recovery sau 3 lần.
- Commit acquiring thất bại: không đo/không lưu mẫu, cảm biến vẫn dừng.

Đây là kiểm thử code runtime với HAL giả lập, chưa thay thế đo trên phần cứng.

## Build và các kiểm tra khác

- HOME compile PASS: flash 1.140.914 byte (87%), RAM tĩnh 96.516 byte (29%).
- Wearable compile PASS: flash 1.125.682 byte (85%), RAM 71.964 byte (21%).
  Build mặc định vẫn dùng header HOME hiện hành; bản này chỉ kiểm tra compile,
  không dùng làm bản khôi phục SOS với ACL HOME. Bản restore riêng giữ nguyên.
- Portal HTTP + mongomock: 11/11 PASS ngoài sandbox cho socket localhost.
- Sửa fixture đồng hồ TTL của test_questionnaire_rules để cùng clock repository;
  không thay TTL/logic production. Lần hồi quy đầu 233/234, lỗi version_conflict
  do app_operations test bị TTL theo wall-clock xóa; chạy lại sau sửa fixture.
- Hồi quy cuối sau sửa fixture: **234/234 PASS**, gồm test runtime FIFO mới.
- Log ignored trong iot_lab/data: fw05-acquisition-fix-build.log,
  fw05-acquisition-wearable-compile.log, fw05-acquisition-full-regression.log,
  fw05-acquisition-portal-tests.log.

## Phần cần nghiệm thu

Nạp HOME qua upload_home.bat (không Erase/FORMAT). Query, tạo request mới,
bấm ngắn GPIO33, thu thật đủ 1500 cặp; xác nhận 30 raw ACK + finalized ACK và
raw/result gắn đúng request, không reboot, không bão FIFO retry. Cần đo nhiều
lượt mới để chốt độ ổn định; FW-05 chưa DONE, chưa tuyên bố đã sửa triệt để
trên phần cứng chỉ từ build/test.

Tài liệu cảm biến (FIFO, overflow, pointer và rollover):
https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf
