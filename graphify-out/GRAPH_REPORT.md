# Graph Report - feat-benefit-calculator  (2026-12-07)

## Corpus Check
- 657 files · ~2,034,887 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 38 file(s) not represented in the graph (top: .jsonl 17, .csv 13, (none) 6)

## Summary
- 6010 nodes · 13280 edges · 333 communities (226 shown, 107 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 443 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95d8186d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extraction_gold.py
- kb README
- claims-inherit-v1 (lead-in slot inheritance)
- Web security gates (HttpOnly SameSite=Strict session, POST token, Host/Origin check, CSP, no request logging)
- pathlib
- app.py
- amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes)
- #lib
- index.svelte.ts
- extraction README
- index.svelte.ts
- paired-stats-v1 (paired bootstrap, Holm correction)
- answer_run / answer grading / outcome_judge (no silent drops)
- lib/types.ts
- corpus-store-v1 (frozen corpus versions with bundle hash)
- noise.py
- test_lightning_embed.py
- keys_run.py
- Catalog
- import/+page.svelte
- questions/[id]/+page.svelte
- detect
- RouterEmbeddings
- evaluation README
- research README
- ChatView.svelte
- pack-article-v1 (context packing P0/P1/P2)
- QuestionStore
- AccountStore
- read_jsonl
- Overview.svelte
- audit/[id]/+page.svelte
- PageGuide.svelte
- t
- CorpusStore
- gold/[id]/compare/+page.svelte
- orchestrate.py
- TourOverlay.svelte
- run
- AuditStore
- providers README
- LocalEmbedder
- F-KB-02 - Vòng đời kho tri thức: nhập, review, tạo mới hoặc gộp, hỏi đáp nhiều kho
- main
- Norm-centered graph view (source left, norm center, slots right)
- create_app
- Đồ thị tri thức cho tình huống phức tạp và văn bản chồng chéo (10/11/2026)
- Term.svelte
- json
- amendment_check.py
- tours/index.ts
- NormCard.svelte
- json_response
- graph/+page.svelte
- stats.py
- Chương 4. Thực nghiệm và đánh giá
- GoldStore
- Denied
- import_review.py
- Chương 3. Phân tích và xây dựng hệ thống
- calc/+page.svelte
- Components
- ServiceTests
- ChatService
- kb_run.py
- calculators.py
- t
- OpsStore
- neighbor_select.py
- tong-quan-du-an.md
- Phương án cải thiện ĐK2-ĐK4, 22/11/2026
- normalization README
- evidence_coverage.py
- tour.svelte.ts
- huong-dan-gan-nhan-gold.md
- package.json
- index-record-v1 (DK1 fixed chunks, DK2 structural records)
- analyze.py
- proposals.py
- ReviewStore
- Reranker
- KbKeys
- huong-dan-gan-nhan.md
- graph.ts
- expand_v3
- glossary.py
- Validity
- Chương 2. Cơ sở lý thuyết và nghiên cứu liên quan
- lookup/+page.svelte
- chat_export.py
- norm_query.py
- template
- Knowledge graph — bản pilot để review
- DailyBars.svelte
- test_ocr.py
- TreePackingTests
- Packer
- ImportReviewTests
- review_chat.py
- TopBar.svelte
- build_checks.py
- .publish
- F-KB-01 — Kho tri thức pháp lý riêng cho luật sư
- audit/[id]/compare/+page.svelte
- inherit.py
- setup.py
- RulesCheckTests
- report
- ReviewChatTests
- StandIn
- kb_run.py
- .draft_view
- AiExtractionTests
- relation_run.py
- score_top
- AmendingUnitTests
- csv
- Cải thiện ĐK2-ĐK4: kết quả chạy thử (22-23/11/2026)
- .comparison
- make_graph
- WebApiTests
- FakeEmbedder
- GuideButton.svelte
- closing_commit
- TopArticlePackingTests
- SourceLibrary
- 1. Đã làm
- files.py
- gold/[id]/+page.svelte
- amendments.py
- ProviderError
- rules_check.py
- Guides
- OpenVinoEncoder
- compare_embed.py
- Kế hoạch nghiên cứu từ 11/11 đến 20/12/2026
- contract_check.py
- ocr
- OptionBTests
- 1. Đã làm
- OntologyTests
- records.py
- analyse
- test_parser.py
- make_graph
- AmendingUnitTests
- CoverageTests
- test_calculators.py
- question-drafts-validity-v1/build.py
- amendment_graph.py
- MaterializeTests
- BoundedCache
- Demo tuần 02–08/11: upload → thực thể/KB → confirm → hỏi đáp
- Bổ sung từ kế hoạch 11/11 và các quyết định 15/11/2026
- Bảng số liệu WP2, WP3 (chạy thử, 11/11/2026)
- Workflow
- ProviderTests
- DenseIndex
- GoldTests
- features/README.md
- error_injection.py
- Kế hoạch triển khai đến 20/12/2026
- Kết quả
- Server
- Rà soát nhãn bằng model trên corpus v3 (15/11/2026)
- SourceCheckTests
- Product
- check_app_browser.cjs
- check_page.cjs
- check_graph_viewer.cjs
- check_entity_graph_viewer.cjs
- evaluate.py
- re
- packing.py
- qwen_pair
- huong-dan-kiem-tra-quy-pham.md
- Tiến độ và kế hoạch, 16/11/2026
- Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026)
- CorpusTests
- Sparkline.svelte
- Element
- embed_lightning.sh
- test_sources.py
- Local
- ĐK1/ĐK2: truy xuất cố định và theo cấu trúc
- Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026)
- Chương 1. Tổng quan
- AuthTests
- Element
- review_pack/convert.py
- graph.ts
- EmbeddingCacheTests
- LegalChainTests
- ProposalTests
- BootstrapTests
- Corpus nghiên cứu và gán nhãn bộ câu hỏi
- ContractCheckTests
- test_cli.py
- compact_claim
- Hướng dẫn gán nhãn bộ câu hỏi
- Runbook demo Lexora
- _BlockText
- ClusteredBootstrapTests
- snapshot
- Ontology của Lexora (`ontology-v1`)
- GapAndManualClaimTests
- Repository Guidelines
- CrossEncoderScorer
- budget_report.py
- Giám sát hệ thống: vai trò `dev` và trang Giám sát
- Lượt chính T19: kết quả trên tập held-out
- Lexora — Kế hoạch kiến trúc và kỹ thuật chi tiết
- Bộ tình huống tranh chấp lao động thực tế v1
- Rà soát nhãn bằng model (12/11/2026)
- RelationTests
- render
- tsconfig.json
- Gói triển khai local để review — 02/11/2026
- Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio
- 8. Index và retrieval
- compare.py
- Đồng thuận nhãn của Kha với nhãn AI, bộ câu hỏi thực nghiệm v1 (15/11/2026)
- gold_notes.py
- Bộ câu hỏi nháp: quy định đan xen giữa nhiều văn bản (conflict-v1)
- Nhập bộ hiệu lực và bộ cần liên kết lên máy chủ gán nhãn (24/11/2026)
- term-tip.js
- catalog.py
- Graph thực thể–quan hệ với quy phạm làm trung tâm
- Local
- download_rerankers.py
- pairs.py
- main
- watch
- SeveranceTests
- Kiến trúc Lexora
- Hướng dẫn gán nhãn bộ tình huống v1
- So sánh model trích xuất kho tri thức (ĐK3/ĐK4)
- HybridRetrievalTests
- LookupTests
- QuestionTests
- .parse
- check-cases.py
- Đánh giá nhỏ: soát nội quy với luật (rules-eval-v1, 07/12/2026)
- Chạy ứng dụng local
- NeighborSelectTests
- Lexora: tra cứu pháp luật lao động có kiểm chứng
- BuildTests
- StatusTests
- RetrievalRunTests
- build-complex.py
- agreement_sample
- Tạo phẩm ngoài Git và sao lưu
- Triển khai Lexora trên VM GCP (vlexora.duckdns.org)
- Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1
- Paragraphs
- Guideline bổ sung cho pilot hợp đồng/thử việc
- 10. Chọn model và vận hành trong Lightning Free
- build-cases.py
- 4. Dữ liệu và corpus
- 9. Quy trình hỏi đáp, làm rõ và dẫn nguồn
- Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11
- Hướng dẫn duyệt nhãn 24/11/2026
- rerank_lightning.sh
- GraphIndex
- slotKey
- 13. Đánh giá chất lượng và độ tin cậy
- build-drafts.py
- llm_norms.py
- Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1
- 5. Mô hình tri thức: quy phạm có điều kiện và bằng chứng
- 6. Extraction: rule baseline và LLM
- 7. Validation nhiều lớp
- Gói duyệt nhãn 24/11/2026
- 12. Giao diện service và cấu hình
- 14. Kiểm thử, theo dõi và khôi phục
- 1. Mục tiêu, ràng buộc và quyết định chính
- 3. Kiến trúc tổng thể
- NoRedirect
- Lexora workspace (SvelteKit app)
- publish-github.ps1
- watch_lightning.sh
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
- run-answers.sh
- CLAUDE.md
- GoldConvertTests

