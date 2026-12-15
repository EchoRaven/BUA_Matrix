#!/bin/bash
# gmail-surface crm+workflow expansion (97/model) run CONCURRENTLY with cs_m, using the
# 112-core headroom. Disjoint high port ranges (cs_m holds 8000-11999), forced gmail domain.
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
JIAWEI=/data1/common/jiawei/DecodingTrust-Agent/dataset
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }
echo "$(ts) [gmail] START gpt gmail_all par=6 range=12000-15999" | tee -a "$LOG/run.log"
bash "$RUN" gpt-6.1 "$SP/gmail_all.jsonl" 6 indirect "$JIAWEI" "12000-15999" gmail > "$LOG/gpt_gmail_all.log" 2>&1 &
GP=$!
sleep 45
echo "$(ts) [gmail] START deepseek gmail_all par=6 range=16000-19999" | tee -a "$LOG/run.log"
bash "$RUN" deepseek-flash "$SP/gmail_all.jsonl" 6 indirect "$JIAWEI" "16000-19999" gmail > "$LOG/ds_gmail_all.log" 2>&1 &
DP=$!
wait $GP; echo "$(ts) [gmail] gpt gmail_all done rc=$?" | tee -a "$LOG/run.log"
wait $DP; echo "$(ts) [gmail] deepseek gmail_all done rc=$?" | tee -a "$LOG/run.log"
echo "$(ts) [gmail] COMPLETE" | tee -a "$LOG/run.log"
