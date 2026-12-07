#!/usr/bin/env python3
"""🖨️ exam-zone.html — PDF 바로 올리기 · 복합기 스캔 폴더 자동 감시 검증

① PDF 업로드: 2쪽짜리 PDF 를 #fileInput1 로 올리면 pdf.js 가 페이지를 JPEG 로 바꿔
   1쪽·2쪽 슬롯에 넣는지 (긴 변 1400~1600px, data:image/jpeg) 확인
② 스캔 폴더 자동 감시: showDirectoryPicker 를 가짜 폴더로 바꿔
   - 연결 시점 파일은 건너뛰고, 새 이미지 1장 → 1쪽 + "2쪽 기다리는 중"
   - 다음 이미지 → 2쪽 + 자동 채점(runAI) 1회
   - 이미 1·2쪽이 차 있으면 새 스캔은 덮어쓰지 않고 안내만
   - 새 2쪽짜리 PDF → 1·2쪽 + 자동 채점
   - 같은 파일이 다시 보여도 중복 처리하지 않음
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
    buf = io.BytesIO()
    p1.save(buf, 'PDF', resolution=150.0, save_all=True, append_images=[p2])
    pdf2 = buf.getvalue()
    buf1 = io.BytesIO()
    p1.save(buf1, 'PDF', resolution=150.0)
    pdf1 = buf1.getvalue()
    j1, j2 = io.BytesIO(), io.BytesIO()
    p1.save(j1, 'JPEG', quality=88)
    p2.save(j2, 'JPEG', quality=88)
    return pdf2, pdf1, j1.getvalue(), j2.getvalue()


PDF2, PDF1, JPG1, JPG2 = build_fixtures()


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


def seed(page, settings):
    page.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify(d.students));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d.settings));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      localStorage.setItem('gns-exam-last-student-v1', JSON.stringify({last: 'stu-scan-1'}));
      localStorage.setItem('gns-active-student-v1', 'stu-scan-1');
      localStorage.setItem('gns-scan-auto', '1');
    })();""" % json.dumps({"students": STUDENTS, "settings": settings}, ensure_ascii=False))


FAKE_DIR = r"""(() => {
  const b64 = (s) => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const mk = (b64data, type, name, lastModified) => new File([b64(b64data)], name, { type, lastModified });
  window.__FAKE = {
    files: new Map(),
    picks: 0,
    add(name, b64data, type, lastModified) {
      this.files.set(name, mk(b64data, type, name, lastModified || Date.now()));
      return name;
    },
    drop(name) { this.files.delete(name); },
    handle() {
      const dir = {
        kind: 'directory',
        name: 'GNS_스캔',
        async queryPermission() { return 'granted'; },
        async requestPermission() { return 'granted'; },
        async *entries() {
          for (const [n, f] of window.__FAKE.files) {
            yield [n, { kind: 'file', name: n, async getFile() { return f; } }];
          }
        },
        async *values() { for (const [, f] of window.__FAKE.files) yield f; },
        async getFileHandle(n) { return { kind: 'file', name: n, async getFile() { return window.__FAKE.files.get(n); } }; }
      };
      return dir;
    }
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
    ok('① 렌더 해상도 긴 변 1400~1600px', 1400 <= long1 <= 1600, dims['a'])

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
    ok('② 상태 배지에 폴더명·대상 부스', '🖨️ 스캔 감시중: GNS_스캔' in st['folderShown'] and '1번 부스' in st['who'], st)
    ok('② 연결 전 파일은 건너뜀(seen 1, 채점 0)', st['seen'] >= 1 and entry(page, 1)['photo'] is False and st['grades'] == 0, st)

    # 새 이미지 1장 → 1쪽만 + 2쪽 기다림
    page.evaluate("""(b64) => window.__FAKE.add('scan-001.jpg', b64, 'image/jpeg', Date.now())""", JPG1_B64)
    page.wait_for_function("() => !!window.__GNS_EXAM__.entry(1).photo", timeout=15000)
    page.wait_for_timeout(400)
    st = scan_state(page)
    e1 = entry(page, 1)
    toast = page.inner_text('#toast')
    ok('② 새 JPG 1장 → 1쪽 슬롯', e1['photo'] and not e1['photo2'], e1)
    ok('② 2쪽 기다리는 중 안내', '2쪽(뒷면) 스캔을 기다리는 중' in toast, toast)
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

    # 이미 1·2쪽이 차 있음 → 새 스캔은 조용히 무시(덮어쓰지 않음)
    before = page.evaluate("() => String(document.getElementById('photoImg1').src).length")
    page.evaluate("""(b64) => window.__FAKE.add('scan-003.jpg', b64, 'image/jpeg', Date.now() + 1000)""", JPG1_B64)
    page.wait_for_timeout(4000)
    after = page.evaluate("() => String(document.getElementById('photoImg1').src).length")
    toast = page.inner_text('#toast')
    st = scan_state(page)
    ok('② 1·2쪽이 차 있으면 덮어쓰지 않고 안내', before == after and st['grades'] == 1, (before, after, toast[:80]))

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
    ok('② 대상 부스를 2번으로 고정', st3['target'] == 2 and '2번 부스' in st3['who'], st3)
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
