#!/usr/bin/env python3
"""Generation noise of the main run T19: generation 1 (answers-main-2026-12-05) against generation 2
(answers-main-rep2-2026-12-05), same held-out questions, retrieval contexts, config and judges. Per scope: the noise
block of stats.build_report (generation 2 minus generation 1 per condition), and the four main pairs (Holm) on the
mean of the two generations, which halves the generation part of the variance.
Writes experiments/runs/answers-main-rep2-2026-12-05/noise.{json,md}."""
import json
import os
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, "src")
from legal_ai.evaluation import stats  # noqa: E402

G1, G2 = "experiments/runs/answers-main-2026-12-05", "experiments/runs/answers-main-rep2-2026-12-05"


def module(folder):
    os.environ["ANSWERS_OUT"] = folder
    return runpy.run_path(str(Path(__file__).with_name("analyze.py")), run_name="noise")


A, B = module(G1), module(G2)
DKS, SCOPES, LABEL = A["DKS"], A["SCOPES"], A["LABEL"]
METRICS = ["judge.correctness", "judge.strict_success", "answer.citation_gold_char_precision"]


def runs(g, members, metric):
    parts = [g["load"](s, metric) for s in members]
    return None if any(p is None for p in parts) else (parts[0] if len(parts) == 1 else g["pool"](parts))


def averaged(first, second):
    out = {}
    for label in first:
        both = {q: (x + second[label]["values"][q]) / 2 for q, x in first[label]["values"].items()
                if x is not None and second[label]["values"].get(q) is not None}
        out[label] = {"values": both, "unscored": [], "families": first[label]["families"]}
    return out


def main():
    out = {"note": "Generation noise of T19 (held-out, Haiku 5.5 twice, Sonnet 5.5 judge).", "scopes": {}}
    lines = ["# Lượt chính T19: nhiễu sinh (lần sinh 1 so với lần sinh 2)", "",
             "Cùng câu hỏi held-out, cùng ngữ cảnh truy xuất, cùng cấu hình và giám khảo; Haiku 5.5 sinh lại lần hai, Sonnet 5.5 chấm lại.",
             "Bảng thứ hai so bốn cặp chính trên trung bình hai lần sinh (bootstrap gom theo họ diễn đạt lại, Holm).", ""]
    for scope, members in SCOPES.items():
        for metric in METRICS:
            first, second = runs(A, members, metric), runs(B, members, metric)
            if first is None or second is None:
                continue
            noise = stats.build_report(metric, first, repeats=second, clustered=True)
            mean2 = stats.build_report(metric, averaged(first, second), clustered=True)
            out["scopes"].setdefault(scope, {})[metric] = {"noise": noise, "mean_of_two": mean2}
            lines += [f"## {A['SET_VI'][scope]}: {LABEL[metric][0].lower() + LABEL[metric][1:]}", "",
                      "| Điều kiện | Lần 1 | Lần 2 | Lần 2 trừ lần 1 [KTC 95%] | Câu đổi điểm | Trung bình hai lần |", "|---|---|---|---|---|---|"]
            blocks = noise["noise"]["generation"]["by_label"]
            for dk in DKS:
                b = blocks[dk]
                ci = b["ci95"]
                diff = f"{b['difference']:+.3f}" + (f" [{ci[0]:+.3f}, {ci[1]:+.3f}]" if ci else "")
                lines.append(f"| {dk} | {b['mean_first']:.3f} | {b['mean_second']:.3f} | {diff} | {b['changed']} | {mean2['runs'][dk]['mean']:.3f} |")
            lines += ["", "| Cặp (trung bình hai lần) | n | Chênh lệch | CI 95% | p Holm |", "|---|---|---|---|---|"]
            for c in mean2["comparisons"]:
                ci = "-" if c["ci95"] is None else f"[{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}]"
                lines.append(f"| {c['pair']} | {c['n']} | {c['difference']:+.3f} | {ci} | {c['p_holm']:.3f} |")
            lines.append("")
    Path(G2, "noise.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(G2, "noise.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(Path(G2, "noise.md").as_posix())


if __name__ == "__main__":
    main()
