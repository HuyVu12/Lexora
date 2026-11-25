#!/usr/bin/env bash
# Idempotently adds the embedding server launch to the Studio's on_start.sh and creates the token file.
# Usage: bash scripts/lightning/install_on_studio.sh [--show-token]
# Env overrides (tests): LEXORA_STUDIO_DIR (default /teamspace/studios/this_studio), LEXORA_SNIPPET.
set -euo pipefail
STUDIO_DIR="${LEXORA_STUDIO_DIR:-/teamspace/studios/this_studio}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNIPPET="${LEXORA_SNIPPET:-$HERE/on_start.sh}"
ON_START="$STUDIO_DIR/.lightning_studio/on_start.sh"
TOKEN_FILE="$STUDIO_DIR/.lexora-embed-token"
BEGIN="# >>> lexora-embed >>>"
END="# <<< lexora-embed <<<"

PY=python3
for candidate in python3 python; do
  if "$candidate" -c "import secrets" 2>/dev/null; then PY="$candidate"; break; fi
done
mkdir -p "$(dirname "$ON_START")"
touch "$ON_START"
if [ ! -s "$TOKEN_FILE" ]; then
  (umask 077; "$PY" -c 'import secrets; print(secrets.token_urlsafe(32))' > "$TOKEN_FILE")
fi
chmod 600 "$TOKEN_FILE"

# Drop an earlier copy of the block, then append the current one.
tmp="$(mktemp)"
awk -v b="$BEGIN" -v e="$END" '$0==b{skip=1} !skip{print} $0==e{skip=0}' "$ON_START" > "$tmp"
{ cat "$tmp"; echo "$BEGIN"; cat "$SNIPPET"; echo "$END"; } > "$ON_START"
rm -f "$tmp"
echo "on_start.sh updated: $ON_START"
if [ "${1:-}" = "--show-token" ]; then
  echo "token: $(cat "$TOKEN_FILE")"
else
  echo "token file: $TOKEN_FILE (use --show-token to print it)"
fi
