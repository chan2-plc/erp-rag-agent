#!/bin/bash
# EC2(Ubuntu 24.04)에서 실행: 패키지 설치 → 가상환경 → 서비스·Caddy 등록. 여러 번 실행해도 된다.
#   사용: bash ~/erp-rag-mini/deploy/setup.sh <접속 주소, 예: 3-35-100-20.sslip.io>
# API 키·팀 비밀번호는 여기서 넣지 않는다(맥에서 set_secrets.sh로). 둘이 들어가 있을 때만 앱을 켠다.
set -euo pipefail
HOST="${1:?접속 주소를 주세요. 예: 3-35-100-20.sslip.io}"
APP=/home/ubuntu/erp-rag-mini
if ! [[ "$HOST" =~ ^[a-z0-9.-]+$ ]]; then echo "접속 주소는 소문자·숫자·점·하이픈만 됩니다: $HOST"; exit 1; fi

sudo apt-get update -y -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q python3-venv caddy

python3 -m venv "$APP/.venv"
"$APP/.venv/bin/pip" install -q --upgrade pip
"$APP/.venv/bin/pip" install -q -r "$APP/deploy/requirements.txt"
mkdir -p "$APP/var" && chmod 700 "$APP/var"

sudo cp "$APP/deploy/koco-rag.service" /etc/systemd/system/koco-rag.service
# 새 Caddy 설정은 검사를 통과할 때만 바꿔 끼운다
sed "s/__HOST__/$HOST/" "$APP/deploy/Caddyfile" > /tmp/Caddyfile.new
caddy validate --adapter caddyfile --config /tmp/Caddyfile.new
sudo install -m 644 /tmp/Caddyfile.new /etc/caddy/Caddyfile && rm -f /tmp/Caddyfile.new
if ! sudo test -f /etc/koco-rag.env; then
  sed "s/__HOST__/$HOST/" "$APP/deploy/koco-rag.env.example" | sudo tee /etc/koco-rag.env >/dev/null
fi
sudo sed -i "s/^KOCO_PUBLIC_HOST=.*/KOCO_PUBLIC_HOST=$HOST/" /etc/koco-rag.env
sudo chmod 600 /etc/koco-rag.env

sudo systemctl daemon-reload
sudo systemctl enable --now caddy >/dev/null
sudo systemctl reload caddy
sudo systemctl enable koco-rag >/dev/null
if sudo grep -qE '^ANTHROPIC_API_KEY=.+' /etc/koco-rag.env && sudo grep -qE '^KOCO_TEAM_PASSWORD=.+' /etc/koco-rag.env; then
  sudo systemctl restart koco-rag
  echo "앱을 켰습니다: https://$HOST"
else
  echo "설치 끝. API 키와 팀 비밀번호가 아직 없어서 앱은 켜지 않았습니다 → 맥에서 deploy/set_secrets.sh 실행"
fi
