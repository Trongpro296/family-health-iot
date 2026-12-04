# UI-01 — Tiếp nhận, hồ sơ và xác thực v1

Ngày thực hiện: **01/12/2026 (UTC+7)**. Trạng thái **REVIEW**: đã có mã, giao diện chạy và bằng chứng kiểm thử; chưa nghiệm thu với tài khoản/role Atlas vận hành thật.

## Mở giao diện

- Chạy `iot_lab/run_reception.bat`, mở **http://127.0.0.1:8502**.
- Trên máy hiện tại đã khởi chạy bản này. Chọn **Xem bản minh họa** để thử ngay với ba hồ sơ giả, gồm hai người cùng tên nhưng khác năm sinh và mã.
- Mỗi phiên trình duyệt minh họa có Mongo giả riêng trong RAM, dùng cùng HealthAPI/repository. Đóng/tải lại phiên có thể mất dữ liệu minh họa; không lưu vào Atlas.
- Giao diện đo cũ tại cổng 8501 và collector vẫn dùng luồng hiện có. UI-01 tạo lượt tiếp nhận **nháp**; chưa gửi lệnh đo và chưa cung cấp bảng hỏi UI-02.

## Những gì đã triển khai

1. Đăng nhập operator/admin theo điểm đo do máy chủ cấu hình; không tự chọn site/Actor từ trình duyệt. Đăng xuất xóa token, hồ sơ và nội dung form khỏi state của phiên.
2. Danh sách tối đa 50 hồ sơ mỗi lần tìm; tìm tên đầy đủ hoặc mã hồ sơ đầy đủ. Tên được chuẩn hóa, không tìm mờ/chứa một phần tên trong phiên bản này. Có trạng thái không tìm thấy và tùy chọn xem hồ sơ ngừng dùng.
3. Tạo/sửa tên hiển thị, năm sinh hoặc ngày sinh chính xác; cho phép chưa rõ thông tin sinh và hiển thị cảnh báo. Không tự suy ra ngày sinh. Tạo hồ sơ cần đồng ý lưu.
4. Người trùng tên vẫn có mã riêng. Hồ sơ đang chọn hiển thị mã đầy đủ; phải đối chiếu/xác nhận trước khi tạo lượt nháp, kèm lý do đến ghi nhận.
5. Đổi người hoặc kết thúc tiếp nhận dọn nội dung form/xác nhận của người trước. Lượt đã lưu giữ nguyên chủ trong database, không được gán lại theo lựa chọn trên màn hình.
6. Sửa dùng optimistic version; hồ sơ đổi ở nơi khác phải tải lại. Backend kiểm tra phiên bản đã xác nhận trước khi tạo lượt.
7. Tạo hồ sơ/lượt có operation ID: gửi lại cùng ý định trả về cùng bản ghi trong thời gian giữ receipt (TTL một ngày), khác nội dung bị từ chối. Receipt không chứa nội dung hồ sơ, chỉ digest, ID đích và metadata; được dọn cùng graph khi purge.
8. Không hiển thị thành công khi lưu lỗi. Khi chưa biết thao tác trước đã commit hay chưa, giữ operation ID để thử lại thay vì tạo bản ghi mới.
9. Guard 30 giây kiểm tra phiên và quyền, không gia hạn idle. Hết idle 15 phút hoặc bị thu hồi quyền sẽ dọn màn hình ở lần kiểm tra/rerun tiếp theo. Không cam kết dọn đúng thời điểm nếu trình duyệt ngủ/ngắt kết nối.

## Thiết kế

Áp dụng skill **awesome-design-md** đã cài, chọn reference **Mercury** và điều chỉnh cho Signal Lab: nền sáng, sidebar mực đậm, indigo, thẻ bo góc, font hệ thống. Quy tắc thiết kế ở `iot_lab/DESIGN.md`; không sao chép logo/tài sản thương hiệu. Nội dung người dùng được escape trước khi chèn HTML.

