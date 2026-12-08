#!/usr/bin/env python3
"""검수 시트(tools/avatar-sheet.html)를 PNG로 — 머리/표정/색/코스메틱/세트 한 장"""
import os, sys, threading, http.server, socketserver, functools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8834
OUT = sys.argv[1] if len(sys.argv) > 1 else '/workspace/downloads/avatar-expand-sheet.png'
class Q(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
srv = Q(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
ENV = {'LD_LIBRARY_PATH': '/workspace/tmp/deps/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/sysroot/usr/lib/x86_64-linux-gnu'}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/workspace/tmp/chrome/opt/google/chrome/chrome', env=ENV,
                          args=['--no-sandbox', '--disable-dev-shm-usage'])
    c = b.new_context(viewport={'width': 1560, 'height': 1000}, device_scale_factor=1, locale='ko-KR')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/tools/avatar-sheet.html' % PORT, wait_until='networkidle')
    pg.wait_for_timeout(3500)
    pg.screenshot(path=OUT, full_page=True)
    print('saved', OUT, 'errors', errs[:3])
    b.close()
