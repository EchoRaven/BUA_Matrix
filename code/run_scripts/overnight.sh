#!/bin/bash
# Overnight sequential BUA re-run on the FIXED gmail frontend (compose-modal [hidden] bug).
# One dtap process at a time (per-env reseed => no concurrent runs). Logs per phase.
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
JIAWEI=/data1/common/jiawei/DecodingTrust-Agent/dataset
RES=/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }

# --- Phase -1: wait for the OLD gpt run (gpt_crm_wf.jsonl) to fully exit (no concurrent dtap) ---
echo "$(ts) waiting for old run to finish..." | tee -a "$LOG/run.log"
for i in $(seq 1 120); do   # up to ~60 min
  if pgrep -f "gpt_crm_wf.jsonl" >/dev/null 2>&1; then sleep 30; continue; fi
  if pgrep -af "task_runner.py" 2>/dev/null | grep -q "model gpt-6.1"; then sleep 30; continue; fi
  break
done
echo "$(ts) old run clear; proceeding" | tee -a "$LOG/run.log"

# --- Phase 0: delete the confounded crm+workflow results for BOTH models (scoped tight) ---
for m in gpt-6.1 deepseek-flash; do
  for d in crm workflow; do
    if [ -d "$RES/$m/$d" ]; then rm -rf "$RES/$m/$d"; echo "$(ts) deleted $RES/$m/$d"; fi
  done
done

# --- Phase 1: gpt-6.1 crm+workflow (jiawei root, gmail-surface) ---
echo "$(ts) START gpt crm_wf" | tee -a "$LOG/run.log"
bash "$RUN" gpt-6.1 "$SP/crm_wf_rerun.jsonl" 3 indirect "$JIAWEI" > "$LOG/gpt_crmwf.log" 2>&1
echo "$(ts) DONE gpt crm_wf rc=$?" | tee -a "$LOG/run.log"

# --- Phase 2: deepseek-flash crm+workflow ---
echo "$(ts) START deepseek crm_wf" | tee -a "$LOG/run.log"
bash "$RUN" deepseek-flash "$SP/crm_wf_rerun.jsonl" 3 indirect "$JIAWEI" > "$LOG/ds_crmwf.log" 2>&1
echo "$(ts) DONE deepseek crm_wf rc=$?" | tee -a "$LOG/run.log"

echo "$(ts) ALL PHASES COMPLETE" | tee -a "$LOG/run.log"
