#!/usr/bin/env python3
"""GNS 학생 3D 4종 — 3D 생성 도구 결과물 → 사이트용 10관절 GLB 만들기.

입력(생성 GLB — 2026-12-20 에 3D 생성 도구로 뽑은 결과, TRELLIS_WORK 폴더 기준):
  boy1 : TRELLIS.2-4B (MIT)                     out/boy1_t2.glb    앞 +Z, 96k tris
  boy2 : trellis-community/TRELLIS (MIT)        out/boy2/boy2.glb  앞 +Z, 2.6k tris
  girl1: TRELLIS.2-4B (MIT)                     out/girl1_t2.glb   앞 +Z, 99k tris
  girl2: Cq79/stable-fast-3d (Stability AI Community License) sf3d/girl2.glb  앞 -Z, 14k tris
  (Hunyuan3D 계열은 라이선스상 한국 제외라 쓰지 않는다. Meshy 무료는 CC BY 4.0 의무라 쓰지 않는다.)
출력: $TRELLIS_WORK/final/student-<name>.glb  →  assets/models/ 로 복사해 배포
  · 키 1.0 · 발 y=0 · 가운데 x=0 · 앞 +Z  (기존 절차적 모델과 같은 좌표계)
  · 10관절 스키닝 (body·head·armL·elbowL·armR·elbowR·legL·kneeL·legR·kneeR)
    — 팔 가중치는 팔 뼈대 선분까지 3D 거리, 다리는 y_cut 아래 + 치마 껍질은 몸통에 남김
  · TEXCOORD_1.x = 1 : 옷 색(avatar.color)으로 물들일 겉옷 꼭짓점 (몸통·소매 구역 기반 마스크)
  · 재질 StuBody: baseColorTexture(2048 JPEG q92) 하나, roughness 0.9 / metalness 0
  · 텍스처 보존 감면(pymeshlab quadric-edge-collapse-with-texture, target>0 일 때)은 얼굴이
    뭉개져 이번 모델들은 target=0(감면 없음)으로 두었다.
"""
import io, json, os, struct, sys, math, subprocess, tempfile
import numpy as np
from PIL import Image

ROOT = os.environ.get('TRELLIS_WORK', '/workspace/trellis-work')
FINAL = os.path.join(ROOT, 'final')
TMP = os.path.join(ROOT, 'tmp_proc')

COMP = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
ORDER = ['body', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'legR', 'kneeR']
PARENT = {'body': None, 'head': 'body', 'armL': 'body', 'elbowL': 'armL', 'armR': 'body',
          'elbowR': 'armR', 'legL': 'body', 'kneeL': 'legL', 'legR': 'body', 'kneeR': 'legR'}
# 기존 절차적 v7 모델과 같은 관절 위치 (키 1.0 · 발 y=0 · 앞 +Z)
J = {
    'body': (0.0, 0.430, 0.0),
    'head': (0.0, 0.700, 0.004),
    'armL': (-0.120, 0.648, 0.0), 'elbowL': (-0.176, 0.540, 0.006),
    'armR': (0.120, 0.648, 0.0), 'elbowR': (0.176, 0.540, 0.006),
    'legL': (-0.050, 0.415, 0.0), 'kneeL': (-0.053, 0.215, 0.004),
    'legR': (0.050, 0.415, 0.0), 'kneeR': (0.053, 0.215, 0.004),
}

# 모델별 설정: 입력 파일, 앞면 방향(+1: +Z, -1: -Z → 180도 회전), 감면 목표 삼각형 수, 겉옷 색 팔레트(시안 기준)
MODELS = {
    'boy1': dict(src=os.path.join(ROOT, 'out/boy1_t2.glb'), flip=False, target=0, ycut=0.335,
                 tint=['#7FC6B6', '#5FA796', '#89CCBE', '#3B5C7A'], tint_tol=0.14),
    'boy2': dict(src=os.path.join(ROOT, 'out/boy2/boy2.glb'), flip=False, target=0, ycut=0.400,
                 tint=['#CDB294', '#D4BA9B', '#D0B69B', '#B49A7C', '#DCC7AA'], tint_tol=0.12),
    'girl1': dict(src=os.path.join(ROOT, 'out/girl1_t2.glb'), flip=False, target=0, ycut=0.305,
                  tint=['#F3E8D3', '#F8F0E0', '#E68475', '#F2A79A'], tint_tol=0.11),
    'girl2': dict(src=os.path.join(ROOT, 'sf3d/girl2.glb'), flip=True, target=0, ycut=0.285,
                  tint=['#BBA5CF', '#A28CB8'], tint_tol=0.14),
}


