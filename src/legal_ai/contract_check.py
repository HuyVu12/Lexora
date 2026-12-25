"""Labour contract checklist (contract-check-v2): which of the main contents Điều 21.1 Bộ luật Lao động 2019 requires a
contract text appears to cover, and probation terms outside Điều 25 and 26. Fixed accent-insensitive cue words, no model.

A review aid, never a verdict: cue words only show where a topic seems to be written, not that it is written lawfully.
Every finding quotes the contract line it rests on (`start`/`end` are offsets into the NFC text returned), and every
item cites the statute text, so a person checks each one. An item is `found` when every part it names has a cue,
`partial` when only some do.
"""

import re
import unicodedata

from legal_ai import calculators
from legal_ai.ingestion.catalog import fold

VERSION = "contract-check-v2"  # v2: probation terms as contracts write them, "03 (ba) tháng" and numbers under a "Thử việc" heading
MAX_CHARS = 200_000
ART21 = "45-2019-qh14/chapter-iii/section-1/article-21/clause-1/point-"
ART25 = "45-2019-qh14/chapter-iii/section-1/article-25/clause-"

# key -> (point text of Điều 21.1, cue groups); every group must match somewhere for the item to be found.
ITEMS = {
    "a": ("Tên, địa chỉ của người sử dụng lao động và họ tên, chức danh của người giao kết hợp đồng lao động bên phía người sử dụng lao động",
          [["nguoi su dung lao dong", "ben a", "cong ty", "doanh nghiep"], ["dia chi", "tru so"], ["dai dien", "chuc vu", "chuc danh"]]),
    "b": ("Họ tên, ngày tháng năm sinh, giới tính, nơi cư trú, số thẻ Căn cước công dân, Chứng minh nhân dân hoặc hộ chiếu của người giao kết hợp đồng lao động bên phía người lao động",
          [["nguoi lao dong", "ben b"], ["ngay sinh", "sinh ngay", "nam sinh"], ["gioi tinh"], ["cu tru", "thuong tru", "tam tru", "dia chi"],
           ["can cuoc", "cccd", "chung minh nhan dan", "cmnd", "ho chieu", "dinh danh"]]),
    "c": ("Công việc và địa điểm làm việc", [["cong viec", "vi tri"], ["dia diem lam viec", "noi lam viec"]]),
    "d": ("Thời hạn của hợp đồng lao động", [["thoi han hop dong", "khong xac dinh thoi han", "xac dinh thoi han", "loai hop dong"]]),
    "đ": ("Mức lương theo công việc hoặc chức danh, hình thức trả lương, thời hạn trả lương, phụ cấp lương và các khoản bổ sung khác",
          [["muc luong", "luong co ban", "tien luong"], ["hinh thuc tra luong", "tra luong bang", "chuyen khoan", "tien mat"],
           ["thoi han tra luong", "ky tra luong", "ngay tra luong", "tra luong vao ngay", "tra vao ngay", "tra luong hang thang"], ["phu cap"]]),
    "e": ("Chế độ nâng bậc, nâng lương", [["nang bac", "nang luong", "tang luong", "dieu chinh luong"]]),
    "g": ("Thời giờ làm việc, thời giờ nghỉ ngơi", [["thoi gio lam viec", "thoi gian lam viec", "gio lam viec"],
                                                   ["nghi ngoi", "nghi hang tuan", "nghi le", "nghi phep", "nghi hang nam"]]),
    "h": ("Trang bị bảo hộ lao động cho người lao động", [["bao ho lao dong", "trang bi bao ho", "phuong tien bao ve ca nhan"]]),
    "i": ("Bảo hiểm xã hội, bảo hiểm y tế và bảo hiểm thất nghiệp", [["bao hiem xa hoi", "bhxh"], ["bao hiem y te", "bhyt"], ["bao hiem that nghiep", "bhtn"]]),
    "k": ("Đào tạo, bồi dưỡng, nâng cao trình độ, kỹ năng nghề", [["dao tao", "boi duong", "nang cao trinh do"]]),
}
PROBATION_LIMITS = {
    "manager": (ART25 + "1", "Không quá 180 ngày đối với công việc của người quản lý doanh nghiệp"),
    "college": (ART25 + "2", "Không quá 60 ngày đối với công việc có chức danh nghề nghiệp cần trình độ chuyên môn, kỹ thuật từ cao đẳng trở lên"),
}
_SPELLED = r"\s*(?:\([^)\d]{1,40}\)\s*)?"  # Contracts repeat a number in words: "03 (ba) tháng".
_RATE = rf"\d{{1,3}}(?:[.,]\d+)?{_SPELLED}(?:%|phan tram)"
PERCENT = re.compile(rf"(?<!\d)(\d{{1,3}}(?:[.,]\d+)?){_SPELLED}(?:%|phan tram)")
DAYS = re.compile(rf"(?<!\d)(\d{{1,3}}){_SPELLED}ngay\b")
# A length ("3 thang"), not a date ("ngay 15 thang 3", "15 thang 3 nam 2026").
MONTHS = re.compile(rf"(?<!\d)(?<!ngay )(\d{{1,2}}){_SPELLED}thang\b(?!\s*\d{{1,2}}\s*(?:nam|/))")
# Only in words; matched with accents, since "sau tháng" and "sáu tháng" fold alike.
WORDS = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7, "bẩy": 7, "tám": 8, "chín": 9, "mười": 10}
WORD_MONTHS = re.compile(rf"(?<!\w)(?<!ngày )({'|'.join(WORDS)})\s+tháng\b(?!\s*\d)")
# Tax and insurance rates written on the pay line are not the pay rate: "thue TNCN 10%", "8% BHXH".
_LEVY = r"(?:thue|tncn|bao hiem|bhxh|bhyt|bhtn|y te|that nghiep)"
LEVIES = re.compile(rf"\b{_LEVY}\b(?:(?!luong|huong)[^\d,;.%])*{_RATE}|{_RATE}\s*{_LEVY}\b")
CUE = re.compile(r"\bthu viec\b")
_PART = re.compile(r"[;,](?!\d)|\.(?=\s|$)|\n")
# What a number in the same line is about when it is not the probation term.
OTHER_LENGTH = re.compile(r"\b(?:hop dong(?! thu viec)|thoi han(?! thu viec)|bao truoc|thong bao|nang luong|tang luong|xet|nghi|thanh toan|tra luong|dao tao)\b")
OTHER_RATE = re.compile(r"\b(?:phu cap|thuong(?! xuyen)|hoa hong|phat|boi thuong|dat coc|tang luong|nang luong)\b")
_NUMBERED = re.compile(r"\s*(?:(dieu)\s+\d+|\d+[.)](?=\s))")
HEADING_CHARS, SECTION_LINES = 80, 8


