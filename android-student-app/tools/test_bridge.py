#!/usr/bin/env python3
"""GNS 진도표 앱 — 페이지에 심는 다리(assets/inject.js) · 학생 화면 검증 (v1.2.1).

실제 페이지를 headless Chromium 으로 열고(앱 WebView 와 같은 User-Agent: GNSStudent/1.2.1),
앱이 넘겨준 '내 데이터만' 들어 있는 gns_student_pull 응답이 페이지 저장소에 어떻게 들어가는지 확인한다.
  · 내 학생 1명 + 내 기록만 남고, 다른 학생은 지워지는지
  · 이전 버전에서 남은 다른 학생·기록이 정리되는지, 내 진도 깃발은 합집합으로 남는지
  · gns-nav(공통 이동 메뉴)와 관리자 화면 단추가 숨는지 (world · 3D · 코인 상점 · 캐릭터 상점)
  · 학생 폰이 학원 서버에 **쓰지 않는지** (POST 0건)
  · my-report.html 이 내 데이터로 진도 요약·단원별 단계·최근 시험·점수 추이를 그리는지
  · 3D(math-3d.html)가 잠금 없이 열리고, 원장용 도구(체험 층·초기화·서버 설정·학생 관리)는 숨는지
  · 코인 상점(coin-shop.html) → 캐릭터 상점(shop-proto.html) 구매·레벨업·★승급·대표 캐릭터 →
    3D 학생 캐릭터(옷장 꾸미기 + 대표 캐릭터 휘장)에 반영되는지
  · 화면 사이 이동이 앱 탭(GnsApp.openTab)으로 넘어가는지
  · privacy.html 이 열리는지
  · (v1.2.1) 원장 이름 로그인(sid='principal') — 개인정보 없는 원장 체험용 학생 객체 + 체험 코인 지갑으로
    진도표·성적표·3D 하늘섬·코인 상점·캐릭터 상점이 오류 없이 열리는지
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
          "Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36 GNSStudent/1.2.1")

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

# 원장 이름 로그인 (v1.2.1) — 서버 gns_student_pull 응답: 개인정보 없는 원장 체험용 학생 + 빈 기록
PRINCIPAL_PULL = {
    "ok": True,
    "principal": True,
    "student": {
        "id": "principal", "name": "임건민 (원장)", "grade": "전체",
        "statuses": {}, "conquest": {},
        "avatar": {"hair": "short", "color": "#34518F", "acc": "none"},
    },
    "records": [],
    "updated_at": "2026-12-17T00:00:00.000Z",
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
window.__tabs = [];
window.__toasts = [];
window.__cfg = {sid:'s2', name:'홍길동', grade:'m2', notify:true, app:true, version:'1.2.1'};
window.__cloud = %s;   // gns_student_pull 응답 JSON 문자열 그대로
window.GnsNative = {
  getConfig: function(){ return JSON.stringify(window.__cfg || {}); },
  getCloud: function(){ return window.__cloud || ''; },
  notifyPass: function(t,b){ window.__notified.push([t,b]); },
  openSettings: function(){ window.__openedSettings++; },
  requestSync: function(){ window.__synced++; },
  openTab: function(n){ window.__tabs.push(n); },
  toast: function(m){ window.__toasts.push(m); }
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

        # ── 6) 3D 진도표 (math-3d.html) — 잠금 없이 열리고, 원장용 도구는 숨는다
        page.goto(f"http://127.0.0.1:{PORT_SITE}/math-3d.html", wait_until="load", timeout=90000)
        page.evaluate("() => localStorage.clear()")
        page.evaluate(PRELUDE)
        page.wait_for_timeout(2000)
        # 진행 중 단원을 하나 만들어 3D 거주 학생이 서게 한다
        units3d = page.evaluate("() => { try { return (window.__HSL.floors('m2')||[]).slice(0,2).map(x=>x.id); } catch(e){ return []; } }")
        page.evaluate("""(ids) => {
            var d = JSON.parse(localStorage.getItem('gns-students-v1'));
            var st = d.students[0], s = {};
            ids.forEach(function(id, i){ s[id] = i ? 'done' : 'active'; });
            st.statuses = s;
            st.avatar = { hair:'short', color:'#E25B4B', acc:'none', cos:['crown','wings','aura','math_wand'] };
            localStorage.setItem('gns-students-v1', JSON.stringify(d));
        }""", units3d)
        page.evaluate(PRELUDE)
        page.reload(wait_until="load", timeout=90000)
        page.wait_for_timeout(2500)
        page.evaluate(PRELUDE)
        page.wait_for_timeout(2500)
        print("6) 3D:", units3d)
        check("3D — math-3d.html 이 앱에서 열린다", page.evaluate("() => !!window.__HSL"))
        check("3D — 내 학생(홍길동)이 선택돼 있다", page.evaluate("() => window.__HSL.currentStudent() === 's2'"))
        check("3D — 폰에는 내 학생 1명뿐이다", page.evaluate("() => window.__HSL.students.length === 1"))
        check("3D — 원장용 도구(체험 층·초기화·예시 진도)가 숨는다",
              page.evaluate("() => ['buildbar','bb-reset','progress-flag'].every(id => { var el = document.getElementById(id); return !el || getComputedStyle(el).display === 'none'; })"))
        check("3D — 서버 설정·학생 관리·백업 단추가 숨는다",
              page.evaluate("() => ['cloud-chip','student-menu','student-menu-add','stu-export','stu-import'].every(id => { var el = document.getElementById(id); return !el || getComputedStyle(el).display === 'none'; })"))
        check("3D — 진도 상태 바꾸기(.status-block)가 숨는다",
              page.evaluate("() => Array.from(document.querySelectorAll('.status-block')).every(el => getComputedStyle(el).display === 'none')"))
        check("3D — 거주 학생이 생겼다",
              page.evaluate("() => window.__HSL.residents().some(r => r.n > 0)"))
        deco = page.evaluate("() => window.__HSL.avatarDeco()")
        print("   옷장 꾸미기:", deco.get("slots"), "| 붙은 장식:", deco.get("kinds"))
        check("3D — 옷장 4부위(머리·날개·무기·오라)가 3D 학생에게 붙는다",
              all((deco.get("kinds") or {}).get(k, 0) > 0 for k in ["head", "back", "hand", "aura"]), deco.get("kinds"))
        check("3D — 3D 화면이 아직 서버로 쓰지 않는다", len(writes) == 0, writes[:2])

        # ── 7) 코인 상점(coin-shop.html) — 교환·옷장 + 캐릭터 상점 진입
        page.goto(f"http://127.0.0.1:{PORT_SITE}/coin-shop.html", wait_until="load", timeout=60000)
        page.wait_for_timeout(600)
        page.evaluate(PRELUDE)
        page.wait_for_timeout(600)
        # 지갑에 코인을 심어 둔다 (실제로는 진도표·시험장에서 공부해 모은 코인)
        page.evaluate("""() => {
            localStorage.setItem('gns_shared_by_student_v1', JSON.stringify({ v:1, byStudent: {
                s2: { v:2, coins: 5000, xp:0, owned:{}, cosmetics:{ owned:{} }, updated: 1 }
            }}));
            localStorage.setItem('gns-active-student-v1', 's2');
        }""")
        page.reload(wait_until="load", timeout=60000)
        page.wait_for_timeout(1200)
        print("7) 코인 상점:", page.title())
        check("상점 — 캐릭터 구매·강화 카드가 있다", page.locator("#charCard").count() == 1)
        check("상점 — 카드가 캐릭터 상점(shop-proto.html)을 가리킨다",
              (page.locator("#charCard").get_attribute("href") or "").endswith("shop-proto.html"))
        check("상점 — 원장님 '상점 관리'는 숨는다",
              page.evaluate("() => getComputedStyle(document.getElementById('adminBtn')).display === 'none'"))
        check("상점 — 시험장 링크는 보이지 않는다(이동 줄을 통째로 감춘다)",
              not page.locator('nav.nav a[href="exam-zone.html"]').is_visible()
              and not page.locator('nav.nav').is_visible())
        check("상점 — 코인 5,000 이 보인다", "5,000" in page.locator("#heroCoin").inner_text())
        check("상점 — 교환할 간식·선물 상품이 그려진다",
              page.evaluate("() => document.querySelectorAll('#itemGrid [data-buy]').length >= 8"))
        check("상점 — 내 캐릭터 옷장이 그려진다",
              page.evaluate("() => document.querySelectorAll('#cosGrid [data-cos]').length > 0"))

        # ── 8) 캐릭터 상점(shop-proto.html) — 구매 · 레벨업 · ★승급 · 대표 캐릭터
        page.locator("#charCard").click()
        page.wait_for_url("**/shop-proto.html", timeout=20000)
        page.wait_for_timeout(1500)
        print("8) 캐릭터 상점:", page.title())
        check("캐릭터 상점 — 카드 108명", page.locator(".card").count() == 108, page.locator(".card").count())
        check("캐릭터 상점 — 게임 전환 줄(배틀·디펜스·펫)이 숨는다",
              page.evaluate("() => getComputedStyle(document.getElementById('gnsNav')).display === 'none'"))
        check("캐릭터 상점 — 코인 상점으로 돌아가는 길이 있다",
              page.evaluate("() => !!document.querySelector('a.back-shop[href=\"coin-shop.html\"]')"))
        hid = page.evaluate("() => { var S=window.GNS_SHARED, L=window.GNS_HEROES_108; var c=S.state().coins;"
                            " var h=L.filter(x => !S.own(x.id) && x.price > 0 && x.price <= c - 500).sort((a,b)=>a.price-b.price)[0]; return h ? h.id : null; }")
        page.locator(f'.card[data-id="{hid}"]').first.scroll_into_view_if_needed()
        page.locator(f'.card[data-id="{hid}"]').first.click()
        page.wait_for_timeout(400)
        page.locator('#mContent [data-act="buy"]').click()   # 1번째 = 확인
        page.wait_for_timeout(200)
        page.locator('#mContent [data-act="buy"]').click()   # 2번째 = 확정
        page.wait_for_timeout(500)
        own = page.evaluate("(id) => { var b = JSON.parse(localStorage.getItem('gns_shared_by_student_v1')||'{}'); return (b.byStudent.s2.owned||{})[id]||null; }", hid)
        check("구매 — 미보유 위인이 Lv.1 ★1 로 들어왔다", bool(own) and own.get("lv") == 1 and own.get("star") == 1, own)
        page.locator('#mContent [data-act="level"]').click()
        page.wait_for_timeout(400)
        lv = page.evaluate("(id) => JSON.parse(localStorage.getItem('gns_shared_by_student_v1')).byStudent.s2.owned[id].lv", hid)
        check("레벨업 — Lv.2", lv == 2, lv)
        page.locator('#mContent [data-act="star"]').click()
        page.wait_for_timeout(200)
        page.locator('#mContent [data-act="star"]').click()
        page.wait_for_timeout(400)
        star = page.evaluate("(id) => JSON.parse(localStorage.getItem('gns_shared_by_student_v1')).byStudent.s2.owned[id].star", hid)
        check("★승급 — ★2", star == 2, star)
        # 사면 바로 대표 캐릭터로 장착된다 (2026-12-17 변경) — 따로 [대표로 장착] 을 누르지 않는다
        page.wait_for_timeout(200)
        rep = page.evaluate("() => (JSON.parse(localStorage.getItem('gns_shared_by_student_v1')).byStudent.s2.rep)||null")
        mirror = page.evaluate("() => (JSON.parse(localStorage.getItem('gns_shared_v1')||'null')||{}).rep||null")
        check("대표 캐릭터 — 구매 즉시 지갑에 적혔다", bool(rep) and rep.get("id") == hid, rep)
        check("대표 캐릭터 — gns_shared_v1 거울에도 비친다", bool(mirror) and mirror.get("id") == hid, mirror)
        page.locator("#mClose").click()
        page.wait_for_timeout(300)
        check("대표 캐릭터 — 머리줄에 보인다", bool(rep) and (rep.get("name") or "") in page.locator("#repBar").inner_text())
        check("대표 캐릭터 — 카드에 🎖 배지", page.locator(f'.card[data-id="{hid}"] .repb').count() == 1)

        # 해제 → 다시 장착 (학생이 마음을 바꿀 수 있다)
        page.locator("#repBar [data-rep-off]").click()
        page.wait_for_timeout(400)
        check("대표 캐릭터 — 해제하면 지갑에서 빠지고 머리줄도 사라진다",
              page.evaluate("() => (JSON.parse(localStorage.getItem('gns_shared_by_student_v1')).byStudent.s2.rep)||null") is None
              and not page.locator("#repBar").is_visible())
        page.locator(f'.card[data-id="{hid}"]').first.scroll_into_view_if_needed()
        page.locator(f'.card[data-id="{hid}"]').first.click()
        page.wait_for_timeout(400)
        page.locator('#mContent [data-act="rep"]').click()
        page.wait_for_timeout(400)
        page.locator("#mClose").click()
        page.wait_for_timeout(300)
        check("대표 캐릭터 — 다시 장착된다",
              page.evaluate("() => ((JSON.parse(localStorage.getItem('gns_shared_by_student_v1')).byStudent.s2.rep)||{}).id") == hid)
        check("캐릭터 상점 — 서버로 쓰지 않는다", len(writes) == 0, writes[:2])

        # ── 9) 3D 다시 — 대표 캐릭터 휘장이 학생에게 붙는다
        page.goto(f"http://127.0.0.1:{PORT_SITE}/math-3d.html", wait_until="load", timeout=90000)
        page.wait_for_timeout(3000)
        page.evaluate(PRELUDE)
        page.wait_for_timeout(2000)
        deco2 = page.evaluate("() => window.__HSL.avatarDeco()")
        print("9) 3D 대표 캐릭터:", (deco2.get("rep") or {}).get("id"), "|", deco2.get("kinds"))
        check("3D — 대표 캐릭터를 읽었다", bool(deco2.get("rep")) and deco2["rep"].get("id") == hid, deco2.get("rep"))
        check("3D — 휘장(발밑 고리 + 머리 위 빛)이 붙는다",
              (deco2.get("kinds") or {}).get("rep", 0) > 0 and (deco2.get("kinds") or {}).get("rep-badge", 0) > 0, deco2.get("kinds"))
        page.screenshot(path=os.path.join(WORK, "app-3d-deco-check.png"))

        # ── 10) 화면 사이 이동은 앱 탭으로 넘긴다 (GnsApp.openTab)
        page.evaluate("() => { window.__tabs.length = 0; }")
        page.evaluate("""() => {
            var a = document.createElement('a');
            a.href = 'coin-shop.html'; a.id = 'tabProbe'; a.textContent = '상점';
            document.body.appendChild(a); a.click(); a.remove();
        }""")
        page.wait_for_timeout(300)
        check("이동 — 상점 링크가 앱 탭 'shop' 으로 넘어간다", page.evaluate("() => window.__tabs").count("shop") == 1,
              page.evaluate("() => window.__tabs"))
        page.evaluate("""() => {
            var a = document.createElement('a');
            a.href = 'exam-zone.html'; a.id = 'tabProbe2'; a.textContent = '시험장';
            document.body.appendChild(a); a.click(); a.remove();
        }""")
        page.wait_for_timeout(300)
        check("이동 — 관리자 화면 링크는 막고 알린다",
              page.evaluate("() => window.__tabs.indexOf('exam') < 0") and page.evaluate("() => window.__toasts.length") > 0,
              page.evaluate("() => window.__toasts")[-1:] )

        # ── 11) 개인정보처리방침
        page.goto(f"http://127.0.0.1:{PORT_SITE}/privacy.html", wait_until="load", timeout=60000)
        pr = page.evaluate("() => document.body.innerText")
        check("개인정보처리방침에 학원명이 있다", "지엔에스영어수학학원" in pr)
        check("수집 항목·문의처가 있다", "수집하는 개인정보 항목" in pr and "문의" in pr and "053-986-9393" in pr)

        # ── 11-B) 원장 이름 로그인 (v1.2.1 · sid = 'principal') — 개인정보 없이 4탭이 모두 열린다
        page.add_init_script(
            "window.__cfg = {sid:'principal', name:'임건민 (원장)', grade:'전체', notify:true, app:true, version:'1.2.1'};"
            "window.__cloud = " + json.dumps(json.dumps(PRINCIPAL_PULL, ensure_ascii=False)) + ";"
        )
        perr = []
        page.on("pageerror", lambda e: perr.append(str(e)[:160]))
        page.goto(f"http://127.0.0.1:{PORT_SITE}/world.html", wait_until="load", timeout=60000)
        page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
        rp1 = page.evaluate(PRELUDE)
        stp = ls(page, "gns-students-v1") or {}
        lp = stp.get("students", [])
        print("11-B) 원장 로그인 첫 주입:", rp1)
        check("원장 — 첫 주입은 reload 를 요청", rp1 == "reload", rp1)
        check("원장 — 학생은 원장 1명뿐(id=principal, grade=전체)",
              len(lp) == 1 and lp[0].get("id") == "principal" and lp[0].get("grade") == "전체"
              and lp[0].get("name") == "임건민 (원장)",
              [(s.get("id"), s.get("name"), s.get("grade")) for s in lp])
        check("원장 — 선택도 principal", stp.get("selected") == "principal", stp.get("selected"))
        exp = ls(page, "gns-exams-v1") or {}
        check("원장 — 시험 기록은 비어 있다", exp.get("records", []) == [], exp.get("records"))
        wbox = ls(page, "gns_shared_by_student_v1") or {}
        wpr = (wbox.get("byStudent") or {}).get("principal") or {}
        check("원장 — 체험 지갑에 코인 100,000 이 채워진다", wpr.get("coins") == 100000, wpr.get("coins"))
        wmir = ls(page, "gns_shared_v1") or {}
        check("원장 — 지갑 거울(gns_shared_v1)도 principal", wmir.get("mirrorOf") == "principal", wmir.get("mirrorOf"))

        page.reload(wait_until="load", timeout=60000)
        page.wait_for_timeout(1800)
        rp2 = page.evaluate(PRELUDE)
        check("원장 — 두 번째 주입은 아무것도 바꾸지 않는다", rp2 == "ok", rp2)
        wtext = page.evaluate("() => document.body.innerText")
        check("원장 — 진도표(world.html)가 열리고 이름이 보인다",
              "임건민 (원장)" in wtext and len(wtext) > 200, wtext[:60])
        check("원장 — 진도표 시험장 단추가 숨는다",
              page.evaluate("() => { var el=document.querySelector('.pill.exam'); return !el || getComputedStyle(el).display === 'none'; }"))

        # 성적표
        page.goto(f"http://127.0.0.1:{PORT_SITE}/my-report.html", wait_until="load", timeout=60000)
        page.wait_for_timeout(800)
        page.evaluate(PRELUDE)
        whop = page.evaluate("() => document.getElementById('who').textContent")
        recp = page.evaluate("() => document.getElementById('recBox').textContent")
        donep = page.evaluate("() => document.getElementById('cDone').textContent")
        print("   성적표:", whop, "|", donep)
        check("원장 — 성적표에 '임건민 (원장) · 전체'가 나온다", "임건민 (원장)" in whop and "전체" in whop, whop)
        check("원장 — 성적표는 기록 없음 안내를 보여 준다", "아직 시험 기록이 없어요" in recp, recp[:60])
        check("원장 — 성적표 완공 0단원", donep.strip().startswith("0"), donep)

        # 3D 하늘섬
        page.goto(f"http://127.0.0.1:{PORT_SITE}/math-3d.html", wait_until="load", timeout=90000)
        page.wait_for_timeout(3000)
        page.evaluate(PRELUDE)
        page.wait_for_timeout(1500)
        check("원장 — 3D 하늘섬이 열린다", page.evaluate("() => !!window.__HSL"))
        check("원장 — 3D 에 원장 학생 1명이 선택돼 있다",
              page.evaluate("() => window.__HSL.currentStudent() === 'principal' && window.__HSL.students.length === 1"),
              page.evaluate("() => [window.__HSL.currentStudent(), window.__HSL.students.length]"))
        check("원장 — 3D 원장 도구(체험 층·초기화·예시 진도)가 숨는다",
              page.evaluate("() => ['buildbar','bb-reset','progress-flag'].every(id => { var el = document.getElementById(id); return !el || getComputedStyle(el).display === 'none'; })"))

        # 코인 상점 · 캐릭터 상점
        page.goto(f"http://127.0.0.1:{PORT_SITE}/coin-shop.html", wait_until="load", timeout=60000)
        page.wait_for_timeout(1000)
        page.evaluate(PRELUDE)
        page.wait_for_timeout(800)
        cp = page.locator("#heroCoin").inner_text()
        print("   코인 상점:", cp, "|", page.title())
        check("원장 — 코인 상점에 체험 코인 100,000 이 보인다", "100,000" in cp, cp)
        check("원장 — 코인 상점 상품·옷장·캐릭터 상점 카드가 그려진다",
              page.locator("#charCard").count() == 1
              and page.evaluate("() => document.querySelectorAll('#itemGrid [data-buy]').length >= 8")
              and page.evaluate("() => document.querySelectorAll('#cosGrid [data-cos]').length > 0"))
        check("원장 — 코인 상점의 원장님 '상점 관리'는 숨는다",
              page.evaluate("() => getComputedStyle(document.getElementById('adminBtn')).display === 'none'"))

        page.locator("#charCard").click()
        page.wait_for_url("**/shop-proto.html", timeout=20000)
        page.wait_for_timeout(1500)
        check("원장 — 캐릭터 상점 카드 108명", page.locator(".card").count() == 108, page.locator(".card").count())
        hidp = page.evaluate("() => { var S=window.GNS_SHARED, L=window.GNS_HEROES_108; var c=S.state().coins;"
                             " var h=L.filter(x => !S.own(x.id) && x.price > 0 && x.price <= c - 500).sort((a,b)=>a.price-b.price)[0]; return h ? h.id : null; }")
        page.locator(f'.card[data-id="{hidp}"]').first.scroll_into_view_if_needed()
        page.locator(f'.card[data-id="{hidp}"]').first.click()
        page.wait_for_timeout(400)
        page.locator('#mContent [data-act="buy"]').click()
        page.wait_for_timeout(200)
        page.locator('#mContent [data-act="buy"]').click()
        page.wait_for_timeout(500)
        ownp = page.evaluate("(id) => { var b = JSON.parse(localStorage.getItem('gns_shared_by_student_v1')||'{}'); var p=b.byStudent.principal||{}; return {own:(p.owned||{})[id]||null, coins:p.coins}; }", hidp)
        check("원장 — 체험 코인으로 캐릭터를 산다",
              bool(ownp.get("own")) and ownp.get("own", {}).get("lv") == 1 and ownp.get("coins", 0) < 100000, ownp)

        check("원장 — 4탭 화면에서 JS 오류가 없다", not perr, perr[:3])
        check("원장 — 학원 서버에 POST 0건 (읽기 전용)", len(writes) == 0, writes[:3])

        # ── 12) 회귀 : 일반 브라우저(앱 UA 아님)에서는 gns-nav 가 그대로 보인다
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
