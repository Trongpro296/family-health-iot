# Bảng theo dõi công việc nhóm 2

Khởi tạo: **29/11/2026**. Đây là tracker mẫu để cập nhật khi triển khai. **0/34 nhiệm vụ hoàn thành** tại thời điểm lập bộ kế hoạch; việc đã tạo tài liệu kế hoạch không đồng nghĩa hoàn thành nhiệm vụ triển khai.

Không có cột phân công người thực hiện theo yêu cầu. Các ngày dự kiến xem file 02, ngày thực tế điền vào bảng này.

## 1. Quy ước

- `TODO`: chưa bắt đầu.
- `DOING`: đang thực hiện.
- `BLOCKED`: thiếu đầu vào; phải ghi nguyên nhân và bước tiếp theo.
- `REVIEW`: đã làm, đang kiểm tra tiêu chí/bằng chứng.
- `DONE`: đạt toàn bộ tiêu chí, có bằng chứng.
- `DEFERRED`: được chuyển ngoài phạm vi và có lý do; không tính hoàn thành.

P0: bắt buộc để đạt mục tiêu hoặc bảo toàn tính đúng. P1: chức năng bản đầu có thể triển khai sau nền tảng; vẫn cần hoàn thành để đạt M4. Không có P2 mở rộng trong 34 nhiệm vụ.

Khi cập nhật, thay `—` bằng ngày/đường dẫn thực tế. Tỷ lệ tiến độ có thể ghi thêm theo đầu ra, nhưng số nhiệm vụ DONE không đại diện tỷ lệ công sức vì mỗi việc khác khối lượng.

## 2. Danh sách 34 nhiệm vụ

Bấm mã nhiệm vụ để mở file thực hiện riêng. [Mục lục công việc](cong-viec/README.md).

