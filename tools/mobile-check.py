import os, json, functools, threading, socketserver, http.server
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/Gns-academy'; OUT='/workspace/downloads'; PORT=8845
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
h=functools.partial(Q,directory=ROOT); socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
ENV={'LD_LIBRARY_PATH':'/workspace/work/chrome/libs/lib','VK_ICD_FILENAMES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json','VK_DRIVER_FILES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
STU={"app":"x","version":4,"students":[{"id":"s1","name":"김하늘","grade":"m2","conquest":{"e4-place":{"c":True,"c2":True,"c3":True}},"exams":[],"statuses":{},"avatar":{"hair":"bob","color":"#3C9BD8","acc":"cap"}}],"selected":"s1"}
W={"v":2,"byStudent":{"s1":{"v":2,"coins":900,"owned":{"newton":{"lv":2,"star":1}},"cosmetics":{"owned":{"crown":True}}}}, "migrated":{}}
res=[]
def ok(n,c,d=''):
    res.append((n,bool(c),d)); print(('PASS ' if c else 'FAIL ')+n+(' :: '+str(d) if d else ''))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],env=ENV)
    c=b.new_context(viewport={"width":390,"height":844},locale='ko-KR',is_mobile=True,has_touch=True,device_scale_factor=2)
    pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('console',lambda m:errs.append('console: '+m.text) if m.type=='error' else None)
    base='http://127.0.0.1:%d/'%PORT
    pg.goto(base+'math-3d.html',wait_until='domcontentloaded')
    pg.evaluate("""d=>{localStorage.clear();sessionStorage.clear();localStorage.setItem('gns-students-v1',JSON.stringify(d.s));localStorage.setItem('gns_shared_by_student_v1',JSON.stringify(d.w));localStorage.setItem('gns-active-student-v1','s1');}""",{"s":STU,"w":W})
    pg.goto(base+'math-3d.html',wait_until='networkidle'); pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(OUT,'math3d-zigzag-mobile-local.png'))
    ov=pg.evaluate("()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})")
    ok('모바일: 가로 넘침 없음',ov['sw']<=ov['cw'],ov)
    ok('모바일: 다리 12개',len(pg.evaluate("()=>window.GNS_MAP.bridges()"))==12)
    pg.evaluate("()=>window.GNS_MAP.student('s1')"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUT,'math3d-zigzag-mobile-2.png'))
    pg.evaluate("()=>window.GNS_MAP.select('m3-quadfn')"); pg.wait_for_timeout(3000)
    fi=pg.evaluate("()=>window.GNS_MAP.focusInfo()")
    ok('모바일: 전체 체인',len(fi['set'])>20,{k:fi[k] for k in ('beams','arcs','labels')})
    ov2=pg.evaluate("()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})")
    ok('모바일: 체인 뷰 넘침 없음',ov2['sw']<=ov2['cw'],ov2)
    pg.screenshot(path=os.path.join(OUT,'math3d-chain-mobile.png'))
    ok('모바일: 콘솔 에러 0',len(errs)==0,errs[:4])
    b.close()
print('%d/%d pass'%(sum(1 for r in res if r[1]),len(res)))
