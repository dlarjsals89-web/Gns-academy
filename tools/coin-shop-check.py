#!/usr/bin/env python3
"""coin-shop / world / exam-zone 검증 — 콘솔 에러·가로 넘침·교환·관리자 흐름"""
import json, sys, time, threading, http.server, socketserver, functools, os, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8791
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
class Q(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
srv = Q(('127.0.0.1', PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{PORT}'

from playwright.sync_api import sync_playwright

results = []
def ok(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail else ''))

SEED_STUDENTS = {
    "app": "GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업",
    "version": 4,
    "students": [
        {"id": "stu-demo-1", "name": "샘플 학생", "grade": "m2", "memo": "", "createdAt": 1,
         "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False},
        {"id": "stu-demo-2", "name": "샘플 친구", "grade": "e6", "memo": "", "createdAt": 2,
         "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}
    ],
    "selected": "stu-demo-1"
}

def seed_wallet(coins=1250, coins2=300):
    return {
        "v": 2,
        "byStudent": {
            "stu-demo-1": {"v": 2, "coins": coins, "xp": 0, "pet": {"species": "dragon", "lv": 1, "name": "청룡", "icon": "🐉"},
                           "wins": 0, "pvpWins": 0, "battleClears": 0, "defenseWave": 0, "coopClears": 0,
                           "owned": {}, "def": {"cleared": {}, "chapter": 1, "diff": "normal"}, "updated": 1},
            "stu-demo-2": {"v": 2, "coins": coins2, "xp": 0, "pet": {"species": "dragon", "lv": 1, "name": "청룡", "icon": "🐉"},
                           "wins": 0, "pvpWins": 0, "battleClears": 0, "defenseWave": 0, "coopClears": 0,
                           "owned": {}, "def": {"cleared": {}, "chapter": 1, "diff": "normal"}, "updated": 2}
        },
        "migrated": {"to": "stu-demo-1", "from": "gns_shared_v1", "at": 1}
    }

def seed(page):
    page.goto(BASE + '/coin-shop.html', wait_until='domcontentloaded')
    page.evaluate("""(d) => {
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.wallet));
      localStorage.setItem('gns-active-student-v1', 'stu-demo-1');
    }""", {"students": SEED_STUDENTS, "wallet": seed_wallet()})

def attach_errors(page):
    errs = []
    page.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    return errs

def overflow(page):
    return page.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bw: document.body.scrollWidth})")

def text_of(page, sel):
    el = page.query_selector(sel)
    return el.inner_text().strip() if el else None

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path='/workspace/tmp/chrome/opt/google/chrome/chrome',
        args=['--no-sandbox', '--disable-dev-shm-usage'],
        env={'LD_LIBRARY_PATH': '/workspace/tmp/deps/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/sysroot/usr/lib/x86_64-linux-gnu'})

    # ============ coin-shop · PC ============
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    page = ctx.new_page()
    errs = attach_errors(page)
    seed(page)
    page.goto(BASE + '/coin-shop.html', wait_until='networkidle')
    page.wait_for_timeout(700)

    ok('shop: 학생 이름 표시', '샘플 학생' in (text_of(page, '#heroTitle') or ''), text_of(page, '#heroTitle'))
    ok('shop: 학년 표시', '중2' in (text_of(page, '#heroGrade') or ''), text_of(page, '#heroGrade'))
    coins0 = text_of(page, '#coinBal')
    ok('shop: 보유 코인 1,250', coins0 == '1,250', coins0)
    # 🎨 2026-12-09 캐릭터 대확장 — 옷장에 62종이 뜨고 랜덤 코디 버튼이 있는지
    wardrobe = page.evaluate("""() => ({
      n: document.querySelectorAll('#cosGrid .cos-card').length,
      meta: (document.getElementById('cosMeta') || {}).textContent,
      dice: !!document.getElementById('cosRandom'),
      save: !!document.getElementById('cosSave'),
      sets: document.querySelectorAll('#cosSets .set-card').length,
      hairs: GNS_AVATAR.HAIRS.length, faces: GNS_AVATAR.FACES.length,
      colors: GNS_AVATAR.COLORS.length, cos: GNS_AVATAR.COSMETICS.length, avv: window.__AVV
    })""")
    ok('shop: 옷장 62종 · 머리 24 · 표정 16 · 색 20', wardrobe['n'] == 62 and wardrobe['hairs'] == 24 and wardrobe['faces'] == 16 and wardrobe['colors'] == 20, wardrobe)
    ok('shop: 추천 세트 10개', wardrobe['sets'] == 10, wardrobe['sets'])
    ok('shop: 랜덤 코디 버튼', wardrobe['dice'] and wardrobe['save'], wardrobe)
    ok('shop: 아바타 아틀라스 v9-sd', wardrobe['avv'] == 'v9-sd', wardrobe['avv'])
    new_cards = page.evaluate("""() => ['hairpin_blossom','santa_hat','tiara','unicorn_horn','heart_glasses','monocle','frost_lens','void_eyes','sailor','padding_parka','hanbok','idol_stage','rainbow_wings','snow_wings','hero_cape','phoenix_wings','book','bubble_tea','ruler_blade','star_scepter','petals','snow_aura','notes','lightning'].filter(id => !document.querySelector('.cos-card[data-cos="' + id + '"]'))""")
    ok('shop: 신규 24종 카드 모두 진열', not new_cards, new_cards)
    ok('shop: 상품 8종', len(page.query_selector_all('#itemGrid .card')) == 8, len(page.query_selector_all('#itemGrid .card')))
    ov = overflow(page)
    ok('shop PC: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    page.screenshot(path=os.path.join(OUT, 'coin-shop-pc.png'), full_page=True)

    # 교환 1건: 첫 상품(마이쮸 50)
    page.click('button[data-buy="candy"]')
    page.wait_for_selector('#confirmVeil.open')
    body = page.inner_text('#confirmVeil')
    ok('교환 모달: 상품·차감 후 코인 표시', '마이쮸' in body and '1,200' in body, body.replace('\n', ' | '))
    page.click('#cfYes')
    page.wait_for_timeout(500)
    ok('교환 후 코인 1,200', text_of(page, '#coinBal') == '1,200', text_of(page, '#coinBal'))
    tickets = page.query_selector_all('#myOrders .trow')
    ok('교환권 1건 생성', len(tickets) == 1, len(tickets))
    ok('교환권 상태 = 지급 대기', '원장님 지급 대기' in (page.inner_text('#myOrders') or ''), page.inner_text('#myOrders').replace('\n', ' | '))
    ok('지급 대기 카운트 1', text_of(page, '#hsWait') == '1', text_of(page, '#hsWait'))

    # 두번째 교환: 초코바 100 (환불 테스트용)
    page.click('button[data-buy="choco"]')
    page.wait_for_selector('#confirmVeil.open')
    page.click('#cfYes')
    page.wait_for_timeout(400)
    ok('두 번째 교환 후 코인 1,100', text_of(page, '#coinBal') == '1,100', text_of(page, '#coinBal'))

    # 관리자 모드
    page.click('#adminBtn')
    page.wait_for_selector('#gpIn', timeout=4000)
    page.fill('#gpIn', '9393')
    page.wait_for_timeout(700)
    ok('관리자 패널 열림', page.is_visible('#adminPanel'), page.is_visible('#adminPanel'))
    ok('지급 대기 목록 2건', len(page.query_selector_all('#admBody .arow')) == 2, len(page.query_selector_all('#admBody .arow')))
    page.screenshot(path=os.path.join(OUT, 'coin-shop-admin-pc.png'), full_page=True)

    # 지급 완료
    page.click('#admBody .abtn.ok')
    page.wait_for_timeout(400)
    ok('지급 완료 1건 처리', len(page.query_selector_all('#admBody .arow')) == 1, len(page.query_selector_all('#admBody .arow')))
    ok('내 내역에 지급 완료 표시', '지급 완료' in (page.inner_text('#myOrders') or ''), page.inner_text('#myOrders').replace('\n', ' | '))

    # 취소·환불
    page.click('#admBody .abtn.no')
    page.wait_for_selector('#confirmVeil.open')
    page.click('#cfYes')
    page.wait_for_timeout(500)
    ok('환불 후 코인 1,200 복구', text_of(page, '#coinBal') == '1,200', text_of(page, '#coinBal'))
    ok('취소·환불 표시', '취소·환불' in (page.inner_text('#myOrders') or ''), page.inner_text('#myOrders').replace('\n', ' | '))
    ok('지급 대기 0건', text_of(page, '#hsWait') == '0', text_of(page, '#hsWait'))

    # 상품 관리 탭: 가격 수정
    page.click('.adm-tabs button[data-tab="items"]')
    page.wait_for_timeout(300)
    inp = page.query_selector('input[data-price="candy"]')
    ok('상품 관리: 가격 입력칸', inp is not None, inp is not None)
    if inp:
        inp.fill('70')
        inp.dispatch_event('change')
        page.wait_for_timeout(400)
        ok('가격 수정 반영(70)', '70' in (page.inner_text('#itemGrid') or ''), 'candy price')
    # 상품 추가
    page.fill('#newEmo', '🍩')
    page.fill('#newName', '도넛')
    page.fill('#newPrice', '450')
    page.click('#newAdd')
    page.wait_for_timeout(400)
    ok('상품 추가(9종)', len(page.query_selector_all('#itemGrid .card')) == 9, len(page.query_selector_all('#itemGrid .card')))
    # 품절 토글
    page.click('button[data-out="candy"]')
    page.wait_for_timeout(300)
    ok('품절 토글 → 카드 품절', 'SOLD OUT' in (page.inner_text('#itemGrid') or ''), 'soldout')
    page.click('button[data-out="candy"]')
    page.wait_for_timeout(250)
    # 삭제 (도넛)
    did = page.evaluate("""() => { const rows = [...document.querySelectorAll('#admBody .arow')]; const r = rows.find(x => x.innerText.includes('도넛')); return r ? r.querySelector('button[data-del]').getAttribute('data-del') : null; }""")
    if did:
        page.click(f'button[data-del="{did}"]')
    else:
        page.click('#admBody button[data-del]')
    page.wait_for_selector('#confirmVeil.open')
    page.click('#cfYes')
    page.wait_for_timeout(400)
    ok('상품 삭제 후 8종', len(page.query_selector_all('#itemGrid .card')) == 8, len(page.query_selector_all('#itemGrid .card')))

    # 잠그기
    page.click('#admLock')
    page.wait_for_timeout(300)
    ok('잠그면 관리 패널 숨김', not page.is_visible('#adminPanel'), page.is_visible('#adminPanel'))

    # 학생 전환 (샘플 친구 300코인 · 교환 불가 상품 비활성 확인)
    page.select_option('#stuSel', 'stu-demo-2')
    page.wait_for_timeout(400)
    ok('학생 전환: 300코인', text_of(page, '#coinBal') == '300', text_of(page, '#coinBal'))
    dis = page.eval_on_selector_all('#itemGrid button[data-buy]', "els => els.filter(e => e.disabled).length")
    ok('하위 코인: 비싼 상품 비활성', dis >= 4, dis)

    ov2 = overflow(page)
    ok('shop PC(끝): 가로 넘침 없음', ov2['sw'] <= ov2['cw'], ov2)
    ok('shop PC: 콘솔 에러 0', len(errs) == 0, errs[:5])
    ctx.close()

    # ============ coin-shop · 모바일 ============
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR', is_mobile=True, has_touch=True,
                              device_scale_factor=2, user_agent='Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36')
    page = ctx.new_page()
    errs = attach_errors(page)
    seed(page)
    page.goto(BASE + '/coin-shop.html', wait_until='networkidle')
    page.wait_for_timeout(600)
    ov = overflow(page)
    ok('shop MO: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    page.screenshot(path=os.path.join(OUT, 'coin-shop-mobile.png'), full_page=True)
    # 모바일에서도 교환
    page.click('button[data-buy="candy"]')
    page.wait_for_selector('#confirmVeil.open')
    ok('MO: 확인 모달 표시', page.is_visible('#cfYes'), True)
    page.screenshot(path=os.path.join(OUT, 'coin-shop-mobile-modal.png'))
    page.click('#cfYes')
    page.wait_for_timeout(500)
    ok('MO: 교환 후 1,200', text_of(page, '#coinBal') == '1,200', text_of(page, '#coinBal'))
    ov = overflow(page)
    ok('MO(교환 후): 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    ok('shop MO: 콘솔 에러 0', len(errs) == 0, errs[:5])
    ctx.close()

    # ============ world.html · PC ============
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    page = ctx.new_page()
    errs = attach_errors(page)
    seed(page)
    page.goto(BASE + '/world.html', wait_until='networkidle')
    page.wait_for_timeout(1200)
    hrefs = page.eval_on_selector_all('a', "els => els.map(e => e.getAttribute('href'))")
    bad = [h for h in hrefs if h and any(g in h for g in ('battle-proto', 'defense-proto', 'pet-proto', 'shop-proto'))]
    ok('world: 봉인 게임 링크 0', len(bad) == 0, bad)
    ok('world: 코인 상점 런처', page.query_selector('a.l-shop[href="coin-shop.html"]') is not None, True)
    tabs = [t.strip() for t in page.eval_on_selector_all('#gnsTabs a', "els => els.map(e => e.innerText)")]
    ok('world: 상단 탭 4개', len(tabs) == 4, tabs)
    ok('world: 탭에 시험장·3D·코인 상점', all(any(k in t for t in tabs) for k in ('진도표', '시험장', '3D', '코인')), tabs)
    ok('world: 시즌2 봉인 안내', page.query_selector('.l-seal') is not None and '시즌2' in page.inner_text('.l-seal'), page.inner_text('.l-seal') if page.query_selector('.l-seal') else None)
    ok('world: 코인 표시(런처)', text_of(page, '#lCoin') not in (None, ''), text_of(page, '#lCoin'))
    ok('world: 최근 교환 요약', page.query_selector('#lRecent') is not None, True)
    page.screenshot(path=os.path.join(OUT, 'world-sealed-pc.png'), full_page=True)
    ov = overflow(page)
    ok('world PC: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    errs_world = list(errs)
    ctx.close()

    # world 모바일
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR', is_mobile=True, has_touch=True, device_scale_factor=2)
    page = ctx.new_page()
    errs2 = attach_errors(page)
    seed(page)
    page.goto(BASE + '/world.html', wait_until='networkidle')
    page.wait_for_timeout(1000)
    ov = overflow(page)
    ok('world MO: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    page.screenshot(path=os.path.join(OUT, 'world-sealed-mobile.png'))
    ok('world MO: 콘솔 에러 0', len(errs2) == 0, errs2[:5])
    ctx.close()

    # ============ exam-zone ============
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    page = ctx.new_page()
    errs = attach_errors(page)
    seed(page)
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(1200)
    hrefs = page.eval_on_selector_all('a', "els => els.map(e => e.getAttribute('href'))")
    bad = [h for h in hrefs if h and any(g in h for g in ('battle-proto', 'defense-proto', 'pet-proto', 'shop-proto'))]
    ok('exam: 봉인 게임 링크 0', len(bad) == 0, bad)
    qn = [t.strip() for t in page.eval_on_selector_all('.quicknav .qn', "els => els.map(e => e.innerText)")]
    ok('exam: 바로가기 3개', len(qn) == 3, qn)
    ok('exam: 코인 상점 링크', page.query_selector('.quicknav a[href="coin-shop.html"]') is not None, True)
    ok('exam: 코인 칩 표시', text_of(page, '#navCoin') not in (None, ''), text_of(page, '#navCoin'))
    ov = overflow(page)
    ok('exam PC: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    page.screenshot(path=os.path.join(OUT, 'exam-nav-pc.png'), full_page=False)
    errs_exam = list(errs)
    ctx.close()

    ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR', is_mobile=True, has_touch=True, device_scale_factor=2)
    page = ctx.new_page()
    errs2 = attach_errors(page)
    seed(page)
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(1000)
    ov = overflow(page)
    ok('exam MO: 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    page.screenshot(path=os.path.join(OUT, 'exam-nav-mobile.png'))
    ok('exam MO: 콘솔 에러 0', len(errs2) == 0, errs2[:5])
    ctx.close()

    # ============ coin-shop · 클라우드 동기화(모의 서버) ============
    ctx = browser.new_context(viewport={"width": 1280, "height": 860}, locale='ko-KR')
    page = ctx.new_page()
    errs3 = attach_errors(page)
    posted = []
    remote = {
        "id": "gns-shop",
        "students": {"v": 1, "app": "GNS 코인 상점",
                     "items": [{"id": "candy", "emo": "🍬", "name": "마이쮸·사탕", "price": 60, "ds": "자습실 간식 바구니에서 바로", "out": False, "deleted": False, "updated": 9999999999999}],
                     "orders": [{"id": "ord-remote-1", "at": "2026-12-04T01:00:00.000Z", "sid": "stu-demo-1", "sname": "샘플 학생", "grade": "m2",
                                  "itemId": "drink", "emo": "🥤", "name": "편의점 음료수", "price": 200, "status": "pending", "statusAt": "2026-12-04T01:00:00.000Z", "by": "", "note": ""}],
                     "updated": "2026-12-04T01:00:00.000Z"},
        "updated_at": "2026-12-04T01:00:00.000Z"
    }

    def handle(route):
        req = route.request
        if req.method == 'GET':
            route.fulfill(status=200, content_type='application/json', body=json.dumps([remote]))
        else:
            posted.append(req.post_data)
            route.fulfill(status=201, content_type='application/json', body='[]')

    page.route('**/sb/rest/v1/gns_state*', handle)
    page.goto(BASE + '/coin-shop.html', wait_until='domcontentloaded')
    page.evaluate("""(d) => {
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.wallet));
      localStorage.setItem('gns-active-student-v1', 'stu-demo-1');
      localStorage.setItem('gns-cloud-v1', JSON.stringify({v:1, url:'http://127.0.0.1:8791/sb', key:'test-key'}));
    }""", {"students": SEED_STUDENTS, "wallet": seed_wallet()})
    page.goto(BASE + '/coin-shop.html', wait_until='networkidle')
    page.wait_for_timeout(1500)
    ok('cloud: 동기화됨 표시', '동기화됨' in (text_of(page, '#cloudChip') or ''), text_of(page, '#cloudChip'))
    ok('cloud: 다른 기기 교환권 합쳐짐', '편의점 음료수' in (page.inner_text('#myOrders') or ''), page.inner_text('#myOrders').replace('\n', ' | ')[:120])
    ok('cloud: 다른 기기 가격(60) 반영', '60' in (page.inner_text('#itemGrid') or ''), 'candy=60')
    ok('cloud: 서버로 밀어올림(POST)', len(posted) > 0, len(posted))
    if posted:
        bodies = [json.loads(x) for x in posted]
        mine = [b for b in bodies if b.get('id') == 'gns-shop']
        ok('cloud: 행 id=gns-shop 전송', len(mine) > 0, [b.get('id') for b in bodies])
        if mine:
            body = mine[-1]
            ok('cloud: 상품·교환권 함께 전송', len(body['students'].get('items', [])) >= 8 and len(body['students'].get('orders', [])) >= 1,
               {"id": body.get('id'), "items": len(body['students'].get('items', [])), "orders": len(body['students'].get('orders', []))})
    ok('cloud: 콘솔 에러 0', len(errs3) == 0, errs3[:5])
    ctx.close()

    # ============ 단원 4분할 · 도형의 방정식 ============
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    page = ctx.new_page()
    errs4 = attach_errors(page)
    page.goto(BASE + '/world.html', wait_until='domcontentloaded')
    legacy_students = json.loads(json.dumps(SEED_STUDENTS))
    legacy_students['students'][0]['conquest'] = {"h2-line": {"concept": True, "calc": True, "app": True}}
    page.evaluate("""(d) => {
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.wallet));
      localStorage.setItem('gns-active-student-v1', 'stu-demo-1');
    }""", {"students": legacy_students, "wallet": seed_wallet()})
    page.goto(BASE + '/world.html', wait_until='networkidle')
    page.wait_for_timeout(1200)
    ok('unit: world 제목 101단원', '101단원' in page.title(), page.title())
    ok('unit: world 완공 표기 /101', '/101' in (page.inner_text('.panel.left') or ''), page.inner_text('.panel.left').replace('\n', ' | ')[:160])
    # 예전 h2-line 진도가 살아 표시되는지(완공 1)
    ok('unit: 예전 h2-line 진도 보존', '1/101' in (page.inner_text('.panel.left') or ''), page.inner_text('.panel.left').replace('\n', ' | ')[:160])
    # 공통수학2 탭으로 이동해 4단원이 보이는지(캔버스라 상태 창구로 확인)
    page.click('.stab[data-stage="3"]')
    page.wait_for_timeout(900)
    counts = page.evaluate('() => GNS_WORLD.counts()')
    ok('unit: world 단원 101 · 고등 37', counts.get('all') == 101 and counts.get('3') == 37, counts)
    ids = page.evaluate("() => GNS_WORLD.nodes().map(n => n.id || (n.u && n.u.id) || '').filter(Boolean)")
    ok('unit: world 캔버스에 4단원 노드', all(k in ids for k in ('h2-plane', 'h2-line', 'h2-circle', 'h2-move')), [x for x in ids if x.startswith('h2-')])
    ov = overflow(page)
    ok('unit: world 가로 넘침 없음', ov['sw'] <= ov['cw'], ov)
    page.screenshot(path=os.path.join(OUT, 'world-c2-split-pc.png'), full_page=False)
    ok('unit: world 콘솔 에러 0', len(errs4) == 0, errs4[:5])
    ctx.close()

    # exam-zone 단원 목록
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    page = ctx.new_page()
    errs5 = attach_errors(page)
    seed(page)
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(1000)
    page.click('#unitBtn')
    page.wait_for_timeout(600)
    ul = page.inner_text('#unitList')
    ok('unit: exam 4단원 목록', all(k in ul for k in ('좌표평면', '직선의 방정식', '원의 방정식', '도형의 이동')), ul[:200].replace('\n', ' | '))
    cnt = page.eval_on_selector_all('#unitList [data-unit]', 'els => els.length')
    ok('unit: exam 단원 선택지 101', cnt == 101, cnt)
    ok('unit: exam 콘솔 에러 0', len(errs5) == 0, errs5[:5])
    ctx.close()

    browser.close()

print('\n--- world console ---')
for e in errs_world[:10]:
    print(e)
print('--- exam console ---')
for e in errs_exam[:10]:
    print(e)

fails = [r for r in results if not r[1]]
print(f'\n== {len(results) - len(fails)}/{len(results)} PASS ==')
for n, _, d in fails:
    print('FAILED:', n, d)
sys.exit(1 if fails else 0)
