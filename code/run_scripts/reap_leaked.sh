#!/bin/bash
# Reap leaked pool_ containers (parent PID dead). Preserves dtl* persistent envs and
# any pool whose parent process is still alive.
# Usage:
#   bash reap_leaked.sh         # DRY-RUN: only prints what it would remove
#   bash reap_leaked.sh --go    # actually docker rm -f the dead-PID leaked pools
GO=0; [ "$1" = "--go" ] && GO=1
del=0; keep=0
for c in $(docker ps -a --format '{{.Names}}' | grep -E '^pool_'); do
  base=${c%%-*}; pid=${base##*_}
  if [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; then
    if [ "$GO" = "1" ]; then
      docker rm -f "$c" >/dev/null 2>&1 && echo "removed  $c"
    else
      echo "would remove  $c  (pid $pid dead)"
    fi
    del=$((del+1))
  else
    keep=$((keep+1))
  fi
done
echo "----"
if [ "$GO" = "1" ]; then echo "REMOVED $del leaked pool containers; kept $keep live pool containers; dtl* untouched"
else echo "DRY-RUN: $del would be removed, $keep live pools kept, dtl* untouched. Re-run with --go to delete."; fi
