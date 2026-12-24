# Graph Report - Lexora  (2026-12-24)

## Corpus Check
- 697 files · ~2,105,299 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 54 file(s) not represented in the graph (top: .jsonl 18, .csv 13, .woff2 11)

## Summary
- 6526 nodes · 14229 edges · 353 communities (228 shown, 125 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 505 edges (avg confidence: 0.89)
- Token cost: 111,268 input · 0 output

## Graph Freshness
- Built from commit: `f49c0f31`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extraction_gold.py
- kb README
- claims-inherit-v1 (lead-in slot inheritance)
- Web security gates (HttpOnly SameSite=Strict session, POST token, Host/Origin check, CSP, no request logging)
- io.py
- app.py
- amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes)
- #lib
- dev/+page.svelte
- extraction README
- drafts/[id]/+page.svelte
- paired-stats-v1 (paired bootstrap, Holm correction)
- answer_run / answer grading / outcome_judge (no silent drops)
- lib/types.ts
- corpus-store-v1 (frozen corpus versions with bundle hash)
- orchestrate.py
- MainRun.svelte
- research/[id]/+page.svelte
- test_sources.py
- import/+page.svelte
- api
- gold/[id]/compare/+page.svelte
- RouterEmbeddings
- evaluation README
- research README
- ChatView.svelte
- pack-article-v1 (context packing P0/P1/P2)
- QuestionStore
- AccountStore
- write_jsonl
- t
- ReviewStore
- PageGuide.svelte
- graph.ts
- CorpusStore
- .comparison
- threading
- TourOverlay.svelte
- relation_run.py
- AuditStore
- providers README
- LocalEmbedder
- F-KB-02 - Vòng đời kho tri thức: nhập, review, tạo mới hoặc gộp, hỏi đáp nhiều kho
- t
- Norm-centered graph view (source left, norm center, slots right)
- create_app
- Đồ thị tri thức cho tình huống phức tạp và văn bản chồng chéo (10/11/2026)
- error_injection.py
- EmbeddingCacheTests
- GoldTests
- tours/index.ts
- anime.umd.min.js
- build_checks.py
- graph/+page.svelte
- stats.py
- Chương 4. Thực nghiệm và đánh giá
- GoldStore
- catalog.py
- contract.py
- Chương 3. Phân tích và xây dựng hệ thống
- Animation Recipes
- Components
- Clock
- ChatService
- Validity
- Worst-Case Catalog
- label-review-2026-11-15/merge.py
- OpsStore
- within_budget
- tong-quan-du-an.md
- Phương án cải thiện ĐK2-ĐK4, 22/11/2026
- Small Module READMEs
- rescore_evidence
- index.svelte.ts
- huong-dan-gan-nhan-gold.md
- package.json
- Index Record Contract
- RouterEmbeddings
- proposals.py
- csv
- Reranker
- KbKeysTests
- huong-dan-gan-nhan.md
- build_demo_videos_v2.py
- files.py
- embed_terms
- build_checks.py
- Chương 2. Cơ sở lý thuyết và nghiên cứu liên quan
- t
- build_demo_document.py
- norm_query.py
- expand_v3
- Knowledge graph — bản pilot để review
- GuideButton.svelte
- test_sources.py
- .parse
- Packer
- ImportReviewTests
- review_chat.py
- TopBar.svelte
- CoverageTests
- toast.svelte.ts
- F-KB-01 — Kho tri thức pháp lý riêng cho luật sư
- AnswerRunTests
- inherit.py
- embed_server.py
- TreePackingTests
- report
- ReviewChatTests
- read_jsonl
- kb_compare.py
- import_review.py
- AiExtractionTests
- BM25
- tour.svelte.ts
- settle
- main
- Cải thiện ĐK2-ĐK4: kết quả chạy thử (22-23/11/2026)
- ProviderError
- NormTests
- WebApiTests
- _ranker
- packing.py
- orchestrate.py
- Finding Animation Opportunities
- Nguồn local đã ghim và chat theo revision được duyệt
- 1. Đã làm
- MaterializeTests
- gold/[id]/+page.svelte
- outline
- argparse
- embed_server.py
- .claim
- legal_chain.py
- json
- Kế hoạch nghiên cứu từ 11/11 đến 20/12/2026
- DailyBars.svelte
- ._set
- OptionBTests
- 1. Đã làm
- Guides
- TopBar.svelte
- VbplSnapshotTests
- AmendingUnitTests
- lookup/+page.svelte
- plain_parser.py
- run
- test_calculators.py
- compare
- expand
- index_keys
- Animation Performance
- Demo tuần 02–08/11: upload → thực thể/KB → confirm → hỏi đáp
- Bổ sung từ kế hoạch 11/11 và các quyết định 15/11/2026
- Bảng số liệu WP2, WP3 (chạy thử, 11/11/2026)
- Workflow
- ProviderTests
- BoundedCache
- Sparkline.svelte
- features/README.md
- review_pack/build.py
- Kế hoạch triển khai đến 20/12/2026
- Kết quả
- run
- Rà soát nhãn bằng model trên corpus v3 (15/11/2026)
- amend_build.py
- Product
- check_app_browser.cjs
- check_page.cjs
- check_graph_viewer.cjs
- check_entity_graph_viewer.cjs
- Bộ câu hỏi hiệu lực v1 (nháp do model soạn, 15/11/2026)
- amend_build.py
- .comparison
- AuditStoreTests
- huong-dan-kiem-tra-quy-pham.md
- Tiến độ và kế hoạch, 16/11/2026
- Local
- CorpusTests
- condition_mode
- Element
- embed_lightning.sh
- test_sources.py
- SourceLibrary
- Building Animations in Expo
- Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026)
- Chương 1. Tổng quan
- pathlib
- Element
- agreement_sample
- .applying_edges
- budget_report.py
- LegalChainTests
- Graph thực thể–quan hệ với quy phạm làm trung tâm
- test_stats.py
- edge_scope
- StatuteLookup
- AuthTests
- test_parser.py
- Hướng dẫn gán nhãn bộ câu hỏi
- Runbook demo Lexora
- Chapter 3. Product Design and Development
- digest
- SnapshotTests
- Validity
- GapAndManualClaimTests
- README.md
- Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026)
- GoldTests
- Giám sát hệ thống: vai trò `dev` và trang Giám sát
- Lượt chính T19: kết quả trên tập held-out
- Lexora — Kế hoạch kiến trúc và kỹ thuật chi tiết
- Bộ tình huống tranh chấp lao động thực tế v1
- Rà soát nhãn bằng model (12/11/2026)
- OpenVinoEncodeTests
- render
- tsconfig.json
- LocalEmbedder
- Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio
- 8. Index và retrieval
- rules_check.py
- Đồng thuận nhãn của Kha với nhãn AI, bộ câu hỏi thực nghiệm v1 (15/11/2026)
- vs
- Bộ câu hỏi nháp: quy định đan xen giữa nhiều văn bản (conflict-v1)
- Nhập bộ hiệu lực và bộ cần liên kết lên máy chủ gán nhãn (24/11/2026)
- term-tip.js
- scripts
- Công nghệ mục tiêu: hướng tới người dùng thật
- je
- compare.py
- watch
- re
- watch
- amendment_check.py
- Kiến trúc Lexora
- Hướng dẫn gán nhãn bộ tình huống v1
- So sánh model trích xuất kho tri thức (ĐK3/ĐK4)
- ms
- test_web_api.py
- @sveltejs/kit
- ContractCheckTests
- retrieval/graph.py
- NormQueryTests
- Kết quả RQ1-RQ3 để khóa (05/12/2026)
- embeddings.py
- template
- RecordFilter
- RouterEmbeddings
- write_json
- CLAUDE.md
- Meter.svelte
- Tạo phẩm ngoài Git, sao lưu và khôi phục
- Triển khai Lexora trên VM GCP (vlexora.duckdns.org)
- Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1
- GraphIndex
- Server
- 10. Chọn model và vận hành trong Lightning Free
- 13. Đánh giá chất lượng và độ tin cậy
- 4. Dữ liệu và corpus
- 9. Quy trình hỏi đáp, làm rõ và dẫn nguồn
- Hướng dẫn duyệt nhãn 24/11/2026
- _quoted_lines
- rerank_lightning.sh
- 10. Kế hoạch báo cáo
- WP4. Hiệu lực và sửa đổi ở mức đơn vị (13-21/11)
- Writing brief for the English graduation report
- Chapter 5. Conclusion and Product Roadmap
- Local
- CliTests
- check
- RetrievalRunTests
- Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1
- ns
- Kiểm tra tay quy phạm bị loại (`rejection-audit-v1`)
- build-complex.py
- Gói duyệt nhãn 24/11/2026
- Conclusion and Product Roadmap
- @sveltejs/kit
- StatusTests
- agreement_sample
- Paragraphs
- Server
- Lexora workspace (SvelteKit app)
- publish-github.ps1
- watch_lightning.sh
- norms.py
- interim/README.md
- kb/README.md
- normalized/README.md
- raw/README.md
- pilot-resources.md
- report/README.md
- guideline-2026-11-15.md
- run-retrieval.sh
- question-drafts-mixed-v1/README.md
- guideline-link-2026-11-24.md
- guideline-validity-2026-11-24.md
- runs/README.md
- app.d.ts
- lightning/README.md
- retrieval README
- prompts/README.md
- install_on_studio.sh
- on_start.sh
- scripts/README.md
- fixtures/README.md
- Recall theo ngân sách token (tokens_to_reach, context_packing P0/P1/P2)
- ingestion README
- catalog-v1 (offline FTS5 accent-insensitive catalog)
- Immutable source snapshots with SHA-256 (no inferred validity)
- rag README
- Citation gate over approved-claim evidence bundle
- enumeration-draft-v1 (enumeration drafts from adjudicated gold)
- web README
- lexora-pilot
- 13. Đánh giá chất lượng và độ tin cậy
- run-answers.sh
- setup.py
- GoldConvertTests
- 12. Giao diện service và cấu hình
- 14. Kiểm thử, theo dõi và khôi phục
- 1. Mục tiêu, ràng buộc và quyết định chính
- 3. Kiến trúc tổng thể
- .parse
- SeveranceTests
- Nhập tài liệu nội bộ không chia theo Điều
- Tài liệu mẫu cho buổi demo
- BuildTests
- ClusteredBootstrapTests
- CrossEncoderScorer

