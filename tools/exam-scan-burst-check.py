#!/usr/bin/env python3
"""🖨️ exam-zone.html — 스캔 → 자동 채점 파이프라인 회귀 검증

원장님이 `C:\\gnsscan` 에 스캔을 넣었는데 ‘바로 자동 채점’이 되지 않던 문제를 고친 뒤의 회귀 테스트.
(기존 tools/exam-scan-check.py 는 PDF·폴더 감시·자동 저장 기본 동작을 그대로 검증한다)

⑦-A 확정된 자리 — 지난 시험지는 저장 완료이므로 자리를 비우고 새 스캔을 바로 채점
     (사진은 IndexedDB `#done` 키로 보관되어 잃지 않는다)
⑦-B 아직 처리 안 된(확인 대기) 스캔이 있는 자리는 덮어쓰지 않고 빈 자리로 우회
⑦-C 1·2·3번 자리가 모두 미확정으로 차 있으면 채점하지 않고 고정 알림 배너
⑦-D 1쪽만 스캔 — 2쪽을 기다리며 멈추지 않고 [1쪽만으로 지금 채점] 즉시 동작
⑦-E ☑ 자동 채점은 끈 적이 없으면 연결 시 기본 ON, 명시적으로 끈 경우만 OFF 유지
⑦-F 출근 후 클릭 없이 자동 시작 — 저장된 폴더 권한이 granted 면 바로 감시+자동 채점,
     prompt 면 큰 [▶ 스캔 폴더 바로 시작] 버튼 + 화면 아무 곳이나 첫 클릭으로 권한 요청까지
⑦-G AI 채점 실패를 조용히 삼키지 않고 원인을 고정 알림에 표시 + 감시 유지
⑦-H 폴더 읽기 실패는 8회까지 재시도(감시 유지), 복합기가 쓰는 중인 파일 잠금은 오류로 세지 않음
⑦-I 오래된 반쪽(1쪽만) 스캔은 새 시험지로 보고 그 자리에 새로 받는다
⑦-J 2번 자리 타이머가 없어도 스캔은 자동 저장(같은 단원·단계라 자동 전환 없음)
⑦-K gns-grade 가 502(Bad Gateway)를 돌려줘도 이 기기 Gemini 키가 있으면 directGrade 로 자동 전환해 채점
     (500·502·503·504 = 5xx 모두 포함 — 예전에는 503·404만 넘어가서 502에서 채점이 실패했다)
⑦-L 키가 없어 502가 그대로 보이면 ‘서버 채점 일시 오류(502) · Gemini API 키를 넣으면 바로 채점’ 안내

실행: LD_LIBRARY_PATH=/workspace/.libs GNS_SHOT_DIR=/workspace/downloads python3 tools/exam-scan-auto-check.py
"""
import base64
import functools
import http.server
import io
import json
import os
import socketserver
import threading

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8847
OUT = os.environ.get('GNS_SHOT_DIR', '/tmp/gns-shots')
os.makedirs(OUT, exist_ok=True)

FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf'
FONT_B = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.otf'
if not os.path.exists(FONT_B):
    FONT_B = FONT


def make_page(n, title):
    img = Image.new('RGB', (1240, 1754), '#FFFDF8')
    d = ImageDraw.Draw(img)
    f_big = ImageFont.truetype(FONT_B, 30)
    f_mid = ImageFont.truetype(FONT, 24)
    f_sm = ImageFont.truetype(FONT, 21)
    d.text((70, 60), 'GNS 영어수학 · 초4 네 자리 수', font=f_big, fill='#6B4A2B')
    d.text((70, 104), title, font=f_mid, fill='#8A6A4A')
    d.line((70, 150, 1170, 150), fill='#B99A72', width=3)
    d.text((70, 180), '이름: %s        날짜: 2026. 12. 08' % ('스캔테스트' if n == 1 else ''), font=f_sm, fill='#1F3F7A')
    y = 240
    for i in range(1, 11):
        a = 1000 * i + 234
        b = 321 * i
        d.text((80, y), '%2d.  %d + %d = ' % (i, a, b), font=f_mid, fill='#3F2C1B')
        d.text((560, y), '%d' % (a + b), font=f_mid, fill='#1F3F7A')
        y += 132
    d.text((78, 1680), '2쪽' if n == 2 else '1쪽', font=f_sm, fill='#B9A992')
    return img


def build_fixtures():
    p1 = make_page(1, '1단계 개념·서술형 (1쪽)')
    p2 = make_page(2, '1단계 개념·서술형 (2쪽)')
    buf = io.BytesIO()
    p1.save(buf, 'PDF', resolution=150.0, save_all=True, append_images=[p2])
    pdf2 = buf.getvalue()
    j1, j2 = io.BytesIO(), io.BytesIO()
    p1.save(j1, 'JPEG', quality=88)
    p2.save(j2, 'JPEG', quality=88)
    return pdf2, j1.getvalue(), j2.getvalue()


PDF2, JPG1, JPG2 = build_fixtures()
JPG1_B64 = base64.b64encode(JPG1).decode()
JPG2_B64 = base64.b64encode(JPG2).decode()
PDF2_B64 = base64.b64encode(PDF2).decode()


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
    {"id": "stu-scan-1", "name": "스캔테스트", "grade": "e4", "memo": "", "createdAt": 1,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False}], "selected": "stu-scan-1"}


