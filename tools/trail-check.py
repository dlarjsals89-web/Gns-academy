#!/usr/bin/env python3
"""trail.html(수학 등산로) 검사 — 모바일 390×844 · PC 1440×900 · 점등 연출 · 전체 보기 · 1탭 이동

    python3 tools/trail-check.py            # 스크린샷은 /workspace/downloads/ 로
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
PORT = 8851
BASE = 'http://127.0.0.1:%d/' % PORT
ENV = {
    'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
    'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
    'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
}
CHROME = '/workspace/work/chrome/chrome-linux/chromium'

NOW = int(time.time() * 1000)   # 오늘 — 주간·월간 시계가 살아 있는지 보려면 '지금'이어야 한다


def stu(sid, name, grade, conquest, statuses=None, exams=None):
    return {'id': sid, 'name': name, 'grade': grade, 'conquest': conquest,
            'statuses': statuses or {}, 'exams': exams or [], 'pin': None, 'demo': False}


FULL = {'concept': True, 'calc': True, 'app': True}
TWO = {'concept': True, 'app': True}
CONCEPT = {'concept': True}

STUDENTS = [
    stu('s1', '김하늘', 'm2',
        {'m2-rat': dict(FULL), 'm2-poly': dict(CONCEPT), 'm1-int': dict(FULL), 'm1-expr': dict(FULL),
         'm1-lineq': dict(FULL), 'e6-ratio': dict(FULL) if False else dict(FULL)},
        statuses={'m2-rat': 'done', 'm2-poly': 'active'},
        exams=[
            {'unit': 'm2-poly', 'stage': 'calc', 'score': 72, 'pass': False, 'passMark': 80, 'at': NOW - 2 * 86400000},
            {'unit': 'm2-rat', 'stage': 'app', 'score': 88, 'pass': True, 'passMark': 80, 'at': NOW - 3 * 86400000},
            {'unit': 'm2-rat', 'stage': 'calc', 'score': 92, 'pass': True, 'passMark': 80, 'at': NOW - 6 * 86400000},
        ]),
    stu('s2', '이준', 'm2', {'m2-rat': dict(FULL)}, exams=[
        {'unit': 'm2-rat', 'stage': 'app', 'score': 85, 'pass': True, 'passMark': 80, 'at': NOW - 4 * 86400000},
    ]),
    stu('s3', '박서연', 'm2', {'m2-rat': dict(FULL), 'm2-poly': dict(FULL)}, exams=[
        {'unit': 'm2-poly', 'stage': 'app', 'score': 90, 'pass': True, 'passMark': 80, 'at': NOW - 5 * 86400000},
        {'unit': 'm2-poly', 'stage': 'calc', 'score': 81, 'pass': True, 'passMark': 80, 'at': NOW - 8 * 86400000},
    ]),
    stu('s4', '최민준', 'm3', {'m3-sqrt': dict(CONCEPT)}),
    stu('s5', '정하윤', 'm2', {}),
]
WALLET = {'v': 2, 'byStudent': {'s1': {'v': 2, 'coins': 1240}, 's2': {'v': 2, 'coins': 860},
                                's3': {'v': 2, 'coins': 2100}, 's5': {'v': 2, 'coins': 300}}, 'migrated': {}}
SEED = """d=>{
  localStorage.clear(); sessionStorage.clear();
  localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
  localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
  localStorage.setItem('gns-active-student-v1','s1');
}"""

results = []


def ok(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail else ''))


def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=[
            '--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader',
            '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env=ENV)

        # ── 모바일 390×844
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, locale='ko-KR',
                                  is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.goto(BASE + 'trail.html', wait_until='domcontentloaded')
        pg.evaluate(SEED, {'s': {'app': 'x', 'version': 4, 'students': STUDENTS, 'selected': 's1'}, 'w': WALLET})
        pg.goto(BASE + 'trail.html', wait_until='networkidle')
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(OUT, 'trail-mobile-preview.png'))
        st = pg.evaluate("""()=>({
          sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
          line1: document.getElementById('line1').textContent,
          line2: document.getElementById('line2').textContent,
          tiles: [...document.querySelectorAll('.tile')].map(e=>({
             u:e.querySelector('.u').textContent, m:e.querySelector('.m').textContent,
             here:e.classList.contains('here'), past:e.classList.contains('past')})),
          go: document.getElementById('goMain').textContent,
          goSub: document.getElementById('goSub').textContent,
          coin: document.getElementById('coinN').textContent,
          streak: document.getElementById('streakN').textContent,
          week: document.getElementById('weekBig').textContent,
          weekBar: document.querySelector('#barTries .bv').textContent,
          revBar: document.querySelector('#barRev .bv').textContent,
          month: document.getElementById('monthBig').textContent,
          league: document.getElementById('leagueBody').innerText,
          fail: document.getElementById('failNote').textContent,
          font: getComputedStyle(document.body).fontFamily
        })""")
        ok('모바일: 가로 넘침 없음', st['sw'] <= st['cw'], '%s<=%s' % (st['sw'], st['cw']))
        ok('모바일: 이정표 문장 1개', bool(st['line1']) and '능선' in st['line1'], st['line1'])
        ok('모바일: 숫자 문장 1개', '정상까지' in st['line2'], st['line2'])
        ok('모바일: 앞 5칸 + 뒤 2칸', len(st['tiles']) == 7, len(st['tiles']))
        ok('모바일: 지금 칸 1개', sum(1 for t in st['tiles'] if t['here']) == 1)
        ok('모바일: 오늘의 한 칸', '식의 계산' in st['go'], st['go'])
        ok('모바일: 코인 표시', st['coin'].replace(',', '') == '1240', st['coin'])
        ok('모바일: 주간 시계', '/' in st['weekBar'] and '/' in st['revBar'], st['week'] + ' · ' + st['weekBar'] + ' · ' + st['revBar'])
        ok('모바일: 월간 시계', '디딤돌' in st['month'], st['month'])
        ok('모바일: 리그(같은 코스)', '이준' in st['league'] or '박서연' in st['league'], st['league'][:60])
        ok('모바일: 실패 문장', '합격선까지 8점' in st['fail'], st['fail'])
        ok('모바일: 콘솔 오류 0', len(errs) == 0, errs)

        # 터치 타겟 44px
        small = pg.evaluate("""()=>[...document.querySelectorAll('button,a[href],.go,.go2')]
          .filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&(r.height<44)})
          .map(e=>(e.id||e.className)+':'+Math.round(e.getBoundingClientRect().height))""")
        ok('모바일: 터치 타겟 44px 이상', len(small) == 0, small)

        # 텍스트 겹침(요소끼리 겹치는지) — 이정표·타일·하단 바
        overlap = pg.evaluate("""()=>{
          const ids=['line1','line2','tiles','goMain','whoName'];
          const boxes=ids.map(i=>{const e=document.getElementById(i);return e?{i,r:e.getBoundingClientRect()}:null}).filter(Boolean);
          const bad=[];
          for(let a=0;a<boxes.length;a++)for(let b=a+1;b<boxes.length;b++){
            const A=boxes[a].r,B=boxes[b].r;
            if(A.left<B.right-2&&B.left<A.right-2&&A.top<B.bottom-2&&B.top<A.bottom-2)bad.push(boxes[a].i+'×'+boxes[b].i);
          }
          return bad;}""")
        ok('모바일: 텍스트 영역 겹침 없음', len(overlap) == 0, overlap)

        # ── 점등 연출 (gns_pending_celebration)
        pg.evaluate("""()=>{localStorage.setItem('gns_pending_celebration', JSON.stringify(
            {unit:'m2-poly', stage:2, coins:520, studentId:'s1', at:Date.now(), from:'exam-zone.html'}));}""")
        pg.reload(wait_until='networkidle')
        pg.wait_for_timeout(500)
        lit = pg.evaluate("""()=>({celeb:document.getElementById('celeb').classList.contains('on'),
            txt:document.getElementById('celeb').innerText,
            lit:document.querySelectorAll('.tile.lit').length})""")
        ok('점등: 방금 켠 칸 연출', lit['celeb'] and lit['lit'] >= 1, lit)
        ok('점등: 성장 문장', '켜짐' in lit['txt'], lit['txt'][:50])
        pg.screenshot(path=os.path.join(OUT, 'trail-mobile-celebration.png'))

        # ── 1탭 이동 (오늘의 한 칸)
        pg.evaluate("()=>{localStorage.removeItem('gns_pending_celebration')}")
        pg.reload(wait_until='networkidle')
        pg.click('#goBtn')
        pg.wait_for_timeout(1200)
        nav = pg.evaluate("()=>({url:location.href, unit:localStorage.getItem('gns-exam-unit-v1')})")
        ok('1탭: 시험장으로 이동', 'exam-zone.html' in nav['url'] and 'unit=m2-poly' in nav['url'], nav)

        # ── 전체 보기 시트
        pg.goto(BASE + 'trail.html?view=all', wait_until='networkidle')
        pg.wait_for_timeout(700)
        sheet = pg.evaluate("""()=>({on:document.getElementById('sheet').classList.contains('on'),
            gates:document.querySelectorAll('.gate').length,
            sum:document.querySelector('.sum3').innerText})""")
        ok('전체 보기: 9관문 시트', sheet['on'] and sheet['gates'] == 9, sheet['gates'])
        ok('전체 보기: 상담 3문장', all(k in sheet['sum'] for k in ('①', '②', '③')), sheet['sum'].replace('\n', ' | '))
        pg.screenshot(path=os.path.join(OUT, 'trail-mobile-all.png'))

        # ── 학생 고르기
        pg.goto(BASE + 'trail.html', wait_until='networkidle')
        pg.wait_for_timeout(400)
        pg.click('#whoBtn')
        pick = pg.evaluate("()=>({on:document.getElementById('pick').classList.contains('on'), n:document.querySelectorAll('#pickGrid .row').length})")
        ok('학생 고르기 열림', pick['on'] and pick['n'] == 5, pick)
        pg.click('#pickGrid .row:nth-child(3)')
        pg.wait_for_timeout(400)
        who = pg.evaluate("()=>({name:document.getElementById('whoName').textContent, line1:document.getElementById('line1').textContent})")
        ok('학생 바꾸면 그 학생 등산로', who['name'] == '박서연', who)
        errs2 = errs[:]
        ok('점등·전체보기 후 콘솔 오류 0', len(errs2) == 0, errs2)
        ctx.close()

        # ── PC 1440×900
        ctx2 = browser.new_context(viewport={'width': 1440, 'height': 900}, locale='ko-KR')
        pg2 = ctx2.new_page()
        errs3 = []
        pg2.on('pageerror', lambda e: errs3.append(str(e)))
        pg2.on('console', lambda m: errs3.append(m.text) if m.type == 'error' else None)
        pg2.goto(BASE + 'trail.html', wait_until='domcontentloaded')
        pg2.evaluate(SEED, {'s': {'app': 'x', 'version': 4, 'students': STUDENTS, 'selected': 's1'}, 'w': WALLET})
        pg2.goto(BASE + 'trail.html', wait_until='networkidle')
        pg2.wait_for_timeout(900)
        pg2.screenshot(path=os.path.join(OUT, 'trail-pc-preview.png'))
        pc = pg2.evaluate("""()=>({sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth,
             cols:getComputedStyle(document.querySelector('.layout')).gridTemplateColumns,
             h:document.querySelector('.trailwrap').getBoundingClientRect().height})""")
        ok('PC: 가로 넘침 없음', pc['sw'] <= pc['cw'], '%s<=%s' % (pc['sw'], pc['cw']))
        ok('PC: 두 칸 배치', pc['cols'].count(' ') >= 1, pc['cols'])
        ok('PC: 콘솔 오류 0', len(errs3) == 0, errs3)

        # ── 크기·성능 예산
        size = os.path.getsize(os.path.join(ROOT, 'trail.html'))
        ok('trail.html 300KB 이하', size <= 300 * 1024, '%d bytes' % size)
        html = open(os.path.join(ROOT, 'trail.html'), encoding='utf-8').read()
        ok('pointer: fine 가드 없음', 'pointer: fine' not in html)
        ok('WebGL 없음', 'getContext' not in html and 'THREE' not in html)
        ctx2.close()
        browser.close()

    srv.shutdown()
    bad = [r for r in results if not r[1]]
    print('\n%d / %d PASS' % (len(results) - len(bad), len(results)))
    if bad:
        print('실패:', [b[0] for b in bad])
        raise SystemExit(1)


if __name__ == '__main__':
    main()
