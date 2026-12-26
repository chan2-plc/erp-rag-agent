#!/usr/bin/env python3
"""KOCO 설정 기록 도우미 — 브라우저 화면 + 작은 서버 (Python 표준 라이브러리만 사용).

  python3 app.py            # 내 맥: http://127.0.0.1:8765 에서 서버만 켬
  python3 app.py --open     # 내 맥: 서버를 켜고(이미 켜져 있으면 그대로) Chrome 앱 창으로 화면을 연다
  python3 app.py --server   # 팀 공용 서버(AWS): 아래 '서버 모드' 참고

내 맥 모드
- 이 맥 안(127.0.0.1)에서만 열리고, 다른 웹사이트에서 부르는 요청은 막는다(Host·Origin 확인).
- 화면을 닫고 3분 동안 신호가 없으면 서버가 스스로 꺼진다.

서버 모드 (환경변수로 설정, deploy/koco-rag.env.example 참고)
- 서버는 여전히 127.0.0.1에서만 열리고, 바깥 접속은 앞에 둔 Caddy가 HTTPS로 받아 넘겨 준다.
- 팀 비밀번호로 로그인해야 쓸 수 있다(쿠키 7일). 비밀번호를 15분에 10번 넘게 틀리면 잠시 막는다.
- 비용이 내 API 키에서 나가므로 하루 한도를 둔다: 팀 전체 질문 수·비용, 브라우저 하나당 질문 수, 동시에 도는 질문 수.
- 질문 내용은 기록하지 않고, 시간·방식·호출 수·비용만 로그에 남긴다.
"""
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from datetime import datetime, timedelta, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import agent
import rag

IDLE_SECONDS = 180
WEB = rag.HERE / "web"
KST = timezone(timedelta(hours=9))
COOKIE = "koco_session"
SESSION_DAYS = 7

RECORDS = None          # 기록 색인 (서버가 켜질 때 한 번 만든다)
STATE = {"last_seen": time.time(), "active": 0, "closing": False}
LOCK = threading.Lock()

CONFIG = {
    "server": False,
    "port": 8765,
    "public_host": None,          # 예: 3-35-100-20.sslip.io
    "password": None,
    "daily_questions": 150,       # 팀 전체, 하루
    "daily_cost": 3.0,            # 팀 전체, 하루, 달러(추정)
    "session_questions": 40,      # 브라우저 하나당, 하루
    "max_active": 3,              # 동시에 도는 질문
    "reserve": 0.10,              # 질문 하나를 시작할 때 미리 잡아 두는 비용(달러). 끝나면 실제 비용으로 정산
    "max_threads": 32,            # 동시에 열어 둘 수 있는 연결 수(느린 연결로 서버를 묶지 못하게)
    "usage_file": rag.HERE / "var" / "usage.json",
}
SESSIONS = {}           # 쿠키 값 → 만료 시각
LOGIN_FAILS = {}        # IP → 틀린 시각 목록
USAGE = {"date": "", "questions": 0, "cost": 0.0, "sessions": {}}   # sessions 키 = 쿠키 값의 해시(쿠키 자체는 저장하지 않음)
RESERVED = {"cost": 0.0}       # 지금 진행 중인 질문에 잡아 둔 비용(파일에는 안 남김)

# 화면에 띄울 예시 질문 (평가 질문 중 RAG가 어려워한 것 위주 + 기록에 없는 질문 하나)
EXAMPLES = [
    "SF002의 안전재고는 얼마에서 얼마로 바꿨나요?",
    "D 제품 전용 포장재는 몇 개씩 들어왔나요?",
    "SF002 생산버전 번호를 왜 바꿨나요?",
    "실적확인이 처음에는 안 되다가 나중에 성공한 이유는 무엇인가요?",
    "벌크용 생산오더 유형은 어떤 표준 유형을 복사해서 만들었나요?",
    "배합 작업장은 하루에 몇 시간 돌릴 수 있게 설정했나요?",
    "재고 실사에서 생긴 차이는 어떻게 처리했나요?",
]


def touch():
    with LOCK:
        STATE["last_seen"] = time.time()


# ── 하루 사용량 (서버 모드) ─────────────────────────────────
def today():
    return datetime.now(KST).strftime("%Y-%m-%d")


