"""Ghep giong tu thu am vao video demo.

Cach dung (chay tu thu muc goc repo):
    python docs/video/thu_am/ghep_giong.py            # ghep, doan nao chua thu thi dung giong may
    python docs/video/thu_am/ghep_giong.py --check    # chi kiem tra do dai, khong xuat video

File thu am dat trong docs/video/thu_am/recordings/, ten dung cot "Ten file" (duoi .wav/.m4a/.mp3/.aac/.ogg).
Ket qua: docs/video/SmartGreenhouse_demo_tuthu.mp4
Can ffmpeg va ffprobe trong PATH.
"""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.dirname(HERE)
REC_DIR = os.path.join(HERE, "recordings")
TMP_DIR = os.path.join(HERE, "_tmp")
TTS_DIR = os.path.join(VIDEO_DIR, "hyperframes", "voice")
SRC_VIDEO = os.path.join(VIDEO_DIR, "SmartGreenhouse_demo_hf.mp4")
OUT_VIDEO = os.path.join(VIDEO_DIR, "SmartGreenhouse_demo_tuthu.mp4")
TOTAL = 580.97          # do dai video (s)
GAP_AB = 1.2            # khoang lang giua doan a va b cua mot phan
MAX_TEMPO = 1.25        # doc dai hon gioi han thi tang toc toi da 25 %
EXTS = (".wav", ".m4a", ".mp3", ".aac", ".ogg", ".flac")

# (ten file, ma doan giong may, phan, man hinh, bat dau, gioi han ket thuc, loi doc)
# Doan *_b khong co moc co dinh: bat dau sau doan *_a + GAP_AB.
CHAPTERS = [
    # ma, tieu de, bat dau the tieu de, bat dau clip, do dai clip, man hinh, (the, a, b)
    ("T11", "Dashboard CoreIOT", 42.72, 47.22, 67.00,
     "Bấm công tắc trên dashboard, LED D13 và LCD Node 2 đổi theo",
     ("Phần một: Dashboard CoreIOT.",
      "Đây là dashboard trên CoreIOT. Chuyển Node 2 sang chế độ thủ công rồi bật quạt: lệnh RPC đi qua MQTT xuống "
      "board, đèn D13 sáng và màn hình LCD đổi trạng thái. Khi đang ở chế độ tự động, board từ chối lệnh.",
      "Dashboard hiển thị nhiệt độ, độ ẩm không khí, độ ẩm đất, lớp AI và bảng cảnh báo. Mỗi lệnh đều có phản hồi "
      "hai chiều và được ghi lại trong log Serial.")),
    ("T07", "Webserver trên board", 114.22, 118.72, 76.00,
     "Trang web chạy ngay trên ESP32, điều khiển không cần cloud",
     ("Phần hai: Webserver chạy trên board.",
      "Mỗi node tự chạy một webserver. Từ trình duyệt trong cùng mạng, có thể xem số liệu và điều khiển trực tiếp, "
      "không cần qua cloud.",
      "Giao diện có bốn trang: trang chủ, điều khiển, thông tin và cài đặt. Thời gian phản hồi trung bình khoảng "
      "179 mi li giây ở Node 1 và 63 mi li giây ở Node 2. Khi mất Wi-Fi, board phát mạng cứu hộ để cấu hình lại.")),
    ("T04", "TinyML chạy trên Node 1", 194.72, 199.22, 96.80,
     "Số cuối dòng 1 LCD là lớp AI: 0 → 1 → 2",
     ("Phần ba: TinyML chạy trên Node 1.",
      "Mô hình mạng nơ-ron nhỏ chạy ngay trên Node 1. Con số cuối dòng một của màn hình LCD là lớp AI. Que đo trong "
      "nước cho lớp không, bình thường. Nhấc que ra thành lớp một, đất khô. Hà hơi vào cảm biến cho lớp hai, nóng ẩm.",
      "Mô hình được huấn luyện từ dữ liệu thật do nhóm tự thu, gồm mười hai phiên đo. Độ chính xác trên tập kiểm tra "
      "đạt 93 phẩy 94 phần trăm, thời gian suy luận khoảng 0 phẩy 3 mi li giây. Hạn chế là đôi lúc mô hình báo nhầm "
      "sang lớp lỗi cảm biến.")),
    ("T12_T13", "Alarm và thông báo", 296.02, 300.52, 68.80,
     "Đất khô → alarm Low soil moisture → thông báo trên chuông",
     ("Phần bốn: Cảnh báo và thông báo.",
      "Khi độ ẩm đất xuống dưới 20 phần trăm, CoreIOT tạo cảnh báo Low soil moisture và gửi thông báo lên biểu tượng "
      "chuông. Nhúng que đo lại vào nước, độ ẩm vượt 25 phần trăm thì cảnh báo tự đóng.",
      "Ngoài cảnh báo đất khô, hệ thống còn gửi thông báo khi một thiết bị mất kết nối.")),
    ("T12", "RuleChain → cloudAlert", 369.32, 373.82, 32.00,
     "Dòng 2 LCD Node 2 đổi thành 'Low soil moistur'",
     ("Phần năm: RuleChain gửi lệnh cloudAlert.",
      "RuleChain bắt sự kiện cảnh báo, đổi đích sang Node 2 qua quan hệ Manages và gọi RPC cloudAlert. Node 2 hiện "
      "tên cảnh báo trên màn hình LCD.",
      "Khi cảnh báo đóng, RuleChain gửi lệnh xóa.")),
    ("T06", "ESP-NOW khi mất Wi-Fi", 405.82, 410.32, 79.80,
     "Tắt Wi-Fi: Node 2 vẫn nhận dữ liệu và tự bật bơm",
     ("Phần sáu: ESP-NOW khi mất Wi-Fi.",
      "Tắt điểm phát Wi-Fi. Hai node mất Internet nhưng vẫn liên lạc với nhau qua ESP-NOW. Nhấc que đo ra, Node 2 "
      "vẫn tự bật bơm.",
      "ESP-NOW được cố định ở kênh một nên vẫn giữ liên lạc khi router tắt. Trong hai phút mười lăm giây mất Wi-Fi, "
      "Node 2 nhận được 66 trên 67 gói. Sau 60 giây, board bật mạng cứu hộ, và tự nối lại khi Wi-Fi trở lại. Đoạn có "
      "mật khẩu đã được làm mờ.")),
    ("T14", "Cập nhật firmware OTA", 490.12, 494.62, 66.80,
     "fw_version 1.0.1 → 1.0.3, fw_state = UPDATED",
     ("Phần bảy: Cập nhật firmware qua OTA.",
      "Gán gói firmware phiên bản một chấm không chấm ba cho Node 2 trên CoreIOT. Board tải từng đoạn qua MQTT, kiểm "
      "tra mã băm SHA 256, khởi động lại và báo trạng thái UPDATED.",
      "Gói firmware khoảng một mê-ga-byte, tải xong trong 49 phẩy 8 giây. Nếu mạng lỗi, board thử lại và giữ nguyên "
      "bản cũ.")),
]


