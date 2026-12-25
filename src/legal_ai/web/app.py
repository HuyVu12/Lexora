"""FastAPI web layer over the standard-library core (ReviewStore, ChatService, SourceLibrary, AccountStore).

Business logic stays in the core; this layer adds accounts and roles and keeps the loopback gates
of the legacy server: a per-process POST token, Host and Origin checks, a bounded request size,
no request logging, strict security headers, {"error": ...} bodies and 409 with code
"base_changed". Sessions are HttpOnly, SameSite=Strict cookies.

Roles: `reader` asks questions over published knowledge bases; `reviewer` also imports, reviews and
publishes; `admin` also manages accounts; `dev` asks like a reader and monitors the system. The monitoring
pages (`/api/dev/*`) are open to `admin` and `dev`; only `dev` changes model-call limits, switches and report
notes. Chat sessions are private to the account that started them.
"""

import base64
import binascii
import contextvars
from datetime import date, datetime, timezone
import os
import platform
import time
from pathlib import Path
import json
import secrets
import threading
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from legal_ai import calculators, contract_check, rules_check
from legal_ai.auth import SESSION_HOURS, AccountStore, AuthError
from legal_ai.common.cache import BoundedCache
from legal_ai.common.clock import vietnam_now, vietnam_today
from legal_ai.common.io import canonical
from legal_ai.glossary import bilingual, embed_terms
from legal_ai.guides import Guides
from legal_ai.ingestion.catalog import Catalog
from legal_ai.ingestion.excerpt import excerpt as cut_excerpt, outline as article_outline
from legal_ai.ingestion.files import MAX_FILE_BYTES, extract_text
from legal_ai.ingestion.source_library import SourceLibrary
from legal_ai.ingestion.vbpl_api import document_text, fetch_document, load_snapshot, unwrap
from legal_ai.kb.import_review import MAX_BYTES, Conflict
from legal_ai.kb.source_check import vbpl_reference
from legal_ai.ops import report as results_report
from legal_ai.ops.monitor import FEATURES, MeteredProvider, OpsStore, actor as call_actor
from legal_ai.rag.review_chat import ChatService
from legal_ai.research.corpus import CorpusStore
from legal_ai.research import proposals as question_proposals
from legal_ai.research.audit import AuditStore
from legal_ai.research.gold import GoldStore
from legal_ai.research.questions import QuestionStore
from legal_ai.providers.claude_code import ProviderError
from legal_ai.web.setup import run_extraction

PACKAGE = Path(__file__).resolve().parents[1]
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; "
       "img-src 'self' data:; font-src 'self'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'")
TOKEN_PLACEHOLDER = "__CSRF_TOKEN__"
COOKIE = "lexora_session"
NO_EXTRACTOR = "Chưa bật model tách quy phạm cho phiên chạy này"
REVIEW_ROLES = ("admin", "reviewer")
MONITOR_ROLES = ("admin", "dev")
NO_VBPL = "Chưa bật lấy văn bản từ vbpl.vn cho phiên chạy này (khởi động lại với --allow-vbpl)"
NO_CATALOG = "Chưa có danh mục văn bản (khởi động với --catalog)"
# A base64 upload of the largest accepted file, plus the JSON around it.
UPLOAD_PATH, UPLOAD_LIMIT = "/api/corpus/file", MAX_FILE_BYTES * 4 // 3 + 100_000
# Question packs carry a corpus version; they get the same large limit as file uploads.
LARGE_PATHS = {UPLOAD_PATH, "/api/prepare-file", "/api/question-sets/import-pack", "/api/question-set/import-labels",
               "/api/gold/import-pack", "/api/gold/import-labels"}
GRAPH_CACHE_SIZE = 4  # Serialized graphs of published revisions, ~6 MB each on the VM store.
NO_PROPOSER = "Chưa bật đề xuất bằng model cho phiên chạy này (khởi động với --proposal-model và --approve-claude)"


class Denied(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


Money = Annotated[int, Field(ge=0, le=10 ** 12)]  # whole đồng
Months = Annotated[int, Field(ge=0, le=1200)]


class SeveranceBody(Body):
    kind: Literal["severance", "job_loss"]
    months_worked: Months
    months_insured: Months
    months_paid: Months
    salary: Money


class OvertimeBody(Body):
    hourly_wage: Money
    day_type: Literal["weekday", "weekly_off", "holiday"]
    day_hours: float = Field(ge=0, le=24)
    night_hours: float = Field(ge=0, le=24)


class LeaveBody(Body):
    category: Literal["normal", "heavy", "very_heavy"]
    years_of_service: int = Field(ge=0, le=100)
    months_this_year: int = Field(ge=1, le=12)


class ProbationBody(Body):
    salary: Money
    offered: Money | None = None


class ContractBody(Body):
    text: str | None = None
    filename: str | None = Field(default=None, max_length=200)
    content_base64: str | None = None


class RulesBody(ContractBody):
    confirm: bool = False


class LoginBody(Body):
    username: str
    password: str


class OcrNote(Body):
    engine: Annotated[str, Field(min_length=1, max_length=80)]
    pages: Annotated[int, Field(ge=1, le=500)]
    mean_confidence: Annotated[float, Field(ge=0, le=100)]
    min_confidence: Annotated[float, Field(ge=0, le=100)]


class PrepareBody(Body):
    title: str
    text: str
    synthetic: bool = False
    target: dict | None = None
    extraction: Literal["rules", "llm"] = "rules"
    ocr: OcrNote | None = None  # the text was read by OCR and proofread on the import page


class PrepareSourceBody(Body):
    source_id: str
    target: dict | None = None
    extraction: Literal["rules", "llm"] = "rules"


class DraftBody(Body):
    draft_id: str


class ReviewBody(Body):
    draft_id: str
    item_id: str | None = None
    decision: str
    payload: dict | None = None


class PublishBody(Body):
    draft_id: str
    reason: str


class ChatStartBody(Body):
    kb_ids: list[str]


class ChatAskBody(Body):
    session_id: str
    question: str
    mode: Literal["extractive", "llm"] = "extractive"
    allow_public_transfer: bool = False
    semantic: bool = False


class ChatRenameBody(Body):
    session_id: str
    title: str


class ChatHideBody(Body):
    session_id: str


class AccountCreateBody(Body):
    username: str
    display_name: str
    role: Literal["admin", "reviewer", "reader", "dev"]
    password: str


class AccountUpdateBody(Body):
    id: int
    display_name: str | None = None
    role: Literal["admin", "reviewer", "reader", "dev"] | None = None
    active: bool | None = None
    password: str | None = None


class ImportVbplBody(Body):
    reference: str
    confirm: bool = False


class RecheckBody(Body):
    kb_id: str
    document_id: str
    confirm: bool = False


class PrepareVbplBody(Body):
    vbpl_id: str
    source_sha256: str
    article_ids: list[str]
    target: dict | None = None
    extraction: Literal["rules", "llm"] = "rules"


class OcrBody(Body):
    filename: str
    content_base64: str


class PrepareFileBody(Body):
    filename: str
    content_base64: str
    title: str
    synthetic: bool = False
    target: dict | None = None
    extraction: Literal["rules", "llm"] = "rules"


class CorpusCreateBody(Body):
    name: str
    description: str = ""


class CorpusVbplBody(Body):
    corpus_id: str
    reference: str
    document_id: str | None = None
    article_ids: list[str] | None = Field(default=None, max_length=400)
    confirm: bool = False


class CorpusFileBody(Body):
    corpus_id: str
    filename: str
    content_base64: str
    title: str | None = None
    document_id: str | None = None


class CorpusDocumentBody(Body):
    corpus_id: str
    document_row: str


class CorpusFreezeBody(Body):
    corpus_id: str
    note: str = ""


class QuestionSetCreateBody(Body):
    name: str
    corpus_version_id: str
    guideline: str = ""


class QuestionSetBody(Body):
    set_id: str


class QuestionModeBody(Body):
    set_id: str
    show_proposals: bool


class QuestionAddBody(Body):
    set_id: str
    text: str
    family_id: str | None = None


class QuestionRefBody(Body):
    set_id: str
    question_id: str


class QuestionLabelBody(Body):
    set_id: str
    question_id: str
    fields: dict
    note: str = ""


class QuestionProposeBody(Body):
    set_id: str
    question_id: str
    confirm: bool = False


class QuestionDraftBody(Body):
    set_id: str
    unit_ids: list[str]
    count: int = 4
    confirm: bool = False


class QuestionAcceptBody(Body):
    set_id: str
    draft_id: str
    index: int
    texts: list[str]


class PackBody(Body):
    pack: dict


class LabelsBody(Body):
    labels: dict


class GoldCreateBody(Body):
    name: str
    corpus_version_id: str
    sample: int | None = None
    articles: list[str] | None = Field(default=None, max_length=120)


class GoldSaveBody(Body):
    set_id: str
    key: str
    norms: list[dict] = Field(max_length=8)


class GoldSampleBody(Body):
    set_id: str
    share: str | float = "0.3"
    seed: str = Field(default="lexora-gold-agreement-v1", max_length=80)


class GoldSetBody(Body):
    set_id: str


class ControlBody(Body):
    feature: Literal["chat", "extraction", "proposal", "embedding", "rules"]
    enabled: bool
    daily_limit: int | None = None


class NotesBody(Body):
    notes: dict


class AuditLabelBody(Body):
    set_id: str
    item_id: str
    label: str
    note: str = ""


class AuditAcceptBody(Body):
    set_id: str
    other: str


class FreezeQuestionsBody(Body):
    set_id: str
    other: str
    held_out: float = 0.3


def error(message, status, **extra):
    return JSONResponse({"error": message, **extra}, status_code=status)


def json_bytes(value):
    """The bytes FastAPI's JSONResponse would send for a JSON-native value, for bodies worth caching."""
    return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=None, separators=(",", ":")).encode("utf-8")


