# Kiến trúc React gia đình và tích hợp Python

## Công nghệ và cấu trúc

React JavaScript JSX + Vite + Tailwind 4/Vite plugin, Router, TanStack Query và fetch wrapper. Khóa phiên bản thực ở R04; tham khảo Infinity React/Tailwind nhưng không chép auth localStorage, backend thương mại hoặc assets.

[React](https://react.dev/learn/build-a-react-app-from-scratch), [Vite](https://vite.dev/guide/), [Tailwind/Vite](https://tailwindcss.com/docs/installation/using-vite), [backend integration](https://vite.dev/guide/backend-integration.html). Giữ SVG chart ban đầu; Recharts chỉ là thử nghiệm R12, không đổi phân tích tín hiệu. Chưa có package/source thực thi trong thư mục này.

```text
src/
  app/                 # App, router, providers, queryClient
  api/                 # client, session, members, tracking, measurements, results, family, privacy
  components/ui/       # controls, dialog, details, pagination, status
  components/layout/   # AppShell, Sidebar, Topbar, SelectedMemberStrip
  features/
    auth/ members/ tracking/ measurements/ results/
    overview/ devices/ reminders/ help/ privacy/
  hooks/ styles/ utils/
tests/e2e/
```

Frontend gọi thành viên/member, nhưng API và ID lưu trữ vẫn là patients/patient_id, visits/assessment_id; ánh xạ ở client, không migrate DB chỉ để đổi tên.

## Dev và E2E cô lập

React 127.0.0.1:5175 proxy /api → backend fixture RAM 127.0.0.1:8601. R04 phải tạo fixture chỉ demo, login thật không khả dụng, không khởi động collector, không đọc credential/nối Atlas hoặc MQTT. E2E tạo fixture mới/cổng test riêng, không trỏ vào site thật.

Cookie **không tách theo cổng**. Fixture cần cookie khác antam_sid (ví dụ antam_dev_sid) với HttpOnly/SameSite/Path phù hợp, session store RAM riêng. Nếu cần thêm tham số cookie vào Portal/Handler thì mặc định production giữ nguyên và có test dev không ghi đè phiên 8600.

Proxy changeOrigin phải giữ Host đúng target. Với mutation, chỉ chấp nhận Origin đúng frontend dev rồi rewrite thành backend fixture origin để handler kiểm tra nhất quán; Origin khác vẫn bị từ chối. Không rewrite mọi Origin tùy ý hoặc mở CORS wildcard. Browser luôn gọi /api tương đối, không gọi DB/broker.

Đây là thiết kế cần triển khai/kiểm chứng, không phải lệnh chạy có sẵn. Dùng cùng hostname 127.0.0.1; kiểm tra port, không dừng tiến trình Infinity ở 5173/5174.

## Production và route UI

Build React do Python 8600 phục vụ cùng origin /api. Static handler hiện chỉ whitelist asset cũ, R17 mới hỗ trợ dist/assets/hash/MIME và UI deep route. Fallback không được nuốt /api hoặc asset thiếu. Giữ public HTML/JS gia đình để rollback.

| Route dự kiến | Nội dung |
|---|---|
| /login | Đăng nhập |
| /overview | Thẻ thành viên ở đầu, lối tắt theo dõi |
| /members | Tìm/thêm/sửa/chọn thành viên |
| /members/:memberId/tracking | Chọn routine/intake, tiếp tục lần có sẵn |
| /members/:memberId/tracking/:visitId | Draft/review hoặc đo tập trung/kết quả sau đo |
| /members/:memberId/history?from=YYYY-MM-DD&to=YYYY-MM-DD&page=2 | Lịch sử toàn thành viên |
| /members/:memberId/history/:resultId?from=…&to=…&page=2 | Chi tiết ngay đầu, back giữ ngày/trang |
| /devices | Thiết bị theo quyền |
| /members/:memberId/reminders | Lịch nhắc riêng |
| /help | Hiểu kết quả |
| /privacy?member=:memberId | Quyền, export, request xóa và trạng thái |

Tám mục điều hướng chính ánh xạ các route trên. Không đưa tên, tình trạng hoặc token vào URL. Deep link không thay thế quyền; khi mở result, tra family history để biết assessment_id rồi gọi visit/results đúng scope. Chưa có HTTP GET /api/results/:id trả metadata riêng.

## Dữ liệu và tác dụng phụ

- Server state: key theo session generation/site/member/visit/result. UI state: mở chart, focus mode, dialog. Form: dữ liệu chưa lưu và stable operation_id.
- Đổi người/logout cancel và clear, chặn response muộn cả questionnaire và waveform; không persist PHI/token localStorage.
- Mutation chỉ từ thao tác người dùng, không useEffect/StrictMode/remount. Retry cùng ý định dùng cùng operation_id, expected_version; lỗi reload sau commit cũng không làm đổi ý định.
- Poll khoảng 3s khi request/probe active, session peek khoảng 30s; dừng đúng lifecycle. Timer nhắc tính từ server_time offset tại client, không query auth.resolve liên tục để kéo dài idle session.
- Waveform chỉ fetch khi mở và cache theo result; trend dùng metadata history không kéo raw của tất cả phiên. Các thay đổi journal/reminder không sửa kết quả bất biến.
- Filter/page là client trên dataset giới hạn API; URL giữ state khi back. Kết quả lịch sử còn hợp lệ sau request TTL nhờ assignment.

## CSP và vận hành

Giữ Host/Origin/CSRF và script/style/connect self; test CSP cả dev/build. Font local/system trước. Nếu thư viện cần style inline phải kiểm tra thực tế/chọn cách tương thích, không tắt toàn bộ CSP. Node chỉ là công cụ dev/build; không cần thay Python backend hoặc deploy thêm Express production.
