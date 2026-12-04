# DATA-01 — Hợp đồng dữ liệu và điều khiển đo v1

Ngày: **30/11/2026**, UTC+7. Trạng thái: đặc tả có kiểm thử, **chưa tích hợp runtime**. Phạm vi theo [BASE-02](../BASE-02/PHAM_VI_SAN_PHAM_V1.md): một điểm đo, một ESP32, operator/admin tiếp nhận nhiều người không cần quan hệ gia đình. Giữ nguyên thuật toán đo hiện tại theo yêu cầu người dùng.

Tài liệu này là nguồn chi tiết thay phần giao thức dự kiến trong file nhiệm vụ. Schema máy đọc: [schema.json](../../../../contracts/measurement-v1/schema.json); ví dụ giả: [examples.json](../../../../contracts/measurement-v1/examples.json); mã tham chiếu chưa kết nối collector: [measurement_contract.py](../../../../iot_lab/measurement_contract.py).

## 1. Phiên bản, ID và thời gian

| Đối tượng | Nơi tạo và định dạng | Quy tắc |
|---|---|---|
| site/user/patient/assessment | Backend: `site_`, `usr_`, `pat_`, `asm_` + UUID v4 dạng 32 hex thường | ID bất biến, tên không unique. `TEST-SITE-01`, `DEMO-A` là code/nhãn, không thay opaque ID. |
| request/command | Backend: `req_`, `cmd_` + UUID v4 dạng 32 hex | Retry cùng thao tác dùng lại command_id và nội dung; cancel/query là command mới. Một assessment có nhiều request. |
| app operation | Server UI: `op_` + UUID v4 dạng 32 hex | Giữ token qua double click/rerun của cùng thao tác; chỉ dùng backend, không đưa xuống ESP32. |
| device | Cấu hình và registry: `[A-Za-z0-9_-]{1,31}` | Test `TEST-HOME-01`; hiện thật `esp32-01`. Không đổi ID thật trong công việc này. |
| boot | ESP32: `boot_` + 32 hex ngẫu nhiên mỗi lần boot | Không dùng boot ID thay session. Replay status cũ giữ nguyên boot đã ghi trong payload. |
| session | ESP32 cấp một lần trước accepted, `[A-Za-z0-9_.:-]{1,79}` | Tương thích tên hiện tại. Lưu manifest trước phản hồi; thu lại nội bộ dùng ID đã cấp, reset giữa thu không tạo lượt thứ hai cùng request. |
| lease token / fence | Backend: token 32 hex ngẫu nhiên; fence số nguyên 1…2147483647 tăng theo device | Giữ last_fence bền vững ở backend và ESP32. Không quay vòng/reset counter khi reboot; cạn miền thì dừng để xử lý. Token là định danh khóa, không thay xác thực MQTT. |

Control/status/manifest version **1**, raw wire vẫn version **2**, RawSession trên flash vẫn version **1 / 12.632 byte / 1.500 cặp / 30×50 / 100 Hz**. Không thêm patient vào struct raw. Phiên cũ không có binding không tự được gán người.

DB lưu thời gian UTC dạng BSON datetime; JSON API ghi ISO8601 có múi giờ; **wire MQTT dùng Unix seconds** `issued_at_s/expires_at_s/reported_at_s`. `uptime_ms`, `start_read_us/end_read_us` giữ đúng đơn vị và không phải giờ tuyệt đối. `measured_at=null` + `time_confidence=unknown` khi không xác minh được; `received_at` do backend tạo, không thay giờ đo. Onset triệu chứng lưu riêng value/precision/source, phân biệt unknown và chưa trả lời.

## 2. Collection và index

Các document nghiệp vụ có `schema_version=1`, `site_id`, created_at/updated_at và `version` cho CAS khi sửa (trừ inbox/audit bất biến). ID nội bộ là string theo bảng; enum dùng chữ thường. Danh sách dưới là tối thiểu; DATA-02 tạo schema/index, không coi collection đang có sẵn.

