# Defense script: Lexora (20 minutes, English)

Slides: `docs/defense/slides/index.html` (open in Chrome or Edge, press F for fullscreen).
Keys: right arrow or Space for next, left arrow for back, P plays or pauses the video on slide 17, N shows the speaker name, G shows all slides.
Demo videos: slide 17 embeds `docs/defense/video/lexora-demo-only-en.mp4` (demo steps only).
The full story videos `lexora-demo-en.mp4` and `lexora-demo-vi.mp4` (problem, demo, results, pros and cons) are for viewing outside the talk.
Each video has a matching `.srt` subtitle file.

Split: Kha presents slides 1-10 (problem, idea, knowledge base, RQ1, RQ2), Vũ presents slides 11-21 (RQ3, demo, business, conclusion).
Target time: Kha about 9.5 minutes, Vũ about 10.5 minutes.
Every number below is copied from the slides, which come from `docs/results/ket-qua-rq-2026-12-05.md`.

Ghi chú chung (VN): nói chậm, mỗi slide một ý chính.
Không đọc nguyên văn bảng số, chỉ nói con số quan trọng.
Khi bị hỏi về con số, trả lời đúng như slide và nói rõ đâu là kết quả "không có ý nghĩa thống kê".

---

## Slide 1. Title (Kha, 0:30, total 0:30)

Good morning, members of the committee.
I am Nguyen Thanh Kha, and this is my teammate Nguyen Tran Huy Vu.
Our thesis is "Research and Development of a Legal Question Answering System Based on RAG with a Structured and Verifiable Legal Knowledge Base", supervised by Dr. Ho Phan Hieu.
The product is called Lexora, and it works on Vietnamese labor law.

> VN: Chào hội đồng, giới thiệu tên hai người, tên đề tài, GVHD. Không cần giải thích gì thêm ở slide này.

## Slide 2. The problem (Kha, 1:00, total 1:30)

HR staff answer the same legal questions every week: probation pay, overtime, termination.
Large language models can answer these questions fluently, but fluent is not the same as grounded.
A study by Magesh and colleagues in 2024 found that commercial legal AI tools hallucinated in 17 to 33 percent of answers.
A model can cite an Article that does not exist, mix up two decrees, or quote a provision that was replaced last year.
For an HR officer, acting on such an answer means fines and disputes for the company.
So our question is: can we build a legal QA system where every claim is traceable to an exact quote, and can we measure whether that structure actually helps?

> VN: Nhấn mạnh "trả lời trôi chảy không có nghĩa là có căn cứ".
> Con số 17-33% là của nghiên cứu ở Mỹ (Magesh et al., 2024), không phải của nhóm.

## Slide 3. Why labor law is hard (Kha, 0:50, total 2:20)

Labor law is hard for retrieval for three reasons.
First, it is spread out: the Labor Code 2019 is detailed by decrees and circulars, and amended by later laws.
Second, it is hierarchical: Chapter, Article, Clause, Point, and the meaning of a point often sits in the lead-in sentence of its clause.
Third, it changes over time.
In the example on the right, the fine for paying less than 85 percent during probation used to be in Decree 12 of 2022, which was replaced by Decree 283 of 2026.
An answer that quotes the old decree is now a wrong answer.

> VN: Chỉ vào ví dụ bên phải: Nghị định 12/2022 bị gạch, Nghị định 283/2026 là bản đang hiệu lực.

## Slide 4. Our idea (Kha, 1:20, total 3:40)

Our idea is to turn each legal sentence into a norm whose every part is an exact quote.
Here is Article 14, Clause 2 of the Labor Code.
The subject is "Hai bên", both parties.
The modality cue "có thể" means this is a permission.
The action is to conclude a labor contract orally, and the condition is a contract term of less than one month.
Each slot stores its character offsets in the normalized text, shown on the left.
A norm is valid only if the quote equals the text between those offsets and the SHA-256 of the source matches.
And every extracted norm stays "needs review" until a human reviewer approves it.
Only approved norms are used to answer questions.

> VN: Đợi animation tô màu xong từng phần rồi mới nói tiếp.
> Hai ý bắt buộc phải nói: (1) mỗi phần là trích dẫn nguyên văn có offset và hash, (2) chưa duyệt thì không được dùng để trả lời.

