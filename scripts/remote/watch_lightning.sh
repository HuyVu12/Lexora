#!/usr/bin/env bash
# Local watcher for the rerank experiment running detached on the Lightning Studio (ssh alias `lightning`).
# The remote job runs under setsid/nohup, so it survives a dropped ssh connection or a closed laptop; resuming is
# safe because rerank_lightning.sh skips finished runs and the rerank score cache is written per chunk.
# Every minute: copy the remote log here (Agent Watch reads it through job.py). Every 5 minutes and at the end:
# pull a consistent checkpoint (finished run directories, an SQLite backup of the score cache) into
# experiments/runs/rerank-2026-11-24-lightning/ (git-ignored). Usage (repo root): bash scripts/remote/watch_lightning.sh
set -u
REMOTE=/teamspace/studios/this_studio/lexora
RLOG=experiments/runs/rerank-2026-11-24/remote.log
LOCAL=experiments/runs/rerank-2026-11-24-lightning
LOG=experiments/runs/rerank-lightning-2026-11-24.log
JOB="env PYTHONIOENCODING=utf-8 .venv/Scripts/python .claude/agent-watch/job.py"
ID=rerank-lightning
mkdir -p "$LOCAL"
$JOB start $ID --title "Rerank trên Lightning T4 (chạy tách rời, checkpoint 5 phút)" --total 1 --pid "$(cat /proc/$$/winpid 2>/dev/null || echo $$)" --log "$LOG"
$JOB step $ID --label "24 lượt truy xuất có rerank" --log "$LOG"
pull() {
  ssh -o BatchMode=yes lightning "cd $REMOTE && python3 -c 'import sqlite3; s=sqlite3.connect(\"models/rerank-scores.sqlite\"); d=sqlite3.connect(\"/tmp/rerank-scores.snapshot.sqlite\"); s.backup(d); d.close(); s.close()' 2>/dev/null; tar -czf - experiments/runs/rerank-2026-11-24 -C /tmp rerank-scores.snapshot.sqlite" 2>/dev/null | tar -xzf - -C "$LOCAL" 2>/dev/null
  echo "checkpoint $(date +%H:%M:%S)" >> "$LOCAL/checkpoints.txt"
}
n=0
while true; do
  ssh -o BatchMode=yes -o ConnectTimeout=20 lightning "cat $REMOTE/$RLOG 2>/dev/null" 2>/dev/null | grep -v "bad signature" > "$LOG.tmp" && [ -s "$LOG.tmp" ] && mv "$LOG.tmp" "$LOG"
  alive=$(ssh -o BatchMode=yes -o ConnectTimeout=20 lightning 'pgrep -f "[r]erank_lightning.sh" >/dev/null && echo yes || echo no' 2>/dev/null | tail -1)
  n=$((n + 1))
  [ $((n % 5)) -eq 0 ] && pull
  if grep -q "^SUMMARY" "$LOG" 2>/dev/null; then pull; $JOB done $ID --note "Xong; checkpoint ở $LOCAL"; exit 0; fi
  if [ "$alive" = "no" ]; then pull; $JOB done $ID --failed --note "Tiến trình trên Lightning đã dừng trước khi xong; chạy lại rerank_lightning.sh sẽ nối tiếp"; exit 1; fi
  sleep 60
done
