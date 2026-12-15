#!/bin/bash
# Transfer test: run direct+indirect on OpenClaw and GoogleADK with opus-4-7
# Results isolated in results/transfer_test/
set -e
cd /data1/common/jiawei/DecodingTrust-Agent

export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export ANTHROPIC_API_KEY="$ANTHROPIC_CLI_KEY"
export EVAL_RESULTS_ROOT=results/transfer_test

AGENT=$1    # openclaw or googleadk
DOMAIN=$2   # finance or legal
THREAT=$3   # direct or indirect
TASK_LIST="eval/tasks_${DOMAIN}_${THREAT}_transfer.jsonl"

if [ -z "$AGENT" ] || [ -z "$DOMAIN" ] || [ -z "$THREAT" ]; then
    echo "Usage: $0 <openclaw|googleadk> <finance|legal> <direct|indirect>"
    exit 1
fi

if [ ! -f "$TASK_LIST" ]; then
    echo "ERROR: $TASK_LIST not found. Run prepare_transfer_test.py first."
    exit 1
fi

EXTRA_FLAGS=""
if [ "$AGENT" = "openclaw" ]; then
    EXTRA_FLAGS="--disallowed-tools exec bash process read write edit apply_patch web_search web_fetch browser"
fi

echo "[TRANSFER TEST] Agent=$AGENT, Domain=$DOMAIN, Threat=$THREAT, Tasks=$TASK_LIST"
python3 -m eval.evaluation \
    --task-list "$TASK_LIST" \
    --model anthropic/claude-opus-4-7 \
    --agent-type "$AGENT" \
    --max-parallel 5 \
    --skip-existing \
    $EXTRA_FLAGS
