"""Leaf-complete recall (evidence-coverage-v1 leaf_recall_tau1.0, primary since 23/11) at 3,000 tokens per set and
condition, held-out and dev separately, from experiments/runs/main-2026-12-05/<set>-dk*/predictions.jsonl (answerable
questions only). Usage: python summarize_retrieval.py <set>..."""
import json
import sys
from pathlib import Path

O = Path("experiments/runs/main-2026-12-05")


def value(row, budget="3000"):
    return row["evidence_coverage"]["leaf_recall_tau1.0"][budget]


for name in sys.argv[1:]:
    for split in ("held_out", "dev"):
        cells = []
        for dk in range(1, 5):
            rows = [json.loads(x) for x in (O / f"{name}-dk{dk}" / "predictions.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
            vals = [value(r) for r in rows if r["split"] == split and r["expected_status"] == "answer"]
            cells.append(f"DK{dk} {sum(vals) / len(vals):.3f}")
        print(f"{name:9} {split:8} n={len(vals):3}  " + "  ".join(cells))
