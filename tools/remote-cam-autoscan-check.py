#!/usr/bin/env python3
"""🤖📡 원격 카메라 자동 스캔 검증 (로컬 E2E)

  · 저장소를 HTTP 로 띄우고, Supabase REST 대신 가짜 서버(gns_state 흉내)를 옆에 띄운다
  · 공기계 송출 페이지(?cam=1)에 가짜 native 웹캠을 꽂아 시험지 그림을 바꿔 가며 올린다
  · 태블릿은 📡 원격 카메라 + 🤖 자동 스캔 ON — ‘📸 지금 찍기’를 누르지 않아도
      ① 1쪽이 자동으로 찍혀 슬롯 1에 저장되는지
      ② 시험지가 잠깐 빠졌다가 2쪽이 올라오면 2쪽도 자동으로 찍혀 슬롯 2에 저장되는지
      ③ 🤖 자동 스캔 OFF 면 프리뷰가 올라와도 촬영 요청이 나가지 않는지
    를 실제 fetch 코드로 왕복시켜 확인한다.

  실행: python3 tools/remote-cam-autoscan-check.py      (스크린샷은 /workspace/downloads)
"""
import json, os, socket, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/workspace/downloads"
ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
CHROME = '/workspace/work/chrome/chrome-linux/chromium'
os.makedirs(OUT, exist_ok=True)

res = []
def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" :: " + str(detail) if detail != '' else ''))


