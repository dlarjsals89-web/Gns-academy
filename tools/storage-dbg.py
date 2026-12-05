import json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/Gns-academy'; PORT=8850
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
h=functools.partial(Q,directory=ROOT); socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
ENV={'LD_LIBRARY_PATH':'/workspace/work/chrome/libs/lib','VK_ICD_FILENAMES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json','VK_DRIVER_FILES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
STU={"app":"x","version":4,"students":[{"id":"s1","name":"김하늘","grade":"m2","conquest":{},"exams":[],"statuses":{},"avatar":{"hair":"bob","color":"#3C9BD8","acc":"cap"}}],"selected":"s1"}
W={"v":2,"byStudent":{"s1":{"v":2,"coins":500,"owned":{"newton":{"lv":2,"star":1}}}}}
base='http://127.0.0.1:%d/'%PORT
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],env=ENV)
    c=b.new_context(viewport={"width":1200,"height":800},locale='ko-KR')
    A=c.new_page()
    A.goto(base+'math-3d.html',wait_until='domcontentloaded')
    A.evaluate("""d=>{localStorage.clear();localStorage.setItem('gns-students-v1',JSON.stringify(d.s));localStorage.setItem('gns_shared_by_student_v1',JSON.stringify(d.w));localStorage.setItem('gns-active-student-v1','s1');}""",{"s":STU,"w":W})
    A.goto(base+'math-3d.html',wait_until='networkidle'); A.wait_for_timeout(1800)
    A.evaluate("()=>window.GNS_MAP.student('s1')"); A.wait_for_timeout(1200)
    print('before', A.evaluate("()=>window.GNS_MAP.students.list().map(s=>s.id)"))
    B=c.new_page(); B.goto(base+'coin-shop.html',wait_until='domcontentloaded')
    B.evaluate("""()=>{ const d=JSON.parse(localStorage.getItem('gns-students-v1'));
      d.students[0].avatar={hair:'bob',color:'#3C9BD8',acc:'cap',cos:['crown']};
      localStorage.setItem('gns-students-v1', JSON.stringify(d)); }""")
    A.wait_for_timeout(2500)
    print('after students', A.evaluate("()=>window.GNS_MAP.students.list().map(s=>s.id)"))
    print('after info.student', A.evaluate("()=>{const i=window.__GNS_WALK.info(); return [i.student, i.count];}"))
    print('ls selected', A.evaluate("()=>JSON.parse(localStorage.getItem('gns-students-v1')).selected"))
    print('active', A.evaluate("()=>localStorage.getItem('gns-active-student-v1')"))
    b.close()
