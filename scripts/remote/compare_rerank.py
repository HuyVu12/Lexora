"""Applies the rerank selection rule declared 24/11/2026 (docs/decisions.md) to finished runs.

Metric: mean leaf-complete evidence recall (`evidence-coverage-v1`, `leaf_recall_tau1.0`) at 3,000 tokens over the 90 dev
questions of the three hard sets (cases, conflict, complex), per condition DK1-DK4. For each rerank model the delta
against the run without rerank (the baseline runs of main-dryrun-2026-11-23) is computed per condition. Rule: choose the
model with the largest mean delta over the four conditions, provided that mean delta is at least +0.01 and no condition
drops by more than 0.01; if no model qualifies, rerank stays off and the result is reported as negative.

Standard library only. Usage:

    python scripts/remote/compare_rerank.py --runs experiments/runs/rerank-2026-11-24 \
        --baseline experiments/runs/main-dryrun-2026-11-23 --output experiments/runs/rerank-2026-11-24/comparison.json

`--runs` holds one folder per model (`bge`, `qwen3`), each with `<set>-dk<n>` run folders. A run's per-question values
come from `metrics-evidence.json` when it exists (baseline runs made before evidence coverage), else from the
`evidence_coverage` field of its `predictions.jsonl` rows.
"""

import argparse
import json
from pathlib import Path
import sys

SETS = ("cases", "conflict", "complex")
CONDITIONS = ("dk1", "dk2", "dk3", "dk4")
MODELS = ("bge", "qwen3")
METRIC, BUDGET = "leaf_recall_tau1.0", "3000"
MIN_MEAN_DELTA, MAX_DROP = 0.01, 0.01


def per_question(run):
    """{question_id: leaf recall at 3,000 tokens} of one run folder (questions without gold are left out)."""
    run = Path(run)
    evidence = run / "metrics-evidence.json"
    if evidence.exists():
        rows = json.loads(evidence.read_text(encoding="utf-8"))["questions"]
        return {qid: row[METRIC][BUDGET] for qid, row in rows.items() if row and row.get(METRIC)}
    out = {}
    for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        coverage = row.get("evidence_coverage")
        if coverage and coverage.get(METRIC):
            out[row["question_id"]] = coverage[METRIC][BUDGET]
    return out


def mean(values):
    return sum(values) / len(values) if values else None


def compare(runs, baseline):
    runs, baseline = Path(runs), Path(baseline)
    base = {(s, c): per_question(baseline / f"{s}-{c}") for s in SETS for c in CONDITIONS}
    result = {"metric": f"{METRIC} at {BUDGET} tokens", "rule": {"min_mean_delta": MIN_MEAN_DELTA, "max_condition_drop": MAX_DROP},
              "baseline": {c: mean([v for s in SETS for v in base[s, c].values()]) for c in CONDITIONS}, "models": {}}
    for model in MODELS:
        if not (runs / model).exists():
            continue
        new = {(s, c): per_question(runs / model / f"{s}-{c}") for s in SETS for c in CONDITIONS}
        mismatched = sorted(f"{s}-{c}" for (s, c) in new if set(new[s, c]) != set(base[s, c]))
        by_condition, by_set = {}, {}
        for c in CONDITIONS:
            before = [v for s in SETS for v in base[s, c].values()]
            after = [v for s in SETS for v in new[s, c].values()]
            by_condition[c] = {"questions": len(after), "baseline": mean(before), "rerank": mean(after),
                               "delta": mean(after) - mean(before) if before and after else None}
        for s in SETS:
            by_set[s] = {c: {"n": len(new[s, c]), "baseline": mean(list(base[s, c].values())), "rerank": mean(list(new[s, c].values())),
                             "delta": (mean(list(new[s, c].values())) - mean(list(base[s, c].values()))) if new[s, c] and base[s, c] else None}
                         for c in CONDITIONS}
        deltas = [by_condition[c]["delta"] for c in CONDITIONS]
        complete = all(d is not None for d in deltas) and not mismatched
        mean_delta = mean(deltas) if complete else None
        result["models"][model] = {
            "by_condition": by_condition, "by_set": by_set, "mean_delta": mean_delta,
            "worst_condition_delta": min(deltas) if complete else None,
            "question_set_mismatch": mismatched,
            "qualifies": bool(complete and mean_delta >= MIN_MEAN_DELTA - 1e-12 and min(deltas) >= -MAX_DROP - 1e-12)}
    ok = {m: v["mean_delta"] for m, v in result["models"].items() if v["qualifies"]}
    result["decision"] = ({"rerank": max(ok, key=ok.get), "reason": "largest mean delta among the models meeting the rule"} if ok else
                          {"rerank": None, "reason": "no model reaches +0.01 mean delta with no condition below -0.01 (or runs are incomplete): "
                                                     "rerank stays off, a negative result"})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--runs", required=True)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = compare(args.runs, args.baseline)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
