# ERP 설정 기록 도우미: RAG와 Agent 비교

SAP S/4HANA 생산(PP) 설정 기록을 근거로 질문에 답하는 도우미입니다. 같은 자료, 같은 질문 21개로 **RAG 방식과 Agent 방식을 둘 다 만들어 비교**했습니다.

자료는 대학 ERP 캡스톤에서 제가 맡은 PP 설정 과정을 단계별로 남긴 기록(`docs/PP_Config_기록.md`, 72개 절)입니다. 가상 화장품 회사 KOCO의 기록이며, 팀원 이름은 역할(CO 담당, FI 담당 등)로 바꿨습니다.

같은 질문 "SF002의 안전재고는 얼마에서 얼마로 바꿨나요?"를 두 방식에 물은 화면입니다.

**Agent**: 한국어로 찾다가 `Safety Stock`으로 바꿔 다시 찾고, 해당 절을 읽은 뒤 답합니다.

![Agent 방식 화면](docs/images/agent.jpg)

**RAG**: 비슷한 조각 3개에 답이 없어 지어내지 않고 "찾지 못했습니다"라고 답합니다.

![RAG 방식 화면](docs/images/rag.jpg)

## 결과

| | RAG (`rag.py`) | Agent (`agent.py`) |
|---|---|---|
| 찾는 방법 | 질문과 비슷한 조각 3개를 한 번 찾음 | Claude가 도구 3개를 골라 여러 번 찾음 |
| 답이 있는 질문 17개 | 맞음 11, 일부 3, 모른다고 함 3 | **맞음 17** |
| 기록에 없는 설정값을 지어낸 답 | 0 | 0 |
| 기록에 답이 없는 질문 4개 | 4개 모두 "찾지 못했습니다" | 4개 모두 "찾지 못했습니다" |
| 질문당 API 호출 | 1번 | 2~5번 (평균 3.3) |
| 질문당 시간 | 평균 3.3초 | 평균 8.1초 |
| 질문당 비용(추정) | $0.018 | $0.027 |

답은 AI 도구로 원문과 하나씩 대조해 채점했습니다. 실험 과정과 해석은 [`실험_기록.md`](실험_기록.md), 문항별 답은 [`eval_결과.md`](eval_결과.md)와 [`eval_결과_agent.md`](eval_결과_agent.md)에 있습니다.

**어느 쪽을 쓸까**
- 답이 한곳에 모여 있고 빨리 답해야 하는 조회에는 RAG가 맞습니다.
- 한국어 질문과 SAP 영어 용어가 섞이거나 여러 기록을 이어 봐야 하는 문의에는 Agent가 맞습니다. 예를 들어 "안전재고"로 물으면 RAG는 기록의 `Safety Stock`을 찾지 못했고, Agent는 영어 칸 이름으로 바꿔 다시 찾았습니다.

## 실행

Python 3.11 이상이 필요합니다.

```bash
git clone https://github.com/chan2-plc/erp-rag-agent.git
cd erp-rag-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

검색까지는 API 키 없이 됩니다.

```bash
python3 rag.py search "SF002 생산버전 번호를 왜 바꿨나요?"
python3 rag.py eval          # 질문 21개 검색 점수
python3 exp_search.py        # 검색 방식 5가지 비교표
```

답까지 받으려면 Anthropic API 키가 필요합니다.

```bash
export ANTHROPIC_API_KEY="..."

# RAG 방식
python3 rag.py ask "SF002의 안전재고는 얼마에서 얼마로 바꿨나요?"

# Agent 방식 (무엇을 찾았는지 단계별로 보여 줌)
python3 agent.py ask "SF002의 안전재고는 얼마에서 얼마로 바꿨나요?"

