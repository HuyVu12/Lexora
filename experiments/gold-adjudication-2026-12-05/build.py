"""Build the gold adjudication page (index.html) from the server compare snapshot, Vu's review file (row numbers) and
proposals.json. Run from the workspace root: python experiments/gold-adjudication-2026-12-05/build.py"""
import copy
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def plan():
    """Page data: every disagreeing row with both labels and its proposed final label, plus the out-of-sample lists."""
    compare = load(HERE / "server-compare.json")
    review = load(ROOT / "experiments/review-pack-2026-11-24/results/review-gold-huyvu.json")
    prop = load(HERE / "proposals.json")
    number = {item["id"]: i + 1 for i, item in enumerate(review["items"])}
    by_number = {number[i["key"]]: i for i in compare["items"] if i["key"] in number}
    disagree = {number[i["key"]] for i in compare["items"] if i["status"] == "disagree"}

    seen, groups = [], []
    for group in prop["groups"]:
        rows = []
        for n in group["rows"]:
            item, extra = by_number[n], prop["rows"].get(str(n), {})
            choice = extra.get("choice", "huyvu")
            if choice == "edit":
                final = copy.deepcopy(item[extra["base"]])
                for index, slots in extra["replace"].items():
                    final[int(index)]["slots"] = {k: v for k, v in final[int(index)]["slots"].items() if k not in ("action", "object")} | slots
                for norm in final:
                    for value in norm["slots"].values():
                        assert value in item["text"], (n, value)  # Every slot must stay an exact quote of the sentence.
                assert final not in (item["kha"], item["huyvu"]), n
            else:
                final = item[choice]
            rows.append({"n": n, "key": item["key"], "text": item["text"], "kha": item["kha"], "huyvu": item["huyvu"],
                         "choice": choice, "final": final, "reason": extra.get("reason", "")})
            seen.append(n)
        groups.append({k: v for k, v in group.items() if k != "rows"} | {"rows": rows})
    assert sorted(seen) == sorted(disagree), (sorted(set(disagree) - set(seen)), sorted(set(seen) - set(disagree)))

    outside = []
    for item in compare["items"]:
        if item["status"] != "single" or item["kha"]:
            continue
        for rule in prop["outside"]:
            if (re.search(rule.get("match", ""), item["unit_id"]) and re.search(rule.get("text", ""), item["text"])
                    and not ("not_text" in rule and re.search(rule["not_text"], item["text"]))):
                outside.append({"unit": item["unit_id"], "text": item["text"], "verdict": rule["verdict"], "label": rule["label"]})
                break
    similar = [{"unit": i["unit_id"], "text": i["text"], "label": rule["label"]}
               for rule in prop["similar_labelled"] for i in compare["items"]
               if i["status"] == "single" and re.search(rule["match"], i["unit_id"])]

    return {"set_id": compare["set_id"], "plan": compare["plan"], "written": prop["written"], "by": prop["by"],
            "basis": prop["basis"], "groups": groups, "outside": outside, "similar": similar}


def main():
    data = plan()
    groups, seen = data["groups"], [r for g in data["groups"] for r in g["rows"]]
    outside, similar = data["outside"], data["similar"]
    page = (HERE / "template.html").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    (HERE / "index.html").write_text(page.replace("/*DATA*/null", blob), encoding="utf-8")
    counts = {c: sum(r["choice"] == c for g in groups for r in g["rows"]) for c in ("huyvu", "kha", "edit")}
    print("rows", len(seen), counts, "outside", {v: sum(o["verdict"] == v for o in outside) for v in ("C", "E", "keep")}, "similar", len(similar))


if __name__ == "__main__":
    main()
