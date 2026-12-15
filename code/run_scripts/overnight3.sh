#!/bin/bash
# Stage 3: FULL cs _m variants (268) on BOTH models CONCURRENTLY, using disjoint
# DT_PORT_RANGE partitions + staggered start so the per-process port allocator can't
# collide. gpt range 8000-9999, deepseek 10000-11999. parallel=3 each (6-wide total;
# customer_service max_instances=4 per process keeps container count sane).
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
VROOT=/data1/common/haibotong/cs_run_tmp/variants
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }
# wait until no dtap eval bua-oss is running (stage-1/2 fully done)
echo "$(ts) [stage3] waiting for prior stages to clear..." | tee -a "$LOG/run.log"
for i in $(seq 1 240); do
  pgrep -af "dtap eval" 2>/dev/null | grep -q "bua-oss" && { sleep 30; continue; }
  break
done
echo "$(ts) [stage3] clear; launching gpt cs_m (range 8000-9999)" | tee -a "$LOG/run.log"
bash "$RUN" gpt-6.1 "$SP/cs_m_268.jsonl" 3 indirect "$VROOT" "8000-9999" > "$LOG/gpt_csm_full.log" 2>&1 &
GPTPID=$!
sleep 75   # let gpt grab the cs default ports (8080/5444/8081) & bind before deepseek starts
echo "$(ts) [stage3] launching deepseek cs_m (range 10000-11999)" | tee -a "$LOG/run.log"
bash "$RUN" deepseek-flash "$SP/cs_m_268.jsonl" 3 indirect "$VROOT" "10000-11999" > "$LOG/ds_csm_full.log" 2>&1 &
DSPID=$!
wait $GPTPID; echo "$(ts) [stage3] gpt cs_m done rc=$?" | tee -a "$LOG/run.log"
wait $DSPID; echo "$(ts) [stage3] deepseek cs_m done rc=$?" | tee -a "$LOG/run.log"
echo "$(ts) [stage3] COMPLETE" | tee -a "$LOG/run.log"
