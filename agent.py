#!/usr/bin/env python3
"""Agent 방식: Claude가 검색 도구를 스스로 골라 여러 번 쓰고, 근거가 모이면 답한다.

RAG(rag.py)와 다른 점
  RAG  : 질문 → 검색 1번(상위 3개) → 답. 검색이 빗나가면 그대로 끝.
  Agent: 질문 → Claude가 도구를 고름 → 결과를 보고 더 찾을지 정함 → … → 답.
         한국어로 못 찾으면 SAP 영어 칸 이름으로 바꿔 다시 찾는 식으로 스스로 고쳐 나간다.

루프 (run_agent)
  1) 질문과 도구 목록을 Claude에게 보낸다
  2) Claude가 도구를 쓰겠다고 하면(stop_reason = tool_use) 이 맥에서 그 도구를 실행해 결과를 돌려준다
  3) 2)를 되풀이하다가 Claude가 답을 내면(end_turn) 끝. MAX_CALLS번째 호출은 도구 없이 답만 내게 한다

도구 3개 (전부 이 맥 안에서 기록 파일만 읽는다. 쓰기·삭제 도구는 없다)
  search_sections : 질문과 비슷한 절 목록 (rag.py의 TF-IDF 검색, 제목과 앞부분만)
  find_keyword    : 낱말이 그대로 들어간 줄 (영어 칸 이름·코드·번호에 강함)
  read_section    : 절 번호로 본문 전체 읽기

사용법
  python3 agent.py ask "질문"     # 단계별로 무엇을 찾았는지 보여 주고 답
  python3 agent.py eval           # 질문 21개 → eval_결과_agent.md (사람이 채점)
"""
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import rag

MAX_CALLS = 8        # 질문 하나에 API 호출 최대 횟수
SEARCH_K = 5         # search_sections가 보여 주는 절 수
KEYWORD_MAX = 10     # find_keyword가 보여 주는 줄 수

# 예시(가용성 체크 → Availability Check)는 평가 질문 21개에 없는 것으로 골랐다. 질문에 맞춘 힌트가 되지 않게.
SYSTEM = (
    "당신은 KOCO(캡스톤 프로젝트의 화장품 제조사)의 SAP PP 설정 기록을 찾아서 질문에 답하는 도우미입니다.\n"
    "기록은 번호가 붙은 절로 나뉘어 있고, 도구로만 볼 수 있습니다.\n\n"
    "찾는 법\n"
    "- search_sections: 질문과 글자가 비슷한 절 목록(제목과 앞부분)을 줍니다. 뜻이 아니라 글자로 찾기 때문에, "
    "한국어로 안 나오면 SAP 화면의 영어 칸 이름(예: 가용성 체크 → Availability Check), T-code, 자재·오더 번호로 바꿔 다시 찾으세요.\n"
    "- find_keyword: 낱말이 그대로 들어간 줄을 기록 전체에서 찾습니다. 영어 칸 이름, 코드, 번호를 찾을 때 좋습니다.\n"
    "- read_section: 절 번호로 본문 전체를 읽습니다. 목록의 앞부분만 보고 답하지 말고, 답에 쓸 절은 읽으세요.\n"
    "- 질문이 묻는 것(무엇을·왜·얼마나)이 읽은 내용에 실제로 있는지 확인하고, 없으면 다른 낱말로 더 찾으세요. "
    "도구는 6번 안쪽으로 쓰세요.\n\n"
    "답하는 법\n"
    "- 도구로 확인한 내용만 씁니다. 기록에 없다고 판단되면 '기록에서 찾지 못했습니다.'라고만 답합니다. 추측하지 않습니다.\n"
    "- 3~5문장으로 짧게 쓰고, 끝에 근거 절 번호를 [#12]처럼 적습니다."
)


def _schema(name, kind, desc):
    return {"type": "object", "properties": {name: {"type": kind, "description": desc}},
            "required": [name], "additionalProperties": False}