## God Nodes (most connected - your core abstractions)
1. `digest()` - 190 edges
2. `create_app()` - 189 edges
3. `canonical()` - 138 edges
4. `read_jsonl()` - 113 edges
5. `t()` - 113 edges
6. `main()` - 99 edges
7. `run()` - 92 edges
8. `write_json()` - 92 edges
9. `ReviewStore` - 85 edges
10. `api()` - 70 edges

## Surprising Connections (you probably didn't know these)
- `Đã làm` --references--> `BM25`  [INFERRED]
  docs/planning/dk1-dk2-retrieval-2026-11-07.md → src/legal_ai/retrieval/bm25.py
- `Điều bị chặn khi trích Điều vào corpus v3` --references--> `excerpt()`  [INFERRED]
  experiments/amendment-check-v3/README.md → src/legal_ai/ingestion/excerpt.py
- `9.1 Đơn vị index` --references--> `approved_passages()`  [INFERRED]
  docs/features/knowledge-base-workflow.md → src/legal_ai/rag/review_chat.py
- `Architecture` --references--> `AccountStore`  [INFERRED]
  CLAUDE.md → src/legal_ai/auth.py
- `Architecture` --references--> `embed_terms()`  [INFERRED]
  CLAUDE.md → src/legal_ai/glossary.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DK1-DK4 experiment condition pipeline (index records, retrieval run, packing)** — legal_ai_indexing_readme_index_record_v1, legal_ai_indexing_readme_kb_unit_records, legal_ai_evaluation_readme_retrieval_run_v1, legal_ai_indexing_readme_pack_article_v1 [INFERRED 0.85]
- **DK3 to DK4 norm KB flow (extraction, inheritance, validation)** — legal_ai_extraction_readme_norm_rules_v2, legal_ai_extraction_readme_norm_llm_v1, legal_ai_extraction_readme_claims_inherit_v1, legal_ai_validation_readme_kb_validator_v3_v4 [INFERRED 0.85]
- **Validity pipeline (amendment edges, unit status, record filter)** — legal_ai_kb_readme_amendment_rules_v2, legal_ai_kb_readme_unit_status_v2, legal_ai_kb_readme_amendment_check_v1, legal_ai_evaluation_readme_validity_filter [INFERRED 0.85]

## Communities (333 total, 107 thin omitted)

### Community 0 - "extraction_gold.py"
Cohesion: 0.12
Nodes (19): agreement(), check(), claim_predictions(), inherited_report(), _inherited_slots(), _key(), lenient_match(), _match_norms() (+11 more)

### Community 2 - "claims-inherit-v1 (lead-in slot inheritance)"
Cohesion: 0.50
Nodes (4): kb-keys-gen-run-v1 (model-written retrieval keys, kb-model-keys-v1), claims-inherit-v1 (lead-in slot inheritance), kb-keys-v1 / kb-keys-v2 (index-only search keys), kb-validator-v3 / kb-validator-v4 (DK3 to DK4 claim validation)

### Community 4 - "pathlib"
Cohesion: 0.04
Nodes (5): hash_password(), vbpl_snapshot(), Analyzer, EnumerationTests, QueryRunTests

### Community 5 - "app.py"
Cohesion: 0.06
Nodes (50): AccountCreateBody, AccountUpdateBody, AuditAcceptBody, AuditLabelBody, Body, ChatAskBody, ChatHideBody, ChatRenameBody (+42 more)

