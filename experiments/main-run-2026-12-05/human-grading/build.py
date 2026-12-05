"""Human grading sample of the main run T19 (generation 1, held-out): 32 answers, 8 per condition (2 complex,
2 validity, 4 lookup), chosen by a seeded digest and shown in a seeded order, blinded to the condition. Writes
sample-sheet.csv (empty grades), sample-key.json (item -> condition, keep away from graders), sample-judge.csv (the
same rows as Sonnet filled them) and grade.html (the grading page; it exports a JSON that convert.py turns into a
filled sheet). Only answer-judge sets: the outcome judge of cases/conflict uses another rubric.
Run from the workspace root: python experiments/main-run-2026-12-05/human-grading/build.py"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, "src")
from legal_ai.common.io import canonical, digest  # noqa: E402

HERE = Path(__file__).parent
O = Path("experiments/runs/answers-main-2026-12-05")
SEED = "lexora-human-grading-v1"
PICK = {"hard": ("complex", 2), "validity": ("validity", 2), "lookup": ("lookup", 4)}  # batch: (set, answers per condition)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as h:
        reader = csv.DictReader(h)
        return reader.fieldnames, list(reader)


def main():
    fields, chosen, key, judge_rows, sheet_rows = None, [], {}, [], []
    for batch, (name, per_condition) in PICK.items():
        fields, rows = read(O / f"sheet-plain-{batch}.csv")
        _, judged = read(O / f"judge-plain-{batch}.csv")
        items = json.loads((O / f"key-plain-{batch}.json").read_text(encoding="utf-8"))["items"]
        for condition in ("DK1", "DK2", "DK3", "DK4"):
            ids = sorted((i for i, v in items.items() if v["condition"] == condition and any(r["item_id"] == i for r in rows)),
                         key=lambda i: digest(canonical([SEED, i])))
            for item_id in ids[:per_condition]:
                chosen.append(item_id)
                key[item_id] = items[item_id] | {"set": name}
                sheet_rows += [r for r in rows if r["item_id"] == item_id]
                judge_rows += [r for r in judged if r["item_id"] == item_id]
    order = sorted(chosen)
    random.Random(SEED).shuffle(order)
    rank = {item_id: n for n, item_id in enumerate(order)}
    sheet_rows.sort(key=lambda r: rank[r["item_id"]])  # stable: statements keep their order inside an item
    judge_rows.sort(key=lambda r: rank[r["item_id"]])
    for path, rows in (("sample-sheet.csv", sheet_rows), ("sample-judge.csv", judge_rows)):
        with open(HERE / path, "w", encoding="utf-8-sig", newline="") as h:
            writer = csv.DictWriter(h, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    (HERE / "sample-key.json").write_text(json.dumps({"grading_version": "answer-grading-v1", "seed": SEED, "items": key}, ensure_ascii=False, indent=1), encoding="utf-8")
    page_items = []
    for item_id in order:
        rows = [r for r in sheet_rows if r["item_id"] == item_id]
        head = rows[0]
        page_items.append({"item_id": item_id, "question": head["question"], "status": head["status"], "gold_units": head["gold_units"],
                           "statements": [{"row": r["row"], "statement": r["statement"], "cited_units": r["cited_units"]} for r in rows[1:]]})
    page = (HERE / "template.html").read_text(encoding="utf-8")
    data = json.dumps({"items": page_items}, ensure_ascii=False).replace("</", r"<\/")
    (HERE / "grade.html").write_text(page.replace("/*DATA*/null", data), encoding="utf-8")
    print(len(order), "answers,", len(sheet_rows) - len(order), "statements")


if __name__ == "__main__":
    main()
