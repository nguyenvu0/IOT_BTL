"""Sinh KICH_BAN_THU_AM.docx/.pdf tu danh sach doan trong ghep_giong.py.
Sua loi doc trong ghep_giong.py roi chay: python docs/video/thu_am/tao_huong_dan.py
Can python-docx, ffprobe; xuat PDF can Microsoft Word + pywin32."""
import glob, importlib.util, os, subprocess, sys
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

DIR = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("gg", os.path.join(DIR, "ghep_giong.py"))
gg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gg)
SEG = gg.SEGMENTS
BLUE = RGBColor(0x1E, 0x88, 0xE5)
INK = RGBColor(0x0B, 0x2E, 0x59)
GREY = RGBColor(0x60, 0x60, 0x60)


def tts_len(key):
    p = glob.glob(os.path.join(gg.TTS_DIR, key + "_*.mp3"))[0]
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    return float(out)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}".replace(".", ",")


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), color)
    tcPr.append(sh)


def no_split(row, header=False):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    if header:
        trPr.append(OxmlElement("w:tblHeader"))


d = docx.Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(1.8))
st = d.styles["Normal"]
st.font.name = "Arial"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(4)
for name, size in (("Heading 1", 15), ("Heading 2", 12.5)):
    h = d.styles[name]
    h.font.name = "Arial"; h.font.size = Pt(size); h.font.color.rgb = INK; h.font.bold = True
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    h.paragraph_format.space_before = Pt(12); h.paragraph_format.space_after = Pt(4)

foot = sec.footer.paragraphs[0]
foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = foot.add_run("Kịch bản thu âm – video demo Smart Greenhouse")
r.font.size = Pt(8.5); r.font.color.rgb = GREY

