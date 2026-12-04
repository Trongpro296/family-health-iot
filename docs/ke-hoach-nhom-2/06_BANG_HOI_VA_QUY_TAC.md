# Nhiệm vụ bảng hỏi và quy tắc có giải thích

Nội dung từng nhiệm vụ đã chuyển sang file riêng trong [thư mục công việc](cong-viec/README.md). Chỉnh sửa kế hoạch chi tiết tại file nhiệm vụ; file này giữ mục lục và điều kiện dùng chung để tránh hai bản chi tiết khác nhau.

## Danh sách nhiệm vụ

| Mã | Công việc | Lịch dự kiến |
|---|---|---|
| [RULE-01](cong-viec/RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md) | Chốt bảng hỏi, nguồn và phạm vi | D02–11 |
| [RULE-02](cong-viec/RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md) | Engine quy tắc có phiên bản và lý do | D12 |
| [RULE-03](cong-viec/RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md) | Tích hợp sàng lọc trước đo và giới hạn sản phẩm | D12–14 |

## Bối cảnh chung

Đây là kế hoạch xây dựng phần mềm và quy trình rà soát, **không chứa bảng phân loại y khoa đã xác nhận**. Không thêm ngưỡng y khoa trong lúc lập kế hoạch. Nguồn dưới đây kế thừa từ đề xuất và phải được đọc, kiểm tra phiên bản/phạm vi khi triển khai [RULE-01](cong-viec/RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md).

## Mẫu lưu quyết định quy tắc

| Trường | Nội dung cần điền khi triển khai |
|---|---|
| Rule ID / version | Mã ổn định và phiên bản |
| Nguồn / ngày truy cập | Đường dẫn trực tiếp, phần nội dung dùng |
| Đối tượng / loại trừ | Phạm vi áp dụng chính xác |
| Điều kiện | Dữ liệu và toán tử được phép |
| Thiếu/unknown | Dữ liệu thiếu dẫn tới nhánh nào |
| Kết quả / lý do | Mã kết quả và giải thích |
| Review status | Draft, reviewed hoặc demo_only |
| Minh chứng | Ca kiểm thử và bản rà soát |

## Nguồn cần rà soát ở thời điểm triển khai

- [NICE NG237 — Recommendations](https://www.nice.org.uk/guidance/ng237/chapter/Recommendations): chỉ xem xét trong phạm vi hướng dẫn phù hợp, không áp cho mọi bệnh.
- [FDA — Pulse Oximeters](https://www.fda.gov/medical-devices/products-and-medical-procedures/pulse-oximeters): giới hạn phép đo.
- [Phân tích hiện tại](../../iot_lab/ANALYSIS.md) và [khảo sát thuật toán](../THUAT_TOAN_BPM_SPO2_VA_NGUONG_THAM_KHAO.md): hiểu cổng kỹ thuật và trạng thái chưa hiệu chuẩn của dự án.

Test phần mềm chứng minh chương trình thực hiện quy tắc đã viết; không chứng minh quy tắc đúng y khoa hoặc cảm biến chính xác trên người.