## Slide 5. Research questions (Kha, 1:00, total 4:40)

We ask three research questions.
RQ1: how accurately can a language model extract structured norms, compared with rules?
RQ2: which errors does the automatic validator catch, and which does it miss?
RQ3: does the way knowledge is represented change retrieval, answer correctness and citations?
For RQ3 we compare four conditions, each built on the one before.
DK1 uses fixed chunks of 128 tokens.
DK2 uses the structural leaf units, with their path and lead-in.
DK3 adds the norms extracted by the language model, before validation.
DK4 adds validation: it keeps only the accepted norms and, on the larger scope, only the units in force on the question date.

> VN: DK = "điều kiện" (condition). Nếu bị hỏi vì sao 4 điều kiện: mỗi bước thêm một lớp tri thức lên bước trước.
> Nói thật: ở scope v3, DK4 khác DK3 ở cả bộ kiểm chứng và lọc hiệu lực, nên không tách riêng được tác dụng từng phần; ở bộ tra cứu (scope v1) hai điều kiện chỉ khác bộ kiểm chứng.

## Slide 6. System architecture (Kha, 1:10, total 5:50)

This is the architecture in three layers.
The first layer builds the knowledge base offline: we take the official source, store an immutable snapshot with its hash, parse it into units, extract norms, validate them, and a human reviews them before an immutable revision is published.
The second layer is the question answering pipeline of our experiment: retrieval combines BM25 and BGE-M3 dense vectors with rank fusion and a reranker, in DK4 a validity filter drops superseded units, the context is packed into a 3,000-token budget, and the generated answer may only cite quotes from that bundle.
The third layer is the web application, with FastAPI and SvelteKit, on a Google Cloud virtual machine.
Its chat is simpler than the experiment: it searches only norms a human approved, and shows the exact quotes; the reranker and the validity filter are not in the chat yet.

> VN: Chờ hai hàng hộp chạy xong animation. Không cần đọc từng hộp, chỉ nói luồng tổng thể.
> Bắt buộc nói câu cuối: chat của app KHÔNG giống DK4 (chưa có reranker, chưa lọc hiệu lực). Đây là câu dễ bị hỏi xoáy nhất.

## Slide 7. Building the knowledge base (Kha, 0:50, total 6:40)

Every step of the construction leaves a versioned artifact that can be checked.
The snapshot pins the source bytes.
The normalized text is what all offsets point to; if normalization changes, we create a new version.
Candidate norms come from the rule baseline or from the model, and model values must be found verbatim in the sentence.
Empty slots of a point are inherited from the lead-in sentence of its clause.
The validator decides which norms enter DK4, amendment edges add dates per unit, and the human review and publication close the loop.

> VN: Slide này đi nhanh, ý chính là "mọi bước đều có thể kiểm tra lại".

## Slide 8. Evaluation data (Kha, 0:50, total 7:30)

We evaluate on two frozen scopes.
Scope v1 has 94 Articles from 5 documents, used for the lookup questions.
Scope v3 has 14 documents, used for the hard sets and the validity set.
In total we froze 272 questions, and 82 of them are held out for the main run.
For RQ1 we built a gold set of 290 sentences from 40 Articles: I labelled all of them, Vu labelled 101 independently, and we resolved the differences.
The table shows the five question sets, from simple lookups to real cases, conflicts between provisions, complex questions across documents, and validity questions about the law in force on a date.

> VN: Nếu hỏi "ai gán nhãn": hai thành viên nhóm, không có nền tảng luật; nói rõ đây là giới hạn (slide 19).
> Gold: 171/290 câu chỉ một người gán; quyết định đối soát do Claude Code soạn nháp, Vũ chấp nhận cả gói (báo cáo mục 4.3). Bộ câu hỏi: Kha gán nhãn, không có kappa.

## Slide 9. RQ1: extraction quality (Kha, 1:10, total 8:40)