| Collection / owner ghi | Trường bắt buộc ngoài trường chung | Index và điều kiện |
|---|---|---|
| `sites` / admin | `_id`, code, display_name, enabled | unique code; site là phạm vi vận hành |
| `users` / admin | `_id`, login, password_hash, enabled, memberships `[{site_id,role}]` | unique login đã chuẩn hóa; role operator/admin. Không lưu mật khẩu rõ hoặc vào audit |
| `devices` / admin + worker | `_id` device, site_id, mode, enabled, last_seen, observed_boot_id, protocol_version | device thuộc đúng một site trong v1; không tự chuyển site khi nhận payload |
| `patients` / operator | `_id`, display_name, birth `{value,precision}` hoặc null, consent `{granted,at,actor,version}`, status | site_id+status; tên không unique; unknown tuổi không biến thành 18 |
| `assessments` / operator + worker | `_id`, patient_id, actor_id, answers typed, questionnaire_version, review_mode, scope, status | site_id+patient_id+created_at; không đổi patient khi request đã tạo |
| `measurement_requests` / operator tạo, worker chuyển trạng thái | `_id`, assessment_id, patient_id, device_id, actor_id, lease_token, fence, state, phase_deadlines, input_digest, nullable session_id, cancel_requested | site+assessment+created_at; request ID unique; patient/assessment/device/site phải khớp |
| `device_leases` / worker | `_id=device`, owner_request hoặc null, token/fence, state idle/held/reconciling, deadline, query_id, version | một document/device, **không TTL**; CAS theo version/state/owner |
| `measurement_outbox` / worker | `_id=command_id`, request_id nullable, device_id, immutable payload/digest, not_after, state, attempts, next_attempt_at | state+next_attempt_at; index request_id; publish không tự là accepted |
| `measurement_status_inbox` / collector | device_id, request_id, revision, digest, nguyên payload, received_at, processing_state | unique device+request+revision; cùng khóa khác digest là conflict |
| `device_observations` / collector | `_id=command_id`, device_id, boot_id, nguyên snapshot, received_at | query ID unique; phản hồi mâu thuẫn cùng query bị đánh dấu, hỏi lại bằng ID mới |
| `session_assignments` / worker | device_id, session_id, request_id, assessment_id, patient_id, source, evidence_digest, assignment_version | unique device+session và unique request; source verified_manifest hoặc admin_correction |
| `assessment_results` / analysis worker | request/session/assessment/patient IDs, input_digest, algorithm_version, rule_version, questionnaire_version, mode, metrics, missing, quality, calibration_status, time metadata, outcome | unique device+session+input_digest+algorithm_version+rule_version+assignment_version; kết quả cũ superseded khi sửa gán |
| `assessment_audit` / backend | `_id`, site_id, actor, action, target IDs, reason, at, version trước/sau cần thiết | site+target+at; bất biến, hạn chế lời khai, không secret |

`raw_inbox/raw_timeseries/processed_timeseries` và alert/reminder hiện tại giữ nguyên ý nghĩa. Gán người nằm trong assignment, không sửa raw. Kết quả `metrics` tách từng kênh `{value|null,unit,technical_valid,source}`; outcome `usable/partial/quality_failed/cancelled/out_of_scope`. Thiếu chỉ số không đổi thành 0 hoặc tự thành bình thường. `clinical_level=null`, `calibration_status=unvalidated` với pipeline hiện tại; `review_mode=demo_only` không chạy quy tắc thử trên hồ sơ thực.

Đóng băng `input_digest` của phân tích: SHA256 canonical JSON của object gồm `raw_batches` (danh sách `{batch_index,digest}` từ raw đã normalize, sắp tăng batch_index), `patient_id`, `assignment_version`, `answers` typed, `questionnaire_version`, `scope`, `temperature_reference` (object nguồn riêng hoặc null). Batch digest theo validator raw version 2 hiện hành nên bao gồm nhiệt độ/timing/analysis_mode/LED khi có; không chứa sent_at/received_at. Kết quả lưu thêm algorithm_version và rule_version trong khóa unique. Cùng raw nhưng sửa lời khai, nguồn nhiệt độ hoặc assignment tạo kết quả mới; retry vận chuyển không tạo kết quả mới. Thay cách canonical/normalize phải nâng phiên bản, không ghi đè kết quả cũ.

