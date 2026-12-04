# BASE-02 — Phạm vi sản phẩm v1: điểm đo dùng chung

Ngày lập: **30/11/2026**, UTC+7. Đây là quyết định thiết kế để triển khai, không xác nhận các chức năng mới đã tồn tại trong code.

## 1. Yêu cầu đã xác nhận

- Người dùng muốn mô hình “bác sĩ tại gia”: người đến được nhập hồ sơ, không giới hạn thành viên một hộ gia đình.
- Người dùng chọn **người vận hành nhập và quản lý hồ sơ cho người đến đo**. Chưa làm màn hình tự đăng ký cho khách.
- Tạm giữ nguyên khả năng đo hiện tại để chuyển sang phát triển luồng sản phẩm. Đã có phiên nhận được chỉ số; độ ổn định vẫn hạn chế. Không đánh dấu phần đo đã nghiệm thu.
- Dự án nhóm 2 tiếp tục phát triển trên nền ESP32, cảm biến, raw/flash, MQTT, Atlas và app hiện có; không phân công nhiệm vụ theo người trong kế hoạch.

Tên làm việc: **Bác sĩ tại gia — Trợ lý ghi nhận sức khỏe tại điểm đo**. Tên học thuật đề xuất: **Hệ thống hỗ trợ đánh giá sức khỏe ban đầu dựa trên triệu chứng, chỉ số sinh lý và hồ sơ cá nhân tại điểm đo dùng chung**. Đây là nguyên mẫu hỗ trợ ghi nhận/tổng hợp, chưa có khả năng chẩn đoán được kiểm chứng.

Tên nhóm nhỏ chính thức chưa có thông tin; tạm dùng “Nhóm 2 — nhánh sức khỏe”. Không tự suy nhóm gốc là Nhóm 1 hoặc ghi Nhóm 1.2 khi chưa xác nhận.

## 2. Bảng quyết định DEC-01…09

“Chốt theo người dùng” là lựa chọn đã được xác nhận trong hội thoại. “Mặc định triển khai” là lựa chọn kỹ thuật có thể điều chỉnh sau, chưa phải cấu hình đã áp dụng lên dịch vụ.

