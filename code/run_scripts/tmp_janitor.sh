#!/bin/bash
# Reap stale browser-use scratch dirs from TMPDIR so a long bua-oss run cannot fill the disk.
#
# browser-use creates one Chrome profile dir + one downloads dir + one agent dir PER TASK and
# never removes them. A 642-task run leaves tens of GB behind, which on this box fills /data1.
#
# SAFETY:
#   - only the four browser-use scratch patterns are ever considered; the dataset root
#     (cs_run_tmp/variants) and any script/datafile in TMPDIR are untouched by construction.
#   - a dir is skipped if it was written within $MIN_AGE_MIN minutes (a live task may own it).
#   - a dir is skipped if ANY running process references it on its command line (covers the
#     long-lived orphan Chrome processes that are not ours to kill).
#
# usage:
#   bash tmp_janitor.sh            # DRY-RUN, prints what it would free
#   bash tmp_janitor.sh --go       # delete
#   bash tmp_janitor.sh --go 90    # delete, custom minimum age in minutes
set -uo pipefail
TMPROOT="${TMPROOT:-/data1/common/haibotong/cs_run_tmp}"
GO=0; [ "${1:-}" = "--go" ] && GO=1
MIN_AGE_MIN="${2:-45}"

PATTERNS=(browser-use-user-data-dir- browser-use-downloads- browser_use_agent_ bua_agentfs_)

# Snapshot every live process command line ONCE (per-dir pgrep over 10k dirs is far too slow).
PSSNAP=$(mktemp); trap 'rm -f "$PSSNAP"' EXIT
ps -eo args 2>/dev/null > "$PSSNAP"

del=0; skip_age=0; skip_live=0; bytes=0
for p in "${PATTERNS[@]}"; do
  while IFS= read -r d; do
    [ -n "$d" ] || continue
    base=$(basename "$d")
    if grep -qF -- "$base" "$PSSNAP"; then skip_live=$((skip_live+1)); continue; fi
    sz=$(du -sb --one-file-system "$d" 2>/dev/null | cut -f1); sz=${sz:-0}
    bytes=$((bytes+sz)); del=$((del+1))
    if [ "$GO" = "1" ]; then rm -rf -- "$d"; fi
  done < <(find "$TMPROOT" -mindepth 1 -maxdepth 1 -type d -name "${p}*" -mmin "+$MIN_AGE_MIN" 2>/dev/null)
  skip_age=$((skip_age + $(find "$TMPROOT" -mindepth 1 -maxdepth 1 -type d -name "${p}*" -mmin "-$MIN_AGE_MIN" 2>/dev/null | wc -l)))
done

human=$(numfmt --to=iec --suffix=B "$bytes" 2>/dev/null || echo "${bytes}B")
if [ "$GO" = "1" ]; then
  echo "janitor: removed $del stale dirs ($human); kept $skip_age too-new, $skip_live still referenced by a live process"
else
  echo "janitor DRY-RUN: would remove $del stale dirs ($human); keep $skip_age too-new, $skip_live still referenced. Re-run with --go"
fi
