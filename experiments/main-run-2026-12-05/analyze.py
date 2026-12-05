#!/usr/bin/env python3
"""Analysis of the main run T19 on the HELD-OUT split: per set and pooled tables plus family-clustered paired bootstrap
(10,000 rounds, Holm over DK1:DK2, DK2:DK3, DK3:DK4, DK1:DK4) for answer metrics (answer runs hold only held-out
questions) and retrieval metrics (retrieval runs hold every question; values are filtered to held-out IDs).
The two frozen scopes are never pooled: lookup (scope v1) and the four v3 sets are reported separately.
Writes experiments/runs/answers-main-2026-12-05/results.{json,md}. Run from anywhere with the project venv."""
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, "src")
from legal_ai.evaluation import stats  # noqa: E402

O = Path(os.environ.get("ANSWERS_OUT", "experiments/runs/answers-main-2026-12-05"))
R = Path("experiments/runs/main-2026-12-05")
Q = Path("experiments/main-run-2026-12-05/questions")
SETS = ["cases", "conflict", "complex", "validity", "lookup"]
KIND = {"cases": "judge", "conflict": "judge", "complex": "grades", "validity": "grades", "lookup": "grades"}
BATCH = {"complex": "hard", "validity": "validity", "lookup": "lookup"}
DKS = ["DK1", "DK2", "DK3", "DK4"]
ROUNDS = 10_000
SET_VI = {"cases": "Bộ tình huống", "conflict": "Bộ xung đột", "complex": "Bộ phức tạp", "validity": "Bộ hiệu lực", "lookup": "Bộ tra cứu (scope v1)",
          "pooled_hard": "Gộp ba bộ khó (scope v3)", "pooled_outcome_sets": "Gộp bộ xung đột và bộ tình huống"}
SCOPES = {s: [s] for s in SETS} | {"pooled_hard": ["cases", "conflict", "complex"], "pooled_outcome_sets": ["conflict", "cases"]}
ANSWER_METRICS = ["judge.correctness", "judge.strict_success", "answer.citation_gold_char_precision", "answer.single_leaf_citation_rate",
                  "answer.cited_tokens_per_statement"]
OUTCOME_ONLY = ["judge.outcome", "judge.issues"]
RETRIEVAL_METRICS = ["retrieval.leaf_recall_tau1.0_at_tokens@3000"]
VALIDITY_ONLY = ["retrieval.stale_context_at_tokens@3000"]
LABEL = {"judge.correctness": "Độ đúng (judge, 0-1)", "judge.strict_success": "Đúng hoàn toàn (judge)",
         "answer.citation_gold_char_precision": "Độ chính xác trích dẫn theo ký tự", "answer.single_leaf_citation_rate": "Tỉ lệ trích dẫn một đơn vị lá",
         "answer.cited_tokens_per_statement": "Tải kiểm chứng (token trích/câu khẳng định)", "judge.outcome": "Khớp kết luận",
         "judge.issues": "Giải quyết vấn đề pháp lý", "retrieval.leaf_recall_tau1.0_at_tokens@3000": "Recall đủ điều luật @3.000 token",
         "retrieval.stale_context_at_tokens@3000": "Tỉ lệ ngữ cảnh có đơn vị lỗi thời @3.000 token (thấp là tốt)"}


def questions(s):
    return json.loads((Q / f"{s}.json").read_text(encoding="utf-8"))["questions"]


def held_out(s):
    return {q["question_id"] for q in questions(s) if q["split"] == "held_out"}


def load(s, metric):
    source, name = metric.split(".", 1)
    answers = {dk: str(O / f"answers-{s}-{dk.lower()}") for dk in DKS}
    if source == "retrieval":
        r = stats.load_values(metric, {dk: str(R / f"{s}-{dk.lower()}") for dk in DKS})
        keep = held_out(s)
        for v in r.values():
            v["values"] = {q: x for q, x in v["values"].items() if q in keep}
            v["unscored"] = [q for q in v["unscored"] if q in keep]
    elif source == "judge" and KIND[s] == "judge":
        r = stats.load_values(metric, answers, sheet=str(O / "sheet-outcome.csv"), key=str(O / "key-outcome.json"), judge=str(O / "judge-outcome"))
    elif source == "judge":
        if name not in ("correctness", "strict_success"):
            return None
        r = stats.load_values(f"grades.{name}", answers, sheet=str(O / f"judge-plain-{BATCH[s]}.csv"), key=str(O / f"key-plain-{BATCH[s]}.json"))
        if name == "correctness":
            for v in r.values():
                v["values"] = {q: (None if x is None else x / 2) for q, x in v["values"].items()}
    else:
        r = stats.load_values(metric, answers, questions=str(Q / f"{s}.json"))
    fam = {q["question_id"]: q.get("family_id") for q in questions(s)}
    return {l: {"values": v["values"], "unscored": v["unscored"], "families": fam} for l, v in r.items()}


def pool(parts):
    out = {}
    for part in parts:
        for l, v in part.items():
            o = out.setdefault(l, {"values": {}, "unscored": [], "families": {}})
            o["values"].update(v["values"])
            o["unscored"] += v["unscored"]
            o["families"].update(v["families"])
    return out


