#!/usr/bin/env python3
"""⛶ 전체화면 버튼 — 8개 페이지 × PC(1440×900)·폰(390×844) 검증
   · 버튼 존재·보임 · 실제 마우스 클릭 → Fullscreen API 진입 → 라벨 '나가기' → 다시 클릭 → '전체화면'
   · 미지원 브라우저(메서드 없음)에서는 안내 토스트
   · 가로 넘침 0 · 콘솔 에러 0
"""
import os, sys, json, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8823

PAGES = ['math-3d.html', 'world.html', 'exam-zone.html', 'coin-shop.html',
         'battle-proto.html', 'defense-proto.html', 'pet-proto.html', 'shop-proto.html']

STU = {"app": "x", "version": 4,
       "students": [{"id": "s1", "name": "김하늘", "grade": "m2", "conquest": {}, "exams": [], "statuses": {},
                     "avatar": {"hair": "bob", "color": "#3C9BD8", "acc": "cap"}}],
       "selected": "s1"}
WAL = {"v": 2, "byStudent": {"s1": {"v": 2, "coins": 1800, "owned": {}}}}

STATE = """() => {
  const b = document.getElementById('fsBtn'); if (!b) return { no: 1 };
  const r = b.getBoundingClientRect();
  return { text: b.querySelector('.fs-txt').textContent, cls: b.className,
           fs: !!document.fullscreenElement,
           box: [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)],
           visible: r.width > 0 && r.height > 0,
           sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
           toast: (() => { const t = document.getElementById('fs-toast'); return t ? t.textContent : ''; })() };
}"""

res = []


def ok(name, cond, detail=''):
    res.append(bool(cond))
    print(('PASS ' if cond else 'FAIL ') + name + (' :: ' + str(detail) if detail else ''))


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    h.log_message = lambda *a, **k: None
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(('127.0.0.1', PORT), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def run():
    base = 'http://127.0.0.1:%d/' % PORT
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',
                              args=['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle',
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                    '--ignore-gpu-blocklist'],
                              env={'LD_LIBRARY_PATH': '/workspace/work/chrome/libs/lib',
                                   'VK_ICD_FILENAMES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json',
                                   'VK_DRIVER_FILES': '/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'})
        for w, h, tag in ((1440, 900, 'pc'), (390, 844, 'mobile')):
            c = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR')
            for page in PAGES:
                pg = c.new_page()
                errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
                pg.on('console', lambda m: errs.append(m.text[:140]) if m.type == 'error' else None)
                pg.goto(base + page, wait_until='domcontentloaded')
                pg.evaluate("""d => { localStorage.clear();
                    localStorage.setItem('gns-students-v1', JSON.stringify(d.s));
                    localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(d.w));
                    localStorage.setItem('gns-active-student-v1', 's1'); }""", {"s": STU, "w": WAL})
                pg.goto(base + page, wait_until='networkidle')
                pg.wait_for_timeout(2600 if page == 'math-3d.html' else 1400)
                # 프로토의 모드 선택창은 사용자가 닫는 것과 같게 치운다
                pg.evaluate("""() => { const mb = document.getElementById('modebox');
                    if (mb && getComputedStyle(mb).display !== 'none') mb.style.display = 'none';
                    const sh = document.querySelector('.sheet.on'); if (sh) sh.classList.remove('on'); }""")
                st = pg.evaluate(STATE)
                tag2 = tag + ' ' + page
                ok(tag2 + ': 버튼 존재·보임', not st.get('no') and st.get('visible'), st)
                ok(tag2 + ': 라벨 "전체화면"', st.get('text') == '전체화면', st.get('text'))
                ok(tag2 + ': 가로 넘침 없음', st['sw'] <= st['cw'], [st['sw'], st['cw']])
                # ① 실제 마우스 클릭 → 전체화면 진입
                pg.mouse.click(*st['box'])
                pg.wait_for_timeout(1300)
                s2 = pg.evaluate(STATE)
                ok(tag2 + ': 클릭 → 전체화면', s2['fs'], s2)
                ok(tag2 + ': 라벨 → "나가기"', s2['text'] == '나가기' and 'on' in s2['cls'], s2)
                # ② 다시 클릭 → 나가기
                pg.mouse.click(*s2['box'])
                pg.wait_for_timeout(1200)
                s3 = pg.evaluate(STATE)
                ok(tag2 + ': 다시 클릭 → 나가기', (not s3['fs']) and s3['text'] == '전체화면', s3)
                # ③ 미지원 브라우저 → 안내 토스트
                pg.evaluate("""() => {
                    ['requestFullscreen', 'webkitRequestFullscreen', 'msRequestFullscreen', 'mozRequestFullScreen']
                      .forEach(k => { try { delete Element.prototype[k]; } catch (e) {} }); }""")
                pg.mouse.click(*s3['box'])
                pg.wait_for_timeout(400)
                s4 = pg.evaluate(STATE)
                ok(tag2 + ': 미지원 → 안내 토스트', '지원하지 않아요' in (s4.get('toast') or ''), s4.get('toast'))
                ok(tag2 + ': 콘솔 에러 0', len(errs) == 0, errs[:3])
                pg.close()
            c.close()
        b.close()


serve()
run()
print('\n%d/%d pass' % (sum(res), len(res)))
