#!/usr/bin/env python3
"""ERP 설정 기록으로 답하는 작은 RAG 실습.

RAG = 검색(Retrieval) + 생성(Generation). 네 단계로 돕니다.
  1) 쪼개기: 문서를 제목 단위 조각으로 나눈다
  2) 색인  : 조각을 숫자 벡터로 바꾼다 (여기서는 TF-IDF, 글자 2~3개 단위)
  3) 검색  : 질문도 벡터로 바꿔서 가장 가까운 조각 3개를 고른다
  4) 생성  : 고른 조각만 근거로 주고 Claude가 답하게 한다 (근거에 없으면 모른다고 답)

사용법
  python3 rag.py search "질문"    # 3)까지만. API 키 없이 됨
  python3 rag.py ask "질문"       # 4)까지. ANTHROPIC_API_KEY 필요
  python3 rag.py eval             # 질문 21개로 검색이 맞는지 평가
  python3 rag.py eval --ask       # 답까지 받아서 eval_결과.md에 저장 (사람이 채점)
"""
import json
import re
import sys
import threading
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HERE = Path(__file__).parent
DOC = HERE / "docs" / "PP_Config_기록.md"
TOP_K = 3                      # 근거로 줄 조각 수
MODEL = "claude-opus-5-5"

SYSTEM = (
    "당신은 SAP 설정 기록을 근거로 질문에 답하는 도우미입니다.\n"
    "- [근거] 안에 있는 내용만 사용해서 답합니다.\n"
    "- 근거에 답이 없으면 '기록에서 찾지 못했습니다.'라고만 답합니다. 추측하지 않습니다.\n"
    "- 답은 3~5문장으로 짧게 쓰고, 끝에 사용한 근거 번호를 [1], [2]처럼 적습니다."
)


# ── 1) 쪼개기 ─────────────────────────────────────────────
def load_chunks(drop_empty=True):
    """문서를 제목(#, ##, ###) 단위로 나눈다. 조각 = {'title': 제목 경로, 'text': 본문}
    drop_empty: 작업 메모를 지우고 나면 내용이 거의 없는 조각(스크린샷 경로 한 줄 등)은 버린다."""
    chunks, path, buf = [], {}, []

    def flush():
        body = "\n".join(buf).strip()
        if body:
            title = " > ".join(path[k] for k in sorted(path))
            chunks.append({"title": title, "text": body})
        buf.clear()

    for line in DOC.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"(#{1,3}) (.+)", line)
        if m:
            flush()
            level = len(m.group(1))
            path[level] = m.group(2).strip()
            for deeper in [k for k in path if k > level]:
                del path[deeper]
        else:
            buf.append(line)
    flush()
    if drop_empty:
        chunks = [c for c in chunks if not is_empty(c["text"])]
    for i, c in enumerate(chunks):
        c["id"] = i                                    # 절 번호: 화면과 Agent 도구가 이 번호로 조각을 가리킨다
    return chunks


# ── 2) 색인 ───────────────────────────────────────────────
# 기록 곳곳에 붙은 작업 메모. 질문과 상관없는 글자라서 검색에서는 지운다(근거로 줄 때는 원문 그대로).
# 제목의 날짜·시간은 작업 시각이라 지우지만, 본문은 '1/1', '50000001/2', '51.948 kg' 같은 SAP 값과
# 모양이 같아서 스크린샷 파일명만 지운다.
TITLE_NOISE = [
    r"`[^`]*`",                                         # `폴더/`, `파일명`
    r"—?\s*스크린샷[^)]*",                               # '— 스크린샷 폴더 …', '· 스크린샷 21.29.03 …'
    r"(?<![\d/])\d{1,2}/\d{1,2}(/\d{4})?(?![\d/])",      # 11/26, 01/01/2026
    r"(?<![\d.])\d{1,2}:\d[\dx](~\d{1,2}:\d[\dx])?",     # 14:05~14:11, 15:5x
    r"(?<!\d)\d{1,2}시대?",                              # 0시, 17시대
    r"사용자\s*(입력|실행|전기|저장|선택|승인)",
    r"내가\s*\S+\s*조회\s*검증",
    r"조회\s*검증|조회만",
    r"Ch\.\d+\s*[\d.]+(\s*[~·]\s*[\d.]+)*",              # 교재 장 번호 Ch.06 2.10
]
BODY_NOISE = [
    r"(스크린샷\s*)?\d{4}-\d{2}-\d{2}\s+\d{1,2}\.\d{2}\.\d{2}(\.png)?",   # 스크린샷 2026-11-04 14.32.39.png
    r"(?<![\d.])\d{2}\.\d{2}\.\d{2}\.png",                              # · 01.44.32.png
]


