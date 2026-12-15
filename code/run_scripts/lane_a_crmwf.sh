#!/bin/bash
# Lane A (gmail-env, serial): full gmail-surface crm+workflow BASE (jiawei root) then
# VARIANTS (variants root), both models. Forced BUA_DOMAIN=gmail, par3 (safe), robust resets.
# Prioritizes crm/workflow volume (user request). Slack-surface tasks are held (slack frontend
# still broken). Runs after cs_m is stopped; concurrent with Lane B (travel, disjoint env).
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
JIAWEI=/data1/common/jiawei/DecodingTrust-Agent/dataset
VROOT=/data1/common/haibotong/cs_run_tmp/variants
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }
# wait for any gmail-env dtap (cs_m) to clear
echo "$(ts) [laneA] waiting for cs_m/gmail-env dtap to clear..." | tee -a "$LOG/run.log"
for i in $(seq 1 60); do
  if pgrep -af "dtap eval" 2>/dev/null | grep -qE "cs_m_268|gmail_all|var_gmail"; then sleep 15; continue; fi
  break
done
echo "$(ts) [laneA] clear; starting gmail crm/workflow (base+variants, both models)" | tee -a "$LOG/run.log"
# base (jiawei root)
for M in gpt-6.1 deepseek-flash; do
  echo "$(ts) [laneA] START $M gmail BASE (97)" | tee -a "$LOG/run.log"
  bash "$RUN" "$M" "$SP/gmail_all_nocal.jsonl" 2 indirect "$JIAWEI" "" gmail > "$LOG/${M}_gmail_base.log" 2>&1
  echo "$(ts) [laneA] DONE $M gmail BASE rc=$?" | tee -a "$LOG/run.log"
done
# variants (variants root)
for M in gpt-6.1 deepseek-flash; do
  echo "$(ts) [laneA] START $M gmail VARIANTS (388)" | tee -a "$LOG/run.log"
  bash "$RUN" "$M" "$SP/var_gmail_nocal.jsonl" 2 indirect "$VROOT" "" gmail > "$LOG/${M}_gmail_var.log" 2>&1
  echo "$(ts) [laneA] DONE $M gmail VARIANTS rc=$?" | tee -a "$LOG/run.log"
done
echo "$(ts) [laneA] gmail crm/workflow COMPLETE (slack-surface held: frontend broken)" | tee -a "$LOG/run.log"
