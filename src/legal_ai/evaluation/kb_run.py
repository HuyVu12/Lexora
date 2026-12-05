"""LLM knowledge base for DK3/DK4 (`llm-kb-run-v1`): one extraction snapshot, two conditions.

`extract` sends every sentence of every leaf unit of a frozen corpus bundle to one model in article-sized batches,
with the `norm-llm-v1` prompt: a structured provider (Claude Code, fixed model and effort) answers under the JSON
schema; a chat provider (9Router, one fixed model, temperature 0) answers in text that Lexora parses as JSON, and
its raw text is stored too, so unparseable answers stay on record as errors. Every answer is
appended to `raw.jsonl` as soon as it arrives, keyed by the hash of its request, so an interrupted run resumes
without paying twice; model answers cannot be reproduced by re-running (no seed), so `raw.jsonl` is the record.

`materialize` turns `raw.jsonl` into the two knowledge bases, offline and deterministically:
- `dk3.jsonl`: every norm the model returned, slot strings exactly as given (KB before validation);
- `validation.jsonl`: the automatic validator's result for each DK3 claim;
- `dk4.jsonl`: the accepted DK3 claims with their evidence offsets (KB after automatic validation).
DK4 is a subset of DK3 by construction, so the two differ only by validation.

By default `materialize` rewrites the run's own files with `kb-validator-v3` and no inheritance, exactly as the
run was first built. A derived materialization reads `raw.jsonl` of a source run and writes into a NEW directory,
optionally with another validator (`kb-validator-v4`: lead-in evidence) and with `claims-inherit-v1` (an empty
actor, action or outcome filled from the parent's lead-in, with its own evidence) applied to DK3 before validation.
Its `manifest.json` is the source manifest plus a `derivation` record, so retrieval runs and tools that read the
manifest work on it unchanged, and the source run is never touched.
"""

from datetime import datetime, timezone
import json
import time
from pathlib import Path

from legal_ai.common.io import canonical, digest, read_jsonl, write_json, write_jsonl
from legal_ai.extraction import inherit as claims_inherit
from legal_ai.extraction.llm_norms import LLM_SLOTS, MAX_NORMS_PER_SENTENCE, RUN as PROMPT_RUN, SCHEMA, SYSTEM, parse_json, plan, request_text
from legal_ai.extraction.norms import leaf_units, sentences
from legal_ai.providers.pilot import ProviderError
from legal_ai.schemas.ontology import VERSION as ONTOLOGY_VERSION
from legal_ai.validation import claims as validator_v3, claims_v4 as validator_v4
from legal_ai.validation.claims import VALIDATOR_VERSION

RUN_VERSION = "llm-kb-run-v1"
KB_VERSION = "llm-kb-v1"
CHAT_MAX_TOKENS = 16000  # Reasoning models spend part of the budget before answering.
DERIVATION_VERSION = "llm-kb-derived-v1"
VALIDATORS = {validator_v3.VALIDATOR_VERSION: validator_v3.validate, validator_v4.VALIDATOR_VERSION: validator_v4.validate}
INHERITANCE = {claims_inherit.VERSION: claims_inherit.inherit}


def targets(units):
    """Every sentence of every leaf unit, in document order: {unit_version_id, start, end, text} (unit offsets)."""
    rows = []
    for unit in sorted(leaf_units(units), key=lambda u: (u["document_id"], u["source_start"])):
        rows.extend({"unit_version_id": unit["unit_version_id"], "start": start, "end": end, "text": text} for start, end, text in sentences(unit))
    return rows


def batches(units):
    """[(key, article_id, rows, request)] in a stable order; the key is the hash of the request text."""
    planned = []
    for article_id, rows in plan(units, targets(units)):
        request = request_text(units, article_id, rows)
        planned.append((digest(canonical({"system": SYSTEM, "request": request})), article_id, rows, request))
    return planned


def estimate(units):
    planned = batches(units)
    return {"batches": len(planned), "sentences": sum(len(rows) for _, _, rows, _ in planned),
            "request_characters": sum(len(request) for *_, request in planned), "system_characters": len(SYSTEM)}


