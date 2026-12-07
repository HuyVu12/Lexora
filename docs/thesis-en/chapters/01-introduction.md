# Chapter 1. Introduction

This chapter explains why we study legal question answering for Vietnamese labor law and what problem we address.
It states the objectives and the minimum viable product (MVP), the research questions and hypotheses, the scope and its limits, the contributions, and the structure of the rest of the report.

## 1.1. Background and Problem Statement

Digitization has made legal documents easier to find, but users still face a large body of text that is hierarchical, full of cross-references and changing over time.
In labor law, one practical question rarely fits inside one document.
The Labor Code 2019 (Law No. 45/2019/QH14) sets principles, decrees give detailed guidance, circulars prescribe forms, and amending documents change the content from one date to another.

The users we target are corporate legal and HR staff.
They ask everyday questions such as the maximum probation period, the notice period for ending a contract, or how overtime pay is calculated.
What they need is not only an answer but a **grounded** answer: one that names the exact Article, Clause and Point and quotes the provision, so that they can check it before acting.

LLMs can answer in natural language, but without a source to check against they may state unsupported claims, confuse provisions or cite sources that do not exist [@ji2023survey].
Studies of general-purpose and commercial legal assistants report that such errors remain frequent in legal settings [@dahl2024legal; @magesh2024hallucination].
RAG reduces the problem by letting the model read retrieved passages before answering [@lewis2020retrieval].
However, the quality of a RAG system still depends on how legal data are organized and represented.
A passage cut across two Articles, or a rule separated from the lead-in sentence that holds its condition, can lead to a wrong answer that still looks sourced.

**Problem statement.**
The input of the system is a Vietnamese question about labor law and a set of legal documents that have been collected, normalized and version-locked.
The output is an answer made of statements, each with a citation to an exact passage of the source text.
When the retrieved passages do not support an answer, the system must say so instead of guessing.

The problem has three parts, each tied to one research question.

- **Knowledge extraction:** turning legal sentences into structured records (norms with subject, action, normative modality, condition, consequence and so on), where each piece of information is a verbatim quote with character offsets.
- **Knowledge validation:** automatically detecting and removing records with schema errors, references that do not exist, quotes that do not match the source, or contradictory modality words, before they enter the knowledge base.
- **Retrieval and answer generation:** finding the records relevant to a question and generating a cited answer in which every citation belongs to the passages given to the model.

One constraint runs through all three parts: **traceability**.
Every item in the knowledge base and every citation in an answer must lead back to an exact quote, with Unicode character offsets and the SHA-256 hash of the normalized source text.
Machine-generated knowledge stays in a review-only state until a human decides on it, and it is never presented as a verified legal fact.

## 1.2. Motivation

Three observations motivate the work.

First, the representation of legal knowledge is a design choice that is rarely tested in isolation.
Many legal RAG prototypes cut text into fixed-size chunks and compare only the final answers.
We instead change one factor at a time, from fixed chunks to structural units to an extracted knowledge base to a validated one, so that the effect of each step can be measured.

Second, legal knowledge changes over time.
A system that retrieves a provision that has been amended or repealed may give a confident but outdated answer.
Fixed chunks cannot say which Clause or Point of an Article is still valid, whereas units that follow the document structure can carry validity at the level of Clauses and Points.

Third, automatic extraction is useful only if its errors can be controlled.
LLM extraction scales better than manual annotation, but legal staff will not accept an unreviewed knowledge base.
We therefore combine automatic validation with a human review workflow, and we measure what validation can and cannot catch rather than assume that it works.

There is also a practical motivation.
From 6 November 2026 the project aims at real users, namely reviewers who build and publish knowledge bases and readers who ask questions.
The system is first run on a local machine and then on a shared server, so the research pipeline had to be wrapped in a maintainable web application and not only in scripts for a demonstration.

## 1.3. Objectives

### 1.3.1. General Objective

The general objective is to research and build a legal question answering system based on RAG in which the legal knowledge base is structured and verifiable, so that answers are grounded and come with evidence.

### 1.3.2. Specific Objectives and MVP

The specific objectives are the following.