## 3. MQTT, kích thước và kiểm tra đầu vào

| Topic | Publisher → subscriber | Loại / giới hạn UTF-8 |
|---|---|---|
| `iot/<device>/measurement_control` | worker → đúng ESP32 | command: start/cancel/query, **1024 byte** |
| `iot/<device>/measurement_status` | ESP32 → collector | request status **1536 byte** hoặc query device_status **768 byte** |
| `iot/<device>/measurement_status_ack` | collector/worker → đúng ESP32 | status_ack **512 byte** |

Tất cả không retain; từ chối control/status/ack nhận với cờ retained. Backend publish QoS1; **PubSubClient ESP32 hiện publish QoS0**, dùng retry và ACK ứng dụng cho request status, không gọi là QoS1 đầu cuối. Raw/ack, event/event_ack, command, control/control_ack hiện tại không đổi. Broker ACL giới hạn thiết bị chỉ đúng nhánh của nó; worker có quyền control, collector nhận status/raw và trả ACK; web không giữ thông tin MQTT trong browser.

Schema từ chối field lạ, version lạ, bool thay integer, ID sai, duplicate JSON keys và vượt byte limit. Không gửi site/patient/tên/triệu chứng xuống thiết bị. `digest` = SHA256 JSON của status bỏ field digest, khóa sắp alphabet, compact, ASCII escape, không NaN; đây là checksum/idempotency, không phải chữ ký xác thực. Ví dụ đã có digest/ACK hợp lệ trong examples.json. Với schema version mới phải nâng version, không lén thêm field bắt buộc.

Lỗi wire dùng `reason` enum trong schema; lỗi schema ở receiver chỉ ghi loại lỗi/byte count, không lưu nguyên payload tùy ý. Payload không đọc được ID không tạo request hay ACK `saved=true`. Xung đột revision/digest vào quarantine kỹ thuật, không tự xử lý thành phiên mới.

### Command

Mọi field trong schema đều gửi rõ, kể cả null. Start/cancel bắt buộc request_id, lease_token, fence, expected_boot_id. Query đọc trạng thái có thể để ba trường identity và expected_boot_id null; không được chỉ null một phần identity.

TTL command tối đa **30 giây**, điều kiện mới là `issued_at_s <= now_s < expires_at_s`. Start mới chỉ nhận khi đồng hồ đáng tin, boot khớp, device mode HOME sẵn sàng, lease fence mới hợp lệ, không backlog/request chưa đối soát. Query chỉ đọc được phép khi chưa có NTP; không cấp quyền thu mới. Cancel mạng chưa xác minh thời hạn bị từ chối; nút hủy tại mạch vẫn hoạt động không phụ thuộc NTP.

Trình tự: validate schema/topic → kiểm tra command_id/digest đã xử lý → exact duplicate trả lại phản hồi đã lưu, **không thực hiện lần nữa**, kể cả lệnh đã hết hạn → lệnh mới kiểm tra expiry/clock/boot/fence/token → ghi manifest/fence → accepted → chờ nút xác nhận → đo. Cùng command ID khác nội dung là conflict. Request cũ/fence cũ không mở lượt mới; cancel sai request/token/fence không chạm request đang hoạt động. Start bị busy không được xếp hàng âm thầm.

### Request status và ACK

`revision` tăng theo request và lưu bền vững qua reboot; retry gửi **nguyên bytes/digest/revision** cũ. Đổi boot hoặc thời gian trong status cũ sẽ tạo conflict; cập nhật logic mới phải tăng revision. `sample_count` là số cặp trong **file đã commit** (0 hoặc 1500), không phải tiến trình live.

