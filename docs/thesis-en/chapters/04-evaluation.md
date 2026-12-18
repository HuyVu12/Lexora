# Chapter 4. Implementation, Evaluation and Business Model

This chapter reports what was built and deployed, how the research questions were tested, and what the numbers do and do not show.
Every number below is copied from the frozen result files of 5 December 2026.

## 4.1. Deployment Results

**Public deployment.**
Lexora runs on a shared deployment that the two annotators use to label questions, gold norms and rejection-audit rows against the same store.
The server is a small GCP virtual machine (e2-micro, Debian 13) shared with other services; the Lexora process takes roughly 85 MB of memory.
The application is published at `https://vlexora.duckdns.org` behind a Caddy reverse proxy that terminates HTTPS.
The store is one SQLite file with a daily backup that keeps 14 copies, and every code update is preceded by a consistent backup.
Semantic search in the chat uses BGE-M3 served from a separate CPU machine over an SSH tunnel.
Because the server is reachable from the Internet, it uses the safeguards of Section 3.9 with random passwords, HTTPS-only cookies and an exact-origin check, and annotators cannot see which model wrote a claim in the rejection audit.

**Main screens.**
The screenshots below come from the running application.
The claim review workbench (@fig:shot-review) is the core of the reviewer's work.
Each extracted norm is shown beside the exact source quote with its slots; the reviewer approves, rejects or edits it, and a knowledge base can be published only when every claim is decided and every uncovered sentence has a claim or a "no norm" decision.

