#!/usr/bin/env python3
"""OpenAI-compatible /v1/embeddings for BAAI/bge-m3, run on a Lightning AI Studio (CPU) and reached over an SSH tunnel.

Standard-library http.server plus sentence-transformers (through LocalEmbedder, so the vectors are the ones of the
experiments: max_seq_length 1024, L2-normalized). Binds to 127.0.0.1 only; every request needs the bearer token.
Logs metadata only (time, count, duration), never texts. The Studio is stopped after --idle-minutes without an
embedding request unless another Lexora job runs on it (--idle-minutes 0 disables).
"""

import argparse
import hmac
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MODEL_NAME = "BAAI/bge-m3"
MODEL_REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
DIMENSIONS = 1024
MAX_ITEMS = 64
MAX_BODY_BYTES = 4_000_000
JOB_MARKERS = ("legal_ai.cli", "rerank_lightning", "embed_lightning")


def log(message):
    print(time.strftime("%Y-%m-%dT%H:%M:%S"), message, file=sys.stderr, flush=True)


def other_jobs(lines, own_pid=None):
    """Command lines (from `ps -eo pid=,args=`) of Lexora jobs other than this server."""
    own_pid = str(own_pid if own_pid is not None else os.getpid())
    found = []
    for line in lines:
        pid, _, args = line.strip().partition(" ")
        if pid != own_pid and any(marker in args for marker in JOB_MARKERS):
            found.append(args.strip())
    return found