# ---------------------------------------------------------------- 정적 서버
class Srv(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    allow_reuse_address = True


class Static(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'      # 연결을 재사용해 소켓 고갈(ERR_INSUFFICIENT_RESOURCES)을 막는다

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        f = os.path.join(ROOT, path.lstrip('/') or 'exam-zone.html')
        if not os.path.abspath(f).startswith(ROOT) or not os.path.isfile(f):
            self.send_response(404); self.end_headers(); return
        ctype = 'text/html; charset=utf-8'
        if f.endswith('.js'): ctype = 'application/javascript; charset=utf-8'
        elif f.endswith('.json'): ctype = 'application/json; charset=utf-8'
        data = open(f, 'rb').read()
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)


# ------------------------------------------------- Supabase gns_state 흉내
DB = {}
LOCK = threading.Lock()

class FakeSB(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,PATCH,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Max-Age', '600')

    def do_OPTIONS(self):
        self.send_response(204); self._cors()
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if not u.path.endswith('/gns_state'):
            self.send_response(404); self._cors(); self.end_headers(); return
        q = urllib.parse.parse_qs(u.query)
        rid = None
        for k, v in q.items():
            if k == 'id' and v and v[0].startswith('eq.'):
                rid = v[0][3:]
        gt = None
        for k, v in q.items():
            if k == 'updated_at' and v and v[0].startswith('gt.'):
                gt = v[0][3:]
        with LOCK:
            rows = [r for r in DB.values() if (rid is None or r['id'] == rid)]
            if gt:
                rows = [r for r in rows if r['updated_at'] > gt]
            body = json.dumps([{'students': r['students'], 'updated_at': r['updated_at']} for r in rows]).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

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
        items = doc if isinstance(doc, list) else [doc]
        with LOCK:
            for it in items:
                rid = str(it.get('id') or '')
                if not rid:
                    continue
                DB[rid] = {'id': rid,
                           'students': it.get('students') if it.get('students') is not None else {},
                           'exams': it.get('exams') or {},
                           'updated_at': it.get('updated_at') or time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())}
        self.send_response(201)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', '0')
        self._cors()
        self.end_headers()


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PAGE_PORT = free_port()
API_PORT = free_port()
threading.Thread(target=Srv(('127.0.0.1', PAGE_PORT), Static).serve_forever, daemon=True).start()
threading.Thread(target=Srv(('127.0.0.1', API_PORT), FakeSB).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PAGE_PORT
API = 'http://127.0.0.1:%d' % API_PORT
time.sleep(0.4)

# 공기계 앱의 다리(GnsNativeWebcam) 흉내 — ①1쪽 ②2쪽 ③시험지 없음(책상) 그림을 바꿔 끼운다
FAKE_CAM = """
(() => {
  const W = 1600, H = 1200;
  function sheet(ink, lines, tag) {
    const cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    const c = cv.getContext('2d');
    c.fillStyle = '#EFE7D8'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#ffffff'; c.fillRect(18, 18, W - 36, H - 36);
    c.fillStyle = ink;
    c.fillRect(0, 0, W, 18); c.fillRect(0, H - 18, W, 18);
    c.fillRect(0, 0, 18, H); c.fillRect(W - 18, 0, 18, H);
    c.fillStyle = '#222';
    c.font = 'bold 54px sans-serif';
    c.fillText('GNS 영어수학 · 중2 일차함수와 그래프 · ' + tag, 120, 180);
    for (let i = 0; i < lines; i++) {
      c.fillText((i + 1) + '. y = 2x + ' + (i + 1) + ' 의 그래프를 그리시오.', 120, 300 + i * 80);
    }
    return cv.toDataURL('image/jpeg', 0.9);
  }
  function desk() {
    const cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    const c = cv.getContext('2d');
    c.fillStyle = '#8A6B4E'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#7A5C41';
    for (let i = 0; i < 26; i++) c.fillRect(0, i * 48, W, 12);
    c.fillStyle = '#3B2E22';
    c.fillRect(120, 900, 900, 40);
    return cv.toDataURL('image/jpeg', 0.9);
  }
  const IMGS = { p1: sheet('#D22B2B', 10, '1쪽'), p2: sheet('#2B58D2', 14, '2쪽'), none: desk() };
  window.__PAPER__ = IMGS.p1;
  window.__PAPER_SET__ = (k) => { window.__PAPER__ = IMGS[k]; return true; };
  window.GnsNativeWebcam = {
    isConnected: () => true,
    getWidth: () => W,
    getHeight: () => H,
    getLatestFrameBase64: () => window.__PAPER__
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


def wait_for(fn, timeout=25, step=0.4):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = fn()
        if v:
            return v, time.time() - t0
        time.sleep(step)
    return None, time.time() - t0


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--ignore-gpu-blocklist'],
                          env=ENV)

    # ================================================= 공기계 송출기 (?cam=1)
    phone = b.new_context(viewport={"width": 412, "height": 892}, locale='ko-KR', is_mobile=True, has_touch=True)
    phone.add_init_script(INIT)
    phone.add_init_script(FAKE_CAM)
    sp = phone.new_page()
    errs = []
    sp.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    sp.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    sp.goto(BASE + 'exam-zone.html?cam=1', wait_until='domcontentloaded')
    sp.wait_for_selector('#rcamSheet.show', timeout=15000)
    sp.wait_for_timeout(1500)
    st0 = sp.evaluate("() => window.__GNS_EXAM__.sender.state()")
    ok('송출기: ?cam=1 가짜 웹캠으로 열림', st0['open'] and st0['mode'] == 'native' and st0['w'] == 1600, st0)

    # ================================================= 태블릿 수신 (?seat=1)
    tab = b.new_context(viewport={"width": 1280, "height": 800}, locale='ko-KR')
    tab.add_init_script(INIT)
    tp = tab.new_page()
    terr = []
    tp.on('pageerror', lambda e: terr.append('pageerror: ' + str(e)))
    tp.on('console', lambda m: terr.append('console: ' + m.text) if m.type == 'error' else None)
    tp.goto(BASE + 'exam-zone.html?seat=1', wait_until='domcontentloaded')
    tp.wait_for_timeout(1200)
    tp.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    tp.wait_for_timeout(800)
    tp.click('#camSrcRemote')
    tp.wait_for_timeout(600)
    rs0 = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('수신: 📡 원격 카메라 + 🤖 자동 스캔 ON', rs0['on'] is True and rs0['auto'] is True and rs0['running'] is True, rs0)

    # 프리뷰 도착 · 가이드 표시
    got, el = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.remote.state().got") > 0, 20)
    ok('수신: 공기계 프리뷰 도착', bool(got), round(el, 1))
    gv = tp.evaluate("""() => {
      const g = document.querySelector('#camGuide');
      const cs = getComputedStyle(g);
      const r = g.getBoundingClientRect();
      const st = document.querySelector('#camStage').getBoundingClientRect();
      return { display: cs.display, visibility: cs.visibility, w: Math.round(r.width), h: Math.round(r.height),
               inside: r.width > 40 && r.height > 40 && r.left >= st.left - 2 && r.right <= st.right + 2,
               ratio: +(r.width / r.height).toFixed(3), label: document.querySelector('#camGuideLbl').textContent };
    }""")
    ok('수신: 📡 원격에서도 A4 가이드가 보임', gv['display'] != 'none' and gv['visibility'] != 'hidden' and gv['inside'] and abs(gv['ratio'] - 210 / 297) < 0.03, gv)
    tp.screenshot(path=os.path.join(OUT, 'rcam-autoscan-live.png'))

    # ① 1쪽 — 📸 지금 찍기를 누르지 않아도 자동 촬영
    t_start = time.time()
    shot1, el1 = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo") is True, 30, 0.5)
    ok('① 자동 스캔: 버튼 없이 1쪽이 자동 촬영됨 (%.1f초)' % (time.time() - t_start), bool(shot1), round(el1, 1))
    rs1 = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('① 자동 스캔: 촬영 요청(shoot)이 실제로 나감', bool(rs1['reqId']) or rs1['awaiting'] is True or bool(DB.get('gns-remote-cam-1', {}).get('students', {}).get('reqId')), {k: rs1[k] for k in ('reqId', 'awaiting', 'got', 'status')})
    row1 = DB.get('gns-remote-cam-1', {}).get('students', {})
    ok('① 자동 스캔: 고화질(1600px) 촬영본이 행에 기록', isinstance(row1.get('img'), str) and row1['img'].startswith('data:image/jpeg') and len(row1['img']) > 50000, len(row1.get('img') or ''))
    dims = tp.evaluate("() => { const im = document.querySelector('#photoImg1'); return im ? [im.naturalWidth, im.naturalHeight] : 0; }")
    ok('① 자동 스캔: 저장 사진이 1400px 고화질(화면·채점용)', dims and abs(dims[0] - 1400) <= 8 and abs(dims[1] - 1050) <= 8, dims)
    # 1쪽을 찍으면 바로 2쪽 차례로 넘어간다
    nxt, eln = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.camera.state().slot") == 2, 6, 0.3)
    ok('① 자동 스캔: 1쪽 저장 후 2쪽(뒷면) 차례로 넘어감', bool(nxt), tp.evaluate("() => window.__GNS_EXAM__.camera.state().slot"))
    tp.screenshot(path=os.path.join(OUT, 'rcam-autoscan-page1.png'))

    # ② 시험지를 잠깐 빼면 → 같은 장 재촬영을 막고, 2쪽이 올라오면 자동 촬영
    sp.evaluate("() => window.__PAPER_SET__('none')")
    reset, elr = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.remote.state().resetSeen") is True, 15, 0.4)
    ok('② 시험지가 빠진 것을 알아챔 (같은 장 재촬영 방지 해제)', bool(reset), round(elr, 1))
    ok('② 시험지가 빠진 동안에는 촬영하지 않음', tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo2") is False, '')
    sp.evaluate("() => window.__PAPER_SET__('p2')")
    shot2, el2 = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo2") is True, 30, 0.5)
    ok('② 자동 스캔: 2쪽도 자동 촬영되어 슬롯 2에 저장 (%.1f초)' % el2, bool(shot2), round(el2, 1))
    row1b = DB.get('gns-remote-cam-1', {}).get('students', {})
    ok('② 자동 스캔: 2쪽 촬영본도 고화질로 기록', isinstance(row1b.get('img'), str) and len(row1b['img']) > 50000, len(row1b.get('img') or ''))
    dims2 = tp.evaluate("() => { const im = document.querySelector('#photoImg1b'); return im ? [im.naturalWidth, im.naturalHeight] : 0; }")
    ok('② 자동 스캔: 2쪽 저장 사진 크기(1400x1050)', dims2 and abs(dims2[0] - 1400) <= 8 and abs(dims2[1] - 1050) <= 8, dims2)
    cam_open = tp.evaluate("() => window.__GNS_EXAM__.camera.state().open")
    ok('② 2쪽까지 찍으면 촬영 화면이 닫힘', cam_open is False, cam_open)
    tp.screenshot(path=os.path.join(OUT, 'rcam-autoscan-done.png'))

    # ③ 🤖 자동 스캔 OFF — 프리뷰가 올라와도 촬영 요청이 나가지 않는다
    #    (탭을 새로 만들지 않고 같은 탭을 새로 고친다 — 이 샌드박스는 페이지를 3장 띄우면 렌더러가 죽는다)
    sp.click('[data-rcam-seat="2"]')
    tp2 = tp
    tp2.goto(BASE + 'exam-zone.html', wait_until='domcontentloaded')
    tp2.wait_for_timeout(1200)
    tp2.evaluate("() => { localStorage.setItem('gns-exam-cam-src', 'phone'); window.__GNS_EXAM__.camera.setAuto(false); }")
    tp2.evaluate("() => window.__GNS_EXAM__.openCamera(2, 1)")
    tp2.wait_for_timeout(1600)
    # 내장 카메라 실패 안내가 겹쳐 뜬 상태(실기에서 USB 웹캠 실패 후와 같은 상황)에서
    ov0 = tp2.evaluate("""() => {
      const m = document.querySelector('#camMsg');
      return { shown: getComputedStyle(m).display !== 'none' && !m.hidden, text: (m.textContent || '').slice(0, 30) };
    }""")
    ok('⑤ (준비) 내장·USB 실패 안내가 겹쳐 뜬다', ov0['shown'] is True, ov0)
    tp2.evaluate("() => window.__GNS_EXAM__.remote.start(2)")
    tp2.wait_for_timeout(800)
    ov1 = tp2.evaluate("""() => {
      const m = document.querySelector('#camMsg'), img = document.querySelector('#camRemoteImg');
      const ce = document.querySelector('#camEmpty');
      const r = img.getBoundingClientRect();
      return { msgShown: getComputedStyle(m).display !== 'none' && !m.hidden, msgText: m.textContent,
               emptyShown: ce ? (!ce.hidden && getComputedStyle(ce).display !== 'none') : false,
               imgShown: getComputedStyle(img).display !== 'none' && r.width > 40 };
    }""")
    ok('⑤ 📡 전환 즉시 겹쳐 있던 안내 상자가 사라짐', ov1['msgShown'] is False and ov1['emptyShown'] is False, ov1)
    rs3 = tp2.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('③ OFF: 원격 모드에서 자동 스캔이 꺼져 있음', rs3['auto'] is False and rs3['running'] is False, {k: rs3[k] for k in ('auto', 'running', 'scan')})
    sp.evaluate("() => window.__PAPER_SET__('p1')")
    got3, _ = wait_for(lambda: tp2.evaluate("() => window.__GNS_EXAM__.remote.state().got") > 0, 20)
    ok('③ OFF: 공기계 프리뷰는 정상 도착', bool(got3), tp2.evaluate("() => window.__GNS_EXAM__.remote.state().got"))
    tp2.wait_for_timeout(9000)
    still3 = tp2.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('③ OFF: 9초가 지나도 촬영 요청이 나가지 않음', still3['awaiting'] is False and still3['reqId'] == '', {k: still3[k] for k in ('awaiting', 'reqId', 'got')})
    ok('③ OFF: 2번 자리 슬롯에 사진이 저장되지 않음', tp2.evaluate("() => window.__GNS_EXAM__.entry(2).photo") is False, '')
    ctl2 = (DB.get('gns-remote-cam-2-ctl') or {}).get('students', {})
    ok('③ OFF: ctl 행에 shoot 기록 없음', not ctl2.get('shoot'), ctl2.get('shoot'))
    ok('③ OFF: 상태 줄이 “자동 스캔 OFF” 안내', '자동 스캔 OFF' in (still3['status'] or ''), still3['status'])
    tp2.screenshot(path=os.path.join(OUT, 'rcam-autoscan-off.png'))

    # ④ 다시 ON 으로 켜면 그때부터 자동 촬영이 시작된다
    tp2.evaluate("() => window.__GNS_EXAM__.camera.setAuto(true)")
    back, elb = wait_for(lambda: tp2.evaluate("() => window.__GNS_EXAM__.entry(2).photo") is True, 30, 0.5)
    ok('④ 다시 ON: 자동 스캔이 바로 다시 동작 (%.1f초)' % elb, bool(back), round(elb, 1))

    # ⑤-2 USB 프로브가 늦게 끝나며 보내는 안내도 프리뷰 위에 겹치지 않는다 (실기에서 확인된 증상)
    tp2.evaluate("() => window.__GNS_EXAM__.camera.status('USB 웹캠 브릿지를 찾지 못했습니다. 태블릿에서 GNS 웹캠 브릿지를 켜 주세요.')")
    tp2.wait_for_timeout(300)
    ov2 = tp2.evaluate("""() => {
      const m = document.querySelector('#camMsg');
      const img = document.querySelector('#camRemoteImg');
      return { msgShown: getComputedStyle(m).display !== 'none' && !m.hidden, text: m.textContent,
               imgShown: getComputedStyle(img).display !== 'none' && img.getBoundingClientRect().width > 40 };
    }""")
    ok('⑤-2 원격 중 늦게 온 USB 실패 안내도 프리뷰를 가리지 않음', ov2['msgShown'] is False and ov2['imgShown'] is True and 'USB 웹캠' not in (ov2['text'] or ''), ov2)
    tp2.screenshot(path=os.path.join(OUT, 'rcam-remote-no-overlay.png'))

    ok('콘솔 오류 0 (송출기)', len(errs) == 0, errs[:4])
    ok('콘솔 오류 0 (태블릿)', len(terr) == 0, terr[:4])
    phone.close(); tab.close(); b.close()

print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('  FAIL', r[0], r[2])
raise SystemExit(1 if bad else 0)