def seed(page, settings, students=None):
    page.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last: 'stu-scan-1'}));
      localStorage.setItem('gns-active-student-v1', 'stu-scan-1');
      localStorage.setItem('gns-scan-auto', '1');
    })();""" % json.dumps({"students": students or STUDENTS, "settings": settings}, ensure_ascii=False))


FAKE_DIR = r"""(() => {
  const b64 = (s) => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const mk = (b64data, type, name, lastModified) => new File([b64(b64data)], name, { type, lastModified });
  window.__FAKE = {
    files: new Map(),
    picks: 0,
    perm: 'granted',
    permReqs: 0,
    failEntries: false,     /* 폴더 읽기 자체가 실패하는 상황 */
    lockName: '',           /* 복합기가 아직 쓰는 중(getFile 잠금)인 파일 */
    add(name, b64data, type, lastModified) {
      this.files.set(name, mk(b64data, type, name, lastModified || Date.now()));
      return name;
    },
    drop(name) { this.files.delete(name); },
    dir(name) {
      return {
        kind: 'directory',
        name: name || 'GNS_스캔',
        async queryPermission() { return window.__FAKE.perm; },
        async requestPermission() { window.__FAKE.permReqs++; window.__FAKE.perm = 'granted'; return 'granted'; },
        async *entries() {
          if (window.__FAKE.failEntries) throw new DOMException('폴더 접근이 끊겼습니다', 'NotFoundError');
          for (const [n, f] of window.__FAKE.files) {
            yield [n, { kind: 'file', name: n, async getFile() {
              if (window.__FAKE.lockName && window.__FAKE.lockName === n) throw new DOMException('파일이 잠겨 있습니다', 'NotReadableError');
              return f;
            } }];
          }
        },
        async *values() { for (const [, f] of window.__FAKE.files) yield f; },
        async getFileHandle(n) { return { kind: 'file', name: n, async getFile() { return window.__FAKE.files.get(n); } }; }
      };
    },
    handle() { return window.__FAKE.dir('GNS_스캔'); },
    savedHandle(perm) { window.__FAKE.perm = perm || 'granted'; return window.__FAKE.dir('GNS_스캔'); }
  };
  window.showDirectoryPicker = async () => { window.__FAKE.picks++; return window.__FAKE.handle(); };
})();"""


def shot(page, name):
    path = os.path.join(OUT, name)
    page.screenshot(path=path)
    print('SHOT', path)
    return path


def entry(page, k):
    return page.evaluate("k => window.__GNS_EXAM__.entry(k)", k)


def scan_state(page):
    return page.evaluate("() => window.__GNS_EXAM__.scan.state()")


def photo_keys(pg):
    return pg.evaluate("""async () => {
      const db = await new Promise(res => { const q = indexedDB.open('gns-exam-photos'); q.onsuccess = () => res(q.result); q.onerror = () => res(null); });
      if (!db) return [];
      return await new Promise(res => { try { const tx = db.transaction('photos','readonly'); const rq = tx.objectStore('photos').getAllKeys(); rq.onsuccess = () => res((rq.result || []).map(String)); rq.onerror = () => res([]); } catch (e) { res([]); } });
    }""")


SETTINGS = {"apiKey": "", "model": "", "sync": False, "server": False, "dual": False, "v2": True}
API_SETTINGS = {"apiKey": "TEST-KEY", "model": "gemini-3.5-flash", "sync": True, "server": False, "dual": False, "v2": True}
DEMO_SETTINGS = dict(SETTINGS)

GRADE_OK = {
    "score": 92, "passed": True, "confidence": 0.93,
    "summary": "빈칸 10문항·논술 3문항을 정답표와 대조해 채점했습니다.",
    "correct_count": 12, "total_items": 13,
    "paper_code": "e34-num", "paper_title": "네 자리 수", "paper_stage": "개념", "paper_mismatch": False,
    "items": [
        {"no": 1, "ok": True, "points": 1, "max": 1, "student_answer": "2", "correct_answer": "2"},
        {"no": 2, "ok": True, "points": 1, "max": 1, "student_answer": "80", "correct_answer": "80"},
        {"no": 3, "ok": False, "points": 0, "max": 1, "student_answer": "100", "correct_answer": "1000"},
    ],
    "weak_points": ["자릿값 10개 = 윗자리 1개"],
}
GRADE_CALC = {
    "score": 76, "passed": False, "confidence": 0.9, "summary": "계산력 채점.",
    "correct_count": 76, "total_items": 100,
    "paper_code": "e34-num", "paper_title": "네 자리 수", "paper_stage": "계산", "paper_mismatch": False,
    "items": [], "weak_points": ["받아올림"],
}

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])

    def mock_grade(pg, payload):
        body = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(payload, ensure_ascii=False)}]}}]},
                          ensure_ascii=False)

        def handler(route):
            try:
                route.fulfill(status=200, content_type="application/json", body=body)
            except Exception:
                pass

        pg.route("https://generativelanguage.googleapis.com/**", handler)

    def open_page(settings, admin=True):
        c = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
        pg = c.new_page()
        perrs = []
        pg.on('pageerror', lambda e: perrs.append(str(e)))
        seed(pg, settings)
        if admin:
            pg.add_init_script("try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}")
        pg.add_init_script(FAKE_DIR)
        pg.goto(BASE + '/exam-zone.html', wait_until='networkidle')
        pg.wait_for_timeout(700)
        return c, pg, perrs

    def connect(pg):
        pg.click('#scanBtn')
        pg.wait_for_function("() => window.__GNS_EXAM__.scan.state().watching", timeout=20000)
        pg.wait_for_timeout(500)

    def add_file(pg, name, b64, delta=0, mime='image/jpeg'):
        pg.evaluate("([n, b, d, m]) => window.__FAKE.add(n, b, m, Date.now() + d)", [name, b64, delta, mime])

    # ── ⑦-A 확정된 자리 — 비우고 새 스캔을 바로 받는다 ──
    cA, pA, eA = open_page(API_SETTINGS)
    mock_grade(pA, GRADE_OK)
    def slow_grade(pg, payload, ms):
        body = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(payload, ensure_ascii=False)}]}}]},
                          ensure_ascii=False)
        import time

        def handler(route):
            time.sleep(ms / 1000.0)
            try:
                route.fulfill(status=200, content_type="application/json", body=body)
            except Exception:
                pass

        pg.route("https://generativelanguage.googleapis.com/**", handler)

    ANS = ['2', '80', '1000', '7043', '8602', '9060', '6200', '6', '4030', '2']
    GRADE_FULL = dict(GRADE_OK)
    GRADE_FULL["items"] = [{"no": i + 1, "page": 1, "part": "A", "ok": True, "points": 1, "max": 1,
                            "student_answer": ANS[i], "correct_answer": ANS[i], "box": [80 + i * 80, 600, 130 + i * 80, 800], "img": 1}
                           for i in range(10)] + \
                          [{"no": i + 1, "page": 2, "part": "B", "ok": i != 1, "points": 5 if i != 1 else 3, "max": 5,
                            "steps": "①○ ②× ③○" if i == 1 else "①○ ②○ ③○", "reason": "50을 쓰지 않음" if i == 1 else "정답",
                            "student_answer": "서술", "box": [200 + i * 250, 100, 400 + i * 250, 900], "img": 2} for i in range(3)]
    GRADE_OK = GRADE_FULL

    # ── ⑧-A 자동 저장 ON — 채점 중에 3명 시험지(6장)가 한꺼번에 들어와도 차례로 모두 채점·확정 ──
    cA, pA, eA = open_page(API_SETTINGS)
    slow_grade(pA, GRADE_OK, 2500)
    connect(pA)
    pA.click('#scanAutoSave')
    pA.wait_for_timeout(250)
    for i in range(6):
        add_file(pA, 'burst-%03d.jpg' % (i + 1), JPG1_B64 if i % 2 == 0 else JPG2_B64, delta=i * 10)
    pA.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 3", timeout=150000)
    pA.wait_for_timeout(500)
    stA = scan_state(pA)
    ok('⑧-A 한꺼번에 들어온 3명 시험지를 모두 채점', stA['grades'] == 3, {k: stA.get(k) for k in ('grades', 'autoSaved', 'queued')})
    ok('⑧-A 3장 모두 자동 확정', stA['autoSaved'] == 3)
    ok('⑧-A 대기줄 비움', stA['queued'] == 0)
    ok('⑧-A 콘솔 에러 0', not eA, eA[:3])
    cA.close()

    # ── ⑧-B 자동 저장 OFF — 확정 전 시험지는 확인함으로 빠져 자리를 막지 않는다 → 4장 모두 채점
    cB, pB, eB = open_page(API_SETTINGS)
    mock_grade(pB, GRADE_FULL)
    connect(pB)
    for i in range(8):
        add_file(pB, 'hold-%03d.jpg' % (i + 1), JPG1_B64 if i % 2 == 0 else JPG2_B64, delta=i * 10)
    pB.wait_for_function("() => window.__GNS_EXAM__.scan.state().grades >= 4", timeout=150000)
    pB.wait_for_timeout(3000)
    stB = scan_state(pB)
    ok('⑧-B 4장 모두 채점 (자리 꽉 참 없음)', stB['grades'] == 4 and stB['queued'] == 0 and not stB['queueHeld'], {k: stB.get(k) for k in ('grades', 'queued', 'queueHeld', 'inbox')})
    ok('⑧-B 확정 전 4장은 확인함에', stB['inbox'] == 4, stB['inbox'])
    pB.evaluate("() => window.__GNS_EXAM__.scan.inboxOpen(0)")
    pB.wait_for_timeout(1500)
    e1 = entry(pB, 1)
    ok('⑧-B 확인함에서 열면 자리로 돌아옴(점수·사진 그대로)', e1['photo'] and e1['result'] and e1['result']['score'] == 92 and scan_state(pB)['inbox'] == 3, {'photo': e1['photo'], 'score': (e1['result'] or {}).get('score'), 'inbox': scan_state(pB)['inbox']})
    # ── ⑧-N 확인함 검토 창 — 사진 크게 · 문항별 학생 답/정답 · 맞음/틀림 바꾸면 점수 다시 계산
    pB.evaluate("() => window.__GNS_EXAM__.scan.inboxReview(0)"); pB.wait_for_timeout(1500)
    r0 = pB.evaluate("() => window.__GNS_EXAM__.scan.irState()")
    ok('⑧-N 검토 창이 열리고 사진·문항이 보임', r0 and r0['open'] and r0['img'] and r0['rows'] == r0['items'] and r0['items'] > 0, r0)
    pB.evaluate("() => window.__GNS_EXAM__.scan.irSet(0, false)")
    r1 = pB.evaluate("() => window.__GNS_EXAM__.scan.irState()")
    pB.evaluate("() => window.__GNS_EXAM__.scan.irSet(0, true)")
    r2 = pB.evaluate("() => window.__GNS_EXAM__.scan.irState()")
    ok('⑧-N 맞음/틀림을 바꾸면 점수가 다시 계산됨', r1['ok0'] is False and r2['ok0'] is True and r1['score'] <= r2['score'] and scan_state(pB)['inbox'] == 3, {'x': r1['score'], 'o': r2['score']})
    nmk = pB.evaluate("() => document.querySelectorAll('#irMarks [data-irmk]').length")
    pB.click('#irMarks [data-irmk="0"]'); pB.wait_for_timeout(300)
    r3 = pB.evaluate("() => window.__GNS_EXAM__.scan.irState()")
    pB.screenshot(path='/tmp/ir-review.png')
    pB.click('#irMarks [data-irmk="0"]'); pB.wait_for_timeout(300)
    r4 = pB.evaluate("() => window.__GNS_EXAM__.scan.irState()")
    ok('⑧-N 사진 위 답 칸을 누르면 맞음↔틀림이 바뀜', nmk > 0 and r3['ok0'] is False and r4['ok0'] is True and r3['score'] < r4['score'], {'marks': nmk, 'x': r3['score'], 'o': r4['score']})
    # ── ⑧-R 검토 창 ‘고치기’ — 학생 바꾸기는 결과 그대로, 단원·단계 바꾸면 확정 막고 이 창에서 다시 채점 → 확인함으로 돌아와 창이 다시 열림
    f0 = pB.evaluate("() => window.__GNS_EXAM__.scan.irFix()")
    ok('⑧-R 고치기 줄(학생·단원 목록)이 보임', f0['open'] and f0['stuOpts'] > 0 and f0['unitOpts'] > 50, f0)
    other = pB.evaluate("(cur) => { const o = [...document.querySelectorAll('#irStuSel option')].map(x => x.value).filter(v => v && v !== cur); return o[0] || ''; }", f0['stu'])
    if other:
        pB.select_option('#irStuSel', other); pB.wait_for_timeout(300)
        f1 = pB.evaluate("() => window.__GNS_EXAM__.scan.irFix()")
        ok('⑧-R 학생만 바꾸면 이름만 바뀌고 점수 그대로', f1['stu'] == other and f1['score'] == f0['score'], f1)
    stg2 = pB.evaluate("(cur) => { const o = [...document.querySelectorAll('#irStgSel option')].map(x => x.value).filter(v => v !== cur); return o[0] || ''; }", f0['stage'])
    if stg2:
        pB.select_option('#irStgSel', stg2); pB.wait_for_timeout(200)
        f2 = pB.evaluate("() => window.__GNS_EXAM__.scan.irFix()")
        ok('⑧-R 단계를 바꾸면 다시 채점 전까지 확정 막힘', f2['confirmDis'], f2)
    n0 = scan_state(pB)['inbox']
    pB.evaluate("() => window.__GNS_EXAM__.scan.irRegrade()")
    pB.wait_for_timeout(6000)
    f3 = pB.evaluate("() => window.__GNS_EXAM__.scan.irFix()")
    ok('⑧-R 이 창에서 다시 채점 → 확인함으로 돌아와 창이 다시 열림', f3.get('open') and f3.get('score') is not None and '다시 채점' in (f3.get('why') or '') and scan_state(pB)['inbox'] == n0 and (not stg2 or f3.get('stage') == stg2), {'f3': f3, 'inbox': scan_state(pB)['inbox'], 'n0': n0})
    # ── ⑧-S 검토 창 ‘이대로 최종 확정’ — 시험장 자리에 다시 보이지 않고 바로 확정·저장, 확인함에서 빠짐
    pB.evaluate("() => window.__GNS_EXAM__.scan.inboxReview(0)"); pB.wait_for_timeout(800)
    n1 = scan_state(pB)['inbox']
    f3b = pB.evaluate("() => window.__GNS_EXAM__.scan.irFix()")
    pB.evaluate("() => window.__GNS_EXAM__.scan.irConfirm()")
    pB.wait_for_timeout(5000)
    f4 = pB.evaluate("() => window.__GNS_EXAM__.scan.irFix()")
    slots = pB.evaluate("() => [1,2,3].map(k => { const e = window.__GNS_EXAM__.entry(k); return [e.confirmed, !!e.photo, !!e.result]; })")
    ok('⑧-S 이대로 확정 → 창 닫힘 · 확인함 1장 줄어듦', (not f4.get('open')) and scan_state(pB)['inbox'] == n1 - 1, {'before': f3b, 'f4': f4, 'inbox': scan_state(pB)['inbox'], 'n1': n1, 'slots': slots})
    ok('⑧-B 콘솔 에러 0', not eB, eB[:3])
    cB.close()

    # ── ⑧-C AI가 문항을 다 못 읽으면(3/13) 짧은 형식으로 한 번 더 채점하고, 그래도 모자라면 자동 저장하지 않음 ──
    cC, pC, eC = open_page(API_SETTINGS)
    hits = {"n": 0}
    short = dict(GRADE_FULL); short["items"] = GRADE_FULL["items"][:3]
    sbody = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(short, ensure_ascii=False)}]}}]}, ensure_ascii=False)
    def h3(route):
        hits["n"] += 1
        route.fulfill(status=200, content_type="application/json", body=sbody)
    pC.route("https://generativelanguage.googleapis.com/**", h3)
    connect(pC)
    pC.click('#scanAutoSave'); pC.wait_for_timeout(250)
    add_file(pC, 'short-001.jpg', JPG1_B64); add_file(pC, 'short-002.jpg', JPG2_B64, delta=10)
    pC.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=90000)
    pC.wait_for_timeout(800)
    stC = scan_state(pC)
    ok('⑧-C 빠진 문항이 있으면 한 번 더 채점 요청', hits["n"] >= 2, hits)
    ok('⑧-C 다 못 읽은 결과는 자동 저장 보류', stC['autoSaved'] == 0 and ('다 읽지 못함' in str(stC.get('lastAutoSave')) or '확인 필요' in str(stC.get('lastAutoSave'))), stC.get('lastAutoSave'))
    cC.close()

    # ── ⑧-D 같은 학생이 같은 시험지를 두 번 넣으면 기록은 마지막 것 하나만 ──
    cD, pD, eD = open_page(API_SETTINGS)
    mock_grade(pD, GRADE_FULL)
    connect(pD)
    pD.click('#scanAutoSave'); pD.wait_for_timeout(250)
    for n in range(2):
        add_file(pD, 'dup-%d-1.jpg' % n, JPG1_B64, delta=n * 100); add_file(pD, 'dup-%d-2.jpg' % n, JPG2_B64, delta=n * 100 + 10)
    pD.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 2", timeout=120000)
    pD.wait_for_timeout(600)
    recs = pD.evaluate("""() => { const l = JSON.parse(localStorage.getItem('gns-exams-v1') || '{"records":[]}').records || [];
      const s = (JSON.parse(localStorage.getItem('gns-students-v1') || '{}').students || []).find(x => x.id === 'stu-scan-1') || {};
      return { log: l.filter(r => r.studentId === 'stu-scan-1').map(r => r.pkey), stu: (s.exams || []).map(x => x.pkey) }; }""")
    ok('⑧-D 채점 기록(로그)은 같은 시험지 1건만', len(recs['log']) == 1 and recs['log'][0], recs)
    ok('⑧-D 학생 진도 기록도 같은 시험지 1건만', len(recs['stu']) == 1, recs)
    cD.close()

    # ── ⑧-E 두 AI 교차 판독: 서술형은 받아쓰기가 달라도 노란 확인·O/X 없이 부분점수 그대로 ──
    DUAL = dict(API_SETTINGS); DUAL["dual"] = True
    cE, pE, eE = open_page(DUAL)
    second = {"items": [{"no": i + 1, "page": 1, "part": "A", "student_answer": ("999" if i == 2 else ANS[i]), "confidence": 0.9} for i in range(10)] +
                       [{"no": i + 1, "page": 2, "part": "B", "student_answer": "전혀 다르게 받아 적은 긴 서술 문장", "confidence": 0.8} for i in range(3)]}
    b1 = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(GRADE_FULL, ensure_ascii=False)}]}}]}, ensure_ascii=False)
    b2 = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(second, ensure_ascii=False)}]}}]}, ensure_ascii=False)
    pE.route("https://generativelanguage.googleapis.com/**", lambda route: route.fulfill(status=200, content_type="application/json", body=(b2 if "flash-lite" in route.request.url else b1)))
    connect(pE); pE.click('#scanAutoSave'); pE.wait_for_timeout(250)
    add_file(pE, 'dual-1.jpg', JPG1_B64); add_file(pE, 'dual-2.jpg', JPG2_B64, delta=10)
    pE.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=90000)
    pE.wait_for_timeout(600)
    r = entry(pE, 1)['result']
    rev = [(it['label'], it.get('essay')) for it in r['items'] if it.get('review')]
    ess = [it for it in r['items'] if it.get('essay')]
    a3 = [it for it in r['items'] if it['label'] == '1-A3'][0]
    ok('⑧-E 판독이 엇갈린 빈칸은 3번째 판독 다수결로 결정(1000 · 맞음)', a3.get('voted') and a3['ok'] and not a3.get('review'), {k: a3.get(k) for k in ('student_answer', 'alt', 'third', 'ok', 'reason')})
    ok('⑧-E 서술형은 받아쓰기가 달라도 노란 확인 없음', not any(e for _, e in rev), rev)
    ok('⑧-E 서술형 부분점수 그대로(3/5) · 점수 반영', [x['points'] for x in ess] == [5, 3, 5] and r['score'] == round((10 + 13) / 25 * 100), ([x['points'] for x in ess], r['score']))
    html = pE.evaluate("() => document.getElementById('items1').innerHTML")
    ok('⑧-E 다수결로 정해져 O/X 버튼 없음', html.count('data-rv=') == 0, html.count('data-rv='))
    ok('⑧-E 콘솔 에러 0', not eE, eE[:3])
    cE.close()

    # ── ⑧-F 시험지 이름을 명단에서 못 찾으면 원장님이 학생을 고르는 창 → 고르면 그 학생으로 채점·저장 ──
    STU2 = json.loads(json.dumps(STUDENTS))
    STU2["students"].append({"id": "stu-se", "name": "이세은", "grade": "e4", "memo": "", "createdAt": 2,
                             "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False})
    cF = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR'); pF = cF.new_page(); eF = []
    pF.on('pageerror', lambda e: eF.append(str(e)))
    seed(pF, API_SETTINGS, STU2)
    pF.add_init_script("try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}")
    pF.add_init_script(FAKE_DIR)
    pF.goto(BASE + '/exam-zone.html', wait_until='networkidle'); pF.wait_for_timeout(700)
    mock_grade(pF, GRADE_FULL)
    pF.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }",
                {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "개념", "confidence": 0.95, "student_name": "이채은"})
    connect(pF)
    pF.click('#scanAutoSave'); pF.wait_for_timeout(250)
    add_file(pF, 'nm-1.jpg', JPG1_B64); add_file(pF, 'nm-2.jpg', JPG2_B64, delta=10)
    pF.wait_for_selector('#sbBtns select', timeout=60000)
    title = pF.evaluate("() => document.getElementById('sbTitle').textContent")
    btns = pF.evaluate("() => [...document.querySelectorAll('#sbBtns button')].map(b => b.textContent)")
    ok('⑧-F 이름을 못 찾으면 학생 고르기 창', '이채은' in title and any('이세은' in b for b in btns), (title, btns))
    pF.click('#sbBtns button.pri')   # 추천 후보(이세은) 버튼
    pF.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 1", timeout=60000)
    who = pF.evaluate("() => (JSON.parse(localStorage.getItem('gns-exams-v1')||'{\"records\":[]}').records||[]).map(r => r.name)")
    ok('⑧-F 고른 학생(이세은)으로 채점·자동 저장', who == ['이세은'], who)
    ok('⑧-F 콘솔 에러 0', not eF, eF[:3])
    cF.close()

    # ── ⑧-G 자동 검토: 답=정답인데 틀림 → 맞음으로 고침 / 답≠정답인데 맞음 → 한 번 더 채점 후에도 남으면 저장 보류 ──
    def graded(items_mut):
        g = json.loads(json.dumps(GRADE_FULL))
        items_mut(g["items"])
        return g
    def m1(it):
        it[0]["ok"] = False; it[0]["points"] = 0            # 2 = 2 인데 틀렸다고 함
        it[1]["student_answer"] = "80.0"; it[1]["ok"] = False; it[1]["points"] = 0   # 80.0 = 80
    cG, pG, eG = open_page(API_SETTINGS)
    mock_grade(pG, graded(m1))
    connect(pG); pG.click('#scanAutoSave'); pG.wait_for_timeout(250)
    add_file(pG, 'rv-1.jpg', JPG1_B64); add_file(pG, 'rv-2.jpg', JPG2_B64, delta=10)
    pG.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 1 || !!(window.__GNS_EXAM__.scan.state().lastAutoSave||{}).why", timeout=90000)
    pG.wait_for_timeout(500)
    r = entry(pG, 1)['result']
    ok('⑧-G 답=정답인데 틀림 → 자동으로 맞음', r['items'][0]['ok'] and r['items'][1]['ok'] and r['check']['fixed'] == 2, r.get('check'))
    ok('⑧-G 고친 뒤 점수 다시 계산(92점) · 자동 저장', r['score'] == 92 and scan_state(pG)['autoSaved'] == 1, (r['score'], scan_state(pG)['autoSaved']))
    cG.close()
    def m2(it):
        it[2]["student_answer"] = "100"; it[2]["ok"] = True   # 정답 1000 인데 100 을 맞았다고 함
    cH, pH, eH = open_page(API_SETTINGS)
    hitsH = {"n": 0}
    bH = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(graded(m2), ensure_ascii=False)}]}}]}, ensure_ascii=False)
    def hH(route):
        hitsH["n"] += 1; route.fulfill(status=200, content_type="application/json", body=bH)
    pH.route("https://generativelanguage.googleapis.com/**", hH)
    connect(pH); pH.click('#scanAutoSave'); pH.wait_for_timeout(250)
    add_file(pH, 'rv2-1.jpg', JPG1_B64); add_file(pH, 'rv2-2.jpg', JPG2_B64, delta=10)
    pH.wait_for_function("() => !!(window.__GNS_EXAM__.scan.state().lastAutoSave||{}).text", timeout=90000)
    pH.wait_for_timeout(500)
    stH = scan_state(pH)
    rH = entry(pH, 1)['result']; a3h = [it for it in rH['items'] if it['label'] == '1-A3'][0]
    ok('⑧-G 답≠정답인데 맞음 → 3번째 판독 요청', hitsH["n"] >= 2, hitsH)
    ok('⑧-G 3번째도 100으로 읽음 → 다수결로 틀림 · 자동 저장', (not a3h['ok']) and a3h.get('voted') and stH['autoSaved'] == 1, {k: a3h.get(k) for k in ('student_answer', 'third', 'ok', 'reason')})
    ok('⑧-G 콘솔 에러 0', not eG and not eH, (eG + eH)[:3])
    cH.close()

    # ── ⑧-H 복합기가 여러 장을 한 PDF(6쪽 = 시험지 3장)로 보내면 2쪽씩 나눠 3장 모두 채점·저장 ──
    FAKE_PDF = r"""(() => {
      window.pdfjsLib = { GlobalWorkerOptions: {}, getDocument: () => ({ promise: Promise.resolve({
        numPages: 6,
        getPage: async (i) => ({ getViewport: ({ scale }) => ({ width: 600 * scale, height: 850 * scale }),
          render: ({ canvasContext }) => { canvasContext.fillStyle = '#fff'; canvasContext.fillRect(0, 0, 4000, 4000); canvasContext.fillStyle = '#000'; canvasContext.font = '60px sans-serif'; canvasContext.fillText('page ' + i, 50, 120); return { promise: Promise.resolve() }; },
          cleanup: () => {} }),
        destroy: () => {} }) }) };
    })();"""
    cI = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR'); pI = cI.new_page(); eI = []
    pI.on('pageerror', lambda e: eI.append(str(e)))
    seed(pI, API_SETTINGS)
    pI.add_init_script("try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}")
    pI.add_init_script(FAKE_DIR); pI.add_init_script(FAKE_PDF)
    pI.goto(BASE + '/exam-zone.html', wait_until='networkidle'); pI.wait_for_timeout(700)
    mock_grade(pI, GRADE_FULL)
    connect(pI); pI.click('#scanAutoSave'); pI.wait_for_timeout(250)
    pI.evaluate("(b) => window.__FAKE.add('20261211192630.pdf', b, 'application/pdf', Date.now())", PDF2_B64)
    pI.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 3", timeout=150000)
    pI.wait_for_timeout(3000)
    stI = scan_state(pI)
    ok('⑧-H 6쪽 PDF → 시험지 3장 모두 채점·저장', stI['grades'] == 3 and stI['autoSaved'] == 3 and stI['queued'] == 0, {k: stI.get(k) for k in ('grades', 'autoSaved', 'queued')})
    ok('⑧-H 다 끝난 뒤 같은 PDF를 다시 채점하지 않음', stI['grades'] == 3, stI['grades'])
    ok('⑧-H 콘솔 에러 0', not eI, eI[:3])
    cI.close()

    # ── ⑧-I 채점이 ‘다른 단원 시험지’라고 하면 보류하지 않고 그 단원으로 바꿔 다시 채점 ──
    cJ, pJ, eJ = open_page(API_SETTINGS)
    wrongG = json.loads(json.dumps(GRADE_FULL)); wrongG.update({"paper_code": "e34-mul", "paper_title": "곱셈과 나눗셈", "paper_stage": "개념"})
    rightG = json.loads(json.dumps(GRADE_FULL)); rightG.update({"paper_code": "e34-mul", "paper_title": "곱셈과 나눗셈", "paper_stage": "개념"})
    hitsJ = {"n": 0}
    def hJ(route):
        hitsJ["n"] += 1
        g = wrongG
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(g, ensure_ascii=False)}]}}]}, ensure_ascii=False))
    pJ.route("https://generativelanguage.googleapis.com/**", hJ)
    pJ.evaluate("() => { window.__GNS_TEST = { paperId: null }; }")
    connect(pJ); pJ.click('#scanAutoSave'); pJ.wait_for_timeout(250)
    add_file(pJ, 'wp-1.jpg', JPG1_B64); add_file(pJ, 'wp-2.jpg', JPG2_B64, delta=10)
    pJ.wait_for_function("() => window.__GNS_EXAM__.scan.state().grades >= 1 && !!(window.__GNS_EXAM__.scan.state().lastAutoSave||{}).text", timeout=120000)
    pJ.wait_for_timeout(800)
    infoJ = pJ.evaluate("""() => { const z = JSON.parse(localStorage.getItem('gns-exam-zone-v2') || localStorage.getItem('gns-exam-zone-v1') || '{}');
      return { keys: Object.keys(z), unit: localStorage.getItem('gns-exam-unit-v1') }; }""")
    ok('⑧-I 다른 단원(e34-mul)으로 읽히면 그 단원으로 바꿔 다시 채점', hitsJ["n"] >= 2 and infoJ['unit'] == 'e34-mul', (hitsJ, infoJ))
    ok('⑧-I 콘솔 에러 0', not eJ, eJ[:3])
    cJ.close()

    # ── ⑧-J 옮겨 갈 자리에 이미 저장 끝난 시험지가 있어도 보류하지 않고 비운 뒤 채점·저장 ──
    cK, pK, eK = open_page(API_SETTINGS)
    mock_grade(pK, GRADE_FULL)
    pK.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "개념", "confidence": 0.95})
    connect(pK); pK.click('#scanAutoSave'); pK.wait_for_timeout(250)
    add_file(pK, 'db-1.jpg', JPG1_B64); add_file(pK, 'db-2.jpg', JPG2_B64, delta=10)
    pK.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 1", timeout=90000)
    pK.wait_for_timeout(600)
    pK.evaluate("() => window.__GNS_EXAM__.switchUnit('e34-mul')"); pK.wait_for_timeout(600)
    add_file(pK, 'db2-1.jpg', JPG1_B64, delta=200); add_file(pK, 'db2-2.jpg', JPG2_B64, delta=210)
    pK.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 2 || /옮기지 못했/.test((window.__GNS_EXAM__.scan.state().lastAutoSave||{}).text||'')", timeout=120000)
    pK.wait_for_timeout(500)
    stK = scan_state(pK)
    ok('⑧-J 자리에 저장 끝난 시험지가 있어도 보류 없이 두 번째도 자동 저장', stK['autoSaved'] >= 2, {k: stK.get(k) for k in ('autoSaved', 'lastAutoSave')})
    ok('⑧-J 콘솔 에러 0', not eK, eK[:3])
    cK.close()

    # ── ⑧-K 확인함에서 연 시험지 — 학생을 바꾸면 결과 그대로 따라가고, 단원을 바꾸면 따라가서 다시 채점 ──
    STU3 = json.loads(json.dumps(STUDENTS))
    STU3["students"].append({"id": "stu-b", "name": "다른학생", "grade": "e4", "memo": "", "createdAt": 2,
                             "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False})
    cL = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR'); pL = cL.new_page(); eL = []
    pL.on('pageerror', lambda e: eL.append(str(e)))
    seed(pL, API_SETTINGS, STU3)
    pL.add_init_script("try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}")
    pL.add_init_script(FAKE_DIR)
    pL.goto(BASE + '/exam-zone.html', wait_until='networkidle'); pL.wait_for_timeout(700)
    hitsL = {"n": 0}
    bL = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(GRADE_FULL, ensure_ascii=False)}]}}]}, ensure_ascii=False)
    def hL(route):
        hitsL["n"] += 1; route.fulfill(status=200, content_type="application/json", body=bL)
    pL.route("https://generativelanguage.googleapis.com/**", hL)
    pL.evaluate("() => { window.__GNS_TEST = { paperId: null }; }")
    connect(pL)      # 자동 저장 꺼짐 → 채점 뒤 확인함으로
    add_file(pL, 'ib-1.jpg', JPG1_B64); add_file(pL, 'ib-2.jpg', JPG2_B64, delta=10)
    pL.wait_for_function("() => window.__GNS_EXAM__.scan.state().inbox >= 1", timeout=90000)
    pL.evaluate("() => window.__GNS_EXAM__.scan.inboxOpen(0)"); pL.wait_for_timeout(1200)
    pL.evaluate("() => window.__GNS_EXAM__.switchStudent('stu-b')"); pL.wait_for_timeout(1500)
    eb = entry(pL, 1)
    ok('⑧-K 학생을 바꾸면 시험지·점수가 그 학생 자리로 따라감', eb['photo'] and eb['result'] and eb['result']['score'] == 92, {'photo': bool(eb['photo']), 'score': (eb['result'] or {}).get('score')})
    n0 = hitsL["n"]
    pL.evaluate("() => window.__GNS_EXAM__.switchUnit('e34-mul')")
    pL.wait_for_function("(n) => !!window.__GNS_EXAM__.entry(1).result", arg=n0, timeout=90000); pL.wait_for_timeout(800)
    eu = entry(pL, 1)
    ok('⑧-K 단원을 바꾸면 시험지가 따라가고 그 단원으로 다시 채점', eu['photo'] and eu['unit'] == 'e34-mul' and hitsL["n"] > n0, {'photo': bool(eu['photo']), 'unit': eu.get('unit'), 'calls': hitsL["n"] - n0})
    ok('⑧-K 콘솔 에러 0', not eL, eL[:3])
    cL.close()

    # ── ⑧-L 앞장·뒷장이 거꾸로 들어오면(1번 사진이 2/2쪽) 바꿔 끼우고 채점·저장 ──
    cM, pM, eM = open_page(API_SETTINGS)
    mock_grade(pM, GRADE_FULL)
    pM.evaluate("""() => { let n = 0; window.__GNS_TEST = { paperId: (e) => { n++; window.__swapCalls = n;
      return n === 1 ? { unit_code: '초4-01', unit_title: '네 자리 수', stage: '개념', page_side: 2, confidence: 0.9 }
                     : { unit_code: '초4-01', unit_title: '네 자리 수', stage: '개념', page_side: 1, student_name: '스캔테스트', confidence: 0.95 }; } }; }""")
    connect(pM); pM.click('#scanAutoSave'); pM.wait_for_timeout(250)
    add_file(pM, 'sw-1.jpg', JPG2_B64); add_file(pM, 'sw-2.jpg', JPG1_B64, delta=10)
    pM.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 1 || !!(window.__GNS_EXAM__.scan.state().lastAutoSave||{}).text", timeout=90000)
    pM.wait_for_timeout(500)
    sw = pM.evaluate("() => ({ calls: window.__swapCalls, swapped: !!window.__GNS_EXAM__.entry(1).swapped, saved: window.__GNS_EXAM__.scan.state().autoSaved })")
    ok('⑧-L 거꾸로 들어온 앞·뒷장을 바꿔 끼우고 다시 읽어 자동 저장', sw['calls'] == 2 and sw['swapped'] and sw['saved'] == 1, sw)
    ok('⑧-L 콘솔 에러 0', not eM, eM[:3])
    cM.close()

    # ── ⑧-M Claude 키가 있으면 두 번째 판독을 Claude가 맡고, 엇갈린 문항은 Gemini 3번째 판독으로 다수결 ──
    CL = dict(API_SETTINGS); CL["claudeKey"] = "sk-ant-test-0000000000000000"; CL["claudeModel"] = "claude-sonnet-5-5"
    cN, pN, eN = open_page(CL)
    mock_grade(pN, GRADE_FULL)
    hitsN = {"n": 0, "hdr": ""}
    readN = {"items": [{"no": i + 1, "page": 1, "part": "A", "student_answer": ("999" if i == 2 else ANS[i]), "confidence": 0.9} for i in range(10)]}
    def hN(route):
        hitsN["n"] += 1; hitsN["hdr"] = route.request.headers.get("anthropic-dangerous-direct-browser-access", "")
        body = readN if hitsN["n"] == 1 else {"items": [{"no": 3, "page": 1, "part": "A", "student_answer": "1000", "confidence": 0.9}]}
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"content": [{"type": "text", "text": json.dumps(body, ensure_ascii=False)}]}, ensure_ascii=False))
    pN.route("https://api.anthropic.com/**", hN)
    connect(pN); pN.click('#scanAutoSave'); pN.wait_for_timeout(250)
    add_file(pN, 'cl-1.jpg', JPG1_B64); add_file(pN, 'cl-2.jpg', JPG2_B64, delta=10)
    pN.wait_for_function("() => window.__GNS_EXAM__.scan.state().autoSaved >= 1 || !!(window.__GNS_EXAM__.scan.state().lastAutoSave||{}).text", timeout=90000)
    pN.wait_for_timeout(500)
    rN = entry(pN, 1)['result']; a3n = [it for it in rN['items'] if it['label'] == '1-A3'][0]
    ok('⑧-M Claude가 두 번째 판독 (브라우저 직접 호출 헤더)', hitsN["n"] >= 1 and hitsN["hdr"] == "true" and (rN.get('claude') or {}).get('model') == 'claude-sonnet-5-5', (hitsN, rN.get('claude')))
    ok('⑧-M 엇갈린 문항(1000 vs 999): Gemini 재판독이 Gemini 편이면 Claude 4번째 판독 → 3:1로 맞음', a3n.get('voted') and a3n['ok'] and a3n.get('alt') == '999' and a3n.get('fourth') == '1000' and hitsN["n"] >= 2, {k: a3n.get(k) for k in ('student_answer', 'alt', 'third', 'fourth', 'ok')})
    ok('⑧-M 콘솔 에러 0', not eN, eN[:3])
    cN.close()

    browser.close()

fails = [r for r in results if not r[1]]
print('\n%d/%d PASS' % (len(results) - len(fails), len(results)))
raise SystemExit(1 if fails else 0)
