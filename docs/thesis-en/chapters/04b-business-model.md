## 4.9. Entrepreneurial Orientation and Business Model

This section turns the research prototype into a business hypothesis.
We state plainly that every commercial statement below is a hypothesis to be validated with real users; none of it has been tested in the market.
We cite no market-size statistics, because we did not verify any that we could rely on.

### 4.9.1. Value Proposition and Customer Segments

Lexora gives corporate legal and HR staff answers to Vietnamese labor-law questions that are traceable to an exact quote in the source text.
Every claim in the knowledge base carries a character offset and a SHA-256 hash of the normalized source, and only claims approved by a human reviewer are retrievable in chat (Sections 3.5 and 3.9).
The value proposition therefore rests on three points.
First, an answer can be checked in seconds against the original wording, which addresses the hallucination risk described in Section 2.5.1.
Second, validity filtering keeps amended or repealed units out of the context: on the validity set, the share of questions with an outdated unit in the context fell from 0.714 (DK1 to DK3) to 0.000 (DK4) (Section 4.6).
Third, a knowledge base reviewed once can be reused by many readers, so the expensive step (expert review) is amortized.

We define two segments.
The primary segment is legal and HR staff of Vietnamese enterprises who answer recurring employment questions, such as probation pay, contract termination and working time.
Within it, reviewers (in-house legal staff) build and approve the knowledge base, and readers (HR staff) ask questions on the published base.
The later segment is law firms and HR service providers who serve several client companies and could reuse reviewed knowledge-base packs.
We deliberately do not target the general public, because the system gives review-only support and not legal advice.

### 4.9.2. SWOT Analysis

@tbl:swot and @tbl:swot2 give the SWOT analysis.