| Mã | Quyết định v1 | Căn cứ / trạng thái |
|---|---|---|
| DEC-01 | Nhánh `codex/home-assessment`; HEAD `25787c08e7a31d6e296beb55bd17a2042a29cca0` chỉ là mốc quan sát. Tên nhóm và commit bàn giao giữa kỳ còn chờ; không dùng để tuyên bố tỷ lệ kế thừa. | Mặc định triển khai; phần hành chính chưa xác nhận, không chặn thiết kế ID/giao thức. |
| DEC-02 | Một điểm đo dùng chung, một ESP32, nhiều hồ sơ không cần quan hệ gia đình. Người vận hành hỗ trợ người đến. Luồng bảng hỏi đầu là nhóm triệu chứng hô hấp; phạm vi quy tắc dự kiến người từ 18 tuổi, dữ liệu không rõ tuổi/ngoài phạm vi vẫn ghi nhận nhưng không áp quy tắc tự động. | Điểm đo/người vận hành đã chốt theo người dùng. Luồng hô hấp kế thừa đề xuất, là mặc định sản phẩm, chưa là bảng hỏi lâm sàng đã duyệt. |
| DEC-03 | Khi chưa có người rà soát chuyên môn và bộ nguồn được kiểm tra: rule engine chỉ chạy `demo_only` trên hồ sơ giả. Hồ sơ thực được lưu lời khai và kết quả đo có giới hạn, chưa nhận kết luận bệnh/điều trị từ quy tắc thử. | Chưa có người rà soát; fallback cụ thể, không chặn làm hồ sơ/đo/lịch sử. |
| DEC-04 | Bản đầu dùng một ESP32 đang có trên máy người dùng; không đặt điều kiện mua thêm. Sản phẩm đích là cấu hình `HOME_ASSESSMENT`; bản hiện chạy vẫn phụ thuộc MPU, việc tách nằm ở FW-01. Chỉ một request đang sử dụng thiết bị. | Thiết bị hiện có được người dùng xác nhận. Quyền sử dụng độc quyền lâu dài chưa xác nhận; trước thử lỗi cần đảm bảo không có người khác vận hành. |
| DEC-05 | Boot bản HOME về idle, không tự gán người/đo. App tạo request; nút ngắn chỉ xác nhận request đang chờ, giữ khoảng 2 giây hủy request hiện tại. Không có request thì nút không tạo lượt có người. Hành vi SOS của bản wearable giữ riêng. | Mặc định triển khai; firmware hiện vẫn đo khi RESET, cần sửa tại FW-01…05. |
| DEC-06 | Người vận hành đăng nhập tài khoản điểm đo. Dùng `site_id` làm phạm vi dữ liệu, thêm actor/role; không dùng hộ gia đình hay dropdown hồ sơ làm xác thực. Bản đầu có operator và admin; khách đến không có quyền duyệt danh sách hồ sơ. | Vai trò người vận hành đã chốt. Cách đăng nhập v1: tài khoản cục bộ do admin tạo, mật khẩu băm, phiên đăng nhập có hạn; chưa có xác thực trong app hiện tại. |
| DEC-07 | Raw giữ cấu hình hiện tại (mặc định 7 ngày); assessment/kết quả/assignment 90 ngày; request/status/outbox 30 ngày sau terminal; audit tối thiểu 90 ngày. Hồ sơ tồn tại tới khi được admin xóa hoặc theo chính sách sau này; có thao tác ngừng sử dụng và xóa riêng. | Mặc định nội bộ để thiết kế, không phải yêu cầu pháp lý; chưa thay TTL hoặc xóa dữ liệu. Chi tiết bên dưới. |
| DEC-08 | Không bắt buộc nhiệt kế khác. MLX là nhiệt độ bề mặt. Có trường nhiệt độ tham chiếu nhập tay tùy chọn, tách nguồn, thiết bị/phương pháp và thời gian, không cộng offset cho MLX. | Mặc định triển khai; không suy sốt từ MLX hoặc từ trường nhập tay thiếu nguồn. |
| DEC-09 | Giữ broker/Atlas đang cấu hình cho baseline. Kiểm thử ghi dùng DB riêng `signal_lab_home_test`, site `TEST-SITE-01`, device `TEST-HOME-01` và hồ sơ giả; không tự đổi ID thiết bị thật hoặc tạo dịch vụ trong BASE-02. Không ghi URI/secret vào tài liệu. | Tên thử là mặc định dự kiến, chưa khởi tạo. Phân quyền/ACL được kiểm tra trước DATA/FW tích hợp. |

## 3. Luồng vận hành

```mermaid
flowchart TD
    A[Người vận hành đăng nhập điểm đo] --> B[Tìm mã hồ sơ hoặc tiếp nhận người mới]
    B --> C[Xác nhận đúng người và đồng ý lưu dữ liệu]
    C --> D[Tạo lượt đánh giá độc lập]
    D --> E[Ghi triệu chứng và hoàn cảnh]
    E --> F{Bộ quy tắc đã được rà soát và đúng phạm vi?}
    F -->|Chưa| G[Ghi nhận thông tin; không áp quy tắc thử cho người thật]
    F -->|Có| H[Sàng lọc trước đo theo bộ quy tắc được duyệt]
    H -->|Cần hỗ trợ ngay| X[Hiển thị hướng dẫn đã duyệt; không chờ cảm biến]
    H -->|Tiếp tục| I[Kiểm tra thiết bị và tạo yêu cầu đo]
    G --> I
    I --> J[Thiết bị xác nhận request; người vận hành xác nhận tại mạch]
    J --> K[Chờ tiếp xúc / thu / lưu / gửi / phân tích]
    K --> L{Có kết quả dùng được?}
    L -->|Thiếu hoặc không đạt| M[Giữ lượt lỗi; đo lại bằng request mới]
    M --> I
    L -->|Đạt một hoặc nhiều chỉ số| N[Hiển thị riêng chỉ số đạt và phần còn thiếu]
    N --> O[Lưu kết quả có phiên bản và xuất phiếu]
    O --> P[Kết thúc lượt; bỏ chọn hồ sơ trước người tiếp theo]
```

Một người có một `patient_id` và nhiều lần đến; mỗi lần đánh giá là `assessment_id` mới. Đo lại trong cùng lần đánh giá tạo `request_id` mới, không ghi đè lượt lỗi. Một request accepted tối đa gắn một `session_id` đã xác minh. Assessment không tự đổi người khi operator chọn hồ sơ khác.