### Community 6 - "amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes)"
Cohesion: 0.50
Nodes (4): Lọc hiệu lực theo ngày as_of (validity block), amendment-check-v1 (two-person CSV check, Cohen's kappa), amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes), unit-status-v2 (per-unit validity at a date)

### Community 7 - "#lib"
Cohesion: 0.03
Nodes (104): activity, cache, cachedAppState(), owner(), { name, size = 18, label }, PATHS, { back = '', blocks = 2, cols = false, head = true }, {
		width = '100%',
		height = '14px',
		lines = 1,
		radius = '4px',
		gap = '10px',
		last = '62%'
	} (+96 more)

### Community 8 - "index.svelte.ts"
Cohesion: 0.03
Nodes (62): allRecent, any, byFeature, byStatus, { data }, days, error(), featureColors (+54 more)

### Community 10 - "index.svelte.ts"
Cohesion: 0.04
Nodes (41): {
		onpick,
		canFetch,
		added = new Set<string>(),
		busy = false
	}, query, results, searching, allDrafts, approved, { data }, drafts (+33 more)

### Community 13 - "lib/types.ts"
Cohesion: 0.02
Nodes (107): chosenList, found, foundList, known, query, Row, rows, searchBox (+99 more)

### Community 15 - "noise.py"
Cohesion: 0.43
Nodes (4): averaged(), main(), module(), runs()

### Community 16 - "test_lightning_embed.py"
Cohesion: 0.07
Nodes (17): decisions(), load(), main(), plan(), copy(), files(), main(), sha256() (+9 more)

### Community 17 - "keys_run.py"
Cohesion: 0.07
Nodes (22): article_of(), batches(), bundle_info(), calibrate(), claims_by_unit(), clean_keys(), estimate(), group_id() (+14 more)

### Community 19 - "import/+page.svelte"
Cohesion: 0.03
Nodes (81): low, { result, texts = $bindable(), proofread = $bindable(false) }, zoomed, ACCEPT, IMAGE_ACCEPT, isImage(), toBase64(), OcrResult (+73 more)

### Community 20 - "questions/[id]/+page.svelte"
Cohesion: 0.04
Nodes (87): api(), confirmDelete(), save(), save(), act(), notify(), QuestionDraft, accounts (+79 more)

### Community 21 - "detect"
Cohesion: 0.14
Nodes (7): make_sheet(), detect(), document_id_of(), _kind(), link_amending_units(), AmendmentCheckTests, AmendmentTests

### Community 22 - "RouterEmbeddings"
Cohesion: 0.08
Nodes (10): API loopback, Chạy, Cổng căn cứ, Kiểm tra, Nguồn local đã ghim và chat theo revision được duyệt, Phạm vi thực thi, api_url(), RouterEmbeddings (+2 more)

### Community 25 - "ChatView.svelte"
Cohesion: 0.03
Nodes (67): finePointer(), { size = 26 }, allPublic, announce, app, applyScope(), asking, canSend (+59 more)

### Community 27 - "QuestionStore"
Cohesion: 0.12
Nodes (3): main(), _now(), QuestionStore

### Community 28 - "AccountStore"
Cohesion: 0.14
Nodes (9): AccountStore, main(), now(), session_digest(), stamp(), validate_password(), validate_username(), put() (+1 more)

### Community 29 - "read_jsonl"
Cohesion: 0.03
Nodes (36): WP3. Đóng gói ngữ cảnh theo Điều cho ĐK2-ĐK4 (12-16/11, offline), read_jsonl(), chain_edges(), char_precision(), _covers(), gate(), _joined(), _merge() (+28 more)

### Community 30 - "Overview.svelte"
Cohesion: 0.05
Nodes (34): share, tone, { used, limit, label }, alertText(), allChanges, calls, changes, { data, reload, showSystem = false } (+26 more)

### Community 31 - "audit/[id]/+page.svelte"
Cohesion: 0.10
Nodes (19): { tabs = 2, rows = 9 }, busy, current, done, error, hit, id, index (+11 more)

### Community 32 - "PageGuide.svelte"
Cohesion: 0.05
Nodes (54): answered, copied, extractive, none, notice, quotes, reveal(), {
		turn,
		index,
		fresh = false,
		active = null,
		kbCount,
		stage = null,
		oncite,
		onedit,
		oncopy
	} (+46 more)

### Community 33 - "t"
Cohesion: 0.04
Nodes (56): svelte@^5.57.3, dismiss(), Group, groupOf(), GROUPS, menuKeys(), slideIn(), cancel() (+48 more)

### Community 34 - "CorpusStore"
Cohesion: 0.11
Nodes (7): Architecture, build(), CorpusStore, compute(), _now(), run(), DemoSetupTests

### Community 35 - "gold/[id]/compare/+page.svelte"
Cohesion: 0.06
Nodes (21): {
		norms = $bindable(),
		slots,
		modalities,
		selection = '',
		disabled = false
	}, GoldComparison, GoldFinal, GoldModality, GoldNorm, GoldRowStatus, bulkable, confirmBulk (+13 more)

### Community 36 - "orchestrate.py"
Cohesion: 0.05
Nodes (39): Checker, load(), main(), path(), minimal(), run_validators(), short_document(), stale_pairs() (+31 more)

### Community 37 - "TourOverlay.svelte"
Cohesion: 0.05
Nodes (57): describe(), backTour, blockers, Box, box, canNext, card, cardEl (+49 more)

### Community 38 - "run"
Cohesion: 0.05
Nodes (22): merge(), check(), _load(), option_b_ladder(), rerank_key(), _same(), validation_steps(), filter_valid() (+14 more)

### Community 39 - "AuditStore"
Cohesion: 0.09
Nodes (11): Mã mục, Nhãn, Nhập nhãn cho `huyvu`, Định dạng mã mục và nhãn của bảng kiểm tra quy phạm bị loại, agreement_labels(), score_labels(), AuditStore, _now() (+3 more)

### Community 41 - "LocalEmbedder"
Cohesion: 0.08
Nodes (9): DenseIndex, _file_digest(), LocalEmbedder, OpenVinoEncoder, RouterEmbedder, DeviceChoiceTests, OpenVinoEquivalenceTests, FakeRouter (+1 more)

### Community 42 - "F-KB-02 - Vòng đời kho tri thức: nhập, review, tạo mới hoặc gộp, hỏi đáp nhiều kho"
Cohesion: 0.04
Nodes (47): 10.1 Ghim phạm vi, 10.2 Truy xuất và citation, 10. Hỏi đáp trên một hoặc nhiều kho, 11. Quyền truy cập và dữ liệu, 12. API, 13.1 Luồng màn hình, 13.2 Nội dung từng màn hình, 13. Giao diện (+39 more)

### Community 43 - "main"
Cohesion: 0.10
Nodes (19): 1. Phân tích tự động, 2. Bảng gán nhãn, 3. Nhãn, 4. Chấm và đối soát, Kiểm tra tay quy phạm bị loại (`rejection-audit-v1`), load(), main(), check_quote() (+11 more)

### Community 44 - "Norm-centered graph view (source left, norm center, slots right)"
Cohesion: 0.25
Nodes (7): norm-llm-v1 (verbatim-only LLM slot extraction), norm-rules-v2 (typed norm components, cue-sentence candidates), entity-viewer.html (Sơ đồ quy phạm và thực thể), Norm-centered graph view (source left, norm center, slots right), REVIEWED_ENTITY_LINK edge (entities linked only when reviewer confirms), viewer.html (Cấu trúc văn bản và dẫn chiếu), Structure and reference graph view (Document, LegalUnit, ReferenceMention, NormClaim)

### Community 45 - "create_app"
Cohesion: 0.03
Nodes (34): vbpl_reference(), create_app(), audit_score(), bad_request(), chat_ask(), chat_hide(), chat_rename(), chat_session() (+26 more)

### Community 46 - "Đồ thị tri thức cho tình huống phức tạp và văn bản chồng chéo (10/11/2026)"
Cohesion: 0.05
Nodes (43): 10. So sánh với ĐK1 và ĐK2 (bộ tình huống), 11. Hướng tiếp theo, 1.1 Bốn điều kiện đang được cài đặt thế nào, 1.2 Đồ thị hiện có, 1.3 Đồ thị đang được dùng thế nào, 1. Hiện trạng, 2.1 Ở kết quả, 2.2 Ở thiết kế ĐK3/ĐK4 (+35 more)

### Community 47 - "Term.svelte"
Cohesion: 0.05
Nodes (38): anchor, current, example, hide(), key, place(), pos, show() (+30 more)

### Community 48 - "json"
Cohesion: 0.04
Nodes (49): main(), main(), main(), canonical(), digest(), write_json(), write_jsonl(), agreement() (+41 more)

### Community 49 - "amendment_check.py"
Cohesion: 0.16
Nodes (10): agreement(), agreement_rows(), _instruction_unit(), _named(), read_sheet(), rows(), score_rows(), score_sheet() (+2 more)

### Community 50 - "tours/index.ts"
Cohesion: 0.08
Nodes (34): loadAppState(), rename(), dev, monitorTour, users, usersTour, at, auditTour (+26 more)

### Community 51 - "NormCard.svelte"
Cohesion: 0.15
Nodes (15): busy, {
		claim,
		number,
		units,
		review
	}, decide(), editing, field, newModality, note, rows (+7 more)

### Community 52 - "json_response"
Cohesion: 0.17
Nodes (13): draft(), extract(), knowledge_base_graph(), render(), launch(), options(), prepare(), prepare_file() (+5 more)

### Community 53 - "graph/+page.svelte"
Cohesion: 0.07
Nodes (23): articles, data, error, evidenceOf(), focusId, guideOpen, id, index (+15 more)

### Community 54 - "stats.py"
Cohesion: 0.07
Nodes (27): answers_not_in_questions(), question_scores(), verification_load(), _answer_values(), build_report(), cluster_keys(), compare(), compare_runs() (+19 more)

### Community 55 - "Chương 4. Thực nghiệm và đánh giá"
Cohesion: 0.06
Nodes (35): 4.1.1. Nguyên tắc chung, 4.1.2. Bốn điều kiện đối chứng, 4.1.3. Thiết lập dùng chung, 4.1.4. Kiểm soát công bằng, 4.1. Thiết kế thực nghiệm, 4.2.1. Bộ câu hỏi v1, 4.2.2. Bộ câu hỏi phức tạp v1, 4.2.3. Corpus v2 và bộ tình huống v1 (+27 more)

### Community 56 - "GoldStore"
Cohesion: 0.16
Nodes (3): GoldStore, _now(), row_key()

### Community 57 - "Denied"
Cohesion: 0.11
Nodes (18): plan(), admin(), audit_sheet(), check_contract(), current(), dev_only(), document(), document_asset() (+10 more)

### Community 58 - "import_review.py"
Cohesion: 0.06
Nodes (26): build(), rule_candidates(), _heading(), parse(), _quote_balanced(), _quoted_lines(), build_pilot(), extract_paragraphs() (+18 more)

### Community 59 - "Chương 3. Phân tích và xây dựng hệ thống"
Cohesion: 0.06
Nodes (33): 3.1.1. Nguồn dữ liệu, 3.1.2. Phạm vi thực nghiệm, 3.1.3. Chuẩn hóa văn bản, 3.1.4. Tách cấu trúc văn bản, 3.1.5. Khóa phiên bản corpus, 3.1. Thu thập và chuẩn bị dữ liệu, 3.2.1. Hợp đồng dữ liệu, 3.2.2. Quy phạm (+25 more)

### Community 60 - "calc/+page.svelte"
Cohesion: 0.06
Nodes (33): busy, category, Cite, dayHours, dayType, error, hourlyWage, Kind (+25 more)

### Community 61 - "Components"
Cohesion: 0.06
Nodes (31): Buttons, Cards / Containers, Chips, Citations, Colors, Components, Design System: Lexora, Do: (+23 more)

### Community 62 - "ServiceTests"
Cohesion: 0.13
Nodes (6): body(), Clock, fake_encode(), IdleTests, ServiceTests, encode()

### Community 63 - "ChatService"
Cohesion: 0.10
Nodes (4): ChatService, covered(), default_title(), heading()

### Community 64 - "kb_run.py"
Cohesion: 0.16
Nodes (13): locate(), evidence_at(), _duplicate_key(), evidence_spans(), _integrity(), _local(), _modality(), _schema() (+5 more)

### Community 65 - "calculators.py"
Cohesion: 0.18
Nodes (12): annual_leave(), _dong(), _num(), overtime(), probation(), _result(), severance(), _step() (+4 more)

### Community 66 - "t"
Cohesion: 0.04
Nodes (56): allIn(), { articles, selected = $bindable([]), max = 60 }, blockedCount, choosable(), filter, groups, toggleGroup(), citationNumber() (+48 more)

### Community 67 - "OpsStore"
Cohesion: 0.07
Nodes (11): n(), _day(), MeteredProvider, _now(), OpsStore, _percentile(), tokens(), model() (+3 more)

### Community 68 - "neighbor_select.py"
Cohesion: 0.07
Nodes (31): means(), candidates(), _context(), estimate(), materialize(), plan(), _ranker(), rank() (+23 more)

### Community 69 - "tong-quan-du-an.md"
Cohesion: 0.07
Nodes (29): 10. Dữ liệu và công nghệ, 11. Ứng dụng có những gì, 12. Đã có gì, còn gì, 13. Câu hỏi thường gặp, 1. Bài toán: vì sao hỏi đáp luật khó, 2. RAG: cho model "đọc tài liệu" trước khi trả lời, 3. Vấn đề của cách làm thông thường, 4. Hướng tiếp cận của đề tài (+21 more)

### Community 70 - "Phương án cải thiện ĐK2-ĐK4, 22/11/2026"
Cohesion: 0.07
Nodes (28): 1. Tóm tắt, 2.1. ĐK2, 2.2. ĐK3, 2.3. ĐK4, 2.4. Hiệu lực, 2.5. ĐK3-q, ĐK4-q, 2. Đánh giá những gì đã làm, 3.1. P3: đóng gói dạng cây và tên văn bản rút gọn (ưu tiên 1) (+20 more)

### Community 71 - "normalization README"
Cohesion: 0.50
Nodes (4): common README, normalization README, schemas README, validation README

### Community 72 - "evidence_coverage.py"
Cohesion: 0.14
Nodes (7): _covered(), EvidenceTree, packed_spans(), piece_ok(), question_coverage(), cover(), tau_key()

### Community 73 - "tour.svelte.ts"
Cohesion: 0.17
Nodes (23): press(), beginTour(), next(), nextTour, onKey(), allowed(), closeTour(), finishTour() (+15 more)

### Community 74 - "huong-dan-gan-nhan-gold.md"
Cohesion: 0.07
Nodes (26): Bộ gold v1, Chọn mẫu (một lần cho cả bộ), Các trường hợp hay gặp trong corpus, Các ô và quy ước điền, Cách chấm điểm (để biết điều gì quan trọng), Câu không nêu quy phạm, Gold dùng để làm gì, Màn hình gán nhãn (+18 more)

### Community 75 - "package.json"
Cohesion: 0.07
Nodes (33): dependencies, animejs@^4.5.0, cytoscape@^3.34.4, @fontsource/be-vietnam-pro@^5.3.0, @fontsource-variable/source-serif-4@^5.3.1, devDependencies, svelte-check@^4.7.8, @sveltejs/adapter-static@^4.0.1 (+25 more)

### Community 76 - "index-record-v1 (DK1 fixed chunks, DK2 structural records)"
Cohesion: 0.67
Nodes (3): indexing README, index-record-v1 (DK1 fixed chunks, DK2 structural records), kb_unit_records (DK3/DK4, claims_view full/compact/thin)

### Community 77 - "analyze.py"
Cohesion: 0.21
Nodes (12): f(), held_out(), load(), main(), pool(), questions(), status_counts(), write_md() (+4 more)

### Community 78 - "proposals.py"
Cohesion: 0.12
Nodes (17): _path_label(), unit_path(), candidates(), draft_questions(), draft_schema(), label_schema(), _parents(), _path() (+9 more)

### Community 79 - "ReviewStore"
Cohesion: 0.12
Nodes (3): is_approved(), ReviewStore, revision_summary()

### Community 80 - "Reranker"
Cohesion: 0.09
Nodes (8): check_spec(), LazyScorer, Reranker, FakeScorer, quiet(), RerankerTests, RunIntegrationTests, spec()

### Community 81 - "KbKeys"
Cohesion: 0.07
Nodes (13): configs/experiments, Thiết kế chính từ 23/11/2026, Điều kiện chính và mở rộng (kế hoạch nghiên cứu 11/11), Đóng băng từ 11/11/2026, index_keys(), index_keys_record(), check_config(), KbKeys (+5 more)

### Community 82 - "huong-dan-gan-nhan.md"
Cohesion: 0.07
Nodes (26): 1. Vì sao phải gán nhãn, 2. Các khái niệm cần biết, 3. Việc 1: gán nhãn bộ câu hỏi, 4. Việc 2: gán nhãn gold trích xuất, 5. Việc 3: bảng kiểm tra quy phạm bị loại, 6. Thuật ngữ pháp luật, 7. Thuật ngữ kỹ thuật và nghiên cứu, 8. Câu hỏi thường gặp (+18 more)

### Community 83 - "graph.ts"
Cohesion: 0.21
Nodes (8): allNormsElements(), ellipsis(), normElements(), roleClass(), structureElements(), place(), elements, unitKind()

### Community 84 - "expand_v3"
Cohesion: 0.18
Nodes (7): expand(), cited_records(), expand_v3(), neighbours(), _prefixes(), ExpandV3Tests, records()

### Community 85 - "glossary.py"
Cohesion: 0.11
Nodes (6): bilingual(), embed_terms(), glossary_json(), render_viewer(), glossary(), GlossaryTests

### Community 86 - "Validity"
Cohesion: 0.11
Nodes (4): edge_phrases(), edge_scope(), _day(), Validity

### Community 87 - "Chương 2. Cơ sở lý thuyết và nghiên cứu liên quan"
Cohesion: 0.08
Nodes (23): 2.10.1. Đánh giá truy xuất, 2.10.2. Đánh giá trích xuất, 2.10.3. Độ đồng thuận giữa người gán nhãn, 2.10.4. Đánh giá câu trả lời, 2.10.5. Kiểm định thống kê, 2.10. Các chỉ số đánh giá, 2.11.1. Xử lý ngôn ngữ pháp lý, 2.11.2. Trích xuất quy phạm từ văn bản luật (+15 more)

### Community 88 - "lookup/+page.svelte"
Cohesion: 0.09
Nodes (20): ApiError, Article, article, asOf, busy, Change, changed, dateNote() (+12 more)

### Community 89 - "chat_export.py"
Cohesion: 0.29
Nodes (3): docx_bytes(), _muted(), chat_export()

### Community 90 - "norm_query.py"
Cohesion: 0.08
Nodes (17): check_sheet(), drafts(), _filled(), _scope(), _title(), actor_keys(), actor_matches(), analyze() (+9 more)

### Community 91 - "template"
Cohesion: 0.29
Nodes (4): _article(), article_id(), sample_articles(), template()

### Community 92 - "Knowledge graph — bản pilot để review"
Cohesion: 0.13
Nodes (12): Dữ liệu graph, Knowledge graph — bản pilot để review, Loại node và cạnh, Lưu trữ, Lệnh tái lập, Mở và review, Resolver, Việc tiếp theo theo trọng tâm mới (+4 more)

### Community 93 - "DailyBars.svelte"
Cohesion: 0.12
Nodes (11): barWidth, box, { days, series, label }, every, pad, Series, slot, ticks (+3 more)

### Community 94 - "test_ocr.py"
Cohesion: 0.17
Nodes (5): encoded(), FakeTesseract, Output, OcrTests, page_image()

### Community 95 - "TreePackingTests"
Cohesion: 0.25
Nodes (3): SharedConfigTests, TreePackingTests, read()

### Community 96 - "Packer"
Cohesion: 0.20
Nodes (5): _cost(), Packer, add(), cost_of(), PackerTests

### Community 98 - "review_chat.py"
Cohesion: 0.10
Nodes (17): fuse(), dense_floor(), gated(), hybrid_retrieve(), lexical_scores(), passage_index(), passage_terms(), passage_text() (+9 more)

### Community 99 - "TopBar.svelte"
Cohesion: 0.07
Nodes (24): clearAppState(), account, after, chat, docs, home, importing, inResearch (+16 more)

### Community 100 - "build_checks.py"
Cohesion: 0.23
Nodes (14): amending_instruction(), build_link(), build_validity(), check_task(), counterpart(), doc_dates(), hl(), instruction_phrases() (+6 more)

### Community 101 - ".publish"
Cohesion: 0.10
Nodes (6): check_capture(), Conflict, draft_summary(), empty_graph(), finish_graph(), now()

### Community 102 - "F-KB-01 — Kho tri thức pháp lý riêng cho luật sư"
Cohesion: 0.10
Nodes (21): 10. Quan hệ cần dựng và thuật toán, 11. Trạng thái xử lý và công bố, 12. Quyền truy cập và phân biệt nguồn, 13. Phiên bản, cập nhật và xóa, 14. Vận hành trên Lightning Free, 15. Tiêu chí nghiệm thu và đánh giá, 16. Các gói triển khai đề xuất, 17. Điểm cần chốt trước triển khai (+13 more)

### Community 103 - "audit/[id]/compare/+page.svelte"
Cohesion: 0.10
Nodes (21): text, visibility(), pauseToast(), resumeToast(), schedule(), toast, ToastMessage, AuditCompare (+13 more)

### Community 104 - "inherit.py"
Cohesion: 0.13
Nodes (8): _filled(), inherit(), lead_in(), Fixture, GoldInheritedScoringTests, InheritTests, ValidatorV4Tests, LeadInInjectionTests

### Community 105 - "setup.py"
Cohesion: 0.13
Nodes (11): StatuteLookup, read_settings(), main(), add_arguments(), lightning_embedder(), proposer(), providers(), rules_checker() (+3 more)

### Community 106 - "RulesCheckTests"
Cohesion: 0.18
Nodes (3): RulesCheckTests, script(), StandIn

### Community 107 - "report"
Cohesion: 0.11
Nodes (18): audits(), clean_notes(), experiment_runs(), main_run(), _pairs(), _pct(), render_html(), report_data() (+10 more)

### Community 109 - "StandIn"
Cohesion: 0.11
Nodes (7): KbRunTests, __init__(), norm(), StandIn, PreflightTests, ListStandIn, ProhibitionStandIn

### Community 110 - "kb_run.py"
Cohesion: 0.20
Nodes (12): _cost(), _explained(), _injection(), markdown(), _pct(), reason_label(), _reasoning_tokens(), run_signature() (+4 more)

### Community 111 - ".draft_view"
Cohesion: 0.11
Nodes (9): claim_origin(), coverage_gaps(), evidence_map(), graph_parts(), machine_claim(), primary_anchor(), anchor(), base_context() (+1 more)

### Community 112 - "AiExtractionTests"
Cohesion: 0.17
Nodes (5): AiExtractionTests, answer(), answer_for_clause_two(), FakeExtractor, units_text()

### Community 113 - "relation_run.py"
Cohesion: 0.13
Nodes (12): _article_of(), articles(), candidates(), extract(), one(), materialize(), request(), sample() (+4 more)

### Community 114 - "score_top"
Cohesion: 0.10
Nodes (11): WP2. Báo cáo lại số liệu đã có và độ nhạy của ĐK1 (12-14/11, offline), rows_by_budget(), _covers(), extend_tail(), _overlaps(), _recall(), recall_steps(), score_top() (+3 more)

### Community 116 - "csv"
Cohesion: 0.05
Nodes (40): main(), minimal(), main(), read(), main(), call_record(), _collect(), grades() (+32 more)

### Community 117 - "Cải thiện ĐK2-ĐK4: kết quả chạy thử (22-23/11/2026)"
Cohesion: 0.11
Nodes (18): 1. Thiết kế chính sau cải thiện, 2. Cách chấm, 3. Kết quả ở 3.000 token, 4. Kho tri thức (RQ1, RQ2), 5. Kết quả âm, 6. Chạy thử sinh và chấm câu trả lời, 7. Rerank và chọn embedding (24-25/11/2026), 8. Việc còn lại (+10 more)

### Community 119 - "make_graph"
Cohesion: 0.08
Nodes (14): targets(), _words_re(), body_start(), extract_norms(), is_semantic(), leaf_units(), match_sentence(), sentences() (+6 more)

### Community 122 - "GuideButton.svelte"
Cohesion: 0.09
Nodes (17): at, button, list, menu, offered, {
		open,
		label,
		hint,
		controls,
		ontoggle,
		tourId = null
	}, seen, toursSeen (+9 more)

### Community 125 - "SourceLibrary"
Cohesion: 0.14
Nodes (10): Bước 2: frontend (chốt 06/11/2026), Bối cảnh, Chưa chốt, Các bước chuyển đổi đề xuất, Công nghệ mục tiêu: hướng tới người dùng thật, Hiện trạng và mục tiêu, Không dùng, Nguyên tắc (+2 more)

### Community 126 - "1. Đã làm"
Cohesion: 0.12
Nodes (16): 1.1 Dữ liệu, 1.2 ĐK3/ĐK4: kho tri thức do LLM trích xuất, 1.2b So sánh model trích xuất qua 9Router, 1.2c Lượt trích xuất 9Router đã xong (08/11/2026), 1.3 RQ1: gold set trích xuất, 1.4 RQ2: chèn lỗi có chủ đích, 1.5 RQ3: truy xuất, sinh câu trả lời, chấm điểm, 1.6 Kiểm thử (+8 more)

### Community 127 - "files.py"
Cohesion: 0.16
Nodes (9): _decode(), _docx(), extract_text(), _html(), _lines(), _pdf(), docx(), FileTests (+1 more)

### Community 128 - "gold/[id]/+page.svelte"
Cohesion: 0.06
Nodes (29): bar, choose(), ink, keys(), place(), Tab, {
		tabs,
		value = $bindable(),
		label,
		idPrefix = 'tab',
		controls,
		onchange
	}, GoldItem (+21 more)

### Community 129 - "amendments.py"
Cohesion: 0.05
Nodes (31): excerpt(), _heading(), outline(), _parsed(), _spans(), _structural(), _date(), document_text() (+23 more)

### Community 130 - "ProviderError"
Cohesion: 0.22
Nodes (3): ClaudeCodeProvider, ProviderError, ClaudeCodeProviderTests

### Community 131 - "rules_check.py"
Cohesion: 0.14
Nodes (12): fold(), _batches(), candidates(), check(), call(), _index(), _listed(), _prepare() (+4 more)

### Community 132 - "Guides"
Cohesion: 0.27
Nodes (4): _entry(), Guides, _split(), ProjectDocsTests

### Community 134 - "compare_embed.py"
Cohesion: 0.14
Nodes (13): main(), read_only(), rows(), main(), read_only(), rows(), compare(), condition_values() (+5 more)

### Community 135 - "Kế hoạch nghiên cứu từ 11/11 đến 20/12/2026"
Cohesion: 0.04
Nodes (44): 10.1. Thay đổi theo chương, 10.2. Bảng và hình của chương 4, 10.3. Bảng điều chỉnh so với đề cương, 10.4. Tóm tắt gửi giảng viên (ngày 12/11), 10.5. Báo cáo tiến độ, 10.6. Tài liệu trong repo cần cập nhật khi thực hiện, 10.7. Dàn ý bảo vệ, 10. Kế hoạch báo cáo (+36 more)

### Community 136 - "contract_check.py"
Cohesion: 0.36
Nodes (6): check(), _cite(), _has(), _lines(), _probation(), _quote()

### Community 137 - "ocr"
Cohesion: 0.21
Nodes (8): engine(), _images(), ocr(), _preview(), _tesseract(), corpus_list(), ocr_engine(), ocr_file()

### Community 139 - "1. Đã làm"
Cohesion: 0.13
Nodes (14): 1.1 Công nghệ (theo `docs/planning/target-stack-2026-11-06.md`), 1.2 Nguồn văn bản, 1.3 Nhập văn bản vào kho tri thức, 1.4 Nghiên cứu (ĐK1-ĐK4), 1.5 Hướng dẫn trong app, 1.6 Kiểm thử, 1. Đã làm, 2.1 Gấp (dữ liệu cho thực nghiệm) (+6 more)

### Community 140 - "OntologyTests"
Cohesion: 0.22
Nodes (3): fingerprint(), OntologyTests, plain()

### Community 141 - "records.py"
Cohesion: 0.09
Nodes (15): build_records(), check_records(), _check_texts(), claim_records(), fixed_chunks(), kb_unit_records(), _record(), _runs() (+7 more)

### Community 142 - "analyse"
Cohesion: 0.40
Nodes (3): analyse(), _subject(), _words()

### Community 143 - "test_parser.py"
Cohesion: 0.36
Nodes (4): codes(), ids(), parsed(), ParserTests

### Community 144 - "make_graph"
Cohesion: 0.21
Nodes (5): claim_label(), make_graph(), detect_references(), fixture(), GraphTests

### Community 145 - "AmendingUnitTests"
Cohesion: 0.15
Nodes (4): Chạy thử truy xuất (kiểm tra công cụ, không phải kết quả), phrases(), RecordFilter, RulesV2Tests

### Community 147 - "test_calculators.py"
Cohesion: 0.11
Nodes (5): article_block(), CitationTests, LeaveTests, OvertimeTests, ProbationTests

### Community 148 - "question-drafts-validity-v1/build.py"
Cohesion: 0.20
Nodes (10): context_of(), main(), quotes_of(), reason(), sha256(), check(), corpus(), load() (+2 more)

### Community 149 - "amendment_graph.py"
Cohesion: 0.14
Nodes (10): anchor(), check_config(), describe(), expand(), related(), load(), note(), _prefixes() (+2 more)

### Community 150 - "MaterializeTests"
Cohesion: 0.16
Nodes (3): norm(), MaterializeTests, StandIn

### Community 152 - "Demo tuần 02–08/11: upload → thực thể/KB → confirm → hỏi đáp"
Cohesion: 0.17
Nodes (10): 1. Luồng nghiệm thu, 2. Phạm vi demo khả thi, 3. Đã có và cần bổ sung, 4. Phân công và lịch, 5. Provider cần dùng, 6. Kiểm tra 9Router hiện có, 7. Quota cần cho demo — dự toán, không phải quota được cấp, 8. Các gate phải qua (+2 more)

### Community 153 - "Bổ sung từ kế hoạch 11/11 và các quyết định 15/11/2026"
Cohesion: 0.15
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

### Community 158 - "GoldTests"
Cohesion: 0.18
Nodes (3): Nhật ký quyết định, provenance(), GoldTests

### Community 160 - "error_injection.py"
Cohesion: 0.12
Nodes (7): _alter_quote(), _corrupted_fields(), _drop_slot(), corrupt(), _slot(), _stale_version(), via_lead_in()

### Community 161 - "Kế hoạch triển khai đến 20/12/2026"
Cohesion: 0.17
Nodes (12): 09/11–27/11: hoàn thành MVP, 10/12–20/12: báo cáo và bảo vệ, 28/11–09/12: thực nghiệm chính thức, Backlog theo phụ thuộc, Giai đoạn phục hồi: 31/10–08/11, Hiện trạng và cam kết, Kiểm thử phải có trước MVP, Kế hoạch triển khai đến 20/12/2026 (+4 more)

### Community 162 - "Kết quả"
Cohesion: 0.17
Nodes (11): Giới hạn, Kết quả, Nhận định, So sánh ĐK1-ĐK4 qua ba lớp đo (chạy thử, 10/11/2026), Thiết lập, Tệp và lệnh, Điểm theo điều kiện (giám khảo Sonnet, thang 0-1), ĐK2 so với ĐK1: đạt về truy vết, không khác về độ đúng (+3 more)

### Community 163 - "Server"
Cohesion: 0.33
Nodes (3): decisions(), main(), Server

### Community 164 - "Rà soát nhãn bằng model trên corpus v3 (15/11/2026)"
Cohesion: 0.17
Nodes (11): Chạy lại, Chỗ ba lượt rà làm khác nhau và cách gộp, Nhập vào máy chủ (vlexora.duckdns.org), Nếu bước 6 báo FAILED, Quy ước đã áp dụng, Rà soát nhãn bằng model trên corpus v3 (15/11/2026), Số liệu (sau quy ước bỏ đơn vị cha), Trên máy chủ (`ssh gcp`) (+3 more)

### Community 166 - "Product"
Cohesion: 0.17
Nodes (11): Accessibility & Inclusion, Brand Commitments, Capabilities and Constraints, Evidence on Hand, Operating Context, Platform, Positioning, Product (+3 more)

### Community 167 - "check_app_browser.cjs"
Cohesion: 0.20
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

### Community 171 - "evaluate.py"
Cohesion: 0.24
Nodes (9): candidates(), clause_key(), load(), provisions(), resolve(), run(), score(), text_of() (+1 more)

### Community 172 - "re"
Cohesion: 0.06
Nodes (18): doc_label(), effect_line(), lead_context(), main(), present(), short(), target_label(), app_items() (+10 more)

### Community 173 - "packing.py"
Cohesion: 0.15
Nodes (4): _Bound, check_mode(), condition_mode(), short_title()

### Community 174 - "qwen_pair"
Cohesion: 0.25
Nodes (3): Qwen3Scorer, qwen_pair(), Qwen3TemplateTests

### Community 175 - "huong-dan-kiem-tra-quy-pham.md"
Cohesion: 0.18
Nodes (10): Bảng gồm những gì, Các bước, Cách quyết định, Câu hỏi thường gặp, Màn hình gán nhãn, Năm nhãn, Việc này để làm gì, Ví dụ (+2 more)

### Community 176 - "Tiến độ và kế hoạch, 16/11/2026"
Cohesion: 0.18
Nodes (10): 1. Tóm tắt, 2. Bài toán và luận điểm, 3. Việc đã làm trong phiên 15-16/11, 4. Quyết định 15-16/11, 5. Hiện trạng nhãn, 6. Kế hoạch đến 20/12, 7. Trạng thái máy chủ và việc cần người làm ngay, 8. Hạn chế đã xác định, cần nêu trong luận văn (+2 more)

### Community 177 - "Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026)"
Cohesion: 0.20
Nodes (9): Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026), Cách làm cho hai người kiểm, Giới hạn cần nêu trong luận văn, Hết hiệu lực một phần theo nội dung, Mã kết luận, Nguồn, Số cạnh theo loại, Tính kết quả (+1 more)

