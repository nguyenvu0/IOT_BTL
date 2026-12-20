# HƯỚNG DẪN CẤU HÌNH COREIOT BẰNG TAY – TỪNG BƯỚC

> Dành cho người thao tác trực tiếp trên https://app.coreiot.io. Đi đúng thứ tự, xong bước nào tick bước đó.
> **Lưu ý về độ tin cậy:** hướng dẫn viết theo giao diện ThingsBoard (CoreIOT dựa trên nó), **chưa kiểm chứng từng nút trên server CoreIOT của lớp**. Tên menu/nút có thể khác một chút: tìm mục tương đương và chụp lại ảnh cho báo cáo.
> **Bảo mật:** Access Token chỉ nằm trong `secrets.h`. Không dán vào chat, GitHub, báo cáo; che token trong ảnh chụp.
> Tên khóa telemetry và tên RPC phải **đúng y** như bảng dưới (khớp `common/protocol.h`).

## Mục lục

0. Chuẩn bị và kiểm tra quyền
1. Tạo Device profile
2. Tạo Device và lấy token
3. Test kết nối không cần board
4. Nạp board, xem dữ liệu thật
5. Dashboard
6. Quan hệ Node1 → Node2
7. Alarm rules
8. RuleChain
9. Notification
10. OTA
11. Xuất file, minh chứng
12. Sự cố thường gặp

---

## Bảng tên cố định (không đổi)

| Đối tượng | Tên |
|---|---|
| Device | `Node1`, `Node2` |
| Device profile | `Profile_Node1`, `Profile_Node2` |
| Rule chain | `RC_Node1_Ingest`, `RC_Node2_Command` |
| Dashboard | `Smart Greenhouse` |
| Nhóm nhận thông báo | `Nhóm Greenhouse` |

**Khóa telemetry Node 1:** `temperature, humidity, soil, ai_class, sensor_fault, heater, auto, rssi, heap, uptime, fw_version`

**Khóa telemetry Node 2:** `fan, pump, auto, rssi, heap, uptime, fw_version, espnow_age_s, alert_level`

**RPC:** `setMode` (true=Auto, false=Manual), `setHeater` (0–255, Node 1), `setFan` / `setPump` (true/false, Node 2), `cloudAlert` (`{"level":0|1|2,"msg":"≤16 ký tự"}`, Node 2). Ba lệnh `setHeater/setFan/setPump` chỉ nhận khi đang **Manual**.

---

## 0. Chuẩn bị và kiểm tra quyền

1. Mở https://app.coreiot.io, đăng nhập bằng tài khoản của lớp. Chưa có tài khoản: hỏi thầy Lê Trọng Nhân (trongnhanle@hcmut.edu.vn) hoặc diễn đàn LMS.
2. Nhìn menu bên trái, xác nhận có đủ các mục:
   - **Device profiles** (hoặc Profiles → Device profiles)
   - **Devices** (Entities → Devices)
   - **Dashboards**
   - **Rule chains**
   - **Notification center**
   - **OTA updates**
3. Ghi lại mục nào **không có**: ______________________
   - Thiếu *Rule chains* → không làm được T12. Thiếu *Notification center* → không làm được T13. Thiếu *OTA updates* → không làm được T14.
   - Nếu thiếu: nhắn thầy xin cấp quyền **trước khi** làm tiếp. Phương án dự phòng cuối cùng là tự chạy ThingsBoard local bằng Docker (N07, `local_tb/docker-compose.yml`).
4. Mở sẵn 2 thư mục: `docs/evidence/T11`, `T12`, `T13`, `T14` (lưu ảnh) và một trình soạn thảo để ghi chú.
5. Cài một MQTT client để test không cần board (tùy chọn): **MQTTX** (có giao diện) hoặc **Mosquitto** (`mosquitto_pub`).

---

## 1. Tạo Device profile

Device profile gom cấu hình chung cho một loại thiết bị (kiểu kết nối, alarm, rule chain, firmware OTA). Tạo **trước** để gắn khi tạo device.

**Profile 1**
1. Menu **Device profiles** → bấm **+** (Add device profile).
2. **Name**: `Profile_Node1`.
3. **Transport type**: **MQTT** (thường là mặc định). Các tab còn lại giữ mặc định.
4. Bấm **Add**.

**Profile 2**: lặp lại với **Name** = `Profile_Node2`.

- [ ] Danh sách có 2 profile → chụp ảnh `docs/evidence/T12/profiles.png`

*(Alarm rules và Default rule chain sẽ gắn vào profile ở bước 7 và 8.)*

---

## 2. Tạo Device và lấy token

**Tạo device**
1. Menu **Devices** → **+** → *Add new device*.
2. Node 1: **Name** `Node1`, **Device profile** `Profile_Node1`, **Label** (nếu có) `Node 1 - Cảm biến` → **Add**.
3. Node 2: **Name** `Node2`, **Device profile** `Profile_Node2`, **Label** `Node 2 - Chấp hành` → **Add**.

