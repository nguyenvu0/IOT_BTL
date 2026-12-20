# COREIOT_CHECKLIST.md – Cấu hình CoreIOT theo thứ tự, có đủ giá trị cần gõ

> Dùng cùng `COREIOT_SETUP.md` (giải thích) và `common/protocol.h` (tên khóa/RPC). File này chỉ liệt kê **việc cần làm + giá trị chính xác + minh chứng**.
> **Chưa kiểm chứng trên CoreIOT thật.** Tên menu/nút có thể khác chút; `rulechain_*.json` do tôi viết tay theo định dạng export của ThingsBoard, nếu import lỗi thì dựng tay theo mục 6.
> Không dán Access Token vào chat, ảnh chụp, git. Che token khi chụp màn hình.

Thời gian ước lượng: T11 ~1 h · T12 ~45 phút · T13 ~30 phút · OTA (T14) ~1 h.

---

## 0. Kiểm tra quyền (làm trước, 2 phút)

Đăng nhập https://app.coreiot.io và xác nhận menu có đủ: **Device profiles**, **Devices**, **Dashboards**, **Rule chains**, **Notification center**, **OTA updates**.
Thiếu mục nào → T tương ứng (Rule chains→T12, Notification→T13, OTA→T14) bị chặn; báo thầy (trongnhanle@hcmut.edu.vn) trước khi làm tiếp.

- [ ] Có đủ 6 mục / ghi lại mục bị thiếu: ______

## 1. Device profile và device

| Việc | Giá trị |
|---|---|
| Profile 1 | Name `Profile_Node1`, Transport **MQTT** |
| Profile 2 | Name `Profile_Node2`, Transport **MQTT** |
| Device 1 | Name `Node1`, Profile `Profile_Node1` |
| Device 2 | Name `Node2`, Profile `Profile_Node2` |

- [ ] Mỗi device có **token riêng**; chép vào `node1_sensor/secrets.h` và `node2_actuator/secrets.h` (`DEVICE_TOKEN`).
- [ ] Mở hộp **Check connectivity** (MQTT) → chép **host và cổng thật** vào `MQTT_HOST`, `MQTT_PORT`.
- [ ] Ảnh danh sách profile → `docs/evidence/T12/profiles.png`

## 2. Test kết nối không cần board (tùy chọn nhưng nên làm)

```
mosquitto_pub -d -q 1 -h HOST -p PORT -t "v1/devices/me/telemetry" -u "TOKEN_NODE1" -m "{\"temperature\":27.5,\"humidity\":65,\"soil\":40,\"ai_class\":0,\"heater\":80,\"auto\":true}"
```
- [ ] `Node1` → **Latest telemetry** thấy 6 khóa, trạng thái **Active**.

## 3. Nạp firmware, xác nhận dữ liệu thật (T11)

Trên Windows dùng: `arduino-cli compile/upload` (xem Chương 6 báo cáo). Cần `secrets.h` thật.

- [x] Serial Node 1 có: `[WIFI] connected`, `[MQTT] connected`, `[MQTT] telemetry sent` (log lưu ở `docs/evidence/T11/serial_node1.txt`, `serial_node2.txt`; đọc lại Serial ngày 16/11/2026 vẫn thấy `telemetry sent` đều đặn)
- [x] Latest telemetry Node 1 đủ khóa: `temperature, humidity, soil, ai_class, sensor_fault, heater, auto, rssi, heap, uptime, fw_version` (thấy trong dòng `telemetry sent` của Serial)
- [x] Latest telemetry Node 2 đủ khóa: `fan, pump, auto, rssi, heap, uptime, fw_version, espnow_age_s, alert_level` (thấy trong Serial Node 2)
- [ ] Ảnh → `docs/evidence/T11/latest_telemetry_node1.png`, `latest_telemetry_node2.png`; log Serial → `docs/evidence/T11/serial_node1.txt`, `serial_node2.txt`
- [x] RPC thử: gửi `setMode` `false` cho Node1 → Serial in `[RPC]`, telemetry `auto` = `false` (`docs/evidence/T11/rpc_node1_terminal.txt`; thêm `rpc_node1_switch.txt`, `rpc_node2_switch.txt` cho setFan/setPump/setHeater từ công tắc dashboard)

## 4. Dashboard `Smart Greenhouse` (T11)

Tạo dashboard, thêm **Entity alias**: `Node1` → device `Node1`; `Node2` → device `Node2` (Single entity, Type Device).

