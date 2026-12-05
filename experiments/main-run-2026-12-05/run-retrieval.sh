#!/usr/bin/env bash
# Retrieval of the main run (T19): DK1-DK4 of configs/experiments/main-v3 (corpus v3: hard sets, validity) and main-v1
# (corpus v1: lookup) on the question files frozen 05/12/2026 (build_questions.py), shared settings
# configs/experiments/shared-rrf100-rerank-qwen3.json (hybrid BM25 + BGE-M3, rrf_candidates 100, P3 for DK2-DK4,
# Qwen3-Reranker fp16 on cuda over the first 30). Every question is ranked; the analysis reads the held-out split.
# Offline. Rerank scores come from models/rerank-scores.sqlite; a pair missing from it loads the model (needs cuda).
# Usage: run-retrieval.sh <main checkout root> <set>...   (sets: cases conflict complex validity lookup)
set -u
ROOT="${1:?give the main checkout root}"; shift
cd "$ROOT"
V3=data/normalized/experiment-scope-v3-v48feefc6d53b
V1=data/normalized/experiment-scope-v1-veaeaad4a6edc
Q=experiments/main-run-2026-12-05/questions
OUT=experiments/runs/main-2026-12-05
SHARED=configs/experiments/shared-rrf100-rerank-qwen3.json
PY="${PY:-.venv/Scripts/python}"
DEVICE="${EMBED_DEVICE:-openvino-gpu}"
JOB="env PYTHONIOENCODING=utf-8 $PY .claude/agent-watch/job.py"
ID="main-2026-12-05-retrieval-$(echo "$@" | tr ' ' '-')"
mkdir -p "$OUT"
[ -f .claude/agent-watch/job.py ] || JOB=true
$JOB start "$ID" --title "Lượt chính T19: truy xuất ĐK1-ĐK4 ($*)" --total $(( $# * 4 )) --pid "$(cat /proc/$$/winpid 2>/dev/null || echo $$)"
status=0
for set in "$@"; do
  case $set in lookup) bundle=$V1; cfg=main-v1;; *) bundle=$V3; cfg=main-v3;; esac
  for dk in dk1 dk2 dk3 dk4; do
    out="$OUT/$set-$dk"
    $JOB step "$ID" --label "$set $dk" --log "$out.log"
    [ -f "$out/metrics.json" ] && { echo "skip $out"; continue; }
    rm -rf "$out"
    t0=$(date +%s)
    PYTHONPATH=src PYTHONIOENCODING=utf-8 $PY -m legal_ai.cli run-retrieval "$bundle" --condition "configs/experiments/$cfg/$dk.json" \
      --questions "$Q/$set.json" --shared "$SHARED" --output "$out" --embed-device "$DEVICE" > "$out.log" 2>&1 || { echo "FAIL $out"; status=1; }
    echo "done $out $(( $(date +%s) - t0 ))s"
  done
done
if [ $status -eq 0 ]; then $JOB done "$ID" --note "Kết quả: $OUT/<bộ>-dk1..dk4"; else $JOB done "$ID" --failed --note "Có lượt lỗi, xem .log trong $OUT"; fi
exit $status
