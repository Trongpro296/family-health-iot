# Nhật ký thay đổi

## 04/12/2026 — Làm gọn toàn bộ trải nghiệm gia đình

- Release 055cbca68987185a: tổng quan gọn, chữ lớn hơn, không giờ nhắc giả/nút kết quả rỗng, kết quả rộng và lịch sử lượt thu gọn. Bớt đoạn giải thích; thuật ngữ kỹ thuật vào chi tiết.
- Thêm heartbeat collector và trạng thái website/MQTT/ESP32 được xác thực; khóa OS ngăn collector chạy trùng. Không tạo QUERY/START từ poll giao diện.
- Củng cố chốt yêu cầu đo đã commit trước cập nhật giao diện; không tạo lệnh thứ hai do double-click.
- 87/87 React, 13/13 HTTP E2E RAM, 40 portal PASS + 1 SKIP, 9/9 collector/profile; IAB desktop/390px và QUERY thiết bị thật đạt. [Minh chứng](docs/evidence/USABILITY_2026_12_04/README.md).

## 03/12/2026 — R18, bàn giao React gia đình

- Hoàn tất tám module gia đình theo INFINITY v3 / Roboto Slab; cùng API Python, cookie/CSRF và assignment hiện hành. Giữ HTML gia đình làm rollback, không quay Signal Lab.
- `run.bat` mở React có snapshot/idle guard; `run_react.bat` tương đương, `run_legacy.bat` rollback. CLI mặc định legacy để tương thích. Không tự bật collector, measurement control hoặc lifecycle.
- Release R18 `dc2acf2fb62d6238`, 18 asset. Login dùng hướng dẫn dễ hiểu; bỏ nhãn R20 và nút Component mẫu trên production (dev vẫn có).
- Thêm hướng dẫn người dùng, cập nhật vận hành/README/tracker và backlog. Kiểm tra tám mục/hai nhánh trên build Python/RAM; JSON tải về được parse và đối chiếu scope. Lint/build PASS, React 83/83, HTTP API RAM 13/13, portal/static 37 PASS + 1 SKIP Windows.
- Phần mềm và tài liệu hoàn tất, R18 REVIEW cho đăng nhập/HOME thật và zoom 200% thật còn mở. Không tuyên bố độ chính xác y tế từ dữ liệu minh họa. [Minh chứng](docs/evidence/R18/README.md).

## 02/12/2026 — Bộ kế hoạch ban đầu

- Tạo thư mục frontend riêng, tài liệu tham khảo INIFINITY và hướng thiết kế An Tâm.
- Lập 18 nhiệm vụ riêng, 8 bước, lịch sơ bộ và tiêu chí nghiệm thu/rollback.
- Chưa tạo/cài ứng dụng React hoặc thay giao diện đang chạy.

## 02/12/2026 — Kế hoạch v2 theo dõi gia đình

- Viết lại phạm vi/kiến trúc/API/thiết kế/nghiệm thu theo website gia đình vừa triển khai.
- Cập nhật trực tiếp R01–R18, thêm R19 lịch nhắc và R20 giải thích/quản lý dữ liệu; vẫn mỗi nhiệm vụ một file, không chia người.
- Tám chặng tính lại 104–151 giờ; R19/R20 được thực hiện trước phần hoàn thiện/kiểm thử.
- Dev fixture RAM/cookie riêng, routine không bảng hỏi, kết quả gọn/chart lazy, journal/history ngày, reminder và privacy là yêu cầu parity.
- Chỉ sửa tài liệu; chưa cài React, chưa chạy kiểm thử React hoặc thay website/backend/DB/firmware đang hoạt động trong lượt cập nhật kế hoạch.
