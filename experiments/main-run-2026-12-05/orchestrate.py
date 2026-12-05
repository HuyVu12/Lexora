#!/usr/bin/env python3
"""Main answer run T19 (approved 05/12/2026): Claude Haiku 5.5 answers the HELD-OUT questions of the five frozen sets
once per condition DK1-DK4 (answer-main-haiku.json: answer-v4, 3,000 tokens), Claude Sonnet 5.5 judges (outcome judge
for cases and conflict, answer-judge for complex, lookup and validity). Adapted from the 23/11 dry-run orchestrator.

  python orchestrate.py <phase> <batch>     phase: gen, score, sheets, judge; batch: hard (cases conflict complex),
                                            lookup or validity (after their reranked retrieval exists)

ANSWERS_OUT and ANSWERS_CAP select another folder and cap (the repeat generation, approved 05/12 with a 12 USD cap).
Cost cap 15 USD over both batches (estimate ~11 USD from the 23/11 per-answer costs); a watcher kills the children and
exits 2 when spent plus projected remaining cost exceeds the cap. Progress goes to progress.log.
"""
import csv
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
O = Path(os.environ.get("ANSWERS_OUT", "experiments/runs/answers-main-2026-12-05"))  # the repeat generation sets its own folder
R = Path("experiments/runs/main-2026-12-05")
Q = Path("experiments/main-run-2026-12-05/questions")
CAP = float(os.environ.get("ANSWERS_CAP", "15.0"))  # USD over both batches of one generation
CONFIG = "configs/experiments/answer-main-haiku.json"
BATCHES = {"hard": ("cases", "conflict", "complex"), "lookup": ("lookup",), "validity": ("validity",)}  # one corpus per sheet


def held_out(name):
    return sum(q["split"] == "held_out" for q in json.loads((Q / f"{name}.json").read_text(encoding="utf-8"))["questions"])


ALL_SETS = {name: (R / (name + "-dk{d}"), Q / f"{name}.json", held_out(name)) for names in BATCHES.values() for name in names}
BATCH = sys.argv[2] if len(sys.argv) > 2 else "hard"
SETS = {name: ALL_SETS[name] for name in BATCHES[BATCH]}  # name: (retrieval dir pattern, questions file, held-out count)
OUTCOME_SETS = tuple(n for n in ("conflict", "cases") if n in SETS)
PLAIN_SETS = tuple(n for n in ("complex", "lookup", "validity") if n in SETS)
TOTAL_ANSWERS = 4 * sum(n for _, _, n in ALL_SETS.values())  # both batches: the cap covers the whole run
ENV = dict(os.environ, PYTHONPATH="src", PYTHONIOENCODING="utf-8")
PY = sys.executable
PROG = O / "progress.log"
lock = threading.Lock()


def prog(done, total, phase, usd):
    with lock, PROG.open("a", encoding="utf-8") as h:
        h.write(f"PROGRESS {done}/{total} {phase}, {usd:.3f} USD\n")


def cli(*args, out=None):
    cmd = [PY, "-m", "legal_ai.cli", *map(str, args)]
    handle = open(out, "w", encoding="utf-8") if out else subprocess.DEVNULL
    return subprocess.Popen(cmd, env=ENV, stdout=handle, stderr=subprocess.STDOUT)


def rows_of(path):
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def gen_stats():
    n, cost = 0, 0.0
    for s in ALL_SETS:
        for d in range(1, 5):
            for r in rows_of(O / f"answers-{s}-dk{d}" / "answers.jsonl"):
                cost += r.get("cost_usd") or 0
                n += r.get("error") is None
    return n, cost


def judge_split():
    """((outcome judged, cost), (plain judged, cost)) over outcome judged.jsonl and plain chunk ledgers."""
    outcome = rows_of(O / "judge-outcome" / "judged.jsonl")
    plain = [r for f in O.glob("judge-plain-*-chunks/chunk-*.ledger.jsonl") for r in rows_of(f)]
    return tuple((len(rows), sum(r.get("cost_usd") or 0 for r in rows)) for rows in (outcome, plain))


