# Ontology của Lexora (`ontology-v1`)

Cập nhật 05/12/2026.
Ontology là bộ khái niệm chung mà mọi phần của Lexora dùng để mô tả văn bản luật: có những loại thứ gì, mỗi loại có thuộc tính gì, chúng liên hệ với nhau ra sao.
Nguồn duy nhất là `src/legal_ai/schemas/ontology.py`; `tests/test_ontology.py` kiểm tra các tập con và khóa nội dung với số phiên bản.

## Ba tầng

| Tầng | Câu hỏi nó trả lời | Vị trí |
|---|---|---|
| Ontology | Có những khái niệm nào và quan hệ gì | `schemas/ontology.py` (thành phần quy phạm, loại quy phạm, từ chỉ dấu, loại thực thể, loại sửa đổi, trạng thái hiệu lực), `glossary.py` (giải thích cho người đọc) |
| Domain | Áp dụng các khái niệm đó thế nào | `extraction/` (tách quy phạm), `validation/` (kiểm chứng bằng chứng), `kb/amendments.py` và `kb/validity.py` (hiệu lực, chính sách bỏ đơn vị hết hiệu lực), `rag/` (chỉ dùng câu đã duyệt) |
| Dữ liệu | Lưu và trao đổi ra sao | `schemas/contract.py` (định dạng JSONL `1.0.0-pilot`), các store SQLite (`kb-store-v1`, `corpus-store-v1`, `questions-store-v1`, tài khoản) |

Tầng domain và tầng dữ liệu chưa tách hẳn: `ReviewStore`, `CorpusStore`, `QuestionStore` vừa giữ luật nghiệp vụ vừa đọc ghi SQLite.
Việc tách để đến khi chuyển sang PostgreSQL, lúc phần truy cập dữ liệu phải viết lại.

## Thành phần quy phạm (slot)

| Slot | Nút trong đồ thị | Cạnh | Quy tắc, người duyệt | Model, bộ gold | Kế thừa từ câu dẫn | Câu hỏi có thể yêu cầu |
|---|---|---|---|---|---|---|
| actor | Entity | HAS_ACTOR | có | có | có | |
| action | Action | HAS_ACTION | có | có | có | |
| object | LegalConcept | HAS_OBJECT | có | có | | |
| beneficiary | Entity | HAS_BENEFICIARY | có | có | | có |
| recipient | Entity | HAS_RECIPIENT | có | có | | |
| counterparty | Entity | HAS_COUNTERPARTY | | | | |
| conditions | Condition | HAS_CONDITION | có | có | | có |
| exceptions | Exception | HAS_EXCEPTION | có | có | | có |
| quantities | Quantity | HAS_QUANTITY | có | có | | có |
| deadlines | Deadline | HAS_DEADLINE | có | có | | có |
| outcome | Outcome | HAS_OUTCOME | có | có | có | có |
| scope | Scope | HAS_SCOPE | có | | | |
| references | ReferenceText | HAS_REFERENCE_TEXT | | | | |

Tên hằng số theo cột: `CLAIM_SLOTS` (cả bảng), `NORM_SLOTS`, `LLM_SLOTS`, `INHERITED_SLOTS`, `QUERY_SLOTS`.

## Loại quy phạm (modality)

| Loại | Hợp đồng dữ liệu | Model, bộ gold | Câu hỏi |
|---|---|---|---|
| obligation (nghĩa vụ) | có | có | có |
| prohibition (cấm) | có | có | có |
| entitlement (quyền) | có | có | có |
| permission (được phép) | có | có | có |
| unknown (chưa rõ) | có | có | |
| definition, procedure | có (dự phòng) | | |
| any (không giới hạn) | | | có |

Từ chỉ dấu được chấp nhận làm bằng chứng nằm ở `MODALITY_CUES`.
Bộ từ mà regex của `norm-rules-v2` nhận ra (`MODAL_CUES` trong `extraction/norms.py`) hẹp hơn và là luật domain, không phải ontology.

## Các chỗ lệch đã rà soát

Các chỗ dưới đây có từ trước `ontology-v1`; bản này chỉ gom về một chỗ, không đổi giá trị nào.

1. `scope` có ở quy tắc và người duyệt nhưng không có ở model và bộ gold.
   Có chủ ý: quy tắc lấy phạm vi từ câu dẫn của khoản cha, không từ chính câu đang xét.
2. `counterparty` và `references` được hợp đồng dữ liệu và đồ thị chấp nhận nhưng chưa bộ trích xuất nào tạo ra.
   Giao diện vẫn có màu cho `counterparty`.
   Đây là chỗ dự phòng, không gây sai.
3. `definition` và `procedure` có trong hợp đồng dữ liệu nhưng chưa bộ trích xuất nào tạo ra.
   Bỏ đi sẽ đổi hợp đồng dữ liệu, nên giữ ở trạng thái dự phòng.
4. Model và bộ gold dùng 5 loại quy phạm, hợp đồng dữ liệu có 7.
   Có chủ ý: mỗi loại model chọn phải khớp một từ chỉ dấu trong câu (`MODALITY_CUES`), hai loại dự phòng chưa có từ chỉ dấu nào.
5. Câu hỏi dùng `any` thay cho `unknown`.
   Có chủ ý: đây là bộ lọc của câu hỏi, khác khái niệm với loại của một quy phạm.
6. Tên tiếng Việt của slot từng được chép ở `evaluation/rejection_audit.py`, `scripts/review_pack/build.py`, `glossary.py` và `frontend/src/lib/i18n/`.
   Từ 05/12/2026 hai tệp Python đầu lấy tên từ `glossary.py`; `frontend/src/lib/i18n/` vẫn giữ bản riêng vì là tầng giao diện song ngữ.
7. Từ 05/12/2026 manifest của `kb-extract` và `run-retrieval`, và báo cáo của `gold-score`, ghi `ontology_version`.

## Việc làm sau khi bộ gold đóng băng (xong 05/12/2026)

- `ontology_version` có trong manifest của `kb-extract`, `run-retrieval` và báo cáo của `gold-score`.
- `research/gold.py`, `evaluation/extraction_gold.py`, `evaluation/rejection_audit.py` và `scripts/review_pack/build.py` import thẳng từ `schemas/ontology.py`.
- Tên tiếng Việt của slot lấy từ `glossary.py` (mục 6).
- Hướng dẫn gán nhãn gold ghi rằng bộ gold được gán theo `LLM_SLOTS` và `LLM_MODALITIES` của `ontology-v1`.

## Khi đổi ontology

Thêm, bỏ hoặc đổi thứ tự một khái niệm là một phiên bản mới: đổi `VERSION`, cập nhật mã khóa trong `tests/test_ontology.py`, và ghi lý do vào `docs/decisions.md`.
Thứ tự trong các tuple đi vào JSON schema, prompt và output của các lần chạy, nên đổi thứ tự cũng làm kết quả cũ không còn so sánh trực tiếp được.
