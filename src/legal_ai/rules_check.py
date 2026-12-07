"""House rules against the labour law (`rules-check-v1`): a capped, confirmed model check, review-only.

The house rules (nội quy lao động) are split into clauses. For each clause BM25 (accent-insensitive) picks leaf
units of the frozen statute bundle that are in force on the check date, each with the lead text above it: up to
`CORE_K` from the Labour Code (the law house rules answer to, Điều 118-127) and `OTHER_K` from the other documents,
one Point per Clause, so sanction decrees full of "phạt" do not crowd out the Code. A structured provider (Claude Code, opt-in) judges clauses in batches of `BATCH`: consistent, conflict or
unclear, citing only unit IDs from that clause's candidates (an enum in the schema, checked again here). A verdict
other than unclear without a valid citation becomes unclear. Every cited unit is shown with its exact text from the
bundle, never text the model wrote. `plan` counts the calls and estimates tokens and cost before anything is sent.
"""

from concurrent.futures import ThreadPoolExecutor
import contextvars
from functools import lru_cache
import math
from pathlib import Path
import re

from legal_ai.common.io import digest
from legal_ai.indexing.records import unit_path
from legal_ai.ingestion.catalog import fold
from legal_ai.providers.claude_code import ProviderError
from legal_ai.research.proposals import short_title
from legal_ai.retrieval.bm25 import BM25, tokens

VERSION = "rules-check-v2"  # v2: every Point of a chosen Clause is a candidate (v1 showed one)
PROMPT = Path(__file__).resolve().parents[2] / "prompts" / "rules-check-v1.md"
VERDICTS = ("consistent", "conflict", "unclear")
BATCH, CORE_K, OTHER_K, MAX_CLAUSES, MAX_CHARS, MIN_CHARS, PARALLEL = 5, 10, 4, 40, 60_000, 30, 4
CORE = "45-2019-qh14"  # Bộ luật Lao động 2019
# Listed Claude API prices in USD per million (input, output) tokens, cached 2026-11-03; a Claude Code login on a
# subscription is billed differently, so this is an upper estimate. Unknown models get no cost estimate.
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}
# Calibrated on one real call (2026-12-07, Opus 5.5, 5 clauses, experiments/runs/rules-check-smoke-2026-12-07):
# 35.9k characters became 23.1k input tokens (~1.5 per token with Claude Code's own overhead), all written to the
# 1-hour prompt cache, which bills twice the input price; output was 1.6k tokens with thinking.
# shortcut: one calibration call; refit from the ledgers once a few real runs exist.
CHARS_PER_TOKEN, CACHE_WRITE, OUTPUT_PER_CALL, OUTPUT_PER_CLAUSE = 1.5, 2.0, 1000, 150

_START = re.compile(r"^\s*(?:(?:chương|mục|điều)\s+[\divxlc]+\b|\d+(?:\.\d+)*\s*[.)]|[a-zđ]\)|[-–•+*]\s)", re.IGNORECASE)
_HEADING = re.compile(r"^\s*(?:chương|mục|điều)\s+[\divxlc]+\b", re.IGNORECASE)


def split(text):
    """Clauses of the house rules: [{"index", "heading", "text"}]. A line opening with Chương/Mục/Điều, a number or
    a list mark starts a new block; a one-line Chương/Mục/Điều block is a heading for the clauses under it."""
    if len(text) > MAX_CHARS:
        raise ValueError(f"Nội quy dài quá {MAX_CHARS:,} ký tự; hãy kiểm tra từng phần".replace(",", "."))
    blocks, current = [], []
    for line in text.splitlines():
        if not line.strip() or (_START.match(line) and current):
            if current:
                blocks.append(current)
            current = [line.strip()] if line.strip() else []
        else:
            current.append(line.strip())
    if current:
        blocks.append(current)
    clauses, heading = [], ""
    for block in blocks:
        if len(block) == 1 and not any(c.islower() for c in block[0]):
            continue  # an all-capitals title line
        if _HEADING.match(block[0]) and len(block[0]) <= 160 and not block[0].rstrip().endswith((".", ";", ":")):
            heading, block = block[0], block[1:]  # "Điều 2. Nghỉ hằng năm" heads the lines under it
        joined = " ".join(block)
        if len(joined) >= MIN_CHARS:
            clauses.append({"index": len(clauses) + 1, "heading": heading, "text": joined})
    if not clauses:
        raise ValueError("Không tách được điều khoản nào; hãy dán nội quy có mỗi điều, khoản trên một dòng")
    if len(clauses) > MAX_CLAUSES:
        raise ValueError(f"Nội quy có {len(clauses)} điều khoản, tối đa {MAX_CLAUSES} mỗi lần; hãy kiểm tra từng phần")
    return clauses