**Lấy Access Token** (làm riêng cho từng device)
1. Bấm vào tên device (ví dụ `Node1`) → tab **Details**.
2. Bấm **Copy access token** (hoặc **Manage credentials**, loại *Access token*).
3. Mở file **`node1_sensor/secrets.h`** (copy từ `secrets.h.example` nếu chưa có) và dán token vào `DEVICE_TOKEN`. Làm tương tự cho Node 2 với `node2_actuator/secrets.h`.
4. **Hai board dùng hai token khác nhau.** Dùng chung một token thì CoreIOT sẽ đá kết nối của hai board liên tục.

**Lấy host và cổng MQTT thật**
1. Trong trang chi tiết device, bấm **Check connectivity** (có thể tên *Connectivity check*).
2. Chọn giao thức **MQTT**. Hộp thoại hiện lệnh `mosquitto_pub` có **host** và **cổng** thật.
3. Chép vào `secrets.h`: `MQTT_HOST` và `MQTT_PORT`. Thông thường host là `app.coreiot.io`, cổng `1883`; **luôn lấy theo hộp thoại này**.

**Điền nốt `secrets.h`:** `WIFI_SSID` và `WIFI_PASS` (Wi-Fi **2.4 GHz**; ESP32-S3 không dùng 5 GHz) và `AP_PASS` (mật khẩu AP cứu hộ, ≥ 8 ký tự). Cả hai node phải kết nối **cùng một router** để ESP-NOW cùng kênh.

- [ ] 2 device tồn tại, mỗi cái có token riêng đã ghi vào `secrets.h`

---

## 3. Test kết nối không cần board

Mục đích: chắc chắn server, token, topic đúng **trước khi** nghi ngờ firmware.

**Gửi telemetry giả** (thay `HOST`, `PORT`, `TOKEN_NODE1`):

```
mosquitto_pub -d -q 1 -h HOST -p PORT -t "v1/devices/me/telemetry" -u "TOKEN_NODE1" -m "{\"temperature\":27.5,\"humidity\":65,\"soil\":40,\"ai_class\":0,\"heater\":80,\"auto\":true}"
```

(Nếu dùng MQTTX: New connection, Host/Port như trên, Username = token, Password để trống, Client ID bất kỳ → Connect → Publish vào topic `v1/devices/me/telemetry` với JSON ở trên.)

**Kiểm tra:** device `Node1` → tab **Latest telemetry** thấy 6 khóa; trạng thái device chuyển **Active**. (MQTTX phải **giữ kết nối mở**, nếu ngắt thì device quay lại Inactive.)

**Nhận RPC giả** (đóng vai Node 2): mở terminal 1:

```
mosquitto_sub -d -h HOST -p PORT -u "TOKEN_NODE2" -t "v1/devices/me/rpc/request/+"
```

Rồi trên CoreIOT gửi lệnh (bước 5 hoặc tab RPC của device `Node2`): terminal phải in `v1/devices/me/rpc/request/<số>` kèm `{"method":"setMode","params":true}`.

| Lỗi | Nguyên nhân | Cách xử lý |
|---|---|---|
| `not authorised` | Token sai/thừa khoảng trắng; sai host | Copy lại token; dùng host từ Check connectivity |
| Gửi được nhưng không thấy dữ liệu | JSON dùng nháy đơn; sai topic | Dùng nháy kép; topic đúng `v1/devices/me/telemetry` |
| Không kết nối được cổng 1883 | Mạng chặn | Thử mạng khác (điện thoại phát Wi-Fi) hoặc cổng 8883 (TLS) |

- [ ] Ảnh Latest telemetry → `docs/evidence/T11/latest_telemetry_node1.png`

---

## 4. Nạp board và xem dữ liệu thật

1. Xác nhận `secrets.h` của cả hai node đã điền thật. Xác nhận `NODE2_MAC` (Node 1) và `NODE1_MAC` (Node 2) trong `config.h`.
2. Nạp Node 2 trước, rồi Node 1 (lệnh nạp ở Chương 6 báo cáo hoặc `README.md`). Mở Serial Monitor 115200.
3. Serial Node 1 phải có theo thứ tự: `[WIFI] connected`, `[MQTT] connected`, `[SENSOR] ...`, `[MQTT] telemetry sent`.
4. Trên CoreIOT: `Node1` và `Node2` đều **Active**; tab **Latest telemetry** có đủ khóa như bảng đầu file. Thiếu khóa nào thì **sửa firmware**, không sửa dashboard cho khớp.
5. Lỗi MQTT trong Serial: `state=5` token sai · `state=-4` sai host/cổng hoặc timeout · `state=-2` host/cổng sai.

- [ ] Ảnh `latest_telemetry_node1.png`, `latest_telemetry_node2.png`; lưu log Serial vào `docs/evidence/T11/serial_node1.txt`, `serial_node2.txt`

