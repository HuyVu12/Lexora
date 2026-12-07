# Chapter 3. Product Design and Development

This chapter describes how Lexora is designed and built.
It follows the system from architecture and data analysis through the knowledge-base construction pipeline to retrieval, the web application and the technologies used.
Two design rules run through the whole chapter.
Every claim in the knowledge base must be traceable to an exact quote with character offsets and a SHA-256 hash of the normalized source text.
Everything a machine produces stays in a review-only state until a person approves it, and no output is presented as a verified legal fact.

## 3.1. Product Overview

Lexora is a thesis-scale pilot of a question answering system for Vietnamese labor law.
Its target users are corporate legal and HR staff, who either review the knowledge (reviewers) or consult it (readers).
The product is built around one idea: instead of retrieving raw text chunks, the system first organizes the law into a knowledge base of norms, and every norm carries the exact quotes it was derived from.
A norm is one rule of conduct stated in one sentence of a legal text, for example "the two parties may conclude a labor contract orally for a contract shorter than one month, except in the cases listed".

The system serves two purposes that share the same core code.

**Product mode.**
A reviewer imports a legal text, lets the machine split it into norms, and decides on every norm; each publication creates an immutable revision of a knowledge base.
Readers then ask questions in a chat that retrieves only the evidence of approved norms and cites it.

**Research mode.**
The same pipeline feeds a controlled comparison of four representations of the corpus, DK1 to DK4: fixed-token chunks (DK1), structural leaf units (DK2), an LLM-extracted knowledge base before validation (DK3) and the same knowledge base after automatic validation (DK4).
The results are reported in Chapter 4.

The minimum viable product, frozen on 27 November 2026, contains pinned-snapshot import, structure parsing, norm extraction, human review with publication of revisions, cited chat over approved evidence, a knowledge graph view, the research tools and role-based accounts.
It runs on a local machine first and is also deployed on a small cloud VM for annotators (Section 4.1).
Since early November 2026 the web layer, the interface and the graph view were migrated to a production-style stack, while the core pipeline remains standard-library Python for reproducibility.

## 3.2. System Architecture

@fig:architecture shows the overall architecture.
The system is a modular monolith with six layers; there are no microservices and no graph database.

