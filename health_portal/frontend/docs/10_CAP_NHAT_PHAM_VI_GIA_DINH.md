# Nguồn baseline và lịch sử thay đổi phạm vi

Ngày 02/12/2026 người dùng chọn theo dõi sức khỏe trong gia đình thay cho mô hình bác sĩ/điểm tiếp nhận, sau đó yêu cầu triển khai đầy đủ các đề xuất trên website hiện có.

Baseline HTML/JS đang chạy được mô tả tại [triển khai gia đình v1](../../../docs/THEO_DOI_GIA_DINH_DAY_DU_V1.md). Nguồn: health_portal/public/app.js, server.py, iot_lab/family_tracking.py và các schema questionnaire. Các API routine/reminder/journal/history/export/privacy đã tồn tại, React phải dùng lại.

## Kế hoạch v2 đã đồng bộ trực tiếp

- Phạm vi, thiết kế, kiến trúc, API và ma trận nghiệm thu là tài liệu hiện hành, không còn phải đọc một ngoại lệ để hiểu routine không cần bảng hỏi.
- R01–R18 giữ mã/đường dẫn cũ để không gãy liên kết; tiêu đề và bước làm đã được viết lại theo gia đình.
- Thêm R19 riêng cho lịch nhắc, R20 riêng cho giải thích/quyền/export/request xóa; làm trước R14–R18.
- Tám chặng và tổng 104–151 giờ được tính lại từ các nhiệm vụ; trạng thái React đều TODO.
- Dev cần fixture RAM và cookie riêng; production 8600 tiếp tục dùng bản HTML/JS gia đình tới nghiệm thu.

Tài liệu evidence/LAP_KE_HOACH_2026_12_02.md ghi đợt lập kế hoạch ban đầu được giữ nguyên như bằng chứng lịch sử. Nó không phải tracker hiện hành và không dùng để chứng minh React đã làm xong.
