import hashlib
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_ai.schemas import ontology as o  # noqa: E402


def plain(value):
    if isinstance(value, (set, frozenset)):
        return sorted(value)
    if isinstance(value, dict):
        return sorted((k, plain(v)) for k, v in value.items())
    return value


def fingerprint():
    text = repr([(n, plain(getattr(o, n))) for n in sorted(vars(o)) if n.isupper() and n != "VERSION"])
    return hashlib.sha256(text.encode()).hexdigest()[:16]


class OntologyTests(unittest.TestCase):
    def test_slot_subsets_stay_inside_the_claim_slots(self):
        for name in ("NORM_SLOTS", "LLM_SLOTS", "INHERITED_SLOTS", "QUERY_SLOTS"):
            subset = getattr(o, name)
            self.assertEqual(len(subset), len(set(subset)), name)
            self.assertLessEqual(set(subset), o.CLAIM_SLOTS, name)
        self.assertLessEqual(set(o.LLM_SLOTS), set(o.NORM_SLOTS))
        self.assertEqual(set(o.NORM_SLOTS) - set(o.LLM_SLOTS), {"scope"})

    def test_modality_subsets_stay_inside_the_contract(self):
        self.assertLessEqual(set(o.LLM_MODALITIES), o.MODALITIES)
        self.assertLessEqual(set(o.QUERY_MODALITIES) - {"any"}, o.MODALITIES)
        self.assertLessEqual(set(o.MODALITY_CUES), set(o.LLM_MODALITIES))

    def test_graph_kinds_cover_entity_kinds(self):
        self.assertLessEqual(o.ENTITY_KINDS, {kind for kind, _ in o.SLOT_GRAPH.values()})
        self.assertEqual(len({edge for _, edge in o.SLOT_GRAPH.values()}), len(o.SLOT_GRAPH))

    def test_frontend_slot_order_uses_ontology_slots(self):
        source = (ROOT / "frontend/src/lib/roles.ts").read_text(encoding="utf-8")
        block = re.search(r"SLOT_ORDER = \[(.*?)\]", source, re.S).group(1)
        self.assertLessEqual(set(re.findall(r"'(\w+)'", block)), o.CLAIM_SLOTS)

    def test_slot_names_and_run_records_follow_the_ontology(self):
        from legal_ai.evaluation import extraction_gold, kb_run, rejection_audit, retrieval_run
        from legal_ai.glossary import GLOSSARY
        self.assertEqual(rejection_audit.SLOT_NAMES, {name: GLOSSARY[name]["term"] for name in o.LLM_SLOTS})
        for module in (kb_run, retrieval_run, extraction_gold):
            self.assertEqual(module.ONTOLOGY_VERSION, o.VERSION, module.__name__)

    def test_any_change_to_the_concepts_needs_a_new_version(self):
        # Update the pin together with VERSION when the ontology changes on purpose.
        self.assertEqual((o.VERSION, fingerprint()), ("ontology-v1", "e16788c1cc7dfd88"))


if __name__ == "__main__":
    unittest.main()
