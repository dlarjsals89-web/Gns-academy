#!/usr/bin/env python3
"""🖨️ exam-zone.html — PDF 바로 올리기 · 복합기 스캔 폴더 자동 감시 검증

① PDF 업로드: 2쪽짜리 PDF 를 #fileInput1 로 올리면 pdf.js 가 페이지를 JPEG 로 바꿔
   1쪽·2쪽 슬롯에 넣는지 (긴 변 2200px, data:image/jpeg) 확인
② 스캔 폴더 자동 감시: showDirectoryPicker 를 가짜 폴더로 바꿔
   - 연결 시점 파일은 건너뛰고, 새 이미지 1장 → 1쪽 + "2쪽 기다리는 중"
   - 다음 이미지 → 2쪽 + 자동 채점(runAI) 1회
   - 이미 1·2쪽이 차 있으면 새 스캔은 덮어쓰지 않고 안내만
   - 새 2쪽짜리 PDF → 1·2쪽 + 자동 채점
   - 같은 파일이 다시 보여도 중복 처리하지 않음
④ 자동 저장(원스톱) · 안전 가드 · 스캔 자리 확인
   - 원장 모드에서 ☑ 자동 저장 → 자동 채점도 함께 ON, 배지에 수신 자리·학생 이름
   - 모킹한 정상 Gemini 응답 → PIN 재입력 없이 자동 확정(진도·코인 기록)
   - 샘플 채점·다른 단원 시험지 → 자동 확정 차단 + "보류" 안내
   - 자동 채점·자동 저장 OFF → 큰 확인 배너(이 자리에 넣기/자리 바꾸기/취소)
   - AI 채점 중에는 채점 버튼이 잠김(⏳ 채점 중...)
   - 3쪽 이상 PDF → "앞 1·2쪽만 들어갔어요" 경고
   - 시험장이 닫혀 있던 동안 들어온 스캔 → 배너로 선택(최신 파일 가져오기/모두 건너뛰기)
⑤ 🧭 단원 자동 인식 — 시험지 위쪽 단원 코드로 단원·단계 자동 전환 · 매칭 실패 시 유지
⑥ 👤 시험지 이름 → 학생 자동 전환 — 명단에서 정확히 1명일 때만(사진·자동 저장 상태 보존),
   동명이인·미등록은 전환 없이 자동 저장 보류 + 고정 경고 배너
③ PC(1440×900) / 모바일(390×844) 스크린샷 + 모바일에서 안내 문구

실행: LD_LIBRARY_PATH=/workspace/.libs GNS_SHOT_DIR=/workspace/downloads python3 tools/exam-scan-check.py
"""
import base64
import functools
import http.server
import io
import json
import os
import socketserver
import threading
import time

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8834
OUT = os.environ.get('GNS_SHOT_DIR', '/tmp/gns-shots')
os.makedirs(OUT, exist_ok=True)

FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf'
FONT_B = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.otf'
if not os.path.exists(FONT_B):
    FONT_B = FONT


def make_page(n, title):
    img = Image.new('RGB', (1240, 1754), '#FFFDF8')      # A4 150dpi 느낌
    d = ImageDraw.Draw(img)
    f_big = ImageFont.truetype(FONT_B, 30)
    f_mid = ImageFont.truetype(FONT, 24)
    f_sm = ImageFont.truetype(FONT, 21)
    d.text((70, 60), 'GNS 영어수학 · 초4 네 자리 수', font=f_big, fill='#6B4A2B')
    d.text((70, 104), title, font=f_mid, fill='#8A6A4A')
    d.line((70, 150, 1170, 150), fill='#B99A72', width=3)
    d.text((70, 180), '이름: %s        날짜: 2026. 12. 07' % ('스캔테스트' if n == 1 else ''), font=f_sm, fill='#1F3F7A')
    y = 240
    for i in range(1, 11):
        a = 1000 * i + 234
        b = 321 * i
        d.text((80, y), '%2d.  %d + %d = ' % (i, a, b), font=f_mid, fill='#3F2C1B')
        d.text((560, y), '%d' % (a + b), font=f_mid, fill='#1F3F7A')
        d.text((80, y + 40), '   풀이: 자리값끼리 더합니다.' if i % 3 == 1 else '', font=f_sm, fill='#6B5A44')
        y += 132
    d.text((78, 1680), '2쪽' if n == 2 else '1쪽', font=f_sm, fill='#B9A992')
    return img


def build_fixtures():
    p1, p2 = make_page(1, '1단계 개념·서술형 (1쪽)'), make_page(2, '1단계 개념·서술형 (2쪽)')
    p3 = make_page(3, '1단계 개념·서술형 (3쪽)')
    buf = io.BytesIO()
    p1.save(buf, 'PDF', resolution=150.0, save_all=True, append_images=[p2])
    pdf2 = buf.getvalue()
    buf1 = io.BytesIO()
    p1.save(buf1, 'PDF', resolution=150.0)
    pdf1 = buf1.getvalue()
    buf3 = io.BytesIO()
    p1.save(buf3, 'PDF', resolution=150.0, save_all=True, append_images=[p2, p3])
    pdf3 = buf3.getvalue()
    j1, j2 = io.BytesIO(), io.BytesIO()
    p1.save(j1, 'JPEG', quality=88)
    p2.save(j2, 'JPEG', quality=88)
    return pdf2, pdf1, j1.getvalue(), j2.getvalue(), pdf3


PDF2, PDF1, JPG1, JPG2, PDF3 = build_fixtures()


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


