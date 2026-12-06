#!/usr/bin/env python3
"""📡 화면이 꺼져도 송출 — 앱(GnsNativeWebcam) 백그라운드 중계 연동 검증 (로컬)

  · 저장소를 HTTP 로 띄우고, Supabase REST 대신 가짜 서버(gns_state 표 흉내)를 옆에 띄운다
  · 공기계 송출 페이지(?cam=1)의 다리에 startBackgroundRelay/updateRelayOpts/stopBackgroundRelay 를
    흉내 내어, 페이지가 **언제 무엇을 넘기는지**를 그대로 확인한다.
      1) 📡 송출을 켜면  → startBackgroundRelay(url, key, 자리, 배율, 상하반전, 180°)
      2) 자리·배율·반전만 바뀌면 → updateRelayOpts(...)  (송출을 끊지 않는다)
      3) 송출을 닫으면  → stopBackgroundRelay()
      4) 앱이 아닌 크롬(다리 없음)에서는 아무 일도 하지 않고 콘솔 오류도 없다
  실행: python3 tools/background-relay-check.py
"""
import json, os, socket, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
CHROME = '/workspace/work/chrome/chrome-linux/chromium'

res = []
def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" :: " + str(detail) if detail != '' else ''))


# ---------------------------------------------------------------- 정적 서버
class Static(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        f = os.path.join(ROOT, path.lstrip('/') or 'exam-zone.html')
        if not os.path.abspath(f).startswith(ROOT) or not os.path.isfile(f):
            self.send_response(404); self.end_headers(); return
        ctype = 'text/html; charset=utf-8'
        if f.endswith('.js'): ctype = 'application/javascript; charset=utf-8'
        data = open(f, 'rb').read()
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)


# ------------------------------------------------- Supabase gns_state 흉내
DB, LOCK = {}, threading.Lock()

class FakeSB(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,PATCH,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if not u.path.endswith('/gns_state'):
            self.send_response(404); self._cors(); self.end_headers(); return
        q = urllib.parse.parse_qs(u.query)
        rid = q.get('id', [None])[0]
        rid = rid[3:] if rid and rid.startswith('eq.') else None
        gt = q.get('updated_at', [None])[0]
        gt = gt[3:] if gt and gt.startswith('gt.') else None
        with LOCK:
            rows = [r for r in DB.values() if (rid is None or r['id'] == rid)]
            if gt:
                rows = [r for r in rows if r['updated_at'] > gt]
            body = json.dumps([{'students': r['students'], 'updated_at': r['updated_at']} for r in rows]).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self._cors(); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if not u.path.endswith('/gns_state'):
            self.send_response(404); self._cors(); self.end_headers(); return
        n = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(n).decode('utf-8') if n else '{}'
        try:
            doc = json.loads(raw)
        except Exception:
            doc = {}
        for it in (doc if isinstance(doc, list) else [doc]):
            rid = str(it.get('id') or '')
            if not rid:
                continue
            with LOCK:
                DB[rid] = {'id': rid, 'students': it.get('students') or {},
                           'updated_at': it.get('updated_at') or time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())}
        self.send_response(201); self._cors(); self.end_headers(); self.wfile.write(b'')


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PAGE_PORT, API_PORT = free_port(), free_port()
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', PAGE_PORT), Static).serve_forever, daemon=True).start()
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', API_PORT), FakeSB).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PAGE_PORT
API = 'http://127.0.0.1:%d' % API_PORT
time.sleep(0.4)

# 앱의 다리 흉내 — 웹캠 + 백그라운드 중계 호출 기록
FAKE_BRIDGE = """
(() => {
  const W = 1280, H = 960;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const c = cv.getContext('2d');
  c.fillStyle = '#EFE7D8'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#D22B2B'; c.fillRect(0, 0, W, 14); c.fillRect(0, H - 14, W, 14);
  c.fillStyle = '#222'; c.font = 'bold 40px sans-serif';
  c.fillText('GNS 영어수학 · 중2 일차함수', 80, 140);
  const url = cv.toDataURL('image/jpeg', 0.9);
  window.__RELAY__ = [];
  const rec = (name, args) => window.__RELAY__.push({ name: name, args: args, at: Date.now() });
  window.GnsNativeWebcam = {
    isConnected: () => true,
    getWidth: () => W,
    getHeight: () => H,
    getLatestFrameBase64: () => url,
    startBackgroundRelay: (...a) => { rec('start', a); return true; },
    updateRelayOpts: (...a) => { rec('update', a); },
    stopBackgroundRelay: () => { rec('stop', []); },
    isBackgroundRelayRunning: () => true
  };
})();
"""

