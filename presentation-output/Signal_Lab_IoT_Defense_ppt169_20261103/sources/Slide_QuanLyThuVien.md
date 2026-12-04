# Slide_QuanLyThuVien

- Source: `Slide_QuanLyThuVien.pptx`
- Total slides: 31

## Slide 1

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG

KHOA CÔNG NGHỆ THÔNG TIN 1

BÁO CÁO BÀI TẬP LỚN • INT1342_04

HỆ THỐNG QUẢN LÝ

MƯỢN TRẢ SÁCH

PTIT

THƯ VIỆN PTIT

PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THÔNG TIN

Giảng viên hướng dẫn: Vũ Trọng Sinh

Hà Nội • 10/2026

## Slide 2

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Nội dung thuyết trình

ND

Bối cảnh & yêu cầu

Phân tích hệ thống

01

02

Vấn đề, phạm vi, các use case chính

Gói, lớp thực thể, tương tác, trạng thái

Thiết kế hệ thống

Đánh giá & kết luận

03

04

Kiến trúc, CSDL, bảo mật, giao diện

Truy vết, hạn chế và hướng phát triển

2

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 3

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Bối cảnh đề tài & quy mô giả định

01

Nguồn: báo cáo mục 2.1 — số liệu phục vụ thiết kế, không phải thống kê chính thức PTIT.

Đề tài tập trung quản lý từng bản sách vật lý, đồng thời cho phép bạn đọc tra cứu và đặt trước theo đầu sách.

5.000

15.000

4.000

100

ĐẦU SÁCH

BẢN SÁCH

BẠN ĐỌC

ĐỒNG THỜI

Đối tượng tra cứu

Theo mã cá biệt

Thẻ thư viện

Người dùng giả định

Định hướng: nhất quán dữ liệu • giảm thao tác tại quầy • phục vụ đặt trước công bằng

3

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 4

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Từ bất cập nghiệp vụ đến giải pháp

02

BÀI TOÁN

GIẢI PHÁP ĐỀ XUẤT

Khó biết bản sách ở đâu

Mã cá biệt + trạng thái từng bản

→

Mượn/trả nhiều thao tác

Quét mã vạch tại quầy

→

Hết sách, giữ chỗ thủ công

Đặt trước theo đầu sách + FIFO

→

Phạt và xử lý mất thiếu thống nhất

Áp dụng BR10/BR11 + lưu vết

→

Báo cáo thủ công

Thống kê lưu thông theo kỳ

→

4

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 5

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Phạm vi triển khai và ranh giới hệ thống

03

TRONG PHẠM VI

NGOÀI PHẠM VI

• Đầu sách, tác giả, thể loại, bản sách

• Bạn đọc, thẻ và tài khoản

• Mượn, trả, gia hạn, đặt trước

• Vi phạm, tiền phạt, bồi thường

• Nhắc hạn email, báo cáo, cấu hình

• Mua sắm và nhà cung cấp

• Liên thông trực tuyến với hệ đào tạo

• Sách điện tử, đọc trực tuyến

• Thanh toán trực tuyến

• Tự mượn không cần thủ thư

5

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 6

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Các nhóm người dùng và quyền nghiệp vụ

04

BẠN ĐỌC

THỦ THƯ

QUẢN LÍ THƯ VIỆN

QUẢN TRỊ VIÊN

Tra cứu • gia hạn

Đặt/hủy đặt trước

Xem lịch sử cá nhân

Quét mã mượn/trả

Quản lý kho & thẻ

Xử lý mất, thu phạt

Quyền của thủ thư

Duyệt miễn giảm

Quy định & thống kê

Tài khoản nhân viên

Gán vai trò

Hỗ trợ vận hành

Tác nhân ngoài: Bộ định thời, Dịch vụ thư điện tử, nguồn tệp dữ liệu bạn đọc

6

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 7

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Quy trình mượn sách: AS-IS và TO-BE

05

AS-IS • KỊCH BẢN NGHIỆP VỤ KẾ THỪA

