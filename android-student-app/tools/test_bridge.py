#!/usr/bin/env python3
"""GNS 진도표 앱 — 페이지에 심는 다리(assets/inject.js) 검증.

실제 world.html 을 headless Chromium 으로 열고, 앱이 넘겨준 학원 기록이
페이지 저장소에 '더해지는지(합집합)'를 확인한다.
  · 학생 명부·시험 기록이 들어가는지
  · '내 학생'(sid)이 selected 로 맞춰지는지
  · 학생 폰이 학원 서버에 **쓰지 않는지** (POST 0건)
  · window.GnsApp.notifyPass 가 앱 다리로 전달되는지
"""
import json, os, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer, SimpleHTTPRequestHandler

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(APP_DIR)
WORK = os.path.dirname(REPO)
PORT_SITE = 8898
PORT_API = 8899

ROW = {
    "students": {
        "students": [
            {"id": "s1", "name": "임건민", "grade": "중1",
             "conquest": {"m1-lineq": {"concept": True, "calc": True}}},
            {"id": "s2", "name": "홍길동", "grade": "중2",
             "conquest": {"m1-lineq": {"concept": True}}},
        ],
        "selected": "s1",
    },
    "exams": {
        "version": 1,
        "records": [
            {"id": "ex-1", "unit": "m1-lineq", "stage": "calc", "score": 92, "pass": True,
             "at": 1765000000000, "studentId": "s2", "name": "홍길동", "demo": False},
            {"id": "ex-demo", "unit": "m1-lineq", "stage": "calc", "score": 100, "pass": True,
             "at": 1765000000001, "studentId": "s2", "name": "홍길동", "demo": True},
        ],
    },
    "updated_at": "2026-12-15T00:00:00.000Z",
}

writes = []


class Api(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PATCH,OPTIONS")

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        self.send_response(200); self._cors()
        self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps([ROW]).encode())

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        writes.append(self.rfile.read(n).decode()[:100])
        self.send_response(201); self._cors(); self.end_headers(); self.wfile.write(b"[]")

    def do_PATCH(self):
        return self.do_POST()


def serve_site():
    os.chdir(REPO)
    ThreadingHTTPServer(("127.0.0.1", PORT_SITE), SimpleHTTPRequestHandler).serve_forever()


PRELUDE = open(os.path.join(APP_DIR, "app/src/main/assets/inject.js"), encoding="utf-8").read()

INIT = """
window.__reports = [];
window.__notified = [];
window.__cfg = {url:'http://127.0.0.1:8899', key:'test-key', sid:'s2', name:'홍길동'};
window.__cloud = %s;   // 학원 기록 JSON 문자열 그대로
window.GnsNative = {
  getConfig: function(){ return JSON.stringify(window.__cfg || {}); },
  getCloud: function(){ return window.__cloud || ''; },
  report: function(u,k,s,n){ window.__reports.push([u,k,s,n]); },
  notifyPass: function(t,b){ window.__notified.push([t,b]); },
  openSettings: function(){ window.__opened = true; },
  requestSync: function(){ window.__synced = true; }
};
""" % json.dumps(json.dumps(ROW, ensure_ascii=False))

fails = []


def check(name, cond, extra=""):
    print(("  ✅ " if cond else "  ❌ ") + name + (("  · " + str(extra)) if extra else ""))
    if not cond:
        fails.append(name)


def ls(page, key):
    return page.evaluate("k => { try { return JSON.parse(localStorage.getItem(k)||'null'); } catch(e){ return null; } }", key)