## God Nodes (most connected - your core abstractions)
1. `digest()` - 193 edges
2. `create_app()` - 189 edges
3. `canonical()` - 141 edges
4. `read_jsonl()` - 117 edges
5. `t()` - 112 edges
6. `main()` - 103 edges
7. `write_json()` - 94 edges
8. `run()` - 92 edges
9. `ReviewStore` - 87 edges
10. `api()` - 70 edges

## Surprising Connections (you probably didn't know these)
- `Điều bị chặn khi trích Điều vào corpus v3` --references--> `excerpt()`  [INFERRED]
  experiments/amendment-check-v3/README.md → src/legal_ai/ingestion/excerpt.py
- `9.1 Đơn vị index` --references--> `approved_passages()`  [INFERRED]
  docs/features/knowledge-base-workflow.md → src/legal_ai/rag/review_chat.py
- `Architecture` --references--> `Conflict`  [INFERRED]
  CLAUDE.md → src/legal_ai/kb/import_review.py
- `Architecture` --references--> `BM25`  [INFERRED]
  CLAUDE.md → src/legal_ai/retrieval/bm25.py
- `Đã làm` --references--> `BM25`  [INFERRED]
  docs/planning/dk1-dk2-retrieval-2026-11-07.md → src/legal_ai/retrieval/bm25.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DK1-DK4 experiment condition pipeline (index records, retrieval run, packing)** — legal_ai_indexing_readme_index_record_v1, legal_ai_indexing_readme_kb_unit_records, legal_ai_evaluation_readme_retrieval_run_v1, legal_ai_indexing_readme_pack_article_v1 [INFERRED 0.85]
- **DK3 to DK4 norm KB flow (extraction, inheritance, validation)** — legal_ai_extraction_readme_norm_rules_v2, legal_ai_extraction_readme_norm_llm_v1, legal_ai_extraction_readme_claims_inherit_v1, legal_ai_validation_readme_kb_validator_v3_v4 [INFERRED 0.85]
- **Validity pipeline (amendment edges, unit status, record filter)** — legal_ai_kb_readme_amendment_rules_v2, legal_ai_kb_readme_unit_status_v2, legal_ai_kb_readme_amendment_check_v1, legal_ai_evaluation_readme_validity_filter [INFERRED 0.85]

## Communities (353 total, 125 thin omitted)

### Community 0 - "extraction_gold.py"
Cohesion: 0.13
Nodes (18): agreement(), claim_predictions(), inherited_report(), _inherited_slots(), _key(), lenient_match(), _match_norms(), _match_values() (+10 more)

### Community 2 - "claims-inherit-v1 (lead-in slot inheritance)"
Cohesion: 0.50
Nodes (4): kb-keys-gen-run-v1 (model-written retrieval keys, kb-model-keys-v1), claims-inherit-v1 (lead-in slot inheritance), kb-keys-v1 / kb-keys-v2 (index-only search keys), kb-validator-v3 / kb-validator-v4 (DK3 to DK4 claim validation)

### Community 4 - "io.py"
Cohesion: 0.04
Nodes (17): option_b_ladder(), rerank_key(), _same(), validation_steps(), claim(), KbCompareTests, KbRunTests, __init__() (+9 more)

### Community 5 - "app.py"
Cohesion: 0.06
Nodes (50): AccountCreateBody, AccountUpdateBody, AuditAcceptBody, AuditLabelBody, Body, ChatAskBody, ChatHideBody, ChatRenameBody (+42 more)