For RQ1 we compare the rule baseline with four language models on the gold set, using the same prompt.
The rules reach a strict slot F1 of only 0.050.
The main extraction model, gpt-oss-120b, reaches 0.379 before the validator and 0.355 after it, and Claude Opus 5.5 reaches 0.594.
So language models are far better than rules.
But strict norm-level F1, where every slot of a norm must match, stays modest: 0.130 for the main model and 0.315 for Opus.
Sonnet has a low strict norm F1 of 0.038, but this is mostly a convention mismatch with our gold guide: for example, it merges the object into the action.
This is why every extracted norm still goes through human review.

> VN: Slot F1 = đúng từng phần; Norm F1 = đúng cả quy phạm.
> 0,379 (DK3) là số trong tóm tắt báo cáo; 0,355 (DK4, sau kiểm chứng) là số trên cột biểu đồ. Cùng một model.
> Nếu hỏi vì sao chọn gpt-oss-120b dù thấp nhất: đó là model chính khi bắt đầu (mã nguồn mở, chạy được qua 9Router); prompt viết trước khi có hướng dẫn gold; đã ghi là giới hạn.

## Slide 10. RQ2: validation effectiveness (Kha, 0:50, total 9:30)

For RQ2 we planted errors into clean norms and checked what the validator catches.
Technical errors are caught almost completely: a wrong unit or version, an edited quote or number, an action copied from another sentence, all at 100 percent, and fabricated actors or modality cues at 95 to 100 percent.
But semantic errors are not: when we drop a negation, a condition or an exception, the validator catches only 1 of 75.
The quote is still exact, so the check passes, but the meaning has changed.
That is exactly why human review stays in the loop.
We also both labelled 104 real rejected and kept norms, with a Cohen's kappa of 0.77: only 24 of 80 rejected norms were really wrong, mostly because list items take their subject from the lead-in sentence, which the validator of the main run now accepts.
Now Vu will present the retrieval and answer results.

> VN: Câu chốt: "validator bắt lỗi kỹ thuật, không bắt lỗi ngữ nghĩa".
> Kiểm định quy phạm bị loại: hai người gán, kappa 0,77, chỉ 24/80 bị loại là sai thật (Bảng 4.7 và 4.8 trong báo cáo); làm sau khi khóa kết quả và kiểm trên validator v3, không phải v4.
> Chuyển lời: "Now Vu will present...", Vũ bước lên, Kha bấm sang slide 11 hoặc đưa remote.

---

## Slide 11. RQ3: main run (Vũ, 0:50, total 10:20)

Thank you, Kha.
For RQ3 we designed a fair comparison: the same questions and the same pipeline, with four representations of the knowledge.
All four conditions share the same corpus, questions, retriever and a 3,000-token budget.
Answers are generated by Claude Haiku 5.5 and graded blind by Claude Sonnet 5.5, on held-out questions frozen on 5 December 2026.
We use a paired bootstrap with 10,000 rounds, clustered by paraphrase family, and Holm correction over the four main pairs.
Automatic preflight checks refuse a run if the shared settings differ.
We measure retrieval recall, answer correctness and citation precision with verification load.

> VN: Nhấn mạnh "công bằng": chỉ thay đổi cách biểu diễn tri thức.
> Holm = hiệu chỉnh cho nhiều phép so sánh.

## Slide 12. RQ3: hard sets pooled (Vũ, 1:20, total 11:40)

These are the pooled hard sets, 27 questions.
Leaf-complete recall rises from 0.578 for DK1 to about 0.67 for the structured conditions.
Correctness goes from 0.519 for DK1 to between 0.556 and 0.611 for the others.
However, after Holm correction, the differences in recall and correctness are not significant.
The one significant result here is citation precision: DK2 is 0.123 higher than DK1, with a Holm p-value of 0.008.
In other words, structure makes the passages we cite more precise, but on this sample it does not yet make the answers more correct.

> VN: Phải nói rõ "not significant" cho recall và correctness, đừng để hội đồng hiểu là DK3 tốt nhất.
> 27 câu là nhỏ, chỉ hiệu ứng lớn mới có ý nghĩa.

## Slide 13. RQ3: lookup and validity sets (Vũ, 1:00, total 12:40)

