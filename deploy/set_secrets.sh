#!/bin/bash
# 맥의 '터미널 앱'에서 직접 실행(Claude Code 채팅 안이 아니라): API 키와 팀 비밀번호를 서버에만 넣는다.
#   사용: bash ~/Projects/erp-rag-mini/deploy/set_secrets.sh <pem 파일 경로> <서버 IP> [--key-only]
#   --key-only: API 키만 바꾼다(팀 비밀번호는 그대로). 키를 새로 만들었을 때
# - 팀 비밀번호는 화면에 안 보이게 입력받는다(8자 이상).
# - API 키는 환경변수 ANTHROPIC_API_KEY → ~/.config/anthropic/api_key 순서로 찾고, 없으면 물어본다.
# - 값은 SSH로 서버의 /etc/koco-rag.env(권한 600)에만 쓰이고, 이 맥이나 화면에는 남지 않는다.
set -euo pipefail
PEM="${1:?pem 파일 경로를 주세요}"
IP="${2:?서버 IP를 주세요}"
KEY_ONLY="${3:-}"

PW=""
if [ "$KEY_ONLY" != "--key-only" ]; then
  IFS= read -r -s -p "팀 비밀번호(8자 이상, 팀원에게 따로 알려 줄 것): " PW; echo
  if [ "${#PW}" -lt 8 ]; then echo "8자 이상으로 해 주세요."; exit 1; fi
  if [[ "$PW" =~ [[:cntrl:]] ]]; then echo "탭 같은 제어 문자는 넣을 수 없습니다."; exit 1; fi
fi

# 키는 ~/.config/anthropic/api_key 파일을 먼저 본다(새 키로 파일을 바꾼 뒤 예전 터미널 창에서 실행해도 새 키가 가게)
KEY=""
if [ -f "$HOME/.config/anthropic/api_key" ]; then KEY="$(tr -d '[:space:]' < "$HOME/.config/anthropic/api_key")"; fi
if [ -z "$KEY" ]; then KEY="${ANTHROPIC_API_KEY:-}"; fi
if [ -z "$KEY" ]; then IFS= read -r -s -p "Anthropic API 키: " KEY; echo; fi
if ! [[ "$KEY" =~ ^[A-Za-z0-9_-]+$ ]]; then echo "API 키 모양이 이상합니다(영문·숫자·_·- 만)."; exit 1; fi

# 값에 특수문자가 있어도 깨지지 않게 JSON으로 보내고, 서버에서 파일을 고친다
PW="$PW" KEY="$KEY" python3 -c 'import json, os; d = {"ANTHROPIC_API_KEY": os.environ["KEY"]}
if os.environ["PW"]: d["KOCO_TEAM_PASSWORD"] = os.environ["PW"]
print(json.dumps(d))' |
ssh -i "$PEM" -o StrictHostKeyChecking=accept-new "ubuntu@$IP" 'sudo python3 -c "
import json, sys
new = json.load(sys.stdin)
path = \"/etc/koco-rag.env\"
lines = [l for l in open(path, encoding=\"utf-8\").read().splitlines() if l.split(\"=\", 1)[0] not in new]
lines += [k + \"=\" + json.dumps(v, ensure_ascii=False) for k, v in new.items()]
import os
tmp = path + \".tmp\"
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, \"w\", encoding=\"utf-8\") as f:
    f.write(\"\\n\".join(lines) + \"\\n\")
os.replace(tmp, path)
" && sudo systemctl restart koco-rag && sleep 2 && systemctl is-active koco-rag'
echo "넣었습니다. 위에 active가 보이면 앱이 켜진 것입니다."
