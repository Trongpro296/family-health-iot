# Lịch triển khai React gia đình v2

Ước lượng công sức, chưa có deadline/ngày bắt đầu. Một buổi khoảng 3–4 giờ; không phân công thành viên. Chỉ chuyển chặng khi đủ đầu ra.

| Chặng | Nhiệm vụ theo thứ tự | Công sức | Mốc kết thúc |
|---|---|---|---|
| [01. Khảo sát và thiết kế gia đình](steps/BUOC_01_KHAO_SAT_VA_THIET_KE.md) | R01 → R02 → R03 | 12–18 giờ | Baseline tám nhóm chức năng, token và wireframe desktop/mobile được rà soát |
| [02. Dựng nền React và fixture riêng](steps/BUOC_02_DUNG_NEN_REACT.md) | R04 → R05 → R06 | 16–22 giờ | React/demo RAM, API wrapper, cookie dev riêng và shell tám mục đạt kiểm tra |
| [03. Đăng nhập và thành viên gia đình](steps/BUOC_03_DANG_NHAP_VA_HO_SO.md) | R07 → R08 | 9–13 giờ | Login/demo, thẻ thành viên và chọn đúng người không bị race |
| [04. Hai cách theo dõi và đo tập trung](steps/BUOC_04_TIEP_NHAN_VA_BANG_HOI.md) | R09 → R10 | 14–21 giờ | Routine trống ghi chú, intake cũ, đo mô phỏng/probe/cancel/refresh đúng |
| [05. Kết quả, nhật ký và biểu đồ](steps/BUOC_05_DIEU_KHIEN_VA_TIEN_TRINH_DO.md) | R11 → R12 → R13 | 16–23 giờ | Kết quả gọn, journal, history toàn thành viên, 5 phiên, date/trend và waveform lazy |
| [06. Lịch nhắc và quản lý dữ liệu](steps/BUOC_06_KET_QUA_VA_BIEU_DO.md) | R19 → R20 | 10–15 giờ | Nhắc UTC+7/hoãn/tắt, help, export, request xóa/admin status có kiểm thử |
| [07. Hoàn thiện và kiểm thử toàn luồng](steps/BUOC_07_HOAN_THIEN_VA_KIEM_THU.md) | R14 → R15 → R16 | 19–27 giờ | Visual/performance/E2E, hồi quy và mốc phần cứng có bằng chứng |
| [08. Chuyển đổi và bàn giao](steps/BUOC_08_CHUYEN_DOI_VA_BAN_GIAO.md) | R17 → R18 | 8–12 giờ | Build tại 8600, route sâu, hướng dẫn và rollback được kiểm chứng |

Tổng sơ bộ **104–151 giờ**, khoảng **26–51 buổi** tùy buổi 3–4 giờ và mức sửa lại. Không phải cam kết thời hạn; chưa gồm chờ duyệt, lỗi hạ tầng/thiết bị hoặc mở rộng. Chốt lại sau R03 và R10.

Thứ tự toàn bộ: R01 → R02 → R03 → R04 → R05 → R06 → R07 → R08 → R09 → R10 → R11 → R12 → R13 → R19 → R20 → R14 → R15 → R16 → R17 → R18.

Các API routine/journal/reminder/history/privacy đã có ở Python; kế hoạch là chuyển đầy đủ sang React, không làm lại backend nghiệp vụ. Chặng 2 có fixture dev riêng và chặng 8 có static build integration; mọi thay đổi production phải giữ kiểm thử.
