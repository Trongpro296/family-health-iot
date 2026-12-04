# Liên kết Telegram

Bot: `@antam_family_bot`. Cấu hình bằng `setup_telegram.bat`; token chỉ nằm trong `.env`.

## Kết nối ngay trong hồ sơ

- Hồ sơ mới: **Thành viên → Thêm thành viên → Kết nối Telegram sau khi tạo hồ sơ**. Lưu hồ sơ xong, website mở QR. Nếu kết nối lỗi, có thể thử lại mà không tạo thêm hồ sơ.
- Hồ sơ đã có: chọn thành viên, vào **Thông báo Telegram → Kết nối Telegram**.
- Người nhận quét QR hoặc mở liên kết bằng Telegram cá nhân, bấm **Start**, rồi **Xác nhận nhận thông báo**. Website tự cập nhật trạng thái. Có thể gửi thử hoặc ngắt kết nối trong hồ sơ.
- Liên kết có hạn 15 phút. Chỉ gửi thử sau khi người nhận đã xác nhận. Tạo hồ sơ không bắt buộc liên kết Telegram.

Chạy `run_telegram.bat` để nhận xác nhận và gửi nhắc nền. Giữ chương trình chạy và máy có Internet; không cần chạy thêm bộ nghe riêng. Sau khi khởi động lại máy, chạy lại file này.

Phương án dòng lệnh dự phòng trên máy vận hành (dừng bộ Telegram đang chạy trước khi dùng `listen`):

```powershell
# Chạy từ health_portal
& ..\iot_lab\.venv-home\Scripts\python.exe -B telegram_link.py create --name 'Trọng'
& ..\iot_lab\.venv-home\Scripts\python.exe -B telegram_link.py listen --seconds 900
```

Mở liên kết một lần được in ra, bấm Start/Gửi trên Telegram cá nhân, sau đó bấm **Xác nhận nhận thông báo** trong tin kiểm tra. Liên kết hết hạn sau 15 phút. Không dùng `/start` trống để tự chọn người nhận. Không tự ghi đè liên kết đã xác nhận. Khi trùng tên, công cụ dừng thay vì chọn tùy tiện.

Trạng thái: `telegram_link.py status` chỉ in số lượng theo trạng thái, không in chat ID/tên người nhận. Bộ nghe chỉ dùng Bot API qua HTTPS; không mở cổng vào Internet và không chỉnh webhook có sẵn. Chỉ chạy một bộ nghe cho bot này.

Thông tin liên kết lưu riêng trên máy trong `.telegram-links.sqlite3`, đã loại khỏi Git; không ghi vào collection Atlas ngoài schema/quyền hiện hành. Dữ liệu gồm ID bot/site/hồ sơ/người nhận và thời điểm xác nhận. Token dùng một lần chỉ lưu dạng SHA-256. Giữ file này riêng tư, sao lưu cùng cấu hình vận hành; không chia sẻ hoặc đưa lên Git.

Kiểm tra lại site đang bật, hồ sơ active/có consent/không chờ yêu cầu xóa ở cả lúc nhận Start và xác nhận. Nhóm bị từ chối, callback phải đúng người/đúng tin kiểm tra. Tin kiểm tra không gửi tên hồ sơ hoặc chỉ số ra Telegram.

## Gửi nhắc theo lịch

Sau khi liên kết, đặt `TELEGRAM_REMINDERS_ENABLED=true` trong `.env`, chạy `run_telegram.bat` và giữ máy có Internet. Website → Lịch nhắc đo → chọn ngày/giờ, bật nhắc và lưu. Bộ nhắc đọc lịch mỗi 20 giây, không cần mở website hoặc đăng nhập và không tự ẩn khi đã đo hôm đó. Mặc định chỉ hồ sơ có liên kết đã xác nhận mới nhận được tin; các hồ sơ khác không bị gửi nhầm sang người nhận hiện có.

Giờ Việt Nam; chọn mọi ngày trong tuần nếu muốn nhắc hằng ngày. Thao tác chủ động Bỏ nhắc hôm nay/Để sau trên website vẫn được tôn trọng. Gửi tối đa một tin cho mỗi lịch/ngày (và lần hoãn cùng ngày), lưu bền vững để restart không gửi lại. Khi khởi động muộn, lịch đến giờ trong ngày hiện tại được gửi bù; không gửi bù ngày cũ. Nếu phản hồi gửi bị mất, trạng thái `uncertain` được giữ thay vì tự gửi lại gây trùng; chưa có UI xử lý lại trường hợp này.

`telegram_reminders.py --check` chỉ đọc và in số lượng liên kết/đến hạn, không gửi tin. Nhật ký gửi không chứa token, tên hay số đo. Tin nhắc không kèm tên hồ sơ hoặc chỉ số. Scheduler kiểm tra active/consent/yêu cầu xóa và site trước khi gửi, không đọc kết quả đo, không phát MQTT hoặc START.

**Phạm vi:** website quản lý liên kết trong hồ sơ, lịch nhắc vẫn đặt tại **Lịch nhắc đo**. Chưa có nút hoãn/bỏ nhắc trên Telegram. Máy tắt/worker dừng thì không gửi; chưa cài tự khởi động cùng Windows. Website và collector không cần restart để thay đổi bật/tắt kênh Telegram. Không điều khiển ESP32. QR được tạo cục bộ, không gửi liên kết tới dịch vụ QR bên ngoài.

## Kiểm chứng 04/12/2026

92 kiểm thử React và 36 kiểm thử backend liên quan đạt; lint và build đạt. Đã kiểm tra bằng trình duyệt luồng tạo hồ sơ kèm QR, xác nhận, gửi thử và ngắt kết nối trên dữ liệu minh họa; màn hình 390px không tràn ngang. Website 8600 đã cập nhật khi site idle. Liên kết thật được giữ nguyên; không tạo người nhận thật hay gửi tin thử thật trong đợt kiểm tra này. Khởi động lại máy cần chạy `run_telegram.bat`.