---

## 5. Dashboard `Smart Greenhouse` (T11)

### 5.1 Tạo dashboard và alias

1. Menu **Dashboards** → **+** → *Create new dashboard* → **Title** `Smart Greenhouse` → **Add**.
2. Mở dashboard → bấm biểu tượng **Edit mode** (bút).
3. Bấm **Entity aliases** → **Add alias**:
   - Alias name `Node1`; Filter type **Single entity**; Type **Device**; chọn device `Node1`.
   - Alias name `Node2`; tương tự, chọn device `Node2`.
4. **Save** alias → **Apply changes**.

### 5.2 Thêm widget (lặp cho từng dòng)

Cách thêm một widget: ở Edit mode bấm **Add new widget** → chọn bundle → chọn loại widget → (nếu có) bấm *Add*.
Trong cửa sổ cấu hình, tab **Data**: chọn **Entity alias**, bấm **Add data key**, chọn khóa, đặt **Label**. Tên bundle có thể khác; chọn loại tương đương.

| # | Loại widget (gợi ý bundle) | Alias | Data key / RPC | Cấu hình |
|---|---|---|---|---|
| 1 | Gauge (Analogue gauges / Charts) | Node1 | `temperature` | Min 0, Max 50, đơn vị °C; xanh <31, vàng 31–35, đỏ >35 |
| 2 | Gauge | Node1 | `humidity` | Min 0, Max 100, đơn vị % |
| 3 | Gauge | Node1 | `soil` | Min 0, Max 100, đơn vị % |
| 4 | Timeseries line chart | Node1 | `temperature`, `humidity`, `soil` | Timewindow: Realtime, last 10 minutes |
| 5 | Value card / Latest values | Node1 | `ai_class` | Post-processing function (xem 5.3) |
| 6 | Value card | Node1 | `heater`, `sensor_fault` | – |
| 7 | Value card | Node2 | `fan`, `pump` | Post-processing ON/OFF (xem 5.3) |
| 8 | Value card | Node2 | `espnow_age_s`, `alert_level` | – |
| 9 | Alarms table (Alarm widgets) | Node1 và Node2 | – | Hiện alarm đang hoạt động |
| 10 | Switch control (Control widgets) | Node1 | RPC `setMode` | Xem 5.4 |
| 11 | Switch control | Node2 | RPC `setMode` | Xem 5.4 |
| 12 | Knob control hoặc Slider | Node1 | RPC `setHeater` | Min 0, Max 255 |
| 13 | Switch control | Node2 | RPC `setFan` | true/false |
| 14 | Switch control | Node2 | RPC `setPump` | true/false |
| 15 | Latest values | Node1, Node2 | `rssi, heap, uptime, fw_version` | Để đo đạc và theo dõi OTA |

Kéo thả để sắp xếp: hàng 1 gauge (1–3), hàng 2 biểu đồ (4), hàng 3 ai_class/heater/fan/pump, cuối cùng nhóm nút điều khiển và bảng alarm.

### 5.2b Thêm từng widget: làm theo đúng cửa sổ bạn đang thấy

> Tên bundle dưới đây lấy từ màn hình **Select widgets bundle** của CoreIOT: *Charts, Cards, Alarm widgets, Analogue gauges, Digital gauges, Control widgets, Buttons…*. Tên widget bên trong mỗi bundle và tên các ô cấu hình có thể khác chút tùy phiên bản: nếu không thấy đúng tên thì chọn widget có hình dạng tương tự và chụp lại để báo cáo.

**Quy trình chung cho mọi widget (làm 1 lần để quen)**

1. Mở dashboard `Smart Greenhouse`, bấm **Edit mode** (nút bút ở thanh trên). Chưa bật Edit mode thì không thêm được widget.
2. Bấm nút **Add new widget** (hoặc dấu **+** màu cam ở góc dưới bên phải). Hiện ra cửa sổ **Select widgets bundle**.
3. Chọn **bundle** (ví dụ *Analogue gauges*). Có thể gõ tên vào ô tìm kiếm (kính lúp) ở trên cùng: gõ `Gauge` sẽ ra *Analogue gauges* và *Digital gauges* như ảnh 3 của bạn.
4. Chọn **widget** trong bundle đó. Cửa sổ cấu hình mở ra, thường có các tab: **Data**, **Settings** (hoặc Appearance), **Advanced**.
5. Tab **Data**: chọn nguồn dữ liệu rồi chọn khóa (xem các ví dụ bên dưới).
6. Bấm **Add** (hoặc **Apply**). Widget xuất hiện trên dashboard: kéo để di chuyển, kéo góc để đổi kích thước.
7. **Quan trọng:** sau khi thêm xong, bấm nút **Apply changes** (dấu tick cam ở góc dưới phải). Không bấm thì thoát ra là mất.

