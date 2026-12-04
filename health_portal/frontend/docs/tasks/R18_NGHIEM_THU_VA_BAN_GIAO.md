# R18 — Nghiệm thu và bàn giao website React gia đình

Phiên bản kế hoạch: **v2 — Theo dõi sức khỏe gia đình**. Trạng thái: **REVIEW — phần mềm và tài liệu hoàn tất, còn nghiệm thu vận hành thật**.
Phụ thuộc: [R17](R17_BUILD_VA_CHUYEN_GIAO_DIEN.md). Ước lượng: **3–5 giờ**, cập nhật khi triển khai; không chia người phụ trách.

## Mục tiêu và đầu vào

Chuyển phần nghiệm thu và bàn giao website react gia đình từ website gia đình hiện có sang React, không chỉ đổi nhãn của quy trình tiếp nhận.

- [Phạm vi](../01_PHAM_VI.md), [kiến trúc](../03_KIEN_TRUC.md), [API hiện có](../04_HOP_DONG_API.md), [thiết kế](../../DESIGN.md).
- [Kiểm thử](../07_KIEM_THU_VA_NGHIEM_THU.md) và [cập nhật baseline](../10_CAP_NHAT_PHAM_VI_GIA_DINH.md).
- Nguồn đối chiếu: `D:/Project/IOT/health_portal/public/app.js`, `server.py`, `D:/Project/IOT/iot_lab/family_tracking.py`, `health_records.py`, hai schema trong `contracts/questionnaire-v1/`.
- Hoàn tất/đọc evidence của các phụ thuộc trước khi làm. Giữ các file và thay đổi chưa commit của người dùng.

## Làm lần lượt

1. [x] Checklist phần mềm trên build Python cùng origin 8604/RAM: tám mục và hai nhánh, F5, journal/chart/export/logout. Tài khoản/HOME thật còn riêng bên dưới.
2. [x] Phiên bản/lockfile/lệnh và môi trường thật/fixture được ghi trong evidence và hướng dẫn vận hành; không restart collector.
3. [x] [Hướng dẫn sử dụng](../../../HUONG_DAN_SU_DUNG.md) đủ chọn người, định kỳ/intake, GPIO33, nhật ký, 5/trang, chart, reminder và privacy.
4. [x] Ghi rõ nhắc khi mở web, lifecycle, quyền theo site, 100 lượt/500 kết quả và giới hạn nguyên mẫu.
5. [x] README/CHANGELOG/tracker/evidence/backlog cập nhật; giữ REVIEW theo giới hạn nghiệm thu, không tự chốt DONE.

## Đầu ra phải có

README vận hành, docs/evidence/R18/, CHANGELOG và tracker được cập nhật.

## Kiểm tra và điều kiện hoàn thành

Người dùng mở và dùng được React, biết rollback; không ghi DONE cho React chỉ vì chức năng tương tự đã có ở HTML/JS.

Ghi lệnh, artifact và kết quả thật ở `docs/evidence/R18/README.md`; dùng fixture RAM cho kiểm thử ghi/xóa. Chạy lint/build/test phù hợp sau thay đổi cuối khi công cụ đã tồn tại. Nếu chưa có package/script thì ghi chưa chạy, không dùng kết quả bản HTML/JS thay kiểm thử React.

## Kết thúc nhiệm vụ

- [x] Release dc2acf2fb62d6238 đang phục vụ 8600; run.bat mở React, rollback có sẵn.
- [x] React 83/83, API E2E RAM 13/13, portal/static 37 PASS + 1 SKIP; lint/build PASS, IAB tám mục/hai nhánh đạt.
- [x] [Tracker](../06_THEO_DOI.md) và [evidence R18](../evidence/R18/README.md) được cập nhật.
- [x] REVIEW trước DONE: còn đăng nhập thật, HOME thật đã hoãn, zoom thật R14.

## Mốc chốt vận hành còn mở

- [ ] Người dùng đăng nhập 8600 bằng tài khoản hiện hành, đối chiếu đúng hồ sơ/lịch sử, F5/logout; không ghi credentials vào evidence.
- [ ] Một lượt HOME thật với người giữ tay, đối chiếu request/session/raw/ACK/result, không ép phép đo phải đạt chỉ số.
- [ ] Zoom trình duyệt 200% thật (R14); không thay bằng viewport CSS.

[Backlog và tiêu chí](../11_BAN_GIAO_VA_BACKLOG.md). Không sửa firmware/DB/.env/control flag/lifecycle hoặc bật collector để vượt qua mốc người dùng đã hoãn.

Tiếp tục theo [lịch](../05_LICH_TRIEN_KHAI.md) và [hướng dẫn theo chặng](../steps/README.md), không suy thứ tự chỉ từ số R.