- Accepted tạo session một lần và persist trước publish. Các state từ accepted tới complete có session_id và reason=none.
- Uploading/complete có đủ 1500 và `samples_sha256`. Failed/cancelled/rejected phải có lý do. Request đã có session giữ ID đó khi lỗi/hủy.
- SHA mẫu: SHA256 của bytes `SLRAW1\0` + uint16 LE Fs + uint16 LE count + 1500 cặp **uint32 LE RED rồi IR** theo index. Chỉ định danh đúng chuỗi ADC; nhiệt độ/timing và phiên bản thuật toán nằm trong input_digest của phân tích. Không dùng CRC32 file làm hash có thể tính lại từ wire.
- Collector lưu status inbox bền vững trước ACK `saved=true`; worker đối soát assignment/raw và kết quả sau đó. ACK khớp device/request/revision/digest.
- ACK **`finalized=false`**: đã lưu status, còn chờ đối soát. **Không cho xóa metadata hoặc giải phóng thiết bị.** Worker gửi lại ACK của terminal status với `finalized=true` sau khi xử lý xong trạng thái terminal; complete cần raw liên tục + SHA đúng + assignment đúng + phân tích/kết quả đã lưu. Quality_failed vẫn có thể finalized khi kết quả lỗi chất lượng được lưu đúng.
- HOME chỉ xóa raw sau 30 raw ACK **và** terminal metadata finalized tương ứng. Giữ manifest/tombstone/fence qua reboot; wearable cũ giữ chính sách cũ. `saved` không có nghĩa đúng chất lượng, đúng người hoặc đánh giá đã hoàn tất.

### Query snapshot và bằng chứng idle

`device_status` trả command_id của query, boot_id hiện tại, active_request/fence, last_fence bền vững, phase, số raw/metadata pending. Query mới mỗi lần đối soát; retry cùng query dùng phản hồi đã cache. Sau reset cache mất hoặc phản hồi mâu thuẫn, backend tạo query ID mới, không dùng phản hồi cũ làm bằng chứng.

Chỉ release lease khi: request/backend terminal đã xử lý và finalized, snapshot từ đúng device trả lời query đang chờ trong **15 giây**, boot phù hợp lần quan sát mới, phase idle, không active_request, raw_pending=metadata_pending=0, last_fence không lùi và ≥fence đang đối soát. `idle_proven()` chỉ kiểm tra phần cấu trúc/echo/fence; caller còn phải kiểm tra freshness, device, boot và terminal DB. Không release chỉ vì heartbeat hay TTL hết. Claim tiếp theo dùng fence > cả backend counter và last_fence đã xác minh.

**Bổ sung khi triển khai DATA-03 (30/11/2026):** quy tắc trên dành cho request đã được thiết bị chấp nhận. Có thêm nhánh `not_started` để không giữ khóa vô hạn khi lệnh chưa tới thiết bị: start đã hết hạn; backend chưa từng xác nhận accepted/device_state/session; query được tạo **sau** hạn start, gửi thật qua worker và trả lời trong 15 s; snapshot đúng device/query, idle, không raw/metadata pending, clock_synced=true; last_fence không lùi so với lần quan sát trước nhưng **nhỏ hơn fence mới chỉ được backend cấp cho request này**. Khi đó thiết bị chưa commit fence của lượt đo và lệnh mới hết hạn không được phép bắt đầu nữa; worker đóng expired/cancelled với outcome=not_started, ghi closure_query_id/audit rồi release nguyên tử. Không giả metadata ACK finalized từ thiết bị cho lượt chưa tồn tại. Nếu thiếu một điều kiện, giữ reconciling. Fence backend vẫn giữ nguyên và tăng cho request kế tiếp; không hạ xuống last_fence của thiết bị.

Payload wire/schema version 1 không đổi; đây là làm rõ quy tắc release. Với request đã accepted, terminal metadata finalized vẫn bắt buộc như trước. Quy tắc dựa vào firmware HOME giữ fence bền vững và từ chối start mới đã hết hạn; chưa được kích hoạt trên firmware wearable hiện tại.

**Bổ sung DATA-04 (30/11/2026):** terminal rejected/failed/cancelled trước accepted, không session và không conflict, có metadata đã final cũng được đối soát not_started bằng các điều kiện expiry/query/fence trên. Giữ nguyên state terminal và ghi outcome=not_started; không giả thành một lượt đã đo. Đây là trường hợp thiết bị từ chối trước khi commit fence. Nếu đã có session/accepted thì chỉ dùng nhánh terminal finalized và snapshot với fence đủ cao.

## 4. Trạng thái và race

