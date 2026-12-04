# QA-04 — Quy tắc, thiếu dữ liệu và kết quả

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D14–15. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D14–D15. **Phụ thuộc:** [RULE-01](RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md), [RULE-02](RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md), [RULE-03](RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md), [UI-02](UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md), [UI-04](UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md), [UI-05](UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md).

| Case | Đầu vào | Kết quả mong đợi |
|---|---|---|
| RULE-T01 | Unknown/bỏ trống | Không đổi thành “không có” |
| RULE-T02 | Hồ sơ ngoài phạm vi | Không chạy bộ quy tắc không phù hợp |
| RULE-T03 | Thiếu gói/gap/clipping | Không suy chỉ số hợp lệ; hỗ trợ đo lại |
| RULE-T04 | Chỉ có nhiệt độ MLX | Không kết luận sốt/thân nhiệt bình thường |
| RULE-T05 | Điều kiện cần chú ý từ bảng hỏi (mô phỏng) | Hiển thị trước đo; số có vẻ bình thường không hạ mức |
| RULE-T06 | Quy tắc chưa rà soát | Có nhãn demo_only; không áp tư vấn thật |
| RULE-T07 | Đổi version quy tắc | Lịch sử còn kết quả/version cũ; tính lại tạo revision |
| RULE-T08 | Sửa câu trả lời | Kết quả cũ bị đánh dấu không còn hiện hành |
| RULE-T09 | Trộn nguồn MLX/nhập tay | Không gộp vào một chuỗi cùng ý nghĩa |
| RULE-T10 | Raw hết hạn | Đọc snapshot có giới hạn; không tính lại từ dữ liệu không còn |

**Hoàn thành khi:** engine và giao diện/phiếu nhất quán, mọi kết quả có trace; ca mô phỏng không được trình bày thành thực nghiệm y khoa.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../07_KIEM_THU_VA_MINH_CHUNG.md)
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
