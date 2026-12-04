# Signal Lab — Bảng nguồn và mức độ xác minh

Ngày 03/11/2026; HEAD `2d28146`. Đường dẫn code bên dưới tính từ gốc repository `D:/Project/IOT`. Số dòng đối chiếu phiên bản hiện tại; khi code đổi cần kiểm tra lại. Các khẳng định phần mềm chỉ xác nhận những gì code/test cho phép.

Các mức sử dụng: **Đã triển khai** = có code; **Đã kiểm thử lượt này** = có lệnh và log mới; **Được tài liệu ghi nhận** = chưa tự xác minh phần cứng; **Chưa xác minh/đề xuất** = chưa có bằng chứng tương ứng. Một dòng có thể có code đã triển khai nhưng phần thực nghiệm chưa xác minh.

| ID | Khẳng định và slide | Nguồn / hàm / dòng | Trạng thái và giới hạn |
|---|---|---|---|
| E01 | 1.500 cặp, 100 Hz danh định, 30 × 50; slide 1, 2, 5 | `firmware/HealthRawDirect/FirmwareTypes.h:5–10`; `HealthRawDirect.ino:546–552`, cấu hình MAX và đọc lại thanh ghi | Đã triển khai cấu hình; 400/averaging4 → 100 danh định, chưa đo timing trên mạch |
| E02 | SDA21/SCL22, còi25, MAX0x57/MLX0x5A; slide 4 | `HealthRawDirect.ino:31–43`, `setup():540–546` | Đã triển khai chân/địa chỉ; chưa xác nhận module/cách cấp nguồn thực |
| E03 | Replay trước đo, không hết backlog thì sleep; slide 3, 6, 18 | `HealthRawDirect.ino:499–565`, `setup()`, nhánh REPLAY FIRST/PENDING/DONE | Đã triển khai; chưa chạy lại mạch |
| E04 | `.tmp` → CRC/schema → `.ready`; không auto-format; slide 7, 18 | `HealthRawDirect.ino:135–239`, `sessionValid`, `mountStorage`, `recoverTemporaryFiles`, `commitSession`; `FirmwareTypes.h:43–58` | Đã triển khai; chưa thử mất nguồn từng thời điểm |
| E05 | Thu lại khi mất tiếp xúc/I2C/FIFO; không timer wakeup; slide 2, 6, 18 | `HealthRawDirect.ino:99–116`, `sleepWithSignal`; `HealthRawDirect.ino:256–362`, vòng thu | Đã triển khai; không suy ra thời lượng pin |
| E06 | Giữ tệp chưa ACK, retry2s, chờ30s/gói, ngân sách300s, xóa sau đủ ACK; slide 3, 9, 18 | `HealthRawDirect.ino:37–42`, `365–376`, `450–496`, `uploadSession`, `flushPending` | Đã triển khai; chưa xác nhận phục hồi trên phần cứng mọi thời điểm |
| E07 | Raw ESP32 QoS0, ACK Collector QoS1; slide 3, 8, 9, 18 | `HealthRawDirect.ino:464`, `mqtt.publish(rawTopic,payload)`; `collector.py:42,65–68` | Đã triển khai theo API sử dụng. Subscribe QoS1 không nâng raw QoS0 |
| E08 | TLS CA và đồng bộ NTP; không timestamp UTC mẫu; slide 3, 8, 9, 18 | `HealthRawDirect.ino:379–421`, `networkReady`; `HealthRawDirect.ino:424–448`, `makePayload`; `HealthRawDirect.ino:515`, `setCACert`; `model.py:65–83` | Đã triển khai; payload `clock_synced=false`, không bịa e2e từ NTP |
| E09 | Topic, định danh, validator, digest; slide 3, 8, 9, 18 | `model.py:23–83`, `validate`; `collector.py:16–21`, `acknowledgement`; firmware `makePayload` | Đã triển khai; chuẩn hóa không giữ mọi byte JSON hoặc xác nhận quality |
| E10 | Save inbox → ACK → projection; slide 1, 3, 9, 10, 18 | `collector.py:45–73`, `received`; `storage.py:39–63`, `save_raw`, `project_pending` | Đã triển khai theo thân hàm, khác thứ tự ghi trong docstring collector |
| E11 | Cùng ID/digest chấp nhận lại, xung đột bị từ chối; write concern `w=1,j=True`; slide 3, 9, 10, 18 | `model.py:74–76`; `storage.py:39–50`; `collector.py:52–67` | Đã triển khai; test digest/replay đã chạy. Chưa kiểm thử journal/majority thật; không cam kết exactly-once toàn hệ thống |
| E12 | Năm collection, reader loại trùng, TTL7 ngày, một Collector; slide 10, 18 | `storage.py:21–37,52–91`; `config.py:8–11` | Đã triển khai; TTL bất đồng bộ, một document/gói; không có khóa ngoại SQL |
| E13 | Tái dựng mẫu, gap/segment, không nội suy PPG; slide 12, 18 | `frames.py:4–28`, `frames`; `tests/test_pipeline.py:17–55` | Đã triển khai và test lượt này; đủ cấu trúc chưa đủ quality |
| E14 | Tiền xử lý riêng, giữ raw, rolling5/delta/IQR/MinMax, lưu processed; slide 11, 18 | `preprocess.py:12–60`, `transform`, `main`; `tests/test_pipeline.py:65–75` | Đã triển khai và test transform; không chạy script ghi database trong lượt này |
| E15 | BPM từ peaks + autocorrelation; lọc0,5–5Hz, bỏ biên, quality gate; slide 12, 13, 18 | `physiology.py:63–138`, `estimate_ppg`; `tests/test_physiology.py:23–71` | Đã triển khai; sóng tổng hợp và các ca từ chối được test lượt này. Không thẩm định người đo |
| E16 | AC/DC raw, RMS ratio, đa thức, chưa hiệu chuẩn; slide 2, 3, 11, 14, 18 | `physiology.py:88–96,127–145`; `_invalid():56–60`; `tests/test_physiology.py:33–40` | Đã triển khai và test công thức. `spo2_valid` là kỹ thuật; `clinical_level=null` |
| E17 | Median nhiệt độ, dedup, tiêu chí dao động, không thân nhiệt; slide 2, 14, 18 | `physiology.py:15–32,156–177`; `tests/test_physiology.py:73–105` | Đã triển khai và test tổng hợp. Không hiệu chuẩn nhiệt độ người |
| E18 | Phân tích khi xem, ba thẻ/tab, CSV/JSON, raw giữ riêng; slide 1, 2, 3, 11, 15, 18 | `web.py:127–235`, `dashboard`; `physiology.py:156–177`; `preprocess.py:54–59` | Đã triển khai, UI demo test lượt này. Ước tính chưa tự lưu MongoDB; web mặc định local |
| E19 | 25 unittest đạt lần này; slide 12, 17, 18 | `iot_lab/tests/`; log `analysis/unit-tests-2026-11-03.log` | Đã kiểm thử lượt này: 2 cloud +3 config +3 contract +8 pipeline +9 physiology. Không có mạch/cloud trong phạm vi |
| E20 | UI script đạt lần này; slide 2, 15, 17, 18 | `tests/test_ui.py:8–29`; log `analysis/ui-tests-2026-11-03.log` | Đã kiểm thử lượt này: AppTest demo, ba metric/tab và nhãn; đã chụp screenshot Minh họa local khi sản xuất; chưa chạy MongoDB thật |
| E21 | Demo cùng session và thử lỗi phần cứng; slide 16, 17, 18 | `HUONG_DAN_CAI_DAT_VA_NAP_CODE.md`; `firmware/HealthRawDirect/README.md`, phần kiểm tra trên mạch | Kịch bản/tài liệu; chưa có log thực nghiệm của lần này. Slide 16 dùng “Quy trình kiểm chứng toàn tuyến”, walkthrough40s; ưu tiên ảnh/log cùng phiên thật, chưa live demo |
| E22 | Firmware từng biên dịch 1.106.714 byte, RAM62.492 byte; slide 17 | `firmware/HealthRawDirect/README.md`, đoạn cuối | Được tài liệu ghi nhận, không biên dịch lại lần này; không đưa như KPI mới lên slide chính |