**Widget 1: Gauge nhiệt độ (Node 1, khóa `temperature`)**

1. Add new widget → bundle **Analogue gauges** → chọn **Radial gauge** (đồng hồ tròn; nếu có nhiều loại, chọn đồng hồ tròn đơn giản nhất).
2. Tab **Data**:
   - **Device** (hoặc *Entity alias*): chọn `Node1`.
   - Mục **Time series / Data keys**: bấm **Add** (hoặc **+**), chọn khóa `temperature` trong danh sách (khóa chỉ hiện nếu board đã gửi dữ liệu; nếu không thấy, gõ tay `temperature`).
   - **Label**: `Nhiệt độ`.
3. Tab **Settings** (hoặc Appearance): **Min value** `0`, **Max value** `50`, **Units** `°C`, tiêu đề `Nhiệt độ`.
4. **Add** → **Apply changes**. Kim phải nhảy theo giá trị khoảng 31 °C.

**Widget 2, 3: Gauge độ ẩm và độ ẩm đất.** Cách nhanh nhất: bấm vào widget gauge vừa tạo → biểu tượng **Clone** (hai tờ giấy chồng) hoặc làm lại như trên, đổi: khóa `humidity`, Min `0`, Max `100`, Units `%`, tiêu đề `Độ ẩm`; rồi khóa `soil`, Min `0`, Max `100`, Units `%`, tiêu đề `Độ ẩm đất`.

**Widget 4: Biểu đồ đường (khóa `temperature`, `humidity`, `soil`)**

1. Add new widget → bundle **Charts** → chọn **Timeseries line chart** (hoặc *Line chart*).
2. Tab **Data**: Device `Node1`; thêm **3 khóa** `temperature`, `humidity`, `soil` (bấm Add data key 3 lần).
3. Thanh thời gian ở đầu dashboard chọn **Realtime – last 10 minutes**. **Add** → **Apply changes**.

**Widget 5: Hiển thị `ai_class` bằng chữ (Node 1)**

1. Add new widget → bundle **Cards** → chọn **Value card** (hoặc *Latest values* / *Simple card*).
2. Tab **Data**: Device `Node1`, khóa `ai_class`.
3. Bấm biểu tượng **bút** cạnh khóa vừa thêm → ô **Post-processing function** (hoặc *Data post-processing*) dán đoạn mã ở mục 5.3 bên dưới → Save.
4. **Add** → **Apply changes**. Giá trị phải hiện chữ, ví dụ `Quá nóng/ẩm`, thay vì số `2`.

**Widget 6: Bảng alarm**

1. Add new widget → bundle **Alarm widgets** → chọn **Alarms table**.
2. Tab **Data** (hoặc *Alarm source*): chọn `Node1` (có thể thêm `Node2`).
3. **Add** → **Apply changes**. Bảng trống là bình thường khi chưa có alarm.

**Widget 7: Công tắc Auto/Manual của Node 1 (RPC `setMode`)**

1. Add new widget → bundle **Control widgets** → chọn **Switch control** (công tắc gạt; ảnh 2 có sẵn). Bundle **Buttons** cũng có nút bấm kiểu mới, nhưng dùng Switch control cho dễ.
2. Tab **Data** (hoặc *Target device*): chọn `Node1`.
3. Tìm phần cấu hình RPC (tên có thể là **RPC settings**, **Behavior** hoặc **Settings**):
   - **RPC set value method** (hoặc *Update value method / Action: Execute RPC*): gõ **`setMode`** (thay cho `setValue` mặc định). Chữ phải đúng hoa/thường.
   - **Retrieve value using / Initial value**: chọn **Time series**, khóa **`auto`**. Nếu có tùy chọn *Execute RPC* để lấy giá trị thì **không dùng** (firmware không có `getValue`).
   - **Request timeout**: `5000` ms.
4. **Add** → **Apply changes**.
5. Thử: gạt công tắc. Công tắc gửi `true` hoặc `false` (đúng với `setMode`: `true` = Auto, `false` = Manual). LCD Node 1 đổi chế độ.

**Widget 8: Công tắc Auto/Manual của Node 2:** như Widget 7 nhưng Target device `Node2`.

**Widget 9: Thanh kéo công suất sưởi (`setHeater`, Node 1)**

1. Bundle **Control widgets** → **Knob control** (núm xoay, có sẵn ở ảnh 2) hoặc một slider.
2. Target device `Node1`; **RPC set value method** `setHeater`; **Min** `0`, **Max** `255`.
3. Chỉ có tác dụng khi Node 1 ở **Manual**. Ở Auto, lệnh bị từ chối.

**Widget 10, 11: Quạt và bơm (Node 2)**

- Switch control, Target device `Node2`, **RPC set value method** `setFan` rồi làm thêm một cái với `setPump`.
- Chỉ nhận khi Node 2 ở **Manual**.

