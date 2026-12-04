# Kiểm tra bản chia hai người

Ngày09/11/2026. Nguồn là bản người dùng đã sửa bìa và font, còn21trang; SHA-256 nguồn và backup đều là `B06D1556722CC69A2B68A0FA5B893F214349CC769DE9AD1ED0DB06195C6B0318`.

- Người1: trang1–9. Người2: trang10–21, gồm kết luận; đã được người dùng xác nhận trong chat.
- Giữ21trang, không khôi phục trang kiểm thử đã bỏ. Chỉ đổi thứ tự và nhãn số/footer.
- Bìa giữ nguyên XML byte-for-byte. Các shape nội dung không phải số trang giữ nguyên native XML, kể cả font Inter/Roboto Condensed và mọi định dạng trực tiếp còn lại. Theme, Master và Layout giữ nguyên.
- Roundtrip capacity gate:21/21đạt, không lỗi hoặc cảnh báo. Exporter cho biết629source refs không đổi,76refs thay đổi do số trang và nhóm cha. Trang bìa passthrough;20trang rebuild phần số đã được duyệt, các đối tượng không đổi phục hồi native.
- Delivery checker: không lỗi cấu trúc. Advisory portability về font được giữ vì đó là font người dùng chọn; không thay font để xóa cảnh báo.
- Đã render cả nguồn và bản cuối bằng PowerPoint, chỉ đọc và không đóng các bài người dùng đang mở. So sánh21cặp trang theo mapping:0pixel thay đổi ngoài vùng badge/footer số trang. Như vậy nội dung và bố cục hình thức được bảo toàn ở cùng môi trường render.
- File nguồn có20notes part chỉ chứa placeholder/số trang, không có lời thuyết trình; bản xuất không tạo notes mới, không khôi phục lời nói cũ đã không còn trong nguồn.
- Giữ transition nguồn; các cảnh báo `transition-not-reconstructed` của importer không có nghĩa thay hiệu ứng, roundtrip phục hồi từ backing.
- File nguồn đang mở không bị ghi đè. Bản hai người xuất riêng tại `Signal_Lab_2_Nguoi.pptx`; backup nguyên trạng ở thư mục `presentation-output/backups`.

Bằng chứng: `validation/native-preservation-audit.json`, `validation/render-preservation.json`, `validation/delivery-check.json`, `validation/readback.md`, `page_plan.json`.

Tài liệu `PhanCong_ThuyetTrinh.md` ghi thứ tự từng trang, phân công và câu chuyển lượt. Thời lượng tham khảo5phút cho người1,7phút55giây cho người2; cần luyện nói để xác nhận thời lượng thực.
