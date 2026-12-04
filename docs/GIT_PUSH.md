# Tự commit và push dự án

Remote hiện tại: `https://github.com/Trongpro296/family-health-iot.git`.
Nhánh local hiện tại: `codex/home-assessment`; lệnh dưới đưa nội dung nhánh này lên `main` trong repository của bạn.

Mở PowerShell tại `D:\Project\IOT`, chạy lần lượt:

```powershell
git status --short
& .\iot_lab\.venv-home\Scripts\python.exe .\tools\check_git_publish.py
git add .
git diff --cached --stat
& .\iot_lab\.venv-home\Scripts\python.exe .\tools\check_git_publish.py --staged
git commit -m "Complete An Tam family health portal and Telegram integration"
git push -u origin HEAD:main
```

Chỉ commit/push khi bước kiểm tra báo `PASS` và danh sách thay đổi đúng mong muốn. Script chỉ in đường dẫn khi phát hiện vấn đề, không in giá trị bí mật. Nếu không dùng môi trường Python có sẵn, có thể chạy bằng `py tools/check_git_publish.py` (chỉ dùng thư viện chuẩn).

Lần push đầu có thể mở trình duyệt để đăng nhập GitHub. Dùng tài khoản có quyền ghi repository này. Không đưa token GitHub vào URL remote. Nếu bị từ chối do remote có commit mới, chạy `git fetch origin`, xem `git log --oneline --left-right HEAD...origin/main` rồi xử lý trước khi push; không dùng force push. Nếu repository mới đang trống, không cần fetch hoặc merge trước.

## Các file giữ riêng trên máy

`.env`, cấu hình Wi-Fi/MQTT thật của ESP32, dữ liệu `iot_lab/data/`, SQLite liên kết Telegram, môi trường Python, `node_modules`, build/release và ảnh/dữ liệu kiểm thử trình duyệt đã được loại trừ. File `.env.example`, cấu hình firmware `.example.h`, mã nguồn và `package-lock.json` vẫn được đưa lên Git.

Không chạy `git add -f` cho file riêng tư. Script kiểm tra cả file đã được Git theo dõi vì `.gitignore` không tự loại bỏ file tracked. Đây là kiểm tra mã nguồn hiện tại, không chứng nhận lịch sử Git hoặc nội dung nhị phân không chứa thông tin cá nhân. Xem lại tài liệu Word/PPTX/PDF trước khi chia sẻ repository công khai.

## Máy clone mới

Cài Python và Node theo `health_portal/frontend/package.json`, tạo `iot_lab/.venv-home`, cài `health_portal/requirements.txt`, rồi tự cấu hình `.env` từ `.env.example`. Không lấy mật khẩu từ repository.

```powershell
cd health_portal/frontend
npm ci
npm run build
cd ..
& ..\iot_lab\.venv-home\Scripts\python.exe prepare_frontend.py
```

Sau đó chạy website/collector theo hướng dẫn trong `health_portal/README.md`. Telegram phải cấu hình lại hoặc khôi phục bản sao riêng của SQLite trên máy vận hành; dữ liệu liên kết không nằm trên GitHub.
