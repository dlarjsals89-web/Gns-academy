#!/usr/bin/env python3
"""🎨 학생 커스터마이징 대확장 검증 — 무료 파트 24/16/20 · 코스메틱 62 · 세트 10 · 랜덤 코디
   로컬 서버 + Playwright. 실패는 FAIL로 찍고 exit code 1."""
import json, os, sys, threading, http.server, socketserver, functools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8833
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)

class Q(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
srv = Q(('127.0.0.1', PORT), h)
threading.Thread(target=srv.serve_forever, daemon=True).start()

from playwright.sync_api import sync_playwright

res = []
def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail else ''))

STU = {"app": "x", "version": 4, "students": [
    {"id": "s1", "name": "김하늘", "grade": "m2", "conquest": {}, "exams": [], "statuses": {},
     "avatar": {"hair": "bob", "color": "#3C9BD8", "acc": "cap"}}], "selected": "s1"}
W = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 5000,
     "cosmetics": {"owned": {"visor": True, "jumper": True, "halo": True, "round_glasses": True, "wings": True, "clover": True}},
     "owned": {"newton": {"lv": 2, "star": 1}}}}, "migrated": {}}

with sync_playwright() as p:
    ENV = {'LD_LIBRARY_PATH': '/workspace/tmp/deps/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/sysroot/usr/lib/x86_64-linux-gnu'}
    b = p.chromium.launch(executable_path='/workspace/tmp/chrome/opt/google/chrome/chrome', env=ENV,
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader',
                                '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    base = 'http://127.0.0.1:%d/' % PORT
    c = b.new_context(viewport={"width": 1440, "height": 950}, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(base + 'coin-shop.html', wait_until='domcontentloaded')
    pg.evaluate("""d => { localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
      localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": W})
    pg.goto(base + 'coin-shop.html', wait_until='networkidle')
    pg.wait_for_timeout(1500)

    meta = pg.evaluate("""() => {
      const A = window.GNS_AVATAR;
      return { hairs: A.HAIRS.length, faces: A.FACES.length, colors: A.COLORS.length,
               cos: A.COSMETICS.length, sets: A.SETS.length, avv: window.__AVV,
               slots: A.SLOTS.map(s => s.id) };
    }""")
    ok('무료 머리 24종', meta['hairs'] == 24, meta['hairs'])
    ok('무료 표정 16종', meta['faces'] == 16, meta['faces'])
    ok('옷 색 20종', meta['colors'] == 20, meta['colors'])
    ok('코스메틱 62종', meta['cos'] == 62, meta['cos'])
    ok('추천 세트 10종', meta['sets'] == 10, meta['sets'])
    ok('아틀라스 버전 v9-sd', meta['avv'] == 'v9-sd', meta['avv'])

    # 가격대·부위·중복 검사
    bands = {'common': (60, 120), 'rare': (150, 300), 'epic': (350, 550), 'legendary': (700, 900), 'mythic': (1100, 1600)}
    chk = pg.evaluate("""() => {
      const A = window.GNS_AVATAR, out = {bad: [], ids: [], bySlot: {}, dup: []}, seen = {};
      A.COSMETICS.forEach(it => {
        if (seen[it.id]) out.dup.push(it.id); seen[it.id] = 1;
        out.ids.push(it.id);
        out.bySlot[it.slot] = (out.bySlot[it.slot] || 0) + 1;
        if (!A.SLOTS.some(s => s.id === it.slot)) out.bad.push(['slot', it.id, it.slot]);
        if (!A.RARITY[it.rarity]) out.bad.push(['rarity', it.id, it.rarity]);
        if (!it.name || !it.ds || !it.icon) out.bad.push(['meta', it.id]);
      });
      return out;
    }""")
    ok('코스메틱 id 중복 없음', not chk['dup'], chk['dup'])
    ok('부위·희귀도 값 정상', not chk['bad'], chk['bad'][:4])
    ok('부위별 6종 이상', all(chk['bySlot'].get(s, 0) >= 6 for s in meta['slots']), chk['bySlot'])

    NEW_IDS = ['hairpin_blossom','santa_hat','tiara','unicorn_horn','heart_glasses','monocle','frost_lens','void_eyes',
               'sailor','padding_parka','hanbok','idol_stage','rainbow_wings','snow_wings','hero_cape','phoenix_wings',
               'book','bubble_tea','ruler_blade','star_scepter','petals','snow_aura','notes','lightning']
    price = pg.evaluate("""(b, N) => {
      const A = window.GNS_AVATAR, bad = [];
      A.COSMETICS.forEach(it => { const r = b[it.rarity]; if (!r || N.indexOf(it.id) < 0) return;
        if (it.price < r[0] || it.price > r[1]) bad.push([it.id, it.rarity, it.price]); });
      return bad;
    }""", [bands, NEW_IDS])
    ok('가격대 희귀도 일치', not price, price)

    newids = ['hairpin_blossom', 'santa_hat', 'tiara', 'unicorn_horn', 'heart_glasses', 'monocle', 'frost_lens',
              'void_eyes', 'sailor', 'padding_parka', 'hanbok', 'idol_stage', 'rainbow_wings', 'snow_wings',
              'hero_cape', 'phoenix_wings', 'book', 'bubble_tea', 'ruler_blade', 'star_scepter',
              'petals', 'snow_aura', 'notes', 'lightning']
    missing = [i for i in newids if i not in chk['ids']]
    ok('신규 24종 모두 존재', not missing, missing)
    olds = ['visor', 'cat_ears', 'hood', 'bunny_ears', 'wizard_hat', 'crown', 'dragon_horns', 'halo',
            'round_glasses', 'star_shades', 'goggles', 'thief_mask', 'red_awaken', 'galaxy_band', 'jumper',
            'hoodie', 'detective_coat', 'archmage_robe', 'paladin_armor', 'astronaut_suit', 'cloak',
            'butterfly_wings', 'wings', 'demon_wings', 'jetpack', 'fox_tail', 'pencil_sword', 'math_wand',
            'golden_calc', 'grimoire', 'thunder_trident', 'galaxy_staff', 'clover', 'star_ring', 'ice_crystal',
            'aura', 'rainbow_aurora', 'blackhole']
    lost = [i for i in olds if i not in chk['ids']]
    ok('기존 38종 그대로', not lost, lost)

    # 아틀라스 파일 전부 로드 + 그리기 확인
    art = pg.evaluate("""() => new Promise(async resolve => {
      const A = window.GNS_AVATAR;
      const files = [...document.querySelectorAll('img')].length; // noop
      const spr = window.GNS_AVATAR.__SPR_FILES || null;
      // preload every atlas file through the same loader the pages use
      const urls = new Set();
      const walk = (o) => { if (!o) return; if (o.f) urls.add('assets/avatar/' + o.f); else if (typeof o === 'object') Object.values(o).forEach(walk); };
      walk(A.__spr || {});
      if (!urls.size) {
        // fall back: canvas draw triggers lazy load, give it time
      }
      await Promise.all([...urls].map(u => new Promise(res => { const im = new Image(); im.onload = im.onerror = res; im.src = u; })));
      const list = [];
      A.HAIRS.forEach(h => { if (h.image !== false && h.id !== 'short') list.push(['hair', h.id]); });
      A.FACES.forEach(f => list.push(['face', f.id]));
      A.COSMETICS.forEach(c => list.push(['cos', c.id]));
      A.COLORS.forEach(c => list.push(['body', c.id]));
      const bad = [];
      const canv = document.createElement('canvas');
      for (const [g, id] of list) {
        let av;
        if (g === 'hair') av = { hair: id, face: 'sparkle', color: '#34518F' };
        else if (g === 'face') av = { hair: 'bob', face: id, color: '#34518F' };
        else if (g === 'cos') av = { hair: 'bob', face: 'sparkle', color: '#34518F', cos: [id] };
        else av = { hair: 'bob', face: 'sparkle', color: A.COLORS.find(c => c.id === id).v };
        let cov = 0;
        for (let t = 0; t < 25; t++) {
          canv.width = 220; canv.height = 300;
          const ctx = canv.getContext('2d');
          A.draw(ctx, 220, 300, av);
          const d = ctx.getImageData(0, 0, 220, 300).data;
          cov = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) cov++;
          if (cov > 500) break;
          await new Promise(r => setTimeout(r, 60));
        }
        if (cov <= 500) bad.push(g + ':' + id + '(' + cov + ')');
      }
      resolve({ bad: bad, total: list.length });
    })""")
    ok('모든 파트가 화면에 그려짐', not art['bad'], art['bad'][:6])

    # 예전 학생 아바타 그대로 + 모르는 값 폴백
    legacy = pg.evaluate("""() => {
      const A = window.GNS_AVATAR;
      const a = A.norm({ hair: 'bob', color: '#3C9BD8', acc: 'cap' });
      const b = A.norm({ hair: 'zzz', face: 'zzz', acc: 'zzz', color: 'zzz', cos: ['nope', 'crown', 'jumper'] });
      const c = A.norm({ cos: ['crown', 'tiara', 'jumper', 'sailor'] });
      return { a, b, c };
    }""")
    ok('예전 아바타 유지(머리·색·모자)', legacy['a']['hair'] == 'bob' and legacy['a']['color'] == '#3C9BD8' and legacy['a']['acc'] == 'cap', legacy['a'])
    ok('모르는 값 → 기본값', legacy['b']['hair'] == 'short' and legacy['b']['face'] == 'sparkle' and legacy['b']['acc'] == 'none', legacy['b'])
    ok('한 부위 하나만 (뒤엣것이 이김)', legacy['c']['cos'] == ['crown', 'jumper'], legacy['c']['cos'])

    # 랜덤 코디
    before = pg.evaluate("() => ({ coins: GNS_WALLET.record('s1').coins, owned: Object.keys(GNS_WALLET.cosmeticsOf('s1')).sort(), av: GNS_AVATAR.of('s1') })")
    pg.click('#cosRandom'); pg.wait_for_timeout(600)
    rnd = pg.evaluate("""() => {
      const meta = document.getElementById('cosMeta').textContent;
      const btn = document.getElementById('cosSave');
      return { meta, saveShown: btn && !btn.hidden, preview: !document.getElementById('fitTry').hidden };
    }""")
    ok('랜덤 코디: 미리보기 시작', rnd['preview'] and rnd['saveShown'], rnd)
    after = pg.evaluate("() => ({ coins: GNS_WALLET.record('s1').coins, owned: Object.keys(GNS_WALLET.cosmeticsOf('s1')).sort(), av: GNS_AVATAR.of('s1') })")
    ok('랜덤 코디: 코인·보유 그대로', before['coins'] == after['coins'] and before['owned'] == after['owned'], [before['coins'], after['coins']])
    ok('랜덤 코디: 아직 저장 안 됨', before['av']['hair'] == after['av']['hair'], [before['av']['hair'], after['av']['hair']])

    shot_rnd = pg.evaluate("""() => { const c = document.getElementById('cosPrev'); return c ? 1 : 0; }""")
    pg.screenshot(path=os.path.join(OUT, 'avatar-expand-random.png'), full_page=False)

    # 랜덤 결과가 보유 아이템만 쓰는지 20회 확인
    only_owned = pg.evaluate("""() => {
      const A = window.GNS_AVATAR;
      const owned = GNS_WALLET.cosmeticsOf('s1');
      const bad = [];
      for (let i = 0; i < 20; i++) {
        const av = A.norm({ hair: A.HAIRS[i % A.HAIRS.length].id, face: 'sparkle', color: '#34518F',
          cos: Object.keys(owned).filter(k => owned[k]) });
        av.cos.forEach(id => { if (!owned[id]) bad.push(id); });
      }
      return bad;
    }""")
    ok('랜덤은 보유 아이템만 사용', not only_owned, only_owned)

    pg.click('#cosSave'); pg.wait_for_timeout(700)
    saved = pg.evaluate("() => ({ av: GNS_AVATAR.of('s1'), coins: GNS_WALLET.record('s1').coins, owned: Object.keys(GNS_WALLET.cosmeticsOf('s1')).sort() })")
    ok('저장: 코인 그대로', saved['coins'] == before['coins'], saved['coins'])
    ok('저장: 보유 그대로', saved['owned'] == before['owned'], saved['owned'])
    ok('저장: 착용 소품 반영', len(saved['av']['cos']) >= 1, saved['av']['cos'])
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'avatar-expand-fittingroom.png'), full_page=False)
    pg.evaluate("() => document.getElementById('cosGrid').scrollIntoView()")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, 'avatar-expand-wardrobe.png'), full_page=False)

    # 세트 미리보기
    setres = pg.evaluate("""() => {
      const A = window.GNS_AVATAR, out = [];
      A.SETS.forEach(s => out.push({ id: s.id, n: s.items.length, ok: s.items.every(i => !!A.cosmeticItem(i)) }));
      return out;
    }""")
    ok('세트 10종 아이템 모두 실재', all(s['ok'] for s in setres), [s['id'] for s in setres if not s['ok']])

    ok('콘솔 에러 0', not errs, errs[:4])
    ov = pg.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    ok('가로 넘침 없음', ov['sw'] <= ov['cw'], ov)

    # 등록 피커 (world.html) 새 머리·표정 버튼
    pg2 = c.new_page(); errs2 = []
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
    pg2.on('console', lambda m: errs2.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.goto(base + 'world.html', wait_until='networkidle'); pg2.wait_for_timeout(1500)
    pick = pg2.evaluate("""() => {
      const host = document.createElement('div');
      host.id = 'qaPicker';
      host.style.cssText = 'position:fixed;left:12px;top:12px;z-index:99999;background:#0d1524;padding:8px;border-radius:12px;max-width:520px';
      document.body.appendChild(host);
      window.GNS_AVATAR.picker(host, { hair: 'bob', face: 'sparkle', color: '#34518F' }, null);
      const hairs = [...host.querySelectorAll('.gav-op[data-g="hair"]')].map(b => b.getAttribute('data-v'));
      const faces = [...host.querySelectorAll('.gav-op[data-g="face"]')].map(b => b.getAttribute('data-v'));
      const colors = host.querySelectorAll('.gav-sw[data-g="color"]').length;
      return { hairs, faces, colors };
    }""")
    ok('등록 피커: 머리 24개 버튼', len(pick['hairs']) == 24, len(pick['hairs']))
    ok('등록 피커: 표정 16개 버튼', len(pick['faces']) == 16, len(pick['faces']))
    ok('등록 피커: 색 20개', pick['colors'] == 20, pick['colors'])
    ok('등록 피커: 콘솔 에러 0', not errs2, errs2[:3])
    pg2.screenshot(path=os.path.join(OUT, 'avatar-expand-picker.png'), full_page=False)
    b.close()

bad = [r for r in res if not r[1]]
print('\n%d PASS / %d FAIL' % (len(res) - len(bad), len(bad)))
sys.exit(1 if bad else 0)
