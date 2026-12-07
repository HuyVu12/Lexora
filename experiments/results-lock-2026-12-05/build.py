#!/usr/bin/env python3
"""Final RQ1-RQ3 tables for chapter 4, laid out like its sections 4.3-4.7, from the frozen artifacts only (no model call).
RQ1 scores the final gold (g5c82c09634e2) offline; RQ2 reads the planted-error runs; RQ3 reads the T19 results, the
generation noise, the human-judge agreement and the error analysis. Writes docs/results/ket-qua-rq-2026-12-05.md.
Run from anywhere with the project venv: python experiments/results-lock-2026-12-05/build.py"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, "src")
from legal_ai.common.io import read_jsonl  # noqa: E402
from legal_ai.evaluation import extraction_gold as gold  # noqa: E402

RUNS = Path("experiments/runs")
GOLD = Path("experiments/gold-adjudication-2026-12-05/gold-final-g5c82c09634e2-server.jsonl")
BUNDLE_V1 = Path("data/normalized/experiment-scope-v1-veaeaad4a6edc")
BUNDLE_V3 = Path("data/normalized/experiment-scope-v3-v48feefc6d53b")
T19, NOISE = RUNS / "answers-main-2026-12-05", RUNS / "answers-main-rep2-2026-12-05"
HUMAN = Path("experiments/main-run-2026-12-05/human-grading/agreement-huyvu.json")
OUT = Path("docs/results/ket-qua-rq-2026-12-05.md")
DKS = ["DK1", "DK2", "DK3", "DK4"]
CORE, QUALIFIERS = ("actor", "action", "object"), ("conditions", "exceptions", "deadlines", "quantities")
# Rows of the chapter's planted-error table: error types grouped as section 4.4.2 lists them.
INJECTION_ROWS = [("Sai đơn vị, sai phiên bản", "Kỹ thuật", ("wrong_unit", "stale_unit_version")),
                  ("Sửa trích dẫn, đổi số", "Kỹ thuật", ("quote_altered", "number_changed")),
                  ("Chủ thể bịa, từ tình thái bịa hoặc đảo, tính quy phạm sai dạng", "Kỹ thuật",
                   ("fabricated_actor", "modality_cue_fabricated", "modality_flipped", "invalid_modality")),
                  ("Hành vi lấy từ câu khác", "Kỹ thuật", ("action_from_other_sentence",)),
                  ("Bỏ phủ định, bỏ điều kiện, bỏ ngoại lệ", "Ngữ nghĩa", ("negation_dropped", "condition_dropped", "exception_dropped"))]
INJECTIONS = [("v3, kho gpt-oss gốc", "inject-scope-v1-gpt-oss-120b"), ("v4 + kế thừa, kho gpt-oss (T19 tra cứu)", "inject-main-v1-gptoss-v4-inherit"),
              ("v4 + kế thừa, kho Sonnet (T19 bộ khó, hiệu lực)", "inject-main-v3-sonnet-v4-inherit")]


def num(v, digits=3):
    return "-" if v is None else f"{v:.{digits}f}".replace(".", ",")


def pct(v):
    return "-" if v is None else f"{v * 100:.1f}%".replace(".", ",")


def prf(parts):
    tp, g, p = (sum(x[k] for x in parts) for k in ("tp", "gold", "predicted"))
    precision, recall = (tp / p if p else 0.0), (tp / g if g else 0.0)
    return precision, recall, (2 * precision * recall / (precision + recall) if precision + recall else 0.0)


def to_v1(claims, v1_units, v3_units):
    """Sonnet extracted scope v3: every gold unit is there with the same text, but the document snapshots differ, so
    sentence offsets (document coordinates) move by the unit's start; claims off the gold units are dropped."""
    v1, v3 = ({u["unit_id"]: u["source_start"] for u in units} for units in (v1_units, v3_units))
    out = []
    for claim in claims:
        if claim["unit_id"] in v1 and claim["unit_id"] in v3:
            shift = v1[claim["unit_id"]] - v3[claim["unit_id"]]
            out.append(claim | {"sentence": {"start": claim["sentence"]["start"] + shift, "end": claim["sentence"]["end"] + shift}})
    return out