@lru_cache(maxsize=4)
def _index(lookup, as_of):
    """(refs, BM25, groups) over the leaf units of `lookup` (a StatuteLookup) in force on `as_of`, built once per date;
    `groups` maps a key to its refs in document order."""
    parents = {u["parent_id"] for u in lookup.units}
    refs = []
    for unit in lookup.units:
        if unit["unit_id"] in parents or lookup.validity.status(unit["unit_id"], as_of) != "in_force":
            continue
        path, chain = unit_path(unit, lookup.by_id)
        # The Article heading and every Clause lead above the leaf: a Point often only makes sense with its lead sentence.
        lead = [u["text"].strip().split("\n")[0] if u["unit_type"] == "article" else u["text"].strip()
                for u in chain if u["unit_type"] in ("article", "clause", "point")]
        document = lookup.documents[unit["document_id"]]
        # Points of one Clause share a key, so one Clause does not fill every slot.
        key = unit["parent_id"] if unit["unit_type"] == "point" else unit["unit_id"]
        refs.append({"unit_id": unit["unit_id"], "document_id": unit["document_id"], "key": key, "document": short_title(document.get("title") or unit["document_id"]),
                     "path": path, "text": "\n".join(lead + [unit["text"].strip()]), "lead": "\n".join(lead)})
    groups = {}
    for i, ref in enumerate(refs):
        groups.setdefault(ref["key"], []).append(i)
    return refs, BM25([tokens(fold(r["path"] + " " + r["text"])) for r in refs]), groups


def candidates(lookup, clause, as_of):
    refs, index, groups = _index(lookup, str(as_of))
    picked, keys, left = [], set(), {True: CORE_K, False: OTHER_K}
    for i, _ in index.rank(tokens(fold(clause["heading"] + " " + clause["text"]))):
        ref, core = refs[i], refs[i]["document_id"] == CORE
        if ref["key"] in keys or not left[core]:
            continue
        keys.add(ref["key"])
        left[core] -= 1
        # A Clause counts once, but all its Points are shown: the best-ranked one is often a sibling of the one that
        # holds the rule (Điều 115.1.b "con kết hôn" outranked 115.1.a "kết hôn: nghỉ 03 ngày").
        picked.extend({k: v for k, v in refs[j].items() if k != "key"} for j in groups[ref["key"]])
        if not any(left.values()):
            break
    return picked


def _listed(cands):
    """Candidates as the model reads them: the Article heading and Clause lead once, then each Point of that Clause."""
    lines, lead = [], None
    for c in cands:
        if c["lead"] and c["lead"] == lead:
            lines.append(f"[{c['unit_id']}] {c['text'][len(c['lead']):].strip()}")
        else:
            lines.append(f"\n[{c['unit_id']}] {c['path']}, {c['document']}\n{c['text']}")
        lead = c["lead"]
    return "\n".join(lines).strip()


def _batches(clauses):
    return [clauses[i:i + BATCH] for i in range(0, len(clauses), BATCH)]


def _request(batch, found):
    parts = []
    for clause in batch:
        cands = _listed(found[clause["index"]])
        context = f" (thuộc: {clause['heading']})" if clause["heading"] else ""
        parts.append(f"Điều khoản nội quy [{clause['index']}]{context}:\n{clause['text']}\n\n"
                     f"Quy định ứng viên cho [{clause['index']}]:\n\n{cands or '(không có ứng viên nào khớp từ khóa)'}")
    return "\n\n-----\n\n".join(parts)


def schema(batch, found):
    ids = sorted({c["unit_id"] for clause in batch for c in found[clause["index"]]})
    units = {"type": "array", "items": {"type": "string", "enum": ids}, "uniqueItems": True} if ids else {"type": "array", "maxItems": 0}
    return {"type": "object", "additionalProperties": False, "required": ["findings"],
            "properties": {"findings": {"type": "array", "minItems": len(batch), "maxItems": len(batch), "items": {
                "type": "object", "additionalProperties": False, "required": ["clause", "verdict", "unit_ids", "explanation"],
                "properties": {"clause": {"type": "integer", "enum": [c["index"] for c in batch]},
                               "verdict": {"type": "string", "enum": list(VERDICTS)}, "unit_ids": units,
                               "explanation": {"type": "string", "maxLength": 800}}}}}}


