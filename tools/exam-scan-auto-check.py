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
PORT = 8841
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
    connect(pA)
    pA.click('#scanAutoSave')
    pA.wait_for_timeout(250)
    add_file(pA, 'cf-001.jpg', JPG1_B64)
    pA.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pA, 'cf-002.jpg', JPG2_B64, delta=60)
    pA.wait_for_function("() => window.__GNS_EXAM__.entry(1).confirmed === true", timeout=60000)
    ok('⑦-A 첫 시험지 자동 확정', entry(pA, 1)['confirmed'] is True and entry(pA, 1)['score'] == 92)
    keysA = photo_keys(pA)
    ok('⑦-A 확정 사진 1·2쪽이 보관되어 있음', len([k for k in keysA if '#done' not in k]) == 2, keysA)
    add_file(pA, 'cf-003.jpg', JPG1_B64, delta=120)
    pA.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!e.photo && e.confirmed === false; }", timeout=25000)
    pA.wait_for_timeout(400)
    eA1 = entry(pA, 1)
    keysA2 = photo_keys(pA)
    ok('⑦-A 확정된 1번 자리를 비우고 새 스캔을 받음',
       eA1['photo'] is True and eA1['confirmed'] is False and eA1['result'] is None,
       {k: eA1[k] for k in ('photo', 'confirmed', 'result')})
    ok('⑦-A 지난 시험지 사진은 #done 으로 보관(잃지 않음)',
       len([k for k in keysA2 if '#done' in k]) >= 1, keysA2)
    add_file(pA, 'cf-004.jpg', JPG2_B64, delta=180)
    pA.wait_for_function("() => window.__GNS_EXAM__.entry(1).confirmed === true", timeout=60000)
    stA = scan_state(pA)
    ok('⑦-A 두 번째 시험지도 그대로 자동 채점·확정',
       stA['grades'] == 2 and stA['autoSaved'] == 2, stA['lastAutoSave'])
    ok('⑦-A 확정 자리 자동 비우기 화면 콘솔 에러 0', not eA, eA[:3])
    cA.close()

    # ── ⑦-B 처리 안 된 스캔이 있는 자리는 덮지 않고 빈 자리로 ──
    cB, pB, eB = open_page(API_SETTINGS)
    mock_grade(pB, GRADE_OK)
    connect(pB)
    add_file(pB, 'rt-001.jpg', JPG1_B64)
    pB.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pB, 'rt-002.jpg', JPG2_B64, delta=60)
    pB.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=60000)
    pB.wait_for_timeout(300)
    ok('⑦-B 1번 자리에 확인 대기 시험지(미확정)',
       entry(pB, 1)['photo'] is True and entry(pB, 1)['confirmed'] is False, entry(pB, 1))
    before1 = pB.evaluate("() => String(document.getElementById('photoImg1').src).length")
    pB.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }",
                {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "개념", "confidence": 0.95})
    pB.evaluate("(b) => window.__FAKE.add('rt-003.pdf', b, 'application/pdf', Date.now() + 100)", PDF2_B64)
    pB.wait_for_function("() => !!window.__GNS_EXAM__.entry(2).result", timeout=60000)
    pB.wait_for_timeout(400)
    stB = scan_state(pB)
    after1 = pB.evaluate("() => String(document.getElementById('photoImg1').src).length")
    ok('⑦-B 1번 자리 시험지는 그대로 보존(덮어쓰지 않음)',
       before1 == after1 and entry(pB, 1)['confirmed'] is False)
    ok('⑦-B 빈 2번 자리로 우회해 바로 채점',
       entry(pB, 2)['photo'] is True and entry(pB, 2)['photo2'] is True and entry(pB, 2)['score'] == 92
       and stB['grades'] == 2,
       {'entry2': {k: entry(pB, 2)[k] for k in ('photo', 'photo2', 'score')}, 'grades': stB['grades']})
    ok('⑦-B 우회한 자리를 화면 배지·탭이 가리킴',
       stB['target'] == 2 and '2번 자리' in stB['who'], (stB['target'], stB['who']))
    pB.wait_for_timeout(600)
    shot(pB, 'exam-scan-reroute-pc.png')
    ok('⑦-B 우회 화면 콘솔 에러 0', not eB, eB[:3])
    cB.close()

    # ── ⑦-C 자리가 모두 미확정으로 차 있으면 덮지 않고 고정 알림 ──
    cC, pC, eC = open_page(API_SETTINGS)
    connect(pC)
    pC.evaluate("""async (a) => {
      const g = window.__GNS_EXAM__;
      for (const k of [1, 2, 3]) {
        await g.setPhoto(k, 'data:image/jpeg;base64,' + a, 'file', 1);
        await g.setPhoto(k, 'data:image/jpeg;base64,' + a, 'file', 2);
      }
    }""", JPG1_B64)
    pC.wait_for_timeout(300)
    add_file(pC, 'all-001.jpg', JPG1_B64, delta=700)
    pC.wait_for_function("() => window.__GNS_EXAM__.scan.state().alert.shown", timeout=25000)
    pC.wait_for_timeout(300)
    stC = scan_state(pC)
    ok('⑦-C 자리가 모두 차 있으면 채점하지 않고 고정 알림',
       stC['grades'] == 0 and '자리가 다 찼어요' in stC['alert']['text'], stC['alert'])
    ok('⑦-C 덮어쓰지 않음 안내를 화면에 계속 남김', pC.is_visible('#scanAlertBanner'))
    shot(pC, 'exam-scan-allbusy-pc.png')
    ok('⑦-C 만석 화면 콘솔 에러 0', not eC, eC[:3])
    cC.close()

    # ── ⑦-D 1쪽만 스캔 — [1쪽만으로 지금 채점] ──
    cD, pD, eD = open_page(API_SETTINGS)
    mock_grade(pD, GRADE_OK)
    connect(pD)
    add_file(pD, 'one-001.jpg', JPG1_B64)
    pD.wait_for_function("() => window.__GNS_EXAM__.scan.state().banner.open", timeout=20000)
    stD0 = scan_state(pD)
    ok('⑦-D 2쪽 대기 배너에 [1쪽만으로 지금 채점]',
       stD0['banner']['buttons'][:2] == ['1쪽만으로 지금 채점', '2쪽 기다리기'], stD0['banner'])
    ok('⑦-D 아직 채점 전', stD0['grades'] == 0, stD0['grades'])
    pD.locator('#sbBtns button', has_text='1쪽만으로 지금 채점').click()
    pD.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=45000)
    pD.wait_for_timeout(400)
    stD = scan_state(pD)
    eD1 = entry(pD, 1)
    ok('⑦-D 버튼 한 번으로 즉시 채점',
       eD1['score'] == 92 and stD['partialGrades'] == 1 and stD['waitK'] == 0,
       {'score': eD1['score'], 'partial': stD['partialGrades']})
    ok('⑦-D 1쪽 부분 채점임을 결과에 표시',
       bool((eD1.get('result') or {}).get('official', {}).get('partial')))
    ok('⑦-D 1쪽 채점 화면 콘솔 에러 0', not eD, eD[:3])
    cD.close()

    # ── ⑦-E ☑ 자동 채점 기본 ON ──
    cE, pE, eE = open_page(DEMO_SETTINGS)
    pE.evaluate("() => localStorage.removeItem('gns-scan-auto')")
    connect(pE)
    stE = scan_state(pE)
    ok('⑦-E 자동 채점을 끈 적이 없으면 연결 시 기본 ON',
       stE['auto'] is True and pE.is_checked('#scanAuto') and
       pE.evaluate("() => localStorage.getItem('gns-scan-auto')") == '1', stE['auto'])
    pE.evaluate("() => window.__GNS_EXAM__.scan.setAuto(false)")
    pE.click('#scanStop')
    pE.wait_for_timeout(300)
    pE.click('#scanBtn')
    pE.wait_for_function("() => window.__GNS_EXAM__.scan.state().watching", timeout=15000)
    pE.wait_for_timeout(400)
    ok('⑦-E 명시적으로 끈 자동 채점은 재연결해도 OFF 유지',
       scan_state(pE)['auto'] is False and (not pE.is_checked('#scanAuto')))
    ok('⑦-E 자동 채점 토글 화면 콘솔 에러 0', not eE, eE[:3])
    cE.close()

    # ── ⑦-F 출근하면 클릭 없이 자동 시작 ──
    cF, pF, eF = open_page(DEMO_SETTINGS)
    rF = pF.evaluate("""async () => {
      const h = window.__FAKE.savedHandle('granted');
      const r = await window.__GNS_EXAM__.scan.boot(h);
      return [r, window.__GNS_EXAM__.scan.state()];
    }""")
    stF = rF[1]
    ok('⑦-F 권한이 남아 있으면 클릭 없이 감시+자동 채점 시작',
       rF[0]['state'] == 'auto' and stF['watching'] is True and stF['auto'] is True and stF['boot']['started'] is True,
       (rF[0], {k: stF[k] for k in ('watching', 'auto')}))
    ok('⑦-F 자동 시작이면 ▶ 버튼이 보이지 않음', stF['boot']['btnShown'] is False, stF['boot'])
    add_file(pF, 'boot-001.jpg', JPG1_B64, delta=900)
    pF.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=25000)
    ok('⑦-F 자동 시작한 감시가 새 스캔을 받아냄', entry(pF, 1)['photo'] is True)
    shot(pF, 'exam-scan-boot-auto-pc.png')
    ok('⑦-F 자동 시작 화면 콘솔 에러 0', not eF, eF[:3])
    cF.close()

    cG, pG, eG = open_page(DEMO_SETTINGS)
    rG = pG.evaluate("""async () => {
      window.__FAKE.permReqs = 0;
      const h = window.__FAKE.savedHandle('prompt');
      const r = await window.__GNS_EXAM__.scan.boot(h);
      return [r, window.__GNS_EXAM__.scan.state()];
    }""")
    stG = rG[1]
    ok('⑦-F 권한이 prompt면 큰 초록 [▶ 스캔 폴더 바로 시작] 버튼',
       rG[0]['state'] == 'prompt' and stG['boot']['btnShown'] is True
       and '바로 시작' in stG['boot']['text'] and pG.is_visible('#scanBootBtn'), (rG[0], stG['boot']))
    ok('⑦-F prompt 상태에서는 아직 감시 전', stG['watching'] is False)
    btnbox = pG.evaluate("""() => {
      const b = document.getElementById('scanBootBtn'); const r = b.getBoundingClientRect();
      const cs = getComputedStyle(b);
      return { w: Math.round(r.width), h: Math.round(r.height), bg: cs.backgroundImage || cs.backgroundColor };
    }""")
    ok('⑦-F 버튼이 눈에 띄게 큼(높이 30px 이상·초록)', btnbox['h'] >= 30 and btnbox['w'] > 90
       and 'rgba(0, 0, 0, 0)' not in btnbox['bg'], btnbox)
    shot(pG, 'exam-scan-boot-button-pc.png')
    pG.locator('#gaugeNote').click()
    pG.wait_for_function("() => window.__GNS_EXAM__.scan.state().watching", timeout=20000)
    pG.wait_for_timeout(400)
    stG2 = scan_state(pG)
    ok('⑦-F 화면을 한 번만 눌러도 권한 요청→감시 시작 (작은 버튼 찾을 필요 없음)',
       stG2['watching'] is True and stG2['auto'] is True and stG2['boot']['btnShown'] is False,
       {k: stG2[k] for k in ('watching', 'auto')})
    ok('⑦-F 권한 요청은 1회만', pG.evaluate("() => window.__FAKE.permReqs") == 1,
       pG.evaluate("() => window.__FAKE.permReqs"))
    ok('⑦-F 1클릭 연결 화면 콘솔 에러 0', not eG, eG[:3])
    cG.close()

    # ── ⑦-G AI 채점 실패 — 원인 표시 + 감시 유지 ──
    cH, pH, eH = open_page(API_SETTINGS)
    def fail_handler(route):
        try:
            route.fulfill(status=500, content_type='application/json', body='{"error":{"message":"Internal error"}}')
        except Exception:
            pass

    pH.route("https://generativelanguage.googleapis.com/**", fail_handler)
    connect(pH)
    add_file(pH, 'err-001.jpg', JPG1_B64)
    pH.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pH, 'err-002.jpg', JPG2_B64, delta=60)
    pH.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).lastError || !!window.__GNS_EXAM__.entry(1).result", timeout=45000)
    pH.wait_for_timeout(300)
    stH = scan_state(pH)
    eH1 = entry(pH, 1)
    ok('⑦-G AI 실패를 조용히 삼키지 않고 원인을 고정 알림에 띄움',
       stH['alert']['shown'] and '자동 채점 실패' in stH['alert']['text'], stH['alert'])
    ok('⑦-G 채점 실패해도 스캔 감시는 계속', stH['watching'] is True, stH['watching'])
    ok('⑦-G 실패는 실패로 기록(점수·결과 없음)',
       eH1['result'] is None and eH1['lastError'] != '', eH1['lastError'])
    shot(pH, 'exam-scan-error-pc.png')
    ok('⑦-G 실패 화면 콘솔 에러 0', not eH, eH[:3])
    cH.close()

    # ── ⑦-H 폴더 읽기 실패·파일 잠금 ──
    cI, pI, eI = open_page(DEMO_SETTINGS)
    connect(pI)
    pI.evaluate("() => { window.__FAKE.failEntries = true; }")
    for _ in range(3):
        pI.evaluate("() => window.__GNS_EXAM__.scan.poll()")
    stI = scan_state(pI)
    ok('⑦-H 폴더 읽기 3회 실패에도 감시 유지', stI['watching'] is True and stI['fails'] >= 3,
       (stI['watching'], stI['fails']))
    ok('⑦-H 실패 원인을 고정 알림으로 안내',
       stI['alert']['shown'] and '스캔 폴더를 읽지 못했어요' in stI['alert']['text'], stI['alert'])
    for _ in range(6):
        pI.evaluate("() => window.__GNS_EXAM__.scan.poll()")
    stI2 = scan_state(pI)
    ok('⑦-H 연속 8회면 멈추고 다시 연결을 안내',
       stI2['watching'] is False and '연속' in stI2['alert']['text'],
       (stI2['watching'], stI2['alert']['text'][:70]))
    pI.evaluate("() => { window.__FAKE.failEntries = false; }")
    ok('⑦-H 폴더 오류 화면 콘솔 에러 0', not eI, eI[:3])
    cI.close()

    cJ, pJ, eJ = open_page(DEMO_SETTINGS)
    connect(pJ)
    pJ.evaluate("""(b) => { window.__FAKE.add('lock-900.jpg', b, 'image/jpeg', Date.now() + 5000); window.__FAKE.lockName = 'lock-900.jpg'; }""",
                JPG1_B64)
    seen0 = scan_state(pJ)['seen']
    for _ in range(3):
        pJ.evaluate("() => window.__GNS_EXAM__.scan.poll()")
    stJ = scan_state(pJ)
    ok('⑦-H 복합기가 쓰는 중(파일 잠금)은 폴더 오류로 세지 않음',
       stJ['watching'] is True and stJ['fails'] == 0 and stJ['locked'] >= 2, (stJ['fails'], stJ['locked']))
    ok('⑦-H 잠긴 파일은 처리하지 않고 다시 보려고 남겨 둠', stJ['seen'] == seen0, (seen0, stJ['seen']))
    pJ.evaluate("() => { window.__FAKE.lockName = ''; }")
    pJ.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    ok('⑦-H 잠금이 풀리면 그대로 스캔을 받아 넣음', entry(pJ, 1)['photo'] is True)
    ok('⑦-H 잠금 화면 콘솔 에러 0', not eJ, eJ[:3])
    cJ.close()

    # ── ⑦-I 오래된 반쪽(1쪽만) 스캔 ──
    cK, pK, eK = open_page(API_SETTINGS)
    mock_grade(pK, GRADE_OK)
    connect(pK)
    pK.evaluate("""async (a) => { await window.__GNS_EXAM__.setPhoto(1, 'data:image/jpeg;base64,' + a, 'file', 1); }""", JPG1_B64)
    rewound = pK.evaluate("() => window.__GNS_EXAM__.scan.rewind(1, 9 * 60 * 1000)")
    add_file(pK, 'stale-001.jpg', JPG2_B64, delta=1100)
    pK.wait_for_function("(r) => window.__GNS_EXAM__.entry(1).shotAt > r", arg=rewound, timeout=25000)
    pK.wait_for_timeout(400)
    ok('⑦-I 오래된 1쪽은 새 스캔으로 교체(2쪽으로 붙이지 않음)',
       entry(pK, 1)['photo'] is True and entry(pK, 1)['photo2'] is False, entry(pK, 1))
    ok('⑦-I 반쪽 시험지도 사진을 #done 으로 보관',
       len([k for k in photo_keys(pK) if '#done' in k]) >= 1, photo_keys(pK))
    ok('⑦-I 오래된 반쪽 화면 콘솔 에러 0', not eK, eK[:3])
    cK.close()

    # ── ⑦-J 2번 자리 타이머가 없어도 스캔은 자동 저장 ──
    cL, pL, eL = open_page(API_SETTINGS)
    mock_grade(pL, GRADE_CALC)
    connect(pL)
    pL.evaluate("() => window.__GNS_EXAM__.station(2)")
    pL.wait_for_timeout(300)
    pL.click('#scanAutoSave')
    pL.evaluate("() => window.__GNS_EXAM__.scan.setTarget(2)")
    pL.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }",
                {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "계산력", "confidence": 0.95})
    need2 = scan_state(pL)['need']
    add_file(pL, 'calc-001.jpg', JPG1_B64)
    pL.wait_for_function("() => !!window.__GNS_EXAM__.entry(2).photo", timeout=20000)
    if need2 == 2:
        add_file(pL, 'calc-002.jpg', JPG2_B64, delta=60)
    pL.wait_for_function("() => window.__GNS_EXAM__.entry(2).confirmed === true", timeout=60000)
    pL.wait_for_timeout(400)
    stL = scan_state(pL)
    ok('⑦-J 2번 자리 타이머 없이도 스캔 채점·자동 저장 완료',
       entry(pL, 2)['confirmed'] is True and stL['autoSaved'] == 1
       and (stL['lastAutoSave'] or {}).get('ok') is True, stL['lastAutoSave'])
    ok('⑦-J 같은 단원·단계라 자동 전환 없이 저장(억울한 보류 없음)',
       stL['autoUnitSwitched'] == 0 and stL['autoSaved'] == 1, stL['autoUnitSwitched'])
    ok('⑦-J 2번 자리 화면 콘솔 에러 0', not eL, eL[:3])
    cL.close()

    # ── ⑦-K gns-grade 가 502(Bad Gateway) — 서버가 죽어도 이 기기 키로 바로 채점 ──
    SRV_SETTINGS = {"apiKey": "TEST-KEY", "model": "gemini-3.5-flash", "sync": False, "server": True, "dual": False, "v2": True}
    fn_hits = []

    def bad_gateway(route):
        fn_hits.append(1)
        try:
            route.fulfill(status=502, content_type='application/json', body='{"error":"Bad Gateway"}')
        except Exception:
            pass

    def cloud_cfg(pg):
        pg.evaluate("() => localStorage.setItem('gns-cloud-v1', JSON.stringify({v: 1, url: 'https://proj-test.supabase.co', key: 'test-anon-key'}))")

    cM, pM, eM = open_page(SRV_SETTINGS)
    mock_grade(pM, GRADE_OK)
    pM.route("**/functions/v1/gns-grade", bad_gateway)
    cloud_cfg(pM)
    ok('⑦-K 서버 채점이 켜져 있음(serverReady)',
       pM.evaluate("() => !!(JSON.parse(localStorage.getItem('gns-exam-settings-v1') || '{}').server) && !!JSON.parse(localStorage.getItem('gns-cloud-v1') || '{}').url"))
    connect(pM)
    add_file(pM, 'srv502-001.jpg', JPG1_B64)
    pM.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pM, 'srv502-002.jpg', JPG2_B64, delta=60)
    pM.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result || !!window.__GNS_EXAM__.entry(1).lastError", timeout=60000)
    pM.wait_for_timeout(400)
    eM1 = entry(pM, 1)
    stM = scan_state(pM)
    ok('⑦-K gns-grade 가 실제로 502를 돌려줬다(가짜 성공 아님)', len(fn_hits) >= 1, fn_hits)
    ok('⑦-K 502에도 실패하지 않고 이 기기 키(directGrade)로 채점 완료',
       eM1['score'] == 92 and (eM1['result'] or {}).get('via') == 'device' and not eM1['lastError'],
       {'score': eM1['score'], 'via': (eM1['result'] or {}).get('via'), 'lastError': eM1['lastError']})
    ok('⑦-K 502로 자동 채점이 멈추지 않고 감시 유지', stM['watching'] is True and stM['grades'] == 1,
       {'watching': stM['watching'], 'grades': stM['grades']})
    shot(pM, 'exam-scan-502-fallback-pc.png')
    ok('⑦-K 502 자동 전환 화면 콘솔 에러 0', not eM, eM[:3])
    cM.close()

    # ── ⑦-L 키가 없을 때 502 — 원인과 해결책(키 넣기)을 알려 준다 ──
    cN, pN, eN = open_page(dict(SRV_SETTINGS, apiKey=""))
    pN.route("**/functions/v1/gns-grade", bad_gateway)
    cloud_cfg(pN)
    pN.evaluate("""async (a) => { await window.__GNS_EXAM__.setPhoto(1, 'data:image/jpeg;base64,' + a, 'file', 1); }""", JPG1_B64)
    pN.evaluate("() => window.__GNS_EXAM__.runAI(1)")
    pN.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).lastError", timeout=30000)
    pN.wait_for_timeout(300)
    stN = scan_state(pN)
    alertN = stN['alert']['text']
    ok('⑦-L 키가 없어 502가 나면 ‘서버 채점 일시 오류’라고 원인을 밝힘',
       stN['alert']['shown'] and '502' in alertN and '일시 오류' in alertN, alertN)
    ok('⑦-L Gemini API 키를 넣으면 바로 채점된다고 안내', 'Gemini API 키' in alertN and '바로 채점' in alertN, alertN)
    ok('⑦-L 502 안내 화면 콘솔 에러 0', not eN, eN[:3])
    cN.close()

    browser.close()

bad = [r for r in results if not r[1]]
print('\n==== %d/%d PASS ====' % (len(results) - len(bad), len(results)))
for n, _, d in bad:
    print('FAILED:', n, d)
raise SystemExit(1 if bad else 0)
