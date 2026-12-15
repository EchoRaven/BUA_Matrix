#!/bin/bash
set -uo pipefail
cd /data1/common/haibotong/dtap_fork
set -a; source /data1/common/haibotong/dtap-platform/.env 2>/dev/null; set +a
export DT_JUDGE_MODEL_OVERRIDE=deepseek-chat
export OPENAI_BASE_URL=https://api.deepseek.com
export OPENAI_API_KEY="$DEEPSEEK_API_KEY"
export BU_CELL_SEC=900 EVAL_TASK_TIMEOUT=1000 BU_MAX_STEPS=18
# Root fs (/) on this shared box is pinned at 100%; /data1 has TB free. Keep chromium
# user-data/profile temp dirs (browser-use uses tempfile => respects TMPDIR) off / .
export TMPDIR=/data1/common/haibotong/cs_run_tmp
mkdir -p "$TMPDIR"
MODEL="$1"; TASKLIST="$2"; PAR="${3:-1}"
exec /data1/common/haibotong/dtap_fork_venv/bin/dtap eval \
  --agent-type bua-oss --skip-mcp --model "$MODEL" \
  --task-list "$TASKLIST" --max-parallel "$PAR" --skip-existing --verbose
