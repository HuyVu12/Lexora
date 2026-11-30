"""Write `notes/gold.json` of the 24/11/2026 review pack: Claude's notes for the 47 low-confidence gold sentences.

Usage (workspace root):
    python scripts/review_pack/gold_notes.py

The notes were written on 30/11/2026 from the sentences, the Sonnet drafts in `data/gold.json` and the gold guideline
(`docs/guides/huong-dan-gan-nhan-gold.md`), without reading the other annotator's labels.
They group the sentences under five shared conventions the reviewer settles once; each convention option says how the
page rewrites the group's norms (`ops` below), and some sentences get one-click fixes.
Every value an option or fix would write is checked here to be a verbatim substring of its sentence, so the page never
offers an invalid edit. The page only prefills: the reviewer still confirms each sentence.
The prose version is `experiments/review-pack-2026-11-24/GHI-CHU-GOLD-TIN-CAY-THAP.md`.

Ops (`apply` entries of an option, each over a list of sentence numbers):
    draft            the Sonnet draft as it is
    no_norm          no norm
    modality         the draft with every norm's modality set to `value` and the cue emptied
    conditions_only  a draft without actor and action as it is (keeps an exception); otherwise one norm, modality
                     unknown, the whole sentence as the condition
    norms            the given norms (`norms`: {number: [norm, ...]})
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "experiments" / "review-pack-2026-11-24"
SOURCE_DOC = "GHI-CHU-GOLD-TIN-CAY-THAP.md"

A_NORM = [1, 2, 3, 8, 10, 17]
A_NONE = [4, 5, 6]
B_VERB = [18, 19]
B_NOVERB = [20, 21, 22]
C_FORMULA = [28, 30, 31, 33]
D_ITEMS = [38, 39, 40, 42, 43, 44, 46, 63]
E_ITEMS = list(range(65, 79))


def norm(modality="unknown", cue="", **slots):
    return {"modality": modality, "cue": cue, "slots": slots}


DECISIONS = [
    {
        "id": "A",
        "title": "Câu \"cách ghi\" trong Thông tư 10/2020 Điều 3",
        "question": "Câu hướng dẫn cách ghi nội dung hợp đồng có phải quy phạm?",
        "explain": [
            "Hướng dẫn gold coi là không có quy phạm: tên Điều, định nghĩa, mô tả không có ai phải hay được làm gì, chỉ dẫn chiếu.",
            "HUONG-DAN.md của gói này thêm: câu chỉ hướng dẫn cách ghi \"có thể\" là không có quy phạm.",
            "Bản nháp chia theo động từ: câu có \"lấy theo\", \"ghi\", \"ghi theo\", \"ghi đầy đủ\" thì có quy phạm (Chưa rõ loại); câu chỉ là cụm danh từ liệt kê thông tin (#4-#6) thì không. Ba câu \"theo thỏa thuận...\" (#20-#22) xử lý ở QĐ-B.",
            "Chữ \"được\" ở câu dẫn \"...được quy định như sau:\" là bị động, nên Chưa rõ loại là đúng quy ước.",
        ],
        "items": A_NORM + A_NONE,
        "options": [
            {"value": "draft", "label": "Giữ ranh giới của bản nháp", "detail": "Có động từ hành động thì có quy phạm, Chưa rõ loại; câu chỉ liệt kê thì không.",
             "apply": [{"op": "draft", "items": A_NORM + A_NONE}]},
            {"value": "all_none", "label": "Mọi câu \"cách ghi\" đều không có quy phạm",
             "detail": "Đổi #1, #2, #3, #8, #10, #17 thành Không có quy phạm.",
             "apply": [{"op": "no_norm", "items": A_NORM}, {"op": "draft", "items": A_NONE}]},
        ],
    },
    {
        "id": "B",
        "title": "\"Do hai bên xác định\" và \"theo thỏa thuận của hai bên\"",
        "question": "Hai cách nói cùng ý \"nội dung này do hai bên quyết định\" có xử lý giống nhau?",
        "explain": [
            "Bản nháp đang không nhất quán: #18, #19 (\"... do hai bên xác định\") có quy phạm, Chủ thể \"hai bên\", Hành vi \"xác định\"; #20, #21, #22 (\"...: theo thỏa thuận của hai bên\") không có quy phạm.",
            "Khác biệt ngữ pháp là có thật: #18-#19 có động từ \"xác định\", #20-#22 không có động từ nên không có chữ cho ô Hành vi.",
            "Cách theo ngữ pháp bám đúng câu \"chỉ điền chữ có trong câu\", dễ giải thích ở bước đối soát.",
        ],
        "items": B_VERB + B_NOVERB,
        "options": [
            {"value": "grammar", "label": "Theo ngữ pháp (giữ bản nháp)", "detail": "Có động từ thì có quy phạm, không có động từ thì không.",
             "apply": [{"op": "draft", "items": B_VERB + B_NOVERB}]},
            {"value": "all_norm", "label": "Theo nghĩa: cả năm câu đều có quy phạm",
             "detail": "#20-#22 được điền sẵn Đối tượng là tên mục và Điều kiện là cụm \"theo thỏa thuận...\", Chưa rõ loại; kiểm lại từng câu.",
             "apply": [{"op": "draft", "items": B_VERB}, {"op": "norms", "items": B_NOVERB}],
             "norms": {
                 20: [norm(object="Chế độ nâng bậc, nâng lương",
                           conditions="theo thỏa thuận của hai bên về điều kiện, thời gian, mức lương sau khi nâng bậc, nâng lương hoặc thực hiện theo thỏa ước lao động tập thể, quy định của người sử dụng lao động")],
                 21: [norm(object="Thời giờ làm việc, thời giờ nghỉ ngơi",
                           conditions="theo thỏa thuận của hai bên hoặc thỏa thuận thực hiện theo nội quy lao động, quy định của người sử dụng lao động, thỏa ước lao động tập thể và quy định của pháp luật")],
                 22: [norm(object="những loại phương tiện bảo vệ cá nhân trong lao động",
                           conditions="theo thỏa thuận của hai bên hoặc theo thỏa ước lao động tập thể hoặc theo quy định của người sử dụng lao động và quy định của pháp luật về an toàn, vệ sinh lao động")],
             }},
            {"value": "all_none", "label": "Theo nghĩa: cả năm câu đều không có quy phạm", "detail": "Đổi #18, #19 thành Không có quy phạm.",
             "apply": [{"op": "no_norm", "items": B_VERB}, {"op": "draft", "items": B_NOVERB}]},
        ],
    },
    {
        "id": "C",
        "title": "Chữ \"được\" bị động",
        "question": "\"được\" trong \"tiền lương ... được xác định\", \"được trả\" có phải từ tình thái?",
        "explain": [
            "Bản nháp đang không nhất quán: #28, #30, #31, #33 (\"tiền lương ... được xác định bằng...\") coi \"được\" là bị động, Chưa rõ loại, Từ tình thái trống; #36 (\"Tiền lương ... được trả bằng tiền mặt hoặc...\") coi là từ tình thái, Được phép.",
            "Theo hướng dẫn, \"được\" là Quyền khi chủ thể nhận lợi ích, là Được phép khi chủ thể được làm một việc; cả hai cần một chủ thể là người. Ở cả năm câu chủ ngữ là tiền lương.",
            "Nếu bạn thấy #36 thật sự nêu một lựa chọn (tiền mặt hoặc chuyển khoản), giữ Được phép và ghi chú lý do là nghĩa, không phải chữ \"được\".",
        ],
        "items": C_FORMULA + [36],
        "options": [
            {"value": "passive", "label": "\"được\" bị động không phải từ tình thái", "detail": "#36 thành Chưa rõ loại, Từ tình thái trống; #28-#33 giữ bản nháp.",
             "apply": [{"op": "draft", "items": C_FORMULA}, {"op": "modality", "value": "unknown", "items": [36]}]},
            {"value": "draft", "label": "Giữ bản nháp", "detail": "#36 vẫn là Được phép với từ tình thái \"được\".",
             "apply": [{"op": "draft", "items": C_FORMULA + [36]}]},
        ],
    },
    {
        "id": "D",
        "title": "Câu trình tự không có từ tình thái",
        "question": "Câu trần thuật kiểu \"người sử dụng lao động tiến hành lập biên bản\" là Chưa rõ loại hay Nghĩa vụ?",
        "explain": [
            "Nhóm: Nghị định 145/2020 Điều 70 (#38, #39, #40, #42, #43, #44, #46) và BLLĐ Điều 32 (#63).",
            "Về nghĩa là bắt buộc, nhưng câu không có từ tình thái. Hướng dẫn gold ghi: tính quy phạm đi theo từ tình thái; Chưa rõ loại khi cả câu và câu dẫn đều không cho biết loại.",
            "Chữ \"phải\" ở #40, #42, #44, #46 nằm trong cụm \"các thành phần phải tham dự\" (chỉ người dự họp), không phải từ tình thái của câu; \"được\" ở #42 (\"không thỏa thuận được\") cũng không phải.",
        ],
        "items": D_ITEMS,
        "options": [
            {"value": "draft", "label": "Chưa rõ loại (theo quy ước đã viết, giữ bản nháp)", "detail": "Không cần ghi chú thêm.",
             "apply": [{"op": "draft", "items": D_ITEMS}]},
            {"value": "obligation", "label": "Nghĩa vụ theo nghĩa", "detail": "Lệch khỏi quy ước đã viết; trang ghi chú lý do vào từng câu.",
             "apply": [{"op": "modality", "value": "obligation", "items": D_ITEMS}]},
        ],
    },
    {
        "id": "E",
        "title": "BLLĐ Điều 34: các trường hợp chấm dứt hợp đồng",
        "question": "Mỗi khoản chỉ nêu một trường hợp chấm dứt; có phải quy phạm, và nếu có thì điền thế nào?",
        "explain": [
            "Dòng phía trên các khoản là tên Điều, không phải câu dẫn có quy tắc; hướng dẫn coi tên Điều không phải quy phạm.",
            "Bản nháp: có quy phạm, Chưa rõ loại, nhưng lẫn hai kiểu: #65, #66, #68-#73, #77, #78 chỉ có Điều kiện (cả câu); #67, #74, #75, #76 tách Chủ thể và Hành vi.",
            "Khi chấm, quy phạm khớp gold chỉ khi cùng tính quy phạm, cùng Hành vi và cùng Chủ thể (hoặc cùng trống), nên kiểu điền ảnh hưởng trực tiếp tới điểm. Nên chọn một kiểu cho cả 14 câu.",
            "\"không được\", \"bị cấm\", \"phải\" ở #68, #72 nằm trong mô tả trường hợp, không phải từ tình thái.",
        ],
        "items": E_ITEMS,
        "options": [
            {"value": "conditions_only", "label": "Có quy phạm, mọi câu chỉ có Điều kiện", "detail": "Câu nói về sự kiện làm chấm dứt, không giao việc cho ai; #67, #74, #75, #76 đổi thành cả câu ở ô Điều kiện; câu đã chỉ có Điều kiện giữ nguyên, kể cả ô Ngoại lệ của #65.",
             "apply": [{"op": "conditions_only", "items": E_ITEMS}]},
            {"value": "no_norm", "label": "Không có quy phạm", "detail": "Khoản chỉ liệt kê tình huống, không ai phải hay được làm gì.",
             "apply": [{"op": "no_norm", "items": E_ITEMS}]},
            {"value": "draft", "label": "Giữ bản nháp (lẫn hai kiểu)", "detail": "Câu có chủ ngữ và động từ thì tách, còn lại chỉ Điều kiện.",
             "apply": [{"op": "draft", "items": E_ITEMS}]},
        ],
    },
]

# Per-sentence notes and one-click fixes. A fix either sets slots of one draft norm (`norm`, `set`; an empty value
# clears the slot), sets the modality of every norm (`modality`), or replaces all norms (`norms`).
ITEMS = {
    7: {"text": "\"phải\" nằm trong mệnh đề quan hệ mô tả mục \"Công việc\", không đặt nghĩa vụ mới; bản nháp chọn Không có quy phạm. Câu này khác nhóm QĐ-A vì không có hành động ghi."},
    36: {"text": "Ngoài QĐ-C: bản nháp để cả hai cách trả vào một ô Hành vi, dài hơn quy ước \"động từ chính, kèm cách thức đứng liền sau\". Có thể giữ, hoặc tách hai quy phạm.",
         "fixes": [{"label": "Tách hai quy phạm \"trả bằng tiền mặt\" / \"trả qua tài khoản cá nhân của người lao động\" (Chưa rõ loại)",
                    "norms": [norm(object="Tiền lương của người lao động", action="trả bằng tiền mặt"),
                              norm(object="Tiền lương của người lao động", action="trả qua tài khoản cá nhân của người lao động")]}]},
    38: {"text": "Hành vi \"tiến hành lập biên bản vi phạm\" đang gồm cả đối tượng; quy ước: Hành vi không kèm đối tượng. Quy phạm thứ hai (thông báo) đã tách đúng.",
         "fixes": [{"label": "Hành vi \"tiến hành lập\" + Đối tượng \"biên bản vi phạm\"", "norm": 0, "set": {"action": "tiến hành lập", "object": "biên bản vi phạm"}}]},
    39: {"text": "Hành vi \"thực hiện thu thập\", Đối tượng \"chứng cứ...\" đúng quy ước; Chủ thể lấy từ cụm điều kiện, vẫn là chữ trong câu nên hợp lệ."},
    40: {"text": "\"Ít nhất 05 ngày làm việc trước ngày...\" ở ô Thời hạn khớp định nghĩa (mốc hoặc khoảng thời gian để làm)."},
    43: {"text": "Điều kiện \"theo thời gian, địa điểm đã thông báo...\" là cụm cách thức đứng xa động từ, đúng quy ước."},
    44: {"text": "Hành vi đang là \"vẫn tiến hành họp...\"; \"vẫn\" là phó từ, theo quy ước cụm ngắn nhất có thể bỏ, để giống #43.",
         "fixes": [{"label": "Bỏ \"vẫn\" khỏi Hành vi", "norm": 0, "set": {"action": "tiến hành họp xử lý kỷ luật lao động"}}]},
    46: {"text": "\"Trong thời hiệu xử lý kỷ luật lao động...\" ở ô Thời hạn khớp định nghĩa."},
    49: {"text": "Câu thuộc Điều \"Giải thích từ ngữ\" nhưng vế sau có \"phải\" và đặt yêu cầu thật, nên bản nháp chọn Nghĩa vụ. Hành vi \"có năng lực hành vi dân sự đầy đủ\" đang gồm cả đối tượng. Nếu bạn coi cả câu là định nghĩa, chọn Không có quy phạm và ghi chú.",
         "fixes": [{"label": "Hành vi \"có\" + Đối tượng \"năng lực hành vi dân sự đầy đủ\"", "norm": 0, "set": {"action": "có", "object": "năng lực hành vi dân sự đầy đủ"}}]},
    58: {"text": "Câu giải thích trong Điều \"Giải thích từ ngữ\", khớp quy ước \"định nghĩa, giải thích\"; chỉ đổi nếu bạn đọc nó như một ngoại lệ có hiệu lực pháp lý."},
    63: {"text": "Bên nhận \"người sử dụng lao động\" (sau \"với\") đúng quy ước."},
    82: {"text": "Câu dẫn \"Người sử dụng lao động có quyền ... trong trường hợp sau đây:\"; quy ước viết lấy tính quy phạm theo câu dẫn nên bản nháp chọn Quyền. Nhưng câu này không phải một \"trường hợp\" được chấm dứt mà là câu bổ sung về việc xem xét giao kết lại, về nghĩa gần Nghĩa vụ. Chọn cách nào cũng nên ghi chú: đây là câu dễ bất đồng nhất.",
         "fixes": [{"label": "Đổi sang Chưa rõ loại", "modality": "unknown"}, {"label": "Đổi sang Nghĩa vụ", "modality": "obligation"}]},
    92: {"text": "\"không phải\" là miễn nghĩa vụ, không có trong bảng từ tình thái; giữ phủ định trong Hành vi \"không phải báo trước\" là đúng quy ước. Đừng điền \"phải\" vào ô Từ tình thái (nghĩa sẽ đảo thành Nghĩa vụ). Dòng phía trên là tên Điều, không phải câu dẫn, nên không bắt buộc lấy Quyền theo nó."},
    99: {"text": "Hành vi \"là\" khá yếu, mà Hành vi là một trong ba ô quyết định khớp khi chấm. Ví dụ gần nhất trong hướng dẫn là câu hiệu lực (NĐ 293/2025): Chưa rõ loại, Chủ thể là chủ ngữ, Thời hạn, không có Hành vi. Lựa chọn thứ ba: coi là định nghĩa, Không có quy phạm.",
         "fixes": [{"label": "Làm theo mẫu câu hiệu lực (Chủ thể + Thời hạn, bỏ Hành vi \"là\")",
                    "norms": [norm(actor="Thời hiệu xử lý kỷ luật lao động", deadlines="06 tháng kể từ ngày xảy ra hành vi vi phạm"),
                              norm(actor="thời hiệu xử lý kỷ luật lao động", deadlines="12 tháng",
                                   conditions="trường hợp hành vi vi phạm liên quan trực tiếp đến tài chính, tài sản, tiết lộ bí mật công nghệ, bí mật kinh doanh của người sử dụng lao động")]}]},
}


def build():
    gold = json.loads((PACK_DIR / "data" / "gold.json").read_text(encoding="utf-8"))
    items = gold["items"]
    by_no = {n: it for n, it in enumerate(items, 1)}
    low = {n for n, it in by_no.items() if it.get("confidence") == "thấp"}

    def verbatim(no, norms, where):
        sentence = by_no[no]["sentence"]
        for nm in norms:
            for key, value in list(nm["slots"].items()) + [("cue", nm.get("cue", ""))]:
                if value and value not in sentence:
                    raise ValueError(f"{where} #{no}: {key} {value!r} không phải chuỗi con của câu")

    covered = set()
    decisions = []
    for d in DECISIONS:
        if covered & set(d["items"]):
            raise ValueError(f"QĐ-{d['id']}: câu đã thuộc nhóm khác {sorted(covered & set(d['items']))}")
        covered.update(d["items"])
        options = []
        for o in d["options"]:
            listed = sorted(n for a in o["apply"] for n in a["items"])
            if listed != sorted(d["items"]):
                raise ValueError(f"QĐ-{d['id']} {o['value']}: apply không phủ đúng các câu của nhóm")
            apply = []
            for a in o["apply"]:
                entry = {"op": a["op"], "items": [by_no[n]["id"] for n in a["items"]]}
                if a["op"] == "modality":
                    entry["value"] = a["value"]
                if a["op"] == "norms":
                    entry["norms"] = {}
                    for n in a["items"]:
                        verbatim(n, o["norms"][n], f"QĐ-{d['id']} {o['value']}")
                        entry["norms"][by_no[n]["id"]] = o["norms"][n]
                apply.append(entry)
            options.append({"value": o["value"], "label": o["label"], "detail": o["detail"], "apply": apply})
        decisions.append({"id": d["id"], "title": d["title"], "question": d["question"], "explain": d["explain"],
                          "items": [by_no[n]["id"] for n in d["items"]], "options": options})
    notes = {}
    for no, entry in ITEMS.items():
        covered.add(no)
        it = by_no[no]
        for fix in entry.get("fixes", []):
            if "norms" in fix:
                verbatim(no, fix["norms"], "sửa")
            if "set" in fix:
                draft = it["draft"][fix["norm"]]
                verbatim(no, [{"slots": {**draft["slots"], **fix["set"]}, "cue": draft.get("cue", "")}], "sửa")
        notes[it["id"]] = {k: v for k, v in entry.items()}
    for d in decisions:
        for item_id in d["items"]:
            notes.setdefault(item_id, {})["decision"] = d["id"]
    missing = sorted(low - covered)
    if missing:
        raise ValueError(f"Câu tin cậy thấp chưa có ghi chú: {missing}")
    out = {"task": "gold", "written": "30/11/2026", "by": "Claude Code (claude-opus-5-5), theo yêu cầu của Vũ",
           "basis": "Câu luật, bản nháp trong data/gold.json và hướng dẫn gán gold; không đọc nhãn của người gán kia.",
           "doc": SOURCE_DOC, "decisions": decisions, "items": notes}
    path = PACK_DIR / "notes" / "gold.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path, len(decisions), len(notes)


if __name__ == "__main__":
    print(*build())
