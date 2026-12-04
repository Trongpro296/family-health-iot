# An Tâm — website riêng của dự án

**Bản trải nghiệm cập nhật 04/12/2026:** release `055cbca68987185a` đang dùng tại 8600. Đã làm gọn chữ, tăng cỡ chữ và bố cục kết quả; có trạng thái Website/Bộ kết nối/ESP32. Collector hiện có khóa chống chạy trùng và heartbeat local; không cần thêm cấu hình. [Thay đổi và kiểm chứng](frontend/docs/evidence/USABILITY_2026_12_04/README.md). Các release và kết quả R18 dưới đây là mốc bàn giao trước cập nhật này.

## Theo dõi gia đình — cập nhật 02/12/2026

Website đang dùng đã có: thẻ chọn thành viên ngay trang chủ; **Đo định kỳ** không
bắt buộc bảng hỏi hô hấp; nhánh **Ghi nhận tình trạng** giữ bảng hỏi cũ; màn hình đo
tập trung; kết quả gọn với đồ thị mở khi cần; nhật ký sau đo; lịch sử từng thành viên
lọc theo ngày và phân trang 5 kết quả; biểu đồ thay đổi theo thời gian; lịch nhắc;
trang Hiểu kết quả và Dữ liệu & quyền (xuất JSON, gửi yêu cầu xóa).

Lịch nhắc lưu theo thành viên trong Atlas nhưng **chỉ hiện khi đăng nhập và mở
website**, có để sau 15 phút/bỏ nhắc hôm nay; không tự phát lệnh đo hoặc còi MQTT.
Yêu cầu xóa chưa phải đã xóa: operator gửi yêu cầu, admin phê duyệt, tác vụ lifecycle
xử lý sau đối soát. Không tự bật `HEALTH_LIFECYCLE_ENABLED` trong đợt này.

Các tài khoản cùng site vẫn có quyền xem theo phân quyền hiện hành; chưa có quyền
riêng cho từng thành viên. Backend dùng collection hiện có, không cần tạo lại DB.
Phiên cũ không bị sửa sang biểu mẫu mới. Xem [minh chứng và API gia đình](../docs/THEO_DOI_GIA_DINH_DAY_DU_V1.md).

Frontend **An Tâm · Theo dõi sức khỏe gia đình** hiện đã ghép React build với Python
tại **http://127.0.0.1:8600/** trong R17. React/API cùng origin, dùng tài khoản và
cookie hiện hành. Bản HTML gia đình trong `public/` được giữ để rollback; không dùng
Signal Lab. [Cách chuyển/rollback](FRONTEND_SWITCH.md) · [Minh chứng R17](frontend/docs/evidence/R17/README.md).

## Chạy trên máy hiện tại

Mở **health_portal/run.bat** (React mặc định từ R18; `run_react.bat` cũng tương đương), hoặc từ gốc dự án:

```powershell
.\iot_lab\.venv-home\Scripts\python.exe -B health_portal/server.py --port 8600 --frontend react --snapshot --require-idle
```

Build bằng `npm ci` và `npm run build` trong `health_portal/frontend` trước khi chạy React.
`run.bat` mở React có snapshot/idle guard; **run_legacy.bat** là lựa chọn rollback có guard. CLI không truyền `--frontend` vẫn legacy để tương thích script cũ.
Website chỉ lắng nghe loopback trên máy này. Sau khi server đã chạy, mở URL trên.
Nếu cổng 8600 đã được sử dụng, không mở server thứ hai; kiểm tra cửa sổ đang chạy.
Đổi cổng bằng `--port` khi cần, tránh 8601 đang dành cho fixture RAM. Để dừng instance mở bằng BAT, Ctrl+C
trong cửa sổ đó. Instance được khởi chạy nền trong lần triển khai có thông tin PID
ở `iot_lab/data/antam-runtime.json`; xác minh đúng tiến trình trước khi dừng.

Trên máy mới, tạo môi trường Python riêng rồi cài `health_portal/requirements.txt`.
Mã backend dùng lại các module nghiệp vụ trong `iot_lab`, nên giữ nguyên cấu trúc
thư mục dự án. Website không import `web.py`, `reception.py`, `dashboard_ui.py`,
không cần mở hai trang Streamlit trước để sử dụng.

## Bàn giao React R18

[Hướng dẫn dùng hằng ngày](HUONG_DAN_SU_DUNG.md) · [Minh chứng](frontend/docs/evidence/R18/README.md) · [Mục còn nghiệm thu/nâng cấp sau](frontend/docs/11_BAN_GIAO_VA_BACKLOG.md).