def build_segments():
    """Danh sach doan theo thu tu trong video. Moi doan: dict."""
    segs = [
        dict(file="01_gioi_thieu", tts="intro", part="Giới thiệu", screen="Tiêu đề, sơ đồ kiến trúc",
             start=0.6, end=22.14 - 0.4,
             text="Xin chào. Đây là đề tài Smart Greenhouse, hệ thống giám sát và điều khiển vi khí hậu nhà kính gồm "
                  "hai nút, dùng board Yolo UNO S3. Node 1 đo cảm biến và chạy AI, Node 2 điều khiển thiết bị chấp "
                  "hành. Hai node kết nối CoreIOT qua MQTT, và liên lạc trực tiếp với nhau bằng ESP-NOW."),
        dict(file="02_phan_cung", tts="hw", part="Phần cứng", screen="Ảnh hai node",
             start=22.64, end=36.63 - 0.4,
             text="Phần cứng gồm hai board Yolo UNO S3, cảm biến nhiệt độ độ ẩm DHT20, cảm biến độ ẩm đất và hai màn "
                  "hình LCD. Quạt, bơm và sưởi được mô phỏng bằng đèn LED và màn hình LCD."),
        dict(file="03_muc_luc", tts="agenda", part="Nội dung", screen="Mục lục 7 phần",
             start=37.13, end=42.72 - 0.3,
             text="Video gồm bảy phần, mỗi phần ứng với một yếu tố công nghệ."),
    ]
    n = 4
    for i, (code, title, t_card, t_clip, dur, screen, (n_card, n_a, n_b)) in enumerate(CHAPTERS, 1):
        part = f"{code.replace('_', ' + ')} · {title}"
        segs.append(dict(file=f"{n:02d}_{code}_tieu_de", tts=f"c{i}card", part=part, screen="Thẻ tiêu đề phần",
                         start=t_card + 0.4, end=t_clip + 0.4, text=n_card))
        segs.append(dict(file=f"{n + 1:02d}_{code}_a", tts=f"c{i}a", part=part, screen=screen,
                         start=t_clip + 0.6, end=None, text=n_a))
        segs.append(dict(file=f"{n + 2:02d}_{code}_b", tts=f"c{i}b", part=part, screen=screen,
                         start=None, end=t_clip + dur - 0.5, text=n_b))
        n += 3
    segs.append(dict(file=f"{n:02d}_tong_ket", tts="sum", part="Tổng kết", screen="Bảng 8 mã T",
                     start=561.42 + 0.6, end=TOTAL - 0.3,
                     text="Tổng kết, nhóm đã hoàn thành tám yếu tố công nghệ, từ TinyML, ESP-NOW, webserver, "
                          "dashboard, RuleChain, thông báo, đến cập nhật OTA. Toàn bộ log, số đo và cấu hình CoreIOT "
                          "nằm trong thư mục docs của dự án. Cảm ơn thầy cô đã theo dõi."))
    return segs


