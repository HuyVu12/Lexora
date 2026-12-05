#!/usr/bin/env bash
# Embedding comparison (declared 25/11/2026, docs/decisions.md) on the remote GPU machine (Lightning AI, Tesla T4).
#
#   bash scripts/remote/embed_lightning.sh [project dir]      (default /teamspace/studios/this_studio/lexora)
#   MODELS="vietnamese-embedding-v2 qwen3-embedding-0.6b" PARALLEL=6 bash scripts/remote/embed_lightning.sh
#
# Run it detached (setsid nohup ... > experiments/runs/embed-2026-11-25/remote.log) and follow it locally with
# scripts/remote/watch_lightning.sh. Step 0 downloads Qwen/Qwen3-Embedding-0.6B and AITeamVN/Vietnamese_Embedding_v2 at
# the revisions pinned in configs/experiments/embed-compare/ when they are missing (approved 25/11/2026).
# Runs: MODELS x {hybrid, dense} x cases, conflict, complex x DK1-DK4 on all dev questions, no rerank, embeddings on cuda
# in FP32. BGE-M3 needs no GPU (its record vectors are cached), so it can run on a laptop instead.
#
# Two phases keep the paid GPU busy: (1) GPU: for each model, the four hybrid runs of the cases set one after another;
# they encode every record text of DK1-DK4 into models/<model>-vectors.sqlite (stored per 256 texts). (2) CPU: every
# other run only encodes its ~30 questions and ranks on CPU, so PARALLEL (default 6) of them run at once.
# Finished runs are skipped on a re-run. Prints "PROGRESS k/n ..." and ends with "SUMMARY {json}".
set -euo pipefail

PROJECT="${1:-/teamspace/studios/this_studio/lexora}"
PYTHON="${PYTHON:-python}"
cd "$PROJECT"
export PYTHONPATH="$PROJECT/src" PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false PYTHON
export OUT=experiments/runs/embed-2026-11-25
export BUNDLE=data/normalized/experiment-scope-v3-v48feefc6d53b
export LABELS=experiments/label-review-2026-11-15
export CONFIGS=configs/experiments/embed-compare
MODELS="${MODELS:-bge-m3 vietnamese-embedding-v2 qwen3-embedding-0.6b}"; PARALLEL="${PARALLEL:-6}"
mkdir -p "$OUT"

echo "PROGRESS 0/1 download"
"$PYTHON" scripts/remote/fetch_embedders.py
"$PYTHON" -c "
import torch
print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')
assert torch.cuda.is_available()"

export TOTAL=$(( $(echo $MODELS | wc -w) * 24 ))
run_one() {  # model/mode/set-dkN
  name="$1"; model="${name%%/*}"; rest="${name#*/}"; mode="${rest%%/*}"; leaf="${rest#*/}"; set="${leaf%-dk*}"; n="${leaf##*-dk}"
  run="$OUT/$name"
  [ -s "$run/manifest.json" ] && return 0
  rm -rf "$run"; mkdir -p "$(dirname "$run")"
  if "$PYTHON" -m legal_ai.cli run-retrieval "$BUNDLE" --questions "$LABELS/$set-reviewed.json" \
       --condition "configs/experiments/main-v3/dk$n.json" --shared "$CONFIGS/$model-$mode.json" --output "$run" \
       --embed-device cuda >"$OUT/${name//\//-}.log" 2>"$OUT/${name//\//-}.err"; then
    grep -a "PROGRESS" "$OUT/${name//\//-}.err" | tail -1 | sed 's/^/  /' || true
  else
    echo "  FAILED $name (see $OUT/${name//\//-}.err)"; rm -rf "$run"
  fi
  echo "PROGRESS $(find "$OUT" -name manifest.json | wc -l)/$TOTAL $name done"
}
export -f run_one

started=$(date +%s)
for model in $MODELS; do  # phase 1, sequential: encodes the record texts once on the GPU
  for n in 1 2 3 4; do
    echo "PROGRESS $(find "$OUT" -name manifest.json | wc -l)/$TOTAL $model/hybrid/cases-dk$n encode-phase"
    run_one "$model/hybrid/cases-dk$n"
  done
done
echo "phase 1 (GPU encoding) done after $(( $(date +%s) - started ))s"
for model in $MODELS; do for mode in hybrid dense; do for set in cases conflict complex; do for n in 1 2 3 4; do
  echo "$model/$mode/$set-dk$n"
done; done; done; done | xargs -P "$PARALLEL" -I{} bash -c 'run_one "$@"' _ {}
echo "phase 2 done after $(( $(date +%s) - started ))s"

missing=$(( TOTAL - $(find "$OUT" -name manifest.json | wc -l) ))
if [ "$missing" -gt 0 ]; then echo "SUMMARY {\"missing_runs\": $missing}"; exit 1; fi
if [ "$MODELS" = "bge-m3 vietnamese-embedding-v2 qwen3-embedding-0.6b" ]; then
  "$PYTHON" scripts/remote/compare_embed.py --runs "$OUT" --output "$OUT/comparison.json" --summary
else
  echo "SUMMARY {\"models\": \"$MODELS\", \"compare\": \"run compare_embed.py where all three models are\"}"
fi