1

2

3

4

Phiếu tạm

Kiểm tra thẻ

Lấy & quét sách

Ghi phiếu

→

→

→

Bạn đọc

Thủ thư

Thủ thư

Nhập/viết

TO-BE • XỬ LÝ TRÊN HỆ THỐNG ĐỀ XUẤT

1

2

3

4

5

Quét thẻ

Quét bản sách

Kiểm tra

Xác nhận

In biên nhận

→

→

→

→

Kiểm tra BR

Mã cá biệt

Hạn mức, giữ

Giao dịch

Hạn trả

Nguyên tắc: mã cá biệt để quản lý bản vật lý; kiểm tra quy định và ghi nhận dữ liệu trong một giao dịch.

7

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 8

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG

KHOA CÔNG NGHỆ THÔNG TIN 1

PHẦN I

ĐẶC TẢ YÊU CẦU

PHẦN MỀM

•

Use case và luồng nghiệp vụ

PTIT

•

Quy tắc nghiệp vụ BR01–BR13

•

Yêu cầu phi chức năng NFR01–NFR10

## Slide 9

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Bức tranh chức năng: 17 use case

5.2

UC01–UC04

UC05–UC07

Tài khoản & bạn đọc

Kho & tra cứu

Đăng nhập; nhân viên; thẻ bạn đọc

Đầu sách; bản sách; tìm kiếm

UC08–UC13

UC14–UC17

Lưu thông cốt lõi

Điều hành

Mượn • trả • gia hạn • đặt trước • hủy • mất

Thu phạt; lịch tự động; thống kê; quy định

TRỌNG TÂM TRÌNH BÀY: UC08 • UC09 • UC10 • UC11 • UC13

9

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 10

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Mượn sách – kiểm soát trước khi ghi phiếu

UC08

Tác nhân chính: Thủ thư | Chương 5.5.8 • 9.1 • 16.1

1

2

3

4

Quét thẻ

Quét bản

Tính hạn

Xác nhận

→

→

→

BR01, 02, 04

BR05, 06

BR03

Một giao dịch

ĐIỀU KIỆN

KẾT QUẢ

Thẻ còn hạn; không quá hạn/nợ vượt ngưỡng; số bản chưa vượt hạn mức; bản sách hợp lệ.

Tạo PhieuMuon + ChiTietMuon; chuyển bản sang “Đang mượn”; cập nhật đặt trước liên quan.

Thất bại → rollback; không ghi phiếu mượn dở dang.

10

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 11

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Trả sách – tự động quyết định bản về kệ hay giữ

UC09

Tác nhân chính: Thủ thư | Chương 5.5.9 • 9.2 • 16.2

1

2

3

4

5

Quét mã

Tìm lượt mượn

Đánh giá

Ghi trả

Phân bổ

→

→

→

→

Bản sách

Đang mở

Hư hỏng, quá hạn

Đã trả

FIFO hoặc sẵn sàng

SAU KHI TRẢ: ĐẦU SÁCH CÓ ĐẶT TRƯỚC ĐANG CHỜ?

CÓ

KHÔNG

Chuyển bản sang “Sẵn sàng”

Giữ bản cho bạn đọc đầu hàng + email

Tiền phạt phát sinh được lập riêng; có thể thu sau thông qua UC14.

11

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 12

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Bạn đọc tự phục vụ: Gia hạn & Đặt trước

UC10–11

UC10 · GIA HẠN

UC11 · ĐẶT TRƯỚC

1. Chọn lượt đang mượn.
2. Kiểm tra thẻ, hạn và số lần gia hạn.
3. Không có người chờ cùng đầu sách.
4. Cộng số ngày gia hạn, lưu hạn mới.

1. Chọn đầu sách đã hết bản sẵn sàng.
2. Kiểm tra hạn mức đặt trước.
3. Tạo yêu cầu “Đang chờ”.
4. Hiển thị vị trí FIFO, gửi email.

