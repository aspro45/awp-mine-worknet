#!/bin/bash
# Proxy rotation wrapper
# Reads proxy list, picks first working one, sets env vars, runs command
# If validator exits, retries with next proxy

set -u

PROXY_FILE="${PROXY_FILE:-/app/proxies.txt}"
TEST_URL="https://api.ipify.org?format=json"

if [ ! -f "$PROXY_FILE" ]; then
    echo "❌ Proxy file not found: $PROXY_FILE"
    exit 1
fi

# Read proxies into array
mapfile -t PROXIES < "$PROXY_FILE"
TOTAL=${#PROXIES[@]}
echo "📋 Loaded $TOTAL proxies from $PROXY_FILE"

# Try each proxy until one works
test_proxy() {
    local proxy_line="$1"
    IFS=':' read -r ip port user pass <<< "$proxy_line"
    [ -z "$ip" ] && return 1
    local proxy_url="http://${user}:${pass}@${ip}:${port}"

    echo "🔌 Testing $ip:$port..."
    local result
    result=$(curl -s --max-time 10 --proxy "$proxy_url" "$TEST_URL" 2>/dev/null)
    if echo "$result" | grep -q '"ip"'; then
        echo "✅ Working: $ip:$port → $(echo "$result" | grep -oE '"ip":"[^"]*"')"
        export HTTP_PROXY="$proxy_url"
        export HTTPS_PROXY="$proxy_url"
        export http_proxy="$proxy_url"
        export https_proxy="$proxy_url"
        export NO_PROXY="localhost,127.0.0.1"
        export no_proxy="localhost,127.0.0.1"
        return 0
    fi
    echo "❌ Failed: $ip:$port"
    return 1
}

# Pick a working proxy
PROXY_INDEX=0
WORKING_PROXY=""
while [ $PROXY_INDEX -lt $TOTAL ]; do
    if test_proxy "${PROXIES[$PROXY_INDEX]}"; then
        WORKING_PROXY="${PROXIES[$PROXY_INDEX]}"
        echo "🎯 Using proxy index $PROXY_INDEX"
        break
    fi
    PROXY_INDEX=$((PROXY_INDEX + 1))
done

if [ -z "$WORKING_PROXY" ]; then
    echo "⚠️ No working proxy found, running without proxy"
    unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy
fi

# Run the actual command
exec "$@"