| Mã | Công việc | Ưu tiên | Cửa sổ dự kiến | Trạng thái | Bắt đầu thực tế | Xong thực tế | Bằng chứng / chặn |
|---|---|---|---|---|---|---|---|
| [BASE-01](cong-viec/BASE-01_CHOT_MOC_KE_THUA_VA_MOI_TRUONG.md) | Mốc kế thừa và môi trường | P0 | D01 | DOING | 29/11/2026 | — | [Kiểm kê và đầu ra](minh-chung/BASE-01/KIEM_KE_NEN_TANG.md) |
| [BASE-02](cong-viec/BASE-02_CHOT_PHAM_VI_VA_QUYET_DINH_SAN_PHAM.md) | Phạm vi và quyết định sản phẩm | P0 | D01–02 | REVIEW | 30/11/2026 | — | [Điểm đo dùng chung / operator / DEC v1](minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md); BASE-01 còn mở |
| [BASE-03](cong-viec/BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md) | Chạy lại nền tảng | P0 | D01–02 | DOING | 29/11/2026 | — | [Collector/app](minh-chung/BASE-01/COLLECTOR_VA_APP_SAN_SANG.md) |
| [HW-01](cong-viec/HW-01_KIEM_TRA_MACH_DE_BAN_VA_DIEU_KIEN_DO.md) | Mạch và điều kiện đo | P0 | D03 | TODO | — | — | — |
| [HW-02](cong-viec/HW-02_HOAN_THIEN_GA_HOP_VA_HUONG_DAN_THAO_TAC.md) | Gá/hộp và hướng dẫn thao tác | P1 | D09–16 | TODO | — | — | — |
| [FW-01](cong-viec/FW-01_TACH_CAU_HINH_TAI_NHA_KHOI_WEARABLE.md) | Tách home/wearable | P0 | D03 | REVIEW | 01/12/2026 | — | [Tách HOME_ASSESSMENT v1](minh-chung/FW-01/TACH_HOME_ASSESSMENT_V1.md); biên dịch 2 bản + 221 regression PASS, chưa nạp mạch |
| [FW-02](cong-viec/FW-02_MAY_TRANG_THAI_DO_VA_THAO_TAC_VAT_LY.md) | Máy trạng thái/nút/LED | P0 | D04 | REVIEW | 01/12/2026 | — | [Luồng đo & chỉ thị vật lý v1](minh-chung/FW-02/LUONG_DO_VA_CHI_THI_VAT_LY_V1.md); compile 2 bản + 222 regression PASS, chưa thử mạch |
| [FW-03](cong-viec/FW-03_NHAN_LENH_DO_VA_CHONG_LAP.md) | Lệnh đo và chống lặp | P0 | D04–05 | REVIEW | 01/12/2026 | — | [Chống lặp & nhận lệnh v1](minh-chung/FW-03/CHONG_LAP_VA_NHAN_LENH_V1.md); 66/66 fw+contract+worker PASS, chưa thử ACL/mạch thật |
| [FW-04](cong-viec/FW-04_MANIFEST_BEN_VUNG_VA_TUONG_THICH_RAW.md) | Manifest và tương thích raw | P0 | D05 | REVIEW | 01/12/2026 | — | [Manifest & khôi phục v1](minh-chung/FW-04/MANIFEST_VA_KHOI_PHUC_V1.md); compile 2 bản + 226 regression PASS, chưa thử mất nguồn trên mạch |
| [FW-05](cong-viec/FW-05_TRANG_THAI_DOI_SOAT_VA_TICH_HOP_THIET_BI.md) | Status/recovery/tích hợp | P0 | D06–16 | DOING | 01/12/2026 | — | [Kiểm kê & kịch bản FW-05 v1](minh-chung/FW-05/KIEM_KE_VA_KICH_BAN_NGHIEM_THU_V1.md); đang chặn: chưa tách tài khoản MQTT/ACL, chưa cấu hình `MONGO_*_URI`/`HEALTH_SITE_ID`/`esp32-01`, chưa cắm ESP32 |
| [DATA-01](cong-viec/DATA-01_CHOT_SCHEMA_GIAO_THUC_VA_MAY_TRANG_THAI.md) | Schema/MQTT/state contract | P0 | D02 | REVIEW | 30/11/2026 | — | [Hợp đồng v1 + schema/test](minh-chung/DATA-01/HOP_DONG_V1.md); chưa tích hợp runtime, BASE-02 đang REVIEW |
| [DATA-02](cong-viec/DATA-02_TANG_LUU_HO_SO_VA_DANH_GIA.md) | Tầng lưu hồ sơ/assessment | P0 | D03 | REVIEW | 30/11/2026 | — | [Repository + demo + Atlas test](minh-chung/DATA-02/TANG_LUU_HO_SO_VA_DANH_GIA.md); DATA-01 còn REVIEW, chưa có form/login mới |
| [DATA-03](cong-viec/DATA-03_DIEU_PHOI_YEU_CAU_KHOA_THIET_BI_VA_OUTBOX.md) | Điều phối/lease/outbox | P0 | D04–06 | REVIEW | 30/11/2026 | — | [Backend + Atlas test/MQTT giả](minh-chung/DATA-03/DIEU_PHOI_YEU_CAU_V1.md); control false, chờ DATA-04/FW tích hợp |
| [DATA-04](cong-viec/DATA-04_NHAN_STATUS_VA_GAN_DUNG_PHIEN.md) | Status và session assignment | P0 | D05–06 | REVIEW | 30/11/2026 | — | [Status/assignment/ACK + Atlas test](minh-chung/DATA-04/STATUS_VA_GAN_PHIEN_V1.md); control false, chờ DATA-05/FW tích hợp |
| [DATA-05](cong-viec/DATA-05_PHAN_TICH_VA_LUU_KET_QUA_TAI_LAP_DUOC.md) | Phân tích/lưu kết quả | P0 | D07–12 | REVIEW | 01/12/2026 | — | [Worker/revision/Atlas test](minh-chung/DATA-05/KET_QUA_CO_PHIEN_BAN_V1.md); control false, chờ FW/UI và DATA-06 |
| [DATA-06](cong-viec/DATA-06_QUYEN_AUDIT_SUA_GAN_VA_LUU_GIU.md) | Quyền/audit/lưu giữ | P0 | D08–14 | REVIEW | 01/12/2026 | — | [Auth/API/correction/purge/Atlas test](minh-chung/DATA-06/QUYEN_VA_VONG_DOI_V1.md); flags false, chờ UI-01/05 và role/account Atlas thật |
| [UI-01](cong-viec/UI-01_HO_SO_VA_XAC_THUC.md) | Hồ sơ và xác thực | P0 | D07–08 | REVIEW | 01/12/2026 | — | [Website riêng An Tâm](../../health_portal/README.md), cổng 8600; 9 HTTP test và browser workflow; kế thừa [backend/Atlas test](minh-chung/UI-01/HO_SO_VA_XAC_THUC_V1.md); chờ app role/site/account thật |
| [UI-02](cong-viec/UI-02_TAO_DANH_GIA_VA_KHAI_TRIEU_CHUNG.md) | Assessment/triệu chứng/bảng hỏi | P0 | D07–12 | REVIEW | 01/12/2026 | — | [Khai triệu chứng & rà soát An Tâm](minh-chung/UI-02/KHAI_TRIEU_CHUNG_VA_BANG_HOI_V1.md); 11 HTTP test + 5 test schema PASS; chờ kiểm tra trình duyệt/tài khoản thật |
| [UI-03](cong-viec/UI-03_YEU_CAU_DO_TIEN_TRINH_VA_DO_LAI.md) | Đo/tiến trình/đo lại | P0 | D08–10 | REVIEW | 01/12/2026 | — | [Nối website với điều phối đo](minh-chung/UI-03/YEU_CAU_DO_VA_TIEN_TRINH_V1.md); mô phỏng minh họa + 217 hồi quy PASS; chờ FW-01…05, flag control và cấu hình thật |
| [UI-04](cong-viec/UI-04_KET_QUA_DE_HIEU_VA_CO_GIAI_THICH.md) | Kết quả có giải thích | P0 | D11–13 | TODO | — | — | — |
| [UI-05](cong-viec/UI-05_LICH_SU_DIEN_BIEN_VA_PHIEU_TOM_TAT.md) | Lịch sử/biểu đồ/phiếu | P1 | D13–15 | TODO | — | — | — |
| [RULE-01](cong-viec/RULE-01_CHOT_BANG_HOI_NGUON_VA_PHAM_VI.md) | Bảng hỏi/nguồn/phạm vi | P0 | D02–11 | REVIEW | 01/12/2026 | — | [Schema bảng hỏi & phạm vi v1](minh-chung/RULE-01/BANG_HOI_VA_PHAM_VI_V1.md); giữ demo_only/unreviewed, chờ rà soát chuyên môn |
| [RULE-02](cong-viec/RULE-02_ENGINE_QUY_TAC_CO_PHIEN_BAN_VA_LY_DO.md) | Engine/version/lý do | P1 | D12 | TODO | — | — | — |
| [RULE-03](cong-viec/RULE-03_TICH_HOP_SANG_LOC_TRUOC_DO_VA_GIOI_HAN_SAN_PHAM.md) | Trước đo/giới hạn | P0 | D12–14 | TODO | — | — | — |
| [QA-01](cong-viec/QA-01_HOI_QUY_NEN_TANG_VA_HOP_DONG_PHAN_MEM.md) | Hồi quy phần mềm | P0 | D02–19 | TODO | — | — | — |
| [QA-02](cong-viec/QA-02_DINH_DANH_DONG_THOI_VA_LUONG_A_B.md) | Đúng người/đồng thời/A-B | P0 | D09–17 | TODO | — | — | — |
| [QA-03](cong-viec/QA-03_OFFLINE_RESET_VA_LOI_LUU_TRU.md) | Offline/reset/lưu trữ | P0 | D06–16 | TODO | — | — | — |
| [QA-04](cong-viec/QA-04_QUY_TAC_THIEU_DU_LIEU_VA_KET_QUA.md) | Quy tắc/thiếu dữ liệu | P0 | D14–15 | TODO | — | — | — |
| [QA-05](cong-viec/QA-05_QUYEN_VONG_DOI_DU_LIEU_VA_APP.md) | Quyền/dữ liệu/app | P0 | D14–17 | TODO | — | — | — |
| [QA-06](cong-viec/QA-06_THU_NGUYEN_MAU_SO_LIEU_VA_NGHIEM_THU_CUOI.md) | Nguyên mẫu/số liệu/cuối | P0 | D16–19 | TODO | — | — | — |
| [DOC-01](cong-viec/DOC-01_CHUNG_MINH_PHAN_KE_THUA_VA_PHAN_PHAT_TRIEN_MOI.md) | Bảng kế thừa/đóng góp | P0 | D01–18 | DOING | 29/11/2026 | — | [Kiểm kê và đầu ra](minh-chung/BASE-01/KIEM_KE_NEN_TANG.md) |
| [DOC-02](cong-viec/DOC-02_HUONG_DAN_CAI_DAT_VAN_HANH_VA_XU_LY_LOI.md) | Hướng dẫn/runbook | P1 | D01–18 | TODO | — | — | — |
| [DOC-03](cong-viec/DOC-03_KICH_BAN_DEMO_VA_QUAY_MINH_CHUNG.md) | Demo/video | P1 | D09–19 | TODO | — | — | — |
| [DOC-04](cong-viec/DOC-04_BAO_CAO_CUOI_GOI_BAN_GIAO_VA_XET_M4.md) | Báo cáo/gói bàn giao | P0 | D19–20 | TODO | — | — | — |