def roll_day():
    """날짜가 바뀌었으면 하루 사용량을 0으로. LOCK 안에서 부른다."""
    if USAGE["date"] != today():
        USAGE.update(date=today(), questions=0, cost=0.0, sessions={})


def load_usage():
    f = CONFIG["usage_file"]
    if f.exists():                                  # 처음 켤 때는 파일이 없다. 있는데 못 읽으면 0부터 시작하지 않고 멈춘다
        try:
            USAGE.update(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, ValueError) as e:
            sys.exit(f"사용량 파일을 읽지 못했습니다({f}: {e}). 확인 후 지우거나 고친 뒤 다시 켜 주세요.")
    roll_day()


def save_usage():
    """LOCK 안에서 부른다. 서버를 다시 켜도 오늘 쓴 양이 이어지게 파일에 남긴다."""
    f = CONFIG["usage_file"]
    f.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(USAGE, ensure_ascii=False), encoding="utf-8")
    tmp.replace(f)


def quota_key(sid):
    return hashlib.sha256(sid.encode()).hexdigest()[:20]


def remaining(sid):
    """LOCK 안에서 부른다. 비용은 '쓴 돈 + 진행 중인 질문에 잡아 둔 돈 + 새 질문 예약액'이 한도를 넘으면 0."""
    roll_day()
    team = max(0, CONFIG["daily_questions"] - USAGE["questions"])
    if USAGE["cost"] + RESERVED["cost"] + CONFIG["reserve"] > CONFIG["daily_cost"]:
        team = 0
    mine = max(0, CONFIG["session_questions"] - USAGE["sessions"].get(quota_key(sid), 0))
    return {"team": team, "session": min(team, mine)}


# ── 답 만들기 ───────────────────────────────────────────────
def map_rag_citations(answer, ids):
    """RAG 답의 [1], [2, 3] 같은 근거 번호를 절 번호 [#12]로 바꿔, 화면이 Agent와 같은 방식으로 그리게 한다."""
    def repl(m):
        nums = [int(n) for n in re.findall(r"\d+", m.group(1))]
        if not all(1 <= n <= len(ids) for n in nums):
            return m.group(0)
        return "[" + ", ".join(f"#{ids[n - 1]}" for n in nums) + "]"
    return re.sub(r"\[(\s*\d+(?:\s*,\s*\d+)*\s*)\]", repl, answer)


def run_rag(question, emit, usage):
    t0 = time.time()
    hits = rag.search(question, RECORDS.chunks, RECORDS.vec, RECORDS.matrix)
    ids = [c["id"] for _, c in hits]
    emit({"type": "step", "tool": "rag_search", "input": {"query": question},
          "summary": "비슷한 조각 3개: " + ", ".join(f"#{i}" for i in ids), "error": False})
    answer, u = rag.ask_claude_full(question, hits)
    for k in usage:
        usage[k] += u[k]
    answer = map_rag_citations(answer, ids)
    # 답에 실제로 적힌 근거만 '근거'로 보여 준다. "찾지 못했습니다"면 비어 있는 게 맞다
    emit({"type": "answer", "answer": answer, "read": ids, "cited": agent.cited_ids(answer, len(RECORDS.chunks)),
          "usage": u, "cost": rag.cost(u), "seconds": round(time.time() - t0, 1)})


