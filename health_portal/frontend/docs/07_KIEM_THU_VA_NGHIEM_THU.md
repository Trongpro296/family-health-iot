# Kiểm thử và nghiệm thu React gia đình v2

## Các lớp bằng chứng

1. Lint/build/unit/component theo API thật, mock chỉ dữ liệu minh họa.
2. Browser E2E trên backend RAM và cookie dev riêng, không dùng site/broker thật.
3. Portal/regression Python khi thay integration, nguồn baseline hiện có và kết quả chạy mới được ghi riêng.
4. Visual desktop/tablet/mobile, keyboard/zoom và CSP trên build production.
5. Một lượt HOME thật có người giữ tay sau khi cấu hình nghiệm thu riêng; không để E2E tự phát START ở production.

## Ma trận bắt buộc

| Ca | Kết quả mong đợi | Nhiệm vụ |
|---|---|---|
| Demo dev và website thật cùng hostname khác port | Cookie/session/dữ liệu không đè nhau, login thật ở fixture bị chặn | R04, R07 |
| Origin dev đúng/sai, CSRF thiếu/sai | Proxy đúng nguồn, nguồn lạ bị từ chối, production không mở CORS | R04, R05 |
| Login/refresh/logout/back, revoked session | Đúng quyền, xóa cache, không lưu token/PHI localStorage | R07 |
| Network error khác 401 | Không xóa form hoặc nói đã hủy/đo thất bại khi chưa xác minh | R05, R15 |
| Hai thành viên trùng tên/response đảo thứ tự | Dải tên+mã đúng, không lẫn history/questionnaire/waveform | R08 |
| Routine trống toàn bộ ghi chú | Tạo+submit được, không hỏi hô hấp, chưa có measurement request | R09 |
| Routine retry sau commit hoặc lỗi reload UI | Cùng operation_id, không tạo lần thứ hai | R05, R09 |
| Intake hô hấp thiếu câu/nhánh đổi/unknown | Validation cũ còn đúng, bốn trạng thái riêng, nhánh ẩn bị bỏ | R09 |
| Probe cũ ready, query mới pending/busy/clock sai | Không START | R10 |
| StrictMode/remount/refetch | Không phát mutation lần hai | R05, R10 |
| Hủy chưa ACK, refresh acquiring/uploading | Không tự cancelled hoặc tạo phiên mới, khôi phục đúng request | R10 |
| Kết quả partial/quality_failed/nhiệt chưa ổn định | Số thiếu là —, median có nhãn, không đổi metrics/outcome | R11 |
| Journal sau đo/active/conflict | Lưu riêng, chặn active, không đổi input hoặc result | R11 |
| History 0/1/5/6/9/11 phiên qua nhiều visit | 5/trang, mở đúng detail, back giữ date/page | R11 |
| Request hết TTL, raw hết hạn | Kết quả vẫn được phép xem theo assignment; waveform báo riêng | R11, R12 |
| Date UTC+7, khoảng sai, không có kết quả | Filter đúng, clamp page, không giữ detail ngoài khoảng | R11 |
| Trend có điểm invalid/nhiệt observed | Ngắt đường, không ép số/interpolate hoặc nối số chưa đủ kỹ thuật | R12 |
| Waveform đóng/mở/filter/raw/đổi người | Lazy fetch, đủ 4chart, cache đúng result và bỏ response cũ | R12 |
| Reminder giờ/ngày UTC+7/snooze/ack/disable/đã đo hôm nay | Nhắc đúng người, reload giữ lịch; không hứa nhắc khi đóng web | R19 |
| Timer reminder và idle timeout | Không dùng query nền liên tục để kéo dài phiên | R15, R19 |
| Help và card chất lượng | Không chẩn đoán/khẳng định khỏe mạnh/tự kê thuốc | R20 |
| Export đúng người/sai người/foreign site | Xác nhận đúng mã, JSON đúng phạm vi, notice/truncated, audit | R20 |
| Privacy request lặp, operator/admin | Requested chưa xóa; operator không approve, admin giữ version | R20 |
| Xóa khi active, lifecycle tắt, job pending/done | Chặn active; pending không báo xong, purge test chỉ ở RAM | R20 |
| Tám menu ở 390/768/1440px, zoom200%, Tab/Escape | Không tràn/cắt logout/che nội dung, focus rõ | R14 |
| Deep route refresh, asset thiếu, /api lỗi | UI hoạt động; JS/CSS đúng MIME; API JSON và status giữ nguyên | R17 |

## Lệnh dự kiến, chỉ chạy sau khi script tồn tại

Từ frontend: npm ci, npm run lint, npm run test -- --run, npm run build, npm run test:e2e. Scripts đã có; `test:e2e` là HTTP/API trên RAM, kiểm tra trình duyệt chạy riêng. [Hướng dẫn R16](../tests/e2e/README.md) · [ma trận bằng chứng 03/12/2026](evidence/R16/coverage.md).

Backend từ `D:/Project/IOT/health_portal`: `../iot_lab/.venv-home/Scripts/python.exe -B -m unittest discover -s . -p test_server.py`. Hồi quy: `iot_lab/tests/run_data06_regression.py` theo môi trường hiện hành. Ghi số ca/exit code mới; không đóng đinh 236/16 vì suite sẽ thay đổi.

## Điều kiện chuyển chính thức

Tám nhóm chức năng parity trên React; không lỗi lẫn người/đo trùng/mất lịch sử; bản build có visual/E2E/backend checks phù hợp; routine và intake đều dùng đúng schema; dev không ảnh hưởng production. Có hướng dẫn rollback sang **bản HTML/JS gia đình hiện tại** và người vận hành dùng được. Những phần chưa kiểm chứng phần cứng vẫn REVIEW, không đánh dấu sản phẩm đã được xác nhận độ chính xác y tế.