Release **dc2acf2fb62d6238** đã chạy cùng API Python ở 8600; giao diện INFINITY v3 / Roboto Slab. Tám mục và hai nhánh được thử trên build Python/RAM; React 83/83, API E2E 13/13, portal/static 37 PASS + 1 SKIP Windows. Login production đã hiện form nhưng chưa nhập credentials thật; HOME thật và native zoom còn REVIEW. Không dùng dữ liệu giả để tuyên bố nghiệm thu phần cứng.

## Các chức năng đã chạy

- Đăng nhập operator/admin bằng tài khoản ứng dụng theo điểm đo khi được cấu hình.
- Bản minh họa dùng Mongo giả trong RAM, **riêng cho từng cookie phiên**. Ba hồ sơ
  giả, gồm hai tên giống nhau, và một thiết bị mô phỏng `TEST-HOME-DEMO` chạy qua
  đúng pipeline `MeasurementService`/`MeasurementStatus`/`MeasurementResults`. Đăng
  xuất hoặc restart dịch vụ sẽ mất quyền truy cập phiên minh họa đó; không ghi dữ
  liệu này lên Atlas.
- Tổng quan; tìm tên đầy đủ/mã; tạo/sửa hồ sơ, năm/ngày sinh hoặc chưa rõ; consent.
- Tạo lượt nháp sau khi xác nhận đúng người; chống gửi trùng và kiểm tra phiên bản.
- **UI-02 + RULE-01:** khai thời điểm khởi phát (`Chưa rõ`, ngày, hoặc ngày giờ UTC+7),
  diễn biến, mức ảnh hưởng, ghi chú; bảng hỏi nhánh `respiratory-intake-draft-v1` với
  lựa chọn Có / Không / Chưa rõ (cắt nhánh ẩn khi đổi lựa chọn, giữ chế độ minh họa
  chưa rà soát); lưu nháp để tải lại/tiếp tục không mất câu trả lời; màn hình rà soát
  trước khi xác nhận hoặc hủy lượt.
- **UI-03:** xem trạng thái thiết bị (`last_seen`/`observed_at`, cảnh báo stale >15s),
  gửi lệnh `probe` kiểm tra thiết bị, tạo yêu cầu đo qua `MeasurementService` với token
  chống trùng, theo dõi tiến trình từng pha, hủy có đối soát (không tự báo đã hủy), đo
  lại tạo request mới và giữ các lượt lỗi/hủy cũ, không lộ người đang dùng khi bận và
  không cho gán tay phiên mới nhất.
- Danh sách lượt theo người; chọn lượt để đọc kết quả DATA-05 đã lưu đúng scope.
  Chưa có kết quả thì hiển thị rõ lý do, không dùng raw mới nhất để tự gán.
- Khi chưa cấu hình `MONGO_APP_URI`, `HEALTH_SITE_ID`, tài khoản HealthAuth,
  `MEASUREMENT_CONTROL_ENABLED=true` và firmware `HOME_ASSESSMENT`, website báo rõ trạng
  thái tắt điều khiển thật trên giao diện vận hành.

## Cấu hình dữ liệu thật

**Chỉ điền `health_portal/.env`.** Website, collector HOME và các lệnh quản trị
An Tâm dùng profile `antam`; không đọc `iot_lab/.env`, không kế thừa biến môi
trường chung `MONGO_*`/`MQTT_*` của công cụ cũ. File cũ giữ nguyên.
Mẫu điền tại `health_portal/.env.example`; file thật `.env` đã bị Git ignore.

- `MONGO_APP_URI`: credential database app riêng theo DATA-06.
- `MONGO_DB`: database của dự án.
- `HEALTH_SITE_ID`: site đã được provision và bật.
- Tài khoản ứng dụng operator/admin đã được cấp qua HealthAuth.
- `MONGO_SERVICE_URI`: credential database service cho collector HOME.
- `MONGO_SCHEMA_URI`: credential chỉ dùng khi chủ động provision schema.
- `MQTT_HOST`, `MQTT_PORT`, `MQTT_USER`, `MQTT_PASSWORD`: broker và tài khoản
  service riêng; `MQTT_CLIENT_ID=antam-collector-01`, không dùng client ID công cụ cũ.
- `MQTT_CA_FILE=certs/mqtt-ca.pem`: đường dẫn tương đối tính từ `health_portal`.
  CA công khai hiện có đã được sao chép riêng nếu file nguồn tồn tại; không chép
  username/password hoặc URI của công cụ cũ sang đây.

