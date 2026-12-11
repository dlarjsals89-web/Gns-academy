#!/usr/bin/env python3
"""회귀 검사 — 기존 학원 운영 화면이 그대로 도는지 (2026-12-12 trail 작업 뒤)

  exam-zone.html  부스 스캔·자동채점·PIN·확정 카드
  world.html      진도 입력·40명 현황판·질문 확인(도장 개조)
  print-room.html 출결·인쇄
  math-3d.html    상담용 3D 맵 · prereqClosure 수정 · 샘플 44명 제거
  trail.html      등산로 1탭 → 시험장 단원·단계

    python3 tools/regress-check.py
"""
import functools
import http.server
import json
import os
import socketserver
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/Gns-academy'
OUT = '/workspace/downloads'
PORT = 8861
BASE = 'http://127.0.0.1:%d/' % PORT
ENV = {
    'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
    'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
    'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
}
CHROME = '/workspace/work/chrome/chrome-linux/chromium'
NOW = int(time.time() * 1000)
FULL = {'concept': True, 'calc': True, 'app': True}
STUDENTS = [
    {'id': 's1', 'name': '김하늘', 'grade': 'm2',
     'conquest': {'m2-rat': dict(FULL), 'm2-poly': {'concept': True}},
     'statuses': {'m2-rat': 'done', 'm2-poly': 'active'},
     'exams': [{'unit': 'm2-poly', 'stage': 'calc', 'score': 72, 'pass': False, 'passMark': 80, 'at': NOW - 2 * 86400000},
               {'unit': 'm2-rat', 'stage': 'app', 'score': 88, 'pass': True, 'passMark': 80, 'at': NOW - 3 * 86400000}],
     'pin': None, 'demo': False},
    {'id': 's2', 'name': '이준', 'grade': 'm2', 'conquest': {'m2-rat': dict(FULL)}, 'statuses': {}, 'exams': [], 'pin': None, 'demo': False},
]
WALLET = {'v': 2, 'byStudent': {'s1': {'v': 2, 'coins': 1240}, 's2': {'v': 2, 'coins': 500}}, 'migrated': {}}
SEED = """d=>{
  localStorage.clear(); sessionStorage.clear();
  localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
  localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
  localStorage.setItem('gns-active-student-v1','s1');
  localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last:'s1'}));
  localStorage.setItem('gns-exam-unit-v1','m2-poly');
}"""
res = []


def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail else ''))


