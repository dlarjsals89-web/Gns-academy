#!/usr/bin/env python3
"""✍️ 학생별 필체 습관 저장 · AI 채점 반영 — 검증 (2026-12-20)

① roster.html — 학생 편집 창에서 필체 메모 입력·저장 → 새로고침 뒤에도 유지, 목록에 ✍️ 필체 배지
   · 클라우드(gns_state gns-main)로 올릴 때 handwritingNote·rAt 이 보존되고, 다른 학생의 필체 메모도 지워지지 않음
② exam-zone.html — 필체 메모가 있는 학생의 채점 요청(이 기기 Gemini 직접 · 서버 gns-grade)에
   "이 학생 필체 특징: {메모} — 이 특징을 감안해 숫자와 수식을 판독하세요" 가 들어감 (주 채점·판독 프롬프트 모두)
   · 메모가 없는 학생은 프롬프트가 예전과 똑같음 (그 문구 없음)
   · 화면 [✍️ 필체 메모] 버튼으로 편집·저장·새로고침 유지
   · AI 오판을 O/X 로 정정하면 "이 정정을 필체 메모로 남기기" 제안 → 누르면 메모에 추가
③ report.html — 시험지 검토에서 필체 메모 편집·저장(서버 gns_state 반영) + 채점 정정 뒤 "이 정정을 필체 메모로 남기기"
④ math-3d.html — 학생 선택(명부 저장) 때 handwritingNote 가 지워지지 않음
⑤ 콘솔·문법 에러 0

실행: python3 tools/handwriting-note-check.py
"""
import copy
import functools
import http.server
import json
import os
import socketserver
import threading
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8837
OUT = os.environ.get('GNS_SHOT_DIR', '/tmp/gns-hand-shots')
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

from playwright.sync_api import sync_playwright  # noqa: E402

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


NOTE1 = '7에 가로획 없음, 4랑 9 비슷함, 분수 막대 기울어짐'
LINE1 = '이 학생 필체 특징: ' + NOTE1 + ' — 이 특징을 감안해 숫자와 수식을 판독하세요'
CLOUD_URL = 'https://mock.supabase.co'
CLOUD_KEY = 'anon-test-key'
CFG = {'v': 1, 'url': CLOUD_URL, 'key': CLOUD_KEY}


def stu(sid, name, **kw):
    s = {'id': sid, 'name': name, 'grade': 'e4', 'memo': '', 'createdAt': 1, 'statuses': {}, 'conquest': {},
         'exams': [], 'pin': None, 'demo': False}
    s.update(kw)
    return s


class FakeCloud:
    """Supabase gns_state REST 최소 모형 — GET eq.<id> / POST on_conflict."""
    def __init__(self):
        self.rows = {}
        self.posts = []

    def seed_main(self, students, records=None):
        self.rows['gns-main'] = {
            'id': 'gns-main',
            'students': {'app': 'GNS', 'version': 4, 'students': students, 'selected': students[0]['id'] if students else None},
            'exams': {'version': 1, 'records': records or []},
            'updated_at': '2026-12-20T12:00:00.000Z',
        }

    def handler(self, route):
        req = route.request
        q = urllib.parse.parse_qs(urllib.parse.urlparse(req.url).query)
        ctype = {'content-type': 'application/json'}
        if req.method == 'GET':
            idv = (q.get('id') or [''])[0]
            if idv.startswith('like.'):
                return route.fulfill(status=200, headers=ctype, body='[]')
            rid = idv[3:] if idv.startswith('eq.') else idv
            row = self.rows.get(rid)
            if not row:
                return route.fulfill(status=200, headers=ctype, body='[]')
            sel = (q.get('select') or [''])[0]
            out = {'id': rid}
            keys = [k.strip() for k in sel.split(',') if k.strip()] if sel else list(row.keys())
            for k in keys:
                out[k] = row.get(k)
            return route.fulfill(status=200, headers=ctype, body=json.dumps([out], ensure_ascii=False))
        if req.method == 'POST':
            body = json.loads(req.post_data or '{}')
            rid = body.get('id') or ((q.get('id') or ['eq.gns-main'])[0][3:])
            cur = self.rows.setdefault(rid, {'id': rid})
            for k in ('students', 'exams', 'updated_at'):
                if k in body:
                    cur[k] = body[k]
            self.posts.append(copy.deepcopy(body))
            return route.fulfill(status=200, headers=ctype, body=json.dumps([cur], ensure_ascii=False))
        return route.fulfill(status=200, headers=ctype, body='[]')


