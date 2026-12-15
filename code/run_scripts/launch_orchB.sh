#!/bin/bash
cd /data1/common/haibotong/bua_native_attacks
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
export TASKSET=$SP/vision_full_taskset.txt
export BU_MODELS=claude-opus-5-5
export BU_CLAUDE_CLI=1
export KMAX=6 PORTBASE=38100 STAGGER=4 CELL_TIMEOUT=1200 BU_MAX_STEPS=18
exec /data1/common/haibotong/.cc_tmp/bu_venv/bin/python /data1/common/haibotong/.cc_tmp/bu_vision_orch.py
