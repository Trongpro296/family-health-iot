# DOC-03 — Kịch bản demo và quay minh chứng

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D09–19. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P1. **Lịch:** chuẩn bị D09, quay nháp D18, chốt D19. **Phụ thuộc:** M3, [QA-02](QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md), [QA-03](QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md), [QA-04](QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md), [QA-05](QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md) cơ bản đạt.

### Chuẩn bị

- Hai hồ sơ giả A/B, nguồn dữ liệu đo thật phân biệt dữ liệu mô phỏng.
- Mạch có nguồn, app trên máy/điện thoại, collector và database thử.
- Có màn hình/log rút gọn để đối chiếu request/session mà không lộ secret.
- Dữ liệu replay cũ chuẩn bị có kiểm soát; không dựa vào thao tác SQL/Mongo ngầm để làm như tính năng đã chạy.
- Nếu mạng không ổn định, giữ bản quay đo thật trước đó có phiên bản/ngày rõ ràng; bản quay không thay nghiệm thu trực tiếp khi được yêu cầu.

### Kịch bản chính dự kiến 8–12 phút

| Bước | Thao tác | Minh chứng cần thấy |
|---|---|---|
| 1 | Giới thiệu nền chung và phần mới | Sơ đồ trước/sau, thiết bị thật |
| 2 | Tạo/chọn A, khai triệu chứng | Patient/assessment được cố định |
| 3 | Yêu cầu đo, minh họa tín hiệu kém bằng cách thông thường/an toàn | Không công bố số giả; có hướng dẫn đo lại |
| 4 | Đo lại đủ điều kiện | Request mới, session riêng, kết quả có chất lượng |
| 5 | Xem lịch sử và phiếu | Lượt lỗi vẫn còn; thông tin/version khớp |
| 6 | B đo cùng thiết bị | Lịch sử không trộn với A |
| 7 | Phát lại phiên cũ đã chuẩn bị | Không gán cho B và không tạo kết quả trùng |
| 8 | Ca bảng hỏi cần chú ý bằng dữ liệu mô phỏng | Có nhãn demo; thông báo trước đo, không dùng để chứng minh y khoa |

Quay riêng ca hai trình duyệt tranh thiết bị và reset/offline nếu quá dài cho demo chính. Có phụ đề trạng thái/ID; không cắt dựng làm mất phần lỗi quan trọng hoặc trộn dữ liệu giả thành đo thật.

**Đầu ra:** video chính, clip lỗi/phục hồi, ảnh UI/mạch và nhật ký phiên demo.

**Hoàn thành khi:** tái hiện được kịch bản, phân biệt dữ liệu thật/giả và không lộ thông tin kết nối.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../08_BAO_CAO_DEMO_VA_BAN_GIAO.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: chưa ghi nhận.
- Ngày hoàn thành thực tế: chưa ghi nhận.
- Commit / build / môi trường: chưa ghi nhận.
- Đầu ra và đường dẫn bằng chứng: chưa ghi nhận.
- Kiểm tra đã chạy và kết quả: chưa ghi nhận.
- Lỗi / phần bị chặn / bước tiếp theo: chưa ghi nhận.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