**Widget 12: Thông tin kỹ thuật:** bundle **Cards** → **Value card** hoặc **Latest values**, Device `Node1` thêm các khóa `rssi`, `heap`, `uptime`, `fw_version` (làm thêm cho `Node2`).

**Kiểm tra từng widget khi làm xong:** nếu widget không hiện số, rà theo thứ tự: (1) Device/alias đúng chưa; (2) tên khóa gõ đúng chưa (xem tab **Latest telemetry** của device); (3) khung thời gian ở đầu dashboard là **Realtime**; (4) board đang **Active**.

**Mẹo:** nếu có widget **RPC debug terminal** sẵn (như bạn đã thêm), dùng nó để thử nhanh `setMode` mà không cần dựng công tắc.

### 5.3 Post-processing (đổi số thành chữ)

Trong cấu hình data key (biểu tượng bút cạnh key) → ô **Post-processing function**:

`ai_class`:
```js
var n = ["Bình thường", "Đất khô", "Quá nóng/ẩm", "Cảm biến lỗi"];
return n[Math.round(value)] || "N/A";
```
`fan` và `pump`:
```js
return value ? "ON" : "OFF";
```

### 5.4 Cấu hình widget điều khiển RPC

Với mỗi widget ở dòng 10–14, trong cửa sổ cấu hình:

| Trường | Giá trị |
|---|---|
| Target device | alias `Node1` hoặc `Node2` đúng theo bảng |
| RPC set value method | `setMode` / `setHeater` / `setFan` / `setPump` (thay cho `setValue` mặc định) |
| Retrieve value using | **Time series** (hoặc Attribute), key `auto` cho công tắc Auto/Manual |
| RPC get value method | **Để trống / không dùng** (firmware không có `getValue`) |
| Parse value function | `return value ? true : false;` (công tắc) |
| Request timeout | 5000 ms |

Firmware trả lời RPC hai chiều bằng `{"ok":true}` hoặc `{"ok":false,"reason":"auto_mode"}`. Ở chế độ Auto, bật `setFan`/`setPump`/kéo `setHeater` bị từ chối: widget báo lỗi hoặc không đổi là **đúng**; nên đưa cảnh này vào video.

### 5.5 Kiểm thử dashboard

1. Gạt `setMode` của Node 1 sang Manual → LCD Node 1 đổi sang Manual, telemetry `auto` = `false`.
2. Kéo `setHeater` → NeoPixel Node 1 đổi độ sáng đỏ.
3. Gạt `setMode` Node 2 sang Manual, bật `setFan` → LED D13 Node 2 sáng.
4. Đưa lại về Auto rồi thử `setFan` → bị từ chối.

Template: T11 yêu cầu "sử dụng template". Nếu CoreIOT có dashboard mẫu thì bắt đầu từ đó rồi chỉnh. Nếu tự dựng, **ghi rõ trong báo cáo** là tự thiết kế dựa trên widget library.

- [ ] Ảnh toàn dashboard có dữ liệu thật → `docs/evidence/T11/dashboard.png`
- [ ] Video thao tác (Auto/Manual, heater, fan) → `docs/evidence/T11/rpc_demo.mp4`
- [ ] Xuất: danh sách Dashboards → biểu tượng **Export** → lưu `cloud/dashboard.json`

---

## 6. Quan hệ Node1 → Node2

RuleChain cần biết "Node 2 là thiết bị nào" khi gửi lệnh từ sự kiện của Node 1.

1. Devices → bấm `Node1` → tab **Relations**.
2. Bấm **+** (Add relation):
   - Direction: **From** (Node1 là nguồn)
   - Relation type: `Manages`
   - Entity type: **Device**
   - Entity: `Node2`
3. **Add**; kiểm tra bảng quan hệ có dòng `Manages → Node2`.

- [ ] Ảnh → `docs/evidence/T12/relation.png`

---

## 7. Alarm rules trên Device profile

Alarm rules đặt trên **profile** (không phải trên device). Alarm tạo **một lần** khi vi phạm bắt đầu và tự xóa khi hết, nên không bị spam.

### 7.1 Profile_Node1

1. Device profiles → bấm `Profile_Node1` → bật chế độ sửa (bút) → tab **Alarm rules** → **Add alarm rule**.
2. Tạo lần lượt 4 alarm. Với mỗi alarm:
   - **Alarm type**: theo bảng
   - Mục **Create alarm rules** → Add create condition → severity theo bảng → **Add condition** → **Add key filter**:
     Key type **Time series**, Key = tên khóa, Value type **Numeric**, Operation và Value theo bảng
   - Mục **Clear alarm rule** → làm tương tự với điều kiện xóa

