"""Low-poly faceted student mesh kit — mesh buffers, shape helpers, GLB writer.
Pure numpy + stdlib. Units: character height = 1.0, feet at y = 0, front = +Z.
Winding: CCW seen from outside (glTF front face)."""
import json
import math
import random
import struct

import numpy as np

ORDER = ['body', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'legR', 'kneeR']
BIDX = {n: i for i, n in enumerate(ORDER)}
PARENT = {'body': None, 'head': 'body', 'armL': 'body', 'elbowL': 'armL', 'armR': 'body',
          'elbowR': 'armR', 'legL': 'body', 'kneeL': 'legL', 'legR': 'body', 'kneeR': 'legR'}


def hx(h):
    if isinstance(h, (tuple, list)):
        return np.array(h, dtype=np.float64)
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float64)


def mix(a, b, t):
    return tuple(hx(a) * (1 - t) + hx(b) * t)


def darken(h, k):
    c = hx(h) * k
    return tuple(np.clip(c, 0, 1))


def lighten(h, k):
    c = hx(h) + (1 - hx(h)) * k
    return tuple(np.clip(c, 0, 1))


def rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def v3(x, y, z):
    return np.array([x, y, z], dtype=np.float64)


class Buf:
    """Triangle soup with flat or smooth normals, per-vertex RGB and bone id."""

    def __init__(self, seed=1):
        self.P = []
        self.N = []
        self.C = []
        self.B = []
        self.rng = random.Random(seed)

    def _jitter(self, col, amt):
        c = hx(col) if not isinstance(col, np.ndarray) else col
        if amt:
            c = np.clip(c * (1 + self.rng.uniform(-amt, amt)), 0, 1)
            # a touch of warm/cool variance like painted low-poly facets
            c = np.clip(c + np.array([self.rng.uniform(-.012, .012), self.rng.uniform(-.008, .008),
                                      self.rng.uniform(-.012, .012)]) * (amt / 0.05), 0, 1)
        return c

    def tri(self, p0, p1, p2, col, bone, ref=None, flip=False, jit=0.035, nrm=None):
        p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); p2 = np.asarray(p2, float)
        n = np.cross(p1 - p0, p2 - p0)
        ln = np.linalg.norm(n)
        if ln < 1e-12:
            return
        cen = (p0 + p1 + p2) / 3.0
        if ref is not None:
            if np.dot(n, cen - np.asarray(ref, float)) < 0:
                p1, p2 = p2, p1
                n = -n
        if flip:
            p1, p2 = p2, p1
            n = -n
        n = n / ln
        if nrm is not None:
            n = np.asarray(nrm, float)
        c = self._jitter(col, jit)
        b = BIDX[bone]
        for p in (p0, p1, p2):
            self.P.append(p); self.N.append(n); self.C.append(c); self.B.append(b)

    def quad(self, a, b, c, d, col, bone, ref=None, jit=0.035, colors=None):
        if colors:
            self.tri(a, b, c, colors[0], bone, ref=ref, jit=jit)
            self.tri(a, c, d, colors[1], bone, ref=ref, jit=jit)
        else:
            self.tri(a, b, c, col, bone, ref=ref, jit=jit)
            self.tri(a, c, d, col, bone, ref=ref, jit=jit)

    def smooth_grid(self, pts, col, bone, jit=0.0, flip=False, cols=None, center=None):
        """pts: (nu, nv, 3) grid -> smooth shaded surface with shared vertices."""
        pts = np.asarray(pts, float)
        nu, nv = pts.shape[0], pts.shape[1]
        # normals from neighbors
        du = np.zeros_like(pts); dv = np.zeros_like(pts)
        du[1:-1] = pts[2:] - pts[:-2]; du[0] = pts[1] - pts[0]; du[-1] = pts[-1] - pts[-2]
        dv[:, 1:-1] = pts[:, 2:] - pts[:, :-2]; dv[:, 0] = pts[:, 1] - pts[:, 0]; dv[:, -1] = pts[:, -1] - pts[:, -2]
        nr = np.cross(dv, du) if flip else np.cross(du, dv)
        ln = np.linalg.norm(nr, axis=2, keepdims=True); ln[ln < 1e-12] = 1
        nr = nr / ln
        if center is not None:
            c0 = np.asarray(center, float)
            out = pts - c0
            sgn = np.sign(np.sum(nr * out, axis=2, keepdims=True)); sgn[sgn == 0] = 1
            nr = nr * sgn
        b = BIDX[bone]
        for i in range(nu):
            for j in range(nv):
                if cols is not None:
                    cc = hx(cols[i][j]) if not isinstance(cols[i][j], np.ndarray) else cols[i][j]
                else:
                    cc = hx(col) if not isinstance(col, np.ndarray) else col
                if jit:
                    cc = np.clip(cc * (1 + self.rng.uniform(-jit * 0.4, jit * 0.4)), 0, 1)
                self.P.append(pts[i, j]); self.N.append(nr[i, j]); self.C.append(cc); self.B.append(b)

    def smooth_tris(self, pts, cols, bone, center=None, normals=None):
        """pts: (nu, nv, 3) grid, cols: (nu, nv) per-vertex colors; smooth normals shared across grid."""
        pts = np.asarray(pts, float); nu, nv = pts.shape[0], pts.shape[1]
        if normals is not None:
            nr = np.asarray(normals, float)
        else:
            du = np.zeros_like(pts); dv = np.zeros_like(pts)
            du[1:-1] = pts[2:] - pts[:-2]; du[0] = pts[1] - pts[0]; du[-1] = pts[-1] - pts[-2]
            dv[:, 1:-1] = pts[:, 2:] - pts[:, :-2]; dv[:, 0] = pts[:, 1] - pts[:, 0]; dv[:, -1] = pts[:, -1] - pts[:, -2]
            nr = np.cross(du, dv)
            ln = np.linalg.norm(nr, axis=2, keepdims=True); ln[ln < 1e-12] = 1
            nr = nr / ln
            if center is not None:
                out = pts - np.asarray(center, float)
                sgn = np.sign(np.sum(nr * out, axis=2, keepdims=True)); sgn[sgn == 0] = 1
                nr = nr * sgn
        b = BIDX[bone]
        C = np.asarray(cols, float)
        for i in range(nu - 1):
            for j in range(nv - 1):
                for (ia, ja, ib, jb, ic, jc) in ((i, j, i + 1, j, i + 1, j + 1), (i, j, i + 1, j + 1, i, j + 1)):
                    for (a, c_) in ((ia, ja), (ib, jb), (ic, jc)):
                        self.P.append(pts[a, c_]); self.N.append(nr[a, c_]); self.C.append(C[a, c_]); self.B.append(b)

    def smooth_tri(self, p0, p1, p2, n0, n1, n2, col, bone):
        b = BIDX[bone]; c = hx(col) if not isinstance(col, np.ndarray) else col
        for p, n in ((p0, n0), (p1, n1), (p2, n2)):
            self.P.append(np.asarray(p, float)); self.N.append(np.asarray(n, float)); self.C.append(c); self.B.append(b)

    def count(self):
        return len(self.P)