Table: SWOT analysis of Lexora, strengths and weaknesses {#tbl:swot}

| Strengths | Weaknesses |
|---|---|
| Exact-quote evidence with offsets and hashes for every claim | Pilot scale: 94 Articles in scope v1 and 14 documents in scope v3 |
| Human review gate before any claim is answerable | Labels by two non-lawyers; extraction F1 modest |
| Validity filtering removes stale units | Semantic errors (dropped negation or exception) not caught by the validator |
| Runs locally or on a small VM; standard-library core | Only Vietnamese labor law covered; no user study yet |

Table: SWOT analysis of Lexora, opportunities and threats {#tbl:swot2}

| Opportunities | Threats |
|---|---|
| Recurring labor-law changes create demand for maintained, dated knowledge | General-purpose chatbots and established legal databases may add citation features |
| Firms that cannot send data out may value an on-premise package | Personal-data and professional-liability rules constrain deployment |
| Reviewed knowledge-base packs can be reused across clients | Dependence on external model providers (price, availability, terms) |
| Open-weight models reduce provider dependence | Legal text changes faster than a small review team can follow |

The most important strength is verifiability, and the most important weakness is review capacity: the system helps only as far as reviewers can approve claims.
Our results support the first (citation precision gains in Section 4.6) and do not remove the second (Section 4.8).

### 4.9.3. Business Model Canvas

@tbl:bmc summarizes the business model as a canvas.

Table: Business Model Canvas for Lexora (hypotheses) {#tbl:bmc}

| Block | Content |
|---|---|
| Customer segments | Corporate legal and HR teams; later law firms and HR service providers |
| Value propositions | Cited, checkable answers on labor law; reviewed and dated knowledge; stale-unit filtering |
| Channels | Direct pilots with HR teams; HR and legal communities; partnerships with law firms |
| Customer relationships | Guided onboarding, shared review sessions, update notices when the law changes |
| Revenue streams | Per-seat subscription; on-premise licence; paid knowledge-base packs (all hypotheses) |
| Key resources | Source library with pinned snapshots, review workbench, evaluation protocol, reviewer time |
| Key activities | Ingesting new documents, extraction and validation, human review, monitoring answer quality |
| Key partners | Lawyers as review partners; model providers; hosting provider; official legal sources such as vbpl.vn |
| Cost structure | Model calls, hosting, human review time, development and maintenance |

### 4.9.4. Revenue Model and Pricing Hypotheses

We list three revenue hypotheses and no prices, because we have no evidence on willingness to pay.

1. **Per-seat subscription (H-R1).** A monthly fee per reader seat, with a lower number of reviewer seats. We expect HR teams to pay for time saved on repeated questions. To validate: ask pilot teams whether they would pay, and at what order of magnitude, after four weeks of use.
2. **On-premise licence (H-R2).** A yearly licence for firms that cannot send questions or documents to external services. This depends on running an open-weight model locally, which we have only partly tested (the main extraction model in the first scope was an open-weight model, but the second scope used a closed model; see Section 4.2).
3. **Knowledge-base packs (H-R3).** Paid, lawyer-reviewed packs for a legal domain with regular updates. This only works if lawyers review and sign off, which the current team cannot do.

### 4.9.5. Cost Structure

The cost drivers below come from the project itself.

**Model calls.** Calls go through Claude Code or the 9Router provider, with one fixed model per run and a call budget.
According to `docs/decisions.md`, the main T19 run on the held-out questions cost 10.13 USD, the second generation run 9.92 USD, and together with the human-grading check the model spend of the main run and its checks was 20.05 USD, within a budget of about 30 USD set for the improvement phase.
Building the scope v3 knowledge base with Sonnet 5.5 cost 16.97 USD.
These are costs of a research run on a small corpus, not a forecast of production cost.
One point matters for scaling: knowledge-base construction is a one-off cost per document version, while answer cost grows with usage.

**Hosting.** The shared annotation deployment runs on one GCP e2-micro VM shared with other services (`docs/deploy-gcp.md`), and the app used about 85 MB of memory when measured.
Semantic search uses a BGE-M3 model served from a separate CPU studio over an SSH tunnel.
We have not measured a production hosting cost, and none is claimed here.

**Human review time.** This is the largest cost we expect, but we did not measure it per claim.
We did not log reviewer minutes per Article.
Reviewing 4,714 DK4 claims in the scope v3 base by hand would be a substantial effort, which is why review throughput is the first metric in Section 4.9.6.

### 4.9.6. Go-to-Market and Lean Startup Validation Plan

We follow a build-measure-learn loop with three stages.

1. **Problem interviews (weeks 1-4).** Talk to legal and HR staff in a few companies about how they answer labor-law questions today. Learn what they trust and what they cannot accept.
2. **Pilot with a few HR teams (weeks 5-16).** Deploy on a local machine or a private VM, load the labor-law knowledge base, let one reviewer approve claims and let HR readers ask real questions.
3. **Pricing and packaging test (weeks 17-24).** Offer subscription and on-premise options to pilot teams and record the responses.

@tbl:metrics lists the pilot metrics.

Table: Pilot metrics and decision thresholds {#tbl:metrics}

| Metric | How measured | Threshold to proceed |
|---|---|---|
| Review throughput | Claims approved per reviewer hour | To be agreed after the first pilot week |
| Answer acceptance | Share of answers that readers mark as useful and supported | To be agreed with pilot teams |
| Time saved | Minutes per question compared with the current method | To be agreed with pilot teams |
| Stale-answer rate | Answers citing a unit that is no longer in force | Zero tolerated; each case reviewed |
| Willingness to pay | Stated and actual commitments | At least one paid pilot |

We set the thresholds only after a baseline week, because choosing them now would be arbitrary.
The first channel is direct contact, since the target group is small and trust matters more than reach.

### 4.9.7. Legal and Ethical Constraints

**Not legal advice.** Lexora presents source passages and cited statements for review.
The interface and the documentation state that outputs are review-only until approved, and that approved claims are not a legal opinion.
Our labels were created by two team members without legal training, so a lawyer must confirm any use in practice.

**Data protection.** Questions and documents may contain personal data of employees.
Decree No. 13/2023/ND-CP applied from 1 July 2023 [@vietnam2023decree13].
From 1 January 2026 it was replaced by the Law on Personal Data Protection (Law No. 91/2025/QH15) and its implementing Decree No. 356/2025/ND-CP [@vietnam2025pdpl].
We are not lawyers and have not assessed Lexora against the new rules; a deployment would need that review.
The design choices that help are the following: the monitoring log stores metadata only and never prompts or answers, the knowledge base is built from public legal text, and an on-premise option keeps questions inside the customer.

**Transparency and accountability.** Every answer shows its sources, the reviewer who approved each claim is recorded, and the experiment reports non-significant results as non-significant.
We do not claim that Lexora improves answer correctness; Section 4.6 shows that this difference is not significant in our pilot.