1. Collect, normalize and structure (Chapter, Article, Clause, Point) a set of Vietnamese labor law documents, keeping source, access date, effect status and hash so that the work can be reproduced.
2. Design a norm-centered knowledge schema that can be mapped to entities and relations.
3. Build an extraction pipeline with a rule-based baseline and an LLM with structured output.
4. Build an automatic validator based on evidence and on constraints for schema, references, modality and duplicates.
5. Build retrieval and cited answer generation, and a web application for reviewers and readers.
6. Build evaluation question sets and a gold set, and measure how the organization and validation of knowledge affect system quality through the four conditions DK1-DK4.

**Minimum viable product.**
The MVP is the smallest system that lets a real user complete the whole loop from legal text to a cited answer.
It consists of the following capabilities.

- A reviewer imports one legal document, either from a vbpl.vn link or from an uploaded file, and the system splits it into units and extracts candidate norms.
- The reviewer decides on every candidate norm, adds norms the extraction missed, and publishes the result as an immutable knowledge base revision.
- A reader signs in, selects published knowledge bases, asks a question in Vietnamese and receives an answer whose statements cite exact quotes, using only norms that a reviewer approved.
- Accounts have roles (administrator, reviewer, reader, developer), and the application runs on a shared server over HTTPS.

The MVP was planned to be frozen on 27 November 2026.
Switching the database from SQLite to PostgreSQL was deferred until after this freeze.

## 1.4. Research Questions and Hypotheses

@tbl:rqs lists the three research questions.

