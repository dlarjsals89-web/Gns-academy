#!/usr/bin/env python3
"""🔎 AI 두 개 교차 판독 · 서버 채점 · 시험지 보관 — exam-zone.html 검증

AI 호출은 모두 가짜로 가로챈다.
  ① 기기 직접 채점 + 교차 판독: 두 번째 AI가 한 문항을 다르게 읽음 → 노란 표시·O/X 버튼
     → 원장님 PIN → X 오답 처리 → 점수 다시 계산
  ② 서버 채점(gns-grade): 서버 응답의 primary·second 를 그대로 반영, 글씨 견본 장수 표시
     → 최종 확정 → archive-add 요청이 사진·답과 함께 나간다

실행: python3 tools/exam-dual-check.py
"""
import functools
import http.server
import json
import os
import socketserver
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8823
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

results = []


def ok(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail != '' else ''))


STUDENTS = {"app": "GNS", "version": 4, "students": [
    {"id": "stu-dual-1", "name": "교차테스트", "grade": "e4", "memo": "", "createdAt": 1,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}], "selected": "stu-dual-1"}


def seed(page, settings, cloud=None):
    page.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last: 'stu-dual-1'}));
      localStorage.setItem('gns-active-student-v1', 'stu-dual-1');
      if (d.cloud) localStorage.setItem('gns-cloud-v1', JSON.stringify(d.cloud));
    })();""" % json.dumps({"students": STUDENTS, "settings": settings, "cloud": cloud}, ensure_ascii=False))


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
    page.wait_for_timeout(500)


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])

    # ① 기기 직접 채점 + 교차 판독
    ctx = browser.new_context(viewport={"width": 1280, "height": 1000}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    seed(page, {"apiKey": "TEST", "model": "gemini-3.5-flash", "sync": True, "server": False, "dual": True, "v2": True})
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(800)
    its = items_for(page)
    ok('① 정답표 문항을 읽음', len(its) > 3, len(its))
    second = [{"no": x["no"], "page": 1, "part": x["part"], "student_answer": x["student_answer"], "confidence": 0.95} for x in its]
    second[2]["student_answer"] = second[2]["student_answer"] + "7"   # 세 번째 문항만 다르게 읽음
    calls = {"primary": 0, "read": 0}

    def route_gem(route):
        body = route.request.post_data or ''
        if '판독 조교' in body:
            calls["read"] += 1
            route.fulfill(status=200, content_type='application/json', body=gem({"items": second}))
        else:
            calls["primary"] += 1
            route.fulfill(status=200, content_type='application/json', body=gem({
                "score": 100, "passed": True, "confidence": 0.9, "paper_mismatch": False, "paper_code": "초4-01",
                "summary": "잘 풀었어요", "correct_count": len(its), "total_items": len(its), "items": its}))
    page.route('**/generativelanguage.googleapis.com/**', route_gem)
    page.evaluate("() => window.__GNS_EXAM__.sample(1)")
    page.wait_for_timeout(500)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }", timeout=30000)
    page.wait_for_timeout(400)
    r = page.evaluate("() => { const r = window.__GNS_EXAM__.entry(1).result; return r && {score: r.score, dual: r.dual, via: r.via, rev: (r.items||[]).filter(x=>x.review).length, err: window.__GNS_EXAM__.entry(1).lastError}; }")
    ok('① 주 채점·판독 AI 각각 한 번씩 호출', calls["primary"] == 1 and calls["read"] == 1, calls)
    ok('① 엇갈린 문항 1개 표시', r and r["rev"] == 1 and r["dual"]["diff"] == 1, r)
    ok('① 결과 화면에 O/X 버튼', page.query_selector('[data-rv="1|2|0"]') is not None)
    sumtxt = page.inner_text('#sum1')
    ok('① 요약에 교차 판독 경고', '판독이 1문항에서 달라요' in sumtxt, sumtxt[:120])
    try:
        page.query_selector('[data-rv="1|2|0"]').scroll_into_view_if_needed()
        page.screenshot(path=os.path.join(OUT, 'dual-review.png'))
    except Exception as e:
        print('shot skip', e)
    page.click('[data-rv="1|2|0"]')
    enter_pin(page)
    r2 = page.evaluate("() => { const r = window.__GNS_EXAM__.entry(1).result; return {score: r.score, rev: r.items.filter(x=>x.review).length, x: r.items[2].reviewed, ok: r.items[2].ok}; }")
    ok('① X 오답 처리 후 점수가 내려감', r2["score"] < 100 and r2["rev"] == 0 and r2["x"] == 'x' and r2["ok"] is False, r2)
    ok('① 콘솔 에러 0', not errs, errs[:3])
    ctx.close()

    # ② 서버 채점 + 확정 시 보관
    ctx = browser.new_context(viewport={"width": 1280, "height": 1000}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('dialog', lambda d: d.accept())   # 1쪽만 찍었을 때 '부분 확정' 확인창
    seed(page, {"apiKey": "", "model": "gemini-3.5-flash", "sync": True, "server": True, "dual": True, "v2": True},
         {"v": 1, "url": "https://fake-project.supabase.co", "key": "sb_publishable_TEST"})
    page.route('**/rest/v1/**', lambda route: route.fulfill(status=200, content_type='application/json', body='[]'))
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(800)
    its = items_for(page)
    sent = []

    def route_fn(route):
        body = json.loads(route.request.post_data or '{}')
        sent.append(body)
        if body.get('action') == 'grade':
            route.fulfill(status=200, content_type='application/json', body=json.dumps({
                "primary": {"score": 100, "passed": True, "confidence": 0.9, "paper_mismatch": False, "paper_code": "초4-01",
                            "summary": "서버 채점", "correct_count": len(its), "total_items": len(its), "items": its},
                "model": "gemini-3.5-flash",
                "second": {"items": [{"no": x["no"], "page": 1, "part": x["part"], "student_answer": x["student_answer"], "confidence": 0.9} for x in its]},
                "second_model": "gemini-3.5-flash-lite", "hw_used": False, "refs_used": 2, "hw_notes": 0}, ensure_ascii=False))
        else:
            route.fulfill(status=200, content_type='application/json', body='{"ok":true,"id":1}')
    page.route('**/functions/v1/gns-grade', route_fn)
    page.evaluate("() => window.__GNS_EXAM__.sample(1)")
    page.wait_for_timeout(500)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }", timeout=30000)
    page.wait_for_timeout(400)
    r = page.evaluate("() => { const e = window.__GNS_EXAM__.entry(1); const r = e.result; return r && {score: r.score, via: r.via, refs: r.refs, dual: r.dual, err: e.lastError}; }")
    g = [b for b in sent if b.get('action') == 'grade']
    ok('② 서버로 채점 요청 (사진·학생·판독 프롬프트 포함)', g and g[0].get('student_id') == 'stu-dual-1' and len(g[0].get('images', [])) >= 1 and '판독 조교' in g[0].get('second_prompt', ''), g and {k: (v if k not in ('images', 'prompt', 'schema', 'second_prompt') else '…') for k, v in g[0].items()})
    ok('② 서버 결과 반영 · 두 판독 일치', r and r["via"] == 'server' and r["dual"]["diff"] == 0 and r["dual"]["compared"] == len(its), r)
    note = page.inner_text('#note1')
    ok('② 글씨 견본 2장 참고 표시', '글씨 견본 2장' in note, note[-80:])
    page.click('#confirm1')
    enter_pin(page)
    page.wait_for_timeout(2500)
    a = [b for b in sent if b.get('action') == 'archive-add']
    ok('② 확정하면 보관함에 사진·답 저장 요청', a and a[0].get('photo1', '').startswith('data:image/jpeg') and len(a[0].get('answers', [])) == len(its), a and {k: (v if k not in ('photo1', 'photo2', 'answers') else '…') for k, v in a[0].items()})
    ok('② 콘솔 에러 0', not errs, errs[:3])
    browser.close()

srv.shutdown()
fails = [r for r in results if not r[1]]
print('\n%d/%d PASS' % (len(results) - len(fails), len(results)))
raise SystemExit(1 if fails else 0)
