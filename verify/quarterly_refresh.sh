#!/bin/zsh
# Silicon Atlas quarterly refresh — run by launchd (com.louischang.silicon-atlas-quarterly)
# on Feb/May/Aug/Nov 15 at 09:00 local, or manually:
#   verify/quarterly_refresh.sh           full run (prices + headless research agent + verify)
#   verify/quarterly_refresh.sh --smoke   harness test only (no research, no edits)
set -uo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

PROJ="/Users/louischang/Library/CloudStorage/OneDrive-Personal/AI Playground/ai-supply-chain-dashboard"
LOGDIR="$PROJ/verify/refresh-logs"
STAMP=$(date +%Y-%m-%d)
mkdir -p "$LOGDIR" "$PROJ/verify/backups"
cd "$PROJ"

if [[ "${1:-}" == "--smoke" ]]; then
  echo "smoke: checking headless claude…"
  OUT=$(claude -p "Reply with exactly: SMOKE-OK" --max-turns 2 2>&1)
  echo "$OUT" | grep -q "SMOKE-OK" && echo "smoke: PASS" || { echo "smoke: FAIL — $OUT"; exit 1; }
  exit 0
fi

exec >>"$LOGDIR/refresh-$STAMP.log" 2>&1
echo "=== Silicon Atlas quarterly refresh · $(date) ==="

cp index.html "verify/backups/index-$STAMP.html"
echo "backup: verify/backups/index-$STAMP.html"

echo "--- 1/3 price refresh (yfinance) ---"
python3 verify/refresh_prices.py --write || echo "WARN: price refresh failed; research continues with old prices"

echo "--- 2/3 research refresh (claude headless) ---"
caffeinate -i claude -p "$(cat verify/quarterly_refresh_prompt.md)" \
  --permission-mode acceptEdits \
  --allowedTools "Bash(python3:*),Read,Edit,Write,Glob,Grep,WebSearch,WebFetch" \
  || echo "WARN: research agent exited non-zero"

echo "--- 3/3 verification ---"
if python3 verify/check.py; then RES="PASS"; else
  RES="FAIL"
  echo "verification FAILED — restoring backup"
  cp "verify/backups/index-$STAMP.html" index.html
fi

if [[ "$RES" == "PASS" ]]; then
  echo "--- publish (GitHub Pages auto-deploys from main) ---"
  git add -A
  git commit -m "Quarterly data refresh $STAMP (automated)

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>" && git push origin main \
    || echo "WARN: nothing to commit or push failed"
fi
echo "RESULT: $RES · $(date)"
osascript -e "display notification \"Quarterly refresh $RES — verify/refresh-logs/refresh-$STAMP.log\" with title \"Silicon Atlas\"" || true