![Claim review workbench with a norm and its source quote.](figures/shot-review.png){#fig:shot-review}

The chat (@fig:shot-chat) answers from approved claims only.
In the model-written mode every statement must cite a passage of the provided bundle, and other citations are rejected.

![Cited answer in the chat.](figures/shot-chat.png){#fig:shot-chat}

The knowledge graph page (@fig:shot-graph) draws norms, entities and resolved cross-references; unresolved references stay explicit.

![Knowledge graph of a reviewed knowledge base.](figures/shot-graph.png){#fig:shot-graph}

The results page (@fig:shot-results) presents the main run as tables with the paired statistics.
The application also has pages for the research corpus with parser review, question annotation, the blinded rejection audit and model-usage monitoring.

![Results page, main-run tab.](figures/shot-results.png){#fig:shot-results}

**Automated checks.**
The repository has 59 offline test modules that run with the Python standard library, plus web API tests that run when FastAPI is installed.
A real-browser end-to-end script drives headless Chrome through sign-in, review, publish, chat and account management, captures the screenshots above, and fails on any console error.

## 4.2. Experimental Design

**Conditions.**
We compare four representations of the same corpus (DK1-DK4).
DK1 uses fixed-size token chunks (128 tokens with an overlap of 21 in the main run).
DK2 indexes structural leaf units (Point, Clause, or an Article without clauses) with the document name, the structural path and the lead-in sentence.
DK3 adds the norms that a language model extracted from each unit, before validation.
DK4 attaches only the norms that pass the validator.
DK3 and DK4 come from the same extraction run, DK4 is a subset of DK3, and their records keep the verbatim text of DK2, so any DK2 to DK3 difference comes from the structured knowledge and not from lost content.
Every record maps back to canonical unit identifiers, so all metrics are computed in one common way.

**Two scopes, reported separately.**
The lookup set runs on scope v1 and the hard and validity sets on scope v3 (Section 3.4); they differ in corpus and extraction model, so we never compare DK3 or DK4 numbers across them.

**Shared settings.**
All conditions share the corpus, the questions, the retrieval configuration, the answer generator, the token budget and the rubric.
Retrieval combines BM25 and local BGE-M3 dense scores with reciprocal rank fusion over 100 candidates and the Qwen3-Reranker-0.6B reranker.
BGE-M3 was kept after two alternative embedding models did not meet a replacement rule declared beforehand on the development questions (25 November 2026).
The answer model is Claude Haiku 5.5, which generates each answer once with the answer prompt of Section 3.8 under a context budget of 3,000 tokens.
The judge is Claude Sonnet 5.5, a different model from the generator.
The conflict and cases sets are graded with the outcome judge, and the remaining three sets with the general rubric (correctness 0 to 2, scaled to 0-1).
Every model call uses one fixed model per run, a call budget, no retry and no fallback.

**Metrics.**
The primary retrieval metric is leaf-complete evidence recall at 3,000 tokens: a gold unit counts only when all of its leaf text is inside the packed context, because the older any-fragment recall rewards a long DK1 chunk that merely touches a unit.
Character-level citation precision is the share of cited characters that lie inside gold units.
Verification load is the number of cited tokens per statement, so lower means cheaper for a reader to check.
For the validity set we also report the share of retrieved contexts that contain an outdated unit (lower is better).
Answer quality is the judge's correctness, and the share of fully correct answers.

**Statistics.**
The four main comparisons are DK1-DK2, DK2-DK3, DK3-DK4 and DK1-DK4.
Each uses a paired bootstrap with 10,000 resamples that resample paraphrase families, and the p values are corrected with the Holm procedure over the four pairs [@efron1993bootstrap; @holm1979simple].
Every other comparison is exploratory.

**Single run and noise.**
The held-out questions were run exactly once under the frozen configuration.
Afterwards we measured generation noise by regenerating all 328 held-out answers with Claude Haiku 5.5 and regrading them with Claude Sonnet 5.5, and checked the judge against one human grader (Section 4.6).
The total model cost was 20.05 USD, within the budget of about 30 USD: 10.13 USD for the main run and 9.92 USD for the regeneration.

## 4.3. Evaluation Datasets

**Question sets.**
Five question sets were frozen on 5 December 2026 with a held-out share of about 30%, split by paraphrase family and stratified, with a fixed seed.
@tbl:sets lists their sizes.

Table: Frozen question sets and held-out sizes. {#tbl:sets}

| Set | Scope | Questions | Dev | Held-out |
|---|---|---|---|---|
| Lookup | v1 | 152 | 106 | 46 |
| Cases | v3 | 35 | 26 | 9 |
| Conflict | v3 | 25 | 17 | 8 |
| Complex | v3 | 30 | 20 | 10 |
| Validity | v3 | 30 | 21 | 9 |

The lookup set contains single-unit lookups, multi-unit questions, validity questions and out-of-scope questions that the system should refuse.
The cases set is built from real labor disputes rewritten as questions that an HR or legal officer would ask, with the issues an answer must address and the reference outcome.
The conflict set asks questions on which two instruments or two provisions interact.
The complex set needs two to four units, often across a Law and its implementing Decree or Circular.
The validity set gives each question an as-of date (11 November 2026, the freeze date of scope v3, when none is stated), the answer units valid on that date and the outdated units.
A sixth set that asks the system to link needs to provisions has no human label yet and was left out of the main run.

**Label provenance.**
Each question was labeled by one annotator (Kha).
Claude Sonnet 5.5 agents then reviewed 272 questions and flagged 43 errors and 27 doubtful cases; 68 questions were corrected following those proposals, which the second author accepted as a package without reading each one.
There is therefore no inter-annotator kappa for the question sets.
Ninety questions of the three hard sets, with model labels, were already used to select design choices in the pilot runs, so the held-out part of the hard sets is not data the design never saw.

**Extraction gold set.**
The gold set covers 40 Articles sampled with a fixed seed from the v1 scope, 290 sentences, of which 209 contain a norm (256 norms in total).
The first author labeled all 40 Articles; the second author independently labeled a stratified sample of 12 Articles (101 sentences).
Model proposals were not used, because the gold scores the extraction models themselves.
Agreement before adjudication on those 101 sentences was: kappa for "has a norm" 0.517, kappa for the normative nature 0.896 on 42 matched norm pairs, strict norm F1 0.478 and loose 0.582, strict slot F1 0.616 and loose 0.707; 48 of the 101 sentences differed in at least one point.
All 26 disagreements about whether a sentence has a norm went in one direction and fell into three conventions that the guide had not yet written down.
On 5 December we adjudicated the 48 differing sentences by those conventions.
The final gold has 66 sentences marked adjudicated, 53 agreed and 171 single-annotator.
The adjudication decisions and 18 out-of-sample labels were drafted by Claude Code and accepted by the second author as a package; the first author has not reviewed the conventions.

**Planted-error set.**
The error-injection procedure inserts 30 errors of each kind, with a fixed seed, into clean DK4 norms, grouped into technical errors that the validator is designed to detect and semantic errors (dropping a negation, a condition or an exception) that it is not.

**Rejection-audit sheet.**
The sheet holds 104 norms (rejected and accepted ones from four extraction models) with model names and validator outcomes hidden.
Annotators label each as wrong, correct but paraphrased, correct by lead-in, correct verbatim, or unclear.
No label existed on 5 December 2026; the first author labeled all 104 rows on 8 December 2026 and the second author on 16 December 2026, each without seeing the other's labels, and the 17 rows on which they differed were adjudicated on 17 December 2026, all after the results lock.

## 4.4. RQ1: Extraction Quality

**Question.**
RQ1 asks how well a language model extracts typed norm slots, each anchored to an exact quote, compared with a rule-based baseline.
Our expectation was that the model clearly beats the rules at slot and norm level; we also check whether the validator (DK4) removes correct content.

**Setup.**
We score norms against the final gold with rules fixed before any run.
At slot level, strict means equality after normalizing case, whitespace and boundary punctuation, and loose means containment or token Jaccard of at least 0.5.
At norm level a pair matches when the normative nature, the action and the subject match, using greedy one-to-one matching.
The LLM rows are the gpt-oss-120b extraction; the DK3 used in the main run is identical to the original run, and the DK4 used in the main run (validator v4 with lead-in inheritance) is scored without the slots inherited from the lead-in sentence, because the gold guide leaves them empty.

@tbl:rq1-slot and @tbl:rq1-norm give the slot-level and norm-level scores.

Table: RQ1 slot-level scores on the final gold (290 sentences). {#tbl:rq1-slot}

| Method | P strict | R strict | F1 strict | F1 loose |
|---|---|---|---|---|
| Rules | 0.270 | 0.027 | 0.050 | 0.134 |
| LLM, DK3 (gpt-oss, also the main run) | 0.423 | 0.344 | 0.379 | 0.579 |
| LLM, DK4 (gpt-oss, validator v3) | 0.420 | 0.307 | 0.355 | 0.548 |
| LLM, DK4 of the main run (v4, inheritance) | 0.420 | 0.318 | 0.362 | 0.552 |

Table: RQ1 norm-level F1 on the final gold. {#tbl:rq1-norm}

| Method | F1 strict | F1 loose |
|---|---|---|
| Rules | 0.021 | 0.139 |
| LLM, DK3 (gpt-oss, also the main run) | 0.128 | 0.340 |
| LLM, DK4 (gpt-oss, validator v3) | 0.130 | 0.349 |
| LLM, DK4 of the main run (v4, inheritance) | 0.127 | 0.341 |

By slot group, strict F1 for subject, action and object is 0.053 for the rules, 0.389 for DK3 and 0.355 for DK4 (0.365 for the DK4 used in the main run); for condition, exception, deadline and quantity it is 0.050, 0.379 and 0.376.
On the 101 sentences labeled by two people, strict norm F1 of DK4 is 0.122 and strict slot F1 is 0.313.

**Model check.**
The main extraction model, gpt-oss-120b, was chosen before the gold existed, by sentence coverage and call error rate.
We re-checked the choice on the final gold with the same prompt and the validator v3 (@tbl:rq1-models, @fig:chart-rq1).

Table: Extraction model check with the same prompt. {#tbl:rq1-models}

| Model | Slot F1 DK3 | Slot F1 DK4 | Norm F1 DK3 | Norm F1 DK4 | Norm F1 DK4 loose |
|---|---|---|---|---|---|
| gpt-oss-120b (main) | 0.379 | 0.355 | 0.128 | 0.130 | 0.349 |
| gemma4:31b (repeat) | 0.524 | 0.486 | 0.219 | 0.249 | 0.320 |
| Claude Opus 5.5 (reference) | 0.594 | 0.594 | 0.315 | 0.315 | 0.484 |
| Claude Sonnet 5.5 (scope v3 base) | 0.383 | 0.381 | 0.037 | 0.038 | 0.321 |

![Extraction F1 by model.](figures/chart-rq1.png){#fig:chart-rq1}

The Sonnet row is the scope v3 knowledge base; because 219 gold units have identical text in both scopes, its claims were scored after moving sentence positions to scope v1.

**Answer.**
The language model extracts far more of the gold slots than the rules do: strict slot F1 rises from 0.050 to 0.379 and strict norm F1 from 0.021 to 0.128.
The expectation that the model beats the rules therefore holds in direction and size, but the absolute level is low: even the best model, Claude Opus 5.5, reaches a strict norm F1 of 0.315.
The validator costs some recall (slot recall 0.344 for DK3 and 0.307 for DK4 in the original run) and gives almost no gain in precision on the gold slots, so at this level DK4 is not a cleaner version of DK3 in the gold sense.
Loose matching shows that many extracted values are close to the gold but not identical.

**Why the numbers are low.**
Apart from Sonnet's convention-driven score discussed next, gpt-oss-120b has the lowest strict norm F1 of the models we checked.
All models use one prompt, written before the gold guide, so it does not follow the guide's conventions.
Sonnet's strict norm F1 of 0.037 is mainly a convention mismatch and not wrong content.
The gold records a short action and splits off the object (for example "ghi"), while Sonnet merges the object into the action ("ghi mức lương tính theo thời gian..."); for prohibitions the gold keeps "Không" in the action and Sonnet drops it; and where the gold marks the normative nature "unknown", Sonnet takes it from the lead-in.
Loose matching and slot F1 of Sonnet are on par with gpt-oss.
Adapting the prompt to the gold's conventions would be a new design and was not done after the held-out run.

**Caveats.**
The gold is partly single-annotator (171 of 290 sentences), partly model-drafted at adjudication, and was written by non-lawyers, so it measures agreement with the guide and not legal truth.
The knowledge base of the held-out run was fixed before the gold existed and not changed afterwards.

## 4.5. RQ2: Validation Effectiveness

**Question.**
RQ2 asks whether the validator rejects wrong norms while keeping correct ones.
Our expectation was that it detects the technical error kinds it was designed for at a high rate without rejecting correct norms.

**Setup.**
We insert planted errors into clean DK4 norms, 30 per kind, and check each record on its own.
The v3 column is the original gpt-oss base; the two v4 columns ran on 5 December 2026, offline, in exactly the configuration of the main run (validator v4 with lead-in inheritance) on the gpt-oss base (lookup set) and the Sonnet base (hard and validity sets).
Validator v4 accepts modality words and values borrowed from the parent unit's lead-in, chosen to reject fewer correct norms.

Table: Share of planted errors rejected, by error kind. {#tbl:rq2}

| Error kind | Designed to detect | v3, gpt-oss base | v4, gpt-oss base | v4, Sonnet base |
|---|---|---|---|---|
| Wrong unit or version | Yes | 100.0% (60/60) | 100.0% (60/60) | 100.0% (60/60) |
| Altered quote or number | Yes | 100.0% (60/60) | 100.0% (60/60) | 100.0% (60/60) |
| Invented subject, invented or inverted modality, wrong normative nature | Yes | 100.0% (109/109) | 97.2% (106/109) | 95.0% (114/120) |
| Action taken from another sentence | Yes | 100.0% (30/30) | 100.0% (30/30) | 100.0% (30/30) |
| Dropped negation, condition or exception | No | 1.3% (1/75) | 1.3% (1/75) | 1.1% (1/90) |
| Caught, over the designed kinds | | 100.0% | 98.8% | 97.8% |
| False rejects on clean norms | | 0.0% (385 norms) | 0.0% (385 norms) | 0.0% (4714 norms) |

![Detection rate by injected error group.](figures/chart-rq2.png){#fig:chart-rq2}

@fig:chart-rq2 shows the same rates by error group.
Validator v4 lets part of the invented or inverted modality errors through when the lead-in carries a different modality word: 3 of the 109 on the gpt-oss base, and 6 of the 120 on the Sonnet base.
That is the price of fewer false rejects of correct norms.

**Errors measured against the gold.**
@tbl:rq2-gold counts the norms of the original gpt-oss base inside the gold sentences that do not match any gold norm.

Table: Norms that do not match the gold (original gpt-oss base). {#tbl:rq2-gold}

| Measure | DK3 | DK4 |
|---|---|---|
| Norms in gold sentences | 197 | 174 |
| No gold match, strict (1 - P) | 85.3% | 83.9% |
| No gold match, loose (1 - P) | 60.9% | 56.9% |

**Rejection audit.**
The audit measures the validator's real precision: of the rejected norms, how many are truly wrong.
The sheet samples scope v1 norms of four extraction models as judged by validator v3, so it describes that validator and not the v4 configuration of the main run.
@tbl:rq2-audit gives the results from the adjudicated labels.

Table: Rejection-audit results, two annotators after adjudication (validator v3, four models, scope v1). {#tbl:rq2-audit}

| Measure | Value |
|---|---|
| Cohen's kappa between two annotators, five labels | 0.77 (87 of 104 identical) |
| Cohen's kappa between two annotators, wrong or not wrong | 0.65 |
| Rejected norms that are truly wrong | 30.0% (24/80) |
| Rejected norms that are correct but paraphrased or taken from the lead-in | 56.3% (45/80) |
| Rejected norms that are correct and verbatim | 13.8% (11/80) |
| Kept norms that are wrong | 29.2% (7/24) |

The overall rate hides large differences between the reasons for rejection (@tbl:rq2-audit-reason).

Table: Rejected norms by the reason validator v3 gave, with the human label. {#tbl:rq2-audit-reason}

| Reason for rejection | Rejected | Wrong | Correct, paraphrased | Correct, from lead-in | Correct, verbatim |
|---|---|---|---|---|---|
| Value found only in the lead-in of the parent unit | 45 | 9 | 1 | 35 | 0 |
| Value not found in the unit or its parents | 25 | 15 | 9 | 0 | 1 |
| Modality word of another kind | 9 | 0 | 0 | 0 | 9 |
| Other (schema, integrity, duplicate) | 1 | 0 | 0 | 0 | 1 |

The check for values that cannot be found works as intended: 24 of its 25 rejections are wrong or no longer verbatim.
The over-rejection comes from the lead-in case: 35 of 45 such norms are correct, because Vietnamese list items take their subject or modal word from the lead-in sentence (Section 2.5.7).
This is the case that validator v4, used in the main run, was changed to accept (Section 3.7), so the human labels confirm that change; the audit was not repeated for v4.
The modality check is still too strict for the nine norms it rejected, all of which are correct.
For the main extraction model, gpt-oss-120b, 4 of its 20 rejected norms and 1 of its 6 kept norms are wrong.
The two annotators agree well (kappa 0.77); their 17 differences are mainly about whether a dropped condition, exception or negation changes the meaning, which the guide labels wrong, and about five rejections for the modality word, which adjudication kept as correct.
Both annotators labeled with the model-proposed labels of Claude Opus 5.5 visible, and 95 of the 104 final labels equal the proposal, so the labels are not independent of the model and the agreement may be higher than it would be without it; with 24 kept norms, the rates are rough estimates.

**Reference edges.**
The validator checks norms, not the edges of the knowledge graph.
When candidate pairs for the link-dependent set (Section 4.6.5) were screened, 9 of 61 pairs rested on a reference that the resolver had linked to the wrong document, for example a reference to Article 16 of the Labor Code linked to Decree 145/2020; these pairs were dropped and are counted as edge errors of the graph.

**Answer.**
The validator catches 98.8% of the planted errors of the kinds it was designed for on the base used by the lookup set and 97.8% on the base used by the hard and validity sets, and it catches almost none of the semantic errors (1 of 75 and 1 of 90), as intended by its design.
The 0% false-reject rate is not evidence of precision, because the clean norms come from DK4 itself and so already passed the validator.
The gold comparison shows that most extracted norms, 83.9% of the DK4 norms in gold sentences under strict matching, do not match a gold norm; the validator checks that a norm is anchored and consistent with its source, not that it is the right norm.
The audit shows that validator v3 was too strict on real extractions: 70.0% of its rejected norms are correct, almost all of them lead-in or modality cases, while the check for values that cannot be found is precise; 7 of 24 kept norms are still wrong.
We therefore treat the expectation as supported for technical errors, and only partly supported for precision: the main source of false rejections is the lead-in case that v4 accepts, which still has to be confirmed by an audit of v4.

## 4.6. RQ3: Retrieval and Answer Quality

**Question.**
RQ3 asks whether structure (DK2) and structured, validated knowledge (DK3, DK4) improve retrieval and the quality of cited answers over fixed chunks (DK1).
The hypotheses were that DK2 and DK3 beat DK1 by at least 15% relative in evidence recall (H7), and, as part of H3, that DK4 keeps outdated units out of the context.

**Setup.**
The main run covers the held-out part of five sets: cases 9, conflict 8, complex 10, validity 9 and lookup 46 questions, 82 in total, each under four conditions (328 answers).
We pool the three hard sets (27 questions) because each is small, and report the lookup set and the validity set on their own.
Every result below is a mean over the held-out questions of that group.

### 4.6.1. Hard Sets (Scope v3)

@tbl:rq3-hard and @fig:chart-rq3 give the pooled hard sets.

Table: Pooled hard sets (cases, conflict, complex), 27 questions. {#tbl:rq3-hard}

| Metric | DK1 | DK2 | DK3 | DK4 |
|---|---|---|---|---|
| Evidence recall at 3,000 tokens | 0.578 | 0.667 | 0.665 | 0.668 |
| Correctness (judge, 0-1) | 0.519 | 0.574 | 0.611 | 0.556 |
| Fully correct (judge) | 0.185 | 0.259 | 0.296 | 0.185 |
| Citation precision by character | 0.212 | 0.335 | 0.328 | 0.336 |
| Verification load (tokens per statement) | 229.9 | 203.2 | 224.0 | 226.7 |

![Pooled hard-set metrics by condition.](figures/chart-rq3.png){#fig:chart-rq3}

Only two differences survive the Holm correction on these sets.
Citation precision of DK2 is higher than that of DK1 by 0.123 (Holm p 0.008), and the verification load of DK3 is higher than that of DK2 by 20.7 tokens (Holm p below 0.001), which means a reader must check more text per statement.
Evidence recall is 15.4% higher for DK2 than for DK1 in relative terms, which meets the size of H7, but the confidence interval of the difference touches zero (DK1 to DK2 +0.089, 95% CI -0.024 to +0.194, Holm p 0.397), so H7 is met in size and not in statistical significance.
Correctness shows no significant difference for any pair.
Within a single hard set, none of the pairs of recall or correctness is significant after Holm (the largest unadjusted difference is +0.170 recall of DK2 over DK1 on the complex set, unadjusted p 0.017).
Cases and conflict questions are hard for every condition: no answer in the cases set is fully correct, and the conflict set has one fully correct answer under each of DK2 and DK3 (0.125) and none under DK1 or DK4.

### 4.6.2. Lookup Set (Scope v1)

@tbl:rq3-lookup gives the lookup set.

Table: Lookup set, 46 questions. {#tbl:rq3-lookup}

| Metric | DK1 | DK2 | DK3 | DK4 |
|---|---|---|---|---|
| Evidence recall at 3,000 tokens | 0.970 | 0.987 | 0.987 | 0.987 |
| Correctness (judge, 0-1) | 0.946 | 0.967 | 0.978 | 0.978 |
| Fully correct (judge) | 0.891 | 0.935 | 0.957 | 0.957 |
| Citation precision by character | 0.103 | 0.195 | 0.211 | 0.208 |
| Verification load (tokens per statement) | 206.2 | 141.1 | 140.1 | 137.3 |

The lookup set is close to the ceiling (correctness 0.946 to 0.978, recall 0.970 to 0.987), so it cannot separate the conditions in answer quality.
Citation precision of DK2 is higher than DK1 by 0.093 (Holm p 0.003), and DK4 is higher than DK1 by 0.105 (Holm p below 0.001).
The verification load drops from 206.2 tokens per statement for DK1 to 141.1 for DK2 (difference -65.1, Holm p below 0.001) and to 137.3 for DK4 (difference -69.3, Holm p below 0.001).
Structured units let the model cite smaller, more exact passages, so a reader checks less text per claim.
Evidence recall and correctness show no significant difference.

### 4.6.3. Validity Set (Scope v3)

@tbl:rq3-validity and @fig:chart-validity give the validity set.

Table: Validity set, 9 questions. {#tbl:rq3-validity}

| Metric | DK1 | DK2 | DK3 | DK4 |
|---|---|---|---|---|
| Evidence recall at 3,000 tokens | 0.696 | 0.756 | 0.867 | 0.867 |
| Context with an outdated unit, 7 questions that have one (lower is better) | 0.714 | 0.714 | 0.714 | 0.000 |
| Correctness (judge, 0-1) | 0.722 | 0.778 | 0.722 | 0.778 |
| Fully correct (judge) | 0.556 | 0.667 | 0.667 | 0.667 |
| Citation precision by character | 0.088 | 0.148 | 0.165 | 0.213 |
| Verification load (tokens per statement) | 221.7 | 142.1 | 219.3 | 190.7 |

![Stale context and recall on the validity set.](figures/chart-validity.png){#fig:chart-validity}

The clearest effect of the whole study is here.
The metric is computed over the seven of the nine validity questions that have an outdated unit.
For those seven questions, DK4 placed an outdated unit in the context for 0 of 7 questions, whereas DK1, DK2 and DK3 did so for 5 of 7 (difference -0.714, Holm p below 0.001 for DK3 to DK4 and for DK1 to DK4).
This is a retrieval-side number that does not depend on the generation run; it reflects that DK4 is the only condition that uses the dated amendment edges of the knowledge graph to decide which units are in force.
The other validity metrics show no significant differences; the verification load differences between DK1, DK2, DK3 and DK4 are significant for three pairs (Holm p below 0.001, 0.028 and 0.047) but follow no consistent order of conditions.

### 4.6.4. Generation Noise and Judge Reliability

Generation was run once in the main run.
We then regenerated all 328 answers with Haiku and regraded them with Sonnet (@tbl:noise).

Table: Correctness on the pooled hard sets in two generations. {#tbl:noise}

| Generation | DK1 | DK2 | DK3 | DK4 |
|---|---|---|---|---|
| First | 0.519 | 0.574 | 0.611 | 0.556 |
| Second | 0.519 | 0.593 | 0.556 | 0.593 |
| Questions with a changed score | 2 | 1 | 3 | 4 |
| Mean of the two | 0.519 | 0.583 | 0.583 | 0.574 |

The order of DK3 and DK4 flips between the two generations, so DK3 being ahead of DK4 in the first run is generation noise and not a property of the conditions.
On the mean of two generations, correctness is still not significant for any pair after Holm (pooled hard sets, DK1 to DK2 +0.065, 95% CI -0.017 to +0.154; lookup set, DK1 to DK2 +0.027, Holm p 0.39).
Citation precision keeps its conclusions across both generations: DK2 is higher than DK1 on the pooled hard sets (+0.112, Holm p 0.018) and on the lookup set (+0.091, Holm p below 0.001), and DK4 is higher than DK1 on both (+0.099, Holm p 0.042; +0.089, Holm p 0.001).

The second author, who has no legal background, graded 32 answers blind (8 per condition: 2 complex, 2 validity and 4 lookup questions) with the general rubric.
Agreement with the Sonnet judge on answer correctness is substantial (Cohen's kappa 0.70, 27 of 32 identical), which is enough to keep Sonnet as a supplementary judge for that metric.
On whether a statement is supported, kappa is 0.50 over 167 statements, and the judge is stricter than the human (27 statements got 2 from the human and 1 from Sonnet).
For citation correctness the human chose "yes" for every statement, so agreement is 98% while kappa is 0 and carries no information.
The sample has no cases or conflict questions, so the outcome judge is not covered, and a second human grader is not available.

### 4.6.5. Exploratory Analyses of the Graph and of Query Analysis

The analyses in this section are outside the frozen sets and the Holm family of the main pairs, and they are reported as exploratory.

**Link-dependent set (scope v3).**
The hard sets were not built to need a unit that is reachable only through an edge, so on 23 November 2026 we declared a targeted test before any question was written.
Each of 30 link questions asks about a unit A that can be answered fully only with a unit B joined to A by a detail-guidance, sanction, internal-reference or amendment edge, where B is worded very differently from A; five control questions need no link.
An agent drafted the questions from the screened pairs, so the set tests a capability built from the graph itself and is not a sample of user questions.
The declared gate was that leaf-complete recall at 3,000 tokens of DK3, with the graph variant chosen by a declared rule (following resolved reference edges in both directions from the top ten records), beats DK2 by at least 0.10 on the link questions.
On the agent drafts the variant passed the gate (+0.146, 95% CI +0.066 to +0.231).

Both authors then checked every question independently for whether B is really needed and whether the reference answer and its units are complete.
They agreed on 29 of 35 completeness judgments (kappa 0.65) and on 25 of 30 judgments of whether B is needed (kappa 0.21, low because almost every answer was "needed").
The check removed 17 of the 30 link questions.
All four amendment questions were wrong: they rest on Decree 152/2020, whose provisions on foreign workers expired on 7 August 2025 by a statement in Decree 219/2025, Article 35, Clause 2, that names its subject rather than its units, the case the amendment rules leave unresolved (Section 3.7).
Several sanction questions asked about a company while the reference answer gave the fine for an individual, which Decree 283/2026 doubles for organizations, and several authority questions named one of the several bodies that can impose the fine.
Thirteen link questions were kept by both authors; afterwards, with the result for those 13 known, the authors adjudicated three questions on which they differed and kept them, so we report both subsets (@tbl:rq3-link).

Table: Leaf-complete recall at 3,000 tokens on the link questions; differences with wins and losses. {#tbl:rq3-link}

| Questions | DK1 | DK2 | DK3 | DK3, declared variant | DK3 - DK2 | Variant - DK2 |
|---|---|---|---|---|---|---|
| 30 drafts | 0.558 | 0.740 | 0.857 | 0.886 | +0.117 (8/0) | +0.146 (10/2) |
| 13 kept | 0.615 | 0.803 | 0.880 | 0.871 | +0.077 (3/0) | +0.067 (3/2) |
| 16 adjudicated | 0.578 | 0.762 | 0.887 | 0.848 | +0.125 (5/0) | +0.086 (4/2) |

On the checked questions the declared variant no longer passes the gate: +0.067 (95% CI -0.026 to +0.179) on 13 questions and +0.086 (-0.005 to +0.188) on 16, by a paired bootstrap over questions.
The graph of the main design, which follows only reference neighbors that match the question, does better: on the 16 questions it adds 0.125 to DK2 (95% CI +0.036 to +0.234; +0.077, 0.000 to +0.154, on 13) and never loses a question, but this comparison was not the declared one and the subset was fixed after the first result was known, so it is evidence of direction only.
DK2 stays ahead of DK1 on both subsets (+0.189 on 13 questions, +0.185 on 16), and the control questions reach 1.000 under every condition.

Answers generated on 23 November 2026 with the same generator and judge, before the results lock, give the same picture on the 16 questions.
Correctness is 0.633 (15 scored), 0.781, 0.750 and 0.813 for DK1 to DK4; only DK1 to DK4 is significant (+0.167, Holm p 0.036), and DK2 to DK3 is not (-0.031).
Citation precision by character is 0.199, 0.320, 0.443 and 0.428, with DK1 to DK2 (+0.122, Holm p below 0.001), DK2 to DK3 (+0.122, Holm p 0.047) and DK1 to DK4 (+0.230, Holm p below 0.001) significant within this set.
So on questions that need a linked unit, the graph helps the model cite the right passages more than it helps it reach the right conclusion.

**Query analysis for enumeration questions.**
DK3-q and DK4-q analyze the question with a model into the normative nature and the actor it asks for and keep only the norms that match.
On 12 draft enumeration questions on scope v1, labeled by one person against a provisional gold, their leaf-complete recall at 3,000 tokens was 0.375, against 0.783 for DK2 and 0.569 for DK1, because the filter by nature and actor drops the units whose norms were not extracted (the extraction covered about half of the needed units).
The result is negative and the design was not adopted; the sample is too small for more than that.

**Answer to RQ3.**
Structure helps the verifiability of answers: DK2, DK3 and DK4 let the model cite more precise passages than DK1 (significant on the lookup set and, for DK2, on the pooled hard sets), at a lower verification load on the lookup set.
The dated amendment edges of the knowledge graph, applied in DK4, remove outdated units from the context on the validity set, the only large and significant effect.
On a small link-dependent set checked by both authors, following reference edges raised evidence recall and citation precision over DK2, but the variant declared for that set did not pass its gate after the check, so this remains exploratory.
We found no significant gain in answer correctness for any condition on any set, after correction for four comparisons and across two generations.
DK3 and DK4 are almost the same as DK2 in retrieval on the hard sets, so the extracted knowledge adds no measured retrieval benefit beyond the structural units, and the order of DK3 and DK4 is within noise.
@tbl:hypotheses summarizes the outcome of each declared hypothesis of Section 1.4.

Table: Outcome of the declared hypotheses. {#tbl:hypotheses}

| Hypothesis | Evidence | Outcome |
|---|---|---|
| H1: DK2 cites more precisely than DK1 | +0.123 on the pooled hard sets (Holm p 0.008), +0.093 on the lookup set (Holm p 0.003), stable in the second generation | Supported |
| H2: DK2 recall is non-inferior to DK1 (margin 0.05) | DK2 minus DK1 on the pooled hard sets +0.089, 95% CI -0.024 to +0.194; the lower bound is above -0.05 | Supported |
| H3: unit-level validity reduces stale provisions | Stale context 0 of 7 for DK4 against 5 of 7 for DK1 to DK3 (Holm p below 0.001) | Supported for the retrieved context |
| H7: recall at least 15% higher for DK2 and DK3 than DK1 | +15.4% (DK2) and +15.1% (DK3) relative; for DK2 the confidence interval of the difference includes zero | Met in size, not significant |
| H0a, H0b: no difference DK3 against DK2 and DK4 against DK3 | No significant difference in correctness or citation precision for either pair on any set; DK3 has a higher verification load than DK2 | Not rejected |

The expectation declared before the run was that H1 holds and that H0a and H0b show no difference, and both turned out as expected; H2 and H3 also hold, and H7 holds in size only.
Grounding was not scored as a separate metric per condition, so H0a and H0b are tested on correctness and citation precision; H3 is measured on the retrieved context, not on the cited statements.

**Caveats.**
The held-out sets are small (8 to 10 questions per hard set, 9 for validity), so the intervals are wide and the study has little power for modest differences; Section 4.8 lists the other limits.

## 4.7. Error Analysis

We examine the held-out questions on which the conditions were graded differently: 18 questions and 30 cases in which a condition did worse than the best one; the categories were assigned automatically.
@tbl:errors counts the cases by category and condition (@fig:chart-errors).

Table: Cases where a condition lost to the best one, by category. {#tbl:errors}

| Category | DK1 | DK2 | DK3 | DK4 | Total |
|---|---|---|---|---|---|
| Retrieval miss | 0 | 1 | 1 | 1 | 3 |
| Missing context | 8 | 0 | 0 | 0 | 8 |
| Wrong generation | 4 | 5 | 2 | 4 | 15 |
| Wrong refusal | 1 | 1 | 1 | 1 | 4 |

![Error categories by condition.](figures/chart-errors.png){#fig:chart-errors}

The categories missing coverage and wrong extraction do not apply, because DK3 and DK4 records keep the verbatim text of DK2.
Of the cases, 2 of the 8 missing-context cases, 11 of the 15 wrong-generation cases and 2 of the 4 wrong-refusal cases reversed in the second generation.

**Findings.**
The failures of DK1 are mostly missing context: the fixed chunk contains the basis unit but cuts it off, so the model sees half a provision.
Most "wrong generation" cases reverse in the second generation, which makes them generation noise and not a difference between conditions.
The clearest systematic failure is one validity question about the 80% probation pay penalty.
DK3 and DK4 did not retrieve Article 7, clause 1 of Decree 283/2026 (where an organization is fined double), so they stated the individual's amount, in both generations; DK1 retrieved it and answered correctly.
This is an example of a retrieval loss that structure does not prevent.
A manual review of the categories is still open.

## 4.8. Threats to Validity

### 4.8.1. Internal Validity

- **Record size differs between conditions.** DK1 chunks cover more units than DK2 to DK4 records, so any-fragment recall favors DK1; we therefore use leaf-complete recall under one token budget and character-level citation precision.
- **Design choices made on dev data with model labels.** The packing variant, the DK1 chunk size, the prompt and the neighbor rule were chosen on dev data by a metric of one condition and then frozen. Ninety hard-set questions were used in pilot runs, so the hard-set held-out is not wholly unseen.
- **Validator tuned on the experiment scope.** Versions v1 and v2 were too strict, and v3 and v4 were tuned after reading pilot outputs, before any RQ2 or RQ3 measurement; this is recorded in the decision log.
- **Generation and judge noise.** The second generation flips the order of DK3 and DK4, so differences of this size are not interpretable; the judge's own variation was not measured, and one human grader checked 32 answers.

### 4.8.2. Measurement Validity

- **Main extraction model and prompt.** The main extraction model, gpt-oss-120b, has the lowest strict norm F1 of the models checked on the final gold, and the extraction prompt predates the gold guide and does not follow its conventions. RQ1 and the lookup-set DK3 and DK4 results therefore describe a weak extractor, not the best that structured extraction could do.
- **Labels.** 171 of 290 gold sentences and every question label have a single annotator, and part of the adjudication and 68 question corrections were model proposals accepted as a package by students with no legal background. The gold measures agreement with the guide and not legal truth.
- **Questions drafted by models.** Their wording may sit closer to the legal text than real user questions and favor lexical retrieval; the origin of every question is recorded.
- **Token counting.** The context budget counts syllables, which may differ from the tokenizer of the generation model.

### 4.8.3. Conclusion Validity

- **Small held-out sets.** The hard sets have 8 to 10 questions and the validity set 9, so confidence intervals are wide and non-significant results mean we could not tell the conditions apart, not that they are equal.
- **Multiple comparisons.** Only the four main pairs are corrected with Holm; everything else is exploratory.
- **Dependent questions.** Paraphrases of one problem are not independent, which we handle by resampling families, but this lowers the effective sample size further.

### 4.8.4. External Validity

- **Narrow scope.** The two scopes (94 Articles of 5 documents, and 14 documents) cover Vietnamese labor law only, and they differ in corpus and extraction model, so their DK3 and DK4 numbers cannot be compared.
- **Amendment edges.** The validity benefit depends on the quality of the amendment edges of the graph, and expiry statements that name a subject instead of units were left unresolved. The check of the link-dependent set found such a case: the provisions of Decree 152/2020 on foreign workers expired on 7 August 2025 by Decree 219/2025, but the corpus still treats them as in force on later dates. The validity set is not affected, because its questions on Decree 152/2020 are dated before that day or concern its chapter on Vietnamese workers, which did not expire. The 2025 reorganization of local government (the district level was abolished and departments were merged) is also outside the corpus, so units that name those bodies are shown as they were enacted.
- **Users.** The system has been used only by the research team as annotators; no study with corporate legal or HR staff has been done.