class FakeGrade:
    """gns-grade 서버 함수 모형 — grade 응답을 기록하고, report 용 archive-* 도 응답."""
    def __init__(self):
        self.calls = []
        self.archive = None  # {'item': {...}}

    def seed_archive(self, item):
        self.archive = {'item': copy.deepcopy(item)}

    def handler(self, route):
        body = json.loads(route.request.post_data or '{}')
        action = body.get('action', 'grade')
        self.calls.append(copy.deepcopy(body))
        ctype = {'content-type': 'application/json'}
        if action == 'grade':
            it = body.get('_reply_items') or []
            prim = {'score': 100, 'passed': True, 'confidence': 0.9, 'paper_mismatch': False,
                    'summary': '잘 풀었어요', 'correct_count': len(it), 'total_items': len(it), 'items': it}
            return route.fulfill(status=200, headers=ctype, body=json.dumps({
                'primary': prim, 'model': 'gemini-3.5-flash', 'second': None, 'second_model': '',
                'hw_used': False, 'hw_notes': 0, 'refs_used': 0}, ensure_ascii=False))
        if action == 'archive-list':
            it = self.archive['item'] if self.archive else None
            items = [{'id': it['id'], 'student_id': it['student_id'], 'student_name': it['student_name'],
                      'unit': it['unit'], 'unit_label': it['unit_label'], 'stage': it['stage'],
                      'score': it['score'], 'confirmed_at': it['confirmed_at'], 'exam_code': None}] if it else []
            return route.fulfill(status=200, headers=ctype, body=json.dumps({'items': items}, ensure_ascii=False))
        if action == 'archive-get':
            return route.fulfill(status=200, headers=ctype, body=json.dumps({'item': self.archive['item']}, ensure_ascii=False))
        if action == 'archive-edit':
            ans = self.archive['item']['answers']
            for e in body.get('edits', []):
                i = int(e['i'])
                a = ans[i]
                if 'ai_ok' not in a:
                    a['ai_ok'] = bool(a.get('ok'))
                    a['ai_points'] = a.get('points')
                a['ok'] = bool(e['ok'])
                if e.get('points') is not None:
                    a['points'] = e['points']
                a['ed'] = True
            self.archive['item']['score'] = body.get('score')
            return route.fulfill(status=200, headers=ctype, body=json.dumps(
                {'ok': True, 'score': body.get('score'), 'answers': ans}, ensure_ascii=False))
        return route.fulfill(status=200, headers=ctype, body='{}')


def gem(obj):
    return json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps(obj, ensure_ascii=False)}]}}]}, ensure_ascii=False)


def base_seed(students, settings, admin=False, extra=None):
    payload = {'students': students, 'settings': settings, 'extra': extra or {}}
    return """(() => {
      if (sessionStorage.getItem('__gns_test_seeded')) return;   /* 같은 탭 안의 새로고침은 저장된 값을 그대로 둔다 */
      const d = %s;
      localStorage.clear(); sessionStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      const first = (d.students.students || [])[0];
      if (first) {
        localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last: first.id}));
        localStorage.setItem('gns-active-student-v1', first.id);
      }
      Object.keys(d.extra || {}).forEach(k => localStorage.setItem(k, d.extra[k]));
      if (%s) sessionStorage.setItem('gns-admin-session', String(Date.now()));
      sessionStorage.setItem('__gns_test_seeded', '1');
    })();""" % (json.dumps(payload, ensure_ascii=False), 'true' if admin else 'false')


def watch_errors(page, errs):
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
    page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)


