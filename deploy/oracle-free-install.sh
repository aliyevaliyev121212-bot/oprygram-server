#!/usr/bin/env bash
# 1-command installer for OpryGram Server + Owner/Admin Web Panel on Ubuntu (e.g., Oracle Cloud Always Free VM).
set -euo pipefail

APP_DIR="${APP_DIR:-$HOME/oprygram-server}"
REPO_URL="https://github.com/aliyevaliyev121212-bot/oprygram-server.git"

echo "==> Installing Docker (if missing)..."
if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
  sudo usermod -aG docker "$USER" || true
fi

if [ ! -d "$APP_DIR" ]; then
  git clone "$REPO_URL" "$APP_DIR"
fi
cd "$APP_DIR"

if [ ! -f .env ]; then
  PUBLIC_IP="$(curl -fsS --max-time 5 https://api.ipify.org || echo '127.0.0.1')"
  PG_PASS="$(openssl rand -hex 16)"
  OWNER_PASS="$(openssl rand -base64 18 | tr -d '/+=' | cut -c1-20)"
  API_TOK="$(openssl rand -hex 24)"

  cat > .env <<EOF
PUBLIC_HOST=${PUBLIC_IP}
PUBLIC_BASE_URL=http://${PUBLIC_IP}:2398
MTPROTO_PORT=2398
ADMIN_PORT=2600
POSTGRES_DB=oprygram
POSTGRES_USER=oprygram
POSTGRES_PASSWORD=${PG_PASS}
OWNER_PASSWORD=${OWNER_PASS}
ADMIN_API_TOKEN=${API_TOK}
PHONE_CODE_PROVIDER=development
DEV_AUTH_CODE=12345
EOF
  chmod 600 .env
  echo "==> Created .env with random secrets (stored ONLY in $APP_DIR/.env)"
fi

echo "==> Opening firewall ports (2398, 2600) if ufw/iptables present..."
if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -q "Status: active"; then
  sudo ufw allow 2398/tcp || true
  sudo ufw allow 2600/tcp || true
fi

echo "==> Starting OpryGram Server (pulls prebuilt image, or builds locally if GHCR unavailable)..."
sudo docker compose pull || sudo docker compose build
sudo docker compose up -d

PUBLIC_IP="$(grep '^PUBLIC_HOST=' .env | cut -d= -f2)"
echo ""
echo "================================================================"
echo "  OpryGram Server is UP!"
echo "  OpryGram.apk (Add Server) : ${PUBLIC_IP}:2398"
echo "  Web Client                : http://${PUBLIC_IP}:2398/"
echo "  OWNER & ADMIN Panel       : http://${PUBLIC_IP}:2600/"
echo "  Check OWNER_PASSWORD with : grep '^OWNER_PASSWORD=' $APP_DIR/.env"
echo "  Logs                      : cd $APP_DIR && sudo docker compose logs -f"
echo "================================================================"
