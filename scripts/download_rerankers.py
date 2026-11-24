#!/usr/bin/env python3
"""Download the two reranker candidates of the 24/11/2026 rerank experiment into models/ (git-ignored).

Approved by the user on 24/11/2026 (docs/decisions.md). Public Hugging Face repositories, no token, safetensors and
tokenizer/config files only; the resolved commit of each repository is written to models/<name>/REVISION so the
experiment config can pin it. Usage: python scripts/download_rerankers.py [name ...]
"""

import json
import sys
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "bge-reranker-v2-m3": "BAAI/bge-reranker-v2-m3",
    "qwen3-reranker-0.6b": "Qwen/Qwen3-Reranker-0.6B",
}
IGNORE = ["*.bin", "*.onnx", "onnx/*", "*.h5", "*.msgpack", "*.ot", "*.gguf", "openvino/*"]


def main(names):
    api = HfApi()
    for name in names or MODELS:
        repo = MODELS[name]
        sha = api.model_info(repo).sha
        target = ROOT / "models" / name
        print(f"PROGRESS 0/1 {name}", flush=True)
        snapshot_download(repo_id=repo, revision=sha, local_dir=target, ignore_patterns=IGNORE)
        (target / "REVISION").write_text(json.dumps({"repo": repo, "revision": sha}, indent=1), encoding="utf-8")
        size = sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
        print(f"PROGRESS 1/1 {name}", flush=True)
        print(json.dumps({"name": name, "repo": repo, "revision": sha, "bytes": size}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
