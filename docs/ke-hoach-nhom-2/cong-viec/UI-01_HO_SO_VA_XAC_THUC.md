# UI-01 — Hồ sơ và xác thực

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D07–08. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** phác thảo D02, triển khai D07–D08. **Phụ thuộc:** [BASE-02](BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md), [DATA-02](DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md); hoàn tất quyền cần [DATA-06](DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md).

- [x] 1. Tạo màn hình đăng nhập/đăng xuất operator/admin theo điểm đo đã chốt; không tạo tài khoản tự phục vụ cho khách trong v1. Chờ cấu hình điểm đo/account thật để nghiệm thu.
- [x] 2. Liệt kê hồ sơ được phép xem; hiển thị biệt danh, ID rút gọn và thông tin phân biệt.
- [x] 3. Form tạo/sửa: tên hiển thị, năm/ngày sinh khi cần, thông tin phạm vi, consent; validation ở backend.
- [x] 4. Cho trùng tên, không cho trùng ID; hồ sơ không đủ thông tin phải hiển thị trường còn thiếu.
- [x] 5. Trước tạo assessment, yêu cầu xác nhận đúng người; tên người được giữ rõ trong bước tạo lượt nháp. Màn hình tiếp theo thuộc UI-02…05.
- [x] 6. Đổi hồ sơ không đổi chủ của assessment đã tạo; xóa state không đúng scope sau logout. Luồng request thật chờ UI-03/FW.
- [x] 7. Hiển thị lỗi lưu/kết nối và không báo thành công khi backend chưa xác nhận.

**Đầu ra:** luồng tạo/chọn/sửa hồ sơ kết nối database.

**Tiêu chí hoàn thành:** tạo A/B và hai tên giống nhau vẫn tách dữ liệu; không xem được hồ sơ ngoài quyền; state không rò sang phiên đăng nhập khác.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../05_APP_VA_TRAI_NGHIEM.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026. Trạng thái REVIEW.
- Ngày hoàn thành thực tế: chưa nghiệm thu cấu hình vận hành thật.
- Commit / build / môi trường: working tree `codex/home-assessment`; Python `.venv-home`; Streamlit reception cổng 8502.
- Đầu ra: `reception.py`, `reception.css`, `reception_runtime.py`, `run_reception.bat`, `DESIGN.md`; [minh chứng và hướng dẫn](../minh-chung/UI-01/HO_SO_VA_XAC_THUC_V1.md).
- Kiểm tra: 212 hồi quy PASS, 6 nhóm Atlas database test PASS, trình duyệt desktop/mobile và bàn phím đạt các kiểm tra đã nêu trong minh chứng.
- Còn thiếu: app credential/role database riêng, site/account ứng dụng vận hành thật và nghiệm thu với cấu hình đó; tiếp theo UI-02. Không bật control/lifecycle hoặc thay luồng đo nền.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Các bước áp dụng đã thực hiện; bước chưa nghiệm thu có lý do.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [x] Đã cập nhật trạng thái và ngày thực tế trong bảng theo dõi.