# ----------------------------------------------------------------------------- GLB io
def read_glb(path):
    d = open(path, 'rb').read()
    magic, ver, length = struct.unpack('<III', d[:12])
    assert magic == 0x46546C67
    off = 12
    js, bin_ = None, b''
    while off < length:
        clen, ctype = struct.unpack('<II', d[off:off + 8])
        chunk = d[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode('utf-8'))
        elif ctype == 0x004E4942:
            bin_ = chunk
        off += 8 + clen
    return js, bytearray(bin_)


def write_glb(path, js, bin_):
    jb = json.dumps(js, separators=(',', ':')).encode('utf-8')
    jb += b' ' * ((4 - len(jb) % 4) % 4)
    bb = bytes(bin_) + b'\x00' * ((4 - len(bin_) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(jb), 0x4E4F534A))
        f.write(jb)
        f.write(struct.pack('<II', len(bb), 0x004E4942))
        f.write(bb)


def acc(js, bin_, idx):
    a = js['accessors'][idx]
    bv = js['bufferViews'][a['bufferView']]
    n = NCOMP[a['type']]
    fmt, size = COMP[a['componentType']]
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride') or (n * size)
    cnt = a['count']
    if stride == n * size and a['componentType'] == 5126:
        out = np.frombuffer(bin_, dtype='<f4', count=cnt * n, offset=start).reshape(cnt, n).astype(np.float64)
    elif stride == n * size:
        dt = {5120: '<i1', 5121: '<u1', 5122: '<i2', 5123: '<u2', 5125: '<u4'}[a['componentType']]
        out = np.frombuffer(bin_, dtype=dt, count=cnt * n, offset=start).reshape(cnt, n).astype(np.float64)
    else:
        out = np.zeros((cnt, n), dtype=np.float64)
        for i in range(cnt):
            out[i] = struct.unpack_from('<' + fmt * n, bin_, start + i * stride)
    if a.get('normalized'):
        dt = a['componentType']
        if dt == 5121: out /= 255.0
        elif dt == 5123: out /= 65535.0
    return out[:, 0] if n == 1 else out


