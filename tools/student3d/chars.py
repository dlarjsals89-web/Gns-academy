"""Procedural low-poly student characters (boy1, boy2, girl1, girl2) — GNS Academy.
Height = 1.0, feet y=0, front +Z, left arm at -x (armL), right arm at +x (armR)."""
import math
import numpy as np
from kit import *

# ---------------------------------------------------------------- joints
J = {
    'body': (0.0, 0.430, 0.0),
    'head': (0.0, 0.700, 0.004),
    'armL': (-0.120, 0.648, 0.0), 'elbowL': (-0.176, 0.540, 0.006),
    'armR': (0.120, 0.648, 0.0), 'elbowR': (0.176, 0.540, 0.006),
    'legL': (-0.050, 0.415, 0.0), 'kneeL': (-0.053, 0.215, 0.004),
    'legR': (0.050, 0.415, 0.0), 'kneeR': (0.053, 0.215, 0.004),
}

# face texture mapping (planar UV on curved face plate)
FM = dict(HW=0.098, TOP=0.874, BOT=0.713, YC=0.818, CY=0.131, RX=0.1045, RY=0.131, RZ=0.1135, CZ=0.004)

TORSO = [
    (0.402, 0.090, 0.062, 0, 0.002),
    (0.450, 0.095, 0.066, 0, 0.003),
    (0.520, 0.099, 0.069, 0, 0.003),
    (0.590, 0.103, 0.070, 0, 0.002),
    (0.638, 0.107, 0.067, 0, 0.001),
    (0.668, 0.090, 0.056, 0, 0.001),
    (0.690, 0.042, 0.036, 0, 0.002),
]
TSEG = 12


class FaceBuf:
    def __init__(self):
        self.P = []; self.N = []; self.UV = []; self.B = []


def build_face_plate():
    fb = FaceBuf()
    HW, TOP, BOT = FM['HW'], FM['TOP'], FM['BOT']
    nu, nv = 15, 13
    ys = [BOT + (TOP - BOT) * j / (nv - 1) for j in range(nv)]
    grid = []
    nrm = []
    uv = []
    for y in ys:
        t = (y - FM['YC']) / FM['RY']
        wx = FM['RX'] * math.sqrt(max(0.0, 1 - t * t)) * 0.992
        row = []
        nrow = []
        urow = []
        for i in range(nu):
            x = -wx + 2 * wx * i / (nu - 1)
            q = 1 - (x / FM['RX']) ** 2 - ((y - FM['YC']) / FM['RY']) ** 2
            z = FM['CZ'] + FM['RZ'] * math.sqrt(max(0.02, q))
            row.append(v3(x, y, z))
            # toon-like face normals: mostly forward so the face is evenly lit and the texture carries the shading
            n = v3((x / FM['RX']) * 0.34, ((y - FM['YC']) / FM['RY']) * 0.22 + 0.05, 1.0)
            n = n / np.linalg.norm(n)
            nrow.append(n)
            urow.append(((x + HW) / (2 * HW), (TOP - y) / (TOP - BOT)))
        grid.append(row); nrm.append(nrow); uv.append(urow)
    for j in range(nv - 1):
        for i in range(nu - 1):
            for (a, b, c) in (((j, i), (j, i + 1), (j + 1, i + 1)), ((j, i), (j + 1, i + 1), (j + 1, i))):
                for (jj, ii) in (a, b, c):
                    fb.P.append(grid[jj][ii]); fb.N.append(nrm[jj][ii]); fb.UV.append(uv[jj][ii]); fb.B.append(BIDX['head'])
    return fb


# ---------------------------------------------------------------- base body
def add_head_skin(buf, C):
    cy, cz = 0.818, 0.004
    rx, ry, rz = 0.101, 0.128, 0.110
    nu, nv = 22, 13
    grid = []
    for j in range(nv + 1):
        lat = -math.pi / 2 + math.pi * j / nv
        y = math.sin(lat) * ry
        rr = math.cos(lat)
        taper = 1.0
        vr = y / ry
        if vr < -0.10:
            taper = 1 - 0.20 * ((-vr - 0.10) / 0.90) ** 1.4
        if -0.42 < vr < 0.05:
            taper *= 1.0 + 0.03 * math.cos((vr + 0.18) * 4.2)
        row = []
        for k in range(nu):
            phi = -math.pi + 2 * math.pi * k / nu
            row.append(v3(rx * taper * rr * math.sin(phi), y, rz * taper * rr * math.cos(phi)))
        grid.append(row)
    for j in range(nv + 1):
        for k in range(nu):
            grid[j][k] = grid[j][k] + v3(0, cy, cz)
    pts = np.array(grid)  # (nv+1, nu, 3)
    nr = np.stack([pts[:, :, 0] / rx ** 2, (pts[:, :, 1] - cy) / ry ** 2, (pts[:, :, 2] - cz) / rz ** 2], axis=2)
    nr /= np.linalg.norm(nr, axis=2, keepdims=True)
    col = hx(C['skin'])
    b = BIDX['head']
    for j in range(nv):
        for k in range(nu):
            k2 = (k + 1) % nu
            for (a, bb, c) in (((j, k), (j + 1, k), (j + 1, k2)), ((j, k), (j + 1, k2), (j, k2))):
                for (jj, kk) in (a, bb, c):
                    buf.P.append(pts[jj, kk]); buf.N.append(nr[jj, kk]); buf.C.append(col); buf.B.append(b)


def add_ears(buf, C):
    for s in (-1, 1):
        ellipsoid(buf, (s * 0.100, 0.790, 0.006), (0.015, 0.024, 0.017), 6, 4, C['skin'], 'head', jit=0.02)
        ellipsoid(buf, (s * 0.106, 0.789, 0.012), (0.006, 0.013, 0.008), 5, 3, C['skin_sh'], 'head', jit=0.02)


def add_neck(buf, C):
    lathe(buf, [(0.668, 0.031, 0.029), (0.700, 0.033, 0.031), (0.722, 0.036, 0.034)], 10, C['skin_sh'], 'head', jit=0.02)


def add_torso(buf, C, color_fn):
    lathe(buf, TORSO, TSEG, C['skin'], 'body', color_fn=color_fn, jit=0.04, cap_top=True, cap_bottom=True,
          cap_col=C['top'] if 'top' in C else None)


def arm_pt(side, a, b):
    """point along shoulder->elbow (a) and elbow->wrist (b)"""
    s = -1 if side == 'L' else 1
    sh = v3(s * 0.120, 0.648, 0.004)
    el = v3(s * 0.176, 0.540, 0.010)
    wr = v3(s * 0.234, 0.452, 0.016)
    if b is None:
        return sh + (el - sh) * a
    return el + (wr - el) * b


