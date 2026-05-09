#!/bin/bash
# Performance patches for MineWork validator
# Fixes: 1) LLM executor single-thread bottleneck
#        2) Hardcoded concurrency=5 ignoring env var
#        3) WS receive timeout too long

set -e

RUNTIME="/app/mine-skill/scripts/validator_runtime.py"
ENGINE="/app/mine-skill/scripts/evaluation_engine.py"

# 1. Fix _LLM_EXECUTOR: single thread → 10 threads for parallel LLM calls
if grep -q 'max_workers=1' "$ENGINE"; then
    sed -i 's/ThreadPoolExecutor(max_workers=1)/ThreadPoolExecutor(max_workers=10)/' "$ENGINE"
    echo "✅ Patched evaluation_engine.py: LLM executor 1→10 threads"
fi

# 2. Fix hardcoded concurrency=5 → read from MINE_VALIDATOR_CONCURRENCY env
if grep -q 'self._concurrency = 5' "$RUNTIME"; then
    sed -i 's/self._concurrency = 5.*/self._concurrency = int(os.environ.get("MINE_VALIDATOR_CONCURRENCY", "20"))/' "$RUNTIME"
    echo "✅ Patched validator_runtime.py: concurrency reads from env (default 20)"
fi

# 3. Reduce WS receive timeout for faster HTTP fallback
if grep -q 'WS_RECEIVE_TIMEOUT = 30' "$RUNTIME"; then
    sed -i 's/WS_RECEIVE_TIMEOUT = 30.0/WS_RECEIVE_TIMEOUT = 10.0/' "$RUNTIME"
    echo "✅ Patched validator_runtime.py: WS timeout 30s→10s"
fi

# 4. Increase platform client HTTP timeout from 30s to 60s for slow API
CLIENT="/app/mine-skill/lib/platform_client.py"
if grep -q 'timeout=30.0' "$CLIENT"; then
    sed -i 's/timeout=30.0/timeout=60.0/' "$CLIENT"
    echo "✅ Patched platform_client.py: HTTP timeout 30s→60s"
fi

echo "🚀 All patches applied"
