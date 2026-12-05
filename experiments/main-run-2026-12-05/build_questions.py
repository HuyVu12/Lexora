"""Question files of the main run (T19): the five sets frozen on 05/12/2026 (labels, family, dev/held-out split) plus
the per-question fields the conditions and judges read from the dry-run files (as_of, issues, reference_outcome,
stale_unit_ids, edges, unit_status, ...), matched by question text because the server gave new question IDs.
Run from the workspace root: python experiments/main-run-2026-12-05/build_questions.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
FROZEN = Path("experiments/question-check-2026-12-05/frozen-server")
SOURCES = {"cases": "experiments/label-review-2026-11-15/cases-reviewed.json",
           "conflict": "experiments/label-review-2026-11-15/conflict-reviewed.json",
           "complex": "experiments/label-review-2026-11-15/complex-reviewed.json",
           "validity": "experiments/question-drafts-validity-v1/questions.json",
           "lookup": None}
LABEL = {"question_id", "family_id", "split", "question", "question_type", "expected_status", "relevant_unit_ids",
         "annotation_status", "origin"}
DROP = {"model_review"}  # the model's draft review of the old label; the frozen label replaces it


def main():
    (HERE / "questions").mkdir(exist_ok=True)
    for name, source in SOURCES.items():
        [path] = FROZEN.glob(f"{name}-*.json")
        frozen = json.loads(path.read_text(encoding="utf-8"))
        extra_top, by_text = {}, {}
        if source:
            data = json.loads(Path(source).read_text(encoding="utf-8"))
            extra_top = {k: v for k, v in data.items() if k not in ("questions", "description", "name")}
            by_text = {q["question"]: q for q in data["questions"]}
            assert len(by_text) == len(data["questions"]), (name, "duplicate question text in the source")
        questions = []
        for q in frozen["questions"]:
            row = dict(q)
            if source:
                old = by_text[q["question"]]
                row.update({k: v for k, v in old.items() if k not in LABEL | DROP})
            questions.append(row)
        out = {**extra_top, **{k: v for k, v in frozen.items() if k != "questions"},
               "description": frozen["description"] + (f" | per-question fields from {source} (matched by text)" if source else ""),
               "source_frozen_file": path.as_posix(), "questions": questions}
        (HERE / "questions" / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        split = {s: sum(q["split"] == s for q in questions) for s in ("dev", "held_out")}
        print(name, len(questions), split, "answer", sum(q["expected_status"] == "answer" for q in questions))


if __name__ == "__main__":
    main()