def _has(cue, folded):
    # Whole words only: "ben a" must not match "ben an toan".
    return re.search(rf"(?<!\w){re.escape(cue)}(?!\w)", folded) is not None


def _cite(unit_id, quote):
    return {"unit_id": unit_id, "document": calculators.DOCUMENTS["45-2019-qh14"], "quote": quote}


def _lines(text):
    """[(start, end, line, folded line)] of the non-blank lines; fold keeps one character per NFC character."""
    out, at = [], 0
    for line in text.split("\n"):
        if line.strip():
            out.append((at, at + len(line), line, fold(line)))
        at += len(line) + 1
    return out


def _quote(line):
    start, end, text, _ = line
    return {"text": text, "start": start, "end": end}


def check(text):
    """{"version", "text", "items", "warnings", "found", "total"} for one contract text."""
    text = unicodedata.normalize("NFC", (text or "").replace("\r\n", "\n").replace("\r", "\n"))
    if not text.strip():
        raise ValueError("Hợp đồng không có chữ")
    if len(text) > MAX_CHARS:
        raise ValueError("Hợp đồng quá dài để soát (tối đa 200.000 ký tự)")
    lines = _lines(text)
    items = []
    for key, (point, groups) in ITEMS.items():
        hits = [next((line for line in lines if any(_has(cue, line[3]) for cue in group)), None) for group in groups]
        matched = [line for line in hits if line]
        evidence = [_quote(line) for line in sorted(set(matched))][:4]
        items.append({"key": key, "found": len(matched) == len(groups), "partial": 0 < len(matched) < len(groups),
                      "evidence": evidence, "cite": _cite(ART21 + key, point)})
    return {"version": VERSION, "text": text, "items": items, "warnings": _probation(lines),
            "found": sum(item["found"] for item in items), "total": len(items)}


