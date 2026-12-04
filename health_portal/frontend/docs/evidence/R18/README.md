# R18 — nghiệm thu và bàn giao React gia đình

Thực hiện 03–04/12/2026 (UTC+7). **Phần mềm và tài liệu hoàn tất; REVIEW cho nghiệm thu vận hành thật**. [Hướng dẫn người dùng](../../../../HUONG_DAN_SU_DUNG.md) · [Vận hành/rollback](../../../../FRONTEND_SWITCH.md) · [Backlog](../../11_BAN_GIAO_VA_BACKLOG.md).

## Bản bàn giao

- Release **dc2acf2fb62d6238**, **18 asset** đã xác minh/snapshot, Python cùng origin 8600. [Release](release.json), [runtime](runtime.json), [GET-only production](production-http.json), [ảnh login thật](react-8600-login.jpg), [DOM login](production-login-dom.txt), [console production](production-console-errors.json). PID 11528 tại thời điểm kiểm tra, phải xác minh lại trước dừng.
- `run.bat` chuyển sang React kèm snapshot/idle guard giống `run_react.bat`; CLI không chỉ định frontend vẫn legacy để giữ tương thích. `run_legacy.bat` là rollback, public gia đình giữ nguyên. Quy trình legacy→React→legacy→React đã thử ở [R17](../R17/README.md), không lặp đổi giao diện không cần thiết trong R18.
- Trang login dùng lời hướng dẫn cho gia đình, không đưa HttpOnly/CSRF/localStorage vào hướng dẫn đăng nhập; giữ badge môi trường và vai trò. Bỏ nhãn R20 ở footer. Nút Component mẫu chỉ hiện trong dev; không quảng bá công cụ phát triển trên build bàn giao. Không đổi thiết kế INFINITY v3 hoặc Roboto Slab.
- Tạo hướng dẫn tám mục, GPIO33/đặt tay trước, journal, history/5 phiên, waveform, reminder, export/privacy, giới hạn và xử lý lỗi. Cập nhật README/CHANGELOG/tracker/chặng 8, có backlog tách phần chưa nghiệm thu.
- Không sửa schema/.env/credential/control flag/firmware; không restart hoặc khởi động collector, không bật lifecycle/purge thật. Chuyển 8600 chỉ sau preflight thật **bốn count bằng 0**, [báo cáo chỉ đọc](site-preflight.json).

## Kết quả chạy mới

| Lớp | Kết quả |
|---|---|
| ESLint | PASS · [log](lint.log) |
| Vitest | **17 file, 83/83 PASS**, 8,77s · [log](react-tests.log) |
| Vite build | PASS, 531ms; entry 372,84 kB · [log](build.log) |
| HTTP API E2E RAM | **13/13 PASS**, 18,906s · [log](api-e2e.log) |
| Portal/static loopback RAM | **38 ca: 37 PASS, 1 SKIP**, 29,496s · [log](portal-tests.log) |
| In-app browser trên Python build | Tám mục + hai nhánh, thao tác bên dưới; **0 console error** · [DOM từng bước](browser-steps.json), [console](browser-console-errors.json) |
| Xuất JSON qua UI | Đã tải file thật, 36.876 byte, 1 lượt/1 kết quả đúng patient scope; SHA ghi trong [báo cáo](export-check.json) |
| GET-only 8600 thật | Login/deep UI 200 HTML, API chưa auth 401 JSON, .env/source 404, strict CSP/no CORS/no-store · [báo cáo](production-http.json) |

SKIP là quyền Windows không cho tạo symlink test; không coi là PASS. Path containment/allowlist/traversal/tamper và khóa độc quyền cổng được test riêng. `npm ci` không chạy lại R18 vì lockfile không thay; lần cài thành công có [log R17](../R17/npm-ci.log). DATA-06 không chạy lại R18 vì không đổi nghiệp vụ backend/worker/firmware; số 236/236 thuộc lượt R16, không phải kết quả mới R18.

[Phiên bản thực từ lockfile](versions.json): Node 24.16.0, npm 11.13.0, Python 3.13.7, React/React DOM 19.3.1, Router 7.18.7, Query 5.108.4, Vite 8.4.1, Tailwind 4.3.5, Vitest 5.1.2, ESLint 10.16.0.

Lệnh chạy từ frontend: `npm run lint`, `npm run test -- --run`, `npm run build`, `npm run test:e2e`. Portal: `iot_lab/.venv-home/Scripts/python.exe -B -m unittest discover -s health_portal -p "test_*.py" -v`. HTTP/backend cần quyền loopback trên máy Windows; dùng mongomock, không tạo/sửa/xóa Atlas.

## Kiểm tra trực tiếp trên build Python