def rq1():
    units, rows = read_jsonl(BUNDLE_V1 / "units.jsonl"), read_jsonl(GOLD)
    runs = {"Quy tắc `norm-rules-v2`": gold.score(rows, gold.rule_predictions(units, rows))}
    for label, path, inherited in (("LLM, ĐK3 (gpt-oss, lượt trích xuất gốc)", "kb-scope-v1-gpt-oss-120b/dk3.jsonl", "score"),
                                   ("LLM, ĐK4 (gpt-oss, bộ kiểm chứng v3)", "kb-scope-v1-gpt-oss-120b/dk4.jsonl", "score"),
                                   ("LLM, ĐK3 dùng trong T19 (kế thừa, bỏ ô kế thừa khi chấm)", "kb-inherit-2026-11-23/v1-gptoss-v4-inherit/dk3.jsonl", "ignore"),
                                   ("LLM, ĐK4 dùng trong T19 (v4 + kế thừa, bỏ ô kế thừa khi chấm)", "kb-inherit-2026-11-23/v1-gptoss-v4-inherit/dk4.jsonl", "ignore")):
        runs[label] = gold.score_claims(rows, read_jsonl(RUNS / path), units, inherited)
    models = {name: {dk: gold.score_claims(rows, read_jsonl(RUNS / run / f"{dk}.jsonl"), units, "score") for dk in ("dk3", "dk4")}
              for name, run in (("gpt-oss-120b (chính)", "kb-scope-v1-gpt-oss-120b"), ("gemma4:31b (lặp lại)", "kb-scope-v1-gemma4-31b"),
                                ("Claude Opus 5.5 (đối chứng)", "kb-scope-v1-opus-medium"))}
    v3_units, v1_text = read_jsonl(BUNDLE_V3 / "units.jsonl"), {u["unit_id"]: u["text"] for u in units}
    assert all(u["text"] == v1_text[u["unit_id"]] for u in v3_units if u["unit_id"] in {r["unit_id"] for r in rows}), "gold unit text differs in scope v3"
    models["Claude Sonnet 5.5 (kho scope v3)"] = {dk: gold.score_claims(rows, to_v1(read_jsonl(RUNS / "kb-scope-v3-sonnet" / f"{dk}.jsonl"), units, v3_units), units, "score")
                                                for dk in ("dk3", "dk4")}
    lines = ["## RQ1: Chất lượng trích xuất (mục 4.3)", "",
             f"Gold v1 cuối (`{GOLD.name}`): {len(rows)} câu của 40 Điều, corpus scope v1; chấm offline bằng `extraction_gold`.",
             "Hai dòng đầu của LLM là lượt trích xuất gốc của gpt-oss-120b; hai dòng sau là kho dẫn xuất mà T19 dùng cho bộ tra cứu, chấm theo `gold-inherited-v1` (bỏ các ô điền từ câu dẫn, vì hướng dẫn gold để trống chúng).", "",
             "| Phương pháp | P ô (chặt) | R ô (chặt) | F1 ô (chặt) | F1 ô (lỏng) | F1 quy phạm (chặt) | F1 quy phạm (lỏng) |", "|---|---|---|---|---|---|---|"]
    for label, r in runs.items():
        s, l = r["strict"], r["lenient"]
        lines.append(f"| {label} | {num(s['slots']['precision'])} | {num(s['slots']['recall'])} | {num(s['slots']['f1'])} | {num(l['slots']['f1'])} | "
                     f"{num(s['norms']['f1'])} | {num(l['norms']['f1'])} |")
    lines += ["", "| Nhóm ô (F1 chặt) | " + " | ".join(runs) + " |", "|---|" + "---|" * len(runs)]
    for name, group in (("Chủ thể, hành vi, đối tượng", CORE), ("Điều kiện, ngoại lệ, thời hạn, định lượng", QUALIFIERS)):
        lines.append(f"| {name} | " + " | ".join(num(prf([r['strict']['per_slot'][k] for k in group])[2]) for r in runs.values()) + " |")
    lines += ["", "Tính quy phạm không có F1 riêng: nó là điều kiện để hai quy phạm được ghép ở mức quy phạm.", "",
              "Kiểm lại lựa chọn model (cùng prompt, bộ kiểm chứng v3):", "",
              "| Model | F1 ô ĐK3 (chặt) | F1 ô ĐK4 (chặt) | F1 quy phạm ĐK3 (chặt) | F1 quy phạm ĐK4 (chặt) | F1 quy phạm ĐK4 (lỏng) |", "|---|---|---|---|---|---|"]
    for name, m in models.items():
        lines.append(f"| {name} | {num(m['dk3']['strict']['slots']['f1'])} | {num(m['dk4']['strict']['slots']['f1'])} | {num(m['dk3']['strict']['norms']['f1'])} | "
                     f"{num(m['dk4']['strict']['norms']['f1'])} | {num(m['dk4']['lenient']['norms']['f1'])} |")
    lines += ["", "Kho Sonnet là kho của scope v3 (bộ khó, bộ hiệu lực); 219 đơn vị của gold có cùng văn bản ở hai scope nên claim được chấm sau khi đổi vị trí câu sang scope v1.",
              "F1 quy phạm chặt của Sonnet thấp chủ yếu vì khác quy ước với hướng dẫn gold, không hẳn vì sai nội dung: gold ghi hành vi ngắn và tách đối tượng (\"ghi\"), Sonnet gộp đối tượng vào hành vi (\"ghi mức lương tính theo thời gian...\"); "
              "với điều cấm gold giữ \"Không\" trong hành vi, Sonnet bỏ; gold để tính quy phạm \"unknown\" ở câu Sonnet lấy theo câu dẫn. So khớp lỏng và F1 ô của Sonnet ngang gpt-oss.",
              "Mọi model dùng cùng prompt `norm-llm-v1`, viết trước hướng dẫn gold; sửa prompt theo quy ước của gold là một thiết kế mới, không làm sau khi đã chạy held-out."]
    main = runs["LLM, ĐK4 (gpt-oss, bộ kiểm chứng v3)"]
    lines += ["", f"Trên {main['double_annotated']['sentences']} câu có hai người gán độc lập: F1 quy phạm chặt ĐK4 {num(main['double_annotated']['strict']['norms']['f1'])}, "
              f"F1 ô chặt ĐK4 {num(main['double_annotated']['strict']['slots']['f1'])}.", ""]
    return lines, runs


