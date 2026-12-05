"""Adjudicate gold set g5c82c09634e2 as huyvu: the 48 disagreeing rows with the proposed finals (build.plan), the
out-of-sample rows of outside-labels.json, then the bulk finalise, and save the final gold JSONL.

  python apply.py local <copy.sqlite>   dry run on a copy of the server store (GoldStore directly)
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
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "src")]
import build  # noqa: E402

ACTOR, BASE = "huyvu", "https://vlexora.duckdns.org"


def decisions():
    data = build.plan()
    outside = build.load(HERE / "outside-labels.json")
    rows = [(r["key"], r["final"]) for g in data["groups"] for r in g["rows"]]
    rows += [(key, [n | {"modality_cue": n.get("modality_cue")} for n in norms]) for key, norms in outside["labels"].items()]
    keys = [k for k, _ in rows]
    assert len(keys) == len(set(keys)) == 48 + len(outside["labels"]), "a row is decided twice"
    assert not set(keys) & set(outside["keep"])
    return data["set_id"], rows, outside["keep"]


class Local:
    def __init__(self, path):
        from legal_ai.research.corpus import CorpusStore
        from legal_ai.research.gold import GoldStore
        self.store = GoldStore(path, CorpusStore(path))

    def adjudicate(self, set_id, key, norms):
        self.store.adjudicate(set_id, key, norms, ACTOR)

    def finalise(self, set_id):
        return self.store.finalise(set_id)

    def compare(self, set_id):
        return self.store.comparison(set_id, ACTOR, "kha")

    def gold(self, set_id):
        return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for r in self.store.gold_file(set_id))


class Server:
    def __init__(self):
        jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        page = self.opener.open(BASE + "/").read().decode()
        self.token = re.search(r'name="lexora-token" content="([^"]+)"', page).group(1)
        self.call("/api/auth/login", {"username": ACTOR, "password": os.environ["LEXORA_PW"]})

    def call(self, path, body=None, raw=False):
        req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                                     headers={"content-type": "application/json", "x-lexora-token": self.token, "origin": BASE})
        try:
            response = self.opener.open(req).read().decode()
        except urllib.error.HTTPError as exc:
            sys.exit(f"{path}: HTTP {exc.code} {exc.read().decode()[:400]}")
        return response if raw else json.loads(response)

    def adjudicate(self, set_id, key, norms):
        self.call("/api/gold/adjudicate", {"set_id": set_id, "key": key, "norms": norms})

    def finalise(self, set_id):
        return self.call("/api/gold/finalise", {"set_id": set_id})

    def compare(self, set_id):
        return self.call(f"/api/gold/compare?id={set_id}&other=kha")

    def gold(self, set_id):
        return self.call(f"/api/gold/file?id={set_id}", raw=True)


def main():
    set_id, rows, keep = decisions()
    target = Local(sys.argv[2]) if sys.argv[1] == "local" else Server()
    before = target.compare(set_id)
    assert before["adjudicated"] == 0, "the set already has final labels; stop and look first"
    status = {i["key"]: i for i in before["items"]}
    for key in keep:
        assert status[key]["status"] == "single" and not status[key]["second"], key  # Kha's "no norm" stays as it is.
    for key, norms in rows:
        target.adjudicate(set_id, key, norms)
    print("adjudicated", len(rows), "finalise", target.finalise(set_id))
    after = target.compare(set_id)
    print("plan", after["plan"], "blockers", after["blockers"])
    body = target.gold(set_id)
    lines = [json.loads(line) for line in body.splitlines()]
    out = HERE / f"gold-final-{set_id}-{sys.argv[1]}.jsonl"
    out.write_text(body, encoding="utf-8")
    kinds = {}
    for line in lines:
        kind = line["annotation"]["decided_by"].split(":")[0]
        kinds[kind] = kinds.get(kind, 0) + 1
    print("gold rows", len(lines), kinds, "with norms", sum(bool(line["norms"]) for line in lines), "->", out.name)


if __name__ == "__main__":
    main()
