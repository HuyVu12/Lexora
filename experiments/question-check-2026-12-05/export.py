"""Export the five labelled question sets (Kha's labels, unit texts, model proposal) from a copy of the server store
into one check pack per set. Usage: python export.py <store copy.sqlite>"""
import json
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from legal_ai.research.corpus import CorpusStore  # noqa: E402
from legal_ai.research.questions import QuestionStore  # noqa: E402

SETS = {"lookup": "qe1ae05433e9f", "cases": "qc83766a6892c", "conflict": "qed609db6cb4d", "complex": "q2686af7417af", "validity": "q6c219f1faf2a"}


def main():
    path = sys.argv[1]
    corpora = CorpusStore(path)
    store = QuestionStore(path, corpora)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    for name, set_id in SETS.items():
        summary = store.summary(set_id)
        units = {u["unit_id"]: u for u in corpora.bundle(summary["corpus_version_id"])[1]}
        report = store.comparison(set_id, "kha", "huyvu")
        notes = {r["question_id"]: (r["note"], json.loads(r["provenance"]) if r["provenance"] else None)
                 for r in db.execute("SELECT * FROM question_labels WHERE set_id = ? AND annotator = 'kha'", (set_id,))}
        items = []
        for item in report["items"]:
            label = item["first"]
            note, provenance = notes.get(item["id"], ("", None))
            ids = (label or {}).get("relevant_unit_ids") or []
            items.append({"position": item["position"], "id": item["id"], "family_id": item["family_id"], "origin": item["origin"],
                          "question": item["text"], "kha": label, "note": note, "provenance": provenance,
                          "units": [{"unit_id": u, "text": units[u]["text"] if u in units else None} for u in ids]})
        out = {"set": name, "set_id": set_id, "name": summary["name"], "corpus_version_id": summary["corpus_version_id"], "items": items}
        (HERE / "packs" / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print(name, len(items), "unlabelled", [i["position"] for i in items if not i["kha"]],
              "missing units", sum(u["text"] is None for i in items for u in i["units"]))


if __name__ == "__main__":
    main()