def status_counts(s):
    out = {}
    for dk in DKS:
        latest = {}
        for line in (O / f"answers-{s}-{dk.lower()}" / "answers.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("error") is None or r["question_id"] not in latest:
                    latest[r["question_id"]] = r
        out[dk] = dict(Counter(r["status"] if r.get("error") is None else "error" for r in latest.values()))
    return out


def main():
    judged = lambda s: (O / "judge-outcome" / "judged.jsonl").exists() if KIND[s] == "judge" else (O / f"judge-plain-{BATCH[s]}.csv").exists()  # noqa: E731
    present = [s for s in SETS if judged(s) and all((O / f"answers-{s}-{dk.lower()}" / "answers.jsonl").exists() for dk in DKS)]
    out = {"note": "Main run T19, held-out split of the five sets frozen 05/12/2026 (one annotator per question, Claude-checked). "
                   "Claude Haiku 5.5 answered once per question and condition, Claude Sonnet 5.5 judged. Paired bootstrap 10,000 rounds, "
                   "family-clustered, Holm over DK1:DK2, DK2:DK3, DK3:DK4, DK1:DK4.",
           "sets": present, "held_out": {s: len(held_out(s)) for s in present}, "status_counts": {s: status_counts(s) for s in present},
           "tables": {}, "paired": {}}
    loaded = {}
    for s in present:
        for m in ANSWER_METRICS + OUTCOME_ONLY + RETRIEVAL_METRICS + VALIDITY_ONLY:
            if (m in OUTCOME_ONLY and KIND[s] != "judge") or (m in VALIDITY_ONLY and s != "validity"):
                continue
            r = load(s, m)
            if r is not None:
                loaded[(s, m)] = r
    for scope, members in SCOPES.items():
        if not set(members) <= set(present):
            continue
        for m in ANSWER_METRICS + OUTCOME_ONLY + RETRIEVAL_METRICS + VALIDITY_ONLY:
            parts = [loaded[(s, m)] for s in members if (s, m) in loaded]
            if not parts or len(parts) != len(members):
                continue
            rep = stats.build_report(m, parts[0] if len(parts) == 1 else pool(parts), clustered=True, rounds=ROUNDS)
            out["paired"].setdefault(scope, {})[m] = rep
            out["tables"].setdefault(scope, {})[m] = {l: rep["runs"][l]["mean"] for l in DKS} | {"scored": {l: rep["runs"][l]["scored"] for l in DKS}}
    (O / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    write_md(out)
    print("sets", present)


def f(v, d=3):
    return "-" if v is None else f"{v:.{d}f}"


def write_md(out):
    lines = ["# Lượt chính T19: kết quả trên tập held-out", "",
             "Năm bộ câu hỏi freeze ngày 05/12/2026; mỗi câu một người gán (Kha), Claude soát và sửa 68 câu, chưa có kappa (xem `docs/decisions.md`).",
             "Truy xuất `configs/experiments/main-v3` (scope v3) và `main-v1` (bộ tra cứu, scope v1) với `shared-rrf100-rerank-qwen3.json`.",
             "Claude Haiku 5.5 sinh mỗi câu một lần (answer-v4, 3.000 token), Claude Sonnet 5.5 chấm; bộ xung đột và bộ tình huống chấm bằng `answer-outcome-judge`, ba bộ còn lại bằng `answer-judge` (judge-v1).",
             "Hai scope không gộp với nhau. Kiểm định cặp: bootstrap 10.000 vòng, lấy mẫu theo họ diễn đạt lại, Holm trên bốn cặp chính.",
             "Tập held-out nhỏ (8-46 câu mỗi bộ) nên khoảng tin cậy rộng; held-out của ba bộ khó đã dùng (với nhãn model) để chọn thiết kế trong lượt chạy thử.", ""]
    for scope in SCOPES:
        if scope not in out["tables"]:
            continue
        members = SCOPES[scope]
        n = sum(out["held_out"][s] for s in members)
        lines += [f"## {SET_VI[scope]} ({n} câu held-out)", ""]
        if scope in out["status_counts"]:
            sc = out["status_counts"][scope]
            names = sorted({k for v in sc.values() for k in v})
            lines += ["| Trạng thái câu trả lời | " + " | ".join(DKS) + " |", "|---|" + "---|" * 4]
            lines += [f"| {name} | " + " | ".join(str(sc[dk].get(name, 0)) for dk in DKS) + " |" for name in names] + [""]
        t = out["tables"][scope]
        lines += ["| Chỉ số | " + " | ".join(DKS) + " |", "|---|" + "---|" * 4]
        for m, name in LABEL.items():
            if m in t:
                lines.append(f"| {name} | " + " | ".join(f(t[m][dk], 1 if m == "answer.cited_tokens_per_statement" else 3) for dk in DKS) + " |")
        lines.append("")
        for m in ["judge.correctness", "retrieval.leaf_recall_tau1.0_at_tokens@3000", "answer.citation_gold_char_precision", "judge.outcome",
                  "retrieval.stale_context_at_tokens@3000"]:
            if m in out["paired"][scope]:
                lines += [f"Bootstrap cặp, {LABEL[m][0].lower() + LABEL[m][1:]} (B trừ A):", "", "| Cặp | n | Chênh lệch | CI 95% | p | p Holm |", "|---|---|---|---|---|---|"]
                for c in out["paired"][scope][m]["comparisons"]:
                    ci = "-" if c["ci95"] is None else f"[{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}]"
                    lines.append(f"| {c['pair']} | {c['n']} | {f(c['difference'])} | {ci} | {f(c['p_value'])} | {f(c['p_holm'])} |")
                lines.append("")
    (O / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