### Community 6 - "amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes)"
Cohesion: 0.50
Nodes (4): Lọc hiệu lực theo ngày as_of (validity block), amendment-check-v1 (two-person CSV check, Cohen's kappa), amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes), unit-status-v2 (per-unit validity at a date)

### Community 7 - "#lib"
Cohesion: 0.02
Nodes (109): activity, { name, size = 18, label }, PATHS, { back = '', blocks = 2, cols = false, head = true }, {
		width = '100%',
		height = '14px',
		lines = 1,
		radius = '4px',
		gap = '10px',
		last = '62%'
	}, { current }, steps, allowed (+101 more)

### Community 8 - "dev/+page.svelte"
Cohesion: 0.04
Nodes (45): allRuns, { data }, KINDS, mixed, repeated, runs, sorted, allDrafts (+37 more)

### Community 10 - "drafts/[id]/+page.svelte"
Cohesion: 0.04
Nodes (51): busy, {
		claim,
		number,
		units,
		review
	}, decide(), editing, field, newModality, note, rows (+43 more)

### Community 13 - "lib/types.ts"
Cohesion: 0.02
Nodes (84): CATEGORIES, COLORS, { data, reload }, drafts, editing, NOTES, saving, top (+76 more)

### Community 15 - "orchestrate.py"
Cohesion: 0.14
Nodes (12): analysis(), classify(), failures(), full(), jsonl(), main(), notes(), present() (+4 more)

### Community 16 - "MainRun.svelte"
Cohesion: 0.10
Nodes (20): ci(), CONDITIONS, Data, data, error, fmt(), label(), locale (+12 more)

### Community 17 - "research/[id]/+page.svelte"
Cohesion: 0.04
Nodes (43): {
		onpick,
		canFetch,
		added = new Set<string>(),
		busy = false
	}, query, results, searching, dialog, {
		open = $bindable(false),
		title,
		confirmLabel,
		onconfirm,
		tone = 'default',
		cancelLabel = '',
		children
	}, titleId, formatDate() (+35 more)

### Community 19 - "import/+page.svelte"
Cohesion: 0.03
Nodes (81): low, { result, texts = $bindable(), proofread = $bindable(false) }, zoomed, ACCEPT, IMAGE_ACCEPT, isImage(), toBase64(), OcrResult (+73 more)

### Community 20 - "api"
Cohesion: 0.04
Nodes (83): api(), confirmDelete(), save(), save(), act(), notify(), QuestionDraft, accounts (+75 more)

### Community 21 - "gold/[id]/compare/+page.svelte"
Cohesion: 0.06
Nodes (21): {
		norms = $bindable(),
		slots,
		modalities,
		selection = '',
		disabled = false
	}, GoldComparison, GoldFinal, GoldModality, GoldNorm, GoldRowStatus, bulkable, confirmBulk (+13 more)

### Community 25 - "ChatView.svelte"
Cohesion: 0.03
Nodes (80): cache, cachedAppState(), loadAppState(), owner(), finePointer(), allPublic, announce, app (+72 more)

### Community 27 - "QuestionStore"
Cohesion: 0.08
Nodes (8): main(), dice(), _now(), QuestionStore, ProposalTests, StandIn, machine(), QuestionTests

### Community 28 - "AccountStore"
Cohesion: 0.11
Nodes (12): AccountStore, check_password(), hash_password(), main(), now(), session_digest(), stamp(), validate_password() (+4 more)

### Community 29 - "write_jsonl"
Cohesion: 0.12
Nodes (14): write_jsonl(), write_plan(), _date(), metadata(), build(), detect(), document_id_of(), _expiry() (+6 more)

### Community 30 - "t"
Cohesion: 0.03
Nodes (67): allIn(), { articles, selected = $bindable([]), max = 60 }, blockedCount, choosable(), filter, groups, toggleGroup(), plainAnswer() (+59 more)

### Community 31 - "ReviewStore"
Cohesion: 0.07
Nodes (14): Architecture, claim_origin(), draft_summary(), empty_graph(), evidence_map(), finish_graph(), is_approved(), machine_claim() (+6 more)

### Community 32 - "PageGuide.svelte"
Cohesion: 0.03
Nodes (71): citationNumber(), answered, copied, extractive, none, notice, quotes, reveal() (+63 more)

### Community 33 - "graph.ts"
Cohesion: 0.16
Nodes (12): allNormsElements(), ellipsis(), EvidencePayload, GEdge, GNode, Graph, normElements(), roleClass() (+4 more)

### Community 34 - "CorpusStore"
Cohesion: 0.13
Nodes (4): CorpusStore, compute(), _now(), run()

### Community 35 - ".comparison"
Cohesion: 0.16
Nodes (4): Nhật ký quyết định, _norm_set(), provenance(), row_key()

### Community 36 - "threading"
Cohesion: 0.05
Nodes (32): cli(), gen_stats(), held_out(), judge_split(), judge_stats(), merged(), phase_gen(), stream() (+24 more)

### Community 37 - "TourOverlay.svelte"
Cohesion: 0.06
Nodes (38): backTour, blockers, Box, box, canNext, card, cardEl, cleanup (+30 more)

### Community 38 - "relation_run.py"
Cohesion: 0.09
Nodes (16): _article_of(), articles(), candidates(), extract(), one(), materialize(), request(), sample() (+8 more)

### Community 39 - "AuditStore"
Cohesion: 0.05
Nodes (24): 1. Phân tích tự động, 2. Bảng gán nhãn, 3. Nhãn, 4. Chấm và đối soát, Kiểm tra tay quy phạm bị loại (`rejection-audit-v1`), check_quote(), fail(), unit_text() (+16 more)

### Community 41 - "LocalEmbedder"
Cohesion: 0.09
Nodes (8): _file_digest(), LocalEmbedder, OpenVinoEncoder, RouterEmbedder, DeviceChoiceTests, OpenVinoEquivalenceTests, FakeRouter, RouterEmbedderTests

### Community 42 - "F-KB-02 - Vòng đời kho tri thức: nhập, review, tạo mới hoặc gộp, hỏi đáp nhiều kho"
Cohesion: 0.04
Nodes (47): 10.1 Ghim phạm vi, 10.2 Truy xuất và citation, 10. Hỏi đáp trên một hoặc nhiều kho, 11. Quyền truy cập và dữ liệu, 12. API, 13.1 Luồng màn hình, 13.2 Nội dung từng màn hình, 13. Giao diện (+39 more)

### Community 43 - "t"
Cohesion: 0.05
Nodes (48): dismiss(), Group, groupOf(), GROUPS, menuKeys(), slideIn(), cancel(), closeMenu() (+40 more)

### Community 44 - "Norm-centered graph view (source left, norm center, slots right)"
Cohesion: 0.25
Nodes (7): norm-llm-v1 (verbatim-only LLM slot extraction), norm-rules-v2 (typed norm components, cue-sentence candidates), entity-viewer.html (Sơ đồ quy phạm và thực thể), Norm-centered graph view (source left, norm center, slots right), REVIEWED_ENTITY_LINK edge (entities linked only when reviewer confirms), viewer.html (Cấu trúc văn bản và dẫn chiếu), Structure and reference graph view (Document, LegalUnit, ReferenceMention, NormClaim)

### Community 45 - "create_app"
Cohesion: 0.02
Nodes (59): 3.3.2. Data Model, plan(), create_app(), admin(), audit_score(), audit_sheet(), bad_request(), chat_ask() (+51 more)

### Community 46 - "Đồ thị tri thức cho tình huống phức tạp và văn bản chồng chéo (10/11/2026)"
Cohesion: 0.05
Nodes (43): 10. So sánh với ĐK1 và ĐK2 (bộ tình huống), 11. Hướng tiếp theo, 1.1 Bốn điều kiện đang được cài đặt thế nào, 1.2 Đồ thị hiện có, 1.3 Đồ thị đang được dùng thế nào, 1. Hiện trạng, 2.1 Ở kết quả, 2.2 Ở thiết kế ĐK3/ĐK4 (+35 more)

### Community 47 - "error_injection.py"
Cohesion: 0.11
Nodes (9): _alter_quote(), _check_setting(), _corrupted_fields(), _drop_slot(), corrupt(), run(), _slot(), _stale_version() (+1 more)

### Community 48 - "EmbeddingCacheTests"
Cohesion: 0.21
Nodes (4): dev_overview(), dev_system(), models_in_use(), EmbeddingCacheTests

### Community 50 - "tours/index.ts"
Cohesion: 0.10
Nodes (29): dev, monitorTour, users, usersTour, at, auditTour, at, chatTour (+21 more)

### Community 51 - "anime.umd.min.js"
Cohesion: 0.07
Nodes (8): ce(), de(), He, Me, Oe(), rs, St(), Ye

### Community 52 - "build_checks.py"
Cohesion: 0.17
Nodes (14): draft(), extract(), knowledge_base_graph(), render(), launch(), options(), prepare(), prepare_file() (+6 more)

### Community 53 - "graph/+page.svelte"
Cohesion: 0.06
Nodes (34): KEY_GROUPS, MODALITIES, modalityKey(), modalityTerm(), ROLE_CLASS, SLOT_ORDER, slotKey(), KbDetail (+26 more)

### Community 54 - "stats.py"
Cohesion: 0.07
Nodes (27): answers_not_in_questions(), question_scores(), verification_load(), _answer_values(), build_report(), cluster_keys(), compare(), compare_runs() (+19 more)

### Community 55 - "Chương 4. Thực nghiệm và đánh giá"
Cohesion: 0.06
Nodes (35): 4.1.1. Nguyên tắc chung, 4.1.2. Bốn điều kiện đối chứng, 4.1.3. Thiết lập dùng chung, 4.1.4. Kiểm soát công bằng, 4.1. Thiết kế thực nghiệm, 4.2.1. Bộ câu hỏi v1, 4.2.2. Bộ câu hỏi phức tạp v1, 4.2.3. Corpus v2 và bộ tình huống v1 (+27 more)

### Community 56 - "GoldStore"
Cohesion: 0.17
Nodes (3): gold_labels(), GoldStore, _now()

### Community 57 - "catalog.py"
Cohesion: 0.16
Nodes (10): check(), _cite(), _has(), _lines(), _probation(), _quote(), build_catalog(), fold() (+2 more)

### Community 58 - "contract.py"
Cohesion: 0.08
Nodes (21): build(), parse(), build_pilot(), extract_paragraphs(), legal_html(), Paragraphs, normalize(), source_span() (+13 more)

### Community 59 - "Chương 3. Phân tích và xây dựng hệ thống"
Cohesion: 0.06
Nodes (33): 3.1.1. Nguồn dữ liệu, 3.1.2. Phạm vi thực nghiệm, 3.1.3. Chuẩn hóa văn bản, 3.1.4. Tách cấu trúc văn bản, 3.1.5. Khóa phiên bản corpus, 3.1. Thu thập và chuẩn bị dữ liệu, 3.2.1. Hợp đồng dữ liệu, 3.2.2. Quy phạm (+25 more)

### Community 60 - "Animation Recipes"
Cohesion: 0.06
Nodes (34): article(), busy, category, Cite, dayHours, dayType, error, hourlyWage (+26 more)

### Community 61 - "Components"
Cohesion: 0.06
Nodes (31): Buttons, Cards / Containers, Chips, Citations, Colors, Components, Design System: Lexora, Do: (+23 more)

### Community 62 - "Clock"
Cohesion: 0.13
Nodes (6): body(), Clock, fake_encode(), IdleTests, ServiceTests, encode()

### Community 63 - "ChatService"
Cohesion: 0.08
Nodes (7): ChatService, heading(), is_plain_unit(), FakeEmbedder, HybridRetrievalTests, embed(), PlainImportTests

### Community 64 - "Validity"
Cohesion: 0.19
Nodes (3): _day(), Validity, StatusTests

### Community 65 - "Worst-Case Catalog"
Cohesion: 0.18
Nodes (12): annual_leave(), _dong(), _num(), overtime(), probation(), _result(), severance(), _step() (+4 more)

### Community 66 - "label-review-2026-11-15/merge.py"
Cohesion: 0.19
Nodes (8): Checker, load(), main(), path(), minimal(), run_validators(), short_document(), stale_pairs()

### Community 67 - "OpsStore"
Cohesion: 0.07
Nodes (11): n(), _day(), MeteredProvider, _now(), OpsStore, _percentile(), tokens(), model() (+3 more)

### Community 69 - "tong-quan-du-an.md"
Cohesion: 0.07
Nodes (29): 10. Dữ liệu và công nghệ, 11. Ứng dụng có những gì, 12. Đã có gì, còn gì, 13. Câu hỏi thường gặp, 1. Bài toán: vì sao hỏi đáp luật khó, 2. RAG: cho model "đọc tài liệu" trước khi trả lời, 3. Vấn đề của cách làm thông thường, 4. Hướng tiếp cận của đề tài (+21 more)

### Community 70 - "Phương án cải thiện ĐK2-ĐK4, 22/11/2026"
Cohesion: 0.07
Nodes (28): 1. Tóm tắt, 2.1. ĐK2, 2.2. ĐK3, 2.3. ĐK4, 2.4. Hiệu lực, 2.5. ĐK3-q, ĐK4-q, 2. Đánh giá những gì đã làm, 3.1. P3: đóng gói dạng cây và tên văn bản rút gọn (ưu tiên 1) (+20 more)

### Community 71 - "Small Module READMEs"
Cohesion: 0.50
Nodes (4): common README, normalization README, schemas README, validation README

### Community 72 - "rescore_evidence"
Cohesion: 0.14
Nodes (7): _covered(), EvidenceTree, packed_spans(), piece_ok(), question_coverage(), cover(), tau_key()

### Community 73 - "index.svelte.ts"
Cohesion: 0.06
Nodes (30): anchor, current, example, hide(), key, place(), pos, show() (+22 more)

### Community 74 - "huong-dan-gan-nhan-gold.md"
Cohesion: 0.07
Nodes (26): Bộ gold v1, Chọn mẫu (một lần cho cả bộ), Các trường hợp hay gặp trong corpus, Các ô và quy ước điền, Cách chấm điểm (để biết điều gì quan trọng), Câu không nêu quy phạm, Gold dùng để làm gì, Màn hình gán nhãn (+18 more)

### Community 75 - "package.json"
Cohesion: 0.10
Nodes (26): dependencies, animejs@^4.5.0, cytoscape@^3.34.4, @fontsource/be-vietnam-pro@^5.3.0, @fontsource-variable/source-serif-4@^5.3.1, devDependencies, svelte@^5.57.3, svelte-check@^4.7.8 (+18 more)

### Community 76 - "Index Record Contract"
Cohesion: 0.67
Nodes (3): indexing README, index-record-v1 (DK1 fixed chunks, DK2 structural records), kb_unit_records (DK3/DK4, claims_view full/compact/thin)

### Community 77 - "RouterEmbeddings"
Cohesion: 0.40
Nodes (8): f(), held_out(), load(), main(), pool(), questions(), status_counts(), write_md()

### Community 78 - "proposals.py"
Cohesion: 0.12
Nodes (16): ProviderError, candidates(), draft_questions(), draft_schema(), label_schema(), _parents(), _path(), prompt() (+8 more)

### Community 79 - "csv"
Cohesion: 0.10
Nodes (10): main(), minimal(), main(), read(), main(), audits(), main_run(), _pairs() (+2 more)

### Community 80 - "Reranker"
Cohesion: 0.09
Nodes (8): check_spec(), LazyScorer, Reranker, FakeScorer, quiet(), RerankerTests, RunIntegrationTests, spec()

### Community 81 - "KbKeysTests"
Cohesion: 0.09
Nodes (10): configs/experiments, Thiết kế chính từ 23/11/2026, Điều kiện chính và mở rộng (kế hoạch nghiên cứu 11/11), Đóng băng từ 11/11/2026, index_keys(), check_config(), KbKeys, load_model_keys() (+2 more)

### Community 82 - "huong-dan-gan-nhan.md"
Cohesion: 0.07
Nodes (26): 1. Vì sao phải gán nhãn, 2. Các khái niệm cần biết, 3. Việc 1: gán nhãn bộ câu hỏi, 4. Việc 2: gán nhãn gold trích xuất, 5. Việc 3: bảng kiểm tra quy phạm bị loại, 6. Thuật ngữ pháp luật, 7. Thuật ngữ kỹ thuật và nghiên cứu, 8. Câu hỏi thường gặp (+18 more)

### Community 83 - "build_demo_videos_v2.py"
Cohesion: 0.20
Nodes (12): build(), card_html(), chunks(), duration(), events(), make_sfx(), render_card(), run() (+4 more)

### Community 84 - "files.py"
Cohesion: 0.07
Nodes (17): center(), field(), main(), package(), Report, flush(), run(), sect_pr() (+9 more)

### Community 85 - "embed_terms"
Cohesion: 0.11
Nodes (6): bilingual(), embed_terms(), glossary_json(), render_viewer(), glossary(), GlossaryTests

### Community 86 - "build_checks.py"
Cohesion: 0.23
Nodes (14): amending_instruction(), build_link(), build_validity(), check_task(), counterpart(), doc_dates(), hl(), instruction_phrases() (+6 more)

### Community 87 - "Chương 2. Cơ sở lý thuyết và nghiên cứu liên quan"
Cohesion: 0.08
Nodes (23): 2.10.1. Đánh giá truy xuất, 2.10.2. Đánh giá trích xuất, 2.10.3. Độ đồng thuận giữa người gán nhãn, 2.10.4. Đánh giá câu trả lời, 2.10.5. Kiểm định thống kê, 2.10. Các chỉ số đánh giá, 2.11.1. Xử lý ngôn ngữ pháp lý, 2.11.2. Trích xuất quy phạm từ văn bản luật (+15 more)

### Community 88 - "t"
Cohesion: 0.09
Nodes (20): ApiError, Article, article, asOf, busy, Change, changed, dateNote() (+12 more)

### Community 89 - "build_demo_document.py"
Cohesion: 0.15
Nodes (4): scan(), docx_bytes(), _muted(), chat_export()

### Community 90 - "norm_query.py"
Cohesion: 0.09
Nodes (15): drafts(), _filled(), _scope(), _title(), actor_keys(), actor_matches(), clean(), filter_ranked() (+7 more)

### Community 91 - "expand_v3"
Cohesion: 0.19
Nodes (7): expand(), cited_records(), expand_v3(), neighbours(), _prefixes(), ExpandV3Tests, records()

### Community 92 - "Knowledge graph — bản pilot để review"
Cohesion: 0.25
Nodes (8): Dữ liệu graph, Knowledge graph — bản pilot để review, Loại node và cạnh, Lưu trữ, Lệnh tái lập, Mở và review, Resolver, Việc tiếp theo theo trọng tâm mới

### Community 93 - "GuideButton.svelte"
Cohesion: 0.12
Nodes (11): barWidth, box, { days, series, label }, every, pad, Series, slot, ticks (+3 more)

### Community 94 - "test_sources.py"
Cohesion: 0.08
Nodes (12): engine(), _images(), ocr(), _preview(), _tesseract(), encoded(), FakeTesseract, Output (+4 more)

### Community 96 - "Packer"
Cohesion: 0.17
Nodes (5): _cost(), Packer, add(), cost_of(), PackerTests

### Community 98 - "review_chat.py"
Cohesion: 0.08
Nodes (18): fuse(), covered(), default_title(), dense_floor(), gated(), hybrid_retrieve(), lexical_scores(), passage_index() (+10 more)

### Community 99 - "TopBar.svelte"
Cohesion: 0.05
Nodes (43): clearAppState(), account, after, chat, docs, home, importing, inResearch (+35 more)

### Community 101 - "toast.svelte.ts"
Cohesion: 0.21
Nodes (11): text, visibility(), clearToast(), pauseToast(), resumeToast(), schedule(), toast, ToastMessage (+3 more)

### Community 102 - "F-KB-01 — Kho tri thức pháp lý riêng cho luật sư"
Cohesion: 0.10
Nodes (21): 10. Quan hệ cần dựng và thuật toán, 11. Trạng thái xử lý và công bố, 12. Quyền truy cập và phân biệt nguồn, 13. Phiên bản, cập nhật và xóa, 14. Vận hành trên Lightning Free, 15. Tiêu chí nghiệm thu và đánh giá, 16. Các gói triển khai đề xuất, 17. Điểm cần chốt trước triển khai (+13 more)

### Community 104 - "inherit.py"
Cohesion: 0.10
Nodes (12): analyse(), _filled(), inherit(), lead_in(), _subject(), _words(), _words_re(), Fixture (+4 more)

### Community 105 - "embed_server.py"
Cohesion: 0.11
Nodes (12): build_encoder(), EmbedService, log(), main(), make_handler(), do_GET(), do_POST(), _send() (+4 more)

### Community 106 - "TreePackingTests"
Cohesion: 0.18
Nodes (3): RulesCheckTests, script(), StandIn

### Community 107 - "report"
Cohesion: 0.13
Nodes (14): clean_notes(), experiment_runs(), _pct(), render_html(), report_data(), dev_experiments(), dev_notes(), dev_report() (+6 more)

### Community 108 - "ReviewChatTests"
Cohesion: 0.11
Nodes (4): retrieve(), validate_generation(), FakeProvider, ReviewChatTests

### Community 109 - "read_jsonl"
Cohesion: 0.10
Nodes (7): read_jsonl(), load(), RunTests, Relater, RelationTests, RqEvaluationTests, RetrievalValidityTests

### Community 110 - "kb_compare.py"
Cohesion: 0.20
Nodes (13): compare(), _cost(), _explained(), _injection(), markdown(), _pct(), reason_label(), _reasoning_tokens() (+5 more)

### Community 111 - "import_review.py"
Cohesion: 0.09
Nodes (12): body_start(), sentences(), is_plain(), check_capture(), coverage_gaps(), entity_suggestions(), graph_parts(), label_key() (+4 more)

### Community 112 - "AiExtractionTests"
Cohesion: 0.18
Nodes (4): AiExtractionTests, answer(), FakeExtractor, units_text()

### Community 113 - "BM25"
Cohesion: 0.19
Nodes (7): Kết quả thăm dò trên 10 câu thí điểm, Việc chặn tiếp theo, ĐK1/ĐK2: truy xuất cố định và theo cấu trúc, Đã làm, BM25, search(), BM25Tests

### Community 114 - "tour.svelte.ts"
Cohesion: 0.16
Nodes (23): press(), beginTour(), next(), nextTour, onKey(), allowed(), closeTour(), finishTour() (+15 more)

### Community 115 - "settle"
Cohesion: 0.19
Nodes (11): describe(), focusFor(), glide(), measure(), measureBox(), place(), same(), schedule() (+3 more)

### Community 116 - "main"
Cohesion: 0.04
Nodes (55): main(), agreement(), call_record(), _collect(), failed_by_condition(), grades(), _item_id(), item_scores() (+47 more)

### Community 117 - "Cải thiện ĐK2-ĐK4: kết quả chạy thử (22-23/11/2026)"
Cohesion: 0.11
Nodes (18): 1. Thiết kế chính sau cải thiện, 2. Cách chấm, 3. Kết quả ở 3.000 token, 4. Kho tri thức (RQ1, RQ2), 5. Kết quả âm, 6. Chạy thử sinh và chấm câu trả lời, 7. Rerank và chọn embedding (24-25/11/2026), 8. Việc còn lại (+10 more)

### Community 119 - "NormTests"
Cohesion: 0.15
Nodes (6): extract_norms(), match_sentence(), validate_record(), slot_texts(), fixture(), NormTests

### Community 122 - "packing.py"
Cohesion: 0.15
Nodes (5): _Bound, check_mode(), condition_mode(), SharedConfigTests, read()

### Community 125 - "Nguồn local đã ghim và chat theo revision được duyệt"
Cohesion: 0.33
Nodes (6): API loopback, Chạy, Cách hỏi đời thường (24/12/2026), Cổng căn cứ, Kiểm tra, Nguồn local đã ghim và chat theo revision được duyệt

### Community 126 - "1. Đã làm"
Cohesion: 0.12
Nodes (16): 1.1 Dữ liệu, 1.2 ĐK3/ĐK4: kho tri thức do LLM trích xuất, 1.2b So sánh model trích xuất qua 9Router, 1.2c Lượt trích xuất 9Router đã xong (08/11/2026), 1.3 RQ1: gold set trích xuất, 1.4 RQ2: chèn lỗi có chủ đích, 1.5 RQ3: truy xuất, sinh câu trả lời, chấm điểm, 1.6 Kiểm thử (+8 more)

### Community 127 - "MaterializeTests"
Cohesion: 0.16
Nodes (3): norm(), MaterializeTests, StandIn

### Community 128 - "gold/[id]/+page.svelte"
Cohesion: 0.04
Nodes (49): { tabs = 2, rows = 9 }, rise(), GoldItem, GoldSample, busy, current, done, error (+41 more)

### Community 129 - "outline"
Cohesion: 0.08
Nodes (18): excerpt(), _heading(), outline(), _parsed(), _spans(), _structural(), document_text(), unwrap() (+10 more)

### Community 130 - "argparse"
Cohesion: 0.12
Nodes (17): main(), compare(), condition_values(), main(), compare(), main(), mean(), per_question() (+9 more)

### Community 132 - ".claim"
Cohesion: 0.27
Nodes (4): _entry(), Guides, _split(), ProjectDocsTests

### Community 133 - "legal_chain.py"
Cohesion: 0.14
Nodes (13): candidates(), anchor(), _article_of(), block_relations(), check_config(), expand(), neighbours(), _prefixes() (+5 more)

### Community 134 - "json"
Cohesion: 0.04
Nodes (29): build(), A_8_3(), A_VL(), add(), main(), load(), main(), minimal() (+21 more)

### Community 135 - "Kế hoạch nghiên cứu từ 11/11 đến 20/12/2026"
Cohesion: 0.04
Nodes (45): 10.1. Thay đổi theo chương, 10.2. Bảng và hình của chương 4, 10.3. Bảng điều chỉnh so với đề cương, 10.4. Tóm tắt gửi giảng viên (ngày 12/11), 10.5. Báo cáo tiến độ, 10.6. Tài liệu trong repo cần cập nhật khi thực hiện, 10.7. Dàn ý bảo vệ, 10. Kế hoạch báo cáo (+37 more)

### Community 136 - "DailyBars.svelte"
Cohesion: 0.08
Nodes (24): 2.1. Market and Industry Overview, 2.2. Market Need Analysis, 2.3. Competitor and Existing Solution Analysis, 2.4.1. Functional Requirements, 2.4.2. Non-Functional Requirements, 2.4. System Requirements Analysis, 2.5.1. Large Language Models and Hallucination, 2.5.2. Retrieval-Augmented Generation (+16 more)

### Community 137 - "._set"
Cohesion: 0.08
Nodes (23): Defense script: Lexora (20 minutes, English), Likely questions (prepare short answers), Slide 10. RQ2: validation effectiveness (Kha, 0:50, total 9:30), Slide 11. RQ3: main run (Vũ, 0:50, total 10:20), Slide 12. RQ3: hard sets pooled (Vũ, 1:20, total 11:40), Slide 13. RQ3: lookup and validity sets (Vũ, 1:00, total 12:40), Slide 14. How much can we trust these numbers? (Vũ, 0:50, total 13:30), Slide 15. Error analysis (Vũ, 0:50, total 14:20) (+15 more)

### Community 139 - "1. Đã làm"
Cohesion: 0.13
Nodes (14): 1.1 Công nghệ (theo `docs/planning/target-stack-2026-11-06.md`), 1.2 Nguồn văn bản, 1.3 Nhập văn bản vào kho tri thức, 1.4 Nghiên cứu (ĐK1-ĐK4), 1.5 Hướng dẫn trong app, 1.6 Kiểm thử, 1. Đã làm, 2.1 Gấp (dữ liệu cho thực nghiệm) (+6 more)

### Community 140 - "Guides"
Cohesion: 0.22
Nodes (3): fingerprint(), OntologyTests, plain()

### Community 141 - "TopBar.svelte"
Cohesion: 0.09
Nodes (20): 5.6. Việc cần làm, build_records(), check_records(), _check_texts(), claim_records(), compact_claim(), fixed_chunks(), kb_unit_records() (+12 more)

### Community 144 - "lookup/+page.svelte"
Cohesion: 0.16
Nodes (8): rule_candidates(), claim_label(), make_graph(), detect_references(), align_quote(), check_evidence(), fixture(), GraphTests

### Community 145 - "plain_parser.py"
Cohesion: 0.15
Nodes (10): _contents(), _is_title(), join_wrapped(), _marker(), parse_plain(), _passages(), _roman(), ids() (+2 more)

### Community 146 - "run"
Cohesion: 0.03
Nodes (31): WP3. Đóng gói ngữ cảnh theo Điều cho ĐK2-ĐK4 (12-16/11, offline), chain_edges(), char_precision(), cites_stale(), _covers(), gate(), _merge(), pack() (+23 more)

### Community 147 - "test_calculators.py"
Cohesion: 0.11
Nodes (5): article_block(), CitationTests, LeaveTests, OvertimeTests, ProbationTests

### Community 149 - "expand"
Cohesion: 0.16
Nodes (9): anchor(), check_config(), describe(), expand(), related(), note(), _prefixes(), relations() (+1 more)

### Community 150 - "index_keys"
Cohesion: 0.22
Nodes (3): ii(), ri, si

### Community 151 - "Animation Performance"
Cohesion: 0.11
Nodes (18): 4.1. Deployment Results, 4.2. Experimental Design, 4.3. Evaluation Datasets, 4.4. RQ1: Extraction Quality, 4.5. RQ2: Validation Effectiveness, 4.6.1. Hard Sets (Scope v3), 4.6.2. Lookup Set (Scope v1), 4.6.3. Validity Set (Scope v3) (+10 more)

### Community 152 - "Demo tuần 02–08/11: upload → thực thể/KB → confirm → hỏi đáp"
Cohesion: 0.15
Nodes (10): 1. Luồng nghiệm thu, 2. Phạm vi demo khả thi, 3. Đã có và cần bổ sung, 4. Phân công và lịch, 5. Provider cần dùng, 6. Kiểm tra 9Router hiện có, 7. Quota cần cho demo — dự toán, không phải quota được cấp, 8. Các gate phải qua (+2 more)

### Community 153 - "Bổ sung từ kế hoạch 11/11 và các quyết định 15/11/2026"
Cohesion: 0.14
Nodes (13): Bổ sung từ kế hoạch 11/11 và các quyết định 15/11/2026, Bộ dữ liệu và corpus, Chỉ số bổ sung, Chỉ số chính của tầng truy xuất (từ 23/11/2026), Chỉ số và cách tính, Chọn cấu hình, Giao thức thực nghiệm, Gold extraction (+5 more)

### Community 154 - "Bảng số liệu WP2, WP3 (chạy thử, 11/11/2026)"
Cohesion: 0.15
Nodes (12): Bảng số liệu WP2, WP3 (chạy thử, 11/11/2026), Bộ phức tạp (30 câu), Bộ tra cứu (131 câu), Bộ tình huống (44 câu), Bộ xung đột (25 câu), Cỡ đoạn ĐK1, bộ phức tạp, Cỡ đoạn ĐK1, bộ tra cứu, Cỡ đoạn ĐK1, bộ tình huống (+4 more)

### Community 155 - "Workflow"
Cohesion: 0.15
Nodes (12): 1. Read the repository rules, 2. Examine the changes, 3. Stage the files, 4. Write the message, 5. Commit, 6. Make sure that the commit is correct, Breaking Changes, Git Commit with Conventional Commits (+4 more)

### Community 156 - "ProviderTests"
Cohesion: 0.24
Nodes (3): CachedProvider, ProviderTests, transport()

### Community 157 - "BoundedCache"
Cohesion: 0.10
Nodes (4): BoundedCache, DenseIndex, passage_text(), BoundedCacheTests

### Community 158 - "Sparkline.svelte"
Cohesion: 0.29
Nodes (4): bar, { days, values, label, tone = 'accent' }, slot, top

### Community 159 - "features/README.md"
Cohesion: 0.11
Nodes (13): Chạy ứng dụng local, Danh mục và vbpl.vn, Tùy chọn AI qua 9Router, Tùy chọn AI qua Claude Code, Corpus nghiên cứu và gán nhãn bộ câu hỏi, Giới hạn, Lưu ý phương pháp, Model (+5 more)

### Community 160 - "review_pack/build.py"
Cohesion: 0.10
Nodes (12): decisions(), main(), load(), main(), plan(), build(), embed(), load_notes() (+4 more)

### Community 161 - "Kế hoạch triển khai đến 20/12/2026"
Cohesion: 0.17
Nodes (12): 09/11–27/11: hoàn thành MVP, 10/12–20/12: báo cáo và bảo vệ, 28/11–09/12: thực nghiệm chính thức, Backlog theo phụ thuộc, Giai đoạn phục hồi: 31/10–08/11, Hiện trạng và cam kết, Kiểm thử phải có trước MVP, Kế hoạch triển khai đến 20/12/2026 (+4 more)

### Community 162 - "Kết quả"
Cohesion: 0.17
Nodes (11): Giới hạn, Kết quả, Nhận định, So sánh ĐK1-ĐK4 qua ba lớp đo (chạy thử, 10/11/2026), Thiết lập, Tệp và lệnh, Điểm theo điều kiện (giám khảo Sonnet, thang 0-1), ĐK2 so với ĐK1: đạt về truy vết, không khác về độ đúng (+3 more)

### Community 163 - "run"
Cohesion: 0.05
Nodes (39): merge(), means(), rows_by_budget(), _context(), estimate(), materialize(), plan(), _ranker() (+31 more)

### Community 164 - "Rà soát nhãn bằng model trên corpus v3 (15/11/2026)"
Cohesion: 0.17
Nodes (11): Chạy lại, Chỗ ba lượt rà làm khác nhau và cách gộp, Nhập vào máy chủ (vlexora.duckdns.org), Nếu bước 6 báo FAILED, Quy ước đã áp dụng, Rà soát nhãn bằng model trên corpus v3 (15/11/2026), Số liệu (sau quy ước bỏ đơn vị cha), Trên máy chủ (`ssh gcp`) (+3 more)

### Community 166 - "Product"
Cohesion: 0.17
Nodes (11): Accessibility & Inclusion, Brand Commitments, Capabilities and Constraints, Evidence on Hand, Operating Context, Platform, Positioning, Product (+3 more)

### Community 167 - "check_app_browser.cjs"
Cohesion: 0.24
Nodes (7): assert, fs, main(), os, path, sleep(), { spawn }

### Community 168 - "check_page.cjs"
Cohesion: 0.18
Nodes (9): assert, fs, main(), os, page, path, { pathToFileURL }, sleep() (+1 more)

### Community 169 - "check_graph_viewer.cjs"
Cohesion: 0.17
Nodes (10): assert, candidate, crossReference, document, fs, graph, html, path (+2 more)

### Community 170 - "check_entity_graph_viewer.cjs"
Cohesion: 0.17
Nodes (10): actor, assert, document, fs, graph, html, modal, norm (+2 more)

### Community 171 - "Bộ câu hỏi hiệu lực v1 (nháp do model soạn, 15/11/2026)"
Cohesion: 0.24
Nodes (9): candidates(), clause_key(), load(), provisions(), resolve(), run(), score(), text_of() (+1 more)

### Community 172 - "amend_build.py"
Cohesion: 0.26
Nodes (7): doc_label(), effect_line(), lead_context(), main(), present(), short(), target_label()

### Community 174 - "AuditStoreTests"
Cohesion: 0.25
Nodes (3): Qwen3Scorer, qwen_pair(), Qwen3TemplateTests

### Community 175 - "huong-dan-kiem-tra-quy-pham.md"
Cohesion: 0.17
Nodes (11): Bảng gồm những gì, Các bước, Cách quyết định, Câu hỏi thường gặp, Màn hình gán nhãn, Năm nhãn, Việc này để làm gì, Ví dụ (+3 more)

### Community 176 - "Tiến độ và kế hoạch, 16/11/2026"
Cohesion: 0.20
Nodes (10): 1. Tóm tắt, 2. Bài toán và luận điểm, 3. Việc đã làm trong phiên 15-16/11, 4. Quyết định 15-16/11, 5. Hiện trạng nhãn, 6. Kế hoạch đến 20/12, 7. Trạng thái máy chủ và việc cần người làm ngay, 8. Hạn chế đã xác định, cần nêu trong luận văn (+2 more)

### Community 181 - "embed_lightning.sh"
Cohesion: 0.20
Nodes (10): BUNDLE, CONFIGS, LABELS, OUT, PYTHONPATH, PYTHONUNBUFFERED, run_one(), embed_lightning.sh script (+2 more)

### Community 182 - "test_sources.py"
Cohesion: 0.19
Nodes (3): Fixture, KeysRunTests, StandIn

### Community 183 - "SourceLibrary"
Cohesion: 0.20
Nodes (4): Phạm vi thực thi, Các bước chuyển đổi đề xuất, SourceLibrary, Conflict

### Community 185 - "Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026)"
Cohesion: 0.20
Nodes (9): Còn thiếu, Hiệu lực trong ngữ cảnh (thăm dò cho WP4), Recall theo ngân sách (P0, danh sách phẳng), Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026), Thay đổi phương pháp trước khi đo, Thiết lập, Tải kiểm chứng trên các lượt trả lời đã có, Đóng gói theo Điều (WP3) (+1 more)