Table: Research questions and comparison setups {#tbl:rqs}

| Code | Research question | Comparison |
|---|---|---|
| RQ1 | How accurately can AI extract and structure legal entities and relations according to a schema? | Rule-based baseline against LLMs with structured output, on the same gold set |
| RQ2 | How many errors in AI-generated knowledge do evidence-based and consistency-based validation mechanisms detect and remove, and how many remain? | KB before validation (DK3) against KB after automatic validation (DK4); deliberate error injection |
| RQ3 | How does the quality of the knowledge base affect retrieval and answer quality in a RAG system? | DK1-DK4 on the same frozen question sets, including held-out questions |

The central hypothesis, inherited from the research proposal, is that a legal knowledge base that is structured and validated reduces citation errors and increases grounding compared with RAG over raw text.
We test it through hypotheses that were declared before the held-out run.

- **H1:** structural units (DK2) give higher character-level citation precision than fixed chunks (DK1), on the hard sets and the lookup set.
- **H2:** packing by Article keeps the recall of DK2 non-inferior to DK1 at 3,000 tokens, with a non-inferiority margin of 0.05, on the hard sets.
- **H3:** unit-level validity reduces citations of superseded provisions, measured on the validity set.
- **H7:** declared on 23 November 2026 for the retrieval comparison: complete-leaf evidence recall at 3,000 tokens is at least 15% higher in relative terms for DK2 and for DK3 than for DK1, on the pooled hard sets; it counts as met only if the lower bound of the 95% confidence interval of the ratio exceeds 1.15.
- **H0a and H0b:** the proposal's own null expectation, namely no difference in answer correctness and grounding between DK3 and DK2, and between DK4 and DK3.


The pre-registered expectation was that H1 holds, that H2, H3 and H7 are open, and that H0a and H0b show no difference.
Results are reported honestly even when they do not support a hypothesis.
The codes follow the research plan and the decision log; H4 to H6 (enumeration questions, error propagation and keys from the knowledge base) belong to a supplementary design that is outside the results reported in Chapter 4.

The four conditions are designed so that each step changes one factor (@tbl:conditions).

Table: The four experimental conditions {#tbl:conditions}

| Condition | Knowledge source for RAG | Purpose of the comparison |
|---|---|---|
| DK1 | Source text in fixed-length chunks | Baseline |
| DK2 | Source text split by Chapter, Article, Clause, Point, with source information | Effect of respecting document structure |
| DK3 | LLM-extracted norms, not validated | Effect of a structured knowledge representation |
| DK4 | The same knowledge base after automatic validation | Effect of validation (against DK3) |

## 1.5. Scope and Limitations

**Research subject.**
AI, NLP and LLM methods that support building a legal knowledge base and a RAG-based legal question answering system.

**Data scope.**
The data are Vietnamese labor law from the national legal document database (vbpl.vn).
The experiment uses two frozen scopes, reported separately because they differ in both corpus and extraction model.
- **Scope v1** has five documents and 94 Articles (@tbl:scope-v1) with 617 units, including 287 Clauses and 213 Points; it serves the lookup question set, and its DK3 and DK4 knowledge bases come from gpt-oss-120b.
- **Scope v3** has 14 documents, including amending documents, and its corpus was frozen on 11 November 2026; it serves the hard sets (cases, conflict and complex questions) and the validity set.

For scope v3, the knowledge base comes from Claude Sonnet 5.5, and the validity of each unit comes from amendment edges extracted from the pinned snapshots.

Table: Documents of scope v1 {#tbl:scope-v1}

| Document | Main topics in scope |
|---|---|
| Labor Code 45/2019/QH14 | Definitions, contracts, probation, termination, wages, working time and rest, discipline, effect |
| Decree 145/2020/ND-CP | Guidance on contracts, overtime pay, discipline |
| Decree 293/2025/ND-CP | Regional minimum wage |
| Circular 10/2020/TT-BLDTBXH | Content of labor contracts |
| Decree 12/2022/ND-CP | Penalties for probation and wage violations |

**Functional scope.**
Building and validating knowledge, retrieving knowledge, cited question answering, and a web application with roles and annotation tools for the research.

**Out of scope.**
- Foreign law, confidential or internal documents, and comprehensive legal advice; Lexora does not replace professional legal advice.
- General reasoning about the date of application beyond the unit-level validity of the validity set; elsewhere the effect status is a property of a document and the system does not infer which rule is in force.
- Detection of semantic contradictions between documents; the validator checks schema, integrity, verbatim quotes, modality words and duplicates, and Chapter 4 shows that it misses most semantic errors.

**Limitations.**
This is a thesis-scale pilot with a small team.
The held-out sets are small (8 to 46 questions per set), so confidence intervals are wide.
Labels are from a single annotator per question and a model review, and agreement between two human annotators is available only for part of the gold set.
We detail these limits in Sections 4.8 and 5.3.

## 1.6. Contributions

1. **A legal knowledge schema with evidence for every slot:** each norm has a modality and slots (subject, action, object, condition, exception, deadline, quantity, consequence and others), and each slot is a verbatim quote with character offsets, so a program can check that no word was invented.
2. **A reproducible extraction and validation pipeline:** version-locked data, configuration and raw model answers are stored for every run, and the DK3 and DK4 knowledge bases are rebuilt deterministically from the stored outputs.
3. **A four-step experimental design with automatic fairness checks:** a `preflight` command confirms that the conditions share the corpus, question sets, retrieval configuration and generation configuration before any result is reported.
4. **Evaluation data for Vietnamese labor law:** a lookup set of 152 questions with paraphrase groups and out-of-scope questions, hard sets and a validity set on scope v3, a gold set of 290 sentences from 40 Articles, and an audit sheet of rejected norms.
5. **An empirical comparison with honest negative results:** we show where structure helps (citation precision, stale provisions), where it does not (answer correctness, with small samples), and where automatic validation is blind (semantic errors).
6. **A web application for real users:** reviewers import text, decide on each norm and publish immutable revisions, and readers ask questions over published knowledge bases, where only evidence of approved norms is used to answer.

## 1.7. Report Structure

**Chapter 2. Literature Review and Theoretical Foundations** analyzes the market and the need, compares existing solutions, and derives the functional and non-functional requirements.
It then presents the theory behind the system: LLMs and hallucination, RAG, BM25, dense retrieval with BGE-M3, rank fusion, information extraction with LLMs, the structure of legal norms, knowledge bases and graphs, and knowledge validation.
It closes with the evaluation metrics and the related work that positions this project.

**Chapter 3. Product Design and Development** describes the product, the system architecture, actors, use cases, the data model and the review workflow.
It covers data collection, the knowledge schema and ontology, extraction, validation, retrieval and answer generation, the web application and the technologies used.

**Chapter 4. Implementation, Evaluation and Business Model** reports the deployment and the experimental design and datasets.
It presents the results of RQ1, RQ2 and RQ3, an error analysis, and the threats to validity.
It also gives the entrepreneurial orientation and the business model.

**Chapter 5. Conclusion and Product Roadmap** summarizes the achievements and the technical and scientific contributions, states the limitations, and proposes the product roadmap and future work.

Chapter 2 now presents the foundations that support these components.