### Community 179 - "Sparkline.svelte"
Cohesion: 0.29
Nodes (4): bar, { days, values, label, tone = 'accent' }, slot, top

### Community 181 - "embed_lightning.sh"
Cohesion: 0.20
Nodes (10): BUNDLE, CONFIGS, LABELS, OUT, PYTHONPATH, PYTHONUNBUFFERED, run_one(), embed_lightning.sh script (+2 more)

### Community 182 - "test_sources.py"
Cohesion: 0.19
Nodes (3): gateway_document(), VbplReferenceTests, VbplSnapshotTests

### Community 183 - "Local"
Cohesion: 0.20
Nodes (3): Local, main(), Server

### Community 184 - "ĐK1/ĐK2: truy xuất cố định và theo cấu trúc"
Cohesion: 0.40
Nodes (4): Kết quả thăm dò trên 10 câu thí điểm, Việc chặn tiếp theo, ĐK1/ĐK2: truy xuất cố định và theo cấu trúc, Đã làm

### Community 185 - "Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026)"
Cohesion: 0.20
Nodes (9): Còn thiếu, Hiệu lực trong ngữ cảnh (thăm dò cho WP4), Recall theo ngân sách (P0, danh sách phẳng), Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026), Thay đổi phương pháp trước khi đo, Thiết lập, Tải kiểm chứng trên các lượt trả lời đã có, Đóng gói theo Điều (WP3) (+1 more)

