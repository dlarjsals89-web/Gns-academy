#!/usr/bin/env python3
"""GNS 진도표 앱 — 페이지에 심는 다리(assets/inject.js) · 학생 성적표(my-report.html) 검증.

실제 world.html 을 headless Chromium 으로 열고(앱 WebView 와 같은 User-Agent: GNSStudent/1.1.0),
앱이 넘겨준 '내 데이터만' 들어 있는 gns_student_pull 응답이 페이지 저장소에 어떻게 들어가는지 확인한다.
  · 내 학생 1명 + 내 기록만 남고, 다른 학생은 지워지는지
  · 이전 버전에서 남은 다른 학생·기록이 정리되는지, 내 진도 깃발은 합집합으로 남는지
  · gns-nav(공통 이동 메뉴)와 관리자 화면 단추가 숨는지
  · 학생 폰이 학원 서버에 **쓰지 않는지** (POST 0건)
  · my-report.html 이 내 데이터로 진도 요약·단원별 단계·최근 시험·점수 추이를 그리는지
  · privacy.html 이 열리는지
  · (회귀) 일반 브라우저에서는 gns-nav 가 그대로 뜨는지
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
UA_APP = ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) "
          "Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 GNSStudent/1.1.0")

# gns_student_pull(p_token) 응답 — 서버가 내 학생 1명 + 내 기록만 돌려준 것
PULL = {
    "ok": True,
    "student": {
        "id": "s2", "name": "홍길동", "grade": "m2",
        "conquest": {"m1-lineq": {"concept": True, "calc": True}},
        "statuses": {},
        "avatar": {"hair": "short", "color": "#34518F", "acc": "none"},
    },
    "records": [
        {"id": "ex-1", "unit": "m1-lineq", "stage": "calc", "score": 92, "pass": True,
         "at": 1765000000000, "studentId": "s2", "name": "홍길동", "demo": False},
        # 서버가 실수로 섞어 보내도 앱/스크립트가 걸러야 하는 것들
        {"id": "ex-other", "unit": "m1-lineq", "stage": "calc", "score": 70, "pass": False,
         "at": 1765000000001, "studentId": "s1", "name": "임건민", "demo": False},
        {"id": "ex-demo", "unit": "m1-lineq", "stage": "calc", "score": 100, "pass": True,
         "at": 1765000000002, "studentId": "s2", "name": "홍길동", "demo": True},
    ],
    "updated_at": "2026-12-16T00:00:00.000Z",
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
        self.wfile.write(json.dumps(PULL, ensure_ascii=False).encode())

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        writes.append((self.path, self.rfile.read(n).decode()[:100]))
        self.send_response(201); self._cors(); self.end_headers(); self.wfile.write(b"{}")

    def do_PATCH(self):
        return self.do_POST()


def serve_site():
    os.chdir(REPO)
    ThreadingHTTPServer(("127.0.0.1", PORT_SITE), SimpleHTTPRequestHandler).serve_forever()


PRELUDE = open(os.path.join(APP_DIR, "app/src/main/assets/inject.js"), encoding="utf-8").read()

INIT = """
window.__notified = [];
window.__openedSettings = 0;
window.__synced = 0;
window.__cfg = {sid:'s2', name:'홍길동', grade:'m2', notify:true, app:true, version:'1.1.0'};
window.__cloud = %s;   // gns_student_pull 응답 JSON 문자열 그대로
window.GnsNative = {
  getConfig: function(){ return JSON.stringify(window.__cfg || {}); },
  getCloud: function(){ return window.__cloud || ''; },
  notifyPass: function(t,b){ window.__notified.push([t,b]); },
  openSettings: function(){ window.__openedSettings++; },
  requestSync: function(){ window.__synced++; },
  toast: function(m){}
};
""" % json.dumps(json.dumps(PULL, ensure_ascii=False))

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

        # ── 앱 WebView 와 같은 User-Agent ─────────────────────────────
        ctx = b.new_context(viewport={"width": 420, "height": 900}, user_agent=UA_APP)
        page = ctx.new_page()
        page.add_init_script(INIT)
        page.on("pageerror", lambda e: print("   page error:", str(e)[:160]))

        page.goto(f"http://127.0.0.1:{PORT_SITE}/world.html", wait_until="load", timeout=60000)
        page.evaluate("() => localStorage.clear()")

        # ── 1) 새 폰 : 저장소가 비어 있다
        r1 = page.evaluate(PRELUDE)
        st = ls(page, "gns-students-v1") or {}
        stu_list = st.get("students", [])
        ids = [s.get("id") for s in stu_list]
        ex = ls(page, "gns-exams-v1") or {}
        exids = [x.get("id") for x in ex.get("records", [])]
        print("1) 첫 주입:", r1)
        check("새 폰 첫 주입은 reload 를 요청", r1 == "reload", r1)
        check("내 학생 1명만 들어왔다 (다른 학생 없음)", ids == ["s2"], ids)
        check("'내 학생'(s2)이 선택됐다", st.get("selected") == "s2", st.get("selected"))
        check("내 시험 기록만 들어왔다 (다른 학생·데모 제외)", exids == ["ex-1"], exids)
        check("활성 학생 키 = s2", (page.evaluate("() => localStorage.getItem('gns-active-student-v1')") or "") == "s2")
        dump = page.evaluate("() => JSON.stringify(localStorage)")
        check("저장소에 다른 학생 이름(임건민)이 없다", "임건민" not in dump)
        check("저장소에 PIN 해시(pin)가 없다", '"pin"' not in dump)
        cq = (stu_list[0].get("conquest") or {}).get("m1-lineq", {}) if stu_list else {}
        check("내 진도 깃발(concept·calc)이 들어왔다", cq.get("concept") is True and cq.get("calc") is True, cq)
        check("gns-nav 공통 메뉴가 없다 (앱 UA)", page.evaluate("() => !document.getElementById('gnsTop')"))
        check("gns-nav 클래스도 없다", page.evaluate("() => !document.documentElement.classList.contains('gns-nav')"))
        check("관리자 화면 단추(시험장)가 숨는다",
              page.evaluate("() => { var el=document.querySelector('.pill.exam'); return !el || getComputedStyle(el).display === 'none'; }"))

        # ── 2) 새로고침 뒤 : 더할 것이 없다 (무한 새로고침 없음)
        page.reload(wait_until="load", timeout=60000)
        page.wait_for_timeout(2000)
        r2 = page.evaluate(PRELUDE)
        print("2) 두 번째 주입:", r2)
        check("이제는 아무것도 바꾸지 않는다", r2 == "ok", r2)

        # ── 3) 이전 버전에서 남은 다른 학생·기록 정리 + 내 진도는 합집합
        page.evaluate("""() => {
            localStorage.setItem('gns-students-v1', JSON.stringify({
              selected: 's1',
              students: [
                { id:'s1', name:'임건민', grade:'m1', pin:{salt:'aa', hash:'bb'}, conquest:{'m1-lineq':{concept:true}} },
                { id:'s2', name:'홍길동', grade:'m2', conquest:{'m1-lineq':{concept:true, app:true}} }
              ]
            }));
            localStorage.setItem('gns-exams-v1', JSON.stringify({ version:1, records:[
              { id:'old-other', unit:'m1-lineq', stage:'calc', score:70, pass:false, at:1764000000000, studentId:'s1', name:'임건민' },
              { id:'old-mine',  unit:'m1-lineq', stage:'concept', score:88, pass:true, at:1764000000001, studentId:'s2', name:'홍길동' }
            ]}));
        }""")
        r3 = page.evaluate(PRELUDE)
        st = ls(page, "gns-students-v1") or {}
        ids3 = [s.get("id") for s in st.get("students", [])]
        s2 = st["students"][0] if st.get("students") else {}
        cq3 = (s2.get("conquest") or {}).get("m1-lineq", {})
        ex3 = [x.get("id") for x in (ls(page, "gns-exams-v1") or {}).get("records", [])]
        print("3) 이전 데이터 정리:", r3)
        check("남아 있던 다른 학생(s1)이 지워졌다", ids3 == ["s2"], ids3)
        check("선택도 내 학생(s2)으로 맞춰졌다", st.get("selected") == "s2", st.get("selected"))
        check("폰에 있던 내 진도(app)가 살아 있다", cq3.get("app") is True, cq3)
        check("서버 진도(calc)가 더해졌다", cq3.get("calc") is True, cq3)
        check("시험 기록도 내 것만 남았다", ex3 == ["ex-1"], ex3)

        # ── 4) 페이지 → 앱 다리
        page.evaluate("() => window.GnsApp.notifyPass('🎉 통과닷!', '「일차방정식」 계산력 합격! · 92점')")
        ntf = page.evaluate("() => window.__notified")
        check("notifyPass 가 앱으로 전달된다", bool(ntf) and ntf[0][0] == "🎉 통과닷!", ntf)
        page.evaluate("() => window.GnsApp.syncNow()")
        check("syncNow 도 연결됨", page.evaluate("() => window.__synced") == 1)
        page.evaluate("() => window.GnsApp.openSettings()")
        check("openSettings 도 연결됨", page.evaluate("() => window.__openedSettings") == 1)
        cfg = page.evaluate("() => JSON.parse(window.GnsNative.getConfig())")
        check("getConfig 에 sid·이름이 있다", cfg.get("sid") == "s2" and cfg.get("name") == "홍길동", cfg)

        check("학원 서버에 POST 0건 (읽기 전용)", len(writes) == 0, writes[:3])

        # ── 5) 학생 성적표 (my-report.html) — 내 데이터만으로 그려지는지
        api_reqs = []
        page.on("request", lambda r: api_reqs.append(r.url))
        page.goto(f"http://127.0.0.1:{PORT_SITE}/my-report.html", wait_until="load", timeout=60000)
        page.wait_for_timeout(600)
        who = page.evaluate("() => document.getElementById('who').textContent")
        rec = page.evaluate("() => document.getElementById('recBox').textContent")
        units = page.evaluate("() => document.getElementById('unitsBox').textContent")
        done = page.evaluate("() => document.getElementById('cDone').textContent")
        pass_n = page.evaluate("() => document.getElementById('cPass').textContent")
        has_svg = page.evaluate("() => !!document.querySelector('#chartBox svg')")
        print("5) my-report:", who, "|", done, "|", pass_n)
        check("성적표에 내 이름이 나온다", "홍길동" in who, who)
        check("최근 시험 기록에 내 시험이 나온다", "일차방정식" in rec and "92" in rec and "합격" in rec, rec[:80])
        check("단원별 진도에 단원 이름·단계 배지가 나온다", "일차방정식" in units and "계산력" in units and "응용" in units, units[:80])
        check("완공 단원 1개 (개념·계산·응용 모두 통과)", "1" in done, done)
        check("통과한 단계 3개 (개념·계산력·응용)", pass_n.strip().startswith("3"), pass_n)
        check("점수 추이 그래프가 그려진다", has_svg)
        check("성적표가 서버 API를 부르지 않는다", len(writes) == 0 and not any("/rest/" in u or "supabase" in u for u in api_reqs), api_reqs[:3])
        check("성적표에 다른 학생 기록이 없다", "임건민" not in page.evaluate("() => document.body.innerText"))

        page.screenshot(path=os.path.join(WORK, "app-my-report-check.png"), full_page=True)

        # ── 6) 개인정보처리방침
        page.goto(f"http://127.0.0.1:{PORT_SITE}/privacy.html", wait_until="load", timeout=60000)
        pr = page.evaluate("() => document.body.innerText")
        check("개인정보처리방침에 학원명이 있다", "지엔에스영어수학학원" in pr)
        check("수집 항목·문의처가 있다", "수집하는 개인정보 항목" in pr and "문의" in pr and "053-986-9393" in pr)

        # ── 7) 회귀 : 일반 브라우저(앱 UA 아님)에서는 gns-nav 가 그대로 보인다
        ctx2 = b.new_context(viewport={"width": 1200, "height": 900})
        page2 = ctx2.new_page()
        page2.goto(f"http://127.0.0.1:{PORT_SITE}/world.html", wait_until="load", timeout=60000)
        page2.wait_for_timeout(1500)
        check("일반 브라우저에서는 gns-nav 가 그대로 뜬다", page2.evaluate("() => !!document.getElementById('gnsTop')"))

        b.close()

    print()
    print("실패:", fails if fails else "없음")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
