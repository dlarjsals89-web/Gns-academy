#!/usr/bin/env python3
"""GLB 10관절 스키닝 도구 (피타고라스 방식).

정적(뼈대 없는) .glb 를 받아 정점 좌표 분포를 슬라이스로 재고, 사람이 확인한
관절 높이(비율)에 따라 body/head/armL/elbowL/armR/elbowR/legL/kneeL/legR/kneeR
10개 뼈대를 만들고, 뼈대(선분)까지의 거리로 부드러운 가중치를 넣어 다시 쓴다.

사용: python3 tools/rig_glb.py in.glb out.glb [--debug] [--frac body=0.31,head=0.49,...]
"""
import json
import struct
import sys

import numpy as np

COMP = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

# 관절 기본 높이(발=0, 정수리=1 기준) — 피타고라스 실제 스키닝 값에서 뽑은 SD 비율
DEFAULT_FRAC = {
    'hip': 0.31,    # 몸통(허리) 뼈
    'head': 0.49,   # 목(머리 뼈 시작)
    'sh': 0.44,     # 어깨
    'elb': 0.34,    # 팔꿈치
    'hand': 0.18,   # 손
    'knee': 0.145,  # 무릎
    'armx': 0.145,  # 어깨·팔 x (키 대비)
    'hipx': 0.075,  # 다리 x (키 대비)
    'headtop': 0.18  # 머리 뼈 길이(목 위로)
}
ORDER = ['body', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'legR', 'kneeR']
PARENT = {'body': None, 'head': 'body', 'armL': 'body', 'elbowL': 'armL', 'armR': 'body',
          'elbowR': 'armR', 'legL': 'body', 'kneeL': 'legL', 'legR': 'body', 'kneeR': 'legR'}


def read_glb(path):
    d = open(path, 'rb').read()
    magic, ver, length = struct.unpack('<III', d[:12])
    assert magic == 0x46546C67, 'not a glb'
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


def accessor_array(js, bin_, idx):
    acc = js['accessors'][idx]
    bv = js['bufferViews'][acc['bufferView']]
    n = NCOMP[acc['type']]
    fmt, size = COMP[acc['componentType']]
    start = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = bv.get('byteStride') or (n * size)
    out = np.zeros((acc['count'], n), dtype=np.float64)
    for i in range(acc['count']):
        out[i] = struct.unpack_from('<' + fmt * n, bin_, start + i * stride)
    return out[:, 0] if n == 1 else out