| Lớp | Trạng thái / nơi quyết định |
|---|---|
| Device request | accepted → waiting_confirmation → waiting_contact → acquiring → uploading → complete; failed/cancelled từ nhánh đang chạy; rejected trước accepted. Firmware quyết định, manifest lưu. |
| Device availability | idle/busy/recovering/fault. Snapshot theo query; complete request không mặc nhiên idle. |
| Backend request | created → dispatched → accepted → waiting_confirmation → waiting_contact → acquiring → uploading → analyzing → completed; rejected/expired/failed/cancelled terminal; reconciling là nhánh chờ xác minh. Worker CAS quyết định. |
| Assessment | draft → submitted → waiting_measurement → evaluating → completed; needs_remeasure/out_of_scope/cancelled riêng. Operator bắt đầu, worker cập nhật. |
| Result | usable/partial/quality_failed/cancelled/out_of_scope; bất biến theo version, có superseded sau sửa gán. Không dùng cờ raw complete thay outcome. |

Status có revision thấp hơn đã áp dụng: lưu lịch sử/ACK đúng digest, không quay lui. Cùng revision cùng digest: duplicate, không tạo tác dụng lần hai; khác digest: conflict. Có thể nhảy tới phase cao hơn vì status trung gian bị mất; không đi lùi phase theo status mới hơn. Thu lại nội bộ vì tiếp xúc kém vẫn ở acquiring trong cùng budget, không phát accepted mới hoặc tăng session. Terminal không đổi sang terminal khác do status muộn; conflict phải đối soát. Reducer tham chiếu chỉ cập nhật device_state, không tự hoàn tất assessment.

Cancel đặt `cancel_requested=true` có actor/time bằng CAS trước publish. Firmware chưa terminal thì dừng và persist cancelled; đã complete thì không đổi complete thành cancelled mà trả snapshot/trạng thái hiện có. Backend giữ dấu vết raw/kết quả và đánh dấu lượt không được dùng tự động theo yêu cầu hủy; không đổi người, không xóa thầm bằng chứng. Race complete/cancel giải bằng bản ghi CAS + snapshot, không theo thời gian nhận cuối cùng.

Lease hết hạn/thiết bị không phản hồi: reconciling, không cấp lượt khác. Có raw trước status: lưu raw và ACK theo hợp đồng cũ, tạm chưa gán; chỉ join theo identity manifest đã xác minh. Có status trước raw: lưu metadata chờ raw; không báo có chỉ số. Ánh xạ cần kiểm tra site/device/request/assessment/patient ở server, sample hash và uniqueness; không có đường join “mới nhất”.

## 5. Thời hạn v1 và retry

Đây là **mặc định thiết kế**, chưa đo toàn bộ luồng điều khiển trên mạch. Căn cứ: code đang tìm mẫu tối đa 60 s, upload budget 300 s, ACK retry raw 2 s; log các phiên đã nhận cho thấy khoảng 10–12 s gửi 30 gói ở mạng thử. Không dùng các quan sát này để tuyên bố đảm bảo thời gian mọi mạng.

| Pha | Mặc định | Hết hạn |
|---|---:|---|
| Fresh query | 15 s | Không dùng snapshot muộn làm bằng chứng release; hỏi lại ID mới |
| Lệnh start/cancel/query | 30 s | Lệnh mới hết hạn bị từ chối; request dispatched không có xác nhận vào reconciling |
| Chờ xác nhận nút | 120 s sau accepted | confirmation_timeout, không bắt đầu muộn; reboot không kéo dài deadline |
| Chờ tiếp xúc + thu/tìm cửa sổ | Tổng 60 s sau xác nhận nút | contact_timeout hoặc kết quả file đầy đủ gần nhất theo bộ thu hiện có; không sinh số giả |
| Gửi raw | 300 s mỗi lượt gửi | Giữ raw/manifest, retry backlog sau; backend reconciling, không giao người khác |
| Phân tích sau đủ dữ liệu/gán đúng | 30 s | Ghi analysis pending/error, retry idempotent, không báo thành công |
| Lease dự kiến | 600 s | Chỉ là lúc cần đối soát, **không phải unlock** |
| Retry status / metadata ACK | 2 s, tăng tới 10 s | Giữ cùng payload/revision; không ghi flash lại mỗi lần publish |

