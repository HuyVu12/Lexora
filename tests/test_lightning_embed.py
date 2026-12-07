"""Lightning embedding service: server core, idle stop, installer and web flags. Offline, fake encoder."""

import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

spec = importlib.util.spec_from_file_location("embed_server", ROOT / "scripts" / "lightning" / "embed_server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

TOKEN = "secret-token"
AUTH = "Bearer " + TOKEN


def fake_encode(texts):
    # Deliberately not normalized: the service contract is that the encoder already normalizes; checked below.
    out = []
    for text in texts:
        raw = [float(len(text)), 1.0] + [0.0] * (server.DIMENSIONS - 2)
        norm = math.sqrt(sum(x * x for x in raw))
        out.append([x / norm for x in raw])
    return out


class Clock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


def body(**fields):
    request = {"model": "BAAI/bge-m3", "input": ["một", "hai"]}
    request.update(fields)
    return json.dumps(request).encode("utf-8")


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.seen = []

        def encode(texts):
            self.seen.append(list(texts))
            return fake_encode(texts)
        self.service = server.EmbedService(encode, TOKEN, {"model": "BAAI/bge-m3"}, max_chars=5, clock=self.clock)

    def test_auth_missing_or_wrong_token_is_401(self):
        for header in (None, "", "Bearer", "Bearer wrong", "Basic " + TOKEN, TOKEN):
            self.assertEqual(self.service.embeddings(header, body())[0], 401, header)
        self.assertEqual(self.seen, [])

    def test_model_dimensions_and_input_limits(self):
        self.assertEqual(self.service.embeddings(AUTH, body(model="other"))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, body(dimensions=768))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, body(dimensions=1024))[0], 200)
        self.assertEqual(self.service.embeddings(AUTH, body(input=[]))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, body(input=["x"] * 65))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, body(input=["x"] * 64))[0], 200)
        self.assertEqual(self.service.embeddings(AUTH, body(input=["ok", "  "]))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, body(input=["ok", 3]))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, body(input="text"))[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, b"not json")[0], 400)
        self.assertEqual(self.service.embeddings(AUTH, b"[1]")[0], 400)

    def test_vectors_are_normalized_ordered_and_texts_cut(self):
        status, payload = self.service.embeddings(AUTH, body(input=["abcdefghij", "xy"]))
        self.assertEqual(status, 200)
        self.assertEqual((payload["object"], payload["model"]), ("list", "BAAI/bge-m3"))
        self.assertEqual([row["index"] for row in payload["data"]], [0, 1])
        for row in payload["data"]:
            self.assertEqual(len(row["embedding"]), 1024)
            self.assertAlmostEqual(math.sqrt(sum(x * x for x in row["embedding"])), 1.0, places=6)
        self.assertEqual(self.seen, [["abcde", "xy"]], "texts are cut to max_chars before encoding")

    def test_health_reports_uptime_requests_and_idle(self):
        self.service.embeddings(AUTH, body())
        self.clock.now += 30
        health = self.service.health()
        self.assertEqual((health["status"], health["model"], health["requests_served"], health["idle_seconds"], health["uptime_seconds"]),
                         ("ok", "BAAI/bge-m3", 1, 30, 30))

    def test_http_round_trip_and_health_without_token(self):
        httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(self.service))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        self.assertEqual(json.load(urllib.request.urlopen(base + "/health"))["status"], "ok")
        request = urllib.request.Request(base + "/v1/embeddings", data=body(), headers={"Authorization": AUTH, "Content-Type": "application/json"})
        self.assertEqual(len(json.load(urllib.request.urlopen(request))["data"]), 2)
        bad = urllib.request.Request(base + "/v1/embeddings", data=body(), headers={"Authorization": "Bearer nope"})
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(bad)
        self.assertEqual(caught.exception.code, 401)
        caught.exception.close()

    def test_real_client_accepts_the_response(self):
        from legal_ai.providers.router import RouterEmbeddings
        httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(self.service))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        client = RouterEmbeddings({"9ROUTER_URL": f"http://127.0.0.1:{httpd.server_address[1]}", "9ROUTER_KEY": TOKEN},
                                  model="BAAI/bge-m3", approved_route=True, dimensions=1024, timeout=10)
        self.assertEqual([len(v) for v in client.embed(["một", "hai"])], [1024, 1024])

    def test_token_is_required(self):
        with self.assertRaises(ValueError):
            server.EmbedService(fake_encode, "")


