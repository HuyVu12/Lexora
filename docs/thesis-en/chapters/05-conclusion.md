# Chapter 5. Conclusion and Product Roadmap

## 5.1. Achievements

We set one general objective and six specific objectives in Section 1.3.
We summarize the outcome against each.

@tbl:achievements compares the outcome with each specific objective.

Table: Achievement against the specific objectives {#tbl:achievements}

| Objective | Outcome |
|---|---|
| 1. Collect, normalize and parse labor-law documents | Pinned snapshots, a parser into Chapter, Article, Clause and Point, and two frozen scopes (94 Articles; 14 documents) |
| 2. Norm-centered knowledge schema | Schema with slots, each anchored to an exact quote, offsets and a source hash |
| 3. Rule-based and LLM extraction | Both implemented; the LLM raises strict slot F1 from 0.050 to 0.379 (DK3) on the final gold set |
| 4. Automatic validator | Implemented; catches 97.8-98.8% of injected technical errors, but not semantic ones |
| 5. Retrieval, cited answers and web app | Implemented, with review and reader roles and a deployed shared instance |
| 6. Question sets, gold set and DK1-DK4 comparison | Five frozen question sets, a 290-sentence gold set, and a held-out run of 82 questions per condition |

The objectives were met at pilot scale.
The research findings are mixed, and we report them as such.

**RQ1.** On the final gold set, the rule baseline reaches a strict slot F1 of 0.050, and the main extraction model (gpt-oss-120b) reaches 0.379 (DK3) and 0.355 (DK4).
Strict norm-level F1 stays low (0.128 and 0.130), and loose norm-level F1 is 0.340 and 0.349.
Extraction quality is therefore modest and extracted norms must stay review-only.

**RQ2.** The validator caught 100.0% of injected errors of the technical types in the original store and 97.8-98.8% after the version 4 changes.
It caught 1.3% (1 of 75) of injected semantic errors in the first store, and 1.1% (1 of 90) in the second.
The validity filter removed stale units: stale units appeared in the context for 5 of the 7 validity questions that have one (0.714) for DK1 to DK3 and for none (0.000) for DK4 (Holm p 0.001).

**RQ3.** Correctness did not differ significantly between DK1 and DK4 in any question set after Holm correction.
Citation precision by character improved significantly from DK1 to DK2 on the lookup set (+0.093, p Holm 0.003) and on the pooled hard sets (+0.123, p Holm 0.008), and from DK1 to DK4 on the lookup set (+0.105, p Holm < 0.001).
The recall hypothesis H7 was met in size (+15.4% relative for DK2 over DK1 on the pooled hard sets) but not in statistical significance.

## 5.2. Technical and Scientific Contributions

1. **An evidence-anchored knowledge contract.** Every claim is tied to a quote with Unicode offsets and a SHA-256 of the normalized text, and a validator checks it.
2. **A reproducible four-condition comparison.** DK1-DK4 share the same questions, retrieval settings, generator and judge, with preflight fairness checks and paired bootstrap statistics with Holm correction.
3. **A validity-aware knowledge base.** Amendment edges built from pinned snapshots allow unit-level filtering of stale text.
4. **A review-first web application.** Reviewers decide each claim and each uncovered sentence before publication, readers only see approved claims, and a monitoring page logs model use without storing prompts.
5. **Honest negative results.** The thesis shows where structure helps (citation precision, stale context) and where it does not (correctness), with the semantic-error gap stated openly.

## 5.3. Limitations

We list the limits that the reader must keep in mind.

- **Pilot scale.** The corpus covers 94 Articles for the lookup set and 14 documents for the hard and validity sets. Generality beyond labor law was not measured.
- **Labels by non-lawyers.** The two team members have no legal background. Labels check text against text and are not legal confirmation. A part of the question labels began as model proposals and were then reviewed.
- **Small held-out sets.** The cases, conflict, complex and validity sets have 8 to 10 questions each in the held-out part, so non-significant results do not show equality.
- **Correctness not significant.** The order of DK3 and DK4 on correctness flipped between two generations, and a second generation did not make any pair significant.
- **Semantic errors.** The validator does not detect dropped negations, conditions or exceptions.
- **Modest extraction.** Strict norm-level F1 is at most 0.130 for the main model, and the Sonnet 5.5 base differs from the gold conventions.
- **Judge.** The answer judge is a model; against one human grader the correctness kappa was 0.70 and the supported-claim kappa 0.50, and no second human grader exists.
- **Pending audit.** The rejected-claim audit sheet of 104 rows had no labels at the time of the results lock.
- **Model provider.** The scope v3 knowledge base was built with a closed model, which departs from the open-weight plan in the proposal.

## 5.4. Product Roadmap and Future Work

The roadmap uses relative quarters from the end of this project and follows `docs/planning/target-stack-2026-11-06.md`, where PostgreSQL was postponed until after the MVP freeze.
It is a plan, not a commitment, and its order depends on the pilot results in Section 4.9.6.

@tbl:roadmap gives the roadmap.

Table: Product roadmap {#tbl:roadmap}

| Phase | Timeframe | Items |
|---|---|---|
| 1. Hardening | Q1 | PostgreSQL storage beside SQLite (pgvector when the base is large enough), backups, access control review |
| 2. Pilot and user study | Q1-Q2 | Pilot with a few HR teams, measure review throughput, acceptance and time saved, a formal user study |
| 3. Trust | Q2 | Semantic validation for negation, condition and exception; second human grader and complete audit labels |
| 4. Expert review | Q2-Q3 | Lawyer review partners who approve and sign knowledge-base packs |
| 5. Coverage | Q3-Q4 | More legal domains (for example social insurance and enterprise law), automated change tracking of source documents |
| 6. Deployment options | Q4 | On-premise package with an open-weight model, installation guide and update channel |

**Prototype tools built after the results lock.**
After the result files were frozen on 5 December 2026, the team built seven tools for HR and legal staff on top of the same evidence base.
They run in the code base as working prototypes, but none of them was evaluated: no number in Chapter 4 uses them, and their value is a question for phase 2.
Each keeps the rule of the main system that every statement points to an exact statute quote.

- **Statutory benefit calculator.** Severance and job-loss allowance, overtime pay, annual leave and probation pay by fixed rules, each step citing a scope v3 unit and its verbatim quote.
- **Point-in-time lookup.** One Article as it stood on a chosen date, with unit-level statuses and the amendments that apply, from the same validity layer as DK4.
- **Labour contract check.** The ten main contents of Article 21(1) of the Labour Code and the probation limits, found by cue words in a contract that is read in memory and never stored.
- **Source re-check.** A base document is fetched again from vbpl.vn on request; Lexora shows its reported effect status and flags approved claims whose unit text no longer appears verbatim, a manual first step toward the change tracking of phase 5.
- **Conversation export.** A Word file and a print page of one conversation with every cited quote, its unit ID and the not-legal-advice note.
- **OCR for scans and photos.** A local Tesseract engine with Vietnamese data reads scanned PDFs and photos; the reviewer must proofread every page beside its image before a draft is made, because evidence offsets anchor to the corrected text.
- **House rules check.** Each clause of a company's house rules is compared with candidate provisions in force by a capped, confirmed Claude call that may cite only those candidates; the estimated calls and cost are shown before anything is sent, and the verdicts are suggestions for review.

Before any claim about these tools, each needs its own evaluation: calculator results against worked examples checked by a lawyer, the contract and house-rules checks against labelled documents, the character error rate of OCR on real scans, and the share of re-check flags that were real changes.

**Future research.** Next experiments should use labels from lawyers, larger held-out sets, a second human grader, and a re-run of extraction with prompts aligned to the gold conventions as a new, separately reported design.

## 5.5. Conclusion

Lexora shows that a labor-law question answering system can keep every statement tied to an exact, hashed quote and gate it behind human review.
In our pilot, structure did not make answers significantly more correct.
It did make citations more precise, and validity edges removed stale text from the context.
The validator is reliable for technical errors and blind to semantic ones, and extraction remains modest, so human review is essential and not optional.
We therefore position Lexora as a review-first assistant for legal and HR staff, and the next step is to test it with real users and lawyers before any wider claim.