def judge_stats():
    """(judged calls, cost) over both judges."""
    (on, oc), (pn, pc) = judge_split()
    return on + pn, oc + pc


N_OUTCOME = 4 * sum(ALL_SETS[s][2] for s in ("cases", "conflict"))
OUTCOME_PRIOR, PLAIN_PRIOR, GEN_PRIOR = 0.05, 0.021, 0.006  # USD per answer measured on generation 1 (05/12): outcome, plain on lookup+validity; gen with margin


def projected_total():
    """Spent plus the remaining answers and judgements of the whole run (both batches), each judge at its own rate."""
    gn, gc = gen_stats()
    (on, oc), (pn, pc) = judge_split()
    gen_rate = gc / gn if gn >= 40 else GEN_PRIOR
    outcome_rate = oc / on if on >= 20 else OUTCOME_PRIOR
    batch = [r for f in O.glob(f"judge-plain-{BATCH}-chunks/chunk-*.ledger.jsonl") for r in rows_of(f)]
    # the running mean of this batch only: complex answers cost ~0.029 to judge, lookup ones ~0.019
    plain_rate = sum(r.get("cost_usd") or 0 for r in batch) / len(batch) if len(batch) >= 40 else PLAIN_PRIOR
    return (gc + oc + pc + max(0, TOTAL_ANSWERS - gn) * gen_rate + max(0, N_OUTCOME - on) * outcome_rate
            + max(0, TOTAL_ANSWERS - N_OUTCOME - pn) * plain_rate)


def watch(procs, phase, total, counter, stop):
    """Progress line every 30 s; kill children when the projection exceeds the cap."""
    while not stop.is_set():
        time.sleep(30)
        gn, gc = gen_stats()
        jn, jc = judge_stats()
        done, usd = (gn, gc) if phase == "gen" else counter()
        prog(done, total, phase, gc + jc)
        spent = gc + jc
        projected = projected_total()
        if spent > CAP or projected > CAP:
            prog(done, total, f"STOP cap: spent {spent:.2f} projected {projected:.2f}", spent)
            for p in procs():
                try:
                    p.kill()
                except Exception:
                    pass
            stop.set()
            os._exit(2)


