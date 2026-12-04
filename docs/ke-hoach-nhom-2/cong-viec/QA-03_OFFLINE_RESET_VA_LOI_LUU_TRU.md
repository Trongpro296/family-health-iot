# QA-03 — Offline, reset và lỗi lưu trữ

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D06–16. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** thử D06, M2 D10, đầy đủ D16. **Phụ thuộc:** [FW-04](FW-04_MANIFEST_BEN_VUNG_VA_TUONG_THICH_RAW.md), [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md), [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md); mạch thật.

| Case | Điểm ngắt/lỗi | Hành vi bắt buộc |
|---|---|---|
| REC-01 | Reset trước manifest commit | Không accepted giả; không có ánh xạ đoán |
| REC-02 | Manifest đã bền vững, chưa thu xong | Lượt interrupted/failed hoặc recovery đã quy định; không tạo phiên thứ hai |
| REC-03 | Raw `.tmp` chưa xong | Không công bố dữ liệu hoàn chỉnh |
| REC-04 | Raw `.ready`, status chưa gửi | Replay cùng request/session |
| REC-05 | Đủ raw ACK, metadata chưa được xác nhận | Metadata vẫn phục hồi/đối soát được |
| REC-06 | Mất status ACK hoặc accepted | Retry/query trả cùng ánh xạ |
| REC-07 | Collector chết giữa status/assignment/ACK | Inbox/reconcile khôi phục idempotent |
| REC-08 | MongoDB lỗi khi nhận raw/status | Không ACK lưu thành công trước ghi bền vững |
| REC-09 | Manifest checksum lỗi | Giữ bằng chứng, lỗi rõ ràng, không tự gán/format |
| REC-10 | Flash/cache chống lặp đầy | Từ chối an toàn, không ghi đè phiên chưa xác nhận |
| REC-11 | NTP/giờ chưa tin cậy | Không nhận start hết hạn không xác minh được; replay cũ vẫn theo chính sách |
| REC-12 | MAX/MLX lỗi hoặc nhấc tay | Không có chỉ số giả; trạng thái lỗi/đo lại rõ |

Không cần gây hỏng flash vật lý: lỗi checksum/đầy có thể dùng fixture hoặc build thử có kiểm soát. Reset tại các pha phải có log đánh dấu và ghi cách tạo lỗi. Backup dữ liệu thử cần giữ trước thao tác; không erase flash như cách sửa mạng.

**Hoàn thành khi:** ma trận có actual và bằng chứng; mỗi lượt không thể phục hồi được nhận diện rõ, không bị gán nhầm.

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