SEGMENTS = build_segments()


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout
    return float(out.strip())


def find_source(seg):
    """File tu thu (neu co), khong thi giong may. Tra ve (duong dan, la_tu_thu)."""
    for ext in EXTS:
        p = os.path.join(REC_DIR, seg["file"] + ext)
        if os.path.exists(p):
            return p, True
    hits = glob.glob(os.path.join(TTS_DIR, seg["tts"] + "_*.mp3"))
    return (hits[0], False) if hits else (None, False)


def prepare(src, dst, tempo=1.0):
    """Cat khoang lang dau/cuoi, loc u, chuan hoa am luong, doi toc neu can."""
    trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15"
    chain = f"highpass=f=80,{trim},areverse,{trim},areverse"
    if tempo > 1.001:
        chain += f",atempo={tempo:.4f}"
    chain += ",loudnorm=I=-18:TP=-2:LRA=11,aresample=48000"
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", chain, "-ac", "1", dst])
    return duration(dst)


def fit_tempo(length, room):
    """He so tang toc de vua khung; > MAX_TEMPO nghia la qua dai."""
    return max(1.0, length / room) if room > 0 else 99.0


def plan(check_only):
    os.makedirs(TMP_DIR, exist_ok=True)
    cues, problems, own = [], [], 0
    prev_end = None
    for seg in SEGMENTS:
        src, mine = find_source(seg)
        if src is None:
            problems.append(f"{seg['file']}: không có file thu âm và không tìm thấy giọng máy")
            continue
        own += mine
        dst = os.path.join(TMP_DIR, seg["file"] + ".wav")
        d = prepare(src, dst)
        start = seg["start"] if seg["start"] is not None else prev_end + GAP_AB
        if seg["file"].endswith("_a"):  # doan a + b dung chung khung cua clip
            nxt = SEGMENTS[SEGMENTS.index(seg) + 1]
            seg["_pair_end"] = nxt["end"]
            seg["_d"] = d
        if seg["file"].endswith("_b"):
            a = cues[-1]
            room = seg["end"] - a["start"] - GAP_AB
            tempo = fit_tempo(a["dur"] + d, room)
            if tempo > 1.0:
                a["dur"] = prepare(a["src"], a["wav"], min(tempo, MAX_TEMPO))
                d = prepare(src, dst, min(tempo, MAX_TEMPO))
                start = a["start"] + a["dur"] + GAP_AB
        else:
            end = seg["end"] if seg["end"] is not None else seg["_pair_end"]
            room = end - start
            if seg["file"].endswith("_a"):
                room -= GAP_AB + 1.0  # chua cho doan b toi thieu 1 s
            tempo = fit_tempo(d, room)
            if tempo > 1.0 and not seg["file"].endswith("_a"):
                d = prepare(src, dst, min(tempo, MAX_TEMPO))
        if tempo > MAX_TEMPO:
            problems.append(f"{seg['file']}: dài quá {(tempo - 1) * 100:.0f} % so với khung, hãy đọc lại nhanh/gọn hơn")
        elif tempo > 1.0:
            print(f"  [tăng tốc] {seg['file']}: x{tempo:.2f}")
        cues.append(dict(file=seg["file"], src=src, wav=dst, start=start, dur=d, mine=mine))
        prev_end = start + d
        print(f"{seg['file']:<22} {'TỰ THU' if mine else 'giọng máy':<10} bắt đầu {start:7.2f} s  dài {d:5.2f} s")
    print(f"\nTự thu: {own}/{len(SEGMENTS)} đoạn")
    return cues, problems


def mix(cues):
    track = os.path.join(TMP_DIR, "voice_tuthu.m4a")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for c in cues:
        cmd += ["-i", c["wav"]]
    parts = [f"[{k}:a]adelay={int(c['start'] * 1000)}:all=1[a{k}]" for k, c in enumerate(cues)]
    labels = "".join(f"[a{k}]" for k in range(len(cues)))
    graph = ";".join(parts) + f";{labels}amix=inputs={len(cues)}:normalize=0:duration=longest," \
                              f"apad=whole_dur={TOTAL},atrim=0:{TOTAL},alimiter=limit=0.89[out]"
    cmd += ["-filter_complex", graph, "-map", "[out]", "-c:a", "aac", "-b:a", "192k", track]
    run(cmd)
    run(["ffmpeg", "-y", "-v", "error", "-i", SRC_VIDEO, "-i", track, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", OUT_VIDEO])
    print("Đã xuất:", OUT_VIDEO)


def main():
    check_only = "--check" in sys.argv
    cues, problems = plan(check_only)
    if problems:
        print("\nCẦN SỬA:")
        for p in problems:
            print("  -", p)
        if not check_only:
            print("Vẫn xuất video; đoạn quá dài có thể đè lên đoạn sau.")
    if not check_only:
        mix(cues)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