### Community 186 - "Chương 1. Tổng quan"
Cohesion: 0.20
Nodes (9): 1.1. Lý do chọn đề tài, 1.2. Phát biểu bài toán, 1.3. Mục tiêu, 1.4. Câu hỏi nghiên cứu và giả thuyết, 1.5. Đối tượng và phạm vi, 1.6. Đóng góp chính, 1.7. Cấu trúc đồ án, Chương 1. Tổng quan (+1 more)

### Community 187 - "pathlib"
Cohesion: 0.04
Nodes (7): main(), read_only(), rows(), main(), read_only(), rows(), load_scorer()

### Community 189 - "agreement_sample"
Cohesion: 0.33
Nodes (3): agreement_sample(), sample_allocation(), sample_share()

### Community 190 - ".applying_edges"
Cohesion: 0.13
Nodes (14): 3.10. Technologies Used, 3.1. Product Overview, 3.2. System Architecture, 3.3.1. Actors and Use Cases, 3.3.3. Review Workflow, 3.3.4. Question Answering Sequence, 3.3. System Analysis and Design, 3.4. Data Collection and Preparation (+6 more)

### Community 191 - "budget_report.py"
Cohesion: 0.42
Nodes (6): _int(), load_runs(), _num(), svg(), tables(), write_report()

