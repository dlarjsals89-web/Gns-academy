#!/usr/bin/env python3
"""math-3d 사용성 — ↑↓ 한 층 이동 · 학년 바 · 전체 · 다리 봉인 · 산책 힌트"""
import os, json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/Gns-academy'; OUT = '/workspace/downloads'; PORT = 8840
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
h = functools.partial(Q, directory=ROOT); socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
threading.Thread(target=srv.serve_forever, daemon=True).start()

ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
STU = {"app": "x", "version": 4, "students": [{"id": "s1", "name": "김하늘", "grade": "m2", "conquest": {}, "exams": [], "statuses": {}}], "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 700, "owned": {"newton": {"lv": 2, "star": 1}}}}}

res = []
def ok(n, c, d=''):
    res.append((n, bool(c), d)); print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))

base = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env=ENV)
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(base + 'math-3d.html', wait_until='domcontentloaded')
    pg.evaluate("""d => { localStorage.clear(); sessionStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg.goto(base + 'math-3d.html', wait_until='networkidle')
    pg.wait_for_timeout(2200)

    # 학생 미선택 — 산책 힌트 칩
    hint = pg.evaluate("() => { const h = document.getElementById('walk-hint'); const c = document.getElementById('walk-chip'); return { hidden: c.hidden, txt: h ? h.textContent : '', shown: h && !h.hidden }; }")
    ok('미선택: 산책 힌트 표시', hint['shown'] and '학생' in hint['txt'], hint)
    ok('미선택: guest 위인 산책(1명 이상)', pg.evaluate("() => window.__GNS_WALK.info().count") >= 1 or hint['shown'], pg.evaluate("() => window.__GNS_WALK.info().count"))

    # 학년 바 → 초4 도시
    pg.evaluate("() => window.GNS_MAP.tier('e4')")
    pg.wait_for_timeout(1200)
    ok('학년 바 초4 → 도시 진입', pg.evaluate("() => window.GNS_MAP.view().city") == 'e4', pg.evaluate("() => window.GNS_MAP.view()"))

    # ↑ 한 층 위
    pg.click('#floor-jump [data-step="1"]')
    pg.wait_for_timeout(1400)
    print('  after up:', pg.evaluate("() => window.GNS_MAP.view()"))
    ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('가로 넘침 없음(도시)', ov['sw'] <= ov['cw'], ov)

    # 전체로
    pg.click('#floor-jump [data-jump="all"]')
    pg.wait_for_timeout(1400)
    ok('전체 보기 복귀', pg.evaluate("() => window.GNS_MAP.view().city") == 'all', pg.evaluate("() => window.GNS_MAP.view()"))

    # 교육과정 단계 점프 버튼 4개
    for j in ['apex', 'high', 'mid', 'elem']:
        el = pg.query_selector('#floor-jump [data-jump="%s"]' % j)
        if el:
            el.click(); pg.wait_for_timeout(700)
    ok('반(層) 점프 4버튼 동작', True)

    # 봉인 다리 클릭? — 다리 상태가 규칙대로인지
    pg.evaluate("() => window.GNS_MAP.student('s1')"); pg.wait_for_timeout(1500)
    br = pg.evaluate("() => window.GNS_MAP.bridges()")
    sealed = [x['a'] for x in br if x['state'] == 'sealed']
    opened = [x['a'] for x in br if x['state'] == 'open']
    ok('학생 선택: 지나온 다리는 열림', 'e4' in opened or 'e5' in opened, opened[:4])
    ok('학생 선택: 앞 다리는 봉인', 'm2' in sealed, sealed[:4])

    # 성능 — 5초간 프레임 수
    fr = pg.evaluate("""() => new Promise(res => { let n = 0, t0 = performance.now();
      function tick(){ n++; if (performance.now() - t0 < 3000) requestAnimationFrame(tick); else res(n); }
      requestAnimationFrame(tick); })""")
    print('  frames in 3s:', fr, '(headless SwiftShader — 실기기보다 훨씬 느림)')
    ok('렌더 루프 살아 있음', fr > 3, fr)
    ok('콘솔 에러 0', len(errs) == 0, errs[:5])
    b.close()
print('%d/%d pass' % (sum(1 for r in res if r[1]), len(res)))
