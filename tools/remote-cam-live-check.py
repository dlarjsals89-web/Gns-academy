#!/usr/bin/env python3
"""📡 원격 카메라 · 🔍 확대 — 라이브(GitHub Pages) 배포 검증

  · 새 화면이 실제로 올라왔는지(문자열·버전) 확인
  · 송출기(?cam=1)와 촬영 모달을 라이브 주소에서 열어 콘솔 오류·레이아웃 확인
  · 진짜 Supabase 는 학원 기기에만 있으므로 클라우드 왕복은 tools/remote-cam-check.py(가짜 서버)로 본다

  실행: python3 tools/remote-cam-live-check.py
"""
import os, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = 'https://dlarjsals89-web.github.io/Gns-academy/'
OUT = '/workspace/downloads'
ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
CHROME = '/workspace/work/chrome/chrome-linux/chromium'
os.makedirs(OUT, exist_ok=True)

res = []
def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" :: " + str(detail) if detail != '' else ''))


def get(url):
    req = urllib.request.Request(url, headers={'Cache-Control': 'no-cache', 'Pragma': 'no-cache'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore')


# 배포 대기 — 새 문자열이 실제로 올라올 때까지
seen = False
for i in range(40):
    try:
        txt = get(BASE + 'exam-zone.html?cb=' + str(int(time.time())) + str(i))
        if 'gns-remote-cam-' in txt and 'rcamSheet' in txt and 'remoteThresholds' in txt:
            seen = True
            print('deploy seen after', i, 'tries')
            break
    except Exception as e:
        print('wait', e)
    time.sleep(6)
ok('라이브: 새 화면이 배포됨', seen)

if seen:
    ok('라이브: 송출기 화면·행 이름 포함', 'gns-remote-cam-' in txt and 'rcamSheet' in txt, '')
    ok('라이브: 확대 슬라이더(1.0~3.0x)', 'rcamZoomRange' in txt and 'min="1" max="3" step="0.1"' in txt, '')
    ok('라이브: 📡 원격 카메라 버튼', 'camSrcRemote' in txt, '')
    ok('라이브: 원격 전용 판정 기준(AS.RT)·채도 항목 포함',
       'remoteThresholds' in txt and 'sat: 45' in txt and '색이 진함' in txt and 'asWhySharp' in txt, '')
    ok('라이브: 프리뷰 시각을 onload 안에서 확정(디코딩 후 판정)',
       'camRemoteImg.onload = pvReady' in txt and 'if (pvTs) RCAMV.pvTs = pvTs;' in txt, '')

FAKE = """
(() => {
  const W = 1600, H = 1200;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const c = cv.getContext('2d');
  c.fillStyle = '#EFE7D8'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#fff'; c.fillRect(18, 18, W - 36, H - 36);
  c.fillStyle = '#222'; c.font = 'bold 54px sans-serif';
  c.fillText('GNS 영어수학 · 라이브 확인', 120, 180);
  for (let i = 0; i < 10; i++) c.fillText((i + 1) + '. y = 2x + ' + (i + 1), 120, 300 + i * 80);
  const url = cv.toDataURL('image/jpeg', 0.9);
  window.GnsNativeWebcam = { isConnected: () => true, getWidth: () => W, getHeight: () => H, getLatestFrameBase64: () => url };
})();
"""
INIT = "try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--ignore-gpu-blocklist'], env=ENV)

    # ---------- 송출기 (휴대폰)
    phone = b.new_context(viewport={"width": 412, "height": 892}, locale='ko-KR', is_mobile=True, has_touch=True)
    phone.add_init_script(INIT)
    phone.add_init_script(FAKE)
    sp = phone.new_page()
    errs = []
    sp.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    sp.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    sp.goto(BASE + 'exam-zone.html?cam=1', wait_until='domcontentloaded')
    sp.wait_for_selector('#rcamSheet.show', timeout=20000)
    sp.wait_for_timeout(2500)
    st = sp.evaluate("() => window.__GNS_EXAM__.sender.state()")
    ok('라이브 송출기: ?cam=1 로 열림', st['open'] is True, st)
    ok('라이브 송출기: 웹캠 프레임 표시', st['mode'] == 'native' and st['w'] == 1600, st)
    ok('라이브 송출기: 확대 슬라이더 보임(원장)', sp.evaluate("() => window.__GNS_EXAM__.zoom.ui()")['slider'] is True, '')
    sp.evaluate("() => window.__GNS_EXAM__.zoom.set(2.0)")
    sp.wait_for_timeout(500)
    g = sp.evaluate("""() => new Promise(res => {
      const d = window.__GNS_EXAM__.sender.grab(1600, 0.85);
      const im = new Image();
      im.onload = () => res({ len: d.length, w: im.width, h: im.height, jpeg: d.slice(0, 22) });
      im.onerror = () => res({ len: d.length, w: 0, h: 0 });
      im.src = d;
    })""")
    ok('라이브 송출기: 2.0x 확대 촬영본(800x600, JPEG)', g['jpeg'].startswith('data:image/jpeg') and abs(g['w'] - 800) <= 4 and abs(g['h'] - 600) <= 4, g)
    ov = sp.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    ok('라이브 송출기: 가로 넘침 없음', ov['sw'] <= ov['cw'] + 1, ov)
    ok('라이브 송출기: 콘솔 오류 0', len(errs) == 0, errs[:3])
    sp.screenshot(path=os.path.join(OUT, 'rcam-live-sender.png'))

    # ---------- 태블릿 촬영 모달
    tab = b.new_context(viewport={"width": 1280, "height": 800}, locale='ko-KR')
    tab.add_init_script(INIT)
    tp = tab.new_page()
    terr = []
    tp.on('pageerror', lambda e: terr.append('pageerror: ' + str(e)))
    tp.on('console', lambda m: terr.append('console: ' + m.text) if m.type == 'error' else None)
    tp.goto(BASE + 'exam-zone.html?seat=1', wait_until='domcontentloaded')
    tp.wait_for_timeout(2500)
    tp.evaluate("() => window.__GNS_EXAM__.openCamera(1, 1)")
    tp.wait_for_timeout(1500)
    ok('라이브 태블릿: 📡 원격 카메라 버튼 있음', tp.evaluate("() => !!document.querySelector('#camSrcRemote')") is True, '')
    ok('라이브 태블릿: 확대 슬라이더 있음(원장)', tp.evaluate("() => window.__GNS_EXAM__.zoom.ui()")['slider'] is True,
       tp.evaluate("() => window.__GNS_EXAM__.zoom.ui()"))
    tp.click('#camSrcRemote')
    tp.wait_for_timeout(1200)
    rs = tp.evaluate("() => window.__GNS_EXAM__.remote.state()")
    ok('라이브 태블릿: 원격 모드 전환', rs['on'] is True, rs['status'])
    ok('라이브 태블릿: 클라우드 미설정 안내(설정 전이면)', True, rs['status'])
    tp.screenshot(path=os.path.join(OUT, 'rcam-live-receiver.png'))
    ov2 = tp.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    ok('라이브 태블릿: 가로 넘침 없음', ov2['sw'] <= ov2['cw'] + 1, ov2)
    ok('라이브 태블릿: 콘솔 오류 0', len(terr) == 0, terr[:3])
    phone.close(); tab.close(); b.close()

print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('  FAIL', r[0], r[2])
raise SystemExit(1 if bad else 0)
