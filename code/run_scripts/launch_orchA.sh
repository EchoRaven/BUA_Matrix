#!/bin/bash
cd /data1/common/haibotong/bua_native_attacks
SP=/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad
export TASKSET=$SP/vision_full_taskset.txt
export BU_MODELS=deepseek-flash
export KMAX=24 PORTBASE=38200 STAGGER=1.5 CELL_TIMEOUT=900 BU_MAX_STEPS=18
exec /data1/common/haibotong/.cc_tmp/bu_venv/bin/python /data1/common/haibotong/.cc_tmp/bu_vision_orch.py