def add_arm(buf, C, side):
    s = -1 if side == 'L' else 1
    bone_u = 'armL' if side == 'L' else 'armR'
    bone_f = 'elbowL' if side == 'L' else 'elbowR'
    sh = arm_pt(side, 0.0, None); el = arm_pt(side, 1.0, None); wr = arm_pt(side, 1.0, 1.0)
    cfg = C['arm']
    ru0, ru1 = cfg['ru']; rf0, rf1 = cfg['rf']
    # shoulder ball
    ellipsoid(buf, sh + v3(0, -0.002, 0), (ru0 * 0.99, ru0 * 0.99, ru0 * 0.99), 8, 5, cfg['col_u'](0.0), bone_u, jit=0.04)
    # upper arm
    pts = [sh + (el - sh) * t for t in (0.0, 0.34, 0.67, 1.0)]
    rad = [ru0, ru0 * 0.97, ru1 * 1.01, ru1]
    tube(buf, pts, rad, 7, cfg['col_u'](0.5), bone_u, jit=0.04, color_fn=lambda cen, i, k: cfg['col_u'](i / 3.0),
         cap_start=False, tip=False)
    # elbow ball
    ellipsoid(buf, el, (ru1 * 0.98, ru1 * 0.98, ru1 * 0.98), 7, 4, cfg['col_f'](0.0), bone_f, jit=0.04)
    # forearm
    pts = [el + (wr - el) * t for t in (0.0, 0.35, 0.7, 1.0)]
    rad = [rf0, rf0 * 0.98, rf1 * 1.01, rf1]
    tube(buf, pts, rad, 7, cfg['col_f'](0.5), bone_f, jit=0.04, color_fn=lambda cen, i, k: cfg['col_f'](i / 3.0),
         cap_start=False, tip=False)
    # cuff ring
    if cfg.get('cuff'):
        cc, cr, cw = cfg['cuff']
        c0 = el + (wr - el) * 0.86
        d = (wr - el); d = d / np.linalg.norm(d)
        pts = [c0, c0 + d * (np.linalg.norm(wr - el) * 0.14)]
        tube(buf, pts, [cr, cr], 7, cc, bone_f, jit=0.03, cap_start=False, tip=False)
    # wrist + hand
    hc = wr + (wr - el) / np.linalg.norm(wr - el) * 0.024
    R = rotz(s * -0.30) @ rotx(-0.10)
    ellipsoid(buf, hc, (C['hand'][0], C['hand'][1], C['hand'][2]), 7, 5, C['skin'], bone_f, rot=R, jit=0.03)
    # thumb (inner side toward body/front)
    th = hc + v3(-s * 0.022, 0.006, 0.016)
    ellipsoid(buf, th, (0.011, 0.016, 0.011), 6, 4, C['skin'], bone_f, rot=rotz(s * 0.55), jit=0.02)


def add_leg(buf, C, side):
    s = -1 if side == 'L' else 1
    bone_u = 'legL' if side == 'L' else 'legR'
    bone_f = 'kneeL' if side == 'L' else 'kneeR'
    hip = v3(s * 0.050, 0.415, 0.0); knee = v3(s * 0.053, 0.215, 0.004); ank = v3(s * 0.056, 0.055, 0.004)
    lc = C['leg']
    # thigh
    pts = [hip + (knee - hip) * t for t in (0.0, 0.33, 0.66, 1.0)]
    rad = [lc['rt'][0], lc['rt'][0] * 0.98, lc['rt'][1] * 1.0, lc['rt'][1]]
    tube(buf, pts, rad, 8, lc['col_t'], bone_u, jit=0.04, color_fn=(lambda cen, i, k: lc['fnt'](cen, i)), cap_start=True, tip=False)
    # knee ball
    ellipsoid(buf, knee, (lc['rk'] * 0.94,) * 3, 7, 4, lc['col_k'], bone_f, jit=0.03)
    # shin
    pts = [knee + (ank - knee) * t for t in (0.0, 0.35, 0.7, 1.0)]
    rad = [lc['rs'][0] * 0.96, lc['rs'][0] * 0.98, lc['rs'][1] * 1.02, lc['rs'][1]]
    tube(buf, pts, rad, 8, lc['col_s'], bone_f, jit=0.04, color_fn=(lambda cen, i, k: lc['fns'](cen, i)), cap_start=False, tip=False)
    add_shoe(buf, C, side, bone_f)


def add_shoe(buf, C, side, bone):
    s = -1 if side == 'L' else 1
    sc = C['shoe']
    cx = s * 0.057
    yaw = roty(s * 0.14)
    if sc.get('sole_layers'):
        ellipsoid(buf, (cx, 0.014, 0.016), (0.041, 0.015, 0.070), 10, 5, sc['sole'], bone, rot=yaw, jit=0.03,
                  shape_fn=lambda p: v3(p[0], max(p[1], -0.013), p[2] + (0.012 if p[2] > 0 else -0.004)))
        ellipsoid(buf, (cx, 0.034, 0.014), (0.038, 0.024, 0.062), 10, 5, sc['upper'], bone, rot=yaw, jit=0.045,
                  shape_fn=lambda p: v3(p[0], p[1], p[2] + (0.006 if p[2] > 0 else 0)))
        ellipsoid(buf, (cx + s * 0.004, 0.026, 0.064), (0.030, 0.016, 0.020), 8, 4, sc['toe'], bone, rot=yaw, jit=0.03)
        box(buf, (cx, 0.050, 0.028), (0.026, 0.016, 0.042), sc['accent'], bone, rot=yaw @ rotx(0.45), jit=0.03)
        lathe(buf, [(0.036, 0.028, 0.030, cx, 0.000), (0.062, 0.030, 0.030, cx, 0.000)], 8, sc['accent'], bone, jit=0.03)
        ellipsoid(buf, (cx, 0.045, -0.042), (0.026, 0.022, 0.014), 7, 4, sc['accent'], bone, rot=yaw, jit=0.03)
    else:
        ellipsoid(buf, (cx, 0.014, 0.014), (0.038, 0.014, 0.066), 10, 5, sc['sole'], bone, rot=yaw, jit=0.03,
                  shape_fn=lambda p: v3(p[0], max(p[1], -0.012), p[2]))
        ellipsoid(buf, (cx, 0.034, 0.010), (0.035, 0.027, 0.058), 10, 5, sc['upper'], bone, rot=yaw, jit=0.045,
                  shape_fn=lambda p: v3(p[0], p[1], p[2] + (0.006 if p[2] > 0 else 0)))
        ellipsoid(buf, (cx + s * 0.002, 0.026, 0.055), (0.026, 0.015, 0.022), 8, 4, sc['toe'], bone, rot=yaw, jit=0.03)
        lathe(buf, [(0.050, 0.028, 0.032, cx, 0.004), (0.070, 0.028, 0.030, cx, 0.004)], 8, sc['upper'], bone, jit=0.03)