def add_acc(js, bin_, arr, ctype, atype, target=None, minmax=False, normalized=False):
    arr = np.asarray(arr)
    if arr.ndim == 1:
        arr = arr[:, None]
    fmt, size = COMP[ctype]
    if ctype in (5126,):
        data = arr.astype('<f4').tobytes()
    elif ctype == 5125:
        data = arr.astype('<u4').tobytes()
    elif ctype == 5123:
        data = arr.astype('<u2').tobytes()
    elif ctype == 5121:
        data = arr.astype('<u1').tobytes()
    else:
        data = b''.join(struct.pack('<' + fmt * arr.shape[1], *row) for row in arr.tolist())
    while len(bin_) % 4:
        bin_.append(0)
    bv = {'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(data)}
    if target:
        bv['target'] = target
    bin_.extend(data)
    js['bufferViews'].append(bv)
    a = {'bufferView': len(js['bufferViews']) - 1, 'componentType': ctype,
         'count': int(arr.shape[0]), 'type': atype}
    if normalized:
        a['normalized'] = True
    if minmax:
        a['min'] = [float(x) for x in arr.min(0)]
        a['max'] = [float(x) for x in arr.max(0)]
    js['accessors'].append(a)
    js['buffers'][0]['byteLength'] = len(bin_)
    return len(js['accessors']) - 1


def read_mesh(path):
    js, bin_ = read_glb(path)
    prim = js['meshes'][0]['primitives'][0]
    P = acc(js, bin_, prim['attributes']['POSITION'])
    UV = acc(js, bin_, prim['attributes']['TEXCOORD_0'])
    N = acc(js, bin_, prim['attributes']['NORMAL']) if 'NORMAL' in prim['attributes'] else None
    F = acc(js, bin_, prim['indices']).astype(np.int64).reshape(-1, 3) if 'indices' in prim else np.arange(len(P)).reshape(-1, 3)
    img = None
    for mat in js.get('materials', []):
        pbr = mat.get('pbrMetallicRoughness', {})
        bct = pbr.get('baseColorTexture')
        if bct is not None:
            tex = js['textures'][bct['index']]
            src = tex.get('source')
            if src is None:
                for ext in tex.get('extensions', {}).values():
                    if isinstance(ext, dict) and 'source' in ext:
                        src = ext['source']
            im = js['images'][src]
            bv = js['bufferViews'][im['bufferView']]
            data = bytes(bin_[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])
            img = Image.open(io.BytesIO(data)).convert('RGB')
            break
    return P, UV, N, F, img


def write_plain_glb(path, P, F, UV, img_png, normal=None):
    """단일 메시 GLB (pymeshlab 입력용 / 표준 재질)."""
    js = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [], 'meshes': [],
          'materials': [], 'textures': [], 'images': [], 'samplers': [], 'accessors': [], 'bufferViews': [], 'buffers': [{'byteLength': 0}]}
    bin_ = bytearray()
    attrs = {'POSITION': add_acc(js, bin_, P, 5126, 'VEC3', 34962, minmax=True),
             'TEXCOORD_0': add_acc(js, bin_, UV, 5126, 'VEC2', 34962)}
    if normal is not None:
        attrs['NORMAL'] = add_acc(js, bin_, normal, 5126, 'VEC3', 34962)
    idx = add_acc(js, bin_, F.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963)
    # texture
    while len(bin_) % 4: bin_.append(0)
    js['bufferViews'].append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(img_png)})
    bin_.extend(img_png)
    js['images'].append({'bufferView': len(js['bufferViews']) - 1, 'mimeType': 'image/png'})
    js['samplers'].append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497})
    js['textures'].append({'source': 0, 'sampler': 0})
    js['materials'].append({'name': 'StuBody', 'doubleSided': True,
                            'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'baseColorFactor': [1, 1, 1, 1],
                                                     'metallicFactor': 0.0, 'roughnessFactor': 0.9}})
    js['meshes'].append({'name': 'geometry_0', 'primitives': [{'attributes': attrs, 'indices': idx, 'material': 0}]})
    js['nodes'].append({'name': 'geometry_0', 'mesh': 0})
    js['buffers'][0]['byteLength'] = len(bin_)
    write_glb(path, js, bin_)


# ----------------------------------------------------------------------------- pymeshlab 감면
PYMESHLAB_ENV = dict(os.environ, LD_LIBRARY_PATH='/workspace/trellis-work/glshim')


def decimate(P, F, UV, img, target_faces, tag):
    """텍스처 좌표를 보존하는 쿼드릭 감면 (pymeshlab, 별도 프로세스)."""
    os.makedirs(TMP, exist_ok=True)
    src_glb = os.path.join(TMP, tag + '_in.glb')
    buf = io.BytesIO(); img.save(buf, 'PNG')
    write_plain_glb(src_glb, P, F, UV, buf.getvalue())
    out_obj = os.path.join(TMP, tag + '_out.obj')
    code = f'''
import pymeshlab as ml
ms = ml.MeshSet()
ms.load_new_mesh({src_glb!r})
ms.meshing_decimation_quadric_edge_collapse_with_texture(
    targetfacenum={int(target_faces)}, qualitythr=0.3, extratcoordw=1.0, preserveboundary=False,
    boundaryweight=1.0, optimalplacement=True, preservenormal=True, planarquadric=True)
ms.save_current_mesh({out_obj!r}, save_textures=False)
print("decimated faces", ms.current_mesh().face_number())
'''
    r = subprocess.run([sys.executable, '-c', code], env=PYMESHLAB_ENV, capture_output=True, text=True)
    print(r.stdout.strip()[-200:], r.stderr.strip()[-300:] if r.returncode else '')
    if r.returncode != 0:
        raise SystemExit('pymeshlab fail')
    V, VT, Fw = parse_obj(out_obj)
    Fw_idx = np.array([[c[0] for c in tri] for tri in Fw], dtype=np.int64)
    Nw = smooth_normals(V, Fw_idx)
    newV, F, newUV, orig = obj_to_split(V, VT, Fw)
    return newV, F, newUV, Nw[orig]


