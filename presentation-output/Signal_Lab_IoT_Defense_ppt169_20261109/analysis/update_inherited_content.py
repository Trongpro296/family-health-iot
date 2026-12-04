from pathlib import Path
P=Path(__file__).resolve().parents[1]/'svg_output'
replacements={
'02_problem.svg':[
('Thu – giữ – đọc dữ liệu','Thu dữ liệu và cảnh báo'),('Thu PPG và nhiệt độ','PPG / nhiệt độ theo phiên'),('theo từng phiên.','MPU / SOS giám sát liên tục.'),('Giữ phiên đã lưu để','Giữ phiên và sự kiện để'),('gửi lại khi gián đoạn.','gửi lại khi gián đoạn.'),('Xem tín hiệu và ước tính','Xem ước tính và yêu cầu'),('cùng lý do chất lượng.','tắt báo động từ web.'),('Nguyên mẫu nghiên cứu • Chưa xác nhận y khoa • Không giám sát liên tục','Nguyên mẫu nghiên cứu • Ngã và chỉ số sinh lý chưa được thẩm định thực tế')],
'03_architecture.svg':[
('>LittleFS<','>LittleFS / NVS<'),('>Inbox / TS<','>Raw / cảnh báo<'),('>Chọn phiên<','>Phiên / cảnh báo<'),('ACK sau khi lưu inbox','ACK raw / event sau lưu'),('Hai nhánh dùng dữ liệu gốc','PPG và cảnh báo độc lập'),('Khảo sát → lưu processed riêng','Raw: khảo sát / ước tính'),('Ước tính → chạy khi xem','Event: SOS / nghi ngã')],
'12_protocol.svg':[('MQTT/TLS và hợp đồng gói tin','MQTT/TLS và hợp đồng gói PPG'),('Topic, trường dữ liệu và mức bảo đảm được phân biệt theo chiều truyền.','Nhánh PPG giữ raw/ack; nhánh cảnh báo có event, event_ack và command riêng.')],
'13_ack.svg':[('ACK tầng ứng dụng xác nhận lưu inbox, không chỉ xác nhận broker nhận gói.','Raw: retry 2 giây • Chờ ACK 120 giây sau lần gửi đầu thành công • Ngân sách 300 giây.')],
'14_database.svg':[('Inbox giữ nguồn; Time-Series phục vụ truy vấn; processed được lưu riêng.','5 collection PPG + 3 collection cảnh báo: alert_events, alert_states, alert_commands.'),('TTL mặc định 7 ngày • Projection lỗi được thử lại.','Raw / processed: TTL 7 ngày • Cảnh báo chưa có TTL.')],
'19_dashboard.svg':[('Một phiên để đối chiếu','Phiên và cảnh báo'),('01  Nguồn / thiết bị / phiên','01  Nguồn / thiết bị / phiên'),('02  Ba thẻ chỉ số nghiên cứu','02  Ba thẻ chỉ số nghiên cứu'),('03  Phân tích / raw / tiền xử lý','03  Panel SOS / nghi ngã'),('04  Xuất CSV và JSON','04  Tắt từ web / xuất dữ liệu'),('Ứng dụng local bằng Streamlit.','Panel hiện cả khi chưa có phiên.')],
'20_verification.svg':[('Walkthrough 40 giây • Đối chiếu cùng session_id qua bốn điểm.','Đối chiếu session_id cho PPG; event_id + revision và command_id cho cảnh báo.'),('Capture / flash','Raw / NVS'),('Batch / session','Raw / sự kiện'),('30 gói khớp','Gói / revision'),('Identity / digest','Identity / digest'),('1.500 cặp','Phiên / cảnh báo'),('Cờ chất lượng','Cờ / xác nhận tắt'),('Một phiên thật xuyên suốt — không ghép ảnh hoặc log khác phiên.','Thử thêm offline, reset, hủy tại chỗ và hết hạn lệnh; cần log thật để xác nhận.')],
'21_tests.svg':[('Mốc kiểm tra 03/11/2026 • commit 2d28146','Mốc kiểm tra 09/11/2026 • commit 1fde7f0'),('25 / 25','33 / 33'),('Cấu trúc gói, retry, thiếu mẫu, sóng tổng hợp, median và UI.','PPG + event/revision + lệnh tắt + UI; C++ chuỗi ngã / journal.'),('CRC / replay / timeout / digest conflict cần thử lỗi thực tế.','Tác vụ song song, ngắt đo, NVS và ưu tiên báo động: cần thử mạch.'),('End-to-end phần cứng, mất nguồn, sai số trên người,','Ngã thực tế, end-to-end, mất nguồn, sai số trên người,'),('2026-11-03.log','2026-11-09.log')],
'22_conclusion.svg':[('Thu và giữ dữ liệu theo phiên.','Giữ dữ liệu đo và sự kiện cảnh báo.'),('Phân tích có điều kiện chất lượng.','Giám sát liên tục, phân tích theo phiên.'),('Đã có chuỗi mã nguồn và kiểm thử phần mềm; cần thực nghiệm để mở rộng khẳng định.','Có mã nguồn và kiểm thử; cần kiểm chứng phần cứng, hiệu chỉnh ngã và chỉ số.'),('01  Thử mất mạng / nguồn','01  Thử lỗi mạng / nguồn'),('02  Tham chiếu / hiệu chuẩn','02  Hiệu chỉnh ngã / chỉ số')]
}
for name,pairs in replacements.items():
 f=P/name;s=f.read_text(encoding='utf-8')
 for a,b in pairs:
  if a not in s: print('Missing expected phrase:',name,a)
  s=s.replace(a,b)
 f.write_text(s,encoding='utf-8')
print('Updated inherited text at fixed geometry and type anchors.')
