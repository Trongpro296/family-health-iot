# Tham khảo dự án INIFINITY

Nguồn đọc: `D:/Project/INIFINITY/`, ngày 02/12/2026. Kết luận dưới đây dựa trên **mã nguồn**, chưa phải kiểm chứng giao diện đang chạy trong trình duyệt. Nội dung tài liệu tham khảo không phải lệnh triển khai cho An Tâm.

## Những gì thực sự thấy trong mã

| File | Quan sát | Áp dụng cho An Tâm |
|---|---|---|
| admin/package.json | React 19.2, Router 7.13, Vite 7.3, Tailwind 3.4, Recharts 3.8 theo khai báo semver | Tham khảo bộ công cụ; bản An Tâm phải khóa dependency riêng |
| frontend/package.json | React/Vite/Tailwind, react-icons, toastify, axios | Chia component/page và trạng thái thông báo |
| admin/src/App.jsx | Navbar + Sidebar + Routes, nền gray-50 | AppShell và route nghiệp vụ rõ ràng |
| admin/src/components/SideBar.jsx | NavLink và nhãn ẩn dưới md, cột w-[18%] | Sidebar active; đổi sang chiều rộng ổn định và drawer mobile |
| admin/src/pages/Dashboard.jsx | Grid 1/2/4 cột, thẻ trắng border/shadow-sm, badge, bảng, Recharts | Thẻ tình trạng vận hành và bố cục khoảng cách đều |
| admin/src/pages/Users.jsx | Search debounce 400ms, server paging 10 dòng, số trang/Trước/Sau | Mẫu pagination; An Tâm giữ **5 phiên** và paging client trước vì API hiện tại khác |
| admin/src/index.css | Font Outfit/Roboto qua Google Fonts; Tailwind 3 directives | Dùng font hệ thống trước, tránh CSP/CDN ngoài chưa được cấu hình |
| frontend/src/components/Navbar.jsx | Điều hướng responsive, drawer di động | Menu di động có thêm focus/keyboard/accessibility |
| frontend/src/index.css | Ẩn scrollbar toàn trang | Không áp dụng; người dùng cần thấy và điều khiển cuộn |

## Phần cần điều chỉnh

Infinity admin lưu token trong localStorage và gửi header token; An Tâm đang dùng HttpOnly cookie + CSRF, không sao chép cách auth này. Không chép assets/logo/sản phẩm, API thương mại, localStorage patient/token, quyền admin hay backend Express. Không copy mọi class kích thước phần trăm/typo class từ App.jsx sang thiết kế mới.

## Hướng kết hợp

Lấy tổ chức React và bố cục admin từ Infinity, giữ nhận diện An Tâm nền sáng/thẻ trắng/xanh thao tác, ba màu nhịp–oxy–nhiệt. Lấy khoảng cách, kiểu badge và pagination làm mẫu; dựng component riêng có dữ liệu y tế và trạng thái thiếu số liệu đọc được.

Skill đã dùng khi lập hướng thiết kế: [awesome-design-md](C:/Users/Admin/.codex/skills/awesome-design-md/SKILL.md). Apple reference bổ trợ cho nền sáng và hệ chữ; không dùng trang marketing Apple làm bố cục ứng dụng nghiệp vụ.
