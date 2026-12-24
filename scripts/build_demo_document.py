"""Build the fictional internal rules used in the demo: one text as a DOCX and as a scan-like, image-only PDF.

    .venv\\Scripts\\python scripts/build_demo_document.py [output dir, default docs/demo-assets]

Needs python-docx (web extra) and Pillow (ocr extra) and a Times New Roman font. The company and its rules are made
up. Four rules contradict the Labour Code on purpose; docs/demo-assets/README.md lists them with the articles.
"""

from pathlib import Path
import random
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from PIL import Image, ImageDraw, ImageFilter, ImageFont

NAME = "quy-dinh-noi-bo-an-phu"
# (style, text): "title" centred bold, "head" bold, "body" plain. Numbers are typed, as Word's own are not in the text.
LINES = [
    ("title", "CÔNG TY TNHH AN PHÚ (GIẢ ĐỊNH)"),
    ("title", "QUY ĐỊNH NỘI BỘ VỀ THỜI GIỜ LÀM VIỆC VÀ KỶ LUẬT"),
    ("head", "1. Phạm vi áp dụng"),
    ("body", "Quy định này áp dụng cho toàn bộ nhân viên của công ty."),
    ("head", "2. Thử việc"),
    ("body", "2.1. Trưởng bộ phận phải thông báo kết quả thử việc cho nhân viên bằng văn bản."),
    ("body", "2.2. Công ty có trách nhiệm trả lương thử việc bằng 80% mức lương chính thức."),
    ("head", "3. Nghỉ phép"),
    ("body", "3.1. Nhân viên có quyền nghỉ phép 10 ngày làm việc trong một năm."),
    ("body", "3.2. Nhân viên phải nộp đơn xin nghỉ cho quản lý trực tiếp trước ít nhất 03 ngày làm việc."),
    ("body", "3.3. Nhân viên có quyền nghỉ 03 ngày hưởng nguyên lương khi kết hôn."),
    ("head", "4. Làm thêm giờ"),
    ("body", "4.1. Quản lý phải được nhân viên đồng ý trước khi bố trí làm thêm giờ."),
    ("body", "4.2. Công ty có trách nhiệm trả lương làm thêm giờ vào ngày thường bằng 120% đơn giá tiền lương."),
    ("head", "5. Kỷ luật và bảo mật"),
    ("body", "5.1. Nhân viên đi muộn phải nộp phạt tiền 200.000 đồng thay cho xử lý kỷ luật."),
    ("body", "5.2. Nhân viên không được tiết lộ bí mật kinh doanh của công ty cho bên thứ ba."),
]


def docx(path):
    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Times New Roman", Pt(13)
    for style, text in LINES:
        paragraph = doc.add_paragraph()
        paragraph.add_run(text).bold = style != "body"
        if style == "title":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.save(path)


def scan(path):
    """An A4 page at 200 dpi, slightly turned, grey and grainy like an office scan; it has no text layer."""
    width, height, margin = 1654, 2339, 170
    page = Image.new("L", (width, height), 250)
    draw = ImageDraw.Draw(page)
    plain, bold = (ImageFont.truetype(name, 37) for name in ("times.ttf", "timesbd.ttf"))
    y = 170
    for style, text in LINES:
        font, rows = plain if style == "body" else bold, [""]
        for word in text.split():
            longer = f"{rows[-1]} {word}".strip()
            if draw.textlength(longer, font) > width - 2 * margin:
                rows.append(word)
            else:
                rows[-1] = longer
        for row in rows:
            x = (width - draw.textlength(row, font)) / 2 if style == "title" else margin
            draw.text((x, y), row, font=font, fill=35)
            y += 56
        y += 22
    page = page.rotate(0.35, resample=Image.BICUBIC, fillcolor=250).filter(ImageFilter.GaussianBlur(0.5))
    pixels, noise = page.load(), random.Random(7)
    for _ in range(9000):
        at = noise.randrange(width), noise.randrange(height)
        pixels[at] = max(0, pixels[at] - noise.randrange(30, 90))
    page.save(path, "PDF", resolution=200)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/demo-assets")
    out.mkdir(parents=True, exist_ok=True)
    docx(out / f"{NAME}.docx")
    scan(out / f"{NAME}-scan.pdf")
    print("\n".join(str(p) for p in sorted(out.glob(f"{NAME}*"))))
