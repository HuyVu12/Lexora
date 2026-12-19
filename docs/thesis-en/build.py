"""Build the English graduation report (Word) from docs/thesis-en/chapters/*.md.

Standard library only: writes the OOXML package directly (Markdown subset in BRIEF.md).
With --word, the local Microsoft Word updates the table of contents, the lists of figures and tables
and the page numbers, saves the final .docx and exports a PDF.

    python docs/thesis-en/build.py [--word]
"""
import os
import re
import struct
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
CHAPTERS, REFS, OUT = ROOT / "chapters", ROOT / "refs", ROOT / "build"
BEFORE_TOC = ["00-acknowledgements.md", "00-executive-summary.md"]
AFTER_TOC = ["00-abbreviations.md"]
BODY = ["01-introduction.md", "02-literature-review.md", "03-product-design.md",
        "04-evaluation.md", "04b-business-model.md", "05-conclusion.md"]

TITLE = ("Research and Development of a Legal Question Answering System Based on RAG "
         "with a Structured and Verifiable Legal Knowledge Base")
STUDENTS = [("Nguyen Thanh Kha", "22IT130", "22SE2"), ("Nguyen Tran Huy Vu", "22IT346", "22SE1")]
SUPERVISOR, MAJOR, PLACE_DATE = "Dr. Ho Phan Hieu", "Software Engineering", "Da Nang, December 2026"

TEXT_W = 9355  # A4 21 cm minus margins 3 cm + 1.5 cm, in twips
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')

INLINE = re.compile(r"(\[\[TBD:.*?\]\]|\*\*.+?\*\*|`[^`]+`|\[@[^\]]+\]|@(?:fig|tbl):[\w-]+"
                    r"|\[[^\]]+\]\([^)]+\)|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))")
FIGURE = re.compile(r"^!\[(.+)\]\((.+?)\)\{#(fig:[\w-]+)\}$")
TABLE_CAPTION = re.compile(r"^Table:\s*(.+?)\s*\{#(tbl:[\w-]+)\}$")