def _about_probation(folded, matches, other, under_heading):
    """Values among `matches` [(start, value)] of one folded line that belong to probation: after the words "thu viec"
    (or anywhere under a "Thử việc" heading), unless their part of the sentence is about something else. Only when
    there is none, the nearest value before the words ("hưởng 70% lương trong thời gian thử việc")."""
    cues = ([0] if under_heading else []) + [m.end() for m in CUE.finditer(folded)]
    breaks = [0] + [m.end() for m in _PART.finditer(folded)] + [len(folded) + 1]
    after, before = [], []
    for start, value in matches:
        begin = max(b for b in breaks if b <= start)
        end = min(b for b in breaks if b > start)
        cue = max((c for c in cues if c <= start), default=None)
        if cue is None:
            if not other.search(folded[begin:start]):
                before.append(value)
        elif not other.search(folded[cue:start] if cue > begin else folded[begin:end]):
            after.append(value)
    return after or before[-1:]


def _under_headings(lines):
    """Indexes of the lines under a heading such as "Điều 3. Thử việc", whose own words need not name probation."""
    under = set()
    for at, line in enumerate(lines):
        folded, mark = line[3], _NUMBERED.match(line[3])
        title = folded[mark.end():] if mark else folded
        if not CUE.search(title) or len(title) > HEADING_CHARS or re.search(r"\d", title) or not (mark or title.rstrip().endswith(":")):
            continue
        for below in range(at + 1, min(at + 1 + SECTION_LINES, len(lines))):
            numbered = _NUMBERED.match(lines[below][3])
            # Under "Điều 3." the clauses are "1.", "2."; only the next Điều ends it.
            if numbered and (numbered.group(1) or not (mark and mark.group(1))):
                break
            under.add(below)
    return under


def _probation(lines):
    warnings, under = [], _under_headings(lines)
    for at, line in enumerate(lines):
        folded = line[3]
        if at not in under and not CUE.search(folded):
            continue
        rates = [(m.start(), float(m.group(1).replace(",", "."))) for m in PERCENT.finditer(LEVIES.sub(lambda m: " " * len(m.group()), folded))]
        for percent in _about_probation(folded, rates, OTHER_RATE, at in under):
            if percent < 85:
                warnings.append({"key": "probation_pay", "value": percent, "evidence": _quote(line),
                                 "cite": _cite(*calculators.CITES["probation"])})
        lengths = sorted([(m.start(), int(m.group(1))) for m in DAYS.finditer(folded)] + [(m.start(), int(m.group(1)) * 30) for m in MONTHS.finditer(folded)]
                         + [(m.start(), WORDS[m.group(1)] * 30) for m in WORD_MONTHS.finditer(line[2].lower())])
        days = max(_about_probation(folded, lengths, OTHER_LENGTH, at in under), default=0)
        # Over 180 days is never allowed; over 60 only for an enterprise manager.
        if days > 180:
            warnings.append({"key": "probation_too_long", "value": days, "evidence": _quote(line), "cite": _cite(*PROBATION_LIMITS["manager"])})
        elif days > 60:
            warnings.append({"key": "probation_long", "value": days, "evidence": _quote(line), "cite": _cite(*PROBATION_LIMITS["college"])})
    return warnings
