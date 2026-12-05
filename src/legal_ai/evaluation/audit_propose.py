"""Model-proposed labels for the rejection audit sheet (`audit-propose-v1`), for people to review in the app.

The model reads exactly what annotators see (context, unit text, sentence, norm of one `kb-audit-sheet` row; never
the key) and returns one of the five `rejection_audit.LABELS` with a short reason. One call per row; `workers` calls
run at once; answers are appended to `proposed.jsonl` as they arrive and an interrupted run resumes.
`kb-audit-proposals-import` stores the labels under the annotator `model:<model>`, which no account name can take,
and the app shows them next to each row as a proposal.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import threading

from legal_ai.common.io import canonical, digest, read_jsonl, write_json, write_jsonl
from legal_ai.evaluation.answer_grading import call_record, usage_totals
from legal_ai.evaluation.answer_run import system_prompt
from legal_ai.evaluation.rejection_audit import LABELS
from legal_ai.providers.pilot import ProviderError
from legal_ai.research.audit import SHEET_FIELDS, read_sheet

PROPOSE_VERSION = "audit-propose-v1"
PROMPT = "audit-label-v1.md"
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["label", "reason"], "properties": {
    "label": {"type": "string", "enum": list(LABELS)}, "reason": {"type": "string", "minLength": 1, "maxLength": 1200}}}


def requests(sheet_path):
    return [{"item_id": row["item_id"], "request": json.dumps({f: row.get(f) or "" for f in SHEET_FIELDS}, ensure_ascii=False)}
            for row in read_sheet(sheet_path)]


def plan(sheet_path):
    """Calls and prompt size of a run, without a provider."""
    items = requests(sheet_path)
    system, _ = system_prompt(PROMPT)
    chars = sum(len(i["request"]) for i in items) + len(system) * len(items)
    return {"propose_version": PROPOSE_VERSION, "calls": len(items), "prompt_chars": chars, "estimated_input_tokens": chars // 3}


def propose(sheet_path, provider, output, workers=1, log=None):
    output = Path(output)
    system, system_sha = system_prompt(PROMPT)
    manifest = {"propose_version": PROPOSE_VERSION, "model": provider.model, "effort": getattr(provider, "effort", None), "prompt": PROMPT,
                "system_sha256": system_sha, "sheet_sha256": digest(Path(sheet_path).read_bytes())}
    manifest_path = output / "manifest.json"
    if manifest_path.exists():
        earlier = json.loads(manifest_path.read_text(encoding="utf-8"))
        if {k: v for k, v in earlier.items() if k != "created_at"} != manifest:
            raise ValueError("this run used another sheet, model or prompt; use a new directory")
    else:
        if output.exists() and any(output.iterdir()):
            raise ValueError("output must be empty or an earlier run with the same inputs")
        output.mkdir(parents=True, exist_ok=True)
        write_json(manifest_path, manifest | {"created_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    path = output / "proposed.jsonl"
    done = set(latest(output))
    todo = [item for item in requests(sheet_path) if item["item_id"] not in done]
    counts = {"items": len(todo) + len(done), "already_done": len(done), "proposed": 0, "failed": 0}
    lock, stop = threading.Lock(), threading.Event()

    def one(item):
        if stop.is_set():
            return
        row = {"item_id": item["item_id"], "request_sha256": digest(item["request"])}
        try:
            answer = provider.structured(system, item["request"], SCHEMA, purpose="audit-propose")
            row |= {"output": answer["output"], "error": None} | call_record(answer)
        except ProviderError as exc:
            row |= {"error": exc.code, "error_detail": str(getattr(exc, "detail", ""))[-300:]} | call_record(None, exc.code)
            if exc.code == "budget_exhausted":
                stop.set()
        with lock:
            with path.open("a", encoding="utf-8") as handle:
                handle.write(canonical(row) + "\n")
            counts["proposed" if row["error"] is None else "failed"] += 1
            if log:
                log(f"{counts['proposed'] + counts['failed']}/{len(todo)} {item['item_id']}: {row['error'] or row['output']['label']}")

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        list(pool.map(one, todo))
    calls = list(read_jsonl(path)) if path.exists() else []
    write_jsonl(output / "ledger.jsonl", [{k: r.get(k) for k in ("item_id", "request_sha256", "error", "status", "usage", "cost_usd", "duration_ms", "served_by")}
                                         for r in calls])
    return counts | {"usage": usage_totals(calls)}


def latest(output):
    """{item_id: {"label", "reason"}} of the last successful answer per row of a run."""
    path = Path(output) / "proposed.jsonl"
    found = {}
    for row in read_jsonl(path) if path.exists() else []:
        if row.get("error") is None and row.get("output", {}).get("label") in LABELS:
            found[row["item_id"]] = row["output"]
    return found
