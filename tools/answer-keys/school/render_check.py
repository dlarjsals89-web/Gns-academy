#!/usr/bin/env python3
"""인쇄 화면(print-room.html)으로 실제 그려 보고 검사: 한 쪽 안에 들어가는지(넘침), 스크립트 오류, 그림 파일 저장.
  python3 render_check.py <unit> [회차 1~20 ...]   → /home/claude/work/school-out/png/<unit>-vNN-pK.png
회차를 안 주면 20회 모두 넘침 검사만 하고 1회차만 그림으로 저장한다."""
import json, os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.environ.get("SCHOOL_OUT", "/home/claude/work/school-out")
unit = sys.argv[1]
vs = [int(x) for x in sys.argv[2:]]
sheets = json.load(open(os.path.join(OUT, unit + "-sheets.json")))
src = open(os.path.join(ROOT, "print-room.html"), encoding="utf-8").read()
a = "  function renderExam(ex) {"
i = src.index(a); j = src.index("\n", i)
src = src[:j + 1] + "  window.__render = renderExam; window.__fit = fitV2;\n" + src[j + 1:]
src = src.replace('src="assets/', 'src="' + ROOT + '/assets/')
harness = os.path.join(OUT, "_harness_%d.html" % os.getpid())
open(harness, "w", encoding="utf-8").write(src)
os.makedirs(os.path.join(OUT, "png"), exist_ok=True)
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 900, "height": 1300})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda route: route.abort())
    pg.goto("file://" + harness)
    pg.wait_for_timeout(600)
    for idx, sh in enumerate(sheets):
        v = idx + 1
        over = pg.evaluate("""(ex)=>{ const d=document.getElementById('sheet'); d.style.display='block';
          [...document.body.children].forEach(c=>{if(!c.contains(d)) c.style.display='none'});
          d.innerHTML=window.__render(ex); try{window.__fit(d)}catch(e){}
          return [...d.querySelectorAll('.page')].map(pg=>[...pg.querySelectorAll('.v2cols .col')].some(c=>c.scrollHeight>c.clientHeight+1)) }""", sh)
        if any(over):
            bad += 1
            print("  ⚠ 넘침: %s 회차 %d (쪽 %s)" % (unit, v, [k + 1 for k, o in enumerate(over) if o]))
        if (vs and v in vs) or (not vs and v == 1):
            pg.wait_for_timeout(200)
            for k, el in enumerate(pg.query_selector_all("#sheet .page")):
                f = os.path.join(OUT, "png", "%s-v%02d-p%d.png" % (unit, v, k + 1))
                el.screenshot(path=f)
                print("  그림:", f)
    b.close()
os.remove(harness)
for e in errs:
    print("  ⚠ 스크립트 오류:", e)
print("검사 끝: %s · 넘친 회차 %d개 · 오류 %d개" % (unit, bad, len(errs)))
sys.exit(1 if bad or errs else 0)
