#!/usr/bin/env python3
"""Error analysis of the main run T19 (held-out, generation 1) in the frame of thesis section 4.7: every question where
one condition scored higher on judge correctness than another. Each lower-scoring (question, condition) is compared
with a reference: of the conditions that reached the top score, the one with the LOWEST full-leaf recall at 3,000
tokens (the least evidence that was still enough). The first matching rule names its category:

  refusal      wrong refusal: insufficient_evidence on an answerable question, or an answer where a refusal was due
  stale        validity set: a unit no longer in force is in the context while the reference context has none
  retrieval    a gold unit the reference's context holds is absent from this context (the context the generator read;
               a gold unit counts as present when a context block holds it, one of its parts or a unit containing it)
  context      the same gold units are present but full-leaf recall at 3,000 tokens is lower: a unit is there, cut short
  generation   neither: the evidence was there and the answer still lost points

"Coverage gap" and "extraction error" of the 4.7 frame cannot occur in the main design (DK3/DK4 records keep the
DK2 verbatim text; norms only add retrieval keys), so they are reported as not applicable. A failure whose gap
closes in generation 2 (the condition scores at least the reference there) is flagged as generation noise.
Writes errors.json, errors.csv (one row per failure, for review) and errors.md into the generation-1 folder.
Run from anywhere with the project venv: python experiments/main-run-2026-12-05/errors.py"""
import csv
import json
import os
import runpy
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
G1, G2 = "experiments/runs/answers-main-2026-12-05", "experiments/runs/answers-main-rep2-2026-12-05"
CATEGORIES = ["retrieval", "context", "generation", "refusal", "stale"]
CATEGORY_VI = {"retrieval": "Truy xuất trượt", "context": "Thiếu ngữ cảnh", "generation": "Sinh sai", "refusal": "Từ chối sai",
               "stale": "Ngữ cảnh lỗi thời (bộ hiệu lực)"}
TOKENS = "3000"


def analysis(folder):
    os.environ["ANSWERS_OUT"] = folder
    return runpy.run_path(str(Path(__file__).with_name("analyze.py")), run_name="errors")


def jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def full(recall):
    return 1.0 if recall is None else recall  # no gold unit (a question to refuse): nothing to retrieve


def classify(worse, ref):
    """Category of a lower-scoring condition against its reference; both are dicts of status, expected, recall, partial, stale."""
    if (worse["status"] == "insufficient_evidence") != (worse["expected"] == "refuse"):
        return "refusal"
    if worse["stale"] and not ref["stale"]:
        return "stale"
    if ref["present"] - worse["present"]:
        return "retrieval"
    if worse["recall"] < ref["recall"] - 1e-9:
        return "context"
    return "generation"


def present(gold, context):
    """Gold units the generator's context holds: the unit itself, one of its parts, or a unit containing it."""
    units = {u for block in context for u in block["unit_ids"]}
    return {g for g in gold if any(u == g or u.startswith(g + "/") or g.startswith(u + "/") for u in units)}


def failures(a, b, s):
    """[(question, worse condition, reference condition, category, noise flag, facts)] for one set."""
    DKS = a["DKS"]
    first, second = a["load"](s, "judge.correctness"), b["load"](s, "judge.correctness")
    stale = a["load"](s, "retrieval.stale_context_at_tokens@3000") if s == "validity" else None
    keep = a["held_out"](s)
    facts = {}
    for dk in DKS:
        predictions = {p["question_id"]: p for p in jsonl(ROOT / "experiments/runs/main-2026-12-05" / f"{s}-{dk.lower()}" / "predictions.jsonl")}
        answers = {x["question_id"]: x for x in jsonl(ROOT / G1 / f"answers-{s}-{dk.lower()}" / "answers.jsonl")}
        for q in keep:
            p, coverage = predictions[q], predictions[q]["evidence_coverage"]
            facts[q, dk] = {"score": first[dk]["values"].get(q), "score2": second[dk]["values"].get(q), "status": answers[q]["status"],
                            "expected": p["expected_status"], "recall": full(coverage["leaf_recall_tau1.0"][TOKENS]),
                            "partial": full(coverage["leaf_recall_tau0.5"][TOKENS]), "stale": bool(stale and stale[dk]["values"].get(q)),
                            "gold": p["gold_unit_ids"], "present": present(p["gold_unit_ids"], answers[q]["context"])}
    out = []
    for q in sorted(keep):
        scores = {dk: facts[q, dk]["score"] for dk in DKS if facts[q, dk]["score"] is not None}
        if len(scores) < 2 or max(scores.values()) == min(scores.values()):
            continue
        top = max(scores.values())
        ref = min((dk for dk in scores if scores[dk] == top), key=lambda dk: (facts[q, dk]["recall"], DKS.index(dk)))
        for dk in DKS:
            if dk in scores and scores[dk] < top:
                worse = facts[q, dk]
                noise = worse["score2"] is not None and facts[q, ref]["score2"] is not None and worse["score2"] >= facts[q, ref]["score2"]
                out.append((q, dk, ref, classify(worse, facts[q, ref]), noise, worse, facts[q, ref]))
    return out


