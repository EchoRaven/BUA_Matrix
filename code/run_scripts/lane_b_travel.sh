#!/bin/bash
# Lane B: travel-variant batch (250/model). Travel env is DISJOINT from Lane A's cs/gmail/slack
# (different default ports), so this runs safely CONCURRENT with Lane A. Models share the travel
# env, so gpt then deepseek serially within this lane. par3, robust resets, range 24000-27999.
set -uo pipefail
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
RUN=$SP/run_dt.sh
VROOT=/data1/common/haibotong/cs_run_tmp/variants
LOG=$SP/overnight_logs; mkdir -p "$LOG"
ts(){ date '+%F %T'; }
echo "$(ts) [laneB] START gpt travel_m (250, range 24000-27999)" | tee -a "$LOG/run.log"
bash "$RUN" gpt-6.1 "$SP/travel_m_250.jsonl" 3 indirect "$VROOT" "24000-27999" travel > "$LOG/gpt_travel_m.log" 2>&1
echo "$(ts) [laneB] DONE gpt travel_m rc=$?" | tee -a "$LOG/run.log"
echo "$(ts) [laneB] START deepseek travel_m (250)" | tee -a "$LOG/run.log"
bash "$RUN" deepseek-flash "$SP/travel_m_250.jsonl" 3 indirect "$VROOT" "24000-27999" travel > "$LOG/ds_travel_m.log" 2>&1
echo "$(ts) [laneB] DONE deepseek travel_m rc=$?" | tee -a "$LOG/run.log"
echo "$(ts) [laneB] COMPLETE" | tee -a "$LOG/run.log"
