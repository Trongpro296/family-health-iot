# R16 — Ma trận bằng chứng

Đối chiếu [ma trận bắt buộc](../../07_KIEM_THU_VA_NGHIEM_THU.md). Tất cả **83 React/13 HTTP E2E/24 portal/236 DATA-06** đã chạy lại; [IAB hoàn tất](iab-review.md). PASS chỉ có nghĩa ở lớp được nêu, không thay phần cứng.

Các suite React tại [tests](../../../tests/), HTTP cases tại [api-e2e.json](api-e2e.json). Browser mới: [báo cáo](browser-review.md).

| Ca bắt buộc | Bằng chứng và giới hạn |
|---|---|
| Cookie demo/thật không đè nhau | API `test_dev_fixture_cookie_isolation_and_login_blocked`; RAM 5180 dùng cookie riêng. Phiên login thật chưa nghiệm thu |
| Origin/CSRF | apiClient, API `test_origin_host_csrf_and_logout`, portal 24 PASS |
| Login/F5/logout/Back/revoked | authAndPermissions; native F5 acquiring, logout/Back PASS; đăng nhập thật còn mở |
| Offline khác 401 | IAB ngắt socket PATCH: giữ form/auth, khôi phục lưu được; 401 revoke và logout/Back về login. apiClient/cacheAndIdempotency/performance bổ sung |
| Hai người trùng tên/response cũ | members/cacheAndIdempotency/charts; scopeRegression thêm URL không tồn tại, ngoài limit 100, search rỗng, Back/Forward |
| Routine trống | tracking + HTTP scenario + native routine không tự START |
| Retry sau commit/lỗi reload | cacheAndIdempotency, tracking; API uncertain_commit_retry và routine cùng operation_id |
| Intake thiếu câu/unknown/nhánh | tracking/API + IAB đủ nhánh/unknown/chưa trả lời, chặn thiếu 7 câu, lưu/F5/submit. scopeRegression chặn dirty v1 ghi đè v2 |
| Probe cũ/busy/clock | measurements và API ui03; native stale bị chặn, ready mới tạo được lần đo lại |
| StrictMode/remount | App, measurements, cacheAndIdempotency; không mount mutation |
| Hủy chưa ACK/F5 acquiring/uploading | IAB F5 acquiring/uploading/cancel chưa ACK PASS; simulator hủy sau commit đã sửa/kiểm lại; HTTP tests preserve manifest/complete upload PASS |
| Partial/quality_failed/median | results/charts, API ui03; lịch sử ẩn phiên có chỉ số `—`, backend vẫn giữ dấu vết lượt thử; không sửa metrics |
| Journal active/conflict | performance/results; API active 409, journal mới, stale version 409; native lưu và mở lại đúng ghi chú |
| History 0/1/5/6/9/11, detail/back | results; IAB 7 phiên, 5/2 mỗi trang, filter UTC+7, detail/back giữ from/to/page=2 |
| TTL/raw hết hạn | results/charts + portal/DATA-06, raw_unavailable/raw_changed riêng; chưa kiểm tra hết hạn thật |
| UTC+7/filter/clamp | results + IAB range 01–03/12/2026 và query sau detail/back |
| Trend gaps/median observed | charts, không nối technical_invalid; benchmark không thay cho visual |
| Waveform lazy/raw/đổi người | charts/performance; native mở đủ bốn kênh, scope hủy phản hồi cũ bằng component test |
| Reminder UTC+7/snooze/done | reminders + API family_preferences_journal_conflicts_and_reminder_snooze |
| Timer/idle TTL | performance/reminders; API session_poll_does_not_extend_idle |
| Help/quality không chẩn đoán | privacy/results + evidence R20; không suy xác nhận chuyên môn |
| Export đúng/sai/foreign | privacy + HTTP: sai confirm 400, thiếu CSRF 403, đúng người 200, foreign 404. IAB khóa nút trước confirm, sau click báo chuẩn bị JSON; chưa xác minh tệp trên đĩa |
| Request lặp/operator/admin | privacy/API + IAB operator không thấy approve, admin RAM mới thấy; không cấp quyền thật; pending/job F5 trung tính sau sửa cache |
| Active/lifecycle off/pending | privacy/DATA-06 + HTTP/IAB pending/lifecycle off, không báo đã purge; không purge dữ liệu thật |
| 390/768/1440, zoom200/keyboard | accessibility + evidence R14 32 viewport; native drawer keyboard PASS. **Zoom 200% còn REVIEW** |
| Python dist/deep route/MIME/API errors | **R17 chưa triển khai**, Vite trả 200 không thay chứng cứ Python static handler |
| HOME thật và cloud latency | **Người dùng hoãn**, preflight/COM7 riêng; [hardware](hardware.md) |

Không còn lỗi lẫn người hoặc ghi đè bản khai tái hiện được trong các ca tự động đã chạy; điều này không thay thế các mốc REVIEW ở trên.
