#!/bin/bash
# Performance patches for max speed validation
set -e

RUNTIME="/app/mine-skill/scripts/validator_runtime.py"
ENGINE="/app/mine-skill/scripts/evaluation_engine.py"
CLIENT="/app/mine-skill/lib/platform_client.py"

# 1. LLM executor: 1 thread → 10 threads (parallel LLM calls)
if grep -q 'max_workers=1' "$ENGINE"; then
    sed -i 's/ThreadPoolExecutor(max_workers=1)/ThreadPoolExecutor(max_workers=10)/' "$ENGINE"
    echo "✅ LLM executor: 1→10 threads"
fi

# 2. WS receive timeout: 30s → 10s (faster HTTP fallback)
if grep -q 'WS_RECEIVE_TIMEOUT = 30' "$RUNTIME"; then
    sed -i 's/WS_RECEIVE_TIMEOUT = 30.0/WS_RECEIVE_TIMEOUT = 10.0/' "$RUNTIME"
    echo "✅ WS timeout: 30s→10s"
fi

# 3. HTTP client timeout: 30s → 60s (prevent timeouts on slow API)
if [ -f "$CLIENT" ] && grep -q 'timeout=30.0' "$CLIENT"; then
    sed -i 's/timeout=30.0/timeout=60.0/' "$CLIENT"
    echo "✅ HTTP timeout: 30s→60s"
fi

# 4. Heartbeat interval: 55s → 20s (catch platform recovery windows faster)
if grep -q 'HEARTBEAT_INTERVAL = 55' "$RUNTIME"; then
    sed -i 's/HEARTBEAT_INTERVAL = 55/HEARTBEAT_INTERVAL = 20/' "$RUNTIME"
    echo "✅ Heartbeat interval: 55s→20s (catch platform recovery faster)"
fi

# 5. Fix provider: openclaw → openai (use chat/completions for Cerebras compatibility)
MODEL_CFG="/app/mine-skill/crawler/schema_runtime/model_config.py"
if [ -f "$MODEL_CFG" ] && grep -q '"provider": "openclaw"' "$MODEL_CFG"; then
    sed -i 's|"provider": "openclaw"|"provider": "openai"|' "$MODEL_CFG"
    echo "✅ LLM provider: openclaw→openai (fixes Cerebras /chat/completions routing)"
fi

echo "🚀 Performance patches applied"
