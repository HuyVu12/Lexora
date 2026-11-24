"""Downloads the two candidate embedders of the 25/11/2026 comparison at their pinned revisions (approved that day).

Reads repository, revision and folder from configs/experiments/embed-compare/<key>-hybrid.json, skips a model whose
REVISION file already names the pinned commit, and writes that file after a download. Needs huggingface_hub.
Usage (project root): python scripts/remote/fetch_embedders.py
"""

import json
from pathlib import Path

from huggingface_hub import snapshot_download

KEYS = ("vietnamese-embedding-v2", "qwen3-embedding-0.6b")
IGNORE = ["onnx/*", "*.onnx", "openvino/*", "*.h5", "*.msgpack", "*.ot", "*.gguf"]


def main():
    for key in KEYS:
        config = Path(f"configs/experiments/embed-compare/{key}-hybrid.json")
        model = json.loads(config.read_text(encoding="utf-8"))["embedding_model"]
        folder = Path(model["path"])
        marker = folder / "REVISION"
        if marker.exists() and json.loads(marker.read_text(encoding="utf-8"))["revision"] == model["revision"]:
            print(f"  model {key} present", flush=True)
            continue
        snapshot_download(repo_id=model["name"], revision=model["revision"], local_dir=str(folder), ignore_patterns=IGNORE)
        marker.write_text(json.dumps({"repo": model["name"], "revision": model["revision"]}), encoding="utf-8")
        print(f"  model {key} downloaded", flush=True)


if __name__ == "__main__":
    main()
