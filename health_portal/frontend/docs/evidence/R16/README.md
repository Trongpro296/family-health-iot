# R16 — Kiểm thử gia đình và hồi quy

Ngày kiểm tra: **03/12/2026 (UTC+7)**. **Phần mềm hoàn tất; R16 giữ REVIEW duy nhất cho nghiệm thu HOME thật đã được người dùng hoãn.** Giữ INFINITY v3/Roboto Slab, không đổi firmware, ngưỡng đo hoặc .env. Không chuyển website thật sang React trong R16.

## Thay đổi sau rà soát

- URL hồ sơ không tồn tại không còn tự chọn người đầu tiên. Hồ sơ có quyền ngoài giới hạn 100 thẻ được tải bằng ID chính xác; ô chọn hiển thị đúng người. Kết quả tìm kiếm rỗng không làm mất người đang chọn; chuyển trang dùng danh sách gia đình đầy đủ.
- Bản khai đang sửa giữ nguyên nội dung/focus khi nhận phiên bản mới. Chặn lưu ghi đè phiên bản chưa được người dùng xem; PATCH dùng phiên bản đã đồng bộ, tải lại thất bại có thông báo và giữ bản nháp.
- Banner demo bỏ tên cookie/cổng hardcode sai khi chạy fixture R16 riêng.
- Có runner HTTP E2E dùng RAM, cặp dev `5180→8602` riêng và helper HOME thủ công `5181→8603` tách cookie, không tự START.
- Hoàn tất ca IAB, thêm công cụ fixture riêng để thử HTTP 403/409, ngắt socket, admin RAM và pause uploading; không được bundle hoặc import vào sản phẩm. Sửa thứ tự cô lập cấu hình trước import backend.
- Simulator giữ manifest sau raw commit khi hủy/tiếp tục upload. Phê duyệt xóa bỏ chọn/dọn cache và trang job không tự gắn người khác sau F5.

## Kiểm tra đã chạy

| Lệnh | Kết quả / artifact |
|---|---|
| `npm run lint` | PASS, exit 0 · [log](lint.log) |
| `npm run test -- --run` | **17 file / 83 test PASS**, 7,20s · [log](react-tests.log) |
| `npm run build` | PASS, exit 0; entry JS 372,89 kB · [log](build.log) |
| `npm run test:e2e` | **13/13 PASS**, 18,940s, HTTP/API RAM · [log](api-e2e.log), [JSON](api-e2e.json) |
| Portal `unittest discover -s health_portal -p test_*.py -v` | **24/24 PASS**, 25,483s · [log](portal-tests.log) |
| `iot_lab/tests/run_data06_regression.py` | **236/236 PASS**, 54,034s · [log](data06-regression.log) |
| `node health_portal/test_frontend.cjs` | PASS; hồi quy bản HTML gia đình, không thay cho test React |

DATA-06 không bao gồm `test_adaptive_ppg.py`, kiểm chứng Atlas/ACL cloud thật hay `run_system_test.py`. Dòng “MQTT connected” trong log hồi quy đến từ `FakeCheckClient` trong `test_check_mqtt_home_subscribes_measurement_status`, không phải kết nối broker thật. Kiểm tra readiness Atlas là thao tác chỉ đọc tách riêng.

## Các lớp nghiệm thu

- [Ma trận phủ và giới hạn](coverage.md).
- [Hoàn tất in-app browser](iab-review.md), 69 snapshot DOM và quan sát bổ sung; [33 quan sát Chrome trước đó](browser-review.md). Không đánh đồng API E2E với browser.
- [HOME thật](hardware.md): preflight cấu hình và COM7 đạt; người dùng chọn hoãn trước START. Chưa nghiệm thu độ trễ login thật, upload/ACK hoặc số đo trên thiết bị.
- [Cách chạy lại](../../../tests/e2e/README.md).

Chưa chốt DONE toàn bộ R16: còn lượt HOME thật đã hoãn. Phần mềm đã hoàn tất. Zoom 200% vẫn được theo dõi riêng tại R14; tích hợp Python phục vụ React dist/deep-route là R17. Không kết luận toàn bộ sản phẩm đã nghiệm thu phần cứng hoặc độ chính xác y tế.

Kết thúc lượt kiểm tra: các cổng tạm `5180/8602/5181/8603` đã đóng; `5175/8601` ban đầu vẫn chạy với PID 26032/11792 giữ nguyên. Không khởi chạy production `8600`. Kiểm tra cuối **142 liên kết, không thiếu đích**, Python runner syntax OK; `git diff --check -- health_portal` exit 0 (thư mục hiện chưa tracked nên kiểm tra này không thay cho lint hoặc kiểm tra liên kết).