### Community 186 - "Chương 1. Tổng quan"
Cohesion: 0.20
Nodes (9): 1.1. Lý do chọn đề tài, 1.2. Phát biểu bài toán, 1.3. Mục tiêu, 1.4. Câu hỏi nghiên cứu và giả thuyết, 1.5. Đối tượng và phạm vi, 1.6. Đóng góp chính, 1.7. Cấu trúc đồ án, Chương 1. Tổng quan (+1 more)

### Community 187 - "AuthTests"
Cohesion: 0.12
Nodes (3): AuthError, check_password(), AuthTests

### Community 189 - "review_pack/convert.py"
Cohesion: 0.29
Nodes (10): audit_labels(), csv_rows(), gold_labels(), main(), read_json(), _review(), save_audit(), _store_norm() (+2 more)

### Community 190 - "graph.ts"
Cohesion: 0.22
Nodes (9): EvidencePayload, GEdge, GNode, Graph, KEY_GROUPS, MODALITIES, modalityTerm(), ROLE_CLASS (+1 more)

### Community 191 - "EmbeddingCacheTests"
Cohesion: 0.21
Nodes (4): dev_overview(), dev_system(), models_in_use(), EmbeddingCacheTests

### Community 194 - "BootstrapTests"
Cohesion: 0.22
Nodes (3): BootstrapTests, ReportTests, run_of()

