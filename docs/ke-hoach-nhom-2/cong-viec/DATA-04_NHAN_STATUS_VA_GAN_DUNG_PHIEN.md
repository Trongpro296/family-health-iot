# DATA-04 — Nhận status và gắn đúng phiên

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D05–06. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D05–D06. **Phụ thuộc:** [DATA-02](DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md), [DATA-03](DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md); tích hợp [FW-03](FW-03_NHAN_LENH_DO_VA_CHONG_LAP.md), [FW-04](FW-04_MANIFEST_BEN_VUNG_VA_TUONG_THICH_RAW.md), [FW-05](FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md).

- [x] 1. Thêm route status riêng và worker collector opt-in; control hiện vẫn false, raw/event/control_ack giữ nguyên.
- [x] 2. Validate topic/device, schema, enum, ID, revision, payload size và digest bằng DATA-01.
- [x] 3. Inbox/assignment/request/ACK cùng transaction; commit trước ACK, replay cùng nội dung ACK lại; conflict giữ đối soát.
- [x] 4. Assignment unique device/session và request; kiểm token/fence/lease/site/assessment/patient, audit nguồn gán.
- [x] 5. Kiểm thử raw trước/status trước; đủ 30 batch/1500 cặp/Fs100 và SHA256 mới verified; không sửa raw.
- [x] 6. Mất accepted vẫn xử lý complete; status replay/revision và DATA-03 query không suy từ giờ/thứ tự. Retry manifest thật còn chờ FW-04/05.
- [x] 7. Raw chưa có status xác minh được ghi unassigned khi nhận; không tự backfill/gán lịch sử. Sửa thủ công thuộc [DATA-06](DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md).
- [x] 8. Có transaction rollback, duplicate/stale, outbox claim/retry và worker đối soát. Chưa thử kill toàn collector trong phiên với mạch thật.

**Đầu ra:** validator trạng thái, inbox, assignment và ACK metadata.

**Đầu ra thực tế:** [biên bản/API/kiểm thử DATA-04](../minh-chung/DATA-04/STATUS_VA_GAN_PHIEN_V1.md), [source](../../../iot_lab/measurement_status.py), [unit test](../../../iot_lab/tests/test_measurement_status.py), [Atlas test](../../../iot_lab/tests/run_data04_atlas.py). Complete đã verified chờ DATA-05 lưu kết quả, chưa gửi finalized=true cho lượt thành công.

**Hoàn thành khi:** đảo thứ tự raw/status, mất accepted và replay vẫn khôi phục đúng; không ACK trường hợp chưa lưu thành công.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../04_DU_LIEU_BACKEND_GIAO_THUC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 30/11/2026; REVIEW phần backend.
- Ngày hoàn thành thực tế: chưa đóng DONE; phụ thuộc DATA-01…03/FW và tích hợp thật còn mở.
- Commit / môi trường: codex/home-assessment; Python .venv-home, MongoDB signal_lab_home_test, fake publisher; chưa tạo commit mới.
- Đầu ra/bằng chứng: biên bản/source/test ở trên; log local data/data04-tests.log và data/data04-atlas-check.json.
- Kiểm tra: 22 test DATA-04, 146 test toàn suite PASS; 5 nhóm Atlas transaction/status/raw/assignment PASS. MQTT giả, hồ sơ DEMO, không điều khiển ESP32.
- Giới hạn/bước tiếp theo: control false, .env/process/firmware hiện tại giữ nguyên; DATA-05 phân tích/lưu kết quả, FW-01…05 tích hợp HOME/manifest; UI/login và DATA-06 còn theo kế hoạch.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Phần backend đã thực hiện; giới hạn tích hợp mạch được ghi rõ.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [x] Đã cập nhật REVIEW và ngày bắt đầu trong bảng theo dõi.