class IdleTests(unittest.TestCase):
    def test_stop_decision(self):
        self.assertTrue(server.should_stop(3600, 60, []))
        self.assertFalse(server.should_stop(3599, 60, []))
        self.assertFalse(server.should_stop(99999, 60, ["python -m legal_ai.cli kb-extract"]), "a running job keeps the Studio on")
        self.assertFalse(server.should_stop(99999, 0, []), "0 disables")

    def test_job_detection_ignores_own_process(self):
        lines = ["10 python embed_server.py --port 8790 legal_ai.cli", "11 python -m legal_ai.cli run-retrieval x",
                 "12 python scripts/remote/rerank_lightning.py", "13 bash", "14 python embed_lightning.py"]
        self.assertEqual(len(server.other_jobs(lines, own_pid=10)), 3)
        self.assertEqual(server.other_jobs(["13 bash"], own_pid=1), [])

    def test_watcher_stops_only_when_idle_and_free_and_survives_failure(self):
        clock = Clock()
        service = server.EmbedService(fake_encode, TOKEN, clock=clock)
        calls = []
        sleeps = []

        def sleep(_seconds):
            clock.now += 1800
            sleeps.append(1)
        self.assertFalse(server.watch_idle(service, 60, stop=lambda: calls.append("stop"), jobs=lambda: ["job"], sleep=sleep, rounds=3))
        self.assertEqual(calls, [])
        self.assertTrue(server.watch_idle(service, 60, stop=lambda: calls.append("stop"), jobs=lambda: [], sleep=sleep, rounds=3))
        self.assertEqual(calls, ["stop"])

        def failing():
            raise RuntimeError("sdk")
        self.assertFalse(server.watch_idle(service, 60, stop=failing, jobs=lambda: [], sleep=sleep, rounds=2), "a failed stop keeps serving")


def find_bash():
    # On Windows `bash` on PATH may be the WSL launcher; prefer Git for Windows' bash.
    for candidate in (r"C:\Program Files\Git\bin\bash.exe", shutil.which("bash")):
        if candidate and Path(candidate).exists():
            probe = subprocess.run([candidate, "-c", "command -v awk >/dev/null && echo ok"], capture_output=True, text=True)
            if probe.stdout.strip() == "ok":
                return candidate
    return None


@unittest.skipUnless(find_bash(), "bash and awk needed")
class InstallTests(unittest.TestCase):
    def run_install(self, studio, *extra):
        script = (ROOT / "scripts" / "lightning" / "install_on_studio.sh").as_posix()
        env = {**os.environ, "LEXORA_STUDIO_DIR": Path(studio).as_posix()}
        return subprocess.run([find_bash(), script, *extra], env=env, capture_output=True, text=True, check=True)

    def test_install_is_idempotent_and_hides_the_token(self):
        if not (shutil.which("python3") or shutil.which("python")):
            self.skipTest("python3 needed by the script")
        with tempfile.TemporaryDirectory() as temp:
            on_start = Path(temp) / ".lightning_studio" / "on_start.sh"
            on_start.parent.mkdir()
            on_start.write_text("echo existing\n", encoding="utf-8")
            first = self.run_install(temp)
            text = on_start.read_text(encoding="utf-8")
            token = (Path(temp) / ".lexora-embed-token").read_text(encoding="utf-8").strip()
            self.assertTrue(token)
            self.assertNotIn(token, first.stdout)
            self.assertIn("echo existing", text)
            self.assertEqual(text.count("# >>> lexora-embed >>>"), 1)
            self.assertIn("embed_server.py", text)
            self.run_install(temp)
            self.assertEqual(on_start.read_text(encoding="utf-8"), text, "second run changes nothing")
            self.assertEqual((Path(temp) / ".lexora-embed-token").read_text(encoding="utf-8").strip(), token, "token kept")
            self.assertIn(token, self.run_install(temp, "--show-token").stdout)


