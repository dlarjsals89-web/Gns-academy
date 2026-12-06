#!/usr/bin/env python3
"""📸📡 원격 카메라 자동 스캔 — 실사진 기준 검증 (로컬 E2E)

  원장님이 실기에서 올린 사진(attachments/2026-12-06/1000004972-…jpg)에서
  실제 시험지와 책상 픽셀을 그대로 잘라 1600×1200 카메라 프레임을 만들어 쓴다.
  (합성 도형이 아니라 실내 조명·JPEG 열화·손 그림자가 들어 있는 진짜 사진)

  ① 실사진 시험지 프레임 → 📡 원격 + 🤖 자동 스캔이 ‘📸 지금 찍기’ 없이 자동 촬영하는지
  ② 빈 어두운 책상 / 거의 새까만 화면 → 자동 촬영이 절대 나가지 않는지
  ③ 새 프레임이 오면 그 프레임으로 곧바로 판정되는지(디코딩 전에 시각을 먹어 버리는 버그)
  ④ 콘솔 오류 0

  실행: python3 tools/remote-cam-realphoto-check.py      (스크린샷은 /workspace/downloads)
"""
import io, json, os, socket, sys, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/workspace/downloads"
ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
CHROME = '/workspace/work/chrome/chrome-linux/chromium'
PHOTO = "/workspace/attachments/2026-12-06/1000004972-eb4835bba1e14fa2b0a7505c6f2e987a.jpg"
os.makedirs(OUT, exist_ok=True)

res = []
def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" :: " + str(detail) if detail != '' else ''))


# ---------------------------------------------------------- 실사진 카메라 프레임
# 프레임 1600×1200(4:3) 기준 A4 가이드 자리 — 640×480 프리뷰에서 x 167~472, y 24~456 의 2.5배
GX0, GX1, GY0, GY1 = 418, 1182, 60, 1140

def frames():
    ph = Image.open(PHOTO).convert("RGB")
    desk = ph.crop((0, 1850, 760, 2048))                    # 화면 아래 실제 어두운 책상
    # 실제 시험지 인쇄면 — 오버레이 글씨·태블릿 버튼을 피해 프리뷰 안쪽만 잘라 세로로 세운다(손은 가장자리에 남김)
    paper = ph.crop((300, 1440, 1000, 1785)).transpose(Image.ROTATE_90)

    def on_desk(what):
        f = desk.resize((1600, 1200), Image.LANCZOS).convert("RGB")
        f.paste(what.resize((GX1 - GX0, GY1 - GY0), Image.LANCZOS), (GX0, GY0))
        return f

    out = {}
    # ① 실기에서 실패한 그대로 — 핸드폰을 책상 위에 세워 두고 실내 조명에서 찍은 화면은
    #    초점이 살짝 풀리고(휴대폰 카메라·거리) JPEG 로 한 번 더 뭉개진다. 그 상태를 blur 로 재현한다
    out['paper'] = on_desk(paper.filter(ImageFilter.GaussianBlur(2.0)))
    out['paper2'] = on_desk(paper)                                 # 뒤면(2쪽) — 조금 더 선명한 장
    out['desk'] = desk.resize((1600, 1200), Image.LANCZOS).convert("RGB")   # ② 빈 책상
    import numpy as np
    out['dark'] = Image.fromarray(
        np.random.RandomState(7).normal(16, 2.5, (1200, 1600, 3)).clip(0, 255).astype('uint8'))  # ② 새까만 화면
    png = {}
    for k, im in out.items():
        b = io.BytesIO(); im.save(b, "JPEG", quality=92)
        png[k] = b.getvalue()
        im.save(os.path.join(OUT, "rcam-real-frame-%s.png" % k))
    return png

FRAMES = frames()


