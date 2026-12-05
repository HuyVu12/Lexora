"""Applies the embedding selection rule declared 25/11/2026 (docs/decisions.md) to finished runs.

Metric: mean leaf-complete evidence recall (`leaf_recall_tau1.0`) at 3,000 tokens over the 90 dev questions of the three
hard sets, per condition DK1-DK4. Candidates are compared with BAAI/bge-m3 run in the same experiment and mode. Rule
(hybrid mode decides): switch from BGE-M3 only to the candidate with the largest mean delta over the four conditions,
provided that mean delta is at least +0.01 and no condition drops by more than 0.01; otherwise keep BGE-M3. The dense
(embedding-only) numbers are reported as secondary.

Standard library only. Usage:
    python scripts/remote/compare_embed.py --runs experiments/runs/embed-2026-11-25 --output <file.json> [--summary]
`--runs` holds <model>/<mode>/<set>-dk<n> run folders.
"""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_rerank import CONDITIONS, MAX_DROP, MIN_MEAN_DELTA, SETS, per_question  # noqa: E402

BASE = "bge-m3"
CANDIDATES = ("qwen3-embedding-0.6b", "vietnamese-embedding-v2")
MODES = ("hybrid", "dense")


def condition_values(runs, model, mode, condition):
    """({set/question: value}, {set: mean}) of one model, mode and condition."""
    values, by_set = {}, {}
    for name in SETS:
        rows = per_question(runs / model / mode / f"{name}-{condition}")
        by_set[name] = sum(rows.values()) / len(rows) if rows else None
        values.update({f"{name}/{qid}": v for qid, v in rows.items()})
    return values, by_set


def compare(runs):
    runs = Path(runs)
    result = {"metric": "leaf_recall_tau1.0 at 3000 tokens", "rule": {"min_mean_delta": MIN_MEAN_DELTA, "max_condition_drop": MAX_DROP},
              "base": BASE, "modes": {}}
    for mode in MODES:
        table = {}
        for model in (BASE, *CANDIDATES):
            table[model] = {}
            for condition in CONDITIONS:
                values, by_set = condition_values(runs, model, mode, condition)
                table[model][condition] = {"questions": len(values), "mean": sum(values.values()) / len(values) if values else None,
                                           "by_set": by_set, "values": values}
        deltas = {}
        for model in CANDIDATES:
            per = {}
            for condition in CONDITIONS:
                base, cand = table[BASE][condition]["values"], table[model][condition]["values"]
                common = sorted(set(base) & set(cand))
                per[condition] = sum(cand[q] - base[q] for q in common) / len(common) if common else None
            mean = sum(per.values()) / len(per)
            deltas[model] = {"by_condition": per, "mean_delta": mean, "worst_condition_delta": min(per.values()),
                             "qualifies": mean >= MIN_MEAN_DELTA and min(per.values()) >= -MAX_DROP}
        for model in table:
            for condition in CONDITIONS:
                table[model][condition].pop("values")
        result["modes"][mode] = {"means": table, "deltas": deltas}
    hybrid = result["modes"]["hybrid"]["deltas"]
    winners = sorted((m for m in CANDIDATES if hybrid[m]["qualifies"]), key=lambda m: -hybrid[m]["mean_delta"])
    result["decision"] = {"embedding": winners[0] if winners else BASE,
                          "reason": "largest hybrid mean delta among candidates meeting the rule" if winners
                          else "no candidate met the rule; keep BGE-M3"}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary", action="store_true", help="print one SUMMARY line")
    args = parser.parse_args(argv)
    result = compare(args.runs)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.summary:
        short = {mode: {"means": {m: {c: round(v[c]["mean"], 4) for c in CONDITIONS} for m, v in data["means"].items()},
                        "deltas": {m: {"mean": round(d["mean_delta"], 4), "worst": round(d["worst_condition_delta"], 4),
                                       "qualifies": d["qualifies"]} for m, d in data["deltas"].items()}}
                 for mode, data in result["modes"].items()}
        print("SUMMARY " + json.dumps({"decision": result["decision"], **short}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