Tổng: **34 nhiệm vụ** (3 BASE + 2 HW + 5 FW + 6 DATA + 5 UI + 3 RULE + 6 QA + 4 DOC).

## 3. Theo dõi mốc

| Mốc | Ngày dự kiến | Ngày đạt thực tế | Trạng thái | Bằng chứng / điều kiện còn thiếu |
|---|---|---|---|---|
| M0 | 01/12/2026 | — | TODO | — |
| M1 | 04/12/2026 | — | TODO | — |
| M2 | 11/12/2026 | — | TODO | — |
| M3 | 18/12/2026 | — | TODO | — |
| M4 | 25/12/2026 | — | TODO | — |

## 4. Nhật ký cuối ngày

Sao chép mẫu sau khi làm việc, không điền kết quả dự kiến thành thực tế:

```text
Ngày / Dxx:
Commit / build:
Nhiệm vụ thực hiện:
Đầu ra thực tế:
Kiểm tra đã chạy / kết quả / môi trường:
Bằng chứng:
Lỗi / chặn:
Ảnh hưởng lịch:
Bước tiếp theo:
Công sức thực tế (giờ hoặc buổi, thống nhất một đơn vị):
```

## 5. Nhật ký quyết định

| Mã | Ngày | Quyết định và lý do | Tác động schema/code/lịch | Trạng thái |
|---|---|---|---|---|
| DEC-01…09 | 30/11/2026 | [Phạm vi v1](minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md): điểm đo dùng chung, operator nhập hồ sơ; giả định có fallback | site_id thay household; DATA-01/UI-01/DATA-06/QA-05 được cập nhật ở mức kế hoạch | REVIEW; chưa triển khai chức năng mới |
| PROTO-01 | 30/11/2026 | [Hợp đồng DATA-01 v1](minh-chung/DATA-01/HOP_DONG_V1.md): schema, lease/fence, trạng thái, raw/metadata ACK, manifest/recovery và quyền | JSON Schema + fixture + mã tham chiếu độc lập; 13 test hợp đồng và 84 test suite PASS; không đổi runtime | REVIEW; phụ thuộc BASE-02/01 còn mở, thử DB/mạch ở các nhiệm vụ triển khai |

