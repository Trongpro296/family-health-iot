# R16 — Kiểm thử đủ luồng gia đình và hồi quy

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **REVIEW**.
Phụ thuộc: [R07](R07_DANG_NHAP_VA_PHAN_QUYEN.md), [R08](R08_HO_SO_NGUOI_DEN.md), [R09](R09_LUOT_VA_BANG_HOI.md), [R10](R10_DIEU_PHOI_DO_ESP32.md), [R11](R11_KET_QUA_VA_PHAN_TRANG.md), [R12](R12_BIEU_DO_WAVEFORM.md), [R13](R13_TONG_QUAN_VA_THIET_BI.md), [R14](R14_RESPONSIVE_VA_TRUY_CAP.md), [R15](R15_HIEU_NANG_VA_TRANG_THAI.md), [R19](R19_LICH_NHAC_THEO_THANH_VIEN.md), [R20](R20_GIAI_THICH_VA_QUAN_LY_DU_LIEU.md). Ước lượng: **10–14 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần kiểm thử đủ luồng gia đình và hồi quy từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Vitest/Testing Library kiểm tra hành vi thực: scope A/B, hai schema, idempotency, journal version, reminder clock/snooze, date/page và chart gap/lazy. 83/83 PASS; thêm test ranh giới fixture và ngữ cảnh job sau F5.
2. [x] Browser E2E trên fixture RAM/cookie dev riêng: chọn member → routine trống → probe/START mô phỏng → complete → journal → history/detail/back. Đã hoàn tất IAB, bảy phiên phân trang 5/2 và from/to/page giữ đúng sau detail/back.
3. [x] Thử nhánh tình trạng cũ, 401/403/409/offline, query cũ/busy/cancel chưa ACK, refresh đang đo và logout/back; không chạy E2E tự động trên site thật. IAB hoàn tất intake/403/409/offline/revoked/acquiring/uploading/cancel; query correlation thêm component/API.
4. [x] Thử export đúng member/cross-site/CSRF, operator gửi request nhưng không phê duyệt, admin phê duyệt pending, lifecycle tắt không báo đã xóa; purge test chỉ ở RAM. HTTP E2E 13/13; IAB operator/admin/pending PASS; đường dẫn tệp tải chưa kiểm chứng do công cụ gián đoạn, payload có test riêng.
5. [x] Chạy portal/regression hiện có sau thay đổi tích hợp; ghi output thật thay vì sao chép mốc 236/16 của bản HTML. Portal 24/24, DATA-06 236/236.
6. [ ] Kiểm chứng một lượt HOME thật sau khi cấu hình riêng chế độ nghiệm thu và không có request khác; không sửa ngưỡng/firmware để làm đẹp kết quả. **REVIEW — người dùng đã chọn hoãn, không tự tiếp tục hoặc tính PASS.**

## Đầu ra phải có

tests unit/component/E2E; docs/evidence/R16/ báo cáo tự động, browser và phần cứng tách riêng.

## Kiểm tra và điều kiện hoàn thành

Đủ ma trận docs/07, không lẫn người/đo trùng/mất lịch sử; nếu chưa thử phần cứng giữ phần đó REVIEW.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R16/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

## Kết quả 03/12/2026

[Evidence](../evidence/R16/README.md) · [ma trận](../evidence/R16/coverage.md) · [hoàn tất IAB](../evidence/R16/iab-review.md) · [HOME](../evidence/R16/hardware.md). **Phần mềm đã hoàn tất:** React 83/83, HTTP E2E 13/13, portal 24/24, DATA-06 236/236, lint/build PASS. Sửa cache sau approve/job F5, fixture import isolation, simulator manifest/upload. IAB đã chạy các ca còn thiếu. **R16 giữ REVIEW cho HOME thật đã hoãn**, chưa START hay nghiệm thu ACK/latency thật. Zoom 200% vẫn là mốc riêng R14, không giả viewport thành native zoom. Cặp HOME tạm đã dừng, không khởi động collector.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.

## Đầu vào R15

[Performance R15](../evidence/R15/performance.md): kiểm tra thêm mạng thật/cold load, Atlas/API/login thật và upload/ACK ESP32; không suy từ loopback. Bao gồm hồi quy journal dirty + version conflict, route chunk failure và idle TTL. R14 vẫn còn mốc zoom trình duyệt thật 200%.