INIT = """
(() => {
  try {
    localStorage.setItem('gns-cloud-v1', JSON.stringify({ v: 1, url: '%s', key: 'test-anon-key' }));
    sessionStorage.setItem('gns-admin-session', String(Date.now()));
  } catch (e) {}
})();
""" % API

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--ignore-gpu-blocklist'],
                          env=ENV)

    # =============================================== 앱 안(다리 있음) — 송출기
    ctx = b.new_context(viewport={"width": 412, "height": 892}, locale='ko-KR', is_mobile=True, has_touch=True)
    ctx.add_init_script(INIT)
    ctx.add_init_script(FAKE_BRIDGE)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(BASE + 'exam-zone.html?cam=1', wait_until='domcontentloaded')
    page.wait_for_selector('#rcamSheet.show', timeout=15000)
    page.wait_for_timeout(1500)

    calls = page.evaluate("() => window.__RELAY__")
    starts = [c for c in calls if c['name'] == 'start']
    ok('앱: 송출을 켜면 백그라운드 중계 시작 요청', len(starts) == 1, calls)
    if starts:
        a = starts[0]['args']
        ok('앱: Supabase 주소·키를 그대로 넘김', a[0] == API and a[1] == 'test-anon-key', a[:2])
        ok('앱: 자리 1 · 배율 1.0 · 반전 없음으로 시작', a[2] == 1 and abs(a[3] - 1.0) < 1e-6
           and a[4] is False and a[5] is False, a[2:])

    # 자리 바꾸기 → 새로 시작하지 않고 값만 갱신
    page.click('[data-rcam-seat="2"]')
    page.wait_for_timeout(1200)
    calls = page.evaluate("() => window.__RELAY__")
    ups = [c for c in calls if c['name'] == 'update']
    ok('앱: 자리를 바꾸면 updateRelayOpts (송출 유지)', len([c for c in calls if c['name'] == 'start']) == 1 and ups
       and ups[-1]['args'][0] == 2, ups)

    # 배율 바꾸기 → updateRelayOpts 에 배율 반영
    page.evaluate("() => window.__GNS_EXAM__.zoom.set(1.6)")
    page.wait_for_timeout(1200)
    calls = page.evaluate("() => window.__RELAY__")
    ups = [c for c in calls if c['name'] == 'update']
    ok('앱: 배율을 바꾸면 updateRelayOpts 에 1.6', bool(ups) and abs(ups[-1]['args'][1] - 1.6) < 1e-6, ups[-1] if ups else None)

    # 상하 반전 → updateRelayOpts 에 반영
    page.evaluate("() => window.__GNS_EXAM__.camera.setFlipV(true)")
    page.wait_for_timeout(1200)
    calls = page.evaluate("() => window.__RELAY__")
    ups = [c for c in calls if c['name'] == 'update']
    ok('앱: 상하 반전을 켜면 updateRelayOpts flipV=true', bool(ups) and ups[-1]['args'][2] is True, ups[-1] if ups else None)

    # 송출 닫기 → 중계 중지
    page.evaluate("() => window.__GNS_EXAM__.sender.close()")
    page.wait_for_timeout(900)
    calls = page.evaluate("() => window.__RELAY__")
    ok('앱: 송출을 닫으면 stopBackgroundRelay', any(c['name'] == 'stop' for c in calls), calls)

    # 다시 켜기 → 다시 시작
    page.evaluate("() => window.__GNS_EXAM__.sender.open(1)")
    page.wait_for_timeout(1200)
    calls = page.evaluate("() => window.__RELAY__")
    ok('앱: 다시 켜면 startBackgroundRelay 부터 다시', len([c for c in calls if c['name'] == 'start']) == 2, calls)

    ok('앱: 콘솔 오류 0', len(errs) == 0, errs)
    ctx.close()

    # =============================================== 크롬(다리 없음) — 회귀
    ctx2 = b.new_context(viewport={"width": 412, "height": 892}, locale='ko-KR', is_mobile=True, has_touch=True)
    ctx2.add_init_script(INIT)
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
    pg2.on('console', lambda m: errs2.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.goto(BASE + 'exam-zone.html?cam=1', wait_until='domcontentloaded')
    pg2.wait_for_selector('#rcamSheet.show', timeout=15000)
    pg2.wait_for_timeout(1500)
    ok('크롬: 앱 다리가 없어도 송출 화면이 열리고 오류 없음', len(errs2) == 0, errs2)
    ok('크롬: 가짜 카메라가 없어 안내 문구로 대기', pg2.evaluate(
        "() => !!document.querySelector('#rcamSheet.show')"), True)
    ctx2.close()
    b.close()

print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('FAIL ' + r[0] + ' :: ' + str(r[2]))
raise SystemExit(1 if bad else 0)