def add_accessor(js, bin_, arr, ctype, atype, target=None):
    arr = np.asarray(arr)
    if arr.ndim == 1:
        arr = arr[:, None]
    fmt, size = COMP[ctype]
    data = b''.join(struct.pack('<' + fmt * arr.shape[1], *row) for row in arr.tolist())
    while len(bin_) % 4:
        bin_.append(0)
    bv = {'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(data)}
    if target:
        bv['target'] = target
    bin_.extend(data)
    js['bufferViews'].append(bv)
    js['accessors'].append({'bufferView': len(js['bufferViews']) - 1, 'componentType': ctype,
                            'count': int(arr.shape[0]), 'type': atype})
    js['buffers'][0]['byteLength'] = len(bin_)
    return len(js['accessors']) - 1


def slice_table(P, nb=20):
    ys = P[:, 1]
    mn, mx = ys.min(), ys.max()
    edges = np.linspace(mn, mx, nb + 1)
    rows = []
    for i in range(nb):
        m = (ys >= edges[i]) & (ys < edges[i + 1])
        if m.sum() == 0:
            continue
        xs = P[m, 0]
        rows.append((edges[i], edges[i + 1], float(np.percentile(xs, 1)), float(np.percentile(xs, 99)),
                     float(np.abs(xs).max()), int(m.sum())))
    return rows


def joint_positions(P, frac):
    """발=0, 정수리=1 로 정규화한 뒤 관절 3D 좌표를 만든다."""
    mn = P.min(axis=0)
    mx = P.max(axis=0)
    H = float(mx[1] - mn[1])
    foot = float(mn[1])
    cx = float((mn[0] + mx[0]) / 2)

    def y(f):
        return foot + f * H

    ax = frac['armx'] * H
    hx = frac['hipx'] * H
    J = {
        'body': (cx, y(frac['hip'])),
        'head': (cx, y(frac['head'])),
        'armL': (cx - ax, y(frac['sh'])),
        'elbowL': (cx - ax, y(frac['elb'])),
        'armR': (cx + ax, y(frac['sh'])),
        'elbowR': (cx + ax, y(frac['elb'])),
        'legL': (cx - hx, y(frac['hip'])),
        'kneeL': (cx - hx, y(frac['knee'])),
        'legR': (cx + hx, y(frac['hip'])),
        'kneeR': (cx + hx, y(frac['knee'])),
    }
    pts = {
        'hipY': y(frac['hip']), 'headY': y(frac['head']), 'shY': y(frac['sh']),
        'elbY': y(frac['elb']), 'handY': y(frac['hand']), 'kneeY': y(frac['knee']),
        'footY': foot, 'topY': float(mx[1]), 'H': H, 'cx': cx, 'ax': ax, 'hx': hx
    }
    return J, pts


def bone_segments(J, pts):
    """각 뼈대가 영향을 주는 선분 (a, b)."""
    cx = pts['cx']
    return {
        'body': ((cx, pts['hipY']), (cx, pts['headY'])),
        'head': ((cx, pts['headY']), (cx, pts['topY'])),
        'armL': ((J['armL'][0], J['armL'][1]), (J['elbowL'][0], J['elbowL'][1])),
        'elbowL': ((J['elbowL'][0], J['elbowL'][1]), (J['armL'][0], pts['handY'])),
        'armR': ((J['armR'][0], J['armR'][1]), (J['elbowR'][0], J['elbowR'][1])),
        'elbowR': ((J['elbowR'][0], J['elbowR'][1]), (J['armR'][0], pts['handY'])),
        'legL': ((J['legL'][0], J['legL'][1]), (J['kneeL'][0], J['kneeL'][1])),
        'kneeL': ((J['kneeL'][0], J['kneeL'][1]), (J['legL'][0], pts['footY'])),
        'legR': ((J['legR'][0], J['legR'][1]), (J['kneeR'][0], J['kneeR'][1])),
        'kneeR': ((J['kneeR'][0], J['kneeR'][1]), (J['legR'][0], pts['footY'])),
    }


def smooth(t):
    t = min(1.0, max(0.0, float(t)))
    return t * t * (3 - 2 * t)


def build_weights(P, frac, power=3.0):
    """몸의 구역(머리·팔·다리·몸통)을 높이로 나누고, 구역 안에서 두 관절 사이를
    부드럽게 섞는다. 팔은 몸 바깥(|x| 큰 곳)만, 다리는 허리 아래만 잡는다."""
    J, pts = joint_positions(P, frac)
    H = pts['H']
    foot = pts['footY']
    hipV = frac['hip']
    headV = frac['head']
    shV = frac['sh']
    elbV = frac['elb']
    handV = frac['hand']
    kneeV = frac['knee']
    ax = frac['armx']
    hx = frac['hipx']
    N = len(P)
    W = np.zeros((N, 10), dtype=np.float64)
    index = {n: i for i, n in enumerate(ORDER)}

    for i in range(N):
        x = float(P[i, 0])
        v = (float(P[i, 1]) - foot) / H
        side = 'L' if x < 0 else 'R'
        axr = abs(x)
        w = {}

        # 1) 머리 — 목 위는 머리
        th = smooth((v - (headV - 0.055)) / 0.07)
        if th > 0:
            w['head'] = w.get('head', 0.0) + th
        rest = 1.0 - th
        if rest <= 0.001:
            pass
        else:
            # 2) 팔 — 몸 바깥 + 목 아래 + 손 위
            in_ax = smooth((axr - ax * 0.78) / (ax * 0.45))
            in_ay = smooth((headV + 0.02 - v) / 0.05) * smooth((v - (handV - 0.05)) / 0.05)
            ta = in_ax * in_ay
            if ta > 0:
                # 팔꿈치 아래(손목 쪽)는 elbow 뼈
                we = 1.0 - smooth((v - (elbV - 0.035)) / 0.07)
                w['arm' + side] = w.get('arm' + side, 0.0) + rest * ta * (1.0 - we)
                w['elbow' + side] = w.get('elbow' + side, 0.0) + rest * ta * we
                rest *= (1.0 - ta)
            # 3) 다리 — 허리 아래
            tl = smooth((hipV + 0.05 - v) / 0.09)
            if tl > 0 and rest > 0.001:
                wk = 1.0 - smooth((v - (kneeV - 0.035)) / 0.07)
                wl = rest * tl * (1.0 - wk)
                wkn = rest * tl * wk
                w['leg' + side] = w.get('leg' + side, 0.0) + wl
                w['knee' + side] = w.get('knee' + side, 0.0) + wkn
                rest *= (1.0 - tl)
            # 4) 남은 것은 몸통
            if rest > 0.001:
                w['body'] = w.get('body', 0.0) + rest
        tot = sum(w.values())
        if tot <= 0:
            w = {'body': 1.0}
            tot = 1.0
        for k, val in w.items():
            if val > 0:
                W[i, index[k]] += val / tot

    idx = np.argsort(-W, axis=1)[:, :4]
    Jt = np.zeros((N, 4), dtype=np.uint16)
    Wt = np.zeros((N, 4), dtype=np.float64)
    rows = np.arange(N)[:, None]
    Jt[:] = idx
    Wt[:] = W[rows, idx]
    s = Wt.sum(axis=1, keepdims=True)
    s[s <= 0] = 1.0
    Wt /= s
    return J, pts, Jt, Wt


def rig(src, dst, frac=None, debug=False, power=3.0):
    js, bin_ = read_glb(src)
    if js.get('skins'):
        print('이미 skin 이 있습니다 — 그대로 둡니다.')
        return False
    f = dict(DEFAULT_FRAC)
    if frac:
        f.update(frac)
    prim = js['meshes'][0]['primitives'][0]
    P = accessor_array(js, bin_, prim['attributes']['POSITION'])
    if debug:
        for r in slice_table(P):
            print('  y %7.3f~%7.3f  x %7.3f~%7.3f  |x|max %6.3f  n=%5d' % r)
    J, pts, Jt, Wt = build_weights(P, f, power)
    if debug:
        print('  H=%.4f foot=%.4f top=%.4f' % (pts['H'], pts['footY'], pts['topY']))
        for n in ORDER:
            print('  joint %-7s (%.3f, %.3f)' % (n, J[n][0], J[n][1]))

    jacc = add_accessor(js, bin_, Jt, 5123, 'VEC4')
    wacc = add_accessor(js, bin_, Wt.astype(np.float32), 5126, 'VEC4')
    prim['attributes']['JOINTS_0'] = jacc
    prim['attributes']['WEIGHTS_0'] = wacc

    nodes = js['nodes']
    mesh_node_idx = None
    for i, nd in enumerate(nodes):
        if 'mesh' in nd:
            mesh_node_idx = i
            break
    if mesh_node_idx is None:
        raise SystemExit('메시 노드 없음')

    bone_idx = {}
    for n in ORDER:
        bone_idx[n] = len(nodes)
        nodes.append({'name': n})
    for n in ORDER:
        p = PARENT[n]
        if p is None:
            continue
        nodes[bone_idx[n]]['translation'] = [float(J[n][0] - J[p][0]), float(J[n][1] - J[p][1]), 0.0]
        nodes[bone_idx[p]].setdefault('children', []).append(bone_idx[n])
    nodes[bone_idx['body']]['translation'] = [float(J['body'][0]), float(J['body'][1]), 0.0]
    arm_idx = len(nodes)
    nodes.append({'name': 'Armature', 'children': [bone_idx['body']]})
    js['scenes'][js.get('scene', 0)]['nodes'].append(arm_idx)

    ibm = np.zeros((len(ORDER), 16), dtype=np.float32)
    for i, n in enumerate(ORDER):
        m = np.eye(4)
        m[0, 3] = -J[n][0]
        m[1, 3] = -J[n][1]
        ibm[i] = m.flatten(order='F')
    ibm_acc = add_accessor(js, bin_, ibm, 5126, 'MAT4')
    js.setdefault('skins', []).append({'inverseBindMatrices': ibm_acc,
                                       'joints': [bone_idx[n] for n in ORDER],
                                       'skeleton': bone_idx['body'], 'name': 'rig'})
    nodes[mesh_node_idx]['skin'] = len(js['skins']) - 1
    js['buffers'][0]['byteLength'] = len(bin_)
    write_glb(dst, js, bin_)
    print('완료 →', dst, '정점', len(P), '뼈대', len(ORDER))
    return True


def parse_frac(s):
    out = {}
    for kv in s.split(','):
        k, v = kv.split('=')
        out[k.strip()] = float(v)
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dbg = '--debug' in sys.argv
    fr = None
    for a in sys.argv[1:]:
        if a.startswith('--frac'):
            fr = parse_frac(a.split('=', 1)[1])
    pw = 3.0
    for a in sys.argv[1:]:
        if a.startswith('--power'):
            pw = float(a.split('=', 1)[1])
    rig(args[0], args[1], frac=fr, debug=dbg, power=pw)
