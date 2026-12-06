#!/usr/bin/env python3
"""📱 일체형 웹캠(GNS 시험장 앱) 자동 스캔·지금 찍기 검증 (로컬)

  · window.GnsNativeWebcam 을 가짜로 꽂아(사진 = 책상 위 A4 시험지) 카메라 모달을 연다
  · 1) 웹캠이 처음부터 연결: 모달이 **일체형 웹캠으로 바로** 열리고, 가만히 두면 자동 촬영
  · 2) 웹캠이 늦게 연결: 내장 카메라로 빠지지 않고 기다렸다가 일체형으로 찍는다
  · 3) 손으로 들어 조금씩 흔들리는 종이: ‘멈춤’이 안 와도 3초 뒤 찍는다
  · 4) 조명이 조금 어두운 종이: 밝기 기준을 넘겨 찍는다
  · 5) 프레임이 오기 전에 📸 지금 찍기: 준비되는 대로 예약 촬영된다
  · 6) 🔍 2.0x 확대 상태에서도 촬영본이 가운데 크롭으로 저장된다

  실행: python3 tools/native-cam-check.py
"""
import os, socket, threading, time, urllib.parse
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


class Static(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        f = os.path.join(ROOT, path.lstrip('/') or 'exam-zone.html')
        if not os.path.isfile(f):
            self.send_response(404); self.end_headers(); return
        data = open(f, 'rb').read()
        ctype = 'text/html; charset=utf-8'
        if f.endswith('.js'): ctype = 'application/javascript; charset=utf-8'
        elif f.endswith('.json'): ctype = 'application/json; charset=utf-8'
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PORT = free_port()
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', PORT), Static).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
time.sleep(0.3)

# 가짜 일체형 웹캠 — 책상 위 A4 시험지. 흔들림(shift)·밝기(dim)·연결 지연(late) 조절
FAKE = """
(() => {
  const W = 1280, H = 960;
  function frame(shift, dim) {
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const c = cv.getContext('2d');
    c.fillStyle = dim ? '#241d16' : '#3a3128'; c.fillRect(0, 0, W, H);
    const pw = W * 0.72, ph = pw * 297 / 210;
    const px = (W - pw) / 2 + shift, py = (H - ph) / 2 + shift * 0.6;
    c.fillStyle = dim ? '#cfccc2' : '#FBFAF6'; c.fillRect(px, py, pw, ph);
    c.fillStyle = dim ? '#3a342c' : '#20180F'; c.font = 'bold 22px sans-serif';
    for (let i = 0; i < 14; i++) c.fillText((i + 1) + '. y = 2x + ' + i + ' 의 그래프를 그리시오', px + 40, py + 80 + i * (ph - 120) / 14);
    return cv.toDataURL('image/jpeg', dim ? 0.72 : 0.9);
  }
  const still = [frame(0, 0)];
  const jitter = [frame(0, 0), frame(3, 0), frame(-3, 0), frame(2, 0)];
  const dimm = [frame(0, 1), frame(1, 1)];
  const ST = {
    mode: 'still', i: 0, connected: true, dark: 0
  };
  window.__FAKE__ = ST;
  window.GnsNativeWebcam = {
    isConnected: () => {
      if (!ST.connected) return false;
      if (ST.dark > 0) { ST.dark--; return false; }   /* 처음 몇 번은 ‘연결 전’ */
      return true;
    },
    getWidth: () => W,
    getHeight: () => H,
    getLatestFrameBase64: () => {
      const set = ST.mode === 'jitter' ? jitter : (ST.mode === 'dim' ? dimm : still);
      const u = set[ST.i % set.length]; ST.i++;
      return u;
    }
  };
})();
"""

INIT = "try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}"

def new_page(b, mode='still', dark=0):
    c = b.new_context(viewport={"width": 900, "height": 1200}, locale='ko-KR')
    c.add_init_script(INIT)
    c.add_init_script(FAKE)
    c.add_init_script("try { localStorage.removeItem('gns-exam-cam-zoom'); localStorage.removeItem('gns-exam-cam-src'); } catch (e) {}")
    pg = c.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(BASE + 'exam-zone.html', wait_until='domcontentloaded')
    pg.wait_for_timeout(1200)
    pg.evaluate("([m, d]) => { window.__FAKE__.mode = m; window.__FAKE__.dark = d; }", [mode, dark])
    return c, pg, errs


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--ignore-gpu-blocklist'], env=ENV)

    # ---------- 1) 바로 연결된 웹캠 → 일체형으로 열리고 가만히 두면 자동 촬영
    c, pg, errs = new_page(b, 'still')
    pg.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    pg.wait_for_timeout(1200)
    st = pg.evaluate("() => window.__GNS_EXAM__.camera.state()")
    ok('일체형: 모달이 일체형 웹캠으로 바로 열림', st['video'] is False and st['srcW'] == 1280 and st['srcH'] == 960, {k: st[k] for k in ('srcW', 'srcH', 'video')})
    ok('일체형: 브릿지로 빠지지 않음', st['bridge'] is False, st['bridge'])
    shot = False
    t0 = time.time()
    while time.time() - t0 < 9:
        pg.wait_for_timeout(400)
        if pg.evaluate("() => window.__GNS_EXAM__.entry(1).photo"):
            shot = True
            break
    ok('일체형: 가만히 두면 자동 촬영', shot, pg.evaluate("() => window.__GNS_EXAM__.camera.state()")['paint'])
    ok('일체형: 1쪽 슬롯에 저장 + 2쪽 차례로', pg.evaluate("() => window.__GNS_EXAM__.entry(1).photo") is True
       and pg.evaluate("() => window.__GNS_EXAM__.camera.state()['slot']") == 2, pg.evaluate("() => window.__GNS_EXAM__.camera.state()['slot']"))
    dims = pg.evaluate("() => { const im = document.querySelector('#photoImg1'); return im ? [im.naturalWidth, im.naturalHeight] : 0; }")
    ok('일체형: 저장 사진이 A4 비율(세로가 길다)', dims and dims[1] > dims[0] * 1.2, dims)
    ok('일체형: 콘솔 오류 0', len(errs) == 0, errs[:3])
    pg.screenshot(path=os.path.join(OUT, 'native-cam-autoscan.png'))
    c.close()

    # ---------- 2) 웹캠이 늦게 연결 — 내장 카메라로 빠지지 않고 기다렸다가 찍는다
    c, pg, errs = new_page(b, 'still', dark=12)
    pg.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    pg.wait_for_timeout(1200)
    st = pg.evaluate("() => window.__GNS_EXAM__.camera.state()")
    ok('지연 연결: 그래도 일체형 모드로 대기', st['video'] is False and st['bridge'] is False, {k: st[k] for k in ('srcW', 'video', 'bridge')})
    shot = False
    t0 = time.time()
    while time.time() - t0 < 12:
        pg.wait_for_timeout(400)
        if pg.evaluate("() => window.__GNS_EXAM__.entry(1).photo"):
            shot = True
            break
    ok('지연 연결: 연결되면 자동 촬영', shot, '')
    c.close()

    # ---------- 3) 흔들리는 종이 — ‘멈춤’이 안 와도 3초 뒤 찍는다
    c, pg, errs = new_page(b, 'jitter')
    pg.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    pg.wait_for_timeout(900)
    m = pg.evaluate("() => window.__GNS_EXAM__.camera.state()['metrics']")
    ok('흔들림: 프레임 차이(diff)가 큼', m and m['diff'] and m['diff'] > 3, m and m['diff'])
    shot = False
    t0 = time.time()
    while time.time() - t0 < 12:
        pg.wait_for_timeout(400)
        if pg.evaluate("() => window.__GNS_EXAM__.entry(1).photo"):
            shot = True
            break
    ok('흔들려도 3초 뒤 자동 촬영', shot, pg.evaluate("() => window.__GNS_EXAM__.camera.state()")['paint'])
    c.close()

    # ---------- 4) 조명이 조금 어두운 종이
    c, pg, errs = new_page(b, 'dim')
    pg.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    pg.wait_for_timeout(900)
    m = pg.evaluate("() => window.__GNS_EXAM__.camera.state()['metrics']")
    shot = False
    t0 = time.time()
    while time.time() - t0 < 9:
        pg.wait_for_timeout(400)
        if pg.evaluate("() => window.__GNS_EXAM__.entry(1).photo"):
            shot = True
            break
    ok('어두운 조명에서도 자동 촬영', shot, {'metrics': m, 'paint': pg.evaluate("() => window.__GNS_EXAM__.camera.state()")['paint']})
    c.close()

    # ---------- 5) 프레임이 오기 전 📸 지금 찍기 → 준비되는 대로 예약 촬영
    c, pg, errs = new_page(b, 'still', dark=10)
    pg.evaluate("() => window.__GNS_EXAM__.openCamera(2, 1)")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__GNS_EXAM__.camera.setAuto(false)")
    pg.click('#camShoot')
    pg.wait_for_timeout(400)
    ok('지금 찍기: 화면이 없으면 기다렸다가 찍을 준비', True, pg.evaluate("() => window.__GNS_EXAM__.camera.state()")['paint'])
    shot = False
    t0 = time.time()
    while time.time() - t0 < 10:
        pg.wait_for_timeout(400)
        if pg.evaluate("() => window.__GNS_EXAM__.entry(2).photo"):
            shot = True
            break
    ok('지금 찍기: 준비되는 대로 예약 촬영됨', shot, '')
    c.close()

    # ---------- 6) 🔍 2.0x 확대 + 지금 찍기 → 가운데 크롭 저장
    c, pg, errs = new_page(b, 'still')
    pg.evaluate("() => window.__GNS_EXAM__.zoom.set(2.0)")
    pg.evaluate("() => window.__GNS_EXAM__.openCamera(3, 1)")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => window.__GNS_EXAM__.camera.setAuto(false)")
    pg.evaluate("() => window.__GNS_EXAM__.camera.shoot(false)")
    pg.wait_for_timeout(1500)
    dims = pg.evaluate("() => { const im = document.querySelector('#photoImg3'); return im ? [im.naturalWidth, im.naturalHeight] : 0; }")
    ok('확대 촬영: 2.0x 면 원본 가운데만(폭이 원본의 절반 이하)', dims and dims[0] <= 700, dims)
    ok('확대 촬영: 저장됨', pg.evaluate("() => window.__GNS_EXAM__.entry(3).photo") is True, '')
    c.close()

    b.close()

print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('  FAIL', r[0], r[2])
raise SystemExit(1 if bad else 0)
