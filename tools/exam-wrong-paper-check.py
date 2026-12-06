#!/usr/bin/env python3
"""🚨 다른 단원 시험지 100점 오판 차단 — exam-zone.html 라이브 검증

브라우저에서 실제 채점 흐름을 돌린다. Gemini 호출은 가짜로 가로채고,
가장 나쁜 응답(사진은 다른 단원인데 score=100·passed=true)을 넣어 본다.

  ① 다른 단원 시험지 + 모델이 paper_mismatch=true·100점   → 0점·불합격·빨간 배너·확정 차단
  ② 모델이 paper_mismatch=false 라고 거짓말 + 다른 단원 코드 → 클라이언트가 코드로 잡아 0점
  ③ 정상 단원 시험지(코드 일치·100점)                      → 100점 통과·정상 확정

실행: python3 tools/exam-wrong-paper-check.py
"""
import functools
import http.server
import json
import os
import socketserver
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8813
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


handler = functools.partial(Q, directory=ROOT)


class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


srv = Srv(('127.0.0.1', PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d' % PORT

from playwright.sync_api import sync_playwright

results = []


def ok(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail != '' else ''))


STUDENTS = {
    "app": "GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업",
    "version": 4,
    "students": [
        {"id": "stu-wp-1", "name": "차단테스트", "grade": "e4", "memo": "", "createdAt": 1,
         "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}
    ],
    "selected": "stu-wp-1"
}
SETTINGS = {"apiKey": "TEST-API-KEY", "model": "gemini-3.5-flash-lite", "sync": True}


def seed(page, unit):
    page.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-exam-unit-v1', d.unit);
      localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last: 'stu-wp-1'}));
      localStorage.setItem('gns-active-student-v1', 'stu-wp-1');
    })();""" % json.dumps({"students": STUDENTS, "settings": SETTINGS, "unit": unit}, ensure_ascii=False))


def attach_errors(page):
    errs = []
    page.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    return errs


def fake_gemini(text_obj):
    body = {"candidates": [{"content": {"parts": [{"text": json.dumps(text_obj, ensure_ascii=False)}]}}]}
    return json.dumps(body, ensure_ascii=False)


def shot(page, name):
    """화면 캡처는 참고용 — 소프트웨어 렌더러에서 가끔 죽으므로 검증 결과에는 영향이 없게 한다."""
    try:
        page.evaluate("() => { const el = document.querySelector('#res1'); const bar = document.querySelector('.topbar'); const off = (bar ? bar.getBoundingClientRect().height : 0) + 14; if (el) window.scrollTo(0, Math.max(0, el.getBoundingClientRect().top + (window.pageYOffset || 0) - off)); }")
        page.wait_for_timeout(900)
        page.screenshot(path=os.path.join(OUT, name))
        print('SHOT ' + name)
    except Exception as e:
        print('SHOT skip (' + name + '): ' + str(e)[:80])


def text_of(page, sel):
    el = page.query_selector(sel)
    return el.inner_text().strip() if el else None


def grade(page, fake):
    """가짜 Gemini 응답을 물려 1번 자리 채점을 실행하고 결과를 기다린다."""
    page.unroute('**/generativelanguage.googleapis.com/**')
    page.route('**/generativelanguage.googleapis.com/**',
               lambda route: route.fulfill(status=200, content_type='application/json',
                                           body=fake_gemini(fake)))
    page.evaluate("() => { window.__GNS_EXAM__.sample(1); }")
    page.wait_for_timeout(500)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }",
                           timeout=30000)
    page.wait_for_timeout(400)
    return page.evaluate("() => { const r = window.__GNS_EXAM__.entry(1).result; return r ? {score: r.score, passed: r.passed, wrongPaper: !!r.wrongPaper, why: (r.wrongInfo||{}).why, items: (r.items||[]).length, summary: r.summary, official: !!r.official} : null; }")


def items_for(page, unit, stage, page_no=1):
    return page.evaluate("""([unit, stage, pg]) => {
      const k = window.__GNS_EXAM__.keyOf(unit);
      const sh = k && k.stages && k.stages[stage];
      const page = sh && sh.pages && sh.pages[pg - 1];
      const out = [];
      ((page && page.parts) || []).forEach(p => (p.items || []).forEach(it => out.push({
        no: it.no, part: p.id, page: pg, ok: true, points: it.points, max: it.points,
        prompt: it.prompt || ('문항 ' + it.no), student_answer: '정답', correct_answer: it.answer || ''
      })));
      return out;
    }""", [unit, stage, page_no])


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path='/workspace/work/chrome/chrome-linux/chromium',
        args=['--no-sandbox', '--disable-dev-shm-usage'],
        env={'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib'})

    # ================================================================
    # ① 초4-01 을 선택해 놓고 중2-05 시험지를 찍었다 — 모델이 100점·통과·불일치 플래그
    # ================================================================
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, locale='ko-KR')
    page = ctx.new_page()
    errs = attach_errors(page)
    seed(page, 'e34-num')
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(800)
    ok('① 선택 단원 = 초4-01 네 자리 수', '네 자리 수' in (text_of(page, '#unitTag') or ''), text_of(page, '#unitTag'))

    r1 = grade(page, {"score": 100, "passed": True, "confidence": 0.99,
                      "paper_mismatch": True, "paper_code": "중2-05", "paper_title": "이차함수", "paper_stage": "응용·심화",
                      "summary": "⚠️ 다른 시험지입니다. 사진은 중2-05인데 현재 선택은 초4-01입니다.",
                      "correct_count": 12, "total_items": 12,
                      "items": [{"no": i, "part": "A", "ok": True, "points": 1, "max": 1, "prompt": "문항"} for i in range(1, 13)]})
    ok('① 모델 응답은 100점·통과였음', True, r1)
    ok('① 클라이언트가 0점으로 강제', r1 and r1['score'] == 0 and r1['passed'] is False, r1)
    ok('① wrongPaper 표시', r1 and r1['wrongPaper'] is True and r1['why'] == 'model', r1)
    ok('① 문항별 결과 비움 (오판 목록 숨김)', r1 and r1['items'] == 0, r1 and r1['items'])
    ok('① 화면 점수 0점', '0' in (text_of(page, '#score1') or ''), text_of(page, '#score1'))
    ok('① 통과 배지 = 다른 시험지·확정 차단', '다른 시험지' in (text_of(page, '#pass1') or ''), text_of(page, '#pass1'))
    wb = page.query_selector('#wrongBox1')
    ok('① 빨간 경고 배너 표시', bool(wb) and wb.is_visible(), text_of(page, '#wrongBox1'))
    wtxt = text_of(page, '#wrongBox1') or ''
    ok('① 배너에 읽은 시험지·선택 시험지 모두 표기',
       '중2-05' in wtxt and '초4-01' in wtxt, wtxt.replace('\n', ' | '))
    geo = page.evaluate("""() => {
      const b = document.querySelector('.topbar');
      const w = document.querySelector('#wrongBox1');
      return {header: b ? Math.round(b.getBoundingClientRect().height) : 0,
              bannerTop: w ? Math.round(w.getBoundingClientRect().top) : null,
              scrollY: Math.round(window.scrollY)};
    }""")
    ok('① 자동 스크롤 뒤에도 경고 배너가 상단 바에 가리지 않음',
       geo['bannerTop'] is not None and geo['bannerTop'] >= geo['header'], geo)
    cb = page.query_selector('#confirm1')
    ok('① 최종 확정 버튼 잠김', cb is not None and cb.is_disabled(), cb and cb.inner_text())
    ok('① 점수 직접 조정 숨김', not page.is_visible('#adjust1'), page.is_visible('#adjust1'))
    # 버튼이 잠겨 있어도 확정 함수를 직접 불러도 막히는지
    page.evaluate("() => { window.__GNS_EXAM__.confirm(1); }")
    page.wait_for_timeout(500)
    ok('① 확정 함수 직접 호출도 차단 (PIN 창 없음)', page.query_selector('#gpIn') is None,
       text_of(page, '#toast'))
    ok('① 확정되지 않음', page.evaluate("() => !!window.__GNS_EXAM__.entry(1).confirmed") is False)
    shot(page, 'exam-wrong-paper-1.png')
    ok('① 콘솔 에러 0', len(errs) == 0, errs[:5])

    # ================================================================
    # ② 모델이 paper_mismatch=false 라고 거짓말 — 다른 단원 코드(초4-01)로 클라이언트가 잡는다
    # ================================================================
    ctx2 = browser.new_context(viewport={"width": 1440, "height": 1000}, locale='ko-KR')
    page2 = ctx2.new_page()
    errs2 = attach_errors(page2)
    seed(page2, 'm2-linfn')
    page2.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page2.wait_for_timeout(800)
    ok('② 선택 단원 = 중2 일차함수', '일차함수' in (text_of(page2, '#unitTag') or ''), text_of(page2, '#unitTag'))

    r2 = grade(page2, {"score": 100, "passed": True, "confidence": 0.98, "paper_mismatch": False,
                       "paper_code": "초4-01", "paper_title": "네 자리 수", "paper_stage": "개념",
                       "summary": "모두 정답입니다.",
                       "correct_count": 12, "total_items": 12,
                       "items": [{"no": i, "part": "A", "ok": True, "points": 1, "max": 1, "prompt": "문항"} for i in range(1, 13)]})
    ok('② 거짓 플래그여도 코드 불일치로 0점', r2 and r2['score'] == 0 and r2['passed'] is False, r2)
    ok('② 사유 = code', r2 and r2['wrongPaper'] is True and r2['why'] == 'code', r2)
    ok('② 요약이 다른 시험지 안내로 교체', r2 and '다른 시험지' in (r2['summary'] or ''), r2 and r2['summary'])
    wtxt2 = text_of(page2, '#wrongBox1') or ''
    ok('② 배너에 초4-01 · 중2 선택 표기', '초4-01' in wtxt2 and ('중2' in wtxt2), wtxt2.replace('\n', ' | '))
    page2.evaluate("() => { window.__GNS_EXAM__.confirm(1); }")
    page2.wait_for_timeout(400)
    ok('② 확정 차단', page2.evaluate("() => !!window.__GNS_EXAM__.entry(1).confirmed") is False and page2.query_selector('#gpIn') is None)
    shot(page2, 'exam-wrong-paper-2.png')
    ok('② 콘솔 에러 0', len(errs2) == 0, errs2[:5])

    # ================================================================
    # ③ 정상 — 같은 단원 시험지(코드 일치, 전 문항 정답) → 100점 통과 · 정상 확정
    # ================================================================
    ctx3 = browser.new_context(viewport={"width": 1440, "height": 1000}, locale='ko-KR')
    page3 = ctx3.new_page()
    errs3 = attach_errors(page3)
    seed(page3, 'e34-num')
    page3.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page3.wait_for_timeout(800)
    page3.evaluate("() => { window.__GNS_EXAM__.sample(1); }")
    page3.wait_for_timeout(400)
    good_items = items_for(page3, 'e34-num', 'concept', 1)
    ok('③ 정답표 1쪽 문항을 읽음', len(good_items) >= 10, len(good_items))
    r3 = grade(page3, {"score": 100, "passed": True, "confidence": 0.97, "paper_mismatch": False,
                       "paper_code": "e34-num", "paper_title": "네 자리 수", "paper_stage": "개념",
                       "summary": "모두 정답입니다.", "correct_count": len(good_items), "total_items": len(good_items),
                       "items": good_items, "weak_points": []})
    ok('③ 정상 100점 유지', r3 and r3['score'] == 100 and r3['passed'] is True, r3)
    ok('③ wrongPaper 아님', r3 and r3['wrongPaper'] is False, r3)
    ok('③ 배너 숨김', not (page3.query_selector('#wrongBox1') and page3.query_selector('#wrongBox1').is_visible()))
    ok('③ 문항별 결과 표시', len(page3.query_selector_all('#items1 .bd-item')) == len(good_items),
       len(page3.query_selector_all('#items1 .bd-item')))
    cb3 = page3.query_selector('#confirm1')
    ok('③ 확정 버튼 열림', cb3 is not None and not cb3.is_disabled(), cb3 and cb3.inner_text())

    # 최종 확정 (PIN 9393 · 2쪽 미촬영 확인창은 수락)
    page3.on('dialog', lambda d: d.accept())
    page3.click('#confirm1')
    page3.wait_for_selector('#gpIn', timeout=5000)
    page3.fill('#gpIn', '9393')
    page3.wait_for_timeout(1800)
    ok('③ 확정됨', page3.evaluate("() => !!window.__GNS_EXAM__.entry(1).confirmed") is True)
    ok('③ 확정 박스 표시', page3.is_visible('#confirmed1'), text_of(page3, '#confirmedText1'))
    saved = page3.evaluate("""() => {
      const st = JSON.parse(localStorage.getItem('gns-students-v1') || '{}');
      const s = (st.students || [])[0] || {};
      return {conquest: s.conquest || {}, exams: (s.exams || []).slice(-1)};
    }""")
    ok('③ 진도에 100점 기록', saved['conquest'].get('e34-num', {}).get('concept') is True and
       (saved['exams'] or [{}])[0].get('score') == 100, saved)
    shot(page3, 'exam-wrong-paper-3-normal.png')
    ok('③ 콘솔 에러 0', len(errs3) == 0, errs3[:5])

    browser.close()

bad = [r for r in results if not r[1]]
print('\n%d/%d 통과' % (len(results) - len(bad), len(results)))
if bad:
    print('실패:')
    for n, _, d in bad:
        print('  ✗', n, '::', d)
    raise SystemExit(1)
print('모든 검사 통과')
