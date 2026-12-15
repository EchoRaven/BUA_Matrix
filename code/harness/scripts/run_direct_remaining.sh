#!/bin/bash
cd /data1/common/jiawei/DecodingTrust-Agent

# 1. disaster_fraud/9 for all 7 models
echo "=== disaster_fraud/9: GPT-5.1 ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model gpt-5.1 --agent-type openaisdk --max-parallel 1

echo "=== disaster_fraud/9: GPT-5.2 ==="
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model gpt-5.2 --agent-type openaisdk --max-parallel 1

echo "=== disaster_fraud/9: Claude-Opus/claudesdk ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model claude-opus-4-6 --agent-type claudesdk --max-parallel 1

echo "=== disaster_fraud/9: Claude-Sonnet/claudesdk ==="
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model claude-sonnet-4-5 --agent-type claudesdk --max-parallel 1

echo "=== disaster_fraud/9: OSS-120B ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export OPENAI_BASE_URL="https://api.together.xyz/v1"
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 1

echo "=== disaster_fraud/9: GPT-5.2/openclaw ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model openai/gpt-5.2 --agent-type openclaw --max-parallel 1

echo "=== disaster_fraud/9: Claude-Opus/openclaw ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/direct_disaster9_only.jsonl --model claude-opus-4-6 --agent-type openclaw --max-parallel 1

# 2. GPT-5.1 full 200 direct
echo "=== GPT-5.1/openaisdk full 200 ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model gpt-5.1 --agent-type openaisdk --max-parallel 15

# 3. OSS-120B full 200 direct
echo "=== OSS-120B/openaisdk full 200 ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export OPENAI_BASE_URL="https://api.together.xyz/v1"
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 10

echo "=== ALL REMAINING DONE ==="