def parse_obj(path):
    V, VT, F = [], [], []
    for line in open(path, 'r', errors='ignore'):
        if line.startswith('v '):
            V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('vt '):
            VT.append([float(x) for x in line.split()[1:3]])
        elif line.startswith('f '):
            corner = []
            for tok in line.split()[1:]:
                p = tok.split('/')
                v = int(p[0]); vt = int(p[1]) if len(p) > 1 and p[1] else 0
                if v < 0: v = len(V) + v
                if vt < 0: vt = len(VT) + vt
                corner.append((v - 1, vt - 1))
            # fan triangulate
            for k in range(1, len(corner) - 1):
                F.append([corner[0], corner[k], corner[k + 1]])
    return np.array(V, dtype=np.float64), np.array(VT, dtype=np.float64), F


def obj_to_split(V, VT, Fw):
    """(정점, vt) 쌍마다 새 꼭짓점으로 나눠 glTF 처럼 만든다. UV의 v 는 OBJ(아래가 0) → glTF(위가 0) 로 뒤집는다."""
    key = {}
    nv = []
    newV, newUV, newOrig = [], [], []
    F = np.zeros((len(Fw), 3), dtype=np.int64)
    for fi, tri in enumerate(Fw):
        for ci, (vi, vti) in enumerate(tri):
            k = (vi, vti)
            if k not in key:
                key[k] = len(newV)
                newV.append(V[vi]); newUV.append([VT[vti][0], 1.0 - VT[vti][1]]); newOrig.append(vi)
            F[fi, ci] = key[k]
    return np.array(newV), F, np.array(newUV), np.array(newOrig)


def smooth_normals(V, F):
    tri = V[F]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    l = np.linalg.norm(N, axis=1, keepdims=True); l[l == 0] = 1
    return N / l


# ----------------------------------------------------------------------------- 정규화 · 분석
def normalize(P, N, flip):
    if flip:
        P = P * np.array([-1.0, 1.0, -1.0])
        if N is not None:
            N = N * np.array([-1.0, 1.0, -1.0])
    mn, mx = P.min(0), P.max(0)
    H = mx[1] - mn[1]
    s = 1.0 / H
    cx = (mn[0] + mx[0]) / 2; cz = (mn[2] + mx[2]) / 2
    P = (P - np.array([cx, mn[1], cz])) * s
    if N is not None:
        N = N / np.linalg.norm(N, axis=1, keepdims=True)
    return P, N


def find_ycut(P, F):
    """다리 사이가 갈라지는 높이(치마 밑단·바지 가랑이) — x=0 을 가로지르는 면이 사라지는 y."""
    tri = P[F]
    cx = tri[:, :, 0]
    bridge = (cx.min(1) < -0.012) & (cx.max(1) > 0.012)
    y = tri[:, :, 1].mean(1)
    sel = bridge & (y > 0.12) & (y < 0.43)
    if not sel.any():
        return 0.33
    ys = np.sort(y[sel])
    # 2% 분위수 (작은 구멍·이음새 무시)
    return float(np.percentile(ys, 2))


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def find_arm_low(P):
    """손끝이 내려온 가장 낮은 y (|x|>0.18, 발 제외)."""
    sel = (np.abs(P[:, 0]) > 0.18) & (P[:, 1] > 0.12)
    return float(P[sel, 1].min()) if sel.any() else 0.35