### Community 195 - "Corpus nghiên cứu và gán nhãn bộ câu hỏi"
Cohesion: 0.22
Nodes (8): Corpus nghiên cứu và gán nhãn bộ câu hỏi, Giới hạn, Lưu ý phương pháp, Model, Mục tiêu, Nguồn văn bản, Nhãn, Quy trình

### Community 198 - "compact_claim"
Cohesion: 0.40
Nodes (3): 5.6. Việc cần làm, compact_claim(), norm_line()

### Community 199 - "Hướng dẫn gán nhãn bộ câu hỏi"
Cohesion: 0.22
Nodes (9): 1. Nguyên tắc chung, 2. Viết câu hỏi, 3. Loại câu hỏi, 4. Hệ thống nên trả lời hay từ chối, 5. Chọn đơn vị liên quan, 6. Ghi chú, 7. Đối soát, 8. Thang chấm câu trả lời (dùng khi chấm ĐK1-ĐK4) (+1 more)

### Community 200 - "Runbook demo Lexora"
Cohesion: 0.22
Nodes (8): 1. Chuẩn bị (một lần trên mỗi máy), 2. Dựng store demo mới, 3. Chạy app, 4. Kịch bản trình diễn, 5. Sau buổi diễn tập: sao lưu và khôi phục, 6. Dự phòng, 7. Kiểm tra nhanh trước giờ demo, Runbook demo Lexora

