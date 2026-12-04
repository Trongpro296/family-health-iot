# R02 — Thiết kế React/Tailwind cho gia đình

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R01](R01_KIEM_KE_VA_BASELINE.md). Ước lượng: **4–6 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần thiết kế react/tailwind cho gia đình từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Đọc DESIGN.md và phân tích INIFINITY: lấy tổ chức component, card/pagination/admin shell; giữ nhận diện An Tâm.
2. [x] Định nghĩa token Tailwind: nền sáng, thẻ trắng/xanh nhạt, chữ hệ thống, spacing/radius/shadow/focus và màu phân nhóm chỉ số.
3. [x] Làm mẫu MemberCard có tên, thông tin sinh, lần đo gần nhất và lựa chọn; tên trùng phải phân biệt được bằng mã hồ sơ.
4. [x] Làm mẫu MetricCard gồm số hợp lệ, dấu —, nhiệt trung vị chưa ổn định, trạng thái lỗi và thông báo không có kết quả.
5. [x] Rà soát tương phản, vùng bấm 44px, tiếng Việt dài; không thêm màu xanh báo khỏe mạnh hoặc logo/asset thương mại của Infinity *(đã kiểm toán 24/24 cặp WCAG, kiểm tra tĩnh CSP/HTML/CSS `390px`; đã xem ảnh render 1440px/390px và đo lại vùng bấm sau sửa min-width 44px)*.

## Đầu ra phải có

DESIGN.md được chốt; mẫu token và component gia đình có thể xem.

## Kiểm tra và điều kiện hoàn thành

Có mẫu trước khi dựng toàn trang, đọc được ở 390px; font/asset phù hợp CSP, dữ liệu giả có nhãn.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R02/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi (`DESIGN.md`, `docs/evidence/R02/tokens-v4.css`, `components.md`, `preview.html`, `preview.css`).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ (`npm` chưa có ở R02; đã kiểm tra trực quan `preview.html`; xem evidence/R02/visual-review.md).
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng (đã kiểm tra mẫu trực quan, R02 `DONE`).

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