LOCAL_SETTINGS = {'apiKey': 'TEST', 'model': 'gemini-3.5-flash', 'sync': True, 'server': False, 'dual': True, 'v2': True}
SERVER_SETTINGS = {'apiKey': '', 'model': 'gemini-3.5-flash', 'sync': True, 'server': True, 'dual': True, 'v2': True}


def items_from_key(page):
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


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'], env=ENV, executable_path=CHROME)

    # ───────────────────────── ① roster.html — 로컬 저장·새로고침 유지 ─────────────────────────
    ctx = browser.new_context(viewport={'width': 1100, 'height': 950}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    rstudents = {'app': 'GNS', 'version': 4, 'selected': 'r1', 'students': [stu('r1', '하늘')]}
    page.add_init_script(base_seed(rstudents, LOCAL_SETTINGS, admin=True))
    page.goto(BASE + '/roster.html', wait_until='networkidle')
    page.wait_for_timeout(500)
    ok('⓪ roster 불러오기 · JS 에러 0', not errs, errs[:3])
    page.click('.row[data-id="r1"]')
    page.wait_for_selector('#sheet', state='visible')
    page.fill('#fHand', '7에 가로획 없음')
    # 빠른 프리셋 칩을 누르면 쉼표로 이어 붙는다
    page.click('#fHandPresets button:has-text("4랑 9 비슷함")')
    v_chip = page.input_value('#fHand')
    ok('① 프리셋 칩 → 필체 메모에 추가', v_chip == '7에 가로획 없음, 4랑 9 비슷함', v_chip)
    page.click('#saveBtn')
    page.wait_for_timeout(700)
    saved = page.evaluate("""() => JSON.parse(localStorage.getItem('gns-students-v1')).students[0]""")
    ok('① roster 저장 → gns-students-v1.handwritingNote', saved.get('handwritingNote') == '7에 가로획 없음, 4랑 9 비슷함' and (+(saved.get('rAt') or 0)) > 0, saved.get('handwritingNote'))
    page.reload(wait_until='networkidle')
    page.wait_for_timeout(600)
    lst = page.inner_html('#list')
    ok('① 목록에 ✍️ 필체 배지', '✍️ 필체' in lst, lst[:160])
    page.click('.row[data-id="r1"]')
    page.wait_for_selector('#sheet', state='visible')
    ok('① 새로고침 뒤 편집 창에 필체 메모 유지', page.input_value('#fHand') == '7에 가로획 없음, 4랑 9 비슷함', page.input_value('#fHand'))
    # 메모를 비우고 저장하면 지워진다
    page.fill('#fHand', '')
    page.click('#saveBtn')
    page.wait_for_timeout(600)
    cleared = page.evaluate("""() => { const s = JSON.parse(localStorage.getItem('gns-students-v1')).students[0]; return {has: ('handwritingNote' in s), v: s.handwritingNote || ''}; }""")
    ok('① 메모 비우고 저장 → 필체 메모 삭제', cleared['v'] == '', cleared)
    ok('⓪ roster 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    # ───────────────────────── ①-b roster.html — 클라우드(gns_state) 동기화 보존 ─────────────────────────
    ctx = browser.new_context(viewport={'width': 1100, 'height': 950}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    cloud = FakeCloud()
    cloud.seed_main([stu('c1', '하늘', rAt=5), stu('c2', '바다', rAt=7, handwritingNote='0과 6 비슷함')])
    page.route('**/rest/v1/gns_state**', cloud.handler)
    page.add_init_script(base_seed({'app': 'GNS', 'version': 4, 'selected': 'c1', 'students': [stu('c1', '하늘', rAt=5), stu('c2', '바다', rAt=7)]},
                                   LOCAL_SETTINGS, admin=True, extra={'gns-cloud-v1': json.dumps(CFG)}))
    page.goto(BASE + '/roster.html', wait_until='networkidle')
    page.wait_for_timeout(700)
    page.click('.row[data-id="c1"]')
    page.wait_for_selector('#sheet', state='visible')
    page.fill('#fHand', NOTE1)
    page.click('#saveBtn')
    page.wait_for_timeout(1200)
    posts = [b for b in cloud.posts if b.get('students')]
    last = posts[-1] if posts else {}
    by = {s['id']: s for s in (last.get('students', {}).get('students') or [])}
    ok('①☁️ roster 저장 → 서버 POST 에 handwritingNote·rAt', by.get('c1', {}).get('handwritingNote') == NOTE1 and (+(by.get('c1', {}).get('rAt') or 0)) > 5, by.get('c1'))
    ok('①☁️ 다른 학생(c2)의 필체 메모 보존', by.get('c2', {}).get('handwritingNote') == '0과 6 비슷함', by.get('c2'))
    ok('①☁️ gns_state 서버 사본에도 반영', cloud.rows['gns-main']['students']['students'][0].get('handwritingNote') == NOTE1)
    ok('⓪ roster(클라우드) 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    # ───────────────────────── ② exam-zone.html — 이 기기 Gemini 직접 채점 프롬프트 ─────────────────────────
    students2 = {'app': 'GNS', 'version': 4, 'selected': 'h1',
                 'students': [stu('h1', '하늘', handwritingNote=NOTE1), stu('h2', '바다')]}
    ctx = browser.new_context(viewport={'width': 1280, 'height': 1000}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    page.add_init_script(base_seed(students2, LOCAL_SETTINGS, admin=True))
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(900)
    ok('⓪ exam-zone 로드 · JS 에러 0', not errs, errs[:3])

    hp = page.evaluate("() => window.__GNS_EXAM__.hand.prompt(1)")
    ok('② buildPrompt 에 필체 메모 문구', LINE1 in hp, hp[:200])
    hr = page.evaluate("() => window.__GNS_EXAM__.hand.readPrompt(1)")
    ok('② buildReadPrompt 에 필체 메모 문구', LINE1 in hr, hr[:200])

    its = items_from_key(page)
    second = [{'no': x['no'], 'page': 1, 'part': x['part'], 'student_answer': x['student_answer'], 'confidence': 0.95} for x in its]
    cap = {'main': [], 'read': []}

    def route_gem(route):
        body = route.request.post_data or ''
        try:
            text = json.loads(body)['contents'][0]['parts'][0]['text']
        except Exception:
            text = body[:300]
        if '판독 조교' in text:
            cap['read'].append(text)
            route.fulfill(status=200, content_type='application/json', body=gem({'items': second}))
        else:
            cap['main'].append(text)
            route.fulfill(status=200, content_type='application/json', body=gem({
                'score': 100, 'passed': True, 'confidence': 0.9, 'paper_mismatch': False, 'paper_code': '초4-01',
                'summary': '잘 풀었어요', 'correct_count': len(its), 'total_items': len(its), 'items': its}))

    page.route('**/generativelanguage.googleapis.com/**', route_gem)
    page.evaluate("() => window.__GNS_EXAM__.sample(1)")
    page.wait_for_timeout(400)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }", timeout=40000)
    page.wait_for_timeout(600)
    ok('② 실제 채점 요청(주 채점)에 필체 메모 문구 포함', bool(cap['main']) and LINE1 in cap['main'][0], (cap['main'][0][:160] if cap['main'] else 'no call'))
    ok('② 실제 판독 요청(두 번째 AI)에도 필체 메모 문구 포함', bool(cap['read']) and LINE1 in cap['read'][0], (cap['read'][0][-200:] if cap['read'] else 'no call'))
    note1 = page.inner_text('#note1')
    ok('② 결과 카드에 「필체 메모 적용」 표시', '필체 메모 적용' in note1 and '7에 가로획 없음' in note1, note1[-120:])

    # 메모 없는 학생으로 바꾸면 프롬프트에 그 문구가 없어야 한다
    page.select_option('#studentSelect', 'h2')
    page.wait_for_timeout(600)
    cap['main'].clear(); cap['read'].clear()
    page.evaluate("() => window.__GNS_EXAM__.sample(1)")
    page.wait_for_timeout(400)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }", timeout=40000)
    page.wait_for_timeout(600)
    ok('② 메모 없는 학생 → 주 채점 프롬프트에 문구 없음', bool(cap['main']) and '이 학생 필체 특징' not in cap['main'][0], (cap['main'][0][:120] if cap['main'] else 'no call'))
    ok('② 메모 없는 학생 → 판독 프롬프트에 문구 없음', all('이 학생 필체 특징' not in t for t in cap['read']), len(cap['read']))
    ok('⓪ exam-zone(직접 채점) 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    # ───────────────────────── ②-b exam-zone.html — 서버 gns-grade 채점 페이로드 ─────────────────────────
    ctx = browser.new_context(viewport={'width': 1280, 'height': 1000}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    cloud = FakeCloud()
    cloud.seed_main([stu('h1', '하늘', handwritingNote=NOTE1)])
    grade = FakeGrade()
    page.route('**/rest/v1/gns_state**', cloud.handler)
    page.route('**/functions/v1/gns-grade**', grade.handler)
    page.add_init_script(base_seed({'app': 'GNS', 'version': 4, 'selected': 'h1', 'students': [stu('h1', '하늘', handwritingNote=NOTE1)]},
                                   SERVER_SETTINGS, admin=True, extra={'gns-cloud-v1': json.dumps(CFG)}))
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(1000)
    its = items_from_key(page)
    # 서버 응답에 쓸 items 는 라우트 호출 시점에 임시로 넣는다 — 미리 핸들러를 감싼다
    for it in its:
        it['student_answer'] = str(it.get('correct_answer') or '1')
    grade.calls.clear()
    orig_handler = grade.handler

    def grade_route(route):
        body = json.loads(route.request.post_data or '{}')
        if body.get('action') == 'grade' and 'score' in (body.get('schema') or {}).get('properties', {}):
            grade.calls.append(copy.deepcopy(body))
            prim = {'score': 100, 'passed': True, 'confidence': 0.9, 'paper_mismatch': False, 'paper_code': '초4-01',
                    'summary': '잘 풀었어요', 'correct_count': len(its), 'total_items': len(its), 'items': its}
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({
                'primary': prim, 'model': 'gemini-3.5-flash', 'second': None, 'second_model': '',
                'hw_used': False, 'hw_notes': 0, 'refs_used': 0}, ensure_ascii=False))
        return orig_handler(route)

    page.unroute('**/functions/v1/gns-grade**')
    page.route('**/functions/v1/gns-grade**', grade_route)
    page.evaluate("() => window.__GNS_EXAM__.sample(1)")
    page.wait_for_timeout(400)
    page.click('#gradeBtn1')
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.result || e.lastError); }", timeout=40000)
    page.wait_for_timeout(600)
    gc = [c for c in grade.calls if c.get('action') == 'grade' and 'score' in (c.get('schema') or {}).get('properties', {})]
    ok('② 서버 gns-grade 호출됨', bool(gc), len(grade.calls))
    if gc:
        b = gc[-1]
        ok('② 서버 페이로드 prompt 에 필체 메모 문구', LINE1 in str(b.get('prompt')), str(b.get('prompt'))[:160])
        ok('② 서버 페이로드 second_prompt 에도 문구', LINE1 in str(b.get('second_prompt')), str(b.get('second_prompt'))[-160:])
        ok('② 서버 페이로드 handwriting_note 필드·student_id', b.get('handwriting_note') == NOTE1 and b.get('student_id') == 'h1', {k: b.get(k) for k in ('student_id', 'handwriting_note')})
    res = page.evaluate("() => { const e = window.__GNS_EXAM__.entry(1); return e.result ? {via: e.result.via, score: e.result.score} : {err: e.lastError}; }")
    ok('② 서버 응답으로 채점 결과 표시', res.get('via') == 'server', res)
    ok('⓪ exam-zone(서버 채점) 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    # ───────────────────────── ②-c exam-zone.html — UI 편집·저장 + 정정 → 필체 메모 제안 ─────────────────────────
    ctx = browser.new_context(viewport={'width': 1280, 'height': 1000}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    page.add_init_script(base_seed({'app': 'GNS', 'version': 4, 'selected': 'u1', 'students': [stu('u1', '하늘')]}, LOCAL_SETTINGS, admin=True))
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(900)
    ok('② 버튼에 필체 메모 없음 표시', page.inner_text('#handBtn').strip() == '✍️ 필체 메모', page.inner_text('#handBtn'))
    page.click('#handBtn')
    page.wait_for_timeout(200)
    ok('② [✍️ 필체 메모] → 편집 창 열림', 'on' in (page.get_attribute('#handDlg', 'class') or '') and page.inner_text('#handWho') == '하늘')
    page.fill('#handInput', '7에 가로획 없음')
    page.click('#handChips button:has-text("4랑 9 비슷함")')
    ok('② 편집 창 프리셋 칩', page.input_value('#handInput') == '7에 가로획 없음, 4랑 9 비슷함', page.input_value('#handInput'))
    page.click('#handSave')
    page.wait_for_timeout(400)
    ok('② 저장 메시지', '✓' in page.inner_text('#handMsg'), page.inner_text('#handMsg'))
    st = page.evaluate("() => JSON.parse(localStorage.getItem('gns-students-v1')).students[0]")
    ok('② exam-zone 저장 → gns-students-v1.handwritingNote·rAt', st.get('handwritingNote') == '7에 가로획 없음, 4랑 9 비슷함' and (+(st.get('rAt') or 0)) > 0, st.get('handwritingNote'))
    ok('② 버튼에 ✓ 표시', '✓' in page.inner_text('#handBtn'), page.inner_text('#handBtn'))
    page.reload(wait_until='networkidle')
    page.wait_for_timeout(900)
    ok('② 새로고침 뒤 유지', page.evaluate("() => window.__GNS_EXAM__.hand.note('u1')") == '7에 가로획 없음, 4랑 9 비슷함')
    page.click('#handBtn')
    page.wait_for_timeout(200)
    ok('② 새로고침 뒤 편집 창 값 유지', page.input_value('#handInput') == '7에 가로획 없음, 4랑 9 비슷함', page.input_value('#handInput'))
    page.click('#handClose')
    page.wait_for_timeout(150)
    ok('② 닫기', 'on' not in (page.get_attribute('#handDlg', 'class') or ''))

    # AI 오판 정정 → "이 정정을 필체 메모로 남기기"
    page.evaluate("""() => {
      const items = [
        {no:1,page:1,part:'A',label:'1',prompt:'값을 구하시오',student_answer:'4',correct_answer:'9',ok:false,points:0,max:5,essay:false,reason:'오답',img:1,box:null,review:true,alt:'9'},
        {no:2,page:1,part:'A',label:'2',prompt:'값을 구하시오',student_answer:'3',correct_answer:'3',ok:true,points:5,max:5,essay:false,reason:'정답',img:1,box:null}
      ];
      const res = {src:'ai',score:50,passed:false,correct_count:1,total_items:2,summary:'test',weak_points:[],items:items};
      window.__GNS_EXAM__.preset(1,{result:res,src:'ai',score:50,confirmed:false});
      window.__GNS_EXAM__.hand.hideSug();
    }""")
    page.wait_for_timeout(300)
    page.click('[data-rv="1|0|1"]')
    page.wait_for_timeout(400)
    sug = page.evaluate("() => window.__GNS_EXAM__.hand.sug()")
    ok('② 정정 뒤 필체 메모 제안 표시', sug['open'] and "1번: '9' → AI가 '4'로 잘못 읽음" in sug['text'], sug)
    page.click('#handSugYes')
    page.wait_for_timeout(400)
    note_after = page.evaluate("() => window.__GNS_EXAM__.hand.note('u1')")
    ok('② [메모에 남기기] → handwritingNote 에 추가', note_after == "7에 가로획 없음, 4랑 9 비슷함, 1번: '9' → AI가 '4'로 잘못 읽음", note_after)
    ok('② 제안 바 닫힘', page.evaluate("() => window.__GNS_EXAM__.hand.sug().open") is False)
    hp2 = page.evaluate("() => window.__GNS_EXAM__.hand.prompt(1)")
    ok('② 남긴 정정이 다음 채점 프롬프트에 반영', ("이 학생 필체 특징: " + note_after + " — 이 특징을 감안해 숫자와 수식을 판독하세요") in hp2, hp2[:200])
    ok('⓪ exam-zone(UI) 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    # ───────────────────────── ③ report.html — 시험지 검토 필체 메모 + 정정 남기기 ─────────────────────────
    ctx = browser.new_context(viewport={'width': 1280, 'height': 1000}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    confirmed_at = '2026-12-20T11:00:00.000Z'
    cAt = 1797764400000  # 2026-12-20T11:00:00Z
    rec = {'id': 'ex-1', 'studentId': 'r1', 'unit': 'e34-num', 'stage': 'concept', 'score': 50, 'pass': False,
           'passMark': 80, 'at': cAt + 60000, 'timeMs': None, 'wrong': [], 'weak_points': [], 'src': 'ai', 'pkey': 'e34-num:concept:v0'}
    rstudent = stu('r1', '하늘', handwritingNote='7에 가로획 없음', exams=[{'id': 'ex-1', 'unit': 'e34-num', 'stage': 'concept', 'score': 50, 'at': cAt + 60000, 'pass': False, 'passMark': 80}])
    cloud = FakeCloud()
    cloud.seed_main([rstudent], [rec])
    grade = FakeGrade()
    grade.seed_archive({
        'id': 101, 'student_id': 'r1', 'student_name': '하늘', 'unit': 'e34-num', 'unit_label': '초4 · 큰 수',
        'stage': 'concept', 'score': 50, 'confirmed_at': confirmed_at, 'photo1': None, 'photo2': None,
        'answers': [
            {'label': '1', 'no': 1, 'student_answer': '4', 'correct_answer': '9', 'ok': False, 'points': 0, 'max': 5, 'img': 1},
            {'label': '2', 'no': 2, 'student_answer': '3', 'correct_answer': '3', 'ok': True, 'points': 5, 'max': 5, 'img': 1},
        ]})
    page.route('**/rest/v1/gns_state**', cloud.handler)
    page.route('**/functions/v1/gns-grade**', grade.handler)
    page.add_init_script(base_seed({'app': 'GNS', 'version': 4, 'selected': 'r1', 'students': [rstudent]}, LOCAL_SETTINGS, admin=True,
                                   extra={'gns-cloud-v1': json.dumps(CFG), 'gns-print-staff-v1': 'TESTCODE'}))
    page.goto(BASE + '/report.html', wait_until='networkidle')
    page.wait_for_timeout(800)
    ok('⓪ report 로드 · JS 에러 0', not errs, errs[:3])
    page.click('nav button[data-t="pho"]')
    page.wait_for_timeout(900)
    ok('③ 보관함 목록 불러옴', '사진 보기' in page.inner_text('#phT'), page.inner_text('#phT')[:120])
    page.click('#phT button:has-text("사진 보기")')
    page.wait_for_timeout(700)
    ok('③ 시험지 검토 화면에 필체 메모 칸', page.query_selector('.hand-box textarea') is not None and page.input_value('.hand-box textarea') == '7에 가로획 없음', page.input_value('.hand-box textarea') if page.query_selector('.hand-box textarea') else 'none')
    page.fill('.hand-box textarea', '7에 가로획 없음, 4랑 9 비슷함')
    page.click('.hand-box button:has-text("필체 메모 저장")')
    page.wait_for_timeout(1200)
    cst = cloud.rows['gns-main']['students']['students'][0]
    ok('③ report 저장 → 서버 명부 handwritingNote·rAt', cst.get('handwritingNote') == '7에 가로획 없음, 4랑 9 비슷함' and (+(cst.get('rAt') or 0)) > 0, cst.get('handwritingNote'))
    ok('③ 저장 상태 메시지', '✅' in page.inner_text('.hand-box'), page.inner_text('.hand-box')[-80:])

    # 문항 1을 O(정답)로 고치고 저장 → 필체 메모 제안 버튼
    row1 = page.locator('#phView table.ans tbody tr').nth(0)
    row1.locator('button', has_text='O').first.click()
    page.wait_for_timeout(200)
    page.click('#phView button:has-text("고친 채점 저장")')
    page.wait_for_timeout(1500)
    sb = page.query_selector('.hand-box button.hand-sugbtn')
    ok('③ 정정 저장 뒤 「이 정정을 필체 메모로 남기기」 버튼', sb is not None and '1문항' in (sb.inner_text() or ''), sb.inner_text() if sb else 'none')
    if sb:
        sb.click()
        page.wait_for_timeout(1300)
        cst2 = cloud.rows['gns-main']['students']['students'][0]
        want = "7에 가로획 없음, 4랑 9 비슷함, 1번: '9' → AI가 '4'로 잘못 읽음"
        ok('③ 필체 메모에 정정 문구 추가·저장', cst2.get('handwritingNote') == want, cst2.get('handwritingNote'))
        ok('③ 추가 문구가 textarea 에도 보임', page.input_value('.hand-box textarea') == want, page.input_value('.hand-box textarea'))
        ok('③ 저장 상태 메시지(2)', '✅' in page.inner_text('.hand-box'), page.inner_text('.hand-box')[-80:])
    # 새로고침해도 서버(모형)에서 필체 메모가 다시 보인다
    page.reload(wait_until='networkidle')
    page.wait_for_timeout(900)
    page.click('nav button[data-t="pho"]')
    page.wait_for_timeout(900)
    # 검토 완료 표시된 시험지는 ‘검토 안 한 것’에서 숨는다 — ‘전체’로 바꿔 다시 연다
    page.select_option('#phF', '')
    page.wait_for_timeout(300)
    page.click('#phT button:has-text("사진 보기")')
    page.wait_for_timeout(700)
    ta_val = page.input_value('.hand-box textarea') if page.query_selector('.hand-box textarea') else ''
    ok('③ 새로고침 뒤 필체 메모 유지', ta_val == "7에 가로획 없음, 4랑 9 비슷함, 1번: '9' → AI가 '4'로 잘못 읽음", ta_val)
    ok('⓪ report 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    # ───────────────────────── ④ math-3d.html — 학생 선택 저장 때 handwritingNote 보존 ─────────────────────────
    ctx = browser.new_context(viewport={'width': 1280, 'height': 900}, locale='ko-KR', service_workers='block')
    page = ctx.new_page()
    errs = []
    watch_errors(page, errs)
    mstu = stu('m1', '하늘', handwritingNote=NOTE1, rAt=11)
    page.add_init_script(base_seed({'app': 'GNS', 'version': 4, 'selected': None, 'students': [mstu]}, LOCAL_SETTINGS, admin=True))
    try:
        page.goto(BASE + '/math-3d.html', wait_until='domcontentloaded')
        page.wait_for_timeout(2500)
        page.click('#student-pill')
        page.wait_for_timeout(300)
        page.click('.sm-item[data-id="m1"]')
        page.wait_for_timeout(500)
        kept = page.evaluate("() => { const s = JSON.parse(localStorage.getItem('gns-students-v1')).students.find(x => x.id === 'm1'); return s ? s.handwritingNote : null; }")
        ok('④ math-3d 학생 선택 저장 뒤 handwritingNote 보존', kept == NOTE1, kept)
    except Exception as e:  # noqa: BLE001
        ok('④ math-3d 학생 선택 저장 뒤 handwritingNote 보존', False, 'exception: ' + str(e)[:120])
    ok('⓪ math-3d 콘솔·문법 에러 0', not errs, errs[:3])
    ctx.close()

    browser.close()

print('\n==== 결과 요약 ====')
bad = [r for r in results if not r[1]]
print('전체 %d개 · 통과 %d · 실패 %d' % (len(results), len(results) - len(bad), len(bad)))
for name, _, detail in bad:
    print('  FAIL', name, '::', detail)
raise SystemExit(1 if bad else 0)