Mật khẩu đăng nhập website **khác** mật khẩu database user Atlas. Website không
tự dùng URI của collector khi app URI chưa cấu hình. Khi thiếu cấu hình, nút đăng
nhập thật bị vô hiệu hóa; nút minh họa vẫn dùng được. Restart server sau khi đổi env.
Không điền URI/mật khẩu vào frontend, URL, README hoặc commit.

Hai cờ `MEASUREMENT_CONTROL_ENABLED=false` và `HEALTH_LIFECYCLE_ENABLED=false`
được giữ nguyên trong file mới. `MONGO_URI` để trống: runtime An Tâm yêu cầu
credential app/service/schema đúng vai trò, không fallback sang collector cũ.

### Chạy và kiểm tra bằng cấu hình riêng

Từ gốc dự án:

```powershell
# Chỉ in nguồn cấu hình và trạng thái đã điền, không in credential.
.\iot_lab\.venv-home\Scripts\python.exe -B health_portal/manage.py config

# Kiểm tra readiness chỉ đọc; thêm --mongo khi đã điền service URI/site.
.\iot_lab\.venv-home\Scripts\python.exe -B health_portal/manage.py readiness --device-id esp32-01

# Kiểm tra MQTT thật sau khi đã tạo tài khoản service/ACL và điền cấu hình.
.\iot_lab\.venv-home\Scripts\python.exe -B health_portal/manage.py mqtt --home

# Chỉ provision khi có schema credential và site ID cụ thể đã chốt.
# Thay site_<32hex> bằng mã site hợp lệ trước khi chạy.
.\iot_lab\.venv-home\Scripts\python.exe -B health_portal/manage.py provision --site-id "site_<32hex>" --apply
```

Website: `health_portal/run.bat`. Collector HOME: `health_portal/run_collector.bat`
hoặc `python health_portal/worker.py`. Collector HOME dùng `MONGO_SERVICE_URI`
kể cả khi cờ điều khiển tắt, không tự provision schema. File `iot_lab/run_collector.bat`
và lệnh chạy trực tiếp `iot_lab/collector.py` mặc định vẫn là profile cũ.
Chưa khởi chạy collector HOME hoặc kết nối MongoDB/MQTT thật trong lần tách cấu hình.

Các entry point An Tâm tự chọn profile trước khi import backend. Không import
website vào một tiến trình đã nạp config cũ; trường hợp đó bị từ chối để tránh
trộn credential. Khi cần override qua process env, dùng tiền tố `ANTAM_`, ví dụ
`ANTAM_MONGO_DB`; không dùng generic `MONGO_DB`. `ANTAM_ENV_FILE` là đường dẫn
file riêng tùy chọn cho triển khai/kiểm thử; mặc định luôn là `health_portal/.env`.

ESP32 vẫn dùng `firmware/HealthRawDirect/MqttCloud.h` (tài khoản thiết bị) và
`WiFiConfig.h`; chúng không tự đọc `.env`. Không sửa firmware/credential trên mạch
trong lần tách cấu hình này.

HealthAPI/repository thực thi quyền phía server. Lược đồ và role phải được
provision qua DATA-06, bao gồm `app_operations`. Runtime website không tự cấp
quyền, tạo account thật hoặc chạy migration. Chi tiết: tài liệu UI-01/DATA-06.

## Session và giới hạn triển khai

### Khởi tạo điểm tiếp nhận và tài khoản website lần đầu

Sau khi schema đã provision thành công, mở `health_portal/initialize.bat`.
Script dùng URI quản trị trong file cũ **một lần, chỉ trong RAM**, để tạo dữ liệu
khởi tạo trong `antam_home`. Không chép URI quản trị vào file cấu hình An Tâm;
không dùng credential schema để ghi user/site.

Nhập mật khẩu tự chọn cho `antam_admin` và `antam_operator`, không để trống,
nhập lại để xác nhận. Theo yêu cầu ngày 02/12/2026, đã bỏ mức tối thiểu 12 ký tự;
mật khẩu ngắn hoặc chỉ gồm số được chấp nhận. Giới hạn kỹ thuật tối đa 128 ký tự
và không chứa NUL được giữ. Khi gõ không hiện ký tự là bình thường. Không gửi
mật khẩu vào chat. Mật khẩu được băm scrypt trong database, không lưu plaintext.

Trong một transaction, công cụ tạo/kiểm tra site, admin/operator và đăng ký
`esp32-01` ở chế độ HOME. Chạy lại với đúng tài khoản/mật khẩu cũ không tạo trùng
hoặc reset mật khẩu; thông tin không khớp thì từ chối. Chỉ database `antam_home`
được chấp nhận; điều khiển/lifecycle phải đang tắt. Không gửi MQTT/lệnh đo.

