#!/usr/bin/env python3
"""📡 원격 카메라 중계 · 🔍 디지털 확대 검증 (로컬)

  · 저장소를 HTTP 로 띄우고, Supabase REST 대신 가짜 서버(gns_state 표 흉내)를 옆에 띄운다
  · 공기계 송출 페이지(?cam=1)에 가짜 native 웹캠(GnsNativeWebcam)을 꽂아
    송출 → 프리뷰 → 촬영 요청 → 수신 → 슬롯 저장까지 실제 fetch 코드로 왕복시킨다
  · 확대(크롭)는 테두리 색으로 확인한다 — 1.0x 는 빨간 테두리가 남고, 2.0x 는 잘려 나간다

  실행: python3 tools/remote-cam-check.py      (스크린샷은 /workspace/downloads)
"""
import json, os, re, socket, threading, time, urllib.parse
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
        elif f.endswith('.json'): ctype = 'application/json; charset=utf-8'
        elif f.endswith('.sql'): ctype = 'text/plain; charset=utf-8'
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
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,PATCH,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Max-Age', '600')

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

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
        self._cors()
        self.end_headers()
        self.wfile.write(b'')


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PAGE_PORT = free_port()
API_PORT = free_port()
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', PAGE_PORT), Static).serve_forever, daemon=True).start()
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', API_PORT), FakeSB).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PAGE_PORT
API = 'http://127.0.0.1:%d' % API_PORT
time.sleep(0.4)

