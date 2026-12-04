# R04 — Khởi tạo React/Tailwind và môi trường demo riêng

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R03](R03_WIREFRAME_VA_DIEU_HUONG.md). Ước lượng: **5–7 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần khởi tạo react/tailwind và môi trường demo riêng từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [ ] Xác minh Node/npm và engines; tạo React JavaScript JSX + Vite trong frontend mà không ghi đè bộ tài liệu; ghi phiên bản đã chọn vào lockfile.
2. [ ] Cài Tailwind 4 + @tailwindcss/vite, Router, Query và công cụ lint/test; không chép lẫn cấu hình Tailwind 3 của Infinity.
3. [ ] Cấu hình dev 127.0.0.1:5175 strictPort, thêm backend fixture RAM 127.0.0.1:8601 chỉ demo; chặn login thật và mọi đường nối Atlas/broker trong fixture.
4. [ ] Tách tên cookie demo/dev khỏi antam_sid production; cookie không được phân biệt theo cổng. Kiểm tra việc mở dev không làm mất phiên ở 8600.
5. [ ] Proxy /api sang fixture 8601, changeOrigin; chỉ rewrite Origin của đúng frontend dev sang backend dev để giữ kiểm tra Host/Origin/CSRF, không mở wildcard CORS.
6. [ ] Tạo script dev/build/lint/test và hướng dẫn khởi động fixture; kiểm tra npm ci/build/lint, bootstrap/demo và trường hợp nguồn lạ bị từ chối.

## Đầu ra phải có

package.json/lockfile, vite.config.js, src/main.jsx, theme.css và công cụ dev RAM có test cookie/origin.

## Kiểm tra và điều kiện hoàn thành

React chạy với API minh họa; dữ liệu, cookie, collector và thiết bị thật ở 8600 không bị tác động. Chỉ thay nhỏ server nếu cần tham số cookie/fixture, có kiểm thử và mặc định production giữ nguyên.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R04/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] Đã kiểm tra trực quan theo evidence/R04/visual-review.md; giới hạn ghi rõ.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
