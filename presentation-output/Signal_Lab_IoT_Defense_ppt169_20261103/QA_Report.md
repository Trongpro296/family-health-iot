# Signal Lab — Báo cáo kiểm tra bản slide bàn giao

Ngày: 03/11/2026. Mã nguồn đối chiếu: `2d28146`. Phương án A được người dùng xác nhận trong chat. Trạng thái: **đã xuất và kiểm tra bản PPTX 18 slide**.

## File bàn giao

- [PowerPoint chỉnh sửa được](Signal_Lab_IoT_Defense.pptx).
- [PDF preview từ PowerPoint](Signal_Lab_IoT_Defense_Preview.pdf).
- Preview từng trang/PNG/contact sheet đã dọn ngày 04/12/2026; dùng PDF preview ở trên hoặc render lại từ PPTX khi cần.
- [Lời thuyết trình và tra cứu phản biện](Speaker_Notes.md).
- [Dàn ý](Slide_Outline.md), [bằng chứng nguồn](Source_Evidence.md), [tài nguyên còn thiếu](Missing_Assets.md).

## Kiểm tra thực hiện

| Hạng mục | Kết quả và bằng chứng |
| --- | --- |
| Số trang / thứ tự | 18/18 trang chính, đúng hàng đợi đã duyệt; không thêm phụ lục slide |
| Canvas | 16:9, nguồn SVG 1280 × 720; PNG native 1600 × 900 |
| Nội dung / thiết kế | Giữ sáu điều chỉnh: hook bìa, hình sản phẩm sớm, phân vai 6–9, thứ tự 11–14, walkthrough slide 16, Arial/Arial Narrow |
| Gate kiểm tra sớm | Chạy sau đúng 5 SVG; sửa hai nhóm sơ đồ rồi kiểm tra lại đạt, trước khi dựng trang 6 |
| Gate SVG cuối | 18 trang, 0 lỗi chặn; `validation/svg_quality_report.json` |
| Render SVG | Công cụ `visual_review.py` render đủ 18 trang, 0 lỗi, 0 ảnh trắng |
| Xem hình SVG | Main agent xem đủ 18 trang theo ba nhóm sáu trang; không phát hiện chữ chồng, hình vỡ hoặc phần tử ngoài canvas |
| Xuất PowerPoint | Native DrawingML, exporter trả `passed-with-warnings`, quality gate `passed`; report gốc `validation/Signal_Lab_IoT_Defense_20261103_014012.report.json` |
| Font tiếng Việt | Phát hiện và sửa ánh xạ bổ sung `Viet` trong theme Office từ Times New Roman sang Arial Narrow ở major font; minor giữ Arial. Render lại bằng PowerPoint xác nhận dạng chữ đúng |
| Render native cuối | PowerPoint mở chỉ đọc, ẩn cửa sổ; xuất đủ 18 PNG và PDF. Đã xem lại cả 18 trang cuối trong ba contact sheet; xem riêng bìa, trang 11,17 ở độ phân giải đầy đủ khi kiểm tra font |
| Editability | 299 text frame và 475 shape native tổng cộng; text frame là một phần của số shape. Chỉ 2 picture instance, đều là screenshot dashboard. Mọi trang đều có chữ native, không phải ảnh slide phẳng |
| Speaker notes | 18/18 notes trong package; `notes/total.md` và 18 file notes khớp tên SVG |
| Gói OOXML | ZIP không hỏng; số slide, số notes, theme Viet và số picture được kiểm tra bởi `analysis/package_audit.py`; kết quả `validation/final-package-audit.json` |
| Đối chiếu giao thức | Kiểm tra lại `makePayload()` và validator: slide 8 dùng `batch_index`, `sample_start_index`; nhãn gói slide 5 theo wire 1–30 |
| Ảnh sản phẩm | Screenshot 1440 × 900 từ `web.py` local, nguồn Minh họa; đặt ở trang 2,15 với nhãn rõ. Không dùng logo/mockup thư viện của mẫu |
| Bằng chứng phần mềm | Dùng log 25 unittest và UI đã chạy ngày 03/11 trong giai đoạn phân tích. Không nhận là đã chạy lại trong quá trình sửa slide |