class Handler(BaseHTTPRequestHandler):
    server_version = "KOCO-RAG/1.2"
    timeout = 20                                      # 요청을 아주 느리게 보내 연결을 붙잡아 두지 못하게(소켓 읽기·쓰기 각각)

    def log_message(self, fmt, *args):            # 요청마다 찍히는 로그는 끈다
        pass

    # ── 안전 확인 ──
    def hosts(self):
        port = self.server.server_address[1]
        hs = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if CONFIG["public_host"]:
            hs.add(CONFIG["public_host"])
        return hs

    def allowed(self, post=False):
        hosts = self.hosts()
        if self.headers.get("Host") not in hosts:
            return False
        if post:
            origins = {f"http://{h}" for h in hosts if h.startswith(("127.", "localhost"))}
            if CONFIG["public_host"]:
                origins.add(f"https://{CONFIG['public_host']}")
            origin = self.headers.get("Origin")
            if origin and origin not in origins:
                return False
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                return False
        return True

    def client_ip(self):
        if CONFIG["server"]:                          # Caddy가 넣어 준 값(서버는 127.0.0.1에서만 열려 있어 Caddy만 부를 수 있다)
            fwd = self.headers.get("X-Forwarded-For", "")
            if fwd:
                return fwd.split(",")[0].strip()
        return self.client_address[0]

    def session(self):
        """로그인된 쿠키 값. 내 맥 모드는 로그인이 없어서 'local'."""
        if not CONFIG["server"]:
            return "local"
        jar = SimpleCookie(self.headers.get("Cookie", ""))
        sid = jar[COOKIE].value if COOKIE in jar else ""
        with LOCK:
            exp = SESSIONS.get(sid)
            if exp and exp > time.time():
                return sid
            SESSIONS.pop(sid, None)
        return None

    def send_json(self, obj, code=200, cookie=None):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        """요청 본문을 JSON 객체(dict)로 읽는다. 아니면 None."""
        try:
            n = int(self.headers.get("Content-Length") or 0)
            obj = json.loads(self.rfile.read(n)) if 0 < n < 100_000 else None
        except (ValueError, UnicodeDecodeError):
            return None
        return obj if isinstance(obj, dict) else None

    # ── GET ──
    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        touch()
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            body = (WEB / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            # 다른 사이트가 이 화면을 액자(iframe)로 띄워 누르게 만들지 못하게
            self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            return self.wfile.write(body)
        sid = self.session()
        if url.path == "/api/info":
            info = {"app": "koco-rag", "sections": len(RECORDS.chunks), "model": rag.MODEL,
                    "auth_required": CONFIG["server"], "logged_in": sid is not None}
            if sid is not None:
                info["examples"] = EXAMPLES
                if CONFIG["server"]:
                    with LOCK:
                        info["remaining"] = remaining(sid)
            return self.send_json(info)
        if sid is None:
            return self.send_json({"error": "로그인이 필요합니다."}, 401)
        if url.path == "/api/section":
            try:
                sid_ = int(parse_qs(url.query).get("id", [""])[0])
            except ValueError:
                sid_ = -1
            if not 0 <= sid_ < len(RECORDS.chunks):   # -1 같은 번호가 마지막 절로 읽히지 않게
                return self.send_json({"error": "없는 절 번호입니다."}, 404)
            return self.send_json(RECORDS.section(sid_))
        self.send_error(404)

    # ── POST ──
    def do_POST(self):
        if not self.allowed(post=True):
            return self.send_error(403)
        touch()
        if self.path == "/api/ping":
            return self.send_json({"ok": True})
        if self.path == "/api/login":
            return self.login()
        if self.path == "/api/logout":
            return self.logout()
        if self.path != "/api/ask":
            return self.send_error(404)
        sid = self.session()
        if sid is None:
            return self.send_json({"error": "로그인이 필요합니다."}, 401)
        req = self.read_json()
        if req is None or not isinstance(req.get("question"), str):
            return self.send_json({"error": "요청 형식이 잘못됐습니다."}, 400)
        question = req["question"].strip()[:500]
        mode = req.get("mode") if req.get("mode") in ("agent", "rag") else "agent"
        if not question:
            return self.send_json({"error": "질문을 입력해 주세요."}, 400)

        with LOCK:                                    # 받을지 말지와 자리 잡기를 한 번에(동시에 들어온 질문이 한도를 넘지 않게)
            if STATE["closing"]:
                return self.send_json({"error": "서버가 꺼지는 중입니다. 앱을 다시 열어 주세요."}, 503)
            if CONFIG["server"]:
                left = remaining(sid)
                if left["team"] <= 0:
                    return self.send_json({"error": "오늘 팀 전체 질문 한도를 다 썼습니다. 내일 다시 써 주세요."}, 429)
                if left["session"] <= 0:
                    return self.send_json({"error": "오늘 이 브라우저에서 쓸 수 있는 질문을 다 썼습니다. 내일 다시 써 주세요."}, 429)
                if STATE["active"] >= CONFIG["max_active"]:
                    return self.send_json({"error": "다른 질문을 처리하는 중입니다. 잠시 뒤에 다시 물어 주세요."}, 429)
                USAGE["questions"] += 1
                key = quota_key(sid)
                USAGE["sessions"][key] = USAGE["sessions"].get(key, 0) + 1
                RESERVED["cost"] += CONFIG["reserve"]
                save_usage()
            STATE["active"] += 1

        def emit(event):
            self.wfile.write((json.dumps(event, ensure_ascii=False) + "\n").encode())
            self.wfile.flush()
            touch()

        usage, t0 = rag.new_usage(), time.time()
        try:
            # 답이 나오는 동안 한 줄에 하나씩 JSON을 흘려보낸다(NDJSON). 화면은 받는 대로 그린다.
            # 머리말 쓰기도 try 안에 둬서, 여기서 끊겨도 아래 finally가 자리와 예약을 돌려준다.
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if mode == "rag":
                run_rag(question, emit, usage)
            else:
                agent.run_agent(question, RECORDS, emit, usage=usage)
        except rag.KeyProblem as e:
            emit({"type": "error", "message": str(e)})
        except (BrokenPipeError, ConnectionResetError):
            pass                                      # 화면을 닫아 연결이 끊김(그때까지 쓴 비용은 아래에서 센다)
        except Exception as e:                        # noqa: BLE001 — 화면에 알리고 서버는 계속
            traceback.print_exc()
            try:
                emit({"type": "error", "message": f"처리 중 오류가 났습니다: {type(e).__name__}"})
            except OSError:
                pass
        finally:
            spent = rag.cost(usage)
            with LOCK:
                STATE["active"] -= 1
                STATE["last_seen"] = time.time()
                if CONFIG["server"]:
                    RESERVED["cost"] = max(0.0, RESERVED["cost"] - CONFIG["reserve"])
                    roll_day()
                    USAGE["cost"] = round(USAGE["cost"] + spent, 4)
                    save_usage()
                    print(f"{datetime.now(KST):%m-%d %H:%M:%S} {mode} 호출 {usage['calls']} "
                          f"{time.time() - t0:.1f}초 ${spent:.3f} | 오늘 {USAGE['questions']}문항 ${USAGE['cost']:.2f}",
                          flush=True)

    def login(self):
        if not CONFIG["server"]:
            return self.send_json({"ok": True})
        ip, now = self.client_ip(), time.time()
        with LOCK:
            prune(now)
            fails = LOGIN_FAILS.get(ip, [])
            if len(fails) >= 10:
                return self.send_json({"error": "비밀번호를 여러 번 틀렸습니다. 15분 뒤에 다시 해 주세요."}, 429)
            fails.append(now)                         # 비밀번호를 보기 전에 먼저 센다(동시에 여러 번 넣어도 10번을 못 넘게)
            LOGIN_FAILS[ip] = fails
        req = self.read_json() or {}
        given = req.get("password") if isinstance(req.get("password"), str) else ""
        if not hmac.compare_digest(given.encode(), CONFIG["password"].encode()):
            time.sleep(0.5)                           # 빠르게 여러 번 넣어 보는 것을 늦춘다
            return self.send_json({"error": "비밀번호가 맞지 않습니다."}, 401)
        sid = secrets.token_urlsafe(32)
        with LOCK:
            SESSIONS[sid] = now + SESSION_DAYS * 86400
            LOGIN_FAILS.pop(ip, None)
        cookie = (f"{COOKIE}={sid}; Path=/; Max-Age={SESSION_DAYS * 86400}; HttpOnly; SameSite=Strict; Secure")
        return self.send_json({"ok": True}, cookie=cookie)

    def logout(self):
        sid = self.session()
        with LOCK:
            SESSIONS.pop(sid, None)
        return self.send_json({"ok": True}, cookie=f"{COOKIE}=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict; Secure")


def prune(now):
    """LOCK 안에서 부른다. 만료된 로그인과 15분 지난 실패 기록을 지운다(메모리가 계속 늘지 않게)."""
    for k in [k for k, exp in SESSIONS.items() if exp <= now]:
        del SESSIONS[k]
    for ip in list(LOGIN_FAILS):
        LOGIN_FAILS[ip] = [t for t in LOGIN_FAILS[ip] if now - t < 900]
        if not LOGIN_FAILS[ip]:
            del LOGIN_FAILS[ip]


class BoundedServer(ThreadingHTTPServer):
    """연결마다 스레드를 만들되, 동시에 max_threads개까지만. 넘치면 바로 닫는다."""
    daemon_threads = True

    def __init__(self, *args, **kwargs):
        self.slots = threading.BoundedSemaphore(CONFIG["max_threads"])
        super().__init__(*args, **kwargs)

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


def already_running(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/info", timeout=1) as r:
            return json.load(r).get("app") == "koco-rag"
    except (OSError, ValueError):
        return False


def open_window(port):
    url = f"http://127.0.0.1:{port}"
    try:   # 주소창 없는 Chrome '앱 창'
        subprocess.run(["open", "-na", "Google Chrome", "--args", f"--app={url}", "--window-size=1240,860"],
                       check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        subprocess.run(["open", url])               # Chrome이 없으면 기본 브라우저


def watchdog(server):
    while True:
        time.sleep(15)
        with LOCK:                                    # 판단과 '꺼짐 표시'를 같은 잠금 안에서 해서, 그 사이에 들어온 질문이 끊기지 않게
            idle = time.time() - STATE["last_seen"]
            if STATE["active"] == 0 and idle > IDLE_SECONDS:
                STATE["closing"] = True
        if STATE["closing"]:
            print(f"{IDLE_SECONDS}초 동안 화면 신호가 없어 서버를 끕니다.", flush=True)
            server.shutdown()
            return


def load_server_config():
    """서버 모드 설정을 환경변수에서 읽는다. 빠진 게 있으면 켜지 않는다."""
    env = os.environ
    CONFIG["server"] = True
    CONFIG["public_host"] = env.get("KOCO_PUBLIC_HOST", "").strip() or None
    CONFIG["password"] = env.get("KOCO_TEAM_PASSWORD", "")
    CONFIG["port"] = int(env.get("KOCO_PORT", CONFIG["port"]))
    CONFIG["daily_questions"] = int(env.get("KOCO_DAILY_QUESTIONS", CONFIG["daily_questions"]))
    CONFIG["daily_cost"] = float(env.get("KOCO_DAILY_COST_USD", CONFIG["daily_cost"]))
    CONFIG["session_questions"] = int(env.get("KOCO_SESSION_DAILY_QUESTIONS", CONFIG["session_questions"]))
    problems = []
    for k in ("daily_questions", "daily_cost", "session_questions"):
        v = CONFIG[k]
        if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
            problems.append(f"{k} 값은 0보다 큰 숫자여야 합니다({v})")
    if not re.fullmatch(r"[a-z0-9.-]+", CONFIG["public_host"] or ""):
        problems.append("KOCO_PUBLIC_HOST는 소문자·숫자·점·하이픈만 됩니다")
    if not CONFIG["public_host"]:
        problems.append("KOCO_PUBLIC_HOST(접속 주소)가 없습니다")
    if len(CONFIG["password"]) < 8:
        problems.append("KOCO_TEAM_PASSWORD(팀 비밀번호)가 없거나 8자보다 짧습니다")
    if not env.get("ANTHROPIC_API_KEY"):
        problems.append("ANTHROPIC_API_KEY가 없습니다")
    if problems:
        sys.exit("서버 모드를 켤 수 없습니다: " + " / ".join(problems))
    load_usage()


def main():
    global RECORDS
    server_mode = "--server" in sys.argv
    want_open = "--open" in sys.argv and not server_mode
    if server_mode:
        load_server_config()
    port = CONFIG["port"]
    if already_running(port):
        if want_open:
            open_window(port)
        print(f"이미 켜져 있습니다: http://127.0.0.1:{port}")
        return
    RECORDS = agent.Records()
    server = BoundedServer(("127.0.0.1", port), Handler)   # 어느 모드든 바깥에 직접 열지 않는다
    if server_mode:
        print(f"서버 모드 켜짐: https://{CONFIG['public_host']} → 127.0.0.1:{port}  (절 {len(RECORDS.chunks)}개, "
              f"하루 {CONFIG['daily_questions']}문항·${CONFIG['daily_cost']}, 브라우저당 {CONFIG['session_questions']}문항)",
              flush=True)
    else:
        threading.Thread(target=watchdog, args=(server,), daemon=True).start()
        print(f"켜짐: http://127.0.0.1:{port}  (절 {len(RECORDS.chunks)}개, 화면을 닫으면 {IDLE_SECONDS // 60}분 뒤 꺼짐)",
              flush=True)
    if want_open:
        threading.Timer(0.3, open_window, args=(port,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()


if __name__ == "__main__":
    main()
