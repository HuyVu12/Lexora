# Writing brief for the English graduation report

This brief is shared by every writer of `docs/thesis-en/chapters/*.md`; `build.py` turns those files into the Word report.

## The report

- English title (verbatim, never reword): "Research and Development of a Legal Question Answering System Based on RAG with a Structured and Verifiable Legal Knowledge Base".
- Authors: Nguyen Thanh Kha (22IT130, 22SE2) and Nguyen Tran Huy Vu (22IT346, 22SE1), Software Engineering; supervisor Dr. Ho Phan Hieu; Faculty of Computer Science, Vietnam-Korea University of Information and Communication Technology (VKU), Da Nang, December 2026.
- Product name: Lexora. Domain: Vietnamese labor law. Target users: corporate legal and HR staff (reviewers and readers).
- The faculty template is a startup-oriented 5-chapter report; ours is a hybrid that keeps those chapters and puts the research (RQ1-RQ3) in Chapter 4.
- Total length 40-80 pages; body word targets per part are given in each writer's task.

## Fixed outline (use these numbers and titles exactly; refer to sections as "Section 3.4")

Front matter: Acknowledgements; Executive Summary; List of Abbreviations (cover, supervisor page, table of contents and lists are generated).

Chapter 1. Introduction
1.1. Background and Problem Statement; 1.2. Motivation; 1.3. Objectives (1.3.1. General Objective; 1.3.2. Specific Objectives and MVP); 1.4. Research Questions and Hypotheses; 1.5. Scope and Limitations; 1.6. Contributions; 1.7. Report Structure

Chapter 2. Literature Review and Theoretical Foundations
2.1. Market and Industry Overview; 2.2. Market Need Analysis; 2.3. Competitor and Existing Solution Analysis; 2.4. System Requirements Analysis (2.4.1. Functional Requirements; 2.4.2. Non-Functional Requirements); 2.5. Theoretical Foundations (2.5.1. Large Language Models and Hallucination; 2.5.2. Retrieval-Augmented Generation; 2.5.3. Lexical Retrieval with BM25; 2.5.4. Dense Retrieval and BGE-M3; 2.5.5. Rank Fusion and Reranking; 2.5.6. Information Extraction with LLMs; 2.5.7. Structure of Legal Norms; 2.5.8. Knowledge Bases and Knowledge Graphs; 2.5.9. Knowledge Validation); 2.6. Evaluation Metrics (2.6.1. Retrieval; 2.6.2. Extraction; 2.6.3. Inter-Annotator Agreement; 2.6.4. Answer Quality; 2.6.5. Statistical Testing); 2.7. Related Work and Positioning

Chapter 3. Product Design and Development
3.1. Product Overview; 3.2. System Architecture; 3.3. System Analysis and Design (3.3.1. Actors and Use Cases, with use-case specifications; 3.3.2. Data Model, with the database design; 3.3.3. Review Workflow, with an activity diagram; 3.3.4. Question Answering Sequence); 3.4. Data Collection and Preparation; 3.5. Knowledge Schema and Ontology; 3.6. Knowledge Extraction; 3.7. Knowledge Validation; 3.8. Retrieval and Answer Generation; 3.9. Web Application; 3.10. Technologies Used

Chapter 4. Implementation, Evaluation and Business Model
4.1. Deployment Results; 4.2. Experimental Design; 4.3. Evaluation Datasets; 4.4. RQ1: Extraction Quality; 4.5. RQ2: Validation Effectiveness; 4.6. RQ3: Retrieval and Answer Quality; 4.7. Error Analysis; 4.8. Threats to Validity; 4.9. Entrepreneurial Orientation and Business Model

Conclusion and Product Roadmap (a separate part, not numbered as a chapter, as agreed with the supervisor on 17/11/2026)
Achievements; Technical and Scientific Contributions; Limitations; Product Roadmap and Future Work; Final Remarks

## Markdown subset (build.py supports only this)