def add_collar(buf, C, col=None, zf=0.0):
    col = col or C['shirt']
    lathe(buf, [(0.676, 0.045, 0.040, 0, 0.004), (0.696, 0.043, 0.038, 0, 0.004), (0.704, 0.041, 0.036, 0, 0.004)], 10, col, 'body', jit=0.025)
    for s in (-1, 1):
        box(buf, (s * 0.026, 0.681, 0.046 + zf), (0.036, 0.024, 0.008), col, 'body', rot=rotz(s * 0.62) @ roty(-s * 0.35) @ rotx(-0.25), jit=0.02)
        box(buf, (s * 0.016, 0.668, 0.052 + zf), (0.020, 0.024, 0.007), col, 'body', rot=rotz(s * 0.30) @ rotx(-0.15), jit=0.02)


# ---------------------------------------------------------------- skirts
def add_pleated_skirt(buf, col, col2, y_top=0.448, y_bot=0.332, n=28, depth=0.055):
    rings = [(0.300, 0.135), (0.328, 0.125), (0.362, 0.110), (0.396, 0.095), (0.448, 0.086)]
    rws = []
    for (y, r) in rings:
        t = max(0.0, (0.400 - y) / 0.085)
        d = depth * min(1.0, t)
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            rk = r * (1 + (d if k % 2 == 0 else -d * 0.7))
            row.append(v3(rk * math.cos(a), y, rk * 0.82 * math.sin(a) + 0.004))
        rws.append(row)
    for i in range(len(rings) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            a, b, c, d = rws[i][k], rws[i][k2], rws[i + 1][k2], rws[i + 1][k]
            cc = col if k % 2 == 0 else col2
            ref = v3(0, (rings[i][0] + rings[i + 1][0]) / 2, 0.004)
            buf.tri(a, b, c, cc, 'body', ref=ref, jit=0.045)
            buf.tri(a, c, d, cc, 'body', ref=ref, jit=0.045)
    lathe(buf, [(0.440, 0.089, 0.072, 0, 0.004), (0.455, 0.089, 0.072, 0, 0.004)], 12, darken(col, 0.85), 'body', jit=0.02)


# ---------------------------------------------------------------- helpers 2
def torso_rz_at(y, x=0.0, extra=0.0):
    """front z of torso surface at (x,y) by interpolating TORSO rings"""
    for i in range(len(TORSO) - 1):
        y0, y1 = TORSO[i][0], TORSO[i + 1][0]
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            rx = TORSO[i][1] * (1 - t) + TORSO[i + 1][1] * t
            rz = TORSO[i][2] * (1 - t) + TORSO[i + 1][2] * t
            cz = TORSO[i][4] * (1 - t) + TORSO[i + 1][4] * t
            return cz + rz * math.sqrt(max(0.0, 1 - (x / rx) ** 2)) + extra
    return 0.07 + extra


def front_panel(buf, y0, y1, halfw, col, bone='body', off=0.004, rows=4, cols=4, jit=0.02, halfw_top=None):
    P = []
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j / rows
        hw = halfw if halfw_top is None else halfw + (halfw_top - halfw) * j / rows
        row = []
        for i in range(cols + 1):
            x = -hw + 2 * hw * i / cols
            row.append(v3(x, y, torso_rz_at(y, x, off)))
        P.append(row)
    for j in range(rows):
        for i in range(cols):
            a, b, c, d = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]
            buf.tri(a, b, c, col, bone, ref=v3(0, (y0 + y1) / 2, -0.2), jit=jit)
            buf.tri(a, c, d, col, bone, ref=v3(0, (y0 + y1) / 2, -0.2), jit=jit)


def ring_tube(buf, center, R, r, n_maj, n_min, col, bone, rot=None, jit=0.03):
    """torus in local XY plane (normal +Z)"""
    c = np.asarray(center, float)
    Rm = rot if rot is not None else np.eye(3)
    rows = []
    for i in range(n_maj):
        a = 2 * math.pi * i / n_maj
        ctr = v3(R * math.cos(a), R * math.sin(a), 0)
        rad = v3(math.cos(a), math.sin(a), 0)
        row = []
        for k in range(n_min):
            b = 2 * math.pi * k / n_min
            row.append(c + Rm @ (ctr + rad * (r * math.cos(b)) + v3(0, 0, r * math.sin(b))))
        rows.append(row)
    for i in range(n_maj):
        i2 = (i + 1) % n_maj
        for k in range(n_min):
            k2 = (k + 1) % n_min
            a, b, cc, d = rows[i][k], rows[i2][k], rows[i2][k2], rows[i][k2]
            cen = (a + b + cc + d) / 4
            ai = 2 * math.pi * (i + 0.5) / n_maj
            ref = c + Rm @ v3(R * math.cos(ai), R * math.sin(ai), 0)
            buf.tri(a, b, cc, col, bone, ref=ref, jit=jit)
            buf.tri(a, cc, d, col, bone, ref=ref, jit=jit)


def add_star(buf, center, R, r, depth, col, bone='head', rot=None, jit=0.03):
    Rm = rot if rot is not None else np.eye(3)
    c = np.asarray(center, float)
    pts2 = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts2.append((math.cos(a) * rr, math.sin(a) * rr))
    front = [c + Rm @ v3(x, y, depth / 2) for x, y in pts2]
    back = [c + Rm @ v3(x, y, -depth / 2) for x, y in pts2]
    for i in range(10):
        j = (i + 1) % 10
        buf.tri(front[i], front[j], c + Rm @ v3(0, 0, depth / 2), col, bone, ref=c + Rm @ v3(0, 0, -1), jit=jit)
        buf.tri(back[j], back[i], c + Rm @ v3(0, 0, -depth / 2), col, bone, ref=c + Rm @ v3(0, 0, 1), jit=jit)
        buf.tri(front[i], front[j], back[j], darken(col, 0.88), bone, ref=c, jit=jit)
        buf.tri(front[i], back[j], back[i], darken(col, 0.88), bone, ref=c, jit=jit)


def hair_cap(buf, col, col_lit=None, lat_open=0.30, phi_open=0.95, lat_side=-0.60, nu=14, nv=7,
             c=(0, 0.826, -0.001), r=(0.112, 0.128, 0.122), bone='head', jit=0.055, ramp=0.5):
    cx, cy, cz = c; rx, ry, rz = r
    lat_top = math.pi / 2 - 0.02
    def pt(phi, lat):
        return v3(cx + rx * math.cos(lat) * math.sin(phi), cy + ry * math.sin(lat), cz + rz * math.cos(lat) * math.cos(phi))
    def latmin(phi):
        a = abs(phi)
        if a <= phi_open: return lat_open
        if a >= phi_open + ramp: return lat_side
        t = (a - phi_open) / ramp
        return lat_open + (lat_side - lat_open) * t * t * (3 - 2 * t)
    phis = [2 * math.pi * k / nu for k in range(nu)]
    lats = [lat_side + (lat_top - lat_side) * j / nv for j in range(nv + 1)]
    P = [[pt(ph, la) for la in lats] for ph in phis]
    for k in range(nu):
        k2 = (k + 1) % nu
        for j in range(nv):
            la_c = (lats[j] + lats[j + 1]) / 2
            ph_c = phis[k] + math.pi / nu
            if la_c < latmin(((ph_c + math.pi) % (2 * math.pi)) - math.pi) + 0.03:
                continue
            a, b, c_, d = P[k][j], P[k2][j], P[k2][j + 1], P[k][j + 1]
            cen = (a + b + c_ + d) / 4
            t = max(0.0, min(1.0, (cen[1] - 0.84) / 0.11))
            col0 = mix(col, col_lit, 0.30 * t) if col_lit else col
            ref = v3(cx, cy, cz)
            buf.tri(a, b, c_, col0, bone, ref=ref, jit=jit)
            buf.tri(a, c_, d, col0, bone, ref=ref, jit=jit)