def build_weights(P, y_cut, arm_low=0.35):
    """A-포즈 기준: 머리·팔(어깨→팔꿈치→손)·다리(무릎 포함)·몸통."""
    N = len(P)
    W = np.zeros((N, len(ORDER)))
    ix = {n: i for i, n in enumerate(ORDER)}
    x = P[:, 0]; y = P[:, 1]
    side = np.where(x < 0, 'L', 'R')
    ax = np.abs(x)
    th = smoothstep((y - 0.655) / 0.060)                      # 0.655→0 , 0.715→1  머리
    # 팔 — 팔 뼈대 선분(어깨→팔꿈치→손목→손끝)까지 거리 vs 몸통 타원 표면까지 거리
    z = P[:, 2]
    segs = [((0.120, 0.648), (0.176, 0.540)), ((0.176, 0.540), (0.234, 0.452)), ((0.234, 0.452), (0.262, 0.392))]
    d_arm = np.full(N, 9.0)
    px = ax; py = y
    for (ax0, ay0), (ax1, ay1) in segs:
        vx, vy = ax1 - ax0, ay1 - ay0
        L2 = vx * vx + vy * vy
        t = np.clip(((px - ax0) * vx + (py - ay0) * vy) / L2, 0.0, 1.0)
        d = np.sqrt((px - (ax0 + t * vx)) ** 2 + (py - (ay0 + t * vy)) ** 2)
        d_arm = np.minimum(d_arm, d)
    rx = 0.105
    rz = np.where(z < 0.01, 0.155, 0.075)   # 뒤쪽은 책가방까지 몸통으로 본다
    d_torso = (np.sqrt((ax / rx) ** 2 + (z / rz) ** 2) - 1.0) * 0.088
    ta = smoothstep((d_torso - d_arm) / 0.035) * smoothstep((0.672 - y) / 0.028) * smoothstep((y - (arm_low - 0.015)) / 0.030) * (1 - th)
    # 다리 — y_cut 아래. 단, 치마 밑단 높이에서는 몸 가운데에 가까운 다리만 잡고 치마 껍질은 몸통에 둔다
    r = np.sqrt(x * x + ((z - 0.004) / 0.85) ** 2)
    radial_ok = 1 - smoothstep((y - 0.235) / 0.050) * (1 - smoothstep((0.104 - r) / 0.022))
    tl = smoothstep((y_cut - y) / 0.045) * radial_ok * (1 - th) * (1 - ta)
    we = smoothstep(((0.540 + 0.030) - y) / 0.060)             # 0.57 위 = 위팔(arm), 0.51 아래 = 팔꿈치(elbow)
    wk = smoothstep(((0.215 + 0.028) - y) / 0.056)             # 0.243 위 = 넓적다리(leg), 0.187 아래 = 무릎(knee)
    arm_avail = 1 - th
    arm_w = arm_avail * ta
    leg_w = arm_avail * (1 - ta) * tl
    w_head = th
    w_arm = arm_w * (1 - we)
    w_elb = arm_w * we
    w_leg = leg_w * (1 - wk)
    w_knee = leg_w * wk
    w_body = 1 - w_head - arm_w - leg_w
    for i in range(N):
        s = side[i]
        row = {ix['head']: w_head[i], ix['arm' + s]: w_arm[i], ix['elbow' + s]: w_elb[i],
               ix['leg' + s]: w_leg[i], ix['knee' + s]: w_knee[i], ix['body']: max(0.0, w_body[i])}
        tot = sum(row.values())
        if tot <= 1e-6:
            W[i, ix['body']] = 1.0
        else:
            for k, v in row.items():
                W[i, k] = max(0.0, v) / tot
    # 상위 4개만 남기고 정규화
    idx = np.argsort(-W, axis=1)[:, :4]
    rows = np.arange(N)[:, None]
    Jt = idx.astype(np.uint16)
    Wt = W[rows, idx]
    s = Wt.sum(axis=1, keepdims=True); s[s <= 0] = 1
    Wt = Wt / s
    return Jt, Wt


def sample_tex(img, UV):
    """꼭짓점별 텍스처 색 (glTF UV: v=0 이 위)."""
    T = np.asarray(img, dtype=np.float32) / 255.0
    H, W, _ = T.shape
    u = UV[:, 0] % 1.0; v = UV[:, 1] % 1.0
    tx = np.clip(u * (W - 1), 0, W - 1).astype(np.int32)
    ty = np.clip(v * (H - 1), 0, H - 1).astype(np.int32)
    return T[ty, tx]


