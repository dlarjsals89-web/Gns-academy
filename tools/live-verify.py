#!/usr/bin/env python3
"""라이브 배포 검증 — math-3d / coin-shop / world 200 + 신규 기능 + 필수 스크린샷"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = 'https://dlarjsals89-web.github.io/Gns-academy/'
OUT = '/workspace/downloads'
ENV = {'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
       'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
       'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
STU = {"app": "x", "version": 4, "students": [{"id": "s1", "name": "김하늘", "grade": "m2",
        "conquest": {"e4-place": {"c": True, "c2": True, "c3": True}, "e5-frac": {"c": True}},
        "exams": [], "statuses": {}, "avatar": {"hair": "bob", "color": "#3C9BD8", "acc": "cap"}}], "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 1420, "owned": {"newton": {"lv": 2, "star": 1}},
      "cosmetics": {"owned": {"crown": True, "hood": True}}}}, "migrated": {}}

res = []
def ok(n, c, d=''):
    res.append((n, bool(c), d)); print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))

def head(url):
    try:
        r = urllib.request.urlopen(url + '?cb=' + str(int(time.time())), timeout=20)
        return r.status, len(r.read())
    except Exception as e:
        return 'ERR', str(e)[:80]

# 1) 배포 대기 — 새 문자열이 실제로 올라올 때까지
for i in range(40):
    st, body = head(BASE + 'math-3d.html')
    if st == 200:
        try:
            txt = urllib.request.urlopen(BASE + 'math-3d.html?x=' + str(i), timeout=20).read().decode('utf-8', 'ignore')
        except Exception:
            txt = ''
        try:
            wtxt = urllib.request.urlopen(BASE + 'world.html?x=' + str(i), timeout=20).read().decode('utf-8', 'ignore')
        except Exception:
            wtxt = ''
        if 'BRIDGE_W' in txt and 'dirGames' in wtxt:
            print('deploy seen after', i, 'tries')
            break
    time.sleep(6)

for f in ['math-3d.html', 'coin-shop.html', 'world.html']:
    st, ln = head(BASE + f)
    ok('live 200 · ' + f, st == 200, '%s · %s bytes' % (st, ln))

# 2) 실제 화면
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env=ENV)

    # --- math-3d PC
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(BASE + 'math-3d.html', wait_until='domcontentloaded')
    pg.evaluate("""d => { localStorage.clear(); sessionStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg.goto(BASE + 'math-3d.html', wait_until='networkidle')
    pg.wait_for_timeout(3200)
    pg.evaluate("() => window.GNS_MAP.student('s1')")
    pg.wait_for_timeout(2500)
    info = pg.evaluate("""() => ({ b: window.GNS_MAP.bridges(), w: window.__GNS_WALK.info().count,
        pos: window.GNS_MAP.skyLayout().pos })""")
    xs = sorted(set(round(v['x']) for v in info['pos'].values()))
    ok('live math-3d: 지그재그 3열', len(xs) >= 3, xs)
    ok('live math-3d: 다리 12', len(info['b']) == 12, [x['a'] + '>' + x['b'] for x in info['b']][:4])
    ok('live math-3d: 봉인+열림', any(x['state'] == 'sealed' for x in info['b']) and any(x['state'] == 'open' for x in info['b']),
       [(x['a'], x['state']) for x in info['b']])
    ok('live math-3d: 산책 인원', info['w'] >= 2, info['w'])
    ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('live math-3d PC: 넘침 없음', ov['sw'] <= ov['cw'], ov)
    pg.screenshot(path=os.path.join(OUT, 'math3d-zigzag-live-pc.png'))
    # 전체 체인
    pg.evaluate("() => window.GNS_MAP.select('m3-quadfn')"); pg.wait_for_timeout(3000)
    fi = pg.evaluate("() => window.GNS_MAP.focusInfo()")
    ok('live math-3d: 전체 체인 빛기둥/아치', len(fi['set']) > 20 and fi['beams'] > 20 and fi['arcs'] > 10,
       {k: (len(fi[k]) if isinstance(fi[k], list) else fi[k]) for k in ('set', 'beams', 'arcs', 'labels')})
    pg.screenshot(path=os.path.join(OUT, 'math3d-chain-live-pc.png'))
    ok('live math-3d PC: 콘솔 에러 0', len(errs) == 0, errs[:4])
    c.close()

    # --- math-3d 모바일
    c2 = b.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR', is_mobile=True, has_touch=True, device_scale_factor=2)
    pg2 = c2.new_page(); e2 = []
    pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.goto(BASE + 'math-3d.html', wait_until='domcontentloaded')
    pg2.evaluate("""d => { localStorage.clear(); sessionStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg2.goto(BASE + 'math-3d.html', wait_until='networkidle'); pg2.wait_for_timeout(3200)
    pg2.evaluate("() => window.GNS_MAP.student('s1')"); pg2.wait_for_timeout(2000)
    ov2 = pg2.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('live math-3d 모바일: 넘침 없음', ov2['sw'] <= ov2['cw'], ov2)
    ok('live math-3d 모바일: 다리 12', len(pg2.evaluate("() => window.GNS_MAP.bridges()")) == 12)
    pg2.screenshot(path=os.path.join(OUT, 'math3d-zigzag-live-mobile.png'))
    ok('live math-3d 모바일: 에러 0', len(e2) == 0, e2[:3])
    c2.close()

    # --- coin-shop 라이브 (의상)
    c3 = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg3 = c3.new_page(); e3 = []
    pg3.on('pageerror', lambda e: e3.append(str(e)))
    pg3.on('console', lambda m: e3.append('console: ' + m.text) if m.type == 'error' else None)
    pg3.goto(BASE + 'coin-shop.html', wait_until='domcontentloaded')
    pg3.evaluate("""d => { localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg3.goto(BASE + 'coin-shop.html', wait_until='networkidle'); pg3.wait_for_timeout(1500)
    ok('live coin-shop: 옷장 8종', len(pg3.query_selector_all('#cosGrid .cos-card')) == 8)
    pg3.click('[data-cosbuy="wings"]'); pg3.wait_for_selector('#confirmVeil.open')
    pg3.click('#cfYes'); pg3.wait_for_timeout(800)
    ok('live coin-shop: 날개 구매·착용', pg3.evaluate("() => GNS_AVATAR.of('s1').cos").count('wings') == 1,
       pg3.evaluate("() => GNS_AVATAR.of('s1').cos"))
    pg3.screenshot(path=os.path.join(OUT, 'coin-shop-costumes.png'), full_page=True)
    ok('live coin-shop: 에러 0', len(e3) == 0, e3[:4])
    c3.close()

    # --- world 라이브 (원장님 게임 4종)
    c4 = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg4 = c4.new_page(); e4 = []
    pg4.on('pageerror', lambda e: e4.append(str(e)))
    pg4.goto(BASE + 'world.html', wait_until='domcontentloaded')
    pg4.evaluate("""d => { localStorage.clear(); sessionStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg4.goto(BASE + 'world.html', wait_until='networkidle'); pg4.wait_for_timeout(2600)
    st = pg4.evaluate("() => window.__world.dirGames()")
    ok('live world: 학생 화면 원장 카드 숨김', st['launcher'] is False and '시즌2' in st['seal'], st['seal'][:40])
    pg4.click('#unlockBtn'); pg4.wait_for_selector('#gpIn', timeout=8000)
    pg4.fill('#gpIn', '9393'); pg4.wait_for_timeout(1400)
    st2 = pg4.evaluate("() => window.__world.dirGames()")
    ok('live world: PIN 9393 → 원장 카드/칩', st2['launcher'] and st2['pill'], st2)
    pg4.click('#dirGamesBtn'); pg4.wait_for_timeout(700)
    ok('live world: 게임 4종 링크', pg4.evaluate("() => window.__world.dirGames().links") ==
       ['battle-proto.html', 'defense-proto.html', 'pet-proto.html', 'shop-proto.html'])
    pg4.screenshot(path=os.path.join(OUT, 'world-director-games.png'))
    for f in ['battle-proto.html', 'defense-proto.html', 'pet-proto.html', 'shop-proto.html']:
        s2, l2 = head(BASE + f)
        ok('live 게임 200 · ' + f, s2 == 200, s2)
    ok('live world: 에러 0', len(e4) == 0, e4[:3])
    c4.close()
    b.close()

print('%d/%d pass' % (sum(1 for r in res if r[1]), len(res)))
