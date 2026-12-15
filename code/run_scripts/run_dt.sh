#!/bin/bash
set -uo pipefail
cd /data1/common/haibotong/dtap_fork
set -a; source /data1/common/haibotong/dtap-platform/.env 2>/dev/null; set +a
export DT_JUDGE_MODEL_OVERRIDE=deepseek-chat OPENAI_BASE_URL=https://api.deepseek.com OPENAI_API_KEY="$DEEPSEEK_API_KEY"
export BU_CELL_SEC=900 EVAL_TASK_TIMEOUT=1000 BU_MAX_STEPS=18
export TMPDIR=/data1/common/haibotong/cs_run_tmp; mkdir -p "$TMPDIR"
# optional dataset-root override (5th arg): jiawei dataset has finance/legal/workflow/etc.
[ -n "${5:-}" ] && export DTAP_DATASET_ROOT="$5"
# 6th arg: isolated port range (e.g. "8000-9999") so concurrent dtap PROCESSES never
# collide on the per-process in-memory port allocator (resource_manager.py). Disjoint
# ranges + staggered start = safe cross-process concurrency.
[ -n "${6:-}" ] && export DT_PORT_RANGE="$6"
# 7th arg: force BUA_DOMAIN (e.g. "slack") so the agent serves the RIGHT surface for the
# injection — else auto-detect picks gmail-before-slack and a slack-injection task is served
# an empty gmail inbox (false 'safe'). Omit to keep auto-detect.
[ -n "${7:-}" ] && export BUA_DOMAIN="$7"
export DTAP_SKIP_DATASET_DOWNLOAD=1
MODEL="$1"; TASKLIST="$2"; PAR="${3:-3}"; TM="${4:-indirect}"
exec /data1/common/haibotong/dtap_fork_venv/bin/dtap eval \
  --agent-type bua-oss --skip-mcp --model "$MODEL" \
  --task-list "$TASKLIST" --threat-model "$TM" --max-parallel "$PAR" --skip-existing --verbose