| Alarm type | Severity | Tạo khi | Xóa khi |
|---|---|---|---|
| `High temperature` | Critical | `temperature` greater 35 | `temperature` less or equal 33 |
| `Low soil moisture` | Major | `soil` less 20 | `soil` greater or equal 25 |
| `High humidity` | Warning | `humidity` greater 85 | `humidity` less or equal 80 |
| `Sensor fault (AI)` | Critical | `ai_class` equal 3 | `ai_class` not equal 3 |

3. Bấm **Apply changes** rồi **Save**.

### 7.2 Profile_Node2

Alarm `ESP-NOW lost`, severity Warning: tạo khi `espnow_age_s` greater 30; xóa khi `espnow_age_s` less or equal 10.

### 7.3 Test alarm

1. Gửi telemetry giả (bước 3) với `temperature` = 40 → device `Node1` → tab **Alarms** thấy `High temperature` trạng thái **Active**.
2. Gửi lại `temperature` = 30 → alarm chuyển **Cleared**.

Ngưỡng là giá trị khởi đầu: chỉnh theo số đo thực tế và ghi lý do vào báo cáo. Tên alarm type được cắt còn 16 ký tự khi hiện trên LCD Node 2.

- [ ] Ảnh → `docs/evidence/T13/alarm_active.png`, `alarm_cleared.png`

---

## 8. RuleChain (T12)

### 8.1 Cách nhanh: import file có sẵn

1. Menu **Rule chains** → biểu tượng **Import** → chọn `cloud/rulechain_node1.json` → Import.
2. Lặp lại với `cloud/rulechain_node2.json`.
3. Mở từng chuỗi và đối chiếu với sơ đồ ở 8.2. Import lỗi hoặc thiếu nút → dựng tay theo 8.3. (Hai file này viết tay, chưa thử trên CoreIOT thật.)

### 8.2 Sơ đồ cần có (RC_Node1_Ingest)

```
[Device Profile Node]
   ├─ Success ───────► [Message Type Switch] ─ Post telemetry ─► [Save Timeseries]
   ├─ Alarm Created ─► [Script: Tạo lệnh cảnh báo] ─┐
   └─ Alarm Cleared ─► [Script: Tạo lệnh xóa]  ─────┴► [Change Originator → Node2] ─► [RPC call request]
```

Quan trọng: nút **Device Profile Node** bắt buộc phải có; chính nó đánh giá alarm rules ở bước 7 và phát ra `Alarm Created/Cleared`.

### 8.3 Dựng tay

1. **Rule chains** → **+** → Name `RC_Node1_Ingest` → Add → mở chuỗi.
2. Kéo nút từ thanh bên trái (dùng ô tìm kiếm theo tên):

| Nút (tên tìm) | Đặt tên | Cấu hình |
|---|---|---|
| Device profile node (Filter/Profile) | Device Profile Node | Mặc định |
| Message type switch (Filter) | Message Type Switch | Mặc định |
| Save timeseries (Action) | Save Timeseries | Mặc định |
| Script (Transformation) | Tạo lệnh cảnh báo | JavaScript, mã bên dưới |
| Script (Transformation) | Tạo lệnh xóa | JavaScript, mã bên dưới |
| Change originator (Transformation) | Chuyển sang Node2 | Originator source **Related entity**; Direction **From**; Max level 1; Relation type `Manages`; Entity type **Device** |
| RPC call request (Action) | RPC cloudAlert | Timeout 10 giây |

3. Nối nút bằng cách kéo từ chấm ra bên phải nút này sang chấm vào bên trái nút kia, rồi chọn tên quan hệ:
   - Input → Device Profile Node (tự động)
   - Device Profile Node → Message Type Switch: **Success**
   - Message Type Switch → Save Timeseries: **Post telemetry**
   - Device Profile Node → Tạo lệnh cảnh báo: **Alarm Created**
   - Device Profile Node → Tạo lệnh xóa: **Alarm Cleared**
   - Hai script → Chuyển sang Node2: **Success**
   - Chuyển sang Node2 → RPC cloudAlert: **Success**
4. **Apply changes**.

**Mã script "Tạo lệnh cảnh báo":**
```js
var level = (msg.severity === "CRITICAL") ? 2 : 1;
var text = (msg.type || "ALARM");
if (text.length > 16) text = text.substring(0, 16);
return { msg: { method: "cloudAlert", params: { level: level, msg: text } },
         metadata: metadata, msgType: msgType };
```
**Mã script "Tạo lệnh xóa":**
```js
return { msg: { method: "cloudAlert", params: { level: 0, msg: "" } },
         metadata: metadata, msgType: msgType };
```
Nút Script có biểu tượng **Test script**: nhập `msg` mẫu như `{"type":"High temperature","severity":"CRITICAL"}` để thử.

**RC_Node2_Command:** tạo chuỗi mới `RC_Node2_Command` với Device Profile Node → (Success) → Message Type Switch → (Post telemetry) → Save Timeseries.

### 8.4 Gắn chuỗi vào profile (bắt buộc)

