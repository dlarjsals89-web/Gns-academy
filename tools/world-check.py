#!/usr/bin/env python3
"""world.html — 학생 화면 봉인 유지 / PIN 9393 해제 시 게임 4종 오픈 검증"""
import os, json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/Gns-academy'; OUT = '/workspace/downloads'; PORT = 8830
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
h = functools.partial(Q, directory=ROOT); socketserver.TCPServer.allow_reuse_address = True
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

base = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env=ENV)
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(base + 'world.html', wait_until='domcontentloaded')
    pg.evaluate("""d => { localStorage.clear(); sessionStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg.goto(base + 'world.html', wait_until='networkidle')
    pg.wait_for_timeout(2500)

    st = pg.evaluate("() => window.__world.dirGames()")
    ok('학생 화면: 원장 카드 숨김', st['launcher'] is False, st)
    ok('학생 화면: 상단 칩 숨김', st['pill'] is False)
    ok('학생 화면: 배틀·디펜스 봉인 유지', '시즌2' in st['seal'], st['seal'][:60])
    bl = pg.query_selector('#dirList a[href="battle-proto.html"]')
    ok('학생 화면: 배틀 링크 숨김', (bl is None) or (not bl.is_visible()), bl is not None)
    ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('학생 화면: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    pg.screenshot(path=os.path.join(OUT, 'world-student-sealed-check.png'))

    # PIN 9393 으로 원장 모드
    pg.click('#unlockBtn')
    pg.wait_for_selector('#gpIn', timeout=6000)
    pg.fill('#gpIn', '9393')
    pg.wait_for_timeout(1200)
    st2 = pg.evaluate("() => window.__world.dirGames()")
    ok('PIN 9393: 원장 모드', st2['admin'] is True, st2)
    ok('PIN 9393: 원장 카드 표시', st2['launcher'] is True)
    ok('PIN 9393: 상단 칩 표시', st2['pill'] is True)
    ok('PIN 9393: 링크 4종', st2['links'] == ['battle-proto.html', 'defense-proto.html', 'pet-proto.html', 'shop-proto.html'], st2['links'])

    pg.click('#dirGamesBtn'); pg.wait_for_timeout(500)
    st3 = pg.evaluate("() => window.__world.dirGames()")
    ok('원장 카드 클릭: 4종 목록 열림', st3['listOpen'] is True)
    ok('목록 링크 이동 가능(visible)', pg.query_selector('#dirList a[href="battle-proto.html"]').is_visible())
    pg.screenshot(path=os.path.join(OUT, 'world-director-games.png'))

    # 실제 이동 확인
    pg.click('#dirList a[href="battle-proto.html"]')
    pg.wait_for_url('**/battle-proto.html', timeout=15000)
    ok('배틀 프로토 이동', 'battle-proto' in pg.url, pg.url)
    pg.go_back(); pg.wait_for_timeout(2000)
    pg.click('#dirPill'); pg.wait_for_timeout(500)
    ok('상단 칩: 모달 열림', pg.evaluate("() => window.__world.dirGames().modal") is True)
    ok('모달: 4종 링크', len(pg.query_selector_all('#dirModal .dir-big a')) == 4)
    ok('world 콘솔 에러 0', len(errs) == 0, errs[:5])

    # 모바일
    c2 = b.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR')
    pg2 = c2.new_page(); e2 = []
    pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.goto(base + 'world.html', wait_until='networkidle'); pg2.wait_for_timeout(1800)
    pg2.evaluate("() => sessionStorage.setItem('gns-admin-session', String(Date.now()))")
    pg2.reload(wait_until='networkidle'); pg2.wait_for_timeout(2000)
    st4 = pg2.evaluate("() => window.__world.dirGames()")
    ok('모바일: 원장 카드 표시(세션)', st4['launcher'] is True, st4)
    ov2 = pg2.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('모바일: 가로 넘침 없음', ov2['sw'] <= ov2['cw'], ov2)
    pg2.screenshot(path=os.path.join(OUT, 'world-director-games-mobile.png'), full_page=True)
    ok('모바일 에러 0', len(e2) == 0, e2[:3])
    b.close()

print('%d/%d pass' % (sum(1 for r in res if r[1]), len(res)))
