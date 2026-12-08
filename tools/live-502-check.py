#!/usr/bin/env python3
"""배포된 라이브 사이트에서 502 자동 전환 실제 확인 (GitHub Pages)"""
import json, sys
from playwright.sync_api import sync_playwright

URL = "https://dlarjsals89-web.github.io/Gns-academy/exam-zone.html"
GRADE = {
    "score": 92, "passed": True, "confidence": 0.93, "summary": "라이브 확인",
    "correct_count": 12, "total_items": 13, "paper_code": "e34-num", "paper_title": "네 자리 수",
    "paper_stage": "개념", "paper_mismatch": False,
    "items": [{"no": 1, "ok": True, "points": 1, "max": 1, "student_answer": "2", "correct_answer": "2"}],
    "weak_points": [],
}
SET = {"apiKey": "TEST-KEY", "model": "gemini-3.5-flash", "sync": False, "server": True, "dual": False, "v2": True}
hits = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    c = b.new_context(viewport={"width": 1440, "height": 900}, locale='ko-KR')
    pg = c.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("""(() => {
      const d = %s;
      localStorage.clear();
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify(d));
      localStorage.setItem('gns-cloud-v1', JSON.stringify({v:1, url:'https://proj-test.supabase.co', key:'test-anon-key'}));
      localStorage.setItem('gns-exam-unit-v1', 'e34-num');
      sessionStorage.setItem('gns-admin-session', String(Date.now()));
    })();""" % json.dumps(SET))
    body = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(GRADE, ensure_ascii=False)}]}}]}, ensure_ascii=False)
    pg.route("https://generativelanguage.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body=body))
    def gw(route):
        hits.append(1)
        try: route.fulfill(status=502, content_type='application/json', body='{"error":"Bad Gateway"}')
        except Exception: pass
    pg.route("**/functions/v1/gns-grade", gw)
    pg.goto(URL + "?v=live502", wait_until='networkidle')
    pg.wait_for_timeout(800)
    ver = pg.evaluate("() => (document.documentElement.innerHTML.match(/gns-shell-\\d{4}-\\d{2}-\\d{2}-\\d+/) || ['none'])[0]")
    img = pg.evaluate("""() => { const c = document.createElement('canvas'); c.width = 60; c.height = 80; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0,0,60,80); x.fillStyle='#000'; x.fillText('1', 10, 40); return c.toDataURL('image/jpeg'); }""")
    pg.evaluate("(d) => window.__GNS_EXAM__.setPhoto(1, d, 'file', 1)", img)
    pg.evaluate("() => window.__GNS_EXAM__.runAI(1)")
    pg.wait_for_function("() => { const e = window.__GNS_EXAM__.entry(1); return !!e.result || !!e.lastError; }", timeout=45000)
    pg.wait_for_timeout(400)
    e = pg.evaluate("() => window.__GNS_EXAM__.entry(1)")
    sw = pg.evaluate("async () => { const r = await navigator.serviceWorker.getRegistration(); return r ? 'reg' : 'none'; }")
    print("PAGE_SW_TAG", ver)
    print("502_HITS", len(hits))
    print("SCORE", e['score'], "VIA", (e['result'] or {}).get('via'), "ERR", e['lastError'])
    print("PAGEERRORS", errs[:3])
    print("SW", sw)
    b.close()
ok = len(hits) >= 1 and e['score'] == 92 and (e['result'] or {}).get('via') == 'device'
print("LIVE_502_FALLBACK", "OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
