# Chapter 5. Conclusion and Product Roadmap

## 5.1. Achievements

@tbl:achievements compares the outcome with each specific objective of Section 1.3.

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
The research findings are mixed, and Sections 4.4 to 4.6 give the detailed answers to RQ1 to RQ3: extraction is modest, the validator catches technical but not semantic errors, and structure improves citation precision and removes stale text without a significant gain in correctness.

## 5.2. Technical and Scientific Contributions

1. **An evidence-anchored knowledge contract.** Every claim is tied to a quote with Unicode offsets and a SHA-256 of the normalized text, and a validator checks it.
2. **A reproducible four-condition comparison.** DK1-DK4 share the same questions, retrieval settings, generator and judge, with preflight fairness checks and paired bootstrap statistics with Holm correction.
3. **A validity-aware knowledge graph.** Structural, reference and dated amendment edges built by rules from pinned snapshots; the amendment edges produced the clearest effect of the study, removing stale units from the context on the validity set.
4. **A review-first web application.** Reviewers decide each claim and each uncovered sentence before publication, readers only see approved claims, and a monitoring page logs model use without storing prompts.
5. **Negative results reported in full.** Structure improved citation precision and removed stale context but not correctness, and the validator misses semantic errors.

## 5.3. Limitations

We list the limits that the reader must keep in mind.

- **Pilot scale.** The corpus covers 94 Articles for the lookup set and 14 documents for the hard and validity sets. Generality beyond labor law was not measured.
- **Labels by non-lawyers.** The two team members have no legal background. Labels check text against text and are not legal confirmation. A part of the question labels began as model proposals and were then reviewed.
- **Small held-out sets.** The cases, conflict, complex and validity sets have 8 to 10 questions each in the held-out part, so non-significant results do not show equality.
- **Correctness not significant.** The order of DK3 and DK4 on correctness flipped between two generations, and a second generation did not make any pair significant.
- **Semantic errors.** The validator does not detect dropped negations, conditions or exceptions.
- **Modest extraction.** Strict norm-level F1 is at most 0.130 for the main model, and the Sonnet 5.5 base differs from the gold conventions.
- **Judge.** The answer judge is a model; against one human grader the correctness kappa was 0.70 and the supported-claim kappa 0.50, and no second human grader exists.
- **Audit with one annotator.** The 104-row rejection audit was labeled by one author after the results lock, with model proposals visible (94 of 104 labels equal them), and it covers validator v3, not v4; no agreement can be measured.
- **Model provider.** The scope v3 knowledge base was built with a closed model, which departs from the open-weight plan in the proposal.

## 5.4. Product Roadmap and Future Work

The roadmap uses relative quarters from the end of this project and follows the target stack decided in November 2026, in which PostgreSQL was postponed until after the MVP freeze.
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
After the result files were frozen on 5 December 2026, the team built seven prototype tools for HR and legal staff on the same evidence base: a statutory benefit calculator, a point-in-time Article lookup, a labor contract check, a source re-check against vbpl.vn, a conversation export, OCR for scanned documents and a house rules check.
Each keeps the rule that every statement points to an exact statute quote, but none was evaluated and no number in Chapter 4 uses them.
Each needs its own evaluation in phase 2, for example calculator results against worked examples checked by a lawyer and the character error rate of OCR on real scans.

**Future research.** Next experiments should use labels from lawyers, larger held-out sets, a second human grader, and a re-run of extraction with prompts aligned to the gold conventions as a new, separately reported design.

## 5.5. Conclusion

Lexora shows that a labor-law question answering system can keep every statement tied to an exact, hashed quote and gate it behind human review.
In our pilot, structure did not make answers significantly more correct.
It did make citations more precise, and the amendment edges of the knowledge graph removed stale text from the context.
The validator is reliable for technical errors and blind to semantic ones, and extraction remains modest, so human review is essential and not optional.
We therefore position Lexora as a review-first assistant for legal and HR staff, and the next step is to test it with real users and lawyers before any wider claim.