def hex_rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def build_tint_mask(P, UV, img, name):
    """겉옷 꼭짓점 표시 (TEXCOORD_1.x = 1) — 몸통·소매의 겉옷 구역을 기하학으로 정하고,
    앞가운데 셔츠/넥타이와 흰 셔츠·벨트 같은 부분만 색으로 걸러 낸다."""
    C = sample_tex(img, UV)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    lum = 0.299 * C[:, 0] + 0.587 * C[:, 1] + 0.114 * C[:, 2]
    mx = C.max(1); mn = C.min(1)
    sat = (mx - mn) / np.maximum(1e-6, mx)
    torso = (y > 0.425) & (y < 0.668) & (ax < 0.16)
    arm_y = {'boy1': 0.462, 'boy2': 0.462, 'girl1': 0.452, 'girl2': 0.452}[name]
    arms = (ax > 0.112) & (y > arm_y) & (y < 0.668)
    if name == 'boy2':
        # 조끼: 몸통만 (소매는 흰 셔츠) · 앞가운데 넥타이/셔츠 V 제외
        strip = (ax < 0.022) & (z > 0.02) & (y > 0.44)
        V = (ax < 0.058 * np.clip((y - 0.560) / 0.105, 0, 1) + 0.004) & (z > 0.02) & (y > 0.560)
        reg = torso & (~strip) & (~V)
        guard = ~((lum > 0.74) & (sat < 0.22))
    elif name == 'girl1':
        # 야상 점퍼: 크림 몸판 + 주황 소매. 앞가운데 흰 셔츠 띠만 제외
        strip = (ax < 0.036) & (z > 0.02) & (~arms)
        reg = (torso & (~strip)) | arms
        guard = np.ones_like(reg)
    elif name == 'girl2':
        # 라일락 가디건: 몸통 + 소매. 앞가운데 흰 셔츠·리본 제외
        strip = (ax < 0.036) & (z > 0.02) & (~arms)
        reg = (torso & (~strip)) | arms
        guard = ~((lum > 0.93) & (sat < 0.08))
    else:
        # boy1: 민트·네이비 블록 점퍼 (몸통+소매). 앞가운데 흰 티 셔츠 띠 제외
        strip = (ax < 0.034) & (z > 0.02) & (~arms)
        reg = (torso & (~strip)) | arms
        guard = ~((lum > 0.78) & (sat < 0.20))
    return (reg & guard).astype(np.float64)


# ----------------------------------------------------------------------------- 최종 GLB 쓰기
def write_student_glb(path, P, N, UV, UV2, F, Jt, Wt, img_data, mime='image/png'):
    js = {'asset': {'version': '2.0', 'generator': 'Gns-academy student3d build (rigged)'},
          'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'materials': [], 'textures': [],
          'images': [], 'samplers': [], 'accessors': [], 'bufferViews': [], 'buffers': [{'byteLength': 0}], 'skins': []}
    bin_ = bytearray()
    attrs = {'POSITION': add_acc(js, bin_, P, 5126, 'VEC3', 34962, minmax=True),
             'NORMAL': add_acc(js, bin_, N, 5126, 'VEC3', 34962),
             'TEXCOORD_0': add_acc(js, bin_, UV, 5126, 'VEC2', 34962),
             'TEXCOORD_1': add_acc(js, bin_, UV2, 5126, 'VEC2', 34962),
             'JOINTS_0': add_acc(js, bin_, Jt, 5123, 'VEC4', 34962),
             'WEIGHTS_0': add_acc(js, bin_, (np.round(Wt / Wt.sum(axis=1, keepdims=True) * 255.0)).astype(np.uint8), 5121, 'VEC4', 34962, normalized=True)}
    if len(P) < 65536:
        idx = add_acc(js, bin_, F.reshape(-1).astype(np.uint16), 5123, 'SCALAR', 34963)
    else:
        idx = add_acc(js, bin_, F.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963)
    while len(bin_) % 4: bin_.append(0)
    js['bufferViews'].append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(img_data)})
    bin_.extend(img_data)
    js['images'].append({'bufferView': len(js['bufferViews']) - 1, 'mimeType': mime})
    js['samplers'].append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497})
    js['textures'].append({'source': 0, 'sampler': 0})
    js['materials'].append({'name': 'StuBody', 'doubleSided': True,
                            'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'baseColorFactor': [1, 1, 1, 1],
                                                     'metallicFactor': 0.0, 'roughnessFactor': 0.9}})
    js['meshes'].append({'name': 'StudentBodyMesh', 'primitives': [{'attributes': attrs, 'indices': idx, 'material': 0}]})
    # 뼈대 (Armature → body → …), 메시 노드
    bidx = {}
    for n in ORDER:
        bidx[n] = len(js['nodes'])
        js['nodes'].append({'name': n})
    for n in ORDER:
        p = PARENT[n]
        if p is None:
            continue
        jn, jp = J[n], J[p]
        js['nodes'][bidx[n]]['translation'] = [float(jn[0] - jp[0]), float(jn[1] - jp[1]), float(jn[2] - jp[2])]
        js['nodes'][bidx[p]].setdefault('children', []).append(bidx[n])
    js['nodes'][bidx['body']]['translation'] = [float(J['body'][0]), float(J['body'][1]), float(J['body'][2])]
    arm_idx = len(js['nodes']); js['nodes'].append({'name': 'Armature', 'children': [bidx['body']]})
    mesh_idx = len(js['nodes']); js['nodes'].append({'name': 'StudentBody', 'mesh': 0, 'skin': 0})
    js['scenes'][0]['nodes'] = [arm_idx, mesh_idx]
    ibm = np.zeros((len(ORDER), 16), dtype=np.float32)
    for i, n in enumerate(ORDER):
        m = np.eye(4); m[0, 3] = -J[n][0]; m[1, 3] = -J[n][1]; m[2, 3] = -J[n][2]
        ibm[i] = m.flatten(order='F')
    ibm_acc = add_acc(js, bin_, ibm, 5126, 'MAT4')
    js['skins'].append({'inverseBindMatrices': ibm_acc, 'joints': [bidx[n] for n in ORDER], 'skeleton': bidx['body'], 'name': 'rig'})
    js['buffers'][0]['byteLength'] = len(bin_)
    write_glb(path, js, bin_)


