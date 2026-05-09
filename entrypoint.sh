#!/bin/bash
set -e

echo "🚀 Starting MineWork Validator (Official Setup)"
echo "📍 Validator: ${VALIDATOR_ADDRESS}"
echo "🆔 ID: ${VALIDATOR_ID}"

# ── Proxy rotation if PROXY_FILE is set ──
if [ -n "${PROXY_FILE:-}" ] && [ -f "$PROXY_FILE" ]; then
    echo "🌐 Proxy rotation enabled: $PROXY_FILE"
    PROXY_FOUND=""
    while IFS=':' read -r p_ip p_port p_user p_pass; do
        [ -z "$p_ip" ] && continue
        PROXY_URL="http://${p_user}:${p_pass}@${p_ip}:${p_port}"
        echo "🔌 Testing $p_ip:$p_port..."
        IP_RESULT=$(curl -s --max-time 8 --proxy "$PROXY_URL" "https://api.ipify.org" 2>/dev/null)
        if [ -n "$IP_RESULT" ] && [ "$IP_RESULT" = "$p_ip" ]; then
            echo "✅ Working: $IP_RESULT"
            export HTTP_PROXY="$PROXY_URL"
            export HTTPS_PROXY="$PROXY_URL"
            export http_proxy="$PROXY_URL"
            export https_proxy="$PROXY_URL"
            export NO_PROXY="localhost,127.0.0.1"
            export no_proxy="localhost,127.0.0.1"
            PROXY_FOUND="$p_ip:$p_port"
            break
        fi
        echo "❌ Skip: $p_ip:$p_port"
    done < "$PROXY_FILE"
    if [ -n "$PROXY_FOUND" ]; then
        echo "🎯 Active proxy: $PROXY_FOUND"
    else
        echo "⚠️ No working proxy — running without proxy"
    fi
fi

# ── Configure awp-wallet ──
# awp-wallet stores data in ~/.openclaw-wallet/wallets/{walletId}/
WALLET_ID="${VALIDATOR_ID:-default}"
export AWP_AGENT_ID="${WALLET_ID}"
WALLET_DIR="/root/.openclaw-wallet/wallets/${WALLET_ID}"

mkdir -p "${WALLET_DIR}/sessions"
chmod 700 "${WALLET_DIR}/sessions"

# wallet.json — the actual key
cat > "${WALLET_DIR}/wallet.json" << EOF
{"privateKey": "${VALIDATOR_PRIVATE_KEY}", "address": "${VALIDATOR_ADDRESS}"}
EOF
chmod 600 "${WALLET_DIR}/wallet.json"

# meta.json
cat > "${WALLET_DIR}/meta.json" << EOF
{"address": "${VALIDATOR_ADDRESS}", "smartAccounts": {}}
EOF
chmod 600 "${WALLET_DIR}/meta.json"

# .session-secret — 32 random hex bytes
head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n' > "${WALLET_DIR}/.session-secret"
chmod 600 "${WALLET_DIR}/.session-secret"

# wallets.json registry
cat > "/root/.openclaw-wallet/wallets.json" << EOF
{"${WALLET_ID}": "${VALIDATOR_ADDRESS}"}
EOF

# Verify wallet
echo "🔑 Verifying wallet..."
awp-wallet receive 2>&1 || echo "⚠️ awp-wallet receive failed (non-critical)"

# ── Set mine-skill env vars ──
export AWP_WALLET_BIN="/usr/local/bin/awp-wallet"
export PLATFORM_BASE_URL="https://api.minework.net"
export EIP712_DOMAIN_NAME="aDATA"
export EIP712_CHAIN_ID="8453"
export EIP712_DOMAIN_VERSION="1"
export EIP712_VERIFYING_CONTRACT="0xAB41eE5C44D4568aD802D104A6dAB1Fe09C590D1"

# LLM config (Cerebras)
export MINE_GATEWAY_PROVIDER="${MINE_GATEWAY_PROVIDER:-openai}"
export MINE_GATEWAY_BASE_URL="${MINE_GATEWAY_BASE_URL:-https://api.cerebras.ai/v1}"

cd /app/mine-skill

# ── Apply patches (Cerebras compatibility + performance) ──
if [ -f /app/patch-performance.sh ]; then
    bash /app/patch-performance.sh
fi

# ── Run doctor ──
echo "🩺 Running validator doctor..."
python3 scripts/run_tool.py doctor 2>&1 || echo "⚠️ Doctor completed with warnings"

# ── Start validator (foreground mode) ──
echo "🎬 Starting validator..."
exec python3 scripts/run_tool.py run-validator-worker