def running_jobs():
    try:
        out = subprocess.run(["ps", "-eo", "pid=,args="], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return ["ps_failed"]  # When unsure, never stop the Studio.
    return other_jobs(out.splitlines())


def should_stop(idle_seconds, idle_minutes, jobs):
    """True only when the idle limit is on and reached and no other Lexora job runs."""
    return bool(idle_minutes) and idle_minutes > 0 and idle_seconds >= idle_minutes * 60 and not jobs


class EmbedService:
    """Request handling without any HTTP or model code: `encode` maps a list of texts to a list of vectors."""

    def __init__(self, encode, token, describe=None, max_chars=6000, clock=time.monotonic):
        if not token:
            raise ValueError("a token is required")
        self.encode, self.token, self.max_chars, self.clock = encode, token, max_chars, clock
        self.describe = describe or {}
        self.started = self.last_request = clock()
        self.served = 0
        self._lock = threading.Lock()

    def idle_seconds(self):
        return self.clock() - self.last_request

    def authorized(self, header):
        value = header or ""
        if not value.startswith("Bearer "):
            return False
        return hmac.compare_digest(value[7:].encode("utf-8"), self.token.encode("utf-8"))

    def health(self):
        return {"status": "ok", **self.describe, "uptime_seconds": round(self.clock() - self.started),
                "requests_served": self.served, "idle_seconds": round(self.idle_seconds())}

    def embeddings(self, authorization, body):
        """(status, payload) for POST /v1/embeddings."""
        if not self.authorized(authorization):
            return 401, {"error": "unauthorized"}
        try:
            request = json.loads(body)
        except ValueError:
            return 400, {"error": "invalid_json"}
        if not isinstance(request, dict):
            return 400, {"error": "invalid_request"}
        if request.get("model") != MODEL_NAME:
            return 400, {"error": "unsupported_model"}
        if "dimensions" in request and request["dimensions"] not in (None, DIMENSIONS):
            return 400, {"error": "unsupported_dimensions"}
        texts = request.get("input")
        if not isinstance(texts, list) or not 1 <= len(texts) <= MAX_ITEMS:
            return 400, {"error": "input_must_be_1_to_%d_strings" % MAX_ITEMS}
        if not all(isinstance(t, str) and t.strip() for t in texts):
            return 400, {"error": "input_must_be_nonempty_strings"}
        texts = [t[:self.max_chars] for t in texts]
        started = self.clock()
        with self._lock:  # One encode at a time; a CPU model gains nothing from parallel batches.
            vectors = self.encode(texts)
        self.last_request = self.clock()
        self.served += 1
        log("embeddings count=%d seconds=%.2f" % (len(texts), self.last_request - started))
        data = [{"object": "embedding", "index": i, "embedding": [float(x) for x in v]} for i, v in enumerate(vectors)]
        return 200, {"object": "list", "data": data, "model": MODEL_NAME}


def make_handler(service):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LexoraEmbed/1"

        def log_message(self, *_args):  # No request logging: paths and clients are not needed.
            pass

        def _send(self, status, payload):
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path == "/health":
                self._send(200, service.health())
            else:
                self._send(404, {"error": "not_found"})

        def do_POST(self):
            if self.path != "/v1/embeddings":
                return self._send(404, {"error": "not_found"})
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                return self._send(411, {"error": "length_required"})
            if not 0 < length <= MAX_BODY_BYTES:
                return self._send(413, {"error": "request_too_large"})
            if not service.authorized(self.headers.get("Authorization")):
                return self._send(401, {"error": "unauthorized"})  # Before reading the body.
            status, payload = service.embeddings(self.headers.get("Authorization"), self.rfile.read(length))
            self._send(status, payload)
    return Handler


def stop_studio():
    from lightning_sdk import Studio  # Imported lazily: only the Studio has it.
    Studio().stop()


def watch_idle(service, idle_minutes, stop=stop_studio, jobs=running_jobs, interval=60, sleep=time.sleep, rounds=None):
    """Stops the Studio when idle and no other job runs; logs and keeps serving when the stop fails."""
    count = 0
    while rounds is None or count < rounds:
        count += 1
        sleep(interval)
        if should_stop(service.idle_seconds(), idle_minutes, jobs()):
            log("idle for %d s, stopping the Studio" % service.idle_seconds())
            try:
                stop()
                return True
            except Exception as exc:  # noqa: BLE001 - keep serving whatever the SDK raises.
                log("studio stop failed: %s" % type(exc).__name__)
    return False


def build_encoder(model_path):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from legal_ai.retrieval.embeddings import LocalEmbedder
    embedder = LocalEmbedder(model_path, MODEL_NAME, MODEL_REVISION, max_seq_length=1024, batch_size=16, device="cpu")
    describe = {"model": MODEL_NAME, "revision": MODEL_REVISION, "dimensions": DIMENSIONS, "weights_sha256": embedder.weights_sha256}
    return (lambda texts: embedder.encode(texts).tolist()), describe


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8790)
    parser.add_argument("--model-path", default=str(Path(__file__).resolve().parents[2] / "models" / "bge-m3"))
    parser.add_argument("--token", default=os.environ.get("LEXORA_EMBED_TOKEN"), help="Bearer token; default env LEXORA_EMBED_TOKEN")
    parser.add_argument("--token-file", help="File holding the token (first line); used when --token is not given")
    parser.add_argument("--max-chars", type=int, default=6000)
    parser.add_argument("--idle-minutes", type=float, default=60, help="Stop the Studio after this long without a request; 0 disables")
    args = parser.parse_args(argv)
    token = args.token or (Path(args.token_file).read_text(encoding="utf-8").splitlines()[0].strip() if args.token_file else None)
    if not token:
        parser.error("a token is required (--token, --token-file or LEXORA_EMBED_TOKEN)")
    encode, describe = build_encoder(args.model_path)
    service = EmbedService(encode, token, describe, max_chars=args.max_chars)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(service))
    if args.idle_minutes:
        threading.Thread(target=watch_idle, args=(service, args.idle_minutes), daemon=True).start()
    log("serving %s on 127.0.0.1:%d, idle stop %s" % (MODEL_NAME, args.port, args.idle_minutes or "off"))
    server.serve_forever()


if __name__ == "__main__":
    main()