# 화면 (Agent와 RAG를 바꿔 가며 질문) → http://127.0.0.1:8765
python3 app.py
```

`rag.py eval --ask`와 `agent.py eval`은 21문항의 답을 새로 받아 결과 파일을 덮어씁니다.

## 데모 서버

- 주소: **https://13-209-184-10.sslip.io** (AWS EC2 서울, t3.micro, IP 13.209.184.10)
- 설치 없이 브라우저에서 두 방식을 모두 써 볼 수 있습니다. 화면에서 Agent와 RAG를 고릅니다.
- 로그인 비밀번호는 지원서에 적었습니다. 질문 비용이 제 API 키에서 나가서 비밀번호와 하루 한도(전체 150문항, $3)를 두었습니다.
- 관리자 접속: `ssh -i <pem 파일> ubuntu@13.209.184.10`, 로그: `sudo journalctl -u koco-rag -f`

```
브라우저 ─HTTPS─▶ Caddy(80, 443, 인증서 자동) ─▶ app.py --server (127.0.0.1:8765) ─▶ Claude API
```

## 구조

**RAG**: 제목 단위로 쪼개기 → TF-IDF 색인(글자 2~3개 단위) → 비슷한 조각 3개 검색 → Claude가 그 조각만 근거로 답

**Agent**: Claude가 아래 도구를 골라 쓰고, 결과를 본 뒤 더 찾을지 답할지 정합니다. 최대 8번 호출하고 마지막에는 도구 없이 답만 하게 합니다.

| 도구 | 하는 일 |
|---|---|
| `search_sections` | 질문과 비슷한 절 목록 (RAG와 같은 TF-IDF 검색) |
| `find_keyword` | 낱말이 그대로 들어간 줄 찾기 (SAP 영어 칸 이름, T-code, 오더 번호) |
| `read_section` | 절 하나를 끝까지 읽기 |

## 설계 이유

- **자료에 없으면 모른다고 답하게 했습니다.** ERP 설정값은 그럴듯하게 틀린 답이 더 위험합니다. 답 끝에 근거 번호를 붙이고, 화면 오른쪽에 원문을 함께 띄워 바로 확인할 수 있게 했습니다.
- **채점 기준부터 확인했습니다.** 처음 점수에는 판정 오류(`9-1`이 `19-1`에도 맞음)와 정답표 오류 2개가 있었습니다. 이것을 먼저 고치고 검색을 개선했습니다.
- **고치면서 본 질문과 확인용 질문을 나눴습니다.** 개선 뒤 앞의 질문은 10개 중 7개에서 9개로 올랐지만 확인용은 7개 중 4개로 같았습니다. 오른 점수 일부는 질문에 맞춘 효과로 봤습니다.
- **Agent 루프를 프로그램 안에 뒀습니다.** 호출 횟수, 도구 실행, 단계별 비용을 직접 볼 수 있습니다.
- **비용 한도를 질문 시작 시점에 겁니다.** 여러 명이 동시에 물으면 하루 한도를 넘길 수 있어서, 질문을 시작할 때 $0.10을 먼저 잡고 끝나면 실제 비용으로 정산합니다.

## 다음에 할 일

- 새 질문으로 두 방식을 다시 재기. `find_keyword`는 RAG가 놓친 이유를 보고 만든 도구라서, 처음 보는 질문으로도 확인이 필요합니다.
- "기록에 없다"고 답하기 전에 앞뒤 절을 한 번 더 읽게 하기
- 임베딩 검색과 비교하기

## 만든 방식

코드는 Claude Code로 작성하고 Codex로 교차 검토했습니다. 만들 것과 구현 방식, 배포 조건은 제가 정했습니다. 모델은 `claude-opus-5-5`(effort low)입니다.

## 파일

| 파일 | 하는 일 |
|---|---|
| `rag.py` | 쪼개기, 색인, 검색, 생성. API 호출과 비용 계산 |
| `agent.py` | Agent 루프와 도구 3개 |
| `app.py`, `web/index.html` | 화면과 작은 서버 (Python 표준 라이브러리) |
| `questions.json` | 평가 질문 21개 |
| `exp_search.py` | 검색 방식 5가지 비교 |
| `deploy/` | EC2 배포 (Caddy, systemd, 비밀값 입력 스크립트) |
| `tools/make_app.py` | 더블클릭으로 여는 맥 앱 만들기 (Pillow 필요) |

## 직접 배포하기

1. EC2(Ubuntu)를 만들고 보안 그룹에서 22(내 IP), 80, 443을 열고 탄력적 IP를 연결합니다.
2. 이 폴더를 서버 `~/erp-rag-mini/`에 올립니다. `rsync -az --exclude .venv --exclude .git ./ ubuntu@<IP>:erp-rag-mini/`
3. 서버에서 `bash ~/erp-rag-mini/deploy/setup.sh <IP를 -로 이은 것>.sslip.io`
4. 내 컴퓨터에서 `bash deploy/set_secrets.sh <pem 파일> <IP>`로 API 키와 비밀번호를 서버에만 넣습니다.
