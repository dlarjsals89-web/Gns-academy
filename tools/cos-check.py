#!/usr/bin/env python3
"""코인 상점 옷장 → math-3d 반영 로컬 검증"""
import os, json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = '/workspace/downloads'; PORT = 8820
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
h = functools.partial(Q, directory=ROOT); socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
threading.Thread(target=srv.serve_forever, daemon=True).start()

STU = {"app": "x", "version": 4, "students": [{"id": "s1", "name": "김하늘", "grade": "m2",
        "conquest": {}, "exams": [], "statuses": {}, "avatar": {"hair": "bob", "color": "#3C9BD8", "acc": "cap"}}], "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 1800, "owned": {"newton": {"lv": 2, "star": 1}}}}, "migrated": {}}
ENV = {'LD_LIBRARY_PATH': '/workspace/tmp/deps/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/sysroot/usr/lib/x86_64-linux-gnu'}
CHROME = '/workspace/tmp/chrome/opt/google/chrome/chrome'

res = []
def ok(n, c, d=''):
    res.append((n, bool(c), d)); print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env=ENV)
    base = 'http://127.0.0.1:%d/' % PORT
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(base + 'coin-shop.html', wait_until='domcontentloaded')
    pg.evaluate("""d => { localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg.goto(base + 'coin-shop.html', wait_until='networkidle')
    pg.wait_for_timeout(1200)

    n = len(pg.query_selector_all('#cosGrid .cos-card'))
    ok('옷장: 소품 62종 진열', n == 62, n)
    ok('옷장: 보유 0 · 착용 0', pg.inner_text('#cosMeta').find('보유 0') >= 0, pg.inner_text('#cosMeta'))
    ok('옷장: 코인 1,800', pg.inner_text('#coinBal') == '1,800', pg.inner_text('#coinBal'))
    ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('옷장: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    pg.screenshot(path=os.path.join(OUT, 'coin-shop-costumes-before.png'), full_page=True)

    # 황금 왕관(380) 구매
    pg.click('[data-cosbuy="crown"]'); pg.wait_for_selector('#confirmVeil.open')
    pg.click('#cfYes'); pg.wait_for_timeout(700)
    ok('구매: 코인 1,800→1,420', pg.inner_text('#coinBal') == '1,420', pg.inner_text('#coinBal'))
    ok('구매: 보유 1 · 착용 1', ('보유 1' in pg.inner_text('#cosMeta')) and ('착용 1' in pg.inner_text('#cosMeta')), pg.inner_text('#cosMeta'))
    st = pg.evaluate("""() => { const av = GNS_AVATAR.of('s1'); return { cos: av.cos,
        owned: Object.keys(GNS_WALLET.cosmeticsOf('s1')), coins: GNS_WALLET.record('s1').coins }; }""")
    ok('구매: avatar.cos = crown', st['cos'] == ['crown'], st)
    ok('구매: 지갑 cosmetics.owned', st['owned'] == ['crown'], st['owned'])
    ok('구매: 지갑 코인 1420', st['coins'] == 1420, st['coins'])
    ok('옷장: 착용 중 배지', pg.query_selector('.cos-card[data-cos="crown"].on') is not None)

    # 해제 → 재착용
    pg.click('[data-coswear="crown"][data-on="0"]'); pg.wait_for_timeout(500)
    ok('해제: avatar.cos 비었음', pg.evaluate("() => GNS_AVATAR.of('s1').cos.length") == 0)
    pg.click('[data-coswear="crown"][data-on="1"]'); pg.wait_for_timeout(500)
    ok('재착용: crown', pg.evaluate("() => GNS_AVATAR.of('s1').cos") == ['crown'])
    # 다른 부위(의상)도 구매 — 머리는 그대로, 몸이 하나 더 겹쳐 입힌다
    pg.click('[data-cosbuy="hoodie"]'); pg.wait_for_selector('#confirmVeil.open'); pg.click('#cfYes'); pg.wait_for_timeout(600)
    ok('후드집업 구매 후 착용 2', pg.evaluate("() => GNS_AVATAR.of('s1').cos.length") == 2,
       pg.evaluate("() => GNS_AVATAR.of('s1').cos"))
    # 🆕 새로 늘어난 코스메틱(벚꽃 머리핀 100)도 같은 경로로 사고 입는지
    pg.click('[data-cosfilter="head"]'); pg.wait_for_timeout(300)
    pg.click('[data-cosbuy="hairpin_blossom"]'); pg.wait_for_selector('#confirmVeil.open')
    pg.click('#cfYes'); pg.wait_for_timeout(700)
    st2 = pg.evaluate("() => ({ cos: GNS_AVATAR.of('s1').cos, owned: Object.keys(GNS_WALLET.cosmeticsOf('s1')).sort(), coins: GNS_WALLET.record('s1').coins })")
    ok('신규 아이템: 벚꽃 머리핀 구매·착용', 'hairpin_blossom' in st2['owned'] and 'hairpin_blossom' in st2['cos'], st2)
    ok('신규 아이템: 머리 슬롯 교체 (왕관 빠짐)', 'crown' not in st2['cos'], st2['cos'])
    # 🎲 랜덤 코디 버튼 존재 + 눌러도 코인 그대로
    coins_before = st2['coins']
    pg.click('#cosRandom'); pg.wait_for_timeout(600)
    rnd = pg.evaluate("() => ({ coins: GNS_WALLET.record('s1').coins, save: !document.getElementById('cosSave').hidden })")
    ok('랜덤 코디: 버튼 동작·코인 불변', rnd['coins'] == coins_before, rnd)
    ok('랜덤 코디: 저장 버튼 노출', rnd['save'], rnd)
    ok('옷장 PC 콘솔 에러 0', len(errs) == 0, errs[:4])
    pg.screenshot(path=os.path.join(OUT, 'coin-shop-costumes.png'), full_page=True)

    # 모바일
    c2 = b.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR')
    pg2 = c2.new_page(); e2 = []
    pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.goto(base + 'coin-shop.html', wait_until='networkidle')
    pg2.evaluate("""d => { localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg2.goto(base + 'coin-shop.html', wait_until='networkidle'); pg2.wait_for_timeout(900)
    ov2 = pg2.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    ok('옷장 모바일: 가로 넘침 없음', ov2['sw'] <= ov2['cw'], ov2)
    ok('옷장 모바일: 카드 62', len(pg2.query_selector_all('#cosGrid .cos-card')) == 62)
    pg2.screenshot(path=os.path.join(OUT, 'coin-shop-costumes-mobile.png'), full_page=True)
    ok('옷장 모바일 에러 0', len(e2) == 0, e2[:3])

    # math-3d 반영 — 같은 저장소로 열어 산책 캐릭터에 반영되는지
    pg3 = c.new_page(); e3 = []
    pg3.on('pageerror', lambda e: e3.append(str(e)))
    pg3.goto(base + 'math-3d.html', wait_until='networkidle'); pg3.wait_for_timeout(1800)
    pg3.evaluate("() => window.GNS_MAP.student('s1')"); pg3.wait_for_timeout(1200)
    pg3.evaluate("() => window.__GNS_WALK.rebuild()"); pg3.wait_for_timeout(1200)
    w = pg3.evaluate("() => { const i = window.__GNS_WALK.info(); return { cos: (i.student&&i.student.avatar||{}).cos, n: i.count }; }")
    ok('math-3d: 산책 캐릭터에 cos 반영', 'hairpin_blossom' in (w.get('cos') or []), w)
    ok('math-3d: 산책 캐릭터 있음', w['n'] >= 2, w['n'])
    pg3.evaluate("() => window.GNS_MAP.tier('m2')"); pg3.wait_for_timeout(1200)
    pg3.evaluate("() => window.__GNS_WALK.rebuild()"); pg3.wait_for_timeout(1500)
    pg3.screenshot(path=os.path.join(OUT, 'math3d-costume-walk.png'))
    ok('math-3d: 콘솔 에러 0', len(e3) == 0, e3[:4])
    b.close()

print('%d/%d pass' % (sum(1 for r in res if r[1]), len(res)))