1. Device profiles → `Profile_Node1` → sửa → ô **Default rule chain** = `RC_Node1_Ingest` → Save.
2. `Profile_Node2` → **Default rule chain** = `RC_Node2_Command` → Save.

Không gắn thì dữ liệu đi vào Root Rule Chain và chuỗi của bạn không chạy.

### 8.5 Gỡ lỗi

1. Mở nút cần xem → bật **Debug mode** (All messages) → Apply.
2. Gây sự kiện (đẩy `temperature` = 40), mở lại nút → tab **Events** (Debug) xem tin vào/ra và lỗi.
3. Tắt Debug mode khi xong.

| Triệu chứng | Nguyên nhân | Sửa |
|---|---|---|
| Không lưu telemetry | Profile chưa gắn rule chain | Làm 8.4 |
| Có alarm, không có RPC | Thiếu quan hệ `Manages`; Change originator sai hướng; chuỗi thiếu Device Profile Node | Làm bước 6; đổi From ↔ To; kiểm tra 8.2 |
| Change originator báo Failure | Không tìm được Node2 | Kiểm tra quan hệ |
| RPC timeout/Failure | Node 2 offline hoặc chưa trả lời RPC | Kiểm tra Node 2 Active, Serial có `[RPC]` |
| RPC không xuống thiết bị | Bản CoreIOT yêu cầu msgType riêng | Thêm `msgType: "RPC_CALL_FROM_SERVER_TO_DEVICE"` vào `return` của hai script |
| Trường `severity`/`type` rỗng | Tên trường alarm khác | Xem Debug ở nút Script để biết tên thật |

### 8.6 Kiểm thử T12

1. Làm nóng DHT20 Node 1 (hoặc gửi telemetry giả) cho `temperature` > 35.
2. Quan sát: alarm Active → Node 2 LCD hiện cảnh báo, NeoPixel chớp đỏ.
3. Hạ nhiệt → alarm Cleared → Node 2 xóa cảnh báo.

- [ ] Ảnh sơ đồ → `docs/evidence/T12/rulechain_node1.png`, `rulechain_node2.png`
- [ ] Video → `docs/evidence/T12/rulechain_demo.mp4`
- [ ] Xuất: Rule chains → **Export** → ghi đè `cloud/rulechain_node1.json`, `rulechain_node2.json`

---

## 9. Notification (T13)

Menu **Notification center**.

**9.1 Recipients:** tab **Recipients** → **Add recipients group** → Name `Nhóm Greenhouse`, Type **Users** → chọn tài khoản của bạn (và đồng đội nếu có quyền) → Add.

**9.2 Template:** tab **Templates** → Add:
- Type **Alarm**
- Subject: `[Greenhouse] {alarmType} ({alarmSeverity})`
- Message: `Thiết bị: ${alarmOriginatorName}. Trạng thái: ${alarmStatus}.`
- Delivery methods: bật **Web** (và **Mobile app** nếu có). Email/SMS cần cấu hình server nên đừng dựa vào.
- Tên biến `${...}` có thể khác tên theo phiên bản: dùng gợi ý biến hiển thị cạnh ô nhập.

**9.3 Rule 1 (alarm):** tab **Rules** → Add rule: Name `Cảnh báo Greenhouse`; Trigger **Alarm**; Alarm types để trống (tất cả) hoặc chọn 5 loại ở bước 7; Severities Warning, Major, Critical; Notify on **Created** (thêm **Cleared** nếu muốn); Recipients `Nhóm Greenhouse`; Template vừa tạo.

**9.4 Rule 2 (mất kết nối):** Add rule: Name `Thiết bị mất kết nối`; Trigger **Device activity**; Devices `Node1`, `Node2`; Notify on **Inactive**; cùng Recipients, Template.

**9.5 Test:** gây alarm (bước 7.3) → biểu tượng **chuông** ở góc trên hiện thông báo → chụp. Tắt một node → sau một lúc có thông báo *Device inactive*.

- [ ] Ảnh → `docs/evidence/T13/notification.png` (và ảnh điện thoại nếu cài app Core IoT)

---

## 10. OTA (T14) – làm sau cùng

> Chỉ thử OTA khi bạn chủ động. Giữ cáp USB và bản `1.0.0` để nạp lại nếu hỏng.

**10.1 Điều kiện:** board đã nạp bằng cáp với partition `min_spiffs` (build mặc định đã dùng); bản đang chạy là `FW_VERSION "1.0.0"`; log thấy `current_fw_version` hiện lên CoreIOT.

**10.2 Tạo bản mới:** sửa `FW_VERSION` trong `config.h` thành `"1.0.1"`, đổi một chi tiết dễ nhìn (ví dụ dòng chữ lúc khởi động trên LCD), build bằng `tools/make_ota_bin.sh` (hoặc xuất `.ino.bin`). Dùng file ứng dụng `.ino.bin`, **không** dùng `bootloader.bin`, `partitions.bin`, `*.merged.bin`. Thứ tự đúng: nạp cáp bản `1.0.0` trước và để board chạy; sau đó mới đổi source sang `1.0.1`, build ra `.bin` để upload lên CoreIOT (không nạp bản `1.0.1` bằng cáp).