t = d.add_paragraph()
r = t.add_run("KỊCH BẢN THU ÂM LỜI ĐỌC"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = INK
t = d.add_paragraph()
r = t.add_run("Video demo Smart Greenhouse (9:41) · 25 đoạn · mỗi đoạn một file")
r.font.size = Pt(12); r.font.color.rgb = BLUE

d.add_heading("1. Cách làm trong 4 bước", 1)
for s in [
    "Đọc to từng đoạn ở Mục 4, mỗi đoạn thu thành một file riêng.",
    "Đặt tên file đúng cột “Tên file” (giữ nguyên chữ, số, dấu gạch dưới; không dấu tiếng Việt), "
    "đuôi .m4a, .wav, .mp3, .aac, .ogg hoặc .flac đều được. Ví dụ: 05_T11_a.m4a.",
    "Chép tất cả file vào thư mục docs/video/thu_am/recordings/ trong repo.",
    "Chạy lệnh ghép ở Mục 5. Kết quả: docs/video/SmartGreenhouse_demo_tuthu.mp4.",
]:
    d.add_paragraph(s, style="List Number")
p = d.add_paragraph()
r = p.add_run("Không cần thu đủ một lần: đoạn nào chưa có file thì script tạm dùng giọng máy cũ, "
              "nên có thể thu dần và ghép thử bất cứ lúc nào.")
r.italic = True

d.add_heading("2. Chuẩn bị khi thu", 1)
for s in [
    "Thiết bị: điện thoại (ứng dụng Ghi âm) hoặc tai nghe có micro; đặt micro cách miệng 15–20 cm, hơi lệch "
    "sang một bên để tránh tiếng phì hơi.",
    "Phòng yên tĩnh, tắt quạt và điều hòa, đóng cửa sổ; tránh phòng trống nhiều tiếng vang (có rèm, chăn càng tốt).",
    "Tất cả đoạn do cùng một người đọc, cùng chỗ ngồi và cùng khoảng cách micro để giọng đồng đều.",
    "Đọc rõ, giọng tự nhiên như đang thuyết trình, tốc độ vừa phải; ngắt nghỉ ở dấu phẩy, dấu chấm.",
    "Không cần cắt khoảng lặng đầu/cuối: script tự cắt và tự cân âm lượng. Nhưng trong file không được có tiếng "
    "nói khác hoặc tiếng động lớn.",
    "Đọc vấp thì thu lại cả đoạn và ghi đè file cũ, không ghép nối các lần đọc.",
    "Thu thử đoạn 01, nghe lại bằng tai nghe trước khi thu tiếp.",
]:
    d.add_paragraph(s, style="List Bullet")

d.add_heading("3. Thời lượng", 1)
d.add_paragraph("Mỗi đoạn có thời lượng tối đa để không đè lên cảnh sau. Cột “Giọng máy” là độ dài bản giọng máy "
                "hiện tại, dùng làm mốc: đọc gần bằng con số này là vừa.")
for s in [
    "Đoạn tiêu đề phần (…_tieu_de) rất ngắn, tối đa khoảng 4 giây: đọc gọn.",
    "Đoạn _a và _b của cùng một phần dùng chung khung thời gian của đoạn quay màn hình; giới hạn ghi ở dòng _a "
    "là tổng của cả hai.",
    "Dài hơn giới hạn đến 25 %: script tự tăng tốc nhẹ (in ra dòng “[tăng tốc]”). Dài hơn nữa: script báo "
    "“CẦN SỬA”, cần đọc lại nhanh hơn hoặc bỏ bớt chữ.",
]:
    d.add_paragraph(s, style="List Bullet")

d.add_heading("4. Kịch bản từng đoạn", 1)
d.add_paragraph("Mốc thời gian là lúc lời đọc bắt đầu trong video. Chữ xám là hình đang hiện trên màn hình để "
                "đọc khớp nội dung. Có thể sửa câu chữ cho tự nhiên hơn, miễn giữ đúng số liệu và vừa thời lượng.")

tbl = d.add_table(rows=1, cols=3)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
W = [Cm(3.9), Cm(3.1), Cm(10.4)]
hdr = ["Tên file", "Mốc · thời lượng", "Lời đọc"]
for c, txt, w in zip(tbl.rows[0].cells, hdr, W):
    c.width = w
    c.paragraphs[0].add_run(txt).bold = True
    c.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    shade(c, "1E88E5")
    c.paragraphs[0].paragraph_format.keep_with_next = True
no_split(tbl.rows[0], header=True)

part = None
for k, s in enumerate(SEG):
    if s["part"] != part:
        part = s["part"]
        row = tbl.add_row()
        no_split(row)
        m = row.cells[0].merge(row.cells[2])
        rr = m.paragraphs[0].add_run(part); rr.bold = True; rr.font.color.rgb = INK
        m.paragraphs[0].paragraph_format.keep_with_next = True  # tieu de phan khong bi bo lai cuoi trang
        shade(m, "E3F0FC")
    row = tbl.add_row()
    no_split(row)
    c0, c1, c2 = row.cells
    for c, w in zip(row.cells, W):
        c.width = w
    rr = c0.paragraphs[0].add_run(s["file"]); rr.bold = True; rr.font.name = "Consolas"; rr.font.size = Pt(10)
    # moc va gioi han
    if s["file"].endswith("_b"):
        a = SEG[k - 1]
        when = "ngay sau _a\n(nghỉ 1,2 s)"
        lim = "chung với _a"
    elif s["file"].endswith("_a"):
        b = SEG[k + 1]
        when = mmss(s["start"])
        lim = f"a + b ≤ {b['end'] - s['start'] - gg.GAP_AB:.0f} s"
    else:
        when = mmss(s["start"])
        lim = f"≤ {s['end'] - s['start']:.1f} s".replace(".", ",")
    c1.paragraphs[0].add_run(when).font.size = Pt(9.5)
    p2 = c1.add_paragraph(); r2 = p2.add_run(lim); r2.bold = True; r2.font.size = Pt(9.5)
    p3 = c1.add_paragraph(); r3 = p3.add_run(f"Giọng máy: {tts_len(s['tts']):.1f} s".replace(".", ","))
    r3.font.size = Pt(8.5); r3.font.color.rgb = GREY
    rs = c2.paragraphs[0].add_run(s["screen"]); rs.italic = True; rs.font.size = Pt(9); rs.font.color.rgb = GREY
    c2.add_paragraph(s["text"]).paragraph_format.space_after = Pt(2)

d.add_heading("5. Ghép vào video", 1)
d.add_paragraph("Máy cần Python 3 và ffmpeg (đã có trên máy dựng video). Mở terminal ở thư mục gốc repo:")
for cmd, note in [
    ("python docs/video/thu_am/ghep_giong.py --check", "Kiểm tra: liệt kê đoạn nào TỰ THU / giọng máy, "
     "độ dài từng đoạn, báo “CẦN SỬA” nếu đoạn nào quá dài. Chưa xuất video."),
    ("python docs/video/thu_am/ghep_giong.py", "Ghép và xuất docs/video/SmartGreenhouse_demo_tuthu.mp4 "
     "(hình giữ nguyên, chỉ thay tiếng). Mất khoảng 1–2 phút."),
]:
    p = d.add_paragraph()
    rr = p.add_run(cmd); rr.font.name = "Consolas"; rr.font.size = Pt(10); rr.bold = True
    p.paragraph_format.left_indent = Cm(0.5)
    p = d.add_paragraph(note); p.paragraph_format.left_indent = Cm(0.5)
d.add_paragraph("Sau khi xuất: xem lại toàn bộ video bằng tai nghe; kiểm tra lời đọc khớp hình (đặc biệt phần T04 "
                "đổi lớp AI và T06 tắt Wi-Fi). Video gốc giọng máy SmartGreenhouse_demo_hf.mp4 không bị sửa.")

d.add_heading("6. Gợi ý đọc từ chuyên ngành", 1)
d.add_paragraph("Cách đọc phổ biến, không bắt buộc; cả nhóm nên thống nhất một cách.")
PRON = [
    ("CoreIOT", "co ai-ô-ti"), ("MQTT", "em-kiu-ti-ti"), ("RPC", "a-pi-xi"), ("ESP-NOW", "i-ét-pi nao"),
    ("TinyML", "tai-ni em-eo"), ("OTA", "ô-ti-ây"), ("RuleChain", "run chên"), ("cloudAlert", "clao ơ-lớt"),
    ("Wi-Fi", "oai-phai"), ("DHT20", "đê-hát-tê hai mươi"), ("LCD", "eo-xi-đi"), ("D13", "đê mười ba"),
    ("SHA 256", "sa hai năm sáu"), ("Yolo UNO S3", "dô-lô u-nô ét ba"),
]
pt = d.add_table(rows=0, cols=4)
pt.style = "Table Grid"
for i in range(0, len(PRON), 2):
    cells = pt.add_row().cells
    for j in range(2):
        if i + j < len(PRON):
            w, rd = PRON[i + j]
            cells[2 * j].paragraphs[0].add_run(w).bold = True
            cells[2 * j + 1].paragraphs[0].add_run(rd)

OUT = os.path.join(DIR, "KICH_BAN_THU_AM.docx")
d.save(OUT)
print("saved", OUT)

import win32com.client  # noqa: E402
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
try:
    doc = word.Documents.Open(OUT)
    doc.ExportAsFixedFormat(OUT.replace(".docx", ".pdf"), 17)
    print("pages", doc.ComputeStatistics(2))
    doc.Close(False)
finally:
    word.Quit()