## 6. Danh sách lỗi và việc bị chặn

| Bug ID | Ngày | Nhiệm vụ/case | Hiện tượng | Mức độ | Bước tái hiện / bằng chứng | Xử lý tiếp theo | Trạng thái |
|---|---|---|---|---|---|---|---|
| Chưa ghi nhận | — | — | Chưa có lần thử triển khai | — | — | — | — |

Không xóa lỗi sau khi sửa; ghi commit sửa và kết quả kiểm tra lại. Phân loại mức lỗi theo file 07.

## 7. Lịch sử thay đổi kế hoạch

| Ngày | Phiên bản | Thay đổi | Lý do / ảnh hưởng |
|---|---|---|---|
| 29/11/2026 | 1.0 | Tạo bộ kế hoạch, lịch D01–D20, tuần dự phòng, nhiệm vụ và tiêu chí | Theo đề xuất nhóm 2; chưa triển khai sản phẩm |
| 29/11/2026 | 1.1 | Tách 34 nhiệm vụ thành 34 file riêng; cập nhật mục lục, lịch và liên kết tracker | Giữ phạm vi, lịch, tiêu chí và trạng thái chưa triển khai |

## 8. Checklist mở đầu

- [ ] Xác định ngày bắt đầu và hạn nộp thực tế, dịch lịch nếu cần.
- [ ] Chốt mốc nền giữa kỳ và cách tính kế thừa.
- [ ] Xác nhận có mạch/toolchain và môi trường thử riêng.
- [ ] Chốt DEC-01…09 hoặc ghi giải pháp tạm thời.
- [ ] Chạy [BASE-03](cong-viec/BASE-03_CHAY_LAI_NEN_TANG_TRUOC_THAY_DOI.md) và lưu bằng chứng.
- [ ] Bắt đầu từ các nhiệm vụ P0 trên đường quyết định tiến độ.

## 9. Cập nhật thực hiện 29/11/2026

- BASE-01: đã kiểm kê và tạo nhánh codex/home-assessment; chưa đóng nhiệm vụ.
- DOC-01: khởi tạo bảng kế thừa; chưa xác nhận commit giữa kỳ hoặc tỷ lệ.
- Phát hiện .venv cũ không chạy, MQTT còn placeholder. Đã tạo hai header riêng từ mẫu, xác minh đủ 5 thư viện và [compile firmware nền PASS](minh-chung/BASE-01/KET_QUA_BIEN_DICH.md) (82% flash, 21% global RAM). Người dùng chưa rõ broker cũ; chưa thử kết nối hoặc nạp mạch.
- Người dùng xác nhận có đầy đủ bộ thiết bị và đã cắm lại: Arduino IDE chọn **ESP32 Dev Module / COM7 — Serial Port (USB)**. Registry đã thấy COM7; chưa mở Serial/nạp firmware. Đang chờ thông tin mốc báo cáo giữa kỳ.
- Tiến độ hiện tại: 0/34 DONE, 3 DOING, 31 TODO.

### Cập nhật môi trường và Atlas

- Đã tạo .venv-home Python 3.13.7, cài dependency và đạt 20 test nền; các launcher ưu tiên môi trường mới.
- Đã đồng bộ MQTT từ header riêng sang cấu hình Python; chưa kiểm tra kết nối MQTT.
- Đã kết nối và khởi tạo collection/index nền cho database `signal_lab_home` trên cluster Atlas mới. [Minh chứng](minh-chung/BASE-01/KET_NOI_ATLAS_MOI.md).
- Chưa chạy collector lâu dài, chưa upload/reset hoặc thu phiên cảm biến thật. BASE-01 vẫn DOING vì còn mốc giữa kỳ và cấu hình board/flash.

### Bắt đầu BASE-03: chuẩn bị đo thật

- MQTT TLS và raw subscription PASS; DB mới không có raw/lịch/lệnh cũ ở preflight.
- Đã bật một collector và app nền tại http://127.0.0.1:8501, health HTTP 200. Không chạy thêm collector.
- Chưa upload/reset hoặc thu phiên thật; chờ thao tác vật lý từ người dùng. [Minh chứng](minh-chung/BASE-01/COLLECTOR_VA_APP_SAN_SANG.md).

### Upload COM7 thành công

