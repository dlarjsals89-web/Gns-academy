#!/usr/bin/env python3
"""📡 화면 꺼짐 송출(RelayService)의 Supabase 통신을 안드로이드 없이 그대로 시험한다.

  · 가짜 Supabase(gns_state 표)를 띄우고, 앱이 실제로 쓰는 RelayClient.java 를 javac 로 컴파일해
    프리뷰 올리기 → 읽기 → since(바뀐 것만) → 태블릿 ctl 읽기 → 고화질 촬영본 → 자리 분리 → 서버 없음
    순서로 왕복시킨다. (요청 헤더 apikey·Authorization·Prefer 와 on_conflict 도 함께 확인)
  · 필요: JDK 17+, 인터넷(org.json jar 1회 내려받기)

  실행: python3 tools/relay-client-check.py
"""
import json, os, shutil, socket, subprocess, tempfile, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'android-exam-kiosk/app/src/main/java/com/gnsacademy/examkiosk/RelayClient.java')
MATH = os.path.join(ROOT, 'android-exam-kiosk/app/src/main/java/com/gnsacademy/examkiosk/FrameMath.java')
PROBE = os.path.join(ROOT, 'android-exam-kiosk/ci/RelayClientProbe.java')
JAR = os.path.join(tempfile.gettempdir(), 'gns-json-20240303.jar')
JAR_URL = 'https://repo1.maven.org/maven2/org/json/json/20240303/json-20240303.jar'

res = []
def ok(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" :: " + str(detail) if detail != '' else ''))


# ------------------------------------------------- Supabase gns_state 흉내
DB, LOCK, SEEN = {}, threading.Lock(), []

class FakeSB(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,PATCH,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        rid = q.get('id', [None])[0]
        rid = rid[3:] if rid and rid.startswith('eq.') else None
        gt = q.get('updated_at', [None])[0]
        gt = gt[3:] if gt and gt.startswith('gt.') else None
        with LOCK:
            SEEN.append({'method': 'GET', 'path': u.path,
                         'apikey': self.headers.get('apikey'),
                         'auth': self.headers.get('Authorization'),
                         'rid': rid, 'gt': gt})
            rows = [r for r in DB.values() if (rid is None or r['id'] == rid)]
            if gt:
                rows = [r for r in rows if r['updated_at'] > gt]
            body = json.dumps([{'students': r['students'], 'updated_at': r['updated_at']} for r in rows]).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self._cors(); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        n = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(n).decode('utf-8') if n else '{}'
        try:
            doc = json.loads(raw)
        except Exception:
            doc = {}
        with LOCK:
            SEEN.append({'method': 'POST', 'path': u.path,
                         'query': urllib.parse.parse_qs(u.query),
                         'apikey': self.headers.get('apikey'),
                         'auth': self.headers.get('Authorization'),
                         'prefer': self.headers.get('Prefer'),
                         'body_keys': sorted(doc.keys()) if isinstance(doc, dict) else None})
            for it in (doc if isinstance(doc, list) else [doc]):
                rid = str(it.get('id') or '')
                if not rid:
                    continue
                DB[rid] = {'id': rid, 'students': it.get('students') or {},
                           'updated_at': it.get('updated_at') or time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())}
        self.send_response(201); self._cors(); self.end_headers(); self.wfile.write(b'')


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PORT = free_port()
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', PORT), FakeSB).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d' % PORT
KEY = 'test-anon-key'
time.sleep(0.3)

# 태블릿이 이미 보고 있고 촬영을 요청해 둔 상태 (exam-zone.html 의 rcamPutCtl 과 같은 모양)
with LOCK:
    DB['gns-remote-cam-1-ctl'] = {'id': 'gns-remote-cam-1-ctl',
                                 'students': {'v': 1, 'seat': 1, 'viewerPing': int(time.time() * 1000),
                                              'zoom': 1.7,
                                              'shoot': {'cmd': 'shoot', 'reqId': 'rviewer1', 'ts': int(time.time() * 1000)}},
                                 'updated_at': time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())}

# ------------------------------------------------- RelayClient.java 컴파일
if not os.path.exists(JAR):
    print('org.json 내려받는 중…')
    urllib.request.urlretrieve(JAR_URL, JAR)

work = tempfile.mkdtemp(prefix='gns-relay-')
pkg = os.path.join(work, 'com/gnsacademy/examkiosk')
os.makedirs(pkg)
shutil.copy(SRC, pkg)
shutil.copy(MATH, pkg)
shutil.copy(PROBE, pkg)
javac = os.path.join(os.environ.get('JAVA_HOME', ''), 'bin', 'javac') if os.environ.get('JAVA_HOME') else 'javac'
java = os.path.join(os.environ.get('JAVA_HOME', ''), 'bin', 'java') if os.environ.get('JAVA_HOME') else 'java'
cp = subprocess.run([javac, '-cp', JAR, '-d', os.path.join(work, 'out'),
                     os.path.join(pkg, 'RelayClient.java'), os.path.join(pkg, 'FrameMath.java'),
                     os.path.join(pkg, 'RelayClientProbe.java')],
                    capture_output=True, text=True)
ok('앱 코드(RelayClient) 컴파일', cp.returncode == 0, (cp.stderr or '')[:300])
if cp.returncode != 0:
    raise SystemExit(1)

