#!/bin/bash
# Wrapper entrypoint: apply patches then run original entrypoint
if [ -f /app/patch-validator.sh ]; then
    bash /app/patch-validator.sh
fi
exec /app/entrypoint.sh
