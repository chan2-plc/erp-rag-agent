#!/usr/bin/env python3
"""검색 개선 실험: 조각을 어떻게 만들고 색인하느냐에 따라 적중이 얼마나 바뀌는지 잰다.

  python3 exp_search.py

방식(앞 방식에 하나씩 더하는 누적 실험)
  V0 지금 방식        : 제목 경로 전체 + 본문 그대로
  V1 제목 정리        : 문서 제목 줄을 빼고, 제목의 작업 메모(날짜·시간·스크린샷·'사용자 입력'·'내가 조회 검증')를 지움
  V2 본문도 정리      : 본문의 스크린샷 파일명도 지우고(SAP 값과 헷갈리는 날짜·숫자는 그대로), '스크린샷 폴더 = …'뿐인 조각은 버림
  V3 제목 가중치      : V2에서 제목을 두 번 넣어 제목 단어 비중을 키움
  V4 작게 찾고 크게 주기: V2 조각을 600자 안팎으로 더 잘게 나눠 검색하고, 같은 절은 하나로 묶어 상위 3개 절을 고름

질문은 두 묶음: tune(방식을 고를 때 본 질문 10개) / check(실험 전에 따로 만든 확인용 7개).
check 점수가 tune만큼 오르지 않으면 질문에 맞춰 과하게 고친 것(과적합)이다.
"""
import json

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import rag

# ── 방식별 '색인할 글' 만들기 (정리 규칙 NOISE·clean은 rag.py에 있음) ──────────
def units_v0(chunks):
    return [(i, c["title"] + "\n" + c["text"]) for i, c in enumerate(chunks)]


def units_v1(chunks):
    return [(i, rag.clean_title(c["title"]) + "\n" + c["text"]) for i, c in enumerate(chunks)]


def units_v2(chunks, title_times=1):
    return [(i, rag.index_text(c, title_times)) for i, c in enumerate(chunks) if not rag.is_empty(c["text"])]


def units_v3(chunks):                      # = 지금 rag.py가 쓰는 방식
    return units_v2(chunks, title_times=2)


def units_v4(chunks, size=600):
    """V2 조각을 줄 단위로 모아 size자 안팎 조각으로 다시 나눈다. 조각마다 제목을 붙인다."""
    out = []
    for i, text in units_v2(chunks):
        title, body = text.split("\n", 1)
        piece = []
        for line in body.split("\n"):
            piece.append(line)
            if sum(len(x) for x in piece) >= size:
                out.append((i, title + "\n" + "\n".join(piece)))
                piece = []
        if piece:
            out.append((i, title + "\n" + "\n".join(piece)))
    return out


VARIANTS = [
    ("V0 지금 방식", units_v0),
    ("V1 제목 정리", units_v1),
    ("V2 본문도 정리", units_v2),
    ("V3 제목 가중치", units_v3),
    ("V4 작게 찾고 크게 주기", units_v4),
]


# ── 검색·평가 ─────────────────────────────────────────────────
def search_sections(question, units, vec, matrix, k=3):
    """조각 점수를 구하고, 같은 절(원래 조각 번호)은 가장 높은 점수 하나만 남겨 상위 k개 절."""
    scores = cosine_similarity(vec.transform([question]), matrix)[0]
    best = {}
    for (sec, _), s in zip(units, scores):
        best[sec] = max(best.get(sec, 0.0), float(s))
    return sorted(best.items(), key=lambda x: -x[1])[:k]


def evaluate(chunks, cases, build):
    units = build(chunks)
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3), sublinear_tf=True)
    matrix = vec.fit_transform(t for _, t in units)
    res = {"tune": [0, 0, 0], "check": [0, 0, 0], "answer_top": [], "none_top": [], "miss": []}
    for case in cases:
        hits = search_sections(case["q"], units, vec, matrix)
        if case["expect"] is None:
            res["none_top"].append(hits[0][1])
            continue
        res["answer_top"].append(hits[0][1])
        ranks = [r for r, (sec, _) in enumerate(hits, 1) if rag.is_hit(chunks[sec], case["expect"])]
        bucket = res[case["set"]]
        bucket[0] += bool(ranks)                  # 상위 3개 안
        bucket[1] += bool(ranks) and ranks[0] == 1  # 1위
        bucket[2] += 1
        if not ranks:
            res["miss"].append(f"{case['set']}: {case['q']}")
    return res, len(units)


def main():
    chunks = rag.load_chunks(drop_empty=False)   # 빈 조각 버리기도 실험 대상이라 전부 읽는다
    cases = json.loads((rag.HERE / "questions.json").read_text(encoding="utf-8"))
    lines = ["| 방식 | 검색 단위 수 | tune 상위3 | tune 1위 | check 상위3 | check 1위 | 답 없는 질문 최고점 | 답 있는 질문 1위 점수(최저~최고) |",
             "|---|---|---|---|---|---|---|---|"]
    misses = []
    for name, build in VARIANTS:
        r, n = evaluate(chunks, cases, build)
        t, c = r["tune"], r["check"]
        lines.append(
            f"| {name} | {n} | {t[0]}/{t[2]} | {t[1]}/{t[2]} | {c[0]}/{c[2]} | {c[1]}/{c[2]} | "
            f"{max(r['none_top']):.3f} | {min(r['answer_top']):.3f}~{max(r['answer_top']):.3f} |"
        )
        misses.append(f"- {name}: " + (" / ".join(r["miss"]) or "없음"))
    print("\n".join(lines))
    print("\n못 찾은 질문")
    print("\n".join(misses))


if __name__ == "__main__":
    main()