run = subprocess.run([java, '-cp', os.path.join(work, 'out') + ':' + JAR,
                      'com.gnsacademy.examkiosk.RelayClientProbe', BASE, KEY],
                     capture_output=True, text=True, timeout=90)
print('--- probe ---')
print(run.stdout.strip())
lines = dict()
for ln in run.stdout.splitlines():
    if '=' in ln:
        k, v = ln.split('=', 1)
        lines[k] = v

def J(k):
    try:
        return json.loads(lines.get(k, 'null'))
    except Exception:
        return None

ok('프로브가 끝까지 실행', 'done' in run.stdout, (run.stderr or '')[:300])
ok('없는 행은 null', lines.get('ctl_empty') == 'null' if 'ctl_empty' in lines else None, lines.get('ctl_empty'))

pv = J('pv') or {}
pv_st = pv.get('students') or {}
ok('프리뷰 행을 올리고 그대로 읽음', pv_st.get('preview') == 'data:image/jpeg;base64,QUJD'
   and pv_st.get('zoom') == 1.5 and pv_st.get('camReady') is True, pv_st)
ok('since(마지막 updated_at) 이후로는 빈 응답', lines.get('pv_since_null') == 'true', lines.get('pv_since_null'))

ctl = (J('ctl') or {}).get('students') or {}
ok('태블릿 ctl 읽기 — viewerPing', isinstance(ctl.get('viewerPing'), int) and ctl['viewerPing'] > 0, ctl.get('viewerPing'))
ok('태블릿 ctl 읽기 — shoot.reqId', (ctl.get('shoot') or {}).get('reqId') == 'rviewer1', ctl.get('shoot'))
ok('태블릿 ctl 읽기 — zoom 1.7', ctl.get('zoom') == 1.7, ctl.get('zoom'))

shot = (J('shot') or {}).get('students') or {}
ok('고화질 촬영본 행 — img·reqId·shotTs', shot.get('img') == 'data:image/jpeg;base64,REVG'
   and shot.get('reqId') == 'rabc123' and shot.get('shotTs') == 1234567890999, shot)

seat2 = (J('seat2') or {}).get('students') or {}
ok('자리 2 는 자기 행에만 쓴다', seat2.get('preview') == 'data:image/jpeg;base64,SEVJ', seat2)
ok('자리 1 프리뷰는 그대로', lines.get('seat1_untouched') == 'data:image/jpeg;base64,QUJD', lines.get('seat1_untouched'))
ok('서버가 없으면 빨리 실패(매달리지 않음)', lines.get('err', 'none') != 'none', lines.get('err'))

with LOCK:
    posts = [s for s in SEEN if s['method'] == 'POST']
    gets = [s for s in SEEN if s['method'] == 'GET']
ok('POST 는 on_conflict=id 로 덮어쓰기', all('on_conflict' in (s.get('query') or {}) for s in posts) and posts,
   (posts[0] if posts else None))
ok('POST 헤더 Prefer=merge-duplicates', all('merge-duplicates' in (s.get('prefer') or '') for s in posts),
   (posts[0] or {}).get('prefer'))
ok('모든 요청에 apikey·Bearer 키', all(s.get('apikey') == KEY and s.get('auth') == 'Bearer ' + KEY for s in SEEN),
   (SEEN[0] if SEEN else None))
ok('GET 에 select=students,updated_at', all(s['path'].endswith('/rest/v1/gns_state') for s in gets) and gets,
   (gets[0] if gets else None))
ok('행 이름 규칙 gns-remote-cam-{자리}', sorted(r for r in DB if r.startswith('gns-remote-cam')) ==
   ['gns-remote-cam-1', 'gns-remote-cam-1-ctl', 'gns-remote-cam-1-pv', 'gns-remote-cam-2-pv'],
   sorted(DB.keys()))

# 프레임 계산 — 페이지(rcamGrab) 규칙을 그대로 파이썬으로 다시 계산해 비교한다
def page_math(sw, sh, z, maxw):
    cw, ch = int(sw / z + 0.5), int(sh / z + 0.5)
    cw, ch = max(8, min(sw, cw)), max(8, min(sh, ch))
    x, y = (sw - cw) // 2, (sh - ch) // 2
    sc = min(1.0, maxw / float(max(cw, ch)))
    return (x, y, cw, ch, max(2, int(cw * sc + 0.5)), max(2, int(ch * sc + 0.5)))

maths = [ln.split(':', 1)[1] for ln in run.stdout.splitlines() if ln.startswith('math:')]
ok('프레임 계산 5가지가 페이지와 같음', len(maths) == 5
   and all([int(v) for v in m.split(',')[4:]] == list(page_math(*[float(v) for v in m.split(',')[:4]][:3],
                                                               int(m.split(',')[3])))
           for m in maths), maths)

flips = [ln.split(':', 1)[1] for ln in run.stdout.splitlines() if ln.startswith('flip:')]
want_flips = ['0,0,0,0', '1,0,0,1', '0,1,1,1', '1,1,1,0']
ok('상하반전·180° 조합이 페이지 규칙과 같음', flips == want_flips, flips)

shutil.rmtree(work, ignore_errors=True)
print('---')
bad = [r for r in res if not r[1]]
print('총 %d · 통과 %d · 실패 %d' % (len(res), len(res) - len(bad), len(bad)))
for r in bad:
    print('FAIL ' + r[0] + ' :: ' + str(r[2]))
raise SystemExit(1 if bad else 0)