On the validity set, the clearest effect of the whole study appears.
For seven questions, DK1, DK2 and DK3 put a superseded unit in the context for 5 of the 7 questions, 71.4 percent.
DK4, with unit-level validity, brings this to zero.
The set is small and built from the same amendment data, so we read it as proof that the filter works, not as the size of its effect.
On the lookup set of 46 questions, correctness is near the ceiling for every condition.
But citation precision doubles, from 0.103 for DK1 to 0.195 for DK2 and 0.208 for DK4, and the number of tokens a reader must check per claim drops from 206 to about 140.

> VN: Đây là khác biệt rõ nhất, nhưng chỉ nói "0 trên 7 so với 5 trên 7", không nói "loại hoàn toàn".
> Nếu bị hỏi về p < 0,001: chỉ năm câu tách được các điều kiện, kiểm định dấu chính xác cho p = 0,06 (báo cáo mục 4.6.3).
> "Tokens per claim" = lượng chữ người đọc phải kiểm tra cho mỗi khẳng định.

## Slide 14. How much can we trust these numbers? (Vũ, 0:50, total 13:30)

We measured the noise before drawing conclusions.
First, Haiku answered every question a second time; DK3 and DK4 swap places between the two runs, so their order is generation noise.
Second, I graded 32 answers blind myself, and the agreement with the Sonnet judge on correctness is a Cohen's kappa of 0.70, which is substantial; Sonnet is stricter on support.
On the mean of both runs, no correctness pair is significant, while the citation precision gains of DK2 and DK4 over DK1 are significant; for DK4 on the hard sets, the first run alone was not enough, with a p-value of 0.071.

> VN: Kappa 0,70 = mức đồng thuận khá cao.
> Câu chốt: kết luận về citation precision đứng vững, kết luận về correctness thì không.

## Slide 15. Error analysis (Vũ, 0:50, total 14:20)

We looked at the 18 held-out questions where the conditions disagree, with 30 failures in total.
For DK1, 8 of its 13 failures come from cut context: the fixed chunk contains the right unit, but cut in half.
For the other conditions most errors are generation errors, and 11 of 15 of them flip in the second run.
There is one systematic miss: on a validity question, DK3 and DK4 lose Clause 1 of Article 7 of Decree 283 of 2026, which says that an organisation pays double the fine.

> VN: Thông điệp: DK1 thua vì cắt đôi ngữ cảnh; phần lớn lỗi còn lại là nhiễu sinh câu trả lời.

## Slide 16. The product (Vũ, 0:40, total 15:00)

Beyond the experiment, Lexora is a working product.
On the left is the review workbench: each slot of a norm is highlighted on the source sentence, and the reviewer approves, rejects or edits it.
On the right is the chat: it uses only approved passages, and each answer links to its Article and Clause.

> VN: Đi nhanh, vì slide sau là demo.

## Slide 17. Demo video (Vũ, 2:15, total 17:15)

Let me show the whole flow on the real app: import, review, publish and ask.

Press P to play the embedded video (`docs/defense/video/lexora-demo-only-en.mp4`, 59 seconds, English narration).
It plays on the slide; P again pauses it, and the arrow keys still move between slides.

After the video, say:
What you just saw is the whole loop.
Every part of a norm points to the exact source sentence, every norm and every open sentence must be decided before publishing, and the answer cites Article 25, Clause 2 with one click to the exact quote.
This is why the citation and validity gains in RQ3 can be checked by a reader, not only by us.

> VN: Slide 17 phát video demo rút gọn có sẵn trên slide, bấm P để phát hoặc dừng, không cần mạng hay chạy app.
> Video 59 giây, nói thêm khoảng 1 phút để giữ đúng 2:15.
> File MP4 không có trong git: trước buổi bảo vệ kiểm tra `docs/defense/video/lexora-demo-only-en.mp4` có trên máy chiếu (bản tiếng Việt là `lexora-demo-only-vi.mp4`, 53 giây).
> Nếu hội đồng muốn xem tận tay, chạy `demo-build` ra store mới và làm lại 5 bước: nhập Điều 24-27, duyệt, phủ mọi câu, công bố, hỏi "Thử việc tối đa bao lâu với công việc cần trình độ cao đẳng?".
> Không demo trang Monitor hay Research nếu thiếu thời gian.

