"""Build review.html: every finding of the label check (findings/*.json) beside Kha's label, with unit texts, for Vu
to accept the suggestion, keep Kha's label or remove the question. Run from the workspace root:
python experiments/question-check-2026-12-05/build_review.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
BUNDLES = {"veaeaad4a6edc": "data/normalized/experiment-scope-v1-veaeaad4a6edc", "v48feefc6d53b": "data/normalized/experiment-scope-v3-v48feefc6d53b"}
ORDER = ("cases", "conflict", "complex", "validity", "lookup")


def main():
    texts = {}
    for version, folder in BUNDLES.items():
        with open(ROOT / folder / "units.jsonl", encoding="utf-8") as f:
            texts[version] = {u["unit_id"]: u["text"] for u in map(json.loads, f)}
    findings = {}
    for path in sorted((HERE / "findings").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        findings.setdefault(data["set"], []).extend(data["findings"])
    items = []
    for name in ORDER:
        pack = json.loads((HERE / "packs" / f"{name}.json").read_text(encoding="utf-8"))
        unit_text = texts[pack["corpus_version_id"]]
        by_id = {i["id"]: i for i in pack["items"]}
        label = lambda fields: None if not fields else {  # noqa: E731
            "type": fields["question_type"], "status": fields["expected_status"],
            "units": [{"id": u, "text": unit_text[u]} for u in fields["relevant_unit_ids"]]}
        for finding in sorted(findings.get(name, []), key=lambda f: f["position"]):
            item = by_id[finding["id"]]
            assert item["position"] == finding["position"], finding
            items.append({"set": name, "set_name": pack["name"], "position": item["position"], "id": item["id"],
                          "question": item["question"], "note": item["note"] or "", "severity": finding["severity"],
                          "problem": finding["problem"], "kha": label(item["kha"]), "suggested": label(finding.get("suggested"))})
    data = {"items": items, "written": "05/12/2026"}
    page = (HERE / "review_template.html").read_text(encoding="utf-8")
    (HERE / "review.html").write_text(page.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
    print(len(items), {s: sum(i["set"] == s for i in items) for s in ORDER})


if __name__ == "__main__":
    main()
