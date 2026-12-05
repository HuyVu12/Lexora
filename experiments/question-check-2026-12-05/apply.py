"""Final labels and freeze for the five question sets as huyvu: Kha's label for every question, except the rows of
corrections.json (Vu-approved fixes from the check, and labels for the two unlabelled cases rows) and minus the
questions of removals.json; then freeze each set
(family-level dev/held-out split, seed lexora-split-v1, 30% held-out) and save the frozen question files.

  python apply.py local <copy.sqlite>   dry run on a copy of the server store (QuestionStore directly)
  python apply.py server                the live app API as huyvu (password in LEXORA_PW)
"""
import http.cookiejar
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
ACTOR, OTHER, BASE = "huyvu", "kha", "https://vlexora.duckdns.org"
FIELDS = ("question_type", "expected_status", "relevant_unit_ids")


def decisions():
    corrections = json.loads((HERE / "corrections.json").read_text(encoding="utf-8"))
    removals = json.loads((HERE / "removals.json").read_text(encoding="utf-8"))
    plan = {}
    for name in ("lookup", "cases", "conflict", "complex", "validity"):
        pack = json.loads((HERE / "packs" / f"{name}.json").read_text(encoding="utf-8"))
        fixes = corrections.get(name, {})
        removed = [r["id"] for r in removals.get(name, [])]
        rows = []
        for item in pack["items"]:
            if item["id"] in removed:
                continue
            fix = fixes.get(item["id"])
            if fix is None:
                assert item["kha"], (name, item["position"], "unlabelled row needs a correction")
                rows.append((item["id"], {f: item["kha"][f] for f in FIELDS}, "Nhãn Kha (một người gán), Claude soát không thấy lỗi"))
            else:
                rows.append((item["id"], {f: fix["label"][f] for f in FIELDS}, fix["note"]))
        unknown = set(fixes) - {i["id"] for i in pack["items"]}
        assert not unknown, (name, unknown)
        plan[pack["set_id"]] = (name, rows, removed)
    return plan


class Local:
    def __init__(self, path):
        from legal_ai.research.corpus import CorpusStore
        from legal_ai.research.questions import QuestionStore
        self.store = QuestionStore(path, CorpusStore(path))

    def adjudicate(self, set_id, question_id, fields, note):
        self.store.adjudicate(set_id, question_id, fields, note, ACTOR)

    def remove(self, set_id, question_id):
        self.store.remove_question(set_id, question_id)

    def freeze(self, set_id):
        return self.store.freeze(set_id, ACTOR, OTHER, ACTOR)

    def summary(self, set_id):
        return self.store.summary(set_id)

    def frozen(self, set_id):
        return self.store.frozen_file(set_id)


class Server:
    def __init__(self):
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        page = self.opener.open(BASE + "/").read().decode()
        self.token = re.search(r'name="lexora-token" content="([^"]+)"', page).group(1)
        self.call("/api/auth/login", {"username": ACTOR, "password": os.environ["LEXORA_PW"]})

    def call(self, path, body=None):
        req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                                     headers={"content-type": "application/json", "x-lexora-token": self.token, "origin": BASE})
        try:
            return json.loads(self.opener.open(req, timeout=120).read().decode())
        except urllib.error.HTTPError as exc:
            sys.exit(f"{path}: HTTP {exc.code} {exc.read().decode()[:400]}")

    def adjudicate(self, set_id, question_id, fields, note):
        self.call("/api/question-set/adjudicate", {"set_id": set_id, "question_id": question_id, "fields": fields, "note": note})

    def remove(self, set_id, question_id):
        self.call("/api/question-set/question/remove", {"set_id": set_id, "question_id": question_id})

    def freeze(self, set_id):
        return self.call("/api/question-set/freeze", {"set_id": set_id, "other": OTHER})

    def summary(self, set_id):
        return self.call(f"/api/question-set?id={set_id}")

    def frozen(self, set_id):
        return self.call(f"/api/question-set/frozen?id={set_id}")


def main():
    plan = decisions()
    target = Local(sys.argv[2]) if sys.argv[1] == "local" else Server()
    out = HERE / f"frozen-{sys.argv[1]}"
    out.mkdir(exist_ok=True)
    for set_id, (name, rows, removed) in plan.items():
        summary = target.summary(set_id)
        frozen = summary.get("frozen") or (summary.get("set") or {}).get("frozen")
        assert not frozen, (name, "already frozen; stop and look first")
        for question_id in removed:
            target.remove(set_id, question_id)
        for question_id, fields, note in rows:
            target.adjudicate(set_id, question_id, fields, note)
        report = target.freeze(set_id)
        body = target.frozen(set_id)
        (out / f"{name}-{set_id}.json").write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")
        print(name, len(rows), "questions,", len(removed), "removed,", report["counts"], "sha", report["questions_sha256"][:12])


if __name__ == "__main__":
    main()