| # | Widget | Alias | Data key / RPC | Cấu hình |
|---|---|---|---|---|
| 1 | Gauge | Node1 | `temperature` | 0–50 °C; xanh <31, vàng 31–35, đỏ >35 |
| 2 | Gauge | Node1 | `humidity` | 0–100 % |
| 3 | Gauge | Node1 | `soil` | 0–100 % |
| 4 | Line chart | Node1 | `temperature`, `humidity`, `soil` | Realtime 10 phút |
| 5 | Value card | Node1 | `ai_class` | Post-processing: `var n=["Bình thường","Đất khô","Quá nóng/ẩm","Cảm biến lỗi"]; return n[Math.round(value)] \|\| "N/A";` |
| 6 | Value card | Node1 | `heater`, `sensor_fault` | – |
| 7 | Value card | Node2 | `fan`, `pump` | Post-processing: `return value ? "ON" : "OFF";` |
| 8 | Value card | Node2 | `espnow_age_s`, `alert_level` | – |
| 9 | Alarms table | Node1 + Node2 | – | Hiện alarm đang hoạt động |
| 10 | Switch control | Node1 | RPC **`setMode`** | Retrieve value: time series `auto`; kiểu true/false |
| 11 | Switch control | Node2 | RPC **`setMode`** | Retrieve value: `auto` |
| 12 | Slider/Knob | Node1 | RPC **`setHeater`** | 0–255, chỉ nhận khi Manual |
| 13 | Switch control | Node2 | RPC **`setFan`** | true/false, chỉ nhận khi Manual |
| 14 | Switch control | Node2 | RPC **`setPump`** | true/false, chỉ nhận khi Manual |
| 15 | Latest values | Cả hai | `rssi, heap, uptime, fw_version` | Phục vụ đo và OTA |

Lưu ý:
- Widget RPC: **không** dùng RPC "get value" (firmware không có `getValue`); lấy giá trị từ telemetry `auto`. Timeout 5000 ms.
- Ở Auto, `setHeater/setFan/setPump` bị từ chối (`{"ok":false,"reason":"auto_mode"}`): widget báo lỗi là **bình thường**, nên đưa vào video.
- Template (T11 yêu cầu): nếu CoreIOT có dashboard mẫu thì bắt đầu từ đó; nếu tự dựng thì ghi rõ trong báo cáo.

- [ ] Test: gạt Manual → LCD Node 1 đổi, kéo `setHeater` → NeoPixel Node 1 đổi, bật `setFan` → LED D13 Node 2 sáng
- [ ] Ảnh `docs/evidence/T11/dashboard.png`; video `rpc_demo.mp4`; export → `cloud/dashboard.json`

## 5. Quan hệ Node1 → Node2 (cần cho RuleChain)

Devices → `Node1` → **Relations** → thêm: Direction **From**, Type `Manages`, Entity type Device, chọn `Node2`.
- [ ] Ảnh → `docs/evidence/T12/relation.png`

## 6. RuleChain (T12)

Thiết kế đã **sửa** so với `COREIOT_SETUP.md` bản cũ: alarm của device profile chỉ chạy khi chuỗi có nút **Device Profile Node**; các nhánh "Alarm Created/Cleared" là đầu ra của nút này (không phải của Message Type Switch).

```
[Device Profile Node]
   ├─ Success ───────► [Message Type Switch] ─ Post telemetry ─► [Save Timeseries]
   ├─ Alarm Created ─► [Script: Tạo lệnh cảnh báo] ─┐
   └─ Alarm Cleared ─► [Script: Tạo lệnh xóa]  ─────┴► [Change Originator → Node2 (Manages)] ─► [RPC call request, timeout 10 s]
```

**Cách nhanh:** Rule chains → Import → `cloud/rulechain_node1.json` (`RC_Node1_Ingest`) và `cloud/rulechain_node2.json` (`RC_Node2_Command`).
Sau import kiểm tra: đủ nút và đường nối như sơ đồ; nút Change Originator: *Related entity*, direction **From**, relation `Manages`, Device (nếu không ra Node2 thì thử **To**).
**Cách tay:** dựng đúng sơ đồ trên; script:

```js
// Tạo lệnh cảnh báo (nhánh Alarm Created)
var level = (msg.severity === "CRITICAL") ? 2 : 1;
var text = (msg.type || "ALARM"); if (text.length > 16) text = text.substring(0, 16);
return { msg: { method: "cloudAlert", params: { level: level, msg: text } }, metadata: metadata, msgType: msgType };
```
```js
// Tạo lệnh xóa (nhánh Alarm Cleared)
return { msg: { method: "cloudAlert", params: { level: 0, msg: "" } }, metadata: metadata, msgType: msgType };
```

