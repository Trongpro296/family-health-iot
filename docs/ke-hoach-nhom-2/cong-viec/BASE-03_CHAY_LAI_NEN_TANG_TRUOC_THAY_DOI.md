# BASE-03 — Chạy lại nền tảng trước thay đổi

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D01–02. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D01–D02. **Phụ thuộc:** [BASE-01](BASE-01_CHOT_MOC_KE_THUA_VA_MOI_TRUONG.md); cần mạch dùng được.

- [x] 1. Đọc hướng dẫn firmware hiện tại; không làm theo mô tả deep sleep cũ khi code đã là wearable.
- [x] 2. Chạy một collector và một web, kiểm tra đúng database và broker thử.
- [ ] 3. Thu một phiên thật; đối chiếu `device_id/session_id` ở Serial, collector, raw và dashboard.
- [x] 4. Ghi số gói duy nhất, số cặp mẫu, trạng thái đủ phiên, chất lượng và thời gian nhận.
- [ ] 5. Thử một lỗi tiếp xúc và một lần ngắt mạng sau khi có raw bền vững; ghi phản ứng thực tế.
- [x] 6. Chạy các test baseline phù hợp trong môi trường riêng; ghi pass/fail/skip, không chỉ ghi số tổng.

**Đầu ra:** log baseline, ảnh mạch, ảnh app, kết quả test; danh sách lỗi nền tảng.

**Hoàn thành khi:** có ít nhất một phiên thật đủ 30 gói/1.500 cặp theo cấu hình hiện tại và giải thích được việc đạt/không đạt chất lượng. Đủ raw không bắt buộc phải sinh SpO₂.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../03_NEN_TANG_PHAN_CUNG_FIRMWARE.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 29/11/2026. DOING: bắt đầu phần vận hành độc lập; BASE-01 còn chờ mốc giữa kỳ và cấu hình flash thực tế.
- Ngày hoàn thành thực tế: chưa ghi nhận.
- Commit / build / môi trường: codex/home-assessment; Python 3.13.7/.venv-home; firmware nền trên HEAD 25787c0; chưa upload trong lần này.
- Đầu ra và đường dẫn bằng chứng: [collector và app sẵn sàng](../minh-chung/BASE-01/COLLECTOR_VA_APP_SAN_SANG.md).
- Kiểm tra đã chạy và kết quả: MQTT TLS/auth/raw subscription PASS; Atlas kết nối, preflight DB mới sạch; một collector chạy; Streamlit health HTTP 200. Có 20 test nền đạt ở bước chuẩn bị môi trường, chưa thay thử mạch.
- Lỗi / phần bị chặn / bước tiếp theo: [phiên raw đầu đã đủ 30 gói/1.500 mẫu](../minh-chung/BASE-03/KET_QUA_PHIEN_DAU.md), nhưng PPG tuần hoàn yếu nên chưa có BPM/SpO2 đủ chất lượng. Chờ đối chiếu trên app, đo lại và thử tiếp xúc/offline; BASE-03 vẫn DOING.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
