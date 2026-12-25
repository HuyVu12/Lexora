"""Plain statute text from an uploaded file: TXT, HTML, DOCX or a PDF with a text layer.

TXT, HTML and DOCX (with Word's automatic numbers, see `docx_text`) use the standard library; PDF needs `pypdf`
(the `web` extra) and is imported only when a PDF arrives. A scanned PDF has no text layer and is refused with a message asking for OCR or another format.
The returned text still goes through `normalization.text.normalize`, which all evidence offsets anchor to.
"""

from html.parser import HTMLParser
import io
from pathlib import PurePath
import re
import zipfile
from xml.etree import ElementTree

from legal_ai.ingestion.docx_text import paragraphs
from legal_ai.ingestion.vbpl_html import extract_paragraphs

MAX_FILE_BYTES = 20_000_000
MAX_DOCX_XML = 10_000_000  # Unzipped: a few KB of DOCX can expand to gigabytes, and each XML byte can cost ~20 bytes of memory.
FORMATS = {".txt": "txt", ".html": "html", ".htm": "html", ".docx": "docx", ".pdf": "pdf"}
_BLOCKS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section", "article"}


class _BlockText(HTMLParser):
    """Text of any HTML page, one line per block element; scripts and styles dropped."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "head"}:
            self.skip += 1
        elif tag in _BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "head"}:
            self.skip = max(0, self.skip - 1)
        elif tag in _BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def _lines(text):
    """Trim each line, drop empty lines; keeps line order so Điều/Khoản headings stay on their own lines."""
    return "".join(line.strip() + "\n" for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n") if line.strip())


def _decode(data):
    for bom, codec in ((b"\xef\xbb\xbf", "utf-8"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16")):
        if data.startswith(bom):
            return data.decode(codec).lstrip("﻿")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Tệp không phải văn bản UTF-8; hãy lưu lại dạng UTF-8 rồi thử lại") from exc


def _html(data):
    text = _decode(data)
    try:
        return extract_paragraphs(text)["text"]
    except ValueError:
        parser = _BlockText()
        parser.feed(text)
        return _lines("".join(parser.parts))


def _docx(data):
    """(text, automatic numbers written into it) of a Word file."""
    def part(archive, name):
        if archive.getinfo(name).file_size > MAX_DOCX_XML:
            raise ValueError("Nội dung DOCX quá lớn sau khi giải nén (tối đa 10 MB)")
        return ElementTree.fromstring(archive.read(name))
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = set(archive.namelist())
            optional = [part(archive, name) if name in names else None for name in ("word/numbering.xml", "word/styles.xml")]
            texts, labels = paragraphs(part(archive, "word/document.xml"), *optional)
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError, RecursionError) as exc:
        raise ValueError("Tệp không phải DOCX hợp lệ") from exc
    return _lines("\n".join(texts)), labels


def _pdf(data):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError as exc:
        raise ValueError("Đọc PDF cần pypdf: cài phần web (pip install -e \".[web]\")") from exc
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise ValueError("PDF có mật khẩu")
        pages = [page.extract_text() or "" for page in reader.pages]
    except PdfReadError as exc:
        raise ValueError("Không đọc được tệp PDF") from exc
    text = _lines("\n".join(pages))
    if len(re.sub(r"\s", "", text)) < 20 * max(1, len(pages)):  # Scans yield next to nothing per page.
        raise ValueError("PDF gần như không có lớp chữ (có thể là bản scan); hãy chọn “Đọc chữ bằng OCR” hoặc dùng bản DOCX/TXT/HTML")
    return text


def extract_text(filename, data):
    """{"format", "text", "warnings"} for an uploaded file; ValueError with a reader-facing reason otherwise."""
    if not isinstance(data, (bytes, bytearray)) or not data:
        raise ValueError("Tệp rỗng")
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("Tệp vượt 20 MB")
    kind = FORMATS.get(PurePath(filename or "").suffix.lower())
    if kind is None:
        raise ValueError("Chỉ nhận TXT, HTML, DOCX và PDF có lớp chữ")
    labels = 0
    if kind == "docx":
        text, labels = _docx(bytes(data))
    else:
        text = {"txt": lambda d: _lines(_decode(d)), "html": _html, "pdf": _pdf}[kind](bytes(data))
    if not text.strip():
        raise ValueError("Không tìm thấy chữ trong tệp")
    warnings = []
    if kind == "pdf":
        warnings.append("pdf_line_breaks")  # PDF lines wrap mid-sentence; check headings in the parser report.
    if labels:
        warnings.append("docx_auto_numbers")  # Word counts these numbers; Lexora worked them out and wrote them in.
    if not re.search(r"(?m)^Điều\s+\d+", text):
        warnings.append("no_article_headings")
    return {"format": kind, "text": text, "warnings": warnings}