### Community 193 - "Graph thực thể–quan hệ với quy phạm làm trung tâm"
Cohesion: 0.29
Nodes (7): Contract và version, Graph thực thể–quan hệ với quy phạm làm trung tâm, Khác với phiên bản trước, Phạm vi và chất lượng hiện có, Review giao diện, Tái lập và kiểm thử, Ví dụ từ snapshot thật

### Community 194 - "test_stats.py"
Cohesion: 0.22
Nodes (3): BootstrapTests, ReportTests, run_of()

### Community 198 - "test_parser.py"
Cohesion: 0.36
Nodes (4): codes(), ids(), parsed(), ParserTests

### Community 199 - "Hướng dẫn gán nhãn bộ câu hỏi"
Cohesion: 0.13
Nodes (13): 1. Nguyên tắc chung, 2. Viết câu hỏi, 3. Loại câu hỏi, 4. Hệ thống nên trả lời hay từ chối, 5. Chọn đơn vị liên quan, 6. Ghi chú, 7. Đối soát, 8. Thang chấm câu trả lời (dùng khi chấm ĐK1-ĐK4) (+5 more)

### Community 200 - "Runbook demo Lexora"
Cohesion: 0.20
Nodes (9): 1. Câu chuyện, 2. Chuẩn bị (một lần trên mỗi máy), 3. Dựng store và chạy app, 4. Kịch bản, 5. Câu hỏi đã kiểm tra (24/12/2026, tách theo quy tắc, trích nguyên văn), 6. Sao lưu và khôi phục, 7. Dự phòng, 8. Kiểm tra trước giờ demo (+1 more)