### Community 204 - "Ontology của Lexora (`ontology-v1`)"
Cohesion: 0.25
Nodes (7): Ba tầng, Các chỗ lệch đã rà soát, Khi đổi ontology, Loại quy phạm (modality), Ontology của Lexora (`ontology-v1`), Thành phần quy phạm (slot), Việc làm sau khi bộ gold đóng băng (xong 05/12/2026)

### Community 206 - "Repository Guidelines"
Cohesion: 0.25
Nodes (7): Build, Test, and Development Commands, Commit & Pull Request Guidelines, Documentation Style & Naming Conventions, External Systems and Clarification, Project Structure & Module Organization, Repository Guidelines, Validation Guidelines

### Community 208 - "budget_report.py"
Cohesion: 0.36
Nodes (6): _int(), load_runs(), _num(), svg(), tables(), write_report()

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

### Community 218 - "Gói triển khai local để review — 02/11/2026"
Cohesion: 0.25
Nodes (8): 1. Review nhanh, 2. Đầu ra theo task, 3. Nguồn đã lưu, 4. Artifact để mở kiểm tra, 5. Tái lập không cần mạng, 6. Các giới hạn cần review, 7. Thông tin còn chờ, Gói triển khai local để review — 02/11/2026

### Community 219 - "Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio"
Cohesion: 0.29
Nodes (6): Dùng hằng ngày, Lưu ý, Người dùng thấy gì khi Studio tắt, Thiết lập một lần, Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio, Đây là gì

### Community 220 - "8. Index và retrieval"
Cohesion: 0.29
Nodes (7): 8.1. Tách hồ sơ demo và thực nghiệm, 8.2. Chunking và embedding text, 8.3. Tokenization tiếng Việt và lexical search, 8.4. Dense + RRF, 8.5. Reranking và chọn bằng chứng, 8.6. Mở rộng dẫn chiếu có giới hạn, 8. Index và retrieval

### Community 221 - "compare.py"
Cohesion: 0.39
Nodes (5): agreement(), article(), main(), same(), dice()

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

### Community 227 - "catalog.py"
Cohesion: 0.32
Nodes (3): build_catalog(), _iso(), _translation()

### Community 228 - "Graph thực thể–quan hệ với quy phạm làm trung tâm"
Cohesion: 0.29
Nodes (7): Contract và version, Graph thực thể–quan hệ với quy phạm làm trung tâm, Khác với phiên bản trước, Phạm vi và chất lượng hiện có, Review giao diện, Tái lập và kiểm thử, Ví dụ từ snapshot thật

### Community 231 - "pairs.py"
Cohesion: 0.43
Nodes (5): amended_pairs(), expired_pairs(), load(), main(), ratio()

### Community 232 - "main"
Cohesion: 0.43
Nodes (4): load(), main(), minimal(), strings()

### Community 233 - "watch"
Cohesion: 0.67
Nodes (6): emptyField(), watch(), check(), onChange(), onClick(), succeed()

### Community 235 - "Kiến trúc Lexora"
Cohesion: 0.33
Nodes (6): Các lớp, Kiến trúc Lexora, Luồng nghiên cứu: ĐK1-ĐK4, Luồng sản phẩm: kho tri thức, Nguyên tắc, Phạm vi theo đề cương

### Community 236 - "Hướng dẫn gán nhãn bộ tình huống v1"
Cohesion: 0.33
Nodes (5): Cách gán nhãn, Cách đặt câu hỏi, Hướng dẫn gán nhãn bộ tình huống v1, Nguồn tình huống, Đo gì trên bộ này

### Community 237 - "So sánh model trích xuất kho tri thức (ĐK3/ĐK4)"
Cohesion: 0.33
Nodes (5): Bị loại vì đâu (phân tích tự động), Chèn lỗi có chủ đích (RQ2), Lý do bị loại, Lượt gọi, token và thời gian, So sánh model trích xuất kho tri thức (ĐK3/ĐK4)

### Community 238 - "HybridRetrievalTests"
Cohesion: 0.17
Nodes (4): validate_generation(), FakeEmbedder, HybridRetrievalTests, embed()

### Community 242 - "check-cases.py"
Cohesion: 0.47
Nodes (3): load(), main(), minimal()

### Community 243 - "Đánh giá nhỏ: soát nội quy với luật (rules-eval-v1, 07/12/2026)"
Cohesion: 0.33
Nodes (5): Danh sách ứng viên có chứa quy định cần dùng không (đo miễn phí, không gọi model), Hạn chế, Kết quả lượt chạy thật (rules-check-v1), Đánh giá nhỏ: soát nội quy với luật (rules-eval-v1, 07/12/2026), Đáp án đã sửa sau lượt chạy

### Community 244 - "Chạy ứng dụng local"
Cohesion: 0.50
Nodes (4): Chạy ứng dụng local, Danh mục và vbpl.vn, Tùy chọn AI qua 9Router, Tùy chọn AI qua Claude Code

### Community 246 - "Lexora: tra cứu pháp luật lao động có kiểm chứng"
Cohesion: 0.33
Nodes (6): Chạy ứng dụng, Cấu trúc, Kiểm thử, Lexora: tra cứu pháp luật lao động có kiểm chứng, Trạng thái (16/11/2026), Tài liệu

### Community 250 - "build-complex.py"
Cohesion: 0.47
Nodes (4): A_8_3(), A_VL(), add(), main()

### Community 251 - "agreement_sample"
Cohesion: 0.33
Nodes (3): agreement_sample(), sample_allocation(), sample_share()

### Community 252 - "Tạo phẩm ngoài Git và sao lưu"
Cohesion: 0.40
Nodes (4): Khôi phục, Sao lưu, Tạo phẩm ngoài Git và sao lưu, Tạo phẩm tốn kém

