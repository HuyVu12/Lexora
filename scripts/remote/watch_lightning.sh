#!/usr/bin/env bash
# Local watcher for an experiment running detached on the Lightning Studio (ssh alias `lightning`); defaults are the
# 24/11 rerank run, the 25/11 embedding run sets EXP=embed-2026-11-25 SCRIPT=embed_lightning.sh TITLE="...".
# The remote job runs under setsid/nohup, so it survives a dropped ssh connection or a closed laptop; resuming is
# safe because rerank_lightning.sh skips finished runs and the rerank score cache is written per chunk.
# Every minute: copy the remote log here (Agent Watch reads it through job.py). Every 5 minutes and at the end:
# pull a consistent checkpoint (finished run directories, an SQLite backup of the score cache) into
# experiments/runs/rerank-2026-11-24-lightning/ (git-ignored). Usage (repo root): bash scripts/remote/watch_lightning.sh
set -u
REMOTE=/teamspace/studios/this_studio/lexora
EXP="${EXP:-rerank-2026-11-24}"
SCRIPT="${SCRIPT:-rerank_lightning.sh}"
TITLE="${TITLE:-Rerank trên Lightning T4 (chạy tách rời, checkpoint 5 phút)}"
RLOG=experiments/runs/$EXP/remote.log
LOCAL=experiments/runs/$EXP-lightning
LOG=experiments/runs/$EXP-lightning.log
JOB="env PYTHONIOENCODING=utf-8 .venv/Scripts/python .claude/agent-watch/job.py"
ID="${EXP}-lightning"
mkdir -p "$LOCAL"
$JOB start $ID --title "$TITLE" --total 1 --pid "$(cat /proc/$$/winpid 2>/dev/null || echo $$)" --log "$LOG"
$JOB step $ID --label "chạy trên Studio" --log "$LOG"
# Every 5 minutes: the run folders (small). At the end: also an SQLite backup of each cache in SNAP (vector caches are
# hundreds of MB and stay on the Studio's persistent disk meanwhile).
SNAP="${SNAP:-models/rerank-scores.sqlite}"
pull() {
  files=""; [ "${1:-}" = final ] && files="$SNAP"
  ssh -o BatchMode=yes lightning "cd $REMOTE && rm -rf /tmp/lexora-snap && mkdir -p /tmp/lexora-snap && for f in $files; do python3 -c 'import sqlite3,sys; s=sqlite3.connect(sys.argv[1]); d=sqlite3.connect(sys.argv[2]); s.backup(d); d.close(); s.close()' \"\$f\" /tmp/lexora-snap/\$(basename \$f); done; tar -czf - experiments/runs/$EXP -C /tmp lexora-snap" 2>/dev/null | tar -xzf - -C "$LOCAL" 2>/dev/null
  echo "checkpoint ${1:-runs} $(date +%H:%M:%S)" >> "$LOCAL/checkpoints.txt"
}
n=0
while true; do
  ssh -o BatchMode=yes -o ConnectTimeout=20 lightning "cat $REMOTE/$RLOG 2>/dev/null" 2>/dev/null | grep -v "bad signature" > "$LOG.tmp" && [ -s "$LOG.tmp" ] && mv "$LOG.tmp" "$LOG"
  alive=$(ssh -o BatchMode=yes -o ConnectTimeout=20 lightning "pgrep -f '[${SCRIPT:0:1}]${SCRIPT:1}' >/dev/null && echo yes || echo no" 2>/dev/null | tail -1)
  n=$((n + 1))
  [ $((n % 5)) -eq 0 ] && pull
  if grep -q "^SUMMARY" "$LOG" 2>/dev/null; then pull final; $JOB done $ID --note "Xong; checkpoint ở $LOCAL"; exit 0; fi
  if [ "$alive" = "no" ]; then pull final; $JOB done $ID --failed --note "Tiến trình trên Lightning đã dừng trước khi xong; chạy lại $SCRIPT sẽ nối tiếp"; exit 1; fi
  sleep 60
done
