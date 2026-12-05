import json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/Gns-academy'; PORT=8815
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
h=functools.partial(Q,directory=ROOT); socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
STU={"app":"x","version":4,"students":[{"id":"s1","name":"김하늘","grade":"m1","conquest":{},"exams":[],"statuses":{}}],"selected":"s1"}
W={"v":2,"byStudent":{"s1":{"v":2,"coins":100,"owned":{"newton":{"lv":2,"star":1}}}}}
ENV={'LD_LIBRARY_PATH':'/workspace/work/chrome/libs/lib','VK_ICD_FILENAMES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json','VK_DRIVER_FILES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],env=ENV)
    c=b.new_context(viewport={"width":1200,"height":800},locale='ko-KR'); pg=c.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/math-3d.html'%PORT,wait_until='domcontentloaded')
    pg.evaluate("""d=>{localStorage.clear();localStorage.setItem('gns-students-v1',JSON.stringify(d.s));localStorage.setItem('gns_shared_by_student_v1',JSON.stringify(d.w));localStorage.setItem('gns-active-student-v1','s1');}""",{"s":STU,"w":W})
    pg.goto('http://127.0.0.1:%d/math-3d.html'%PORT,wait_until='networkidle')
    pg.wait_for_timeout(1200); pg.evaluate("()=>window.GNS_MAP.student('s1')"); pg.wait_for_timeout(1000)
    pg.evaluate("()=>window.__GNS_WALK.rebuild()")
    print('pre', json.dumps(pg.evaluate("()=>window.__GNS_WALK.info()"),ensure_ascii=False)[:400])
    print('pre2', pg.evaluate("()=>[!!window.GNS_MAP.state.selected, window.GNS_MAP.view(), window.__GNS_WALK.info().count]"))
    print('step', json.dumps(pg.evaluate("()=>window.__GNS_WALK.step(60)"),ensure_ascii=False)[:400])
    print(json.dumps(pg.evaluate("()=>window.__GNS_WALK.step(120)"),ensure_ascii=False)[:600])
    print('errs',errs[:3])
    b.close()