### Community 202 - "digest"
Cohesion: 0.05
Nodes (45): canonical(), digest(), clean(), run(), inject(), batches(), _claims(), _derivation() (+37 more)

### Community 203 - "SnapshotTests"
Cohesion: 0.33
Nodes (3): OfficialRedirects, snapshot(), SnapshotTests

### Community 204 - "Validity"
Cohesion: 0.25
Nodes (7): Ba tầng, Các chỗ lệch đã rà soát, Khi đổi ontology, Loại quy phạm (modality), Ontology của Lexora (`ontology-v1`), Thành phần quy phạm (slot), Việc làm sau khi bộ gold đóng băng (xong 05/12/2026)

### Community 206 - "README.md"
Cohesion: 0.12
Nodes (13): Build, Test, and Development Commands, Commit & Pull Request Guidelines, Documentation Style & Naming Conventions, External Systems and Clarification, Project Structure & Module Organization, Repository Guidelines, Validation Guidelines, Chạy ứng dụng (+5 more)

### Community 207 - "Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026)"
Cohesion: 0.20
Nodes (9): Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026), Cách làm cho hai người kiểm, Giới hạn cần nêu trong luận văn, Hết hiệu lực một phần theo nội dung, Mã kết luận, Nguồn, Số cạnh theo loại, Tính kết quả (+1 more)