## 4. Hồ sơ và tiếp nhận

- Trường tối thiểu: `patient_id` không mang ý nghĩa cá nhân, `site_id`, tên hiển thị, thông tin năm/ngày sinh nếu biết, cờ chưa biết, consent kèm thời gian và actor, trạng thái, version và thời gian tạo/sửa. Thiết kế cho nhiều người không có quan hệ gia đình.
- Tên được trùng. Trước mở lịch sử hoặc đo, operator đối chiếu mã hồ sơ và thông tin phân biệt với người đến. Tìm gần đúng chỉ gợi ý, không tự gộp hồ sơ.
- Người quay lại cung cấp mã hồ sơ hoặc được operator tìm/đối chiếu; không cần tạo tài khoản cá nhân trong v1. Không tìm thấy hoặc chưa xác minh thì xử lý như hồ sơ mới/chưa xác minh, không tự nối lịch sử.
- Chưa đồng ý lưu: không tạo hồ sơ sức khỏe lâu dài hoặc lượt đánh giá có định danh; có thể thoát hoặc xem màn hình minh họa được gắn nhãn riêng.
- Khi kết thúc/hủy lượt hoặc đổi người, xóa lựa chọn và form tạm trên UI; dữ liệu đã lưu chỉ thay đổi qua backend có quyền. Không để khách tiếp theo xem phiếu/lịch sử trên màn hình bỏ quên.

## 5. Màn hình và đầu ra bắt buộc

| Màn hình | Nội dung và hành vi |
|---|---|
| Đăng nhập | Tài khoản operator/admin, điểm đo hiện tại, đăng xuất/hết phiên; không nhận site_id tùy ý từ client. |
| Tiếp nhận / hồ sơ | Tìm, tạo, sửa, kiểm tra consent; xác nhận đúng người trước tạo lượt. Khách không tự duyệt danh sách. |
| Đánh giá mới | Hiển thị người hiện tại; lý do, triệu chứng, khởi phát (có unknown), diễn biến, ảnh hưởng sinh hoạt, hoàn cảnh và ghi chú. Bảng hỏi có version và trạng thái rà soát. |
| Tiến trình đo | Đang chờ xác nhận, chờ tiếp xúc, thu, gửi, phân tích, bận, lỗi, timeout và hủy. Phân biệt ACK gói với kết quả đã lưu. |
| Kết quả | Hiển thị riêng nhịp, SpO₂, nhiệt độ bề mặt; chỉ số thiếu giữ null. Có thời gian/nguồn/chất lượng/phiên bản và nhãn chưa hiệu chuẩn. Không gọi thiếu dữ liệu là bình thường. |
| Lịch sử người được chọn | Các assessment theo thời gian, gồm lượt lỗi/đo lại; không trộn theo tên hay thiết bị. Raw hết hạn thì thông báo không còn waveform. |
| Phiếu tóm tắt | HTML tải/in được, đúng người, triệu chứng và nguồn số đo; ghi phần thiếu, phiên bản và giới hạn. Xác nhận người trước export. Nội dung ghi chú được escape. |
| Quản trị / kỹ thuật | Tài khoản và quyền, hồ sơ ngừng sử dụng/xóa, phiên chưa gán, sửa gán có lý do/audit, trạng thái thiết bị. Không đưa thao tác kỹ thuật vào form tiếp nhận. |

Các tab lịch/nhắc theo thiết bị đang có vẫn được giữ cho hồi quy. Chưa biến chúng thành lịch theo người hoặc tự lấy raw mới để hoàn tất lịch người bất kỳ. BASE-02 không áp mẫu giao diện hay thay CSS; thiết kế hình thức thực hiện khi làm UI.

## 6. Quy tắc gán người và điều khiển cần DATA-01 cụ thể hóa