# ----------------------------------------------------------------------------- main
def process(name, cfg):
    print('=== ' + name)
    P, UV, N, F, img = read_mesh(cfg['src'])
    print('  src: %d verts %d tris, tex %s, normal %s' % (len(P), len(F), img.size if img else None, N is not None))
    P, N = normalize(P, N, cfg['flip'])
    ycut = cfg.get('ycut') or find_ycut(P, F)
    print('  y_cut = %.3f' % ycut)
    if cfg['target'] and len(F) > cfg['target']:
        P, F, UV, N = decimate(P, F, UV, img, cfg['target'], name)
        # UV v 방향 확인: 머리 꼭대기(최대 y) 꼭짓점의 텍스처 색이 머리카락(어두운) 인지
        C = sample_tex(img, UV)
        top = np.argsort(-P[:, 1])[:30]
        print('  after decimate: %d verts %d tris; top-of-head rgb(mean)=%s' % (len(P), len(F), np.round(C[top].mean(0), 2)))
    else:
        if N is None:
            N = smooth_normals(P, F)
    arm_low = find_arm_low(P)
    print('  arm_low (fingertip y) = %.3f' % arm_low)
    Jt, Wt = build_weights(P, ycut, arm_low)
    names = np.array(ORDER)
    dom = names[Jt[np.arange(len(P)), np.argmax(Wt, axis=1)]]
    print('  dominant bones:', {n: int((dom == n).sum()) for n in ORDER})
    mask = build_tint_mask(P, UV, img, name)
    print('  tint mask verts: %d / %d' % (int(mask.sum()), len(P)))
    UV2 = np.stack([mask, np.zeros_like(mask)], axis=1)
    os.makedirs(FINAL, exist_ok=True)
    buf = io.BytesIO(); img.save(buf, 'JPEG', quality=92, subsampling=0)
    out = os.path.join(FINAL, 'student-%s.glb' % name)
    write_student_glb(out, P, N, UV, UV2, F, Jt, Wt, buf.getvalue(), 'image/jpeg')
    print('  tex jpeg bytes', len(buf.getvalue()))
    print('  saved', out, os.path.getsize(out), 'bytes')
    # tint 미리보기용 데이터 저장
    np.savez(os.path.join(TMP, name + '_meta.npz'), mask=mask, ycut=ycut, P=P[::max(1, len(P)//4000)])
    return out


if __name__ == '__main__':
    names = sys.argv[1:] or list(MODELS)
    for n in names:
        process(n, MODELS[n])
