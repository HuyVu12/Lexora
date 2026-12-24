"""Structure of an internal document that has no "Điều" headings (`lexora-plain-parser-v1`).

Statutes keep `parser.parse`; this parser runs only on imports into a knowledge base when a text has no article at
all. It returns the same shape and the same contract unit types (article, clause, point = first, second, third level),
so review, evidence and publishing work unchanged. Labels say what the source really calls each part, and unit IDs
carry them ("article-muc-3/clause-muc-3.1"), so nothing is ever cited as "Điều 3" when the document says "3.":
- `phan-i`, `chuong-1`, `phan-a`: "Phần I", "Chương 1", "I.", "A.";
- `muc-3`, `muc-3.1`: "3.", "3)", "3.1", "Mục 3"; `diem-a`: "a)", "a.";
- `doan-2`: text under no number, cut into passages of at most `MAX_LINES` lines or `MAX_CHARS` characters.

A number opens a unit only when it continues its list (first item 1 or a, then a small step forward); anything else,
such as "1.5 triệu" or a restarted list, stays as text of the unit around it and is audited. All text is retained.
"""

import re

from legal_ai.schemas.contract import VERSION, text_hash, unit_version

PARSER_VERSION = "lexora-plain-parser-v1"
KINDS = ("article", "clause", "point")
MAX_LINES, MAX_CHARS, MAX_STEP, MIN_WRAPPED = 8, 1500, 3, 40
ARTICLE_LINE = re.compile(r"(?mi)^[ \t]*(?:Điều|Điêu|Ðiều)\s+\d+")
_PART = re.compile(r"(Phần|PHẦN|Chương|CHƯƠNG|Mục|MỤC)\s+([IVX]+|\d{1,2})\b(.*)")
_UPPER = re.compile(r"([A-Z]|[IVX]+)[.)]\s+\S")
_NUMBER = re.compile(r"(\d{1,2}(?:\.\d{1,2}){0,4})([.)]?)\s+(\S)")
_LETTER = re.compile(r"([a-zđ])[.)]\s+\S")
_TOC = re.compile(r"(?:\.{4,}|…{2,}|\t)\s*\d+\s*$")
_PAGE = re.compile(r"\s+\d+$")
_LETTERS = "abcdđefghijklmnopqrstuvwxy"
_TOKENS = {"phần": "phan", "chương": "chuong", "mục": "muc"}


def _roman(text):
    values = [{"I": 1, "V": 5, "X": 10}[c] for c in text.upper()]
    return sum(-v if v < max(values[i:]) else v for i, v in enumerate(values))


def _is_title(line):
    """A short line in capitals, such as "QUY ĐỊNH CHUNG"."""
    line = line.strip()
    return 3 <= len(line) <= 120 and line.isupper()


def _marker(line):
    """(rank, scheme, token, position in its list, number path) of the marker opening a line, or None."""
    if _TOC.search(line):
        return None
    match = _PART.match(line)
    if match and (not (rest := match.group(3).strip()) or rest[0] in ".:)–-" or rest[0].isupper()):  # Not "Mục 3 của quy định".
        word, number = _TOKENS[match.group(1).lower()], match.group(2)
        return 0, word, f"{word}-{number.lower()}", int(number) if number.isdigit() else _roman(number), None
    if match := _UPPER.match(line):
        return 0, "upper", f"phan-{match.group(1).lower()}", match.group(1), None
    if match := _NUMBER.match(line):
        number, close, following = match.groups()
        path = tuple(int(n) for n in number.split("."))
        if not close and (len(path) == 1 or not following.isupper()):
            return None  # "10 ngày", "1.5 triệu"
        if close == ")" and len(path) == 1:
            return 2, "paren", f"muc-{number}", path[0], None
        return 1 + (len(path) - 1) / 10, f"number{len(path)}", f"muc-{number}", path[-1], path
    if match := _LETTER.match(line):
        return 3, "letter", f"diem-{match.group(1)}", _LETTERS.index(match.group(1)) + 1, None
    return None


def join_wrapped(text):
    """(text, lines joined): lines a PDF or OCR broke mid-sentence put back together, so quotes are whole sentences."""
    lines, joined = [], 0
    for line in re.split(r"\r\n|\r|\n", text):
        stripped = line.strip()
        before = lines[-1].rstrip() if lines else ""
        if (stripped and len(before) >= MIN_WRAPPED and before[-1] not in ".;:!?" and (stripped[0].islower() or stripped[0].isdigit())
                and not _marker(stripped) and not _TOC.search(before)):
            lines[-1] = before + " " + stripped
            joined += 1
        else:
            lines.append(line)
    return "\n".join(lines), joined


def is_plain(text, parsed):
    """True when `parsed` (from `parser.parse`) found no article and no line even looks like one: a line such as
    "Điều 1 Phạm vi" is a statute heading to correct, not an internal document."""
    return (not any(u["unit_type"] == "article" for u in parsed["units"]) and not ARTICLE_LINE.search(text)
            and not any(a["code"] == "quoted_text" for a in parsed["audit"]))


def _contents(lines):
    """Offsets of table-of-contents lines whose dot leaders were lost: "1. Mục đích 3" with "1. Mục đích" further down."""
    last = {line.strip(): offset for offset, line in lines}
    return {offset for offset, line in lines if last.get(_PAGE.sub("", line.strip()), -1) > offset}