- Người dùng đã nạp firmware thành công; esptool xác nhận ESP32-D0WD-V3 revision v3.1, hash verified và reset RTS. [Minh chứng](minh-chung/BASE-01/NAP_FIRMWARE_THANH_CONG.md).
- Collector nhận sự kiện nghi ngã active rồi cleared từ esp32-01. App health 200, collector còn chạy.
- Chờ Serial/phiên raw đủ 30 gói và chất lượng để nghiệm thu luồng đo; BASE-03 vẫn DOING.

### Phiên raw đầu tiên

- Đã nhận đủ 30 gói duy nhất/1.500 cặp, complete=true và projection đủ. [Kết quả](minh-chung/BASE-03/KET_QUA_PHIEN_DAU.md).
- PPG tuần hoàn yếu, thuật toán từ chối BPM/SpO2; cần đo lại và đối chiếu app. Chưa hoàn thành thử lỗi của BASE-03.

### Chẩn đoán PPG lặp lại và điều chỉnh thử

- Ba phiên đủ raw nhưng tính tuần hoàn yếu; đã kiểm tra waveform và timing, chưa xác định chắc nguyên nhân phần cứng/tiếp xúc.
- Chuẩn bị firmware chờ 10 giây tiếp xúc trước thu, giữ nguyên cổng chất lượng; compile và 12 test đạt, chưa upload bản điều chỉnh.
- [Chi tiết và tiêu chí kiểm tra lượt tiếp theo](minh-chung/BASE-03/CHAN_DOAN_PPG_VA_THU_CHO_ON_DINH.md). BASE-03 vẫn DOING.

### Theo yêu cầu mới: tăng LED và nới ngưỡng thử trên app

- Sau khi đã khôi phục firmware nền và bỏ sketch chẩn đoán, người dùng yêu cầu tăng RED/IR và giảm tiêu chuẩn chất lượng.
- Chuẩn bị HealthRawDirect với LED RED/IR 60→80; không thay raw/Fs/flash/ACK hoặc đưa lại chờ 10 giây. Compile đạt, chưa upload bản này.
- Bổ sung strict/experimental trong physiology v2; bật profile experimental cho web với nhãn và provenance. Collector/cảnh báo nền vẫn strict. Không đổi ngưỡng phân loại sức khỏe.
- 23 unit test và UI check đạt; app đã restart, health 200. Phiên cũ vẫn bị từ chối do bất đồng/biến thiên nhịp, chưa công bố đã đo thành công.
- [Chi tiết thay đổi, ngưỡng và cách khôi phục](../PPG_THU_NGHIEM_LED_VA_CHAT_LUONG.md). Chờ phiên mới sau Upload LED80 để kiểm chứng; BASE-03 vẫn DOING.

### Phiên 22:35 và nhánh đối chiếu chu kỳ đôi

- Phiên mới đủ 30 gói/1.500 cặp; score tuần hoàn tăng khoảng 0,597 nhưng v2 chọn chu kỳ đôi, bất đồng bộ dò đỉnh.
- V3 bổ sung đối chiếu nửa chu kỳ chỉ trong experimental với chứng cứ cả RED/IR và khoảng nhịp; same raw được chấp nhận theo nhánh thử, strict vẫn không đạt. Không kết luận độ chính xác y khoa.
- 25 unit test và UI check PASS; web đã restart, collector giữ nguyên. Không cần nạp lại ESP32 để xem kết quả tính lại. [Thiết kế và giới hạn](../PPG_THU_NGHIEM_LED_VA_CHAT_LUONG.md). BASE-03 vẫn DOING.

### Đối chiếu độc lập trước khi thay thuật toán

- App đã trở lại strict theo yêu cầu nhận kết quả đáng tin cậy; không áp dụng kết quả experimental làm số đo chuẩn.
- Đã thêm công cụ offline Elgendi/NeuroKit2 0.3.0; 30 tổ hợp nhịp biết trước và các ca chất lượng xấu được kiểm thử trước khi đối chiếu hai phiên raw đã lưu.
- Phiên trong ảnh có ứng viên nhịp riêng từ IR, RED chưa đạt; chưa xác nhận độ chính xác hoặc SpO₂. Firmware/raw/collector/app không thay đổi trong lần kiểm tra này.
- 29 unit test được chọn chạy PASS. BASE-03 vẫn DOING, chờ đo đồng thời với thiết bị đối chiếu trước khi thay thuật toán trên app. [Quy trình, kết quả và cách chạy](../PPG_DOI_CHIEU_THAM_CHIEU.md).

### 30/11/2026 — Triển khai đo thích nghi theo yêu cầu

- Sau kiểm tra toàn bộ 44 phiên, người dùng đồng ý áp dụng tự chỉnh LED trước thu, tìm cửa sổ trong tối đa 60 giây và hiển thị riêng từng chỉ số.
- HealthRawDirect đã bổ sung chuẩn bị RED/IR và bộ đệm trượt 15 giây; flash version/layout và 30 gói ×50 giữ nguyên. Phiên mới có metadata để app/collector dùng Elgendi với hai cửa sổ 10 giây nhất quán; phiên cũ giữ cách tính trước.
- 71 test PASS, UI minh họa riêng PASS, pip check PASS. Compile cuối PASS: flash 86%, RAM 25%. Collector/app đã restart, MQTT đã đăng ký và web health 200.
- Chưa upload hoặc thử trên phần cứng trong lần triển khai này; BASE-03 vẫn DOING, chưa kết luận đã khắc phục độ ổn định. [Cách upload, đo và giới hạn thực tế](../PPG_CHE_DO_DO_THICH_NGHI.md).