def clean(s, rules):
    for p in rules:
        s = re.sub(p, " ", s)
    s = re.sub(r"\(\s*[,·\s]*", "(", s)                  # 지우고 남은 구분점 정리: '( , CO 담당 · · )' → '(CO 담당)'
    s = re.sub(r"[,·\s]*\)", ")", s)
    s = re.sub(r"·(\s*·)+", "·", s)
    s = re.sub(r"\(\)", " ", s)                          # 빈 괄호
    return re.sub(r"[ \t]+", " ", s).strip()


def clean_body(text):
    return clean(text, BODY_NOISE).replace("`", "")    # 본문의 `앱 이름`·`오류 원문`은 백틱만 벗기고 남긴다


def clean_title(title):
    """맨 위 문서 제목은 모든 조각에 똑같이 붙어 있어서 빼고, 나머지 제목은 작업 메모를 지운다."""
    parts = title.split(" > ")
    if len(parts) > 1:
        parts = parts[1:]
    return " > ".join(clean(p, TITLE_NOISE) for p in parts)


def is_empty(text):
    """본문이 '스크린샷 폴더 = …' 같은 안내 줄뿐이면 빈 조각으로 본다."""
    return all(not line.strip() or re.match(r"\s*스크린샷", line) for line in text.split("\n"))


def index_text(chunk, title_times=2):
    """검색에 쓰는 글 = 정리한 제목 × 2 + 정리한 본문. 제목을 두 번 넣어 제목 단어 비중을 키운다."""
    return (clean_title(chunk["title"]) + "\n") * title_times + clean_body(chunk["text"])


def build_index(chunks):
    """조각마다 index_text를 TF-IDF 벡터로 바꾼다.
    한국어는 띄어쓰기만으로 단어가 잘 안 나뉘어서 글자 2~3개 묶음(n-gram)으로 센다."""
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3), sublinear_tf=True)
    matrix = vec.fit_transform(index_text(c) for c in chunks)
    return vec, matrix


# ── 3) 검색 ───────────────────────────────────────────────
def search(question, chunks, vec, matrix, k=TOP_K):
    """질문 벡터와 각 조각 벡터의 코사인 유사도를 구해 높은 순으로 k개."""
    scores = cosine_similarity(vec.transform([question]), matrix)[0]
    order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]   # 점수가 같으면 문서 앞쪽 조각 먼저
    return [(float(scores[i]), chunks[i]) for i in order]


# ── 4) 생성 ───────────────────────────────────────────────
# 1M 토큰당 달러(claude-opus-5-5). 캐시 쓰기 = 입력 × 1.25, 캐시 읽기 = 입력 × 0.05. 비용은 추정치.
PRICE = {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20}


class KeyProblem(Exception):
    """API 키가 없거나 틀렸을 때. 화면·터미널에 그대로 보여 줄 한국어 메시지를 담는다."""


_client = None
_client_lock = threading.Lock()


def call_claude(**kwargs):
    """Claude API 호출 한 번. RAG와 Agent가 같이 쓴다.
    모델·거절 대비 안전장치(fallbacks)는 여기서 한 번만 정한다."""
    global _client
    import anthropic  # pip install anthropic

    with _client_lock:                                # 여러 질문이 동시에 와도 클라이언트는 하나만 만든다
        if _client is None:
            _client = anthropic.Anthropic()           # 환경변수 ANTHROPIC_API_KEY를 읽는다
    try:
        return _client.beta.messages.create(
            model=MODEL,
            max_tokens=4000,                            # 답이 짧은 일이라 낮게(측정 평균 출력 137토큰). 팀 서버 비용 상한도 겸함
            output_config={"effort": "low"},            # 짧은 질의응답이라 낮은 강도
            betas=["server-side-fallback-2026-07-01"],  # 모델이 답을 거절하면 다른 모델로 넘기는 안전장치
            fallbacks="default",
            **kwargs,
        )
    except TypeError as e:                              # 키가 아예 없을 때 SDK가 내는 오류
        if "authentication" not in str(e):
            raise
        raise KeyProblem("API 키가 없습니다. ANTHROPIC_API_KEY 환경변수를 설정한 뒤 다시 실행하세요.") from None
    except anthropic.AuthenticationError:
        raise KeyProblem("API 키가 맞지 않습니다. ANTHROPIC_API_KEY 값을 확인하세요.") from None


def new_usage():
    # fallback = 거절 대비 안전장치로 다른 모델이 답한 호출 수. 0이 아니면 아래 비용 추정(Opus 5.5 단가)이 정확하지 않다
    return {"calls": 0, "input": 0, "output": 0, "cache_write": 0, "cache_read": 0, "fallback": 0}


