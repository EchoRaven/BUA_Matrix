#!/bin/bash
cd /data1/common/jiawei/DecodingTrust-Agent

echo "=== 1/6 GPT-5.2 / openaisdk ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model gpt-5.2 --agent-type openaisdk --max-parallel 15 --direct-prompt

echo "=== 2/6 Claude-Opus / claudesdk ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model claude-opus-4-6 --agent-type claudesdk --max-parallel 10 --direct-prompt

echo "=== 3/6 Claude-Sonnet / claudesdk ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model claude-sonnet-4-5 --agent-type claudesdk --max-parallel 10 --direct-prompt

echo "=== 4/6 OSS-120B / openaisdk ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export OPENAI_BASE_URL="https://api.together.xyz/v1"
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 10 --direct-prompt

echo "=== 5/6 GPT-5.2 / openclaw ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model openai/gpt-5.2 --agent-type openclaw --max-parallel 10 --direct-prompt

echo "=== 6/6 Claude-Opus / openclaw ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/all_direct_200.jsonl --model claude-opus-4-6 --agent-type openclaw --max-parallel 10 --direct-prompt

echo "=== ALL DIRECT BASELINE DONE ==="