### Community 209 - "Giám sát hệ thống: vai trò `dev` và trang Giám sát"
Cohesion: 0.25
Nodes (7): 1. Vai trò, 2. Những gì được ghi lại (`ops-store-v1`, cùng tệp SQLite của workspace), 3. Hạn mức và công tắc, 4. Các tab, 5. Báo cáo gửi giảng viên, 6. API, Giám sát hệ thống: vai trò `dev` và trang Giám sát

### Community 210 - "Lượt chính T19: kết quả trên tập held-out"
Cohesion: 0.17
Nodes (11): Bộ hiệu lực (9 câu held-out), Bộ phức tạp (10 câu held-out), Bộ tra cứu (scope v1) (46 câu held-out), Bộ tình huống (9 câu held-out), Bộ xung đột (8 câu held-out), Gộp ba bộ khó (scope v3) (27 câu held-out), Gộp bộ xung đột và bộ tình huống (17 câu held-out), Lượt chính T19: kết quả trên tập held-out (+3 more)

### Community 212 - "Lexora — Kế hoạch kiến trúc và kỹ thuật chi tiết"
Cohesion: 0.25
Nodes (8): 11. Thiết kế demo theo hành trình người dùng, 15.1. Critical path, 15.2. Khi trễ tiến độ hoặc thiếu tài nguyên, 15. Lộ trình triển khai và backlog có đầu ra, 16. Quyết định cần xác nhận trong triển khai, 17. Nguồn kỹ thuật, 2. Các phương pháp hiện đại và cách áp dụng, Lexora — Kế hoạch kiến trúc và kỹ thuật chi tiết

### Community 213 - "Bộ tình huống tranh chấp lao động thực tế v1"
Cohesion: 0.25
Nodes (7): Bộ tình huống tranh chấp lao động thực tế v1, Cách thu thập, Lưu ý khi dùng, Nguồn đã dùng, Phân bố theo chủ đề, Quy tắc bảo vệ thông tin cá nhân, Tệp

### Community 214 - "Rà soát nhãn bằng model (12/11/2026)"
Cohesion: 0.25
Nodes (7): Kiểm tra tự động (đều đạt), Lỗi hệ thống của nhãn nháp mà các agent tìm thấy, Quy ước áp dụng khi gộp, Quyết định còn để người gán nhãn, Rà soát nhãn bằng model (12/11/2026), Số liệu, Tệp

### Community 216 - "render"
Cohesion: 0.46
Nodes (7): cells(), escape(), Heading, inline(), render(), flush(), slugify()

### Community 217 - "tsconfig.json"
Cohesion: 0.25
Nodes (7): compilerOptions, skipLibCheck, strict, exclude, extends, include, $app/tsconfig

### Community 218 - "LocalEmbedder"
Cohesion: 0.15
Nodes (12): 1. Review nhanh, 2. Đầu ra theo task, 3. Nguồn đã lưu, 4. Artifact để mở kiểm tra, 5. Tái lập không cần mạng, 6. Các giới hạn cần review, 7. Thông tin còn chờ, Gói triển khai local để review — 02/11/2026 (+4 more)

### Community 219 - "Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio"
Cohesion: 0.29
Nodes (6): Dùng hằng ngày, Lưu ý, Người dùng thấy gì khi Studio tắt, Thiết lập một lần, Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio, Đây là gì

### Community 220 - "8. Index và retrieval"
Cohesion: 0.29
Nodes (7): 8.1. Tách hồ sơ demo và thực nghiệm, 8.2. Chunking và embedding text, 8.3. Tokenization tiếng Việt và lexical search, 8.4. Dense + RRF, 8.5. Reranking và chọn bằng chứng, 8.6. Mở rộng dẫn chiếu có giới hạn, 8. Index và retrieval

### Community 221 - "rules_check.py"
Cohesion: 0.16
Nodes (11): _batches(), candidates(), check(), call(), _index(), _listed(), _prepare(), _request() (+3 more)

### Community 222 - "Đồng thuận nhãn của Kha với nhãn AI, bộ câu hỏi thực nghiệm v1 (15/11/2026)"
Cohesion: 0.29
Nodes (6): 11 câu lệch, Dữ liệu, Ghi chú của Kha, Kết luận, Kết quả, Đồng thuận nhãn của Kha với nhãn AI, bộ câu hỏi thực nghiệm v1 (15/11/2026)

### Community 224 - "Bộ câu hỏi nháp: quy định đan xen giữa nhiều văn bản (conflict-v1)"
Cohesion: 0.29
Nodes (6): Bộ câu hỏi nháp: quy định đan xen giữa nhiều văn bản (conflict-v1), Cách dùng, Hạn chế đã biết, Mục đích, Phạm vi, Số lượng

### Community 225 - "Nhập bộ hiệu lực và bộ cần liên kết lên máy chủ gán nhãn (24/11/2026)"
Cohesion: 0.29
Nodes (6): Ghi chú, Máy chủ (`ssh gcp`), Máy cá nhân (PowerShell, tại thư mục Lexora), Nhập bộ hiệu lực và bộ cần liên kết lên máy chủ gán nhãn (24/11/2026), Quay lại, Tệp

### Community 226 - "term-tip.js"
Cohesion: 0.52
Nodes (5): el(), exampleNode(), fill(), place(), show()

### Community 227 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, check, dev, preview

### Community 228 - "Công nghệ mục tiêu: hướng tới người dùng thật"
Cohesion: 0.25
Nodes (8): Bước 2: frontend (chốt 06/11/2026), Bối cảnh, Chưa chốt, Công nghệ mục tiêu: hướng tới người dùng thật, Hiện trạng và mục tiêu, Không dùng, Nguyên tắc, Đã chốt thêm (06/11/2026)

### Community 229 - "je"
Cohesion: 0.30
Nodes (9): main(), num(), pct(), prf(), rq1(), rq2(), rq3(), row() (+1 more)

### Community 230 - "compare.py"
Cohesion: 0.60
Nodes (4): agreement(), article(), main(), same()

### Community 231 - "watch"
Cohesion: 0.43
Nodes (5): amended_pairs(), expired_pairs(), load(), main(), ratio()

### Community 232 - "re"
Cohesion: 0.10
Nodes (8): _change_number(), _change_visible_number(), json_object(), GuideTests, keys(), keys(), steps(), TourTests

### Community 233 - "watch"
Cohesion: 0.24
Nodes (13): emptyField(), fieldOf(), fill(), find(), satisfied(), selectorFor(), sweep(), visible() (+5 more)

### Community 234 - "amendment_check.py"
Cohesion: 0.08
Nodes (22): context_of(), main(), quotes_of(), reason(), sha256(), check(), corpus(), load() (+14 more)

### Community 235 - "Kiến trúc Lexora"
Cohesion: 0.18
Nodes (10): Các lớp, Kiến trúc Lexora, Luồng nghiên cứu: ĐK1-ĐK4, Luồng sản phẩm: kho tri thức, Nguyên tắc, Phạm vi theo đề cương, Dẫn chiếu và hiệu lực, Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11 (+2 more)

### Community 236 - "Hướng dẫn gán nhãn bộ tình huống v1"
Cohesion: 0.33
Nodes (5): Cách gán nhãn, Cách đặt câu hỏi, Hướng dẫn gán nhãn bộ tình huống v1, Nguồn tình huống, Đo gì trên bộ này

### Community 237 - "So sánh model trích xuất kho tri thức (ĐK3/ĐK4)"
Cohesion: 0.33
Nodes (5): Bị loại vì đâu (phân tích tự động), Chèn lỗi có chủ đích (RQ2), Lý do bị loại, Lượt gọi, token và thời gian, So sánh model trích xuất kho tri thức (ĐK3/ĐK4)

### Community 238 - "ms"
Cohesion: 0.18
Nodes (10): 1.1. Background and Problem Statement, 1.2. Motivation, 1.3.1. General Objective, 1.3.2. Specific Objectives and MVP, 1.3. Objectives, 1.4. Research Questions and Hypotheses, 1.5. Scope and Limitations, 1.6. Contributions (+2 more)

### Community 243 - "NormQueryTests"
Cohesion: 0.29
Nodes (6): Danh sách ứng viên có chứa quy định cần dùng không (đo miễn phí, không gọi model), Hạn chế, Kết quả lượt chạy thật đầu tiên (rules-check-v1), Tóm tắt, Đánh giá nhỏ: soát nội quy với luật (rules-eval-v1, 07/12/2026), Đáp án đã sửa sau lượt chạy

### Community 244 - "Kết quả RQ1-RQ3 để khóa (05/12/2026)"
Cohesion: 0.17
Nodes (11): Ba bộ khó gộp (tình huống, xung đột, phức tạp; scope v3), Bộ hiệu lực (scope v3), Bộ tra cứu (scope v1), Còn mở trước khi khóa, Kết quả RQ1-RQ3 để khóa (05/12/2026), Nhiễu và độ tin cậy của giám khảo, Phân tích lỗi (mục 4.7), RQ1: Chất lượng trích xuất (mục 4.3) (+3 more)