### 30/11/2026 — Phản hồi thực tế: FIFO kẹt sau chỉnh LED

- Một phiên adaptive đã đủ raw và có kết quả; các ảnh sau đó ghi nhận lost_events tăng hàng trăm lần/giây, không có mẫu mới sau LED 80→84. Không coi phiên đầu đạt là bằng chứng ổn định; chưa kết luận cảm biến/dây hỏng.
- Sửa reset FIFO khi đang hoạt động thành quy trình shutdown, ghi và đọc xác nhận mode/LED/pointers, resume; đọc snapshot con trỏ theo burst. Thêm backoff, chặn vòng lặp lỗi và log nguyên nhân kể cả SETTLING. Giữ raw/ACK và bộ phân tích trên máy tính.
- Thêm ca giả lập overflow tồn tại tới khi pop mẫu, thanh ghi không nhận ghi dù bus ACK và lỗi giao tiếp; 10 test adaptive PASS sau sửa. Có nhãn boot `PPG FIFO FIX: QUIESCE_VERIFY_V1` để nhận diện bản mới.
- Nới điều kiện nền khi LED đã đạt giới hạn, cho phép thu tín hiệu ổn định dưới mục tiêu DC; không nới cổng chất lượng nhịp/SpO₂.
- Chờ nạp lại firmware và xác nhận trên mạch; BASE-03 vẫn DOING. [Chi tiết bản sửa](../PPG_CHE_DO_DO_THICH_NGHI.md).

### 01/12/2026 — RULE-01, UI-02 và UI-03 trên website An Tâm

- **RULE-01 (REVIEW):** bổ sung lược đồ đóng băng `contracts/questionnaire-v1/respiratory-intake-draft-v1.json` (15 câu nhánh hô hấp, nguồn NICE NG237/FDA/ANALYSIS.md) và `iot_lab/health_questionnaire.py` (cắt nhánh ẩn, giữ tách biệt Có/Không/Chưa rõ/chưa trả lời, kiểm tra phạm vi, giữ chế độ `demo_only` / `unreviewed` và `clinical_conclusion=None`).
- **UI-02 (REVIEW):** mở rộng `HealthRecords` (`strict_questionnaire`, `operation_id` idempotent khi cập nhật/xác nhận nháp, `cancel_assessment`), bổ sung API & giao diện 2 bước trên `health_portal` (khởi phát `unknown`/ngày/UTC+7, diễn biến, mức ảnh hưởng, ghi chú, bảng hỏi theo nhánh, lưu nháp tải lại không mất, màn hình rà soát trước xác nhận).
- **UI-03 (REVIEW):** thêm `devices.list`, `devices.probe`, `measurements.list` trong `MeasurementService`/`HealthAPI`; lưu `device_reason` trong `MeasurementStatus` để UI đọc đúng quyền `app`; cho phép đo lại trên kết quả `partial`/`quality_failed`; thêm luồng điều khiển, theo dõi tiến trình từng pha, hủy chờ đối soát, đo lại giữ lượt cũ trên An Tâm và `health_portal/demo_device.py` mô phỏng cô lập theo phiên minh họa.
- **Kiểm thử:** `node --check health_portal/public/app.js` PASS; `test_questionnaire_rules.py` 5/5 PASS; `health_portal/test_server.py` 11/11 PASS; hồi quy `iot_lab/tests/run_data06_regression.py` 217/217 PASS. Server An Tâm đang chạy tại `http://127.0.0.1:8600` (endpoint `/api/bootstrap` HTTP 200).
- **Còn mở:** Chrome DevTools chưa kết nối được (`DevToolsActivePort` ENOENT) nên chưa kiểm tra trực quan bản cập nhật trên trình duyệt; cần hoàn tất cấu hình tài khoản/site thật (`MONGO_APP_URI`, `MONGO_SERVICE_URI`, `HEALTH_SITE_ID`, HealthAuth), tách firmware `HOME_ASSESSMENT` (FW-01…05), bật `MEASUREMENT_CONTROL_ENABLED=true` với ACL MQTT và rà soát chuyên môn bảng hỏi trước vận hành thật.

### 01/12/2026 — FW-01: Tách cấu hình `HOME_ASSESSMENT` và bộ điều khiển lệnh đo ESP32