def cap_pt(phi, lat, c=(0, 0.826, -0.001), r=(0.112, 0.128, 0.122)):
    cx, cy, cz = c; rx, ry, rz = r
    return v3(cx + rx * math.cos(lat) * math.sin(phi), cy + ry * math.sin(lat), cz + rz * math.cos(lat) * math.cos(phi))


def lock(buf, col, base, tip, r0, bend=(0, 0, 0), seg=5, sections=3, flat=(1.0, 0.6), taper=1.7, tip_col=None,
         jit=0.05, bone='head', bulge=0.0, color_fn=None):
    spike(buf, base, tip, r0, seg, col, bone, bend=bend, sections=sections, flat=flat, jit=jit, taper=taper,
          tip_col=tip_col, bulge=bulge, color_fn=color_fn)


def hair_lock_grad(col, lit):
    def fn(cen, i, k):
        t = max(0.0, min(1.0, (cen[1] - 0.78) / 0.16))
        return mix(col, lit, 0.30 * t)
    return fn



# ---------------------------------------------------------------- head scaling
HEAD_SCALE = (1.24, 1.08, 1.12)
PIVOT = v3(0.0, 0.700, 0.004)


def scale_range(buf, a, b, s=HEAD_SCALE, pivot=PIVOT):
    sx, sy, sz = s
    for i in range(a, b):
        p = buf.P[i]
        buf.P[i] = v3(pivot[0] + sx * (p[0] - pivot[0]), pivot[1] + sy * (p[1] - pivot[1]), pivot[2] + sz * (p[2] - pivot[2]))
        n = buf.N[i]
        q = v3(n[0] / sx, n[1] / sy, n[2] / sz)
        buf.N[i] = q / np.linalg.norm(q)


def scale_face(fb, s=HEAD_SCALE, pivot=PIVOT):
    sx, sy, sz = s
    for i in range(len(fb.P)):
        p = fb.P[i]
        fb.P[i] = v3(pivot[0] + sx * (p[0] - pivot[0]), pivot[1] + sy * (p[1] - pivot[1]), pivot[2] + sz * (p[2] - pivot[2]))
        n = fb.N[i]
        q = v3(n[0] / sx, n[1] / sy, n[2] / sz)
        fb.N[i] = q / np.linalg.norm(q)


def mark_tint(buf, cols, tol=0.05):
    """옷 색으로 물들일 꼭짓점 표시(TEXCOORD_1.x = 1) — 겉옷 색과 가까운 꼭짓점만."""
    if not hasattr(buf, 'T') or len(buf.T) != len(buf.P):
        buf.T = [0.0] * len(buf.P)
    pal = [hx(c) for c in cols]
    for i, c in enumerate(buf.C):
        cc = np.array(c)
        for p in pal:
            if np.linalg.norm(cc - p) <= tol:
                buf.T[i] = 1.0
                break


# ================================================================ character builders
def _face_z(x, y):
    q = 1 - (x / FM['RX']) ** 2 - ((y - FM['YC']) / FM['RY']) ** 2
    return FM['CZ'] + FM['RZ'] * math.sqrt(max(0.02, q))


def _cap_base(phi, lat):
    return cap_pt(phi, lat)


def _bang_base(x, y, z=None):
    """point on the hair cap front near the hairline for a bang root"""
    return v3(x, y, z if z is not None else _face_z(x, y) + 0.004)


