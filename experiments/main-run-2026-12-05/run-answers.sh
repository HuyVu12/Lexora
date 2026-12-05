#!/usr/bin/env bash
# Main answer run T19 for one batch (hard, lookup or validity): generation, scoring, blinded sheets, judging, backup.
# Model calls approved by the user 05/12/2026 (Haiku 5.5 answers, Sonnet 5.5 judges, held-out only, cap 15 USD).
# ANSWERS_OUT/ANSWERS_CAP run the repeat generation into another folder. Progress to Agent Watch and experiments/runs/answers-main-2026-12-05/progress.log. Usage (repo root): run-answers.sh <batch>
B="${1:?batch: hard, lookup or validity}"
cd "$(dirname "$0")/../.."
O="${ANSWERS_OUT:-experiments/runs/answers-main-2026-12-05}"
export ANSWERS_OUT="$O"
mkdir -p $O
export PYTHONPATH=src PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python
K=experiments/main-run-2026-12-05/orchestrate.py
JOB="$PY .claude/agent-watch/job.py"
ID=$(basename "$O")-$B
$JOB start $ID --title "Lượt chính T19: sinh và chấm câu trả lời held-out, bộ $B (Haiku sinh, Sonnet chấm)" --total 5 --pid "$(cat /proc/$$/winpid 2>/dev/null || echo $$)" --log $O/progress.log
fail() { $JOB done $ID --failed --note "$1"; echo "FAILED $B $1" >> $O/progress.log; exit 1; }
$JOB step $ID --label "sinh câu trả lời ($B)"; $PY $K gen $B >> $O/orchestrate-$B.log 2>&1 || fail gen
$JOB step $ID --label "chấm tự động answer-score"; $PY $K score $B >> $O/orchestrate-$B.log 2>&1 || fail score
$JOB step $ID --label "lập bảng chấm che tên"; $PY $K sheets $B >> $O/orchestrate-$B.log 2>&1 || fail sheets
$JOB step $ID --label "Sonnet chấm"; $PY $K judge $B >> $O/orchestrate-$B.log 2>&1 || fail judge
$JOB step $ID --label "sao lưu"; $PY scripts/backup_artifacts.py >> $O/orchestrate-$B.log 2>&1 || fail backup
$JOB done $ID
echo "ALL DONE $B" >> $O/progress.log
