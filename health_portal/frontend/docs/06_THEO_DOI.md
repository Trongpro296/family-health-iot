# Theo dõi 20 nhiệm vụ React gia đình v2

R01–R13, R19 và R20 đã **DONE**; R14 **REVIEW** (còn zoom trình duyệt thật), R15 **DONE**, R16 **hoàn tất phần mềm, REVIEW cho HOME thật đã hoãn**, R17 **REVIEW** (đã ghép Python và thử rollback), R18 **REVIEW — phần mềm/tài liệu bàn giao hoàn tất, còn tài khoản/HOME/zoom thật**. React release dc2acf2fb62d6238 tại 8600; run.bat mặc định React. Không chia người phụ trách.

Thứ tự: R01 → R02 → R03 → R04 → R05 → R06 → R07 → R08 → R09 → R10 → R11 → R12 → R13 → R19 → R20 → R14 → R15 → R16 → R17 → R18.

Trạng thái: TODO → DOING → REVIEW → DONE; BLOCKED phải có vướng mắc và bước gỡ cụ thể.

| Mã | Nhiệm vụ | Phụ thuộc | Công sức | Trạng thái | Minh chứng |
|---|---|---|---|---|---|
| R01 | [Kiểm kê baseline gia đình đang chạy](tasks/R01_KIEM_KE_VA_BASELINE.md) | Không | 4–6 giờ | DONE | [Baseline](evidence/R01/baseline.md) · [Kiểm thử](evidence/R01/README.md) · [Trực quan 03/12](evidence/R01/visual-review.md); 26 ảnh desktop/390px, số đo tải kèm giới hạn |
| R02 | [Thiết kế React/Tailwind cho gia đình](tasks/R02_HE_THONG_THIET_KE.md) | R01 | 4–6 giờ | DONE | [Thiết kế](evidence/R02/README.md) · [Ảnh và kiểm tra trực quan](evidence/R02/visual-review.md); đã sửa nút phân trang đủ 44×44px |
| R03 | [Bố cục và hành trình theo dõi gia đình](tasks/R03_WIREFRAME_VA_DIEU_HUONG.md) | R02 | 4–6 giờ | DONE | [Đặc tả](evidence/R03/README.md) · [Kiểm tra trực quan](evidence/R03/visual-review.md) |
| R04 | [Khởi tạo React/Tailwind và môi trường demo riêng](tasks/R04_KHOI_TAO_REACT_TAILWIND.md) | R03 | 5–7 giờ | DONE | [Kiểm tra kỹ thuật](evidence/R04/README.md) · [Trực quan](evidence/R04/visual-review.md); demo/refresh/logout đạt tại 5175→8601 |
| R05 | [API, cookie, CSRF và cache đúng thành viên](tasks/R05_API_SESSION_VA_CACHE.md) | R04 | 6–8 giờ | DONE | [Kỹ thuật](evidence/R05/README.md) · [Trực quan và sửa lỗi](evidence/R05/visual-review.md); 13/13 test, lint/build đạt |
| R06 | [Khung trang tám mục và component dùng chung](tasks/R06_KHUNG_TRANG_VA_COMPONENT.md) | R04, R02 | 5–7 giờ | DONE | [Kỹ thuật](evidence/R06/README.md) · [Trực quan](evidence/R06/visual-review.md); tám URL, dialog và drawer đạt |
| R07 | [Đăng nhập và quyền theo không gian hiện hành](tasks/R07_DANG_NHAP_VA_PHAN_QUYEN.md) | R05, R06 | 4–6 giờ | DONE | [Kỹ thuật](evidence/R07/README.md) · [Trực quan](evidence/R07/visual-review.md); guard, quay lại trang, Operator, F5/logout đạt |
| R08 | [Thành viên gia đình và chọn đúng hồ sơ](tasks/R08_HO_SO_NGUOI_DEN.md) | R07 | 5–7 giờ | DONE | [Kỹ thuật](evidence/R08/README.md) · [Trực quan](evidence/R08/visual-review.md); tạo/sửa, consent, tìm kiếm, chọn/bỏ chọn đạt |
| R09 | [Đo định kỳ và ghi nhận tình trạng tách biệt](tasks/R09_LUOT_VA_BANG_HOI.md) | R08 | 6–9 giờ | DONE | [Kỹ thuật](evidence/R09/README.md) · [Review trực quan và sửa lỗi](evidence/R09/visual-review.md); 34/34 test, lint/build đạt |
| R10 | [Màn hình đo tập trung và điều phối ESP32](tasks/R10_DIEU_PHOI_DO_ESP32.md) | R09, R05 | 8–12 giờ | DONE | [Kỹ thuật](evidence/R10/README.md) · [Trực quan và sửa bố cục](evidence/R10/visual-review.md); 40/40 test, lint/build đạt; phần cứng thật R16/R18 |
| R11 | [Kết quả gọn, nhật ký và lịch sử thành viên](tasks/R11_KET_QUA_VA_PHAN_TRANG.md) | R10 | 7–10 giờ | DONE | [Kỹ thuật](evidence/R11/README.md) · [Review trực quan](evidence/R11/visual-review.md); partial, journal, phân trang/lọc/back đạt; 45/45 test, lint/build đạt |
| R12 | [Waveform mở khi cần và xu hướng theo ngày](tasks/R12_BIEU_DO_WAVEFORM.md) | R11 | 6–8 giờ | DONE | [Kỹ thuật](evidence/R12/README.md) · [Review trực quan](evidence/R12/visual-review.md); desktop/mobile đạt; 55/55 test, lint/build PASS |
| R13 | [Tổng quan gia đình và thiết bị](tasks/R13_TONG_QUAN_VA_THIET_BI.md) | R08, R10, R11 | 3–5 giờ | DONE | [Kỹ thuật](evidence/R13/README.md) · [Review trực quan](evidence/R13/visual-review.md); desktop/mobile đạt; 55/55 test, lint/build PASS |
| R19 | [Lịch nhắc đo theo từng thành viên](tasks/R19_LICH_NHAC_THEO_THANH_VIEN.md) | R08, R05, R06 | 4–6 giờ | DONE | [Kỹ thuật](evidence/R19/README.md) · [Review trực quan](evidence/R19/visual-review.md); bật/tắt, snooze/done, đổi hồ sơ đạt; 59/59 test chạy độc lập, lint/build PASS |
| R20 | [Hiểu kết quả, xuất lịch sử và yêu cầu xóa](tasks/R20_GIAI_THICH_VA_QUAN_LY_DU_LIEU.md) | R07, R08, R11 | 6–9 giờ | DONE | [Triển khai, kiểm thử & trực quan](evidence/R20/README.md); 66/66 React + 24/24 Python, lint/build PASS; admin fixture, không purge thật |
| R14 | [Responsive và truy cập cho gia đình](tasks/R14_RESPONSIVE_VA_TRUY_CAP.md) | R06, R09, R12, R13, R19, R20 | 5–7 giờ | REVIEW | [Triển khai & 32 viewport](evidence/R14/README.md); 71/71 test, lint/build PASS; còn zoom 200% thật |
| R15 | [Hiệu năng, cache và thời hạn phiên](tasks/R15_HIEU_NANG_VA_TRANG_THAI.md) | R10, R12, R13, R19, R20 | 4–6 giờ | DONE | [Triển khai & performance](evidence/R15/README.md); 77/77 React + 24/24 portal, lint/build PASS; JS giảm 27,3%, chưa đo cloud/ACK |
| R16 | [Kiểm thử đủ luồng gia đình và hồi quy](tasks/R16_KIEM_THU_HOI_QUY.md) | R07, R08, R09, R10, R11, R12, R13, R14, R15, R19, R20 | 10–14 giờ | REVIEW | **Phần mềm hoàn tất** · [IAB & kiểm thử](evidence/R16/README.md); 83/83 React, 13/13 HTTP E2E, 24/24 portal, 236/236 DATA-06; chỉ còn HOME thật đã hoãn |
| R17 | [Build cùng Python và chuyển có rollback](tasks/R17_BUILD_VA_CHUYEN_GIAO_DIEN.md) | R16 | 5–7 giờ | REVIEW | [Build, IAB và rollback 8600](evidence/R17/README.md); React 83/83, E2E 13/13, portal/static 37 PASS + 1 SKIP; React đang chạy 8600 |
| R18 | [Nghiệm thu và bàn giao website React gia đình](tasks/R18_NGHIEM_THU_VA_BAN_GIAO.md) | R17 | 3–5 giờ | REVIEW | [Nghiệm thu build Python, hướng dẫn & backlog](evidence/R18/README.md); tám mục/hai nhánh IAB, JSON tải/scope đúng; 83/83 React, 13/13 API, 37 PASS + 1 SKIP portal; còn vận hành thật |
