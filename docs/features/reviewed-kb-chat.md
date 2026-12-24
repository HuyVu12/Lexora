# Nguồn local đã ghim và chat theo revision được duyệt

Ngày 06/11/2026. Đã có UI local nhiều kho, offline regression tests và E2E trên browser thật. Không coi các kết quả là pháp luật đã xác minh.
Thiết kế vòng đời kho (tạo mới, gộp, chỉnh sửa, hỏi nhiều kho): [F-KB-02](knowledge-base-workflow.md).

## Phạm vi thực thi

- `legal_ai.ingestion.source_library.SourceLibrary`: đọc catalog `source-library-v1`, chặn path vượt thư mục catalog, kiểm tra bytes SHA-256 trước khi tạo draft. Không truy cập mạng khi người dùng chọn nguồn.
- `legal_ai.kb.import_review.ReviewStore` (`kb-store-v1`): nhiều kho, mỗi kho một chuỗi revision bất biến. Draft nhắm tới kho mới hoặc ghim revision hiện tại của một kho; quyết định review được lưu dần (`review_decisions`), có duyệt cả Điều và chỉnh sửa claim bằng câu trích nguồn (lớp `curated`, bản máy giữ nguyên). Duyệt mọi claim trước khi publish; draft stale nhận `Conflict` (HTTP 409). Nối đề cập thực thể bằng cạnh `REVIEWED_ENTITY_LINK` trong phạm vi một kho; không canonicalize toàn bộ entity. Store `import-review-v1` cũ được chuyển thành "Kho mặc định" mà không sửa revision.
- `legal_ai.rag.review_chat.ChatService`: session ghim revision của 1 đến 5 kho (`bindings`); chỉ lấy claim có `human_review.decision=approved`. Cùng một câu trích ở nhiều kho chỉ hiện một lần, ghi danh sách kho chứa. Chế độ LLM bị chặn nếu session có kho riêng tư. Lấy evidence của claim, không mở rộng thành toàn bộ source unit có thể chứa câu chưa được duyệt/bị loại. Quote/offset/hash được kiểm tra trước retrieval.
- Tra cứu local dùng BM25 trên các đoạn được phép, hỗ trợ không dấu, qua [cổng căn cứ](#cổng-căn-cứ), trả `sources_found` cùng nguyên văn. Đây là tra cứu nguồn, không phải sinh câu trả lời.
- Tìm kết hợp tùy chọn (`legal_ai.rag.dense`): khi chạy với `--embedding-model` và người dùng bật "Tìm thêm theo ý nghĩa", đoạn đã duyệt và câu hỏi được nhúng qua 9Router, xếp hạng RRF cùng BM25. Chỉ áp dụng khi mọi kho là công khai; lỗi embedding quay về BM25. Vector được cache trong SQLite theo model và SHA-256 của đoạn.
- Provider tùy chọn: `legal_ai.providers.router.RouterProvider` (chat) và `RouterEmbeddings`; mỗi instance một model đã duyệt và ngân sách gọi riêng, không fallback/retry, không redirect, `stream=false`, timeout 25 giây (tách quy phạm mặc định 90 giây), output có giới hạn. Endpoint/key chỉ đọc `9ROUTER_URL`/`9ROUTER_KEY` trong `.env` của Lexora; chỉ chấp nhận HTTPS hoặc loopback.
- LLM trả JSON statements với citation IDs. Gate từ chối schema sai hoặc citation ngoài bundle; không chứng minh legal entailment. Câu trả lời vẫn cần người đọc đối chiếu evidence.

## Cổng căn cứ

Ngày 22/11/2026. Cổng này chỉ dùng cho chat (`legal_ai.rag.review_chat`); pipeline ĐK1–ĐK4 (`indexing/`, `evaluation/`, `retrieval/bm25.py`) không đổi.
Một đoạn đã duyệt chỉ được dùng làm căn cứ khi chung với câu hỏi ít nhất hai từ nội dung (đã bỏ stopword) và tự nó đạt một trong ba điều kiện:

- giữ ít nhất 50% khối lượng IDF của câu hỏi (`GATE_SHARE`); từ không có trong đoạn đã duyệt nào có IDF cao nhất, nên "bitcoin" hay "xăng" không bị các từ phổ biến như "hợp", "pháp", "giá" lấn át;
- chứa ít nhất hai từ hai âm tiết của câu hỏi, tức hai cặp từ nội dung liền nhau như "thử việc", "kỷ luật" (`GATE_PHRASES`);
- câu hỏi dài: khớp ít nhất 5 từ nội dung và giữ ít nhất 20% khối lượng IDF (`GATE_LONG_WORDS`, `GATE_LONG_SHARE`).

So khớp phân biệt dấu với từ có dấu: "vé" không khớp "về", "đá" không khớp "đa"; vị trí dấu thanh không quan trọng ("hoà" = "hòa").
Từ gõ không dấu vẫn so khớp sau khi bỏ dấu, nên câu hỏi không dấu vẫn tìm được.
Tìm kết hợp (RRF) dùng cùng cổng cho nhánh từ khóa; nhánh ngữ nghĩa giữ ngưỡng riêng (độ tương đồng ít nhất 0,72), rồi cả hai qua biên tương đối như trước.
Gợi ý câu hỏi ở màn hình trống dùng cùng cổng nhưng đòi đoạn tốt nhất giữ ít nhất 60% khối lượng IDF.

Ngưỡng được chọn bằng kiểm tra offline trên kho "Kho mẫu thử hỏi đáp" (577 quy phạm, 5 văn bản), với 25 câu trong phạm vi và 20 câu ngoài phạm vi viết tay (có câu không dấu), cùng 152 câu của "Bộ câu hỏi thực nghiệm v1" có nhãn `answer`/`refuse` của một người gán nhãn.
Lưới thử: ngưỡng tỷ lệ 0,4 đến 0,6, số cặp từ 1 đến 3, câu dài 5 đến 7 từ với tỷ lệ 0,1 đến 0,2.
Điều kiện chọn: mọi câu viết tay trong phạm vi vẫn có căn cứ, các câu ngoài phạm vi điển hình (bitcoin, giá xăng, vé máy bay) bị từ chối, Hit@3 trên bộ có nhãn không giảm; chọn bộ ngưỡng tròn số, không lấy điểm tốt nhất của lưới.

| Bộ câu hỏi | Chỉ số | Trước | Sau |
|---|---|---|---|
| Viết tay, trong phạm vi (25) | có căn cứ | 25/25 | 25/25 |
| Viết tay, ngoài phạm vi (20) | từ chối | 1/20 | 13/20 |
| Bộ có nhãn, `answer` (128) | có căn cứ | 128/128 | 126/128 |
| Bộ có nhãn, `answer` (128) | Hit@3 đúng đơn vị gán nhãn | 90/128 | 90/128 |
| Bộ có nhãn, `refuse` (24) | từ chối | 0/24 | 1/24 |
| Bộ có nhãn (152) | đồng thuận answer/refuse | 84,2% | 83,6% |

Giới hạn còn lại: câu `refuse` của bộ có nhãn phần lớn nằm trong lĩnh vực lao động nhưng corpus thiếu quy định cụ thể (bảo hiểm xã hội, thai sản, công đoàn); so khớp từ không phân biệt được, cần model hoặc nhãn phạm vi.
Bảy câu ngoài phạm vi viết tay vẫn qua cổng vì dùng đúng từ có trong luật ("thuế thu nhập cá nhân", "lãi suất ngân hàng", "Hà Nội", "điện tử", "thủ tục đăng ký").
Hai câu `answer` bị mất: "Em sắp cưới, em được nghỉ mấy ngày…" (luật dùng "kết hôn") và "Phiếu lương… phải có những thông tin gì?" (trước đó cũng không trúng đơn vị đúng).
Số liệu là kiểm tra kỹ thuật trên nhãn của một người, không phải kết quả nghiên cứu.

### Cách hỏi đời thường (24/12/2026)

Cổng từng từ chối những câu như "Thử việc được bao lâu?" vì đòi luật phải có từ "lâu".
Nay các cụm chỉ để hỏi giá trị hoặc gọi tên hai bên ("bao lâu", "mấy", "phần trăm", "khi nào", "công ty", "nhân viên") không còn bị tính là thiếu căn cứ (`ASKING`).
Chín cặp từ đời thường và từ trong luật được coi là tương đương, ví dụ "tối thiểu" và "ít nhất", "tăng ca" và "làm thêm giờ" (`EVERYDAY`).

Đo trên cùng kho 577 quy phạm, với 152 câu tra cứu đã khóa của báo cáo và các câu viết tay mới:

| Bộ câu hỏi | Chỉ số | Trước | Sau |
|---|---|---|---|
| Tra cứu, `answer` (131) | có căn cứ | 129/131 | 130/131 |
| Tra cứu, `answer` (131) | Hit@3 đúng đơn vị | 93/131 | 104/131 |
| Tra cứu, `refuse` (21) | từ chối | 1/21 | 2/21 |
| Viết tay, đời thường (16) | có căn cứ | 9/16 | 16/16 |
| Viết tay, ngoài phạm vi (15) | từ chối | 13/15 | 10/15 |

Đổi lại, trên kho lớn cổng để lọt thêm ba câu ngoài phạm vi ("Ly hôn thì chia tài sản ra sao?", "Mua nhà trả góp lãi suất mấy phần trăm?", "Phí gửi xe tối đa là bao nhiêu?").
Có căn cứ không có nghĩa là đoạn đầu tiên đã trả lời đúng câu hỏi; người dùng vẫn phải đọc đoạn trích.
Các câu này cũng được dùng để chọn cách sửa, nên đây là kiểm tra kỹ thuật, không phải kết quả độc lập.

## Chạy

Lõi Python 3.11+ chỉ dùng thư viện chuẩn; lớp web cần virtualenv `.venv` có extra `web` và bản build `frontend/build` (xem [hướng dẫn chạy](../../apps/demo/README.md)). Chạy từ workspace root:

```powershell
.venv\Scripts\python -m legal_ai.web --store data/kb/demo-new.sqlite --seed data/kb/entity-relation-review/graph.json --port 8766
```

Seed là artifact local cần phục hồi từ nguồn pilot khi clone mới; với store mới, seed tạo "Kho mặc định". Bỏ `--seed` để bắt đầu không có kho nào; kho được tạo khi công bố bản nháp đầu tiên. Server chỉ bind `127.0.0.1`; lưu SQLite local, có đăng nhập ba vai trò, token cho POST và kiểm tra Host/Origin.

Nếu có catalog local đã chuẩn bị, thêm:

```powershell
.venv\Scripts\python -m legal_ai.web --store data/kb/demo-sources-new.sqlite --seed data/kb/entity-relation-review/graph.json --source-catalog .my_docs/sources-online/catalog.json --port 8766
```

Chế độ provider chỉ chạy sau phê duyệt người dùng về endpoint/model/dữ liệu/phạm vi gọi. Không coi quyền mạng là phê duyệt. Lệnh opt-in cụ thể:

```powershell
.venv\Scripts\python -m legal_ai.web --store data/kb/demo-sources-new.sqlite --source-catalog .my_docs/sources-online/catalog.json --router-model ollama/beam --approve-router --router-max-calls 3 --port 8766
```

Flag `--approve-router` là opt-in kỹ thuật, không khẳng định model miễn phí. UI yêu cầu xác nhận dữ liệu công khai và duyệt gửi từng lượt. Không dùng lịch sử session khác hoặc nguyên draft làm prompt. Không gửi tên reviewer hoặc key. Lỗi dịch vụ/quota/schema có status riêng, không phải kết luận pháp lý.

## API loopback

- `GET /api/state`: danh sách kho, bản nháp, session.
- `GET /api/kb?id=...`: chi tiết kho, tài liệu, lịch sử revision.
- `GET /api/sources`: catalog nguồn đã có local.
- `POST /api/prepare`: `{title, text, synthetic, target, extraction}`; `POST /api/prepare-source`: `{source_id, target, extraction}`. `extraction` là `rules` (mặc định) hoặc `llm` (chỉ kho công khai, server phải chạy với `--extract-model`). `target` là `{mode: "new", name, description, data_class}` hoặc `{mode: "merge", kb_id}`. Trả draft view, không tự publish.
- `GET /api/draft?id=...`: draft view gồm Điều/đơn vị nguồn, claim, thực thể, tiến độ và diff với kho đích.
- `POST /api/draft/review`: `{draft_id, item_id, decision, payload}`; `decision` là `approve`, `reject`, `clear`, `edit`, `approve_article`, `link`, `no_link`, `add_claim` (`payload {unit_version_id, start, end}`), `remove_claim` (chỉ claim thêm thủ công), `no_norm` (câu chưa có quy phạm, `item_id = gap:...`), `no_norm_article`.
- `POST /api/draft/extract`: `{draft_id}` chạy lại tách bằng AI khi bản nháp chưa có quyết định.
- `POST /api/draft/discard`: `{draft_id}`.
- `POST /api/publish`: `{draft_id, reviewer, reason}` → `{revision, kb_id, summary}`; `409 base_changed` nếu kho đã có revision mới.
- `POST /api/chat/start`: `{kb_ids}` → session; từ chối kho chưa có claim được human review.
- `POST /api/chat/ask`: `{session_id, question, mode, allow_public_transfer, semantic}`; mode `extractive` mặc định, `llm` opt-in; `semantic: true` bật tìm kết hợp. Phản hồi có `retrieval: {mode: hybrid|lexical, reason}`.
- `GET /api/chat/session?id=...`: lịch sử, bindings, `title` (tên người dùng đặt, mặc định là câu hỏi đầu tiên rút gọn) và `updated_at`.
- `POST /api/chat/rename`: `{session_id, title}`; tên rỗng trả về tên mặc định. Chỉ chủ cuộc trò chuyện; lượt hỏi đã lưu không bị sửa.
- `POST /api/chat/hide`: `{session_id}`; ẩn khỏi danh sách của chủ (bảng `chat_session_meta.hidden_at`), không xóa bản ghi để giữ dữ liệu kiểm tra và thống kê. Cuộc đã ẩn trả 404 ở mọi route chat.
- `GET /api/chat/source?session_id=...&turn=...&citation=...`: câu trích trong nguyên văn đơn vị của revision đã ghim, đường dẫn Chương/Điều/Khoản và các kho chứa; chỉ phần `text[start:end]` là evidence đã duyệt.
- `GET /api/chat/suggestions?kb=...`: tối đa 4 câu hỏi gợi ý cho các kho đã chọn, tạo offline (câu hỏi thường gặp có đoạn đã duyệt khớp, rồi tiêu đề Điều có nhiều quy phạm nhất), không gọi model.

Tài khoản cục bộ với ba vai trò (`legal_ai.auth`), không phải SSO. Kho công bố revision mới thì session hiện có vẫn dùng revision cũ; tạo session mới để dùng revision mới. Từng câu hỏi cần đủ ngữ cảnh, chưa rewrite follow-up bằng model.

## Kiểm tra

```powershell
.venv\Scripts\python -m unittest discover -s tests -q
node scripts/check_app_browser.cjs http://127.0.0.1:8790 data/interim/app-check
```

Script thứ hai điều khiển Chrome hoặc Edge headless qua DevTools protocol, chạy kịch bản đăng nhập, tạo kho, duyệt, công bố, hỏi đáp và sơ đồ bằng dữ liệu minh họa; chụp màn hình từng bước và thất bại nếu console có lỗi. Cần `legal_ai.web` chạy trên store mới có ba tài khoản ghi trong đầu script; không gọi model.

Regression tests kiểm tra publication gate, rejected-sentence exclusion, revision isolation qua publish/restart, phạm vi kho, tên kho trùng, draft stale (409), lưu quyết định dần, duyệt cả Điều, chỉnh sửa claim với câu trích không hợp lệ, migration store/session cũ, khử trùng citation đa kho, chặn LLM với kho riêng tư, evidence tampering, no-accent retrieval, consent/provider errors, citation ngoài bundle, source checksum/path và transport call budget. Chưa có gold độc lập hoặc benchmark retrieval/answer. Bộ ĐK1–ĐK4 chưa được hoàn tất bởi thay đổi này.