Sau thành công, script điền `HEALTH_SITE_ID` vào `health_portal/.env` và chỉ ghi
metadata không có mật khẩu vào `iot_lab/data/antam-initialization.json`.
Restart website để nạp cấu hình mới rồi đăng nhập bằng tài khoản ứng dụng vừa
tạo. Nếu không muốn dùng URI quản trị cũ, chạy `initialize.py --apply` (không có
`--use-legacy-admin`) và nhập URI quản trị tạm trực tiếp tại prompt ẩn.

Công cụ chưa tạo tài khoản thật cho đến khi người dùng tự chạy và nhập mật khẩu.
`test_initialize.py` có 7 ca PASS trên DB RAM, gồm bootstrap/hash/role/device,
retry không tạo trùng/reset, chặn DB khác, chặn thiếu schema/mật khẩu không hợp lệ
và khởi tạo/đăng nhập thành công với mật khẩu ngắn. Bổ sung kiểm tra không đăng
nhập trước commit và retry sai mật khẩu admin không reset account.

Đã khắc phục lỗi AccessDenied ở lần bootstrap đầu: login thông thường đọc ngoài
transaction nên không thấy tài khoản mới chưa commit. Initializer hiện dùng
Actor quản trị tin cậy trong transaction, đọc/kiểm tra tài khoản với cùng session;
đăng nhập website chỉ thực hiện sau commit. Đã tái hiện lỗi cũ và kiểm chứng bản
sửa trên transaction Atlas thật, sau đó abort toàn bộ dữ liệu thử; không giữ lại
site hoặc user thử. Người dùng gặp lỗi trước đó cần mở lại initialize.bat.

- Cookie ID ngẫu nhiên, HttpOnly/SameSite=Strict; bearer backend chỉ giữ ở server,
  không vào JavaScript/localStorage. CSRF token ở RAM của trang; kiểm tra Host/Origin.
- Session guard 30 giây không gia hạn idle 15 phút; tuyệt đối 8 giờ theo HealthAuth.
  Chưa thể xác minh phiên thì dọn giao diện và yêu cầu đăng nhập lại. Trình duyệt
  ngủ/ngắt kết nối có thể trì hoãn việc dọn màn hình đến lần hoạt động tiếp theo.
- Frontend escape nội dung người dùng; CSP cùng nguồn; chỉ phục vụ file static
  allowlist. API không công khai Actor/site override, raw, export, purge hoặc MQTT.
- Server session giữ trong RAM, restart buộc đăng nhập lại. Đây là **ứng dụng
  localhost**, chưa phải server production/LAN/Internet. Chưa có HTTPS, reverse
  proxy hay nhiều worker; không đổi bind thành 0.0.0.0 để công khai trực tiếp.

## Kiểm thử

```powershell
node --check health_portal/public/app.js
.\iot_lab\.venv-home\Scripts\python.exe -B -m unittest discover -s health_portal -p test_server.py -v
.\iot_lab\.venv-home\Scripts\python.exe -B -m unittest discover -s iot_lab/tests -p test_questionnaire_rules.py -v
```

11 kiểm thử HTTP trong `test_server.py` PASS (gồm luồng UI-02 nhập/lưu nháp/cắt nhánh
ẩn/tải lại/xác nhận và luồng UI-03 kiểm tra thiết bị/bận không lộ tên/hủy đối soát/đo
lại tín hiệu kém rồi tốt) và 5 kiểm thử `test_questionnaire_rules.py` PASS. Toàn bộ
dùng dữ liệu giả và localhost, không kết nối Atlas/MQTT hay ESP32 thật.

Ở lần cập nhật ngày 01/12/2026 cho UI-02/UI-03, Chrome DevTools chưa kết nối được
(`DevToolsActivePort` không tồn tại) nên chưa chụp kiểm tra trực quan bản mới trong
trình duyệt; đã xác minh endpoint sống tại `http://127.0.0.1:8600/api/bootstrap`.
Không tuyên bố đã thử trên điện thoại vật lý, firmware HOME thật hoặc tài khoản production.

## Cấu trúc

```text
health_portal/
  public/index.html   trang HTML và dialog hồ sơ
  public/style.css    nhận diện/responsive riêng
  public/app.js       điều hướng, biểu mẫu, API client
  public/mark.svg     logo riêng
  server.py          API HTTP cùng nguồn và static server
  test_server.py     kiểm thử HTTP tích hợp
  run.bat            khởi chạy trên Windows
```