### Community 246 - "template"
Cohesion: 0.33
Nodes (3): _article(), article_id(), template()

### Community 247 - "RecordFilter"
Cohesion: 0.19
Nodes (3): Chạy thử truy xuất (kiểm tra công cụ, không phải kết quả), RecordFilter, RulesV2Tests

### Community 249 - "write_json"
Cohesion: 0.10
Nodes (9): write_json(), start(), start(), check(), DecomposeTests, Splitter, KbRecordGraphTests, RunIntegrationTests (+1 more)

### Community 250 - "CLAUDE.md"
Cohesion: 0.40
Nodes (3): Commands, graphify, Project

### Community 251 - "Meter.svelte"
Cohesion: 0.50
Nodes (3): share, tone, { used, limit, label }

### Community 252 - "Tạo phẩm ngoài Git, sao lưu và khôi phục"
Cohesion: 0.33
Nodes (5): Bí mật (chỉ lưu dạng mã hóa), Khôi phục trên máy khác, Sao lưu, Tạo phẩm ngoài Git, sao lưu và khôi phục, Tạo phẩm tốn kém

### Community 253 - "Triển khai Lexora trên VM GCP (vlexora.duckdns.org)"
Cohesion: 0.40
Nodes (4): An toàn, Bố trí, Thao tác thường gặp, Triển khai Lexora trên VM GCP (vlexora.duckdns.org)

### Community 254 - "Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1"
Cohesion: 0.40
Nodes (4): Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1, Lưu ý, Nhãn, Trước khi bắt đầu

### Community 257 - "10. Chọn model và vận hành trong Lightning Free"
Cohesion: 0.40
Nodes (5): 10.1. Danh sách pilot nhỏ, 10.2. Pilot và quyết định, 10.3. Ba phương án tài nguyên, 10.4. Dự toán bằng số đo, 10. Chọn model và vận hành trong Lightning Free

### Community 259 - "4. Dữ liệu và corpus"
Cohesion: 0.40
Nodes (5): 4.1. Thu thập có kiểm soát, 4.2. Chuẩn hóa và source map, 4.3. Parser cấu trúc: state machine + stack, 4.4. Định danh và versioning, 4. Dữ liệu và corpus

### Community 260 - "9. Quy trình hỏi đáp, làm rõ và dẫn nguồn"
Cohesion: 0.40
Nodes (5): 9.1. Question understanding, 9.2. Context builder, 9.3. Answer contract v1 đề xuất, 9.4. Output verification và abstention, 9. Quy trình hỏi đáp, làm rõ và dẫn nguồn

### Community 262 - "Hướng dẫn duyệt nhãn 24/11/2026"
Cohesion: 0.40
Nodes (4): Hướng dẫn duyệt nhãn 24/11/2026, Kha: gán độc lập, không xem gợi ý, Sau khi duyệt, Vũ: trang duyệt có gợi ý

### Community 263 - "_quoted_lines"
Cohesion: 0.50
Nodes (3): _heading(), _quote_balanced(), _quoted_lines()

### Community 264 - "rerank_lightning.sh"
Cohesion: 0.40
Nodes (4): PYTHONPATH, PYTHONUNBUFFERED, rerank_lightning.sh script, TOKENIZERS_PARALLELISM

### Community 266 - "10. Kế hoạch báo cáo"
Cohesion: 0.22
Nodes (8): 4.9.1. Value Proposition and Customer Segments, 4.9.2. SWOT Analysis, 4.9.3. Business Model Canvas, 4.9.4. Revenue Model and Pricing Hypotheses, 4.9.5. Cost Structure, 4.9.6. Go-to-Market and Lean Startup Validation Plan, 4.9.7. Legal and Ethical Constraints, 4.9. Entrepreneurial Orientation and Business Model

### Community 267 - "WP4. Hiệu lực và sửa đổi ở mức đơn vị (13-21/11)"
Cohesion: 0.40
Nodes (5): 13.1. Bộ câu hỏi và gold, 13.2. Chỉ số và mẫu số, 13.3. Thiết kế thí nghiệm và phân tích lỗi, 13.4. Mục tiêu demo đề xuất, 13. Đánh giá chất lượng và độ tin cậy

### Community 268 - "Writing brief for the English graduation report"
Cohesion: 0.22
Nodes (5): fs, os, out, path, { spawn }

### Community 274 - "RetrievalRunTests"
Cohesion: 0.29
Nodes (6): Figure list (made separately; reference by these file names), Fixed outline (use these numbers and titles exactly; refer to sections as "Section 3.4"), Markdown subset (build.py supports only this), Rules, The report, Writing brief for the English graduation report

### Community 275 - "Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1"
Cohesion: 0.50
Nodes (3): Cách gán nhãn, Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1, Đo gì trên bộ này

### Community 276 - "ns"
Cohesion: 0.50
Nodes (4): 5.1. Vì sao cần hơn triple, 5.2. Quan hệ và entity resolution, 5.3. Ví dụ fixture tổng hợp, 5. Mô hình tri thức: quy phạm có điều kiện và bằng chứng

### Community 277 - "Kiểm tra tay quy phạm bị loại (`rejection-audit-v1`)"
Cohesion: 0.50
Nodes (4): 6.1. Baseline rule-based, 6.2. LLM extraction hai bước có giới hạn, 6.3. Prompt contract, 6. Extraction: rule baseline và LLM

### Community 278 - "build-complex.py"
Cohesion: 0.50
Nodes (4): 7.1. Luật kiểm tra, 7.2. Quyết định và tránh loại quá mức, 7.3. Kiểm chứng validator, 7. Validation nhiều lớp

### Community 279 - "Gói duyệt nhãn 24/11/2026"
Cohesion: 0.50
Nodes (3): Gói duyệt nhãn 24/11/2026, Kết quả duyệt, Định dạng dữ liệu

### Community 280 - "Conclusion and Product Roadmap"
Cohesion: 0.29
Nodes (6): Achievements, Conclusion and Product Roadmap, Final Remarks, Limitations, Product Roadmap and Future Work, Technical and Scientific Contributions

### Community 281 - "@sveltejs/kit"
Cohesion: 0.67
Nodes (3): 12.1. Interface dự kiến, 12.2. Config đề xuất, 12. Giao diện service và cấu hình

### Community 282 - "StatusTests"
Cohesion: 0.67
Nodes (3): 14.1. Bộ kiểm thử phải triển khai, 14.2. Quan sát và reproducibility, 14. Kiểm thử, theo dõi và khôi phục

### Community 283 - "agreement_sample"
Cohesion: 0.67
Nodes (3): 1.1. Kết quả demo cần đạt, 1.2. Phạm vi nội dung, 1. Mục tiêu, ràng buộc và quyết định chính

### Community 284 - "Paragraphs"
Cohesion: 0.67
Nodes (3): 3.1. Stack đề xuất, 3.2. Trách nhiệm module, 3. Kiến trúc tổng thể

### Community 289 - "norms.py"
Cohesion: 0.09
Nodes (18): _article_of(), build_claims(), extract(), locate(), ClaimBuilder, is_semantic(), evidence_at(), _duplicate_key() (+10 more)

### Community 337 - "run-answers.sh"
Cohesion: 0.40
Nodes (5): ANSWERS_OUT, fail(), PYTHONIOENCODING, PYTHONPATH, run-answers.sh script

### Community 342 - "setup.py"
Cohesion: 0.18
Nodes (9): read_settings(), main(), add_arguments(), lightning_embedder(), proposer(), providers(), rules_checker(), sources() (+1 more)

### Community 361 - "Nhập tài liệu nội bộ không chia theo Điều"
Cohesion: 0.33
Nodes (5): Cách tách, Giới hạn, Khi nào dùng, Nhập tài liệu nội bộ không chia theo Điều, Vì sao

### Community 362 - "Tài liệu mẫu cho buổi demo"
Cohesion: 0.50
Nodes (3): Bốn chỗ cố ý trái Bộ luật Lao động 2019, Câu hỏi đã thử (kho tạo từ tài liệu này, chế độ trích nguyên văn), Tài liệu mẫu cho buổi demo

## Knowledge Gaps
- **49 isolated node(s):** `BUNDLE`, `CONFIGS`, `LABELS`, `OUT`, `PYTHONPATH` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 3113 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **125 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `ReviewStore` to `CorpusStore`, `OpsStore`, `StatuteLookup`, `t`, `create_app`, `import_review.py`, `BM25`, `embed_terms`, `SourceLibrary`, `RouterEmbeddings`, `CLAUDE.md`, `QuestionStore`, `AccountStore`, `test_sources.py`, `ChatService`?**
  _High betweenness centrality (0.291) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `digest()` (e.g. with `.test_entity_links_require_review_and_keep_both_mentions()` and `.test_source_catalog_checksum_path_and_source_url()`) actually correct?**
  _`digest()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `BUNDLE`, `CONFIGS`, `LABELS` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `extraction_gold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `unitName()` connect `t` to `TopBar.svelte`, `t`, `ReviewStore`?**
  _High betweenness centrality (0.285) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Architecture` and `Các bước chuyển đổi đề xuất`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `io.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04383282364933741 - nodes in this community are weakly interconnected._