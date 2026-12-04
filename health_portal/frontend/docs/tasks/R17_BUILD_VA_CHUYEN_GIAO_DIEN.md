# R17 — Build cùng Python và chuyển có rollback

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **REVIEW**.
Phụ thuộc: [R16](R16_KIEM_THU_HOI_QUY.md). Ước lượng: **5–7 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần build cùng python và chuyển có rollback từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Build ra dist bằng lockfile; static allowlist/path safety/MIME/hash, snapshot manifest-last giữ public cũ. Build c3b05f84249fb5fc, 18 file.
2. [x] SPA fallback chỉ route UI GET; API giữ JSON/status, asset thiếu/tamper/source/private files 404.
3. [x] Build cùng origin 8600/API, giữ contract antam_sid/CSRF; dev cookie bị chặn trong test. IAB trên Python RAM 8604 chạy luồng đăng nhập demo/F5/kết quả/waveform dưới CSP thật; 8600 chỉ GET/login, chưa nhập tài khoản thật (R18).
4. [x] CLI chọn legacy/react, mặc định legacy; startup cấu hình thật đọc preflight idle trước bind, chặn request/lease/outbox còn hoạt động.
5. [x] Đã chuyển legacy→React→legacy→React trên 8600 bằng đúng exec session/PID do tôi sở hữu; checksum legacy trước/sau trùng. Không restart collector, bật lifecycle/push hay đổi DB/firmware.

## Đầu ra phải có

Production build, tùy chọn frontend, static/router tests và hướng dẫn rollback thực hiện được.

## Kiểm tra và điều kiện hoàn thành

Route sâu refresh được, phiên và API đúng, rollback còn toàn bộ schema routine/reminder/journal/history mới; không trở lại phiên bản trước khi có gia đình.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R17/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Có đầu ra có thể mở/xem/chạy, đúng phạm vi.
- [x] Kiểm thử liên quan đạt; hạn chế và phần chưa kiểm chứng ghi rõ.
- [x] [Tracker](../06_THEO_DOI.md) và evidence được cập nhật.
- [x] REVIEW trước DONE; người dùng duyệt website và nghiệm thu tài khoản/vận hành ở R18.

## Kết quả 03/12/2026

[Minh chứng](../evidence/R17/README.md), [hướng dẫn chạy/rollback](../../../FRONTEND_SWITCH.md). npm ci/lint/build PASS; React 83/83, HTTP E2E RAM 13/13, portal/static 37 ca (36 PASS, 1 SKIP do Windows không cho tạo symlink). Đã kiểm tra IAB build Python cùng origin và chuyển/rollback thật bằng GET-only. React hiện chạy 8600; lần sau dùng run_react.bat. R16 HOME và R14 zoom chưa được thay bằng kết quả R17.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
