#!/usr/bin/env python3
"""라이브 검증 — 스캔 자동 채점 파이프라인(▶ 바로 시작·자동 채점 기본 ON·오류 배너)이
GitHub Pages 에 실제로 올라갔는지 + 화면 콘솔 오류 0 + 스크린샷.
"""
import json, os, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = 'https://dlarjsals89-web.github.io/Gns-academy/'
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)
res = []


def ok(n, c, d=''):
    res.append((n, bool(c), d))
    print(('PASS ' if c else 'FAIL ') + n + (' :: ' + str(d) if d else ''))


def get(u):
    try:
        return urllib.request.urlopen(u + '?cb=' + str(int(time.time())), timeout=25).read().decode('utf-8', 'ignore')
    except Exception as e:
        return ''


# 1) 배포 대기 — 새 코드가 실제로 올라올 때까지
txt, sw = '', ''
for i in range(50):
    txt = get(BASE + 'exam-zone.html')
    sw = get(BASE + 'sw.js')
    if 'scanBootBtn' in txt and 'exam-scan-auto' not in sw and "gns-shell-2026-12-08-8" in sw:
        break
    time.sleep(4)
ok('라이브 exam-zone.html 에 ▶ 스캔 폴더 바로 시작 버튼', 'scanBootBtn' in txt and '스캔 폴더 바로 시작' in txt,
   len(txt))
ok('라이브에 1쪽만으로 지금 채점', '1쪽만으로 지금 채점' in txt)
ok('라이브에 자리 우회/비우기 로직', 'scanResolveSlot' in txt and '#done' in txt)
ok('라이브 sw.js 캐시 버전 갱신', 'gns-shell-2026-12-08-8' in sw, sw.split('\n')[9][:60] if sw else 'none')

STU = {"id": "stu-live", "name": "라이브확인", "grade": "e4", "memo": "", "createdAt": 1,
       "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}
SET = {"apiKey": "", "model": "", "sync": False, "server": False, "dual": False, "v2": True}

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:120]) if m.type == 'error' else None)
    pg.add_init_script("""(() => {
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify({app:'GNS',version:4,students:[%s],selected:'stu-live'}));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(%s));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last:'stu-live'}));
      localStorage.setItem('gns-scan-auto', '1');
      try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}
    })();""" % (json.dumps(STU, ensure_ascii=False), json.dumps(SET)))
    pg.goto(BASE + 'exam-zone.html', wait_until='networkidle')
    pg.wait_for_timeout(1200)
    ok('라이브 화면이 열리고 스캔 버튼 보임',
       pg.is_visible('#scanBtn') and '스캔 폴더' in pg.inner_text('#scanBtn'))
    ok('▶ 바로 시작 버튼은 폴더를 저장해 둔 PC에서만 보인다 (처음엔 숨김)',
       pg.is_hidden('#scanBootBtn'))
    st = pg.evaluate("() => window.__GNS_EXAM__.scan.state()")
    ok('☑ 자동 채점 기본 ON', st['auto'] is True and pg.is_checked('#scanAuto'), st['auto'])
    ok('🧭 단원 자동 인식 기본 ON', st['autoUnit'] is True)
    ok('라이브 콘솔 오류 0', not errs, errs[:3])
    pg.screenshot(path=os.path.join(OUT, 'live-exam-scan-boot.png'))
    print('SHOT', os.path.join(OUT, 'live-exam-scan-boot.png'))
    br.close()

bad = [r for r in res if not r[1]]
print('\n==== %d/%d PASS ====' % (len(res) - len(bad), len(res)))
for n, _, d in bad:
    print('FAILED:', n, d)
raise SystemExit(1 if bad else 0)