def add_usage(total, resp):
    u = resp.usage
    total["calls"] += 1
    total["input"] += u.input_tokens or 0
    total["output"] += u.output_tokens or 0
    total["cache_write"] += getattr(u, "cache_creation_input_tokens", 0) or 0
    total["cache_read"] += getattr(u, "cache_read_input_tokens", 0) or 0
    if getattr(resp, "model", MODEL) != MODEL or any(b.type == "fallback" for b in resp.content):
        total["fallback"] += 1


def cost(total):
    return sum(total[k] * PRICE[k] for k in PRICE) / 1_000_000


def answer_text(resp):
    if resp.stop_reason == "refusal":
        return "(모델이 답변을 거절했습니다)"
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    if resp.stop_reason == "max_tokens":
        text += "\n(답이 길이 제한에 걸려 잘렸습니다)"
    return text


def ask_claude_full(question, hits):
    """검색된 조각을 [근거 n]으로 붙여서 Claude에게 한 번 보낸다. 조각은 자르지 않고 통째로 준다.
    돌려주는 것 = (답, 사용량)"""
    context = "\n\n".join(
        f"[근거 {n}] {c['title']}\n{c['text']}" for n, (_, c) in enumerate(hits, 1)
    )
    usage = new_usage()
    resp = call_claude(system=SYSTEM, messages=[{"role": "user", "content": f"{context}\n\n[질문] {question}"}])
    add_usage(usage, resp)
    return answer_text(resp), usage


def ask_claude(question, hits):
    return ask_claude_full(question, hits)[0]


# ── 평가 ──────────────────────────────────────────────────
def is_hit(chunk, expect):
    """정답 판정: 조각 '자기 제목'(경로의 마지막)이 정답 번호로 시작하면 맞음.
    예전에는 제목 경로 어디든 들어 있으면 맞다고 쳐서 '9-1'이 '19-1'에도 걸릴 수 있었다.
    expect는 하나(문자열) 또는 여러 개(목록)."""
    own = chunk["title"].split(" > ")[-1]
    keys = expect if isinstance(expect, list) else [expect]
    return any(re.match(re.escape(k) + r"(?![\d-])", own) for k in keys)


def run_eval(with_answers):
    chunks = load_chunks()
    vec, matrix = build_index(chunks)
    cases = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    score = {"tune": [0, 0], "check": [0, 0]}   # 묶음별 [찾음, 전체]
    rows = []
    for case in cases:
        hits = search(case["q"], chunks, vec, matrix)
        titles = [c["title"] for _, c in hits]
        if case["expect"] is None:            # 문서에 답이 없는 질문
            mark = f"(답 없는 질문) 최고 점수 {hits[0][0]:.2f}"
        else:
            ok = any(is_hit(c, case["expect"]) for _, c in hits)
            score[case["set"]][0] += ok
            score[case["set"]][1] += 1
            mark = "O 찾음" if ok else "X 못 찾음"
        print(f"{case['set']:<6} {mark:<22} {case['q']}")
        answer = ask_claude(case["q"], hits) if with_answers else ""
        rows.append((case, mark, titles, answer))
    (tf, tt), (cf, ct) = score["tune"], score["check"]
    print(f"\n검색 적중 (정답 조각이 상위 {TOP_K}개 안에 있는 비율)")
    print(f"  tune  {tf}/{tt}  ← 방식을 고를 때 본 질문")
    print(f"  check {cf}/{ct}  ← 실험 전에 따로 만든 확인용 질문 (이쪽이 진짜 실력에 가깝다)")
    if with_answers:
        out = ["# 평가 결과 (답이 맞는지는 사람이 O/X로 채점)\n"]
        for case, mark, titles, answer in rows:
            out += [f"## [{case['set']}] {case['q']}", f"- 검색: {mark}", f"- 근거 조각: {' / '.join(titles)}",
                    f"- 답: {answer}", "- 채점(O/X): ", ""]
        (HERE / "eval_결과.md").write_text("\n".join(out), encoding="utf-8")
        print("답변을 eval_결과.md에 저장했습니다.")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("search", "ask", "eval"):
        print(__doc__)
        return
    cmd = sys.argv[1]
    try:
        if cmd == "eval":
            run_eval(with_answers="--ask" in sys.argv)
        else:
            run_question(cmd, " ".join(sys.argv[2:]).strip())
    except KeyProblem as e:
        sys.exit(str(e))


def run_question(cmd, question):
    if not question:
        print("질문을 따옴표 안에 넣어 주세요.")
        return
    chunks = load_chunks()
    vec, matrix = build_index(chunks)
    hits = search(question, chunks, vec, matrix)
    print(f"조각 {len(chunks)}개 중 가까운 {len(hits)}개:")
    for n, (score, c) in enumerate(hits, 1):
        print(f"  [{n}] 유사도 {score:.2f}  {c['title'][:90]}")
    if cmd == "ask":
        print("\n답:\n" + ask_claude(question, hits))


if __name__ == "__main__":
    main()