# ------------------------------------------------------------------ shapes

def lathe(buf, rings, seg, color, bone, phase=0.0, jit=0.04, cap_top=False, cap_bottom=False,
          color_fn=None, cap_col=None):
    """rings: list of (y, rx, rz[, cx, cz]) bottom->top. color: hex or fn(cen, i, k, n_approx)."""
    pts = []
    for r in rings:
        y, rx, rz = r[0], r[1], r[2]
        cx = r[3] if len(r) > 3 else 0.0
        cz = r[4] if len(r) > 4 else 0.0
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg + phase
            row.append(v3(cx + rx * math.cos(a), y, cz + rz * math.sin(a)))
        pts.append(row)
    for i in range(len(rings) - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            a, b, c, d = pts[i][k], pts[i][k2], pts[i + 1][k2], pts[i + 1][k]
            cen = (a + b + c + d) / 4
            r0, r1 = rings[i], rings[i + 1]
            ax = v3((r0[3] if len(r0) > 3 else 0), (r0[0] + r1[0]) / 2, (r0[4] if len(r0) > 4 else 0))
            col = color
            if color_fn:
                col = color_fn(cen, i, k, None)
                if col is None:
                    continue
            n = np.cross(b - a, c - a)
            n = n / (np.linalg.norm(n) + 1e-12)
            if np.dot(n, cen - ax) < 0:
                b, d = d, b
            buf.tri(a, b, c, col, bone, ref=ax, jit=jit)
            buf.tri(a, c, d, col, bone, ref=ax, jit=jit)
    def cap(ring, ysgn):
        r = rings[ring]
        cx = r[3] if len(r) > 3 else 0
        cz = r[4] if len(r) > 4 else 0
        cen = v3(cx, r[0], cz)
        ref = cen - v3(0, 0.05 * -ysgn, 0) if False else cen - v3(0, 0.05 if ysgn > 0 else -0.05, 0)
        row = pts[ring]
        for k in range(seg):
            k2 = (k + 1) % seg
            cc = cap_col or (color_fn(cen, ring, k, None) if color_fn else color) or color
            buf.tri(cen, row[k], row[k2], cc if cc is not None else color, bone, ref=ref, jit=jit)
    if cap_top:
        cap(len(rings) - 1, 1)
    if cap_bottom:
        cap(0, -1)
    return pts


def ellipsoid(buf, center, radii, seg, rings, color, bone, rot=None, jit=0.04, shape_fn=None,
              lat0=-math.pi / 2, lat1=math.pi / 2, color_fn=None):
    cx, cy, cz = center
    rx, ry, rz = radii
    R = rot if rot is not None else np.eye(3)
    rows = []
    for j in range(rings + 1):
        lat = lat0 + (lat1 - lat0) * j / rings
        y = math.sin(lat) * ry
        rr = math.cos(lat)
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            p = v3(rr * rx * math.cos(a), y, rr * rz * math.sin(a))
            if shape_fn:
                p = shape_fn(p)
            p = R @ p + v3(cx, cy, cz)
            row.append(p)
        rows.append(row)
    for j in range(rings):
        for k in range(seg):
            k2 = (k + 1) % seg
            a, b, c, d = rows[j][k], rows[j][k2], rows[j + 1][k2], rows[j + 1][k]
            if j == 0 and np.linalg.norm(b - a) < 1e-9:
                pass
            cen = (a + b + c + d) / 4
            col = color_fn(cen, j, k) if color_fn else color
            if col is None:
                continue
            ref = v3(cx, cy, cz)
            buf.tri(a, b, c, col, bone, ref=ref, jit=jit)
            buf.tri(a, c, d, col, bone, ref=ref, jit=jit)
    return rows


def _frames(pts):
    """parallel-transport-ish frames along a polyline"""
    pts = [np.asarray(p, float) for p in pts]
    n = len(pts)
    tans = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        tans.append(t / (np.linalg.norm(t) + 1e-12))
    ref = v3(0, 0, 1)
    if abs(np.dot(tans[0], ref)) > 0.9:
        ref = v3(1, 0, 0)
    u = np.cross(tans[0], ref); u /= (np.linalg.norm(u) + 1e-12)
    frames = []
    for i in range(n):
        t = tans[i]
        u = u - t * np.dot(u, t)
        if np.linalg.norm(u) < 1e-6:
            u = np.cross(t, v3(1, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        frames.append((u, w, t))
    return frames


def tube(buf, pts, radii, seg, color, bone, flat=(1.0, 1.0), jit=0.04, color_fn=None, tip=True, cap_start=True,
         twist=0.0):
    """Low-poly tube along pts (N,3), radii list (N) or scalar, elliptical cross-section (flat=(su,sw))."""
    pts = [np.asarray(p, float) for p in pts]
    n = len(pts)
    if not isinstance(radii, (list, tuple, np.ndarray)):
        radii = [radii] * n
    frames = _frames(pts)
    rows = []
    for i in range(n):
        u, w, t = frames[i]
        r = radii[i]
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg + twist
            row.append(pts[i] + u * (math.cos(a) * r * flat[0]) + w * (math.sin(a) * r * flat[1]))
        rows.append(row)
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            a, b, c, d = rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k]
            cen = (a + b + c + d) / 4
            col = color_fn(cen, i, k) if color_fn else color
            if col is None:
                continue
            ref = (pts[i] + pts[i + 1]) / 2
            buf.tri(a, b, c, col, bone, ref=ref, jit=jit)
            buf.tri(a, c, d, col, bone, ref=ref, jit=jit)
    if cap_start:
        ref = pts[0] - (pts[1] - pts[0])
        col = color_fn(pts[0], 0, 0) if color_fn else color
        if col is not None:
            for k in range(seg):
                buf.tri(pts[0], rows[0][k], rows[0][(k + 1) % seg], col, bone, ref=ref, jit=jit)
    if tip and len(radii) and radii[-1] > 1e-6:
        # close the end with the last point as apex
        ref = pts[-1] - (pts[-1] - pts[-2])
        col = color_fn(pts[-1], n - 1, 0) if color_fn else color
        if col is not None:
            for k in range(seg):
                buf.tri(pts[-1], rows[-1][k], rows[-1][(k + 1) % seg], col, bone, ref=ref, jit=jit)
    return rows


def spike(buf, base, tip, r0, seg, color, bone, bend=(0, 0, 0), sections=3, flat=(1.0, 1.0), jit=0.045,
          taper=1.9, bulge=0.0, color_fn=None, tip_col=None, cap_start=True):
    """Hair lock / horn: bent cone from base to tip."""
    base = np.asarray(base, float); tip = np.asarray(tip, float); bend = np.asarray(bend, float)
    ctrl = (base + tip) / 2 + bend
    pts = []
    radii = []
    for i in range(sections + 1):
        t = i / sections
        p = (1 - t) ** 2 * base + 2 * (1 - t) * t * ctrl + t ** 2 * tip
        pts.append(p)
        r = r0 * ((1 - t) ** (1.0 / taper)) * (1 + bulge * math.sin(math.pi * t))
        radii.append(r)
    radii[-1] = 0.0
    def cf(cen, i, k):
        if color_fn:
            return color_fn(cen, i, k)
        if tip_col is not None and i >= sections - 1:
            return mix(color, tip_col, 0.55)
        return color
    # tip=True closes with apex but radii[-1]=0 gives zero ring; construct body to last non-zero ring then apex
    body_pts = pts[:-1] + [tip]
    body_r = radii[:-1] + [0.0]
    rows = tube(buf, body_pts, body_r, seg, color, bone, flat=flat, jit=jit, color_fn=cf, tip=False,
                cap_start=cap_start)
    # apex fan from last ring (index len(body_pts)-2) to tip
    last = len(body_pts) - 2
    ref = body_pts[last] - (body_pts[last] - body_pts[last - 1]) * 0.1
    for k in range(seg):
        cc = tip_col if (tip_col is not None and cf(body_pts[last], last, k) != color) else color
        if color_fn:
            cc = color_fn(body_pts[last], last, k)
        buf.tri(tip, rows[last][k], rows[last][(k + 1) % seg], cc, bone, ref=ref, jit=jit)
    return rows


def box(buf, center, size, color, bone, rot=None, jit=0.04, color_fn=None):
    cx, cy, cz = center
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    R = rot if rot is not None else np.eye(3)
    cs = []
    for dy in (-1, 1):
        for dz in (-1, 1):
            for dx in (-1, 1):
                cs.append(R @ v3(dx * sx, dy * sy, dz * sz) + v3(cx, cy, cz))
    # index: dx + 2*dz + 4*dy
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    cen = v3(cx, cy, cz)
    for f in faces:
        a, b, c, d = cs[f[0]], cs[f[1]], cs[f[2]], cs[f[3]]
        cc = color_fn((a + b + c + d) / 4) if color_fn else color
        if cc is None:
            continue
        buf.tri(a, b, c, cc, bone, ref=cen, jit=jit)
        buf.tri(a, c, d, cc, bone, ref=cen, jit=jit)


def join_rings(buf, ringA, ringB, color, bone, ref, jit=0.04, color_fn=None):
    """connect two rows of points (same length) with quads."""
    n = len(ringA)
    for k in range(n):
        k2 = (k + 1) % n
        a, b, c, d = ringA[k], ringA[k2], ringB[k2], ringB[k]
        cen = (a + b + c + d) / 4
        col = color_fn(cen, k) if color_fn else color
        if col is None:
            continue
        buf.tri(a, b, c, col, bone, ref=ref, jit=jit)
        buf.tri(a, c, d, col, bone, ref=ref, jit=jit)


# ------------------------------------------------------------------ GLB write

class GLB:
    def __init__(self):
        self.bin = bytearray()
        self.js = {'asset': {'version': '2.0', 'generator': 'GNS lowpoly student generator'},
                   'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [],
                   'materials': [], 'accessors': [], 'bufferViews': [], 'buffers': [{'byteLength': 0}]}
        self.views = []  # (offset, length, target)

    def _align(self):
        while len(self.bin) % 4:
            self.bin.append(0)

    def add_view(self, data, target=None):
        self._align()
        off = len(self.bin)
        self.bin.extend(data)
        bv = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
        if target:
            bv['target'] = target
        self.js['bufferViews'].append(bv)
        return len(self.js['bufferViews']) - 1

    def add_acc(self, arr, atype, ctype, target=None, minmax=False, normalized=False):
        arr = np.asarray(arr)
        if atype == 'SCALAR':
            arr = arr.reshape(-1)
        fmt = {5126: 'f', 5123: 'H', 5121: 'B', 5125: 'I'}[ctype]
        data = arr.astype(np.dtype('<' + fmt)).tobytes()
        bv = self.add_view(data, target)
        acc = {'bufferView': bv, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': atype}
        if normalized:
            acc['normalized'] = True
        if minmax:
            acc['min'] = [float(x) for x in arr.min(axis=0)]
            acc['max'] = [float(x) for x in arr.max(axis=0)]
        self.js['accessors'].append(acc)
        return len(self.js['accessors']) - 1

    def add_png(self, png_bytes):
        bv = self.add_view(png_bytes)
        self.js.setdefault('images', []).append({'bufferView': bv, 'mimeType': 'image/png'})
        self.js.setdefault('samplers', []).append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071})
        self.js.setdefault('textures', []).append({'source': 0, 'sampler': 0})
        return 0

    def save(self, path, joints, face=None, face_skin='#F2CDB0'):
        """joints: dict name->(x,y,z). buf passed via self.body/self.face."""
        body = self.body; face_buf = self.face
        js = self.js
        # --- meshes
        prims_b = {
            'POSITION': self.add_acc(np.array(body.P), 'VEC3', 5126, 34962, minmax=True),
            'NORMAL': self.add_acc(np.array(body.N), 'VEC3', 5126, 34962),
            'COLOR_0': self.add_acc(np.clip(np.array(body.C), 0, 1), 'VEC3', 5126, 34962),
            'JOINTS_0': self.add_acc(np.array(body.B)[:, None], 'VEC4', 5123, 34962) if False else None,
            'WEIGHTS_0': None,
        }
        nb = len(body.P)
        jn = np.zeros((nb, 4), dtype=np.uint16); jn[:, 0] = body.B
        wn = np.zeros((nb, 4), dtype=np.float32); wn[:, 0] = 1.0
        prims_b['JOINTS_0'] = self.add_acc(jn, 'VEC4', 5123, 34962)
        prims_b['WEIGHTS_0'] = self.add_acc(wn, 'VEC4', 5126, 34962)
        T_ = getattr(body, 'T', None)
        if T_ is None: T_ = [0.0] * nb
        if len(T_) < nb: T_ = list(T_) + [0.0] * (nb - len(T_))
        prims_b['TEXCOORD_1'] = self.add_acc(np.array([[float(x), 0.0] for x in T_]), 'VEC2', 5126, 34962)
        js['materials'].append({'name': 'StuBody', 'pbrMetallicRoughness': {
            'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.9}, 'doubleSided': True})
        js['meshes'].append({'name': 'StudentBodyMesh', 'primitives': [{'attributes': prims_b, 'material': 0, 'mode': 4}]})
        meshes = [('StudentBody', 0)]
        ex = getattr(self, 'extra', None)
        if ex is not None and len(ex.P):
            ne = len(ex.P)
            je = np.zeros((ne, 4), dtype=np.uint16); je[:, 0] = ex.B
            we = np.zeros((ne, 4), dtype=np.float32); we[:, 0] = 1.0
            prims_e = {
                'POSITION': self.add_acc(np.array(ex.P), 'VEC3', 5126, 34962, minmax=True),
                'NORMAL': self.add_acc(np.array(ex.N), 'VEC3', 5126, 34962),
                'COLOR_0': self.add_acc(np.clip(np.array(ex.C), 0, 1), 'VEC3', 5126, 34962),
                'JOINTS_0': self.add_acc(je, 'VEC4', 5123, 34962),
                'WEIGHTS_0': self.add_acc(we, 'VEC4', 5126, 34962),
            }
            js['meshes'].append({'name': 'StudentExtraMesh', 'primitives': [{'attributes': prims_e, 'material': 0, 'mode': 4}]})
            meshes.append(('StudentExtra', len(js['meshes']) - 1))
        if face_buf is not None and len(face_buf.P):
            nf = len(face_buf.P)
            jf = np.zeros((nf, 4), dtype=np.uint16); jf[:, 0] = face_buf.B
            wf = np.zeros((nf, 4), dtype=np.float32); wf[:, 0] = 1.0
            prims_f = {
                'POSITION': self.add_acc(np.array(face_buf.P), 'VEC3', 5126, 34962, minmax=True),
                'NORMAL': self.add_acc(np.array(face_buf.N), 'VEC3', 5126, 34962),
                'TEXCOORD_0': self.add_acc(np.array(face_buf.UV), 'VEC2', 5126, 34962),
                'JOINTS_0': self.add_acc(jf, 'VEC4', 5123, 34962),
                'WEIGHTS_0': self.add_acc(wf, 'VEC4', 5126, 34962),
            }
            sc = [float(x) for x in hx(face_skin)] + [1.0]
            mat = {'name': 'StuFace', 'pbrMetallicRoughness': {
                'baseColorFactor': sc, 'metallicFactor': 0.0, 'roughnessFactor': 0.95}, 'doubleSided': True}
            if face is not None:
                self.add_png(face)
                mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': 0}
                mat['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, 1]
            js['materials'].append(mat)
            js['meshes'].append({'name': 'StudentFaceMesh', 'primitives': [{'attributes': prims_f, 'material': 1, 'mode': 4}]})
            meshes.append(('StudentFace', len(js['meshes']) - 1))
        # --- nodes
        nodes = js['nodes']
        arm_i = 0
        nodes.append({'name': 'Armature', 'children': []})
        bone_idx = {}
        for i, n in enumerate(ORDER):
            bone_idx[n] = len(nodes)
            nodes.append({'name': n})
            p = PARENT[n]
            if p is None:
                nodes[arm_i]['children'].append(bone_idx[n])
            else:
                nodes[bone_idx[p]].setdefault('children', []).append(bone_idx[n])
        for n in ORDER:
            J = np.array(joints[n], float)
            p = PARENT[n]
            Jp = np.array(joints[p], float) if p else np.zeros(3)
            nodes[bone_idx[n]]['translation'] = [float(x) for x in (J - Jp)]
        mesh_nodes = []
        for nm, mi in meshes:
            mesh_nodes.append((nm, len(nodes)))
            nodes.append({'name': nm, 'mesh': mi, 'skin': 0, 'extras': {'gns': nm}})
        ibm = np.zeros((len(ORDER), 16), dtype=np.float32)
        for i, n in enumerate(ORDER):
            J = joints[n]
            m = np.eye(4, dtype=np.float32)
            m[0, 3] = -J[0]; m[1, 3] = -J[1]; m[2, 3] = -J[2]
            ibm[i] = m.flatten(order='F')
        ibm_acc = self.add_acc(ibm, 'MAT4', 5126)
        js['skins'] = [{'name': 'rig', 'inverseBindMatrices': ibm_acc,
                        'joints': [bone_idx[n] for n in ORDER], 'skeleton': bone_idx['body']}]
        js['scenes'][0]['nodes'] = [arm_i] + [i for _, i in mesh_nodes]
        js['buffers'][0]['byteLength'] = len(self.bin)
        jb = json.dumps(js, separators=(',', ':')).encode('utf-8')
        jb += b' ' * ((4 - len(jb) % 4) % 4)
        bb = bytes(self.bin) + b'\x00' * ((4 - len(self.bin) % 4) % 4)
        total = 12 + 8 + len(jb) + 8 + len(bb)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, total))
            f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
            f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
        return total