def build_boy1():
    S = '#F0C6A6'; SH = '#DCA982'
    HAIR, LIT = '#574033', '#7C5B48'
    MINT, MINT_D = '#7FC6B6', '#5FA796'
    NAVY, NAVY_D = '#3D4E74', '#33425F'
    buf = Buf(seed=101)
    h0 = len(buf.P)
    add_head_skin(buf, dict(skin=S)); add_ears(buf, dict(skin=S, skin_sh=SH)); add_neck(buf, dict(skin_sh=SH))
    h1 = len(buf.P)

    def top(cen, i, k, n):
        x, y, z = cen
        if i == 0: return MINT_D
        if y > 0.582: return MINT
        return NAVY
    add_torso(buf, dict(skin=S, top=NAVY), top)
    front_panel(buf, 0.408, 0.664, 0.021, '#F3F0EA', halfw_top=0.027, off=0.0035)
    # zipper edges
    for s in (-1, 1):
        box(buf, (s * 0.027, 0.535, torso_rz_at(0.535, 0.027, 0.003)), (0.008, 0.228, 0.008), '#E3EEEB', 'body', rot=rotx(-0.02), jit=0.02)
    # collar: tee neck band + hood roll behind
    lathe(buf, [(0.674, 0.040, 0.036, 0, 0.004), (0.694, 0.039, 0.035, 0, 0.004)], 10, '#F3F0EA', 'body', jit=0.02)
    hood = [(-0.070, 0.638, 0.030), (-0.090, 0.660, -0.004), (-0.060, 0.688, -0.048), (0, 0.696, -0.060),
            (0.060, 0.688, -0.048), (0.090, 0.660, -0.004), (0.070, 0.638, 0.030)]
    tube(buf, [v3(*p) for p in hood], [0.026, 0.031, 0.033, 0.033, 0.033, 0.031, 0.026], 7, MINT, 'body', jit=0.045,
         color_fn=lambda cen, i, k: mix(MINT, '#A9DDD0', 0.25 if cen[1] > 0.68 else 0.0))
    # drawstrings
    for s in (-1, 1):
        tube(buf, [v3(s * 0.014, 0.664, 0.050), v3(s * 0.018, 0.630, 0.064), v3(s * 0.020, 0.596, 0.070)], 0.0035, 5, '#F4F1EC', 'body', jit=0.02)
        ellipsoid(buf, (s * 0.020, 0.590, 0.070), (0.005, 0.007, 0.005), 5, 3, '#E6E1D8', 'body', jit=0.02)
    # backpack + straps
    ellipsoid(buf, (0, 0.575, -0.108), (0.086, 0.108, 0.050), 10, 7, '#394666', 'body', jit=0.05)
    ellipsoid(buf, (0, 0.548, -0.140), (0.058, 0.052, 0.026), 8, 5, '#2E3A57', 'body', jit=0.04)
    ellipsoid(buf, (0, 0.655, -0.092), (0.045, 0.022, 0.024), 7, 4, '#2E3A57', 'body', jit=0.04)
    for s in (-1, 1):
        tube(buf, [v3(s * 0.052, 0.640, -0.075), v3(s * 0.062, 0.672, -0.015), v3(s * 0.060, 0.660, 0.030),
                   v3(s * 0.066, 0.612, 0.058), v3(s * 0.070, 0.560, 0.060), v3(s * 0.074, 0.500, 0.055),
                   v3(s * 0.076, 0.452, 0.046)], 0.0095, 5, '#2B3348', 'body', jit=0.03, tip=False)

    arm_cfg = dict(ru=(0.047, 0.042), rf=(0.041, 0.036),
                   col_u=lambda t: MINT if t < 0.62 else NAVY,
                   col_f=lambda t: NAVY if t < 0.80 else MINT,
                   cuff=(MINT, 0.0345, 0.03))
    leg_cfg = dict(rt=[0.057, 0.055], rk=0.036, rs=[0.036, 0.028], col_t='#2E364E', col_k=S, col_s=S,
                   fnt=lambda cen, i: '#2E364E' if i < 2 else S,
                   fns=lambda cen, i: S if cen[1] > 0.148 else '#F4F2EE',
                   col_s2='#F4F2EE')
    for side in ('L', 'R'):
        add_arm(buf, dict(skin=S, hand=(0.029, 0.035, 0.027), arm=arm_cfg), side)
        add_leg(buf, dict(skin=S, leg=leg_cfg,
                          shoe=dict(sole='#EEF2F2', upper='#3E5878', toe='#F4F6F6', accent=MINT, sole_layers=True)), side)
    mark_tint(buf, ['#7FC6B6', '#5FA796', '#89CCBE'], 0.06)
    # --- hair
    h2 = len(buf.P)
    hair_cap(buf, HAIR, LIT, lat_open=0.20, phi_open=0.92, lat_side=-0.52, nu=14, nv=6)
    hg = hair_lock_grad(HAIR, LIT)
    bangs = [(-0.058, 0.878, -0.074, 0.812, 0.026, (-0.004, 0, 0.004)),
             (-0.024, 0.888, -0.040, 0.803, 0.029, (-0.006, 0, 0.006)),
             (0.012, 0.890, 0.004, 0.799, 0.030, (0.006, 0, 0.006)),
             (0.046, 0.886, 0.058, 0.808, 0.028, (0.004, 0, 0.004)),
             (0.074, 0.874, 0.088, 0.824, 0.024, (0.004, 0, 0.002)),
             (-0.080, 0.868, -0.094, 0.826, 0.024, (-0.004, 0, 0.002))]
    for (xb, yb, xt, yt, r0, bend) in bangs:
        b = _bang_base(xb, yb)
        var_y2 = yt + 0.034
        t = v3(xt, var_y2, _face_z(xt, var_y2) + 0.012)
        lock(buf, HAIR, b, t, r0 * 1.14, bend=bend, flat=(1.0, 0.5), color_fn=hg, tip_col=mix(HAIR, LIT, 0.35))
    # side burns
    for s in (-1, 1):
        lock(buf, HAIR, v3(s * 0.094, 0.862, 0.040), v3(s * 0.100, 0.780, 0.034), 0.021, bend=(s * 0.003, 0, 0.002),
             flat=(1.0, 0.55), color_fn=hg)
    # top spiky locks
    tops = [((0.000, 0.928, 0.010), (-0.040, 0.990, -0.010), 0.040, (0.0, 0.012, 0.0)),
            ((0.034, 0.924, 0.024), (0.080, 0.976, 0.012), 0.036, (0.012, 0.006, 0.0)),
            ((-0.040, 0.916, 0.000), (-0.096, 0.952, -0.030), 0.038, (-0.010, 0.010, 0.0)),
            ((0.058, 0.902, -0.018), (0.106, 0.938, -0.030), 0.034, (0.010, 0.006, 0.0)),
            ((0.000, 0.905, -0.056), (-0.030, 0.948, -0.096), 0.038, (-0.006, 0.008, -0.004)),
            ((0.042, 0.900, -0.056), (0.076, 0.932, -0.100), 0.034, (0.008, 0.006, -0.004)),
            ((-0.048, 0.900, -0.052), (-0.078, 0.930, -0.092), 0.032, (-0.008, 0.006, -0.004))]
    for (b, t, r0, bend) in tops:
        lock(buf, HAIR, v3(*b), v3(*t), r0, bend=bend, flat=(1.0, 0.8), color_fn=hg, sections=3)
    # nape
    for (x, y) in ((-0.050, 0.782), (0.0, 0.778), (0.050, 0.782)):
        lock(buf, HAIR, v3(x, y, -0.090), v3(x * 1.08, y - 0.032, -0.108), 0.026, flat=(1.0, 0.75), color_fn=hg)
    scale_range(buf, h0, h1); scale_range(buf, h2, len(buf.P))
    fb = build_face_plate(); scale_face(fb)
    return buf, fb, None