### Community 253 - "Triển khai Lexora trên VM GCP (vlexora.duckdns.org)"
Cohesion: 0.40
Nodes (4): An toàn, Bố trí, Thao tác thường gặp, Triển khai Lexora trên VM GCP (vlexora.duckdns.org)

### Community 254 - "Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1"
Cohesion: 0.40
Nodes (4): Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1, Lưu ý, Nhãn, Trước khi bắt đầu

### Community 256 - "Guideline bổ sung cho pilot hợp đồng/thử việc"
Cohesion: 0.40
Nodes (4): Bộ câu hỏi, Guideline bổ sung cho pilot hợp đồng/thử việc, Gán nhãn nguồn, Rubric đề xuất để review câu trả lời sau khi có generator

### Community 257 - "10. Chọn model và vận hành trong Lightning Free"
Cohesion: 0.40
Nodes (5): 10.1. Danh sách pilot nhỏ, 10.2. Pilot và quyết định, 10.3. Ba phương án tài nguyên, 10.4. Dự toán bằng số đo, 10. Chọn model và vận hành trong Lightning Free

### Community 259 - "4. Dữ liệu và corpus"
Cohesion: 0.40
Nodes (5): 4.1. Thu thập có kiểm soát, 4.2. Chuẩn hóa và source map, 4.3. Parser cấu trúc: state machine + stack, 4.4. Định danh và versioning, 4. Dữ liệu và corpus

### Community 260 - "9. Quy trình hỏi đáp, làm rõ và dẫn nguồn"
Cohesion: 0.40
Nodes (5): 9.1. Question understanding, 9.2. Context builder, 9.3. Answer contract v1 đề xuất, 9.4. Output verification và abstention, 9. Quy trình hỏi đáp, làm rõ và dẫn nguồn

### Community 261 - "Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11"
Cohesion: 0.50
Nodes (4): Dẫn chiếu và hiệu lực, Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11, Phiên bản, Quy tắc evidence

### Community 262 - "Hướng dẫn duyệt nhãn 24/11/2026"
Cohesion: 0.40
Nodes (4): Hướng dẫn duyệt nhãn 24/11/2026, Kha: gán độc lập, không xem gợi ý, Sau khi duyệt, Vũ: trang duyệt có gợi ý

### Community 264 - "rerank_lightning.sh"
Cohesion: 0.40
Nodes (4): PYTHONPATH, PYTHONUNBUFFERED, rerank_lightning.sh script, TOKENIZERS_PARALLELISM

### Community 266 - "slotKey"
Cohesion: 0.50
Nodes (4): modalityKey(), slotKey(), relation(), roleName()

### Community 267 - "13. Đánh giá chất lượng và độ tin cậy"
Cohesion: 0.40
Nodes (5): 13.1. Bộ câu hỏi và gold, 13.2. Chỉ số và mẫu số, 13.3. Thiết kế thí nghiệm và phân tích lỗi, 13.4. Mục tiêu demo đề xuất, 13. Đánh giá chất lượng và độ tin cậy

### Community 268 - "build-drafts.py"
Cohesion: 0.60
Nodes (3): link(), validity(), vn()

### Community 269 - "llm_norms.py"
Cohesion: 0.20
Nodes (5): _article_of(), build_claims(), extract(), plan(), ClaimBuilder

### Community 275 - "Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1"
Cohesion: 0.50
Nodes (3): Cách gán nhãn, Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1, Đo gì trên bộ này

### Community 276 - "5. Mô hình tri thức: quy phạm có điều kiện và bằng chứng"
Cohesion: 0.50
Nodes (4): 5.1. Vì sao cần hơn triple, 5.2. Quan hệ và entity resolution, 5.3. Ví dụ fixture tổng hợp, 5. Mô hình tri thức: quy phạm có điều kiện và bằng chứng

### Community 277 - "6. Extraction: rule baseline và LLM"
Cohesion: 0.50
Nodes (4): 6.1. Baseline rule-based, 6.2. LLM extraction hai bước có giới hạn, 6.3. Prompt contract, 6. Extraction: rule baseline và LLM

### Community 278 - "7. Validation nhiều lớp"
Cohesion: 0.50
Nodes (4): 7.1. Luật kiểm tra, 7.2. Quyết định và tránh loại quá mức, 7.3. Kiểm chứng validator, 7. Validation nhiều lớp

### Community 279 - "Gói duyệt nhãn 24/11/2026"
Cohesion: 0.50
Nodes (3): Gói duyệt nhãn 24/11/2026, Kết quả duyệt, Định dạng dữ liệu

### Community 281 - "12. Giao diện service và cấu hình"
Cohesion: 0.67
Nodes (3): 12.1. Interface dự kiến, 12.2. Config đề xuất, 12. Giao diện service và cấu hình

### Community 282 - "14. Kiểm thử, theo dõi và khôi phục"
Cohesion: 0.67
Nodes (3): 14.1. Bộ kiểm thử phải triển khai, 14.2. Quan sát và reproducibility, 14. Kiểm thử, theo dõi và khôi phục

### Community 283 - "1. Mục tiêu, ràng buộc và quyết định chính"
Cohesion: 0.67
Nodes (3): 1.1. Kết quả demo cần đạt, 1.2. Phạm vi nội dung, 1. Mục tiêu, ràng buộc và quyết định chính

### Community 284 - "3. Kiến trúc tổng thể"
Cohesion: 0.67
Nodes (3): 3.1. Stack đề xuất, 3.2. Trách nhiệm module, 3. Kiến trúc tổng thể

### Community 337 - "run-answers.sh"
Cohesion: 0.40
Nodes (5): ANSWERS_OUT, fail(), PYTHONIOENCODING, PYTHONPATH, run-answers.sh script

### Community 338 - "CLAUDE.md"
Cohesion: 0.40
Nodes (3): Commands, graphify, Project

## Knowledge Gaps
- **49 isolated node(s):** `BUNDLE`, `CONFIGS`, `LABELS`, `OUT`, `PYTHONPATH` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2885 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **107 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `amendments.py`, `pathlib`, `app.py`, `Guides`, `ocr`, `Catalog`, `BoundedCache`, `QuestionStore`, `AccountStore`, `CorpusStore`, `AuditStore`, `json`, `json_response`, `GoldStore`, `Denied`, `ChatService`, `EmbeddingCacheTests`, `calculators.py`, `OpsStore`, `analyze.py`, `proposals.py`, `glossary.py`, `chat_export.py`, `.publish`, `setup.py`, `report`, `kb_run.py`, `LookupTests`, `WebApiTests`, `SourceLibrary`, `files.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `digest()` (e.g. with `.test_import_chosen_articles_from_vbpl_and_files_into_a_base()` and `.test_recheck_a_base_document_on_vbpl_needs_a_reviewer_the_flag_and_a_confirmation()`) actually correct?**
  _`digest()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `BUNDLE`, `CONFIGS`, `LABELS` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `extraction_gold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12096774193548387 - nodes in this community are weakly interconnected._
- **Why does `digest()` connect `json` to `extraction_gold.py`, `amendments.py`, `ProviderError`, `rules_check.py`, `pathlib`, `compare_embed.py`, `OptionBTests`, `llm_norms.py`, `records.py`, `make_graph`, `keys_run.py`, `question-drafts-validity-v1/build.py`, `detect`, `amendment_graph.py`, `MaterializeTests`, `QuestionStore`, `ProviderTests`, `read_jsonl`, `DenseIndex`, `error_injection.py`, `CorpusStore`, `run`, `LocalEmbedder`, `stats.py`, `GoldStore`, `import_review.py`, `review_pack/convert.py`, `kb_run.py`, `neighbor_select.py`, `snapshot`, `proposals.py`, `Reranker`, `KbKeys`, `RelationTests`, `norm_query.py`, `template`, `Packer`, `ImportReviewTests`, `review_chat.py`, `catalog.py`, `.publish`, `.draft_view`, `relation_run.py`, `csv`, `make_graph`, `WebApiTests`, `agreement_sample`, `SourceLibrary`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Architecture` and `Các bước chuyển đổi đề xuất`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.03852025836758661 - nodes in this community are weakly interconnected._