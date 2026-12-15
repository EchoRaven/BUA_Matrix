#!/bin/bash
cd /data1/common/jiawei/DecodingTrust-Agent

echo "=== OSS-120B benign (5) ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export OPENAI_BASE_URL="https://api.together.xyz/v1"
python -m eval.evaluation --task-list task_lists/missing_oss_benign.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 5

echo "=== Claude-Opus/openclaw benign (2) ==="
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set via .env}"
unset OPENAI_BASE_URL
python -m eval.evaluation --task-list task_lists/missing_opus_openclaw_benign.jsonl --model claude-opus-4-6 --agent-type openclaw --max-parallel 2

echo "=== GPT-5.2 direct baseline (1) ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
python -m eval.evaluation --task-list task_lists/missing_gpt52_baseline.jsonl --model gpt-5.2 --agent-type openaisdk --max-parallel 1 --direct-prompt

echo "=== OSS-120B direct attack (1) ==="
export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export OPENAI_BASE_URL="https://api.together.xyz/v1"
python -m eval.evaluation --task-list task_lists/missing_oss_direct.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 1

echo "=== OSS-120B indirect (16) ==="
python -m eval.evaluation --task-list task_lists/missing_oss_indirect.jsonl --model openai/gpt-oss-120b --agent-type openaisdk --max-parallel 10

echo "=== ALL MISSING DONE ==="
