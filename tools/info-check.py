import functools, threading, socketserver, http.server, json
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/Gns-academy'; PORT=8841
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
h=functools.partial(Q,directory=ROOT); socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
ENV={'LD_LIBRARY_PATH':'/workspace/work/chrome/libs/lib','VK_ICD_FILENAMES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json','VK_DRIVER_FILES':'/workspace/work/chrome/swiftshader/vk_swiftshader_icd.json'}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/workspace/work/chrome/chrome-linux/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],env=ENV)
    c=b.new_context(viewport={"width":1440,"height":900}); pg=c.new_page()
    pg.goto('http://127.0.0.1:%d/math-3d.html'%PORT,wait_until='networkidle'); pg.wait_for_timeout(2500)
    print('region', pg.evaluate("()=>window.GNS_MAP.info()"))
    pg.evaluate("()=>window.GNS_MAP.tier('e4')"); pg.wait_for_timeout(1500)
    print('city', pg.evaluate("()=>window.GNS_MAP.info()"))
    pg.evaluate("()=>window.GNS_MAP.tier('all')"); pg.wait_for_timeout(1000)
    pg.evaluate("()=>window.GNS_MAP.select('m3-quadfn')"); pg.wait_for_timeout(2500)
    print('chain', pg.evaluate("()=>window.GNS_MAP.info()"))
    b.close()
