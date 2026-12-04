# Nhiệm vụ app và trải nghiệm sử dụng

Nội dung từng nhiệm vụ đã chuyển sang file riêng trong [thư mục công việc](cong-viec/README.md). Chỉnh sửa kế hoạch chi tiết tại file nhiệm vụ; file này giữ mục lục và điều kiện dùng chung để tránh hai bản chi tiết khác nhau.

## Danh sách nhiệm vụ

| Mã | Công việc | Lịch dự kiến |
|---|---|---|
| [UI-01](cong-viec/UI-01_HO_SO_VA_XAC_THUC.md) | Hồ sơ và xác thực | D07–08 |
| [UI-02](cong-viec/UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md) | Tạo đánh giá và khai triệu chứng | D07–12 |
| [UI-03](cong-viec/UI-03_YEU_CAU_DO_TIEN_TRINH_VA_DO_LAI.md) | Yêu cầu đo, tiến trình và đo lại | D08–10 |
| [UI-04](cong-viec/UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md) | Kết quả dễ hiểu và có giải thích | D11–13 |
| [UI-05](cong-viec/UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md) | Lịch sử, diễn biến và phiếu tóm tắt | D13–15 |

## Bối cảnh chung

Tiếp tục dùng Streamlit. Các module như `assessment_ui.py`, `assessment_report.py` là tên dự kiến, chưa có trong nền tảng. Không đưa token, payload MQTT hoặc công thức xử lý vào luồng sử dụng thông thường.

## 1. Cấu trúc điều hướng dự kiến

| Khu vực | Nội dung |
|---|---|
| Tiếp nhận / hồ sơ người đến | Operator đăng nhập theo điểm đo, tìm/tạo/sửa hồ sơ, xác minh đúng người, đồng ý lưu dữ liệu; khách không tự duyệt danh sách |
| Đánh giá sức khỏe | Chọn người, triệu chứng, câu hỏi bổ sung, kiểm tra phạm vi, đo và kết quả |
| Lịch sử | Danh sách assessment theo người, diễn biến, các lượt đo lại và phiếu |
| Tổng quan/Lịch đo/Thông báo/Dữ liệu hiện có | Giữ chức năng kỹ thuật phù hợp và kiểm thử hồi quy; nhãn phân biệt lịch theo thiết bị |

Chốt cách bố trí thực tế ở [BASE-02](cong-viec/BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md); không bắt buộc mỗi mục phải là một tab mới. Trên điện thoại, tránh quá nhiều tab ngang và bảng quá rộng.

## 2. Kiểm tra trải nghiệm xuyên suốt

- Có thông báo đang xử lý, lỗi, trạng thái rỗng và thử lại ở mọi thao tác mạng.
- Quay lại không mất câu trả lời hoặc tự tạo request.
- Các nút làm thay đổi dữ liệu có trạng thái phù hợp; backend vẫn chống thao tác trùng dù nút bị bấm nhiều lần.
- Kiểm tra ít nhất một màn hình máy tính và một điện thoại thật/trình duyệt điện thoại; dùng bàn phím được cho form chính.
- Phần demo có nhãn dữ liệu mô phỏng; không trộn trong lịch sử đo thật.

## 3. Giao diện đã triển khai

**Cập nhật theo yêu cầu tách website riêng:** frontend chính mới là **An Tâm**,
thư mục `health_portal`, chạy cổng **8600**, không nhúng/chuyển hướng công cụ cũ.
Có tổng quan, đăng nhập, hồ sơ, lượt nháp và đọc kết quả được gắn đúng người;
phần thiết bị nêu rõ chưa tích hợp điều khiển/tiến trình thật.
[Hướng dẫn website mới](../../health_portal/README.md).
Nền tảng API và điều kiện account/site/role thật vẫn theo UI-01/DATA-06.
Đoạn bên dưới là ghi nhận phiên bản Streamlit trước khi tách website.

UI-01 đang REVIEW từ 01/12/2026: reception cổng 8502, đăng nhập/tìm/tạo/sửa hồ sơ và xác nhận trước lượt nháp, dùng skill awesome-design-md (Mercury). [Hướng dẫn chạy, bằng chứng và cấu hình còn thiếu](minh-chung/UI-01/HO_SO_VA_XAC_THUC_V1.md). Chưa thay trang đo nền cổng 8501; UI-02…05 tiếp tục các bước đánh giá/đo/kết quả/lịch sử.
