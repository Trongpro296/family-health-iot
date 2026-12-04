# Kiểm thử R16

Chạy từ `D:/Project/IOT/health_portal/frontend`.

```powershell
npm run test -- --run
npm run test:e2e
```

`test:e2e` / `test:e2e:api` chạy **13 HTTP API E2E**, không phải trình duyệt. Runner Python dùng cổng loopback ngẫu nhiên, `mongomock`, cookie riêng và cô lập cấu hình trước mọi import backend, có assert chặn cấu hình thật. Không nhận URL đích, không dùng Atlas/MQTT. Artifact tại [api-e2e.json](../../docs/evidence/R16/api-e2e.json).

## Trình duyệt trên RAM

Hai terminal riêng:

```powershell
npm run fixture:e2e
npm run dev:e2e
```

Mở `http://127.0.0.1:5180/login`, backend `8602`, cookie `antam_r16_sid`. `5175→8601` và cookie dev thường không bị thay. Dừng từng terminal bằng Ctrl+C sau kiểm tra. Proxy chỉ rewrite Origin đúng `5180`, không mở CORS.

Kịch bản: mở demo → thêm thành viên tổng hợp → tạo routine không điền hoàn cảnh → kiểm tra chưa có yêu cầu đo → phản hồi thiết bị sẵn sàng → START từ click → tiến bốn pha đến acquiring → F5 kiểm tra cùng URL/mã yêu cầu/lịch sử một lần thử → hủy, kiểm tra còn chờ ACK → xác nhận hủy từ mô phỏng → ready lại → đo lại phải có mã mới/lịch sử hai lần thử → hoàn tất tốt → nhập/lưu nhật ký → mở waveform bốn kênh → lịch sử/detail/back → đăng xuất/Back không hiện dữ liệu cũ.

Kiểm tra bổ sung: intake đổi nhánh, ngày UTC+7 và page, offline/401/403/409, operator/admin, purge RAM. Kết quả từng lớp và các ca chưa chạy trực quan lại xem [browser-review](../../docs/evidence/R16/browser-review.md) và [ma trận](../../docs/evidence/R16/coverage.md). Không coi API E2E là browser E2E.

### Điều khiển riêng cho nghiệm thu

Mở `http://127.0.0.1:5180/tests/e2e/controls.html` cùng trình duyệt sau khi mở demo. Công cụ chỉ dùng `fixture_r16.py`, không phải server sản phẩm. Vai trò admin/operator, revoke, HTTP 403/409, seed 6 phiên và giữ uploading đều yêu cầu phiên demo RAM + Origin/CSRF hợp lệ; helper từ chối Portal thật hoặc DB ngoài mongomock. Seed/hold nhập ID từ ô chọn/URL thành viên đã đối chiếu trên UI.

Ngắt kết nối là middleware chỉ trong Vite config R16: chỉ cắt PATCH form của đúng cookie `antam_r16_sid`, trước proxy/commit, không cắt START và không ảnh hưởng phiên khác. Phải bấm **Khôi phục kết nối PATCH** sau kiểm tra; trình duyệt có thể tự thử lại một socket đơn lẻ nên giữ ngắt cho tới khi khôi phục. Có Vitest kiểm tra ranh giới này. Không đổi mạng hệ điều hành, cookie, token hay middleware của sản phẩm.

[Nghiệm thu IAB hoàn tất](../../docs/evidence/R16/iab-review.md). Export được kiểm tra bằng UI/HTTP; công cụ chờ download bị gián đoạn, chưa xác minh đường dẫn file trên máy.

## HOME thật — chỉ nghiệm thu thủ công

**Không nằm trong `test:e2e`.** Chỉ dùng sau khi người vận hành sẵn sàng, xác minh thiết bị/lease/outbox và có collector An Tâm duy nhất. Không chạy helper này như fixture RAM.

```powershell
& ../../iot_lab/.venv-home/Scripts/python.exe -B tests/e2e/run-home.py --manual-home
# Terminal riêng:
npx vite --config tests/e2e/vite.home.config.mjs --bypass-lock
```

`5181→8603`, cookie `antam_r16_home_sid`, **DB An Tâm thật**; đăng nhập và chọn đúng hồ sơ. Helper không START, không tạo tài khoản, không khởi động collector. Không nạp firmware, sửa .env, bật lifecycle hay purge. Đây là cấu hình nghiệm thu tạm, không thay tích hợp build/rollback R17.

Lượt thật ngày 03/12/2026 đã được người dùng hoãn. Hai server HOME đã dừng, collector nghiệm thu không được khởi động, chưa có START. Xem [hardware](../../docs/evidence/R16/hardware.md).
