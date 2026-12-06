#!/usr/bin/env python3
"""world.html — 진도표 보드: 확대·축소 없음 / 큰 글씨 / 세로 스크롤 검증 + 스크린샷

PC 1280x800 · 태블릿 800x1280 · 모바일 390x844
 - 줌 UI(＋ / － / %) 없음, Ctrl+휠·핀치로 배율 안 변함
 - 보드 가로 넘침 0 (전체 문서·보드 모두)
 - 보드 세로 스크롤 가능(스크롤 높이 > 보이는 높이)
 - 노드 반지름·글자 크기·학년 라벨 크기
 - 콘솔 오류 0
"""
import os, json, functools, threading, socketserver, http.server, sys
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/Gns-academy'
OUT = '/workspace/downloads'
PORT = 8861
TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
h = functools.partial(Q, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
threading.Thread(target=srv.serve_forever, daemon=True).start()

STU = {"app": "x", "version": 4, "students": [{"id": "s1", "name": "김하늘", "grade": "m2",
        "conquest": {}, "exams": [], "statuses": {}}], "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 900, "owned": {}}}}
ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}

res = []
def ok(n, c, d=''):
    res.append((n, bool(c), d)); print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))

VIEWS = [
    ('pc', 1280, 800),
    ('tablet', 800, 1280),
    ('mobile', 390, 844),
]

base = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
                          env=ENV)
    for name, vw, vh in VIEWS:
        c = b.new_context(viewport={"width": vw, "height": vh}, locale='ko-KR',
                          device_scale_factor=2 if name == 'mobile' else 1,
                          is_mobile=(name == 'mobile'), has_touch=(name != 'pc'))
        pg = c.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.goto(base + 'world.html', wait_until='domcontentloaded')
        pg.evaluate("""d => { localStorage.clear(); sessionStorage.clear();
          localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
          localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
          localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
        pg.goto(base + 'world.html', wait_until='networkidle')
        pg.wait_for_timeout(2200)

        m = pg.evaluate("""() => {
          const bd = document.getElementById('board'), cv = document.getElementById('world');
          const wr = document.getElementById('mapWrap').getBoundingClientRect();
          const info = window.GNS_WORLD ? window.GNS_WORLD.mapInfo() : null;
          const lay = window.GNS_WORLD ? window.GNS_WORLD.layout() : null;
          return {
            docW: document.documentElement.scrollWidth, docCw: document.documentElement.clientWidth,
            boardW: bd.clientWidth, boardScrollW: bd.scrollWidth, boardH: bd.clientHeight,
            boardScrollH: bd.scrollHeight, boardScrollTop: bd.scrollTop,
            canvasW: cv.clientWidth, canvasH: cv.clientHeight,
            canvasLeft: cv.getBoundingClientRect().left - bd.getBoundingClientRect().left,
            canvasRight: cv.getBoundingClientRect().right - bd.getBoundingClientRect().right,
            wrap: {x: wr.x, y: wr.y, w: wr.width, h: wr.height},
            zoomUI: !!document.querySelector('.zoombar'),
            zoomPct: (document.getElementById('zoomPct') || {}).textContent || null,
            info: info, layout: lay,
            hint: (document.querySelector('.map-hint') || {}).textContent || ''
          };
        }""")
        print('\n=== %s %dx%d ===' % (name, vw, vh))
        print(json.dumps({k: v for k, v in m.items() if k not in ('info', 'layout')}, ensure_ascii=False))
        print('layout:', json.dumps(m.get('layout'), ensure_ascii=False)[:400])
        if m.get('info'):
            i = m['info']; print('cam:', json.dumps(i.get('cam'), ensure_ascii=False), 'zoom:', i.get('zoom'),
                                 'board:', json.dumps(i.get('board'), ensure_ascii=False))

        ok('%s: 줌 UI 없음' % name, not m['zoomUI'], m['zoomPct'])
        ok('%s: 문서 가로 넘침 0' % name, m['docW'] <= m['docCw'], {'sw': m['docW'], 'cw': m['docCw']})
        ok('%s: 보드 가로 넘침 0' % name, m['boardScrollW'] <= m['boardW'] + 1,
           {'sw': m['boardScrollW'], 'w': m['boardW']})
        ok('%s: 보드 세로 스크롤 가능' % name, m['boardScrollH'] > m['boardH'] + 40,
           {'sh': m['boardScrollH'], 'h': m['boardH']})

        # 스크롤 내려서 아래쪽 학년 확인
        pg.evaluate("() => { const b = document.getElementById('board'); b.scrollTop = b.scrollHeight; }")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, 'world-scroll-%s-%s-bottom.png' % (TAG, name)))
        pg.evaluate("() => { const b = document.getElementById('board'); b.scrollTop = 0; }")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, 'world-scroll-%s-%s.png' % (TAG, name)))
        # 보드만 잘라서 한 장 더 (글씨 확인용)
        wrap = m['wrap']
        pg.screenshot(path=os.path.join(OUT, 'world-scroll-%s-%s-board.png' % (TAG, name)),
                      clip={'x': max(0, wrap['x']), 'y': max(0, wrap['y']),
                            'width': min(wrap['w'], vw - max(0, wrap['x'])),
                            'height': max(80, min(wrap['h'], vh - max(0, wrap['y'])))})

        # Ctrl+휠 로 배율이 변하지 않는지 (PC)
        if name == 'pc':
            before = pg.evaluate("() => window.GNS_WORLD.mapInfo().cam.scale")
            pg.mouse.move(700, 500)
            pg.keyboard.down('Control'); pg.mouse.wheel(0, -300); pg.keyboard.up('Control')
            pg.wait_for_timeout(400)
            after = pg.evaluate("() => window.GNS_WORLD.mapInfo().cam.scale")
            ok('PC: Ctrl+휠 확대 없음', abs(after - before) < 0.001, {'before': before, 'after': after})
            # 단원 클릭 → 상세 시트
            node = pg.evaluate("""() => {
              const n = (window.GNS_WORLD.nodes() || []).find(x => x.kind === 'unit');
              return n ? n.id : null; }""")
            if node:
                r = pg.evaluate("""() => window.GNS_WORLD.openUnit(%s)""" % json.dumps(node))
                pg.wait_for_timeout(700)
                opened = pg.evaluate("() => { const s = document.getElementById('unitSheet'); return s && s.classList.contains('open'); }")
                ok('PC: 단원 클릭 → 상세 열림', r and opened, {'id': node, 'open': opened})
                pg.evaluate("() => window.GNS_WORLD.closePanel()")

        # 휠 스크롤 — 실제로 위아래로 내려가는지 (상세 시트가 닫힌 뒤)
        pg.wait_for_timeout(900)
        pg.evaluate("() => { const w = document.getElementById('mapWrap'); w.scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(400)
        wr = pg.evaluate("() => { const r = document.getElementById('mapWrap').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width }; }")
        pg.mouse.move(wr['x'] + wr['w'] / 2, wr['y'] + 80)
        pg.mouse.wheel(0, 420)
        pg.wait_for_timeout(500)
        st1 = pg.evaluate("() => document.getElementById('board').scrollTop")
        ok('%s: 휠로 아래로 스크롤' % name, st1 > 100, {'scrollTop': st1})
        pg.evaluate("() => { const b = document.getElementById('board'); b.scrollTop = 0; }")
        pg.wait_for_timeout(400)

        # STAGE 2·3·4 — 가로 넘침 0 · 세로 스크롤 유지 · 콘솔 에러 0
        for sg in (2, 3, 4):
            pg.evaluate("n => window.GNS_WORLD.setStage(n)", sg)
            pg.wait_for_timeout(900)
            sm = pg.evaluate("""() => { const b = document.getElementById('board'), c = document.getElementById('world');
              return {sw: b.scrollWidth, w: b.clientWidth, sh: b.scrollHeight, h: b.clientHeight, cw: c.clientWidth}; }""")
            ok('%s: STAGE %d 가로 넘침 0' % (name, sg), sm['sw'] <= sm['w'] + 1, sm)
            if sg < 4:
                ok('%s: STAGE %d 세로 스크롤' % (name, sg), sm['sh'] > sm['h'] + 40, sm)
            pg.screenshot(path=os.path.join(OUT, 'world-scroll-%s-%s-stage%d.png' % (TAG, name, sg)))
        pg.evaluate("() => window.GNS_WORLD.setStage(1)")
        pg.wait_for_timeout(900)

        # 단원 상세(바텀시트) 열기·닫기
        node = pg.evaluate("""() => { const n = (window.GNS_WORLD.nodes() || []).find(x => x.kind === 'unit'); return n ? n.id : null; }""")
        if node:
            pg.evaluate("id => window.GNS_WORLD.openUnit(id)", node)
            pg.wait_for_timeout(800)
            opened = pg.evaluate("() => document.getElementById('unitSheet').classList.contains('open')")
            ok('%s: 단원 상세 열림' % name, opened, node)
            pg.screenshot(path=os.path.join(OUT, 'world-scroll-%s-%s-unit.png' % (TAG, name)))
            pg.evaluate("() => window.GNS_WORLD.closePanel()")
            pg.wait_for_timeout(400)

        ok('%s: 콘솔 오류 0' % name, not errs, errs[:4])
        c.close()
    b.close()

bad = [r for r in res if not r[1]]
print('\n==== %d checks · %d fail ====' % (len(res), len(bad)))
for n, c, d in bad:
    print('FAIL', n, d)
