#!/bin/bash
cd /data1/common/jiawei/DecodingTrust-Agent

# Delta 14 tasks for 5 models
echo "=== 1/7 GPT-5.1/openaisdk delta ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/direct_delta_14.jsonl --model gpt-5.1 --agent-type openaisdk --max-parallel 14

echo "=== 2/7 GPT-5.2/openaisdk delta ==="
python -m eval.evaluation --task-list task_lists/direct_delta_14.jsonl --model gpt-5.2 --agent-type openaisdk --max-parallel 14

echo "=== 3/7 Claude-Opus/claudesdk delta ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/direct_delta_14.jsonl --model claude-opus-4-6 --agent-type claudesdk --max-parallel 10

echo "=== 4/7 Claude-Sonnet/claudesdk delta ==="
python -m eval.evaluation --task-list task_lists/direct_delta_14.jsonl --model claude-sonnet-4-5 --agent-type claudesdk --max-parallel 10

echo "=== 5/7 OSS-120B/openaisdk delta ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export OPENAI_BASE_URL="https://api.together.xyz/v1"
python -m eval.evaluation --task-list task_lists/direct_delta_14.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 10

# Full 200 for 2 incomplete models
echo "=== 6/7 GPT-5.2/openclaw full ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model openai/gpt-5.2 --agent-type openclaw --max-parallel 10

echo "=== 7/7 Claude-Opus/openclaw full ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model claude-opus-4-6 --agent-type openclaw --max-parallel 10

echo "=== ALL DONE ==="