- **FW-01 (REVIEW):** tạo `BuildMode.h` chọn `FIRMWARE_MODE_WEARABLE_EMERGENCY` (`1`, mặc định giữ nguyên bản wearable hiện tại) hoặc `FIRMWARE_MODE_HOME_ASSESSMENT` (`2`); bổ sung `HomeSha256.h`, `HomeMeasurement.h` và `HomeRuntime.h` rồi đấu nối vào `HealthRawDirect.ino` (nhận `start`/`cancel`/`query` trên `measurement_control`, kiểm tra đồng hồ/boot/fence/hạn dùng/trùng lặp bằng NVS CRC32, nút bấm GPIO33 xác nhận/giữ 2s hủy, `SLRAW1` SHA-256, phát `measurement_status` / `device_status`, và chỉ xóa `.ready` sau đủ 30 raw ACK + `measurement_status_ack` `finalized=true`, giữ nguyên `RawSession` 12.632 byte, `raw`/`ack` và `Reminder.h`).
- **Biên dịch & kiểm thử:** compile `WEARABLE_EMERGENCY` (flash 85%, RAM 21%) và `HOME_ASSESSMENT` (flash 86%, RAM 26%) qua `arduino-cli` đều PASS; host C++17 + parity `test_home_firmware.py` 4/4 PASS (`Controller` C++ <-> `MeasurementService`/`MeasurementStatus`/`MeasurementResults`), cụm firmware+contract 63/63 PASS, `health_portal.test_server` 11/11 PASS, `iot_lab/tests/run_data06_regression.py` 221/221 PASS. Nền giao thức và state machine cho FW-02…FW-04 đã có sẵn trong `HomeMeasurement.h`/`HomeRuntime.h`, chờ kiểm thử phần cứng thật tại FW-05 trước khi chốt `DONE`.
- **Chưa làm theo giới hạn:** chưa nạp firmware lên ESP32 (`COM7`) và chưa bật `MEASUREMENT_CONTROL_ENABLED=true`.

### 01/12/2026 — FW-02: Kiểm tra, vá lỗi và chốt chỉ thị LED/còi/log cho toàn bộ luồng đo `HOME_ASSESSMENT`

- **FW-02 (REVIEW):** rà soát FW-01 và bổ sung: kiểm tra trước dung lượng LittleFS (`homeFlashSpaceOK`) ngay khi nhận `start`; fail-fast `sensor_error` khi `!measurementSensorsOK` ở đầu thu hoặc lỗi MLX90614 `5` lần liên tiếp; bảo toàn `command_id` đang chạy trong `CommandCache` khi có >16 `query`; giữ nguyên `session_id` và nháy xanh lại (`homeCapturingActive`) khi bỏ tay giữa chừng không trái thứ tự pha hợp đồng; siết `markRawUploaded()` không ghi đè `CANCELLED`; bỏ qua re-upload khi đã `terminalAcked=1` sau reboot; và chuẩn hóa bộ chỉ thị thuần C++ `HomeIndicator` (11 trạng thái LED, 5 âm còi `CueKind` dùng chung với `Reminder.h`, hàng đợi `HOME_OUTBOX_CAP=12`, log `HOME TRANSITION`/`HOME STATUS` đầy đủ).
- **Biên dịch & kiểm thử:** compile `WEARABLE_EMERGENCY` (85% flash, 21% RAM) và `HOME_ASSESSMENT` (86% flash, 28% RAM, 0 cảnh báo ở các file mới) qua `arduino-cli` đều PASS; `tests.test_home_firmware` 5/5 PASS (đủ các nhánh bình thường, `contact_timeout`, `sensor_error`, `storage_error`, `interrupted`, hủy sau commit, chống trùng lặp và LED/còi); cụm firmware+contract 64/64 PASS; `health_portal.test_server` 11/11 PASS; `iot_lab/tests/run_data06_regression.py` 222/222 PASS; `git diff --check` PASS.
- **Chưa làm theo giới hạn:** chưa nạp firmware lên mạch (`COM7`) và chưa thử vật lý trực tiếp với cảm biến/nút/MQTT/MongoDB thật.

### 01/12/2026 — FW-03: Nhận lệnh đo, chống lặp, rollback NVS và đối soát MQTT không retained / ACL

- **FW-03 (REVIEW):** gia cố `CommandCache::selectSlot()` không đẩy bất kỳ bản ghi `STATUS` còn hạn (`expiresAtS > nowS`) hay `protectedCommandId` đang chạy (`QUERY` chỉ xoay vòng trên `DEVICE_STATUS`; đầy 16 slot `STATUS` thì từ chối an toàn `cacheFull=true`, `rejected / busy` và không tăng `fence`); thêm `StateBackup` + `rollbackCommand()` khôi phục nguyên tử `fence`, `manifest`, CRC + slot `cache` khi ghi NVS thất bại (`storageFault=true`); nâng `priority` báo `busy` trước thiếu flash khi thiết bị đang bận; thêm `check_mqtt.py --home` kiểm tra subscribe `iot/+/measurement_status` và tài liệu phân quyền ACL trong `iot_lab/MQTT_INTERNET.md`.
- **Biên dịch & kiểm thử:** compile `WEARABLE_EMERGENCY` (85% flash, 21% RAM) và `HOME_ASSESSMENT` (86% flash, 28% RAM, 0 cảnh báo ở các file mới) PASS; cụm firmware+contract+worker **66/66 PASS** (`tests.test_home_firmware` 7/7 PASS: lệnh sai/hết hạn/boot/Pre-NTP, replay sau reset, xung đột `cmd_id`, bận không ghi đè, đầy cache 16 slot, rollback lỗi NVS, `qos=1`/`retain=False` từ `MeasurementService`/`MeasurementStatus`, chặn `retained=True` & cross-device topic ở `collector.py`, tách biệt `Reminder` `control`); `health_portal.test_server` **11/11 PASS**; `run_data06_regression.py` **211/224 PASS** (13 lỗi ở `test_health_security.py` có sẵn do TTL `2026-12-01T07:00Z + 8h` hết hạn sau `22:00 UTC+7` theo `datetime.utcnow()` của `mongomock`).
- **Còn mở:** chưa kiểm thử ACL trực tiếp giữa hai tài khoản MQTT trên broker cloud và bo mạch thật (`FW-05`); `PubSubClient` không truyền bit `retained` nên broker/ACL cần chặn `retain` song song với kiểm tra `expected_boot_id` + TTL ≤ 30s trên ESP32.