## Nguồn thiết kế

- Mẫu chỉ đọc: `C:/Users/Admin/Downloads/Slide_QuanLyThuVien.pptx`.
- Intake: `analysis/Slide_QuanLyThuVien.identity.json`, `analysis/Slide_QuanLyThuVien.slide_library.json`, `analysis/source_profile.json`.
- Thống kê XML trực tiếp: `analysis/reference-direct-format.json`.
- Preview PowerPoint: `analysis/reference-preview/Slide1.PNG` … `Slide31.PNG`; contact sheet `analysis/reference-contact-1.png`, `reference-contact-2.png`.
- Các màu/font trực tiếp khác theme Office. Màu/font được đề xuất theo nguồn đối tượng và preview, không suy từ theme mặc định.
- Font hệ thống thấy Arial/Arial Narrow; Inter/Roboto Condensed chưa có trong danh sách font cài đặt tại thời điểm phân tích. Không tuyên bố font đã nhúng.

## Phạm vi lần chạy mới

Lệnh chạy tại `D:/Project/IOT/iot_lab`, bằng `D:/Project/IOT/report-work/report-test-env/Scripts/python.exe`:

```text
-B -m unittest discover -s tests -v
-B tests/test_ui.py
```

Môi trường và mốc chạy được ghi trong `analysis/test-run.json`, dependency ở `analysis/test-environment.txt`. UI có cảnh báo bare-mode thiếu ScriptRunContext từ runtime; script kết thúc exit0 và các assert đạt. Không dùng cảnh báo này để kết luận mọi nhánh ứng dụng đã qua kiểm thử.