def build_boy2():
    S = '#ECC2A1'; SH = '#D6A682'
    HAIR, LIT = '#484A56', '#63677A'
    VEST, VEST_D = '#CDB294', '#B49A7C'
    buf = Buf(seed=202)
    h0 = len(buf.P)
    add_head_skin(buf, dict(skin=S)); add_ears(buf, dict(skin=S, skin_sh=SH)); add_neck(buf, dict(skin_sh=SH))
    h1 = len(buf.P)
    SHIRT = '#F3F0EA'
    add_torso(buf, dict(skin=S, top=SHIRT), lambda cen, i, k, n: SHIRT)
    # vest overlay
    VEST_R = [(0.406, 0.097, 0.068, 0, 0.003), (0.452, 0.101, 0.072, 0, 0.004), (0.520, 0.105, 0.075, 0, 0.004),
              (0.590, 0.108, 0.075, 0, 0.002), (0.628, 0.110, 0.072, 0, 0.001), (0.652, 0.097, 0.061, 0, 0.0)]

    def vest(cen, i, k, n):
        x, y, z = cen
        if i == 0: return VEST_D
        if z > 0.015 and y > 0.578 and abs(x) < 0.004 + (y - 0.578) * (0.052 / 0.074):
            return None
        if y > 0.628 and z < -0.01 and abs(x) < 0.045:   # back neck opening
            return None
        return mix(VEST, '#D8C0A4', 0.35 * (i / 5.0))
    lathe(buf, VEST_R, TSEG, VEST, 'body', color_fn=vest, jit=0.045, cap_top=False, cap_bottom=False)
    # vest straps over shoulders
    for s in (-1, 1):
        box(buf, (s * 0.066, 0.646, -0.002), (0.042, 0.022, 0.100), VEST, 'body', rot=rotz(s * -0.22), jit=0.04)
    # V-neck trim
    for s in (-1, 1):
        box(buf, (s * 0.029, 0.616, 0.076), (0.010, 0.102, 0.010), '#DCC7AA', 'body', rot=rotz(s * 0.58), jit=0.02)
    # collar + tie
    add_collar(buf, dict(shirt=SHIRT), zf=0.012)
    box(buf, (0, 0.672, 0.056), (0.022, 0.018, 0.014), '#3E4C6E', 'body', rot=rotx(-0.14), jit=0.03)
    box(buf, (0, 0.622, 0.0745), (0.027, 0.088, 0.010), '#42507A', 'body', rot=rotx(-0.16), jit=0.03)
    lathe(buf, [(0.560, 0.0012, 0.002), (0.578, 0.014, 0.005), (0.584, 0.0135, 0.005)], 4, '#42507A', 'body', jit=0.02,
          cap_top=False, cap_bottom=False, phase=math.pi / 4)
    # arms (white shirt sleeves)
    arm_cfg = dict(ru=(0.041, 0.037), rf=(0.036, 0.032), col_u=lambda t: SHIRT, col_f=lambda t: SHIRT,
                   cuff=('#F8F6F1', 0.034, 0.022))
    leg_cfg = dict(rt=[0.055, 0.047], rk=0.043, rs=[0.043, 0.036], col_t='#2E3448', col_k='#2E3448', col_s='#2E3448',
                   fnt=lambda cen, i: '#2E3448', fns=lambda cen, i: '#2E3448')
    for side in ('L', 'R'):
        add_arm(buf, dict(skin=S, hand=(0.028, 0.034, 0.026), arm=arm_cfg), side)
        add_leg(buf, dict(skin=S, leg=leg_cfg,
                          shoe=dict(sole='#20252F', upper='#2C3344', toe='#39435A', accent='#2E3646', sole_layers=False)), side)
    mark_tint(buf, ['#CDB294', '#D4BA9B', '#D0B69B', '#B49A7C', '#DCC7AA'], 0.055)
    # --- hair: neat cool charcoal, side-swept fringe
    h2 = len(buf.P)
    hair_cap(buf, HAIR, LIT, lat_open=0.21, phi_open=0.90, lat_side=-0.56, nu=14, nv=6)
    hg = hair_lock_grad(HAIR, LIT)
    bangs = [(-0.066, 0.876, -0.078, 0.816, 0.026, (-0.002, 0, 0.004)),
             (-0.034, 0.886, -0.046, 0.806, 0.030, (-0.006, 0, 0.006)),
             (0.000, 0.890, -0.006, 0.802, 0.031, (-0.010, 0, 0.006)),
             (0.034, 0.888, 0.036, 0.806, 0.029, (-0.004, 0, 0.004)),
             (0.064, 0.880, 0.078, 0.816, 0.027, (0.004, 0, 0.004)),
             (0.086, 0.862, 0.096, 0.826, 0.022, (0.002, 0, 0.002)),
             (-0.086, 0.860, -0.094, 0.820, 0.023, (-0.002, 0, 0.002))]
    for (xb, yb, xt, yt, r0, bend) in bangs:
        b = _bang_base(xb, yb)
        var_y2 = yt + 0.034
        t = v3(xt, var_y2, _face_z(xt, var_y2) + 0.012)
        lock(buf, HAIR, b, t, r0 * 1.12, bend=bend, flat=(1.0, 0.5), color_fn=hg, tip_col=mix(HAIR, LIT, 0.35))
    for s in (-1, 1):
        lock(buf, HAIR, v3(s * 0.094, 0.866, 0.036), v3(s * 0.101, 0.778, 0.030), 0.023, bend=(s * 0.004, 0, 0.003),
             flat=(1.0, 0.6), color_fn=hg)
    # rounded top mass + cowlick
    ellipsoid(buf, (0.000, 0.905, -0.028), (0.102, 0.050, 0.088), 12, 6, HAIR, 'head', jit=0.05)
    ellipsoid(buf, (-0.040, 0.912, 0.022), (0.056, 0.030, 0.058), 9, 4, HAIR, 'head', jit=0.05, rot=roty(0.25) @ rotz(0.16))
    ellipsoid(buf, (0.046, 0.906, 0.012), (0.052, 0.030, 0.058), 9, 4, HAIR, 'head', jit=0.05, rot=roty(-0.25) @ rotz(-0.14))
    lock(buf, HAIR, v3(0.010, 0.938, 0.020), v3(0.030, 0.966, 0.052), 0.030, bend=(0.006, 0.0, 0.01), flat=(1.0, 0.6), color_fn=hg)
    lock(buf, HAIR, v3(-0.050, 0.928, -0.010), v3(-0.088, 0.950, -0.040), 0.034, bend=(-0.006, 0.0, 0.0), flat=(1.0, 0.7), color_fn=hg)
    lock(buf, HAIR, v3(0.060, 0.920, -0.030), v3(0.100, 0.936, -0.060), 0.034, bend=(0.006, 0.0, 0.0), flat=(1.0, 0.7), color_fn=hg)
    for (x, y) in ((-0.052, 0.780), (0.0, 0.776), (0.052, 0.780)):
        lock(buf, HAIR, v3(x, y, -0.088), v3(x * 1.05, y - 0.030, -0.104), 0.027, flat=(1.0, 0.75), color_fn=hg)
    # --- glasses (extra mesh, hideable when eye cosmetic is worn)
    ex = Buf(seed=203)
    gc = '#7A6A4C'
    for s in (-1, 1):
        ring_tube(ex, (s * 0.0375, 0.7955, 0.118), 0.0215, 0.0022, 20, 5, gc, 'head', jit=0.02)
    tube(ex, [v3(-0.017, 0.7985, 0.118), v3(0.0, 0.8015, 0.119), v3(0.017, 0.7985, 0.118)], 0.0019, 5, gc, 'head', jit=0.02, tip=False)
    for s in (-1, 1):
        tube(ex, [v3(s * 0.0585, 0.797, 0.116), v3(s * 0.078, 0.797, 0.086), v3(s * 0.099, 0.794, 0.034)], 0.0019, 5, gc, 'head', jit=0.02, tip=False)
    scale_range(buf, h0, h1); scale_range(buf, h2, len(buf.P)); scale_range(ex, 0, len(ex.P))
    fb = build_face_plate(); scale_face(fb)
    return buf, fb, ex