Deadline lưu trong request/manifest. NTP mất sau accepted: không dùng uptime mới để cộng thêm thời gian sau reboot; trường hợp không chứng minh được deadline thì failed/interrupted và đối soát. Query/physical cancel vẫn có đường xử lý. Thời hạn và khả năng đáp ứng thực tế còn phải xác nhận tại FW-05/QA-03.

## 6. Manifest riêng và phục hồi reset

Manifest canonical JSON có checksum SHA256 riêng (bỏ manifest_checksum khi tính), giới hạn **4096 byte**: schema_version, device_id, request_id, command_id, command_digest, lease_token, fence, session_id, origin_boot_id, phase, revision, confirm_deadline_s, search_deadline_s, raw_path nullable, raw_crc32 nullable, samples_sha256 nullable, sample_count 0/1500, terminal_status nullable, terminal_acked boolean. ID/token như wire; raw_path chỉ `/raw_<session_id>.ready`, không nhận đường dẫn bất kỳ. Manifest ở namespace riêng, không gán patient trên ESP32.

Ghi manifest `.tmp` → flush/close → đọc kiểm checksum/field → rename atomic trước accepted. Last_fence cập nhật journal bền vững có checksum; mất/hỏng journal thì fault, không mặc định reset fence=0. Mỗi thay đổi logic/status phải persist trước publish; status chưa ACK nằm trong terminal_status/outbox riêng bền vững. Giới hạn 8 raw backlog, 64 status chưa ACK; đầy thì storage_error/busy, không xóa bản chưa ACK để nhận lượt mới. Giữ ít nhất tombstone request/fence hiện tại tới finalized; fence journal tồn tại lâu dài dù dọn lịch sử cũ.

| Điểm reset | Hành vi sau boot HOME |
|---|---|
| Trước manifest commit | Chưa accepted; không tự đo/gán. Có temp hỏng thì giữ và báo recovery/fault. |
| Manifest chuẩn bị đã commit, chưa accepted publish | Khôi phục cùng request/session, phát trạng thái đã persist; không cấp ID mới. |
| Đang chờ nút | Có thể khôi phục chờ trong deadline còn xác minh; thiếu giờ tin cậy thì failed/interrupted. |
| Đang thu, chưa có raw hợp lệ | Failed/interrupted, giữ ID, không nối phần thu sau reset hoặc tự chạy lượt thứ hai cùng request. |
| Raw tmp đầy đủ và CRC đúng | Khôi phục rename, xác minh manifest/session; tiếp tục gửi cùng ID. Raw tmp thiếu/hỏng giữ lại để báo lỗi. |
| Raw ready, manifest thiếu/hỏng | Raw chưa gán; giữ bằng chứng, không lấy hồ sơ UI để gán. |
| Raw đủ ACK, metadata chưa finalized | Giữ metadata/raw HOME; retry status, không thu mới. |
| Finalized nhưng reset trước dọn file | Retry idempotent hoặc dọn theo terminal ACK đã persist; backend không tạo kết quả thứ hai. |

Firmware hiện `beginCapture()` tự sinh ID; FW-04 phải chuyển sang dùng ID manifest đã cấp, và bọc điều kiện dọn file cho HOME. Không coi đặc tả này đã sửa được behavior hiện tại.

## 7. Atomicity, quyền và vòng đời dữ liệu

Chọn CAS trên **một device_leases document** để claim cùng owner/token/fence/version và embedded immutable start outbox. Request tạo `created` trước claim. Sau CAS worker project outbox/request theo ID idempotent; chỉ publish từ lease authoritative sau khi request/outbox khớp. Crash trước claim: request created không sở hữu thiết bị, worker cho retry/đóng chưa gửi; crash sau claim: repair từ embedded outbox, không cấp lease khác. Không dựa vào chuỗi ghi nhiều collection là atomic. Tạo device registry/lease trước sử dụng; duplicate key/race là busy, không overwrite owner bằng upsert tùy ý.

