# Kiểm tra bản PDF cập nhật ngày 09/11/2026

Bản cuối: `Signal_Lab_IoT_Defense_CapNhat_09-11-2026.pdf`. Đối chiếu code commit `1fde7f0922181ff1e33b64a37bf2461ed1f48242`, so với bản cũ `2d28146`. Không sửa mã nguồn hoặc thay đổi cục bộ sẵn có trong `.env.example`.

## Nội dung cập nhật

- Tăng từ 18 lên 22 trang theo quyền bổ sung trang của người dùng. Bốn trang mới giải thích tác vụ giám sát, nghi ngã/SOS, journal NVS và event ACK, yêu cầu tắt từ web.
- Cập nhật phần cứng MPU, SOS và LED; vòng đời giám sát liên tục, không deep sleep; Wi-Fi không còn tắt khi thu; ưu tiên báo động và hủy phiên RAM dở.
- Cập nhật ACK raw 120 giây từ lần gửi đầu thành công, retry 2 giây, ngân sách 300 giây và tự replay khi còn tồn.
- Bổ sung ba collection cảnh báo và phân biệt TTL nhánh PPG với các collection cảnh báo chưa có TTL.
- Cập nhật quy trình kiểm chứng theo session_id / event_id / revision / command_id và kết quả 33 unittest.
- Nhánh PPG, giới hạn SpO₂ chưa hiệu chuẩn và nhiệt độ bề mặt được đối chiếu và giữ theo code không đổi.

## Hình thức và cấu trúc

| Kiểm tra | Kết quả |
|---|---|
| Bìa | So sánh canonical XML của SVG bìa: giống bản cũ ngoài tổng số trang 18 → 22 trong footer; giữ mọi vị trí, font, màu và nội dung bìa còn lại |
| Font chính | Arial và Arial Narrow Bold giữ nguyên; sửa ánh xạ script Viet trong theme như bản trước để PowerPoint không thay sang Times |
| Khung trang | Giữ 1280 × 720, 16:9, màu đỏ #CF2444, nền trắng, cách đánh số và footer |
| SVG gate cuối | 22/22, không có lỗi chặn xuất; 24 advisory gồm whitelist Arial Narrow và heuristic cho các nhóm nhãn độc lập |
| Xuất PPTX | Native DrawingML, 22 slide và 22 speaker notes; 377 khung chữ chỉnh sửa được |
| Xuất PDF | Microsoft PowerPoint xuất trực tiếp từ PPTX đã sửa theme, 22 trang; không nhận PDF thành công chỉ dựa vào trích xuất chữ |
| Kiểm tra PDF | Poppler render đủ 22 trang ở 120 dpi; đã xem cả 22 trang trên bốn contact sheet, không thấy chữ cắt/chồng, ảnh vỡ hoặc trang trắng |
| Font trong PDF | Có Arial / Arial Narrow cùng các font Office dùng cho glyph bổ trợ; không có Times. Font không bị thay sang serif ở tiêu đề |
| Notes | 22 file khớp roster; lời nói cập nhật theo luồng mới, không còn mô tả sleep hoặc ACK30s như hành vi hiện tại |
| Bản cũ | Giữ nguyên workspace và PDF ngày03/11; bản mới đặt trong workspace ngày09/11 |

`validation/final-delivery-audit.json` lưu kết quả kiểm tra số trang/notes, font, bìa và hash. Hai theme part là phần duy nhất được sửa sau exporter để sửa font Viet; mọi slide, notes và media của bản xuất được giữ nguyên. Report exporter gốc được giữ nguyên, không sửa để che advisory.

## Bằng chứng kiểm thử

- Chạy `-B -m unittest discover -s tests -v` trong môi trường test của repository: 33 test đạt trong 13,213 giây, không skip. Ca native C++ đã biên dịch và chạy; có kiểm tra chuỗi ngã tổng hợp, MPU profile, journal CRC và migration.
- Chạy riêng `-B tests/test_ui.py`: đạt ba metric, ba tab, nhãn Minh họa và giới hạn y khoa. Bộ unittest cũng bao gồm UI cảnh báo khi chưa có phiên đo và trạng thái yêu cầu tắt.
- Log nằm ở `analysis/unit-tests-2026-11-09.log` và `analysis/ui-tests-2026-11-09.log`. Các dòng `missing ScriptRunContext` là cảnh báo của Streamlit test runtime, không phải kết quả thất bại.
- Đây là kiểm thử phần mềm và dữ liệu tổng hợp/mocked database, không phải phép thử ESP32 hoặc dịch vụ cloud.

## Giới hạn hiện tại

Chưa có ảnh mạch và bộ log toàn tuyến cùng định danh, thử cắt nguồn thật, ghi dữ liệu chuyển động đeo cổ, độ nhạy/báo nhầm, hiệu chuẩn sinh lý, pin hoặc latency. Các phần này tiếp tục được ghi rõ là cần kiểm chứng. Ảnh dashboard là nguồn Minh họa chụp03/11; giao diện PPG còn phù hợp và được ghi nhãn, không nhận là ảnh cảnh báo hoặc phép đo mới. Không chạy Collector, simulator, khởi tạo MongoDB, sửa ACL hay nạp firmware.

Phân bổ mục tiêu là 825 giây, tức 13 phút45 giây; thời lượng nói thực cần luyện tập. Chưa tạo audio hoặc live demo.

## Review cấu trúc hình

Các quan hệ mới dùng node và đường nối có nhãn để thể hiện thứ tự và trách nhiệm; không tạo biểu đồ số liệu hoặc bảng dữ liệu độc lập. Các đường có đầu mũi tên mang vai trò liên kết, không cần thay bằng mũi tên khối. Giữ nền phẳng của mẫu vì màu chuyển liên tục hoặc bóng sẽ tạo thứ bậc/mức độ không có trong nội dung. Chevron cũ ở ranh giới commit LittleFS được giữ. Những nhãn cảnh báo gắn trực tiếp với hành vi để không tạo thêm ẩn dụ lời nói hoặc nguồn chứng cứ.

SHA-256 PDF cuối: `4c87d5b6fcd8a9128017ec9b961b1c772e8538d23cdc387d56838bed7734fc6d`.