def rq2(runs):
    reports = {label: json.loads((RUNS / run / "report.json").read_text(encoding="utf-8")) for label, run in INJECTIONS}
    lines = ["## RQ2: Hiệu quả kiểm chứng (mục 4.4)", "",
             "Chèn lỗi có chủ đích `error-injection-v1` (30 lỗi mỗi loại, hạt giống `lexora-inject-v1`) vào quy phạm sạch của ĐK4; cột là bộ kiểm chứng và kho.",
             "Hai cột v4 chạy ngày 05/12/2026 trên đúng cấu hình kho của T19 (`kb-inject --validator kb-validator-v4 --inherit claims-inherit-v1`, offline).", "",
             "| Loại lỗi | Nhóm | Thiết kế để phát hiện | " + " | ".join(label for label, _ in INJECTIONS) + " |", "|---|---|---|" + "---|" * len(INJECTIONS)]
    for name, group, types in INJECTION_ROWS:
        cells = []
        for r in reports.values():
            parts = [r["by_type"][t] for t in types if t in r["by_type"]]
            caught, injected = sum(p["rejected"] for p in parts), sum(p["injected"] for p in parts)
            cells.append(f"{pct(caught / injected)} ({caught}/{injected})")
        lines.append(f"| {name} | {group} | {'Có' if group == 'Kỹ thuật' else 'Không'} | " + " | ".join(cells) + " |")
    lines += ["| Tỉ lệ bắt được trên các loại thiết kế để phát hiện | | | " + " | ".join(pct(r["detection_rate_detectable_types"]) for r in reports.values()) + " |",
              "| Loại nhầm trên quy phạm sạch | | | " + " | ".join(f"{pct(r['false_reject_rate'])} ({r['clean_claims']} quy phạm)" for r in reports.values()) + " |", "",
              "v4 chấp nhận từ tình thái và giá trị mượn từ câu dẫn của đơn vị cha (lý do chọn v4: bớt loại nhầm quy phạm đúng); đổi lại nó để lọt một phần lỗi từ tình thái bịa hoặc bị đảo khi câu dẫn có từ tình thái khác.",
              "Loại nhầm 0% không phải bằng chứng về độ chính xác, vì quy phạm sạch lấy từ chính ĐK4.", "",
              "Lỗi theo gold (kho gpt-oss gốc, quy phạm trong các câu của gold):", "",
              "| Chỉ số | ĐK3 | ĐK4 |", "|---|---|---|"]
    d3, d4 = runs["LLM, ĐK3 (gpt-oss, lượt trích xuất gốc)"], runs["LLM, ĐK4 (gpt-oss, bộ kiểm chứng v3)"]
    lines += [f"| Số quy phạm trong các câu của gold | {d3['strict']['norms']['predicted']} | {d4['strict']['norms']['predicted']} |",
              f"| Không khớp gold, so khớp chặt (1 - P) | {pct(1 - d3['strict']['norms']['precision'])} | {pct(1 - d4['strict']['norms']['precision'])} |",
              f"| Không khớp gold, so khớp lỏng (1 - P) | {pct(1 - d3['lenient']['norms']['precision'])} | {pct(1 - d4['lenient']['norms']['precision'])} |", "",
              "Bảng kiểm tra quy phạm bị loại (104 dòng, bộ `audit_sets` trên máy chủ): chưa có nhãn nào ngày 05/12/2026; ba chỉ số của bảng này chờ hai người gán.", ""]
    return lines


