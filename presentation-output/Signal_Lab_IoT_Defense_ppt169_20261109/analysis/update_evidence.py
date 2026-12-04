from pathlib import Path
import re,json
P=Path(__file__).resolve().parents[1];R=P.parents[1]
def span(file,start,end=None):
 lines=(R/file).read_text(encoding='utf-8').splitlines()
 a=next(i+1 for i,s in enumerate(lines) if start in s)
 b=next((i+1 for i,s in enumerate(lines[a:],a) if end and end in s),len(lines)) if end else a
 return f'`{file}:{a}–{b}`'
rows=[
('N01','1,2,4,5','Thông số phiên / chân / đầu ra danh định',span('firmware/HealthRawDirect/HealthRawDirect.ino','constexpr uint8_t BUZZER_PIN','MAX30105 maxSensor')+'; `FirmwareTypes.h:5–10`; `WearableConfig.h:4–9`','Có code; chưa đo timing/công suất thực.'),
('N02','4,7,8','MPU profile / 100Hz / tác vụ giám sát / nút và LED',span('firmware/HealthRawDirect/Wearable.h','bool initMpu()','void serialWearable()')+'; `MpuProfile.h`; `WearableConfig.h`','Danh định, có test native profile. Tick10ms không phải phép đo latency; lỗi MPU không chứng minh nhận dạng hoạt động.'),
('N03','8','Chuỗi nghi ngã / gap / ngưỡng thử nghiệm',span('firmware/HealthRawDirect/FallDetector.h','struct FallConfig')+'; `WearableConfig.h:9–20`','Các tham số0.65g/2.5g/150dps/45°/800ms là điểm thử; chưa có dữ liệu đeo cổ. C++ dùng tín hiệu tổng hợp.'),
('N04','9,11','Journal V3 / CRC / migration / hàng đợi32 bản ghi',span('firmware/HealthRawDirect/Wearable.h','bool persistAlerts()','void createAlert(')+'; `AlertJournal.h`','Có codec và test native; không gọi32bản ghi là32sự kiện bất kỳ. Chưa thử NVS/power-loss thực.'),
('N05','3,9','Active/cleared và event_ack sau lưu',span('firmware/HealthRawDirect/Wearable.h','void createAlert(','bool mpuWrite(')+'; '+span('iot_lab/alerts.py','def validate_event','def queue_clear'),'Server w=1,j=True, không majority; retry/ordering/digest test mock. Không transaction nguyên tử nhiềucollection.'),
('N06','10,19','Lệnh clear / TTL60s của lệnh / confirmed',span('iot_lab/alerts.py','def queue_clear','def render_alert_panel')+'; '+span('firmware/HealthRawDirect/HealthRawDirect.ino','void ackCallback','bool networkReady'),'Sent chưa xác nhận; chỉ phản hồi command_id+device+event mới confirmed. Thời hạn60s là kiểm tra lệnh, không TTL collection.'),
('N07','14','8 collection / index / TTL nhánh PPG',span('iot_lab/storage.py','def setup','def save_raw')+'; `iot_lab/alerts.py:save_event/queue_clear`','5collection cũ +3cảnh báo; không có TTL trên alert_events/states/commands. Mô hình mộtCollector.'),
('N08','10,19','Panel trước bộ chọn phiên / trạng thái /2s',span('iot_lab/alerts.py','def render_alert_panel')+'; `iot_lab/web.py:mode==MongoDB`; `tests/test_alert_ui.py`','AppTest mock không ghiDB. Không có event không chứng minh online. Screenshot Minh họa là nhánh PPG, chụp03/11.'),
('N09','16,17,18,21','Test thực hiện09/11/2026', '`iot_lab/tests/test_wearable.py`; `test_alert_ui.py`; `tests/cpp/fall_detector_test.cpp`; `analysis/unit-tests-2026-11-09.log`; `analysis/ui-tests-2026-11-09.log`','33unittest đạt, không skip; C++ chạy bởi c++ native. UI PPG script riêng đạt. Không chạy Collector/simulator/ESP32.'),
('N10','2,6,7','Giám sát liên tục / ngắt thu / replay',span('firmware/HealthRawDirect/HealthRawDirect.ino','bool acquireSession()','void ackCallback')+'; '+span('firmware/HealthRawDirect/HealthRawDirect.ino','void networkTask('),'Không deep sleep; Wi-Fi không tắt lúc thu; RESET yêu cầu1lượt; alarm/MPUfault hoặcgiánđoạn>100ms hủyRAMdở. Chưa đo concurrency trênmạch.'),
('N11','11,13','Raw flash / retry và thời điểm bắt đầu ACK120s',span('firmware/HealthRawDirect/HealthRawDirect.ino','bool uploadSession(','void networkTask(')+'; '+span('firmware/HealthRawDirect/HealthRawDirect.ino','bool sessionValid()','bool acceptPair(')+'; `iot_lab/collector.py:received`; `storage.py:save_raw`','ACK_WAIT120000ms, tính sau lần gửi đầu thành công; retry2s; budget300s; vòngloop tựreplay sau>=30s. Xóa sau đủACK.'),
('N12','12','MQTT / TLS / NTP / raw payload',span('firmware/HealthRawDirect/HealthRawDirect.ino','bool networkReady(','bool uploadSession(')+'; `iot_lab/model.py`; `collector.py`','Raw/event publish mặc địnhQoS0; ACK/event_ack/command publishQoS1, nonretained. Clock raw uptime, không timestampUTC mẫu.'),
('N13','15,16,17,18','PPG và nhiệt độ không đổi so với2d28146','`iot_lab/frames.py`; `preprocess.py`; `physiology.py`; các test pipeline/physiology','Raw táchprocessed; IQR/rolling/MinMax; BPMpeaks+autocorrelation; SpO2ratioRMS chưahiệuchuẩn; medianbềmặt khôngthânnhiệt.'),
('N14','20,22','Hướng kiểm chứng / thiếu thực nghiệm','`firmware/HealthRawDirect/HUONG_DAN_THU.md`; `firmware/HealthRawDirect/README.md`','Là hướng dẫn/kịchbản, chưa nhận là kết quả phầncứng. SIM_FALL/SIM_SOS mặc địnhfalse; mô phỏngkhông kiểmchứng nhận dạng.'),
]
text='# Nguồn và mức độ xác minh — cập nhật09/11/2026\n\nCode HEAD `1fde7f0`, so với bảnPDF cũ dùng `2d28146`. Nội dung nhánhPPG không thay đổi được tái dùng sau đối chiếu. Các đường dẫn dưới đây tính từ `D:/Project/IOT`; không truy cập cấu hình bí mật.\n\n| ID | Trang mới | Nội dung | Nguồn | Giới hạn |\n|---|---|---|---|---|\n'
for row in rows:text+='| '+' | '.join(row)+' |\n'
text+='\nẢnh `images/dashboard-demo.png`: ứng dụng local nguồn Minh họa chụp03/11/2026, đặt trang2,19; không phải phép đo người. Bìa/font/geometry kế thừa nguồn của deck đã giao03/11.\n'
(P/'Source_Evidence.md').write_text(text,encoding='utf-8')
# Remove stale fact identifiers after the inherited-page reindex.
spec=(P/'design_spec.md').read_text(encoding='utf-8')
spec=re.sub(r'- \*\*Fact IDs\*\*: .*','- **Fact IDs**: N01–N14; xem Source_Evidence.md để lấy file/dòng và phạm vi tương ứng.',spec)
(P/'design_spec.md').write_text(spec,encoding='utf-8')
missing='''# Tài nguyên còn thiếu — 09/11/2026

- Bìa: giữ nguyên placeholder trường/học phần, nhóm/thành viên, lớp/mãSV, giảng viên; không có thông tin mới được cung cấp.
- Trang4,20: chưa có ảnh mô hình MPU/SOS/LED đã đấu và log phần cứng cùng session/event/command. Sơ đồ ghi rõ suy từ code.
- Trang8,21: chưa có dữ liệu chuyển động đeo cổ thực, độ nhạy/đặc hiệu/báo nhầm. Ngưỡng thử nghiệm và test C++ tổng hợp không thay kết quả này.
- Trang9,11,20: cần thử nguồn/NVS/LittleFS và fullqueue/replay trên ESP32 thực; không tạo log giả.
- Trang10,19: panel cảnh báo có code và AppTest mock; chưa có ảnh MongoDB cảnh báo từ một thiết bị thật. Ảnh Minh họa PPG được giữ và gắn nhãn nguồn.
- Trang17,18,21: chưa có hiệu chuẩn SpO₂, đối chiếu nhịp/nhiệt độ người, pin hoặc latency toàn tuyến.
- Triển khai: chưa xác nhận môi trường MongoDB Atlas/local; không đọc mật khẩu hoặc thay ACL/dịch vụ. Lệnh từ web cần quyền ghi DB theo code, chưa có hệ thống tài khoản/ủy quyền ứng dụng được chứng minh.

Các phần thiếu đều được nêu trong slide hoặc notes; không ngăn cập nhật tài liệu dựa trên code. Chưa bố trí live demo. Nguồn hướng dẫn thử không được nhận thành kết quả thực nghiệm.
'''
(P/'Missing_Assets.md').write_text(missing,encoding='utf-8')
(P/'Plan_Review.md').write_text('''# Bản cập nhật được thực hiện theo yêu cầu09/11/2026

Người dùng yêu cầu cập nhậtPDF theo code mới pull, giữ bìa và font, chỉ sửa nội dung và cho phép thêm trang. Tiếp tục revision của phương ánA đã duyệt, không mở lại gate thiết kế.

Bản mới22trang, thêm4trang7–10: tác vụ giám sát; nghi ngã/SOS; NVS và eventACK; lệnh tắt từweb. Giữ vị trí tương đối các trang cũ. Nội dung sai sau pull đã sửa: deep sleep/WiFiOFF, vòng replay, cảm biến/LED/SOS, ACK120s, collectioncảnhbáo và test33.

Giữ khung1280×720, Arial/ArialNarrow, màuđỏ#CF2444, footer và bìa. Bìa chỉ cập nhật tổng sốtrang trongfooter. Phân bổ mục tiêu13phút45giây, cần luyệnnói. Bản03/11 được giữ riêng; bản09/11 ở workspace mới.

Mốccode1fde7f0; 33unittest và scriptUIPPG đạt. Chưa thựcnghiệm phầncứng. Theo dõi QA_Report.md và Source_Evidence.md để xem bằngchứng cuối.
''',encoding='utf-8')
(P/'Production_Review.md').write_text('Phương ánA và các font/màu/canvas giữ theo phê duyệt trước. Người dùng cho phép cập nhật nội dung và thêm trang ngày09/11/2026; bản này22trang, không yêu cầu duyệt thiết kế lại. Chi tiết trong Plan_Review.md và design_spec.md.\n',encoding='utf-8')
print('Updated source lines, limitations and revision metadata.')