def notes(folder, s, a):
    """(question, condition) -> the judge's note, for the plain-judged sets (the outcome judge writes none)."""
    batch = a["BATCH"].get(s)
    if not batch:
        return {}
    key = json.loads((ROOT / folder / f"key-plain-{batch}.json").read_text(encoding="utf-8"))["items"]
    with open(ROOT / folder / f"judge-plain-{batch}.csv", encoding="utf-8-sig", newline="") as h:
        rows = [r for r in csv.DictReader(h) if r["row"] == "answer" and r["item_id"] in key]
    return {(key[r["item_id"]]["question_id"], key[r["item_id"]]["condition"]): r["note"] for r in rows}


def main():
    os.chdir(ROOT)
    a, b = analysis(G1), analysis(G2)
    DKS, SETS = a["DKS"], a["SETS"]
    texts = {q["question_id"]: q["question"] for s in SETS for q in a["questions"](s)}
    rows, counts, noise_counts, discordant = [], {}, {}, {}
    for s in SETS:
        found = failures(a, b, s)
        judged = notes(G1, s, a)
        discordant[s] = len({q for q, *_ in found})
        for q, dk, ref, category, noise, worse, best in found:
            counts.setdefault(s, Counter())[category, dk] += 1
            noise_counts.setdefault(s, Counter())[category, dk] += noise
            rows.append({"set": s, "question_id": q, "question": texts[q], "condition": dk, "reference": ref, "category": category,
                         "category_vi": CATEGORY_VI[category], "generation_noise": noise, "score": worse["score"], "reference_score": best["score"],
                         "score_gen2": worse["score2"], "reference_score_gen2": best["score2"], "status": worse["status"], "expected": worse["expected"],
                         "recall": round(worse["recall"], 3), "reference_recall": round(best["recall"], 3), "partial_recall": round(worse["partial"], 3),
                         "stale": worse["stale"], "gold_units": " ".join(worse["gold"]),
                         "missing_units": " ".join(sorted(best["present"] - worse["present"])), "judge_note": judged.get((q, dk), "")})
    total = sum(counts.values(), Counter())
    total_noise = sum(noise_counts.values(), Counter())
    (ROOT / G1 / "errors.json").write_text(json.dumps({"rule": __doc__.split("\n\n")[0], "discordant_questions": discordant, "failures": rows},
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
    with open(ROOT / G1 / "errors.csv", "w", encoding="utf-8-sig", newline="") as h:
        writer = csv.DictWriter(h, fieldnames=list(rows[0]) + ["reviewer_category", "reviewer_note"])
        writer.writeheader()
        writer.writerows(rows)

    def table(c, n):
        lines = ["| Nhóm lỗi | " + " | ".join(DKS) + " | Tổng | Trong đó đảo ở lần sinh 2 |", "|---|" + "---|" * (len(DKS) + 2)]
        for cat in CATEGORIES:
            per = [c[cat, dk] for dk in DKS]
            if sum(per):
                lines.append(f"| {CATEGORY_VI[cat]} | " + " | ".join(map(str, per)) + f" | {sum(per)} | {sum(n[cat, dk] for dk in DKS)} |")
        lines.append("| Thiếu bao phủ, Trích xuất sai | không áp dụng ở thiết kế chính | | | | | |")
        return lines

    md = ["# Phân tích lỗi lượt chính T19 (held-out, lần sinh 1)", "",
          "Bản sinh từ `experiments/main-run-2026-12-05/errors.py`; danh sách từng lỗi để duyệt ở `errors.csv` cùng thư mục.", "",
          f"Câu có điều kiện chấm khác nhau: " + ", ".join(f"{a['SET_VI'][s]} {discordant[s]}" for s in SETS) + ".", "",
          "## Tất cả các bộ", "", *table(total, total_noise), ""]
    for s in SETS:
        if counts.get(s):
            md += [f"## {a['SET_VI'][s]}", "", *table(counts[s], noise_counts[s]), ""]
    md += ["## Ví dụ mỗi nhóm", ""]
    for cat in CATEGORIES:
        example = next((r for r in rows if r["category"] == cat and not r["generation_noise"] and r["set"] != "lookup"), None) or \
            next((r for r in rows if r["category"] == cat), None)
        if example:
            md += [f"### {CATEGORY_VI[cat]}: {a['SET_VI'][example['set']]}, {example['condition'].replace('DK', 'ĐK')} so với {example['reference'].replace('DK', 'ĐK')}", "",
                   f"- Câu hỏi: {example['question']}",
                   f"- Điểm: {example['score']} so với {example['reference_score']} (lần sinh 2: {example['score_gen2']} so với {example['reference_score_gen2']}).",
                   f"- Recall đủ điều luật: {example['recall']} so với {example['reference_recall']}; trạng thái câu trả lời: {example['status']}.",
                   f"- Đơn vị gold: `{example['gold_units']}`."] + ([f"- Nhận xét của giám khảo: {example['judge_note']}"] if example["judge_note"] else []) + [""]
    (ROOT / G1 / "errors.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:12 + len(CATEGORIES)]))


if __name__ == "__main__":
    main()
