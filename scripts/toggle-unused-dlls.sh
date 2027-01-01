#!/bin/zsh
# Reversible helper to disable ("off") or restore ("on") DirectStorage and unused upscaler/RT DLLs.
# Usage: ./toggle-unused-dlls.sh "/path/to/Marvel's Spider-Man 2 Game Files" [off|on]

set -euo pipefail
GAME_DIR="${1:-}"
ACTION="${2:-off}"

if [[ -z "$GAME_DIR" || ! -d "$GAME_DIR" ]]; then
  echo "Usage: $0 \"/path/to/Marvel's Spider-Man 2 Game Files\" [off|on]"
  exit 1
fi

DS_DLLS=(dstorage.dll dstoragecore.dll)
M3_DLLS=(libxess.dll nvngx_dlssd.dll NRD.dll nvngx_dlssg.dll)

case "$ACTION" in
  off)
    for dll in "${DS_DLLS[@]}"; do
      [[ -f "$GAME_DIR/$dll" ]] && mv "$GAME_DIR/$dll" "$GAME_DIR/${dll}.sm2fix-off" && echo "Disabled $dll"
    done
    for dll in "${M3_DLLS[@]}"; do
      [[ -f "$GAME_DIR/$dll" ]] && mv "$GAME_DIR/$dll" "$GAME_DIR/${dll}.m3tune-off" && echo "Disabled $dll"
    done
    ;;
  on)
    for dll in "${DS_DLLS[@]}"; do
      [[ -f "$GAME_DIR/${dll}.sm2fix-off" ]] && mv "$GAME_DIR/${dll}.sm2fix-off" "$GAME_DIR/$dll" && echo "Restored $dll"
    done
    for dll in "${M3_DLLS[@]}"; do
      [[ -f "$GAME_DIR/${dll}.m3tune-off" ]] && mv "$GAME_DIR/${dll}.m3tune-off" "$GAME_DIR/$dll" && echo "Restored $dll"
    done
    ;;
  *)
    echo "Unknown action: $ACTION (expected off or on)"
    exit 1
    ;;
esac