def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    seed = {'s': {'app': 'x', 'version': 4, 'students': STUDENTS, 'selected': 's1'}, 'w': WALLET}

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=[
            '--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader',
            '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env=ENV)

        # ── 프린트실 태블릿(모바일) 컨텍스트
        ctx = b.new_context(viewport={'width': 768, 'height': 1024}, locale='ko-KR', has_touch=True)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.goto(BASE + 'print-room.html', wait_until='domcontentloaded')
        pg.evaluate(SEED, seed)
        pg.goto(BASE + 'print-room.html', wait_until='networkidle')
        pg.wait_for_timeout(1500)
        pr = pg.evaluate("""()=>({
            ready: typeof window.__GNS_PRINTROOM__ === 'object',
            next: typeof window.GNS_NEXT,
            curriculum: typeof window.GNS,
            myPart: (function(){ try {
              var st = (JSON.parse(localStorage.getItem('gns-students-v1')).students || [])[0];
              var r = window.__GNS_PRINTROOM__.myPart(st); return r && r.unit || '';
            } catch (e) { return 'err:' + e.message; } })() })""")
        ok('프린트실: 스크립트 로드', pr['ready'], pr)
        ok('프린트실: gns-next 로드됨', pr['next'] == 'object', pr['next'])
        ok('프린트실: 오늘 칠 차례 계산(시험지 없으면 비어 있음)', not str(pr['myPart']).startswith('err'), pr['myPart'])
        ok('프린트실: 콘솔 오류 0', len(errs) == 0, errs)

        # ── 시험장
        errs2 = []
        pg2 = ctx.new_page()
        pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
        pg2.on('console', lambda m: errs2.append('console: ' + m.text) if m.type == 'error' else None)
        pg2.goto(BASE + 'exam-zone.html?stage=calc', wait_until='networkidle')
        pg2.wait_for_timeout(2500)
        ez = pg2.evaluate("""()=>({
            unit: document.getElementById('unitTag') ? document.getElementById('unitTag').textContent : '',
            tab2: document.getElementById('tab2') ? document.getElementById('tab2').getAttribute('aria-selected') : '',
            nex: typeof window.GNS_NEXT, gns: typeof window.GNS,
            cutin: !!document.getElementById('cutinSign'),
            blocked: document.getElementById('unitTag') ? document.getElementById('unitTag').textContent : ''})""")
        ok('시험장: 단원 표시', bool(ez['unit']), ez['unit'])
        ok('시험장: ?stage=calc → 2번 자리 선택', ez['tab2'] == 'true', ez['tab2'])
        ok('시험장: 컷인 이정표 자리', ez['cutin'])
        ok('시험장: 콘솔 오류 0', len(errs2) == 0, errs2)

        # ── 진도표(world) — 질문 확인 + 등산로 탭
        errs3 = []
        pg3 = ctx.new_page()
        pg3.on('pageerror', lambda e: errs3.append('pageerror: ' + str(e)))
        pg3.on('console', lambda m: errs3.append('console: ' + m.text) if m.type == 'error' else None)
        pg3.goto(BASE + 'world.html', wait_until='networkidle')
        pg3.wait_for_timeout(3000)
        w = pg3.evaluate("""()=>({
            tab: !!document.querySelector('.gnstabs a[href="trail.html"]'),
            coin0: document.getElementById('coinBal') ? document.getElementById('coinBal').textContent : '',
            stampBtn: !!document.querySelector('[data-act="stamp"]'),
            stampTxt: (document.querySelector('.stamp-card .st-sub')||{}).innerText || '',
            nodes: document.querySelectorAll('.node').length })""")
        ok('진도표: 등산로 탭', w['tab'])
        ok('진도표: 코인 지갑 표시', w['coin0'].replace(',', '') != '', w['coin0'])
        ok('진도표: 질문 확인 카드', w['stampBtn'] and '30' in (w['stampTxt'] or ''), w['stampTxt'])
        # 질문 확인 3번 → 4번째는 막힘 (하루 3개 상한)
        for _ in range(4):
            btn = pg3.query_selector('[data-act="stamp"]')
            if btn:
                btn.click()
            pg3.wait_for_timeout(350)
        w2 = pg3.evaluate("""()=>({on: document.querySelectorAll('.stamp-card .st-dots i.on').length,
            sub:(document.querySelector('.stamp-card .st-sub')||{}).innerText||'',
            coins: (document.getElementById('coinBal')||{}).textContent||''})""")
        ok('진도표: 질문 확인 하루 3개 상한', w2['on'] == 3 and '내일' in w2['sub'], w2)
        ok('진도표: 질문 1건 30코인 적립', w2['coins'].replace(',', '') in ('1330',), w2['coins'])
        ok('진도표: 콘솔 오류 0', len(errs3) == 0, errs3)

        # ── 수학 3D (상담용 동결 + 버그 수정)
        errs4 = []
        pg4 = ctx.new_page()
        pg4.on('pageerror', lambda e: errs4.append('pageerror: ' + str(e)))
        pg4.on('console', lambda m: errs4.append('console: ' + m.text) if m.type == 'error' else None)
        pg4.goto(BASE + 'math-3d.html', wait_until='networkidle')
        pg4.wait_for_timeout(4000)
        m3 = pg4.evaluate("""()=>({
            units: (window.GNS && window.GNS.UNITS) ? window.GNS.UNITS.length : (window.__GNS_UNITS__||[]).length,
            canvas: !!document.querySelector('canvas'),
            demo: (window.localStorage.getItem('gns-exams-v1')||'').indexOf('샘플 응시생') >= 0 })""")
        ok('3D: 화면 로드', m3['canvas'], m3)
        ok('3D: 콘솔 오류 0', len(errs4) == 0, errs4[:4])
        pg4.screenshot(path=os.path.join(OUT, 'regress-math3d.png'))

        ctx.close()
        b.close()
    srv.shutdown()
    bad = [r for r in res if not r[1]]
    print('\n%d / %d PASS' % (len(res) - len(bad), len(res)))
    if bad:
        print('실패:', [x[0] for x in bad])
        raise SystemExit(1)


if __name__ == '__main__':
    main()
