# Kế hoạch kiểm thử và minh chứng nghiệm thu

Nội dung từng nhiệm vụ đã chuyển sang file riêng trong [thư mục công việc](cong-viec/README.md). Chỉnh sửa kế hoạch chi tiết tại file nhiệm vụ; file này giữ mục lục và điều kiện dùng chung để tránh hai bản chi tiết khác nhau.

## Danh sách nhiệm vụ

| Mã | Công việc | Lịch dự kiến |
|---|---|---|
| [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md) | Hồi quy nền tảng và hợp đồng phần mềm | D02–19 |
| [QA-02](cong-viec/QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md) | Định danh, đồng thời và luồng A/B | D09–17 |
| [QA-03](cong-viec/QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md) | Offline, reset và lỗi lưu trữ | D06–16 |
| [QA-04](cong-viec/QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md) | Quy tắc, thiếu dữ liệu và kết quả | D14–15 |
| [QA-05](cong-viec/QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md) | Quyền, vòng đời dữ liệu và app | D14–17 |
| [QA-06](cong-viec/QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md) | Thử nguyên mẫu, số liệu và nghiệm thu cuối | D16–19 |

## Bối cảnh chung

Tất cả ca bên dưới có trạng thái ban đầu **NOT_RUN**. Tài liệu kết quả cũ chỉ là baseline tham khảo, không thay kết quả chạy trên nhánh nhóm 2.

## 1. Môi trường và cách ghi kết quả

- Unit: dữ liệu giả, database giả/tạm; kiểm tra tính nguyên tử cần thêm integration trên MongoDB thử thật.
- MQTT integration: broker thử, collector sản phẩm, client mô phỏng và DB thử. Không suy từ mock rằng ACL/TLS thật đã đạt.
- Firmware: compile cả hai cấu hình; native test cho policy; thử ESP32 thật cho nguồn, timing, flash, reset, LED và cảm biến.
- UI: AppTest cho form/trạng thái; trình duyệt thật cho điện thoại, luồng đo, tải phiếu và in.
- Dữ liệu mô phỏng và đo thật được gắn nhãn riêng. Không gây tình trạng nguy hiểm để tạo dữ liệu.

Thư mục bằng chứng dự kiến: `docs/ke-hoach-nhom-2/minh-chung/`. Chỉ tạo khi có kết quả. Log lớn/dữ liệu nhạy cảm để ngoài Git theo chính sách; tài liệu chỉ trỏ bản đã khử thông tin.

Mỗi lần chạy ghi: case ID, ngày UTC+7, commit, firmware build/board, dependency, loại môi trường, device/request/session giả hoặc được phép, bước thử, expected, actual, PASS/FAIL/SKIP/NOT_RUN, đường dẫn log/ảnh/video, bug ID. SKIP/NOT_RUN không được tính là đạt.

## 2. Phân loại lỗi và điều kiện bàn giao

| Mức | Ví dụ | Cách xử lý |
|---|---|---|
| Chặn | Gán sai người, mất liên kết, đọc ngoài quyền, giả kết quả, không đo được | Sửa trước M4 |
| Cao | Reset không phục hồi/nhận diện lỗi, request lặp tạo lượt mới, lỗi phiếu sai dữ liệu | Sửa và test lại trước M4 |
| Vừa | Trạng thái khó hiểu, lỗi hiển thị khi có đường xử lý thay thế rõ | Ghi tác động, quyết định và kế hoạch |
| Thấp | Căn lề, màu, câu chữ không ảnh hưởng hiểu/kết quả | Sửa nếu đủ thời gian |

- M4 yêu cầu [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md), [QA-02](cong-viec/QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md), [QA-03](cong-viec/QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md), [QA-04](cong-viec/QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md), [QA-05](cong-viec/QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md), [QA-06](cong-viec/QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md) hoàn tất và không còn lỗi Chặn/Cao.
- Các kết quả y khoa chưa được rà soát không được bật dùng thật; bản demo có nhãn và giới hạn rõ vẫn có thể nghiệm thu phần kỹ thuật.
- Không viết “đã kiểm chứng y khoa” hoặc “đảm bảo chính xác” từ các ca trong kế hoạch này.
