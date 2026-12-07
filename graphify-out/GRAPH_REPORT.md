# Graph Report - feat-benefit-calculator  (2026-12-07)

## Corpus Check
- 642 files · ~2,019,379 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 37 file(s) not represented in the graph (top: .jsonl 16, .csv 13, (none) 6)

## Summary
- 5972 nodes · 13199 edges · 301 communities (202 shown, 99 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 440 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9029a072`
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
- research/[id]/+page.svelte
- paired-stats-v1 (paired bootstrap, Holm correction)
- answer_run / answer grading / outcome_judge (no silent drops)
- lib/types.ts
- corpus-store-v1 (frozen corpus versions with bundle hash)
- noise.py
- json
- ProviderError
- Catalog
- import/+page.svelte
- questions/[id]/+page.svelte
- write_jsonl
- RouterEmbeddings
- evaluation README
- research README
- ChatView.svelte
- pack-article-v1 (context packing P0/P1/P2)
- QuestionStore
- AccountStore
- write_json
- TopBar.svelte
- rules_check.py
- PageGuide.svelte
- t
- CorpusStore
- gold/[id]/compare/+page.svelte
- Overview.svelte
- TourOverlay.svelte
- structural_records
- AuditStore
- providers README
- LocalEmbedder
- F-KB-02 - Vòng đời kho tri thức: nhập, review, tạo mới hoặc gộp, hỏi đáp nhiều kho
- error_injection.py
- Norm-centered graph view (source left, norm center, slots right)
- create_app
- Đồ thị tri thức cho tình huống phức tạp và văn bản chồng chéo (10/11/2026)
- Term.svelte
- digest
- amendment_check.py
- tours/index.ts
- MessageKey
- json_response
- graph/+page.svelte
- stats.py
- Chương 4. Thực nghiệm và đánh giá
- GoldStore
- keys_run.py
- import_review.py
- Chương 3. Phân tích và xây dựng hệ thống
- calc/+page.svelte
- Components
- ServiceTests
- ChatService
- kb_run.py
- calculators.py
- Term.svelte
- OpsStore
- legal_chain.py
- tong-quan-du-an.md
- Phương án cải thiện ĐK2-ĐK4, 22/11/2026
- normalization README
- evidence_coverage.py
- GuideButton.svelte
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
- audit/[id]/+page.svelte
- chat_export.py
- read_jsonl
- kb_run.py
- Gói triển khai local để review — 02/11/2026
- DailyBars.svelte
- test_ocr.py
- TreePackingTests
- Packer
- ImportReviewTests
- corpus.py
- 7. Các gói việc
- option_b_ladder
- question-drafts-validity-v1/build.py
- F-KB-01 — Kho tri thức pháp lý riêng cho luật sư
- run
- inherit.py
- setup.py
- RulesCheckTests
- report
- ReviewChatTests
- preflight.py
- kb_compare.py
- .draft_view
- AiExtractionTests
- KeysRunTests
- GraphCanvas.svelte
- WP5. Truy vấn theo trường của quy phạm: ĐK3-q và ĐK4-q (16-24/11)
- rejection_audit.py
- Cải thiện ĐK2-ĐK4: kết quả chạy thử (22-23/11/2026)
- relation_run.py
- NormTests
- WebApiTests
- _ranker
- label-review-2026-11-15/merge.py
- MessageKey
- TopArticlePackingTests
- SourceLibrary
- 1. Đã làm
- re
- gold/[id]/+page.svelte
- outline
- make_graph
- orchestrate.py
- Guides
- test_calculators.py
- argparse
- Kế hoạch nghiên cứu từ 11/11 đến 20/12/2026
- contract_check.py
- ocr
- OptionBTests
- 1. Đã làm
- OntologyTests
- review_chat.py
- Knowledge graph — bản pilot để review
- ProposalTests
- ScopeTests
- AmendingUnitTests
- CoverageTests
- ContractCheckTests
- re
- amendment_graph.py
- MaterializeTests
- Ontology của Lexora (`ontology-v1`)
- Demo tuần 02–08/11: upload → thực thể/KB → confirm → hỏi đáp
- Bổ sung từ kế hoạch 11/11 và các quyết định 15/11/2026
- Bảng số liệu WP2, WP3 (chạy thử, 11/11/2026)
- Workflow
- ProviderTests
- DenseIndex
- ProviderError
- features/README.md
- _BlockText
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
- retrieval_run.py
- test_parser.py
- SeveranceTests
- qwen_pair
- huong-dan-kiem-tra-quy-pham.md
- Tiến độ và kế hoạch, 16/11/2026
- ArticlePicker.svelte
- CorpusTests
- Sparkline.svelte
- Element
- embed_lightning.sh
- VbplSnapshotTests
- Server
- BM25
- Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026)
- Chương 1. Tổng quan
- Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026)
- Element
- scripts
- StatuteLookup
- models_in_use
- LegalChainTests
- Local
- BootstrapTests
- QuestionTests
- RuleCoverageTests
- .publish
- .knowledge_bases
- Hướng dẫn gán nhãn bộ câu hỏi
- Runbook demo Lexora
- Corpus nghiên cứu và gán nhãn bộ câu hỏi
- ClusteredBootstrapTests
- snapshot
- LeaveTests
- GapAndManualClaimTests
- Repository Guidelines
- CrossEncoderScorer
- .parse
- Giám sát hệ thống: vai trò `dev` và trang Giám sát
- Lượt chính T19: kết quả trên tập held-out
- Lexora — Kế hoạch kiến trúc và kỹ thuật chi tiết
- Bộ tình huống tranh chấp lao động thực tế v1
- Rà soát nhãn bằng model (12/11/2026)
- BoundedCache
- render
- tsconfig.json
- RouterProvider
- Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio
- 8. Index và retrieval
- test_lightning_embed.py
- Đồng thuận nhãn của Kha với nhãn AI, bộ câu hỏi thực nghiệm v1 (15/11/2026)
- gold_notes.py
- Bộ câu hỏi nháp: quy định đan xen giữa nhiều văn bản (conflict-v1)
- Nhập bộ hiệu lực và bộ cần liên kết lên máy chủ gán nhãn (24/11/2026)
- term-tip.js
- index_page
- Kiến trúc Lexora
- Hướng dẫn gán nhãn bộ tình huống v1
- So sánh model trích xuất kho tri thức (ĐK3/ĐK4)
- LookupTests
- Lexora: tra cứu pháp luật lao động có kiểm chứng
- NeighborSelectTests
- BuildTests
- Tạo phẩm ngoài Git và sao lưu
- Triển khai Lexora trên VM GCP (vlexora.duckdns.org)
- Hướng dẫn gán nhãn bộ câu hỏi thực nghiệm v1
- Guideline bổ sung cho pilot hợp đồng/thử việc
- 10. Chọn model và vận hành trong Lightning Free
- .parse
- 4. Dữ liệu và corpus
- 9. Quy trình hỏi đáp, làm rõ và dẫn nguồn
- Hướng dẫn duyệt nhãn 24/11/2026
- rerank_lightning.sh
- Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11
- Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1
- Gói duyệt nhãn 24/11/2026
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
2. `create_app()` - 188 edges
3. `canonical()` - 138 edges
4. `t()` - 113 edges
5. `read_jsonl()` - 113 edges
6. `main()` - 99 edges
7. `write_json()` - 92 edges
8. `run()` - 92 edges
9. `ReviewStore` - 82 edges
10. `api()` - 70 edges

## Surprising Connections (you probably didn't know these)
- `Điều bị chặn khi trích Điều vào corpus v3` --references--> `excerpt()`  [INFERRED]
  experiments/amendment-check-v3/README.md → src/legal_ai/ingestion/excerpt.py
- `9.1 Đơn vị index` --references--> `approved_passages()`  [INFERRED]
  docs/features/knowledge-base-workflow.md → src/legal_ai/rag/review_chat.py
- `Architecture` --references--> `ocr()`  [INFERRED]
  CLAUDE.md → src/legal_ai/ingestion/ocr.py
- `Architecture` --references--> `StatuteLookup`  [INFERRED]
  CLAUDE.md → src/legal_ai/kb/lookup.py
- `Architecture` --references--> `SourceLibrary`  [INFERRED]
  CLAUDE.md → src/legal_ai/ingestion/source_library.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **DK1-DK4 experiment condition pipeline (index records, retrieval run, packing)** — legal_ai_indexing_readme_index_record_v1, legal_ai_indexing_readme_kb_unit_records, legal_ai_evaluation_readme_retrieval_run_v1, legal_ai_indexing_readme_pack_article_v1 [INFERRED 0.85]
- **DK3 to DK4 norm KB flow (extraction, inheritance, validation)** — legal_ai_extraction_readme_norm_rules_v2, legal_ai_extraction_readme_norm_llm_v1, legal_ai_extraction_readme_claims_inherit_v1, legal_ai_validation_readme_kb_validator_v3_v4 [INFERRED 0.85]
- **Validity pipeline (amendment edges, unit status, record filter)** — legal_ai_kb_readme_amendment_rules_v2, legal_ai_kb_readme_unit_status_v2, legal_ai_kb_readme_amendment_check_v1, legal_ai_evaluation_readme_validity_filter [INFERRED 0.85]

## Communities (301 total, 99 thin omitted)

### Community 0 - "extraction_gold.py"
Cohesion: 0.10
Nodes (22): agreement(), _article(), article_id(), check(), claim_predictions(), inherited_report(), _inherited_slots(), _key() (+14 more)

### Community 2 - "claims-inherit-v1 (lead-in slot inheritance)"
Cohesion: 0.50
Nodes (4): kb-keys-gen-run-v1 (model-written retrieval keys, kb-model-keys-v1), claims-inherit-v1 (lead-in slot inheritance), kb-keys-v1 / kb-keys-v2 (index-only search keys), kb-validator-v3 / kb-validator-v4 (DK3 to DK4 claim validation)

### Community 4 - "pathlib"
Cohesion: 0.05
Nodes (6): load_scorer(), Fixture, CliTests, synthetic_lookup(), bundle(), EvidenceMetricsTests

### Community 5 - "app.py"
Cohesion: 0.06
Nodes (49): AccountCreateBody, AccountUpdateBody, AuditAcceptBody, AuditLabelBody, Body, ChatAskBody, ChatHideBody, ChatRenameBody (+41 more)

### Community 6 - "amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes)"
Cohesion: 0.50
Nodes (4): Lọc hiệu lực theo ngày as_of (validity block), amendment-check-v1 (two-person CSV check, Cohen's kappa), amendment-rules-v2 (amendment/repeal/expiry edges anchored to quotes), unit-status-v2 (per-unit validity at a date)

### Community 7 - "#lib"
Cohesion: 0.02
Nodes (107): activity, { name, size = 18, label }, PATHS, { back = '', blocks = 2, cols = false, head = true }, {
		width = '100%',
		height = '14px',
		lines = 1,
		radius = '4px',
		gap = '10px',
		last = '62%'
	}, { current }, steps, revealItems() (+99 more)

### Community 8 - "index.svelte.ts"
Cohesion: 0.02
Nodes (76): allRuns, { data }, KINDS, mixed, repeated, runs, sorted, allDrafts (+68 more)

### Community 10 - "research/[id]/+page.svelte"
Cohesion: 0.03
Nodes (59): ACCEPT, IMAGE_ACCEPT, toBase64(), CorpusDetail, CorpusVersion, busy, Cite, error (+51 more)

### Community 13 - "lib/types.ts"
Cohesion: 0.03
Nodes (86): chosenList, found, foundList, known, query, Row, rows, searchBox (+78 more)

### Community 15 - "noise.py"
Cohesion: 0.43
Nodes (4): averaged(), main(), module(), runs()

### Community 16 - "json"
Cohesion: 0.04
Nodes (25): build(), A_8_3(), A_VL(), add(), main(), load(), main(), minimal() (+17 more)

### Community 17 - "ProviderError"
Cohesion: 0.10
Nodes (7): clean(), merge(), run(), ProviderError, Relater, RelationTests, OutcomeJudge

### Community 19 - "import/+page.svelte"
Cohesion: 0.04
Nodes (45): {
		onpick,
		canFetch,
		added = new Set<string>(),
		busy = false
	}, query, results, searching, low, { result, texts = $bindable(), proofread = $bindable(false) }, zoomed, isImage() (+37 more)

### Community 20 - "questions/[id]/+page.svelte"
Cohesion: 0.04
Nodes (81): api(), confirmDelete(), save(), save(), act(), notify(), QuestionDraft, accounts (+73 more)

### Community 21 - "write_jsonl"
Cohesion: 0.06
Nodes (23): write_jsonl(), document_text(), fetch_document(), metadata(), unwrap(), make_sheet(), build(), detect() (+15 more)

### Community 25 - "ChatView.svelte"
Cohesion: 0.03
Nodes (79): cache, cachedAppState(), loadAppState(), owner(), finePointer(), { size = 26 }, allPublic, announce (+71 more)

### Community 27 - "QuestionStore"
Cohesion: 0.12
Nodes (3): main(), _now(), QuestionStore

### Community 28 - "AccountStore"
Cohesion: 0.07
Nodes (15): AccountStore, AuthError, check_password(), closing_commit, hash_password(), main(), now(), session_digest() (+7 more)

### Community 29 - "write_json"
Cohesion: 0.05
Nodes (27): write_json(), load(), means(), _context(), estimate(), materialize(), plan(), relation_label() (+19 more)

### Community 30 - "TopBar.svelte"
Cohesion: 0.07
Nodes (24): clearAppState(), account, after, chat, docs, home, importing, inResearch (+16 more)

### Community 31 - "rules_check.py"
Cohesion: 0.13
Nodes (13): fold(), short_title(), _batches(), candidates(), check(), call(), _index(), plan() (+5 more)

### Community 32 - "PageGuide.svelte"
Cohesion: 0.03
Nodes (72): answered, copied, extractive, none, notice, quotes, reveal(), {
		turn,
		index,
		fresh = false,
		active = null,
		kbCount,
		stage = null,
		oncite,
		onedit,
		oncopy
	} (+64 more)

### Community 33 - "t"
Cohesion: 0.03
Nodes (87): ApiError, citationNumber(), dismiss(), Group, groupOf(), GROUPS, menuKeys(), plainAnswer() (+79 more)

### Community 34 - "CorpusStore"
Cohesion: 0.13
Nodes (5): Architecture, CorpusStore, compute(), _now(), run()

### Community 35 - "gold/[id]/compare/+page.svelte"
Cohesion: 0.06
Nodes (21): {
		norms = $bindable(),
		slots,
		modalities,
		selection = '',
		disabled = false
	}, GoldComparison, GoldFinal, GoldModality, GoldNorm, GoldRowStatus, bulkable, confirmBulk (+13 more)

### Community 36 - "Overview.svelte"
Cohesion: 0.06
Nodes (31): alertText(), allChanges, calls, changes, { data, reload, showSystem = false }, days, draft, editing (+23 more)

### Community 37 - "TourOverlay.svelte"
Cohesion: 0.05
Nodes (63): describe(), backTour, blockers, Box, box, canNext, card, cardEl (+55 more)

### Community 38 - "structural_records"
Cohesion: 0.10
Nodes (12): build_records(), rank_depth(), check_records(), fixed_chunks(), kb_unit_records(), _runs(), _sentence_parts(), structural_records() (+4 more)

### Community 39 - "AuditStore"
Cohesion: 0.05
Nodes (28): 1. Phân tích tự động, 2. Bảng gán nhãn, 3. Nhãn, 4. Chấm và đối soát, Kiểm tra tay quy phạm bị loại (`rejection-audit-v1`), main(), check_quote(), fail() (+20 more)

### Community 41 - "LocalEmbedder"
Cohesion: 0.06
Nodes (11): DenseIndex, _file_digest(), LocalEmbedder, OpenVinoEncoder, RouterEmbedder, EmbeddingCacheTests, DeviceChoiceTests, OpenVinoEncodeTests (+3 more)

### Community 42 - "F-KB-02 - Vòng đời kho tri thức: nhập, review, tạo mới hoặc gộp, hỏi đáp nhiều kho"
Cohesion: 0.04
Nodes (47): 10.1 Ghim phạm vi, 10.2 Truy xuất và citation, 10. Hỏi đáp trên một hoặc nhiều kho, 11. Quyền truy cập và dữ liệu, 12. API, 13.1 Luồng màn hình, 13.2 Nội dung từng màn hình, 13. Giao diện (+39 more)

### Community 43 - "error_injection.py"
Cohesion: 0.10
Nodes (11): _alter_quote(), _change_number(), _change_visible_number(), _check_setting(), _corrupted_fields(), _drop_slot(), corrupt(), plant() (+3 more)

### Community 44 - "Norm-centered graph view (source left, norm center, slots right)"
Cohesion: 0.25
Nodes (7): norm-llm-v1 (verbatim-only LLM slot extraction), norm-rules-v2 (typed norm components, cue-sentence candidates), entity-viewer.html (Sơ đồ quy phạm và thực thể), Norm-centered graph view (source left, norm center, slots right), REVIEWED_ENTITY_LINK edge (entities linked only when reviewer confirms), viewer.html (Cấu trúc văn bản và dẫn chiếu), Structure and reference graph view (Document, LegalUnit, ReferenceMention, NormClaim)

### Community 45 - "create_app"
Cohesion: 0.03
Nodes (48): create_app(), admin(), audit_score(), audit_sheet(), bad_request(), chat_ask(), chat_hide(), chat_rename() (+40 more)

### Community 46 - "Đồ thị tri thức cho tình huống phức tạp và văn bản chồng chéo (10/11/2026)"
Cohesion: 0.05
Nodes (43): 10. So sánh với ĐK1 và ĐK2 (bộ tình huống), 11. Hướng tiếp theo, 1.1 Bốn điều kiện đang được cài đặt thế nào, 1.2 Đồ thị hiện có, 1.3 Đồ thị đang được dùng thế nào, 1. Hiện trạng, 2.1 Ở kết quả, 2.2 Ở thiết kế ĐK3/ĐK4 (+35 more)

### Community 47 - "Term.svelte"
Cohesion: 0.04
Nodes (51): dialog, {
		open = $bindable(false),
		title,
		confirmLabel,
		onconfirm,
		tone = 'default',
		cancelLabel = '',
		children
	}, titleId, anchor, current, example, hide(), key (+43 more)

### Community 48 - "digest"
Cohesion: 0.05
Nodes (45): canonical(), digest(), call_record(), _collect(), grades(), _item_id(), item_scores(), items() (+37 more)

### Community 49 - "amendment_check.py"
Cohesion: 0.12
Nodes (12): agreement(), agreement_rows(), _instruction_unit(), _named(), read_sheet(), rows(), score_rows(), score_sheet() (+4 more)

### Community 50 - "tours/index.ts"
Cohesion: 0.09
Nodes (31): dev, monitorTour, users, usersTour, at, auditTour, at, chatTour (+23 more)

### Community 51 - "MessageKey"
Cohesion: 0.12
Nodes (23): busy, {
		claim,
		number,
		units,
		review
	}, decide(), editing, field, newModality, note, rows (+15 more)

### Community 52 - "json_response"
Cohesion: 0.17
Nodes (13): draft(), extract(), knowledge_base_graph(), render(), launch(), options(), prepare(), prepare_file() (+5 more)

### Community 53 - "graph/+page.svelte"
Cohesion: 0.07
Nodes (23): articles, data, error, evidenceOf(), focusId, guideOpen, id, index (+15 more)

### Community 54 - "stats.py"
Cohesion: 0.08
Nodes (24): answers_not_in_questions(), _answer_values(), build_report(), cluster_keys(), compare(), compare_runs(), _file(), _graded_values() (+16 more)

### Community 55 - "Chương 4. Thực nghiệm và đánh giá"
Cohesion: 0.06
Nodes (35): 4.1.1. Nguyên tắc chung, 4.1.2. Bốn điều kiện đối chứng, 4.1.3. Thiết lập dùng chung, 4.1.4. Kiểm soát công bằng, 4.1. Thiết kế thực nghiệm, 4.2.1. Bộ câu hỏi v1, 4.2.2. Bộ câu hỏi phức tạp v1, 4.2.3. Corpus v2 và bộ tình huống v1 (+27 more)

### Community 56 - "GoldStore"
Cohesion: 0.06
Nodes (12): Nhật ký quyết định, Local, gold_labels(), agreement_sample(), sample_allocation(), sample_share(), GoldStore, _norm_set() (+4 more)

### Community 57 - "keys_run.py"
Cohesion: 0.07
Nodes (22): article_of(), batches(), bundle_info(), calibrate(), clean_keys(), estimate(), group_id(), input_tokens() (+14 more)

### Community 58 - "import_review.py"
Cohesion: 0.05
Nodes (26): build(), rule_candidates(), _parsed(), _heading(), parse(), _quote_balanced(), _quoted_lines(), build_pilot() (+18 more)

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
Cohesion: 0.07
Nodes (7): ChatService, covered(), default_title(), heading(), FakeEmbedder, HybridRetrievalTests, embed()

### Community 64 - "kb_run.py"
Cohesion: 0.09
Nodes (18): lead_in(), _words_re(), build_claims(), locate(), body_start(), ClaimBuilder, evidence_at(), _duplicate_key() (+10 more)

### Community 65 - "calculators.py"
Cohesion: 0.18
Nodes (12): annual_leave(), _dong(), _num(), overtime(), probation(), _result(), severance(), _step() (+4 more)

### Community 66 - "Term.svelte"
Cohesion: 0.06
Nodes (32): ci(), CONDITIONS, Data, data, error, fmt(), label(), locale (+24 more)

### Community 67 - "OpsStore"
Cohesion: 0.07
Nodes (11): n(), _day(), MeteredProvider, _now(), OpsStore, _percentile(), tokens(), model() (+3 more)

### Community 68 - "legal_chain.py"
Cohesion: 0.09
Nodes (17): chain_edges(), candidates(), graph_edges(), reference_edges(), anchor(), _article_of(), block_relations(), check_config() (+9 more)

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

### Community 73 - "GuideButton.svelte"
Cohesion: 0.08
Nodes (39): at, button, list, menu, offered, {
		open,
		label,
		hint,
		controls,
		ontoggle,
		tourId = null
	}, press(), seen (+31 more)

### Community 74 - "huong-dan-gan-nhan-gold.md"
Cohesion: 0.07
Nodes (26): Bộ gold v1, Chọn mẫu (một lần cho cả bộ), Các trường hợp hay gặp trong corpus, Các ô và quy ước điền, Cách chấm điểm (để biết điều gì quan trọng), Câu không nêu quy phạm, Gold dùng để làm gì, Màn hình gán nhãn (+18 more)

### Community 75 - "package.json"
Cohesion: 0.08
Nodes (29): dependencies, animejs@^4.5.0, cytoscape@^3.34.4, @fontsource/be-vietnam-pro@^5.3.0, @fontsource-variable/source-serif-4@^5.3.1, devDependencies, svelte@^5.57.3, svelte-check@^4.7.8 (+21 more)

### Community 76 - "index-record-v1 (DK1 fixed chunks, DK2 structural records)"
Cohesion: 0.67
Nodes (3): indexing README, index-record-v1 (DK1 fixed chunks, DK2 structural records), kb_unit_records (DK3/DK4, claims_view full/compact/thin)

### Community 77 - "analyze.py"
Cohesion: 0.28
Nodes (11): f(), held_out(), load(), main(), pool(), questions(), status_counts(), write_md() (+3 more)

### Community 78 - "proposals.py"
Cohesion: 0.11
Nodes (17): _path_label(), unit_path(), ProviderError, candidates(), draft_questions(), draft_schema(), label_schema(), _parents() (+9 more)

### Community 79 - "ReviewStore"
Cohesion: 0.13
Nodes (3): draft_summary(), now(), put()

### Community 80 - "Reranker"
Cohesion: 0.09
Nodes (8): check_spec(), LazyScorer, Reranker, FakeScorer, quiet(), RerankerTests, RunIntegrationTests, spec()

### Community 81 - "KbKeys"
Cohesion: 0.08
Nodes (11): configs/experiments, Thiết kế chính từ 23/11/2026, Điều kiện chính và mở rộng (kế hoạch nghiên cứu 11/11), Đóng băng từ 11/11/2026, index_keys(), index_keys_record(), check_config(), KbKeys (+3 more)

### Community 82 - "huong-dan-gan-nhan.md"
Cohesion: 0.07
Nodes (26): 1. Vì sao phải gán nhãn, 2. Các khái niệm cần biết, 3. Việc 1: gán nhãn bộ câu hỏi, 4. Việc 2: gán nhãn gold trích xuất, 5. Việc 3: bảng kiểm tra quy phạm bị loại, 6. Thuật ngữ pháp luật, 7. Thuật ngữ kỹ thuật và nghiên cứu, 8. Câu hỏi thường gặp (+18 more)

### Community 83 - "graph.ts"
Cohesion: 0.14
Nodes (13): allNormsElements(), ellipsis(), EvidencePayload, GEdge, GNode, Graph, GraphIndex, normElements() (+5 more)

### Community 84 - "expand_v3"
Cohesion: 0.12
Nodes (10): check_config(), concept_keys(), expand(), cited_records(), expand_v3(), neighbours(), _prefixes(), record_concepts() (+2 more)

### Community 85 - "glossary.py"
Cohesion: 0.12
Nodes (5): bilingual(), embed_terms(), glossary_json(), glossary(), GlossaryTests

### Community 86 - "Validity"
Cohesion: 0.08
Nodes (18): amending_instruction(), build_link(), build_validity(), check_task(), counterpart(), doc_dates(), hl(), instruction_phrases() (+10 more)

### Community 87 - "Chương 2. Cơ sở lý thuyết và nghiên cứu liên quan"
Cohesion: 0.08
Nodes (23): 2.10.1. Đánh giá truy xuất, 2.10.2. Đánh giá trích xuất, 2.10.3. Độ đồng thuận giữa người gán nhãn, 2.10.4. Đánh giá câu trả lời, 2.10.5. Kiểm định thống kê, 2.10. Các chỉ số đánh giá, 2.11.1. Xử lý ngôn ngữ pháp lý, 2.11.2. Trích xuất quy phạm từ văn bản luật (+15 more)

### Community 88 - "audit/[id]/+page.svelte"
Cohesion: 0.11
Nodes (17): { tabs = 2, rows = 9 }, busy, current, done, error, hit, id, index (+9 more)

### Community 89 - "chat_export.py"
Cohesion: 0.29
Nodes (3): docx_bytes(), _muted(), chat_export()

### Community 90 - "read_jsonl"
Cohesion: 0.04
Nodes (38): main(), read_jsonl(), agreement(), failed_by_condition(), score_sheet(), run(), compare(), kb_runs() (+30 more)

### Community 91 - "kb_run.py"
Cohesion: 0.13
Nodes (13): template(), batches(), estimate(), targets(), claims_by_unit(), _article_of(), extract(), run() (+5 more)

### Community 92 - "Gói triển khai local để review — 02/11/2026"
Cohesion: 0.09
Nodes (19): Contract và version, Graph thực thể–quan hệ với quy phạm làm trung tâm, Khác với phiên bản trước, Phạm vi và chất lượng hiện có, Review giao diện, Tái lập và kiểm thử, Ví dụ từ snapshot thật, 1. Review nhanh (+11 more)

### Community 93 - "DailyBars.svelte"
Cohesion: 0.12
Nodes (11): barWidth, box, { days, series, label }, every, pad, Series, slot, ticks (+3 more)

### Community 94 - "test_ocr.py"
Cohesion: 0.17
Nodes (5): encoded(), FakeTesseract, Output, OcrTests, page_image()

### Community 95 - "TreePackingTests"
Cohesion: 0.14
Nodes (5): condition_mode(), short_title(), SharedConfigTests, TreePackingTests, read()

### Community 96 - "Packer"
Cohesion: 0.13
Nodes (7): _Bound, check_mode(), _cost(), Packer, add(), cost_of(), PackerTests

### Community 98 - "corpus.py"
Cohesion: 0.06
Nodes (14): agreement(), article(), main(), same(), main(), read_only(), rows(), main() (+6 more)

### Community 99 - "7. Các gói việc"
Cohesion: 0.13
Nodes (15): 4.1. Dữ liệu, 4.2. Cạnh sửa đổi bằng quy tắc, 4.3. Trạng thái đơn vị tại một ngày, 4.4. Dùng trong truy xuất (ĐK2-ĐK4), 4.5. Bộ hiệu lực v1, 4.6. Chỉ số, 7. Các gói việc, WP0. Chốt hướng và đóng băng biến thể (11-12/11) (+7 more)

### Community 100 - "option_b_ladder"
Cohesion: 0.40
Nodes (3): option_b_ladder(), _same(), validation_steps()

### Community 101 - "question-drafts-validity-v1/build.py"
Cohesion: 0.21
Nodes (10): context_of(), main(), quotes_of(), reason(), sha256(), check(), corpus(), load() (+2 more)

### Community 102 - "F-KB-01 — Kho tri thức pháp lý riêng cho luật sư"
Cohesion: 0.10
Nodes (21): 10. Quan hệ cần dựng và thuật toán, 11. Trạng thái xử lý và công bố, 12. Quyền truy cập và phân biệt nguồn, 13. Phiên bản, cập nhật và xóa, 14. Vận hành trên Lightning Free, 15. Tiêu chí nghiệm thu và đánh giá, 16. Các gói triển khai đề xuất, 17. Điểm cần chốt trước triển khai (+13 more)

### Community 103 - "run"
Cohesion: 0.04
Nodes (25): WP3. Đóng gói ngữ cảnh theo Điều cho ĐK2-ĐK4 (12-16/11, offline), char_precision(), cites_stale(), _covers(), gate(), _joined(), _merge(), pack() (+17 more)

### Community 104 - "inherit.py"
Cohesion: 0.11
Nodes (9): analyse(), _filled(), inherit(), _subject(), _words(), GoldInheritedScoringTests, InheritTests, ValidatorV4Tests (+1 more)

### Community 105 - "setup.py"
Cohesion: 0.18
Nodes (9): read_settings(), main(), add_arguments(), lightning_embedder(), proposer(), providers(), rules_checker(), sources() (+1 more)

### Community 106 - "RulesCheckTests"
Cohesion: 0.19
Nodes (3): RulesCheckTests, script(), StandIn

### Community 107 - "report"
Cohesion: 0.08
Nodes (23): _int(), load_runs(), _num(), svg(), tables(), write_report(), clean_notes(), experiment_runs() (+15 more)

### Community 108 - "ReviewChatTests"
Cohesion: 0.15
Nodes (3): validate_generation(), FakeProvider, ReviewChatTests

### Community 109 - "preflight.py"
Cohesion: 0.10
Nodes (8): KbCompareTests, KbRunTests, __init__(), norm(), StandIn, PreflightTests, ListStandIn, ProhibitionStandIn

### Community 110 - "kb_compare.py"
Cohesion: 0.20
Nodes (12): _cost(), _explained(), _injection(), markdown(), _pct(), reason_label(), _reasoning_tokens(), run_signature() (+4 more)

### Community 111 - ".draft_view"
Cohesion: 0.12
Nodes (10): claim_origin(), coverage_gaps(), evidence_map(), graph_parts(), machine_claim(), primary_anchor(), ReviewStore, anchor() (+2 more)

### Community 112 - "AiExtractionTests"
Cohesion: 0.18
Nodes (4): AiExtractionTests, answer(), FakeExtractor, units_text()

### Community 113 - "KeysRunTests"
Cohesion: 0.22
Nodes (3): Fixture, KeysRunTests, StandIn

### Community 114 - "GraphCanvas.svelte"
Cohesion: 0.23
Nodes (10): apply(), {
		elements,
		selected = null,
		label,
		layout = 'preset',
		focus = null,
		onselect
	}, fit(), HL, host, mark(), record(), reduce() (+2 more)

### Community 115 - "WP5. Truy vấn theo trường của quy phạm: ĐK3-q và ĐK4-q (16-24/11)"
Cohesion: 0.18
Nodes (9): 5.1. Bộ liệt kê v1, 5.2. Thiết kế ĐK3-q và ĐK4-q, 5.3. Kho quy phạm dùng để so ĐK3-q với ĐK4-q, 5.4. Chỉ số, 5.5. Cổng quyết định ngày 19/11, 5.6. Việc cần làm, WP5. Truy vấn theo trường của quy phạm: ĐK3-q và ĐK4-q (16-24/11), compact_claim() (+1 more)

### Community 116 - "rejection_audit.py"
Cohesion: 0.16
Nodes (13): agreement(), agreement_labels(), _ancestors(), explain(), explain_claim(), make_sheet(), _norm_text(), read_labels() (+5 more)

### Community 117 - "Cải thiện ĐK2-ĐK4: kết quả chạy thử (22-23/11/2026)"
Cohesion: 0.11
Nodes (18): 1. Thiết kế chính sau cải thiện, 2. Cách chấm, 3. Kết quả ở 3.000 token, 4. Kho tri thức (RQ1, RQ2), 5. Kết quả âm, 6. Chạy thử sinh và chấm câu trả lời, 7. Rerank và chọn embedding (24-25/11/2026), 8. Việc còn lại (+10 more)

### Community 118 - "relation_run.py"
Cohesion: 0.16
Nodes (11): _article_of(), articles(), candidates(), extract(), one(), materialize(), request(), sample() (+3 more)

### Community 119 - "NormTests"
Cohesion: 0.20
Nodes (4): extract_norms(), validate_record(), fixture(), NormTests

### Community 121 - "_ranker"
Cohesion: 0.15
Nodes (6): _ranker(), rank(), rank(), rrf(), DenseRunTests, FakeEmbedder

### Community 122 - "label-review-2026-11-15/merge.py"
Cohesion: 0.19
Nodes (8): Checker, load(), main(), path(), minimal(), run_validators(), short_document(), stale_pairs()

### Community 123 - "MessageKey"
Cohesion: 0.25
Nodes (5): en, preloadLocale(), MessageKey, selectionAnchor(), SelectionError

### Community 125 - "SourceLibrary"
Cohesion: 0.14
Nodes (10): Bước 2: frontend (chốt 06/11/2026), Bối cảnh, Chưa chốt, Các bước chuyển đổi đề xuất, Công nghệ mục tiêu: hướng tới người dùng thật, Hiện trạng và mục tiêu, Không dùng, Nguyên tắc (+2 more)

### Community 126 - "1. Đã làm"
Cohesion: 0.12
Nodes (16): 1.1 Dữ liệu, 1.2 ĐK3/ĐK4: kho tri thức do LLM trích xuất, 1.2b So sánh model trích xuất qua 9Router, 1.2c Lượt trích xuất 9Router đã xong (08/11/2026), 1.3 RQ1: gold set trích xuất, 1.4 RQ2: chèn lỗi có chủ đích, 1.5 RQ3: truy xuất, sinh câu trả lời, chấm điểm, 1.6 Kiểm thử (+8 more)

### Community 127 - "re"
Cohesion: 0.12
Nodes (10): _decode(), _docx(), extract_text(), _html(), _lines(), _pdf(), docx(), FileTests (+2 more)

### Community 128 - "gold/[id]/+page.svelte"
Cohesion: 0.08
Nodes (29): GoldItem, GoldSample, busy, confirmSample, current, done, error, id (+21 more)

### Community 129 - "outline"
Cohesion: 0.17
Nodes (8): excerpt(), _heading(), outline(), _spans(), _structural(), outline_ids(), prepare_vbpl(), ExcerptTests

### Community 130 - "make_graph"
Cohesion: 0.22
Nodes (7): is_semantic(), claim_label(), make_graph(), detect_references(), check_evidence(), fixture(), GraphTests

### Community 131 - "orchestrate.py"
Cohesion: 0.07
Nodes (31): cli(), gen_stats(), held_out(), judge_split(), judge_stats(), merged(), phase_gen(), stream() (+23 more)

### Community 132 - "Guides"
Cohesion: 0.27
Nodes (4): _entry(), Guides, _split(), ProjectDocsTests

### Community 133 - "test_calculators.py"
Cohesion: 0.14
Nodes (4): article_block(), CitationTests, OvertimeTests, ProbationTests

### Community 134 - "argparse"
Cohesion: 0.09
Nodes (23): main(), compare(), condition_values(), main(), compare(), main(), mean(), per_question() (+15 more)

### Community 135 - "Kế hoạch nghiên cứu từ 11/11 đến 20/12/2026"
Cohesion: 0.08
Nodes (23): 10.1. Thay đổi theo chương, 10.2. Bảng và hình của chương 4, 10.3. Bảng điều chỉnh so với đề cương, 10.4. Tóm tắt gửi giảng viên (ngày 12/11), 10.5. Báo cáo tiến độ, 10.6. Tài liệu trong repo cần cập nhật khi thực hiện, 10.7. Dàn ý bảo vệ, 10. Kế hoạch báo cáo (+15 more)

### Community 136 - "contract_check.py"
Cohesion: 0.36
Nodes (6): check(), _cite(), _has(), _lines(), _probation(), _quote()

### Community 137 - "ocr"
Cohesion: 0.29
Nodes (5): engine(), _images(), ocr(), _preview(), _tesseract()

### Community 139 - "1. Đã làm"
Cohesion: 0.13
Nodes (14): 1.1 Công nghệ (theo `docs/planning/target-stack-2026-11-06.md`), 1.2 Nguồn văn bản, 1.3 Nhập văn bản vào kho tri thức, 1.4 Nghiên cứu (ĐK1-ĐK4), 1.5 Hướng dẫn trong app, 1.6 Kiểm thử, 1. Đã làm, 2.1 Gấp (dữ liệu cho thực nghiệm) (+6 more)

### Community 140 - "OntologyTests"
Cohesion: 0.22
Nodes (3): fingerprint(), OntologyTests, plain()

### Community 141 - "review_chat.py"
Cohesion: 0.10
Nodes (17): fuse(), dense_floor(), gated(), hybrid_retrieve(), lexical_scores(), passage_index(), passage_terms(), passage_text() (+9 more)

### Community 142 - "Knowledge graph — bản pilot để review"
Cohesion: 0.25
Nodes (8): Dữ liệu graph, Knowledge graph — bản pilot để review, Loại node và cạnh, Lưu trữ, Lệnh tái lập, Mở và review, Resolver, Việc tiếp theo theo trọng tâm mới

### Community 145 - "AmendingUnitTests"
Cohesion: 0.11
Nodes (5): Chạy thử truy xuất (kiểm tra công cụ, không phải kết quả), filter_valid(), RecordFilter, AmendingUnitTests, RulesV2Tests

### Community 148 - "re"
Cohesion: 0.04
Nodes (28): main(), minimal(), main(), read(), main(), amended_pairs(), expired_pairs(), load() (+20 more)

### Community 149 - "amendment_graph.py"
Cohesion: 0.16
Nodes (9): anchor(), check_config(), describe(), expand(), related(), note(), _prefixes(), relations() (+1 more)

### Community 150 - "MaterializeTests"
Cohesion: 0.18
Nodes (3): norm(), MaterializeTests, StandIn

### Community 151 - "Ontology của Lexora (`ontology-v1`)"
Cohesion: 0.25
Nodes (7): Ba tầng, Các chỗ lệch đã rà soát, Khi đổi ontology, Loại quy phạm (modality), Ontology của Lexora (`ontology-v1`), Thành phần quy phạm (slot), Việc làm sau khi bộ gold đóng băng (xong 05/12/2026)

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

### Community 159 - "features/README.md"
Cohesion: 0.15
Nodes (10): Chạy ứng dụng local, Danh mục và vbpl.vn, Tùy chọn AI qua 9Router, Tùy chọn AI qua Claude Code, Đặc tả tính năng Lexora, API loopback, Chạy, Cổng căn cứ (+2 more)

### Community 161 - "Kế hoạch triển khai đến 20/12/2026"
Cohesion: 0.17
Nodes (12): 09/11–27/11: hoàn thành MVP, 10/12–20/12: báo cáo và bảo vệ, 28/11–09/12: thực nghiệm chính thức, Backlog theo phụ thuộc, Giai đoạn phục hồi: 31/10–08/11, Hiện trạng và cam kết, Kiểm thử phải có trước MVP, Kế hoạch triển khai đến 20/12/2026 (+4 more)

### Community 162 - "Kết quả"
Cohesion: 0.17
Nodes (11): Giới hạn, Kết quả, Nhận định, So sánh ĐK1-ĐK4 qua ba lớp đo (chạy thử, 10/11/2026), Thiết lập, Tệp và lệnh, Điểm theo điều kiện (giám khảo Sonnet, thang 0-1), ĐK2 so với ĐK1: đạt về truy vết, không khác về độ đúng (+3 more)

### Community 164 - "Rà soát nhãn bằng model trên corpus v3 (15/11/2026)"
Cohesion: 0.17
Nodes (11): Chạy lại, Chỗ ba lượt rà làm khác nhau và cách gộp, Nhập vào máy chủ (vlexora.duckdns.org), Nếu bước 6 báo FAILED, Quy ước đã áp dụng, Rà soát nhãn bằng model trên corpus v3 (15/11/2026), Số liệu (sau quy ước bỏ đơn vị cha), Trên máy chủ (`ssh gcp`) (+3 more)

### Community 165 - "SourceCheckTests"
Cohesion: 0.24
Nodes (3): vbpl_reference(), manifest(), SourceCheckTests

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

### Community 171 - "retrieval_run.py"
Cohesion: 0.10
Nodes (11): WP2. Báo cáo lại số liệu đã có và độ nhạy của ĐK1 (12-14/11, offline), rows_by_budget(), _covers(), extend_tail(), _overlaps(), _recall(), recall_steps(), score_top() (+3 more)

### Community 172 - "test_parser.py"
Cohesion: 0.42
Nodes (4): codes(), ids(), parsed(), ParserTests

### Community 174 - "qwen_pair"
Cohesion: 0.25
Nodes (3): Qwen3Scorer, qwen_pair(), Qwen3TemplateTests

### Community 175 - "huong-dan-kiem-tra-quy-pham.md"
Cohesion: 0.18
Nodes (10): Bảng gồm những gì, Các bước, Cách quyết định, Câu hỏi thường gặp, Màn hình gán nhãn, Năm nhãn, Việc này để làm gì, Ví dụ (+2 more)

### Community 176 - "Tiến độ và kế hoạch, 16/11/2026"
Cohesion: 0.18
Nodes (10): 1. Tóm tắt, 2. Bài toán và luận điểm, 3. Việc đã làm trong phiên 15-16/11, 4. Quyết định 15-16/11, 5. Hiện trạng nhãn, 6. Kế hoạch đến 20/12, 7. Trạng thái máy chủ và việc cần người làm ngay, 8. Hạn chế đã xác định, cần nêu trong luận văn (+2 more)

### Community 177 - "ArticlePicker.svelte"
Cohesion: 0.31
Nodes (8): allIn(), { articles, selected = $bindable([]), max = 60 }, blockedCount, choosable(), filter, groups, toggleGroup(), OutlineArticle

### Community 179 - "Sparkline.svelte"
Cohesion: 0.16
Nodes (7): share, tone, { used, limit, label }, bar, { days, values, label, tone = 'accent' }, slot, top

### Community 181 - "embed_lightning.sh"
Cohesion: 0.20
Nodes (10): BUNDLE, CONFIGS, LABELS, OUT, PYTHONPATH, PYTHONUNBUFFERED, run_one(), embed_lightning.sh script (+2 more)

### Community 184 - "BM25"
Cohesion: 0.19
Nodes (7): Kết quả thăm dò trên 10 câu thí điểm, Việc chặn tiếp theo, ĐK1/ĐK2: truy xuất cố định và theo cấu trúc, Đã làm, BM25, search(), BM25Tests

### Community 185 - "Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026)"
Cohesion: 0.20
Nodes (9): Còn thiếu, Hiệu lực trong ngữ cảnh (thăm dò cho WP4), Recall theo ngân sách (P0, danh sách phẳng), Recall theo ngân sách token và đóng gói theo Điều (chạy thử, 11/11/2026), Thay đổi phương pháp trước khi đo, Thiết lập, Tải kiểm chứng trên các lượt trả lời đã có, Đóng gói theo Điều (WP3) (+1 more)

### Community 186 - "Chương 1. Tổng quan"
Cohesion: 0.20
Nodes (9): 1.1. Lý do chọn đề tài, 1.2. Phát biểu bài toán, 1.3. Mục tiêu, 1.4. Câu hỏi nghiên cứu và giả thuyết, 1.5. Đối tượng và phạm vi, 1.6. Đóng góp chính, 1.7. Cấu trúc đồ án, Chương 1. Tổng quan (+1 more)

### Community 187 - "Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026)"
Cohesion: 0.20
Nodes (9): Bảng kiểm cạnh sửa đổi của corpus v3 (tạo lại 16/11/2026), Cách làm cho hai người kiểm, Giới hạn cần nêu trong luận văn, Hết hiệu lực một phần theo nội dung, Mã kết luận, Nguồn, Số cạnh theo loại, Tính kết quả (+1 more)

### Community 189 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, check, dev, preview

### Community 191 - "models_in_use"
Cohesion: 0.40
Nodes (3): dev_overview(), dev_system(), models_in_use()

### Community 194 - "BootstrapTests"
Cohesion: 0.22
Nodes (3): BootstrapTests, ReportTests, run_of()

### Community 195 - "QuestionTests"
Cohesion: 0.31
Nodes (3): dice(), machine(), QuestionTests

### Community 197 - ".publish"
Cohesion: 0.13
Nodes (6): Phạm vi thực thi, Conflict, empty_graph(), entity_suggestions(), finish_graph(), label_key()

### Community 199 - "Hướng dẫn gán nhãn bộ câu hỏi"
Cohesion: 0.22
Nodes (9): 1. Nguyên tắc chung, 2. Viết câu hỏi, 3. Loại câu hỏi, 4. Hệ thống nên trả lời hay từ chối, 5. Chọn đơn vị liên quan, 6. Ghi chú, 7. Đối soát, 8. Thang chấm câu trả lời (dùng khi chấm ĐK1-ĐK4) (+1 more)

### Community 200 - "Runbook demo Lexora"
Cohesion: 0.22
Nodes (8): 1. Chuẩn bị (một lần trên mỗi máy), 2. Dựng store demo mới, 3. Chạy app, 4. Kịch bản trình diễn, 5. Sau buổi diễn tập: sao lưu và khôi phục, 6. Dự phòng, 7. Kiểm tra nhanh trước giờ demo, Runbook demo Lexora

### Community 201 - "Corpus nghiên cứu và gán nhãn bộ câu hỏi"
Cohesion: 0.22
Nodes (8): Corpus nghiên cứu và gán nhãn bộ câu hỏi, Giới hạn, Lưu ý phương pháp, Model, Mục tiêu, Nguồn văn bản, Nhãn, Quy trình

### Community 203 - "snapshot"
Cohesion: 0.33
Nodes (3): OfficialRedirects, snapshot(), SnapshotTests

### Community 206 - "Repository Guidelines"
Cohesion: 0.25
Nodes (7): Build, Test, and Development Commands, Commit & Pull Request Guidelines, Documentation Style & Naming Conventions, External Systems and Clarification, Project Structure & Module Organization, Repository Guidelines, Validation Guidelines

### Community 209 - "Giám sát hệ thống: vai trò `dev` và trang Giám sát"
Cohesion: 0.25
Nodes (7): 1. Vai trò, 2. Những gì được ghi lại (`ops-store-v1`, cùng tệp SQLite của workspace), 3. Hạn mức và công tắc, 4. Các tab, 5. Báo cáo gửi giảng viên, 6. API, Giám sát hệ thống: vai trò `dev` và trang Giám sát

### Community 210 - "Lượt chính T19: kết quả trên tập held-out"
Cohesion: 0.17
Nodes (11): Bộ hiệu lực (9 câu held-out), Bộ phức tạp (10 câu held-out), Bộ tra cứu (scope v1) (46 câu held-out), Bộ tình huống (9 câu held-out), Bộ xung đột (8 câu held-out), Gộp ba bộ khó (scope v3) (27 câu held-out), Gộp bộ xung đột và bộ tình huống (17 câu held-out), Lượt chính T19: kết quả trên tập held-out (+3 more)

### Community 212 - "Lexora — Kế hoạch kiến trúc và kỹ thuật chi tiết"
Cohesion: 0.05
Nodes (37): 11. Thiết kế demo theo hành trình người dùng, 12.1. Interface dự kiến, 12.2. Config đề xuất, 12. Giao diện service và cấu hình, 13.1. Bộ câu hỏi và gold, 13.2. Chỉ số và mẫu số, 13.3. Thiết kế thí nghiệm và phân tích lỗi, 13.4. Mục tiêu demo đề xuất (+29 more)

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

### Community 219 - "Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio"
Cohesion: 0.29
Nodes (6): Dùng hằng ngày, Lưu ý, Người dùng thấy gì khi Studio tắt, Thiết lập một lần, Tìm kiếm ngữ nghĩa bằng BGE-M3 chạy trên Lightning Studio, Đây là gì

### Community 220 - "8. Index và retrieval"
Cohesion: 0.29
Nodes (7): 8.1. Tách hồ sơ demo và thực nghiệm, 8.2. Chunking và embedding text, 8.3. Tokenization tiếng Việt và lexical search, 8.4. Dense + RRF, 8.5. Reranking và chọn bằng chứng, 8.6. Mở rộng dẫn chiếu có giới hạn, 8. Index và retrieval

### Community 221 - "test_lightning_embed.py"
Cohesion: 0.05
Nodes (18): decisions(), main(), load(), main(), plan(), decisions(), main(), copy() (+10 more)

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

### Community 227 - "index_page"
Cohesion: 0.50
Nodes (4): index(), index_page(), static(), _mime()

### Community 235 - "Kiến trúc Lexora"
Cohesion: 0.33
Nodes (6): Các lớp, Kiến trúc Lexora, Luồng nghiên cứu: ĐK1-ĐK4, Luồng sản phẩm: kho tri thức, Nguyên tắc, Phạm vi theo đề cương

### Community 236 - "Hướng dẫn gán nhãn bộ tình huống v1"
Cohesion: 0.33
Nodes (5): Cách gán nhãn, Cách đặt câu hỏi, Hướng dẫn gán nhãn bộ tình huống v1, Nguồn tình huống, Đo gì trên bộ này

### Community 237 - "So sánh model trích xuất kho tri thức (ĐK3/ĐK4)"
Cohesion: 0.33
Nodes (5): Bị loại vì đâu (phân tích tự động), Chèn lỗi có chủ đích (RQ2), Lý do bị loại, Lượt gọi, token và thời gian, So sánh model trích xuất kho tri thức (ĐK3/ĐK4)

### Community 241 - "Lexora: tra cứu pháp luật lao động có kiểm chứng"
Cohesion: 0.33
Nodes (6): Chạy ứng dụng, Cấu trúc, Kiểm thử, Lexora: tra cứu pháp luật lao động có kiểm chứng, Trạng thái (16/11/2026), Tài liệu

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

### Community 262 - "Hướng dẫn duyệt nhãn 24/11/2026"
Cohesion: 0.40
Nodes (4): Hướng dẫn duyệt nhãn 24/11/2026, Kha: gán độc lập, không xem gợi ý, Sau khi duyệt, Vũ: trang duyệt có gợi ý

### Community 264 - "rerank_lightning.sh"
Cohesion: 0.40
Nodes (4): PYTHONPATH, PYTHONUNBUFFERED, rerank_lightning.sh script, TOKENIZERS_PARALLELISM

### Community 274 - "Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11"
Cohesion: 0.50
Nodes (4): Dẫn chiếu và hiệu lực, Hợp đồng dữ liệu v0 — dự thảo cần chốt 03/11, Phiên bản, Quy tắc evidence

### Community 275 - "Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1"
Cohesion: 0.50
Nodes (3): Cách gán nhãn, Hướng dẫn gán nhãn bộ câu hỏi phức tạp v1, Đo gì trên bộ này

### Community 279 - "Gói duyệt nhãn 24/11/2026"
Cohesion: 0.50
Nodes (3): Gói duyệt nhãn 24/11/2026, Kết quả duyệt, Định dạng dữ liệu

### Community 337 - "run-answers.sh"
Cohesion: 0.40
Nodes (5): ANSWERS_OUT, fail(), PYTHONIOENCODING, PYTHONPATH, run-answers.sh script

### Community 338 - "CLAUDE.md"
Cohesion: 0.40
Nodes (3): Commands, graphify, Project

## Knowledge Gaps
- **49 isolated node(s):** `BUNDLE`, `CONFIGS`, `LABELS`, `OUT`, `PYTHONPATH` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2867 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **99 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `digest()` connect `digest` to `extraction_gold.py`, `make_graph`, `pathlib`, `argparse`, `OptionBTests`, `review_chat.py`, `ProviderError`, `re`, `write_jsonl`, `amendment_graph.py`, `MaterializeTests`, `QuestionStore`, `AccountStore`, `write_json`, `ProviderError`, `DenseIndex`, `rules_check.py`, `ProviderTests`, `CorpusStore`, `LocalEmbedder`, `error_injection.py`, `stats.py`, `GoldStore`, `keys_run.py`, `import_review.py`, `kb_run.py`, `legal_chain.py`, `.publish`, `snapshot`, `proposals.py`, `Reranker`, `KbKeys`, `read_jsonl`, `kb_run.py`, `test_lightning_embed.py`, `Packer`, `ImportReviewTests`, `corpus.py`, `run`, `.draft_view`, `KeysRunTests`, `rejection_audit.py`, `relation_run.py`, `WebApiTests`, `SourceLibrary`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `digest()` (e.g. with `.test_import_chosen_articles_from_vbpl_and_files_into_a_base()` and `.test_recheck_a_base_document_on_vbpl_needs_a_reviewer_the_flag_and_a_confirmation()`) actually correct?**
  _`digest()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `BUNDLE`, `CONFIGS`, `LABELS` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `extraction_gold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1006006006006006 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `outline`, `Guides`, `app.py`, `ocr`, `Catalog`, `re`, `write_jsonl`, `QuestionStore`, `AccountStore`, `CorpusStore`, `SourceCheckTests`, `AuditStore`, `digest`, `json_response`, `GoldStore`, `ChatService`, `models_in_use`, `calculators.py`, `OpsStore`, `analyze.py`, `proposals.py`, `glossary.py`, `BoundedCache`, `chat_export.py`, `corpus.py`, `index_page`, `setup.py`, `report`, `kb_compare.py`, `WebApiTests`, `SourceLibrary`, `re`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `create_app()` (e.g. with `Architecture` and `Các bước chuyển đổi đề xuất`) actually correct?**
  _`create_app()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.04690854443967368 - nodes in this community are weakly interconnected._