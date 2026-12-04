# Lịch triển khai 20 ngày và tuần dự phòng

Lịch đề xuất bắt đầu **30/11/2026**. D01…D20 là ngày làm việc, nghỉ cuối tuần. Có thể dịch toàn lịch theo ngày bắt đầu thực tế; giữ mã nhiệm vụ và phụ thuộc. Chưa điều chỉnh theo lịch học/nghỉ riêng. Múi giờ: UTC+7.

Một nhiệm vụ có thể kéo dài nhiều ngày. “Khởi động” hoặc “kiểm tra sơ bộ” không có nghĩa hoàn thành nhiệm vụ. Cột đầu ra là tiêu chí kiểm tra cuối ngày.

Bấm mã nhiệm vụ trong lịch để mở file kế hoạch riêng. [Xem tất cả 34 công việc](cong-viec/README.md).

## Tuần 1 — Nền tảng, hợp đồng và firmware tại nhà

| Ngày | Công việc theo thứ tự | Đầu ra cuối ngày |
|---|---|---|
| D01 — T2, 30/11 | [BASE-01](cong-viec/BASE-01_CHOT_MOC_KE_THUA_VA_MOI_TRUONG.md), [BASE-02](cong-viec/BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md); mở [DOC-01](cong-viec/DOC-01_CHUNG_MINH_PHAN_KE_THUA_VA_PHAN_PHAT_TRIEN_MOI.md); chuẩn bị [BASE-03](cong-viec/BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md) | Mốc nguồn, phạm vi, bảng quyết định, inventory mạch/môi trường; bảng kế thừa khởi tạo |
| D02 — T3, 01/12 | [BASE-03](cong-viec/BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md); [DATA-01](cong-viec/DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md); phác thảo [UI-01](cong-viec/UI-01_HO_SO_VA_XAC_THUC.md), [UI-02](cong-viec/UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md) và [RULE-01](cong-viec/RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md) | Baseline thật có log hoặc lỗi được ghi; schema/MQTT v1; chốt nguồn, quyền, lưu giữ; xét M0 |
| D03 — T4, 02/12 | [HW-01](cong-viec/HW-01_KIEM_TRA_MACH_DE_BAN_VA_DIEU_KIEN_DO.md); [FW-01](cong-viec/FW-01_TACH_CAU_HINH_TAI_NHA_KHOI_WEARABLE.md); [DATA-02](cong-viec/DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md) | Mạch thử ổn; home build không chờ MPU; collection/index và kiểm thử schema |
| D04 — T5, 03/12 | [FW-02](cong-viec/FW-02_MAY_TRANG_THAI_DO_VA_THAO_TAC_VAT_LY.md), bắt đầu [FW-03](cong-viec/FW-03_NHAN_LENH_DO_VA_CHONG_LAP.md); [DATA-03](cong-viec/DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md) | Máy trạng thái/lệnh đo chạy thử; khóa thiết bị nguyên tử; trùng request không tạo tác vụ mới |
| D05 — T6, 04/12 | Hoàn thiện [FW-03](cong-viec/FW-03_NHAN_LENH_DO_VA_CHONG_LAP.md); [FW-04](cong-viec/FW-04_MANIFEST_BEN_VUNG_VA_TUONG_THICH_RAW.md); bắt đầu [DATA-04](cong-viec/DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md); [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md) sơ bộ | Home build đo raw thật; manifest có checksum và trình tự ghi; kiểm tra giữ layout raw; xét M1 |

Cuối tuần: cập nhật công sức thực tế, trạng thái, vấn đề thiết bị và các quyết định chưa chốt. Nếu M1 chưa đạt, dời việc mở rộng tuần 2 để sửa nền tảng.

## Tuần 2 — Luồng đầu cuối và tách dữ liệu A/B

| Ngày | Công việc theo thứ tự | Đầu ra cuối ngày |
|---|---|---|
| D06 — T2, 07/12 | [FW-05](cong-viec/FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md); hoàn thiện [DATA-03](cong-viec/DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](cong-viec/DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md); [QA-03](cong-viec/QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md) thử đầu | Collector nhận status, đối soát/replay; reset không gán sai; kết nối toàn pipeline |
| D07 — T3, 08/12 | [UI-01](cong-viec/UI-01_HO_SO_VA_XAC_THUC.md), [UI-02](cong-viec/UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md); [DATA-05](cong-viec/DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md) | Hai hồ sơ; assessment nháp; form cơ bản; lưu kết quả đúng assessment |
| D08 — T4, 09/12 | [UI-03](cong-viec/UI-03_YEU_CAU_DO_TIEN_TRINH_VA_DO_LAI.md); [DATA-06](cong-viec/DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md); tích hợp | Chọn A → đo thật → thấy kết quả thuộc A; scope truy vấn và audit bước đầu |
| D09 — T5, 10/12 | [QA-02](cong-viec/QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md) vòng đầu; [HW-02](cong-viec/HW-02_HOAN_THIEN_GA_HOP_VA_HUONG_DAN_THAO_TAC.md); sửa lỗi tích hợp | A/B dùng liên tiếp; ảnh/video ngắn; gá/hộp thử; danh sách lỗi có mức độ |
| D10 — T6, 11/12 | [QA-02](cong-viec/QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md), [QA-03](cong-viec/QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md) cho M2; [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md) hồi quy phần sửa | Luồng thật, đồng thời, gửi trùng, offline cũ đạt; đo lại có request mới; xét M2 |