Fixture **8604**, `demo_only=True`, cookie **antam_r18_sid**, cấu hình bị cô lập trước import, release giống bản bàn giao; không có Vite/proxy. [DOM lưu theo bước](browser-steps.json).

1. Tổng quan: ba thành viên, hai Nguyễn Minh An được phân biệt năm sinh + HS; chọn người đúng.
2. Thành viên: danh sách, đồng ý lưu, chi tiết/mã rút gọn; không tràn ID dài trên giao diện.
3. Routine: ghi chú trống → xác nhận tạo lượt, **chưa START**, F5 giữ một lượt. Mô phỏng ready → START từ click → hoàn tất → đủ ba thẻ số. Ghi journal và mở đủ IR/RED/hai kênh nhiệt. [Ảnh](compiled-result.jpg).
4. History: bảng 5/trang, date UTC+7/trend; mở đúng kết quả và F5 giữ URL `res_...` cùng journal. Ca nhiều trang/partial/sai ngày đã chạy trong suite, không khẳng định UI chỉ có một phiên là đã thử chuyển nhiều trang.
5. Thiết bị: stale >15s không suy ready từ MQTT; click Query, trạng thái theo phản hồi.
6. Reminder: bật/lưu riêng người, hiện giới hạn chỉ khi mở web, tạm ẩn do đã đo hôm nay. Phiên bản thành viên tăng đúng sau lưu (v1→v2).
7. Help: giải thích dấu —, nhiệt bề mặt, SpO₂ nguyên mẫu; không chẩn đoán.
8. Privacy: operator không có approve; export yêu cầu đối chiếu người. Đã tải `an-tam-HS-9938-03A6-history.json` trong Downloads, parse JSON/kiểm tra scope/SHA bằng mã chỉ đọc. Không xuất dữ liệu thật. Admin/request/purge được suite RAM kiểm tra; không purge trong browser R18.
9. Intake: tạo nháp đúng `respiratory-intake-draft-v1`; Có ho mở câu phụ, đổi Chưa rõ ẩn nhánh; các câu bắt buộc Chưa rõ khác bỏ trống; Lưu nháp/F5/kiểm tra lại/xác nhận thành công và chưa START.
10. Logout/Back quay login, không hiện dữ liệu cũ. Fixture/tab thử đã đóng; dev 5175/8601 giữ nguyên. Website thật 8600 giữ mở ở login, chưa nhập tài khoản thật.

[Bố cục đo thực](layout.json): viewport 1280×720, `scrollWidth == clientWidth == 1265`, Roboto Slab. Không gán ảnh này thành 390px/1440px hoặc native zoom 200%. Bộ 32 viewport của R14 là bằng chứng riêng; zoom thật còn mở.

## Phần chưa thể tuyên bố đạt

- Đăng nhập tài khoản thật: 8600 đã hiện form và `login_ready=true`, chưa có thao tác đăng nhập bằng mật khẩu thật. Không dùng demo để thay bằng chứng này.
- HOME thật: người dùng đã hoãn ở R16, không gửi START thật trong R18. Chưa đối chiếu chuỗi raw/ACK/result của một lần giữ tay mới bằng React/Python.
- R14 native zoom 200%, màn hình cảm ứng và trình đọc màn hình thật chưa kiểm chứng.

Các mục phần mềm của R18 đã thực hiện và có thể mở dùng, nhưng giữ **REVIEW** theo tiêu chí task cho phần vận hành/hardware còn mở. Không hứa nhắc khi đóng web, không có quyền riêng từng người, history/export giới hạn 100 lượt/500 kết quả, lifecycle theo cờ hiện có và nguyên mẫu chưa xác nhận độ chính xác y tế.

Sửa bổ sung khi đóng tab: phản hồi bị trình duyệt hủy từng gây traceback WinError 10053 và cố gửi 500 lần hai. Handler nay đóng kết nối cho BrokenPipe/Reset/Aborted ở headers/body, không đổi phiên hay trạng thái nghiệp vụ. Test mô phỏng transport bị ngắt xác minh chỉ gửi một response; portal suite đã chạy lại sau sửa.

## Khôi phục kết nối thiết bị — 04/12/2026

Website 8600 chạy nhưng collector HOME chưa chạy, registry còn quan sát 02/12. Sau khi xác minh không có active request/live outbox, đã khởi động đúng health_portal/worker.py, không sửa cờ/cấu hình. QUERY qua MeasurementService trả responded, esp32-01 HOME_ASSESSMENT, clock_synced=true, lease idle/không owner. [Báo cáo](device-connection-recovery.json). Giữ collector chạy song song website; lần sau mở run_collector.bat nếu chưa có collector. Đây là kiểm tra kết nối thật, chưa START/thu mẫu HOME và không chốt mốc đo thật.
