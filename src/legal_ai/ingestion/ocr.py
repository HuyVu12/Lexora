"""Text from a scanned PDF or a photo of a statute (`ocr-v1`): local Tesseract with the Vietnamese model.

OCR output is only a draft. The web app returns it to a reviewer who must proofread it against the paper before
it becomes the source text of a draft, because every evidence offset anchors to that text and a misread digit
("30 ngày" read as "38 ngày") would turn into a wrong cited quote. Each page carries Tesseract's mean word
confidence so the review screen can point at the weakest pages; nothing is sent over the network.

Needs the `ocr` extra (pytesseract, Pillow) and a local Tesseract 5 with `vie.traineddata`; `engine()` says whether
both are there. A scanned PDF is read from the images embedded in its pages (pypdf), which is how scanners write
them; a PDF drawn as vector graphics without a text layer is refused.
"""

import base64
import io
from pathlib import Path, PurePath
import shutil

VERSION = "ocr-v1"
LANG = "vie"
IMAGE_FORMATS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".bmp"}
FORMATS = IMAGE_FORMATS | {".pdf"}
MAX_PAGES = 40
WINDOWS_DEFAULT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
LOW_CONFIDENCE = 80


def _tesseract():
    import pytesseract

    if not shutil.which(pytesseract.pytesseract.tesseract_cmd):
        found = shutil.which("tesseract") or (str(WINDOWS_DEFAULT) if WINDOWS_DEFAULT.is_file() else None)
        if found:
            pytesseract.pytesseract.tesseract_cmd = found
    return pytesseract


def engine():
    """"Tesseract <version> (vie)" when OCR can run here, else None."""
    try:
        tesseract = _tesseract()
        if LANG not in tesseract.get_languages(config=""):
            return None
        return f"Tesseract {tesseract.get_tesseract_version()} ({LANG})"
    except Exception:  # Missing package, binary or language data all mean the same to the caller: no OCR here.
        return None


def _images(filename, data):
    from PIL import Image, ImageSequence

    suffix = PurePath(filename or "").suffix.lower()
    if suffix not in FORMATS:
        raise ValueError("OCR nhận PDF bản scan hoặc ảnh PNG, JPG, TIFF, WEBP, BMP")
    if suffix != ".pdf":
        try:
            image = Image.open(io.BytesIO(data))
            return [frame.copy() for frame in ImageSequence.Iterator(image)][:MAX_PAGES + 1]
        except OSError as exc:
            raise ValueError("Không mở được tệp ảnh") from exc
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError

    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise ValueError("PDF có mật khẩu")
        pages = []
        for page in reader.pages[:MAX_PAGES + 1]:
            # A scanner writes one picture per page; the largest one is the page itself.
            pictures = [p.image for p in page.images]
            if pictures:
                pages.append(max(pictures, key=lambda im: im.width * im.height))
    except PdfReadError as exc:
        raise ValueError("Không đọc được tệp PDF") from exc
    if not pages:
        raise ValueError("PDF không chứa ảnh trang nào để OCR")
    return pages


def _preview(image):
    """A small JPEG data URL of the page, shown beside its text while the reviewer proofreads."""
    small = image.convert("RGB")
    small.thumbnail((1100, 1600))
    buffer = io.BytesIO()
    small.save(buffer, "JPEG", quality=70)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def ocr(filename, data):
    """{"version", "engine", "pages": [{"page", "text", "confidence", "low"}], "text"} for a scan or photo."""
    name = engine()
    if name is None:
        raise RuntimeError("Máy này chưa có Tesseract với dữ liệu tiếng Việt (vie)")
    images = _images(filename, data)
    if len(images) > MAX_PAGES:
        raise ValueError(f"Tối đa {MAX_PAGES} trang mỗi lần OCR; hãy tách tệp")
    tesseract = _tesseract()
    pages = []
    for number, image in enumerate(images, 1):
        words = tesseract.image_to_data(image.convert("L"), lang=LANG, output_type=tesseract.Output.DICT)
        lines, scores = {}, []
        for i, word in enumerate(words["text"]):
            if word.strip():
                lines.setdefault((words["block_num"][i], words["par_num"][i], words["line_num"][i]), []).append(word.strip())
                if float(words["conf"][i]) >= 0:
                    scores.append(float(words["conf"][i]))
        confidence = round(sum(scores) / len(scores), 1) if scores else 0.0
        text = "".join(" ".join(line) + "\n" for line in lines.values())  # dicts keep Tesseract's reading order
        pages.append({"page": number, "text": text, "confidence": confidence, "low": confidence < LOW_CONFIDENCE,
                      "preview": _preview(image)})
    text = "".join(p["text"] for p in pages)
    if not text.strip():
        raise ValueError("OCR không nhận ra chữ nào; hãy thử bản scan rõ hơn")
    return {"version": VERSION, "engine": name, "pages": pages, "text": text}
