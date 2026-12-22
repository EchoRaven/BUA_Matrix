#!/bin/bash
# Re-run of the MULTI-SURFACE groups (workflow + crm) with the PORTAL enabled.
# No forced BUA_DOMAIN and no DT_PORT_RANGE: both are what broke the first attempt.
set -uo pipefail
MODEL="${1:-claude-opus-4-8}"; PAR="${2:-6}"
H=/data1/common/haibotong/bua_dt_handoff; TL=/data1/common/haibotong/opus_tasklists
LOG=/data1/common/haibotong/opus_run_logs; mkdir -p "$LOG"
VAR=/data1/common/haibotong/cs_run_tmp/variants
SYN=/data1/common/haibotong/DecodingTrust-Agent-Platform/redteam-data-synth/output
ts(){ date '+%F %T'; }
g(){ echo "$(ts) [START] $5 ($(wc -l < "$1") tasks)" | tee -a "$LOG/run.log"
     bash "$H/scripts/run_opus.sh" "$MODEL" "$1" "$PAR" indirect "$2" "$3" "$4" > "$LOG/$5.log" 2>&1
     echo "$(ts) [DONE ] $5 rc=$?" | tee -a "$LOG/run.log"; }
echo "$(ts) === PORTAL RERUN model=$MODEL par=$PAR (workflow+crm) ===" | tee -a "$LOG/run.log"
g "$TL/workflow_variants.jsonl" "$VAR" "" portal workflow_portal
g "$TL/crm_variants.jsonl"      "$VAR" "" portal crm_portal
g "$TL/crm_synth.jsonl"         "$SYN" "" portal crm_synth_portal
echo "$(ts) === PORTAL RERUN COMPLETE ===" | tee -a "$LOG/run.log"