1. Backend lấy actor/site từ phiên đăng nhập; kiểm tra patient, assessment và device thuộc phạm vi được phép trước khi tạo request.
2. Claim thiết bị nguyên tử trước start. Hai trình duyệt cùng thao tác chỉ một request được chấp nhận; request còn lại nhận bận, không xếp hàng âm thầm.
3. Chỉ gửi ID kỹ thuật xuống ESP32; không gửi tên hoặc triệu chứng. Request/session mapping phải được lưu bền vững trên thiết bị hoặc đối soát theo metadata đã xác minh, không dựa vào giờ nhận hay “phiên mới nhất”.
4. Dữ liệu boot cũ, gửi muộn và phiên không có metadata hợp lệ vào diện chưa gán. Không tự gán cho người đang mở form. Admin sửa gán phải có bằng chứng, lý do và audit; raw không bị sửa.
5. Offline không nhận lượt mới có người. Request đã accepted trước mất mạng có thể lưu/gửi lại đúng định danh nếu manifest hợp lệ; backend đối soát trước khi cho thiết bị nhận người tiếp theo.
6. Hết lease không chứng minh thiết bị đã idle. Dùng trạng thái đối soát khi thiếu xác nhận; không giải phóng thiết bị chỉ nhờ TTL.
7. Hủy sau khi đã có raw giữ dấu vết và ánh xạ theo chính sách; không dùng dữ liệu đó tự hoàn tất một request khác.
8. `measurement_control/status/status_ack` là giao thức mới; `control/control_ack` hiện tại chỉ nhắc đo, không đổi ngầm thành start.
9. Hạn lệnh/xác nhận, thu tối đa 60 giây và lưu/gửi có budget riêng. DATA-01 phải đo/chốt từng pha; không lấy 15 giây làm timeout toàn bộ. BASE-02 không thay các thời hạn runtime.

## 7. Quyền và lưu giữ — mặc định thiết kế

| Vai trò | Quyền v1 |
|---|---|
| Operator | Tiếp nhận, sửa thông tin trong site có quyền, tạo/hủy lượt mình được phép xử lý, xem kết quả/lịch sử và xuất phiếu; mọi thao tác được kiểm tra ở backend. |
| Admin | Quyền operator; quản lý tài khoản/site, xử lý gán nhầm có audit, ngừng dùng/xóa hồ sơ, duyệt xóa dữ liệu. Không có quyền sửa raw để đổi kết quả. |
| Khách đến đo | Xác nhận thông tin và nhận phiếu qua operator; chưa có đăng nhập và tra cứu lịch sử tự phục vụ trong v1. |
| Dịch vụ collector/worker | Ghi raw/ACK và xử lý đúng collection/topic được cấp; không dùng mật khẩu tài khoản operator làm mật khẩu DB. |

Scope là `site_id` + role/quyền đối tượng; ID lạ phải bị từ chối ở backend. Test site thứ hai là ca kiểm tra cách ly, không mở rộng v1 thành vận hành nhiều điểm. Chưa có những quyền này trong app hiện hành; triển khai tại UI-01/DATA-06.

| Nhóm dữ liệu | Thời gian / hành vi dự kiến |
|---|---|
| Raw và processed | Giữ TTL cấu hình hiện hành; mặc định code 7 ngày. Không đổi hoặc chạy xóa trong BASE-02. |
| Assessment/kết quả/assignment | 90 ngày; assignment không bị xóa khi còn raw gắn người cần kiểm soát. Có metadata để hiểu kết quả sau khi waveform hết hạn. |
| Request/status/outbox terminal | 30 ngày sau terminal, giữ đủ lâu cho retry/đối soát; bản đang hoạt động hoặc chưa đối soát không bị TTL xóa. |
| Audit | Ít nhất 90 ngày, tối thiểu actor/action/ID/reason/time; hạn chế sao chép nguyên nội dung sức khỏe vào audit. |
| Hồ sơ / tài khoản | Tới khi admin xử lý ngừng dùng/xóa theo yêu cầu; consent và trạng thái có version. Không coi ẩn hồ sơ là đã xóa dữ liệu. |

DATA-06 phải triển khai purge có trạng thái và xử lý lỗi: chặn request mới của hồ sơ chờ xóa, đối soát lượt đang chạy, xóa các dữ liệu liên kết và raw thuộc hồ sơ đó khi xác định được, giữ audit tối thiểu không chứa lời khai. Không hứa xóa được phiếu người dùng đã tải về hoặc bản sao ngoài ứng dụng. Chính sách trên là mặc định nội bộ, chưa phải kết luận tuân thủ pháp luật.

## 8. Bảng hỏi và giới hạn kết quả