def build_girl1():
    S = '#F2C9A9'; SH = '#DEAB87'
    HAIR, LIT = '#885134', '#AE6F4A'
    CREAM, CREAM_L = '#F3E8D3', '#F8F0E0'
    CORAL, CORAL_D = '#E28174', '#CE6C62'
    buf = Buf(seed=303)
    h0 = len(buf.P)
    add_head_skin(buf, dict(skin=S)); add_ears(buf, dict(skin=S, skin_sh=SH)); add_neck(buf, dict(skin_sh=SH))
    h1 = len(buf.P)

    def top(cen, i, k, n):
        x, y, z = cen
        if i == 0: return CREAM_L
        return CREAM
    add_torso(buf, dict(skin=S, top=CREAM), top)
    # hem rib + coral stripe
    lathe(buf, [(0.398, 0.092, 0.064, 0, 0.002), (0.416, 0.093, 0.065, 0, 0.002)], 12, CREAM_L, 'body', jit=0.03)
    lathe(buf, [(0.4045, 0.0935, 0.0655, 0, 0.002), (0.4095, 0.0935, 0.0655, 0, 0.002)], 12, CORAL, 'body', jit=0.02)
    # zipper
    box(buf, (0, 0.535, 0.0735), (0.009, 0.228, 0.010), '#B4BCC2', 'body', rot=rotx(-0.015), jit=0.02)
    box(buf, (0.004, 0.648, 0.064), (0.012, 0.020, 0.008), '#D8DEE2', 'body', jit=0.02)
    # stand collar with coral stripe
    lathe(buf, [(0.668, 0.052, 0.046, 0, 0.004), (0.680, 0.051, 0.045, 0, 0.004), (0.688, 0.050, 0.044, 0, 0.004), (0.693, 0.050, 0.044, 0, 0.004), (0.702, 0.048, 0.042, 0, 0.004), (0.708, 0.047, 0.041, 0, 0.004)],
          12, CREAM, 'body', jit=0.03, color_fn=lambda cen, i, k, n: CORAL if i == 2 else CREAM_L)
    # white shirt collar peeking
    lathe(buf, [(0.692, 0.041, 0.037, 0, 0.004), (0.706, 0.039, 0.035, 0, 0.004)], 10, '#FAF8F5', 'body', jit=0.02)
    # pocket flaps
    for s in (-1, 1):
        box(buf, (s * 0.062, 0.492, torso_rz_at(0.492, 0.062, 0.003)), (0.034, 0.012, 0.008), CORAL_D, 'body', rot=rotz(s * -0.32) @ roty(s * 0.45), jit=0.03)
    arm_cfg = dict(ru=(0.046, 0.042), rf=(0.041, 0.037), col_u=lambda t: CORAL, col_f=lambda t: CORAL,
                   cuff=(CREAM_L, 0.0375, 0.03))
    leg_cfg = dict(rt=[0.050, 0.042], rk=0.038, rs=[0.038, 0.030], col_t=S, col_k=S, col_s=S,
                   fnt=lambda cen, i: S, fns=lambda cen, i: S if cen[1] > 0.152 else '#F5F3EF')
    for side in ('L', 'R'):
        add_arm(buf, dict(skin=S, hand=(0.027, 0.033, 0.025), arm=arm_cfg), side)
        add_leg(buf, dict(skin=S, leg=leg_cfg,
                          shoe=dict(sole='#F7F4EF', upper='#E68475', toe='#F8F5F0', accent='#F2A79A', sole_layers=True)), side)
    add_pleated_skirt(buf, '#3C4567', '#343C5B')
    mark_tint(buf, ['#F3E8D3', '#F8F0E0'], 0.05)
    # --- hair: warm auburn bob + side ponytail
    h2 = len(buf.P)
    hair_cap(buf, HAIR, LIT, lat_open=0.21, phi_open=0.86, lat_side=-0.74, nu=14, nv=7)
    hg = hair_lock_grad(HAIR, LIT)
    bangs = [(-0.076, 0.872, -0.088, 0.818, 0.026, (-0.004, 0, 0.004)),
             (-0.044, 0.884, -0.056, 0.806, 0.030, (-0.006, 0, 0.006)),
             (-0.008, 0.890, 0.004, 0.802, 0.030, (0.004, 0, 0.006)),
             (0.028, 0.888, 0.046, 0.806, 0.030, (0.006, 0, 0.006)),
             (0.058, 0.878, 0.078, 0.818, 0.027, (0.004, 0, 0.004)),
             (0.080, 0.862, 0.092, 0.826, 0.023, (0.002, 0, 0.002)),
             (-0.086, 0.858, -0.096, 0.824, 0.023, (-0.002, 0, 0.002))]
    for (xb, yb, xt, yt, r0, bend) in bangs:
        b = _bang_base(xb, yb)
        var_y2 = yt + 0.034
        t = v3(xt, var_y2, _face_z(xt, var_y2) + 0.012)
        lock(buf, HAIR, b, t, r0 * 1.14, bend=bend, flat=(1.0, 0.5), color_fn=hg, tip_col=mix(HAIR, LIT, 0.35))
    # bob side curtains (hugging cheeks)
    for s in (-1, 1):
        lock(buf, HAIR, v3(s * 0.090, 0.878, 0.010), v3(s * 0.100, 0.752, 0.024), 0.040, bend=(s * 0.008, 0, 0.004),
             flat=(0.48, 1.0), color_fn=hg, sections=4)
        lock(buf, HAIR, v3(s * 0.092, 0.850, 0.046), v3(s * 0.100, 0.766, 0.052), 0.026, bend=(s * 0.004, 0, 0.002),
             flat=(0.6, 1.0), color_fn=hg)
        lock(buf, HAIR, v3(s * 0.086, 0.862, -0.040), v3(s * 0.100, 0.756, -0.060), 0.038, bend=(s * 0.010, 0, 0),
             flat=(0.55, 1.1), color_fn=hg, sections=4)
    for x in (-0.048, 0.0, 0.048):
        lock(buf, HAIR, v3(x, 0.790, -0.085 - abs(x) * 0.12), v3(x * 1.12, 0.742, -0.098 - abs(x) * 0.08), 0.034,
             flat=(1.0, 0.8), color_fn=hg)
    # side ponytail (her left, screen right = +x) — tied high
    tie = v3(0.072, 0.918, -0.020)
    ellipsoid(buf, tie, (0.024, 0.024, 0.024), 7, 4, '#E9C46A', 'head', jit=0.03)
    ellipsoid(buf, (0.090, 0.920, -0.024), (0.034, 0.032, 0.036), 9, 5, HAIR, 'head', jit=0.05)
    pony = [((0.090, 0.924, -0.024), (0.118, 0.972, -0.012), 0.034, (0.012, 0.010, 0.0)),
            ((0.098, 0.924, -0.026), (0.174, 0.930, -0.004), 0.042, (0.030, 0.020, 0.0)),
            ((0.100, 0.914, -0.026), (0.190, 0.868, -0.006), 0.042, (0.036, 0.010, 0.004)),
            ((0.094, 0.906, -0.028), (0.168, 0.814, -0.020), 0.038, (0.034, -0.006, 0.0)),
            ((0.090, 0.906, -0.030), (0.124, 0.826, 0.020), 0.032, (0.020, 0.0, 0.012)),
            ((0.090, 0.920, -0.032), (0.156, 0.894, -0.062), 0.036, (0.030, 0.006, -0.010))]
    for (b, t, r0, bend) in pony:
        lock(buf, HAIR, v3(*b), v3(*t), r0, bend=bend, flat=(1.0, 0.8), color_fn=hg, sections=4)
    # star hairpin
    add_star(buf, (0.080, 0.858, _face_z(0.080, 0.858) + 0.020), 0.021, 0.0095, 0.008, '#EFC44E', 'head',
             rot=roty(0.62) @ rotz(-0.2))
    scale_range(buf, h0, h1); scale_range(buf, h2, len(buf.P))
    fb = build_face_plate(); scale_face(fb)
    return buf, fb, None


