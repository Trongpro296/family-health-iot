# Nguồn và mức độ xác minh — cập nhật09/11/2026

Code HEAD `1fde7f0`, so với bảnPDF cũ dùng `2d28146`. Nội dung nhánhPPG không thay đổi được tái dùng sau đối chiếu. Các đường dẫn dưới đây tính từ `D:/Project/IOT`; không truy cập cấu hình bí mật.

| ID | Trang mới | Nội dung | Nguồn | Giới hạn |
|---|---|---|---|---|
| N01 | 1,2,4,5 | Thông số phiên / chân / đầu ra danh định | `firmware/HealthRawDirect/HealthRawDirect.ino:37–51`; `FirmwareTypes.h:5–10`; `WearableConfig.h:4–9` | Có code; chưa đo timing/công suất thực. |
| N02 | 4,7,8 | MPU profile / 100Hz / tác vụ giám sát / nút và LED | `firmware/HealthRawDirect/Wearable.h:193–350`; `MpuProfile.h`; `WearableConfig.h` | Danh định, có test native profile. Tick10ms không phải phép đo latency; lỗi MPU không chứng minh nhận dạng hoạt động. |
| N03 | 8 | Chuỗi nghi ngã / gap / ngưỡng thử nghiệm | `firmware/HealthRawDirect/FallDetector.h:7–7`; `WearableConfig.h:9–20` | Các tham số0.65g/2.5g/150dps/45°/800ms là điểm thử; chưa có dữ liệu đeo cổ. C++ dùng tín hiệu tổng hợp. |
| N04 | 9,11 | Journal V3 / CRC / migration / hàng đợi32 bản ghi | `firmware/HealthRawDirect/Wearable.h:28–77`; `AlertJournal.h` | Có codec và test native; không gọi32bản ghi là32sự kiện bất kỳ. Chưa thử NVS/power-loss thực. |
| N05 | 3,9 | Active/cleared và event_ack sau lưu | `firmware/HealthRawDirect/Wearable.h:77–158`; `iot_lab/alerts.py:17–75` | Server w=1,j=True, không majority; retry/ordering/digest test mock. Không transaction nguyên tử nhiềucollection. |
| N06 | 10,19 | Lệnh clear / TTL60s của lệnh / confirmed | `iot_lab/alerts.py:75–102`; `firmware/HealthRawDirect/HealthRawDirect.ino:345–376` | Sent chưa xác nhận; chỉ phản hồi command_id+device+event mới confirmed. Thời hạn60s là kiểm tra lệnh, không TTL collection. |
| N07 | 14 | 8 collection / index / TTL nhánh PPG | `iot_lab/storage.py:21–42`; `iot_lab/alerts.py:save_event/queue_clear` | 5collection cũ +3cảnh báo; không có TTL trên alert_events/states/commands. Mô hình mộtCollector. |
| N08 | 10,19 | Panel trước bộ chọn phiên / trạng thái /2s | `iot_lab/alerts.py:102–102`; `iot_lab/web.py:mode==MongoDB`; `tests/test_alert_ui.py` | AppTest mock không ghiDB. Không có event không chứng minh online. Screenshot Minh họa là nhánh PPG, chụp03/11. |
| N09 | 16,17,18,21 | Test thực hiện09/11/2026 | `iot_lab/tests/test_wearable.py`; `test_alert_ui.py`; `tests/cpp/fall_detector_test.cpp`; `analysis/unit-tests-2026-11-09.log`; `analysis/ui-tests-2026-11-09.log` | 33unittest đạt, không skip; C++ chạy bởi c++ native. UI PPG script riêng đạt. Không chạy Collector/simulator/ESP32. |
| N10 | 2,6,7 | Giám sát liên tục / ngắt thu / replay | `firmware/HealthRawDirect/HealthRawDirect.ino:297–345`; `firmware/HealthRawDirect/HealthRawDirect.ino:567–567` | Không deep sleep; Wi-Fi không tắt lúc thu; RESET yêu cầu1lượt; alarm/MPUfault hoặcgiánđoạn>100ms hủyRAMdở. Chưa đo concurrency trênmạch. |
| N11 | 11,13 | Raw flash / retry và thời điểm bắt đầu ACK120s | `firmware/HealthRawDirect/HealthRawDirect.ino:499–567`; `firmware/HealthRawDirect/HealthRawDirect.ino:101–247`; `iot_lab/collector.py:received`; `storage.py:save_raw` | ACK_WAIT120000ms, tính sau lần gửi đầu thành công; retry2s; budget300s; vòngloop tựreplay sau>=30s. Xóa sau đủACK. |
| N12 | 12 | MQTT / TLS / NTP / raw payload | `firmware/HealthRawDirect/HealthRawDirect.ino:376–499`; `iot_lab/model.py`; `collector.py` | Raw/event publish mặc địnhQoS0; ACK/event_ack/command publishQoS1, nonretained. Clock raw uptime, không timestampUTC mẫu. |
| N13 | 15,16,17,18 | PPG và nhiệt độ không đổi so với2d28146 | `iot_lab/frames.py`; `preprocess.py`; `physiology.py`; các test pipeline/physiology | Raw táchprocessed; IQR/rolling/MinMax; BPMpeaks+autocorrelation; SpO2ratioRMS chưahiệuchuẩn; medianbềmặt khôngthânnhiệt. |
| N14 | 20,22 | Hướng kiểm chứng / thiếu thực nghiệm | `firmware/HealthRawDirect/HUONG_DAN_THU.md`; `firmware/HealthRawDirect/README.md` | Là hướng dẫn/kịchbản, chưa nhận là kết quả phầncứng. SIM_FALL/SIM_SOS mặc địnhfalse; mô phỏngkhông kiểmchứng nhận dạng. |

Ảnh `images/dashboard-demo.png`: ứng dụng local nguồn Minh họa chụp03/11/2026, đặt trang2,19; không phải phép đo người. Bìa/font/geometry kế thừa nguồn của deck đã giao03/11.
