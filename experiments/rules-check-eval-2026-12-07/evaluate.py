"""House-rules check on made-up rules with expected answers (rules-eval-v1).

  python evaluate.py provisions                      # print the expected provisions' text, to check the answers
  python evaluate.py candidates                      # free: is the expected provision among the candidates? (candidates-<version>.json)
  python evaluate.py run --approve-claude [--out run-v2]   # 8 real calls (one per document), kept in run/ (or --out)
  python evaluate.py score [--out run-v2]            # verdict accuracy and citation hits, score.json (or score-<out>.json)

Run from the repository root (or a worktree) with the data paths given by --root; as_of is fixed so results repeat.
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from legal_ai import rules_check
from legal_ai.kb.lookup import StatuteLookup

AS_OF = "2026-12-07"
MODEL, EFFORT = "claude-opus-5-5", "medium"
BUNDLE = "data/normalized/experiment-scope-v3-v48feefc6d53b"
EDGES = "data/kb/amendments-scope-v3-v48feefc6d53b-v2"


def load(root):
    data = json.loads((HERE / "dataset.json").read_text(encoding="utf-8"))
    return data, StatuteLookup(root / BUNDLE, root / EDGES)


def clause_key(unit_id):
    """Match at clause level: a Point counts for its Clause."""
    return unit_id.split("/point-")[0]


def resolve(lookup, provision):
    """'113.1' -> the Labour Code unit ID ending in article-113/clause-1."""
    parts = provision.split(".")
    tail = "/article-" + parts[0] + "".join(f"/{kind}-{p}" for kind, p in zip(("clause", "point"), parts[1:]))
    hits = [u for u in lookup.by_id if u.startswith(rules_check.CORE + "/") and u.endswith(tail)]
    if len(hits) != 1:
        raise SystemExit(f"{provision}: {hits}")
    return hits[0]


def text_of(doc):
    return "\n".join(c["text"] for c in doc["clauses"])


def provisions(root):
    data, lookup = load(root)
    for doc in data["documents"]:
        for c in doc["clauses"]:
            print(f"\n[{doc['id']}] {c['expected']}: {c['text']}")
            for p in c["provisions"]:
                unit = lookup.by_id[resolve(lookup, p)]
                print(f"   {p}: {unit['text'].strip()[:300]}")


def candidates(root):
    data, lookup = load(root)
    rows = []
    for doc in data["documents"]:
        split = rules_check.split(text_of(doc))
        assert len(split) == len(doc["clauses"]), (doc["id"], len(split))
        for c, piece in zip(doc["clauses"], split):
            if not c["provisions"]:
                continue
            found = [r["unit_id"] for r in rules_check.candidates(lookup, piece, AS_OF)]
            want = [resolve(lookup, p) for p in c["provisions"]]
            # The named unit itself (or a part of it) must be shown; a sibling Point of the same Clause is not enough.
            exact = any(f == w or f.startswith(w + "/") for f in found for w in want)
            clause = bool({clause_key(f) for f in found} & {clause_key(w) for w in want})
            rows.append({"document": doc["id"], "clause": piece["index"], "hit": exact, "clause_hit": clause,
                         "expected": want, "candidates": len(found)})
    hits, clause_hits = sum(r["hit"] for r in rows), sum(r["clause_hit"] for r in rows)
    print(f"candidate recall {hits}/{len(rows)} (same clause {clause_hits}/{len(rows)})")
    for r in rows:
        if not r["hit"]:
            print("  missed", r["document"], r["clause"], r["expected"], "same clause shown" if r["clause_hit"] else "")
    (HERE / f"candidates-{rules_check.VERSION.rsplit('-', 1)[1]}.json").write_text(json.dumps({"as_of": AS_OF, "hits": hits, "clause_hits": clause_hits, "total": len(rows),
                                                      "rows": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows


def run(root, approve, name):
    if not approve:
        raise SystemExit("A real run needs --approve-claude (8 calls to " + MODEL + ")")
    from legal_ai.providers.claude_code import ClaudeCodeProvider
    data, lookup = load(root)
    out = HERE / name
    out.mkdir(exist_ok=False)
    plans = [rules_check.plan(lookup, text_of(d), AS_OF, MODEL) for d in data["documents"]]
    calls = sum(p["calls"] for p in plans)
    print("planned", calls, "calls, estimated", round(sum(p["cost_usd"] for p in plans), 4), "USD")
    provider = ClaudeCodeProvider(model=MODEL, effort=EFFORT, max_calls=calls, approved=True)
    for doc in data["documents"]:
        result = rules_check.check(provider, lookup, text_of(doc), AS_OF)
        (out / f"{doc['id']}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(doc["id"], result["counts"], result["cost_usd"], result["errors"])
    (out / "ledger.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in provider.ledger), encoding="utf-8")
    (out / "plan.json").write_text(json.dumps(plans, ensure_ascii=False, indent=2), encoding="utf-8")


def score(root, name):
    data, lookup = load(root)
    # Recall is the measurement for the version the run used (run/ is rules-check-v1), not necessarily today's code.
    version = json.loads((HERE / name / "plan.json").read_text(encoding="utf-8"))[0]["version"]
    recall = json.loads((HERE / f"candidates-{version.rsplit('-', 1)[1]}.json").read_text(encoding="utf-8"))
    rows, cost = [], 0.0
    for doc in data["documents"]:
        result = json.loads((HERE / name / f"{doc['id']}.json").read_text(encoding="utf-8"))
        cost += result["cost_usd"] or 0
        for c, got in zip(doc["clauses"], result["clauses"]):
            ok = got["verdict"] in ({"consistent", "unclear"} if c["expected"] == "neutral" else {c["expected"]})
            want = {clause_key(resolve(lookup, p)) for p in c["provisions"]}
            cited = {clause_key(x["unit_id"]) for x in got["citations"]}
            rows.append({"document": doc["id"], "clause": got["index"], "expected": c["expected"], "verdict": got["verdict"],
                         "correct": ok, "cites_expected": bool(want & cited) if want and got["verdict"] != "unclear" else None,
                         "flags": got["flags"], "text": c["text"]})
    def count(pred):
        return sum(1 for r in rows if pred(r))
    by = {}
    for kind in ("conflict", "consistent", "neutral"):
        part = [r for r in rows if r["expected"] == kind]
        by[kind] = {"n": len(part), "correct": sum(r["correct"] for r in part),
                    "unclear": sum(r["verdict"] == "unclear" for r in part)}
    scored = [r for r in rows if r["cites_expected"] is not None]
    summary = {"version": "rules-eval-v1", "check_version": version, "model": MODEL, "effort": EFFORT, "as_of": AS_OF, "clauses": len(rows),
               "correct": count(lambda r: r["correct"]), "by_expected": by,
               "missed_conflicts": count(lambda r: r["expected"] == "conflict" and r["verdict"] == "consistent"),
               "false_conflicts": count(lambda r: r["expected"] != "conflict" and r["verdict"] == "conflict"),
               "cites_expected": sum(r["cites_expected"] for r in scored), "cites_scored": len(scored),
               "candidate_recall": [recall["hits"], recall["total"]], "cost_usd": round(cost, 4), "rows": rows}
    (HERE / ("score.json" if name == "run" else f"score-{name}.json")).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, ensure_ascii=False, indent=1))
    for r in rows:
        if not r["correct"] or r["cites_expected"] is False:
            print("  ", r["document"], r["clause"], r["expected"], "->", r["verdict"], "cites_expected", r["cites_expected"], r["flags"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["provisions", "candidates", "run", "score"])
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="folder holding data/ (the main checkout)")
    parser.add_argument("--approve-claude", action="store_true")
    parser.add_argument("--out", default="run", help="run folder under this directory")
    args = parser.parse_args()
    root = args.root.resolve()
    {"provisions": lambda: provisions(root), "candidates": lambda: candidates(root),
     "run": lambda: run(root, args.approve_claude, args.out), "score": lambda: score(root, args.out)}[args.step]()