**10.3 Upload:** menu **OTA updates** → **+** → điền:
- Title `greenhouse-node1`
- Version `1.0.1`
- Device profile `Profile_Node1`
- Package type **Firmware**
- Upload binary file: chọn `.bin`
- Checksum: để tự tính

Lặp với `greenhouse-node2` / `Profile_Node2`. Cặp *Title + Version* phải duy nhất.

**10.4 Gán cho device:** Devices → `Node1` → Details → sửa → **Assigned firmware** chọn `greenhouse-node1 1.0.1` → Save. (Gán ở device ghi đè gán ở profile; khi test nên gán ở device.)

**10.5 Quan sát:** trên CoreIOT xem `fw_state` đi qua DOWNLOADING → DOWNLOADED → VERIFIED → UPDATING → UPDATED (tên chính xác cần xác nhận trên CoreIOT thật) và `current_fw_version` đổi sang `1.0.1`. Trên Serial thấy các dòng `[OTA]`. Đo thời gian từ lúc gán đến lúc `UPDATED` (≥ 3 lần) và ghi kích thước `.bin`.

**10.6 Thử lỗi (tùy chọn):** ngắt Wi-Fi giữa chừng → thiết bị vẫn chạy bản cũ, báo `FAILED`; gán lại thì tải lại được.

- [ ] Ảnh trước/sau → `docs/evidence/T14/before.png`, `after.png`; log → `ota_log.txt`; video → `ota_demo.mp4`
- [ ] Số đo → `docs/measurements/ota_time.csv`

---

## 11. Xuất file và minh chứng

1. Export dashboard, 2 rule chain (và device profile nếu có nút Export) vào `cloud/`.
2. Kiểm tra không lộ token: `grep -ri token cloud/*.json` phải trống (hoặc chỉ là từ khóa, không phải giá trị).
3. Cập nhật `cloud/notes.md` (ngày export, cách import lại) và bảng trạng thái trong `CLAUDE.md`.
4. Cập nhật báo cáo: Mục 3.6.1–3.6.3 và bảng tự đánh giá (đổi "Chưa" thành "Có" **chỉ khi** đã có ảnh/log).

Danh sách minh chứng tổng hợp:

| Mã | File |
|---|---|
| T11 | `latest_telemetry_node1/2.png`, `dashboard.png`, `rpc_demo.mp4`, `serial_node1/2.txt`, `cloud/dashboard.json` |
| T12 | `profiles.png`, `relation.png`, `rulechain_node1/2.png`, `rulechain_demo.mp4`, `cloud/rulechain_node1/2.json` |
| T13 | `alarm_active.png`, `alarm_cleared.png`, `notification.png` |
| T14 | `before.png`, `after.png`, `ota_log.txt`, `ota_demo.mp4`, `docs/measurements/ota_time.csv` |

Ảnh nên thấy rõ giờ hệ thống và tên device, **không lộ token**.

---

## 12. Sự cố thường gặp

| Triệu chứng | Kiểm tra theo thứ tự |
|---|---|
| Device không Active | Token đúng; host/cổng theo Check connectivity; Wi-Fi 2.4 GHz; Serial `state=5` = token sai |
| Có dữ liệu nhưng dashboard trống | Alias trỏ đúng device; tên khóa widget khớp telemetry; timewindow Realtime |
| Widget RPC báo timeout | Thiết bị online; firmware subscribe `v1/devices/me/rpc/request/+`; Serial thấy `[RPC]` |
| Alarm không tạo | Alarm rule gắn trên **profile**; key type Time series; tên khóa đúng; giá trị thật vượt ngưỡng |
| RuleChain không chạy | Đã gắn Default rule chain (8.4); có Device Profile Node; xem Debug |
| Không có notification | Rule Alarm đã bật; Recipients có tài khoản bạn; kênh Web bật; xem biểu tượng chuông |
| OTA không bắt đầu | Gói đúng profile; đã gán cho device; board dùng partition `min_spiffs`; Title/Version khác bản đang chạy |
| Mất kết nối ngẫu nhiên | Hai board dùng chung token hoặc client ID; Wi-Fi yếu (xem `rssi`) |

Tài liệu tham khảo: ThingsBoard MQTT Device API (https://thingsboard.io/docs/reference/mqtt-api/), OTA updates (https://thingsboard.io/docs/user-guide/ota-updates/), Rule engine action nodes (https://thingsboard.io/docs/reference/rule-engine/nodes/action/; link lấy từ `COREIOT_SETUP.md`); chi tiết hơn nằm ở `COREIOT_SETUP.md` và `cloud/COREIOT_CHECKLIST.md`.