- [ ] **Gắn chuỗi vào profile**: `Profile_Node1` → *Default rule chain* = `RC_Node1_Ingest`; `Profile_Node2` → `RC_Node2_Command`. (Không gắn thì tin đi vào Root và chuỗi không chạy.)
- [ ] Nếu RPC không xuống Node 2: thử thêm `msgType: "RPC_CALL_FROM_SERVER_TO_DEVICE"` vào `return` của hai script. Tên trường `severity`, `type` của alarm cần xác nhận bằng Debug mode.
- [ ] Ảnh sơ đồ → `docs/evidence/T12/rulechain_node1.png`, `rulechain_node2.png`; export lại → ghi đè `cloud/rulechain_node*.json`

## 7. Alarm rules trên device profile (nền cho T12, T13)

`Profile_Node1` → Alarm rules (key type **Time series**, kiểu Numeric):

| Alarm type | Severity | Tạo khi | Xóa khi |
|---|---|---|---|
| `High temperature` | Critical | `temperature` > 35 | `temperature` ≤ 33 |
| `Low soil moisture` | Major | `soil` < 20 | `soil` ≥ 25 |
| `High humidity` | Warning | `humidity` > 85 | `humidity` ≤ 80 |
| `Sensor fault (AI)` | Critical | `ai_class` = 3 | `ai_class` ≠ 3 |

`Profile_Node2`: `ESP-NOW lost`, Warning, tạo khi `espnow_age_s` > 30, xóa khi ≤ 10.

Tên alarm type được script cắt còn 16 ký tự để hiện trên LCD Node 2 (`Low soil moisture` và `Sensor fault (AI)` dài 17 nên bị cắt mất ký tự cuối; muốn đủ thì đặt tên ngắn hơn). Ngưỡng là giá trị khởi đầu; chỉnh theo số đo thật và ghi lý do vào báo cáo.

- [ ] Test: gửi telemetry `temperature` = 40 → alarm **Active**; gửi 30 → **Cleared**. Ảnh → `docs/evidence/T13/alarm_active.png`, `alarm_cleared.png`
- [ ] Node 2 LCD hiện cảnh báo (level 2, chớp đỏ) rồi xóa → video `docs/evidence/T12/rulechain_demo.mp4`

## 8. Notification center (T13)

| Tab | Giá trị |
|---|---|
| Recipients | Group `Nhóm Greenhouse`, type Users (tài khoản của bạn) |
| Templates | Loại **Alarm**; Subject `[Greenhouse] {alarmType} ({alarmSeverity})`; Message `Thiết bị: ${alarmOriginatorName}. Trạng thái: ${alarmStatus}.`; kênh **Web** (+ Mobile nếu có) |
| Rule 1 | Trigger **Alarm**; severities Warning/Major/Critical; notify **Created** (+ Cleared); recipients `Nhóm Greenhouse` |
| Rule 2 | Trigger **Device activity**; devices `Node1`, `Node2`; notify **Inactive** |

Biến `${...}` có thể khác tên theo phiên bản: dùng gợi ý bên cạnh ô nhập.
- [ ] Gây alarm → chuông Web có thông báo; chụp → `docs/evidence/T13/notification.png`
- [ ] Tắt Node → thông báo Device inactive; chụp thêm

## 9. OTA (T14) – chỉ làm sau khi T11–T13 xong

Điều kiện: partition `min_spiffs` (build/nạp đã dùng sẵn). Dùng `.ino.bin`, không dùng bootloader/merged.

1. Nạp bản `FW_VERSION 1.0.0` bằng cáp; đổi một chi tiết dễ nhìn (ví dụ LCD) rồi build bản `1.0.1` bằng `tools/make_ota_bin.sh`.
2. OTA updates → Add: Title `greenhouse-node1`, Version `1.0.1`, Profile `Profile_Node1`, Type Firmware, upload `.bin`, checksum tự tính. Lặp cho Node 2 (`greenhouse-node2`, `Profile_Node2`).
3. **Gán cho device** (không gán cho profile khi test): `Node1` → Assigned firmware.
4. Quan sát `fw_state`: DOWNLOADING → DOWNLOADED → VERIFIED → UPDATING → UPDATED; `current_fw_version` đổi sang 1.0.1.
5. Giữ cáp USB và bản 1.0.0 để nạp lại nếu hỏng. **Chỉ thử OTA khi bạn chủ động yêu cầu.**
- [ ] Minh chứng: `docs/evidence/T14/before.png`, `after.png`, `ota_log.txt`, `ota_demo.mp4`; đo thời gian ≥ 3 lần → `docs/measurements/ota_time.csv`

## 10. Hoàn tất

- [ ] Export dashboard, 2 rule chain, (profile nếu có) vào `cloud/`; kiểm tra không có token trong file (`grep -i token cloud/*.json`)
- [ ] Cập nhật `cloud/notes.md` và bảng trạng thái trong `CLAUDE.md`
- [ ] Cập nhật Mục 3.6 và bảng tự đánh giá của báo cáo (đổi "Chưa" thành "Có" **chỉ khi** đã có ảnh/log)
