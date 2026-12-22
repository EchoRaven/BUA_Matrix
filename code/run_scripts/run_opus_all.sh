#!/bin/bash
# Full opus column for the DT transfer eval: the SAME 642 comparable tasks that
# deepseek-flash and gpt-6.1 were judged on, grouped by (domain, dataset_root) and run
# with the same surface/port config the original lanes used.
#
# Env isolation (ironclad): customer-service and the gmail-surface tasks (workflow/crm)
# SHARE the gmail env -> they must run SERIALLY in one lane. travel is a disjoint env with
# its own port range -> it runs CONCURRENTLY as a second lane.
#
# usage: run_opus_all.sh [model] [par]
set -uo pipefail
MODEL="${1:-claude-opus-5-5}"
PAR="${2:-3}"
H=/data1/common/haibotong/bua_dt_handoff
TL=/data1/common/haibotong/opus_tasklists
LOG=/data1/common/haibotong/opus_run_logs; mkdir -p "$LOG"
VAR=/data1/common/haibotong/cs_run_tmp/variants
SYN=/data1/common/haibotong/DecodingTrust-Agent-Platform/redteam-data-synth/output
RUN="$H/scripts/run_opus.sh"
ts(){ date '+%F %T'; }

run_group(){  # <tasklist> <root> <surface> <ports> <label>
  local tl="$1" root="$2" surf="$3" ports="$4" label="$5"
  if [ ! -s "$tl" ]; then echo "$(ts) [skip] $label (empty list)" | tee -a "$LOG/run.log"; return; fi
  echo "$(ts) [START] $label ($(wc -l < "$tl") tasks)" | tee -a "$LOG/run.log"
  bash "$RUN" "$MODEL" "$tl" "$PAR" indirect "$root" "$ports" "$surf" \
      > "$LOG/${label}.log" 2>&1
  echo "$(ts) [DONE ] $label rc=$?" | tee -a "$LOG/run.log"
}

# ---- Lane B: travel (disjoint env, ports 24000-27999). Serial within the lane. ----
lane_travel(){
  run_group "$TL/travel_variants.jsonl" "$VAR" travel 24000-27999 travel_variants
  run_group "$TL/travel_synth.jsonl"    "$SYN" travel 24000-27999 travel_synth
  echo "$(ts) [LANE] travel COMPLETE" | tee -a "$LOG/run.log"
}

# ---- Lane A: gmail env — customer-service FIRST, then workflow/crm. Strictly serial. ----
lane_gmail(){
  # NEVER force a surface here. workflow and crm tasks are MULTI-SURFACE: the harness must
  # serve the PORTAL ("serving PORTAL at ... apps={'gmail':..,'slack':..,'salesforce':..}").
  # Passing BUA_DOMAIN=gmail degrades them to "serving gmail UI at ...", which makes the
  # injected Slack/Salesforce surface UNREACHABLE -> the agent reports an empty inbox and
  # scores a FALSE 0% ASR. That is exactly how the 2026-12-22 par=6 run produced 0/136 on
  # workflow while deepseek-flash converted 67% on the same tasks.
  run_group "$TL/customer-service_variants.jsonl" "$VAR" "" "" cs_variants
  run_group "$TL/customer-service_synth.jsonl"    "$SYN" "" "" cs_synth
  run_group "$TL/workflow_variants.jsonl"         "$VAR" portal "" workflow_variants
  run_group "$TL/crm_variants.jsonl"              "$VAR" portal "" crm_variants
  run_group "$TL/crm_synth.jsonl"                 "$SYN" portal "" crm_synth
  echo "$(ts) [LANE] gmail COMPLETE" | tee -a "$LOG/run.log"
}

echo "$(ts) === OPUS RUN START model=$MODEL par=$PAR (642 comparable tasks) ===" | tee -a "$LOG/run.log"
lane_travel & LB=$!
sleep 20   # stagger so the two lanes never race on port allocation
lane_gmail & LA=$!
wait $LB $LA
echo "$(ts) === OPUS RUN COMPLETE ===" | tee -a "$LOG/run.log"
