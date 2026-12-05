#!/usr/bin/env python3
"""math-3d 시각 점검 — 학생 선택 · 다리 · 봉인 · 전체 체인"""
import os, json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/Gns-academy'
OUT = '/workspace/downloads'
PORT = 8812

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def serve():
    h = functools.partial(Q, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

STU = {"app": "x", "version": 4,
       "students": [{"id": "s1", "name": "김하늘", "grade": "m2",
                     "conquest": {"e4-place": {"c": True, "c2": True, "c3": True},
                                  "e5-frac": {"c": True}},
                     "exams": [], "statuses": {},
                     "avatar": {"hair": "bob", "color": "#3C9BD8", "acc": "cap"}}],
       "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 1800, "owned": {"newton": {"lv": 3, "star": 2}, "gauss": {"lv": 2, "star": 1}}}},
     "migrated": {"to": "s1", "from": "x", "at": 1}}

ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}

serve()
base = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                '--ignore-gpu-blocklist'], env=ENV)
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(base + 'math-3d.html', wait_until='domcontentloaded')
    pg.evaluate("""d => { localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg.goto(base + 'math-3d.html', wait_until='networkidle')
    pg.wait_for_timeout(2200)
    pg.evaluate("() => window.GNS_MAP.student('s1')")
    pg.wait_for_timeout(2500)
    print('bridges', json.dumps(pg.evaluate("() => window.GNS_MAP.bridges()"), ensure_ascii=False))
    print('walk', json.dumps(pg.evaluate("() => window.__GNS_WALK.info()"), ensure_ascii=False)[:700])
    pg.screenshot(path=os.path.join(OUT, 'zig-a-overview.png'))

    # 도시 하나로 들어가 다리·게이트를 가까이 본다
    pg.evaluate("() => window.GNS_MAP.tier('e4')")
    pg.wait_for_timeout(2000)
    pg.screenshot(path=os.path.join(OUT, 'zig-b-city-e4.png'))

    pg.evaluate("() => window.GNS_MAP.tier('all')")
    pg.wait_for_timeout(600)
    pg.evaluate("() => window.GNS_MAP.floorJump('elem')")
    pg.wait_for_timeout(2200)
    pg.screenshot(path=os.path.join(OUT, 'zig-d-band-elem.png'))

    # 전체 체인
    pg.evaluate("() => window.GNS_MAP.tier('all')")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => window.GNS_MAP.select('m3-quadfn')")
    pg.wait_for_timeout(2600)
    print('focus', json.dumps(pg.evaluate("() => window.GNS_MAP.focusInfo()"), ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, 'zig-c-chain.png'))
    pg.evaluate("() => window.GNS_MAP.tier('all')")
    pg.wait_for_timeout(900)
    pg.evaluate("() => window.GNS_MAP.bridgeView(0, 26)")
    pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, 'zig-e-bridge-close.png'))
    pg.evaluate("() => window.GNS_MAP.bridgeView(4, 24)")
    pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, 'zig-f-bridge-sealed.png'))
    print('errors', errs[:6])
    b.close()
