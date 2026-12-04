# UI-03 — Yêu cầu đo, tiến trình và đo lại

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D08–10. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D08–D10. **Phụ thuộc:** [UI-02](UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md) form cơ bản, [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md), [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md).

- [ ] 1. Kiểm tra thiết bị online/trạng thái đã biết, hiển thị last_seen và cảnh báo nếu stale; không suy từ MQTT broker rằng ESP32 sẵn sàng.
- [ ] 2. Nút bắt đầu gọi service tạo request với token chống lặp; không tự publish lệnh từ UI.
- [ ] 3. Hiển thị chờ thiết bị, chờ tay, đang thu, đang gửi, đang phân tích; dịch mã lỗi thành thông báo rõ ràng.
- [ ] 4. Khi bận, chỉ báo có lượt đang xử lý, không lộ thông tin người ngoài quyền.
- [ ] 5. Hủy gửi lệnh đúng request; chỉ báo đã hủy khi có xác nhận/trạng thái backend phù hợp. Timeout dùng “chưa xác minh”, không tự báo đã hủy.
- [ ] 6. Đóng/mở lại trình duyệt đọc trạng thái từ backend; không phụ thuộc biến session_state để giữ request.
- [ ] 7. Đo lại tạo request mới thuộc assessment cũ, giữ lượt lỗi; khi chưa kết thúc request cũ thì không cho tạo lượt mới.
- [ ] 8. Không cho người dùng gán “phiên mới nhất” bằng một nút không có kiểm chứng.

**Đầu ra:** luồng app–ESP32–kết quả hoạt động thật.

**Tiêu chí hoàn thành:** A/B dùng liên tiếp không trộn; refresh/double click không tạo lượt thứ hai; accepted/ACK không hiển thị là đã có kết quả.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../05_APP_VA_TRAI_NGHIEM.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026.
- Ngày hoàn thành thực tế: chưa đóng (REVIEW; chờ FW-01…05, cấu hình tài khoản/điểm đo thật và kiểm thử mạch thật).
- Commit / build / môi trường: nhánh `codex/home-assessment`, `health_portal` + `iot_lab` (flag `MEASUREMENT_CONTROL_ENABLED=false`).
- Đầu ra và đường dẫn bằng chứng: `iot_lab/{measurement_service.py,measurement_status.py,health_api.py}`, `health_portal/{server.py,demo_device.py,public/app.js}`, [minh-chung/UI-03/YEU_CAU_DO_VA_TIEN_TRINH_V1.md](../minh-chung/UI-03/YEU_CAU_DO_VA_TIEN_TRINH_V1.md).
- Kiểm tra đã chạy và kết quả: `health_portal/test_server.py` 11/11 PASS (gồm `test_ui03_probe_busy_cancel_remeasure_and_result_flow`); hồi quy `run_data06_regression.py` 217/217 PASS.
- Lỗi / phần bị chặn / bước tiếp theo: còn thiếu firmware `HOME_ASSESSMENT` (FW-01…05), cấu hình Atlas/HealthAuth thật, bật `MEASUREMENT_CONTROL_ENABLED=true` và kiểm tra trên trình duyệt/ESP32 thật.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
