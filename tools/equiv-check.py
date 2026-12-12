#!/usr/bin/env python3
"""🧮 시험장 채점 오판 방지 3종 — exam-zone.html 검증

① 수식 동치 자동 구제기: 표기만 다른 같은 값(0.5 = 1/2, 1x = x, 2x-3 = -3+2x …)은 맞게,
   다른 값은 절대 맞게 만들지 않는지 — 정/오답 경계 케이스를 하나씩 확인
② 동치 구제가 서술형·형식 강제(기약분수 등)·원장님 조정 문항에서는 일어나지 않는지
③ 'AI 오판 의심' 노란 배지: 부호 반대 · 흔한 숫자 오인 · 분수 슬래시 누락
④ 실제 채점 흐름: AI가 ok=false 로 준 답이 동치면 만점으로 승격되고 총점이 다시 계산되는지,
   의심 문항이 카드·요약에 표시되는지 (AI 호출은 모두 가짜로 가로챈다)
⑤ buildPrompt·buildReadPrompt 에 취소선·지우개 지시가 들어갔는지 (실제 요청 본문으로 확인)
⑥ JS 콘솔·문법 에러 0건

실행: python3 tools/equiv-check.py
"""
import functools
import http.server
import json
import os
import socketserver
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8831
OUT = os.environ.get('GNS_SHOT_DIR', '/tmp/gns-shots')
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

# 이 작업장의 크로미움(헤드리스) — 필요한 라이브러리가 함께 들어 있는 사본
ENV = {
    'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
    'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
    'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
}
CHROME = '/workspace/work/chrome/chrome-linux/chromium' if os.path.exists('/workspace/work/chrome/chrome-linux/chromium') else None

results = []


def ok(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail != '' else ''))


STUDENTS = {"app": "GNS", "version": 4, "students": [
    {"id": "stu-eq-1", "name": "동치테스트", "grade": "e4", "memo": "", "createdAt": 1,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}], "selected": "stu-eq-1"}


