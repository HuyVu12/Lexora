# Chapter 2. Literature Review and Theoretical Foundations

This chapter places Lexora in its market, states the requirements derived from the implemented system, and presents the theoretical foundations and evaluation metrics on which the experiments of Chapter 4 rest.
Sections 2.1 to 2.3 describe the context and the existing solutions, Section 2.4 lists the requirements, and Sections 2.5 to 2.7 cover theory, metrics and related work.

## 2.1. Market and Industry Overview

Vietnamese labor law is codified mainly in the Labor Code 2019 (Law No. 45/2019/QH14), which is supplemented by Decrees (*Nghị định*) and Circulars (*Thông tư*) that implement and amend it.
A single practical question, such as the maximum length of a probationary period or the conditions for unilateral termination of a contract, usually requires reading an Article of the Code together with the guiding Decrees and checking whether any of them has since been amended or replaced.
Legal information in Vietnam is therefore published as a layered and frequently changing body of documents rather than as a single stable text.

The official source is the National Database of Legal Documents at vbpl.vn, operated under the Ministry of Justice [@vbplweb2026].
It publishes the authoritative text and the official metadata of each document, including its effect status.
Around it, commercial legal portals have grown, such as Thu Vien Phap Luat and LuatVietnam.
These portals aggregate documents, add search, notifications of new documents, consultation services and, more recently, assistants based on language models.
LuatVietnam, for example, lists document lookup, document analysis, lawyer consultation, calculators and an assistant named "AI Luat" among its services, with some information restricted to subscribers of paid packages [@luatvietnamweb2026].

In parallel, general-purpose conversational assistants are widely available and are used by non-specialists to ask legal questions.
Their answers are fluent but are not tied to a version of a Vietnamese legal text, and the literature on hallucination shows that this is a real risk in the legal domain (Section 2.5.1).
At the international level, vendors such as LexisNexis, Thomson Reuters and Harvey market AI research assistants that link answers to source documents [@lexisweb2026; @harveyweb2026].
We found no reliable public statistics on the size of the Vietnamese legal-information or legal-technology market, so we do not quote any and describe the market qualitatively.

## 2.2. Market Need Analysis

Lexora targets corporate legal and HR staff, who act in two roles.
**Readers** ask compliance questions in daily work, for example about probation, working hours, leave, discipline and termination.
**Reviewers** are staff with legal responsibility who must be able to stand behind the knowledge that readers rely on.
The team that built Lexora has no legal background, so the product is designed so that a legal professional, not the developers, decides what counts as an accepted norm.

From this context we derive five needs.
1. **Verifiable answers.** A user in a company cannot act on an answer that cannot be checked, so every statement must point to the exact words of the source.
2. **Current law.** Labor documents are amended and replaced, so a system must not present a repealed provision as the rule.
3. **Accountability.** A reviewer must be able to say which person accepted which knowledge, and later revisions must not silently change earlier ones.
4. **Control over data.** Corporate users are cautious about sending internal questions to external services, which motivates local-first deployment and logging that never stores prompts or answers.
5. **Evidence of quality.** Because the product supports decisions with legal consequences, claims about its quality must come from a documented evaluation, including negative results.

These needs are stated by us from the structure of the task and the target users.
We did not conduct a user survey, and the report does not claim measured demand.

## 2.3. Competitor and Existing Solution Analysis

We compare four families of solutions against the criteria that matter for Lexora.
The comparison is based on public descriptions only and was not tested hands-on, except where stated.
Vendor statements are treated as claims.

@tbl:competitors compares the solutions we found.

