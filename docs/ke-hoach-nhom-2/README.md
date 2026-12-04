# Kế hoạch triển khai nhóm 2 — Trợ lý sức khỏe tại nhà

Ngày lập: **29/11/2026**, cập nhật phạm vi **30/11/2026**, múi giờ **Asia/Saigon (UTC+7)**. Phiên bản kế hoạch: **1.2**.

Đây là bộ tài liệu lập kế hoạch; việc ghi một chức năng không xác nhận đã triển khai hoặc kiểm thử. Tiến độ thực tế xem tracker và bằng chứng. Không phân công nhân sự.

BASE-02 đã đổi từ một hộ gia đình sang **một điểm đo dùng chung, người vận hành đăng nhập và nhập hồ sơ cho người đến** theo lựa chọn của người dùng. [Phạm vi sản phẩm v1](minh-chung/BASE-02/PHAM_VI_SAN_PHAM_V1.md).

## 1. Mục tiêu

Hoàn thành nguyên mẫu phần cứng + firmware + app dựa trên Signal Lab, chạy được luồng:

**Chọn hồ sơ → khai triệu chứng → tạo yêu cầu đo → ESP32 thu/gửi → gắn đúng phiên → xem kết quả có giải thích → lưu lịch sử → xuất phiếu.**

Điểm mới cần chứng minh là quản lý nhiều người và liên kết triệu chứng–phiên đo–kết quả; không tính lại pipeline đã có thành đóng góp mới.

## 2. Cách đọc

**Mỗi công việc có một file riêng:** mở [danh sách 34 công việc](cong-viec/README.md), chọn mã nhiệm vụ để làm theo checklist. Các file 03–08 hiện là mục lục nhóm và điều kiện chung; nội dung chi tiết chỉ nằm trong file công việc.

| File | Nội dung | Sử dụng khi |
|---|---|---|
| [01_PHAM_VI_VA_MOC_NGHIEM_THU.md](01_PHAM_VI_VA_MOC_NGHIEM_THU.md) | Phạm vi, giả định, quyết định, mốc và rủi ro | Bắt đầu hoặc điều chỉnh phạm vi |
| [02_LICH_TRIEN_KHAI.md](02_LICH_TRIEN_KHAI.md) | Lịch 20 ngày làm việc + dự phòng, đầu ra mỗi ngày | Lập lịch hằng ngày |
| [03_NEN_TANG_PHAN_CUNG_FIRMWARE.md](03_NEN_TANG_PHAN_CUNG_FIRMWARE.md) | BASE-01…03, HW-01…02, FW-01…05 | Làm nền tảng, mạch và firmware |
| [04_DU_LIEU_BACKEND_GIAO_THUC.md](04_DU_LIEU_BACKEND_GIAO_THUC.md) | DATA-01…06, schema, MQTT, trạng thái và phục hồi | Làm backend và tích hợp |
| [05_APP_VA_TRAI_NGHIEM.md](05_APP_VA_TRAI_NGHIEM.md) | UI-01…05, màn hình và hành vi người dùng | Làm app |
| [06_BANG_HOI_VA_QUY_TAC.md](06_BANG_HOI_VA_QUY_TAC.md) | RULE-01…03, phiên bản và phạm vi đánh giá | Làm bảng hỏi và kết quả |
| [07_KIEM_THU_VA_MINH_CHUNG.md](07_KIEM_THU_VA_MINH_CHUNG.md) | QA-01…06, ca kiểm thử, cách lưu bằng chứng | Kiểm thử và nghiệm thu |
| [08_BAO_CAO_DEMO_VA_BAN_GIAO.md](08_BAO_CAO_DEMO_VA_BAN_GIAO.md) | DOC-01…04, kế thừa, demo và bàn giao | Chuẩn bị báo cáo cuối kỳ |
| [09_THEO_DOI_CONG_VIEC.md](09_THEO_DOI_CONG_VIEC.md) | 34 nhiệm vụ, trạng thái, nhật ký và lỗi | Cập nhật tiến độ |

## 3. Quy ước thực hiện

- Mã nhiệm vụ là cố định; ngày có thể dịch khi lịch học hoặc hạn nộp thay đổi.
- Các ngày là lịch đề xuất, giả định bắt đầu thứ Hai **30/11/2026**, 5 ngày làm việc/tuần. Chưa có hạn nộp chính thức hoặc thông tin nghỉ học.
- Kế hoạch có những việc có thể làm đồng thời, không giả định toàn bộ khối lượng chỉ là 20 ngày công. Ghi công sức thực tế sau tuần đầu để điều chỉnh.
- Trạng thái ban đầu của cả 34 nhiệm vụ là `TODO`. Chỉ đánh dấu `DONE` khi đạt tiêu chí và có bằng chứng.
- Có thể bắt đầu phần độc lập trước, nhưng không đóng nhiệm vụ khi phụ thuộc bắt buộc còn thiếu.
- Kiểm thử tích hợp bắt đầu tuần 2, không để ghép phần cứng và app đến tuần cuối.
- Dùng database, device ID và hồ sơ giả riêng khi thử lỗi. Giữ bí mật kết nối ngoài Git.
- Đường dẫn module mới trong kế hoạch là dự kiến; ghi lại quyết định khi thay tên.

## 4. Cách cập nhật cuối ngày

1. Mở lịch, xác định đầu ra của ngày và các nhiệm vụ liên quan.
2. Bấm mã nhiệm vụ trong lịch hoặc tracker để mở file riêng; đọc phụ thuộc và làm theo checklist.
3. Ghi ngày bắt đầu/kết thúc thực tế, trạng thái và liên kết bằng chứng vào file 09.
4. Nếu bị chặn, ghi nguyên nhân, tác động, việc có thể làm tiếp và ngày kiểm tra lại.
5. Nếu trễ mốc, chuyển việc mở rộng ra sau; không bỏ chống gán nhầm người, kiểm tra chất lượng hay thử mạch thật.

## 5. Nguồn lập kế hoạch

- [Đề xuất nhóm 2](../../DE_XUAT_NHOM_2_TRO_LY_SUC_KHOE_TAI_NHA.md).
- [Đề xuất nhóm 1 để đối chiếu ranh giới](../../DE_XUAT_NHOM_1_CANH_BAO_VA_DINH_VI.md).
- [README dự án](../../README.md), [firmware](../../firmware/HealthRawDirect/README.md), [phân tích chỉ số](../../iot_lab/ANALYSIS.md), [lịch/nhắc đo](../LICH_DO_VA_THONG_BAO.md).
- Mốc mã nguồn quan sát khi lập kế hoạch: `25787c08e7a31d6e296beb55bd17a2042a29cca0`. Đây là HEAD hiện tại, **chưa xác nhận là commit bàn giao giữa kỳ**. Nhiệm vụ BASE-01 phải xác định mốc thực tế và ghi nhận các file chưa được Git theo dõi.

## 6. Thứ tự ưu tiên

1. Nền tảng đo thật ổn định và hợp đồng định danh.
2. Luồng A/B không trộn phiên, chịu được gửi lặp và replay.
3. Bảng hỏi, nhận xét có giải thích, lịch sử và phiếu.
4. Thử lỗi, hoàn thiện mạch, bằng chứng và báo cáo.
5. Chỉ làm phần mở rộng sau khi các mốc nghiệm thu chính đạt.
