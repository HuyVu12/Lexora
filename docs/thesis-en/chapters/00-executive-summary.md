# Executive Summary

**Problem.**
Corporate legal and human resources (HR) staff in Vietnam need fast answers to labor law questions, but they cannot act on an answer that has no verifiable source.
Large language models (LLMs) answer fluently, yet they may cite provisions that do not exist or mix up Articles.
Retrieval-augmented generation (RAG) reduces this problem, but its quality still depends on how legal text is cut, represented and kept up to date.

**Approach.**
This project builds Lexora, a question answering system for Vietnamese labor law on top of a structured and verifiable legal knowledge base (KB).
Official texts are snapshotted, normalized and split into Chapters, Articles, Clauses and Points.
Each legal norm is stored with typed slots (subject, action, object, condition, exception, deadline and others), and each slot is an exact quote with Unicode character offsets and the SHA-256 hash of the normalized source text.
Norms are extracted by rules or by an LLM, checked by an automatic validator, and published only after a human reviewer decides on them.
Machine-extracted norms are therefore review-only and are never presented as verified legal facts.
A web application serves reviewers, who build and publish KB revisions, and readers, who ask cited questions over published revisions.

**Research design.**
We ask three research questions.
RQ1 asks how accurately an LLM extracts structured norms.
RQ2 asks how many errors the validator detects.
RQ3 asks how the representation of the knowledge affects retrieval and answer quality.
For RQ3 we compare four conditions that differ in one factor at a time: fixed-token chunks (DK1), structural leaf units (DK2), an LLM-extracted KB before validation (DK3) and after validation (DK4).
The experiment runs on two frozen scopes that are reported separately: a lookup set on 94 Articles of five documents, and hard sets and a validity set on 14 documents.

**Main results.**
For RQ1, the rule-based baseline reaches a strict slot F1 of 0.050, while the LLM reaches 0.379 (gpt-oss-120b) on a 290-sentence gold set over 40 Articles.
Other models give 0.524 (gemma4:31b) and 0.594 (Claude Opus 5.5) under the same prompt, so extraction quality depends strongly on the model.
For RQ2, we injected 30 errors of each type into clean norms.
The validator catches all errors designed to be detectable by technical checks in the original configuration (100.0%) and 98.8% and 97.8% in the two configurations used for the main run, with no false rejection of clean norms.
It catches only 1 of 75 semantic errors, such as a dropped negation, condition or exception; this blind spot is the main limit of automatic validation.
For RQ3, differences in answer correctness between the four conditions are not statistically significant on any set after Holm correction.
Citation precision, measured in characters, is significantly higher for DK2 than for DK1 (0.195 against 0.103 on the lookup set, about 1.9 times, Holm p 0.003; 0.335 against 0.212 on the pooled hard sets, +0.123, Holm p 0.008).
On the validity set, DK4 puts a superseded unit into the retrieved context for 0 of the 7 validity questions that have a superseded unit (9 held-out questions in all), against 5 of 7 for DK1 to DK3, because the dated amendment edges of the knowledge graph track validity at the level of units; with so few questions, and a set built from the same edges, this shows that the filter works rather than how large its effect is.
A rejection audit labeled independently by both authors after the results lock (Cohen's kappa 0.77 over five labels) and then adjudicated shows that validator v3 rejected too many correct norms (only 24 of 80 rejected norms were wrong), mostly list items whose subject or modal word sits in the lead-in sentence, the case that the validator version of the main run accepts.

**Deployment.**
The application runs as a FastAPI service with a SvelteKit interface on a cloud virtual machine behind HTTPS, with role-based accounts for administrators, reviewers, readers and developers.
It also includes tools for annotating questions, auditing rejected norms and monitoring model usage.

**Caveat.**
This is a thesis-scale pilot.
The test sets are small (8 to 46 held-out questions per set), each question was labeled by a single annotator and reviewed by a model, and second-annotator labeling and agreement measurement are still in progress.
All numbers are therefore preliminary and should not be read as a validated benchmark or as legal advice.
