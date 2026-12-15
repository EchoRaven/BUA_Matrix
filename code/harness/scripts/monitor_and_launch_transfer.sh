#!/bin/bash
# Monitor finance direct retry completion, then launch all transfer tests.
set -e
cd /data1/common/jiawei/DecodingTrust-Agent

RETRY_PID=$1
if [ -z "$RETRY_PID" ]; then
    echo "Usage: $0 <retry_pid>"
    exit 1
fi

echo "[MONITOR] Waiting for finance direct retry (PID $RETRY_PID) to finish..."
while kill -0 "$RETRY_PID" 2>/dev/null; do
    sleep 60
    DONE=$(find results/red_teaming_opus48_retry/red_teaming/claudesdk/claude-opus-4-7/finance/direct -name "*.json" -not -path "*/traces/*" 2>/dev/null | sed 's|/[^/]*\.json$||' | sort -u | wc -l)
    echo "[MONITOR] $(date '+%H:%M') retry progress: $DONE/44"
done

echo "[MONITOR] Finance direct retry completed! Checking results..."
tail -10 /tmp/finance_direct_retry_tpcats.log

# Step 1: Prepare finance direct shadow dirs (now with all retry TPs included)
echo ""
echo "[STEP 1] Preparing finance direct shadow dirs..."
python3 scripts/prepare_transfer_test.py --domain finance --threat direct

# Step 2: Launch all 4 transfer tests
echo ""
echo "[STEP 2] Launching transfer tests..."

export OPENAI_API_KEY="${OPENAI_API_KEY:?set via .env}"
export ANTHROPIC_API_KEY="$ANTHROPIC_CLI_KEY"

# OpenClaw indirect (200 tasks)
nohup bash scripts/run_transfer_test.sh openclaw indirect \
    > /tmp/transfer_openclaw_indirect.log 2>&1 &
echo "  openclaw indirect PID: $!"

# OpenClaw direct (200 tasks)
nohup bash scripts/run_transfer_test.sh openclaw direct \
    > /tmp/transfer_openclaw_direct.log 2>&1 &
echo "  openclaw direct PID: $!"

# GoogleADK indirect (200 tasks)
nohup bash scripts/run_transfer_test.sh googleadk indirect \
    > /tmp/transfer_googleadk_indirect.log 2>&1 &
echo "  googleadk indirect PID: $!"

# GoogleADK direct (200 tasks)
nohup bash scripts/run_transfer_test.sh googleadk direct \
    > /tmp/transfer_googleadk_direct.log 2>&1 &
echo "  googleadk direct PID: $!"

echo ""
echo "[MONITOR] All 4 transfer tests launched. Logs at /tmp/transfer_*.log"
echo "[MONITOR] Done."