# ------------------------------------------------------------------ 정적 서버
class Srv(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    allow_reuse_address = True


class Static(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path.startswith('/__frame/'):
            name = path.split('/')[-1].split('.')[0]
            data = FRAMES.get(name)
            if not data:
                self.send_response(404); self.end_headers(); return
            self.send_response(200)
            self.send_header('Content-Type', 'image/jpeg')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers(); self.wfile.write(data); return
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
        self.end_headers(); self.wfile.write(data)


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
        self.send_header('Content-Length', '0'); self.end_headers()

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
        items = doc if isinstance(doc, list) else [doc]
        with LOCK:
            for it in items:
                rid = str(it.get('id') or '')
                if not rid:
                    continue
                DB[rid] = {'id': rid,
                           'students': it.get('students') if it.get('students') is not None else {},
                           'updated_at': it.get('updated_at') or time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())}
        self.send_response(201)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', '0')
        self._cors(); self.end_headers()


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PAGE_PORT = free_port()
API_PORT = free_port()
threading.Thread(target=Srv(('127.0.0.1', PAGE_PORT), Static).serve_forever, daemon=True).start()
threading.Thread(target=Srv(('127.0.0.1', API_PORT), FakeSB).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PAGE_PORT
API = 'http://127.0.0.1:%d' % API_PORT
time.sleep(0.4)

# 공기계 앱의 다리(GnsNativeWebcam) 흉내 — /__frame/<name> 사진을 프레임으로 내보낸다
FAKE_CAM = """
(() => {
  const W = 1600, H = 1200;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const c = cv.getContext('2d');
  c.fillStyle = '#20242a'; c.fillRect(0, 0, W, H);
  const img = new Image();
  let ready = false;
  img.onload = () => { c.drawImage(img, 0, 0, W, H); ready = true; };
  window.__FRAME_SET__ = (name) => { img.src = '/__frame/' + name + '.jpg?' + Date.now(); return true; };
  window.__FRAME_READY__ = () => ready;
  window.__FRAME_SET__('paper');
  window.GnsNativeWebcam = {
    isConnected: () => true,
    getWidth: () => W,
    getHeight: () => H,
    getLatestFrameBase64: () => (ready ? cv.toDataURL('image/jpeg', 0.92) : '')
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
    sp.wait_for_timeout(1200)
    st0 = sp.evaluate("() => window.__GNS_EXAM__.sender.state()")
    ok('송출기: ?cam=1 가짜 웹캠(실사진 프레임)으로 열림',
       st0['open'] and st0['mode'] == 'native' and st0['w'] == 1600, st0)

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
    ok('수신: 📡 원격 카메라 + 🤖 자동 스캔 ON', rs0['on'] is True and rs0['auto'] is True and rs0['running'] is True,
       {k: rs0[k] for k in ('on', 'auto', 'running')})

    got, el = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.remote.state().got") > 0, 20)
    ok('수신: 공기계 프리뷰 도착', bool(got), round(el, 1))

    # ------------------------------------------------ ③ 프리뷰 시각 확정 위치(코드)
    #   예전엔 <img> 가 디코딩되기 전에 프리뷰 시각을 확정해, 한 장 뒤진 그림을 판정했다
    src = open(os.path.join(ROOT, 'exam-zone.html'), encoding='utf-8').read()
    i0 = src.index('async function rcamPullPreview')
    i1 = src.index('async function rcamPullShot')
    body = src[i0:i1]
    ok('③ rcamPullPreview: 프리뷰 시각(pvTs)을 src 대입 직후가 아니라 onload 안에서 확정',
       'camRemoteImg.onload = pvReady' in body and 'if (pvTs) RCAMV.pvTs = pvTs;' in body
       and 'if (d.ts != null) RCAMV.pvTs = Number(d.ts) || 0;' not in body, body.count('RCAMV.pvTs ='))

    # ------------------------------------------------ ② 빈 책상·새까만 화면 — 절대 촬영 금지 (먼저 확인)
    sp.evaluate("() => window.__FRAME_SET__('desk')")
    dg, eld = wait_for(lambda: (tp.evaluate("() => window.__GNS_EXAM__.remote.state()") or {}).get('judge')
                       and (tp.evaluate("() => window.__GNS_EXAM__.remote.state().judge") or {}).get('paper') is False, 12, 0.3)
    st2 = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('② 빈 책상을 시험지로 보지 않음 (%.1f초 · p50 %.0f · sat %s)' % (eld, (st2['metrics'] or {}).get('p50', 0), (st2['metrics'] or {}).get('sat')),
       bool(dg), st2['metrics'])
    tp.wait_for_timeout(7000)
    st2 = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ctl2 = (DB.get('gns-remote-cam-1-ctl') or {}).get('students', {}).get('shoot')
    ok('② 빈 책상 8초 — 촬영 요청이 나가지 않음', st2['awaiting'] is False and not ctl2,
       {'awaiting': st2['awaiting'], 'shoot': ctl2})
    ok('② 빈 책상 8초 — 사진이 저장되지 않음',
       tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo") is False, '')
    tp.screenshot(path=os.path.join(OUT, 'rcam-real-negative-desk.png'))

    sp.evaluate("() => window.__FRAME_SET__('dark')")
    tp.wait_for_timeout(7000)
    st3 = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ctl3 = (DB.get('gns-remote-cam-1-ctl') or {}).get('students', {}).get('shoot')
    ok('② 새까만 화면 7초 — 촬영 요청 없음 (paper=false · 밝기 %.0f)' % ((st3['metrics'] or {}).get('p50', 0) or 0),
       (st3['judge'] or {}).get('paper') is False and not ctl3,
       {'judge': st3['judge'], 'shoot': ctl3})
    ok('② 새까만 화면 — 사진 저장 없음', tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo") is False, '')
    tp.screenshot(path=os.path.join(OUT, 'rcam-real-negative-dark.png'))

    # ------------------------------------------------ ③ 새 프레임 → 곧바로 새 그림으로 판정
    sp.evaluate("() => window.__FRAME_SET__('paper')")
    judged, elj = wait_for(lambda: (tp.evaluate("() => window.__GNS_EXAM__.remote.state().judge") or {}).get('paper') is True, 12, 0.2)
    mj = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('③ 프레임이 바뀌면 곧바로 새 그림을 판정 (%.1f초)' % elj, bool(judged), round(elj, 1))
    ok('③ 판정 시각(analyzedTs)이 마지막 프리뷰 시각(pvTs)을 따라잡음',
       bool(mj['pvTs']) and mj['analyzedTs'] == mj['pvTs'], {'pvTs': mj['pvTs'], 'analyzedTs': mj['analyzedTs']})

    # ------------------------------------------------ ① 실사진 시험지 → 자동 촬영
    ok('① 실사진(살짝 흐린) 프레임을 시험지로 판정 (p50 %.0f · lvar %.0f · ink %.3f · sat %s)' % (
        (mj['metrics'] or {}).get('p50', 0), (mj['metrics'] or {}).get('lvar', 0),
        (mj['metrics'] or {}).get('ink', 0), (mj['metrics'] or {}).get('sat')),
       (mj['judge'] or {}).get('paper') is True and (mj['judge'] or {}).get('sharp') is True,
       {k: (mj['metrics'] or {}).get(k) for k in ('p50', 'std', 'edge', 'lvar', 'ink', 'sat')})
    tp.screenshot(path=os.path.join(OUT, 'rcam-real-paper.png'))

    t_start = time.time()
    shot1, el1 = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo") is True, 30, 0.5)
    ok('① 자동 스캔: 버튼 없이 1쪽이 자동 촬영됨 (%.1f초)' % (time.time() - t_start), bool(shot1), round(el1, 1))
    row1 = DB.get('gns-remote-cam-1', {}).get('students', {})
    ok('① 자동 스캔: 고화질(1600px) 촬영본이 행에 기록',
       isinstance(row1.get('img'), str) and row1['img'].startswith('data:image/jpeg') and len(row1['img']) > 50000,
       len(row1.get('img') or ''))
    dims, _ = wait_for(lambda: tp.evaluate("() => { const im = document.querySelector('#photoImg1'); return im && im.naturalWidth > 0 ? [im.naturalWidth, im.naturalHeight] : 0; }"), 6, 0.2)
    ok('① 자동 스캔: 저장 사진이 1400px 고화질', dims and abs(dims[0] - 1400) <= 8 and abs(dims[1] - 1050) <= 8, dims)
    nxt, _ = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.camera.state().slot") == 2, 6, 0.3)
    ok('① 자동 스캔: 1쪽 저장 후 2쪽(뒷면) 차례로 넘어감', bool(nxt),
       tp.evaluate("() => window.__GNS_EXAM__.camera.state().slot"))
    tp.screenshot(path=os.path.join(OUT, 'rcam-real-page1.png'))

    # 뒷면 — 1쪽을 빼면 같은 장 재촬영 방지가 풀리고, 새 장(2쪽)은 다시 자동 촬영
    sp.evaluate("() => window.__FRAME_SET__('desk')")
    reset, elr = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.remote.state().resetSeen") is True, 15, 0.4)
    ok('② 빈 책상 — 같은 장 재촬영 방지가 풀림', bool(reset), round(elr, 1))
    ok('② 빈 책상 — 2쪽 사진이 저장되지 않음',
       tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo2") is False, '')
    sp.evaluate("() => window.__FRAME_SET__('paper2')")
    shot2, el2 = wait_for(lambda: tp.evaluate("() => window.__GNS_EXAM__.entry(1).photo2") is True, 30, 0.5)
    ok('① 자동 스캔: 2쪽도 자동 촬영되어 슬롯 2에 저장 (%.1f초)' % el2, bool(shot2), round(el2, 1))
    dims2, _ = wait_for(lambda: tp.evaluate("() => { const im = document.querySelector('#photoImg1b'); return im && im.naturalWidth > 0 ? [im.naturalWidth, im.naturalHeight] : 0; }"), 6, 0.2)
    ok('① 자동 스캔: 2쪽 저장 사진 크기(1400x1050)', dims2 and abs(dims2[0] - 1400) <= 8 and abs(dims2[1] - 1050) <= 8, dims2)
    ok('① 2쪽까지 찍으면 촬영 화면이 닫힘',
       tp.evaluate("() => window.__GNS_EXAM__.camera.state().open") is False, '')
    tp.screenshot(path=os.path.join(OUT, 'rcam-real-done.png'))

    ok('콘솔 오류 0 (송출기)', len(errs) == 0, errs[:4])
    ok('콘솔 오류 0 (태블릿)', len(terr) == 0, terr[:4])
    phone.close(); tab.close(); b.close()

print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('  FAIL', r[0], r[2])
raise SystemExit(1 if bad else 0)