Không đồng nhất hai đơn vị: gia hạn theo lượt mượn • đặt trước theo đầu sách

12

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 13

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Xử lý báo mất – bồi thường và lưu lịch sử

UC13

1

2

3

4

Xác định

Chọn hình thức

Tính nghĩa vụ

Xác nhận

→

→

→

Lượt đang mở

Tiền / bản thay

BR10, BR11

Mất + khoản phạt

BỒI THƯỜNG BẰNG TIỀN

BỒI THƯỜNG BẰNG BẢN

Giá bìa × hệ số bồi thường + phí xử lý; cộng tiền quá hạn nếu có.

Nộp bản thay thế cùng đầu sách; ghi bản vật lý mới, áp dụng phí xử lý.

BR12: bản sách mất không bị xóa khỏi hệ thống, chỉ thay đổi trạng thái.

13

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 14

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Các quy tắc nghiệp vụ điều khiển hệ thống

BR

13 quy tắc BR01–BR13; tham số bên dưới kế thừa tình huống giả định của báo cáo.

MÃ

NHÓM QUY TẮC

Ý NGHĨA / MẶC ĐỊNH

BR02 / BR03

Hạn mức & hạn trả

Sinh viên: 5 bản / 14 ngày; học viên: 7 / 21; GV-CB: 10 / 30.

BR07

Gia hạn

Tối đa 2 lần × 7 ngày; chặn khi quá hạn hoặc có hàng chờ.

BR08 / BR09

Đặt trước & FIFO

Theo đầu sách; chỉ khi hết bản sẵn sàng; phục vụ theo thứ tự.

BR10 / BR11

Phạt & bồi thường

Phạt quá hạn 2.000đ/ngày; mất: hệ số 1,5 + phí 20.000đ.

BR12 / BR13

Lịch sử & duy nhất

Không xóa chứng từ; mỗi bản tối đa một lượt mượn đang mở.

Các giá trị phải được Thư viện PTIT xác nhận trước khi triển khai thực tế.

14

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 15

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Yêu cầu phi chức năng: chỉ tiêu đo được

NFR

Đây là các mục tiêu thiết kế, không phải kết quả đo từ hệ thống đã triển khai.

NFR01

NFR02

NFR05

≤ 2 giây

≤ 3 giây

1 thành công

95% truy vấn tra cứu ở tải giả định

95% giao dịch mượn/trả mỗi bản

Hai giao dịch tranh chấp một bản

NFR07

NFR06

NFR09

≥ 99%

≤ 15 phút

≥ 4/5

Sẵn sàng trong giờ phục vụ

Email báo bản giữ đã về

Người thử hoàn thành kịch bản

15

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 16

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG

KHOA CÔNG NGHỆ THÔNG TIN 1

PHẦN II

PHÂN TÍCH

HỆ THỐNG

•

Kiến trúc phân tích và các gói

PTIT

•

Lớp thực thể, BCE và biểu đồ tương tác

•

Vòng đời bản sách và hàng chờ đặt trước

## Slide 17

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Kiến trúc phân tích gồm 5 gói nghiệp vụ

7.1

BÁO CÁO THỐNG KÊ

BẠN ĐỌC

LƯU THÔNG

KHO SÁCH

HỆ THỐNG CHUNG

Gói Lưu thông là lõi nghiệp vụ; không có phụ thuộc vòng trong mô hình đề xuất.

17

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 18

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Phân biệt Đầu sách, Bản sách và Lượt mượn

8.1

DauSach

BanSach

ChiTietMuon

ĐẦU SÁCH

BẢN SÁCH

LƯỢT MƯỢN

Tác phẩm / lần xuất bản; ISBN, tác giả, thể loại.

Tra cứu và đặt trước theo đầu sách.

Cuốn vật lý cụ thể, mã cá biệt riêng.

Quản lý trạng thái, vị trí, mượn/trả.

Một bản được mượn trong một phiếu.

Có hạn trả, số lần gia hạn, trạng thái.

BanDoc → PhieuMuon → ChiTietMuon → BanSach → DauSach