# 공기계 앱의 다리(GnsNativeWebcam) 흉내 — A4 시험지 그림(빨간 테두리 + 가운데 글씨 줄)
FAKE_CAM = """
(() => {
  const W = 1600, H = 1200;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const c = cv.getContext('2d');
  c.fillStyle = '#EFE7D8'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#ffffff'; c.fillRect(18, 18, W - 36, H - 36);
  c.fillStyle = '#D22B2B'; c.fillRect(0, 0, W, 18); c.fillRect(0, H - 18, W, 18);
  c.fillRect(0, 0, 18, H); c.fillRect(W - 18, 0, 18, H);
  c.fillStyle = '#222';
  c.font = 'bold 54px sans-serif';
  c.fillText('GNS 영어수학 · 중2 일차함수와 그래프', 120, 180);
  for (let i = 0; i < 10; i++) {
    c.fillText((i + 1) + '. y = 2x + ' + (i + 1) + ' 의 그래프를 그리시오.', 120, 300 + i * 80);
  }
  const url = cv.toDataURL('image/jpeg', 0.9);
  window.GnsNativeWebcam = {
    isConnected: () => true,
    getWidth: () => W,
    getHeight: () => H,
    getLatestFrameBase64: () => url
  };
  window.__FAKE_CAM__ = { w: W, h: H };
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
    sp.wait_for_timeout(1800)
    st = sp.evaluate("() => window.__GNS_EXAM__.sender.state()")
    ok('송출기: ?cam=1 로 바로 열림', st['open'] is True, st)
    ok('송출기: 가짜 웹캠(native) 연결', st['mode'] == 'native' and st['w'] == 1600, st)
    ok('송출기: 자리 1 기본', st['seat'] == 1, st['seat'])

    # 확대 슬라이더(원장 모드) — 1.7x 로 두고 캡처 크기/크롭 확인
    zoom_ui = sp.evaluate("() => window.__GNS_EXAM__.zoom.ui()")
    ok('송출기: 원장 모드에서 슬라이더 보임', zoom_ui['slider'] is True, zoom_ui)
    sp.evaluate("() => window.__GNS_EXAM__.zoom.set(1.7)")
    sp.wait_for_timeout(400)
    grab = sp.evaluate("() => { const d = window.__GNS_EXAM__.sender.grab(1600, 0.85); return { len: d.length, head: d.slice(0, 30) }; }")
    ok('송출기: 1.7x 확대 촬영본 생성', grab['len'] > 20000 and grab['head'].startswith('data:image/jpeg'), grab['len'])

    # 테두리 확인 — 1.0x 는 빨강, 2.5x 는 크롭되어 사라짐
    def corners(zoom):
        return sp.evaluate("""z => new Promise(res => {
            window.__GNS_EXAM__.zoom.set(z);
            const d = window.__GNS_EXAM__.sender.grab(1200, 0.9);
            const im = new Image();
            im.onload = () => {
              const cv = document.createElement('canvas');
              cv.width = im.width; cv.height = im.height;
              const c = cv.getContext('2d');
              c.drawImage(im, 0, 0);
              const px = (x, y) => { const p = c.getImageData(x, y, 1, 1).data; return [p[0], p[1], p[2]]; };
              res({ w: im.width, h: im.height, tl: px(3, 3), br: px(im.width - 4, im.height - 4) });
            };
            im.onerror = () => res(null);
            im.src = d;
        })""", zoom)

    c1 = corners(1.0)
    ok('확대 1.0x: 테두리(빨강) 남음', c1 and c1['tl'][0] > 150 and c1['tl'][1] < 90, c1)
    c25 = corners(2.5)
    ok('확대 2.5x: 테두리 잘려 흰 종이', c25 and c25['tl'][0] > 210 and c25['tl'][1] > 210, c25)
    # 비율: 2.5배 크롭이면 가로/세로 모두 1/2.5 로 줄어든 화면비 유지
    ratio = c25['w'] / c25['h'] if c25 else 0
    ok('확대 2.5x: 화면비 유지(4:3)', abs(ratio - 4 / 3) < 0.02, round(ratio, 3))
    sp.evaluate("() => window.__GNS_EXAM__.zoom.set(1.5)")
    sp.evaluate("() => { const z = document.querySelector('#rcamZoomRange'); if (z) { z.value = '1.5'; z.dispatchEvent(new Event('change', {bubbles:true})); } }")
    sp.wait_for_timeout(300)
    sp.screenshot(path=os.path.join(OUT, 'rcam-sender-phone.png'))
    ovp = sp.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    ok('송출기 휴대폰 세로: 가로 넘침 없음', ovp['sw'] <= ovp['cw'] + 1, ovp)

    # 자리 바꾸기
    sp.click('[data-rcam-seat="2"]')
    sp.wait_for_timeout(300)
    ok('송출기: 자리 2번으로 바꿈', sp.evaluate("() => window.__GNS_EXAM__.sender.state().seat") == 2, '')
    sp.click('[data-rcam-seat="1"]')
    sp.wait_for_timeout(300)

    # ================================================= 태블릿 수신 (?seat=1)
    tab = b.new_context(viewport={"width": 1280, "height": 800}, locale='ko-KR')
    tab.add_init_script(INIT)
    tp = tab.new_page()
    terr = []
    tp.on('pageerror', lambda e: terr.append('pageerror: ' + str(e)))
    tp.on('console', lambda m: terr.append('console: ' + m.text) if m.type == 'error' else None)
    tp.goto(BASE + 'exam-zone.html?seat=1', wait_until='domcontentloaded')
    tp.wait_for_timeout(1500)
    tp.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    tp.wait_for_timeout(1200)
    tp.click('#camSrcRemote')
    tp.wait_for_timeout(500)
    rs = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('수신: 📡 원격 카메라 모드', rs['on'] is True, rs)
    st2 = {}
    t_peer = time.time()
    while time.time() - t_peer < 6:
        sp.wait_for_timeout(400)
        st2 = sp.evaluate("() => window.__GNS_EXAM__.sender.state()")
        if st2.get('peerAgeMs') is not None and st2['peerAgeMs'] < 15000:
            break
    ok('수신: 송출기가 태블릿 핑을 받음(15초 안)', st2.get('peerAgeMs') is not None and st2['peerAgeMs'] < 15000, st2.get('peerAgeMs'))

    # 프리뷰 도착
    got_prev = False
    for _ in range(20):
        tp.wait_for_timeout(700)
        if tp.evaluate("() => window.__GNS_EXAM__.remote.state().got") > 0:
            got_prev = True
            break
    ok('수신: 송출기 프리뷰가 화면에 도착', got_prev, tp.evaluate("() => window.__GNS_EXAM__.remote.state()"))
    ok('수신: 슬라이더가 공기계 배율(1.5x)에 맞춰짐', abs(tp.evaluate("() => window.__GNS_EXAM__.zoom.get()") - 1.5) < 0.05,
       tp.evaluate("() => window.__GNS_EXAM__.zoom.get()"))
    tp.screenshot(path=os.path.join(OUT, 'rcam-receiver-tablet.png'))

    # 태블릿 슬라이더 → 송출기 배율 전달
    tp.evaluate("() => window.__GNS_EXAM__.zoom.set(2.0, {})")
    tp.evaluate("() => { const z = document.querySelector('#camZoomRange'); if (z) { z.value = '2'; z.dispatchEvent(new Event('change', {bubbles:true})); } }")
    ok('수신: 슬라이더 조작(원장 모드)', tp.evaluate("() => window.__GNS_EXAM__.zoom.get()") == 2.0, '')
    t0 = time.time()
    synced = False
    while time.time() - t0 < 8:
        tp.wait_for_timeout(500)
        if abs((sp.evaluate("() => window.__GNS_EXAM__.zoom.get()") or 0) - 2.0) < 0.01:
            synced = True
            break
    ok('수신 → 송출기: 확대 2.0x 전달', synced, sp.evaluate("() => window.__GNS_EXAM__.zoom.get()"))
    ctl_zoom = DB.get('gns-remote-cam-1-ctl', {}).get('students', {}).get('zoom')
    ok('ctl 행에 zoom=2 기록', ctl_zoom == 2 or abs(float(ctl_zoom or 0) - 2) < 0.01, ctl_zoom)

    # 촬영 요청 → 송출기 촬영 → 수신 → 슬롯 저장
    tp.click('#camShoot')
    tp.wait_for_timeout(400)
    mid = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('수신: 촬영 요청 보냄(reqId 발급)', bool(mid['reqId']) or mid['awaiting'] is True, mid)
    shot_ok = False
    for _ in range(30):
        tp.wait_for_timeout(700)
        e = tp.evaluate("() => window.__GNS_EXAM__.entry(1)")
        if e['photo']:
            shot_ok = True
            break
    ok('수신: 공기계 촬영본이 슬롯에 저장됨', shot_ok, tp.evaluate("() => window.__GNS_EXAM__.entry(1)"))
    # 확대 2.0x → 원본 1600px 의 가운데 800px 만 잘라 보내므로 저장본도 800px 폭 (화면비 유지)
    dims = tp.evaluate("() => { const im = document.querySelector('#photoImg1'); return im ? [im.naturalWidth, im.naturalHeight] : 0; }")
    ok('저장된 사진이 확대 배율대로 잘린 크기(800x600)', dims and abs(dims[0] - 800) <= 4 and abs(dims[1] - 600) <= 4, dims)
    row = DB.get('gns-remote-cam-1', {}).get('students', {})
    ok('img 행에 고화질 촬영본 기록', isinstance(row.get('img'), str) and row['img'].startswith('data:image/jpeg') and len(row['img']) > 50000,
       len(row.get('img') or ''))
    ok('img 행 reqId 일치', bool(row.get('reqId')), row.get('reqId'))
    tp.screenshot(path=os.path.join(OUT, 'rcam-receiver-after-shot.png'))

    # --------- 보고 있지 않을 때는 송출기가 프리뷰를 멈춘다 (트래픽 절약)
    tp.evaluate("() => window.__GNS_EXAM__.remote.stop()")
    tp.wait_for_timeout(2500)
    a1 = (DB.get('gns-remote-cam-1-pv') or {}).get('updated_at')
    tp.wait_for_timeout(3500)
    a2 = (DB.get('gns-remote-cam-1-pv') or {}).get('updated_at')
    ok('태블릿이 그만 보면 송출기 프리뷰 중단', a1 == a2, [a1, a2])
    tp.evaluate("() => window.__GNS_EXAM__.closeCamera()")
    tp.wait_for_timeout(200)

    # --------- 잠금 상태: 슬라이더 숨김 · 🔒 원장 전용 칩
    tp2 = tab.new_page()
    tp2.goto(BASE + 'exam-zone.html', wait_until='domcontentloaded')
    tp2.evaluate("() => { sessionStorage.removeItem('gns-admin-session'); localStorage.setItem('gns-admin-keep', '0'); localStorage.setItem('gns-exam-cam-src', 'phone'); }")
    tp2.evaluate("() => window.__GNS_EXAM__.openCamera(2, 1)")
    tp2.wait_for_timeout(900)
    zui = tp2.evaluate("() => window.__GNS_EXAM__.zoom.ui()")
    ok('잠금: 확대 슬라이더 숨김', zui['slider'] is False, zui)
    ok('잠금: 🔒 원장 전용 칩 표시', zui['locked'] is True, zui)
    ok('잠금: 설정된 배율은 그대로 적용', abs(tp2.evaluate("() => window.__GNS_EXAM__.zoom.get()") - 2.0) < 0.01,
       tp2.evaluate("() => window.__GNS_EXAM__.zoom.get()"))
    ok('잠금: 잠긴 채로는 배율을 못 바꿈', abs(tp2.evaluate("() => window.__GNS_EXAM__.zoom.set(1.0)") - 2.0) < 0.01, 'still 2.0')
    tp2.screenshot(path=os.path.join(OUT, 'rcam-receiver-locked.png'))
    tp2.close()

    # --------- 기존 기능 회귀: 로컬 촬영(내장 카메라) · 1쪽→2쪽 · 파일 업로드 · 설정
    tp.evaluate("() => window.__GNS_EXAM__.openCamera(3, 1)")
    tp.wait_for_timeout(1600)
    cs = tp.evaluate("() => window.__GNS_EXAM__.camera.state()")
    ok('회귀: 일반 촬영 모달이 열림', cs['open'] is True, {'video': cs.get('video'), 'slot': cs['slot']})
    # 카메라가 없는 헤드리스 환경 — 캔버스를 카메라 대신 넣어 로컬 촬영 경로를 그대로 시험한다
    tp.evaluate("""() => {
      const cv = document.createElement('canvas'); cv.width = 1200; cv.height = 900;
      const c = cv.getContext('2d');
      c.fillStyle = '#fff'; c.fillRect(0, 0, 1200, 900);
      c.fillStyle = '#D22B2B'; c.fillRect(0, 0, 1200, 14); c.fillRect(0, 886, 1200, 14);
      c.fillRect(0, 0, 14, 900); c.fillRect(1186, 0, 14, 900);
      c.fillStyle = '#222'; c.font = 'bold 40px sans-serif';
      for (let i = 0; i < 8; i++) c.fillText((i + 1) + '. y = 3x - ' + i, 80, 160 + i * 80);
      window.__T_CV__ = cv;
    }""")
    tp.evaluate("() => window.__GNS_EXAM__.camera.shootFrom(window.__T_CV__, false)")
    tp.wait_for_timeout(1400)
    ok('회귀: 로컬 촬영이 3번 자리 슬롯에 저장', tp.evaluate("() => window.__GNS_EXAM__.entry(3).photo") is True, '')
    tp.evaluate("() => window.__GNS_EXAM__.closeCamera()")
    tp.wait_for_timeout(200)

    # 설정 시트 · 세팅 코드 · 클라우드 상태
    tp.evaluate("() => window.__GNS_EXAM__.openSettings()")
    tp.wait_for_timeout(500)
    ok('회귀: 원장님 설정 시트 열림', tp.evaluate("() => document.querySelector('#settingsSheet').classList.contains('show')") is True, '')
    cs2 = tp.evaluate("() => window.__GNS_EXAM__.cloud.state()")
    ok('회귀: 클라우드 설정 인식', cs2['configured'] is True and '연결됨' in (cs2['badge'] or ''), cs2['badge'])
    tp.screenshot(path=os.path.join(OUT, 'rcam-regression-settings.png'))

    # --------- 자리 파라미터 · 레이아웃 · PIN 잠금 진입
    tp3 = tab.new_page()
    tp3.goto(BASE + 'exam-zone.html?seat=2', wait_until='domcontentloaded')
    tp3.wait_for_timeout(1200)
    tp3.evaluate("() => { localStorage.setItem('gns-exam-cam-src','phone'); }")
    tp3.evaluate("() => window.__GNS_EXAM__.openCamera(2, 1)")
    tp3.wait_for_timeout(400)
    ok('수신: ?seat=2 는 2번 자리 행을 본다', tp3.evaluate("() => window.__GNS_EXAM__.remote.seat()") == 2,
       tp3.evaluate("() => window.__GNS_EXAM__.remote.seat()"))
    tp3.evaluate("() => window.__GNS_EXAM__.remote.start(2)")
    tp3.wait_for_timeout(2500)
    ok('수신: 자리 2 프리뷰 행 분리(1번과 섞이지 않음)',
       DB.get('gns-remote-cam-2-ctl', {}).get('students', {}).get('viewerPing', 0) > 0 and
       DB.get('gns-remote-cam-1-ctl', {}).get('students', {}).get('viewerPing') in (0, None),
       [DB.get('gns-remote-cam-2-ctl', {}).get('students', {}).get('viewerPing'),
        DB.get('gns-remote-cam-1-ctl', {}).get('students', {}).get('viewerPing')])
    tp3.screenshot(path=os.path.join(OUT, 'rcam-receiver-seat2.png'))
    tp3.close()

    # 잠금 상태에서 상단 📡 버튼 → PIN 창, 송출기는 열리지 않는다
    tp4 = tab.new_page()
    tp4.goto(BASE + 'exam-zone.html', wait_until='domcontentloaded')
    tp4.evaluate("() => { sessionStorage.removeItem('gns-admin-session'); localStorage.setItem('gns-admin-keep','0'); }")
    tp4.click('#rcamOpen')
    tp4.wait_for_timeout(600)
    ok('잠금: 상단 📡 송출기는 PIN을 묻는다', tp4.evaluate("() => !!document.querySelector('.gp-card')") is True,
       tp4.evaluate("() => !!document.querySelector('.gp-card')"))
    ok('잠금: PIN 전에는 송출기 화면이 열리지 않음',
       tp4.evaluate("() => !document.querySelector('#rcamSheet').classList.contains('show')"), '')
    tp4.close()

    # 레이아웃 — 가로 넘침 없음 (태블릿)
    ov = tp.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    ok('태블릿: 가로 넘침 없음', ov['sw'] <= ov['cw'] + 1, ov)

    ok('콘솔 오류 0 (송출기)', len(errs) == 0, errs[:4])
    ok('콘솔 오류 0 (태블릿)', len(terr) == 0, terr[:4])
    phone.close(); tab.close(); b.close()

print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('  FAIL', r[0], r[2])
raise SystemExit(1 if bad else 0)