Không chuyển sang mở rộng bảng hỏi nếu còn gán nhầm người hoặc không chứng minh được request/session trên mạch.

## Tuần 3 — Bảng hỏi, quy tắc, lịch sử và phiếu

| Ngày | Công việc theo thứ tự | Đầu ra cuối ngày |
|---|---|---|
| D11 — T2, 14/12 | Chốt [RULE-01](cong-viec/RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md); [UI-04](cong-viec/UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md) khung | Bảng hỏi có version/nguồn; bảng quyết định phạm vi; màn hình kết quả có chất lượng |
| D12 — T3, 15/12 | [RULE-02](cong-viec/RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md), [RULE-03](cong-viec/RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md); nối [UI-02](cong-viec/UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md), [UI-04](cong-viec/UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md) | Engine có lý do/version; quy tắc chưa rà soát chỉ chạy demo; kiểm tra trước bước đo |
| D13 — T4, 16/12 | [UI-05](cong-viec/UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md); hoàn thiện [UI-04](cong-viec/UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md) | Lịch sử A/B, chi tiết lượt lỗi/đo lại, phiếu HTML và nguồn số đo |
| D14 — T5, 17/12 | [QA-04](cong-viec/QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md), [QA-05](cong-viec/QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md); hoàn thiện [DATA-06](cong-viec/DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md) | Ca quy tắc, null, ngoài phạm vi, quyền/xóa/audit và raw hết hạn có kết quả |
| D15 — T6, 18/12 | [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md) phần thay đổi; [QA-04](cong-viec/QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md) kiểm tra lại; tích hợp | Luồng đầy đủ không cần chỉnh DB; phiếu và lịch sử đúng người; xét M3 |

Nội dung y khoa chưa được rà soát không cản nghiệm thu phần mềm dưới chế độ mô phỏng đã ghi rõ giới hạn; không chuyển thành lời khuyên dùng thật.

## Tuần 4 — Kiểm chứng cuối, demo và bàn giao

| Ngày | Công việc theo thứ tự | Đầu ra cuối ngày |
|---|---|---|
| D16 — T2, 21/12 | [QA-03](cong-viec/QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md) ma trận reset/offline; [QA-06](cong-viec/QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md) vòng đầu | Kết quả thử lỗi mạch; build cả hai cấu hình; số liệu thời gian và tỷ lệ thành công |
| D17 — T3, 22/12 | [QA-02](cong-viec/QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md) cuối, [QA-05](cong-viec/QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md) cuối; sửa và kiểm tra lại lỗi | Không còn lỗi trộn người/quyền/ghi sai; ánh xạ sau phục hồi có bằng chứng |
| D18 — T4, 23/12 | [DOC-02](cong-viec/DOC-02_HUONG_DAN_CAI_DAT_VAN_HANH_VA_XU_LY_LOI.md), [DOC-03](cong-viec/DOC-03_KICH_BAN_DEMO_VA_QUAY_MINH_CHUNG.md); chốt [DOC-01](cong-viec/DOC-01_CHUNG_MINH_PHAN_KE_THUA_VA_PHAN_PHAT_TRIEN_MOI.md) | Hướng dẫn chạy đã thử; video nháp; bảng kế thừa/đóng góp có căn cứ |
| D19 — T5, 24/12 | [DOC-04](cong-viec/DOC-04_BAO_CAO_CUOI_GOI_BAN_GIAO_VA_XET_M4.md); [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md), [QA-06](cong-viec/QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md) cuối sau sửa | Bản ứng viên bàn giao; báo cáo test; video cuối; xác nhận phiên bản |
| D20 — T6, 25/12 | Chạy demo tổng; đối chiếu toàn checklist; đóng [DOC-04](cong-viec/DOC-04_BAO_CAO_CUOI_GOI_BAN_GIAO_VA_XET_M4.md) | Xét M4; gói bàn giao có mã nguồn, tài liệu, sơ đồ, test, video và giới hạn |

## Tuần dự phòng — 28/12/2026 đến 01/01/2027

| Khoảng | Mục đích |
|---|---|
| 28–29/12 | Sửa lỗi chặn phát hiện khi demo hoặc chạy sạch; thử lại đúng phạm vi ảnh hưởng |
| 30–31/12 | Hoàn thiện minh chứng, thuyết trình và bàn giao nếu M4 trễ |
| 01/01/2027 | Mốc đệm lịch; không đặt công việc bắt buộc. Điều chỉnh theo lịch nghỉ thực tế |

Nếu M4 đã đạt thì giữ khoảng này làm dự phòng, không tự mở thêm tính năng.

## Nhịp cập nhật

- Đầu ngày: chọn đầu ra, kiểm tra phụ thuộc và khả năng sử dụng mạch.
- Cuối ngày: cập nhật file 09, lưu bằng chứng, ghi lỗi và ngày thực tế.
- Cuối D05/D10/D15/D20: xét mốc bằng tiêu chí file 01 và file 07.
- Test được chạy lại khi có thay đổi liên quan hoặc lỗi chưa giải quyết; không lặp mọi bộ test sau mỗi sửa tài liệu.
- Nếu đổi lịch: ghi ngày cập nhật, lý do, mốc ảnh hưởng và lịch mới vào nhật ký file 09.