class Report:
    def __init__(self):
        self.body, self.media, self.nums, self.problems, self.tbds = [], [], [], [], []
        self.labels, self.cites, self.refs = {}, {}, {}
        self.chapter, self.figs, self.tbls, self.eqs, self.drawing = "0", 0, 0, 0, 0

    # ---------- first pass: labels and citation order ----------
    def scan(self, files):
        chapter, figs, tbls = "0", 0, 0
        for text in files:
            for line in text.splitlines():
                m = re.match(r"^# Chapter (\d+)\.", line)
                if m:
                    chapter, figs, tbls = m.group(1), 0, 0
                elif line.startswith("# Conclusion"):  # unnumbered final part: its tables are Table C.n
                    chapter, figs, tbls = "C", 0, 0
                if (m := FIGURE.match(line.strip())):
                    figs += 1
                    self.labels[m.group(3)] = f"Figure {chapter}.{figs}"
                if (m := TABLE_CAPTION.match(line.strip())):
                    tbls += 1
                    self.labels[m.group(2)] = f"Table {chapter}.{tbls}" if chapter != "0" else "Table A"
                for group in re.findall(r"\[(@[^\]]+)\]", line):
                    for key in re.findall(r"@([\w:-]+)", group):
                        if not key.startswith(("fig:", "tbl:")):
                            self.cites.setdefault(key, len(self.cites) + 1)

    # ---------- inline runs ----------
    def runs(self, text, rpr=""):
        out = []
        for part in INLINE.split(text):
            if not part:
                continue
            if part.startswith("[[TBD:"):
                self.tbds.append(part[6:-2].strip())
                out.append(run(part, rpr + '<w:highlight w:val="yellow"/>'))
            elif part.startswith("**") and part.endswith("**") and len(part) > 4:
                out.append(self.runs(part[2:-2], rpr + "<w:b/>"))
            elif part.startswith("`") and part.endswith("`"):
                out.append(run(part[1:-1], rpr + '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="22"/>'))
            elif part.startswith("[@"):
                keys = re.findall(r"@([\w:-]+)", part)
                for key in keys:
                    if key not in self.refs:
                        self.problems.append(f"citation without a refs entry: {key}")
                out.append(run(", ".join(f"[{self.cites.get(k, '?')}]" for k in keys), rpr))
            elif part.startswith("@fig:") or part.startswith("@tbl:"):
                label = self.labels.get(part[1:])
                if label is None:
                    self.problems.append(f"unknown cross-reference: {part}")
                out.append(run(label or part, rpr))
            elif part.startswith("[") and "](" in part:
                label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
                out.append(run(label if label == url else f"{label} ({url})", rpr))
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                out.append(self.runs(part[1:-1], rpr + "<w:i/>"))
            else:
                out.append(run(part, rpr))
        return "".join(out)

    def para(self, text, style="Normal", ppr="", rpr=""):
        self.body.append(f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{ppr}</w:pPr>{self.runs(text, rpr)}</w:p>')

    # ---------- blocks ----------
    def markdown(self, text, front=False):
        lines, buf, i = text.splitlines(), [], 0
        pending_table = None

        def flush():
            if buf:
                self.para(" ".join(s.strip() for s in buf))
                buf.clear()

        while i < len(lines):
            line, stripped = lines[i], lines[i].strip()
            if not stripped or stripped.startswith("<!--"):
                flush()
                i += 1
                continue
            if stripped.startswith("#"):
                flush()
                self.heading(stripped, front)
            elif (m := TABLE_CAPTION.match(stripped)):
                flush()
                pending_table = m
            elif stripped.startswith("|"):
                flush()
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append(lines[i].strip())
                    i += 1
                self.table(rows, pending_table)
                pending_table = None
                continue
            elif (m := FIGURE.match(stripped)):
                flush()
                self.figure(*m.groups())
            elif stripped.startswith("$$"):
                flush()
                formula = stripped
                while not (formula.endswith("$$") and len(formula) > 2) and i + 1 < len(lines):
                    i += 1
                    formula += " " + lines[i].strip()
                self.formula(formula.strip("$ ").strip())
            elif re.match(r"^([-*]|\d+\.)\s", stripped):
                flush()
                ordered = bool(re.match(r"^\d+\.", stripped))
                items = []
                while i < len(lines) and lines[i].strip():
                    s = lines[i].strip()
                    if re.match(r"^([-*]|\d+\.)\s", s):
                        items.append(re.sub(r"^([-*]|\d+\.)\s+", "", s))
                    else:
                        items[-1] += " " + s
                    i += 1
                self.list(items, ordered)
                continue
            elif stripped.startswith(">"):
                flush()
                self.para(stripped.lstrip("> ").strip(), "Quote")
            else:
                buf.append(stripped)
            i += 1
        flush()
        if pending_table:
            self.problems.append(f"table caption without a table: {pending_table.group(2)}")

    def heading(self, line, front):
        level = len(line) - len(line.lstrip("#"))
        text = line[level:].strip()
        if level == 1:
            m = re.match(r"^Chapter (\d+)\.\s*(.+)$", text)
            if m:
                self.chapter, self.figs, self.tbls, self.eqs = m.group(1), 0, 0, 0
                self.para(f"CHAPTER {m.group(1)}. {m.group(2).upper()}", "Heading1")
            else:
                self.para(text.upper(), "FrontHeading")
        else:
            self.para(text, f"Heading{min(level, 3)}")

    def table(self, rows, caption):
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
        cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
        if caption:
            self.tbls += 1
            self.para(f"{self.labels[caption.group(2)]}. {caption.group(1)}", "TableCaption")
        else:
            self.problems.append(f"table without caption: {rows[0][:60]}")
        ncol = max(len(r) for r in cells)
        col = lambda c: [r[c] if c < len(r) else "" for r in cells]
        # a column is at least as wide as its longest word (bold header words need a bit more), so words never break
        weights = [max(6, 1.15 * max(len(w) for v in col(c) for w in (v.split() or [""])) + 1,
                       min(42, max(len(v) for v in col(c)))) for c in range(ncol)]
        widths = [int(TEXT_W * w / sum(weights)) for w in weights]
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        xml = [f'<w:tbl><w:tblPr><w:tblStyle w:val="ReportTable"/><w:tblW w:w="{TEXT_W}" w:type="dxa"/>'
               f'<w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
        for n, row in enumerate(cells):
            head = n == 0
            xml.append("<w:tr>" + ('<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' if head else '<w:trPr><w:cantSplit/></w:trPr>'))
            for c in range(ncol):
                value = row[c] if c < len(row) else ""
                numeric = bool(re.fullmatch(r"[-+<>~]?\s?[\d.,%()/ ]+[%]?( \(.+\))?", value)) and not head
                shade = '<w:shd w:val="clear" w:color="auto" w:fill="DCE6F2"/>' if head else ""
                jc = '<w:jc w:val="center"/>' if numeric or head else ""
                xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[c]}" w:type="dxa"/>{shade}</w:tcPr>'
                           f'<w:p><w:pPr><w:pStyle w:val="TableText"/>{jc}</w:pPr>'
                           f'{self.runs(value, "<w:b/>" if head else "")}</w:p></w:tc>')
            xml.append("</w:tr>")
        xml.append("</w:tbl>")
        self.body.append("".join(xml))
        self.body.append('<w:p><w:pPr><w:pStyle w:val="Spacer"/></w:pPr></w:p>')

    def figure(self, caption, path, label):
        self.figs += 1
        file = ROOT / path
        if file.exists():
            self.body.append(f'<w:p><w:pPr><w:pStyle w:val="FigureBody"/></w:pPr>{self.image(file, max_h_cm=11.0 if file.name.startswith("shot-") else 19.5)}</w:p>')
        else:
            self.problems.append(f"missing figure file: {path}")
            self.para(f"[[TBD: figure {path}]]", "FigureBody")
        self.para(f"{self.labels[label]}. {caption}", "FigureCaption")

    def image(self, file, max_w_cm=16.0, max_h_cm=19.5, border=None):
        data = file.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", f"{file} must be a PNG"
        px_w, px_h = struct.unpack(">II", data[16:24])
        w_cm = min(max_w_cm, px_w / 96 * 2.54 * 0.75) if px_w < 1100 else max_w_cm
        h_cm = w_cm * px_h / px_w
        if h_cm > max_h_cm:
            w_cm, h_cm = w_cm * max_h_cm / h_cm, max_h_cm
        cx, cy = int(w_cm * 360000), int(h_cm * 360000)
        self.media.append((f"image{len(self.media) + 1}.png", data))
        rid, self.drawing = f"rIdImg{len(self.media)}", self.drawing + 1
        border = file.name.startswith("shot-") if border is None else border
        line = '<a:ln w="6350"><a:solidFill><a:srgbClr val="A6A6A6"/></a:solidFill></a:ln>' if border else ""
        return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
                f'<wp:docPr id="{self.drawing}" name="Picture {self.drawing}"/><wp:cNvGraphicFramePr>'
                '<a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
                f'<pic:nvPicPr><pic:cNvPr id="{self.drawing}" name="{escape(file.name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
                f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
                f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{line}</pic:spPr></pic:pic></a:graphicData></a:graphic>'
                "</wp:inline></w:drawing></w:r>")

    def formula(self, text):
        self.eqs += 1
        rpr = '<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>'
        self.body.append(f'<w:p><w:pPr><w:pStyle w:val="Formula"/></w:pPr>{run(chr(9))}{self.runs(text, rpr)}'
                         f'{run(chr(9) + f"({self.chapter}.{self.eqs})")}</w:p>')

    def list(self, items, ordered):
        num = 1
        if ordered:
            self.nums.append(len(self.nums) + 2)
            num = self.nums[-1]
        for item in items:
            self.para(item, "ListParagraph", f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>')

    # ---------- fixed pages ----------
    def cover(self):
        logo = self.image(ROOT / "figures/vku-logo.png", max_w_cm=4.2, border=False)
        lines = [("VIETNAM-KOREA UNIVERSITY OF INFORMATION AND", 28, True, 0),
                 ("COMMUNICATION TECHNOLOGY", 28, True, 0),
                 ("FACULTY OF COMPUTER SCIENCE", 30, True, 0), ("-----o0o-----", 26, False, 240)]
        for text, size, bold, after in lines:
            self.body.append(center(text, size, bold, after))
        self.body.append(f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="240" w:after="480"/></w:pPr>{logo}</w:p>')
        self.body.append(center("GRADUATION THESIS", 36, True, 360))
        self.body.append(center(TITLE.upper(), 32, True, 900, color="1F3864"))
        info = [("Students", f"{STUDENTS[0][0]} - {STUDENTS[0][1]} - {STUDENTS[0][2]}"),
                ("", f"{STUDENTS[1][0]} - {STUDENTS[1][1]} - {STUDENTS[1][2]}"),
                ("Major", MAJOR), ("Supervisor", SUPERVISOR)]
        for label, value in info:
            sep = ":" if label else ""
            self.body.append('<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="3800"/><w:tab w:val="left" w:pos="4100"/></w:tabs>'
                             '<w:ind w:left="1600"/><w:spacing w:after="80"/><w:jc w:val="left"/></w:pPr>'
                             f'{run(label)}{run(chr(9) + sep + chr(9))}{run(value, "<w:b/>")}</w:p>')
        self.body.append(center(PLACE_DATE, 26, True, 0, before=1400))

    def supervisor_page(self):
        self.para("SUPERVISOR'S EVALUATION", "TocHeading", '<w:pageBreakBefore/>')
        dots = '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9350"/></w:tabs>'
        for _ in range(20):
            self.body.append(f'<w:p><w:pPr><w:spacing w:after="0" w:line="400" w:lineRule="auto"/>{dots}</w:pPr>{run(chr(9))}</w:p>')
        for text, bold, before in [("Da Nang, ...... December 2026", False, 360), ("Supervisor", True, 0),
                                   (SUPERVISOR, True, 1100)]:
            self.body.append(f'<w:p><w:pPr><w:spacing w:before="{before}" w:after="0"/><w:ind w:left="5200"/>'
                             f'<w:jc w:val="center"/></w:pPr>{run(text, "<w:b/>" if bold else "")}</w:p>')

    def lists(self):
        for title, instr in [("TABLE OF CONTENTS", 'TOC \\o "1-3" \\h \\z \\u'),
                             ("LIST OF FIGURES", 'TOC \\h \\z \\t "Figure Caption,9"'),
                             ("LIST OF TABLES", 'TOC \\h \\z \\t "Table Caption,9"')]:
            self.para(title, "TocHeading", '<w:pageBreakBefore/>')
            self.body.append(f'<w:p>{field(instr, "Run build.py --word (or right-click, Update Field) to fill this list.")}</w:p>')

    def references(self):
        self.para("REFERENCES", "FrontHeading")
        for key, n in sorted(self.cites.items(), key=lambda kv: kv[1]):
            entry = self.refs.get(key, f"[[TBD: refs entry for {key}]]")
            self.para(f"[{n}]\t{entry}", "Reference")

    def section(self, kind):
        """Close the current section: 'cover' (no page numbers, border) or 'front' (roman numbers)."""
        sect = sect_pr(kind)
        self.body.append(f'<w:p><w:pPr>{sect}</w:pPr></w:p>')


def run(text, rpr=""):
    rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    pieces = text.split("\t")
    inner = "<w:tab/>".join(f'<w:t xml:space="preserve">{escape(p)}</w:t>' for p in pieces)
    return f"<w:r>{rpr}{inner}</w:r>"


def center(text, size, bold, after, color=None, before=0):
    rpr = f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>' + ("<w:b/>" if bold else "") + (f'<w:color w:val="{color}"/>' if color else "")
    return (f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="{before}" w:after="{after}" w:line="276" w:lineRule="auto"/></w:pPr>'
            f"{run(text, rpr)}</w:p>")


def field(instr, placeholder):
    return ('<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve"> {escape(instr)} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f"{run(placeholder)}" '<w:r><w:fldChar w:fldCharType="end"/></w:r>')


def sect_pr(kind):
    size = ('<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="851" w:bottom="1134" '
            'w:left="1701" w:header="708" w:footer="567" w:gutter="0"/>')
    if kind == "cover":
        edge = '<w:{0} w:val="thinThickSmallGap" w:sz="24" w:space="24" w:color="1F3864"/>'
        borders = "".join(edge.format(s) for s in ("top", "left", "bottom", "right"))
        return f'<w:sectPr>{size}<w:pgBorders w:offsetFrom="page">{borders}</w:pgBorders></w:sectPr>'
    if kind == "inner":
        return f"<w:sectPr>{size}</w:sectPr>"
    fmt = "lowerRoman" if kind == "front" else "decimal"
    return (f'<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>{size}'
            f'<w:pgNumType w:fmt="{fmt}" w:start="1"/></w:sectPr>')


STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
<w:sz w:val="26"/><w:szCs w:val="26"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="312" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:pageBreakBefore/><w:spacing w:before="0" w:after="360" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="FrontHeading"><w:name w:val="Front Heading"/><w:basedOn w:val="Heading1"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TocHeading"><w:name w:val="Toc Heading Plain"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:pPr><w:keepNext/><w:spacing w:before="0" w:after="360"/><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="300" w:after="120"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="200" w:after="80"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/><w:i/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="60"/><w:ind w:left="720" w:hanging="360"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="720" w:right="720"/></w:pPr><w:rPr><w:i/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="FigureBody"><w:name w:val="Figure Body"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="FigureCaption"><w:name w:val="Figure Caption"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="240" w:line="264" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:rPr><w:i/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TableCaption"><w:name w:val="Table Caption"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="180" w:after="100" w:line="264" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:rPr><w:i/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="30" w:after="30" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr><w:rPr><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Spacer"><w:name w:val="Spacer"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="60" w:line="120" w:lineRule="exact"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Formula"><w:name w:val="Formula"/><w:basedOn w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="center" w:pos="4677"/><w:tab w:val="right" w:pos="9355"/></w:tabs><w:spacing w:before="120" w:after="120"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Reference"><w:name w:val="Reference"/><w:basedOn w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="left" w:pos="680"/></w:tabs><w:spacing w:after="80" w:line="264" w:lineRule="auto"/><w:ind w:left="680" w:hanging="680"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs><w:spacing w:before="120" w:after="40"/><w:jc w:val="left"/></w:pPr><w:rPr><w:b/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs><w:spacing w:after="30"/><w:ind w:left="300"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC3"><w:name w:val="toc 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs><w:spacing w:after="30"/><w:ind w:left="600"/><w:jc w:val="left"/></w:pPr><w:rPr><w:i/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC9"><w:name w:val="toc 9"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs><w:spacing w:after="60"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:rPr><w:color w:val="auto"/></w:rPr></w:style>
<w:style w:type="table" w:styleId="ReportTable"><w:name w:val="Report Table"/><w:tblPr><w:tblBorders>
<w:top w:val="single" w:sz="6" w:color="7F7F7F"/><w:left w:val="single" w:sz="4" w:color="BFBFBF"/><w:bottom w:val="single" w:sz="6" w:color="7F7F7F"/>
<w:right w:val="single" w:sz="4" w:color="BFBFBF"/><w:insideH w:val="single" w:sz="4" w:color="BFBFBF"/><w:insideV w:val="single" w:sz="4" w:color="BFBFBF"/></w:tblBorders>
<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>"""

NUMBERING_HEAD = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/>
<w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr></w:lvl></w:abstractNum>
<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/>
<w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>"""

FOOTER = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr {NS}><w:p><w:pPr><w:jc w:val="center"/></w:pPr>{field("PAGE", "1")}</w:p></w:ftr>"""


def package(report, path):
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
          '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
          '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
          '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
          '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
          '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            "</Relationships>")
    base = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    doc_rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
                f'<Relationship Id="rIdStyles" Type="{base}styles" Target="styles.xml"/>',
                f'<Relationship Id="rIdNumbering" Type="{base}numbering" Target="numbering.xml"/>',
                f'<Relationship Id="rIdSettings" Type="{base}settings" Target="settings.xml"/>',
                f'<Relationship Id="rIdFooter" Type="{base}footer" Target="footer1.xml"/>']
    doc_rels += [f'<Relationship Id="rIdImg{n}" Type="{base}image" Target="media/{name}"/>'
                 for n, (name, _) in enumerate(report.media, 1)]
    doc_rels.append("</Relationships>")
    numbering = NUMBERING_HEAD + "".join(
        f'<w:num w:numId="{n}"><w:abstractNumId w:val="1"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
        for n in report.nums) + "</w:numbering>"
    settings = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:defaultTabStop w:val="720"/><w:characterSpacingControl w:val="doNotCompress"/>'
                '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
                "</w:settings>")
    authors = "; ".join(s[0] for s in STUDENTS)
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>' + escape(TITLE) + "</dc:title><dc:creator>"
            + escape(authors) + "</dc:creator></cp:coreProperties>")
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {NS}><w:body>'
                + "".join(report.body) + sect_pr("body") + "</w:body></w:document>")
    parts = {"[Content_Types].xml": ct, "_rels/.rels": rels, "word/document.xml": document,
             "word/styles.xml": STYLES, "word/numbering.xml": numbering, "word/settings.xml": settings,
             "word/footer1.xml": FOOTER, "word/_rels/document.xml.rels": "".join(doc_rels), "docProps/core.xml": core}
    for name, xml in parts.items():
        ElementTree.fromstring(xml.encode("utf-8"))  # self-check: every part is well-formed XML
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, xml in parts.items():
            z.writestr(name, xml.encode("utf-8"))
        for name, data in report.media:
            z.writestr(f"word/media/{name}", data)


WORD_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($env:REPORT_IN, $false, $false)
  foreach ($round in 1..2) {
    $d.Fields.Update() | Out-Null
    foreach ($t in $d.TablesOfContents) { $t.Update() | Out-Null }
  }
  $d.SaveAs2($env:REPORT_DOCX, 16)
  $d.ExportAsFixedFormat($env:REPORT_PDF, 17)
  'pages: ' + $d.ComputeStatistics(2)
  $d.Close(0)
} finally { $w.Quit() }
"""


def main():
    OUT.mkdir(exist_ok=True)
    report = Report()
    for file in sorted(REFS.glob("*.txt")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if "|" in line and not line.lstrip().startswith("#"):
                key, entry = (s.strip() for s in line.split("|", 1))
                report.refs.setdefault(key, entry)
    read = lambda names: [(n, (CHAPTERS / n).read_text(encoding="utf-8")) for n in names if (CHAPTERS / n).exists()]
    before, after, body = read(BEFORE_TOC), read(AFTER_TOC), read(BODY)
    for name in BEFORE_TOC + AFTER_TOC + BODY:
        if not (CHAPTERS / name).exists():
            report.problems.append(f"missing chapter file: {name}")
    report.scan([t for _, t in before + after + body])

    report.cover()
    report.section("cover")
    report.cover()  # inner title page (phu bia), same text without the border, added by Kha on 18/12
    report.section("inner")
    report.supervisor_page()
    for _, text in before:
        report.markdown(text, front=True)
    report.lists()
    for _, text in after:
        report.markdown(text, front=True)
    report.section("front")
    for _, text in body:
        report.markdown(text)
    report.references()

    raw = OUT / "lexora-report-raw.docx"
    package(report, raw)
    words = sum(len(re.findall(r"[A-Za-z0-9]+", t)) for _, t in before + after + body)
    print(f"wrote {raw} ({words} words, {len(report.labels)} labels, {len(report.cites)} citations, {len(report.media)} images)")
    for item in sorted(set(report.tbds)):
        print("TBD:", item)
    for item in sorted(set(report.problems)):
        print("PROBLEM:", item)
    if "--word" in sys.argv:
        env = dict(os.environ, REPORT_IN=str(raw), REPORT_DOCX=str(OUT / "Lexora-Graduation-Report.docx"),
                   REPORT_PDF=str(OUT / "Lexora-Graduation-Report.pdf"))
        done = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", WORD_SCRIPT],
                              env=env, capture_output=True, text=True, timeout=900)
        print(done.stdout.strip(), done.stderr.strip())
        if done.returncode:
            sys.exit(done.returncode)


if __name__ == "__main__":
    main()