STUDENTS_MULTI = {"app": "GNS", "version": 4, "students": [
    {"id": "stu-scan-1", "name": "스캔테스트", "grade": "e4", "memo": "", "createdAt": 1,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False},
    {"id": "stu-kim", "name": "김민수", "grade": "m1", "memo": "", "createdAt": 2,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False},
    {"id": "stu-lee", "name": "이서연", "grade": "m1", "memo": "", "createdAt": 3,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False},
    {"id": "stu-park-a", "name": "박지훈", "grade": "m2", "memo": "", "createdAt": 4,
     "statuses": {}, "conquest": {}, "exams": [], "pin": None, "demo": False},
    {"id": "stu-park-b", "name": "박지훈", "grade": "m3", "memo": "", "createdAt": 5,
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
    dir(name, perm) {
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
    /* 페이지를 새로 열었을 때 IndexedDB 에 남아 있던 폴더 핸들의 흐름(권한 granted/prompt/denied) */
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


PDF2_B64 = base64.b64encode(PDF2).decode()
PDF1_B64 = base64.b64encode(PDF1).decode()
JPG1_B64 = base64.b64encode(JPG1).decode()
JPG2_B64 = base64.b64encode(JPG2).decode()

SETTINGS = {"apiKey": "", "model": "", "sync": False, "server": False, "dual": False, "v2": True}

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])

    # ══════════════ ① PC — PDF 업로드 ══════════════
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    seed(page, SETTINGS)
    page.add_init_script(FAKE_DIR)
    page.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    page.wait_for_timeout(700)

    accepts = page.evaluate("""() => ['fileInput1','fileInput1b','fileInput1pair','camGallery','fileInput2','fileInput3pair']
      .map(id => [id, (document.getElementById(id) || {}).accept || ''])""")
    ok('① 파일 선택에 PDF 허용(6칸)', all('pdf' in a for _, a in accepts), accepts)

    ok('① 스캔 폴더 버튼이 상단 바에 있음', page.is_visible('#scanBtn') and '스캔 폴더' in page.inner_text('#scanBtn'))
    ok('① 카드에 PDF·끌어다 놓기 안내', page.query_selector_all('.pdf-hint').__len__() == 3)

    # PDF 2쪽 업로드
    page.set_input_files('#fileInput1', files=[{"name": "scan-2p.pdf", "mimeType": "application/pdf", "buffer": PDF2}])
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.photo && e.photo2); }", timeout=40000)
    page.wait_for_timeout(500)
    dims = page.evaluate("""() => {
      const a = document.querySelector('#photoImg1'), b = document.querySelector('#photoImg1b');
      return { a: [a.naturalWidth, a.naturalHeight], b: [b.naturalWidth, b.naturalHeight],
               sa: String(a.src).slice(0, 24), sb: String(b.src).slice(0, 24),
               p2: !document.getElementById('p2body1').hidden };
    }""")
    ok('① 2쪽 PDF → 1쪽·2쪽 모두 채움', dims['p2'] and dims['a'][0] > 0 and dims['b'][0] > 0, dims)
    ok('① 페이지가 JPEG 로 변환됨', dims['sa'].startswith('data:image/jpeg') and dims['sb'].startswith('data:image/jpeg'), [dims['sa'], dims['sb']])
    long1 = max(dims['a'])
    ok('① 렌더 해상도 긴 변 2150~2250px(300dpi 스캔)', 2150 <= long1 <= 2250, dims['a'])
    stored = page.evaluate("""async () => {
      const db = await new Promise(res => { const q = indexedDB.open('gns-exam-photos'); q.onsuccess = () => res(q.result); q.onerror = () => res(null); });
      if (!db) return null;
      const rec = await new Promise(res => { try { const tx = db.transaction('photos','readonly'); const rq = tx.objectStore('photos').getAll(); rq.onsuccess = () => res(rq.result || []); rq.onerror = () => res([]); } catch (e) { res([]); } });
      const one = rec.find(x => x && x.data && x.slot === 1);
      if (!one) return null;
      const d = await new Promise(res => { const i = new Image(); i.onload = () => res([i.naturalWidth, i.naturalHeight]); i.onerror = () => res([0,0]); i.src = one.data; });
      return { n: rec.length, dims: d, src: String(one.data).slice(0, 22) };
    }""")
    ok('① 보관 사진도 2200px 그대로 (1600px 재축소 없음)',
       stored and max(stored['dims']) >= 2100 and stored['src'].startswith('data:image/jpeg'), stored)

    # 1쪽짜리 PDF 는 1쪽 슬롯에만
    page.click('[data-clear="1"]')
    page.click('[data-clear2="1"]') if page.query_selector('[data-clear2="1"]') and page.is_visible('[data-clear2="1"]') else None
    page.wait_for_timeout(300)
    page.set_input_files('#fileInput3', files=[{"name": "scan-1p.pdf", "mimeType": "application/pdf", "buffer": PDF1}])
    page.wait_for_function("() => !!window.__GNS_EXAM__.entry(3).photo", timeout=40000)
    page.wait_for_timeout(400)
    e3 = entry(page, 3)
    ok('① 1쪽 PDF → 3번 부스 1쪽만', e3['photo'] and not e3['photo2'], e3)

    # 끌어다 놓기 (Drop)
    page.evaluate("""async () => {
      const dt = new DataTransfer();
      dt.items.add(new File([Uint8Array.from(atob(%s), c => c.charCodeAt(0))], 'drop-2p.pdf', { type: 'application/pdf' }));
      const host = document.getElementById('panel2');
      host.dispatchEvent(new DragEvent('dragenter', { bubbles: true, dataTransfer: dt }));
      const hot = host.classList.contains('drop-hot');
      host.dispatchEvent(new DragEvent('drop', { bubbles: true, dataTransfer: dt }));
      return hot;
    }""" % json.dumps(PDF2_B64))
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(2); return !!(e.photo && e.photo2); }", timeout=40000)
    e2 = entry(page, 2)
    ok('① 끌어다 놓기로 2번 부스 1·2쪽', e2['photo'] and e2['photo2'], e2)

    # ══════════════ ② PC — 스캔 폴더 자동 감시 ══════════════
    page.evaluate("() => { window.__GNS_EXAM__.station(1); }")
    page.wait_for_timeout(300)
    if page.is_visible('[data-clear="1"]'):
        page.click('[data-clear="1"]')
    if page.query_selector('#clear2b1') and page.is_visible('#clear2b1'):
        page.click('#clear2b1')
    page.wait_for_timeout(300)

    # 연결 시점에 이미 있던 파일 — 건너뛰어야 한다
    old = page.evaluate("""(b64) => {
      window.__FAKE.add('old-sheet.pdf', b64, 'application/pdf', 1700000000000);
      return [...window.__FAKE.files.keys()];
    }""", PDF2_B64)
    page.click('#scanBtn')
    page.wait_for_function("() => window.__GNS_EXAM__.scan.state().watching", timeout=10000)
    page.wait_for_timeout(1500)
    st = scan_state(page)
    ok('② 폴더 연결·감시 시작', st['watching'] and st['folder'] == 'GNS_스캔', st)
    ok('② 상태 배지에 폴더명·수신 자리·학생 이름', '🖨️ 스캔 감시중: GNS_스캔' in st['folderShown'] and '1번 자리' in st['who'] and '스캔테스트' in st['who'], (st['folderShown'], st['who']))
    ok('② 연결 전 파일은 건너뜀(seen 1, 채점 0)', st['seen'] >= 1 and entry(page, 1)['photo'] is False and st['grades'] == 0, st)

    # 새 이미지 1장 → 1쪽만 + 2쪽 기다림
    page.evaluate("""(b64) => window.__FAKE.add('scan-001.jpg', b64, 'image/jpeg', Date.now())""", JPG1_B64)
    page.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=15000)
    page.wait_for_timeout(400)
    st = scan_state(page)
    e1 = entry(page, 1)
    toast = page.inner_text('#toast')
    ok('② 새 JPG 1장 → 1쪽 슬롯', e1['photo'] and not e1['photo2'], e1)
    ok('② 2쪽 기다리는 중 안내', '2쪽(뒷면)을 기다리는 중' in toast, toast)
    ok('② 2쪽 대기 배너에 ‘1쪽만으로 지금 채점’ 즉시 제공',
       st['banner']['open'] and st['banner']['buttons'][:2] == ['1쪽만으로 지금 채점', '2쪽 기다리기'], st['banner'])
    ok('② 아직 채점 안 함', st['grades'] == 0, st)
    shot(page, 'exam-scan-wait.png')

    # 다음 이미지 → 2쪽 + 자동 채점
    page.evaluate("""(b64) => window.__FAKE.add('scan-002.jpg', b64, 'image/jpeg', Date.now())""", JPG2_B64)
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.photo && e.photo2) && (!!e.result || !!e.lastError); }", timeout=45000)
    page.wait_for_timeout(500)
    st = scan_state(page)
    e1 = entry(page, 1)
    ok('② 두 번째 스캔 → 2쪽 + 자동 채점', e1['photo'] and e1['photo2'] and (e1['score'] is not None or e1['lastError']), e1)
    ok('② runAI 자동 호출 1회', st['grades'] == 1 and st['lastGradeAt'] > 0, st)

    # 이미 1·2쪽이 차 있음 + 다른 자리도 차 있음 → 새 스캔은 덮어쓰지 않고 ‘자리가 다 찼어요’ 고정 알림
    before = page.evaluate("() => String(document.getElementById('photoImg1').src).length")
    page.evaluate("""(b64) => window.__FAKE.add('scan-003.jpg', b64, 'image/jpeg', Date.now() + 1000)""", JPG1_B64)
    page.wait_for_timeout(4000)
    after = page.evaluate("() => String(document.getElementById('photoImg1').src).length")
    toast = page.inner_text('#toast')
    st = scan_state(page)
    ok('② 1·2쪽이 차 있으면 덮어쓰지 않고 안내', before == after and st['grades'] == 1, (before, after, toast[:80]))
    ok('② 자리가 다 찾을 때 고정 알림으로도 남음',
       st['alert']['shown'] and '자리가 다 찼어요' in st['alert']['text'], st['alert'])

    # 비우고 새 2쪽 PDF → 1·2쪽 + 자동 채점 2회
    if page.is_visible('[data-clear="1"]'):
        page.click('[data-clear="1"]')
    if page.query_selector('#clear2b1') and page.is_visible('#clear2b1'):
        page.click('#clear2b1')
    page.wait_for_timeout(400)
    page.evaluate("""(b64) => window.__FAKE.add('scan-004.pdf', b64, 'application/pdf', Date.now() + 2000)""", PDF2_B64)
    page.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.photo && e.photo2) && !!e.result; }", timeout=45000)
    page.wait_for_timeout(500)
    st = scan_state(page)
    ok('② 새 2쪽 PDF 스캔 → 1·2쪽 + 자동 채점', st['grades'] == 2, st)

    # 중복 방지 — 같은 파일이 다시 보여도 seen 에 걸려 처리 안 함
    seen_before = st['seen']
    page.evaluate("""() => { const f = window.__FAKE.files.get('scan-004.pdf'); window.__FAKE.files.set('scan-004.pdf', f); }""")
    page.wait_for_timeout(3000)
    st2 = scan_state(page)
    ok('② 같은 파일 재감지 없음', st2['seen'] == seen_before and st2['grades'] == 2, (seen_before, st2))

    # 대상 부스 고정
    page.select_option('#scanTarget', '2')
    page.wait_for_timeout(200)
    st3 = scan_state(page)
    ok('② 대상 부스를 2번으로 고정', st3['target'] == 2 and '2번 자리' in st3['who'], st3)
    page.select_option('#scanTarget', '0')

    # 중지
    page.click('#scanStop')
    page.wait_for_timeout(300)
    st4 = scan_state(page)
    ok('② 중지 버튼 → 감시 종료·배지 숨김', (not st4['watching']) and (not st4['badge']), st4)

    # 재연결(저장된 핸들) — 목 핸들은 IndexedDB 저장이 안 되므로 picker 재호출 경로 유지
    page.click('#scanBtn')
    page.wait_for_function("() => window.__GNS_EXAM__.scan.state().watching", timeout=10000)
    page.wait_for_timeout(600)
    picks = page.evaluate("() => window.__FAKE.picks")
    ok('② 다시 연결', scan_state(page)['watching'], picks)

    ok('② 폴더 변경 버튼이 배지에 보임', page.is_visible('#scanChange'))
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(600)
    shot(page, 'exam-scan-pc.png')
    # 시험지 카드만 따로 — 스캔으로 채워진 1쪽·2쪽 슬롯을 눈으로 확인 (상단 바·토스트는 잠시 가린다)
    page.wait_for_timeout(2800)
    page.evaluate("""() => {
      const t = document.getElementById('toast'); if (t) t.style.display = 'none';
      const bar = document.querySelector('.topbar'); if (bar) { bar.dataset.prevDisplay = bar.style.display || ''; bar.style.display = 'none'; }
    }""")
    page.wait_for_timeout(300)
    page.screenshot(path=os.path.join(OUT, 'exam-scan-slots.png'), full_page=True)
    page.evaluate("() => { const bar = document.querySelector('.topbar'); if (bar) bar.style.display = bar.dataset.prevDisplay || ''; }")
    print('SHOT', os.path.join(OUT, 'exam-scan-slots.png'))
    ok('① 콘솔 에러 0', not errs, errs[:3])
    ctx.close()

    # ══════════════ ④ 자동 저장(원스톱) · 안전 가드 · 스캔 자리 확인 ══════════════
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
    GRADE_MISMATCH = {
        "score": 100, "passed": True, "paper_mismatch": True,
        "paper_code": "e34-mul", "paper_title": "곱셈과 나눗셈", "paper_stage": "개념",
        "items": [], "summary": "⚠️ 다른 시험지입니다.",
    }
    API_SETTINGS = {"apiKey": "TEST-KEY", "model": "gemini-3.5-flash", "sync": True, "server": False, "dual": False, "v2": True}
    DEMO_SETTINGS = {"apiKey": "", "model": "", "sync": False, "server": False, "dual": False, "v2": True}
    DELAY_FETCH = """(() => {
      const of = window.fetch;
      window.fetch = async (...a) => {
        if (String(a[0] || '').indexOf('generativelanguage.googleapis.com') >= 0) await new Promise(r => setTimeout(r, 1800));
        return of.apply(window, a);
      };
    })();"""

    def mock_grade(pg, payload):
        body = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(payload, ensure_ascii=False)}]}}]},
                          ensure_ascii=False)

        def handler(route):
            try:
                route.fulfill(status=200, content_type="application/json", body=body)
            except Exception:
                pass

        pg.route("https://generativelanguage.googleapis.com/**", handler)
        return body

    def open_page(settings, admin=True, init=None, students=None):
        c = browser.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
        pg = c.new_page()
        perrs = []
        pg.on('pageerror', lambda e: perrs.append(str(e)))
        seed(pg, settings, students)
        if admin:
            pg.add_init_script("try { sessionStorage.setItem('gns-admin-session', String(Date.now())); } catch (e) {}")
        pg.add_init_script(FAKE_DIR)
        if init:
            pg.add_init_script(init)
        pg.goto(BASE + '/exam-zone.html', wait_until='networkidle')
        pg.wait_for_timeout(700)
        return c, pg, perrs

    def connect(pg):
        pg.click('#scanBtn')
        pg.wait_for_function("() => window.__GNS_EXAM__.scan.state().watching", timeout=20000)
        pg.wait_for_timeout(500)

    def add_file(pg, name, b64, delta=0, mime='image/jpeg'):
        pg.evaluate("([n, b, d, m]) => window.__FAKE.add(n, b, m, Date.now() + d)", [name, b64, delta, mime])

    # ── ④-A 정상 AI 채점 → PIN 재입력 없이 자동 확정 ──
    cA, pA, eA = open_page(API_SETTINGS)
    mock_grade(pA, GRADE_OK)
    connect(pA)
    pA.click('#scanAutoSave')
    pA.wait_for_timeout(300)
    stA = scan_state(pA)
    ok('④ 자동 저장 ON — 원장 인증 중이면 PIN 창 없이 바로 켜짐',
       stA['autoSave'] and stA['saveChecked'] and stA['saveWrapOn'] and pA.query_selector('.gp-card') is None, stA)
    ok('④ 자동 저장을 켜면 자동 채점도 함께 ON', stA['auto'] is True, stA)
    ok('④ 배지에 수신 자리·학생 이름 크게 표시',
       '스캔 수신' in stA['who'] and '1번 자리' in stA['who'] and '스캔테스트' in stA['who'], stA['who'])
    add_file(pA, 'auto-001.jpg', JPG1_B64)
    pA.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pA, 'auto-002.jpg', JPG2_B64, delta=60)
    pA.wait_for_function("() => window.__GNS_EXAM__.entry(1).confirmed === true", timeout=60000)
    e1 = entry(pA, 1)
    stA = scan_state(pA)
    lastA = stA['lastAutoSave'] or {}
    ok('④ 정상 AI 채점 → 확인 버튼 없이 자동 확정',
       e1['confirmed'] is True and e1['src'] == 'ai' and e1['score'] == 92 and stA['autoSaved'] == 1,
       {'entry': {k: e1[k] for k in ('score', 'src', 'confirmed')}, 'last': lastA})
    ok('④ 자동 저장 완료 토스트 문구',
       '🖨️ [' in lastA.get('text', '') and '스캔테스트' in lastA.get('text', '') and
       '네 자리 수' in lastA.get('text', '') and '92점 자동 저장 완료' in lastA.get('text', ''), lastA.get('text'))
    ok('④ 확정 때 PIN 창을 다시 띄우지 않음', pA.query_selector('.gp-card') is None)
    ms = pA.evaluate("() => window.__GNS_EXAM__.mapState()")
    ok('④ 진도(하늘 도시)에 통과 반영',
       bool(((ms.get('conquest') or {}).get('e34-num') or {}).get('concept')), ms.get('conquest'))
    ok('④ 확정 응시 기록 저장',
       any(x.get('score') == 92 and x.get('unit') == 'e34-num' for x in (ms.get('exams') or [])), (ms.get('exams') or [])[-1:])
    # 스크린샷 — 배지의 ☑ 자동 저장 상태를 보이게 (축하 컷인은 잠시 가린다)
    pA.wait_for_timeout(1400)
    pA.evaluate("""() => {
      const b = document.getElementById('scanBanner'); if (b) b.hidden = true;
      const c = document.getElementById('cutin'); if (c) { c.classList.remove('show'); c.style.display = 'none'; }
      window.scrollTo(0, 0);
    }""")
    pA.wait_for_timeout(400)
    shot(pA, 'exam-scan-autosave-pc.png')
    pA.click('#scanAuto')
    pA.wait_for_timeout(350)
    stA2 = scan_state(pA)
    ok('④ 자동 채점을 끄면 자동 저장도 함께 꺼짐',
       stA2['auto'] is False and stA2['autoSave'] is False and stA2['saveChecked'] is False, stA2)
    ok('④ 자동 저장 화면 콘솔 에러 0', not eA, eA[:3])
    cA.close()

    # ── ④-B 자동 채점·자동 저장 OFF → 큰 확인 배너(자리·학생) → 넣기/자리 바꾸기/취소 ──
    cB, pB, eB = open_page(DEMO_SETTINGS)
    pB.evaluate("() => window.__GNS_EXAM__.scan.setAuto(false)")
    connect(pB)
    add_file(pB, 'ask-001.jpg', JPG1_B64)
    pB.wait_for_function("() => window.__GNS_EXAM__.scan.state().banner.open", timeout=20000)
    stB = scan_state(pB)
    ok('④ 자동 꺼짐 → 바로 넣지 않고 확인 배너',
       stB['banner']['open'] and '1번 자리' in stB['banner']['title'] and '스캔테스트' in stB['banner']['title'], stB['banner'])
    ok('④ 확인 배너 버튼 3개', stB['banner']['buttons'] == ['이 자리에 넣기', '자리 바꾸기', '취소'], stB['banner']['buttons'])
    ok('④ 확인 전에는 사진이 들어가지 않음', entry(pB, 1)['photo'] is False, entry(pB, 1))
    pB.locator('#sbBtns button', has_text='자리 바꾸기').click()
    pB.wait_for_timeout(400)
    stB = scan_state(pB)
    ok('④ 자리 바꾸기 → 2번 자리로 바뀜', '2번 자리' in stB['banner']['title'] and stB['target'] == 2, stB['banner'])
    pB.locator('#sbBtns button', has_text='이 자리에 넣기').click()
    pB.wait_for_function("() => !!window.__GNS_EXAM__.entry(2).photo", timeout=20000)
    ok('④ 확인한 2번 자리로 사진이 들어감', entry(pB, 2)['photo'] is True and entry(pB, 1)['photo'] is False)
    # 1쪽만 들어왔으므로 2쪽 대기 배너 — ‘2쪽 기다리기’로 닫고, 다음 스캔은 다시 자리 확인
    pB.wait_for_function("() => window.__GNS_EXAM__.scan.state().banner.open && window.__GNS_EXAM__.scan.state().banner.buttons.length >= 2", timeout=20000)
    stBone = scan_state(pB)
    ok('④ 1쪽만 들어오면 2쪽 대기 배너(1쪽 지금 채점 버튼)',
       stBone['banner']['buttons'][:2] == ['1쪽만으로 지금 채점', '2쪽 기다리기'], stBone['banner'])
    pB.locator('#sbBtns button', has_text='2쪽 기다리기').click()
    pB.wait_for_timeout(500)
    add_file(pB, 'ask-002.jpg', JPG1_B64, delta=200)
    pB.wait_for_function("() => window.__GNS_EXAM__.scan.state().banner.open", timeout=20000)
    pB.locator('#sbBtns button', has_text='취소').click()
    pB.wait_for_timeout(1000)
    stB = scan_state(pB)
    ok('④ 취소 → 스캔을 넣지 않고 닫음', (not stB['banner']['open']) and entry(pB, 2)['photo'] is True, stB['banner'])
    ok('④ 자동 꺼짐 화면 콘솔 에러 0', not eB, eB[:3])
    cB.close()

    # ── ④-C 샘플 채점은 자동 확정 금지 ──
    cC, pC, eC = open_page(DEMO_SETTINGS)
    connect(pC)
    pC.click('#scanAutoSave')
    pC.wait_for_timeout(250)
    ok('④ 자동 저장 ON(키 없음 = 샘플 채점 상황)', scan_state(pC)['autoSave'] is True)
    add_file(pC, 'smp-001.jpg', JPG1_B64)
    pC.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pC, 'smp-002.jpg', JPG2_B64, delta=60)
    pC.wait_for_function("() => !!(window.__GNS_EXAM__.scan.state().lastAutoSave)", timeout=45000)
    lastC = scan_state(pC)['lastAutoSave'] or {}
    ok('④ 샘플 채점은 자동 확정 차단',
       entry(pC, 1)['confirmed'] is False and lastC.get('ok') is False and '샘플' in str(lastC.get('why')), lastC)
    ok('④ 보류 안내 토스트', '자동 저장 보류' in str(lastC.get('text')), lastC.get('text'))

    # ── ④-F 3쪽 이상 PDF → 경고 ──
    # (스캔 폴더 감시가 같은 배너를 덮어쓰지 않게 여기서는 감시를 멈추고 PDF 경로만 본다)
    pC.evaluate("() => window.__GNS_EXAM__.scan.stop()")
    pC.wait_for_timeout(250)
    pC.set_input_files('#fileInput1', files=[{"name": "scan-3p.pdf", "mimeType": "application/pdf", "buffer": PDF3}])
    pC.wait_for_function("() => (document.getElementById('sbTitle').textContent || '').indexOf('3쪽짜리') >= 0", timeout=60000)
    pC.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!(e.photo && e.photo2); }", timeout=60000)
    pC.wait_for_timeout(400)
    stC = scan_state(pC)
    ok('④ 3쪽 PDF → "앞 1·2쪽만" 경고 배너',
       ('이 PDF는 3쪽짜리입니다' in stC['banner']['title']) and ('앞 1·2쪽만' in stC['banner']['title']), stC['banner'])
    ok('④ 3쪽 PDF 화면 콘솔 에러 0', not eC, eC[:3])
    cC.close()

    # ── ④-D 다른 단원 시험지 → 자동 확정 금지 ──
    cD, pD, eD = open_page(API_SETTINGS)
    mock_grade(pD, GRADE_MISMATCH)
    connect(pD)
    pD.click('#scanAutoSave')
    pD.wait_for_timeout(250)
    add_file(pD, 'mis-001.jpg', JPG1_B64)
    pD.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pD, 'mis-002.jpg', JPG2_B64, delta=60)
    pD.wait_for_function("() => !!(window.__GNS_EXAM__.scan.state().lastAutoSave)", timeout=60000)
    lastD = scan_state(pD)['lastAutoSave'] or {}
    e1d = entry(pD, 1)
    ok('④ 다른 단원 시험지 → 0점 처리', bool((e1d.get('result') or {}).get('wrongPaper')), (e1d.get('result') or {}).get('summary'))
    ok('④ 다른 단원 시험지 → 자동 확정 차단',
       e1d['confirmed'] is False and lastD.get('ok') is False and '다른 단원' in str(lastD.get('why')), lastD)
    ok('④ 다른 단원 화면 콘솔 에러 0', not eD, eD[:3])
    cD.close()

    # ── ④-E AI 채점 중에는 채점 버튼 잠금 ──
    cE, pE, eE = open_page(API_SETTINGS, init=DELAY_FETCH)
    mock_grade(pE, GRADE_OK)
    connect(pE)
    add_file(pE, 'lock-001.jpg', JPG1_B64)
    pE.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pE, 'lock-002.jpg', JPG2_B64, delta=60)
    pE.wait_for_function("() => { const b = document.getElementById('gradeBtn1'); return !!b && b.disabled && b.textContent.indexOf('채점 중') >= 0; }", timeout=20000)
    tlock = pE.inner_text('#gradeBtn1')
    ok('④ AI 채점 중 버튼 잠금 · ⏳ 채점 중...', ('⏳ 채점 중' in tlock), tlock)
    pE.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=60000)
    pE.wait_for_timeout(400)
    ok('④ 채점이 끝나면 버튼 다시 열림',
       pE.evaluate("() => { const b = document.getElementById('gradeBtn1'); return !b.disabled && b.textContent.indexOf('채점 중') < 0; }"),
       pE.inner_text('#gradeBtn1'))
    ok('④ 채점 잠금 화면 콘솔 에러 0', not eE, eE[:3])
    cE.close()

    # ── ④-G 시험장이 닫혀 있던 동안 들어온 스캔 → 배너에서 선택 ──
    cG, pG, eG = open_page(DEMO_SETTINGS)
    pG.evaluate("(b) => window.__FAKE.add('old-001.jpg', b, 'image/jpeg', 1700000000000)", JPG1_B64)
    connect(pG)
    ok('④ 첫 연결은 폴더에 있던 파일을 건너뜀', entry(pG, 1)['photo'] is False, entry(pG, 1))
    pG.click('#scanStop')
    pG.wait_for_timeout(300)
    add_file(pG, 'new-001.jpg', JPG2_B64)
    pG.click('#scanBtn')
    pG.wait_for_function("() => window.__GNS_EXAM__.scan.state().banner.open", timeout=20000)
    stG = scan_state(pG)
    ok('④ 닫혀 있던 동안 새 스캔 1개 알림',
       ('닫혀 있던 동안 새 스캔 파일 1개' in stG['banner']['title']) and ('가져올까요' in stG['banner']['title']), stG['banner'])
    ok('④ 가져오기/모두 건너뛰기 선택 버튼',
       stG['banner']['buttons'] == ['최신 파일 가져오기', '모두 건너뛰기'], stG['banner']['buttons'])
    pG.locator('#sbBtns button', has_text='최신 파일 가져오기').click()
    pG.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=25000)
    ok('④ 최신 스캔을 가져와 1쪽에 넣음', entry(pG, 1)['photo'] is True, entry(pG, 1))
    ok('④ 다시 연결 화면 콘솔 에러 0', not eG, eG[:3])
    cG.close()

    # ══════════════ ⑤ 🧭 단원 자동 인식 · 오류 알림 화면 고정 ══════════════
    PAPER_M1 = {"unit_code": "중1-01", "unit_title": "소인수분해", "stage": "계산",
                "student_name": "스캔테스트", "confidence": 0.93}
    GRADE_M1 = {
        "score": 88, "passed": True, "confidence": 0.91,
        "summary": "계산 46문항 중 41문항 정답.",
        "correct_count": 41, "total_items": 46,
        "paper_code": "m1-prime", "paper_title": "소인수분해", "paper_stage": "계산", "paper_mismatch": False,
        "items": [{"no": 1, "ok": True, "points": 1, "max": 1, "student_answer": "2", "correct_answer": "2"}],
        "weak_points": ["거듭제곱 표기"],
    }

    # ── ⑤-A 자동 인식 ON — [초4-01 · 개념] 을 고른 채 [중1-01 · 계산] 시험지가 들어옴 ──
    #         사진을 유지한 채 단원·단계가 자동 전환되고, 전환된 단원 정답표로 채점·자동 저장까지
    cU, pU, eU = open_page(API_SETTINGS)
    mock_grade(pU, GRADE_M1)
    connect(pU)
    stU0 = scan_state(pU)
    ok('⑤ 🧭 단원 자동 인식이 기본 ON', stU0['autoUnit'] is True and pU.is_checked('#scanAutoUnit') and pU.is_checked('#autoUnit2'), stU0['autoUnit'])
    pU.evaluate("() => window.__GNS_EXAM__.station(2)")
    pU.wait_for_timeout(250)
    pU.locator('#stagePick2 .stage-chip', has_text='개념').click()
    pU.click('#scanAutoSave')
    pU.select_option('#scanTarget', '2')
    pU.wait_for_timeout(300)
    ok('⑤ 정상 안내(자동 저장 ON)는 오류 알림을 띄우지 않음', scan_state(pU)['alert']['shown'] is False,
       scan_state(pU)['alert'])
    before = entry(pU, 2)
    ok('⑤ 시작 상태는 2번 자리 [초4-01 · 개념]',
       before['unit'] == 'e34-num' and before['stage'] == 'concept', {k: before[k] for k in ('unit', 'stage')})
    pU.evaluate("(v) => { window.__GNS_TEST = window.__GNS_TEST || {}; window.__GNS_TEST.paperId = v; }", PAPER_M1)
    add_file(pU, 'unit-001.jpg', JPG1_B64)
    pU.wait_for_function("() => !!window.__GNS_EXAM__.entry(2).photo", timeout=20000)
    add_file(pU, 'unit-002.jpg', JPG2_B64, delta=60)
    pU.wait_for_function("() => window.__GNS_EXAM__.entry(2).confirmed === true", timeout=60000)
    eU2 = entry(pU, 2)
    stU = scan_state(pU)
    sw = stU['lastSwitch'] or {}
    ok('⑤ 사진을 유지한 채 단원·단계 자동 전환 (초4-01 개념 → 중1-01 계산력)',
       eU2['unit'] == 'm1-prime' and eU2['stage'] == 'calc'
       and sw.get('from') == {'unit': 'e34-num', 'stage': 'concept'}
       and sw.get('to') == {'unit': 'm1-prime', 'stage': 'calc'},
       {'entry': {k: eU2[k] for k in ('unit', 'stage')}, 'switch': sw})
    ok('⑤ 전환 알림 문구',
       '🧭 시험지 인식' in str(sw.get('text')) and '중1-01' in str(sw.get('text'))
       and '소인수분해' in str(sw.get('text')) and '계산력' in str(sw.get('text')), sw.get('text'))
    ok('⑤ 사진 1·2쪽이 지워지지 않고 유지됨', bool(eU2['photo']) and bool(eU2['photo2']),
       {'photo': bool(eU2['photo']), 'photo2': bool(eU2['photo2'])})
    ok('⑤ 화면에도 사진이 그대로 보임',
       pU.evaluate("() => String(document.getElementById('photoImg2').src).indexOf('data:image/jpeg') === 0")
       and pU.evaluate("() => String(document.getElementById('photoImg2b').src).indexOf('data:image/jpeg') === 0"))
    ok('⑤ 단원 표시·공식 정답표 배지·스캔 수신 배지가 전환된 단원으로 갱신',
       pU.inner_text('#unitTag') == '소인수분해' and '중1-01' in pU.inner_text('#keyBar2')
       and '계산력' in pU.inner_text('#keyBar2') and '계산력' in stU['who'],
       (pU.inner_text('#unitTag'), pU.inner_text('#keyBar2')[-90:], stU['who']))
    ok('⑤ 전환된 단원 정답표로 채점 (88점)',
       eU2['score'] == 88 and ((eU2.get('result') or {}).get('official') or {}).get('code') == 'm1-prime',
       {'score': eU2['score'], 'official': (eU2.get('result') or {}).get('official')})
    ok('⑤ 2번 자리 타이머가 없어도 자동 저장 완료 (자동 전환 스캔)',
       eU2['confirmed'] is True and stU['autoSaved'] == 1 and (stU['lastAutoSave'] or {}).get('ok') is True,
       stU['lastAutoSave'])
    ms2 = pU.evaluate("() => window.__GNS_EXAM__.mapState()")
    ok('⑤ 전환된 단원·단계(중1-01 계산력)에 진도 반영',
       bool(((ms2.get('conquest') or {}).get('m1-prime') or {}).get('calc')), ms2.get('conquest'))
    ok('⑤ 전환된 단원·단계로 응시 기록',
       any(x.get('unit') == 'm1-prime' and x.get('stage') == 'calc' for x in (ms2.get('exams') or [])),
       (ms2.get('exams') or [])[-1:])
    pU.wait_for_timeout(1750)
    pU.evaluate("""() => {
      const b = document.getElementById('scanBanner'); if (b) b.hidden = true;
      const c = document.getElementById('cutin'); if (c) { c.classList.remove('show'); c.style.display = 'none'; }
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      /* 상단 바(스캔 배지·단원)는 sticky라 스크롤해도 남는다 — 시험지 사진·정답표 배지까지 한 컷에 */
      window.scrollTo(0, 0);
    }""")
    pU.wait_for_timeout(400)
    pU.screenshot(path=os.path.join(OUT, 'exam-scan-autounit-pc.png'), full_page=True)
    print('SHOT', os.path.join(OUT, 'exam-scan-autounit-pc.png'))
    ok('⑤ 자동 인식 화면 콘솔 에러 0', not eU, eU[:3])
    cU.close()

    # ── ⑤-B 자동 인식 OFF — 다른 단원 시험지는 기존처럼 0점 차단 ──
    cV, pV, eV = open_page(API_SETTINGS)
    mock_grade(pV, GRADE_M1)
    connect(pV)
    pV.evaluate("() => window.__GNS_EXAM__.scan.setAutoUnit(false)")
    pV.wait_for_timeout(300)
    ok('⑤ 자동 인식을 끄면 배지·카드 체크가 함께 꺼짐',
       (not pV.is_checked('#scanAutoUnit')) and (not pV.is_checked('#autoUnit1')) and scan_state(pV)['autoUnit'] is False)
    pV.click('#scanAutoSave')
    pV.wait_for_timeout(250)
    pV.evaluate("(v) => { window.__GNS_TEST = window.__GNS_TEST || {}; window.__GNS_TEST.paperId = v; }", PAPER_M1)
    add_file(pV, 'off-001.jpg', JPG1_B64)
    pV.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pV, 'off-002.jpg', JPG2_B64, delta=60)
    pV.wait_for_function("() => !!(window.__GNS_EXAM__.scan.state().lastAutoSave)", timeout=60000)
    stV = scan_state(pV)
    eV1 = entry(pV, 1)
    ok('⑤ OFF — 단원은 그대로 [초4-01 · 개념]',
       eV1['unit'] == 'e34-num' and eV1['stage'] == 'concept', {k: eV1[k] for k in ('unit', 'stage')})
    ok('⑤ OFF — 다른 단원 시험지는 0점 차단',
       bool((eV1.get('result') or {}).get('wrongPaper')) and eV1['score'] == 0,
       (eV1.get('result') or {}).get('summary'))
    ok('⑤ OFF — 자동 저장 보류',
       eV1['confirmed'] is False and (stV['lastAutoSave'] or {}).get('ok') is False, stV['lastAutoSave'])
    ok('⑤ OFF — 1차 판별 호출도 하지 않음',
       stV['autoUnitSwitched'] == 0 and stV['lastSwitch'] is None and stV['autoUnitCalls'] == 0,
       {k: stV[k] for k in ('autoUnitCalls', 'autoUnitSwitched')})

    # ── ⑤-C 오류·보류 알림은 5초가 지나도 남고 ✕ 로 닫힌다 ──
    alertV = stV['alert']
    ok('⑤ 오류·보류 고정 알림 배너가 떠 있음',
       alertV['shown'] and pV.is_visible('#scanAlertBanner')
       and ('보류' in alertV['text'] or '다른 단원' in alertV['text']), alertV)
    pV.wait_for_timeout(5200)
    stV2 = scan_state(pV)
    ok('⑤ 5초가 지나도 알림이 사라지지 않음',
       stV2['alert']['shown'] and pV.is_visible('#scanAlertBanner')
       and pV.inner_text('#sabTitle') == alertV['text'], stV2['alert'])
    shot(pV, 'exam-scan-alert-pc.png')
    pV.click('#sabClose')
    pV.wait_for_timeout(300)
    stV3 = scan_state(pV)
    ok('⑤ ✕ 로 알림을 닫음', (not stV3['alert']['shown']) and pV.is_hidden('#scanAlertBanner'), stV3['alert'])
    ok('⑤ 자동 인식 OFF 화면 콘솔 에러 0', not eV, eV[:3])
    cV.close()

    # ── ⑤-D 같은 단원·다른 단계 — 단계만 자동 전환 (사진은 그 자리 그대로) ──
    GRADE_E34_CALC = {
        "score": 76, "passed": False, "confidence": 0.9, "summary": "계산력 76문항 정답.",
        "correct_count": 76, "total_items": 100,
        "paper_code": "e34-num", "paper_title": "네 자리 수", "paper_stage": "계산", "paper_mismatch": False,
        "items": [], "weak_points": ["받아올림"],
    }
    cW, pW, eW = open_page(API_SETTINGS)
    mock_grade(pW, GRADE_E34_CALC)
    connect(pW)
    ok('⑤ 시작 상태 [초4-01 · 개념]', entry(pW, 1)['stage'] == 'concept' and entry(pW, 1)['unit'] == 'e34-num')
    pW.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }",
                {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "계산력", "confidence": 0.95})
    add_file(pW, 'stg-001.jpg', JPG1_B64)
    pW.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pW, 'stg-002.jpg', JPG2_B64, delta=60)
    pW.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=60000)
    pW.wait_for_timeout(300)
    eW1 = entry(pW, 1)
    swW = scan_state(pW)['lastSwitch'] or {}
    ok('⑤ 같은 단원·다른 단계는 단계만 자동 전환',
       eW1['unit'] == 'e34-num' and eW1['stage'] == 'calc'
       and swW.get('from') == {'unit': 'e34-num', 'stage': 'concept'}
       and swW.get('to') == {'unit': 'e34-num', 'stage': 'calc'},
       {'entry': {k: eW1[k] for k in ('unit', 'stage')}, 'switch': swW})
    ok('⑤ 단계 전환 뒤에도 사진 1·2쪽 유지·전환된 단계로 채점',
       bool(eW1['photo']) and bool(eW1['photo2']) and eW1['score'] == 76
       and not (eW1.get('result') or {}).get('wrongPaper'),
       {'photo': bool(eW1['photo']), 'photo2': bool(eW1['photo2']), 'score': eW1['score']})
    ok('⑤ 화면 단계 칩도 전환된 단계로 표시',
       '계산력' in pW.evaluate("() => { const b = document.querySelector('#stagePick1 .stage-chip.on'); return b ? b.textContent : ''; }"))
    ok('⑤ 같은 단원 전환 화면 콘솔 에러 0', not eW, eW[:3])
    cW.close()

    # ── ⑤-E 1차 판별이 매칭 실패 → 지금 선택대로 채점 (기존 0점 차단이 막음) ──
    cX, pX, eX = open_page(API_SETTINGS)
    mock_grade(pX, GRADE_M1)
    connect(pX)
    pX.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }",
                {"unit_code": "zz-99", "unit_title": "듣도 보도 못한 단원", "stage": "개념", "confidence": 0.2})
    add_file(pX, 'nomat-001.jpg', JPG1_B64)
    pX.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pX, 'nomat-002.jpg', JPG2_B64, delta=60)
    pX.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=60000)
    pX.wait_for_timeout(300)
    stX = scan_state(pX)
    eX1 = entry(pX, 1)
    ok('⑤ 매칭되는 단원이 없으면 전환하지 않음',
       stX['lastSwitch'] is None and stX['autoUnitCalls'] == 1
       and (stX['lastPick'] or {}).get('why') == '매칭 실패' and eX1['unit'] == 'e34-num', stX['lastPick'])
    ok('⑤ 매칭 실패 → 지금 선택대로 채점하고 0점 차단',
       bool((eX1.get('result') or {}).get('wrongPaper')) and eX1['confirmed'] is False, eX1['score'])
    ok('⑤ 매칭 실패 화면 콘솔 에러 0', not eX, eX[:3])
    cX.close()

    # ══════════════ ⑥ 👤 시험지 이름 → 학생 자동 전환 (안전 최우선) ══════════════
    #   A) 이름이 명단의 한 학생과 정확히 일치 → 사진 유지한 채 학생 전환 + 그 학생 성적표·진도에 저장
    #   B) 명단에 없는 이름 → 전환 없이 자동 저장 보류 + 고정 알림 배너
    #   C) 동명이인 2명 → 전환 없이 자동 저장 보류
    #   D) 🧭 단원 자동 인식 OFF → 학생 전환도 하지 않음
    #   E) 단원은 그대로, 학생만 다른 경우 → 학생만 전환
    #   F) 공백·앞뒤 점이 섞인 이름도 같은 학생으로 매칭
    PAPER_KIM = {"unit_code": "중1-01", "unit_title": "소인수분해", "stage": "계산",
                 "student_name": "김민수", "confidence": 0.95}
    PAPER_NONE = {"unit_code": "중1-01", "unit_title": "소인수분해", "stage": "계산",
                  "student_name": "없는학생", "confidence": 0.9}
    PAPER_DUP = {"unit_code": "중1-01", "unit_title": "소인수분해", "stage": "계산",
                 "student_name": "박지훈", "confidence": 0.9}
    PAPER_LEE = {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "개념",
                 "student_name": "이서연", "confidence": 0.95}
    PAPER_KIM_MESSY = {"unit_code": "초4-01", "unit_title": "네 자리 수", "stage": "개념",
                       "student_name": "  김 민수. ", "confidence": 0.9}

    def scan_photos(pg):
        return pg.evaluate("""async () => {
          const db = await new Promise(res => { const q = indexedDB.open('gns-exam-photos'); q.onsuccess = () => res(q.result); q.onerror = () => res(null); });
          if (!db) return null;
          const rec = await new Promise(res => { try { const tx = db.transaction('photos','readonly'); const rq = tx.objectStore('photos').getAll(); rq.onsuccess = () => res(rq.result || []); rq.onerror = () => res([]); } catch (e) { res([]); } });
          return rec.filter(x => x && x.data).map(x => (x.key || '') + '|' + x.slot);
        }""")

    def cur(pg):
        return pg.evaluate("() => window.__GNS_EXAM__.current()")

    # ── ⑥-A 김민수 시험지 → 스캔테스트에서 김민수로 자동 전환 ──
    cZ, pZ, eZ = open_page(API_SETTINGS, students=STUDENTS_MULTI)
    mock_grade(pZ, GRADE_M1)
    connect(pZ)
    pZ.click('#scanAutoSave')
    pZ.wait_for_timeout(300)
    ok('⑥-A 시작 상태 — 스캔테스트 · 초4-01 개념',
       cur(pZ) == 'stu-scan-1' and entry(pZ, 1)['unit'] == 'e34-num' and entry(pZ, 1)['stage'] == 'concept',
       (cur(pZ), entry(pZ, 1)['unit']))
    pZ.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", PAPER_KIM)
    add_file(pZ, 'who-001.jpg', JPG1_B64)
    pZ.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pZ, 'who-002.jpg', JPG2_B64, delta=60)
    pZ.wait_for_function("() => window.__GNS_EXAM__.entry(1).confirmed === true", timeout=60000)
    pZ.wait_for_timeout(500)
    eZ1 = entry(pZ, 1)
    stZ = scan_state(pZ)
    swZ = stZ['lastSwitch'] or {}
    lpZ = stZ['lastPick'] or {}
    ok('⑥-A 시험지 이름 김민수 → 학생 자동 전환 (currentId · 드롭다운)',
       cur(pZ) == 'stu-kim' and pZ.eval_on_selector('#studentSelect', 'e => e.value') == 'stu-kim'
       and pZ.eval_on_selector('#setStudent', 'e => e.value') == 'stu-kim',
       (cur(pZ), pZ.eval_on_selector('#studentSelect', 'e => e.value')))
    ok('⑥-A 사진 1·2쪽 유지한 채 학생·단원·단계가 한 번에 맞춰짐',
       bool(eZ1['photo']) and bool(eZ1['photo2']) and eZ1['unit'] == 'm1-prime' and eZ1['stage'] == 'calc'
       and swZ.get('movedStudent') is True
       and swZ.get('fromStudent') == 'stu-scan-1'
       and swZ.get('toStudent') == 'stu-kim',
       {'entry': {k: eZ1[k] for k in ('unit', 'stage', 'photo', 'photo2')}, 'switch': swZ})
    ok('⑥-A 전환 알림 — [김민수 · 중1-01 · 소인수분해 · 계산력]으로 자동 맞췄어요',
       '🧭 시험지 인식' in str(swZ.get('text')) and '김민수' in str(swZ.get('text'))
       and '중1-01' in str(swZ.get('text')) and '소인수분해' in str(swZ.get('text'))
       and '계산력' in str(swZ.get('text')) and '자동 맞췄어요' in str(swZ.get('text')), swZ.get('text'))
    ok('⑥-A 화면(브랜드·단원 태그·스캔 배지)도 김민수로 바뀜',
       '김민수' in pZ.inner_text('#brandUnit') and pZ.inner_text('#unitTag') == '소인수분해'
       and '김민수' in stZ['who'] and '1번 자리' in stZ['who'],
       (pZ.inner_text('#brandUnit'), pZ.inner_text('#unitTag'), stZ['who']))
    ok('⑥-A 김민수 성적표에 자동 저장 (88점 · 확정)',
       eZ1['confirmed'] is True and eZ1['score'] == 88 and (stZ['lastAutoSave'] or {}).get('ok') is True,
       {'entry': {k: eZ1[k] for k in ('score', 'confirmed')}, 'last': stZ['lastAutoSave']})
    msZ = pZ.evaluate("() => window.__GNS_EXAM__.mapState()")
    ok('⑥-A 김민수 진도(중1-01 계산력)·응시 기록에 반영',
       bool(((msZ.get('conquest') or {}).get('m1-prime') or {}).get('calc'))
       and any(x.get('unit') == 'm1-prime' and x.get('stage') == 'calc' for x in (msZ.get('exams') or [])),
       {'conquest': msZ.get('conquest'), 'exams': (msZ.get('exams') or [])[-1:]})
    stale = pZ.evaluate("""() => Object.entries(window.__GNS_EXAM__.state())
      .filter(([k, v]) => k.indexOf('stu-scan-1|') === 0 && (v.photo || v.hasPhoto || v.photo2 || v.hasPhoto2)).map(([k]) => k)""")
    ok('⑥-A 옛 학생(스캔테스트) 자리에 사진이 남지 않음', stale == [], stale)
    phZ = scan_photos(pZ)
    ok('⑥-A 사진 보관 키도 김민수 자리로 옮겨짐 (IndexedDB)',
       phZ == ['stu-kim|m1-prime|1|1', 'stu-kim|m1-prime|1|2'], phZ)
    ok('⑥-A 이름 판별 결과 기록(switch · 김민수)', lpZ.get('studentState') == 'switch' and lpZ.get('student') == '김민수', lpZ)
    pZ.wait_for_timeout(1500)
    pZ.evaluate("""() => {
      const b = document.getElementById('scanBanner'); if (b) b.hidden = true;
      const c = document.getElementById('cutin'); if (c) { c.classList.remove('show'); c.style.display = 'none'; }
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      window.scrollTo(0, 0);
    }""")
    pZ.wait_for_timeout(400)
    pZ.screenshot(path=os.path.join(OUT, 'exam-scan-autostudent-pc.png'), full_page=True)
    print('SHOT', os.path.join(OUT, 'exam-scan-autostudent-pc.png'))
    ok('⑥-A 학생 자동 전환 화면 콘솔 에러 0', not eZ, eZ[:3])
    cZ.close()

    # ── ⑥-B 명단에 없는 이름 → 전환 금지 + 자동 저장 보류 + 고정 알림 ──
    cN, pN, eN = open_page(API_SETTINGS, students=STUDENTS_MULTI)
    mock_grade(pN, GRADE_M1)
    connect(pN)
    pN.click('#scanAutoSave')
    pN.wait_for_timeout(250)
    pN.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", PAPER_NONE)
    add_file(pN, 'none-001.jpg', JPG1_B64)
    pN.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pN, 'none-002.jpg', JPG2_B64, delta=60)
    pN.wait_for_function("() => !!(window.__GNS_EXAM__.scan.state().lastAutoSave)", timeout=60000)
    pN.wait_for_timeout(400)
    stN = scan_state(pN)
    eN1 = entry(pN, 1)
    lpN = stN['lastPick'] or {}
    ok('⑥-B 명단에 없는 이름 — 학생은 그대로(스캔테스트)',
       cur(pN) == 'stu-scan-1' and lpN.get('studentState') == 'none', (cur(pN), lpN))
    ok('⑥-B 자동 저장 보류', eN1['confirmed'] is False and (stN['lastAutoSave'] or {}).get('ok') is False,
       stN['lastAutoSave'])
    ok('⑥-B 보류 문구에 이름이 담김 — 자동 저장 보류 — 시험지 이름 \'없는학생\'…',
       "⚠️ 자동 저장 보류 — 시험지 이름 '없는학생'과 일치하는 학생을 찾지 못했어요 (동명이인/미등록)"
       == (stN['lastAutoSave'] or {}).get('text'), (stN['lastAutoSave'] or {}).get('text'))
    ok('⑥-B 고정 알림 배너(#scanAlertBanner)에 같은 경고가 남음',
       stN['alert']['shown'] and pN.is_visible('#scanAlertBanner')
       and "없는학생" in stN['alert']['text'] and "동명이인/미등록" in stN['alert']['text'], stN['alert'])
    ok('⑥-B 단원은 시험지대로 전환 (학생만 보류)',
       eN1['unit'] == 'm1-prime' and eN1['stage'] == 'calc'
       and bool(eN1['photo']) and bool(eN1['photo2']), {k: eN1[k] for k in ('unit', 'stage', 'photo', 'photo2')})
    noKim = pN.evaluate("() => Object.keys(window.__GNS_EXAM__.state()).filter(k => k.indexOf('stu-kim|') === 0 || k.indexOf('stu-lee|') === 0)")
    ok('⑥-B 다른 학생 자리에는 아무 기록도 생기지 않음', noKim == [], noKim)
    shot(pN, 'exam-scan-autostudent-hold-pc.png')
    ok('⑥-B 미등록 이름 화면 콘솔 에러 0', not eN, eN[:3])
    cN.close()

    # ── ⑥-C 동명이인 2명 → 전환 금지 + 자동 저장 보류 ──
    cP, pP, eP = open_page(API_SETTINGS, students=STUDENTS_MULTI)
    mock_grade(pP, GRADE_M1)
    connect(pP)
    pP.click('#scanAutoSave')
    pP.wait_for_timeout(250)
    pP.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", PAPER_DUP)
    add_file(pP, 'dup-001.jpg', JPG1_B64)
    pP.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pP, 'dup-002.jpg', JPG2_B64, delta=60)
    pP.wait_for_function("() => !!(window.__GNS_EXAM__.scan.state().lastAutoSave)", timeout=60000)
    pP.wait_for_timeout(400)
    stP = scan_state(pP)
    lpP = stP['lastPick'] or {}
    ok('⑥-C 동명이인(박지훈 2명) — 학생은 그대로',
       cur(pP) == 'stu-scan-1' and lpP.get('studentState') == 'many', (cur(pP), lpP))
    ok('⑥-C 동명이인은 자동 저장 보류', entry(pP, 1)['confirmed'] is False and (stP['lastAutoSave'] or {}).get('ok') is False,
       stP['lastAutoSave'])
    ok('⑥-C 동명이인 보류 문구·고정 알림',
       '박지훈' in str((stP['lastAutoSave'] or {}).get('text'))
       and '동명이인/미등록' in str((stP['lastAutoSave'] or {}).get('text'))
       and stP['alert']['shown'] and '박지훈' in stP['alert']['text'],
       ((stP['lastAutoSave'] or {}).get('text'), stP['alert']))
    ok('⑥-C 동명이인 화면 콘솔 에러 0', not eP, eP[:3])
    cP.close()

    # ── ⑥-D 🧭 단원 자동 인식 OFF → 학생 자동 전환도 하지 않음 ──
    cQ, pQ, eQ = open_page(API_SETTINGS, students=STUDENTS_MULTI)
    mock_grade(pQ, GRADE_M1)
    connect(pQ)
    pQ.evaluate("() => window.__GNS_EXAM__.scan.setAutoUnit(false)")
    pQ.wait_for_timeout(250)
    pQ.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", PAPER_KIM)
    add_file(pQ, 'offw-001.jpg', JPG1_B64)
    pQ.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pQ, 'offw-002.jpg', JPG2_B64, delta=60)
    pQ.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).result", timeout=60000)
    pQ.wait_for_timeout(400)
    stQ = scan_state(pQ)
    ok('⑥-D 자동 인식 OFF — 학생·단원 모두 수동 지정 그대로',
       cur(pQ) == 'stu-scan-1' and entry(pQ, 1)['unit'] == 'e34-num'
       and stQ['autoUnitCalls'] == 0 and stQ['lastSwitch'] is None, (cur(pQ), stQ['autoUnitCalls']))
    ok('⑥-D 자동 인식 OFF 화면 콘솔 에러 0', not eQ, eQ[:3])
    cQ.close()

    # ── ⑥-E 단원은 같고 학생만 다름 → 학생만 전환 ──
    cS, pS, eS = open_page(API_SETTINGS, students=STUDENTS_MULTI)
    mock_grade(pS, GRADE_OK)
    connect(pS)
    pS.click('#scanAutoSave')
    pS.wait_for_timeout(250)
    pS.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", PAPER_LEE)
    add_file(pS, 'lee-001.jpg', JPG1_B64)
    pS.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pS, 'lee-002.jpg', JPG2_B64, delta=60)
    pS.wait_for_function("() => window.__GNS_EXAM__.entry(1).confirmed === true", timeout=60000)
    pS.wait_for_timeout(400)
    eS1 = entry(pS, 1)
    stS = scan_state(pS)
    swS = stS['lastSwitch'] or {}
    ok('⑥-E 단원 그대로 · 학생만 이서연으로 전환',
       cur(pS) == 'stu-lee' and eS1['unit'] == 'e34-num' and eS1['stage'] == 'concept'
       and swS.get('movedStudent') is True
       and swS.get('fromStudent') == 'stu-scan-1'
       and swS.get('toStudent') == 'stu-lee',
       {'entry': {k: eS1[k] for k in ('unit', 'stage')}, 'switch': swS})
    ok('⑥-E 학생만 전환 문구 — [이서연] 학생으로 자동 전환했어요',
       '이서연' in str(swS.get('text')) and '학생으로 자동 전환했어요' in str(swS.get('text'))
       and '·' not in str(swS.get('text')).split('[')[1].split(']')[0], swS.get('text'))
    ok('⑥-E 사진 유지 · 이서연 성적표에 자동 저장(92점)',
       bool(eS1['photo']) and bool(eS1['photo2']) and eS1['confirmed'] is True and eS1['score'] == 92,
       {'photo': bool(eS1['photo']), 'photo2': bool(eS1['photo2']), 'score': eS1['score']})
    msS = pS.evaluate("() => window.__GNS_EXAM__.mapState()")
    ok('⑥-E 이서연 진도·응시 기록 반영',
       bool(((msS.get('conquest') or {}).get('e34-num') or {}).get('concept'))
       and any(x.get('unit') == 'e34-num' and x.get('score') == 92 for x in (msS.get('exams') or [])),
       (msS.get('conquest'), (msS.get('exams') or [])[-1:]))
    ok('⑥-E 학생만 전환 화면 콘솔 에러 0', not eS, eS[:3])
    cS.close()

    # ── ⑥-F 공백·앞뒤 점이 섞인 이름도 같은 학생으로 ──
    cR, pR, eR = open_page(API_SETTINGS, students=STUDENTS_MULTI)
    mock_grade(pR, GRADE_OK)
    connect(pR)
    pR.evaluate("(v) => { window.__GNS_TEST = { paperId: v }; }", PAPER_KIM_MESSY)
    add_file(pR, 'messi-001.jpg', JPG1_B64)
    pR.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=20000)
    add_file(pR, 'messi-002.jpg', JPG2_B64, delta=60)
    pR.wait_for_function("() => window.__GNS_EXAM__.current() === 'stu-kim'", timeout=60000)
    pR.wait_for_timeout(300)
    ok('⑥-F "  김 민수. " → 김민수로 매칭 (공백·앞뒤 점 무시)',
       cur(pR) == 'stu-kim' and (scan_state(pR)['lastPick'] or {}).get('studentState') == 'switch',
       scan_state(pR)['lastPick'])
    ok('⑥-F 이름 정규화 화면 콘솔 에러 0', not eR, eR[:3])
    cR.close()

    # ══════════════ ③ 모바일 — 안내 문구 ══════════════
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, locale='ko-KR',
                               is_mobile=True, has_touch=True, device_scale_factor=2,
                               user_agent='Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36')
    mpage = mctx.new_page()
    merrs = []
    mpage.on('pageerror', lambda e: merrs.append(str(e)))
    seed(mpage, SETTINGS)
    mpage.goto(BASE + '/exam-zone.html', wait_until='networkidle')
    mpage.wait_for_timeout(700)
    # 모바일 브라우저에는 showDirectoryPicker 가 없는 상황을 그대로 만든다
    mpage.evaluate("() => { window.showDirectoryPicker = undefined; }")
    ok('③ 모바일에는 폴더 선택 API 없음', mpage.evaluate("() => typeof window.showDirectoryPicker") == 'undefined')
    mpage.click('#scanBtn')
    mpage.wait_for_timeout(400)
    mt = mpage.inner_text('#toast')
    ok('③ 모바일: PC 크롬·엣지 안내', 'PC 크롬/엣지에서만 스캔 폴더 자동 감시가 가능해요' in mt and '파일 선택(PDF/사진)은 여기서도 바로 됩니다' in mt, mt)
    ok('③ 모바일에서도 PDF 선택은 열림', 'pdf' in mpage.evaluate("() => document.getElementById('fileInput1').accept"))
    mpage.wait_for_timeout(200)
    shot(mpage, 'exam-scan-mobile.png')
    ok('③ 모바일 콘솔 에러 0', not merrs, merrs[:3])
    mctx.close()
    browser.close()

bad = [r for r in results if not r[1]]
print('\n==== %d/%d PASS ====' % (len(results) - len(bad), len(results)))
for n, _, d in bad:
    print('FAILED:', n, d)
raise SystemExit(1 if bad else 0)