Không có thao tác chạy Collector, Simulator, init schema, sửa tài khoản cloud hoặc nạp firmware. Không đọc hay đưa `.env`, WiFiConfig.h hoặc MqttCloud.h riêng vào bộ tài liệu trình chiếu.

## Đồng bộ theo phê duyệt kế hoạch ngày 03/11/2026

- Slide cũ 14 → slide mới 11: giữ dữ liệu gốc và hai nhánh xử lý.
- Slide cũ 11 → slide mới 12: tái dựng và kiểm tra chất lượng phiên.
- Slide cũ 12 → slide mới 13: ước tính nhịp mạch.
- Slide cũ 13 → slide mới 14: SpO₂ thử nghiệm và nhiệt độ bề mặt.
- Các bảng slide của E01–E22 được tái tạo từ dòng Nguồn trong outline mới, gồm phần mở đầu có ảnh sản phẩm. Mã E, đường dẫn code, số dòng và trạng thái bằng chứng không đổi theo việc đánh số slide.
- ACK được trình bày ở phần kỹ thuật, không còn là hook bìa. Cổng chất lượng và giới hạn thiết yếu vẫn trên slide; tên phiên bản, tham số dài và hệ số chi tiết chuyển notes/phụ lục.
- Không có phép thử mới trong lần sửa tài liệu này; log kiểm thử giữ nguyên lần phân tích đã ghi nhận. Chưa có ảnh/log cùng phiên thật để nâng trạng thái slide 16 thành demo đã kiểm chứng.

## Bằng chứng tài nguyên sản xuất

E23 — Slide 2,15: `images/dashboard-demo.png`, 1440 × 900, chụp ngày 03/11/2026 từ ứng dụng `iot_lab/web.py` chạy local, nguồn Minh họa mặc định. Script: `analysis/capture_dashboard.cjs`. Chỉ xác minh giao diện hiển thị; không xác minh cảm biến, MongoDB hoặc phép đo người.
