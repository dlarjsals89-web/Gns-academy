#!/usr/bin/env python3
"""📊 report.html — 🤖 AI 종합 의견 · 📝 오답 맞춤 숙제지(A4) 검증

AI 호출은 모두 가짜로 가로챈다(generativelanguage.googleapis.com).
  ① 원장님 PIN 잠금 · 탭 · 기존 성적표 만들기 · 자동 코멘트 (기존 기능 보존)
  ② 🤖 AI 분석 의견 — 실제 기록(점수·단계·오답 문항·약점·메모)이 프롬프트에 실려 나가고,
     세 문단(①②③)이 #pC 와 성적표(#sheet)에 즉시 반영
  ③ 📝 AI 오답 맞춤 숙제 — 8문항 JSON → #hwSheet(A4) 렌더(로고·학생·날짜·단원·분석·문항·정답)
     · 분석/문항/정답 화면 편집 → 그대로 인쇄에 반영
     · 숙제지 인쇄: body.print-hw 로 #sheet 숨김·#hwSheet 만 A4 인쇄
     · 성적표 인쇄: print-hw 없이 #sheet 만 인쇄
     · 🔄 다시 생성
  ④ AI 키가 없을 때: 안내 + 규칙 기반 초안 폴백, 숙제는 명확히 안내하고 만들지 않음

실행: GNS_SHOT_DIR=/workspace/downloads python3 tools/report-ai-check.py
"""
import functools
import http.server
import json
import os
import socketserver
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8835
OUT = os.environ.get('GNS_SHOT_DIR', '/workspace/downloads')
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


srv = Srv(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d' % PORT

from playwright.sync_api import sync_playwright

results = []


def ok(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail != '' else ''))


def iso(y, m, d):
    return "%04d-%02d-%02d" % (y, m, d)


STU = {"app": "GNS 수학 교육과정 3D 보드게임 여정 맵", "version": 4, "students": [
    {"id": "stu-rep-1", "name": "김서연", "grade": "m2", "memo": "", "createdAt": 1,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False},
    {"id": "stu-rep-2", "name": "박준호", "grade": "m1", "memo": "", "createdAt": 1,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}],
    "selected": "stu-rep-1"}

EXAMS = {"app": "GNS", "records": [
    {"id": "ex1", "studentId": "stu-rep-1", "name": "김서연", "unit": "m2-sys", "stage": "concept",
     "score": 85, "pass": True, "at": 1793523600000, "timeMs": 612000, "wrong": ["4", "9"], "weak_points": ["이항 후 부호", "대입 순서"]},
    {"id": "ex2", "studentId": "stu-rep-1", "name": "김서연", "unit": "m2-sys", "stage": "calc",
     "score": 74, "pass": False, "at": 1794128400000, "timeMs": 705000, "wrong": ["2", "5", "7"], "weak_points": ["가감법 소거", "계산 실수"]},
    {"id": "ex3", "studentId": "stu-rep-1", "name": "김서연", "unit": "m2-ineq", "stage": "concept",
     "score": 62, "pass": False, "at": 1794733200000, "timeMs": 540000, "wrong": ["1", "3", "8"], "weak_points": ["부등호 방향", "음수 곱셈"]},
    {"id": "ex4", "studentId": "stu-rep-1", "name": "김서연", "unit": "m2-ineq", "stage": "calc",
     "score": 91, "pass": True, "at": 1795338000000, "timeMs": 498000, "wrong": ["6"], "weak_points": ["부등호 방향"]},
    {"id": "ex5", "studentId": "stu-rep-1", "name": "김서연", "unit": "m2-linfn", "stage": "concept",
     "score": 88, "pass": True, "at": 1795942800000, "timeMs": 520000, "wrong": [], "weak_points": []}],
    }

