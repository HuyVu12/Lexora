"""A conversation as a Word document (`chat-export-v1`), for HR and legal staff to file or forward.

The document holds what the chat showed and nothing more: each question, the service's note, any model statements
with the numbers of the passages they cite, and every cited passage verbatim with its base, revision, unit ID and
source link. It repeats the stance of the app: approved passages, legal validity not verified, not legal advice.
Needs python-docx (web extra); the web layer imports this module only when an export is asked for.
"""

from io import BytesIO

from docx import Document
from docx.shared import Pt, RGBColor

from legal_ai.common.clock import vietnam_now

VERSION = "chat-export-v1"
DISCLAIMER = ("Các trích đoạn dưới đây đã được người duyệt phê duyệt trong kho tri thức Lexora, nhưng hiệu lực pháp luật "
              "chưa được xác minh. Tài liệu này không phải ý kiến tư vấn pháp lý; hãy đối chiếu văn bản gốc trước khi sử dụng.")
MUTED = RGBColor(0x5F, 0x5F, 0x5F)


def _muted(paragraph, text, italic=False):
    run = paragraph.add_run(text)
    run.font.color.rgb = MUTED
    run.font.size = Pt(9.5)
    run.italic = italic
    return run


def docx_bytes(session, exported_at):
    """`session` is `ChatService.session(...)`; `exported_at` a display string. Returns the .docx bytes."""
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(12)
    doc.add_heading(session.get("title") or "Cuộc trò chuyện Lexora", level=1)
    meta = doc.add_paragraph()
    _muted(meta, f"Xuất từ Lexora lúc {exported_at} · {VERSION}")
    for binding in session["bindings"]:
        _muted(doc.add_paragraph(style="List Bullet"), f"Kho “{binding.get('kb_name') or binding['kb_id']}”, phiên bản {binding['revision_id'][:12]}")
    _muted(doc.add_paragraph(), DISCLAIMER, italic=True)

    for number, turn in enumerate(session["turns"], 1):
        doc.add_heading(f"Câu hỏi {number}: {turn['question']}", level=2)
        if turn.get("created_at"):
            _muted(doc.add_paragraph(), f"{vietnam_now(turn['created_at']):%H:%M %d/%m/%Y}")
        if turn.get("note"):
            _muted(doc.add_paragraph(), turn["note"], italic=True)
        index = {c["id"]: i for i, c in enumerate(turn.get("citations") or [], 1)}
        if turn.get("statements"):
            doc.add_paragraph().add_run("Trả lời (do model tạo, đã kiểm tra trích dẫn thuộc các nguồn bên dưới)").bold = True
            for statement in turn["statements"]:
                marks = ", ".join(str(index[c]) for c in statement["citation_ids"] if c in index)
                doc.add_paragraph(statement["text"] + (f" [{marks}]" if marks else ""))
        if turn.get("citations"):
            doc.add_paragraph().add_run("Nguồn đã duyệt").bold = True
        for citation in turn.get("citations") or []:
            head = doc.add_paragraph()
            head.add_run(f"[{index[citation['id']]}] {citation.get('title') or citation['evidence']['unit_id']}").bold = True
            quote = doc.add_paragraph(f"“{citation['evidence']['quote']}”")
            quote.paragraph_format.left_indent = Pt(18)
            kbs = "; ".join(f"{s.get('kb_name')} ({(s.get('revision') or '')[:12]})" for s in citation.get("sources", []))
            flags = [text for flag, text in (("needs_recheck", "cần duyệt lại: câu chữ khác bản mới trên vbpl.vn"), ("edited", "trích dẫn do người duyệt chỉnh"), ("synthetic", "dữ liệu giả định")) if citation.get(flag)]
            line = doc.add_paragraph()
            line.paragraph_format.left_indent = Pt(18)
            _muted(line, " · ".join([f"Mã đơn vị {citation['evidence']['unit_id']}", f"Kho {kbs}", *flags]))
            if citation.get("source_url", "").startswith("https://"):
                _muted(line, " · " + citation["source_url"])
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
