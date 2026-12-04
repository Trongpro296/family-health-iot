# R03 — Bố cục và hành trình theo dõi gia đình

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R02](R02_HE_THONG_THIET_KE.md). Ước lượng: **4–6 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần bố cục và hành trình theo dõi gia đình từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Vẽ sitemap tám mục và route thành viên/lần theo dõi/phiên kết quả theo kiến trúc; dùng ID trong URL, không tên hoặc triệu chứng.
2. [x] Đặt thẻ thành viên ngay đầu tổng quan và dải Đang theo dõi trên các màn hình theo người; chọn mới phải dọn scope cũ.
3. [x] Phác hai nhánh: Đo định kỳ không cần bảng hỏi và Ghi nhận tình trạng theo schema cũ; tiếp tục được lần đang mở sau refresh.
4. [x] Phác màn hình đo tập trung, thẻ kết quả gọn, nhật ký sau đo, waveform thu gọn mặc định và mục kỹ thuật mở rộng.
5. [x] Phác lịch sử toàn thành viên: lọc ngày, 5 kết quả/trang, mở detail ở đầu, back giữ bộ lọc/trang; mẫu lịch nhắc, help, privacy cho operator/admin.

## Đầu ra phải có

docs/evidence/R03/ với wireframe 1440px/390px và ma trận điều hướng.

## Kiểm tra và điều kiện hoàn thành

Không bắt đo thường ngày qua 15 câu hô hấp; không phải cuộn hết lịch sử để xem số; đường quay lại và refresh có mô tả rõ.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R03/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi (`navigation-matrix.md`, `wireframes.md`, `wireframes-preview.html`).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ (`npm` chưa có ở R03; kiểm tra tĩnh CSP/44px đạt, đã xem trực quan desktop/390px, xem evidence/R03/visual-review.md).
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng (đã bổ sung minh chứng trình duyệt, `DONE`).

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