def _prepare(lookup, text, as_of):
    clauses = split(text)
    found = {c["index"]: candidates(lookup, c, as_of) for c in clauses}
    system = PROMPT.read_text(encoding="utf-8")
    return clauses, found, system, [(batch, _request(batch, found)) for batch in _batches(clauses)]


def plan(lookup, text, as_of, model=None):
    """What a check would send, before anything is sent: clauses, calls, estimated tokens and listed-price cost."""
    clauses, _, system, requests = _prepare(lookup, text, as_of)
    input_tokens = math.ceil(sum(len(system) + len(request) for _, request in requests) / CHARS_PER_TOKEN)
    output_tokens = OUTPUT_PER_CALL * len(requests) + OUTPUT_PER_CLAUSE * len(clauses)
    price = PRICES.get(model)
    cost = round((input_tokens * price[0] * CACHE_WRITE + output_tokens * price[1]) / 1e6, 4) if price else None
    return {"version": VERSION, "as_of": str(as_of), "clauses": len(clauses), "calls": len(requests), "model": model,
            "input_tokens": input_tokens, "output_tokens": output_tokens, "cost_usd": cost,
            "price_per_million": {"input": price[0], "output": price[1]} if price else None}


def _verdicts(batch, output, found):
    """One finding per clause of the batch from the model output, cited IDs checked against that clause's candidates."""
    by_clause = {}
    for finding in output.get("findings", []):
        index = finding.get("clause")
        if index in found and index not in by_clause and any(c["index"] == index for c in batch):
            by_clause[index] = finding
    results = {}
    for clause in batch:
        finding, flags = by_clause.get(clause["index"]), []
        if finding is None:
            results[clause["index"]] = {"verdict": "unclear", "explanation": "", "unit_ids": [], "flags": ["no_answer"]}
            continue
        allowed = {c["unit_id"] for c in found[clause["index"]]}
        cited = [u for u in dict.fromkeys(finding.get("unit_ids", [])) if u in allowed]
        verdict = finding.get("verdict") if finding.get("verdict") in VERDICTS else "unclear"
        if len(cited) < len(finding.get("unit_ids", [])):
            flags.append("citation_outside_clause")
        if verdict != "unclear" and not cited:
            verdict, flags = "unclear", flags + ["no_citation"]
        results[clause["index"]] = {"verdict": verdict, "explanation": str(finding.get("explanation", "")).strip(), "unit_ids": cited, "flags": flags}
    return results


def check(provider, lookup, text, as_of):
    """Run the check: one structured call per batch (up to PARALLEL at once). A failed call marks its clauses with the
    error code and the others still finish; nothing is retried. Returns the clauses with verdicts and cited units."""
    clauses, found, system, requests = _prepare(lookup, text, as_of)
    meta = {"prompt_file": PROMPT.name, "prompt_sha256": digest(system)}

    def call(item):
        batch, request = item
        try:
            answer = provider.structured(system, request, schema(batch, found), purpose=VERSION)
        except ProviderError as exc:
            return batch, None, exc.code
        return batch, answer, None

    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        # Each call runs in a copy of the caller's context, so the call log still names who asked.
        outcomes = [f.result() for f in [pool.submit(contextvars.copy_context().run, call, item) for item in requests]]
    results, errors, cost, served = [], [], 0.0, set()
    for batch, answer, code in outcomes:
        if code:
            errors.append({"code": code, "clauses": [c["index"] for c in batch]})
            verdicts = {c["index"]: {"verdict": "error", "explanation": "", "unit_ids": [], "flags": [code]} for c in batch}
        else:
            verdicts = _verdicts(batch, answer["output"], found)
            cost += answer.get("cost_usd") or 0
            served.add(answer.get("model"))
        for clause in batch:
            verdict = verdicts[clause["index"]]
            refs = {c["unit_id"]: {k: v for k, v in c.items() if k != "lead"} for c in found[clause["index"]]}
            results.append(clause | {k: v for k, v in verdict.items() if k != "unit_ids"}
                           | {"citations": [refs[u] for u in verdict["unit_ids"]], "candidates": len(refs)})
    counts = {v: sum(1 for r in results if r["verdict"] == v) for v in (*VERDICTS, "error")}
    return {"version": VERSION, "as_of": str(as_of), "model": getattr(provider, "model", None), "effort": getattr(provider, "effort", None),
            "served_by": sorted(m for m in served if m), "calls": len(requests), "cost_usd": round(cost, 4), "counts": counts,
            "errors": errors, "clauses": results, **meta}
