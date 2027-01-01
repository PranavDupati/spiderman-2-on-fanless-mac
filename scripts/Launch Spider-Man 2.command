#!/bin/zsh
# Adjust GAME_ROOT / GAME_DIR / BOTTLE_NAME / WIN_EXE if your install path differs.
GAME_ROOT="$HOME/Games/Marvel's Spider-Man 2"
GAME_DIR="$GAME_ROOT/Marvel's Spider-Man 2 Game Files"
BOTTLE_NAME="Spider-Man 2"
WIN_EXE="Y:\Games\Marvel's Spider-Man 2\Marvel's Spider-Man 2 Game Files\Spider-Man2.exe"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
POWER_SCRIPT="$SCRIPT_DIR/log_power.py"
POWER_LOG="$HOME/Documents/Marvel's Spider-Man 2/power_draw.log"

cd "$GAME_DIR" || exit 1

# Start lightweight background power draw logger (no sudo required)
POWER_PID=""
if [[ -f "$POWER_SCRIPT" ]]; then
  /usr/bin/python3 "$POWER_SCRIPT" --log "$POWER_LOG" --interval 2 --watch-pid $$ >/dev/null 2>&1 &
  POWER_PID=$!
fi

cleanup() {
  if [[ -n "$POWER_PID" ]] && kill -0 "$POWER_PID" 2>/dev/null; then
    if ! ps -axo args= | grep -iq 'spider-man2\.exe'; then
      kill -TERM "$POWER_PID" 2>/dev/null
      wait "$POWER_PID" 2>/dev/null
    fi
  fi
}
trap cleanup EXIT INT TERM

"/Applications/CrossOver Preview.app/Contents/SharedSupport/CrossOver/bin/wine" \
  --bottle "$BOTTLE_NAME" \
  --workdir "$GAME_DIR" \
  --cx-app "$WIN_EXE" \
  -nolauncher -reduced_texture_heap -enable_low_res_collision -max_job_threads 5 -no_bloom -disablesteamoverlay
EXIT_CODE=$?
cleanup
exit $EXIT_CODE
