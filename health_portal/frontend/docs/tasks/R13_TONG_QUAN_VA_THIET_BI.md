# R13 — Tổng quan gia đình và thiết bị

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R08](R08_HO_SO_NGUOI_DEN.md), [R10](R10_DIEU_PHOI_DO_ESP32.md), [R11](R11_KET_QUA_VA_PHAN_TRANG.md). Ước lượng: **3–5 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần tổng quan gia đình và thiết bị từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Đặt thẻ thành viên ngay đầu trang chủ, tên/năm sinh/mã/lần đo gần nhất và CTA chọn người để theo dõi.
2. [x] Dùng GET family cho danh sách có phạm vi; chỉ hiện số hồ sơ trong tập trả về, không dựng tổng toàn site hoặc tổng sức khỏe gia đình.
3. [x] Hiển thị đường tiếp tục lần theo dõi đã có, tránh buộc tạo mới sau refresh hoặc bỏ quên request đang hoạt động.
4. [x] Tạo DeviceList/Query với mode/clock/stale/busy và cờ điều khiển từ server; không suy ready từ MQTT connected.
5. [x] Đồng bộ các cache overview/profile sau đo hoàn tất hoặc sửa hồ sơ; kiểm tra tên dài/trùng tên, chưa có kết quả và lỗi mạng.

## Đầu ra phải có

features/overview/ và devices/; bản đồ nguồn dữ liệu từng thẻ.

## Kiểm tra và điều kiện hoàn thành

Thành viên được chọn trước thao tác đo; không bịa số, không lộ người khác khi device bận và không gọi broker trực tiếp.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R13/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

Review trực quan ngày 03/12/2026: [minh chứng](../evidence/R13/visual-review.md).
