"""Paragraph texts of a DOCX as Word shows them (standard library only).

Word keeps automatic numbers ("Điều 1.", "1.1", "a)") out of the text: a paragraph only points at a list level, and
the program counts. A document read without counting loses every number, so its structure cannot be parsed. `paragraphs`
counts the way Word does (ECMA-376 part 1, 17.9): numbering set on the paragraph or through its style and the styles
that one is based on, multi-level labels, restarts, start overrides, and lists sharing one definition. Bullets give no
label, and a number format this module does not know gives none either, rather than a guessed one.

Also as shown: text a tracked change deleted or moved away is left out, a text box is read once (files carry a second
copy for old Word versions) and a non-breaking hyphen is a hyphen ("145/2020/NĐ-CP").
"""

import re

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
_GONE = {f"{_W}del", f"{_W}moveFrom", _FALLBACK}
_TEXT = {f"{_W}tab": " ", f"{_W}br": "\n", f"{_W}cr": "\n", f"{_W}noBreakHyphen": "-"}
MAX_LEVEL = 8


def _value(parent, name, default=None):
    child = parent.find(_W + name) if parent is not None else None
    return default if child is None else child.get(_W + "val", default)


def _number(value, default=None):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _roman(number):
    out = ""
    for value, letters in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
                           (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while number >= value:
            out, number = out + letters, number - value
    return out


def _letters(number):
    return chr(97 + (number - 1) % 26) * ((number - 1) // 26 + 1)  # a..z, aa, bb, as Word counts


FORMATS = {"decimal": str, "decimalZero": lambda n: f"{n:02d}", "lowerRoman": _roman, "upperRoman": lambda n: _roman(n).upper(),
           "lowerLetter": _letters, "upperLetter": lambda n: _letters(n).upper(), "none": lambda n: ""}


class Numbering:
    """Labels of numbered paragraphs, asked for in document order: `label` counts."""

    def __init__(self, numbering=None, styles=None):
        self.lists, self.abstract, self.styles, self.default_style = {}, {}, {}, None
        self.counts, self.started = {}, set()
        for style in styles.iter(f"{_W}style") if styles is not None else ():
            if style.get(_W + "type", "paragraph") != "paragraph" and style.get(_W + "type") != "numbering":
                continue
            key = style.get(_W + "styleId")
            self.styles[key] = (_value(style, "basedOn"), style.find(f"{_W}pPr/{_W}numPr"))
            if style.get(_W + "default") in {"1", "true", "on"} and style.get(_W + "type") == "paragraph":
                self.default_style = key
        if numbering is None:
            return
        for item in numbering.iter(f"{_W}abstractNum"):
            levels = {}
            for level in item.findall(f"{_W}lvl"):
                self._level(levels, level)
            self.abstract[item.get(_W + "abstractNumId")] = {"levels": levels, "link": _value(item, "numStyleLink")}
        for item in numbering.iter(f"{_W}num"):
            overrides, starts = {}, {}
            for override in item.findall(f"{_W}lvlOverride"):
                at = _number(override.get(_W + "ilvl"))
                if at is None:
                    continue
                if override.find(f"{_W}lvl") is not None:
                    self._level(overrides, override.find(f"{_W}lvl"), at)
                if (start := _number(_value(override, "startOverride"))) is not None:
                    starts[at] = start
            self.lists[item.get(_W + "numId")] = {"abstract": _value(item, "abstractNumId"), "levels": overrides, "starts": starts}

    @staticmethod
    def _level(levels, level, at=None):
        at = _number(level.get(_W + "ilvl"), at) if at is None else at
        if at is None or not 0 <= at <= MAX_LEVEL:
            return
        text, legal = level.find(f"{_W}lvlText"), level.find(f"{_W}isLgl")
        levels[at] = {"start": _number(_value(level, "start"), 0), "format": _value(level, "numFmt", "decimal"),
                      "text": text.get(_W + "val", "") if text is not None else "", "style": _value(level, "pStyle"),
                      "restart": _number(_value(level, "lvlRestart")),
                      "legal": legal is not None and legal.get(_W + "val", "1") not in {"0", "false", "off"}}

    def _style_numbering(self, style):
        """(numId, level) a style gives its paragraphs, from itself or the nearest style it is based on."""
        number = level = owner = None
        seen = set()
        while style in self.styles and style not in seen:
            seen.add(style)
            based_on, properties = self.styles[style]
            if properties is not None:
                level = level if level is not None else _number(_value(properties, "ilvl"))
                if (found := _value(properties, "numId")) is not None:
                    number, owner = found, style
                    break
            style = based_on
        return number, level, owner

    def _definition(self, number):
        """(abstract list ID, its levels, start overrides) behind a numId; a list may point at one named by a style."""
        seen = set()
        while number in self.lists and number not in seen:
            seen.add(number)
            item = self.lists[number]
            base = self.abstract.get(item["abstract"])
            if base is None:
                return None
            if base["levels"] or not base["link"]:
                return item["abstract"], base["levels"] | item["levels"], item["starts"]
            number = self._style_numbering(base["link"])[0]
        return None

    def label(self, properties):
        """The label Word shows before a paragraph with these `w:pPr`, or ""; counts the paragraph."""
        direct = properties.find(f"{_W}numPr") if properties is not None else None
        number, level = _value(direct, "numId"), _number(_value(direct, "ilvl"))
        owner = None
        if number is None:
            number, styled, owner = self._style_numbering(_value(properties, "pStyle", self.default_style))
            level = level if level is not None else styled
        found = self._definition(number) if number not in (None, "0") else None
        if found is None:
            return ""
        abstract, levels, starts = found
        if level is None:
            level = next((at for at, one in sorted(levels.items()) if owner and one["style"] == owner), 0)
        if level not in levels:
            return ""
        counts = self.counts.setdefault(abstract, {})
        if (number, level) not in self.started:
            self.started.add((number, level))
            if level in starts:  # The first paragraph of a list that starts over, e.g. "Bắt đầu lại từ 1".
                counts.pop(level, None)
        first = starts.get(level, levels[level]["start"])
        for above in range(level):  # "1.1" before any "1." uses up that "1": the next one is "2." (as LibreOffice counts).
            if above in levels:
                counts.setdefault(above, starts.get(above, levels[above]["start"]))
        counts[level] = counts[level] + 1 if level in counts else first
        for below in [at for at in counts if at > level]:
            restart = levels.get(below, {}).get("restart")
            if restart is None or 0 < restart and level < restart:
                del counts[below]
        one, parts = levels[level], []
        for piece in re.split(r"(%[1-9])", one["text"]):
            if not re.fullmatch(r"%[1-9]", piece):
                parts.append(piece)
                continue
            at = int(piece[1]) - 1
            if at not in levels:
                continue
            write = FORMATS.get("decimal" if one["legal"] and at != level else levels[at]["format"])
            if write is None:
                return ""
            parts.append(write(counts.get(at, levels[at]["start"])))
        return "".join(parts).strip() if one["format"] in FORMATS else ""


def _read(paragraph):
    """(own text, paragraphs of the text boxes inside) of one `w:p`."""
    parts, boxes = [], []

    def walk(node):
        for child in node:
            if child.tag in _GONE:
                continue
            if child.tag == f"{_W}p":
                boxes.append(child)
            elif child.tag == f"{_W}t":
                parts.append(child.text or "")
            elif child.tag in _TEXT:
                parts.append(_TEXT[child.tag])
            elif child.tag != f"{_W}pPr":  # Its `w:tabs` hold tab stops, not tabs.
                walk(child)
    walk(paragraph)
    return "".join(parts), boxes


def paragraphs(document, numbering=None, styles=None):
    """(texts, labels written): the text of every paragraph of `word/document.xml` in reading order, each with its
    automatic number in front. The arguments are parsed XML roots; `numbering` and `styles` may be missing."""
    lists, texts, labels = Numbering(numbering, styles), [], 0

    def emit(paragraph):
        nonlocal labels
        properties = paragraph.find(f"{_W}pPr")
        deleted = properties is not None and properties.find(f"{_W}rPr/{_W}del") is not None
        text, boxes = _read(paragraph)
        # An empty numbered paragraph still counts; one whose mark was deleted does not.
        label = "" if deleted and not text.strip() else lists.label(properties)
        if label and text.strip():
            text, labels = label + " " + text.lstrip(), labels + 1
        texts.append(text)
        for box in boxes:
            emit(box)

    def walk(node):
        for child in node:
            if child.tag == f"{_W}p":
                emit(child)
            elif child.tag not in _GONE:
                walk(child)
    walk(document)
    return texts, labels
