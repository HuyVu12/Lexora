"""Turn Vu's exported decisions (review.html, or decisions-claude.json with "custom" labels) into corrections.json (rows that differ from Kha's label) and removals.json.
Usage: python convert.py <question-check-decisions-huyvu.json>"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def main():
    decisions = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    assert decisions["format"] == "question-check-decisions-v1"
    findings = {}
    for path in (HERE / "findings").glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        for f in data["findings"]:
            findings[(data["set"], f["id"])] = f
    corrections, removals, counts = {}, {}, {"suggested": 0, "custom": 0, "kha": 0, "remove": 0, None: 0}
    for d in decisions["decisions"]:
        finding = findings[(d["set"], d["id"])]
        counts[d["choice"]] += 1
        note = f"Claude soát ({finding['severity']}): {finding['problem']}" + (f" | Vũ: {d['note']}" if d["note"] else "")
        if d["choice"] == "suggested":
            assert finding.get("suggested"), d
            corrections.setdefault(d["set"], {})[d["id"]] = {"label": finding["suggested"], "note": "Vũ áp đề xuất. " + note}
        elif d["choice"] == "custom":
            corrections.setdefault(d["set"], {})[d["id"]] = {"label": d["label"], "note": "Sửa theo soát. " + note}
        elif d["choice"] == "remove":
            removals.setdefault(d["set"], []).append({"id": d["id"], "note": "Vũ bỏ câu. " + note})
        else:
            assert finding["severity"] != "unlabelled", ("an unlabelled row needs the suggestion or removal", d)
    (HERE / "corrections.json").write_text(json.dumps(corrections, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "removals.json").write_text(json.dumps(removals, ensure_ascii=False, indent=1), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
