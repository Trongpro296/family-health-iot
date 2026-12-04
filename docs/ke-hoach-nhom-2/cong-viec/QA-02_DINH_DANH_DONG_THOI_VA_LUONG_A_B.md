# QA-02 — Định danh, đồng thời và luồng A/B

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D09–17. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D09–D10, chạy cuối D17. **Phụ thuộc:** [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md), [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md), [UI-01](UI-01_HO_SO_VA_XAC_THUC.md), [UI-03](UI-03_YEU_CAU_DO_TIEN_TRINH_VA_DO_LAI.md).

| Case | Bước thử | Kết quả bắt buộc |
|---|---|---|
| ID-01 | A tạo assessment, đo; B đo ngay sau đó | Mỗi kết quả thuộc đúng hồ sơ |
| ID-02 | Hai hồ sơ cùng tên | Tách lịch sử bằng ID |
| ID-03 | Hai trình duyệt bấm start đồng thời | Một request thắng; request kia bận; không có hai phiên |
| ID-04 | Double click và rerun cùng token | Trả cùng request, không tạo thêm |
| ID-05 | Gửi lại start sau accepted và sau reset | Cùng session/trạng thái hoặc lỗi lượt cũ, không thu phiên mới |
| ID-06 | Raw trước status; status trước raw | Ghép đúng sau đối soát |
| ID-07 | Offline cũ về trong lúc B đang đo | Không gán vào B |
| ID-08 | Raw không có metadata hợp lệ | Chưa gán, không tự hoàn tất assessment |
| ID-09 | Lease hết hạn khi ESP32 còn acquiring | Reconciling; không cấp request mới đè lên |
| ID-10 | Cùng ID nhưng payload/digest khác | Conflict, không sửa liên kết cũ |
| ID-11 | Đóng web rồi mở lại | Tiếp tục theo trạng thái backend |
| ID-12 | Hủy rồi status/raw cũ tới muộn | Không mở lại hoặc ghép vào lượt mới; giữ bằng chứng |

**Hoàn thành khi:** toàn bộ ca đạt; đối chiếu được patient/assessment/request/device/session trong log và DB, không chỉ nhìn thẻ chỉ số.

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
