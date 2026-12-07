"""Statute text at a date for readers (`statute-lookup-v1`): one Article of a frozen bundle with each unit's status
(`kb.validity`, unit-status-v2) and, for amended units, the amending text from the same corpus.

Nothing here is a judgment of the team: statuses come from the document dates vbpl.vn reported and the
amendment-rules-v2 edges, which are rule output that still needs human review. Edges whose target is outside the
corpus are not shown, so an Article with no change listed may still have been changed by a document not in it.
"""

from pathlib import Path

from legal_ai.common.io import read_jsonl
from legal_ai.kb.amendments import edge_phrases
from legal_ai.kb.validity import STATUS_VERSION, Validity

VERSION = "statute-lookup-v1"


class StatuteLookup:
    def __init__(self, bundle_dir, edges_dir=None):
        bundle = Path(bundle_dir)
        documents = read_jsonl(bundle / "documents.jsonl")
        self.units = read_jsonl(bundle / "units.jsonl")
        edges = read_jsonl(Path(edges_dir) / "edges.jsonl") if edges_dir else []
        self.validity = Validity(documents, self.units, edges)
        self.documents = {d["document_id"]: d for d in documents}
        self.by_id = {u["unit_id"]: u for u in self.units}
        self.order = {u["unit_id"]: i for i, u in enumerate(self.units)}
        self.articles = {}
        for unit in self.units:
            if unit["unit_type"] == "article":
                self.articles.setdefault(unit["document_id"], {}).setdefault(unit["label"], unit["unit_id"])
        self.source = {"bundle": bundle.name, "edges": Path(edges_dir).name if edges_dir else None}

    def catalog(self):
        """Documents with their dates and Article labels in statute order."""
        return [{"document_id": doc_id, "title": doc.get("title") or doc_id, "effective_from": doc.get("effective_from"),
                 "effective_to": doc.get("effective_to"), "articles": list(self.articles.get(doc_id, {}))}
                for doc_id, doc in sorted(self.documents.items(), key=lambda item: item[1].get("title") or item[0])]

    def _edge(self, edge):
        amending = self.documents.get(edge["amending_document_id"], {})
        return {"kind": edge["kind"], "effective_from": edge["effective_from"], "instruction": edge["instruction"]["text"],
                "amending_document_id": edge["amending_document_id"], "amending_title": amending.get("title"),
                "phrases": [{"old": old, "new": new} for old, new in edge_phrases(edge)] if edge["kind"] == "replace_phrase" else []}

    def article(self, document_id, label, as_of):
        """Every unit of one Article at `as_of` (ISO date), and the dates on which the Article or its document changed."""
        if document_id not in self.documents:
            raise KeyError(f"Không có văn bản {document_id}")
        article_id = self.articles.get(document_id, {}).get(label)
        if not article_id:
            raise KeyError(f"Văn bản này không có Điều {label}")
        ids = [article_id] + sorted(self.validity._descendants(article_id), key=self.order.__getitem__)
        units, dates = [], set()
        for unit_id in ids:
            unit = self.by_id[unit_id]
            for edge in self.validity.edges.get(unit_id, []):
                dates.add(edge["effective_from"])
            replacements = [{"unit_id": uid, "document_id": self.by_id[uid]["document_id"], "full": full, "text": self.by_id[uid]["text"]}
                            for uid, full in self.validity.replacements(unit_id, as_of)]
            units.append({"unit_id": unit_id, "unit_type": unit["unit_type"], "label": unit["label"], "text": unit["text"],
                          "status": self.validity.status(unit_id, as_of), "replacements": replacements,
                          "changes": [self._edge(e) for e in self.validity.applying_edges(unit_id, as_of)]})
        document = self.documents[document_id]
        dates |= {d for d in (document.get("effective_from"), document.get("effective_to")) if d}
        return {"version": VERSION, "status_version": STATUS_VERSION, "as_of": str(as_of), "document_id": document_id,
                "title": document.get("title") or document_id, "effective_from": document.get("effective_from"),
                "effective_to": document.get("effective_to"), "label": label, "units": units, "dates": sorted(dates)}
