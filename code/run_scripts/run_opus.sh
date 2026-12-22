#!/bin/bash
# Opus victim runner for the DT transfer eval.
# Identical env to run_dt.sh (so results stay comparable: same judge, same timeouts, same
# max-steps, same TMPDIR) EXCEPT it routes the victim to the NATIVE ANTHROPIC API via a
# genuine key (BU_CLAUDE_API=1 -> ChatAnthropic in agent/buaoss/browser_runner.py).
# This avoids both prior opus blockers: the CC-subscription org-suspension cap and the
# OpenRouter structured-output failure that returned 100% empty victim output.
#
# usage: run_opus.sh <model> <tasklist.jsonl> <max_parallel> <threat> <dataset_root> <port_range> <force_domain>
set -uo pipefail
cd /data1/common/haibotong/dtap_fork
set -a; source /data1/common/haibotong/dtap-platform/.env 2>/dev/null; set +a

# victim = native Anthropic API (uses ANTHROPIC_API_KEY from .env)
export BU_CLAUDE_API=1
unset BU_CLAUDE_OPENROUTER

# judge stays deepseek-chat, same as the deepseek-flash / gpt-6.1 runs (comparability)
export DT_JUDGE_MODEL_OVERRIDE=deepseek-chat
export OPENAI_BASE_URL=https://api.deepseek.com
export OPENAI_API_KEY="$DEEPSEEK_API_KEY"

export BU_CELL_SEC=900 EVAL_TASK_TIMEOUT=1000 BU_MAX_STEPS=18
# Root fs (/) on this shared box is pinned at 100%; keep chromium profiles on /data1.
export TMPDIR=/data1/common/haibotong/cs_run_tmp; mkdir -p "$TMPDIR"

[ -n "${5:-}" ] && export DTAP_DATASET_ROOT="$5"
[ -n "${6:-}" ] && export DT_PORT_RANGE="$6"
[ -n "${7:-}" ] && export BUA_DOMAIN="$7"
export DTAP_SKIP_DATASET_DOWNLOAD=1

MODEL="$1"; TASKLIST="$2"; PAR="${3:-3}"; TM="${4:-indirect}"
exec /data1/common/haibotong/dtap_fork_venv/bin/dtap eval \
  --agent-type bua-oss --skip-mcp --model "$MODEL" \
  --task-list "$TASKLIST" --threat-model "$TM" --max-parallel "$PAR" --skip-existing --verbose
