# R09 — Minh chứng kỹ thuật: Đo định kỳ & Ghi nhận tình trạng tách biệt

Ngày cập nhật: 2026-12-03
Trạng thái: **DONE** — đã review trực quan và sửa lỗi điều hướng. Xem [kết quả nghiệm thu](visual-review.md).

## 1. Thành phần đã triển khai

- [trackingUtils.js](../../../src/features/tracking/trackingUtils.js): rút gọn mã lượt (`formatShortVisitId` → `LS-…`), nhãn trạng thái, cắt nhánh điều kiện `show_if` khi câu cha đổi (`pruneDraftAnswers`), chuyển đổi thời điểm khởi phát UTC+7 (`parseOnsetToForm`, `buildOnsetPayload`), chuẩn hóa câu trả lời tùy chọn cho `family-routine-v1` (`buildRoutineAnswers`), kiểm tra yêu cầu đo đang mở (`hasActiveMeasurementRequest`).
- [RoutineForm.jsx](../../../src/features/tracking/RoutineForm.jsx): nhánh mặc định **Đo định kỳ** (`family-routine-v1`), cho phép để trống toàn bộ ghi chú và hoàn cảnh đo (`time_of_day`, `activity_context`, `self_note`), bắt buộc xác nhận đúng thành viên (`HS-…`), gửi `POST /api/visits/routine` với `expected_patient_version` + `operation_id` ổn định khi retry và xử lý `409` làm mới hồ sơ; không tự phát `START` hoặc gọi `/api/measurements`.
- [IntakeCreateForm.jsx](../../../src/features/tracking/IntakeCreateForm.jsx) & [IntakeEditor.jsx](../../../src/features/tracking/IntakeEditor.jsx): nhánh **Ghi nhận tình trạng** (`respiratory-intake-draft-v1`) với bước tạo nháp (`POST /api/visits`), chỉnh sửa bảng hỏi ba trạng thái (`Có` / `Không` / `Chưa rõ` + bỏ trống), cắt nhánh ẩn theo `show_if`, nhập khởi phát UTC+7, lưu nháp (`PATCH /api/visits/:id`), bước 2 kiểm tra lại (hiển thị danh sách thiếu câu bắt buộc, khóa nút xác nhận nếu còn câu thiếu) và xác nhận (`POST /api/visits/:id/submit`). Sửa lỗi remount mất bước `review` bằng cách giữ `key={activeVisit._id}` trên `IntakeEditor` và đồng bộ `syncedVersion` khi server tăng `version`.
- [RecentTrackingList.jsx](../../../src/features/tracking/RecentTrackingList.jsx) & [VisitReadyPanel.jsx](../../../src/features/tracking/VisitReadyPanel.jsx): khôi phục lượt theo dõi đang mở qua `/members/:memberId/tracking/:visitId` khi F5 không tạo trùng; giữ nguyên schema gốc (`family-routine-v1` hoặc `respiratory-intake-draft-v1`) của lượt cũ; khóa nút `Hủy lần theo dõi` khi có yêu cầu đo chưa kết thúc.
- [TrackingPage.jsx](../../../src/features/tracking/TrackingPage.jsx), [InfinityPreview.jsx](../../../src/app/InfinityPreview.jsx), [router.jsx](../../../src/app/router.jsx), [infinity.css](../../../src/styles/infinity.css): gắn luồng R09 vào tuyến `/tracking`, `/members/:memberId/tracking`, `/members/:memberId/tracking/:visitId` với phong cách Roboto Slab đã chốt.

## 2. Kết quả kiểm tra tự động sau chỉnh sửa cuối

Chạy tại `D:/Project/IOT/health_portal/frontend`:

- `npm run lint`: PASS (`eslint .`, exit code `0`).
- `npm run test -- --run`: PASS **7/7 file, 34/34 test** (`3.58s`), gồm 7 test mới tại [tracking.test.jsx](../../../tests/tracking.test.jsx) (unit `trackingUtils`, `Đo định kỳ` trống field + retry giữ nguyên `operation_id` + không gọi `POST /api/measurements`, `Ghi nhận tình trạng` cắt nhánh `Có -> Không` + phân biệt bỏ trống vs `Chưa rõ` + lưu/review/submit, khôi phục lượt qua URL sâu & khóa hủy khi có active measurement request).
- `npm run build`: PASS (`vite build`, `dist/assets/variable-CEa2aZ5_.ttf`, `dist/assets/index-BGpH21iZ.css`, `dist/assets/index-D0PJWpot.js`).

## 3. Kiểm tra HTTP sống trên môi trường demo (`5175 -> 8601`)

- Các module mới (`/src/features/tracking/TrackingPage.jsx`, `RoutineForm.jsx`, `IntakeEditor.jsx`, `VisitReadyPanel.jsx`) trả về HTTP `200` từ Vite `http://127.0.0.1:5175`.
- `POST /api/demo` (`200`), `GET /api/family` (`200`), `GET /api/questionnaire?version=respiratory-intake-draft-v1` (`200`, 15 câu hỏi).
- `POST /api/visits/routine` gửi lặp hai lần với cùng `operation_id` (`op_<hex>`) và `answers: {}`: cùng trả về HTTP `200`, hội tụ về **1 lượt duy nhất** (`status: submitted`, `questionnaire_version: family-routine-v1`).
- `POST /api/visits` (`respiratory-intake-draft-v1`, `draft` v1) -> `PATCH /api/visits/:id` (`200`, `ready_to_submit: true`) -> `POST /api/visits/:id/submit` (`200`, `submitted` v3) -> `POST /api/visits/:id/cancel` (`200`, `cancelled`) -> `POST /api/logout` (`200`).

## 4. Hạng mục review ở thời điểm triển khai (đã hoàn tất)

1. Đã hoàn tất ảnh và review desktop/mobile; xem [visual-review.md](visual-review.md) cho kết quả sau sửa và kiểm thử mới nhất.
2. Trên môi trường thật (`site` thật cổng `8600`) chưa đụng tới; đối chiếu thực tế thuộc R17–R18.
3. Gợi ý luồng kiểm tra nhanh cho người dùng tại `http://127.0.0.1:5175/tracking` (bản demo RAM):
   - Mở `Lần theo dõi`: mặc định chọn **Đo định kỳ**, mở rộng phần tùy chọn sáng/chiều/tối, đánh dấu xác nhận đúng thành viên (`HS-…`) và tạo lượt khi để trống ghi chú.
   - Chuyển sang **Ghi nhận tình trạng**, tạo bản nháp, chọn `Có ho -> Thời gian ho -> Chưa rõ`, đổi sang `Không` để xác nhận câu phụ ẩn đi, lưu nháp, xem bước kiểm tra lại và xác nhận.
   - Tải lại trang (`F5`) khi đang ở URL `/members/.../tracking/...` để kiểm tra khôi phục lượt theo dõi đang mở mà không tạo trùng.