18

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 19

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Biểu đồ lớp thực thể – nguồn từ báo cáo

8.5

13 lớp thực thể; hình gốc tại Chương 8, Hình 8.1. Phóng to trong PowerPoint để xem chi tiết.

![image38.png](Slide_QuanLyThuVien_files/image2.png)

ĐIỂM NHẤN

• 13 lớp thực thể

• 15 quan hệ R1–R15

• DatTruoc gắn DauSach

• ChiTietMuon mang vòng đời mượn

19

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 20

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Hiện thực hóa UC08 theo nguyên tắc Boundary–Control–Entity

9.1

TÁC NHÂN

BOUNDARY

CONTROL

ENTITY

ENTITY

→

→

→

→

Thủ thư

Giao diện mượn

Điều khiển mượn

BanDoc / BanSach

ChiTietMuon

1. Nhận thẻ và mã bản sách

2. Kiểm tra điều kiện BR

3. Điều phối giao dịch

4. Tạo phiếu và lượt mượn

5. Cập nhật trạng thái bản

6. Trả kết quả về giao diện

Lớp giao diện không truy cập trực tiếp lớp thực thể; lớp điều khiển điều phối nghiệp vụ.

20

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 21

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Vòng đời bản sách và hàng chờ FIFO

10

TRẠNG THÁI BẢN SÁCH

PHÂN BỔ HÀNG CHỜ

SẴN SÀNG

Có thể mượn

1

2

3

Có bản về

Kiểm tra

Giữ bản

→

→

ĐANG MƯỢN

Trả / nhập

Đặt trước

Vị trí đầu

Có lượt mở

ĐANG GIỮ

Đặt trước nhận

FIFO theo thời điểm đặt. Nếu không có người chờ, bản quay về “Sẵn sàng”.

CHỜ XỬ LÝ

Hư hỏng

MẤT / THANH LÝ

Không lưu thông

21

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 22

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG

KHOA CÔNG NGHỆ THÔNG TIN 1

PHẦN III

THIẾT KẾ

HỆ THỐNG

•

Ứng dụng web Java theo mô hình 3 tầng

PTIT

•

Cơ sở dữ liệu MySQL, khóa và giao dịch

•

Bảo mật, phân quyền, mockup giao diện

## Slide 23

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Thiết kế kiến trúc ứng dụng ba tầng

13

PRESENTATION

BUSINESS

PERSISTENCE

→

→

JSP / View + Servlet điều hướng

Service nghiệp vụ + phân quyền + BR

DAO / JDBC + MySQL

STACK CÔNG NGHỆ ĐỀ XUẤT

Java 17 • Jakarta Servlet/JSP • Tomcat 10.1 • JDBC • MySQL 8

23

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 24

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Thiết kế cơ sở dữ liệu gồm 17 bảng

17

13

01

03

BẢNG THỰC THỂ

BẢNG LIÊN KẾT

BẢNG KỸ THUẬT

BanDoc, DauSach, BanSach, PhieuMuon, ChiTietMuon, DatTruoc, KhoanPhat…

tblDauSachTacGia giải quyết quan hệ nhiều–nhiều.

tblTaiKhoan, tblNhatKy, tblThongBao.

Thiết kế theo 3NF, giữ khóa ngoại và lưu số tiền tại thời điểm giao dịch.

24

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 25

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Toàn vẹn dữ liệu khi nhiều giao dịch cùng thao tác

17.4

CÁC RÀNG BUỘC

CƠ CHẾ THỰC THI

• Mỗi bản tối đa 1 lượt mượn đang mở.

• Tối đa 1 đặt trước đang giữ một bản.

• Bản giữ thuộc đúng đầu sách.

• Không xóa phiếu, lượt, biên lai.

• UNIQUE / FK / CHECK ở CSDL.

• Service khóa BanSach khi ghi.

• Kiểm tra lại trạng thái trong giao dịch.

• Rollback khi phát hiện xung đột.