def seed(page, settings, admin=False):
    page.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last: 'stu-eq-1'}));
      localStorage.setItem('gns-active-student-v1', 'stu-eq-1');
      if (%s) sessionStorage.setItem('gns-admin-session', String(Date.now()));
    })();""" % (json.dumps({"students": STUDENTS, "settings": settings}, ensure_ascii=False), 'true' if admin else 'false'))


def items_for(page):
    return page.evaluate("""() => {
      const k = window.__GNS_EXAM__.keyOf('e34-num');
      const sh = k && k.stages && k.stages.concept;
      const pg = sh && sh.pages && sh.pages[0];
      const out = [];
      ((pg && pg.parts) || []).forEach(p => (p.items || []).forEach(it => out.push({
        no: it.no, part: p.id, page: 1, ok: true, points: it.points, max: it.points,
        prompt: it.prompt || ('문항 ' + it.no), student_answer: String(it.answer || '1'), correct_answer: String(it.answer || '1')
      })));
      return out;
    }""")


def gem(obj):
    return json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(obj, ensure_ascii=False)}]}}]}, ensure_ascii=False)


def enter_pin(page):
    page.wait_for_selector('#gpIn', timeout=5000)
    page.fill('#gpIn', '9393')
    page.keyboard.press('Enter')
    page.wait_for_timeout(400)


SETTINGS = {"apiKey": "TEST", "model": "gemini-3.5-flash", "sync": True, "server": False, "dual": True, "v2": True}

# ────────────────────────────── ① 동치 비교기 단위 검사 ──────────────────────────────
EQ_TRUE = [
    ("3", "3.0"), ("+3", "3"), ("-3", "−3"), ("３", "3"),            # 정수·부호·전각
    ("0.5", "1/2"), ("0.5", "2/4"), ("0.25", "1/4"), ("6/4", "1.5"),  # 소수 = 분수
    ("1 1/6", "7/6"), ("-1.5", "-3/2"),                              # 대분수·음수
    ("1x", "x"), ("-1x", "-x"), ("3x + 3x", "6x"), ("x×3", "3x"),     # 단항식·곱셈
    ("10x/3", "(10/3)x"),                                             # 계수 분수
    ("2x - 3", "-3 + 2x"), ("x^2 + 2x + 1", "1 + 2x + x^2"),          # 다항식·교환
    ("x²", "x^2"), ("2√3", "2*√3"), ("3π", "3*π"), ("2·3", "6"),      # 위첨자·무리수·원주율
]
EQ_FALSE = [
    ("2/3", "3/2"), ("x+1", "x-1"), ("2x", "2x^2"), ("1/2", "1/3"), ("3", "4"),
    ("x", "2x"), ("2x-3", "3-2x"), ("x^2", "2x"), ("√3", "3"), ("-3", "3"),
    ("12", "21"), ("0.5", "1/3"), ("3cm", "3"),   # 단위가 붙은 답은 같은 값으로 보지 않는다
]
EQ_UNKNOWN = [("?", "3"), ("답", "3"), ("1, 2, 3", "1,2,3"), ("x=3", "3"), ("①", "1"), ("12개", "12"), ("", "3")]

SUS = [
    ("-3", "3", "부호 반대"), ("3", "-3", "부호 반대"),
    ("11", "17", "숫자 오인 의심"), ("49", "44", "숫자 오인 의심"), ("3", "8", "숫자 오인 의심"),
    ("23", "2/3", "분수 슬래시 누락"), ("213", "2/3", "분수 슬래시 누락"), ("2.3", "2/3", "소수점"),
    ("47", "42", ""), ("x", "y", ""), ("3", "3", ""),
]

GATE_ITEMS = [
    {"no": 1, "page": 1, "prompt": "다음을 식으로 쓰시오", "student_answer": "1/2", "correct_answer": "0.5",
     "ok": False, "points": 0, "max": 5, "essay": True},                       # 서술형 → 승격 금지
    {"no": 2, "page": 1, "prompt": "기약분수로 나타내시오", "student_answer": "2/4", "correct_answer": "1/2",
     "ok": False, "points": 0, "max": 5, "essay": False},                      # 형식 강제 → 승격 금지
    {"no": 3, "page": 1, "prompt": "값을 구하시오", "student_answer": "1/2", "correct_answer": "0.5",
     "ok": False, "points": 0, "max": 5, "essay": False, "adjusted": True},     # 원장님 조정 → 그대로
    {"no": 4, "page": 1, "prompt": "값을 구하시오", "student_answer": "", "correct_answer": "0.5",
     "ok": False, "points": 0, "max": 5, "essay": False, "missing": True},      # 읽지 못한 칸 → 그대로
    {"no": 5, "page": 1, "prompt": "값을 구하시오", "student_answer": "", "correct_answer": "3",
     "ok": False, "points": 0, "max": 5, "essay": False},                      # 빈칸 → 그대로
    {"no": 6, "page": 1, "prompt": "다음을 간단히 하시오", "student_answer": "1x", "correct_answer": "x",
     "ok": False, "points": 0, "max": 5, "essay": False},                      # → 만점 승격
    {"no": 7, "page": 1, "prompt": "값을 구하시오", "student_answer": "-3", "correct_answer": "3",
     "ok": False, "points": 0, "max": 5, "essay": False},                      # → 의심 배지
]

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'], env=ENV, executable_path=CHROME)

    # ── A. 비교기 단위 검사 + 승격 금지 규칙 + 화면 배지 ──
    ctx = browser.new_context(viewport={"width": 1280, "height": 1000}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
    seed(page, SETTINGS)
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(900)

    page.evaluate("""() => { window.__EQ_ERR = null; }""")
    ok('⓪ 페이지 로드 · JS 문법 에러 0', not errs, errs[:3])

    for a, b in EQ_TRUE:
        r = page.evaluate("([a,b]) => window.__GNS_EXAM__.eq(a,b)", [a, b])
        ok('① 같은 값: ' + a + ' = ' + b, r is True, r)
    for a, b in EQ_FALSE:
        r = page.evaluate("([a,b]) => window.__GNS_EXAM__.eq(a,b)", [a, b])
        ok('① 다른 값: ' + a + ' ≠ ' + b, r is False, r)
    for a, b in EQ_UNKNOWN:
        r = page.evaluate("([a,b]) => window.__GNS_EXAM__.eq(a,b)", [a, b])
        ok('① 판단 보류: ' + repr(a) + ' / ' + b, r is None, r)

    for a, b, want in SUS:
        r = page.evaluate("([a,b]) => window.__GNS_EXAM__.eqSuspect(a,b)", [a, b])
        ok('③ 오판 의심: ' + a + ' ↔ ' + b + ' → ' + (want or '없음'), (want in (r or '')) if want else (r == ''), r)

    # 승격 금지 규칙 — 결과에 손으로 만든 문항을 넣고 equivApply 를 그대로 돌린다
    page.evaluate("""(items) => {
      const res = { src: 'ai', score: 0, correct_count: 0, passed: false, summary: 'test',
                    total_items: items.length, items: items.map(x => Object.assign({}, x)) };
      res.items.forEach(x => { x.label = String(x.no); x.reason = '오답'; });
      window.__GNS_EXAM__.preset(1, { result: res, src: 'ai', score: 0 });
      window.__EQ_OUT = window.__GNS_EXAM__.equivApply(1);
      window.__GNS_EXAM__.preset(1, {});
    }""", GATE_ITEMS)
    page.wait_for_timeout(300)
    g = page.evaluate("""() => {
      const res = window.__GNS_EXAM__.entry(1).result;
      const by = {};
      (res.items || []).forEach(x => { by[x.no] = x; });
      const earned = (res.items||[]).reduce((a,b)=>a+(Number(b.points)||0),0);
      const total = (res.official && res.official.max) ? res.official.max : (res.items||[]).reduce((a,b)=>a+(Number(b.max)||0),0);
      return { out: window.__EQ_OUT, s1: {ok: by[1] && by[1].ok, eq: !!by[1] && !!by[1].equivRescued},
               s2: {ok: by[2] && by[2].ok, eq: !!by[2] && !!by[2].equivRescued},
               s3: {ok: by[3] && by[3].ok, eq: !!by[3] && !!by[3].equivRescued},
               s4: {ok: by[4] && by[4].ok, eq: !!by[4] && !!by[4].equivRescued},
               s5: {ok: by[5] && by[5].ok, eq: !!by[5] && !!by[5].equivRescued},
               s6: {ok: by[6] && by[6].ok, pts: by[6] && by[6].points, max: by[6] && by[6].max, eq: !!by[6] && !!by[6].equivRescued, reason: by[6] && by[6].reason},
               s7: {ok: by[7] && by[7].ok, sus: by[7] && by[7].suspect, pts: by[7] && by[7].points},
               score: res.score, correct: res.correct_count, earned: earned, total: total };
    }""")
    ok('② 서술형은 동치로 승격하지 않음', g['s1']['ok'] is False and g['s1']['eq'] is False, g['s1'])
    ok('② 기약분수 지정 문항은 승격하지 않음', g['s2']['ok'] is False and g['s2']['eq'] is False, g['s2'])
    ok('② 원장님이 조정한 문항은 그대로', g['s3']['ok'] is False and g['s3']['eq'] is False, g['s3'])
    ok('② 읽지 못한(빈) 칸은 그대로', g['s4']['ok'] is False and g['s4']['eq'] is False, g['s4'])
    ok('② 빈 답안은 그대로', g['s5']['ok'] is False and g['s5']['eq'] is False, g['s5'])
    ok('① 동치 확인 → 만점 승격', g['s6']['ok'] is True and g['s6']['eq'] is True and g['s6']['pts'] == g['s6']['max'], g['s6'])
    ok('③ 부호 반대 → 의심 배지(점수는 그대로)', g['s7']['ok'] is False and g['s7']['sus'] == '부호 반대' and g['s7']['pts'] == 0, g['s7'])
    ok('① 승격 뒤 총점·맞은 개수 재계산', g['out']['rescued'] >= 1 and g['correct'] >= 1
       and (g['total'] or 0) > 0 and g['score'] == round(g['earned'] / g['total'] * 100), g)
    items_html = page.inner_html('#items1')
    ok('⓪ 카드에 초록 「동치 자동인정」 배지', '동치 자동인정' in items_html, items_html.count('동치 자동인정'))
    ok('⓪ 카드에 노란 「AI 오판 의심」 배지', 'AI 오판 의심' in items_html, items_html.count('AI 오판 의심'))
    ok('⓪ 의심 문항에 O/X 버튼', page.query_selector('[data-rv="1|6|1"]') is not None or page.query_selector('[data-rv="1|6|0"]') is not None)
    ok('⓪ 콘솔·문법 에러 0 (A)', not errs, errs[:3])
    ctx.close()

    # ── B. 실제 채점 흐름 — AI가 틀렸다고 준 문항이 동치면 만점으로 ──
    ctx = browser.new_context(viewport={"width": 1280, "height": 1000}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
    seed(page, SETTINGS, admin=True)
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(900)
    its = items_for(page)
    ok('⓪ 정답표 문항을 읽음', len(its) > 6, len(its))
    second = [{"no": x["no"], "page": 1, "part": x["part"], "student_answer": x["student_answer"], "confidence": 0.95} for x in its]
    prompts = []
    # 문항 1·2: 표기만 다른 같은 값(1x = x, 0.5 = 1/2) — AI는 틀렸다고 했지만 동치로 구제돼야 한다
    its[0].update({"ok": False, "points": 0, "prompt": "다음을 간단히 하시오", "student_answer": "1x", "correct_answer": "x"})
    its[1].update({"ok": False, "points": 0, "prompt": "값을 구하시오", "student_answer": "0.5", "correct_answer": "1/2"})
    # 문항 3: 부호 반대 → 의심 배지 / 문항 4: 분수 슬래시 누락 → 의심 배지
    its[2].update({"ok": False, "points": 0, "prompt": "값을 구하시오", "student_answer": "-3", "correct_answer": "3"})
    its[3].update({"ok": False, "points": 0, "prompt": "값을 구하시오", "student_answer": "23", "correct_answer": "2/3"})
    # 문항 5: 기약분수 지정 — 표기는 달라도 승격하면 안 된다
    its[4].update({"ok": False, "points": 0, "prompt": "기약분수로 나타내시오", "student_answer": "2/4", "correct_answer": "1/2"})
    for i in (0, 1, 2, 3, 4):
        second[i]["student_answer"] = its[i]["student_answer"]
    calls = {"primary": 0, "read": 0}

    def route_gem(route):
        body = route.request.post_data or ''
        if '판독 조교' in body:
            calls["read"] += 1
            try:
                prompts.append(json.loads(body)["contents"][0]["parts"][0]["text"])
            except Exception:
                prompts.append(body[:200])
            route.fulfill(status=200, content_type='application/json', body=gem({"items": second}))
        else:
            calls["primary"] += 1
            try:
                prompts.append(json.loads(body)["contents"][0]["parts"][0]["text"])
            except Exception:
                prompts.append(body[:200])
            route.fulfill(status=200, content_type='application/json', body=gem({
                "score": 100, "passed": True, "confidence": 0.9, "paper_mismatch": False, "paper_code": "초4-01",
                "summary": "잘 풀었어요", "correct_count": len(its), "total_items": len(its), "items": its}))
    page.route('**/generativelanguage.googleapis.com/**', route_gem)
    page.evaluate("() => window.__GNS_EXAM__.sample(1)")
    page.wait_for_timeout(400)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }", timeout=40000)
    page.wait_for_timeout(600)
    r = page.evaluate("""() => {
      const e = window.__GNS_EXAM__.entry(1), res = e.result;
      if (!res) return { err: e.lastError };
      const by = {}; (res.items||[]).forEach(x => { by[x.no] = x; });
      const n = (res.items||[]).length;
      return { err: e.lastError, score: res.score, correct: res.correct_count, total: n,
               i0: { ok: by[1] && by[1].ok, eq: !!by[1] && !!by[1].equivRescued, pts: by[1] && by[1].points, max: by[1] && by[1].max },
               i1: { ok: by[2] && by[2].ok, eq: !!by[2] && !!by[2].equivRescued },
               i2: { ok: by[3] && by[3].ok, sus: by[3] && by[3].suspect },
               i3: { ok: by[4] && by[4].ok, sus: by[4] && by[4].suspect },
               i4: { ok: by[5] && by[5].ok, eq: !!by[4] && !!by[4].equivRescued },
               got: [by[1],by[2],by[3],by[4],by[5]].filter(Boolean).map(x => ({ok:x.ok,eq:!!x.equivRescued,sus:x.suspect||'',pts:x.points,max:x.max})) };
    }""")
    ok('④ 채점은 실패 없이 끝남', not r.get('err'), r.get('err'))
    ok('④ 동치(1x = x) 문항이 만점으로 승격', r['i0']['ok'] is True and r['i0']['eq'] is True and r['i0']['pts'] == r['i0']['max'], r['i0'])
    ok('④ 동치(0.5 = 1/2) 문항이 만점으로 승격', r['i1']['ok'] is True and r['i1']['eq'] is True, r['i1'])
    ok('④ 부호 반대 문항은 틀린 채 + 의심 배지', r['i2']['ok'] is False and r['i2']['sus'] == '부호 반대', r['i2'])
    ok('④ 분수 슬래시 누락 문항은 틀린 채 + 의심 배지', r['i3']['ok'] is False and r['i3']['sus'] == '분수 슬래시 누락', r['i3'])
    ok('④ 기약분수 지정 문항은 승격 안 함', r['i4']['ok'] is False and r['i4']['eq'] is False, r['i4'])
    want = round((len(its) - 3) / len(its) * 100)
    ok('④ 총점 재계산(구제 2문항 반영 · ' + str(want) + '점)', r['score'] == want and r['correct'] == len(its) - 3, {k: r[k] for k in ('score', 'correct', 'total')})
    sumtxt = page.inner_text('#sum1')
    ok('④ 요약에 「확인 필요 의심 문항 2개」', '확인 필요 의심 문항 2개' in sumtxt, sumtxt[:200])
    ok('④ 요약에 동치 인정 안내', '2문항을 정답으로 인정' in sumtxt, sumtxt[:200])
    htm = page.inner_html('#items1')
    ok('④ 카드에 초록 배지 2개', htm.count('🧮 동치 자동인정') == 2, htm.count('🧮 동치 자동인정'))
    ok('④ 카드에 노란 ⚠ 배지 2개', htm.count('AI 오판 의심') == 2, htm.count('AI 오판 의심'))
    ok('④ 의심 문항에 O/X 버튼', page.query_selector('[data-rv="1|2|0"]') is not None)
    # 원장님이 의심 문항을 O 정답으로 누르면 — 점수가 오르고 ⚠ 배지가 사라진다
    page.click('[data-rv="1|2|1"]')
    page.wait_for_timeout(500)
    r3 = page.evaluate("""() => { const res = window.__GNS_EXAM__.entry(1).result; const it = res.items[2];
      return { ok: it.ok, pts: it.points, sus: it.suspect || '', reviewed: it.reviewed, score: res.score,
               susN: res.items.filter(x => x.suspect && !x.ok && !x.adjusted && !x.reviewed).length }; }""")
    ok('④ 원장님 O 정답 → 점수 상승 · 의심 해제', r3['ok'] is True and r3['reviewed'] == 'o' and r3['sus'] == ''
       and r3['score'] > r['score'] and r3['susN'] == 1, r3)
    ok('⑤ buildPrompt 에 취소선·지우개 지시', any('취소선' in t and '지우개' in t for t in prompts), [t[-160:] for t in prompts][:3])
    ok('⑥ 콘솔·문법 에러 0 (B)', not errs, errs[:3])
    try:
        page.query_selector('#items1').scroll_into_view_if_needed()
        page.screenshot(path=os.path.join(OUT, 'equiv-result.png'))
    except Exception as e:
        print('shot skip', e)
    ctx.close()
    browser.close()

srv.shutdown()
fails = [r for r in results if not r[1]]
print('\n%d/%d PASS' % (len(results) - len(fails), len(results)))
if fails:
    print('FAILED:')
    for n, _, d in fails:
        print(' ·', n, '::', d)
raise SystemExit(1 if fails else 0)
