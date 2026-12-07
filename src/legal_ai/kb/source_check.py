"""Re-check one document of a knowledge base against a fresh vbpl.vn snapshot (`source-check-v1`).

A knowledge base keeps the text its reviewers approved; the law moves on. `compare` takes the normalized text and
official metadata of a newly fetched snapshot and reports, without changing the base:

- the effect status vbpl.vn reports now, and whether the document has ended (status "Hết hiệu lực toàn bộ" or an
  end date on or before the check date) or partly ended ("Hết hiệu lực một phần", which vbpl.vn does not break down);
- every legal unit of the document whose approved text no longer appears verbatim in the fresh text, and the
  approved claims drawn from those units, which a reviewer must look at again.

Unit text is compared as a plain substring of the fresh normalized text: an excerpt imported from vbpl.vn copies
every character from that same normalized text, so an unchanged unit always matches.
"""

from urllib.parse import urlsplit

from legal_ai.ingestion.vbpl_api import parse_reference
from legal_ai.normalization.text import normalize

VERSION = "source-check-v1"
ENDED, PARTLY_ENDED = "HHL", "HHL1P"


def vbpl_reference(source_url):
    """The vbpl.vn document ID behind a base document's source URL; uploads and other hosts cannot be re-checked."""
    host = urlsplit(source_url or "").hostname
    if host not in {"vbpl.vn", "www.vbpl.vn"}:
        raise ValueError("Văn bản này không lấy từ vbpl.vn nên không kiểm tra lại tự động được")
    return parse_reference(source_url)


def compare(graph, document_id, fresh_text, metadata, today, approved):
    """`approved(node)` tells approved claims apart; `today` is an ISO date string."""
    text = normalize(fresh_text.lstrip("﻿"), "vbpl/source.txt")["text"]
    units = [n["payload"] for n in graph["nodes"] if n["kind"] == "LegalUnit" and n["payload"]["document_id"] == document_id]
    if not units:
        raise ValueError("Không tìm thấy văn bản này trong phiên bản hiện tại của kho")
    changed = sorted(u["unit_version_id"] for u in units if u["text"] not in text)
    status = metadata.get("effect_status") or {}
    end = metadata.get("effective_to")
    return {"version": VERSION, "checked_at": today, "effect_status": status.get("name"),
            "effective_to": end, "ended": status.get("code") == ENDED or bool(end and end <= today),
            "partly_ended": status.get("code") == PARTLY_ENDED, "units_checked": len(units),
            "changed_unit_versions": changed, **flagged(graph, changed, approved)}


def flagged(graph, changed_versions, approved):
    """The units of `graph` whose exact text vbpl.vn no longer has, and the approved claims built on them.

    Unit versions are content-addressed, so a later revision that still carries the old text keeps its flags, while
    a re-imported unit (new text, new version ID) drops them."""
    changed = set(changed_versions)
    units = {n["payload"]["unit_version_id"]: n["payload"] for n in graph["nodes"]
             if n["kind"] == "LegalUnit" and n["payload"]["unit_version_id"] in changed}
    claims = []
    for node in graph["nodes"]:
        hit = [units[v] for v in node["payload"].get("source_unit_version_ids", []) if v in units] if approved(node) else []
        if hit:
            claims.append({"id": node["id"], "label": node["label"], "unit_id": hit[0]["unit_id"]})
    return {"changed_units": [u["unit_id"] for u in units.values()], "claims": claims}