def json_response(value):
    """The same response as returning `value`, without FastAPI's generic encoder pass over every nested value:
    for large bodies built only of JSON types (a draft review view is 1-2 MB), that pass costs more than the dump."""
    return Response(json_bytes(value), media_type="application/json")


def create_app(store, port, *, provider=None, source_catalog=None, extractor=None, embedder=None, token=None, frontend_dir=None,
               catalog_path=None, vbpl_dir=None, proposer=None, experiments_dir="experiments/runs", public_hosts=(), guides_dir="docs/guides",
               statutes=None, rules=None):
    """Build the app for one loopback port and one workspace store; `frontend_dir` is the SvelteKit static build.

    `catalog_path` enables the offline document catalog. `vbpl_dir` (only with --allow-vbpl) lets reviewers fetch
    one vbpl.vn document per confirmed request into that snapshot directory. `proposer` (only with --approve-claude)
    is the structured model provider for question proposals and drafts; each call needs a confirmation. `rules` (also
    only with --approve-claude) checks house rules against `statutes`, capped and confirmed per run."""
    token = token or secrets.token_urlsafe(32)
    # Loopback by default. `public_hosts` are exact names served over HTTPS by a reverse proxy (e.g. Caddy): they are
    # accepted as Host, POSTs must come from https://<name>, and session cookies are sent over HTTPS only.
    public = {name.strip().lower() for name in public_hosts if name and name.strip()}
    if any(not all(c.isalnum() or c in ".-" for c in name) for name in public):
        raise ValueError("public host names are bare DNS names, without scheme, port or path")
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"} | public
    accounts = AccountStore(store.path)
    ops = OpsStore(store.path)
    started_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # Every model call of the app goes through the dev controls and the call log.
    meter = lambda inner, feature: MeteredProvider(inner, ops, feature) if inner is not None else None
    provider, extractor, embedder, proposer, rules = (meter(provider, "chat"), meter(extractor, "extraction"),
                                                      meter(embedder, "embedding"), meter(proposer, "proposal"), meter(rules, "rules"))
    chat = ChatService(store, provider, embedder)
    library = SourceLibrary(source_catalog)
    corpora = CorpusStore(store.path)
    catalog = Catalog(catalog_path) if catalog_path else None
    questions = QuestionStore(store.path, corpora)
    golds = GoldStore(store.path, corpora)
    guides = Guides(guides_dir)
    audits = AuditStore(store.path)
    store.interrupt_extractions()
    frontend = Path(frontend_dir).resolve() if frontend_dir else None
    graph_bodies = BoundedCache(GRAPH_CACHE_SIZE)
    app = FastAPI(title="Lexora", docs_url=None, redoc_url=None, openapi_url="/api/openapi.json")
    app.state.token, app.state.accounts = token, accounts

    def options(body):
        if body.extraction == "llm" and extractor is None:
            raise ValueError(NO_EXTRACTOR)
        return {"extraction": body.extraction, "extraction_model": extractor.model if body.extraction == "llm" else None}

    def launch(draft):
        if draft.get("extraction", {}).get("mode") == "llm":
            units, targets = store.start_extraction(draft["id"])
            context = contextvars.copy_context()  # Keep the reviewer who started it on the call log.
            threading.Thread(target=context.run, args=(run_extraction, store, extractor, draft["id"], units, targets), daemon=True).start()

    def current(request: Request):
        account = accounts.session(request.cookies.get(COOKIE))
        if account is None:
            raise Denied(401, "Phiên đăng nhập đã hết hạn; hãy đăng nhập lại")
        return account

    def reviewer(account=Depends(current)):
        if account["role"] not in REVIEW_ROLES:
            raise Denied(403, "Tài khoản tra cứu không được nhập, duyệt hay công bố")
        return account

    def monitor(account=Depends(current)):
        if account["role"] not in MONITOR_ROLES:
            raise Denied(403, "Chỉ quản trị và tài khoản giám sát (dev) được xem trang giám sát")
        return account

    def dev_only(account=Depends(current)):
        if account["role"] != "dev":
            raise Denied(403, "Chỉ tài khoản giám sát (dev) được đổi hạn mức, công tắc và ghi chú báo cáo")
        return account

    def researcher(account=Depends(current)):
        if account["role"] not in REVIEW_ROLES + ("dev",):
            raise Denied(403, "Tài khoản tra cứu không xem được kết quả thực nghiệm")
        return account

    def admin(account=Depends(current)):
        if account["role"] != "admin":
            raise Denied(403, "Chỉ quản trị được quản lý tài khoản")
        return account

    def own_chat(session_id, account):
        # A conversation its owner removed from view answers like one that never existed.
        if session_id not in accounts.chats_of(account["id"]) or chat.hidden(session_id):
            raise Denied(404, "Không tìm thấy cuộc trò chuyện")

    @app.middleware("http")
    async def guard(request: Request, call_next):
        host = request.headers.get("host")
        if request.method == "POST":
            try:
                size = int(request.headers.get("content-length", "0"))
            except ValueError:
                size = -1
            if not 0 < size <= (UPLOAD_LIMIT if request.url.path in LARGE_PATHS else MAX_BYTES * 7):
                response = error("Request exceeds local upload limit", 400)
            elif host not in hosts or request.headers.get("x-lexora-token") != token:
                response = error("Invalid local request token", 403)
            elif request.headers.get("origin") and request.headers["origin"] != ("https://" if host in public else "http://") + host:
                response = error("Invalid origin", 403)
            elif request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
                response = error("Expected application/json", 400)
            else:
                # Model calls only happen in POST routes; name the signed-in account on their log rows.
                signed_in = accounts.session(request.cookies.get(COOKIE))
                call_actor.set(signed_in["username"] if signed_in else None)
                response = await call_next(request)
        elif host not in hosts:
            response = error("Invalid local host", 403)
        else:
            response = await call_next(request)
        response.headers.setdefault("Cache-Control", "no-store")
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = CSP
        return response

    @app.exception_handler(Denied)
    async def denied(_, exc):
        return error(exc.message, exc.status)

    @app.exception_handler(AuthError)
    async def refused(_, exc):
        return error(str(exc), 401)

    @app.exception_handler(Conflict)
    async def conflict(_, exc):
        return error(str(exc), 409, code="base_changed")

    @app.exception_handler(ValueError)
    @app.exception_handler(KeyError)
    @app.exception_handler(TypeError)
    async def bad_request(_, exc):
        return error(str(exc), 400)

    @app.exception_handler(OSError)
    async def storage_failed(_, __):
        return error("Không thể lưu dữ liệu local; kiểm tra dung lượng và quyền thư mục", 500)

    @app.exception_handler(RequestValidationError)
    async def invalid_body(_, exc):
        first = exc.errors()[0] if exc.errors() else {}
        where = ".".join(str(part) for part in first.get("loc", ()) if part != "body")
        return error(f"Invalid request: {where} {first.get('msg', '')}".strip(), 400)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_, exc):
        return error("Not found" if exc.status_code == 404 else str(exc.detail), exc.status_code)

    # Accounts --------------------------------------------------------------------------
    @app.post("/api/auth/login")
    def login(body: LoginBody):
        try:
            session, account = accounts.login(body.username, body.password)
        except AuthError as exc:
            ops.record_event("login", result="locked" if "tạm khóa" in str(exc) else "refused")
            raise
        ops.record_event("login", result="ok", role=account["role"])
        response = JSONResponse(account)
        response.set_cookie(COOKIE, session, max_age=SESSION_HOURS * 3600, httponly=True, samesite="strict", path="/", secure=bool(public))
        return response

    @app.post("/api/auth/logout")
    def logout(request: Request):
        accounts.logout(request.cookies.get(COOKIE))
        response = JSONResponse({"logged_out": True})
        response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict")
        return response

    @app.get("/api/auth/me")
    def me(account=Depends(current)):
        return account

    @app.get("/api/users")
    def users(_=Depends(admin)):
        return {"accounts": accounts.list()}

    @app.post("/api/users")
    def create_user(body: AccountCreateBody, _=Depends(admin)):
        return accounts.create(body.username, body.display_name, body.role, body.password)

    @app.post("/api/users/update")
    def update_user(body: AccountUpdateBody, actor=Depends(admin)):
        return accounts.update(body.id, actor_id=actor["id"], role=body.role, active=body.active,
                               password=body.password, display_name=body.display_name)

    # Workspace -------------------------------------------------------------------------
    @app.get("/api/state")
    def state(account=Depends(current)):
        # Only the account's own chats are read at all, before their knowledge bases are named.
        value = {**store.state(), "chat_sessions": chat.sessions(accounts.chats_of(account["id"])),
                 "router_enabled": provider is not None, "account": account,
                 "extraction_model": extractor.model if extractor else None,
                 "extraction_via": ("claude" if hasattr(extractor, "structured") else "9router") if extractor else None,
                 "extraction_calls_left": extractor.max_calls - extractor.calls if extractor else 0,
                 "embedding_model": embedder.model if embedder else None}
        if account["role"] not in REVIEW_ROLES:
            value["drafts"] = []
            value["knowledge_bases"] = [k for k in value["knowledge_bases"] if k.get("current_revision")]
        return value

    @app.get("/api/docs")
    def documents(_=Depends(current)):
        return {"documents": guides.list()}

    @app.get("/api/docs/assets/{name}")
    def document_asset(name: str, _=Depends(current)):
        try:
            body, media = guides.asset(name)
        except KeyError as exc:
            raise Denied(404, exc.args[0]) from None
        return Response(body, media_type=media, headers={"Cache-Control": "private, max-age=300"})

    @app.get("/api/docs/{slug}")
    def document(slug: str, _=Depends(current)):
        try:
            return guides.get(slug)
        except KeyError as exc:
            raise Denied(404, exc.args[0]) from None

    @app.get("/api/glossary")
    def glossary():
        return bilingual()

    @app.post("/api/calc/severance")
    def calc_severance(body: SeveranceBody, _=Depends(current)):
        return calculators.severance(**body.model_dump())

    @app.post("/api/calc/overtime")
    def calc_overtime(body: OvertimeBody, _=Depends(current)):
        return calculators.overtime(**body.model_dump())

    @app.post("/api/calc/leave")
    def calc_leave(body: LeaveBody, _=Depends(current)):
        return calculators.annual_leave(**body.model_dump())

    @app.post("/api/calc/probation")
    def calc_probation(body: ProbationBody, _=Depends(current)):
        return calculators.probation(**body.model_dump())

    def statute_lookup():
        if statutes is None:
            raise Denied(503, "Máy chủ chưa nạp văn bản cho tra cứu theo ngày (cờ --statutes)")
        return statutes

    @app.get("/api/statutes")
    def statute_catalog(_=Depends(current)):
        lookup = statute_lookup()
        return {"documents": lookup.catalog(), "source": lookup.source}

    @app.get("/api/statutes/article")
    def statute_article(document: str = Query(max_length=80), article: str = Query(max_length=12), as_of: date = Query(), _=Depends(current)):
        try:
            return statute_lookup().article(document, article, as_of)
        except KeyError as exc:
            raise Denied(404, exc.args[0]) from None

    def pasted_or_uploaded(body):
        if body.content_base64 is None:
            return body.text or ""
        try:
            data = base64.b64decode(body.content_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Nội dung tệp không hợp lệ") from exc
        return extract_text(body.filename or "", data)["text"]

    @app.post("/api/contract/check")
    def check_contract(body: ContractBody, _=Depends(current)):
        # The contract is read in memory and never stored or logged: it holds an employee's personal data.
        return contract_check.check(pasted_or_uploaded(body))

    @app.get("/api/rules")
    def rules_settings(_=Depends(current)):
        return {"model": rules.model if rules else None, "effort": rules.effort if rules else None,
                "calls_left": rules.max_calls - rules.calls if rules else 0, "statutes": statutes is not None}

    @app.post("/api/rules/plan")
    def rules_plan(body: RulesBody, _=Depends(current)):
        return rules_check.plan(statute_lookup(), pasted_or_uploaded(body), vietnam_today(), rules.model if rules else None)

    @app.post("/api/rules/check")
    def rules_run(body: RulesBody, _=Depends(current)):
        # The house rules go to the model only after the user confirmed the estimate; they are not stored here.
        if rules is None:
            raise Denied(503, "Chưa bật kiểm tra nội quy bằng model cho phiên chạy này (khởi động với --rules-model và --approve-claude)")
        if not body.confirm:
            raise ValueError("Hãy xác nhận trước khi Lexora gọi model")
        return rules_check.check(rules, statute_lookup(), pasted_or_uploaded(body), vietnam_today())

    @app.get("/api/sources")
    def sources(_=Depends(reviewer)):
        return {"entries": library.entries()}

    @app.get("/api/kb")
    def knowledge_base(id: str = Query(), _=Depends(current)):
        return store.knowledge_base(id) | {"vbpl_enabled": vbpl_dir is not None}

    @app.get("/api/kb/graph")
    def knowledge_base_graph(id: str = Query(), _=Depends(current)):
        """The evidence graph of a base's current published revision (what readers may see)."""
        kb = store.knowledge_base(id)

        def render():
            revision = store.revision(kb["current_revision"], kb["id"])
            return json_bytes({"kb_id": kb["id"], "revision": revision["id"], "graph": revision["graph"]})
        # A revision never changes, so its multi-MB body is serialized once; a new publish has a new ID.
        return Response(graph_bodies.get(kb["current_revision"], render), media_type="application/json")

    @app.get("/api/draft")
    def draft(id: str = Query(), _=Depends(reviewer)):
        return json_response(store.draft_view(id))

    @app.post("/api/prepare")
    def prepare(body: PrepareBody, _=Depends(reviewer)):
        capture = {"method": "ocr", **body.ocr.model_dump()} if body.ocr else None
        made = store.prepare(body.title, body.text, body.synthetic, target=body.target, capture=capture, **options(body))
        launch(made)
        return json_response(store.draft_view(made["id"]))

    @app.post("/api/prepare-source")
    def prepare_source(body: PrepareSourceBody, _=Depends(reviewer)):
        made = library.prepare(store, body.source_id, body.target, **options(body))
        launch(made)
        return json_response(store.draft_view(made["id"]))

    # Importing official documents and files into a knowledge base ------------------------
    def vbpl_text(manifest, raw):
        meta = manifest["metadata"]
        if meta.get("is_translation"):
            raise ValueError("Đây là bản dịch; hãy chọn bản gốc tiếng Việt")
        return document_text(unwrap(raw))["text"]

    @app.post("/api/import/vbpl")
    def import_vbpl(body: ImportVbplBody, _=Depends(reviewer)):
        """One confirmed vbpl.vn fetch; returns the document and its article outline for choosing what to import."""
        if vbpl_dir is None:
            raise ValueError(NO_VBPL)
        if not body.confirm:
            raise ValueError("Hãy xác nhận trước khi Lexora gọi vbpl.vn")
        try:
            manifest = fetch_document(body.reference, vbpl_dir)
        except OSError as exc:
            raise ValueError(f"Không kết nối được vbpl.vn ({exc.__class__.__name__})") from exc
        articles = article_outline(vbpl_text(manifest, Path(manifest["local_path"]).read_bytes()))
        if not articles:
            meta = manifest["metadata"]
            raise ValueError(f"Văn bản này ({(meta.get('doc_type') or 'văn bản').lower()} {meta.get('doc_num') or ''}) không chia thành Điều nên không nhập được. "
                             "Lệnh công bố, chỉ thị và công văn thường như vậy; hãy chọn chính văn bản luật, nghị định hoặc thông tư.")
        return {"vbpl_id": manifest["vbpl_id"], "source_sha256": manifest["source_sha256"], "site_url": manifest["site_url"],
                "metadata": manifest["metadata"], "accessed_at": manifest["accessed_at"], "articles": articles}

    @app.post("/api/prepare-vbpl")
    def prepare_vbpl(body: PrepareVbplBody, _=Depends(reviewer)):
        """A draft from chosen articles of a stored vbpl.vn snapshot (no new network call)."""
        if vbpl_dir is None:
            raise ValueError(NO_VBPL)
        manifest, raw = load_snapshot(vbpl_dir, body.vbpl_id, body.source_sha256)
        meta = manifest["metadata"]
        text = cut_excerpt(vbpl_text(manifest, raw), body.article_ids)
        headings = [a["heading"].split(".")[0] for a in article_outline(text)]
        span = headings[0] if len(headings) == 1 else f"{headings[0]} - {headings[-1]}"
        title = f"{meta.get('title') or meta.get('doc_num')} ({span})"[:200]
        made = store.prepare(title, text, False, manifest["site_url"], target=body.target, **options(body))
        launch(made)
        return json_response(store.draft_view(made["id"]))

    @app.post("/api/kb/recheck")
    def recheck_source(body: RecheckBody, account=Depends(reviewer)):
        """One confirmed vbpl.vn fetch of a base document; reports status changes and approved claims whose text moved."""
        if vbpl_dir is None:
            raise ValueError(NO_VBPL)
        if not body.confirm:
            raise ValueError("Hãy xác nhận trước khi Lexora gọi vbpl.vn")
        document = next((d for d in store.knowledge_base(body.kb_id)["documents"] if d["document_id"] == body.document_id), None)
        if document is None:
            raise ValueError("Không tìm thấy văn bản này trong phiên bản hiện tại của kho")
        reference = vbpl_reference(document["source_url"])
        try:
            manifest = fetch_document(reference, vbpl_dir)
        except OSError as exc:
            raise ValueError(f"Không kết nối được vbpl.vn ({exc.__class__.__name__})") from exc
        text = vbpl_text(manifest, Path(manifest["local_path"]).read_bytes())
        return store.check_source(body.kb_id, body.document_id, text, manifest, account["username"], vietnam_today().isoformat())

    ocr_found = []

    def ocr_engine():
        """The local OCR engine name, probed once per process (it runs a subprocess); None without one."""
        if not ocr_found:
            try:
                from legal_ai.ingestion.ocr import engine
            except ImportError:
                engine = lambda: None  # noqa: E731
            ocr_found.append(engine())
        return ocr_found[0]

    @app.post("/api/ocr")
    def ocr_file(body: OcrBody, _=Depends(reviewer)):
        """Local OCR of a scan or photo; returns a draft text for the reviewer to proofread, stores nothing."""
        if ocr_engine() is None:
            raise Denied(503, "Máy chủ chưa có OCR: cài Tesseract với dữ liệu tiếng Việt và phần ocr (pip install -e \".[ocr]\")")
        try:
            data = base64.b64decode(body.content_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Nội dung tệp không hợp lệ") from exc
        if not data or len(data) > MAX_FILE_BYTES:
            raise ValueError("Tệp rỗng hoặc vượt 20 MB")
        from legal_ai.ingestion.ocr import ocr
        return ocr(body.filename, data)

    @app.post("/api/prepare-file")
    def prepare_file(body: PrepareFileBody, _=Depends(reviewer)):
        try:
            data = base64.b64decode(body.content_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Nội dung tệp không hợp lệ") from exc
        text = extract_text(body.filename, data)["text"]
        made = store.prepare(body.title, text, body.synthetic, target=body.target, **options(body))
        launch(made)
        return json_response(store.draft_view(made["id"]))

    @app.post("/api/draft/extract")
    def extract(body: DraftBody, _=Depends(reviewer)):
        if extractor is None:
            raise ValueError(NO_EXTRACTOR)
        launch(store.draft(body.draft_id))
        return json_response(store.draft_view(body.draft_id))

    @app.post("/api/draft/review")
    def review(body: ReviewBody, _=Depends(reviewer)):
        return json_response(store.review(body.draft_id, body.item_id, body.decision, body.payload))

    @app.post("/api/draft/discard")
    def discard(body: DraftBody, _=Depends(reviewer)):
        store.discard(body.draft_id)
        return {"discarded": body.draft_id}

    @app.post("/api/publish")
    def publish(body: PublishBody, account=Depends(reviewer)):
        # The reviewer of record is the signed-in account, never a name typed into the form.
        revision = store.publish(body.draft_id, f"{account['display_name']} ({account['username']})", body.reason)
        return {"revision": revision["id"], "kb_id": revision["kb_id"], "summary": revision["graph"]["summary"]}

    @app.post("/api/chat/start")
    def chat_start(body: ChatStartBody, account=Depends(current)):
        started = chat.start(body.kb_ids)
        accounts.own_chat(started["id"], account["id"])
        return started

    @app.get("/api/chat/session")
    def chat_session(id: str = Query(), account=Depends(current)):
        own_chat(id, account)
        return chat.session(id)

    @app.post("/api/chat/ask")
    def chat_ask(body: ChatAskBody, account=Depends(current)):
        own_chat(body.session_id, account)
        began = time.monotonic()
        answer = chat.ask(body.session_id, body.question, body.mode, body.allow_public_transfer, body.semantic)
        ops.record_event("chat_ask", mode=body.mode, semantic=body.semantic, status=answer.get("status"), citations=len(answer.get("citations") or []),
                         kbs=len(answer.get("bindings") or []), ms=round((time.monotonic() - began) * 1000))  # Counts only, never the question.
        return answer

    @app.post("/api/chat/rename")
    def chat_rename(body: ChatRenameBody, account=Depends(current)):
        own_chat(body.session_id, account)
        renamed = chat.rename(body.session_id, body.title)
        return {k: renamed[k] for k in ("id", "title", "custom_title")}

    @app.post("/api/chat/hide")
    def chat_hide(body: ChatHideBody, account=Depends(current)):
        own_chat(body.session_id, account)
        return chat.hide(body.session_id)

    @app.get("/api/chat/export")
    def chat_export(id: str = Query(), account=Depends(current)):
        """The conversation as a .docx download (chat-export-v1); built on request, never stored."""
        own_chat(id, account)
        try:
            from legal_ai.rag.chat_export import docx_bytes
        except ImportError as exc:
            raise Denied(503, "Máy chủ chưa cài python-docx (pip install -e \".[web]\"); hãy dùng bản in thay thế") from exc
        moment = vietnam_now()
        content = docx_bytes(chat.session(id), moment.strftime("%H:%M %d/%m/%Y"))
        return Response(content, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        headers={"Content-Disposition": f'attachment; filename="lexora-hoi-dap-{moment:%Y%m%d-%H%M}.docx"'})

    @app.get("/api/chat/source")
    def chat_source(session_id: str = Query(), turn: int = Query(), citation: str = Query(), account=Depends(current)):
        own_chat(session_id, account)
        return chat.source(session_id, turn, citation)

    @app.get("/api/chat/suggestions")
    def chat_suggestions(kb: list[str] = Query(default=[]), _=Depends(current)):
        # Readers only ever see published bases; the service skips any base without a published revision.
        return chat.suggestions(kb)

    # Research corpora (reviewers) -------------------------------------------------------
    @app.get("/api/corpora")
    def corpus_list(_=Depends(reviewer)):
        return {"corpora": corpora.corpora(), "vbpl_enabled": vbpl_dir is not None, "catalog": catalog.info() if catalog else None,
                "ocr_engine": ocr_engine()}

    @app.post("/api/corpora")
    def corpus_create(body: CorpusCreateBody, account=Depends(reviewer)):
        return corpora.create(body.name, body.description, account["username"])

    @app.get("/api/corpus")
    def corpus_detail(id: str = Query(), _=Depends(reviewer)):
        return corpora.corpus(id)

    @app.get("/api/corpus/document")
    def corpus_document(id: str = Query(), _=Depends(reviewer)):
        return corpora.document(id)

    @app.post("/api/corpus/vbpl")
    def corpus_vbpl(body: CorpusVbplBody, account=Depends(reviewer)):
        """One network call to vbpl.vn, only when this run allows it and the reviewer confirmed it."""
        if vbpl_dir is None:
            raise ValueError(NO_VBPL)
        if not body.confirm:
            raise ValueError("Hãy xác nhận trước khi Lexora gọi vbpl.vn")
        corpora.corpus(body.corpus_id)
        try:
            manifest = fetch_document(body.reference, vbpl_dir)
        except OSError as exc:  # Network failures are not storage failures.
            raise ValueError(f"Không kết nối được vbpl.vn ({exc.__class__.__name__})") from exc
        raw = Path(manifest["local_path"]).read_bytes()
        return corpora.add_vbpl(body.corpus_id, manifest, raw, account["username"], body.document_id or None, body.article_ids)

    @app.post(UPLOAD_PATH)
    def corpus_file(body: CorpusFileBody, account=Depends(reviewer)):
        try:
            data = base64.b64decode(body.content_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Nội dung tệp không hợp lệ") from exc
        return corpora.add_file(body.corpus_id, body.filename, data, account["username"], body.title, body.document_id or None)

    @app.post("/api/corpus/remove")
    def corpus_remove(body: CorpusDocumentBody, _=Depends(reviewer)):
        return corpora.remove(body.corpus_id, body.document_row)

    @app.post("/api/corpus/freeze")
    def corpus_freeze(body: CorpusFreezeBody, account=Depends(reviewer)):
        return corpora.freeze(body.corpus_id, body.note, account["username"])

    @app.get("/api/catalog/search")
    def catalog_search(q: str = Query(), limit: int = Query(20), translations: bool = Query(False), _=Depends(reviewer)):
        if catalog is None:
            raise ValueError(NO_CATALOG)
        return {"results": catalog.search(q, limit, translations)}

    @app.get("/api/catalog/document")
    def catalog_document(id: str = Query(), _=Depends(reviewer)):
        if catalog is None:
            raise ValueError(NO_CATALOG)
        document = catalog.document(id)
        if document is None:
            raise ValueError("Không có văn bản này trong danh mục")
        return document | {"relationships": catalog.relationships(id)}

    # Question sets (reviewers; the signed-in account is the annotator) ------------------
    def model_call(fn):
        if proposer is None:
            raise ValueError(NO_PROPOSER)
        try:
            return fn()
        except ProviderError as exc:
            raise ValueError(f"Model không trả lời được ({exc.code}); lần gọi đã được ghi lại") from exc

    def download(body, filename):
        return JSONResponse(body, headers={"Content-Disposition": f'attachment; filename="{filename}"'})

    @app.get("/api/question-sets")
    def question_sets(_=Depends(reviewer)):
        return {"sets": questions.sets(), "versions": corpora.frozen_versions(), "proposal_model": proposer.model if proposer else None,
                "proposal_effort": proposer.effort if proposer else None}

    @app.post("/api/question-sets")
    def question_set_create(body: QuestionSetCreateBody, account=Depends(reviewer)):
        return questions.create(body.name, body.corpus_version_id, body.guideline, account["username"])

    @app.get("/api/question-set")
    def question_set(id: str = Query(), account=Depends(reviewer)):
        view = questions.workspace(id, account["username"])
        return view | {"annotators": questions.annotators(id), "calls": len(questions.calls(id)),
                       "proposal_model": proposer.model if proposer else None,
                       "proposal_calls_left": proposer.max_calls - proposer.calls if proposer else 0}

    @app.post("/api/question-set/mode")
    def question_set_mode(body: QuestionModeBody, account=Depends(reviewer)):
        questions.set_mode(body.set_id, account["username"], body.show_proposals)
        return {"show_proposals": body.show_proposals}

    @app.post("/api/question-set/question")
    def question_add(body: QuestionAddBody, account=Depends(reviewer)):
        return questions.add_question(body.set_id, body.text, account["username"], body.family_id or None)

    @app.post("/api/question-set/question/remove")
    def question_remove(body: QuestionRefBody, _=Depends(reviewer)):
        questions.remove_question(body.set_id, body.question_id)
        return {"removed": body.question_id}

    @app.post("/api/question-set/label")
    def question_label(body: QuestionLabelBody, account=Depends(reviewer)):
        return questions.save_label(body.set_id, body.question_id, account["username"], account["display_name"], body.fields, body.note)

    @app.get("/api/question-set/candidates")
    def question_candidates(set_id: str = Query(), q: str = Query(), k: int = Query(8), _=Depends(reviewer)):
        version = questions.summary(set_id)["corpus_version_id"]
        return {"candidates": question_proposals.candidates(corpora, version, q, max(1, min(k, 20)))}

    @app.get("/api/question-set/outline")
    def question_outline(set_id: str = Query(), _=Depends(reviewer)):
        """The articles of the set's corpus version (ID, document, heading line), for picking draft sources."""
        documents, units, _ = corpora.bundle(questions.summary(set_id)["corpus_version_id"])
        titles = {d["document_id"]: d["title"] for d in documents}
        return {"articles": [{"unit_id": u["unit_id"], "document_id": u["document_id"], "document_title": titles[u["document_id"]],
                              "heading": u["text"].strip().split("\n")[0][:200]} for u in units if u["unit_type"] == "article"]}

    @app.get("/api/question-set/units")
    def question_units(set_id: str = Query(), ids: str = Query(), _=Depends(reviewer)):
        """Chosen units with their document, path and text, for labels saved earlier."""
        return {"units": question_proposals.unit_refs(corpora, questions.summary(set_id)["corpus_version_id"], ids.split(","))}

    @app.post("/api/question-set/propose")
    def question_propose(body: QuestionProposeBody, _=Depends(reviewer)):
        if not body.confirm:
            raise ValueError("Hãy xác nhận trước khi Lexora gọi model")
        return model_call(lambda: question_proposals.propose_label(proposer, questions, body.set_id, body.question_id))

    @app.post("/api/question-set/draft")
    def question_draft(body: QuestionDraftBody, _=Depends(reviewer)):
        if not body.confirm:
            raise ValueError("Hãy xác nhận trước khi Lexora gọi model")
        return model_call(lambda: question_proposals.draft_questions(proposer, questions, body.set_id, body.unit_ids, body.count))

    @app.post("/api/question-set/draft/accept")
    def question_draft_accept(body: QuestionAcceptBody, account=Depends(reviewer)):
        return {"added": questions.accept_draft(body.set_id, body.draft_id, body.index, body.texts, account["username"])}

    @app.get("/api/question-set/pack")
    def question_pack(id: str = Query(), _=Depends(reviewer)):
        return download(questions.export_pack(id), f"lexora-question-pack-{id}.json")

    @app.post("/api/question-sets/import-pack")
    def question_import_pack(body: PackBody, account=Depends(reviewer)):
        return questions.import_pack(body.pack, account["username"])

    @app.get("/api/question-set/labels")
    def question_labels(id: str = Query(), account=Depends(reviewer)):
        return download(questions.export_labels(id, account["username"]), f"lexora-labels-{id}-{account['username']}.json")

    @app.post("/api/question-set/import-labels")
    def question_import_labels(body: LabelsBody, account=Depends(reviewer)):
        return questions.import_labels(body.labels, account["username"])

    @app.get("/api/question-set/compare")
    def question_compare(id: str = Query(), other: str = Query(), account=Depends(reviewer)):
        return questions.comparison(id, account["username"], other)

    @app.post("/api/question-set/adjudicate")
    def question_adjudicate(body: QuestionLabelBody, account=Depends(reviewer)):
        return questions.adjudicate(body.set_id, body.question_id, body.fields, body.note, account["username"])

    @app.post("/api/question-set/freeze")
    def question_freeze(body: FreezeQuestionsBody, account=Depends(reviewer)):
        return questions.freeze(body.set_id, account["username"], body.other, account["username"], body.held_out)

    @app.get("/api/question-set/frozen")
    def question_frozen(id: str = Query(), _=Depends(reviewer)):
        return download(questions.frozen_file(id), f"lexora-questions-{id}.json")

    # Experiment results (read-only view of run directories) -----------------------------------
    @app.get("/api/experiments/kb")
    def experiment_kb_runs(_=Depends(researcher)):
        from legal_ai.validation.claims import VALIDATOR_VERSION
        return {"runs": kb_summaries(), "validator_version": VALIDATOR_VERSION, "folder": Path(experiments_dir).as_posix()}

    @app.get("/api/experiments/main")
    def experiment_main_run(_=Depends(researcher)):
        return {"main": results_report.main_run(experiments_dir), "folder": Path(experiments_dir).as_posix()}

    # Rejection audit (reviewers label; the key and the score only for admin and dev) -------------
    @app.get("/api/audit")
    def audit_sets(account=Depends(reviewer)):
        return {"sets": audits.sets(), "can_score": account["role"] in MONITOR_ROLES}

    @app.get("/api/audit/set")
    def audit_set(id: str = Query(), account=Depends(reviewer)):
        return audits.workspace(id, account["username"]) | {"can_score": account["role"] in MONITOR_ROLES}

    @app.post("/api/audit/label")
    def audit_label(body: AuditLabelBody, account=Depends(reviewer)):
        return audits.save_label(body.set_id, body.item_id, account["username"], account["display_name"], body.label, body.note)

    @app.get("/api/audit/compare")
    def audit_compare(id: str = Query(), other: str = Query(), account=Depends(reviewer)):
        if other == account["username"]:
            raise ValueError("Chọn người gán nhãn còn lại để đối soát")
        return audits.comparison(id, account["username"], other)

    @app.post("/api/audit/adjudicate")
    def audit_adjudicate(body: AuditLabelBody, account=Depends(reviewer)):
        return audits.adjudicate(body.set_id, body.item_id, body.label, body.note, account["username"])

    @app.post("/api/audit/accept-agreed")
    def audit_accept(body: AuditAcceptBody, account=Depends(reviewer)):
        return audits.accept_agreed(body.set_id, account["username"], body.other, account["username"])

    @app.get("/api/audit/score")
    def audit_score(id: str = Query(), source: str = Query("final"), _=Depends(monitor)):
        return audits.score(id, source)

    @app.get("/api/audit/sheet.csv")
    def audit_sheet(id: str = Query(), source: str = Query(), account=Depends(reviewer)):
        if source != account["username"] and account["role"] not in MONITOR_ROLES and source != "final":
            raise Denied(403, "Chỉ tải được nhãn của chính bạn hoặc nhãn cuối")
        return Response(audits.sheet_csv(id, source), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="audit-{id}-{source}.csv"'})

    # Monitoring (admin and dev; changes by dev only) -------------------------------------------
    def kb_summaries():
        from legal_ai.evaluation.kb_compare import summaries
        return summaries(experiments_dir)

    def models_in_use():
        return {feature: ({"model": inner.model, "provider": inner._kind, "calls": getattr(inner, "calls", None),
                           "max_calls": getattr(inner, "max_calls", None)} if inner is not None else None)
                for feature, inner in (("chat", provider), ("extraction", extractor), ("proposal", proposer), ("embedding", embedder), ("rules", rules))}

    @app.get("/api/dev/overview")
    def dev_overview(account=Depends(monitor)):
        today, controls, models = ops.today(), ops.controls(), models_in_use()
        drafts = store.state()["drafts"]
        alerts = []
        if today["calls"] >= 5 and today["errors"] / today["calls"] > 0.2:
            alerts.append({"level": "critical", "code": "error_rate", "value": today["errors"] / today["calls"]})
        for feature in FEATURES:
            control, used = controls[feature], today["by_feature"][feature]
            if not control["enabled"]:
                alerts.append({"level": "warning", "code": "disabled", "feature": feature})
            elif control["daily_limit"] is not None and used >= 0.8 * control["daily_limit"]:
                alerts.append({"level": "critical" if used >= control["daily_limit"] else "warning", "code": "near_limit",
                               "feature": feature, "used": used, "limit": control["daily_limit"]})
            run = models[feature]
            if run and run["max_calls"] and run["calls"] is not None and run["calls"] >= 0.8 * run["max_calls"]:
                alerts.append({"level": "warning", "code": "run_budget", "feature": feature, "used": run["calls"], "limit": run["max_calls"]})
        if today["blocked"]:
            alerts.append({"level": "warning", "code": "blocked", "value": today["blocked"]})
        return {"today": today, "controls": controls, "models": models, "alerts": alerts, "can_change": account["role"] == "dev",
                "running": [{"id": d["id"], "title": d["title"], "kb_name": d["kb_name"]} for d in drafts if d["extraction_state"] == "running"],
                "changes": ops.changes(10), "started_at": started_at, "trend": ops.daily(14)}

    @app.get("/api/dev/calls")
    def dev_calls(days: int = Query(14), _=Depends(monitor)):
        return ops.calls(max(1, min(days, 90)))

    @app.get("/api/dev/usage")
    def dev_usage(days: int = Query(14), _=Depends(monitor)):
        return ops.usage(max(1, min(days, 90))) | accounts.activity()

    @app.get("/api/dev/kb")
    def dev_kb(_=Depends(monitor)):
        state = store.state()
        kbs = state["knowledge_bases"]
        open_drafts = [d for d in state["drafts"] if d["status"] not in ("published", "discarded")]
        publishers = {}
        for kb in kbs:
            for revision in store.knowledge_base(kb["id"])["revisions"]:
                if revision.get("reviewer"):
                    publishers[revision["reviewer"]] = publishers.get(revision["reviewer"], 0) + 1
        return {"knowledge_bases": [{k: kb[k] for k in ("id", "name", "data_class", "revisions", "documents", "approved_claims", "updated_at", "archived_at")}
                                    for kb in kbs],
                "drafts": [{k: d[k] for k in ("id", "title", "kb_name", "status", "extraction_state", "claims", "decided", "created_at")} for d in open_drafts],
                "publishes_by_reviewer": publishers,
                "corpora": [{"id": c["id"], "name": c["name"], "documents": c.get("documents"), "latest_version": c.get("latest_version")} for c in corpora.corpora()],
                "question_sets": [{k: q[k] for k in ("id", "name", "questions", "frozen", "created_at")} for q in questions.sets()],
                "gold_sets": [{k: g[k] for k in ("id", "name", "sentences", "labelled", "adjudicated", "created_at")} for g in golds.sets()]}

    @app.get("/api/dev/system")
    def dev_system(_=Depends(monitor)):
        def size(path):
            try:
                return os.path.getsize(path)
            except OSError:
                return None
        head, commit = Path(".git/HEAD"), None
        if head.is_file():
            ref = head.read_text(encoding="utf-8").strip()
            target = Path(".git") / ref[5:] if ref.startswith("ref: ") else None
            commit = (target.read_text(encoding="utf-8").strip() if target and target.is_file() else ref)[:12]
        build = frontend / "index.html" if frontend else None
        return {"started_at": started_at, "python": platform.python_version(), "platform": platform.platform(terse=True), "commit": commit,
                "store": {"path": Path(store.path).as_posix(), "bytes": size(store.path)},
                "frontend_built_at": datetime.fromtimestamp(build.stat().st_mtime, timezone.utc).isoformat(timespec="seconds") if build and build.is_file() else None,
                "models": models_in_use(), "vbpl_enabled": vbpl_dir is not None, "catalog": catalog.info() if catalog else None,
                "experiments_dir": Path(experiments_dir).as_posix(), "source_catalog": source_catalog is not None}

    @app.get("/api/dev/experiments")
    def dev_experiments(_=Depends(monitor)):
        from legal_ai.validation.claims import VALIDATOR_VERSION
        return {"runs": results_report.experiment_runs(experiments_dir), "kb": kb_summaries(), "audits": results_report.audits(experiments_dir),
                "validator_version": VALIDATOR_VERSION}

    def report():
        return results_report.report_data(kb_summaries(), golds=golds.sets(), question_sets=questions.sets(),
                                          runs=results_report.experiment_runs(experiments_dir),
                                          audit_progress=results_report.audits(experiments_dir), notes=ops.setting("report_notes"))

    @app.get("/api/dev/report")
    def dev_report(account=Depends(monitor)):
        return report() | {"can_change": account["role"] == "dev"}

    @app.get("/api/dev/report.html")
    def dev_report_html(_=Depends(monitor)):
        name = f"lexora-bao-cao-{vietnam_now():%Y-%m-%d}.html"
        return Response(results_report.render_html(report()), media_type="text/html; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})

    @app.post("/api/dev/controls")
    def dev_controls(body: ControlBody, account=Depends(dev_only)):
        return {"controls": ops.set_control(body.feature, enabled=body.enabled, daily_limit=body.daily_limit, by=account["username"])}

    @app.post("/api/dev/notes")
    def dev_notes(body: NotesBody, account=Depends(dev_only)):
        return {"notes": ops.put_setting("report_notes", results_report.clean_notes(body.notes), account["username"])}

    # Extraction gold sets (RQ1) --------------------------------------------------------------
    @app.get("/api/gold")
    def gold_sets(_=Depends(reviewer)):
        return {"sets": golds.sets(), "versions": corpora.frozen_versions()}

    @app.post("/api/gold")
    def gold_create(body: GoldCreateBody, account=Depends(reviewer)):
        return golds.create(body.name, body.corpus_version_id, account["username"], body.articles, body.sample)

    @app.get("/api/gold/set")
    def gold_set(id: str = Query(), account=Depends(reviewer)):
        return golds.workspace(id, account["username"]) | {"annotators": golds.annotators(id)}

    @app.post("/api/gold/label")
    def gold_label(body: GoldSaveBody, account=Depends(reviewer)):
        return golds.save(body.set_id, body.key, account["username"], account["display_name"], body.norms)

    @app.get("/api/gold/pack")
    def gold_pack(id: str = Query(), _=Depends(reviewer)):
        return download(golds.export_pack(id), f"lexora-gold-pack-{id}.json")

    @app.post("/api/gold/import-pack")
    def gold_import_pack(body: PackBody, account=Depends(reviewer)):
        return golds.import_pack(body.pack, account["username"])

    @app.get("/api/gold/labels")
    def gold_labels(id: str = Query(), account=Depends(reviewer)):
        return download(golds.export_labels(id, account["username"]), f"lexora-gold-labels-{id}-{account['username']}.json")

    @app.post("/api/gold/import-labels")
    def gold_import_labels(body: LabelsBody, account=Depends(reviewer)):
        return golds.import_labels(body.labels, account["username"])

    @app.get("/api/gold/compare")
    def gold_compare(id: str = Query(), other: str = Query(), account=Depends(reviewer)):
        return golds.comparison(id, account["username"], other)

    @app.post("/api/gold/adjudicate")
    def gold_adjudicate(body: GoldSaveBody, account=Depends(reviewer)):
        return golds.adjudicate(body.set_id, body.key, body.norms, account["username"])

    @app.post("/api/gold/sample")
    def gold_sample(body: GoldSampleBody, account=Depends(reviewer)):
        return golds.declare_sample(body.set_id, account["username"], body.share, body.seed)

    @app.post("/api/gold/finalise")
    def gold_finalise(body: GoldSetBody, _=Depends(reviewer)):
        return golds.finalise(body.set_id)

    @app.get("/api/gold/file")
    def gold_file(id: str = Query(), _=Depends(reviewer)):
        rows = golds.gold_file(id)
        body = "".join(canonical(row) + "\n" for row in rows)
        return Response(body, media_type="application/x-ndjson", headers={"Content-Disposition": f'attachment; filename="lexora-gold-{id}.jsonl"'})

    # Graph viewers (self-contained pages of published revisions) --------------------------
    def viewer_page(request, revision_id, structure):
        if accounts.session(request.cookies.get(COOKIE)) is None:
            return RedirectResponse("/login", status_code=303)
        revision = store.revision(revision_id)
        graph = revision["graph"]
        semantic = any(n["kind"] == "NormClaim" and n["payload"].get("semantic_extraction") for n in graph["nodes"])
        template = "entity-viewer.html" if semantic and not structure else "viewer.html"
        page = (PACKAGE / "kb" / template).read_text(encoding="utf-8")
        payload = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        page = (page.replace("__GRAPH_JSON__", payload)
                .replace('href="structure.html"', f'href="/structure.html?revision={revision["id"]}"')
                .replace('href="index.html"', f'href="/viewer?revision={revision["id"]}"'))
        return HTMLResponse(embed_terms(page))

    @app.get("/viewer")
    def viewer(request: Request, revision: str = Query()):
        return viewer_page(request, revision, False)

    @app.get("/structure.html")
    def structure(request: Request, revision: str = Query()):
        return viewer_page(request, revision, True)

    # SvelteKit static build ------------------------------------------------------------------
    def index_page():
        if not frontend or not (frontend / "index.html").is_file():
            return HTMLResponse("<!doctype html><meta charset=utf-8><title>Lexora</title>"
                                "<p>Chưa có bản build giao diện. Chạy <code>npm run build</code> trong <code>frontend/</code>, "
                                "rồi khởi động lại với <code>--frontend frontend/build</code>.</p>", status_code=503)
        page = (frontend / "index.html").read_text(encoding="utf-8")
        return HTMLResponse(page.replace(TOKEN_PLACEHOLDER, token))

    @app.get("/")
    def index():
        return index_page()

    @app.get("/{path:path}")
    def static(path: str):
        if path.startswith("api/"):
            raise StarletteHTTPException(404)
        if frontend:
            target = (frontend / path).resolve()
            if frontend in target.parents and target.is_file():
                return Response(target.read_bytes(), media_type=_mime(target.suffix),
                                headers={"Cache-Control": "public, max-age=31536000, immutable"} if "/immutable/" in path else None)
        return index_page()  # SPA fallback for client-side routes; never serves files outside the build.

    return app


def _mime(suffix):
    return {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".html": "text/html; charset=utf-8",
            ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon",
            ".woff2": "font/woff2", ".woff": "font/woff", ".txt": "text/plain; charset=utf-8", ".webmanifest": "application/manifest+json"
            }.get(suffix.lower(), "application/octet-stream")
