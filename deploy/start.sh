#!/bin/sh
# MEDISCAN production start-up (used by the Docker image).
# 1. If started as root, make the data folder writable for the 'mediscan' user, then re-run as that user.
# 2. Start exactly ONE uvicorn worker: SQLite history, start-up migrations and the in-memory
#    upload limiter all assume a single server process.
set -eu

DATA_DIR="${MEDISCAN_DATA_DIR:-/data}"

if [ "$(id -u)" = "0" ]; then
    mkdir -p "$DATA_DIR"
    chown -R mediscan:mediscan "$DATA_DIR"
    exec setpriv --reuid=mediscan --regid=mediscan --init-groups "$0" "$@"
fi

# --proxy-headers: take the client IP and https scheme from the hosting platform's proxy
# (needed for per-IP upload limits). FORWARDED_ALLOW_IPS defaults to '*' because the container
# is only reachable through that proxy; narrow it if your platform documents its proxy addresses.
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port "${PORT:-8000}" \
    --workers 1 \
    --proxy-headers \
    --forwarded-allow-ips "${FORWARDED_ALLOW_IPS:-*}"
