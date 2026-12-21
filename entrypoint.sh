#!/usr/bin/env bash
set -euo pipefail

cd /app

# Support standard DATABASE_URL (Neon / Supabase / Railway / Render)
if [ -z "${TELESRV_POSTGRES_DSN:-}" ] && [ -n "${DATABASE_URL:-}" ]; then
  export TELESRV_POSTGRES_DSN="$DATABASE_URL"
fi

if [ -z "${TELESRV_POSTGRES_DSN:-}" ]; then
  echo "[ERROR] TELESRV_POSTGRES_DSN (or DATABASE_URL) must be set." >&2
  exit 1
fi

export TELESRV_POSTGRES_MODE="${TELESRV_POSTGRES_MODE:-external}"
export TELESRV_LISTEN="${TELESRV_LISTEN:-0.0.0.0:2398}"
export TELESRV_ADMIN_API_ADDR="${TELESRV_ADMIN_API_ADDR:-127.0.0.1:2599}"
export TELESRV_ADMIN_UI_ADDR="${TELESRV_ADMIN_UI_ADDR:-0.0.0.0:2600}"
export TELESRV_WEBSOCKET_ENABLE="${TELESRV_WEBSOCKET_ENABLE:-true}"
export TELESRV_WEB_CLIENT_ENABLE="${TELESRV_WEB_CLIENT_ENABLE:-true}"
export TELESRV_BLOB_BACKEND="${TELESRV_BLOB_BACKEND:-localfs}"
export TELESRV_BLOB_DIR="${TELESRV_BLOB_DIR:-/data/blobs}"
export TELESRV_BLOB_STAGING_DIR="${TELESRV_BLOB_STAGING_DIR:-/data/blob-staging}"
export TELESRV_IDENTITY_DIR="${TELESRV_IDENTITY_DIR:-/data/identity}"

# OWNER break-glass password (alias OWNER_PASSWORD supported for convenience)
if [ -z "${TELESRV_ADMIN_UI_PASSWORD:-}" ] && [ -n "${OWNER_PASSWORD:-}" ]; then
  export TELESRV_ADMIN_UI_PASSWORD="$OWNER_PASSWORD"
fi

if [ -z "${TELESRV_ADMIN_UI_PASSWORD:-}" ] && [ -z "${TELESRV_ADMIN_UI_TOKEN:-}" ]; then
  GEN_PW="$(openssl rand -base64 18 | tr -d '/+=' | cut -c1-20)"
  export TELESRV_ADMIN_UI_PASSWORD="$GEN_PW"
  echo "[INIT] Generated one-time OWNER panel password (set TELESRV_ADMIN_UI_PASSWORD in .env to persist): ${GEN_PW}"
fi

# Full OWNER wildcard permissions by default; create scoped ADMIN operators inside the panel!
export TELESRV_ADMIN_UI_PERMISSIONS="${TELESRV_ADMIN_UI_PERMISSIONS:-*}"

if [ -z "${TELESRV_ADMIN_API_TOKEN:-}" ]; then
  export TELESRV_ADMIN_API_TOKEN="$(openssl rand -hex 24)"
  echo "[INIT] Generated ephemeral TELESRV_ADMIN_API_TOKEN for internal telesrv <-> telesrv-admin link."
fi

# Keep local login convenient unless overridden by webhook/SMTP
export TELESRV_PHONE_CODE_DELIVERY_PROVIDER="${TELESRV_PHONE_CODE_DELIVERY_PROVIDER:-development}"
export TELESRV_DEV_AUTH_CODE="${TELESRV_DEV_AUTH_CODE:-12345}"

mkdir -p "$TELESRV_BLOB_DIR" "$TELESRV_BLOB_STAGING_DIR" "$TELESRV_IDENTITY_DIR"

echo "================================================================"
echo "  OpryGram Server starting"
echo "  MTProto + Web Client : ${TELESRV_LISTEN}"
echo "  Owner & Admin Panel  : ${TELESRV_ADMIN_UI_ADDR}"
echo "  Admin API (internal) : ${TELESRV_ADMIN_API_ADDR}"
echo "  Public IP/Host       : ${TELESRV_ADVERTISE_IP:-<not set>}"
echo "  PostgreSQL mode      : ${TELESRV_POSTGRES_MODE}"
echo "================================================================"

PIDS=()
cleanup() {
  echo "[STOP] Shutting down OpryGram processes..."
  for pid in "${PIDS[@]:-}"; do
    kill -TERM "$pid" 2>/dev/null || true
  done
  wait || true
}
trap cleanup INT TERM

/app/bin/telesrv &
PIDS+=($!)

# Wait briefly so migrations and Admin API start before Admin Panel accepts requests
sleep 3

/app/bin/telesrv-admin &
PIDS+=($!)

wait -n "${PIDS[@]}"
EXIT_CODE=$?
echo "[EXIT] One of the OpryGram processes exited with code ${EXIT_CODE}"
cleanup
exit "$EXIT_CODE"
