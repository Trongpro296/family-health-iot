# R15 — Hiệu năng, cache và thời hạn phiên

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R10](R10_DIEU_PHOI_DO_ESP32.md), [R12](R12_BIEU_DO_WAVEFORM.md), [R13](R13_TONG_QUAN_VA_THIET_BI.md), [R19](R19_LICH_NHAC_THEO_THANH_VIEN.md), [R20](R20_GIAI_THICH_VA_QUAN_LY_DU_LIEU.md). Ước lượng: **4–6 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần hiệu năng, cache và thời hạn phiên từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] So sánh baseline R01 trên cùng fixture/mạng, đo tối thiểu 3 lượt; phân biệt render/API/login/DB/ACK.
2. [x] Dedupe query, chỉ poll active request, waveform lazy/cache; trend không tải toàn bộ raw để vẽ ngày.
3. [x] Timer lịch nhắc kiểm tra ở client, không gọi auth.resolve/query liên tục làm phiên idle không hết hạn; dùng server_time offset.
4. [x] Giữ form khi lỗi mạng và operation_id khi chưa rõ commit; refetch nền không làm mất textarea hoặc focus.
5. [x] Tách bundle/memo chart khi đo cho thấy cần; API/DB chậm ghi nhiệm vụ riêng, không đổi collector chỉ để chứng minh React nhanh.

## Đầu ra phải có

docs/evidence/R15/performance.md với before/after, số request và giới hạn.

## Kiểm tra và điều kiện hoàn thành

Không có POST từ effect, không request tăng vô hạn khi mở chart; chứng minh idle timeout vẫn hoạt động và form không mất.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R15/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

## Đầu vào sau R20

Build R20 có JS 510.05kB (gzip 151.44kB), cảnh báo Vite chunk >500kB. Cần xem xét tách trang Help/Privacy và các feature theo route; không tăng chunkSizeWarningLimit chỉ để ẩn cảnh báo.

Đầu vào sau R14: JS 512.71kB (gzip 152.30kB), cảnh báo >500kB vẫn còn; R14 REVIEW riêng cho kiểm tra zoom thật, không phải lỗi hiệu năng đã được xử lý.

## Kết quả 03/12/2026

[Minh chứng](../evidence/R15/README.md) · [Performance trước/sau](../evidence/R15/performance.md). 77/77 test React, 24/24 portal; lint/build PASS. Entry JS giảm 27,3%, không còn cảnh báo >500kB; memo/Intl, query cache, passive idle và giữ journal draft đã kiểm chứng. Timing HTTP/UI không cho thấy cải thiện latency ổn định; Atlas/ACK thật để R16/R18. R14 giữ REVIEW riêng cho zoom thật.
