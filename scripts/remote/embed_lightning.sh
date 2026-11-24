#!/usr/bin/env bash
# Embedding comparison (declared 25/11/2026, docs/decisions.md) on the remote GPU machine (Lightning AI, Tesla T4).
#
#   bash scripts/remote/embed_lightning.sh [project dir]      (default /teamspace/studios/this_studio/lexora)
#
# Run it detached (setsid nohup ... > experiments/runs/embed-2026-11-25/remote.log) and follow it locally with
# scripts/remote/watch_lightning.sh. Step 0 downloads Qwen/Qwen3-Embedding-0.6B and AITeamVN/Vietnamese_Embedding_v2 at
# the revisions pinned in configs/experiments/embed-compare/ when they are missing (approved 25/11/2026); the rest is
# offline. 72 runs: 3 models x {hybrid, dense} x cases, conflict, complex x DK1-DK4 on all dev questions, no rerank,
# embeddings on cuda in FP32. The first run of a new model encodes the corpus records (cached per 256 texts in
# models/<model>-vectors.sqlite, so an interruption loses at most one chunk). Finished runs are skipped on a re-run.
# MODELS="..." limits the models (BGE-M3 needs no GPU: its record vectors are cached, so it can run on a laptop).
# Prints "PROGRESS k/72 ..." (plus the embedder's "PROGRESS a/b encode") and ends with "SUMMARY {json}".
set -euo pipefail

PROJECT="${1:-/teamspace/studios/this_studio/lexora}"
PYTHON="${PYTHON:-python}"
cd "$PROJECT"
export PYTHONPATH="$PROJECT/src" PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
OUT=experiments/runs/embed-2026-11-25
BUNDLE=data/normalized/experiment-scope-v3-v48feefc6d53b
LABELS=experiments/label-review-2026-11-15
CONFIGS=configs/experiments/embed-compare
MODELS="${MODELS:-bge-m3 vietnamese-embedding-v2 qwen3-embedding-0.6b}"; MODES="hybrid dense"; SETS="cases conflict complex"; DKS="1 2 3 4"
mkdir -p "$OUT"

echo "PROGRESS 0/72 download"
"$PYTHON" scripts/remote/fetch_embedders.py
"$PYTHON" -c "
import torch
print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')
assert torch.cuda.is_available()"

total=$(( $(echo $MODELS | wc -w) * 24 )); finished=0; started=$(date +%s)
for model in $MODELS; do
  for mode in $MODES; do
    shared="$CONFIGS/$model-$mode.json"
    for set in $SETS; do
      for n in $DKS; do
        name="$model/$mode/$set-dk$n"; run="$OUT/$name"
        if [ -s "$run/manifest.json" ]; then finished=$((finished + 1)); echo "PROGRESS $finished/$total $name kept"; continue; fi
        rm -rf "$run"; mkdir -p "$(dirname "$run")"
        echo "PROGRESS $finished/$total $name start"
        "$PYTHON" -m legal_ai.cli run-retrieval "$BUNDLE" --questions "$LABELS/$set-reviewed.json" \
          --condition "configs/experiments/main-v3/dk$n.json" --shared "$shared" --output "$run" --embed-device cuda \
          2>&1 >"$OUT/$model-$mode-$set-dk$n.log" | sed 's/^/  /'
        finished=$((finished + 1))
        echo "PROGRESS $finished/$total $name done elapsed $(( $(date +%s) - started ))s"
      done
    done
  done
done
if [ "$MODELS" = "bge-m3 vietnamese-embedding-v2 qwen3-embedding-0.6b" ]; then
  "$PYTHON" scripts/remote/compare_embed.py --runs "$OUT" --output "$OUT/comparison.json" --summary
else
  echo "SUMMARY {\"models\": \"$MODELS\", \"compare\": \"run compare_embed.py where all three models are\"}"
fi
