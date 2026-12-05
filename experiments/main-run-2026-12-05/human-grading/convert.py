"""Turn the grading page's export (human-grading-<grader>.json) into a filled copy of sample-sheet.csv, then compare
it with Sonnet's grades of the same rows (Cohen's kappa via answer_grading.agreement) and print per-condition scores.
Usage (workspace root): python experiments/main-run-2026-12-05/human-grading/convert.py <export.json>"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, "src")
from legal_ai.evaluation.answer_grading import agreement  # noqa: E402

HERE = Path(__file__).parent


def main():
    export = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    assert export["format"] == "human-grading-v1", "not a grading page export"
    with open(HERE / "sample-sheet.csv", encoding="utf-8-sig", newline="") as h:
        reader = csv.DictReader(h)
        fields, rows = reader.fieldnames, list(reader)
    text = lambda v: "" if v is None else str(v)  # noqa: E731
    for row in rows:
        grade = export["grades"].get(row["item_id"], {})
        if row["row"] == "answer":
            row.update(correctness=text(grade.get("correctness")), refusal_appropriate=text(grade.get("refusal_appropriate")), note=grade.get("note", ""))
        else:
            stmt = grade.get("statements", {}).get(row["row"], {})
            row.update(supported=text(stmt.get("supported")), citation_correct=text(stmt.get("citation_correct")))
    out = HERE / f"human-{export['grader']}.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as h:
        writer = csv.DictWriter(h, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    result = agreement(out, HERE / "sample-judge.csv", HERE / "sample-key.json")
    (HERE / f"agreement-{export['grader']}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out.as_posix())
    print(json.dumps({k: v for k, v in result.items() if k in ("supported", "citation_correct", "correctness")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
