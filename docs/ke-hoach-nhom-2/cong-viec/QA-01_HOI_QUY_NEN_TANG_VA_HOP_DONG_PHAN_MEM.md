# QA-01 — Hồi quy nền tảng và hợp đồng phần mềm

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D02–19. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** [BASE-03](BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md), sau sửa chung D05/D10/D15, kết thúc D19. **Phụ thuộc:** phần code tương ứng; đóng khi toàn bộ sửa chính đã xong.

- [ ] 1. Chạy baseline và bộ test có sẵn; đọc script trước khi chạy để biết có truy cập dịch vụ hoặc tạo dữ liệu không.
- [ ] 2. Kiểm tra raw validator/digest, 30 gói, 1.500 cặp, replay, projection, gap và quality.
- [ ] 3. Kiểm tra phần wearable/SOS/ngã/clear và lời nhắc giữ nguyên ở cấu hình wearable.
- [ ] 4. Thêm test có ý nghĩa cho hợp đồng request, status, manifest, conflict và phiên bản; không chỉ test rằng chuỗi code tồn tại.
- [ ] 5. Lưu số pass/fail/skip và lý do. Lỗi nền tảng có trước vẫn cần ghi, không bỏ khỏi báo cáo.

**Hoàn thành khi:** không có hồi quy chưa giải thích ở đường dùng chung; lệnh test tái chạy được và có kết quả theo commit.

Lệnh baseline tham khảo, chạy từ `iot_lab` bằng môi trường thử đã cấu hình:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B tests/test_ui.py
```

Môi trường thiếu dependency/toolchain phải ghi SKIP/BLOCKED; không tự coi pass. Không chạy simulator/broker tests vào database thật.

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
