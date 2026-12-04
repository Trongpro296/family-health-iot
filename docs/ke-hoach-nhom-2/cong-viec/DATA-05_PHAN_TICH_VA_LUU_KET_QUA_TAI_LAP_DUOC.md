# DATA-05 — Phân tích và lưu kết quả tái lập được

[Danh sách công việc](README.md) · [Lịch triển khai](../02_LICH_TRIEN_KHAI.md) · [Theo dõi trạng thái](../09_THEO_DOI_CONG_VIEC.md)

**Cửa sổ triển khai dự kiến:** D07–12. Ngày cụ thể xem lịch chung; chưa phải ngày hoàn thành thực tế.

Trạng thái chính thức cập nhật tại bảng theo dõi. File này là kế hoạch thực hiện; các ô chưa được đánh dấu không có nghĩa đã triển khai.

## Kế hoạch thực hiện

**Ưu tiên:** P0. **Lịch:** D07; nối quy tắc D12. **Phụ thuộc:** [DATA-04](DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md), `frames.py`/`physiology.py` hiện có.

- [x] 1. Worker kiểm raw đủ/liên tục/Fs100, hash ADC manifest và digest từng batch trước tính/lưu; không đếm thông điệp lặp.
- [x] 2. Dùng frames() và analyze_windows() bộ dò v2 hiện có, profile strict; không chỉnh raw, không dùng rolling mean/MinMax thay AC/DC.
- [x] 3. Lưu từng metric value/null, technical_valid/source/unit; quality, missing, reasons, calibration và algorithm manifest/version.
- [x] 4. Input digest theo DATA-01, assignment/questionnaire/rule version, received/computed time; revision mới giữ nguyên bản cũ, không giả measured_at.
- [x] 5. Chỉ record_only, không chạy quy tắc/chẩn đoán; thiếu quy tắc không thành bình thường. Nối [RULE-02](RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md) khi được rà soát.
- [ ] 6. Backend đã có nhiều lượt/revision, current_result_id/result_request_id và lý do chọn; tính lại lượt cũ không lấy pointer lượt mới, lượt lỗi được giữ. UI hiển thị hồ sơ/lịch sử còn chờ UI-03…05.
- [x] 7. Snapshot tồn tại sau TTL raw, API báo raw_available/can_recompute=false; không fake waveform. Chính sách lưu/xóa kết quả chi tiết chờ DATA-06.

**Đầu ra:** kết quả phân tích lưu bền vững, khóa chống lặp và truy xuất provenance.

**Đầu ra thực tế:** [biên bản/API/kiểm thử DATA-05](../minh-chung/DATA-05/KET_QUA_CO_PHIEN_BAN_V1.md), [worker](../../../iot_lab/measurement_results.py), [unit test](../../../iot_lab/tests/test_measurement_results.py), [Atlas test](../../../iot_lab/tests/run_data05_atlas.py). Result/pointer/audit/final ACK cùng transaction; worker collector opt-in, hiện control false.

**Hoàn thành khi:** đóng web vẫn phân tích/lưu được; xử lý lại cùng input không tạo bản trùng; biết kết quả dùng thuật toán/quy tắc nào.

## Tài liệu và điều kiện chung

- [Bối cảnh và tiêu chí chung của nhóm công việc](../04_DU_LIEU_BACKEND_GIAO_THUC.md)
- [Phạm vi và mốc nghiệm thu](../01_PHAM_VI_VA_MOC_NGHIEM_THU.md)

## Ghi nhận thực hiện

- Ngày bắt đầu thực tế: 01/12/2026; REVIEW phần backend.
- Ngày hoàn thành thực tế: chưa đóng DONE; phụ thuộc DATA-04/FW/UI và chính sách DATA-06 còn mở.
- Commit / môi trường: nhánh codex/home-assessment; Python .venv-home; Atlas signal_lab_home_test, hồ sơ/raw DEMO và MQTT giả; chưa tạo commit mới.
- Đầu ra/bằng chứng: biên bản/source/test ở trên; data/data05-tests.log, data/data05-regression.log, data/data05-atlas-check.json được Git bỏ qua.
- Kiểm tra: 22 unit DATA-05 và 168 test hồi quy nền hiện tại/backend/v2 PASS; 5 nhóm Atlas thật PASS (rollback, 2 worker, ACK/release, revision, snapshot sau TTL raw giả). Các test adaptive firmware/UI cũ không nằm trong tập hồi quy này.
- Giới hạn/bước tiếp theo: control false, chưa chạy giao thức mới với ESP32 thật hoặc gán raw legacy; không đổi .env/web/firmware. DATA-06 quyền/sửa gán/lưu giữ; FW HOME và UI hồ sơ/đọc snapshot theo kế hoạch.

## Kiểm tra trước khi đánh dấu hoàn thành

- [x] Backend đã triển khai, UI/rules/tích hợp thiết bị còn chờ được ghi rõ.
- [ ] Đạt điều kiện hoàn thành của nhiệm vụ và các phụ thuộc cần thiết.
- [x] Đã lưu đầu ra, kết quả kiểm tra và bằng chứng.
- [x] Đã cập nhật REVIEW/ngày bắt đầu trong bảng theo dõi.
