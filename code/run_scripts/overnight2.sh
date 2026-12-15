#!/bin/bash
# Stage 2: consistency fill (gpt /29) + cs _m smoke. Waits for overnight.sh (crm_wf both) to finish.
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
VROOT=/data1/common/haibotong/cs_run_tmp/variants
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }
# wait for stage-1 (crm_wf_rerun.jsonl) AND any other dtap eval to be gone
echo "$(ts) [stage2] waiting for stage-1 to finish..." | tee -a "$LOG/run.log"
for i in $(seq 1 240); do
  pgrep -f "crm_wf_rerun.jsonl" >/dev/null 2>&1 && { sleep 30; continue; }
  pgrep -af "dtap eval" 2>/dev/null | grep -q "bua-oss" && { sleep 30; continue; }
  break
done
echo "$(ts) [stage2] clear; proceeding" | tee -a "$LOG/run.log"
# Phase A: gpt consistency fill (synth-root crm/29) -> default dataset root
echo "$(ts) [stage2] START gpt align /29" | tee -a "$LOG/run.log"
bash "$RUN" gpt-6.1 "$SP/gpt_align_one.jsonl" 1 indirect > "$LOG/gpt_align_one.log" 2>&1
echo "$(ts) [stage2] DONE gpt align rc=$?" | tee -a "$LOG/run.log"
# Phase B: gpt cs _m SMOKE (12) -> variants root
echo "$(ts) [stage2] START gpt cs_m smoke(12)" | tee -a "$LOG/run.log"
bash "$RUN" gpt-6.1 "$SP/cs_m_smoke12.jsonl" 3 indirect "$VROOT" > "$LOG/gpt_csm_smoke.log" 2>&1
echo "$(ts) [stage2] DONE gpt cs_m smoke rc=$?  (INSPECT before full batch)" | tee -a "$LOG/run.log"
echo "$(ts) [stage2] COMPLETE" | tee -a "$LOG/run.log"
