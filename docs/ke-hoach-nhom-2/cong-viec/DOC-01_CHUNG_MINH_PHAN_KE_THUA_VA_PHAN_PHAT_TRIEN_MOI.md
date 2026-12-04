# DOC-01 — Chứng minh phần kế thừa và phần phát triển mới

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D01–18. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** mở D01, cập nhật hằng tuần, chốt D18. **Phụ thuộc:** [BASE-01](BASE-01_CHOT_MOC_KE_THUA_VA_MOI_TRUONG.md), [BASE-02](BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md); kết quả thực tế của các nhiệm vụ triển khai.

- [ ] 1. Ghi commit/báo cáo/sơ đồ dùng ở giữa kỳ. File chưa theo dõi Git cần ghi nguồn/ngày, không giả là đã thuộc commit đó.
- [ ] 2. Lập bảng trước/sau theo khối công việc; phần giữ nguyên phải được nhận diện là kế thừa.
- [ ] 3. Thống nhất cách tính tỷ lệ 30–70% với tiêu chí môn học. Chưa rõ thì trình bày phương pháp đề xuất và số liệu, không khẳng định đã được giảng viên chấp thuận.
- [ ] 4. Không lấy số dòng code làm căn cứ duy nhất, không đổi tên chức năng cũ thành đóng góp mới.
- [ ] 5. Với khối cải tiến, phân rã rõ nền cũ và phần làm thêm để không tính hai lần.
- [ ] 6. Gắn mỗi đóng góp với mã nhiệm vụ, commit thay đổi và case kiểm thử/video.
- [ ] 7. Chỉ tính phần đã triển khai và nghiệm thu; việc dự định chưa hoàn thành ghi riêng.

**Mẫu bảng cần điền:**

| Khối | Hiện có giữa kỳ | Giữ nguyên | Thay đổi/phát triển mới | Căn cứ khối lượng | Minh chứng |
|---|---|---|---|---|---|
| Phần cứng | ESP32/MAX/MLX và mạch chung | Điền thực tế | Gá/hộp, phiên bản để bàn, kiểm thử | Chưa xác định | [HW-01](HW-01_KIEM_TRA_MACH_DE_BAN_VA_DIEU_KIEN_DO.md), [HW-02](HW-02_HOAN_THIEN_GA_HOP_VA_HUONG_DAN_THAO_TAC.md) |
| Firmware | Thu/lưu/gửi/ACK và wearable | Điền thực tế | Home, lệnh đo, manifest, phục hồi | Chưa xác định | [FW-01](FW-01_TACH_CAU_HINH_TAI_NHA_KHOI_WEARABLE.md), [FW-02](FW-02_MAY_TRANG_THAI_DO_VA_THAO_TAC_VAT_LY.md), [FW-03](FW-03_NHAN_LENH_DO_VA_CHONG_LAP.md), [FW-04](FW-04_MANIFEST_BEN_VUNG_VA_TUONG_THICH_RAW.md), [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md) |
| Backend | Collector/raw/analysis | Điền thực tế | Hồ sơ, request, ánh xạ, result/audit | Chưa xác định | [DATA-01](DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md), [DATA-02](DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md), [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md), [DATA-06](DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md) |
| App | Dashboard/đồ thị/lịch theo thiết bị | Điền thực tế | Hồ sơ, bảng hỏi, điều phối, lịch sử, phiếu | Chưa xác định | [UI-01](UI-01_HO_SO_VA_XAC_THUC.md), [UI-02](UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md), [UI-03](UI-03_YEU_CAU_DO_TIEN_TRINH_VA_DO_LAI.md), [UI-04](UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md), [UI-05](UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md) |
| Quy tắc | Mức đối chiếu nghiên cứu | Điền thực tế | Bảng hỏi, engine có nguồn/version | Chưa xác định | [RULE-01](RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md), [RULE-02](RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md), [RULE-03](RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md) |
| Thực nghiệm | Test nền tảng đã có | Điền thực tế | Bộ ca riêng và số liệu mạch | Chưa xác định | [QA-01](QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md), [QA-02](QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md), [QA-03](QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md), [QA-04](QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md), [QA-05](QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md), [QA-06](QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md) |

**Cách tính đề xuất, chưa phải quy định môn học:** chia khối thành hạng mục đủ nhỏ; gán trọng số và tỷ lệ thực sự kế thừa `r_i` của từng hạng mục, có lý do. Khi phương pháp được thống nhất:

`Tỷ lệ kế thừa = tổng(trọng số_i × r_i) / tổng(trọng số_i) × 100%`.

Trọng số phải phản ánh khối lượng nội dung/công việc theo phương pháp đã chốt, không sửa tùy ý để ép vào khoảng. Ghi nguồn ước lượng và điều chỉnh theo thực tế. Chưa có dữ liệu thì để “chưa xác định”.

**Đầu ra:** bảng kế thừa, sơ đồ trước/sau, bảng đóng góp và tỷ lệ có căn cứ.

**Hoàn thành khi:** người đọc phân biệt được nền chung và đóng góp nhóm nhỏ; không có tỷ lệ tự gán thiếu phương pháp.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../08_BAO_CAO_DEMO_VA_BAN_GIAO.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 29/11/2026. Đã khởi tạo bảng kế thừa, chưa chốt commit giữa kỳ hoặc tỷ lệ.
- Ngày hoàn thành thực tế: chưa ghi nhận.
- Commit / build / môi trường: chưa ghi nhận.
- Đầu ra và đường dẫn bằng chứng: [bảng kế thừa khởi tạo](../minh-chung/BASE-01/KE_THUA_KHOI_TAO.md); trạng thái DOING.
- Kiểm tra đã chạy và kết quả: chưa ghi nhận.
- Lỗi / phần bị chặn / bước tiếp theo: chưa ghi nhận.

## Kiểm tra trước khi đánh dấu hoàn thành

- [ ] Các bước áp dụng đã thực hiện; bước không áp dụng có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [ ] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [ ] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