### 01/12/2026 — FW-04: Manifest bền vững, khôi phục sau mất nguồn và tương thích `RawSession`

- **FW-04 (REVIEW):** giữ nguyên `RawSession` v1 (`12.632` byte, zero `patient_id`/`request_id`) và 3 khóa NVS POD cố định CRC32 trong `"slab-home"` (`fence_v1`, `manifest_v1`, `cache_v1`); siết `validateManifest()` kiểm tra toàn bộ ID/độ dài hex và độ khớp chéo giữa `Manifest` với `lastStatus`; bổ sung `recoverAfterBoot()` kiểm chứng lại `samples_sha256` trên `.ready` trước upload (lệch SHA đặt `storageFault=true`, giữ flash không xóa), chuyển `UPLOADING` bị mất `.ready` sang `FAILED / storage_error` cùng `session_id`, giữ `flashProblem` + `storageFault` trong `setup()` nếu `.ready` hoạt động lỗi CRC, chặn `canDeleteRaw()` khi `storageFault=true` hoặc chưa `terminalAcked`, đồng thời kiểm tra lại SHA ở `flushPending()` (`verifyReadySession()`).
- **Biên dịch & kiểm thử:** compile `WEARABLE_EMERGENCY` (1.125.622B = 85% flash, 71.964B = 21% RAM) và `HOME_ASSESSMENT` (1.136.726B = 86% flash, 94.964B = 28% RAM, 0 cảnh báo ở file mới) PASS; cụm firmware+contract+worker **67/67 PASS** (`tests.test_home_firmware` 8/8 PASS, gồm đủ ma trận 10 điểm reset/mất nguồn, lệch SHA, thiếu `.ready`, cô lập raw không chủ vào `unassigned_sessions`, chỉ xóa sau `finalized=true`); `health_portal.test_server` **11/11 PASS**; `run_data06_regression.py` **226/226 PASS**; `git diff --check` PASS.
- **Còn mở:** giữ `FW-03` và `FW-04` ở `REVIEW`; chưa nạp lên mạch `COM7`, chưa bật `MEASUREMENT_CONTROL_ENABLED=true` và chưa thử mất nguồn vật lý trực tiếp ở `FW-05`.

### 01/12/2026 — FW-05 (Bước 1): Kiểm kê cấu hình và chuẩn bị kịch bản nghiệm thu thật

- **FW-05 (DOING):** rà soát toàn bộ cấu hình thực tế qua [check_fw05_readiness.py](../../iot_lab/check_fw05_readiness.py) (ẩn hoàn toàn bí mật, kèm test trong `test_home_firmware.py`), chốt bản build `.build/fw01-home` (`-DFIRMWARE_MODE=2`) và quy trình khôi phục nguyên trạng `.build/fw01-wearable` (`Erase All Flash = Disabled`), và lập kịch bản nghiệm thu mục 3–5 chi tiết tại [KIEM_KE_VA_KICH_BAN_NGHIEM_THU_V1.md](minh-chung/FW-05/KIEM_KE_VA_KICH_BAN_NGHIEM_THU_V1.md).
- **Điểm chặn còn mở trước khi nạp mạch & bật điều khiển:** (1) `MqttCloud.h` và `iot_lab/.env` hiện dùng chung 1 tài khoản MQTT (`013567ac`), cần tách riêng user cho `esp32-01` vs service với ACL `retain=False`; (2) `MONGO_APP_URI`, `MONGO_SERVICE_URI`, `MONGO_SCHEMA_URI`, `HEALTH_SITE_ID` đang trống; (3) DB mục tiêu `signal_lab_home` hiện có `4.680` bản ghi wearable `raw_inbox` nhưng chưa có schema DATA-02..06, chưa bootstrap admin/operator hay đăng ký `esp32-01`; (4) cần dừng tiến trình `collector.py` cũ (`11:39:54 AM`) trước khi khởi chạy bản bật điều khiển; (5) ESP32 chưa cắm cổng USB-Serial (`arduino-cli board list` mới thấy `COM3..COM6` Bluetooth). Chưa nạp ESP32 và giữ `MEASUREMENT_CONTROL_ENABLED=false`.
