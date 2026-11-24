#!/usr/bin/env bash
# Rerank experiment (declared 24/11/2026, docs/decisions.md) on the remote GPU machine (Lightning AI, Tesla T4).
#
#   bash scripts/remote/rerank_lightning.sh [project dir]      (default /teamspace/studios/this_studio/lexora)
#   SMOKE=1 bash scripts/remote/rerank_lightning.sh            (first 3 questions of complex, DK2, bge only: a quick check)
#
# It downloads nothing and installs nothing. Expected in the project dir: this repository (branch feat/rerank), the corpus
# bundle, the knowledge-base and amendment folders, the label files, the baseline runs experiments/runs/main-dryrun-2026-11-23,
# models/bge-m3, models/bge-reranker-v2-m3, models/qwen3-reranker-0.6b and models/bge-m3-vectors.sqlite (cached vectors),
# and a Python with torch (CUDA), sentence-transformers 6.2.0 and transformers. Over non-interactive ssh conda needs a
# login-like shell:  ssh host 'zsh -ic "bash scripts/remote/rerank_lightning.sh"'
#
# Writes experiments/runs/rerank-2026-11-24/{bge,qwen3}/<set>-dk<n>/ (24 runs: 2 models x cases, conflict, complex x DK1-DK4;
# all dev questions), prints "PROGRESS k/24 <model> <run> ..." plus the reranker's own "PROGRESS a/b rerank" lines, and ends
# with one line "SUMMARY {json}" (the selection rule of the declaration; full result in comparison.json). Finished runs are
# skipped on a re-run and the score cache models/rerank-scores.sqlite survives an interruption.
set -euo pipefail

PROJECT="${1:-/teamspace/studios/this_studio/lexora}"
PYTHON="${PYTHON:-python}"
cd "$PROJECT"
export PYTHONPATH="$PROJECT/src" PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
OUT=experiments/runs/rerank-2026-11-24
BUNDLE=data/normalized/experiment-scope-v3-v48feefc6d53b
BASELINE=experiments/runs/main-dryrun-2026-11-23
LABELS=experiments/label-review-2026-11-15
MODELS="bge qwen3"; SETS="cases conflict complex"; DKS="1 2 3 4"
if [ "${SMOKE:-0}" = 1 ]; then
  OUT=experiments/runs/rerank-smoke-2026-11-24; MODELS="bge"; SETS="complex"; DKS="2"
  "$PYTHON" -c "
import json
d = json.load(open('$LABELS/complex-reviewed.json', encoding='utf-8')); d['questions'] = d['questions'][:3]
json.dump(d, open('/tmp/rerank-smoke-q.json', 'w', encoding='utf-8'), ensure_ascii=False)"
fi
mkdir -p "$OUT"

missing=0
for path in "$BUNDLE/units.jsonl" data/kb/amendments-scope-v3-v48feefc6d53b-v2 experiments/runs/kb-inherit-2026-11-23/v3-sonnet-v4-inherit \
            "$LABELS/cases-reviewed.json" "$LABELS/conflict-reviewed.json" "$LABELS/complex-reviewed.json" "$BASELINE" \
            models/bge-m3/config.json models/bge-reranker-v2-m3/config.json models/qwen3-reranker-0.6b/config.json models/bge-m3-vectors.sqlite; do
  [ -e "$path" ] || { echo "MISSING $path"; missing=1; }
done
[ "$missing" = 0 ] || exit 2
"$PYTHON" -c "
import torch
print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')
assert torch.cuda.is_available(), 'no CUDA device: the shared configs say device cuda'"

total=$(( $(echo $MODELS | wc -w) * $(echo $SETS | wc -w) * $(echo $DKS | wc -w) ))
finished=0
started=$(date +%s)
for model in $MODELS; do
  shared="configs/experiments/shared-rrf100-rerank-$model.json"
  for set in $SETS; do
    questions="$LABELS/$set-reviewed.json"
    [ "${SMOKE:-0}" = 1 ] && questions=/tmp/rerank-smoke-q.json
    for n in $DKS; do
      run="$OUT/$model/$set-dk$n"
      if [ -s "$run/manifest.json" ]; then
        finished=$((finished + 1)); echo "PROGRESS $finished/$total $model $set-dk$n kept"; continue
      fi
      rm -rf "$run"
      echo "PROGRESS $finished/$total $model $set-dk$n start"
      # stdout (metrics JSON) goes to a log; stderr (reranker PROGRESS lines) is relayed.
      "$PYTHON" -m legal_ai.cli run-retrieval "$BUNDLE" --questions "$questions" \
        --condition "configs/experiments/main-v3/dk$n.json" --shared "$shared" --output "$run" 2>&1 >"$OUT/$model-$set-dk$n.log" | sed 's/^/  /'
      finished=$((finished + 1))
      echo "PROGRESS $finished/$total $model $set-dk$n done elapsed $(( $(date +%s) - started ))s"
    done
  done
done

if [ "${SMOKE:-0}" = 1 ]; then
  echo "SUMMARY $("$PYTHON" -c "
import json
m = json.load(open('$OUT/bge/complex-dk2/manifest.json')); e = json.load(open('$OUT/bge/complex-dk2/metrics.json'))
print(json.dumps({'rerank': m['rerank'], 'leaf_recall_3000': e['evidence_coverage']['mean_leaf_recall_tau1.0_at_tokens']['3000']}))")"
  exit 0
fi
"$PYTHON" scripts/remote/compare_rerank.py --runs "$OUT" --baseline "$BASELINE" --output "$OUT/comparison.json" >/dev/null
"$PYTHON" - <<'EOF'
import json
c = json.load(open("experiments/runs/rerank-2026-11-24/comparison.json", encoding="utf-8"))
print("SUMMARY " + json.dumps({"baseline": c["baseline"], "decision": c["decision"],
      "models": {m: {"mean_delta": v["mean_delta"], "worst_condition_delta": v["worst_condition_delta"], "qualifies": v["qualifies"],
                     "by_condition": {k: round(x["delta"], 4) for k, x in v["by_condition"].items()}} for m, v in c["models"].items()}}))
EOF
