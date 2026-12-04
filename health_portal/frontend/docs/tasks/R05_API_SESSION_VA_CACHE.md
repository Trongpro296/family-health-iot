# R05 — API, cookie, CSRF và cache đúng thành viên

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **DONE**.
Phụ thuộc: [R04](R04_KHOI_TAO_REACT_TAILWIND.md). Ước lượng: **6–8 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần api, cookie, csrf và cache đúng thành viên từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Tạo fetch client và module API cho session, patients, visits/routine, journal, devices, measurements, results, family history/preferences/export/privacy và deletion status.
2. [x] Giữ HttpOnly cookie, JSON/X-CSRF-Token cho mutation và khôi phục context/CSRF từ GET session; không lưu hồ sơ/token trong localStorage.
3. [x] Query key gồm session generation/site/member/visit/result và bộ lọc khi liên quan; cancel request và dọn cache đúng phạm vi khi đổi người/logout.
4. [x] Phân biệt network error với 401; giữ dữ liệu form khi mạng lỗi, không báo thất bại/hủy đo nếu backend chưa xác nhận.
5. [x] GET retry có giới hạn; mutation không retry tự động. Giữ operation_id xuyên qua lỗi phản hồi hoặc lỗi reload sau commit; expected_version không bị bỏ qua.
6. [x] Kiểm thử React StrictMode và request đảo thứ tự; không gọi START/create/submit/delete từ useEffect hoặc khi mount route.

## Đầu ra phải có

src/api/, queryClient và test hợp đồng API/cache/idempotency.

## Kiểm tra và điều kiện hoàn thành

Không lẫn dữ liệu A/B; cùng ý định retry không tạo lần theo dõi/yêu cầu đo thứ hai; timer nhắc không kéo dài idle session bằng request nền liên tục.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R05/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi ([minh chứng kỹ thuật](../evidence/R05/README.md)).
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ (đã kiểm tra trực quan và sửa hai lỗi; xem evidence/R05/visual-review.md).
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE nếu còn mốc trực quan/phần cứng chưa kiểm chứng.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
