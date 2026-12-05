#!/usr/bin/env python3
"""지그재그 섬 · 3D 다리 · 봉인 게이트 · 전체 체인 — 로컬 검증"""
import os, sys, json, subprocess, time, http.server, functools, threading, socketserver
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/Gns-academy'
OUT = '/workspace/downloads'
PORT = 8811

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def serve():
    h = functools.partial(Q, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

res = []
def ok(n, c, d=''):
    res.append((n, bool(c), d))
    print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))

STU = {"app": "x", "version": 4,
       "students": [{"id": "s1", "name": "김하늘", "grade": "m2", "conquest": {"e4-place": {"c": True, "c2": True, "c3": True}},
                     "exams": [], "statuses": {}, "avatar": {"hair": "bob", "color": "#3C9BD8", "acc": "cap"}}],
       "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 1800, "owned": {}}}, "migrated": {"to": "s1", "from": "x", "at": 1}}

def errs(page):
    out = []
    page.on('pageerror', lambda e: out.append('pageerror: ' + str(e)))
    page.on('console', lambda m: out.append('console: ' + m.text) if m.type == 'error' else None)
    return out

def run(w, h, tag, shopper=False):
    base = 'http://127.0.0.1:%d/' % PORT
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                              args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                    '--ignore-gpu-blocklist'],
                              env={'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
                                   'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
                                   'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'})
        c = b.new_context(viewport={"width": w, "height": h}, locale='ko-KR')
        pg = c.new_page(); e = errs(pg)
        pg.goto(base + 'math-3d.html', wait_until='domcontentloaded')
        pg.evaluate("""d => { localStorage.clear();
          localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
          localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
          localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
        pg.goto(base + 'math-3d.html', wait_until='networkidle')
        pg.wait_for_timeout(2600)

        info = pg.evaluate("""() => {
          const M = window.GNS_MAP; if (!M) return {no:1};
          const lay = M.skyLayout();
          const ids = Object.keys(lay.pos);
          return { ready: !!M.ready, ids: ids.length, pos: lay.pos,
                   bridges: M.bridges(),
                   walk: window.__GNS_WALK ? window.__GNS_WALK.info().count : -1 };
        }""")
        print(tag, json.dumps(info, ensure_ascii=False)[:900])
        ok(tag + ': ready', info.get('ready'))
        xs = sorted(set(round(v['x']) for v in info.get('pos', {}).values()))
        ok(tag + ': 지그재그 x 3열', len(xs) >= 3, xs)
        bs = info.get('bridges', [])
        ok(tag + ': 다리 12개', len(bs) == 12, [b['a'] + '>' + b['b'] for b in bs])
        ok(tag + ': 봉인/열림 상태 존재', any(b['state'] == 'sealed' for b in bs) and any(b['state'] == 'open' for b in bs),
           [(b['a'], b['state']) for b in bs])
        ok(tag + ': 다리 길이 10~130', all(10 < b['span'] < 130 for b in bs), [b['span'] for b in bs])
        ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
        ok(tag + ': 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
        ok(tag + ': 콘솔 에러 0', len(e) == 0, e[:5])
        pg.screenshot(path=os.path.join(OUT, 'math3d-zigzag-%s.png' % tag))
        c.close(); b.close()

serve()
run(1440, 900, 'pc')
run(390, 844, 'mobile')
print('\n'.join('OK   ' + r[0] for r in res if r[1]))
print('%d/%d pass' % (sum(1 for r in res if r[1]), len(res)))