![Overall architecture of Lexora: ingestion, normalization, units, extraction, validation, human review, knowledge-base revisions, retrieval, answer generation and the web application.](figures/fig-architecture.png){#fig:architecture}

**Core pipeline (`src/legal_ai/`).**
Standard-library Python only: snapshots, parsing, the data contract, extraction, the knowledge graph and retrieval.
Keeping the core free of third-party packages makes every number in this report reproducible from pinned inputs.

**Research layer.**
Corpus versions, question sets, gold sets, index builders and evaluation runners; each run writes to a new directory, so earlier results are never overwritten.

**Web layer (`src/legal_ai/web/`).**
FastAPI with Pydantic request models; it adds accounts, roles, sessions and security gates and serves the built single-page application.

**User interface (`frontend/`).**
Svelte 5 with SvelteKit and TypeScript, built as a static single-page application and served by FastAPI, bilingual (Vietnamese and English).

**Storage.**
One SQLite file per workspace holds the review, account, corpus, question, gold, audit and operations stores (Section 3.3.2); the offline document catalog is a separate file, and experiment artifacts are plain files.
PostgreSQL is deferred until after the MVP freeze.

**Model providers.**
All model calls go through narrow provider classes for Claude Code (no tools, no session, a JSON schema) or the 9Router gateway.
Each instance uses exactly one model, has a call budget, never retries or falls back, and logs every call; every use of the network or of a model requires an explicit approval flag.

In the construction direction, a source document becomes a snapshot, normalized text, units, candidate norms, validated norms and finally a published revision after review.
In the query direction, a question is matched to evidence, packed into a bounded context and answered with citations that are checked against the supplied evidence.

## 3.3. System Analysis and Design

### 3.3.1. Actors and Use Cases

The application has four roles.
Accounts are created by an administrator; there is no self sign-up.
@tbl:actors lists the actors and their main use cases, and @fig:usecase shows them in a use-case diagram.

Table: Actors and main use cases {#tbl:actors}

| Actor | Main use cases | Restrictions |
|---|---|---|
| Reader | Ask questions over published knowledge bases; open the cited source passage; rename or hide own chats | Sees only published bases and own chats |
| Reviewer | Everything a reader does; import sources; review, edit and decide norms; publish revisions; use the research tools | Publication records the reviewer's name and reason |
| Administrator | Everything a reviewer does; manage accounts and roles | Cannot change model-call limits |
| Developer (monitoring) | Everything a reader does; view model calls, usage and experiment results; set limits and switches | Sees counts and metadata only, never question or answer text |

![Use-case diagram of Lexora for the four actors: reader, reviewer, administrator and developer.](figures/fig-usecase.png){#fig:usecase}

The research tools (corpus management, question labelling, gold labelling and the rejection audit) are used by reviewers, here the two authors acting as annotators.
A reader never sees a norm that has not been approved.

### 3.3.2. Data Model

The data model is summarized in @fig:datamodel.

![Data model: document, unit, evidence, claim, review decision, knowledge-base revision and chat session.](figures/fig-datamodel.png){#fig:datamodel}

**Data contract `1.0.0-pilot`.**
Data moves between pipeline steps as JSONL records of four kinds.
A document record holds the identifier, source URL and access time, the SHA-256 of the source, effective dates and legal status.
A unit record holds a stable identifier such as `45-2019-qh14/chapter-iii/section-1/article-14/clause-2`, the unit type, the parent, the character range, the text and the SHA-256 of the normalized text.
An evidence record holds a verbatim quote, its start and end offsets (Unicode characters, half-open interval) and the hash of the normalized text.
A claim record holds the norm itself: modality and cue, typed slots, the source sentence, an evidence row per slot, extraction metadata, validation result and review state.
The contract validator checks the schema, that every reference exists, and that the quote equals `unit.text[start:end]` and the hash matches, so a citation with a wrong offset or hash is blocked even when the answer looks plausible.

**Review store `kb-store-v1`.**
It holds several knowledge bases.
Each knowledge base is a chain of immutable revisions that record the reviewer and the reason.
A draft targets either a new knowledge base or the current revision of an existing one.
Review decisions are saved one by one, and an edited claim keeps the machine version unchanged and adds a curated layer, so the original extraction is never overwritten.
Chat sessions are bound to the current revisions of one to five knowledge bases, and private bases are never sent to an external model.

**Corpus store `corpus-store-v1`.**
Research corpora consist of immutable document rows and frozen, numbered versions with a bundle hash; a version can be moved between machines with the same identifier and hash.

**Question store `questions-store-v1`.**
A question set is bound to one frozen corpus version.
Each question has an origin (human or model), a paraphrase family, a type, the expected behaviour (answer or refuse) and the relevant unit identifiers.
The store computes Cohen's kappa and Dice agreement between annotators, supports adjudication and freezes the set with a stratified development and held-out split by paraphrase family.
The gold store and the audit store follow the same pattern.

**Operations store `ops-store-v1`.**
It records model-call metadata (feature, model, account, tokens, cost, duration, outcome), usage events, limits and switches, and never stores prompts, questions or answers.

### 3.3.3. Review Workflow

The review workflow turns a draft into a published revision in five steps.

1. **Import.** A source comes from the local catalog, a single vbpl.vn link, an uploaded file (TXT, HTML, DOCX or a PDF with a text layer) or pasted text.
2. **Parse and extract.** The text is normalized and parsed into units. Norms are proposed by rules (`norm-rules-v2`) or, for public knowledge bases only, by a language model (`norm-llm-v1`) in a background thread.
3. **Decide.** The reviewer decides on every claim. The list can be filtered to claims that need attention and supports batch approval within one article. To edit a slot, the reviewer selects the exact phrase in the source text, and the server checks the quote, offsets and hash; free typing into a slot is not allowed.
4. **Close coverage gaps.** Every leaf sentence without a claim is a coverage gap. The reviewer must either add a claim (`manual-v1`) by selecting quotes or record that the sentence contains no norm.
5. **Publish.** Publication is enabled only when every claim has a decision and every gap is closed. It creates a new immutable revision with the reviewer and the reason.

If the target knowledge base received a new revision after a draft was created, the draft is stale and publication fails with HTTP 409 instead of overwriting.
Saved decisions are kept, so the reviewer can rebase and continue.

## 3.4. Data Collection and Preparation

@fig:pipeline gives an overview of the construction pipeline that Sections 3.4 to 3.7 describe.

![Knowledge-base construction pipeline from a pinned snapshot to a published revision.](figures/fig-pipeline.png){#fig:pipeline}

**Sources.**
Documents come from the National Legal Document Database (vbpl.vn) through the public JSON gateway that the site itself uses.
Each document is stored as an immutable snapshot with its official metadata (including effect status), the access time and the SHA-256 of the content.
A document is fetched only on explicit request, one at a time; the search pages of vbpl.vn are never automated.
An offline catalog (`catalog-v1`, SQLite FTS5 over accent-folded titles and numbers, built from two open datasets) is used only to find documents; the effect status always comes from the fetched snapshot.

**Experiment scopes.**
The experiments use two frozen scopes that are reported separately (@tbl:scopes).

Table: The two frozen experiment scopes {#tbl:scopes}

| Scope | Content | Used for | Knowledge-base model |
|---|---|---|---|
| v1 (`veaeaad4a6edc`) | 5 documents, 94 articles, 617 units | Lookup question set (152 questions), extraction gold set | gpt-oss-120b |
| v3 (`v48feefc6d53b`) | 14 documents, whole texts | Hard sets (cases, conflict, complex) and validity set | Claude Sonnet 5.5 |

Scope v1 covers the Labor Code 2019 (Law No. 45/2019/QH14; contracts, probation, termination, wages, working time, discipline and effect), Decrees 145/2020, 293/2025 and 12/2022, and Circular 10/2020/TT-BLDTBXH.
The 94 articles fit the labelling capacity of two annotators.
Scope v3 was frozen on 11 November 2026 and holds the whole texts of the Labor Code, Decrees 145/2020, 12/2022, 293/2025, 135/2020, 152/2020, 70/2023, 219/2025 and 283/2026 (which replaces Decree 12/2022), Circular 10/2020 and three Laws (Social Insurance 41/2024, Employment 74/2025, Occupational Safety and Health 84/2015), plus the articles of Law 41/2024 that amend other laws.
The two scopes are never compared on DK3 and DK4.

**Normalization.**
All evidence offsets anchor to the normalized text, so the rule is fixed and named (`nfc-newlines-v1`: Unicode NFC and unified line endings); any change would invalidate stored offsets and creates a new version.

**Structure parsing.**
The parser (`lexora-parser-v2`) splits a text into chapters, sections, articles, clauses and points, each a unit with a stable identifier; an article unit keeps only its heading and lead sentence.
Version 2 handles quoted text inside amending provisions, misspelled article headings and appendices after the last article.
The parser report is shown to the reviewer.
Some formulas in Decree 145/2020 are images and therefore absent from the text.

**Corpus versions.**
A corpus is frozen into a numbered version with a bundle hash; question sets, gold sets and runs refer to exactly one version.

**Cross-references and amendments.**
Explicit references between articles are detected conservatively (`explicit-article-ref-v1`): a reference whose target is outside the loaded scope or ambiguous keeps an explicit status and is never invented.
Amendment relations are extracted from the amending documents by rules, without a model (`amendment-rules-v2`, edges built from pinned snapshots).
An edge has a kind (such as modify, add, repeal or expire), a scope, the exact instruction it comes from, a target unit when one can be resolved, and the effective date of the amending document.
In scope v3 the rules found 100 edges, of which 37 resolve to units in the corpus; the others stay with a status and a reason.
These edges are machine output that needs human review; their use is described in Sections 3.7 and 3.8.

## 3.5. Knowledge Schema and Ontology

The ontology is the shared vocabulary that every part of Lexora uses (`ontology-v1`, single source `schemas/ontology.py`).
It covers norm components, modalities, entity types, amendment kinds and validity statuses, and any change, including the order of its elements, creates a new version because the order enters schemas, prompts and run outputs.

**The norm.**
The central unit of knowledge is the norm.
@tbl:slots lists its components.
Every component is a verbatim span copied from the sentence, with offsets, so a person or a program can check that it exists in the source.

Table: Norm components (slots) and modality {#tbl:slots}

| Component | Meaning |
|---|---|
| Modality | Obligation, prohibition, entitlement, permission, or unknown, with the cue word in the sentence ("phải", "không được", "có quyền", "có thể") |
| Actor | The party bearing the duty or holding the right |
| Action, object | What must, may or must not be done, and what it acts on |
| Beneficiary, recipient | The party who benefits, receives work or money |
| Conditions, exceptions | When the norm applies, and the cases where it does not |
| Deadlines, quantities | Time limits; numbers, amounts, rates |
| Outcome | The legal consequence, for example a fine |

The model and the gold set use five modalities (obligation, prohibition, entitlement, permission, unknown); the contract also reserves definition and procedure, which no extractor produces yet.
The accepted cue words are fixed in the code and shared with the validator.
Actor, action and outcome can be inherited from the lead-in of the parent unit (Section 3.6).

@fig:norm shows one real norm from the corpus: Article 14, Clause 2 of the Labor Code.
The clause reads "Hai bên có thể giao kết hợp đồng lao động bằng lời nói đối với hợp đồng có thời hạn dưới 01 tháng, trừ trường hợp quy định tại khoản 2 Điều 18, điểm a khoản 1 Điều 145 và khoản 1 Điều 162 của Bộ luật này."
The actor is "Hai bên" (offsets 3 to 10 in the unit), the modality cue is "có thể" (11 to 17, permission), the action is "giao kết hợp đồng lao động bằng lời nói" (18 to 57), the condition is "đối với hợp đồng có thời hạn dưới 01 tháng" (58 to 100) and the exception starts at "trừ trường hợp quy định tại khoản 2 Điều 18" (102 to 206).
The claim is anchored to the unit version and the SHA-256 of the normalized unit text.

![One norm with its slots, each anchored to an exact quote with character offsets and the source hash.](figures/fig-norm-example.png){#fig:norm}

**Mapping to entities and relations.**
The proposal states the first research question in terms of entities and relations.
In Lexora, entities are the values of the actor, object, recipient and beneficiary components, and a typed relation is the norm itself, with conditions, exceptions, deadlines, quantities and outcomes as attributes.
Structural relations and cross-references are explicit edges.
Extraction quality is measured at two levels: per component, which corresponds to entities, and per whole norm, which corresponds to relations (Section 4.4).

**Validity statuses.**
A unit on a given date has one of six statuses: in force, not yet effective, expired, repealed, amended, or unknown.
The status is a deterministic function of the document dates reported by vbpl.vn and of the amendment edges (`unit-status-v2`), computed per unit, so a parent is not marked amended only because one child changed.

**Review state.**
Every machine-generated norm is `needs_review` until a reviewer decides.

## 3.6. Knowledge Extraction

**Rule baseline.**
The rule set `norm-rules-v2` recognizes modality cue words and common sentence patterns and fills the components.
Sentences with a normative cue that do not match a pattern become cue-sentence candidates for the reviewer.
It is the baseline for RQ1.

**LLM extraction.**
The prompt `norm-llm-v1` sends the sentences of one article, each labelled S1, S2 and so on, with the lead-in of the parent unit as context.
The model returns norms per sentence under three constraints: every value must be copied verbatim as one contiguous span of the sentence, an absent component stays empty, and all text in the request is data, not instructions.
The code then keeps only values it can locate exactly in the sentence, with their offsets; anything else is dropped before validation.
Every run records the model, prompt, raw answers, tokens and time, and an interrupted run resumes without repeating finished batches.

**Models per scope.**
For scope v1 the team compared seven models with the same prompt and settings.
gpt-oss-120b, an open-weight model reached through 9Router, was chosen because it answered all 577 sentences with no call errors and most of its rejected norms were genuine errors, and because the proposal prefers open models; the choice was not based on the gap between DK3 and DK4, which would bias the result.
The scope v1 run used 95 article batches and produced 416 norms.
For scope v3, 863 batches were extracted with Claude Sonnet 5.5 through Claude Code at a recorded cost of 16.97 USD, producing 4,933 norms.
The extraction model per scope is a stated design choice, and the two knowledge bases are not compared with each other.

**Lead-in inheritance.**
Legal lists put the actor, the sanction or the modal cue in the lead-in of a clause (for example a fine of 500,000 to 1,000,000 dong "on an employer who commits one of the following acts:"), so a point under it has no actor or outcome of its own.
The rule `claims-inherit-v1` fills empty actor, action and outcome components of a point from the lead-in of its parent when a fixed rule finds a verbatim value there.
Each inherited component keeps its own evidence row pointing to the parent text, so inheritance is visible and removable.

**Deterministic rebuild.**
DK3 and DK4 are derived offline from the stored raw answers (`kb-materialize`), so changing the validator or the inheritance rule never requires a new model call and the source run is never modified.

## 3.7. Knowledge Validation

**Automatic validator.**
The validator checks each norm against its source and returns pass, fail, not applicable or unverified per check (@tbl:validator).
A norm is accepted into DK4 when no check fails.
Accepted means that the norm passed these checks; it does not mean that the norm is legally correct.

Table: Checks of the automatic validator {#tbl:validator}

| Check | What it tests | Rejects when |
|---|---|---|
| V1 schema | Fields, types, valid modality, value length | A field is missing, mistyped or too long |
| V2 integrity | Unit and version exist, sentence lies inside the unit | A reference is broken |
| V3 evidence | Every component is a verbatim quote | A value is not found verbatim |
| V4 modality | The cue word is in the sentence and belongs to the modality | The cue is absent or belongs to another modality |
| V7 duplicate | No identical norm from the same sentence | A duplicate exists |

A norm without a modality cue, typically a point in a list, is marked unverified, not rejected.
Version `kb-validator-v3` was tuned after looking at pilot outputs and before any measurement: version 1 rejected 13 of 14 norms in a trial and version 2 still rejected 132 of 450.
This is recorded in the decision log and listed as a limitation.
Version `kb-validator-v4`, used in the main run, adds one rule: a value that is not verbatim in the sentence but is verbatim in the lead-in of the parent unit is accepted, with evidence that points to the lead-in, including a modal cue.
The reason is that 136 of 181 evidence rejections of version 3 in scope v3 were such lead-in values; with this rule and inheritance, rejected norms of the scope v3 knowledge base fell from 219 to 86.

**Unit-level validity in DK4.**
Under the design chosen on 22 November 2026, DK2 filters only by the document-level dates reported by vbpl.vn, the amendment edges are knowledge of DK3 (unchecked), and checking unit status at the question date is part of the validation of DK4.
In DK4, units that are expired, repealed or not yet in force at the question date are dropped, and an amended unit is replaced by its amending unit or annotated.
A question without a date is read as asked on the freeze date of corpus v3, 11 November 2026.
Known limits are stated: an instruction with its own effective date is not detected, subject-based expiry statements stay unresolved, and a document marked "partly expired" without an edge for the expired part stays in force at unit level.

**Measuring validation.**
Two measurements are used: error injection (`error-injection-v1`), which corrupts clean DK4 norms with twelve kinds of errors and counts how many are rejected, and a blinded rejection audit (`rejection-audit-v1`) of 104 norms (80 rejected, 24 kept) that two annotators label.
Both are described in Section 4.3 and reported in Section 4.5.
The validator is designed to catch technical errors, not semantic ones, and it does not test contradictions between documents.

## 3.8. Retrieval and Answer Generation

**Four conditions.**
The four conditions share the corpus, the question sets, the retrieval configuration, the packing rule, the generator and the grading; they differ only in the representation that is indexed and shown (@tbl:conditions and @fig:conditions).

Table: The four representations {#tbl:conditions}

| Condition | Indexed record | Source of the records |
|---|---|---|
| DK1 | Fixed chunk of 128 tokens with 21 tokens overlap | Continuous text |
| DK2 | One leaf unit (point, clause or undivided article) with document name, path and lead-in | Parser |
| DK3 | The DK2 record plus the lines of every norm of the unit, unvalidated | LLM knowledge base |
| DK4 | The DK2 record plus only the norms accepted by the validator | Validated knowledge base |

![The four representations DK1 to DK4 side by side for the same passage.](figures/fig-conditions.png){#fig:conditions}

In DK3 and DK4 the generator sees only the part of a norm line that is not already in the source text, and the reference graph adds up to two resolved neighbours per source record.
In scope v3, DK3 also follows the amendment edges as relations, while DK4 follows only edges that are dated and effective at the question date and then applies the unit status.
DK1 and DK2 both filter at document level by vbpl.vn dates, so that the DK1 to DK2 comparison isolates the effect of chunking.

**Retrieval.**
All conditions use the same hybrid retrieval.
BM25 over the Vietnamese syllable tokenizer (`lexora-syllable-v1`, k1 = 1.2, b = 0.75) [@robertson2009bm25] and dense similarity with BGE-M3 [@chen2024bgem3] (revision `5617a9f`, run locally) each return 100 candidates, which are fused by reciprocal rank fusion [@cormack2009rrf]:

$$ RRF(d) = Σ_r 1 / (k + rank_r(d)) $$

Here d is a candidate record, r ranges over the two rankers, rank_r(d) is the position of d in ranker r, and k = 60.
The first 30 records of the fused ranking are rescored by a cross-encoder reranker, Qwen3-Reranker-0.6B [@zhang2025qwen3], and the rest keep their order.
Under a rule declared in advance, two candidate rerankers raised leaf recall at 3,000 tokens by 0.015 and 0.016 on the development questions, within the noise between them, and Qwen3-Reranker-0.6B was kept.
The method is the same for all conditions.

**Context packing.**
The retrieved records fill a budget of 3,000 tokens (`pack-article-v1`).
DK1 is always packed as a flat list.
For DK2 to DK4 the mode P3 groups records per article in order of first appearance, prints the document title, path and lead-in once per group, nests points under their clause lead, and adds unranked sibling leaves of the first three articles within 400 tokens per group.
Each leaf keeps its own block identifier so a citation reaches the clause or point, and packing never re-ranks or changes a record's text.
P3 raised leaf recall of DK2 over the earlier mode P2 on the development questions (0.620 against 0.588 with model-drafted labels); a variant P4 was not adopted because it stayed below the declared threshold.

**Answer generation.**
Packed records receive block identifiers E01, E02 and so on.
The prompt `answer-v4` instructs the model to use only the supplied passages, to give each statement the identifiers of its supporting passages, to keep conditions, exceptions and negations, to avoid claiming that a text is in force unless a passage says so, and to return one of four statuses: answered, partial, insufficient evidence, out of scope.
Passages and questions are treated as data.
A citation gate runs after the model: statements without a valid passage identifier are removed, and if none remains the answer is downgraded to insufficient evidence.
The generator and judge models of the main run are given in Section 4.2.

**Fair comparison.**
Before RQ3 is reported, the `preflight` tool checks that the four conditions use the same bundle, questions, retrieval configuration and embedding, that DK4 is a subset of DK3 from the same extraction run, and that answer runs share model, prompt and token limit.
The primary metric and the statistics are defined in Section 4.2.

**Designs that were tried and not adopted.**
Several additions were tested under rules declared in advance and left out of the main design: retrieval keys for knowledge-base records (the model-written variant missed its gate at a cost of 14.38 USD), a larger graph expansion and norm-slot query analysis for enumeration questions (a negative pilot result).

## 3.9. Web Application

**Stack and security.**
FastAPI serves the static SvelteKit build and injects the POST token into the page.
Passwords are hashed with scrypt, sessions use HttpOnly SameSite=Strict cookies whose tokens are stored only as SHA-256 digests with expiry, and an account is locked after five failed logins.
Every write needs the per-process POST token and passes Host and Origin checks; requests have a size limit, responses carry a content security policy, and request logging is disabled.
Role checks are applied per route, and model-call logs hold metadata only.

**Cited chat over approved evidence.**
A chat session pins the current revisions of one to five knowledge bases.
Retrieval uses only the evidence of claims whose review decision is approved, not whole units that may contain rejected sentences.
Lexical retrieval is accent-insensitive BM25.
A grounding gate rejects passages that share too few content words with the question; on a hand-written check set it raised refusals of out-of-scope questions from 1 of 20 to 13 of 20 while all 25 in-scope questions still had grounds (a technical check on one annotator's labels, not a research result).
The default answer mode is extractive: the system returns the exact source passages.
An opt-in LLM mode asks a model for statements with citation identifiers and rejects citations outside the supplied bundle; it is blocked for private knowledge bases and does not prove legal entailment, so the reader must still check the evidence.
Each citation opens the quote inside the original unit.

**Semantic search option.**
A user can turn on search by meaning.
Approved passages and the question are embedded with BGE-M3 and ranked together with BM25 by reciprocal rank fusion, only when every bound base is public.
Vectors are computed in the background and cached, and any embedding failure falls back to BM25.

**Review and research tools.**
The reviewer screens are the import page, the claim review workbench with selection of exact quotes, coverage gaps and a preview of the change, and the knowledge graph view.
The research area has corpora, question sets, gold labelling, the rejection audit and a results page.
Annotators work on separate accounts and do not see information that could bias labels, such as which model produced a norm.

**Monitoring and guidance.**
The developer role opens a monitoring page with model calls, tokens, cost, error rates and alerts, and sets per-feature daily limits; a blocked call is refused before it is sent.
Pages carry a collapsible guide behind a "?" button, glossary tooltips and step-by-step tours that never save, approve or publish.
All interface strings exist in Vietnamese and English in typed dictionaries, so a missing translation fails the build.
The deployment on the GCP VM is described in Section 4.1.

## 3.10. Technologies Used

@tbl:tech summarizes the technologies by layer.
The core uses only the Python standard library, every third-party package was approved before installation, and no LangChain, LlamaIndex or graph database is used.

Table: Technologies used {#tbl:tech}

| Layer | Technology | Purpose |
|---|---|---|
| Core pipeline | Python 3.11+, standard library | Reproducible ingestion, parsing, validation, retrieval |
| Storage | SQLite, JSONL files | Local stores for knowledge bases, corpora, questions, accounts, operations |
| Web service | FastAPI, Pydantic | API, roles, security gates, static serving |
| User interface | Svelte 5, SvelteKit 3, TypeScript | Single-page application, typed bilingual dictionaries |
| Graph and motion | Cytoscape.js, animejs, View Transitions API | Knowledge graph view, restrained motion |
| Lexical retrieval | BM25 with a Vietnamese syllable tokenizer | Baseline ranker, product chat |
| Dense retrieval | BGE-M3, run locally or on a Lightning Studio CPU | Semantic search and hybrid retrieval |
| Reranking | Qwen3-Reranker-0.6B | Rescoring of the top 30 candidates |
| Extraction models | gpt-oss-120b through 9Router; Claude Sonnet 5.5 through Claude Code | Norm extraction per scope |
| Generation and judging | Claude Haiku 5.5 (answers), Claude Sonnet 5.5 (judge) | Answers and supplementary grading in the main run |
| Deployment | GCP e2-micro VM, systemd, Caddy, SSH tunnel | Shared instance for annotators |
