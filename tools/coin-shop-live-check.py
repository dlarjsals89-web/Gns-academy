#!/usr/bin/env python3
"""배포본(라이브) 검증 — coin-shop / world / exam-zone 실제 GitHub Pages 주소"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = 'https://dlarjsals89-web.github.io/Gns-academy/'
OUT = '/workspace/downloads'
STU = {"app": "x", "version": 4,
       "students": [{"id": "s1", "name": "샘플 학생", "grade": "m2", "conquest": {}, "exams": [], "statuses": {}}],
       "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 1250, "owned": {},
     "def": {"cleared": {}, "chapter": 1, "diff": "normal"}, "updated": 1}},
     "migrated": {"to": "s1", "from": "x", "at": 1}}

res = []
def ok(n, c, d=''):
    res.append((n, bool(c), d))
    print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))

def seed(page):
    page.goto(BASE + 'coin-shop.html', wait_until='domcontentloaded')
    page.evaluate("""d => { localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})

def errs(page):
    out = []
    page.on('pageerror', lambda e: out.append('pageerror: ' + str(e)))
    page.on('console', lambda m: out.append('console: ' + m.text) if m.type == 'error' else None)
    return out

def ov(page):
    return page.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                          args=['--no-sandbox', '--disable-dev-shm-usage'],
                          env={'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib'})

    # 라이브 · PC
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); e = errs(pg)
    seed(pg)
    pg.goto(BASE + 'coin-shop.html', wait_until='networkidle'); pg.wait_for_timeout(900)
    ok('live shop: 1,250 코인', pg.inner_text('#coinBal') == '1,250', pg.inner_text('#coinBal'))
    ok('live shop: 상품 8종', len(pg.query_selector_all('#itemGrid .card')) == 8, len(pg.query_selector_all('#itemGrid .card')))
    ok('live shop: 가로 넘침 없음', ov(pg)['sw'] <= ov(pg)['cw'], ov(pg))
    pg.screenshot(path=os.path.join(OUT, 'coin-shop-pc.png'), full_page=True)
    pg.click('button[data-buy="candy"]'); pg.wait_for_selector('#confirmVeil.open')
    pg.click('#cfYes'); pg.wait_for_timeout(500)
    ok('live shop: 교환 후 1,200', pg.inner_text('#coinBal') == '1,200', pg.inner_text('#coinBal'))
    ok('live shop: 교환권 대기', '원장님 지급 대기' in pg.inner_text('#myOrders'), pg.inner_text('#myOrders').replace('\n', ' | ')[:90])
    pg.click('#adminBtn'); pg.wait_for_selector('#gpIn', timeout=5000)
    pg.fill('#gpIn', '9393'); pg.wait_for_timeout(700)
    ok('live shop: 원장님 PIN 관리', pg.is_visible('#adminPanel'), True)
    pg.click('#admBody .abtn.ok'); pg.wait_for_timeout(400)
    ok('live shop: 지급 완료', '지급 완료' in pg.inner_text('#myOrders'), pg.inner_text('#myOrders').replace('\n', ' | ')[:90])
    ok('live shop PC: 콘솔 에러 0', len(e) == 0, e[:4])
    c.close()

    # 라이브 · 모바일
    c = b.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR', is_mobile=True,
                      has_touch=True, device_scale_factor=2)
    pg = c.new_page(); e = errs(pg)
    seed(pg)
    pg.goto(BASE + 'coin-shop.html', wait_until='networkidle'); pg.wait_for_timeout(800)
    ok('live MO shop: 가로 넘침 없음', ov(pg)['sw'] <= ov(pg)['cw'], ov(pg))
    pg.screenshot(path=os.path.join(OUT, 'coin-shop-mobile.png'), full_page=True)
    ok('live MO shop: 콘솔 에러 0', len(e) == 0, e[:4])
    c.close()

    # 라이브 · world
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); e = errs(pg)
    seed(pg)
    pg.goto(BASE + 'world.html', wait_until='networkidle'); pg.wait_for_timeout(1400)
    hrefs = pg.eval_on_selector_all('a', "els => els.map(x => x.getAttribute('href'))")
    bad = [h for h in hrefs if h and any(g in h for g in ('battle-proto', 'defense-proto', 'pet-proto', 'shop-proto'))]
    ok('live world: 봉인 게임 링크 0', len(bad) == 0, bad)
    tabs = [t.strip() for t in pg.eval_on_selector_all('#gnsTabs a', "els => els.map(x => x.innerText)")]
    ok('live world: 탭 4개', len(tabs) == 4 and '코인' in tabs[3], tabs)
    ok('live world: 코인 상점 런처', pg.query_selector('a.l-shop[href="coin-shop.html"]') is not None, True)
    ok('live world: 101단원', '101' in (pg.inner_text('.panel.left') or ''), pg.inner_text('.panel.left').replace('\n', ' | ')[:80])
    ok('live world: 3단계 37단원', '37' in pg.inner_text('#stagebar'), pg.inner_text('#stagebar').replace('\n', ' | ')[:120])
    ok('live world: 가로 넘침 없음', ov(pg)['sw'] <= ov(pg)['cw'], ov(pg))
    pg.screenshot(path=os.path.join(OUT, 'world-sealed-pc.png'), full_page=True)
    ok('live world: 콘솔 에러 0', len(e) == 0, e[:4])
    c.close()

    # 라이브 · exam-zone
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page(); e = errs(pg)
    seed(pg)
    pg.goto(BASE + 'exam-zone.html', wait_until='networkidle'); pg.wait_for_timeout(1200)
    qn = [t.strip() for t in pg.eval_on_selector_all('.quicknav .qn', "els => els.map(x => x.innerText)")]
    ok('live exam: 바로가기 3개', len(qn) == 3, qn)
    ok('live exam: 코인 상점 링크', pg.query_selector('.quicknav a[href="coin-shop.html"]') is not None, True)
    pg.click('#unitBtn'); pg.wait_for_timeout(600)
    cnt = pg.eval_on_selector_all('#unitList [data-unit]', 'els => els.length')
    ok('live exam: 단원 선택지 101', cnt == 101, cnt)
    ok('live exam: 가로 넘침 없음', ov(pg)['sw'] <= ov(pg)['cw'], ov(pg))
    ok('live exam: 콘솔 에러 0', len(e) == 0, e[:4])
    c.close()
    b.close()

f = [r for r in res if not r[1]]
print(f'\n== {len(res)-len(f)}/{len(res)} PASS ==')
for n, _, d in f:
    print('FAILED:', n, d)
sys.exit(1 if f else 0)