def _passages(lines):
    """Start offsets of the passages of consecutive unnumbered lines."""
    starts, count, size = [], 0, 0
    for offset, line in lines:
        if not line.strip():
            continue
        if not starts or _is_title(line) and count > 1 or count >= MAX_LINES or size + len(line) > MAX_CHARS:
            starts.append(offset)
            count = size = 0
        count, size = count + 1, size + len(line)
    return starts


def parse_plain(normalized, document_id, document_version_id):
    text = normalized["text"]
    lines, offset = [], 0
    for line in text.splitlines(keepends=True):
        lines.append((offset, line))
        offset += len(line)
    root = {"parent": None, "depth": 0, "children": [], "token": None, "rank": -1, "start": 0, "order": None, "path": None}
    nodes, audits, stack, contents = [], [], [root], _contents(lines)

    def add(parent, token, start, rank, scheme=None, order=None, path=None):
        """`token` is None for a passage; passages are numbered in reading order at the end."""
        node = {"parent": parent, "depth": parent["depth"] + 1, "children": [], "token": token, "start": start,
                "rank": rank, "scheme": scheme, "order": order, "path": path}
        parent["children"].append(node)
        nodes.append(node)
        return node

    title = None  # An unnumbered title right above the current line: it may open a part whose numbers restart at 1.
    for offset, line in lines:
        trimmed = line.lstrip(" \t\u00a0")
        marker = None if offset in contents else _marker(trimmed.rstrip("\n"))
        if marker is None:
            if trimmed.strip():
                title = offset if _is_title(trimmed) else None
            continue
        rank, scheme, token, position, path = marker
        above = next(n for n in reversed(stack) if n["rank"] < rank)
        if path and len(path) > 1:
            # "3.1" belongs to the open "3" (or "Phần 3"), never to whatever happens to be open.
            above = next((n for n in reversed(stack) if n["path"] == path[:-1]
                          or len(path) == 2 and n["rank"] == 0 and n["order"] == path[0]), None)
        order, siblings = position, above["children"] if above else []
        if scheme == "upper":
            # "I." opens a Roman list, "A." a lettered one; "I." after "H." is a letter.
            opened = next((c["scheme"] for c in reversed(siblings) if c["scheme"] in ("roman", "capital")), None)
            scheme = opened or ("roman" if set(position) <= set("IVX") else "capital")
            order = ord(position) - 64 if scheme == "capital" and len(position) == 1 else _roman(position) if set(position) <= set("IVX") else 0
        last = next((c for c in reversed(siblings) if c["scheme"] == scheme), None)
        before = last["order"] if last else 0
        fits = above is not None and 0 < order - before <= (MAX_STEP if last else 1) and all(c["token"] != token for c in siblings)
        if not fits and path == (1,) and title is not None:
            above, last, fits = add(root, None, title, 0), None, True
        title = None
        if not fits:
            audits.append({"code": "number_not_in_sequence", "offset": offset, "line": trimmed.rstrip()[:80]})
            continue
        if above["depth"] == len(KINDS):
            continue  # Deeper than the contract's three levels: stays in the text of the third.
        if last and order - before > 1:
            audits.append({"code": "sequence_gap", "offset": offset, "line": trimmed.rstrip()[:80]})
        stack = [add(above, token, offset, rank, scheme, order, path)]
        while stack[0]["parent"]:
            stack.insert(0, stack[0]["parent"])

    # Text under no number: before the first unit, and between a heading line and its first item. A line ending in
    # ":" right before the items is their lead and stays with the parent, whose text is the context of each item.
    for parent in [root, *nodes]:
        if parent is not root and not parent["children"] or parent["depth"] == len(KINDS):
            continue
        end = parent["children"][0]["start"] if parent["children"] else len(text)
        own = [(o, l) for o, l in lines if parent["start"] <= o < end and l.strip()]
        if parent is not root:
            own = own[1:]
            if own and own[-1][1].rstrip().endswith(":"):
                continue
        for start in _passages(own):
            add(parent, None, start, 9)
    nodes.sort(key=lambda n: n["start"])
    for parent in [root, *nodes]:
        unnumbered = sorted((c for c in parent["children"] if c["token"] is None), key=lambda c: c["start"])
        for number, node in enumerate(unnumbered, 1):
            node["token"] = f"doan-{number}"

    units, by_node = [], {}
    for index, node in enumerate(nodes):
        parent = by_node.get(id(node["parent"]))
        kind = KINDS[node["depth"] - 1]
        end = nodes[index + 1]["start"] if index + 1 < len(nodes) else len(text)
        unit = {"schema_version": VERSION, "unit_id": f"{parent['unit_id'] if parent else document_id}/{kind}-{node['token']}",
                "unit_version_id": "", "document_id": document_id, "document_version_id": document_version_id,
                "parent_id": parent["unit_id"] if parent else None, "unit_type": kind, "label": node["token"],
                "text": text[node["start"]:end], "normalized_sha256": "", "source_start": node["start"], "source_end": end,
                "source_locator": normalized["source_locator"]}
        unit["normalized_sha256"] = text_hash(unit["text"])
        unit["unit_version_id"] = unit_version(unit)
        by_node[id(node)] = unit
        units.append(unit)
    first = units[0]["source_start"] if units else len(text)
    return {"parser_version": PARSER_VERSION, "units": units, "audit": audits,
            "unassigned_text": text[:first], "unassigned_span": [0, first], "trailing_text": "", "trailing_span": [len(text), len(text)]}
