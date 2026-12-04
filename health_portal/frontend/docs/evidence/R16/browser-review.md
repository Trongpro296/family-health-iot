# R16 — Trình duyệt thực tế

Lượt đầu ngày 03/12/2026, IAB chưa kết nối nên đã dùng CUA native Chrome. **Sau đó IAB đã hoạt động lại và các ca còn thiếu đã được thực hiện: [báo cáo hoàn tất IAB](iab-review.md).** Phần dưới giữ bằng chứng của lượt native trước đó, không phải danh sách việc còn mở hiện tại. Tất cả trên RAM 5180→8602/cookie riêng; không chạy UI E2E trên site thật.

## Đã quan sát

[33 quan sát AX](native-browser-steps.json), không chứa mật khẩu hoặc token. Cửa sổ Chrome thay đổi kích thước qua thao tác native; các ảnh cuối **707×417**, không phải ảnh nghiệm thu chuẩn 1440/390 hoặc zoom 200%.

| Kịch bản | Quan sát thực tế |
|---|---|
| Mở demo, tạo hồ sơ tổng hợp | `Minh họa R16 Gia đình`, HS-F80F-790F |
| Tạo routine trống hoàn cảnh | LS-3B36-D3E1, trước START lịch sử thử bằng 0 |
| Ready/START từ click | YC-6E02-D619, một lần thử |
| Tiến đến acquiring và F5 | Khôi phục cùng URL, cùng YC-6E02-D619, vẫn một lần thử |
| Hủy chưa ACK | Hiện đang đối soát/chờ ESP32 xác nhận, chưa báo đã hủy |
| Xác nhận hủy mô phỏng | Hiện đã xác nhận hủy; lần thử cũ còn giữ |
| Bấm đo lại khi stale | Bị chặn, không tạo yêu cầu; có hướng dẫn phản hồi sẵn sàng trong demo |
| Ready rồi đo lại | Mã mới YC-AB62-9D4A, lịch sử hai lần thử |
| Hoàn tất tốt | Đủ ba chỉ số, kết quả KQ-FEE4-877F, raw demo 1500 mẫu |
| Nhập/lưu nhật ký | `Nhật ký minh họa R16`; thông báo chỉ số giữ nguyên, mở lại detail vẫn có ghi chú |
| Mở waveform | Đủ IR/RED/nhiệt bề mặt/nhiệt môi trường; có chế độ lọc/ADC và xem toàn phiên |
| Lịch sử → chi tiết | Một kết quả hợp lệ, mở đúng người/phiên, đầu trang chuyển đến chi tiết; [ảnh](result-detail.png) |
| Drawer bàn phím, logout/Back | Shift+Tab đến Đăng xuất; logout rồi Back vẫn trang login, không hiện hồ sơ |

Các ca chưa chạy trong lượt native (date/page/back, F5 uploading, intake, offline/403/409/admin) đã được bổ sung ở [lượt IAB](iab-review.md). Zoom 200% thật vẫn là mục riêng R14; HOME thật đã được người dùng hoãn.

Không cài thêm Playwright/driver, không giao bài kiểm tra tự động cho site thật. [Kịch bản chạy lại](../../../tests/e2e/README.md).
