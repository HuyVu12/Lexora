# Đánh giá nhỏ: soát nội quy với luật (rules-eval-v1, 07/12/2026)

Đây là lần kiểm tra sơ bộ, không phải số liệu của luận văn.
Bộ dữ liệu là 8 bản nội quy giả định, mỗi bản 5 điều khoản (40 điều khoản), do model soạn cùng với đáp án.
Đáp án (phù hợp, có thể trái luật, hoặc "trung tính" khi không có quy định nào để vi phạm) được đối chiếu với nguyên văn Bộ luật Lao động 2019 trong bộ văn bản scope v3, nhưng chưa có người gán nhãn độc lập.
Mỗi lượt chạy thật dùng `claude-opus-5-5`, effort `medium`, ngày hiệu lực 2026-12-07, 8 lượt gọi (mỗi bản một lượt); có hai lượt: v1 (1,8669 USD theo giá niêm yết) và v2 sau khi sửa cách chọn ứng viên (2,6181 USD, ước tính trước khi chạy 2,7395 USD).

## Tóm tắt

| Phiên bản | Đúng | Trái luật bị gọi là phù hợp | Phù hợp bị gọi là trái luật | Trích đúng khoản | Chi phí |
|---|---|---|---|---|---|
| rules-check-v1 | 37/40 | 0 | 0 | 33/33 | 1,87 USD |
| rules-check-v2 | 39/40 | 0 | 0 | 35/35 | 2,62 USD |

v2 trả lời đúng hai điều khoản mà v1 trả lời "chưa rõ" vì thiếu căn cứ (kết hôn nghỉ 03 ngày, báo trước 30 ngày); lần sai còn lại là điều khoản phạt tiền, nơi danh sách ứng viên vẫn thiếu Điều 127.2.
Hai lượt dùng cùng bộ dữ liệu đã dùng để tìm ra lỗi của v1, nên con số của v2 có phần lạc quan.

## Kết quả lượt chạy thật đầu tiên (rules-check-v1)

| Đáp án | Số điều khoản | Đúng | Model trả lời "chưa rõ" |
|---|---|---|---|
| Có thể trái luật | 21 | 18 | 3 |
| Phù hợp | 15 | 15 | 0 |
| Trung tính | 4 | 4 | 4 |
| Tổng | 40 | 37 | 7 |

- Không có điều khoản trái luật nào bị kết luận "phù hợp", và không có điều khoản phù hợp nào bị kết luận "trái luật".
- Cả 33 kết luận có trích dẫn đều trích đúng khoản trong đáp án.
- Ba lần sai đều là "chưa rõ", và cả ba đúng là những lần danh sách ứng viên không chứa quy định cần dùng (bảng dưới): model nói thiếu căn cứ thay vì đoán.
- Với điều khoản trung tính (đồng phục, vệ sinh, hút thuốc, thủ tục xin nghỉ), model luôn trả lời "chưa rõ" kèm lời giải thích; cả hai câu trả lời "phù hợp" hoặc "chưa rõ" đều được tính đúng.

## Danh sách ứng viên có chứa quy định cần dùng không (đo miễn phí, không gọi model)

| Phiên bản | Có đúng đơn vị trong đáp án | Có cùng khoản |
|---|---|---|
| rules-check-v1 (mỗi khoản chỉ đưa một điểm) | 33/36 | 35/36 |
| rules-check-v2 (đưa mọi điểm của khoản đã chọn) | 35/36 | 35/36 |

- v1 bỏ sót Điều 115.1.a ("Kết hôn: nghỉ 03 ngày") và Điều 35.1.b (báo trước 30 ngày cho hợp đồng 12-36 tháng) vì BM25 xếp một điểm khác của cùng khoản lên trước, mà v1 chỉ đưa một điểm mỗi khoản.
- Cách đo theo khoản ban đầu (35/36) che mất lỗi này; bảng trên đo theo đúng đơn vị.
- v2 sửa lỗi đó; prompt dài thêm khoảng 35% (ước tính cho 8 bản từ 2,03 lên 2,74 USD) vì câu dẫn của khoản chỉ in một lần.
- Còn sót Điều 127.2 ("Phạt tiền, cắt lương thay việc xử lý kỷ luật lao động") cho điều khoản "phạt tiền 200.000 đồng": quy định đúng đứng thứ 23 vì con số 200.000 khớp các đoạn có "200%". Tham số không được chỉnh theo bộ đánh giá này.
- Lượt chạy lại bằng v2 (`run-v2/`, `score-run-v2.json`) xác nhận hai trường hợp đầu đã được trả lời đúng, có trích dẫn đúng điểm.

## Đáp án đã sửa sau lượt chạy

Điều khoản d6.2 ("Lao động nữ mang thai từ tháng thứ 07 không bị bố trí làm việc ban đêm, làm thêm giờ, trừ trường hợp người lao động đồng ý") ban đầu được ghi là phù hợp.
Model kết luận có thể trái luật, và đối chiếu nguyên văn cho thấy model đúng: ngoại lệ "được người lao động đồng ý" chỉ có ở điểm b (nuôi con dưới 12 tháng tuổi), không có ở điểm a Điều 137.1.
Đáp án đã sửa (trường `corrected` trong `dataset.json`); nếu giữ đáp án cũ, kết quả là 36/40 với một kết luận "trái luật" sai.

## Hạn chế

- 40 điều khoản là quá ít để ước lượng tỷ lệ cho nội quy thật; các điều khoản viết rõ ràng, mỗi điều chỉ một ý.
- Đáp án do model soạn và chỉ một người (model) đối chiếu; đã có ít nhất một lỗi đáp án (d6.2).
- Chỉ đo Bộ luật Lao động; các văn bản khác trong scope v3 có trong danh sách ứng viên nhưng không có trong đáp án.

## Tệp

- `dataset.json`: nội quy, đáp án và ghi chú sửa đáp án.
- `evaluate.py`: các bước `provisions`, `candidates`, `run --approve-claude`, `score`.
- `run/` (v1) và `run-v2/` (v2): kết quả từng bản, `ledger.jsonl` (usage và chi phí từng lượt gọi), `plan.json` (ước tính trước khi chạy).
- `candidates-v1.json`, `candidates-v2.json`, `score.json` (v1), `score-run-v2.json` (v2).