def phase_gen():
    jobs_by_dk = {d: [(s, d) for s in SETS] for d in range(1, 5)}
    procs, stop = [], threading.Event()
    threading.Thread(target=watch, args=(lambda: procs, "gen", TOTAL_ANSWERS, None, stop), daemon=True).start()

    def stream(d):
        for s, _ in jobs_by_dk[d]:
            retr, qf, n = SETS[s]
            out = O / f"answers-{s}-dk{d}"
            p = cli("answer-run", str(retr).format(d=d), "--questions", qf, "--config", CONFIG, "--output", out,
                    "--split", "held_out", "--max-calls", n, "--approve-claude", out=O / f"answers-{s}-dk{d}.log")
            procs.append(p)
            if p.wait() != 0:
                print("FAIL", s, d, flush=True)
    ts = [threading.Thread(target=stream, args=(d,)) for d in range(1, 5)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    stop.set()
    gn, gc = gen_stats()
    prog(gn, TOTAL_ANSWERS, "gen finished", gc)
    # one more pass over runs that did not finish (answer-run resumes and answers only missing questions)
    for s in SETS:
        for d in range(1, 5):
            retr, qf, n = SETS[s]
            done = {r["question_id"] for r in rows_of(O / f"answers-{s}-dk{d}" / "answers.jsonl") if r.get("error") is None}
            if len(done) < n:
                print("INCOMPLETE", s, d, len(done), n, flush=True)


def phase_score():
    for s, (retr, qf, n) in SETS.items():
        for d in range(1, 5):
            p = cli("answer-score", O / f"answers-{s}-dk{d}", "--questions", qf, out=O / f"score-{s}-dk{d}.json")
            p.wait()
    gn, gc = gen_stats()
    prog(gn, TOTAL_ANSWERS, "score", gc)


def merged(names, path):
    first = json.loads(Path(SETS[names[0]][1]).read_text(encoding="utf-8"))
    qs = []
    for n in names:
        qs += json.loads(Path(SETS[n][1]).read_text(encoding="utf-8"))["questions"]
    first["questions"] = qs
    first["name"] = "+".join(names)
    path.write_text(json.dumps(first, ensure_ascii=False, indent=1), encoding="utf-8")


def phase_sheets():
    for tag, names in (("outcome", OUTCOME_SETS), (f"plain-{BATCH}", PLAIN_SETS)):
        if not names:
            continue
        qpath = O / f"questions-{tag}.json"
        merged(names, qpath)
        dirs = [O / f"answers-{s}-dk{d}" for s in names for d in range(1, 5)]
        cli("answer-sheet", "--questions", qpath, "--sheet", O / f"sheet-{tag}.csv", "--key", O / f"key-{tag}.json",
            *dirs, out=O / f"sheet-{tag}.log").wait()
    gn, gc = gen_stats()
    prog(gn, TOTAL_ANSWERS, "sheets", gc)


def read_sheet(path):
    with open(path, encoding="utf-8-sig", newline="") as h:
        r = csv.DictReader(h)
        return r.fieldnames, list(r)


def write_sheet(path, fields, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def phase_judge():
    n_outcome = len(json.loads((O / "key-outcome.json").read_text(encoding="utf-8"))["items"]) if OUTCOME_SETS else 0
    fields, prow = read_sheet(O / f"sheet-plain-{BATCH}.csv")
    items = list(dict.fromkeys(r["item_id"] for r in prow))
    n_plain = len(items)
    total = n_outcome + n_plain
    gn, gc = gen_stats()
    prog(0, total, "judge start", gc)
    procs, stop = [], threading.Event()
    counter = lambda: (judge_stats()[0], gc + judge_stats()[1])
    threading.Thread(target=watch, args=(lambda: procs, "judge", total, counter, stop), daemon=True).start()

    # outcome judge: one process, 4 workers, resumable
    p = None if not OUTCOME_SETS else cli("answer-outcome-judge", O / "sheet-outcome.csv", "--key", O / "key-outcome.json", "--questions", O / "questions-outcome.json",
            "--output", O / "judge-outcome", "--model", "claude-sonnet-5-5", "--effort", "medium", "--workers", 4,
            "--max-calls", n_outcome, "--approve-claude", out=O / "judge-outcome.log")
    if p:
        procs.append(p)
        p.wait()

    # plain judge: chunks of 13 items, 4 processes at a time
    cdir = O / f"judge-plain-{BATCH}-chunks"
    cdir.mkdir(exist_ok=True)
    size = 13
    chunks = [items[i:i + size] for i in range(0, n_plain, size)]
    for i, ch in enumerate(chunks):
        cs = set(ch)
        write_sheet(cdir / f"in-{i:02d}.csv", fields, [r for r in prow if r["item_id"] in cs])
    pending = list(range(len(chunks)))
    running = []
    while pending or running:
        running = [(i, p) for i, p in running if p.poll() is None]
        while pending and len(running) < 4:
            i = pending.pop(0)
            if (cdir / f"chunk-{i:02d}.csv").exists():
                continue
            p = cli("answer-judge", cdir / f"in-{i:02d}.csv", "--output", cdir / f"chunk-{i:02d}.csv", "--config", CONFIG,
                    "--max-calls", len(chunks[i]), "--approve-claude", out=cdir / f"chunk-{i:02d}.log")
            procs.append(p)
            running.append((i, p))
        time.sleep(3)
    # merge
    allrows = []
    for i in range(len(chunks)):
        f = cdir / f"chunk-{i:02d}.csv"
        if f.exists():
            allrows += read_sheet(f)[1]
    write_sheet(O / f"judge-plain-{BATCH}.csv", fields, allrows)
    stop.set()
    jn, jc = judge_stats()
    prog(jn, total, "judge finished", gc + jc)


if __name__ == "__main__":
    {"gen": phase_gen, "score": phase_score, "sheets": phase_sheets, "judge": phase_judge}[sys.argv[1]]()
