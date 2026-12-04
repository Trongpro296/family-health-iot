# DATA-06 — Quyền, audit, sửa gán và lưu giữ

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D08–14. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D08–D14. **Phụ thuộc:** [DATA-02](DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md), [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md), [DATA-05](DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md); tích hợp [UI-01](UI-01_HO_SO_VA_XAC_THUC.md), [UI-05](UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md).

- [ ] 1. Backend đã có HealthAPI token → Actor/site, operator/admin, timeout/logout/revoke và kiểm quyền đọc/ghi/export; UI-01 còn phải nối login/logout và clear form/cache. Không coi web raw legacy là đã có đăng nhập.
- [ ] 2. Đã có ma trận quyền app/service/schema, credential riêng và provision schema rõ ràng; chưa cấp/kiểm chứng custom role và account Atlas production. Service mới không dùng account schema để tạo index lúc chạy.
- [x] 3. Admin sửa binding có enum reason/evidence ID/CAS/audit; kết quả cũ superseded, recompute revision đúng người khi đủ raw; không sửa raw hoặc bịa số khi thiếu dữ liệu.
- [x] 4. Backend kiểm site/patient/assessment; API không nhận actor/site override, ID sửa sang site khác bị từ chối.
- [x] 5. Worker enforce raw TTL hiện hành, metadata terminal 30 ngày, graph kết quả 90 ngày, audit ≥90 ngày; job purge có pending/wait/retry/done, archive khác purge. Không hứa thu hồi file đã tải.
- [x] 6. Kết quả còn đọc được sau raw TTL; giữ assignment khi raw còn live, không xóa active/recovery bằng TTL độc lập.
- [x] 7. Có unit/Atlas về scope, token/logout/expiry, export escape, sửa gán và purge/rollback/retry/tombstone. Clear state trên UI thật còn chờ UI-01/05.

**Đầu ra:** quyền truy cập, audit và chính sách vòng đời dữ liệu thực thi được.

**Đầu ra thực tế:** [biên bản/API/chính sách DATA-06](../minh-chung/DATA-06/QUYEN_VA_VONG_DOI_V1.md), [Auth](../../../iot_lab/health_auth.py), [API](../../../iot_lab/health_api.py), [Governance](../../../iot_lab/health_governance.py), [Lifecycle](../../../iot_lab/health_lifecycle.py), [ma trận DB](../../../contracts/security-v1/mongodb-role-matrix.json), [Atlas test](../../../iot_lab/tests/run_data06_atlas.py).

**Hoàn thành khi:** không đọc/ghi/export vượt scope; không sửa gán âm thầm; raw hết hạn và xóa hồ sơ có hành vi rõ ràng.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../04_DU_LIEU_BACKEND_GIAO_THUC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026; REVIEW phần backend.
- Ngày hoàn thành thực tế: chưa đóng DONE; UI-01/05, cấp role/account Atlas thật và nghiệm thu FW/ACL còn mở.
- Commit / môi trường: codex/home-assessment; Python .venv-home, MongoDB signal_lab_home_test, fake publisher; chưa tạo commit mới.
- Đầu ra/bằng chứng: source/tài liệu trên, test_health_security.py, test_health_governance.py; log local data/data06-tests.log, data06-regression.log, data06-atlas-check.json.
- Kiểm tra: 196 test hồi quy nền/backend/v2 PASS, gồm 28 test DATA-06 mới; 7 nhóm Atlas thật PASS, gồm time-series delete ngoài transaction, lỗi metadata retry, correction rollback và không xóa nhầm raw B khi xóa A. Pip check/liên kết/diff PASS; hai flags false.
- Giới hạn/bước tiếp theo: control và lifecycle flags false; không sửa .env, runtime/firmware hoặc purge DB đo thật. UI-01 nối Auth/API và clear state, provision app/service/schema credential thật theo ma trận; tiếp tục FW/UI theo kế hoạch.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Backend đã làm, phần UI/provision/tích hợp chưa làm được ghi rõ.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [x] Đã cập nhật REVIEW/ngày bắt đầu trong bảng theo dõi.