class FlagTests(unittest.TestCase):
    def parse(self, env_text, *argv):
        from legal_ai.web.setup import add_arguments, providers
        parser = argparse.ArgumentParser()
        add_arguments(parser, 8765)
        parser.error = lambda message: (_ for _ in ()).throw(ValueError(message))
        with tempfile.TemporaryDirectory() as temp:
            if env_text is not None:
                (Path(temp) / ".env").write_text(env_text, encoding="utf-8")
            old = os.getcwd()
            os.chdir(temp)
            try:
                return providers(parser.parse_args(list(argv)), parser)
            finally:
                os.chdir(old)

    ENV = "LIGHTNING_EMBED_URL=http://127.0.0.1:8790\nLIGHTNING_EMBED_KEY=abc\n"

    def test_default_path_is_unchanged(self):
        self.assertEqual(self.parse(None), (None, None, None))
        with self.assertRaisesRegex(ValueError, "--approve-router"):
            self.parse(None, "--approve-router")

    def test_lightning_needs_approval_and_both_keys(self):
        with self.assertRaisesRegex(ValueError, "--approve-lightning"):
            self.parse(self.ENV, "--embedding-endpoint", "lightning")
        with self.assertRaisesRegex(ValueError, "LIGHTNING_EMBED_URL"):
            self.parse("LIGHTNING_EMBED_URL=http://127.0.0.1:8790\n", "--embedding-endpoint", "lightning", "--approve-lightning")
        with self.assertRaisesRegex(ValueError, "LIGHTNING_EMBED_URL"):
            self.parse("LIGHTNING_EMBED_KEY=abc\n", "--embedding-endpoint", "lightning", "--approve-lightning")
        with self.assertRaisesRegex(ValueError, "LIGHTNING_EMBED_URL"):
            self.parse(None, "--embedding-endpoint", "lightning", "--approve-lightning")
        with self.assertRaisesRegex(ValueError, "not accepted"):
            self.parse("LIGHTNING_EMBED_URL=http://example.com\nLIGHTNING_EMBED_KEY=abc\n", "--embedding-endpoint", "lightning", "--approve-lightning")
        with self.assertRaisesRegex(ValueError, "--embedding-endpoint lightning"):
            self.parse(self.ENV, "--approve-lightning")
        with self.assertRaisesRegex(ValueError, "9router endpoint"):
            self.parse(self.ENV, "--embedding-endpoint", "lightning", "--approve-lightning", "--embedding-model", "x")

    def test_lightning_builds_the_bge_m3_embedder_from_the_env_file(self):
        _, _, embedder = self.parse(self.ENV, "--embedding-endpoint", "lightning", "--approve-lightning", "--embedding-max-calls", "7")
        self.assertEqual((embedder.model, embedder.dimensions, embedder.max_calls, embedder.timeout), ("BAAI/bge-m3", 1024, 7, 60))
        self.assertEqual(embedder.url, "http://127.0.0.1:8790/v1/embeddings")
        self.assertEqual(embedder.key, "abc")


class FloorTests(unittest.TestCase):
    def test_floor_depends_on_the_embedding_model(self):
        from legal_ai.rag.review_chat import DENSE_MIN_SIMILARITY, dense_floor
        self.assertEqual(dense_floor("BAAI/bge-m3"), 0.60)
        self.assertEqual(dense_floor("gemini/gemini-embedding-001"), DENSE_MIN_SIMILARITY)
        self.assertEqual(dense_floor(None), 0.72)


if __name__ == "__main__":
    unittest.main()