def build_girl2():
    S = '#EEC0A0'; SH = '#D8A987'
    HAIR, LIT = '#3B3E59', '#575C7E'
    LAV, LAV_D, LAV_L = '#BBA5CF', '#A28CB8', '#CDBADD'
    buf = Buf(seed=404)
    h0 = len(buf.P)
    add_head_skin(buf, dict(skin=S)); add_ears(buf, dict(skin=S, skin_sh=SH)); add_neck(buf, dict(skin_sh=SH))
    h1 = len(buf.P)

    def top(cen, i, k, n):
        x, y, z = cen
        if i == 0: return LAV_D
        return LAV
    add_torso(buf, dict(skin=S, top=LAV), top)
    SHIRT = '#F3F0EB'
    front_panel(buf, 0.412, 0.672, 0.021, SHIRT, halfw_top=0.026, off=0.0035)
    # cardigan front edge trims + buttons + pockets
    for s in (-1, 1):
        box(buf, (s * 0.027, 0.535, torso_rz_at(0.535, 0.027, 0.003)), (0.010, 0.235, 0.010), LAV_D, 'body', rot=rotz(s * 0.035), jit=0.025)
    for y in (0.468, 0.520, 0.572):
        ellipsoid(buf, (0.034, y, torso_rz_at(y, 0.034, 0.007)), (0.0065, 0.0065, 0.004), 6, 3, '#EDE3F5', 'body', jit=0.02)
    for s in (-1, 1):
        box(buf, (s * 0.066, 0.482, torso_rz_at(0.482, 0.066, 0.002)), (0.038, 0.026, 0.009), LAV_D, 'body', rot=roty(s * 0.55), jit=0.03)
    lathe(buf, [(0.398, 0.092, 0.064, 0, 0.002), (0.418, 0.094, 0.066, 0, 0.002)], 12, LAV_D, 'body', jit=0.03)
    # white shirt collar + navy ribbon bow
    add_collar(buf, dict(shirt=SHIRT))
    RIB = '#3D4A6B'
    for s in (-1, 1):
        ellipsoid(buf, (s * 0.022, 0.654, 0.060), (0.018, 0.012, 0.008), 7, 4, RIB, 'body', rot=rotz(s * 0.28), jit=0.03)
        box(buf, (s * 0.010, 0.634, 0.062), (0.010, 0.028, 0.006), RIB, 'body', rot=rotz(s * 0.28), jit=0.03)
    ellipsoid(buf, (0, 0.654, 0.064), (0.0075, 0.008, 0.007), 6, 4, darken(RIB, 1.1), 'body', jit=0.02)
    arm_cfg = dict(ru=(0.045, 0.041), rf=(0.040, 0.036), col_u=lambda t: LAV, col_f=lambda t: LAV,
                   cuff=(LAV_D, 0.0365, 0.028))
    leg_cfg = dict(rt=[0.050, 0.042], rk=0.038, rs=[0.038, 0.030], col_t=S, col_k=S, col_s=S,
                   fnt=lambda cen, i: S, fns=lambda cen, i: S if cen[1] > 0.150 else '#F5F3EF')
    for side in ('L', 'R'):
        add_arm(buf, dict(skin=S, hand=(0.027, 0.033, 0.025), arm=arm_cfg), side)
        add_leg(buf, dict(skin=S, leg=leg_cfg,
                          shoe=dict(sole='#252B39', upper='#2E3648', toe='#3B4560', accent='#2C3446', sole_layers=False)), side)
    add_pleated_skirt(buf, '#585560', '#4E4B56')
    mark_tint(buf, ['#BBA5CF', '#A28CB8'], 0.055)
    # --- hair: dark indigo hime-bob with straight fringe + lavender headband
    h2 = len(buf.P)
    hair_cap(buf, HAIR, LIT, lat_open=0.24, phi_open=0.88, lat_side=-0.86, nu=16, nv=8)
    hg = hair_lock_grad(HAIR, LIT)
    xs = [-0.080, -0.056, -0.030, -0.003, 0.026, 0.054, 0.079]
    for i, x in enumerate(xs):
        yt = 0.816 if abs(x) > 0.06 else 0.806
        b = _bang_base(x * 1.02, 0.888)
        yt2 = yt + 0.028
        t = v3(x * 1.04, yt2, _face_z(x * 1.04, yt2) + 0.012)
        lock(buf, HAIR, b, t, 0.0255, bend=(0, 0, 0.004), flat=(1.0, 0.5), color_fn=hg, tip_col=mix(HAIR, LIT, 0.3), sections=3)
    for s in (-1, 1):
        # side curtains down to jaw
        lock(buf, HAIR, v3(s * 0.090, 0.880, 0.012), v3(s * 0.097, 0.746, 0.022), 0.038, bend=(s * 0.007, 0, 0.002),
             flat=(0.46, 1.0), color_fn=hg, sections=4)
        lock(buf, HAIR, v3(s * 0.092, 0.852, 0.050), v3(s * 0.098, 0.756, 0.054), 0.027, bend=(s * 0.004, 0, 0.002),
             flat=(0.58, 1.0), color_fn=hg, sections=4)
        lock(buf, HAIR, v3(s * 0.086, 0.866, -0.038), v3(s * 0.100, 0.752, -0.058), 0.040, bend=(s * 0.010, 0, 0),
             flat=(0.52, 1.15), color_fn=hg, sections=4)
    for x in (-0.070, -0.036, 0.0, 0.036, 0.070):
        lock(buf, HAIR, v3(x, 0.792, -0.080 - abs(x) * 0.10), v3(x * 1.10, 0.736, -0.094 - abs(x) * 0.08), 0.036,
             flat=(1.0, 0.8), color_fn=hg, sections=3)
    # crown smoothness locks (top)
    ellipsoid(buf, (0.000, 0.902, -0.022), (0.104, 0.052, 0.092), 12, 6, HAIR, 'head', jit=0.05)
    # lavender headband over the top
    pts = []
    for i in range(13):
        t = -1.72 + 3.44 * i / 12
        pts.append(v3(0.118 * math.sin(t), 0.826 + 0.137 * math.cos(t), 0.004 + 0.020 * math.cos(t)))
    tube(buf, pts, 0.013, 6, '#CDBADC', 'head', flat=(1.0, 0.58), jit=0.035, tip=False)
    scale_range(buf, h0, h1); scale_range(buf, h2, len(buf.P))
    fb = build_face_plate(); scale_face(fb)
    return buf, fb, None


BUILDERS = {'boy1': build_boy1, 'boy2': build_boy2, 'girl1': build_girl1, 'girl2': build_girl2}
