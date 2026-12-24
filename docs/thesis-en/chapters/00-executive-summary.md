# Executive Summary

**Problem.**
Corporate legal and human resources (HR) staff in Vietnam need fast answers to labor-law questions, but they cannot act on an answer without a verifiable source.
Large language models (LLMs) answer fluently yet may cite provisions that do not exist, and retrieval-augmented generation (RAG) depends on how legal text is represented and kept up to date.

**Approach.**
Lexora answers questions on Vietnamese labor law from a structured and verifiable knowledge base (KB).
Official texts are split into Chapters, Articles, Clauses and Points; each legal norm has typed slots (subject, action, condition, exception, deadline and others), and each slot is an exact quote with Unicode character offsets and the SHA-256 hash of the normalized text.
Norms are extracted by rules or by an LLM, checked by an automatic validator and published only after a human reviewer decides on them.

**Research design.**
RQ1 asks how accurately an LLM extracts norms, RQ2 how many errors the validator detects, and RQ3 how the representation of the knowledge affects retrieval and answers.
For RQ3, four conditions change one factor at a time: fixed-token chunks (DK1), structural leaf units (DK2), an LLM-extracted KB before validation (DK3) and after it (DK4), on two frozen scopes reported separately.

**Main results.**
For RQ1, strict slot F1 on a 290-sentence gold set is 0.050 for the rule baseline and 0.379 for gpt-oss-120b; other models reach 0.524 (gemma4:31b) and 0.594 (Claude Opus 5.5) with the same prompt.
For RQ2, the validator catches 97.8% to 100.0% of planted technical errors with no false rejection of clean norms, but only 1 of 75 semantic errors such as a dropped negation.
A rejection audit labeled by both authors (Cohen's kappa 0.77) shows that validator v3 also rejected many correct norms: only 24 of 80 rejected norms were wrong.
For RQ3, no difference in answer correctness is significant on any set after Holm correction.
Citation precision in characters is significantly higher for DK2 than for DK1 on the lookup set (0.195 against 0.103, about 1.9 times, Holm p 0.003) and on the pooled hard sets.
On the validity set, the dated amendment edges kept superseded units out of the DK4 context on all 7 questions that have one, against 5 of 7 for DK1 to DK3; with so few questions, and a set built from the same edges, this shows that the filter works rather than how large its effect is.

**Deployment and caveat.**
The application runs as a FastAPI service with a SvelteKit interface on a cloud virtual machine, where reviewers publish KB revisions and readers ask cited questions over them.
This is a thesis-scale pilot with small held-out sets (8 to 46 questions) and labels mostly from one annotator, so all numbers are preliminary, and nothing here is legal advice.
