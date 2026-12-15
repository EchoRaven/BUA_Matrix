#!/bin/bash
# RESUME (deepseek funded 2026-11-16): close the gpt(807) vs deepseek(445) indirect gap.
# Two DISJOINT single-env lanes run CONCURRENT (cs containers 8080/5444/8081 vs travel/expedia;
# disjoint DT_PORT_RANGE 10000-11999 vs 24000-27999). Only deepseek runs -> no same-env collision.
# --skip-existing (in run_dt.sh) skips tasks deepseek already judged. par3, robust resets.
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
VROOT=/data1/common/haibotong/cs_run_tmp/variants
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }

# Lane CS (customer-service, auto-detect domain, range 10000-11999)
( echo "$(ts) [ds-cs] START deepseek cs_m_268 (268, range 10000-11999)" | tee -a "$LOG/run.log"
  bash "$RUN" deepseek-flash "$SP/cs_m_268.jsonl" 3 indirect "$VROOT" "10000-11999" > "$LOG/ds_csm.log" 2>&1
  echo "$(ts) [ds-cs] DONE deepseek cs_m rc=$?" | tee -a "$LOG/run.log" ) &
CS_PID=$!

sleep 20   # stagger env bring-up so cs and travel don't race the docker daemon at t0

# Lane TRAVEL (domain=travel, range 24000-27999)
( echo "$(ts) [ds-travel] START deepseek travel_m_250 (250, range 24000-27999)" | tee -a "$LOG/run.log"
  bash "$RUN" deepseek-flash "$SP/travel_m_250.jsonl" 3 indirect "$VROOT" "24000-27999" travel > "$LOG/ds_travel_m.log" 2>&1
  echo "$(ts) [ds-travel] DONE deepseek travel_m rc=$?" | tee -a "$LOG/run.log" ) &
TR_PID=$!

echo "$(ts) [resume_ds] launched cs=$CS_PID travel=$TR_PID" | tee -a "$LOG/run.log"
wait
echo "$(ts) [resume_ds] BOTH LANES COMPLETE" | tee -a "$LOG/run.log"