- `# Chapter N. Title` once at the top of a chapter file; `## N.M. Title`; `### N.M.K. Title`. No deeper headings: use a paragraph starting with a **bold lead-in.** instead. Front-matter files use `# Acknowledgements` etc. without numbers.
- Paragraphs: put each full sentence on its own line; consecutive lines join into one paragraph; a blank line ends it.
- Lists: `- item` or `1. item`, one level only, no nesting.
- Inline: `**bold**`, `*italic*`, `` `code` `` (sparingly, for file or command names only).
- Tables: GFM pipe tables with a header row, at most 6 columns, short cell text (A4 portrait, 16 cm text width). Put the caption on the line right before the table: `Table: Caption text {#tbl:some-id}`.
- Figures: a paragraph containing only `![Caption text](figures/<file>.png){#fig:some-id}`. Use only files from the figure list below; do not invent other figures.
- Cross-references: `@fig:some-id` and `@tbl:some-id` become "Figure 3.2" and "Table 4.1". Write section references by hand from the fixed outline.
- Citations: `[@key]` or `[@key1; @key2]`, numbered IEEE-style by the build. Keys are `firstauthorYEARword`, lowercase ASCII (for example `lewis2020retrieval`). Put each entry you cite in your refs file `docs/thesis-en/refs/<your part>.txt`, one per line: `key | IEEE-style entry without the number`. If two writers use the same key the first entry wins, so keep entries for the same work identical. Cite only works you are sure exist; for web pages include the URL and "accessed Dec. 2026".
- Display formulas: a paragraph `$$ ... $$` in plain Unicode (for example `$$ RRF(d) = Σ_r 1 / (k + rank_r(d)) $$`), no LaTeX commands. Explain every symbol in the next sentence.
- Unknown or not-yet-available facts: write `[[TBD: what is missing]]`; the build lists them.

## Figure list (made separately; reference by these file names)

- `figures/fig-architecture.png` overall system architecture (ingestion, normalization, units, extraction, validation, human review, KB revisions, retrieval, answer generation, web app)
- `figures/fig-pipeline.png` knowledge-base construction pipeline from snapshot to published revision
- `figures/fig-norm-example.png` one norm with its slots, each anchored to an exact quote with character offsets and the source hash
- `figures/fig-conditions.png` the four representations DK1-DK4 side by side
- `figures/shot-demo-7-llm-answer.png` model-written chat answer with one citation (gpt-oss-120b through 9Router, 19/12/2026)
- `figures/shot-lookup.png` the "Law at a date" tool on Article 49 of Law 84/2015 at 1 August 2025, Clause 3 amended by Law 41/2024
- `figures/fig-usecase.png` use-case diagram (admin, reviewer, reader, dev)
- `figures/fig-datamodel.png` data model (document, unit, evidence, claim, review decision, KB revision, chat session)
- `figures/fig-activity.png` activity diagram of the review workflow; `figures/fig-sequence.png` sequence diagram of asking a cited question
- `figures/shot-home.png`, `shot-review.png`, `shot-chat.png`, `shot-graph.png`, `shot-corpus.png`, `shot-questions.png`, `shot-audit.png`, `shot-results.png`, `shot-dev.png` app screenshots (home, claim review workbench, cited chat answer, KB graph, research corpus with parser review, question annotation, rejection audit labelling, results page T19 tab, dev monitoring)
- `figures/chart-rq1.png` extraction F1 by model; `chart-rq2.png` detection rate by injected error group; `chart-rq3.png` pooled hard-set metrics by condition; `chart-validity.png` stale context and recall on the validity set; `chart-errors.png` error categories by condition

## Rules

- Formal academic English, first person plural ("we") where an actor is needed. Never use the em dash or the en dash; use a plain hyphen or rephrase.
- Use "DK1-DK4" for the four conditions (DK1 fixed-token chunks, DK2 structural leaf units, DK3 LLM-extracted KB before validation, DK4 LLM-extracted KB after validation), as the web app's English interface does. Vietnamese legal units: Chapter (Chương), Article (Điều), Clause (Khoản), Point (Điểm); Labor Code 2019 (Law No. 45/2019/QH14); Decree (Nghị định); Circular (Thông tư). Give a Vietnamese term in italics the first time only when it helps.
- Honesty: every number must come from a repository file (results docs, run reports, decisions); never invent or round differently from the source. Report non-significant results as non-significant. Extracted norms are review-only until a human approves them; never present system outputs as verified legal facts. Do not overclaim: the experiment is a thesis-scale pilot.
- Sources of truth, newest wins: `docs/results/ket-qua-rq-2026-12-05.md` and `docs/results/main-run-2026-12-05.md` (final numbers), `docs/decisions.md` (dated decisions, newest at the bottom), `docs/ontology.md`, `docs/evaluation-protocol.md`, `docs/architecture.md`, `docs/data-contracts.md`, `docs/features/*.md`, `docs/deploy-gcp.md`, `README.md`, `CLAUDE.md`. The Vietnamese draft in `docs/thesis/chuong-*.md` (mid-November) is the starting point to translate and restructure, but parts of it are outdated: check it against the newer sources.
- Codebase questions: when `graphify-out/graph.json` exists, run `graphify query "<question>"` before your first grep, search or source-file read; read raw files only for lines the graph or an earlier read already located; `graphify section "<heading>"` prints a Markdown section.
- Write only your own files under `docs/thesis-en/chapters/` and `docs/thesis-en/refs/`. Do not edit anything else, do not commit, do not run any command with `--approve-claude` or `--approve-router`, and do not touch the network except web search where your task allows it.