## Slide 18. Business model (Vũ, 0:50, total 18:05)

Following the faculty's startup orientation, we see Lexora as a review-first assistant for corporate legal and HR teams.
In-house legal staff review and publish the knowledge, and HR staff ask questions on it; later, law firms and HR service providers could reuse reviewed packs.
The value is an answer that can be checked in seconds against the exact wording, from knowledge that a named person has reviewed.
Filtering outdated provisions works in our experiment, and bringing it into the chat is the next step.
Our revenue hypotheses are a per-seat subscription, an on-premise licence for firms that cannot send data out, and lawyer-reviewed knowledge packs.
The main risks are that we have no lawyer on the team yet and that willingness to pay is not validated, so the next step is a pilot with a few HR teams.

> VN: Nói rõ đây là giả thuyết, chưa có số liệu khách hàng thật.

## Slide 19. Limitations (Vũ, 0:40, total 18:45)

We want to be clear about what these results do not show.
The held-out sets are small, from 8 to 46 questions, so only large effects can reach significance.
The labels were made by two non-lawyers, partly by one annotator, from drafts proposed by models.
The judge is a model, and we have not measured how much it changes when it grades the same answer twice.
The main extraction model has the lowest strict norm F1 of the models we checked, semantic errors pass the validator, and our rejection audit, labelled by both of us with a kappa of 0.77, shows that validator v3 rejected many correct norms.

> VN: Đọc thẳng, không né. Hội đồng đánh giá cao việc tự nêu giới hạn.

## Slide 20. Conclusion (Vũ, 0:50, total 19:35)

To conclude: structure buys precision and freshness, but not yet correctness.
Structural units make cited passages about twice as precise and cut the verification load by about a third on lookups.
With unit-level validity, none of the seven validity questions had an outdated provision in the context, against five of seven without it.
We found no significant gain in correctness, and automatic validation is blind to meaning.
Our roadmap is a pilot with HR teams, lawyer review partners, semantic validation, an extraction prompt aligned with the gold guide, PostgreSQL with pgvector, more legal domains and an on-premise package.
After the results lock we also built working prototypes of tools for HR staff, such as a benefit calculator, contract and house-rules checks and OCR for scans; they are not evaluated yet, so we make no claim about them.

> VN: Câu đầu là câu quan trọng nhất của cả bài, nói chậm.

## Slide 21. Questions (Kha + Vũ, 0:25, total 20:00)

Thank you for your attention.
We are happy to answer your questions.

> VN: Cả hai cùng đứng.
> Phân công trả lời: câu hỏi về dữ liệu, gold set, RQ1, RQ2, validator thì Kha trả lời; câu hỏi về retrieval, thống kê, RQ3, web app, triển khai thì Vũ trả lời.

---

## Likely questions (prepare short answers)

- Why not fine-tune a model? Our goal is verifiability, not a better generator; every claim must point to a quote, and fine-tuning does not give that guarantee. The four conditions isolate the effect of the representation.
- Why is correctness not better with structure? The held-out sets are small, lookup questions are near the ceiling, and generation noise is as large as the differences (slide 14).
- Can the system give legal advice? No. Outputs are review-only until approved, and the interface says it is not legal advice.
- Who checks the reviewers? Publishing records the signed-in reviewer and a reason, revisions are immutable, and a stale draft is refused.
- Personal data? Questions and bases are stored on our own server. Private bases are never sent to a model; for public bases, a model is used only after the user confirms.
- Cost? The main run and the noise check cost about 20 USD in model calls in total (thesis Section 4.9.5).
- Does the knowledge graph help beyond validity? On a small link-dependent set that both of us checked (16 questions), following reference edges raised evidence recall over DK2 by 0.125 and citation precision by 0.122, but the variant declared for that set did not pass its gate after the check, so we report it as exploratory (thesis Section 4.6.5).
- Why were 17 of 30 link questions dropped? Our check found drafts built on Decree 152/2020, whose foreign-worker part expired in August 2025 by Decree 219/2025, fines given for individuals where the question asked about a company, and authority questions that named only one of several bodies.

> VN: Nếu không chắc một con số, nói "we report it in Chapter 4 of the thesis" thay vì đoán.
