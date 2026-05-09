FROM node:20-slim

# Install system deps (including build tools for native Python packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip python3-venv python3-dev \
    git curl bash jq ca-certificates \
    build-essential libxml2-dev libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install awp-wallet v1.5.0
RUN git clone --depth 1 --branch v1.5.0 https://github.com/awp-core/awp-wallet.git /opt/awp-wallet \
    && cd /opt/awp-wallet && npm install --production 2>/dev/null \
    && mkdir -p /opt/awp-wallet/bin \
    && printf '#!/bin/bash\nexec node /opt/awp-wallet/scripts/wallet-cli.js "$@"\n' > /opt/awp-wallet/bin/awp-wallet \
    && chmod +x /opt/awp-wallet/bin/awp-wallet \
    && ln -sf /opt/awp-wallet/bin/awp-wallet /usr/local/bin/awp-wallet

# Clone latest mine-skill
RUN git clone --depth 1 https://github.com/awp-worknet/mine-skill.git /app/mine-skill

# Install ALL Python deps from requirements-core.txt
RUN pip3 install --break-system-packages -r /app/mine-skill/requirements-core.txt

COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

ENTRYPOINT ["/bin/bash", "/app/entrypoint.sh"]
