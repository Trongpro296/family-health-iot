# Nhiệm vụ dữ liệu, backend và giao thức

Nội dung từng nhiệm vụ đã chuyển sang file riêng trong [thư mục công việc](cong-viec/README.md). Chỉnh sửa kế hoạch chi tiết tại file nhiệm vụ; file này giữ mục lục và điều kiện dùng chung để tránh hai bản chi tiết khác nhau.

## Danh sách nhiệm vụ

| Mã | Công việc | Lịch dự kiến |
|---|---|---|
| [DATA-01](cong-viec/DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md) | Chốt schema, giao thức và máy trạng thái | D02 |
| [DATA-02](cong-viec/DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md) | Tầng lưu hồ sơ và đánh giá | D03 |
| [DATA-03](cong-viec/DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md) | Điều phối yêu cầu, khóa thiết bị và outbox | D04–06 |
| [DATA-04](cong-viec/DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md) | Nhận status và gắn đúng phiên | D05–06 |
| [DATA-05](cong-viec/DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md) | Phân tích và lưu kết quả tái lập được | D07–12 |
| [DATA-06](cong-viec/DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md) | Quyền, audit, sửa gán và lưu giữ | D08–14 |

## Bối cảnh chung

Thiết kế dưới đây là hợp đồng dự kiến v1 cần chốt ở [DATA-01](cong-viec/DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md). Tiếp tục dùng collector nền; không đặt retry, khóa thiết bị hoặc phân tích duy nhất trong vòng render Streamlit.

Cập nhật 30/11/2026: đã có [hợp đồng DATA-01 v1](minh-chung/DATA-01/HOP_DONG_V1.md) và schema/kiểm thử tham chiếu. Đây là nguồn triển khai cho DATA-02…06/FW-01…05; chưa nối giao thức mới vào hệ thống đang chạy. Đặc biệt ACK saved khác finalized và lease hết hạn chỉ yêu cầu đối soát, không tự unlock.

DATA-02 đã có [repository hồ sơ/lượt đánh giá và dữ liệu giả trên Atlas test](minh-chung/DATA-02/TANG_LUU_HO_SO_VA_DANH_GIA.md), CAS/transaction và kiểm tra site/role. Chưa thêm form/login mới hoặc thay DB đo thật. DATA-03 tiếp tục điều phối request/lease/outbox.

DATA-03 đã có [request/lease/outbox và worker opt-in](minh-chung/DATA-03/DIEU_PHOI_YEU_CAU_V1.md), kiểm thử Atlas với MQTT giả. Cờ control vẫn false; query snapshot chưa thay cho nhận request status, metadata ACK và session assignment của DATA-04.

DATA-04 đã bổ sung [status inbox, assignment và metadata ACK bền vững](minh-chung/DATA-04/STATUS_VA_GAN_PHIEN_V1.md), đối soát raw/status hai thứ tự, kiểm hash 1500 cặp và chống gán nhầm người. 146 test toàn suite và 5 nhóm Atlas test PASS; control vẫn false. Complete đủ dữ liệu chờ DATA-05 lưu kết quả trước finalized=true; chưa tích hợp manifest trên ESP32 hoặc UI mới.

DATA-05 (01/12/2026) đã có [worker phân tích, kết quả bất biến có revision và final ACK cùng transaction](minh-chung/DATA-05/KET_QUA_CO_PHIEN_BAN_V1.md). Kiểm profile strict của bộ dò v2, provenance/input digest, quyền đọc theo site, explicit reanalysis admin, snapshot sau TTL; 22 unit và 5 nhóm Atlas test PASS. Control vẫn false, chưa gán người cho raw legacy hoặc chạy giao thức mới trên mạch thật; UI hồ sơ/snapshot và DATA-06 còn chờ.

DATA-06 (01/12/2026) đã có [Auth/API, sửa gán có audit, export escape và purge/retention có trạng thái](minh-chung/DATA-06/QUYEN_VA_VONG_DOI_V1.md), tách app/service/schema credential bằng cấu hình và ma trận. 7 nhóm Atlas test PASS trên dữ liệu giả, gồm time-series thật và lỗi giữa purge/retry; không đổi `.env` hoặc purge DB đo thật. Cả control và lifecycle flags vẫn false; UI-01/05 và provision role/account Atlas production còn cần tích hợp, nên REVIEW thay vì DONE.
