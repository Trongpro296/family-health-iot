# Bổ sung CA vào firmware — 29/11/2026

- Người dùng đã điền Wi-Fi và hostname/port/username/password MQTT trên máy.
- Trong Downloads có `emqxsl-ca.crt` và `server.crt`. Chọn `emqxsl-ca.crt`, file người dùng vừa tải cho cấu hình EMQX.
- Chứng chỉ đọc được bằng Python SSL, một khối PEM, subject/issuer **DigiCert Global Root G2**, hiệu lực ghi trong chứng chỉ từ 01/08/2013 đến 15/01/2038.
- Đã thay riêng khai báo `CLOUD_CA` trong `firmware/HealthRawDirect/MqttCloud.h` bằng nội dung PEM. Kiểm tra các phần còn lại của header không đổi.
- Header riêng vẫn được Git bỏ qua. Không ghi credentials vào báo cáo, template hoặc output.
- Chưa thực hiện TLS handshake với broker; đọc được chứng chỉ không chứng minh broker thực tế tin cậy CA này. Chưa thử MQTT auth/ACL, chưa đồng bộ cấu hình backend, chưa upload.
- Kết quả compile PASS trước đó là bản placeholder. Sau khi cấu hình thật hoàn thiện cần Verify lại, xác nhận flash/partition và chuẩn bị collector trước thử đầu cuối.