def main():
    threading.Thread(target=serve_site, daemon=True).start()
    api = ThreadingHTTPServer(("127.0.0.1", PORT_API), Api)
    threading.Thread(target=api.serve_forever, daemon=True).start()
    time.sleep(0.4)

    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 420, "height": 900})
        page = ctx.new_page()
        page.add_init_script(INIT)
        page.on("pageerror", lambda e: print("   page error:", str(e)[:160]))

        page.goto(f"http://127.0.0.1:{PORT_SITE}/world.html", wait_until="load", timeout=60000)
        page.evaluate("() => localStorage.clear()")

        # ── 1) 새 폰 : 저장소가 비어 있다
        r1 = page.evaluate(PRELUDE)
        st = ls(page, "gns-students-v1") or {}
        names = [s.get("name") for s in st.get("students", [])]
        ex = ls(page, "gns-exams-v1") or {}
        exids = [x.get("id") for x in ex.get("records", [])]
        print("1) 첫 주입:", r1)
        check("새 폰 첫 주입은 reload 를 요청", r1 == "reload", r1)
        check("학생 명부가 들어왔다", names == ["임건민", "홍길동"], names)
        check("'내 학생'(s2)이 선택됐다", st.get("selected") == "s2", st.get("selected"))
        check("시험 기록이 들어왔다 (데모 제외)", exids == ["ex-1"], exids)
        check("활성 학생 키 = s2", "s2" in (page.evaluate("() => localStorage.getItem('gns-active-student-v1')") or ""))

        # ── 2) 새로고침 뒤 : 더할 것이 없다 (무한 새로고침 없음)
        page.reload(wait_until="load", timeout=60000)
        page.wait_for_timeout(2500)
        r2 = page.evaluate(PRELUDE)
        print("2) 두 번째 주입:", r2)
        check("이제는 아무것도 바꾸지 않는다", r2 == "ok", r2)

        # ── 3) 이미 있는 진도는 지우지 않고, 새 진도만 더한다
        page.evaluate("""() => {
            var d = JSON.parse(localStorage.getItem('gns-students-v1'));
            for (var i=0;i<d.students.length;i++) {
              if (d.students[i].id === 's2') d.students[i].conquest = { 'm1-lineq': { concept: true, app: true } };
            }
            localStorage.setItem('gns-students-v1', JSON.stringify(d));
        }""")
        page.evaluate("""() => {
            window.__cloud = JSON.stringify({
              students: { students: [
                {id:'s1', name:'임건민', grade:'중1'},
                {id:'s2', name:'홍길동', grade:'중2', conquest:{ 'm1-lineq': { concept:true, calc:true } }}
              ], selected:'s1' },
              exams: { version:1, records:[] }
            });
        }""")
        r3 = page.evaluate(PRELUDE)
        st = ls(page, "gns-students-v1") or {}
        s2 = [s for s in st.get("students", []) if s.get("id") == "s2"][0]
        cq = (s2.get("conquest") or {}).get("m1-lineq", {})
        check("폰에 이미 있던 진도(app)가 살아 있다", cq.get("app") is True, cq)
        check("학원 기록의 진도(calc)가 더해졌다", cq.get("calc") is True, cq)

        # ── 4) 페이지 → 앱 다리
        page.evaluate("() => window.GnsApp.notifyPass('🎉 통과닷!', '「일차방정식」 계산력 합격! · 92점')")
        ntf = page.evaluate("() => window.__notified")
        check("notifyPass 가 앱으로 전달된다", bool(ntf) and ntf[0][0] == "🎉 통과닷!", ntf)
        page.evaluate("() => window.GnsApp.syncNow()")
        check("syncNow 도 연결됨", page.evaluate("() => window.__synced") is True)
        rep = page.evaluate("() => window.__reports")
        check("'내 학생'이 앱에 보고된다", bool(rep) and rep[-1][2] == "s2", rep[-1] if rep else None)

        # ── 5) 학생 폰은 학원 서버에 쓰지 않는다
        check("학원 서버에 POST 0건 (읽기 전용)", len(writes) == 0, writes[:3])

        page.screenshot(path=os.path.join(WORK, "app-webview-check.png"))
        b.close()

    print()
    print("실패:", fails if fails else "없음")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