REPORT_DB = {"students": [], "records": [
    {"id": "man1", "sid": "L:stu-rep-1", "date": iso(2026, 12, 3), "unit": "m2-ineq", "score": 55, "pass": False,
     "memo": "부등식 양변에 음수를 곱할 때 부호를 바꾸지 않아 틀림 · 3번 8번"},
    {"id": "man2", "sid": "L:stu-rep-2", "date": iso(2026, 12, 2), "unit": "m1-int", "score": 70, "pass": False,
     "memo": "정수 덧셈에서 - 끼리 더할 때 부호 실수"}]}

OPINION = ("① 김서연 학생은 이번 기간 동안 연립일차방정식 개념 단계에서 85점으로 통과하며 출발이 좋았습니다. "
           "일차부등식 계산 단계에서도 평균이 62점에서 91점으로 크게 올라, 틀린 문제를 다시 붙잡는 힘이 생겼습니다.\n"
           "② 다만 연립일차방정식 계산 단계에서 가감법 소거 과정의 계산 실수가 반복되었고, 일차부등식에서는 양변에 음수를 곱할 때 부호를 바꾸지 않아 틀리는 패턴이 보였습니다.\n"
           "③ 다음 기간에는 가감법 소거와 부등식의 부호 규칙을 짧게라도 매 수업 첫 5분에 다시 확인하겠습니다. 집에서 같은 유형 세 문제만 풀어 와도 흐름이 잡힐 것입니다.")

HW_ITEMS = [
    {"no": 1, "unit": "일차부등식", "concept": "부등식의 성질", "prompt": "다음 부등식의 해를 구하시오.\n3x - 5 > 7",
     "answer": "x > 4", "solution": "3x > 12 이므로 x > 4 (양변을 3으로 나누어도 부등호 방향은 그대로)."},
    {"no": 2, "unit": "일차부등식", "concept": "음수 곱셈", "prompt": "다음 부등식의 해를 구하시오.\n-2x + 3 ≤ 11",
     "answer": "x ≥ -4", "solution": "-2x ≤ 8 에서 음수로 나누면 부등호가 뒤집혀 x ≥ -4."},
    {"no": 3, "unit": "연립일차방정식", "concept": "가감법", "prompt": "다음 연립방정식을 푸시오.\n2x + y = 7\nx − y = 2",
     "answer": "x = 3, y = 1", "solution": "두 식을 더하면 3x = 9 → x = 3, y = 7 − 6 = 1."},
    {"no": 4, "unit": "연립일차방정식", "concept": "대입법", "prompt": "다음 연립방정식을 푸시오.\ny = 2x − 1\n3x + y = 9",
     "answer": "x = 2, y = 3", "solution": "3x + (2x − 1) = 9 → 5x = 10 → x = 2, y = 3."},
    {"no": 5, "unit": "일차부등식", "concept": "정수해", "prompt": "부등식 4 − x < 2x + 7 을 만족하는 가장 작은 정수를 구하시오.",
     "answer": "-1", "solution": "-3x < 3 에서 x > -1, 가장 작은 정수는 -1."},
    {"no": 6, "unit": "연립일차방정식", "concept": "활용", "prompt": "어른 2명과 아이 3명의 입장료가 29,000원, 어른 1명과 아이 2명은 16,000원이다. 어른 1명의 입장료를 구하시오.",
     "answer": "7,000원", "solution": "2a + 3c = 29000, a + 2c = 16000 을 풀면 a = 7000."},
    {"no": 7, "unit": "일차부등식", "concept": "부등식의 활용", "prompt": "한 권에 1,200원인 공책을 사고 3,000원짜리 필통도 함께 사려 한다. 15,000원 이하로 공책을 최대 몇 권 살 수 있는지 구하시오.",
     "answer": "10권", "solution": "1200n + 3000 ≤ 15000 → n ≤ 10."},
    {"no": 8, "unit": "연립일차방정식", "concept": "서술형", "prompt": "연립방정식 3x + 2y = 12, x − 2y = 4 를 풀고, 가감법으로 푼 이유를 한 문장으로 쓰시오.",
     "answer": "x = 4, y = 0", "solution": "두 식을 더하면 4x = 16 → x = 4, y = 0. y의 계수가 서로 반대라 가감법이 빠르다."},
]


