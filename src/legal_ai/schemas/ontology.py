"""Lexora ontology (`ontology-v1`): the concepts every layer names, declared once.

The ontology says what kinds of things exist (norm components, modalities, amendment
kinds, unit statuses, entity kinds) and how they relate (a norm HAS_ACTOR an Entity).
Rules that act on these concepts (which statuses retrieval drops, which cue words a
rule regex reads) are domain logic and stay in their modules. Storage formats stay in
`schemas/contract.py`.

Each tuple keeps the exact order its users relied on before ontology-v1: that order
reaches JSON schemas, prompts and run outputs, so a reorder is a new version.
Every subset is checked against the full set in tests/test_ontology.py.
"""

VERSION = "ontology-v1"

# Norm components: slot name -> (graph node kind, graph edge kind) in evidence-graph-v2.
SLOT_GRAPH = {
    "actor": ("Entity", "HAS_ACTOR"),
    "beneficiary": ("Entity", "HAS_BENEFICIARY"),
    "recipient": ("Entity", "HAS_RECIPIENT"),
    "counterparty": ("Entity", "HAS_COUNTERPARTY"),
    "action": ("Action", "HAS_ACTION"),
    "object": ("LegalConcept", "HAS_OBJECT"),
    "conditions": ("Condition", "HAS_CONDITION"),
    "exceptions": ("Exception", "HAS_EXCEPTION"),
    "quantities": ("Quantity", "HAS_QUANTITY"),
    "deadlines": ("Deadline", "HAS_DEADLINE"),
    "scope": ("Scope", "HAS_SCOPE"),
    "outcome": ("Outcome", "HAS_OUTCOME"),
    "references": ("ReferenceText", "HAS_REFERENCE_TEXT"),
}
# Every slot a contract claim may carry (1.0.0-pilot).
CLAIM_SLOTS = frozenset(SLOT_GRAPH)
# Slots of norm-rules-v2 claims and of reviewer curation in the review store.
NORM_SLOTS = ("actor", "action", "beneficiary", "recipient", "object", "outcome", "conditions", "exceptions", "quantities", "deadlines", "scope")
# Slots a model fills (norm-llm-v1) and the gold set is labelled with. No `scope`:
# the rules take it from the parent lead-in, not from the sentence itself.
LLM_SLOTS = ("actor", "action", "object", "beneficiary", "recipient", "conditions", "exceptions", "deadlines", "quantities", "outcome")
# Slots a sentence may inherit from its lead-in (claims-inherit-v1).
INHERITED_SLOTS = ("actor", "action", "outcome")
# Slots a question may require an answer to state (norm-query-v1).
QUERY_SLOTS = ("deadlines", "quantities", "conditions", "exceptions", "beneficiary", "outcome")

# Modalities a contract claim may carry. `definition` and `procedure` are reserved:
# no extractor produces them yet.
MODALITIES = {"obligation", "permission", "prohibition", "entitlement", "definition", "procedure", "unknown"}
# Modalities a model may assign (norm-llm-v1) and the gold set is labelled with.
LLM_MODALITIES = ("obligation", "prohibition", "entitlement", "permission", "unknown")
# Modalities a question may ask about; `any` means the question does not narrow it.
QUERY_MODALITIES = ("obligation", "prohibition", "entitlement", "permission", "any")
# Exact source words (casefolded) accepted as evidence for a modality. A cue is
# evidence of wording only; reviewers still confirm the legal reading.
MODALITY_CUES = {"obligation": {"phải", "có trách nhiệm", "có nghĩa vụ", "bắt buộc", "buộc", "chịu trách nhiệm"},
                 "prohibition": {"không được", "nghiêm cấm", "cấm", "bị cấm"},
                 "entitlement": {"có quyền", "được quyền", "được"},
                 "permission": {"có thể", "được"}}

# Entity kinds a reviewer may merge across one knowledge base.
ENTITY_KINDS = {"Entity", "LegalConcept"}

# What an amending unit does to its target (amendment-rules-v2) and how much of it.
AMENDMENT_KINDS = ("modify", "add", "repeal", "replace_phrase", "expire", "expire_document", "expire_subject")
AMENDMENT_SCOPES = ("unit", "own_text", "phrase")
# Validity of one unit on a date (unit-status-v1/v2).
UNIT_STATUSES = ("in_force", "not_yet_effective", "expired", "repealed", "amended", "unknown")