Mục tiêu NFR05: hai giao dịch tranh cùng một bản → chỉ một giao dịch thành công.

25

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 26

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Phân quyền và bảo mật dữ liệu cá nhân

14

VAI TRÒ

QUYỀN TIÊU BIỂU

Bạn đọc

Chỉ xem lịch sử, nợ và đặt trước của chính mình

Thủ thư

Nghiệp vụ tại quầy, thẻ bạn đọc, kho sách

Quản lí thư viện

Duyệt miễn giảm, cấu hình BR và báo cáo

Quản trị viên

Tài khoản nhân viên và phân quyền

BCrypt + salt • HttpOnly/Secure/SameSite • kiểm tra quyền phía server • audit log

26

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 27

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Mockup giao diện tại quầy – Mượn và Trả

18.2

Nguồn: báo cáo Hình 18.2–18.3. Đây là ảnh thiết kế, không phải hệ thống đã triển khai.

![image26.png](Slide_QuanLyThuVien_files/image3.png)

![image35.png](Slide_QuanLyThuVien_files/image4.png)

UC08 • Quét thẻ, mã cá biệt, xác nhận lập phiếu

UC09 • Tính phạt, xác định nơi đặt sách sau trả

27

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 28

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Mockup cổng bạn đọc – Gia hạn và Đặt trước

18.3

Nguồn: báo cáo Hình 18.4; ảnh mô phỏng luồng sử dụng.

![image23.png](Slide_QuanLyThuVien_files/image5.png)

ĐIỂM THIẾT KẾ

• Tập trung thông tin đang mượn.

• Hiển thị lượt gia hạn còn lại.

• Hàng chờ theo đầu sách.

• Cảnh báo khi không đủ điều kiện.

28

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 29

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Truy vết yêu cầu đến thiết kế và kế hoạch kiểm thử

19–20

1

2

3

4

5

NC

F / UC

BR / NFR

Lớp / CSDL

TC

→

→

→

→

Nhu cầu

Tính năng

Quy tắc

Thiết kế

Kiểm thử

ĐÃ THỰC HIỆN TRONG BÁO CÁO

CẦN THỰC HIỆN KHI TRIỂN KHAI

Đặc tả, mô hình lớp, biểu đồ tuần tự, thiết kế CSDL và ma trận truy vết.

Chạy script SQL; test giao dịch; test đồng thời; đo NFR; kiểm thử khả dụng.

Các ca kiểm thử trong tài liệu là đề xuất, chưa có kết quả thực thi được cung cấp.

29

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 30

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Hạn chế, vấn đề mở và hướng phát triển

21.2

CÒN HẠN CHẾ

HƯỚNG TIẾP THEO

• Chưa có mã nguồn, CSDL chạy thử.

• Chưa xác nhận quy định thư viện thực tế.

• Chưa đo NFR theo quy mô giả định.

• NFR10 ngoại tuyến chưa hoàn thiện.

• Chỉ 5 UC được phân tích sâu.

• Xác nhận quy tắc PTIT, ngày nghỉ.

• Hoàn thiện các UC còn lại.

• Kiểm thử rollback, tranh chấp.

• Thử nghiệm với thủ thư, bạn đọc.

• Đánh giá mở rộng nhiều cơ sở.

30

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT

## Slide 31

![logo_right.png](Slide_QuanLyThuVien_files/image1.png)

Kết luận – giá trị của phương án thiết kế

KL

NHẤT QUÁN NGHIỆP VỤ

CÓ THỂ TRUY VẾT

BƯỚC TIẾP THEO

Tách Đầu sách / Bản sách / Lượt mượn.

BR, NFR và 5 UC chính đi xuyên các lớp thiết kế.

Có kiến trúc, dữ liệu và đầu vào lập trình/kiểm thử.

01

02

03

XIN CẢM ƠN THẦY VÀ CÁC BẠN!

31

INT1342 • QUẢN LÝ MƯỢN TRẢ SÁCH • THƯ VIỆN PTIT
