# R01 — Kiểm kê baseline gia đình đang chạy

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: Không. Ước lượng: **4–6 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần kiểm kê baseline gia đình đang chạy từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Đọc public/app.js, server.py, family_tracking.py, hai schema questionnaire và minh chứng gia đình v1; lập bản đồ hành vi hiện có.
2. [x] Đi đủ tám mục bằng demo RAM, mở hai cách theo dõi, đo tập trung, kết quả/đồ thị, lịch sử, lịch nhắc, giải thích và quyền; xem [minh chứng](../evidence/R01/visual-review.md).
3. [x] Lập ma trận màn hình → endpoint → dữ liệu → quyền → trạng thái lỗi; nhận diện phần có thật và phần chỉ là kế hoạch React.
4. [x] Ghi 26 ảnh desktop/390px, 24 số đo chiều rộng DOM, giữ ba lượt HTTP/API và bổ sung ba lượt reload đến nút hiển thị. Không có số FCP/LCP; phương pháp và giới hạn được ghi riêng.
5. [x] Chạy lại kiểm thử phù hợp; ghi kết quả mới thay vì lấy 236/16 ca từ báo cáo cũ làm kết quả React.

## Đầu ra phải có

docs/evidence/R01/baseline.md; ma trận parity, ảnh và số đo đầu vào.

## Kiểm tra và điều kiện hoàn thành

Đủ cả tám nhóm chức năng gia đình và luồng hô hấp cũ; mốc hoàn thành bản HTML/JS không biến nhiệm vụ React thành DONE.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R01/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi (`docs/evidence/R01/baseline.md`, `README.md`).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] Đã bổ sung kiểm tra trình duyệt tích hợp ngày 03/12/2026 để chốt R01; không nghiệm thu React/phần cứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