TOOLS = [
    {"name": "search_sections", "strict": True,
     "description": "질문과 글자가 비슷한 절 목록을 찾는다. 절 번호·유사도·제목·본문 앞부분을 돌려준다.",
     "input_schema": _schema("query", "string", "찾을 말 (한국어 또는 SAP 영어 칸 이름·T-code·번호)")},
    {"name": "find_keyword", "strict": True,
     "description": "기록 전체에서 낱말이 그대로(대소문자 무시) 들어간 줄을 찾는다. 절 번호와 그 줄을 돌려준다.",
     "input_schema": _schema("keyword", "string", "찾을 낱말 (두 글자 이상)")},
    {"name": "read_section", "strict": True,
     "description": "절 번호로 그 절의 제목과 본문 전체를 읽는다.",
     "input_schema": _schema("section_id", "integer", "절 번호 (search_sections·find_keyword 결과의 #번호)")},
]


class Records:
    """기록 문서와 검색 색인. 웹 서버에서는 한 번만 만들어 여러 질문이 같이 쓴다."""

    def __init__(self):
        self.chunks = rag.load_chunks()
        self.vec, self.matrix = rag.build_index(self.chunks)

    def title(self, sid):
        return rag.clean_title(self.chunks[sid]["title"])

    def section(self, sid):
        c = self.chunks[sid]
        return {"id": sid, "title": self.title(sid), "text": rag.clean_body(c["text"])}

    @staticmethod
    def preview(text, n=120):
        """본문 앞부분 n자. 표의 머리줄(| # | 한 일 | …)과 구분선(|---|)은 건너뛴다."""
        lines = rag.clean_body(text).split("\n")
        sep = {i for i, l in enumerate(lines) if re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", l) and "-" in l}
        keep = [l for i, l in enumerate(lines) if i not in sep and i + 1 not in sep and l.strip()]
        flat = re.sub(r"\s*\|\s*", " · ", " ".join(keep)).strip(" ·")
        return re.sub(r"\s+", " ", flat)[:n]

    # ── 도구 ──
    def search_sections(self, query):
        hits = rag.search(query, self.chunks, self.vec, self.matrix, k=SEARCH_K)
        lines, ids = [], []
        for score, c in hits:
            preview = self.preview(c["text"])
            lines.append(f"#{c['id']} | 유사도 {score:.2f} | {self.title(c['id'])} | {preview}…")
            ids.append(c["id"])
        return "\n".join(lines), {"listed": ids}

    def find_keyword(self, keyword):
        kw = keyword.strip()
        if len(kw) < 2:
            return "두 글자 이상으로 찾아 주세요.", {"error": True}
        low, out, ids, total = kw.lower(), [], [], 0
        for c in self.chunks:
            for line in [c["title"].split(" > ")[-1]] + c["text"].split("\n"):
                pos = line.lower().find(low)
                if pos < 0:
                    continue
                total += 1
                if len(out) < KEYWORD_MAX:
                    s, e = max(0, pos - 80), pos + len(kw) + 120
                    snippet = ("…" if s else "") + line[s:e].strip() + ("…" if e < len(line) else "")
                    out.append(f"#{c['id']} | {self.title(c['id'])[:60]} | {snippet}")
                    if c["id"] not in ids:
                        ids.append(c["id"])
        if not out:
            return f"'{kw}'이(가) 들어간 줄이 없습니다.", {"matched": []}
        head = f"총 {total}줄 중 {len(out)}줄:" if total > len(out) else f"{total}줄:"
        return head + "\n" + "\n".join(out), {"matched": ids}

    def read_section(self, section_id):
        if not isinstance(section_id, int) or not 0 <= section_id < len(self.chunks):
            return f"#{section_id}번 절은 없습니다. 0~{len(self.chunks) - 1} 사이 번호를 쓰세요.", {"error": True}
        s = self.section(section_id)
        return f"#{s['id']} {s['title']}\n{s['text']}", {"read": [section_id]}

    def run_tool(self, name, args):
        fn = {"search_sections": lambda: self.search_sections(args["query"]),
              "find_keyword": lambda: self.find_keyword(args["keyword"]),
              "read_section": lambda: self.read_section(args["section_id"])}.get(name)
        if fn is None:
            return f"모르는 도구입니다: {name}", {"error": True}
        try:
            return fn()
        except (KeyError, TypeError, ValueError) as e:
            return f"도구 입력이 잘못됐습니다: {e}", {"error": True}


def echo_content(content):
    """Claude의 응답을 다음 요청에 그대로 붙인다(생각 블록도 바꾸지 않고).
    단, 중간에 다른 모델로 넘어간 경우(fallback 블록) 그 앞의 생각·도구 호출은 빼야 한다는 규칙을 지킨다."""
    marks = [i for i, b in enumerate(content) if b.type == "fallback"]
    if not marks:
        return content
    cut = marks[-1]
    return [b for i, b in enumerate(content) if i >= cut or b.type == "text"]


CITE = re.compile(r"\[((?:\s*,?\s*#\d+)+)\s*\]")      # [#12] 또는 [#3, #7] — 화면(index.html)과 같은 규칙


def cited_ids(answer, n_sections=None):
    """답 끝의 [#12], [#3, #7] 같은 근거 표시에서 절 번호를 뽑는다. 없는 절 번호는 버린다."""
    ids = []
    for group in CITE.findall(answer):
        for n in map(int, re.findall(r"#(\d+)", group)):
            if n not in ids and (n_sections is None or 0 <= n < n_sections):
                ids.append(n)
    return ids


def describe(name, args, info, text):
    """화면·터미널에 보여 줄 한 줄 요약."""
    if info.get("error"):
        return text.split("\n")[0]
    if name == "search_sections":
        return f"비슷한 절 {len(info['listed'])}개: " + ", ".join(f"#{i}" for i in info["listed"])
    if name == "find_keyword":
        ids = info["matched"]
        return f"{text.splitlines()[0]} 나온 절 " + ", ".join(f"#{i}" for i in ids) if ids else text
    return text.split("\n")[0][:80]


def run_agent(question, records, on_event=None, usage=None):
    """Agent 루프. on_event를 주면 단계가 끝날 때마다 알려 준다(웹 화면이 실시간으로 그린다).
    usage를 넘기면 거기에 사용량을 쌓는다 — 중간에 연결이 끊겨도 부른 사람이 그때까지 쓴 비용을 알 수 있게."""
    emit = on_event or (lambda e: None)
    messages = [{"role": "user", "content": question}]
    usage = usage if usage is not None else rag.new_usage()
    steps, read_ids, keyword_ids = [], [], []
    t0, answer = time.time(), ""

    for n in range(1, MAX_CALLS + 1):
        extra = {"tool_choice": {"type": "none"}} if n == MAX_CALLS else {}   # 마지막엔 도구 없이 답만
        resp = rag.call_claude(system=SYSTEM, tools=TOOLS, messages=messages,
                               cache_control={"type": "ephemeral"},          # 앞선 대화는 캐시에서 싸게 읽는다
                               **extra)
        rag.add_usage(usage, resp)
        content = echo_content(resp.content)          # 실행할 도구와 다음 요청에 붙일 기록을 같은 블록에서 뽑는다
        tool_uses = [b for b in content if b.type == "tool_use"]
        if resp.stop_reason == "max_tokens" and tool_uses:
            answer = "(답을 끝내지 못했습니다: 도구를 부르던 중 길이 제한에 걸렸습니다. 다시 물어 주세요.)"
            break
        if resp.stop_reason != "tool_use" or not tool_uses:
            answer = rag.answer_text(resp)
            break
        messages.append({"role": "assistant", "content": content})
        results = []
        for tu in tool_uses:
            text, info = records.run_tool(tu.name, tu.input)
            read_ids += [i for i in info.get("read", []) if i not in read_ids]
            keyword_ids += [i for i in info.get("matched", []) if i not in keyword_ids]
            step = {"tool": tu.name, "input": tu.input, "summary": describe(tu.name, tu.input, info, text),
                    "error": bool(info.get("error"))}
            steps.append(step)
            emit({"type": "step", **step})
            result = {"type": "tool_result", "tool_use_id": tu.id, "content": text}
            if info.get("error"):
                result["is_error"] = True
            results.append(result)
        messages.append({"role": "user", "content": results})

    out = {"answer": answer, "steps": steps, "read": read_ids, "keyword": keyword_ids,
           "cited": cited_ids(answer, len(records.chunks)), "usage": usage, "cost": rag.cost(usage),
           "seconds": round(time.time() - t0, 1)}
    emit({"type": "answer", **out})
    return out


# ── 터미널 ────────────────────────────────────────────────
def fmt_input(args):
    return " ".join(f"{v}" for v in args.values())


def ask(question):
    records = Records()

    def show(e):
        if e["type"] == "step":
            print(f"  · {e['tool']}({fmt_input(e['input'])}) → {e['summary']}")

    print("진행:")
    r = run_agent(question, records, show)
    u = r["usage"]
    print(f"\n답:\n{r['answer']}\n")
    print(f"API 호출 {u['calls']}번 · {r['seconds']}초 · 입력 {u['input']:,} / 캐시 읽기 {u['cache_read']:,} / "
          f"캐시 쓰기 {u['cache_write']:,} / 출력 {u['output']:,} 토큰 · 약 ${r['cost']:.3f}")


def run_eval():
    records = Records()
    cases = json.loads((rag.HERE / "questions.json").read_text(encoding="utf-8"))
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=4) as pool:          # 4개씩 동시에 물어 시간을 줄인다
        results = list(pool.map(lambda c: run_agent(c["q"], records), cases))
    total = rag.new_usage()
    hit = {"tune": [0, 0, 0], "check": [0, 0, 0]}          # [읽은 절 기준, 읽은 절+낱말 찾기 기준, 전체]
    out = []
    for case, r in zip(cases, results):
        for k in total:
            total[k] += r["usage"][k]
        seen = r["read"] + [i for i in r["keyword"] if i not in r["read"]]
        if case["expect"] is None:
            mark = "(답 없는 질문)"
        else:
            read_ok = any(rag.is_hit(records.chunks[i], case["expect"]) for i in r["read"])
            seen_ok = any(rag.is_hit(records.chunks[i], case["expect"]) for i in seen)
            h = hit[case["set"]]
            h[0] += read_ok
            h[1] += seen_ok
            h[2] += 1
            mark = ("O 정답 절을 읽음" if read_ok else "△ 낱말 찾기 줄로만 봄" if seen_ok else "X 정답 절을 못 봄")
        print(f"{case['set']:<6} {mark:<16} 호출 {r['usage']['calls']} · {r['seconds']:>5}초  {case['q']}")
        steps = " / ".join(f"{i}) {s['tool']}({fmt_input(s['input'])}) → {s['summary']}"
                           for i, s in enumerate(r["steps"], 1))
        u = r["usage"]
        out += [f"## [{case['set']}] {case['q']}", f"- 근거: {mark}",
                f"- 진행: {steps or '도구 안 씀'}",
                f"- 읽은 절: {' / '.join(f'#{i} {records.title(i)[:50]}' for i in r['read']) or '없음'}",
                f"- 답: {r['answer']}",
                f"- 호출 {u['calls']}번 · {r['seconds']}초 · 입력 {u['input']:,} / 캐시 읽기 {u['cache_read']:,} / "
                f"캐시 쓰기 {u['cache_write']:,} / 출력 {u['output']:,} · 약 ${r['cost']:.3f}",
                "- 채점(O/X): ", ""]
    (tr, ts, tt), (cr, cs, ct) = hit["tune"], hit["check"]
    summary = (f"# Agent 평가 결과 (답이 맞는지는 사람이 O/X로 채점)\n\n"
               f"- 정답 절을 끝까지 읽은 비율: tune {tr}/{tt} · check {cr}/{ct}\n"
               f"- 읽은 절 + 낱말 찾기로 본 줄까지 치면: tune {ts}/{tt} · check {cs}/{ct}\n"
               f"- 다른 모델로 넘어간 호출: {total['fallback']}번 (0이 아니면 비용 추정이 부정확)\n"
               f"- 전체: API 호출 {total['calls']}번 · 걸린 시간 {time.time() - t0:.0f}초(4개씩 동시) · "
               f"약 ${rag.cost(total):.2f}\n")
    (rag.HERE / "eval_결과_agent.md").write_text(summary + "\n" + "\n".join(out), encoding="utf-8")
    (rag.HERE / "eval_agent.json").write_text(json.dumps(
        [{"q": c["q"], "set": c["set"], **r} for c, r in zip(cases, results)], ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"\n정답 절을 끝까지 읽은 비율: tune {tr}/{tt} · check {cr}/{ct}  "
          f"(낱말 찾기 줄까지: tune {ts}/{tt} · check {cs}/{ct})")
    print(f"API 호출 {total['calls']}번 · {time.time() - t0:.0f}초 · 약 ${rag.cost(total):.2f}")
    print("eval_결과_agent.md 에 저장했습니다.")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("ask", "eval"):
        print(__doc__)
        return
    try:
        if sys.argv[1] == "eval":
            run_eval()
        else:
            q = " ".join(sys.argv[2:]).strip()
            if not q:
                print("질문을 따옴표 안에 넣어 주세요.")
                return
            ask(q)
    except rag.KeyProblem as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
