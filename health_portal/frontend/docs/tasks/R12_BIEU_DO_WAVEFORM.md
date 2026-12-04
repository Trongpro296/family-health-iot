# R12 — Waveform mở khi cần và xu hướng theo ngày

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R11](R11_KET_QUA_VA_PHAN_TRANG.md). Ước lượng: **6–8 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần waveform mở khi cần và xu hướng theo ngày từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Chuyển SVG chart hiện có sang React; waveform mặc định thu gọn sau đo và trong chi tiết, chỉ fetch khi người dùng mở.
2. [x] Giữ IR/RED đã lọc và ADC gốc, hai nhiệt độ, chọn đoạn/toàn phiên, xem mẫu, x thời gian giây và đơn vị đúng.
3. [x] Tạo trend theo ngày từ family history: một chỉ số mỗi tab, timestamp UTC+7, không gộp nhiều thành viên hoặc các revision cùng request.
4. [x] Chỉ nối giá trị technical_valid, ngắt đường tại điểm thiếu chất lượng; không dùng median nhiệt chưa ổn định để vẽ đường đủ tin cậy.
5. [x] Cache waveform theo result/scope, hủy phản hồi cũ; raw hết hạn/lệch checksum có thông báo và retry, kết quả đã lưu vẫn còn.
6. [x] Benchmark 1500 điểm/kênh và lịch sử 500 kết quả; thử Recharts chỉ khi giữ dữ liệu/CSP/hiệu năng tương đương, không đổi thuật toán phân tích.

## Đầu ra phải có

WaveformPanel, SignalChart, TemperatureChart, TrendChart và test điểm thiếu/đổi phiên.

## Kiểm tra và điều kiện hoàn thành

Đóng chart không tải 30 raw batch thừa; mở vẫn đủ 4 chart; không nội suy hoặc ép số để làm đẹp đồ thị.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R12/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

Review trực quan ngày 03/12/2026: [minh chứng](../evidence/R12/visual-review.md).
