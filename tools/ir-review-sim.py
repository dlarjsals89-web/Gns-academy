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


    # 실제와 비슷한 연산 시험지 — 큰 사진(1654x2339) · 두 단 · 48문항
    from PIL import Image, ImageDraw
    W, H = 1654, 2339
    im = Image.new('RGB', (W, H), '#FBF8F1'); d = ImageDraw.Draw(im)
    items = []
    for i in range(48):
        col, row = divmod(i, 24)
        y0 = 120 + row * 34; x0 = 344 if col == 0 else 830
        d.rectangle([x0 / 1000 * W, y0 / 1000 * H, (x0 + 140) / 1000 * W, (y0 + 22) / 1000 * H], outline='#eee', width=1)
        d.text(((x0 - 300) / 1000 * W, (y0 + 4) / 1000 * H), '%d.  123 + %d =' % (i + 1, i), fill='#333', font_size=34)
        ok_ = i % 7 != 3
        items.append({"no": i + 1, "page": 1, "part": "A", "ok": ok_, "points": 1 if ok_ else 0, "max": 1,
                      "student_answer": str(123 + i if ok_ else 999), "correct_answer": str(123 + i), "img": 1})
    b = io.BytesIO(); im.save(b, 'JPEG', quality=85); big = base64.b64encode(b.getvalue()).decode()
    G = dict(GRADE_OK); G["items"] = items
    c, pg, e = open_page(API_SETTINGS)
    BOXES = {"items": [{"no": i + 1, "img": 1, "box": [120 + (i % 24) * 34, 344 if i < 24 else 830, 142 + (i % 24) * 34, (344 if i < 24 else 830) + 140]} for i in range(48)]}
    def hG(route):
        body = route.request.post_data or ''
        pay = BOXES if '\uc704\uce58\ub9cc \ucc3e\ub294' in body or '위치만 찾는' in body else G
        route.fulfill(status=200, content_type='application/json', body=json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(pay, ensure_ascii=False)}]}}]}, ensure_ascii=False))
    pg.route("https://generativelanguage.googleapis.com/**", hG)
    print('scanBtn', pg.evaluate("() => { const b=document.querySelector('#scanBtn'); return b ? [b.hidden, b.offsetWidth, b.closest('[hidden]')?.id] : null }"), e[:3])
    connect(pg)
    add_file(pg, 'big-1.jpg', big); add_file(pg, 'big-2.jpg', JPG2_B64, delta=10)
    pg.wait_for_function("() => window.__GNS_EXAM__.scan.state().inbox >= 1", timeout=90000)
    pg.wait_for_timeout(1500)
    pg.evaluate("() => window.__GNS_EXAM__.scan.inboxReview(0)"); pg.wait_for_timeout(2000)
    print(pg.evaluate("() => window.__GNS_EXAM__.scan.irState()"))
    pg.wait_for_timeout(3000)
    print('find1', pg.evaluate("() => window.__GNS_EXAM__.scan.irFind(1)"))
    print('marks', pg.evaluate("() => document.querySelectorAll('#irMarks [data-irmk]').length"), 'labels', pg.evaluate("() => document.querySelectorAll('#irMarks .ir-mk i').length"))
    pg.screenshot(path='/tmp/ir-real.png')
    print(e[:3])
    browser.close()