Table: Comparison of existing solutions for Vietnamese labor-law questions {#tbl:competitors}

| Solution | Exact-quote traceability | Human review | Validity awareness | Labor-law focus | Answer generation |
|---|---|---|---|---|---|
| vbpl.vn (official database) | Full official text; no claim-level links | Official publication, no review of derived knowledge | Official effect status per document | No, all fields of law | None found |
| Commercial portals (Thu Vien Phap Luat, LuatVietnam) | Document level; AI answers not verified here | Editorial staff; no per-claim review found | Validity and related documents shown to users | No, all fields of law | LuatVietnam offers "AI Luat"; behavior not tested |
| General chatbots (for example ChatGPT) | None to a specific version of a Vietnamese text | None | Frozen at training time unless browsing is used | No | Yes, fluent |
| International legal AI (Lexis+ AI, CoCounsel, Harvey) | Linked citations to source documents (vendor claim) | Lawyer in the loop by usage | Citator tools for their own jurisdictions | No; other jurisdictions | Yes |
| Lexora | Exact quotes with character offsets and SHA-256 | Every claim approved before publication | Amendment edges at unit level (research scope) | Yes, Vietnamese labor law | Cited, only over approved evidence |

The table shows a gap rather than a failure of existing products.
Official and commercial databases give authoritative documents but leave reasoning to the reader.
General chatbots answer fluently but cannot prove their statements.
International tools provide citation links, yet independent testing found that three leading legal research tools, each of which uses retrieval, still produced incorrect or misgrounded answers between 17% and 33% of the time [@magesh2024hallucination].
That study concerned United States law and does not describe Vietnamese tools, but it shows that retrieval alone does not remove the need for verification.
Lexora occupies the position where every statement is traceable to the exact words of a source and a human accepts the knowledge first.
Its scope is far narrower than the commercial portals: one area of law, a small corpus, and no claim of legal advice.

## 2.4. System Requirements Analysis

The requirements below are derived from what Lexora implements, as documented in the repository guide, the feature documents and the architecture document.
Priority is M (must), S (should) or C (could).

### 2.4.1. Functional Requirements

@tbl:fr lists the functional requirements.

Table: Functional requirements {#tbl:fr}

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Sign in with accounts of four roles (admin, reviewer, reader, dev); no self sign-up; admin manages accounts | M |
| FR2 | Import a source document (local catalog, vbpl.vn link, TXT, HTML, DOCX or text-layer PDF) as an immutable snapshot with checksum | M |
| FR3 | Parse a document into Chapter, Article, Clause and Point units and show parser warnings | M |
| FR4 | Extract candidate norms by rules, optionally with a model, with every value anchored to an exact quote | M |
| FR5 | Let a reviewer approve, reject or edit each claim against its quote, and decide every sentence without a claim | M |
| FR6 | Publish a reviewed draft as a new immutable knowledge-base revision; stale drafts are refused | M |
| FR7 | Answer questions in chat only from approved claims of the bound knowledge bases, with exact citations | M |
| FR8 | Refuse or report no evidence when the question is outside the approved evidence | M |
| FR9 | Supporting features: knowledge graph view, research corpora and question annotation, model-call monitoring without prompts, optional semantic search | S |

### 2.4.2. Non-Functional Requirements

@tbl:nfr lists the non-functional requirements.

Table: Non-functional requirements {#tbl:nfr}

| ID | Requirement | Priority |
|---|---|---|
| NFR1 | Traceability: every claim carries a quote equal to the source slice, Unicode offsets and a SHA-256 of the normalized text | M |
| NFR2 | Reproducibility: corpus versions and experiment runs are frozen and hashed; runs write to new directories | M |
| NFR3 | Security: hashed passwords, expiring sessions, lockout after repeated failures, role checks per route, loopback gates and no request logging | M |
| NFR4 | Privacy: model-call logs keep metadata only (tokens, cost, duration, status, actor) and never prompts or answers | M |
| NFR5 | Bilingual Vietnamese and English interface; local-first deployment with SQLite, shared deployment optional | S |
| NFR6 | Model calls only with explicit approval, one fixed model per run, a call budget and no automatic retry | M |

## 2.5. Theoretical Foundations

### 2.5.1. Large Language Models and Hallucination

A large language model (LLM) generates text by predicting the next token from knowledge learned in training.
Asked about a specialized domain, it can produce fluent answers that are false or unsupported, a phenomenon called **hallucination** [@ji2023survey].
In law, hallucination is especially dangerous because a user can hardly distinguish a real provision from an invented one.
Even commercial legal research tools that use retrieval still hallucinate in an independent evaluation (Section 2.3).
In addition, the model's knowledge is frozen at training time, while legal documents are amended and replaced continuously.

### 2.5.2. Retrieval-Augmented Generation

**Retrieval-Augmented Generation (RAG)** combines a retriever with a generator: for each question the retriever finds relevant passages in an external store and the model answers from them [@lewis2020retrieval].
For law, RAG has three benefits.
First, answers rest on specific texts rather than parametric memory alone.
Second, the store can be updated without retraining.
Third, answers can carry citations to the source passages.

A typical pipeline splits documents into chunks, indexes them, retrieves the most relevant chunks, packs them into a token-limited context and generates an answer [@gao2023survey].
Quality depends on every step, and the **way documents are split and represented** determines what the retriever can find and what the model reads.
Fixed-length chunking can cut across an Article or separate a Clause from the lead-in sentence that carries its condition, which motivates conditions DK2 to DK4 of this work.
RAG does not guarantee a correct answer: the model may misread a passage, drop a condition or cite a passage that does not support the statement.
Lexora therefore adds a citation gate that rejects citations outside the provided bundle and evaluates the grounding of each statement separately.

### 2.5.3. Lexical Retrieval with BM25

BM25 is a probabilistic ranking function and a standard baseline for text retrieval [@robertson2009bm25].
For a query q and a document d, the score is

$$ score(q, d) = Σ_{t∈q} IDF(t) · f(t, d) · (k1 + 1) / ( f(t, d) + k1 · (1 - b + b · |d| / avgdl) ) $$

$$ IDF(t) = ln( 1 + (N - n(t) + 0.5) / (n(t) + 0.5) ) $$

Here f(t, d) is the number of occurrences of term t in d, |d| is the document length and avgdl the average length in the collection, N is the number of documents and n(t) the number containing t, k1 controls term-frequency saturation and b controls length normalization.
We use k1 = 1.2 and b = 0.75, common default values, fixed in the experiment configuration.
Because of b, shorter records are favored when they contain the same term, so record size influences ranking and must be considered when comparing representations.

Vietnamese is written in syllables separated by spaces, and a word may consist of several syllables, such as "hợp đồng" (contract).
We tokenize by syllable (`lexora-syllable-v1`) instead of using a word segmenter, which keeps the pipeline simple and reproducible at the cost of losing compound-word boundaries.
BM25 matches surface forms, so it cannot find a passage phrased differently from the question: a question about "at most how long" does not match a provision saying "not exceeding 60 days".

### 2.5.4. Dense Retrieval and BGE-M3

**Dense retrieval** encodes the question and the documents as vectors in one space and ranks documents by similarity, usually cosine [@karpukhin2020dense].
Because vectors reflect meaning, it can find differently phrased passages and so compensates for BM25.
Conversely it may overlook surface details that matter in law, such as a number, a decree reference or a negation.

BGE-M3 is a multilingual embedding model that supports Vietnamese, accepts inputs of up to 8,192 tokens and offers dense, sparse and multi-vector representations [@chen2024bgem3].
We use its dense representation, run locally with a fixed weight revision, so that no data leaves the machine and results are reproducible.
In a pre-declared comparison on the development questions, two alternative embedding models did not meet the rule for replacing BGE-M3, so it was kept (Section 4.2).

### 2.5.5. Rank Fusion and Reranking

When several retrievers are available, their ranked lists can be combined with **Reciprocal Rank Fusion (RRF)** [@cormack2009rrf]:

$$ RRF(d) = Σ_{r∈R} 1 / (c + rank_r(d)) $$

Here R is the set of ranked lists, rank_r(d) is the position of document d in list r, and c is a constant that damps the influence of top positions.
RRF uses ranks only, so it needs no score normalization between BM25 and cosine similarity and has no weights to tune.
We use c = 60 and call the fused BM25 plus BGE-M3 method **hybrid** retrieval.
The candidate depth per channel was 30 in the first configuration and 100 in the configuration of the main run.

A **reranker** is a model that rescores a short list of candidates jointly with the query, usually more accurately but more slowly than the first stage [@zhang2025qwen3].
In this work reranking is a shared setting applied identically to all four conditions (Section 3.8), so we treat it as a small shared improvement and not as a contribution.

### 2.5.6. Information Extraction with LLMs

**Information extraction** turns free text into structured data: entities, relations and attributes.
Traditional approaches rely on rules or supervised models that need labeled data for each domain.
An LLM can extract by instruction, with the output schema described in the prompt.

**Structured output** forces the model to return JSON that follows a schema, so types and fields can be checked automatically.
A schema guarantees form, not content: the model may still fill in values that are not in the text, paraphrase instead of copying, or assign the wrong relation type.
To control this, Lexora requires every value to be a **verbatim, contiguous** span of the source sentence and keeps only values that can be located exactly in it.
This turns part of semantic verification into a string check that a machine performs reliably.
Rule-based extraction remains useful as a baseline: many provisions follow fixed patterns around modal words such as "must", "must not" and "has the right to", so simple rules already extract a notable share with high precision.

### 2.5.7. Structure of Legal Norms

In the theory of state and law, a legal norm is a general rule of conduct issued by the state, usually analyzed into three parts: the **hypothesis** (circumstances and conditions of application), the **disposition** (the rule of conduct: permitted, required or forbidden) and the **sanction** (the adverse consequence of violation).
A norm need not contain all three parts in one sentence, and one Article can contain several norms.
Lexora operationalizes this structure as the slots of a norm record.

@tbl:norm-slots maps the components of a norm to the slots of a norm record.

Table: Norm components and the slots that implement them {#tbl:norm-slots}

| Theoretical component | Slots in Lexora |
|---|---|
| Subject of the norm | Subject (bearer of the right or duty) |
| Disposition | Action, Object; normative modality (obligation, prohibition, entitlement, permission) |
| Hypothesis | Condition, Exception, Deadline |
| Sanction, consequence | Outcome |
| Quantitative content | Quantity (amount, days, percentage) |
| Other parties | Recipient, Beneficiary |

**Normative modality** is recognized through modal cue words: "must" or "has the obligation" (obligation), "must not" or "strictly prohibited" (prohibition), "has the right" (entitlement) and "may" (permission).
The classification into obligation, prohibition and permission originates in deontic logic.

Vietnamese statutes pose a specific difficulty for sentence-level extraction: many Clauses and Points are bare list items without a subject or modal word, because that information sits in the **lead-in sentence** of the parent Article or Clause.
For example, Clause 2 of Article 25 of the Labor Code states only "Not exceeding 60 days for jobs requiring professional or technical qualifications at college level or higher", and the words "probation period" appear in the lead-in of the Article.
For this reason Lexora can inherit empty subject, action and outcome slots from the lead-in by a fixed rule, and the evaluation can ignore such inherited slots.

### 2.5.8. Knowledge Bases and Knowledge Graphs

A **knowledge base** stores knowledge in a structured form that can be queried and reasoned over; a **knowledge graph** represents it as nodes (entities) and typed edges (relations) [@hogan2021knowledge].
In the legal domain, graphs commonly model document structure (document, Article, Clause), cross-references, amendments and replacements between documents, and legal concepts.

Lexora uses a norm-centered knowledge base.
Values of the subject, object and recipient slots correspond to **entities**.
A norm is a **typed relation** linking a subject to an action and an object, and its type is the normative modality.
Condition, exception, deadline, quantity and outcome are **attributes** of the relation.
Between units, the graph has three kinds of typed edges: **structural** edges (a Point belongs to a Clause, a Clause to an Article, an Article to a document), **reference** edges for resolved cross-references ("as provided in Clause 1 of Article 36"), and **amendment** edges (modify, add, repeal, expire) that carry the effective date of the amending document.
The graph is used in two ways: retrieval follows reference edges to bring a cited or detailing provision into the context, and the dated amendment edges decide which units are in force on the date of a question.
Unlike many knowledge graphs, every piece of information carries **verbatim evidence** down to character positions, and the base is organized as **immutable revisions** published by a reviewer.
We do not use a dedicated graph database; the graph is stored in SQLite and JSON, which is sufficient at this scale.

### 2.5.9. Knowledge Validation

Machine-extracted knowledge needs validation before use.
Common checks are schema checks (right fields and types), referential integrity (referenced objects exist), evidence checks (the information is in the source), duplicate checks and consistency checks (no contradiction with other knowledge).
Verbatim evidence checking is **certain and cheap**: if a value does not occur in the source sentence, it was certainly not copied.
Its limit is equally clear: a norm whose every word is verbatim can still be wrong in meaning, for example when it drops a negation, a condition or an exception.
To measure a validator objectively, errors can be **injected deliberately** into clean records and the detection rate measured per error type, a technique analogous to mutation testing in software engineering.
We use this design for RQ2.

## 2.6. Evaluation Metrics

### 2.6.1. Retrieval

**Recall@K** is the share of relevant units found in the first K results.
We compute recall over **canonical unit identifiers**: every record of every condition maps to the Articles, Clauses and Points it was taken from, so all four conditions are scored by one standard.
Plain recall has a bias: a larger record covers more units and hits more easily without being more useful to the generator.
We therefore report retrieval at a **fixed token budget** of the packed context.

The primary retrieval metric is **leaf-complete recall** at a 3,000-token budget, called full-article recall in some tables.
Each answer unit is split into its leaf units plus the lead-in sentences of the nodes on its path, and a piece counts only if all its text lies inside the packed context.
Only the text actually printed in the context is counted, so a fixed-token chunk is credited for its own span only.
The older recall counts a unit as found when any record carries its identifier, so it measures whether some fragment got in, not whether the evidence is complete.

### 2.6.2. Extraction

Against a human gold set, extraction quality is measured by **precision**, **recall** and **F1**:

$$ P = TP / (TP + FP),  R = TP / (TP + FN),  F1 = 2PR / (P + R) $$

Here TP, FP and FN are true positives, false positives and false negatives of extracted values against gold values.
When a value is a text span, matching can be **strict** (equal after normalization) or **loose** (nested or overlapping in most tokens), to separate wholly wrong values from boundary errors.
We measure at two levels: per slot (corresponding to entities) and per whole norm (corresponding to relations).
The score can optionally ignore slots inherited from the lead-in.

### 2.6.3. Inter-Annotator Agreement

When two annotators label independently, agreement beyond chance is measured by **Cohen's kappa** [@cohen1960kappa]:

$$ κ = (p_o - p_e) / (1 - p_e) $$

Here p_o is the observed proportion of agreement and p_e the proportion expected by chance.
A common scale reads 0.61 to 0.80 as substantial and above 0.80 as almost perfect agreement [@landis1977agreement].
For labels that are sets of units, we also use the **Dice coefficient** between two sets and the exact-match rate.
Kappa reflects consistency between two people following the same guideline and does not replace confirmation by a legal expert.
As reported in Chapter 4, the final question sets have a single annotator per question, so kappa is not available for them.

### 2.6.4. Answer Quality

Answers of a RAG system are typically assessed on several dimensions [@es2023ragas].
**Correctness** asks whether the answer matches the law; in our judge protocol it is scored from 0 to 1, together with a stricter "fully correct" indicator.
**Grounding** asks whether each statement is supported by its cited passage.
**Character-level citation precision** is the share of the characters of the cited records that lie inside the gold answer units.
**Verification load** is the number of tokens of the cited records divided by the number of claims, which estimates how much text a user must read to check one claim.
**Correct refusal** asks whether the system refuses when evidence is missing, and whether it wrongly refuses answerable questions.
For validity questions we also report the rate of answers or contexts that contain **stale** units, that is, units that were amended or repealed at the question date.

Human grading by rubric is the primary standard, and an LLM can serve as a supplementary judge [@zheng2023judge] provided that agreement with human graders is measured and the judge differs from the generator.
In the main run a different model graded the answers than the one that generated them, and a sample graded by one person measures the agreement of the judge with a human (Section 4.6.4).

### 2.6.5. Statistical Testing

Comparing two conditions on the **same** questions produces paired measurements.
For binary per-question outcomes, **McNemar's test** uses only the questions on which the two conditions differ [@mcnemar1947note].
For continuous or ordinal metrics we use a **paired bootstrap** of the mean difference, resampling questions with replacement [@efron1993bootstrap].
The main runs use 10,000 bootstrap rounds with a fixed seed, resampling **clusters of paraphrase families** because paraphrases of one problem are not independent.
Four main pairs are tested (DK1-DK2, DK2-DK3, DK3-DK4, DK1-DK4) and p-values are adjusted with the **Holm** procedure [@holm1979simple]; any other comparison is labeled exploratory.
Because the held-out sets are small, confidence intervals are wide, so results are reported with intervals and not as single numbers.

## 2.7. Related Work and Positioning

**Legal language processing.**
Benchmarks for English legal NLP include LexGLUE for legal language understanding [@chalkidis2022lexglue] and LegalBench, whose 162 tasks written by legal professionals measure the legal reasoning of LLMs [@guha2023legalbench].
For Vietnamese, the ALQAC competition has run statute retrieval, legal entailment and question answering tasks since 2021, inspired by COLIEE for English and Japanese [@nguyen2022alqac].
Later work trains Vietnamese legal retrievers on large sets of LLM-generated synthetic queries [@pham2024synthetic], and VLQA provides more than 3,000 real citizen questions annotated by legal professionals with the statutory Articles that answer them, with lexical and dense retrieval baselines [@nguyen2025vlqa].
These resources evaluate whether the right provision is found or the right answer is given; they do not measure how the knowledge is represented, whether a generated statement is grounded in an exact quote, or whether a retrieved provision is still in force.

**Norm extraction from legislation.**
Rule extraction from regulations has a long tradition of linguistically oriented, rule-based methods, for example the extraction of conditional and deontic rules from the US Code of Federal Regulations with the GATE framework [@wyner2011rule].
Dragoni et al. combine lexical resources, syntax-based rules and logic-based dependencies between text chunks to extract machine-readable rules from an Australian consumer protection code [@dragoni2018combining].
In requirements engineering, Sleimi et al. define a conceptual model of semantic legal metadata, such as actor, condition, exception and sanction, and extract it with NLP rules from Luxembourgish legislation [@sleimi2018metadata].
Their metadata types are close to the slots of a Lexora norm.
These studies evaluate extraction as a task of its own on English or European texts; we instead require every value to be a verbatim span of a Vietnamese statute and measure how extraction quality propagates to a question answering system.

**RAG for law.**
Legal RAG systems commonly index text by passage or by provision and let an LLM answer.
Independent evaluation shows that even commercial tools with retrieval still produce incorrect or unsupported answers [@magesh2024hallucination].
LegalBench-RAG traces the context used by LegalBench questions back to exact spans of the source documents and evaluates the retrieval step on its own, which shows that chunking and retrieval choices matter for legal RAG [@pipitone2024legalbenchrag]; its corpus covers contracts and other private-law documents, not statutes.
Graph-based RAG builds an entity knowledge graph with an LLM and answers questions about a whole corpus from summaries of its communities [@edge2024graphrag]; it targets synthesis across sources, and we do not evaluate it here.
Our leaf-complete recall is similar in spirit, since it also scores retrieval against exact spans, here the leaf units of a Vietnamese statute.

**Positioning.**
Compared with these directions, this work differs in three ways.
1. Knowledge is extracted into norms with **verbatim evidence for every slot**, so it is partly machine-verifiable and traceable to character offsets.
2. The effect of knowledge organization is measured with a **four-condition controlled design**, in which each condition changes one factor over the same corpus, questions, retriever and generator.
3. Evaluation spans extraction (RQ1), validation (RQ2) and retrieval and answers (RQ3), on Vietnamese labor law.
