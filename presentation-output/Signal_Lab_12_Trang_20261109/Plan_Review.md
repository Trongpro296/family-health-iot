# Phương án rút gọn còn 12 trang

Trạng thái: người dùng đã duyệt phương án 12 trang trong chat ngày 09/11/2026.

Nguồn thiết kế: bản gốc 21 trang `Signal_Lab_IoT_Defense_ppt169_20261109/Signal_Lab_IoT_Defense.pptx`, không dùng bản hai người. Bìa giữ nguyên. Khung 1280 × 720, màu, font, master và layout theo bản người dùng đã chỉnh.

| Trang mới | Nguồn trang cũ | Nội dung và thao tác |
|---|---|---|
| 1 | 1 | Bìa, giữ nguyên toàn bộ |
| 2 | 2 | Bài toán, mục tiêu và phạm vi; thay ảnh cũ bằng biểu đồ raw vừa chụp từ web, ghi rõ Minh họa |
| 3 | 3 | Kiến trúc tổng thể; giữ sơ đồ, sửa số trang |
| 4 | 4 | Phần cứng và kết nối; giữ sơ đồ, sửa số trang |
| 5 | 6, gộp ý từ 5 và 7 | Vòng đời và một phiên đo: bốn bước, 1.500 cặp/100 Hz/30 gói; task giám sát/SOS độc lập, không deep sleep |
| 6 | 8 | Nghi ngã và SOS: chuỗi nhận diện, chờ hủy 6 giây, giữ 2 giây để hủy/tắt; giữ giới hạn thử nghiệm |
| 7 | 13, gộp ý từ 11 và 12 | Lưu phiên và gửi lại có ACK: LittleFS .tmp/CRC/.ready, MQTT/TLS, save trước ACK, xóa sau 30 ACK; timeout chi tiết trong notes |
| 8 | 10, gộp ý từ 9 | Cảnh báo và tắt từ web: lưu NVS/outbox, event theo revision, event_ack sau lưu; lệnh có hạn, chỉ confirmed khi ESP32 phản hồi |
| 9 | 15, gộp ý từ 16–18 | Dữ liệu gốc và phân tích: tái dựng đủ phiên/kiểm tra chất lượng, hai nhánh khảo sát/ước tính; BPM, SpO₂ thử nghiệm, trung vị nhiệt độ |
| 10 | 19 | Dashboard hiện tại: ảnh web vừa chạy, quy trình chọn nguồn/phiên, xem chỉ số, cảnh báo, xuất dữ liệu; giữ nhãn dữ liệu Minh họa |
| 11 | 20 | Kiểm thử và kiểm chứng toàn tuyến: 33 kiểm thử phần mềm đã đạt, đối chiếu ID qua Serial/Collector/MongoDB/web; phần cứng vẫn chưa xác minh đầy đủ |
| 12 | 21 | Kết luận và hướng phát triển; giữ nội dung chính, sửa số trang thành 12/12 |

Các trang 5, 7, 9, 11, 12, 16, 17, 18 bỏ tư cách trang riêng vì nội dung đã gộp. Trang 14 không giữ sơ đồ collection riêng: vai trò lưu gốc/cảnh báo nằm ở trang 3, 7, 8 và chi tiết lưu trữ chuyển notes.

## Bảo toàn nội dung

- Gói và phiên: 1.500 cặp, 100 Hz danh định, 30 × 50; chưa có số đo hiệu năng phần cứng.
- Ngã/SOS thử nghiệm, không khẳng định độ nhạy hoặc hiệu quả y tế.
- ACK dữ liệu/sự kiện khác xác nhận tắt báo động.
- Giữ dữ liệu gốc; không sử dụng Min–Max riêng hai kênh cho AC/DC.
- Không lấy kết quả mock, sóng tổng hợp hay screenshot nguồn Minh họa làm bằng chứng phép đo thật.

Nguồn: code commit `1fde7f0922181ff1e33b64a37bf2461ed1f48242`; `HealthRawDirect.ino`, `Wearable.h`, `WearableConfig.h`, `AlertJournal.h`, `collector.py`, `alerts.py`, `storage.py`, `frames.py`, `physiology.py`, `web.py`; kết quả kiểm thử đã chạy trong `report-work/update-2026-11-09/unit-tests.log` và `ui-tests.log`. `iot_lab/.env.example` có thay đổi người dùng, không sửa hoặc đưa giá trị riêng vào deck.

## Tài nguyên và các mô-đun

- Web đã chạy lại ở http://127.0.0.1:8501. Hai ảnh mới: `images/web-current-overview.png`, `images/web-current-raw.png`, lấy từ code hiện tại với nguồn Minh họa.
- Thêm ghi chú thuyết trình 2–5 câu/trang, chuyển các tham số dài sang notes. Thời lượng dự kiến khoảng 10–12 phút, cần căn giờ khi tập.
- Không thêm narration, auto-advance hoặc object animation. Giữ transition gốc và các thành phần native không sửa.
- Xuất file mới riêng, không ghi đè bản 21 trang và bản hai người.
- Không phát hiện điều hướng nội bộ cần giữ theo nội dung đọc; kiểm tra fail-closed của exporter trước khi xuất. Có 21 trang nguồn, kế hoạch sẽ có đúng 12 trang.
