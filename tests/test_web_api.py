"""FastAPI web layer: loopback gates, accounts and roles, the workspace flow and static serving.

Runs only where the `web` extra is installed (`.venv`); the standard-library suite skips it.
"""

import base64
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_ai import auth
from legal_ai.auth import AccountStore
from legal_ai.common.clock import vietnam_now
from legal_ai.common.io import digest
from legal_ai.kb.import_review import ReviewStore

try:
    from fastapi.testclient import TestClient
    from legal_ai.web.app import create_app
except ImportError:  # pragma: no cover - the stdlib-only environment
    TestClient = None

SOURCE = "Điều 1. Ví dụ tổng hợp, không phải luật thật\n1. Người lao động phải thông báo kết quả thử việc cho người sử dụng lao động.\n2. Người lao động có quyền nghỉ việc.\n"
PORT = 8799
BASE = f"http://127.0.0.1:{PORT}"


@unittest.skipIf(TestClient is None, "FastAPI not installed; run in .venv with the web extra")
class WebApiTests(unittest.TestCase):
    def setUp(self):
        fast = mock.patch.dict(auth.SCRYPT, {"n": 2 ** 4})
        fast.start()
        self.addCleanup(fast.stop)
        self.temp = tempfile.TemporaryDirectory()
        self.store = ReviewStore(Path(self.temp.name) / "web.sqlite")
        accounts = AccountStore(self.store.path)
        accounts.create("admin", "Quản trị", "admin", "admin password 1")
        accounts.create("phapche", "Pháp chế", "reviewer", "review password 1")
        accounts.create("nhansu", "Nhân sự", "reader", "reader password 1")
        self.build = Path(self.temp.name) / "build"
        (self.build / "_app" / "immutable").mkdir(parents=True)
        (self.build / "index.html").write_text('<meta name="lexora-token" content="__CSRF_TOKEN__">', encoding="utf-8")
        (self.build / "_app" / "immutable" / "start.js").write_text("export {}", encoding="utf-8")
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build)
        self.clients = []

    def tearDown(self):
        for client in self.clients:
            client.close()
        self.temp.cleanup()

    def client(self, username=None, password=None):
        client = TestClient(self.app, base_url=BASE)
        self.clients.append(client)
        if username:
            response = client.post("/api/auth/login", json={"username": username, "password": password}, headers={"X-Lexora-Token": "t0ken"})
            self.assertEqual(response.status_code, 200, response.text)
        return client

    @staticmethod
    def post(client, path, body, headers=None):
        return client.post(path, json=body, headers={"X-Lexora-Token": "t0ken"} if headers is None else headers)

    def prepare(self, client, text=SOURCE, target=None, title="</script><script>alert(1)</script>"):
        target = target or {"mode": "new", "name": "Kho HTTP", "data_class": "public"}
        return self.post(client, "/api/prepare", {"title": title, "text": text, "synthetic": True, "target": target})

    def approve_all(self, client, draft):
        return self.post(client, "/api/draft/review", {"draft_id": draft["id"], "decision": "approve_article",
                                                       "payload": {"article_id": draft["articles"][0]["id"]}})

    def publish(self, client):
        draft = self.prepare(client).json()
        self.approve_all(client, draft)
        return self.post(client, "/api/publish", {"draft_id": draft["id"], "reason": "Đối chiếu nguyên văn"}).json()

    def test_calculators_need_a_session_and_cite_the_statute(self):
        body = {"kind": "job_loss", "months_worked": 40, "months_insured": 0, "months_paid": 0, "salary": 10_000_000}
        self.assertEqual(self.post(self.client(), "/api/calc/severance", body).status_code, 401)
        reader = self.client("nhansu", "reader password 1")
        result = self.post(reader, "/api/calc/severance", body).json()
        self.assertEqual(result["amount"], 35_000_000)
        self.assertIn("45-2019-qh14/chapter-iii/section-3/article-47/clause-1", {c["unit_id"] for c in result["cites"].values()})
        self.assertEqual(self.post(reader, "/api/calc/overtime", {"hourly_wage": 50_000, "day_type": "holiday", "day_hours": 0, "night_hours": 1}).json()["amount"], 195_000)
        self.assertEqual(self.post(reader, "/api/calc/leave", {"category": "normal", "years_of_service": 10, "months_this_year": 12}).json()["amount"], 14)
        self.assertFalse(self.post(reader, "/api/calc/probation", {"salary": 10_000_000, "offered": 8_000_000}).json()["meets"])
        refused = self.post(reader, "/api/calc/severance", {**body, "months_insured": 50})
        self.assertEqual(refused.status_code, 400)
        self.assertIn("bảo hiểm thất nghiệp", refused.json()["error"])
        self.assertEqual(self.post(reader, "/api/calc/leave", {"category": "normal", "years_of_service": 0, "months_this_year": 13}).status_code, 400)

    def test_statute_lookup_by_date_needs_a_session_and_a_loaded_bundle(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from test_lookup import synthetic_lookup
        reader = self.client("nhansu", "reader password 1")
        self.assertEqual(reader.get("/api/statutes").status_code, 503, "no bundle, no lookup")
        root = Path(self.temp.name) / "statutes"
        root.mkdir()
        app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, statutes=synthetic_lookup(root))
        anonymous = TestClient(app, base_url=BASE)
        self.clients.append(anonymous)
        self.assertEqual(anonymous.get("/api/statutes").status_code, 401)
        self.post(anonymous, "/api/auth/login", {"username": "nhansu", "password": "reader password 1"})
        self.assertEqual(anonymous.get("/api/statutes").json()["documents"][0]["document_id"], "1-2020-nd-cp")
        params = {"document": "1-2020-nd-cp", "article": "1", "as_of": "2021-07-01"}
        article = anonymous.get("/api/statutes/article", params=params).json()
        self.assertIn("amended", {u["status"] for u in article["units"]})
        self.assertEqual(anonymous.get("/api/statutes/article", params={**params, "article": "99"}).status_code, 404)
        self.assertEqual(anonymous.get("/api/statutes/article", params={**params, "as_of": "07/01/2021"}).status_code, 400)

    def test_contract_check_reads_text_or_a_file(self):
        text = "Bảo hiểm xã hội, bảo hiểm y tế, bảo hiểm thất nghiệp\nThời gian thử việc 30 ngày, lương bằng 80%\n"
        self.assertEqual(self.post(self.client(), "/api/contract/check", {"text": text}).status_code, 401)
        reader = self.client("nhansu", "reader password 1")
        pasted = self.post(reader, "/api/contract/check", {"text": text}).json()
        self.assertTrue(next(i for i in pasted["items"] if i["key"] == "i")["found"])
        self.assertEqual([w["key"] for w in pasted["warnings"]], ["probation_pay"])
        upload = {"filename": "contract.txt", "content_base64": base64.b64encode(text.encode("utf-8")).decode()}
        self.assertEqual(self.post(reader, "/api/contract/check", upload).json()["found"], pasted["found"])
        self.assertEqual(self.post(reader, "/api/contract/check", {"filename": "x.exe", "content_base64": "AAAA"}).status_code, 400)
        self.assertEqual(self.post(reader, "/api/contract/check", {"text": " "}).status_code, 400)

    def test_house_rules_check_needs_the_run_model_and_a_confirmation_and_is_logged(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from test_lookup import synthetic_lookup

        class Checker:
            model, effort, max_calls, calls = "stand-in", "low", 3, 0

            def __init__(self):
                self.ledger = []

            def structured(self, system, prompt, schema, purpose="structured"):
                self.calls += 1
                item = schema["properties"]["findings"]["items"]["properties"]
                cite = item["unit_ids"]["items"]["enum"][:1]
                output = {"findings": [{"clause": i, "verdict": "conflict", "unit_ids": cite, "explanation": "e"} for i in item["clause"]["enum"]]}
                return {"output": output, "usage": {"input_tokens": 40, "output_tokens": 9}, "cost_usd": 0.02, "model": "stand-in"}

        rules = {"text": "Điều 1. Tiền lương\n1. Công ty trả lương bằng tiền mặt mỗi tháng một lần vào ngày cố định.\n"}
        root = Path(self.temp.name) / "statutes"
        root.mkdir()
        lookup = synthetic_lookup(root)
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, statutes=lookup)
        reader = self.client("nhansu", "reader password 1")
        self.assertEqual(reader.get("/api/rules").json()["model"], None)
        self.assertEqual((self.post(reader, "/api/rules/plan", rules).json()["calls"], self.post(reader, "/api/rules/plan", rules).json()["cost_usd"]), (1, None))
        self.assertEqual(self.post(reader, "/api/rules/check", rules | {"confirm": True}).status_code, 503, "no --rules-model, no check")

        checker = Checker()
        AccountStore(self.store.path).create("dev", "Giám sát", "dev", "watch password 1")
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, statutes=lookup, rules=checker)
        reader = self.client("nhansu", "reader password 1")
        self.assertEqual(reader.get("/api/rules").json()["calls_left"], 3)
        self.assertEqual((self.post(reader, "/api/rules/check", rules).status_code, checker.calls), (400, 0))
        result = self.post(reader, "/api/rules/check", rules | {"confirm": True}).json()
        self.assertEqual((result["counts"]["conflict"], checker.calls, result["cost_usd"]), (1, 1, 0.02))
        self.assertTrue(result["clauses"][0]["citations"][0]["text"])
        dev = self.client("dev", "watch password 1")
        self.assertEqual(dev.get("/api/dev/overview").json()["today"]["by_feature"]["rules"], 1)
        self.assertEqual(dev.get("/api/dev/calls").json()["recent"][0]["actor"], "nhansu", "the worker thread keeps who asked")

    def test_public_host_behind_https_proxy_needs_https_origin_and_secure_cookie(self):
        app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, public_hosts=["vlexora.duckdns.org"])
        client = TestClient(app, base_url="https://vlexora.duckdns.org")
        self.clients.append(client)
        login = {"username": "phapche", "password": "review password 1"}
        refused = client.post("/api/auth/login", json=login, headers={"X-Lexora-Token": "t0ken", "Origin": "http://vlexora.duckdns.org"})
        self.assertEqual(refused.status_code, 403, "plain-http origin is refused")
        ok = client.post("/api/auth/login", json=login, headers={"X-Lexora-Token": "t0ken", "Origin": "https://vlexora.duckdns.org"})
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertIn("secure", ok.headers["set-cookie"].lower())
        other = TestClient(app, base_url="https://evil.example")
        self.clients.append(other)
        self.assertEqual(other.get("/").status_code, 403, "unknown hosts are still refused")
        with self.assertRaisesRegex(ValueError, "bare DNS"):
            create_app(self.store, PORT, public_hosts=["https://x.duckdns.org"])

    def test_audit_labels_by_reviewers_score_only_for_admin_and_dev(self):
        from legal_ai.research.audit import AuditStore
        rows = [{"item_id": "R1", "context": "Điều 1", "unit_text": "Câu.", "sentence": "Câu", "norm": "Chủ thể: A"}]
        audit = AuditStore(self.store.path).create("Bảng web", rows, {"R1": {"model": "secret-model", "decision": "rejected", "automatic": "context"}}, "vu")
        reader, vu, admin = self.client("nhansu", "reader password 1"), self.client("phapche", "review password 1"), self.client("admin", "admin password 1")
        self.assertEqual(reader.get("/api/audit").status_code, 403)
        workspace = vu.get("/api/audit/set", params={"id": audit["id"]})
        self.assertNotIn("secret-model", workspace.text)
        self.assertEqual(self.post(vu, "/api/audit/label", {"set_id": audit["id"], "item_id": "R1", "label": "sai"}).json()["label"], "sai")
        self.assertEqual(vu.get("/api/audit/score", params={"id": audit["id"], "source": "phapche"}).status_code, 403, "annotators never see the key")
        score = admin.get("/api/audit/score", params={"id": audit["id"], "source": "phapche"}).json()
        self.assertEqual(score["by_model"]["secret-model"]["rejected"]["labels"], {"sai": 1})
        self.assertEqual(vu.get("/api/audit/sheet.csv", params={"id": audit["id"], "source": "admin"}).status_code, 403)
        self.assertIn("sai", vu.get("/api/audit/sheet.csv", params={"id": audit["id"], "source": "phapche"}).text)

    def test_static_build_token_headers_spa_fallback_and_no_escape(self):
        anonymous = self.client()
        page = anonymous.get("/")
        self.assertIn('content="t0ken"', page.text)
        self.assertIn("frame-ancestors 'none'", page.headers["content-security-policy"])
        self.assertEqual(page.headers["cache-control"], "no-store")
        self.assertEqual(page.headers["x-content-type-options"], "nosniff")
        asset = anonymous.get("/_app/immutable/start.js")
        self.assertEqual(asset.headers["content-type"], "text/javascript; charset=utf-8")
        self.assertIn("immutable", asset.headers["cache-control"])
        self.assertIn('content="t0ken"', anonymous.get("/drafts/123").text)
        (Path(self.temp.name) / "secret.txt").write_text("secret", encoding="utf-8")
        self.assertNotIn("secret", anonymous.get("/../secret.txt").text)
        self.assertNotIn("secret", anonymous.get("/%2e%2e/secret.txt").text)
        self.assertEqual(anonymous.get("/api/unknown").status_code, 404)

    def test_missing_build_explains_how_to_build(self):
        client = TestClient(create_app(self.store, PORT, token="t0ken"), base_url=BASE)
        self.clients.append(client)
        self.assertEqual(client.get("/").status_code, 503)

    def test_loopback_gates(self):
        client = self.client("phapche", "review password 1")
        self.assertEqual(client.get("/api/state", headers={"Host": "evil.example"}).status_code, 403)
        self.assertEqual(self.post(client, "/api/prepare", {"title": "x", "text": SOURCE}, headers={}).status_code, 403)
        self.assertEqual(self.post(client, "/api/prepare", {"title": "x", "text": SOURCE},
                                   headers={"X-Lexora-Token": "t0ken", "Origin": "https://example.invalid"}).status_code, 403)
        wrong_type = client.post("/api/prepare", content=b"title=x", headers={"X-Lexora-Token": "t0ken", "Content-Type": "text/plain"})
        self.assertEqual(wrong_type.json(), {"error": "Expected application/json"})
        too_big = client.post("/api/prepare", content=b"{}", headers={"X-Lexora-Token": "t0ken", "Content-Type": "application/json", "Content-Length": "999999999"})
        self.assertEqual(too_big.status_code, 400)

    def test_login_logout_and_session_cookie(self):
        anonymous = self.client()
        self.assertEqual(anonymous.get("/api/state").status_code, 401)
        self.assertEqual(anonymous.get("/api/auth/me").status_code, 401)
        refused = self.post(anonymous, "/api/auth/login", {"username": "phapche", "password": "wrong password"})
        self.assertEqual(refused.status_code, 401)
        ok = self.post(anonymous, "/api/auth/login", {"username": "phapche", "password": "review password 1"})
        cookie = ok.headers["set-cookie"].lower()
        for part in ("httponly", "samesite=strict", "path=/"):
            self.assertIn(part, cookie)
        self.assertEqual(anonymous.get("/api/auth/me").json()["role"], "reviewer")
        self.assertEqual(self.post(anonymous, "/api/auth/logout", {}).status_code, 200)
        self.assertEqual(anonymous.get("/api/auth/me").status_code, 401)

    def test_reader_sees_published_bases_only_and_cannot_review_or_manage(self):
        published = self.publish(self.client("phapche", "review password 1"))
        reviewer = self.clients[-1]
        self.prepare(reviewer, target={"mode": "new", "name": "Kho nháp", "data_class": "private"}, title="Nháp")
        reader = self.client("nhansu", "reader password 1")
        state = reader.get("/api/state").json()
        self.assertEqual(state["drafts"], [])
        self.assertEqual([k["name"] for k in state["knowledge_bases"]], ["Kho HTTP"])
        self.assertEqual(state["account"]["role"], "reader")
        self.assertEqual(reader.get("/api/kb", params={"id": published["kb_id"]}).status_code, 200)
        for path, body in (("/api/prepare", {"title": "x", "text": SOURCE}), ("/api/draft/review", {"draft_id": "d", "decision": "approve"}),
                           ("/api/publish", {"draft_id": "d", "reason": "r"}), ("/api/users", {"username": "x", "display_name": "x", "role": "admin", "password": "long password 1"})):
            self.assertEqual(self.post(reader, path, body).status_code, 403, path)
        self.assertEqual(reader.get("/api/sources").status_code, 403)
        self.assertEqual(reader.get("/api/users").status_code, 403)
        viewer = reader.get("/viewer", params={"revision": published["revision"]})
        self.assertEqual(viewer.status_code, 200)
        self.assertNotIn("</script><script>alert(1)</script>", viewer.text)
        self.assertIn('id="lexora-glossary"', viewer.text)
        structure = reader.get("/structure.html", params={"revision": published["revision"]})
        self.assertEqual(structure.status_code, 200)
        self.assertIn(f'href="/viewer?revision={published["revision"]}"', structure.text)
        self.assertNotIn("<!--LEXORA_TERMS-->", structure.text)
        self.assertEqual(self.client().get("/viewer", params={"revision": published["revision"]}, follow_redirects=False).status_code, 303)

    def test_readers_get_the_published_graph_of_a_base(self):
        published = self.publish(self.client("phapche", "review password 1"))
        reader = self.client("nhansu", "reader password 1")
        graph = reader.get("/api/kb/graph", params={"id": published["kb_id"]}).json()
        self.assertEqual(graph["revision"], published["revision"])
        kinds = {n["kind"] for n in graph["graph"]["nodes"]}
        self.assertTrue({"NormClaim", "LegalUnit", "Evidence"} <= kinds)
        self.assertEqual(self.client().get("/api/kb/graph", params={"id": published["kb_id"]}).status_code, 401)
        self.assertEqual(reader.get("/api/kb/graph", params={"id": "missing"}).status_code, 400)

    def test_cached_views_follow_reviews_publishes_and_new_run_folders(self):
        runs = Path(self.temp.name) / "runs"
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, experiments_dir=runs)
        vu, reader = self.client("phapche", "review password 1"), self.client("nhansu", "reader password 1")
        self.assertEqual(vu.get("/api/experiments/kb").json()["runs"], [])
        draft = self.prepare(vu).json()
        shown = vu.get("/api/draft", params={"id": draft["id"]})
        self.assertEqual(shown.headers["content-type"], "application/json")
        self.assertEqual(shown.json(), json.loads(json.dumps(self.store.draft_view(draft["id"]))))
        self.post(vu, "/api/draft/review", {"draft_id": draft["id"], "item_id": draft["claims"][0]["id"], "decision": "approve"})
        [row] = vu.get("/api/state").json()["drafts"]
        self.assertEqual((row["decided"], row["claims"]), (1, len(draft["claims"])))
        self.approve_all(vu, draft)
        first = self.post(vu, "/api/publish", {"draft_id": draft["id"], "reason": "Đối chiếu"}).json()
        self.assertEqual(vu.get("/api/state").json()["drafts"][0]["status"], "merged")
        self.assertEqual(reader.get("/api/kb/graph", params={"id": first["kb_id"]}).json()["revision"], first["revision"])
        merge = {"mode": "merge", "kb_id": first["kb_id"]}
        second_draft = self.prepare(vu, SOURCE.replace("Điều 1.", "Điều 2."), merge, "y").json()
        self.approve_all(vu, second_draft)
        second = self.post(vu, "/api/publish", {"draft_id": second_draft["id"], "reason": "Đối chiếu"}).json()
        [kb] = reader.get("/api/state").json()["knowledge_bases"]
        self.assertEqual((kb["current_revision"], kb["revisions"], kb["documents"]), (second["revision"], 2, 2))
        self.assertEqual(kb["approved_claims"], second["summary"]["approved_claims"])
        graph = reader.get("/api/kb/graph", params={"id": first["kb_id"]}).json()
        self.assertEqual(graph["revision"], second["revision"], "a new publish is served at once")
        self.assertEqual(len([n for n in graph["graph"]["nodes"] if n["kind"] == "Document"]), 2)

        sys.path.insert(0, str(ROOT / "tests"))
        from test_kb_run import LAW, StandIn
        from test_retrieval_run import bundle
        from legal_ai.evaluation import kb_run
        _, units, _ = bundle(Path(self.temp.name) / "bundle", {"syn": LAW})
        kb_run.start(Path(self.temp.name) / "bundle", runs / "kb-a", "stand-in", "medium")
        kb_run.extract(units, StandIn(), runs / "kb-a")
        kb_run.materialize(units, runs / "kb-a")
        [run] = vu.get("/api/experiments/kb").json()["runs"]
        self.assertEqual((run["run"], run["dk3_claims"]), ("kb-a", 6))
        (runs / "kb-a" / "report.json").write_text(json.dumps({"dk3_claims": 7, "dk4_claims": 3}), encoding="utf-8")
        self.assertEqual(vu.get("/api/experiments/kb").json()["runs"][0]["dk3_claims"], 7, "a changed run file is read again")

    def test_main_run_view_trims_the_results_and_the_generation_noise(self):
        from legal_ai.ops import report
        runs = Path(self.temp.name) / "runs"
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, experiments_dir=runs)
        vu = self.client("phapche", "review password 1")
        self.assertIsNone(vu.get("/api/experiments/main").json()["main"])
        conditions = ("DK1", "DK2", "DK3", "DK4")
        pair = {"pair": "DK1:DK2", "family": "main", "difference": 0.5, "ci95": [0.1, 0.9], "p_value": 0.01, "p_holm": 0.04, "wins": 1}
        (runs / report.MAIN_RUN).mkdir(parents=True)
        (runs / report.MAIN_RUN / "results.json").write_text(json.dumps({
            "note": "T19", "held_out": {"lookup": 2},
            "tables": {"lookup": {"judge.correctness": {"DK1": 0.5, "DK2": 1.0, "DK3": 1.0, "DK4": 1.0, "scored": {c: 2 for c in conditions}}}},
            "paired": {"lookup": {"judge.correctness": {"comparisons": [pair, {**pair, "pair": "DK1:DK3", "family": "exploratory"}]}}}}), encoding="utf-8")
        view = vu.get("/api/experiments/main").json()["main"]
        [metric] = view["scopes"][0]["metrics"]
        self.assertEqual((view["scopes"][0]["id"], metric["values"]["DK2"], view["noise"]), ("lookup", 1.0, None))
        self.assertEqual(metric["pairs"], [{k: pair[k] for k in ("pair", "difference", "ci95", "p_value", "p_holm")}], "main pairs only")
        (runs / report.MAIN_NOISE).mkdir()
        by_label = {c: {"mean_first": 0.5, "mean_second": 1.0, "changed": 1} for c in conditions}
        (runs / report.MAIN_NOISE / "noise.json").write_text(json.dumps({"scopes": {"lookup": {"judge.correctness": {
            "noise": {"noise": {"generation": {"by_label": by_label}}},
            "mean_of_two": {"runs": {c: {"mean": 0.75} for c in conditions}, "comparisons": [pair]}}}}}), encoding="utf-8")
        [noise] = vu.get("/api/experiments/main").json()["main"]["noise"]["scopes"]["lookup"]
        self.assertEqual((noise["first"]["DK1"], noise["second"]["DK4"], noise["changed"]["DK3"], noise["mean"]["DK2"]), (0.5, 1.0, 1, 0.75))
        self.assertEqual(self.client("nhansu", "reader password 1").get("/api/experiments/main").status_code, 403, "readers do not see results")

    def test_chats_are_private_to_their_account(self):
        published = self.publish(self.client("phapche", "review password 1"))
        reader = self.client("nhansu", "reader password 1")
        session = self.post(reader, "/api/chat/start", {"kb_ids": [published["kb_id"]]}).json()
        answer = self.post(reader, "/api/chat/ask", {"session_id": session["id"], "question": "thông báo kết quả thử việc"}).json()
        self.assertEqual(answer["status"], "sources_found")
        self.assertEqual([s["id"] for s in reader.get("/api/state").json()["chat_sessions"]], [session["id"]])
        other = self.client("admin", "admin password 1")
        self.assertEqual(other.get("/api/state").json()["chat_sessions"], [])
        self.assertEqual(other.get("/api/chat/session", params={"id": session["id"]}).status_code, 404)
        self.assertEqual(self.post(other, "/api/chat/ask", {"session_id": session["id"], "question": "x"}).status_code, 404)

    def test_chat_export_is_a_docx_for_the_owner_with_every_quote(self):
        import io, zipfile
        published = self.publish(self.client("phapche", "review password 1"))
        reader, other = self.client("nhansu", "reader password 1"), self.client("admin", "admin password 1")
        session = self.post(reader, "/api/chat/start", {"kb_ids": [published["kb_id"]]}).json()
        answer = self.post(reader, "/api/chat/ask", {"session_id": session["id"], "question": "thông báo kết quả thử việc"}).json()
        self.assertEqual(other.get("/api/chat/export", params={"id": session["id"]}).status_code, 404)
        exported = reader.get("/api/chat/export", params={"id": session["id"]})
        self.assertEqual(exported.status_code, 200, exported.text)
        self.assertIn('attachment; filename="lexora-hoi-dap-', exported.headers["content-disposition"])
        body = zipfile.ZipFile(io.BytesIO(exported.content)).read("word/document.xml").decode("utf-8")
        self.assertIn(f"{vietnam_now(answer['created_at']):%H:%M %d/%m/%Y}", body)
        self.assertNotIn(" UTC", body)
        for text in ("Câu hỏi 1: thông báo kết quả thử việc", "không phải ý kiến tư vấn pháp lý", answer["citations"][0]["evidence"]["quote"]):
            self.assertIn(text, body)

    def test_chat_rename_hide_source_and_suggestions_follow_ownership(self):
        published = self.publish(self.client("phapche", "review password 1"))
        reader, other = self.client("nhansu", "reader password 1"), self.client("admin", "admin password 1")
        kept = self.post(reader, "/api/chat/start", {"kb_ids": [published["kb_id"]]}).json()
        session = self.post(reader, "/api/chat/start", {"kb_ids": [published["kb_id"]]}).json()
        answer = self.post(reader, "/api/chat/ask", {"session_id": session["id"], "question": "thông báo kết quả thử việc"}).json()
        listed = {s["id"]: s for s in reader.get("/api/state").json()["chat_sessions"]}
        self.assertEqual(listed[session["id"]]["title"], "thông báo kết quả thử việc")
        self.assertIsNone(listed[kept["id"]]["title"])
        # Other accounts can neither rename, hide, read sources of, nor see the conversation.
        self.assertEqual(self.post(other, "/api/chat/rename", {"session_id": session["id"], "title": "x"}).status_code, 404)
        self.assertEqual(self.post(other, "/api/chat/hide", {"session_id": session["id"]}).status_code, 404)
        self.assertEqual(other.get("/api/chat/source", params={"session_id": session["id"], "turn": 0, "citation": "C1"}).status_code, 404)
        self.assertEqual(self.post(reader, "/api/chat/rename", {"session_id": session["id"], "title": "x", "extra": 1}).status_code, 400)
        renamed = self.post(reader, "/api/chat/rename", {"session_id": session["id"], "title": "Thử việc"})
        self.assertEqual(renamed.json(), {"id": session["id"], "title": "Thử việc", "custom_title": True})
        self.assertEqual(reader.get("/api/chat/session", params={"id": session["id"]}).json()["title"], "Thử việc")
        source = reader.get("/api/chat/source", params={"session_id": session["id"], "turn": 0, "citation": answer["citations"][0]["id"]}).json()
        self.assertEqual(source["text"][source["start"]:source["end"]], source["quote"])
        self.assertEqual(reader.get("/api/chat/source", params={"session_id": session["id"], "turn": 5, "citation": "C1"}).status_code, 400)
        suggestions = reader.get("/api/chat/suggestions", params={"kb": [published["kb_id"]]})
        self.assertEqual(suggestions.status_code, 200)
        self.assertIsInstance(suggestions.json()["suggestions"], list)
        self.assertEqual(reader.get("/api/chat/suggestions").status_code, 400)
        self.assertEqual(self.client().get("/api/chat/suggestions", params={"kb": [published["kb_id"]]}).status_code, 401)
        # Hiding removes it from the owner's list and every chat route, but the record stays in the store.
        self.assertEqual(self.post(reader, "/api/chat/hide", {"session_id": session["id"]}).json(), {"hidden": session["id"]})
        self.assertEqual([s["id"] for s in reader.get("/api/state").json()["chat_sessions"]], [kept["id"]])
        self.assertEqual(reader.get("/api/chat/session", params={"id": session["id"]}).status_code, 404)
        self.assertEqual(self.post(reader, "/api/chat/ask", {"session_id": session["id"], "question": "thử việc"}).status_code, 404)
        self.assertEqual(self.post(reader, "/api/chat/rename", {"session_id": session["id"], "title": "y"}).status_code, 404)
        with self.store.connect() as db:
            body = json.loads(db.execute("SELECT body FROM chat_sessions WHERE id=?", (session["id"],)).fetchone()[0])
        self.assertEqual(len(body["turns"]), 1)

    def test_publish_records_the_signed_in_reviewer_and_detects_stale_drafts(self):
        reviewer = self.client("phapche", "review password 1")
        draft = self.prepare(reviewer).json()
        self.assertEqual(self.post(reviewer, "/api/publish", {"draft_id": draft["id"], "reason": "t"}).status_code, 400)
        self.approve_all(reviewer, draft)
        published = self.post(reviewer, "/api/publish", {"draft_id": draft["id"], "reason": "Đối chiếu"}).json()
        revision = reviewer.get("/api/kb", params={"id": published["kb_id"]}).json()["revisions"][0]
        self.assertEqual(revision["reviewer"], "Pháp chế (phapche)")
        self.assertEqual(self.post(reviewer, "/api/publish", {"draft_id": "x", "reviewer": "someone else", "reason": "t"}).status_code, 400)
        viewer = reviewer.get("/viewer", params={"revision": published["revision"]}).text
        self.assertNotIn("</script><script>alert(1)</script>", viewer)
        self.assertIn('id="lexora-glossary"', viewer)
        merge = {"mode": "merge", "kb_id": published["kb_id"]}
        stale = self.prepare(reviewer, SOURCE.replace("Điều 1.", "Điều 2."), merge, "x").json()
        fresh = self.prepare(reviewer, SOURCE.replace("Điều 1.", "Điều 3."), merge, "y").json()
        for d in (stale, fresh):
            self.approve_all(reviewer, d)
        self.assertEqual(self.post(reviewer, "/api/publish", {"draft_id": fresh["id"], "reason": "t"}).status_code, 200)
        conflict = self.post(reviewer, "/api/publish", {"draft_id": stale["id"], "reason": "t"})
        self.assertEqual((conflict.status_code, conflict.json()["code"]), (409, "base_changed"))
        self.assertEqual(self.post(reviewer, "/api/prepare", {"title": "x", "text": SOURCE, "extraction": "llm"}).json()["error"],
                         "Chưa bật model tách quy phạm cho phiên chạy này")

    def test_admin_manages_accounts(self):
        admin = self.client("admin", "admin password 1")
        created = self.post(admin, "/api/users", {"username": "moi", "display_name": "Người mới", "role": "reader", "password": "new user password"})
        self.assertEqual(created.status_code, 200, created.text)
        self.assertIn("moi", [a["username"] for a in admin.get("/api/users").json()["accounts"]])
        self.assertNotIn("password", created.json())
        promoted = self.post(admin, "/api/users/update", {"id": created.json()["id"], "role": "reviewer"})
        self.assertEqual(promoted.json()["role"], "reviewer")
        me = admin.get("/api/auth/me").json()
        self.assertEqual(self.post(admin, "/api/users/update", {"id": me["id"], "active": False}).status_code, 400)
        self.assertEqual(self.post(admin, "/api/users", {"username": "x", "display_name": "x", "role": "reader", "password": "short"}).status_code, 400)
        reviewer = self.client("phapche", "review password 1")
        self.assertEqual(reviewer.get("/api/users").status_code, 403)

    def test_research_corpus_from_files_and_confirmed_vbpl_fetches(self):
        reader = self.client("nhansu", "reader password 1")
        self.assertEqual(reader.get("/api/corpora").status_code, 403)
        self.assertEqual(self.post(reader, "/api/corpora", {"name": "x"}).status_code, 403)
        reviewer = self.client("phapche", "review password 1")
        listing = reviewer.get("/api/corpora").json()
        self.assertEqual((listing["corpora"], listing["vbpl_enabled"], listing["catalog"]), ([], False, None))
        corpus = self.post(reviewer, "/api/corpora", {"name": "Lao động", "description": "thử"}).json()
        upload = {"corpus_id": corpus["id"], "filename": "luat.txt", "content_base64": base64.b64encode(SOURCE.encode("utf-8")).decode()}
        added = self.post(reviewer, "/api/corpus/file", upload)
        self.assertEqual(added.status_code, 200, added.text)
        self.assertEqual((added.json()["document_id"], added.json()["added_by"]), ("luat", "phapche"))
        self.assertEqual(self.post(reviewer, "/api/corpus/file", dict(upload, content_base64="not base64!")).status_code, 400)
        refused = self.post(reviewer, "/api/corpus/vbpl", {"corpus_id": corpus["id"], "reference": "139264", "confirm": True})
        self.assertIn("--allow-vbpl", refused.json()["error"])
        self.assertEqual(reviewer.get("/api/catalog/search", params={"q": "lao động"}).status_code, 400)
        version = self.post(reviewer, "/api/corpus/freeze", {"corpus_id": corpus["id"], "note": "v1"}).json()
        self.assertEqual((version["number"], version["document_count"]), (1, 1))
        detail = reviewer.get("/api/corpus", params={"id": corpus["id"]}).json()
        self.assertEqual((len(detail["documents"]), detail["changed_since_version"]), (1, False))
        units = reviewer.get("/api/corpus/document", params={"id": added.json()["id"]}).json()["units"]
        self.assertEqual(units[0]["unit_id"], "luat/article-1")
        too_big = self.post(reviewer, "/api/corpus/file", dict(upload, content_base64="A" * (30 * 1024 * 1024)))
        self.assertEqual(too_big.status_code, 400)

    def test_vbpl_fetch_needs_the_run_flag_and_a_confirmation(self):
        raw = json.dumps({"success": True, "data": {"id": "139264", "documentContent": {"content": "<p>Điều 1. Phạm vi giả định</p><p>Nội dung giả định.</p>"}}},
                         ensure_ascii=False).encode("utf-8")
        snapshot = Path(self.temp.name) / "document.json"
        snapshot.write_bytes(raw)
        manifest = {"source_sha256": digest(raw), "site_url": "https://vbpl.vn/van-ban/chi-tiet/139264", "accessed_at": "2026-11-07T00:00:00+00:00",
                    "local_path": str(snapshot), "metadata": {"vbpl_id": "139264", "doc_num": "45/2019/GD", "title": "Bộ luật Giả định", "is_translation": False}}
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, vbpl_dir=Path(self.temp.name) / "vbpl")
        reviewer = self.client("phapche", "review password 1")
        corpus = self.post(reviewer, "/api/corpora", {"name": "Có vbpl"}).json()
        self.assertTrue(reviewer.get("/api/corpora").json()["vbpl_enabled"])
        with mock.patch("legal_ai.web.app.fetch_document", return_value=manifest) as fetch:
            unconfirmed = self.post(reviewer, "/api/corpus/vbpl", {"corpus_id": corpus["id"], "reference": "139264"})
            self.assertEqual((unconfirmed.status_code, fetch.call_count), (400, 0), "no network call before the reviewer confirms")
            added = self.post(reviewer, "/api/corpus/vbpl", {"corpus_id": corpus["id"], "reference": "https://vbpl.vn/van-ban/chi-tiet/139264", "confirm": True})
        self.assertEqual(added.status_code, 200, added.text)
        self.assertEqual((added.json()["document_id"], added.json()["source_kind"]), ("45-2019-gd", "vbpl"))
        fetch.assert_called_once()

    def test_import_chosen_articles_from_vbpl_and_files_into_a_base(self):
        law = ("Chương I\nCHUNG\nĐiều 1. Phạm vi\nVăn bản giả định quy định về thử việc.\n"
               "Chương II\nTHỬ VIỆC\nĐiều 2. Thử việc\n1. Người lao động phải thông báo kết quả thử việc cho người sử dụng lao động.\n"
               "Điều 3. Sửa đổi luật giả định\n1. Sửa khoản 1:\n1. Nội dung mới.\n1. Nội dung khác.\n")
        content = "".join(f"<p>{line}</p>" for line in law.splitlines())
        raw = json.dumps({"success": True, "data": {"id": "139264", "documentContent": {"content": content}}}, ensure_ascii=False).encode("utf-8")
        folder = Path(self.temp.name) / "vbpl" / "139264" / digest(raw)
        folder.mkdir(parents=True)
        (folder / "document.json").write_bytes(raw)
        manifest = {"vbpl_id": "139264", "source_sha256": digest(raw), "site_url": "https://vbpl.vn/van-ban/chi-tiet/139264", "accessed_at": "2026-11-07T00:00:00+00:00",
                    "local_path": str(folder / "document.json"), "metadata": {"vbpl_id": "139264", "doc_num": "45/2019/GD", "title": "Bộ luật Giả định", "is_translation": False}}
        (folder / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
        reviewer = self.client("phapche", "review password 1")
        refused = self.post(reviewer, "/api/import/vbpl", {"reference": "139264", "confirm": True})
        self.assertIn("--allow-vbpl", refused.json()["error"])
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, vbpl_dir=Path(self.temp.name) / "vbpl")
        reviewer = self.client("phapche", "review password 1")
        with mock.patch("legal_ai.web.app.fetch_document", return_value=manifest) as fetch:
            self.assertEqual((self.post(reviewer, "/api/import/vbpl", {"reference": "139264"}).status_code, fetch.call_count), (400, 0))
            found = self.post(reviewer, "/api/import/vbpl", {"reference": "139264", "confirm": True}).json()
        self.assertEqual([(a["heading"], a["blocked"]) for a in found["articles"]], [("Điều 1. Phạm vi", False), ("Điều 2. Thử việc", False), ("Điều 3. Sửa đổi luật giả định", True)])
        target = {"mode": "new", "name": "Kho vbpl", "data_class": "public"}
        body = {"vbpl_id": "139264", "source_sha256": found["source_sha256"], "article_ids": [found["articles"][1]["id"]], "target": target}
        draft = self.post(reviewer, "/api/prepare-vbpl", body)
        self.assertEqual(draft.status_code, 200, draft.text)
        self.assertEqual((draft.json()["title"], draft.json()["document"]["source_url"]), ("Bộ luật Giả định (Điều 2)", "https://vbpl.vn/van-ban/chi-tiet/139264"))
        self.assertIn("lồng nhau", self.post(reviewer, "/api/prepare-vbpl", body | {"article_ids": [found["articles"][2]["id"]]}).json()["error"])
        self.assertIn("Không tìm thấy bản chụp", self.post(reviewer, "/api/prepare-vbpl", body | {"source_sha256": "0" * 64}).json()["error"])
        import io, zipfile
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            paragraphs = "".join(f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in SOURCE.splitlines())
            archive.writestr("word/document.xml", f'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{paragraphs}</w:body></w:document>')
        upload = {"filename": "luat.docx", "content_base64": base64.b64encode(buffer.getvalue()).decode(), "title": "Tệp DOCX", "synthetic": True,
                  "target": {"mode": "new", "name": "Kho tệp", "data_class": "private"}}
        made = self.post(reviewer, "/api/prepare-file", upload)
        self.assertEqual(made.status_code, 200, made.text)
        self.assertEqual(made.json()["title"], "Tệp DOCX")

    def test_recheck_a_base_document_on_vbpl_needs_a_reviewer_the_flag_and_a_confirmation(self):
        law = "Điều 1. Thử việc\n1. Người lao động phải thông báo kết quả thử việc cho người sử dụng lao động.\n"
        url = "https://vbpl.vn/van-ban/chi-tiet/139264"
        draft = self.store.prepare("Bộ luật Giả định (Điều 1)", law, False, url, target={"mode": "new", "name": "Kho vbpl", "data_class": "public"})
        self.store.publish(draft["id"], "phapche", "Đối chiếu", decisions={n["id"]: "approve" for n in draft["graph"]["nodes"] if n["kind"] == "NormClaim"})
        kb = self.store.knowledge_bases()[0]["id"]
        document = self.store.knowledge_base(kb)["documents"][0]["document_id"]
        changed = law.replace("thông báo", "thông báo bằng văn bản")
        raw = json.dumps({"success": True, "data": {"id": "139264", "documentContent": {"content": "".join(f"<p>{line}</p>" for line in changed.splitlines())}}}, ensure_ascii=False).encode("utf-8")
        snapshot = Path(self.temp.name) / "document.json"
        snapshot.write_bytes(raw)
        manifest = {"source_sha256": digest(raw), "site_url": url, "local_path": str(snapshot),
                    "metadata": {"vbpl_id": "139264", "is_translation": False, "effect_status": {"code": "HHL", "name": "Hết hiệu lực toàn bộ"}, "effective_to": "2026-12-01"}}
        body = {"kb_id": kb, "document_id": document, "confirm": True}
        reviewer = self.client("phapche", "review password 1")
        self.assertIn("--allow-vbpl", self.post(reviewer, "/api/kb/recheck", body).json()["error"])
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, vbpl_dir=Path(self.temp.name) / "vbpl")
        reviewer, reader = self.client("phapche", "review password 1"), self.client("nhansu", "reader password 1")
        with mock.patch("legal_ai.web.app.fetch_document", return_value=manifest) as fetch:
            self.assertEqual(self.post(reader, "/api/kb/recheck", body).status_code, 403)
            self.assertEqual(self.post(reviewer, "/api/kb/recheck", body | {"confirm": False}).status_code, 400)
            self.assertEqual(fetch.call_count, 0)
            result = self.post(reviewer, "/api/kb/recheck", body)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(fetch.call_args.args[0], "139264")
        self.assertEqual((result.json()["ended"], result.json()["actor"], len(result.json()["claims"]) > 0), (True, "phapche", True))
        self.assertEqual(reader.get("/api/kb", params={"id": kb}).json()["source_checks"][document]["effect_status"], "Hết hiệu lực toàn bộ")

    def test_ocr_needs_a_reviewer_and_a_local_engine_and_returns_text_to_proofread(self):
        body = {"filename": "scan.png", "content_base64": base64.b64encode(b"image bytes").decode()}
        reviewer, reader = self.client("phapche", "review password 1"), self.client("nhansu", "reader password 1")
        self.assertEqual(self.post(reader, "/api/ocr", body).status_code, 403)
        with mock.patch("legal_ai.ingestion.ocr.engine", return_value=None):
            self.assertEqual(reviewer.get("/api/corpora").json()["ocr_engine"], None)
            self.assertIn("Tesseract", self.post(reviewer, "/api/ocr", body).json()["error"])
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build)
        reviewer = self.client("phapche", "review password 1")
        read = {"version": "ocr-v1", "engine": "Tesseract 5 (vie)", "pages": [], "text": "Điều 1. Thử việc\n"}
        with mock.patch("legal_ai.ingestion.ocr.engine", return_value="Tesseract 5 (vie)"), mock.patch("legal_ai.ingestion.ocr.ocr", return_value=read) as run:
            self.assertEqual(reviewer.get("/api/corpora").json()["ocr_engine"], "Tesseract 5 (vie)")
            self.assertEqual(self.post(reviewer, "/api/ocr", body | {"content_base64": "%%%"}).status_code, 400)
            self.assertEqual(self.post(reviewer, "/api/ocr", body).json(), read)
        self.assertEqual(run.call_args.args, ("scan.png", b"image bytes"))

    def test_a_document_read_by_ocr_keeps_that_note_once_published(self):
        reviewer = self.client("phapche", "review password 1")
        note = {"engine": "Tesseract 5 (vie)", "pages": 2, "mean_confidence": 91.5, "min_confidence": 78.0}
        target = {"mode": "new", "name": "Kho OCR", "data_class": "public"}
        bad = self.post(reviewer, "/api/prepare", {"title": "Scan", "text": SOURCE, "target": target, "ocr": note | {"pages": 0}})
        self.assertEqual(bad.status_code, 400)
        draft = self.post(reviewer, "/api/prepare", {"title": "Scan", "text": SOURCE, "target": target, "ocr": note}).json()
        self.approve_all(reviewer, draft)
        published = self.post(reviewer, "/api/publish", {"draft_id": draft["id"], "reason": "Đã soát từng trang"}).json()
        kb = reviewer.get("/api/kb", params={"id": published["kb_id"]}).json()
        self.assertEqual([d["capture"] for d in kb["documents"]], [{"method": "ocr"} | note])
        typed = self.publish(reviewer)
        self.assertEqual([d["capture"] for d in reviewer.get("/api/kb", params={"id": typed["kb_id"]}).json()["documents"]], [None])

    def _frozen_corpus(self, client):
        corpus = self.post(client, "/api/corpora", {"name": "Câu hỏi"}).json()
        self.post(client, "/api/corpus/file", {"corpus_id": corpus["id"], "filename": "luat.txt", "content_base64": base64.b64encode(SOURCE.encode("utf-8")).decode()})
        return self.post(client, "/api/corpus/freeze", {"corpus_id": corpus["id"]}).json()

    def test_question_sets_flow_across_two_machines(self):
        reader = self.client("nhansu", "reader password 1")
        self.assertEqual(reader.get("/api/question-sets").status_code, 403)
        vu = self.client("phapche", "review password 1")
        version = self._frozen_corpus(vu)
        listing = vu.get("/api/question-sets").json()
        self.assertEqual(([v["id"] for v in listing["versions"]], listing["proposal_model"]), ([version["id"]], None))
        qset = self.post(vu, "/api/question-sets", {"name": "Bộ 1", "corpus_version_id": version["id"]}).json()
        question = self.post(vu, "/api/question-set/question", {"set_id": qset["id"], "text": "Người lao động phải thông báo gì?"}).json()
        refused = self.post(vu, "/api/question-set/propose", {"set_id": qset["id"], "question_id": question["id"], "confirm": True})
        self.assertIn("--approve-claude", refused.json()["error"])
        unit = "luat/article-1/clause-1"
        self.assertEqual(vu.get("/api/question-set/candidates", params={"set_id": qset["id"], "q": "thông báo kết quả thử việc"}).json()["candidates"][0]["unit_id"], unit)
        self.assertEqual(vu.get("/api/question-set/outline", params={"set_id": qset["id"]}).json()["articles"][0]["heading"], "Điều 1. Ví dụ tổng hợp, không phải luật thật")
        label = {"set_id": qset["id"], "question_id": question["id"], "fields": {"question_type": "lookup", "expected_status": "answer", "relevant_unit_ids": [unit]}}
        self.assertEqual(self.post(vu, "/api/question-set/label", label).status_code, 400, "mode first")
        self.post(vu, "/api/question-set/mode", {"set_id": qset["id"], "show_proposals": False})
        self.assertEqual(self.post(vu, "/api/question-set/label", label).status_code, 200)
        pack = vu.get("/api/question-set/pack", params={"id": qset["id"]})
        self.assertIn("attachment", pack.headers["content-disposition"])

        # Kha's machine: a separate store and app.
        other = ReviewStore(Path(self.temp.name) / "kha.sqlite")
        AccountStore(other.path).create("kha", "Kha", "reviewer", "review password 2")
        self.app = create_app(other, PORT, token="t0ken", frontend_dir=self.build)
        kha = self.client("kha", "review password 2")
        self.assertEqual(self.post(kha, "/api/question-sets/import-pack", {"pack": pack.json()}).json()["questions"], 1)
        self.post(kha, "/api/question-set/mode", {"set_id": qset["id"], "show_proposals": False})
        self.assertEqual(self.post(kha, "/api/question-set/label", label).status_code, 200)
        labels = kha.get("/api/question-set/labels", params={"id": qset["id"]}).json()

        # Back on Vũ's machine: compare, adjudicate, freeze, download.
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build)
        vu = self.client("phapche", "review password 1")
        self.assertEqual(self.post(vu, "/api/question-set/import-labels", {"labels": labels}).json()["labels"], 1)
        report = vu.get("/api/question-set/compare", params={"id": qset["id"], "other": "kha"}).json()
        self.assertEqual((report["labelled_by_both"], report["items"][0]["agree"]), (1, True))
        freeze = {"set_id": qset["id"], "other": "kha", "held_out": 0.5}
        self.assertIn("chưa chốt", self.post(vu, "/api/question-set/freeze", freeze).json()["error"])
        self.post(vu, "/api/question-set/adjudicate", label | {"note": ""})
        self.assertEqual(self.post(vu, "/api/question-set/freeze", freeze).status_code, 200)
        frozen = vu.get("/api/question-set/frozen", params={"id": qset["id"]}).json()
        self.assertEqual(frozen["questions"][0]["relevant_unit_ids"], [unit])

    def test_gold_agreement_sample_bulk_finalise_and_file_on_one_shared_store(self):
        AccountStore(self.store.path).create("kha", "Kha", "reviewer", "review password 2")
        vu, kha, reader = self.client("phapche", "review password 1"), self.client("kha", "review password 2"), self.client("nhansu", "reader password 1")
        version = self._frozen_corpus(vu)
        made = self.post(vu, "/api/gold", {"name": "Gold mẫu", "corpus_version_id": version["id"], "articles": ["luat/article-1"]}).json()
        first, second = [i["key"] for i in kha.get("/api/gold/set", params={"id": made["id"]}).json()["items"]]
        duty = {"modality": "obligation", "modality_cue": "phải", "slots": {"actor": "Người lao động", "action": "thông báo"}}
        right = {"modality": "entitlement", "modality_cue": "có quyền", "slots": {"actor": "Người lao động", "action": "nghỉ việc"}}
        for key, norms in ((first, [duty]), (second, [right])):
            self.assertEqual(self.post(kha, "/api/gold/label", {"set_id": made["id"], "key": key, "norms": norms}).status_code, 200)

        self.assertEqual(self.post(reader, "/api/gold/sample", {"set_id": made["id"]}).status_code, 403)
        declared = self.post(vu, "/api/gold/sample", {"set_id": made["id"]})
        self.assertEqual(declared.status_code, 200, declared.text)
        self.assertEqual((declared.json()["articles"], declared.json()["seed"], declared.json()["share"]), (["luat/article-1"], "lexora-gold-agreement-v1", "0.3"))
        self.assertIn("không đổi được", self.post(vu, "/api/gold/sample", {"set_id": made["id"], "share": 0.5}).json()["error"])
        view = vu.get("/api/gold/set", params={"id": made["id"]}).json()
        self.assertEqual(([i["in_sample"] for i in view["items"]], view["sample"]["sentences"], view["sample_declarable"]), ([True, True], 2, False))

        self.post(vu, "/api/gold/label", {"set_id": made["id"], "key": first, "norms": [duty]})
        self.post(vu, "/api/gold/label", {"set_id": made["id"], "key": second, "norms": []})
        report = vu.get("/api/gold/compare", params={"id": made["id"], "other": "kha"}).json()
        self.assertEqual((report["sample_progress"], report["plan"]["agreed"], report["plan"]["disagree"]), ({"phapche": 2, "kha": 2}, 1, 1))
        self.assertEqual(self.post(reader, "/api/gold/finalise", {"set_id": made["id"]}).status_code, 403)
        done = self.post(vu, "/api/gold/finalise", {"set_id": made["id"]}).json()
        self.assertEqual((done["agreed"], done["single"]), (1, 0))
        early = vu.get("/api/gold/file", params={"id": made["id"]})
        self.assertEqual(early.status_code, 400)
        self.assertEqual(early.json()["error"], "Chưa xuất được gold cuối: 1 câu hai người gán khác nhau, cần đối soát từng câu")
        self.post(vu, "/api/gold/adjudicate", {"set_id": made["id"], "key": second, "norms": [right]})
        rows = [json.loads(line) for line in vu.get("/api/gold/file", params={"id": made["id"]}).text.splitlines()]
        self.assertEqual([r["annotation"]["decided_by"] for r in rows], ["agreed:kha+phapche", "adjudicated:phapche"])
        self.assertEqual({r["annotation"]["mode"] for r in rows}, {"double"})

    def test_dev_monitors_calls_and_usage_and_only_dev_changes_controls(self):
        class Proposer:
            model, effort, max_calls, calls = "stand-in", "low", 5, 0

            def __init__(self):
                self.ledger = []

            def structured(self, system, prompt, schema, purpose="structured"):
                self.calls += 1
                output = {"question_type": "lookup", "expected_status": "answer", "relevant_unit_ids": schema["properties"]["relevant_unit_ids"]["items"]["enum"][:1], "rationale": "r"}
                self.ledger.append({"purpose": purpose, "status": "ok", "output": output})
                return {"output": output, "usage": {"input_tokens": 12, "output_tokens": 3}, "cost_usd": 0.01}

        AccountStore(self.store.path).create("dev", "Giám sát", "dev", "watch password 1")
        proposer = Proposer()
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, proposer=proposer,
                              experiments_dir=Path(self.temp.name) / "runs")
        reader, vu = self.client("nhansu", "reader password 1"), self.client("phapche", "review password 1")
        self.post(self.client(), "/api/auth/login", {"username": "nhansu", "password": "wrong password"})
        for path in ("/api/dev/overview", "/api/dev/calls", "/api/dev/report"):
            self.assertEqual((reader.get(path).status_code, vu.get(path).status_code), (403, 403), path)

        published = self.publish(vu)
        session = self.post(reader, "/api/chat/start", {"kb_ids": [published["kb_id"]]}).json()
        self.post(reader, "/api/chat/ask", {"session_id": session["id"], "question": "thông báo kết quả thử việc"})
        version = self._frozen_corpus(vu)
        qset = self.post(vu, "/api/question-sets", {"name": "Bộ giám sát", "corpus_version_id": version["id"]}).json()
        question = self.post(vu, "/api/question-set/question", {"set_id": qset["id"], "text": "Người lao động phải thông báo gì?"}).json()
        propose = {"set_id": qset["id"], "question_id": question["id"], "confirm": True}
        self.assertEqual(self.post(vu, "/api/question-set/propose", propose).status_code, 200)

        dev, admin = self.client("dev", "watch password 1"), self.client("admin", "admin password 1")
        overview = dev.get("/api/dev/overview").json()
        self.assertEqual((overview["today"]["calls"], overview["today"]["by_feature"]["proposal"], overview["can_change"]), (1, 1, True))
        self.assertEqual(overview["models"]["proposal"]["model"], "stand-in")
        self.assertEqual((len(overview["trend"]), overview["trend"][-1]["calls"], overview["trend"][-1]["questions"]), (14, 1, 1))
        calls = admin.get("/api/dev/calls").json()
        self.assertEqual((calls["recent"][0]["actor"], calls["models"][0]["prompt_tokens"]), ("phapche", 12))
        usage = dev.get("/api/dev/usage").json()
        today = usage["daily"][-1]
        self.assertEqual((today["questions"], today["login_refused"], usage["accounts"]["dev"]), (1, 1, 1))
        self.assertFalse(admin.get("/api/dev/overview").json()["can_change"])
        self.assertEqual(dev.get("/api/dev/kb").json()["publishes_by_reviewer"], {"Pháp chế (phapche)": 1})
        self.assertIn("python", dev.get("/api/dev/system").json())
        self.assertEqual(dev.get("/api/experiments/kb").status_code, 200, "dev also sees the research results page")

        switch_off = {"feature": "proposal", "enabled": False, "daily_limit": None}
        self.assertEqual(self.post(admin, "/api/dev/controls", switch_off).status_code, 403)
        self.assertEqual(self.post(dev, "/api/dev/controls", switch_off).json()["controls"]["proposal"]["enabled"], False)
        refused = self.post(vu, "/api/question-set/propose", propose)
        self.assertEqual((refused.status_code, proposer.calls), (400, 1))
        self.assertIn("disabled_by_dev", refused.json()["error"])
        self.assertEqual(dev.get("/api/dev/overview").json()["today"]["blocked"], 1)

        notes = {"limitations": ["Một giới hạn"], "next_steps": [], "questions": ["Một câu hỏi?"]}
        self.assertEqual(self.post(admin, "/api/dev/notes", {"notes": notes}).status_code, 403)
        self.post(dev, "/api/dev/notes", {"notes": notes})
        self.assertEqual(admin.get("/api/dev/report").json()["notes"]["questions"], ["Một câu hỏi?"])
        exported = admin.get("/api/dev/report.html")
        self.assertIn("attachment", exported.headers["content-disposition"])
        self.assertIn("Một giới hạn", exported.text)

    def test_model_calls_need_the_run_provider_and_a_confirmation(self):
        class Proposer:
            model, effort, max_calls, calls = "stand-in", "low", 3, 0

            def __init__(self):
                self.ledger = []

            def structured(self, system, prompt, schema, purpose="structured"):
                self.calls += 1
                output = {"question_type": "lookup", "expected_status": "answer", "relevant_unit_ids": schema["properties"]["relevant_unit_ids"]["items"]["enum"][:1], "rationale": "r"}
                self.ledger.append({"purpose": purpose, "status": "ok", "output": output})
                return {"output": output}

        proposer = Proposer()
        self.app = create_app(self.store, PORT, token="t0ken", frontend_dir=self.build, proposer=proposer)
        vu = self.client("phapche", "review password 1")
        version = self._frozen_corpus(vu)
        qset = self.post(vu, "/api/question-sets", {"name": "Bộ 2", "corpus_version_id": version["id"]}).json()
        question = self.post(vu, "/api/question-set/question", {"set_id": qset["id"], "text": "Người lao động phải thông báo gì?"}).json()
        body = {"set_id": qset["id"], "question_id": question["id"]}
        self.assertEqual((self.post(vu, "/api/question-set/propose", body).status_code, proposer.calls), (400, 0))
        proposal = self.post(vu, "/api/question-set/propose", body | {"confirm": True}).json()
        self.assertEqual((proposal["fields"]["question_type"], proposer.calls), ("lookup", 1))
        view = vu.get("/api/question-set", params={"id": qset["id"]}).json()
        self.assertEqual((view["calls"], view["proposal_calls_left"], view["proposal_model"]), (1, 2, "stand-in"))


if __name__ == "__main__":
    unittest.main()