Việc kiểm tra hình được main agent thực hiện tuần tự, không giao agent khác. Đây là kiểm tra render và nội dung slide; không thay thế thử nghiệm hệ thống IoT.

## Cảnh báo được giữ có giải thích

Static checker có 19 advisory: 18 cảnh báo whitelist về Arial Narrow và một cảnh báo heuristic về các dòng trường dữ liệu độc lập ở trang 8. Arial và Arial Narrow đã được kiểm tra có trên Windows của máy sản xuất, được người dùng duyệt, và bản native cuối được render đúng. Các dòng trường gói là ba nhóm nhãn độc lập, không phải một đoạn văn bị chia khung. Không còn cảnh báo tràn nhóm hoặc lỗi chặn xuất.

Bộ xuất giữ mục `Viet` mặc định trong theme dù đã cập nhật Latin/CS; đây là nguyên nhân tiêu đề từng hiện serif khi mở bằng PowerPoint. `analysis/repair_vietnamese_theme.py` chỉ sửa hai theme part của file xuất, giữ nguyên mọi slide, notes, media và quan hệ. Log sửa và hash nằm trong `validation/vietnamese-font-repair.json`. File bàn giao cuối đã được audit riêng; report exporter gốc được giữ nguyên, không sửa để giả trạng thái sạch cảnh báo. Cần có Arial/Arial Narrow trên máy trình chiếu; font không được nhúng. PDF đi kèm giữ hình thức đã kiểm tra.

Không có chart/table dữ liệu độc lập trong deck: trang 17 dùng các phát biểu đối chiếu và số tổng kiểm thử, trang 12 dùng số mẫu có nhãn. Các sơ đồ và công thức tuyến tính là đối tượng native; không tuyên bố có Excel chart hoặc native table khi không tạo các đối tượng đó.

## Giới hạn và phần người dùng cần điền

- Bìa còn placeholder trường/học phần, nhóm/thành viên, lớp/mã sinh viên và giảng viên; chưa được cung cấp tên thật hoặc logo.
- Chưa có ảnh mô hình thật, bộ log Serial/Collector/MongoDB/dashboard cùng phiên hoặc thử lỗi phần cứng. Trang 16 ghi rõ quy trình dự kiến, chưa xác minh phần cứng; không bố trí live demo.
- Screenshot chỉ minh họa giao diện bằng dữ liệu tổng hợp; không dùng để chứng minh đo người hoặc tuyến cảm biến thật.
- Chưa có dữ liệu sai số trên người, hiệu chuẩn SpO₂, thân nhiệt, dòng điện, pin hay độ trễ toàn tuyến. Không tạo số liệu thay thế.
- Phân bổ thời lượng 805 giây, tương đương 13 phút 25 giây; lời nói khoảng 2.638 đơn vị cách trắng tiếng Việt. Chưa có người tập trình bày hoặc bản thu âm để xác nhận thời lượng thực; cần luyện nói theo mục tiêu 12–15 phút.
- Không chạy Collector, Simulator, khởi tạo MongoDB, nạp firmware hoặc đổi cấu hình cloud. Chỉ mở UI local ở chế độ Minh họa để chụp ảnh; không ghi database.

## Dấu vết bản cuối

SHA-256 của `Signal_Lab_IoT_Defense.pptx`:

`d44cca7b2650b84d1bde0595d8d929823b797ec7f2585971f3ff2e3a0f396e36`

Các bản timestamp trong `exports/` là đầu ra công cụ trước sửa theme; dùng file `Signal_Lab_IoT_Defense.pptx` ở thư mục gốc workspace để trình chiếu. Nguồn chỉnh sửa tiếp tục là `svg_output/`, cùng `design_spec.md`, `spec_lock.md` và notes.