def rq3():
    results = json.loads((T19 / "results.json").read_text(encoding="utf-8"))
    noise = json.loads((NOISE / "noise.json").read_text(encoding="utf-8"))
    human = json.loads(HUMAN.read_text(encoding="utf-8"))
    errors = json.loads((T19 / "errors.json").read_text(encoding="utf-8"))
    tables, paired = results["tables"], results["paired"]

    def row(scope, metric, label):
        values = tables[scope][metric]
        found = [c for c in paired[scope][metric]["comparisons"] if c["family"] == "main" and c["p_holm"] < 0.05]
        sig = "; ".join(f"{c['pair'].replace('DK', 'ĐK').replace(':', ' → ')} {'+' if c['difference'] > 0 else ''}{num(c['difference'], 1 if 'tokens_per' in metric else 3)} (p Holm {'< 0,001' if c['p_holm'] < 0.001 else num(c['p_holm'])})" for c in found)
        return f"| {label} | " + " | ".join(num(values[dk], 1 if 'tokens_per' in metric else 3) for dk in DKS) + f" | {sig or 'không'} |"

    head = ["| Chỉ số | ĐK1 | ĐK2 | ĐK3 | ĐK4 | Khác biệt có ý nghĩa sau Holm |", "|---|---|---|---|---|---|"]
    lines = ["## RQ3: Truy xuất và chất lượng câu trả lời (mục 4.5-4.6)", "",
             "Lượt chính T19 trên tập held-out (" + ", ".join(f"{k} {v}" for k, v in results["held_out"].items()) + " câu); chi tiết ở `docs/results/main-run-2026-12-05.md` và tab Lượt chính T19 của trang Kết quả.", ""]
    for scope, title in (("pooled_hard", "Ba bộ khó gộp (tình huống, xung đột, phức tạp; scope v3)"), ("lookup", "Bộ tra cứu (scope v1)"), ("validity", "Bộ hiệu lực (scope v3)")):
        lines += [f"### {title}", "", *head]
        metrics = [("retrieval.leaf_recall_tau1.0_at_tokens@3000", "Recall đủ điều luật @3.000 token")]
        if scope == "validity":
            metrics.append(("retrieval.stale_context_at_tokens@3000", "Ngữ cảnh có đơn vị lỗi thời (thấp là tốt)"))
        metrics += [("judge.correctness", "Độ đúng (judge, 0-1)"), ("judge.strict_success", "Đúng hoàn toàn (judge)"),
                    ("answer.citation_gold_char_precision", "Độ chính xác trích dẫn theo ký tự"), ("answer.cited_tokens_per_statement", "Tải kiểm chứng (token/câu khẳng định)")]
        lines += [row(scope, m, label) for m, label in metrics] + [""]
    correctness = noise["scopes"]["pooled_hard"]["judge.correctness"]
    lines += ["### Nhiễu và độ tin cậy của giám khảo", "",
              "- Lần sinh thứ hai (Haiku sinh lại, Sonnet chấm lại): độ đúng ba bộ khó gộp lần 1 " + ", ".join(num(correctness["noise"]["noise"]["generation"]["by_label"][dk]["mean_first"]) for dk in DKS)
              + "; lần 2 " + ", ".join(num(correctness["noise"]["noise"]["generation"]["by_label"][dk]["mean_second"]) for dk in DKS) + " (ĐK1-ĐK4); thứ tự ĐK3/ĐK4 đảo giữa hai lần.",
              "- Trên trung bình hai lần sinh, độ đúng không có cặp nào có ý nghĩa; độ chính xác trích dẫn ĐK2 và ĐK4 hơn ĐK1 vẫn có ý nghĩa ở ba bộ khó gộp và bộ tra cứu.",
              f"- Vũ chấm mù {human['correctness']['n']} câu trả lời theo rubric judge-v1: kappa độ đúng với Sonnet {num(human['correctness']['kappa'], 2)}, "
              f"được hỗ trợ {num(human['supported']['kappa'], 2)} trên {human['supported']['n']} phát biểu (Sonnet chặt hơn); trích đúng khớp 98% nhưng kappa 0 vì Vũ chọn có cho mọi phát biểu.",
              "- Chưa có: kappa giữa hai người chấm; nhiễu giám khảo (chấm lại lần hai).", ""]
    cats = ["retrieval", "context", "generation", "refusal", "stale"]
    vi = {"retrieval": "Truy xuất trượt", "context": "Thiếu ngữ cảnh", "generation": "Sinh sai", "refusal": "Từ chối sai", "stale": "Ngữ cảnh lỗi thời"}
    lines += ["## Phân tích lỗi (mục 4.7)", "",
              f"Các câu held-out mà điều kiện chấm khác nhau: {sum(errors['discordant_questions'].values())} câu, {len(errors['failures'])} lần một điều kiện thua điều kiện tốt nhất (`experiments/main-run-2026-12-05/errors.py`, danh sách duyệt `errors.csv`).", "",
              "| Nhóm lỗi | ĐK1 | ĐK2 | ĐK3 | ĐK4 | Tổng | Đảo ở lần sinh 2 |", "|---|---|---|---|---|---|---|"]
    for cat in cats:
        per = [sum(1 for f in errors["failures"] if f["category"] == cat and f["condition"] == dk) for dk in DKS]
        if sum(per):
            flips = sum(1 for f in errors["failures"] if f["category"] == cat and f["generation_noise"])
            lines.append(f"| {vi[cat]} | " + " | ".join(map(str, per)) + f" | {sum(per)} | {flips} |")
    lines += ["| Thiếu bao phủ, Trích xuất sai | không áp dụng: bản ghi ĐK3/ĐK4 giữ nguyên văn của ĐK2 | | | | | |", "",
              "- Lỗi của ĐK1 chủ yếu là thiếu ngữ cảnh: đoạn cố định chứa đơn vị căn cứ nhưng cắt dở.",
              "- Phần lớn \"sinh sai\" đảo chiều ở lần sinh 2, tức là nhiễu sinh, không phải khác biệt của điều kiện.",
              "- Lỗi có hệ thống rõ nhất: một câu của bộ hiệu lực (phạt trả lương thử việc 80%), ĐK3 và ĐK4 không lấy được Điều 7 khoản 1 Nghị định 283/2026 (tổ chức bị phạt gấp đôi) nên nêu mức của cá nhân, ở cả hai lần sinh; ĐK1 lấy được và trả lời đúng.", ""]
    return lines


def main():
    lines1, runs = rq1()
    md = ["# Kết quả RQ1-RQ3 để khóa (05/12/2026)", "",
          "Bản sinh từ `experiments/results-lock-2026-12-05/build.py`, chỉ đọc các tệp đã đóng băng, không gọi model.",
          "Các bảng theo đúng thứ tự mục 4.3-4.7 của chương 4.", "", *lines1, *rq2(runs), *rq3(),
          "## Còn mở trước khi khóa", "",
          "- Bảng kiểm tra quy phạm bị loại: hai người gán 104 dòng trên máy chủ, rồi `kb-audit-score` cho kappa và ba tỉ lệ của mục 4.4.",
          "- Duyệt `errors.csv` (cột reviewer_category, reviewer_note).",
          "- Tùy chọn: Kha chấm cùng 32 câu trả lời để có kappa giữa hai người.", ""]
    OUT.write_text("\n".join(md), encoding="utf-8")
    print(OUT.as_posix(), len(md), "lines")


if __name__ == "__main__":
    main()