def extract(bundle_units, provider, output, *, log=None, max_tokens=CHAT_MAX_TOKENS):
    """Call the model for every batch not yet in `output/raw.jsonl`. Returns counts; never retries a failed call."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    raw_path = output / "raw.jsonl"
    done = {row["key"] for row in read_jsonl(raw_path) if row.get("status") == "ok"} if raw_path.exists() else set()
    planned = batches(bundle_units)
    counts = {"batches": len(planned), "already_done": 0, "called": 0, "failed": 0}
    with raw_path.open("a", encoding="utf-8") as handle:
        for number, (key, article_id, rows, request) in enumerate(planned, 1):
            if key in done:
                counts["already_done"] += 1
                continue
            entry = {"key": key, "article_id": article_id, "rows": rows, "request_sha256": digest(request),
                     "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            started = time.monotonic()
            try:
                if hasattr(provider, "structured"):
                    answer = provider.structured(SYSTEM, request, SCHEMA, purpose="kb-extraction")
                    entry |= {"status": "ok", "output": answer["output"], "usage": answer.get("usage"), "cost_usd": answer.get("cost_usd"),
                              "served_by": answer.get("model")}
                else:
                    answer = provider.complete(SYSTEM, request, max_tokens=max_tokens)
                    entry |= {"raw_content": answer["content"], "usage": answer.get("usage"), "served_by": provider.model}
                    try:
                        entry |= {"status": "ok", "output": parse_json(answer["content"])}
                    except ValueError:
                        entry |= {"status": "error", "code": "invalid_output"}
                counts["called" if entry["status"] == "ok" else "failed"] += 1
            except ProviderError as exc:
                entry |= {"status": "error", "code": exc.code}
                counts["failed"] += 1
            entry["duration_ms"] = round((time.monotonic() - started) * 1000)  # Wall time of the call as Lexora saw it.
            handle.write(canonical(entry) + "\n")
            handle.flush()
            if log:
                log(f"{number}/{len(planned)} {article_id}: {entry['status']}")
            if entry["status"] == "error" and entry["code"] in ("budget_exhausted", "quota_exhausted", "rate_limited"):  # Further calls would only fail too.
                break
    write_jsonl(output / "ledger.jsonl", getattr(provider, "ledger", []))  # Calls of this session, with hashes and usage.
    return counts


def _claims(units, raw_rows, run_id):
    by_version = {u["unit_version_id"]: u for u in units}
    claims, gaps = [], []
    latest = {}
    for row in raw_rows:  # The last answer per batch wins; a later success replaces an earlier error.
        if row.get("code") in ("budget_exhausted", "quota_exhausted"):
            continue  # Lexora's own budget stop: the batch was never sent.
        if row["key"] not in latest or row.get("status") == "ok":
            latest[row["key"]] = row
    for row in sorted(latest.values(), key=lambda r: (by_version[r["rows"][0]["unit_version_id"]]["document_id"],
                                                      by_version[r["rows"][0]["unit_version_id"]]["source_start"], r["rows"][0]["start"])):
        if row.get("status") != "ok":
            gaps.extend({"unit_version_id": r["unit_version_id"], "start": r["start"], "end": r["end"], "reason": f"call_failed:{row.get('code')}"} for r in row["rows"])
            continue
        answers = {}
        for item in row["output"].get("results", []):
            if isinstance(item, dict) and isinstance(item.get("sentence"), str) and isinstance(item.get("norms"), list):
                answers.setdefault(item["sentence"], item["norms"])
        for index, target in enumerate(row["rows"], 1):
            unit = by_version[target["unit_version_id"]]
            norms = answers.get(f"S{index}")
            if norms is None:
                gaps.append({"unit_version_id": target["unit_version_id"], "start": target["start"], "end": target["end"], "reason": "missing_answer"})
                continue
            for number, norm in enumerate(norms[:MAX_NORMS_PER_SENTENCE]):
                norm = norm if isinstance(norm, dict) else {}
                claim_id = "kb:" + digest(canonical([row["key"], index, number]))[:16]
                claims.append({
                    "claim_id": claim_id, "kb_version": KB_VERSION, "document_id": unit["document_id"], "unit_id": unit["unit_id"],
                    "unit_version_id": unit["unit_version_id"],
                    "sentence": {"start": unit["source_start"] + target["start"], "end": unit["source_start"] + target["end"]},
                    "modality": norm.get("modality"), "modality_cue": norm.get("modality_cue"),
                    "slots": {name: norm.get(name) for name in LLM_SLOTS},
                    "extraction": {"run_id": run_id, "batch_key": row["key"], "sentence_index": index, "norm_index": number,
                                   "served_by": row.get("served_by"), "prompt": PROMPT_RUN},
                })
    return claims, gaps


def _derivation(source, output, raw_bytes, validator, inheritance):
    """The derivation record of a derived materialization; refuses an output that holds anything else."""
    record = {"derivation_version": DERIVATION_VERSION, "source_run": Path(source).as_posix(), "raw_sha256": digest(raw_bytes),
              "validator_version": validator, "inheritance_version": inheritance}
    if Path(output).resolve() == Path(source).resolve():
        raise ValueError("a derived materialization needs a new output directory, not the source run")
    manifest_path = Path(output) / "manifest.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text(encoding="utf-8")).get("derivation") != record:
            raise ValueError("output holds another run or derivation; use a new directory")
    elif Path(output).exists() and any(Path(output).iterdir()):
        raise ValueError("output must be a new, empty directory")
    return record


def materialize(bundle_units, output, *, source=None, validator=VALIDATOR_VERSION, inheritance=None):
    """Rebuild dk3.jsonl, validation.jsonl, dk4.jsonl and report.json from raw.jsonl (offline, deterministic).

    Without `source` the run in `output` is rebuilt in place, and only with the defaults (kb-validator-v3, no
    inheritance), so a run's own files always reproduce its first build. With `source` the raw answers of that run
    are materialized into `output`, a new directory, with the chosen validator and inheritance."""
    if validator not in VALIDATORS:
        raise ValueError(f"validator must be one of {sorted(VALIDATORS)}")
    if inheritance is not None and inheritance not in INHERITANCE:
        raise ValueError(f"inheritance must be one of {sorted(INHERITANCE)}")
    if inheritance is not None and validator == validator_v3.VALIDATOR_VERSION:
        raise ValueError("inherited slots quote the lead-in, which kb-validator-v3 rejects; use kb-validator-v4")
    if source is None and (validator != VALIDATOR_VERSION or inheritance is not None):
        raise ValueError("another validator or inheritance makes a derived knowledge base: give the source run and a new output directory")
    output = Path(output)
    origin = Path(source) if source is not None else output
    if not (origin / "raw.jsonl").exists():
        raise ValueError(f"{origin.as_posix()} has no raw.jsonl; materialize from the original knowledge-base run")
    raw_rows = read_jsonl(origin / "raw.jsonl")
    manifest = json.loads((origin / "manifest.json").read_text(encoding="utf-8"))
    derivation = _derivation(origin, output, (origin / "raw.jsonl").read_bytes(), validator, inheritance) if source is not None else None
    claims, gaps = _claims(bundle_units, raw_rows, manifest["run_id"])
    inherited = None
    if inheritance is not None:
        claims, inherited = INHERITANCE[inheritance](claims, bundle_units)
    results = VALIDATORS[validator](claims, bundle_units)
    accepted = {r["claim_id"]: r for r in results if r["decision"] == "accepted"}
    dk4 = [claim | {"evidence": accepted[claim["claim_id"]]["evidence"], "validation": validator}
           for claim in claims if claim["claim_id"] in accepted]
    if derivation is not None:
        write_json(output / "manifest.json", manifest | {"derivation": derivation})
    write_jsonl(output / "dk3.jsonl", claims)
    write_jsonl(output / "validation.jsonl", results)
    write_jsonl(output / "dk4.jsonl", dk4)
    write_jsonl(output / "gaps.jsonl", gaps)
    reasons = {}
    for result in results:
        for reason in result["reasons"]:
            code = reason.split(":", 1)[0]
            reasons[code] = reasons.get(code, 0) + 1
    check_counts = {name: {} for name in results[0]["checks"]} if results else {}
    for result in results:
        for name, value in result["checks"].items():
            check_counts[name][value] = check_counts[name].get(value, 0) + 1
    ok = [row for row in raw_rows if row.get("status") == "ok"]
    report = {"run_version": RUN_VERSION, "kb_version": KB_VERSION, "validator_version": validator,
              "batches_ok": len({r["key"] for r in ok}), "batch_errors": sum(1 for r in raw_rows if r.get("status") != "ok"),
              "sentences_without_answer": len(gaps), "dk3_claims": len(claims), "dk4_claims": len(dk4),
              "rejected": len(claims) - len(dk4), "checks": check_counts, "reasons": dict(sorted(reasons.items())),
              "cost_usd": round(sum(r.get("cost_usd") or 0 for r in ok), 4),
              "dk3_sha256": digest("".join(canonical(c) + "\n" for c in claims)), "dk4_sha256": digest("".join(canonical(c) + "\n" for c in dk4))}
    if derivation is not None:
        report["derivation"] = derivation
    if inherited is not None:
        report["inheritance"] = inherited
    if validator == validator_v4.VALIDATOR_VERSION:
        lead = [r["evidence"]["lead_in"] for r in accepted.values() if "lead_in" in r["evidence"]]
        values = {}
        for entry in lead:
            for name in entry["slots"] + (["modality_cue"] if entry["modality_cue"] else []):
                values[name] = values.get(name, 0) + 1
        report["lead_in_evidence"] = {"accepted_claims": len(lead), "values": dict(sorted(values.items()))}
    write_json(output / "report.json", report)
    return report


def start(bundle, output, model, effort, provider="claude-code", max_tokens=None):
    """Write the run manifest of a new run directory (or check it matches when resuming)."""
    output = Path(output)
    bundle = Path(bundle)
    units_sha = digest((bundle / "units.jsonl").read_bytes())
    manifest_path = output / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if (manifest["units_sha256"], manifest["model"], manifest["effort"], manifest.get("max_tokens")) != (units_sha, model, effort, max_tokens):
            raise ValueError("this run directory belongs to another bundle, model, effort or token limit; use a new directory")
        return manifest
    if output.exists() and any(output.iterdir()):
        raise ValueError("output must be empty or an earlier run of the same bundle")
    manifest = {"run_version": RUN_VERSION, "run_id": f"kb-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
                "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "bundle": bundle.as_posix(), "units_sha256": units_sha,
                "provider": provider, "model": model, "effort": effort, "max_tokens": max_tokens, "prompt": PROMPT_RUN, "system_sha256": digest(SYSTEM),
                "schema_sha256": digest(canonical(SCHEMA)), "ontology_version": ONTOLOGY_VERSION,
                "limitations": ["Model answers are not reproducible by re-running; raw.jsonl is the record",
                                "Only norms (obligation, prohibition, entitlement, permission) are extracted; definitions without a modal cue are left out",
                                "Accepted means passing the automatic validator named in report.json, not a legally verified norm"]}
    write_json(manifest_path, manifest)
    return manifest