Trạng thái/results/assignment đối soát theo CAS và unique keys; ACK finalized chỉ gửi sau khi **tất cả** đầu ra cần thiết đã lưu/đọc xác minh. Worker restart phát hiện phần đã lưu và hoàn tất idempotent; không ACK sớm khi ghi DB lỗi. Không cần transaction để có hiệu lực độc quyền của thiết bị, nhưng nếu triển khai transaction sau thì vẫn giữ token/fence và phục hồi.

Quyền backend: lấy site/actor từ phiên đăng nhập, không tin site_id client; operator CRUD hồ sơ/assessment/request và export trong site; admin sửa gán/xóa có audit; khách chưa đăng nhập bị từ chối. Web tạo yêu cầu qua tầng nghiệp vụ; worker độc quyền chuyển state/lease/outbox/result. Collector chỉ dữ liệu/topic được cấp. Quyền MongoDB phải tách credential service theo collection; role trong app vẫn kiểm site và đối tượng, không suy quyền app từ tài khoản DB. Chưa provision tài khoản/ACL trong DATA-01.

Retention theo BASE-02: raw theo cấu hình hiện hữu; results/assessments/assignments 90 ngày, request/status/outbox terminal 30 ngày, audit ít nhất 90 ngày. Không TTL lease/active/reconciling/status còn cần recovery. Khi kết quả 90 ngày còn tham chiếu request đã dọn, giữ snapshot identity/versions cần thiết trong result và assignment, không bắt buộc giữ toàn bộ payload command. Worker chỉ đặt expires_at sau khi đã terminal/finalized và không còn tham chiếu recovery; raw/metadata chưa xong được giữ, đầy thì báo lỗi. Hồ sơ cần xóa: chặn request mới, đối soát đang chạy, purge theo quyền và ghi trạng thái thật; không gọi archive là xóa hoặc hứa xóa phiếu đã tải.

## 8. Kiểm thử, ranh giới triển khai và nguồn

Chạy tại thư mục dự án:

```powershell
iot_lab\.venv-home\Scripts\python.exe -B -m unittest discover -s iot_lab/tests -p test_measurement_contract.py -v
```

Ví dụ gồm start, status có digest, ACK, idle snapshot và ca sai. Kiểm thử schema, bytes, duplicate JSON keys, ID/topic, retained flag, thời hạn/đồng hồ/boot, digest, revision lặp/cũ/xung đột, sai token/fence/session, terminal không quay lui, SHA mẫu và ACK chưa được phép dọn metadata. Chưa kiểm thử atomic lease DB, ACL broker, NVS/reset thật, thời hạn trên mạch hoặc nhiều browser: thuộc DATA-03/04, FW-03/04/05 và QA-02/03/05. Không suy từ unit test rằng tính năng điều khiển đã hoạt động.

Kết quả thực thi 30/11/2026: **13 test DATA-01 PASS**, **84 test toàn bộ suite PASS** sau thêm schema/reference; ví dụ cancel/query/complete/finalized ACK cũng đã được kiểm tra. JSON hợp lệ, liên kết cục bộ không thiếu và `git diff --check` sạch. Log kiểm thử local ở `iot_lab/data/data01-tests.log` (bị Git bỏ qua). Không build ESP32 hoặc thay trạng thái dịch vụ/DB trong bước này.

Nguồn kỹ thuật: [MongoDB — atomicity](https://www.mongodb.com/docs/manual/core/write-operations-atomicity/) cho CAS một document; PubSubClient 2.8 header cài tại sketchbook có publish không tham số QoS, giới hạn publish QoS0 được giữ trong thiết kế. Trang PubSubClient online timeout khi kiểm tra ngày 30/11/2026 nên đối chiếu code thư viện cài thực tế. Các lựa chọn timeout, ID, retention và protocol là quyết định dự án, không phải thông số do các nguồn này đảm bảo.

Kết quả: bản đặc tả và mã tham chiếu có thể dùng cho DATA-02/03/04 và FW-01…05. BASE-02 đang REVIEW, BASE-01 chưa đóng; DATA-01 cũng để REVIEW về thiết kế, chưa DONE theo phụ thuộc. Không thay firmware, code collector/web, thuật toán đo, broker hoặc Atlas trong nhiệm vụ này.
