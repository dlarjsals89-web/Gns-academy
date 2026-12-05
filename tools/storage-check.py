import os, json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/Gns-academy'; PORT=8849; OUT='/workspace/downloads'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
h=functools.partial(Q,directory=ROOT); socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
ENV={'LD_LIBRARY_PATH':'/workspace/work/chrome/libs/lib','VK_ICD_FILENAMES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json','VK_DRIVER_FILES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
STU={"app":"x","version":4,"students":[{"id":"s1","name":"김하늘","grade":"m2","conquest":{},"exams":[],"statuses":{},"avatar":{"hair":"bob","color":"#3C9BD8","acc":"cap"}}],"selected":"s1"}
W={"v":2,"byStudent":{"s1":{"v":2,"coins":500,"owned":{"newton":{"lv":2,"star":1}}}},"migrated":{}}
res=[]
def ok(n,c,d=''):
    res.append((n,bool(c),d)); print(('PASS ' if c else 'FAIL ')+n+(' :: '+str(d) if d else ''))
base='http://127.0.0.1:%d/'%PORT
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],env=ENV)
    c=b.new_context(viewport={"width":1200,"height":800},locale='ko-KR')
    A=c.new_page(); errs=[]
    A.on('pageerror',lambda e:errs.append(str(e)))
    A.goto(base+'math-3d.html',wait_until='domcontentloaded')
    A.evaluate("""d=>{localStorage.clear();localStorage.setItem('gns-students-v1',JSON.stringify(d.s));localStorage.setItem('gns_shared_by_student_v1',JSON.stringify(d.w));localStorage.setItem('gns-active-student-v1','s1');}""",{"s":STU,"w":W})
    A.goto(base+'math-3d.html',wait_until='networkidle'); A.wait_for_timeout(2000)
    A.evaluate("()=>window.GNS_MAP.student('s1')"); A.wait_for_timeout(1500)
    A.evaluate("()=>window.__GNS_WALK.rebuild()"); A.wait_for_timeout(800)
    before=A.evaluate("()=>window.__GNS_WALK.info()")
    ok('처음: 산책 인원', before['count']>=3, [c2['kind'] for c2 in before['chars']])
    pet0 = [c2['name'] for c2 in before['chars'] if c2['kind']=='pet']
    ok('처음: 기본 펫(청룡)', pet0 == ['청룡'], pet0)

    # 다른 탭(코인 상점·펫 아지트)에서 펫을 샀다 → storage 이벤트
    B=c.new_page()
    B.goto(base+'coin-shop.html',wait_until='domcontentloaded')
    B.evaluate("""()=>{ const raw=JSON.parse(localStorage.getItem('gns_shared_by_student_v1'));
      raw.byStudent.s1.pet={species:'phoenix',lv:3,name:'주작',icon:'🐦‍🔥'};
      raw.byStudent.s1.coins=120;
      localStorage.setItem('gns_shared_by_student_v1', JSON.stringify(raw)); }""")
    A.wait_for_timeout(2200)
    after=A.evaluate("()=>window.__GNS_WALK.info()")
    pet1 = [c2['name'] for c2 in after['chars'] if c2['kind']=='pet']
    ok('다른 탭 펫 구매 → 새로고침 없이 주작으로 교체', pet1 == ['주작'], pet1)

    # 의상 변경(학생 명부)도 storage 이벤트로 반영
    B.evaluate("""()=>{ const d=JSON.parse(localStorage.getItem('gns-students-v1'));
      d.students[0].avatar={hair:'bob',color:'#3C9BD8',acc:'cap',cos:['crown']};
      localStorage.setItem('gns-students-v1', JSON.stringify(d)); }""")
    A.wait_for_timeout(2200)
    cos=A.evaluate("()=>window.__GNS_WALK.info().student.avatar.cos")
    ok('다른 탭 의상 변경 → avatar.cos 반영', cos==['crown'], cos)
    ok('콘솔 에러 0', len(errs)==0, errs[:3])
    A.screenshot(path=os.path.join(OUT,'math3d-storage-live-walk.png'))
    b.close()
print('%d/%d pass'%(sum(1 for r in res if r[1]),len(res)))