def gem_text(text):
    return json.dumps({"candidates": [{"content": {"parts": [{"text": text}]}, "finishReason": "STOP"}]}, ensure_ascii=False)


def seed(page, settings):
    page.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      sessionStorage.setItem('gns-admin-session', String(Date.now()));
      localStorage.setItem('gns-students-v1', JSON.stringify(d.stu));
      localStorage.setItem('gns-exams-v1', JSON.stringify(d.exams));
      localStorage.setItem('gns-report-v1', JSON.stringify(d.rep));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-cloud-v1', JSON.stringify({v:1,url:'https://demo.supabase.co',key:'anon-demo'}));
    })();""" % json.dumps({"stu": STU, "exams": EXAMS, "rep": REPORT_DB, "settings": settings}, ensure_ascii=False))
    page.add_init_script("window.print = function(){ window.__prints = (window.__prints||0)+1; };")


def pick_kim(page):
    page.evaluate("""() => {
      const s = document.getElementById('pS');
      const o = [...s.options].find(x => x.text.indexOf('김서연') === 0);
      if (o) { s.value = o.value; s.dispatchEvent(new Event('change')); }
    }""")


def set_period(page):
    page.fill('#pA', iso(2026, 11, 1))
    page.fill('#pB', iso(2026, 12, 8))
    pick_kim(page)
    page.wait_for_timeout(200)


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])

    # ================= ② AI 의견 + ③ 맞춤 숙제 (키 있음) =================
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: errs.append('reqfail:' + r.url + ' :: ' + str(r.failure)))
    seed(page, {"apiKey": "TESTKEY", "model": "gemini-3.5-flash", "sync": True, "server": True, "dual": True, "v2": True})

    seen = {"opinion": [], "hw": []}

    def route_ai(route):
        body = route.request.post_data or ''
        try:
            prompt = json.loads(body)["contents"][0]["parts"][0]["text"]
        except Exception:
            prompt = body
        if '오답 맞춤 숙제' in prompt:
            seen["hw"].append(prompt)
            route.fulfill(status=200, content_type='application/json',
                          body=gem_text(json.dumps({"analysis":
                              "가감법으로 두 식을 더할 때 y의 부호를 놓쳐 소거가 되지 않는 경우가 반복되었습니다. "
                              "일차부등식에서는 양변에 음수를 곱한 뒤 부등호 방향을 바꾸지 않아 계산 단계에서 점수가 떨어졌습니다.",
                              "focus": "중2 · 일차부등식, 연립일차방정식",
                              "items": HW_ITEMS}, ensure_ascii=False)))
        else:
            seen["opinion"].append(prompt)
            route.fulfill(status=200, content_type='application/json', body=gem_text(OPINION))
    page.route('**/generativelanguage.googleapis.com/**', route_ai)
    page.route('**/demo.supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))

    dialogs_main = []
    page.on('dialog', lambda d: (dialogs_main.append(d.message), d.accept()))
    page.goto(BASE + '/report.html', wait_until='networkidle')
    page.wait_for_timeout(700)
    ok('① 원장님 PIN 잠금 통과', page.evaluate("() => getComputedStyle(document.getElementById('rgate')).display") == 'none')
    ok('② 학생·기록이 실제 데이터로 읽힘', page.evaluate("() => document.getElementById('rCnt').textContent").find('5') >= 0,
       page.evaluate("() => document.getElementById('rCnt').textContent"))
    ok('③ AI 연결 상태 표시', 'AI 연결됨' in page.inner_text('#aiStat'), page.inner_text('#aiStat'))

    page.click('nav button[data-t="rep"]')
    page.fill('#pA', iso(2026, 11, 1))
    page.fill('#pB', iso(2026, 12, 8))
    pick_kim(page)
    page.wait_for_timeout(200)
    ok('④ 성적표 학생 선택', page.eval_on_selector('#pS', 'e => e.options[e.selectedIndex].text').startswith('김서연'),
       page.eval_on_selector('#pS', 'e => e.options[e.selectedIndex].text'))

    # 기존 기능: 성적표 만들기 · 자동 코멘트
    page.click('#pGo')
    page.wait_for_timeout(300)
    body_sheet = page.inner_text('#sheet')
    ok('⑤ 기존 성적표 만들기 정상', '학습 성적표' in body_sheet and '김서연' in body_sheet, len(body_sheet))
    ok('⑥ 기존 자동 코멘트 정상', '통과율' in body_sheet and '보완할 개념' in body_sheet)

    # 🤖 AI 분석 의견
    page.click('#pAi')
    page.wait_for_function("() => !document.getElementById('pAi').disabled", timeout=15000)
    pC = page.input_value('#pC')
    ok('⑦ AI 의견이 코멘트 칸에 들어감', pC.startswith('①') and '②' in pC and '③' in pC, pC[:60])
    ok('⑧ 성적표 미리보기에 즉시 반영', '가감법 소거' in page.inner_text('#sheet'))
    op = seen['opinion'][0] if seen['opinion'] else ''
    ok('⑨ 프롬프트에 실제 기록(점수·오답 문항·약점·메모)', '85점' in op and '틀린 문항 2,5,7' in op and '가감법 소거' in op and '부호를 바꾸지 않아' in op,
       op.count('\n'))
    ok('⑩ 프롬프트에 학생·기간·존댓말 규칙', '김서연 (중2)' in op and '존댓말' in op and '지어내지 않는다' in op)

    # 📝 AI 오답 맞춤 숙제
    page.select_option('#hN', '8')
    page.click('#hGo')
    page.wait_for_function("() => document.getElementById('hwSheet').classList.contains('has')", timeout=15000)
    page.wait_for_timeout(600)
    hw = page.inner_text('#hwSheet')
    ok('⑪ 숙제지가 A4 시트로 뜸', '오답 맞춤 숙제' in hw and '김서연' in hw, len(hw))
    ok('⑫ 로고·학생·날짜·단원·분석', page.eval_on_selector('#hwSheet .hwhead img', 'e => !!e.getAttribute("src")') and
       '중2' in hw and '일차부등식' in hw and '오답 원인 분석' in hw and '가감법' in hw)
    ok('⑬ 문항 8개 + 정답·풀이 페이지', page.eval_on_selector_all('#hwSheet .hwq', 'a => a.length') == 8 and
       page.eval_on_selector_all('#hwSheet .hwans li', 'a => a.length') == 8,
       page.eval_on_selector_all('#hwSheet .hwq', 'a => a.length'))
    ok('⑭ 숙제지 버튼 줄 노출', not page.is_hidden('#hwBar'))
    hp = seen['hw'][0] if seen['hw'] else ''
    ok('⑮ 숙제 프롬프트에 미통과 단원·오답 문항·8문항 지시', '미통과' in hp and '일차부등식' in hp and '8문항' in hp and '틀린 문항' in hp)

    # 화면에서 바로 편집 → 인쇄에 반영
    page.evaluate("""() => {
      const q = document.querySelector('#hwSheet .hwq .p');
      q.focus(); q.textContent = '다음 부등식의 해를 구하시오. (고친 문제) 5x - 2 > 3';
    }""")
    page.wait_for_timeout(150)
    ok('⑯ 문항 화면 편집', '고친 문제' in page.inner_text('#hwSheet'))

    # 숙제지 인쇄 모드
    page.click('#hPr')
    page.wait_for_timeout(250)
    ok('⑰ 숙제지 인쇄 버튼이 print() 호출', page.evaluate("() => (window.__prints||0) > 0"))
    ok('⑱ 인쇄 중 body.print-hw', page.evaluate("() => document.body.classList.contains('print-hw')"))
    page.emulate_media(media='print')
    page.wait_for_timeout(150)
    disp = page.evaluate("""() => ({
      sheet: getComputedStyle(document.getElementById('sheet')).display,
      hw: getComputedStyle(document.getElementById('hwSheet')).display,
      header: getComputedStyle(document.querySelector('header')).display })""")
    ok('⑲ 인쇄: 숙제지만 보이고 성적표·헤더 숨김', disp['hw'] != 'none' and disp['sheet'] == 'none' and disp['header'] == 'none', disp)
    pdf_hw = os.path.join(OUT, 'report-ai-homework-print.pdf')
    page.pdf(path=pdf_hw, format='A4', print_background=True)
    ok('⑳ 숙제지 PDF 저장', os.path.exists(pdf_hw) and os.path.getsize(pdf_hw) > 8000, os.path.getsize(pdf_hw) if os.path.exists(pdf_hw) else 0)
    page.emulate_media(media='screen')
    page.wait_for_timeout(2200)
    ok('㉑ 인쇄 뒤 print-hw 해제', not page.evaluate("() => document.body.classList.contains('print-hw')"))

    # 성적표 인쇄 모드 — 숙제지는 빠지고 성적표만
    page.click('#pPr')
    page.wait_for_timeout(250)
    page.emulate_media(media='print')
    page.wait_for_timeout(150)
    d2 = page.evaluate("""() => ({
      sheet: getComputedStyle(document.getElementById('sheet')).display,
      hw: getComputedStyle(document.getElementById('hwSheet')).display })""")
    ok('㉒ 성적표 인쇄: 성적표만 보이고 숙제지 숨김', d2['sheet'] != 'none' and d2['hw'] == 'none', d2)
    page.emulate_media(media='screen')

    # 다시 생성
    n0 = len(seen['hw'])
    page.click('#hRe')
    page.wait_for_function("() => !document.getElementById('hRe').disabled", timeout=15000)
    page.wait_for_timeout(500)
    ok('㉓ 🔄 다시 생성', len(seen['hw']) == n0 + 1 and page.eval_on_selector_all('#hwSheet .hwq', 'a => a.length') == 8,
       len(seen['hw']))

    # 고친 숙제지를 새로 만들 때는 확인을 받는다
    dialogs_main.clear()
    page.click('#hGo')
    page.wait_for_timeout(400)
    ok('㉓-1 고친 숙제지를 덮어쓰기 전 확인', any('새로 만들까요' in m for m in dialogs_main), dialogs_main)

    # 정답 미포함 옵션
    page.uncheck('#hSol')
    page.click('#hGo')
    page.wait_for_function("() => !document.getElementById('hGo').disabled", timeout=15000)
    page.wait_for_timeout(500)
    ok('㉔ 정답·풀이 미포함 옵션', page.eval_on_selector_all('#hwSheet .hwans', 'a => a.length') == 0 and
       page.eval_on_selector_all('#hwSheet .hwq', 'a => a.length') == 8)
    page.check('#hSol')
    page.click('#hGo')
    page.wait_for_function("() => !document.getElementById('hGo').disabled", timeout=15000)
    page.wait_for_timeout(700)

    # PC 스크린샷 (성적표 + 숙제지가 함께 보이는 화면)
    pick_kim(page)
    page.click('#pGo')
    page.wait_for_timeout(300)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(200)
    shot = os.path.join(OUT, 'report-ai-homework-pc.png')
    page.screenshot(path=shot, full_page=True)
    ok('㉕ PC 스크린샷 저장', os.path.exists(shot), shot)

    # 모바일 화면 확인
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR', is_mobile=True, has_touch=True)
    mp = mctx.new_page()
    merrs = []
    mp.on('pageerror', lambda e: merrs.append(str(e)))
    seed(mp, {"apiKey": "TESTKEY", "model": "gemini-3.5-flash"})
    mp.route('**/generativelanguage.googleapis.com/**', route_ai)
    mp.route('**/demo.supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
    mp.goto(BASE + '/report.html', wait_until='networkidle')
    mp.wait_for_timeout(600)
    mp.click('nav button[data-t="rep"]')
    set_period(mp)
    mp.click('#pGo')
    mp.wait_for_timeout(400)
    mw = mp.evaluate("() => ({ sheet: getComputedStyle(document.getElementById('sheet')).width, doc: document.documentElement.scrollWidth, vw: innerWidth })")
    ok('㉖ 모바일: 가로 넘침 없음', mw['doc'] <= mw['vw'] + 2, mw)
    mp.evaluate("() => document.getElementById('sheet').scrollIntoView()")
    mp.wait_for_timeout(200)
    mp.screenshot(path=os.path.join(OUT, 'report-ai-homework-mobile.png'))
    mp.click('#hGo')
    mp.wait_for_function("() => document.getElementById('hwSheet').classList.contains('has')", timeout=15000)
    mp.wait_for_timeout(500)
    mp.locator('#hwSheet').screenshot(path=os.path.join(OUT, 'report-ai-homework-mobile-hw.png'))
    ok('㉗ 모바일 숙제지: 종이 너비를 풀어 한 줄로 읽힘', mp.evaluate("() => {const s = document.getElementById('hwSheet'); const r = s.getBoundingClientRect(); return r.width <= innerWidth + 2 && getComputedStyle(s).width !== '210mm';}"))
    ok('㉘ 모바일 콘솔 오류 없음', not merrs, merrs)
    mctx.close()

    ok('㊲ 콘솔·페이지 오류 0건', not errs, errs[:3])
    ctx.close()

    # ================= ④ AI 키 없음 → 폴백 =================
    ctx2 = browser.new_context(viewport={"width": 1280, "height": 900}, locale='ko-KR')
    p2 = ctx2.new_page()
    e2 = []
    p2.on('pageerror', lambda e: e2.append(str(e)))
    seed(p2, {"apiKey": "", "model": "gemini-3.5-flash", "server": True})
    dialogs = []
    p2.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    p2.goto(BASE + '/report.html', wait_until='networkidle')
    p2.wait_for_timeout(600)
    ok('㉛ 키 없음 안내 문구', 'AI 키가 없어' in p2.inner_text('#aiStat'), p2.inner_text('#aiStat'))
    p2.click('nav button[data-t="rep"]')
    p2.fill('#pA', iso(2026, 11, 1))
    p2.fill('#pB', iso(2026, 12, 8))
    pick_kim(p2)
    p2.click('#pAi')
    p2.wait_for_timeout(600)
    pC2 = p2.input_value('#pC')
    ok('㉜ AI 의견: 규칙 기반 초안 폴백 + 안내', pC2.startswith('이번 기간') and any('AI 키가 없어' in m for m in dialogs), pC2[:40])
    p2.click('#hGo')
    p2.wait_for_timeout(500)
    ok('㉝ 숙제: 키 없으면 명확히 안내하고 만들지 않음',
       any('AI 키가 없어 맞춤 숙제' in m for m in dialogs) and not p2.evaluate("() => document.getElementById('hwSheet').classList.contains('has')"))
    ok('㉞ 폴백 화면 오류 없음', not e2, e2[:2])
    ctx2.close()

    # ================= ⑤ 잠금: PIN 없이 열면 가려짐 =================
    ctx3 = browser.new_context(viewport={"width": 1280, "height": 900}, locale='ko-KR')
    p3 = ctx3.new_page()
    p3.add_init_script("localStorage.clear();")
    p3.goto(BASE + '/report.html', wait_until='networkidle')
    p3.wait_for_timeout(500)
    ok('㉟ 원장님 PIN 없으면 잠금 화면', p3.evaluate("() => getComputedStyle(document.getElementById('rgate')).display") != 'none')
    ok('㊱ 잠금 화면에 숙제지·성적표 안 보임', p3.is_hidden('#hwSheet'))
    ctx3.close()

    browser.close()

print()
bad = [r for r in results if not r[1]]
print('총 %d개 · PASS %d · FAIL %d' % (len(results), len(results) - len(bad), len(bad)))
for r in bad:
    print('  FAIL:', r[0], '::', r[2])
raise SystemExit(1 if bad else 0)