Đã xem trực tiếp bằng trình duyệt ở **1105 × 840** và **390 × 844**: màn hình đăng nhập, danh sách, hồ sơ, xác nhận và lưu lượt minh họa. 390px không tràn ngang (`scrollWidth = innerWidth = 390`); cột được xếp dọc. Tab đến nút tìm kiếm có viền focus 3px. Sửa độ mờ caption để tên điểm đo/vai trò dễ đọc. Chưa thực hiện audit WCAG toàn diện, kiểm thử screen reader hoặc máy điện thoại thật.

## Kiểm thử thực tế

- **212 test PASS**: hồi quy nền hiện tại + DATA-01…06 + window PPG v2 + 16 test UI-01 (11 AppTest và 5 backend). Các test firmware adaptive cũ không chạy trong suite này vì người dùng đã khôi phục luồng nền; không coi chúng là PASS.
- AppTest: trước đăng nhập không lộ danh sách; hai người trùng tên; consent; tạo/sửa; CAS stale; xác nhận trước tạo lượt; đổi người không đổi chủ; logout; idle expiry; chặn ID khác site; tìm tên/ID; lỗi kết nối giữ ý định, không báo thành công; minh họa khi thiếu cấu hình.
- Backend: retry hồ sơ/lượt không tạo trùng, không gán sang người khác; phiên bản xác nhận cũ bị chặn; timer không gia hạn idle; hai phiên minh họa không chia sẻ token hoặc dữ liệu.
- **6 nhóm Atlas PASS** trong `signal_lab_home_test`, dữ liệu giả: auth/site; hai lệnh tạo đồng thời cùng operation chỉ có một hồ sơ/một audit; trùng tên khác ID; retry lượt/không đổi người; chặn sửa và xác nhận cũ; logout thu hồi token. Không gửi MQTT/lệnh thiết bị. Tài khoản ứng dụng giả đã vô hiệu hóa, phiên đã revoke trong cleanup.
- Log local (ignored): `iot_lab/data/ui01-regression.log`, `iot_lab/data/ui01-atlas-check.json`; báo cáo Atlas chỉ chứa trạng thái/nhóm kiểm thử, không chứa mật khẩu.

Chạy lại từ thư mục gốc dự án:

```powershell
.\iot_lab\.venv-home\Scripts\python.exe -B iot_lab/tests/run_data06_regression.py
.\iot_lab\.venv-home\Scripts\python.exe -B iot_lab/tests/run_ui01_atlas.py --run
```

Lệnh Atlas giới hạn cứng database test và hostname đã biết, tạo dữ liệu giả mới và vô hiệu hóa tài khoản giả khi kết thúc. Không dùng lệnh này làm provisioning cho môi trường thật.

## Cấu hình vận hành thật còn thiếu

Đăng nhập thật hiện bị vô hiệu hóa vì `MONGO_APP_URI`/`HEALTH_SITE_ID` chưa được cấu hình. Không dùng ngầm URI collector để thay app URI.

1. Chốt một điểm đo có `site_<32 ký tự hex>` đã lưu trong `sites`, trạng thái enabled; provision schema bằng công cụ DATA-06 với credential schema riêng.
2. Tạo/cập nhật quyền database app theo `contracts/security-v1/mongodb-role-matrix.json`, bao gồm collection `app_operations` mới. Đây là ma trận trung lập nhà cung cấp, không phải payload Atlas API. Credential app không dùng cho runtime collector/provisioner.
3. Cấp tài khoản ứng dụng operator/admin theo điểm đo bằng HealthAuth qua quy trình quản trị tin cậy. Tài khoản ứng dụng này khác database user trong Atlas; không nhập database password vào form đăng nhập.
4. Điền riêng `MONGO_APP_URI`, `MONGO_DB`, `HEALTH_SITE_ID` trong `.env` trên máy; không commit hoặc gửi mật khẩu qua chat. Restart reception để nạp cấu hình mới. Không cần bật measurement control/lifecycle để thử riêng UI-01.
5. Nghiệm thu tạo A/B, hai tên giống nhau, logout/đổi tài khoản và phân quyền với cấu hình thực. Khi đạt mới chuyển UI-01 sang DONE.

UI-02 tiếp tục từ lượt nháp này để khai triệu chứng/bảng hỏi. UI-03 mới nối yêu cầu đo và tiến trình; hiện chưa có thao tác đo thật trong reception.
