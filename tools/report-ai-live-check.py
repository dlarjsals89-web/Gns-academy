#!/usr/bin/env python3
"""🌐 라이브 배포 확인 — https://dlarjsals89-web.github.io/Gns-academy/report.html

배포된 화면에서 🤖 AI 분석 의견 · 📝 오답 맞춤 숙제지가 실제로 도는지 확인한다.
AI 응답은 가짜로 가로챈다(Gemini 호출만 목킹, 나머지는 진짜 배포본).

실행: python3 tools/report-ai-live-check.py
"""
import json

from playwright.sync_api import sync_playwright

URL = 'https://dlarjsals89-web.github.io/Gns-academy/report.html'
OUT = '/workspace/downloads/report-ai-homework-live.png'

HW = {"analysis": "가감법으로 두 식을 더할 때 부호를 놓치는 실수가 반복되었고, 일차부등식에서는 양변에 음수를 곱한 뒤 부등호를 바꾸지 않아 틀렸습니다.",
      "focus": "중2 · 일차부등식, 연립일차방정식",
      "items": [{"no": i + 1, "unit": "일차부등식", "concept": "부등식의 성질",
                 "prompt": "다음 부등식의 해를 구하시오.\n3x - 5 > 7", "answer": "x > 4", "solution": "3x > 12 이므로 x > 4."} for i in range(8)]}


def gem(t):
    return json.dumps({"candidates": [{"content": {"parts": [{"text": t}]}}]}, ensure_ascii=False)


with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    c = b.new_context(viewport={'width': 1280, 'height': 900}, locale='ko-KR')
    pg = c.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("""(() => {
      sessionStorage.setItem('gns-admin-session', String(Date.now()));
      localStorage.clear();
      localStorage.setItem('gns-students-v1', JSON.stringify({students:[{id:'lv1',name:'김서연',grade:'m2'}],selected:'lv1'}));
      localStorage.setItem('gns-exams-v1', JSON.stringify({records:[
        {studentId:'lv1',unit:'m2-sys',stage:'calc',score:74,pass:false,at:1794128400000,wrong:['2','5'],weak_points:['가감법 소거']},
        {studentId:'lv1',unit:'m2-ineq',stage:'concept',score:62,pass:false,at:1794733200000,wrong:['1','8'],weak_points:['부등호 방향']}]}));
      localStorage.setItem('gns-exam-settings-v1', JSON.stringify({apiKey:'TESTKEY',model:'gemini-3.5-flash'}));
    })();""")
    pg.route('**/generativelanguage.googleapis.com/**',
             lambda r: r.fulfill(status=200, content_type='application/json',
                                 body=gem(json.dumps(HW, ensure_ascii=False) if '오답 맞춤 숙제' in (r.request.post_data or '') else
                                          '① 잘하고 있습니다.\n② 가감법 소거에서 틀렸습니다.\n③ 부호 규칙을 다시 확인하겠습니다.')))
    resp = pg.goto(URL, wait_until='networkidle')
    print('HTTP', resp.status)
    pg.wait_for_timeout(700)
    print('PIN 잠금 통과:', pg.evaluate("() => getComputedStyle(document.getElementById('rgate')).display") == 'none')
    print('AI 상태:', pg.inner_text('#aiStat'))
    pg.click('nav button[data-t="rep"]')
    pg.fill('#pA', '2026-11-01')
    pg.fill('#pB', '2026-12-08')
    pg.click('#pAi')
    pg.wait_for_function("() => !document.getElementById('pAi').disabled", timeout=20000)
    print('AI 의견 문단:', pg.input_value('#pC').count('①'))
    pg.click('#hGo')
    pg.wait_for_function("() => document.getElementById('hwSheet').classList.contains('has')", timeout=20000)
    pg.wait_for_timeout(600)
    print('숙제 문항:', pg.eval_on_selector_all('#hwSheet .hwq', 'a => a.length'),
          '· 정답:', pg.eval_on_selector_all('#hwSheet .hwans li', 'a => a.length'))
    pg.click('#pGo')
    pg.wait_for_timeout(300)
    pg.screenshot(path=OUT, full_page=True)
    print('스크린샷:', OUT)
    print('오류:', errs)
    b.close()
