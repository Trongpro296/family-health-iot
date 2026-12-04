# R14 — Responsive và truy cập cho gia đình

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **REVIEW**.
Phụ thuộc: [R06](R06_KHUNG_TRANG_VA_COMPONENT.md), [R09](R09_LUOT_VA_BANG_HOI.md), [R12](R12_BIEU_DO_WAVEFORM.md), [R13](R13_TONG_QUAN_VA_THIET_BI.md), [R19](R19_LICH_NHAC_THEO_THANH_VIEN.md), [R20](R20_GIAI_THICH_VA_QUAN_LY_DU_LIEU.md). Ước lượng: **5–7 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần responsive và truy cập cho gia đình từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [ ] Kiểm tra 390×844, 768×1024, 1440×900 và zoom 200%; dùng cả tên dài/ID dài/8 mục menu.
2. [x] Bố cục thẻ thành viên, kết quả, lịch nhắc, privacy và chart đều stack đúng trên mobile; không cắt logout hoặc ẩn scrollbar.
3. [x] Kiểm tra Tab/Escape/focus dialog, keyboard ngày/giờ, label/error, aria-current/aria-live và target 44px.
4. [x] Không dùng màu đơn độc để nói chất lượng, nhắc bỏ lịch không gây lo lắng; giảm motion và không đọc lại toàn bộ phase mỗi lần poll.
5. [x] Chụp ảnh minh họa từng màn hình/viewport và sửa overflow/che nút/đọc khó trước chốt.

## Đầu ra phải có

docs/evidence/R14/ visual matrix và checklist accessibility.

## Kiểm tra và điều kiện hoàn thành

Không tràn ngang, điều hướng được bằng bàn phím; thẻ số thiếu và cảnh báo nhiệt đọc rõ.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R14/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

## Triển khai 03/12/2026

[Minh chứng R14](../evidence/R14/README.md): 32 tổ hợp viewport đạt reflow và vùng bấm, 71/71 test, lint/build PASS. Mục 1 còn zoom 200% thật: Ctrl+plus trên IAB không đổi viewport/DPR; 720×450 đã đạt nhưng không coi là native zoom. Giữ REVIEW cho mốc này; không chặn triển khai hiệu năng R15.