Nguồn dự kiến: [NICE NG237](https://www.nice.org.uk/guidance/ng237/chapter/Recommendations), [FDA — Pulse Oximeters](https://www.fda.gov/medical-devices/products-and-medical-procedures/pulse-oximeters). Ngày kiểm tra 30/11/2026: trang NICE trả 403 qua công cụ truy cập; chưa xác nhận toàn bộ nội dung hiện hành. Trang FDA đọc được và là căn cứ nêu giới hạn phép đo, không phải bộ quy tắc phân loại triệu chứng.

Chưa có người/biên bản rà soát chuyên môn. RULE-01 phải ghi nguồn/phần nội dung/version, người và ngày rà soát, phạm vi, cách xử lý unknown, bộ ca kiểm thử trước khi bật cho người thật. Cho tới đó, bảng hỏi là form ghi nhận và bộ quy tắc minh họa chỉ dùng dữ liệu giả. Không thêm ngưỡng chẩn đoán trong BASE-02.

Các nhóm ngoài phạm vi quy tắc người trưởng thành thông thường được đánh dấu rõ; vẫn có thể lưu lời khai nhưng không áp bộ quy tắc đó. Mất chỉ số hoặc số đo nguyên mẫu không đủ để đưa kết luận trấn an. MLX tiếp tục là nhiệt độ bề mặt; trường tham chiếu nhập tay lưu riêng `value/unit/source/method/measured_at/entered_by`, không thay thế raw MLX.

## 9. Ngoài phạm vi v1 và nghiệm thu

Ngoài phạm vi: tự đăng ký/tra cứu của khách, Internet công khai, nhiều điểm/thiết bị vận hành đồng thời, thanh toán/đặt khám, tích hợp hồ sơ bệnh viện, app native, chatbot chẩn đoán/kê đơn, AI phần trăm bệnh, GNSS và SOS của nhánh wearable. PDF và bảng hỏi thứ hai để sau; HTML in được là đầu ra v1.

Các ca bắt buộc cho nhiệm vụ triển khai sau:

| Ca | Kết quả cần đạt |
|---|---|
| Người mới A đến rồi B đến, không cùng gia đình | Tạo hai hồ sơ độc lập, cùng dùng thiết bị theo lượt. |
| A quay lại, hoặc A/B trùng tên | Xác minh đúng mã hồ sơ; không tự gộp và không tạo lịch sử lẫn nhau. |
| Hai browser đồng thời yêu cầu đo | Một accepted, một busy. |
| Phiên cũ về khi B đang chờ | Giữ ánh xạ cũ/chưa gán; không tự hoàn tất cho B. |
| Đo lỗi rồi đo lại | Cùng assessment, request mới, lưu cả hai lượt; chỉ số thiếu là null. |
| Nút/boot không có request | Không sinh lượt có người. |
| Operator sửa ID sang site khác hoặc chưa đăng nhập | Backend từ chối đọc/ghi/export. |
| Logout/kết thúc lượt rồi tiếp nhận người sau | Form/cache/lựa chọn được dọn; không rò phiếu người trước. |
| Rule chưa rà soát hoặc người ngoài phạm vi | Ghi nhận/hiển thị giới hạn, không áp quy tắc thử vào người thật. |
| Raw hết hạn; hồ sơ ngừng dùng; hồ sơ yêu cầu xóa | Hành vi riêng, thông báo rõ; không hứa waveform còn tồn tại hay coi ẩn là purge. |

Các ca trên mới là tiêu chí thiết kế, chưa được đánh dấu PASS. Không sử dụng các số liệu đã thu của người dùng làm hồ sơ giả trong repo.

## 10. Bàn giao BASE-02

Đã có quyết định để DATA-01 thiết kế schema/giao thức theo `site_id`, actor operator/admin và định danh patient/assessment/request/session. Chưa tạo collection, tài khoản, ACL, UI hoặc lệnh điều khiển mới. Firmware/phân tích/collector đang chạy không đổi trong công việc này.

BASE-01 vẫn DOING vì chưa xác nhận mốc giữa kỳ và các mục môi trường còn mở. BASE-02 được đưa REVIEW về nội dung, chưa DONE theo quy ước phụ thuộc. Tên nhóm chính thức, mốc kế thừa, người rà soát và ngày dùng mạch lâu dài chưa được xác nhận; các phương án tạm đã ghi cụ thể nên có thể tiếp tục phần thiết kế độc lập của DATA-01. Chưa đánh dấu M0/M1 hoặc cả sản phẩm hoàn thành.
