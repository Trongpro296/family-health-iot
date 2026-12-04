# Kết nối và khởi tạo Atlas An Tâm — 02/12/2026

Người dùng đã tạo ba role/user riêng và điền ba URI trong health_portal/.env.

## Đã thực hiện

- Kết nối cả ba user: ping PASS, username đúng app/service/schema, đúng cluster.
  App/service đọc được tài nguyên được phép; schema liệt kê được collection.
  Mỗi user chỉ trả về custom role riêng, không còn atlasAdmin trong kết quả kiểm tra.
- Đích `antam_home` ban đầu có 0 collection. Dùng riêng schema credential chạy
  provision: **37 collection** cùng index được khởi tạo thành công.
- Không in URI/mật khẩu. Không sửa database cũ hoặc bật control/lifecycle.
- Chưa tạo site/admin/operator thật: cần người dùng đặt mật khẩu ứng dụng tại
  prompt cục bộ, khác mật khẩu database user Atlas.

## Chuẩn bị để người dùng hoàn tất

- `health_portal/initialize.py` và `initialize.bat`: bootstrap site/accounts/device
  trong một transaction. URI quản trị cũ chỉ đọc khi có --use-legacy-admin;
  không lưu vào cấu hình runtime mới. Có lựa chọn nhập URI tạm bằng prompt ẩn.
- Mật khẩu admin/operator nhập ẩn và xác nhận; chỉ hash scrypt đi vào DB.
- Đích database bị khóa `antam_home`, yêu cầu schema và flags tắt. Chạy lại không
  tạo trùng hoặc reset account; foreign device/site làm transaction thất bại.
- HEALTH_SITE_ID chỉ được ghi vào cấu hình sau bootstrap thành công.
- 4 kiểm thử initializer PASS trên Mongo giả. Không có account thật được tạo
  trong kiểm thử, không gửi MQTT/lệnh thiết bị.

Metadata/log ignored: `iot_lab/data/antam-atlas-role-check.json`,
`antam-initialization.json`, `antam-initializer-tests.log`.

Chờ người dùng chạy initialize.bat và nhập mật khẩu; sau đó cần xác minh bằng
credential app/service và restart website. MQTT service/ACL và thử phần cứng vẫn
là phần mở của FW-05; chưa chuyển nhiệm vụ sang DONE.

## Sửa AccessDenied khi người dùng chạy initializer

- Xác nhận bằng đọc Atlas: site đích/admin/operator chưa tồn tại, do transaction
  khởi tạo lỗi đã rollback; không có tài khoản bị tạo dở.
- Nguyên nhân: initializer gọi HealthAuth.login/resolve trước commit. Những hàm
  này đọc user/session ngoài transaction nên không nhìn thấy dữ liệu vừa tạo.
- Sửa initializer dùng Actor tin cậy chỉ trong công cụ provisioning, kiểm tra
  admin và hash trên cùng session; giữ nguyên giao dịch atomic. Không thay đổi
  cơ chế xác thực hoặc quyền của website. Retry vẫn kiểm tra mật khẩu admin/operator,
  không reset mật khẩu đã có.
- 7 kiểm thử initializer PASS. Kiểm tra Atlas thật bằng user/site giả trong một
  transaction: bản sửa tạo đủ dữ liệu trong transaction; luồng login cũ tái hiện
  AccessDenied; abort bắt buộc rồi xác nhận site/user thử không còn tồn tại.
- Log ignored: `antam-initializer-transaction-tests.log`,
  `antam-initializer-atlas-rollback.json` trong `iot_lab/data/`.
- Chưa tạo tài khoản vận hành thật; người dùng cần mở lại initialize.bat và nhập
  mật khẩu tại máy để hoàn tất. Không cần gửi mật khẩu hoặc tạo lại role Atlas.

## Người dùng đã chạy khởi tạo thành công

- Đã xác minh bằng credential app: site tồn tại, enabled/auth_initialized=true;
  antam_admin và antam_operator đều enabled/login_enabled=true; esp32-01 đã đăng ký
  đúng site, enabled và mode HOME_ASSESSMENT. HEALTH_SITE_ID đã có trong cấu hình.
- Khởi chạy lại website bằng profile An Tâm để nạp site thật. Control/lifecycle
  vẫn false, collector HOME chưa chạy và không gửi lệnh đo.
- Phát hiện quyền còn thiếu trong ma trận/hướng dẫn service trước: `devices` cần
  find/update để worker đọc registry và cập nhật quan sát thiết bị. Atlas service
  hiện bị từ chối đọc collection này (OperationFailure code 8000), trong khi app
  đọc registry được. Đã cập nhật security_roles.py và JSON ma trận, chờ người dùng
  thêm nhóm find/update trên antam_home.devices vào antam_service_role trong Atlas.
- Thiếu quyền service không chặn trang đăng nhập/hồ sơ bằng app credential, nhưng
  phải khắc phục trước khi bật worker điều phối/đo thật. Chưa nâng trạng thái FW-05.
