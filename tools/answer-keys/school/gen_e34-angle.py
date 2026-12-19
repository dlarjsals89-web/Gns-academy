#!/usr/bin/env python3
"""초4-13 각도(e34-angle) ③ 응용·심화 — 학교 시험형 20회분.
범위: 각의 크기(도), 예각·둔각, 각도의 합과 차, 삼각형 세 각의 합 180°, 사각형 네 각의 합 360°, 직선이 이루는 각 180°, 시계 바늘이 이루는 각(정각·30분), 삼각자로 만든 각.
그림은 주어진 각도로 실제 좌표를 계산해 그린다(그림의 각과 문제의 수가 맞게)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)

META = dict(unit="e34-angle", tag="초4-13", title="각도", grade="초4")
KO = "ㄱㄴㄷㄹㅁㅂㅅㅇ"
DEG = lambda v: "%d°" % v
_mc = mc


def mc(r, ans, wrong, **kw):
    """각도 보기는 ±1° 같은 어색한 보기가 끼지 않게 10°, 20°, 5° 차이 나는 값으로 채운다"""
    if kw.get("fmt") is DEG:
        wrong = list(wrong) + [ans + 10, ans - 10, ans + 20, ans - 20, ans + 5, ans + 30]
    return _mc(r, ans, wrong, **kw)


# ---------------------------------------------------------------- 그림 도구
def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def svg_box(pts, body, pad=16):
    """점들을 모두 담는 크기로 그림 틀을 잡는다(늘인 변·글자가 잘리지 않게)"""
    x0 = min(p[0] for p in pts) - pad; y0 = min(p[1] for p in pts) - pad
    w = max(p[0] for p in pts) + pad - x0; h = max(p[1] for p in pts) + pad - y0
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%.1f %.1f %.1f %.1f" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (round(w), round(h), x0, y0, w, h, body)


def ln(a, b, w=1.2, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"%s/>' % (a[0], a[1], b[0], b[1], w, ' stroke-dasharray="3 2"' if dash else "")


def tx(p, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (p[0], p[1] + 4, anchor, s)


def dot(p):
    return '<circle cx="%.1f" cy="%.1f" r="2" fill="#000"/>' % p


def polar(p, deg, L):
    return (p[0] + L * math.cos(math.radians(deg)), p[1] + L * math.sin(math.radians(deg)))


def fit(pts, W, H, m=16):
    """수학 좌표(y 위로) 점들 → SVG 좌표로 옮기는 함수"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    s = min((W - 2 * m) / (max(xs) - min(xs) or 1), (H - 2 * m) / (max(ys) - min(ys) or 1))
    ox = (W - s * (max(xs) - min(xs))) / 2; oy = (H - s * (max(ys) - min(ys))) / 2
    return lambda p: (ox + (p[0] - min(xs)) * s, H - oy - (p[1] - min(ys)) * s)


def lab_at(V, P, Q, d=17):
    """V에서 P, Q로 가는 두 변 사이(각의 안쪽)에 글자 놓을 자리 (SVG 좌표)"""
    u = (P[0] - V[0], P[1] - V[1]); v = (Q[0] - V[0], Q[1] - V[1])
    nu, nv = math.hypot(*u), math.hypot(*v)
    b = (u[0] / nu + v[0] / nv, u[1] / nu + v[1] / nv)
    nb = math.hypot(*b) or 1
    half = math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / (nu * nv)))) / 2
    if half > 1e-6:
        d = max(d, min(12 / math.sin(half) + 2, 0.62 * min(nu, nv)))   # 글자 반폭 12px 가 두 변 사이에 들어가는 거리
    return (V[0] + d * b[0] / nb, V[1] + d * b[1] / nb)


def crowded(pts, gap=27):
    """글자 자리들이 서로 너무 가까운가(겹쳐 보임)"""
    return any(abs(p[0] - q[0]) < gap and abs(p[1] - q[1]) < 13 for i, p in enumerate(pts) for q in pts[:i])


def out_at(V, C, d=10):
    """꼭짓점 이름: 도형 중심 C의 반대쪽"""
    u = (V[0] - C[0], V[1] - C[1]); n = math.hypot(*u)
    return (V[0] + d * u[0] / n, V[1] + d * u[1] / n)


def polygon_from_angles(angles, lens):
    """내각(도) 목록과 앞쪽 n−2개 변의 길이 → 볼록다각형 꼭짓점(수학 좌표, 반시계). 닫히지 않거나 변이 음수면 None"""
    n = len(angles)
    P = [(0.0, 0.0)]; th = 0.0; dirs = []
    for k in range(n):
        dirs.append(th)
        th += 180 - angles[(k + 1) % n]
    for k in range(n - 2):
        P.append(polar(P[-1], dirs[k], lens[k]))
    # 마지막 두 변 길이 s, t:  P[n-2] + s·d(n-2) + t·d(n-1) = P0
    d1 = (math.cos(math.radians(dirs[n - 2])), math.sin(math.radians(dirs[n - 2])))
    d2 = (math.cos(math.radians(dirs[n - 1])), math.sin(math.radians(dirs[n - 1])))
    rx, ry = -P[-1][0], -P[-1][1]
    det = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(det) < 1e-9:
        return None
    s = (rx * d2[1] - ry * d2[0]) / det; t = (d1[0] * ry - d1[1] * rx) / det
    if s < 0.45 * max(lens) or t < 0.45 * max(lens):
        return None
    P.append(polar(P[-1], dirs[n - 2], s))
    return P


def angle_at(P, i):
    n = len(P); a, b, c = P[i - 1], P[i], P[(i + 1) % n]
    u = (a[0] - b[0], a[1] - b[1]); v = (c[0] - b[0], c[1] - b[1])
    return math.degrees(math.acos((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))


def rand_angles(r, n, lo, hi, step=5):
    tot = (n - 2) * 180
    for _ in range(5000):
        a = [r.randrange(lo, hi + 1, step) for _ in range(n - 1)]
        last = tot - sum(a)
        if lo <= last <= hi and last % step == 0:
            return a + [last]
    raise RuntimeError("각 뽑기 실패")


def draw_polygon(r, angles, W=200, H=110, labels=None, names=True):
    P = None
    for _ in range(2000):
        P = polygon_from_angles(angles, [r.uniform(0.8, 1.4) for _ in range(len(angles) - 2)])
        if P and max(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P))) <= 1.8 * min(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P))):
            break
        P = None
    if not P:
        return None, None
    sides = [math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P))]
    if max(sides) > 1.8 * min(sides):
        return None, None
    for i in range(len(P)):
        assert abs(angle_at(P, i) - angles[i]) < 1e-6
    # 가장 긴 변이 아래쪽 가로가 되게 돌린다(반시계 다각형이라 안쪽이 위)
    n = len(P)
    k = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    th = -math.atan2(P[(k + 1) % n][1] - P[k][1], P[(k + 1) % n][0] - P[k][0])
    P = [(x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)) for x, y in P]
    for i in range(n):
        assert abs(angle_at(P, i) - angles[i]) < 1e-6
    T = fit(P, W, H, 22)
    S = [T(p) for p in P]
    C = (sum(p[0] for p in S) / len(S), sum(p[1] for p in S) / len(S))
    body = '<polygon points="%s"/>' % " ".join("%.1f,%.1f" % p for p in S)
    spots = []
    for i, p in enumerate(S):
        if names:
            body += tx(out_at(p, C, 11), KO[i])
        if labels and labels[i]:
            sd = min(math.hypot(S[i - 1][0] - p[0], S[i - 1][1] - p[1]), math.hypot(S[(i + 1) % len(S)][0] - p[0], S[(i + 1) % len(S)][1] - p[1]))
            spots.append(lab_at(p, S[i - 1], S[(i + 1) % len(S)], min(26, max(17, 0.3 * sd))))
            body += tx(spots[-1], labels[i])
    if crowded(spots):
        return None, None
    return body, S


# ---------------------------------------------------------------- 선택형
def q1(r):
    pool = list(range(15, 180, 5))
    while True:
        xs = sorted(r.sample(pool, 5) + [r.choice([90, 180, 90])])
        kind = r.choice(["예각", "둔각"])
        f = (lambda v: 0 < v < 90) if kind == "예각" else (lambda v: 90 < v < 180)
        ans = sum(1 for v in xs if f(v))
        if 1 <= ans <= 4 and len(set(xs)) == 6:
            break
    r.shuffle(xs)
    wrong = [ans + 1, ans - 1, 6 - ans, ans + 2, sum(1 for v in xs if v >= 90) if kind == "둔각" else sum(1 for v in xs if v <= 90)]
    mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=-1, hi=6)   # (난수 흐름 유지용 — 결과는 쓰지 않음)
    # 정답 번호가 ②에 몰리지 않게: 정답 개수를 1~5 고르게 다시 정하고(r 과 별개의 난수), 각도를 바꿔 맞춘다. 보기는 1개~5개 고정.
    rr = random.Random(sum(v * (i + 3) for i, v in enumerate(xs)))
    target = 1 + (sum(xs) // 5 + xs[0] // 5 + xs[3] // 5) % 5
    yes = [v for v in pool if f(v)]; no = [v for v in pool if not f(v) and v != 90]
    while ans != target:
        idx = [i for i, v in enumerate(xs) if v not in (90, 180) and (f(v) if ans > target else not f(v))]
        i = rr.choice(idx)
        xs[i] = rr.choice([v for v in (no if ans > target else yes) if v not in xs])
        ans = sum(1 for v in xs if f(v))
    assert len(set(xs)) == 6 and 1 <= ans <= 5
    ch, an = ["%d개" % v for v in range(1, 6)], str(ans)
    return dict(type="mc", prompt="다음 각도 중에서 %s은 모두 몇 개입니까?\n%s" % (kind, ",  ".join(DEG(v) for v in xs)), choices=ch, answer=an,
                why="%s은 %s. 해당하는 것: %s." % (kind, "0°보다 크고 직각보다 작은 각" if kind == "예각" else "직각보다 크고 180°보다 작은 각",
                                                  ", ".join(DEG(v) for v in xs if f(v))), topic="예각과 둔각", level="하")


def q2(r):
    a = r.randint(60, 150); b = r.randint(20, 90); c = r.randint(15, a + b - 20)
    ans = a + b - c
    wrong = [a - b + c, a + b + c, ans + 10, ans - 10, a - b - c if a - b - c > 0 else ans + 20]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0)
    return dict(type="mc", prompt="다음을 계산하면 몇 도입니까?\n%d° + %d° − %d°" % (a, b, c), choices=ch, answer=an,
                why="%d + %d = %d, %d − %d = %d°." % (a, b, a + b, a + b, c, ans), topic="각도의 합과 차", level="하")


def q3(r):
    a = r.randrange(25, 110, 5); b = r.randrange(20, 150 - a, 5)
    ans = 180 - a - b
    assert ans > 0
    wrong = [360 - a - b, a + b, 90 - a + b if 90 - a + b > 0 else ans + 30, ans + 10, ans - 10, 180 - a]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0)
    return dict(type="mc", prompt="삼각형의 두 각의 크기가 %d°, %d°일 때, 나머지 한 각의 크기는 몇 도입니까?" % (a, b), choices=ch, answer=an,
                why="삼각형의 세 각의 합은 180°: 180 − %d − %d = %d°." % (a, b, ans), topic="삼각형의 세 각의 합", level="하")


def q4(r):
    body = None
    while body is None:
        ang = rand_angles(r, 4, 55, 140)
        k = r.randrange(4)
        ans = ang[k]
        giv = [v for i, v in enumerate(ang) if i != k]
        labels = [("㉠" if i == k else DEG(v)) for i, v in enumerate(ang)]
        body, S = draw_polygon(r, ang, 230, 125, labels, names=False)
    wrong = [180 - sum(giv) + 180 if 180 - sum(giv) + 180 != ans else ans + 20, ans + 10, ans - 10, 540 - sum(giv), abs(180 - sum(giv) % 180) or ans + 15]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0, hi=179)
    return dict(type="mc", prompt="그림과 같이 사각형의 세 각의 크기가 %s일 때, 각 ㉠의 크기는 몇 도입니까?" % ", ".join(DEG(v) for v in giv), figure=svg(230, 125, body), choices=ch, answer=an,
                why="사각형의 네 각의 합은 360°: 360 − %s = %d°." % (" − ".join(str(v) for v in giv), ans), topic="사각형의 네 각의 합", level="하")


def clock_angle(h, m):
    a = abs((30 * h + F(m, 2)) - 6 * m) % 360
    return min(a, 360 - a)


def clock_svg(h, m):
    c = (50, 50); R = 42
    body = '<circle cx="50" cy="50" r="42"/>' + dot(c)
    for k in range(12):
        t = math.radians(30 * k - 90)
        body += ln((50 + 37 * math.cos(t), 50 + 37 * math.sin(t)), (50 + 42 * math.cos(t), 50 + 42 * math.sin(t)))
        body += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="8" fill="#000" stroke="none">%d</text>' % (50 + 30 * math.cos(t), 53 + 30 * math.sin(t), k or 12)
    th = math.radians(30 * h + m / 2 - 90); tm = math.radians(6 * m - 90)
    body += ln(c, (50 + 20 * math.cos(th), 50 + 20 * math.sin(th)), w=2.4) + ln(c, (50 + 33 * math.cos(tm), 50 + 33 * math.sin(tm)), w=1.4)
    return svg(100, 100, body)


def q5(r):
    h = r.choice([1, 2, 4, 5, 7, 8, 10, 11, 3, 9])
    ans = clock_angle(h, 0)
    assert ans == min(30 * h, 360 - 30 * h)
    wrong = [30 * h, 360 - 30 * h, 30 * (h - 1), ans + 30, ans - 30, 6 * h]
    ch, an = mc(r, int(ans), wrong, fmt=DEG, lo=0, hi=180)
    return dict(type="mc", prompt="시계가 %d시를 가리킬 때, 긴바늘과 짧은바늘이 이루는 작은 쪽의 각의 크기는 몇 도입니까?" % h, figure=clock_svg(h, 0),
                choices=ch, answer=an, why="숫자 사이 한 칸은 360 ÷ 12 = 30°. %d칸이므로 %d°." % (int(ans) // 30, int(ans)), topic="시계와 각도", level="중")


def straight_svg(parts, labels, W=240, H=95):
    """직선 위 한 점에서 그은 반직선들 — parts: 왼쪽→오른쪽으로 나뉜 각(합 180)"""
    O = (W / 2, H - 20); L = H - 28
    body = ln((O[0] - L - 15, O[1]), (O[0] + L + 15, O[1]))
    cum = 0; rays = [0]
    for p in parts[:-1]:
        cum += p; rays.append(cum)
    rays.append(180)
    for t in rays[1:-1]:
        body += ln(O, polar(O, -t, L))
    for i, p in enumerate(parts):
        mid = (rays[i] + rays[i + 1]) / 2
        d = min(58, max(30, 13 / math.sin(math.radians(p / 2)) + 2))
        body += tx(polar(O, -mid, d), labels[i])
    body += dot(O)
    return svg(W, H, body)


def q6(r):
    while True:
        a = r.randrange(25, 100, 5); b = r.randrange(25, 100, 5)
        x = 180 - a - b
        if 25 <= x <= 120:
            break
    pos = r.randrange(3)
    parts = [a, b]; parts.insert(pos, x)
    labels = [DEG(v) for v in parts]; labels[pos] = "㉠"
    wrong = [360 - a - b, a + b, 90 - a + b if 90 - a + b > 0 else x + 20, x + 10, x - 10, 180 - a]
    ch, an = mc(r, x, wrong, fmt=DEG, lo=0)
    return dict(type="mc", prompt="직선 위의 한 점에서 반직선 2개를 그었더니 그림과 같이 세 각이 생겼습니다. 두 각이 %s, %s일 때, 각 ㉠의 크기는 몇 도입니까?" % (DEG(a), DEG(b)), figure=straight_svg(parts, labels),
                choices=ch, answer=an, why="직선이 이루는 각은 180°: 180 − %d − %d = %d°." % (a, b, x), topic="직선이 이루는 각", level="중")


def q7(r):
    body = None
    while body is None:
        ang = rand_angles(r, 4, 60, 135)
        ext = 180 - ang[3]
        body, S = draw_polygon(r, ang, 210, 115, [DEG(ang[0]), DEG(ang[1]), DEG(ang[2]), ""], names=False)
    # 꼭짓점 4(ㄹ)에서 변 3→4 를 늘린다
    A, B = S[2], S[3]
    d = (B[0] - A[0], B[1] - A[1]); n = math.hypot(*d)
    E = (B[0] + 30 * d[0] / n, B[1] + 30 * d[1] / n)
    LB = lab_at(B, E, S[0], 17)
    body += ln(B, E, dash=False) + tx(LB, "㉠")
    wrong = [ang[3], 360 - ang[0] - ang[1] - ang[2] + 10, ext + 10, ext - 10, 180 - ext + 20, ang[0] + ang[1] + ang[2] - 90]
    ch, an = mc(r, ext, wrong, fmt=DEG, lo=0, hi=179)
    return dict(type="mc", prompt="세 각의 크기가 %s, %s, %s인 사각형의 한 변을 그림과 같이 늘였습니다. 각 ㉠의 크기는 몇 도입니까?" % (DEG(ang[0]), DEG(ang[1]), DEG(ang[2])), figure=svg_box(S + [E, LB], body), choices=ch, answer=an,
                why="나머지 한 각은 360 − %d − %d − %d = %d°, 직선이 이루는 각 180°에서 ㉠ = 180 − %d = %d°." % (ang[0], ang[1], ang[2], ang[3], ang[3], ext),
                topic="사각형의 각과 직선", level="중")


def q8(r):
    body = None
    while body is None:
        ang = rand_angles(r, 3, 35, 95)
        A, B = ang[0], ang[1]
        ans = A + B
        body, S = draw_polygon(r, ang, 230, 110, [DEG(A), DEG(B), ""], names=False)
    P, Q = S[1], S[2]
    d = (Q[0] - P[0], Q[1] - P[1]); n = math.hypot(*d)
    E = (Q[0] + 40 * d[0] / n, Q[1] + 40 * d[1] / n)
    LB = lab_at(Q, E, S[0], 17)
    body += ln(Q, E) + tx(LB, "㉠")
    wrong = [180 - ans, ang[2], ans + 10, ans - 10, 180 - A, 360 - ans]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0, hi=179)
    return dict(type="mc", prompt="두 각의 크기가 %s, %s인 삼각형의 한 변을 그림과 같이 늘였습니다. 각 ㉠의 크기는 몇 도입니까?" % (DEG(A), DEG(B)), figure=svg_box(S + [E, LB], body), choices=ch, answer=an,
                why="나머지 한 각 180 − %d − %d = %d°, ㉠ = 180 − %d = %d°." % (A, B, ang[2], ang[2], ans), topic="삼각형의 각과 직선", level="중")


def q9(r):
    while True:
        c = r.randrange(30, 120, 5); k = r.choice([2, 3, 4])
        if (180 - c) % (k + 1) == 0:
            x = (180 - c) // (k + 1)
            if x >= 15:
                break
    ans = k * x
    parts = [c, k * x, x]
    labels = [DEG(c), "㉠", "㉡"]
    if r.random() < 0.5:
        parts = parts[::-1]; labels = labels[::-1]
    wrong = [x, 180 - c, (180 - c) // k, ans + 10, ans - 10, 180 - x]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0)
    return dict(type="mc", prompt="직선 위의 한 점에서 반직선 2개를 그어 그림과 같이 %s, ㉠, ㉡의 세 각이 생겼습니다. 각 ㉠의 크기가 각 ㉡의 크기의 %d배일 때, 각 ㉠의 크기는 몇 도입니까?" % (DEG(c), k),
                figure=straight_svg(parts, labels), choices=ch, answer=an,
                why="㉠ + ㉡ = 180 − %d = %d°, ㉡의 %d배: %d ÷ %d = %d°, ㉠ = %d°." % (c, 180 - c, k + 1, 180 - c, k + 1, x, ans), topic="직선이 이루는 각", level="상")


def q10(r):
    """시각 5개 중 두 바늘이 이루는 작은 쪽 각이 예각(둔각)인 것 하나 고르기 — 정각과 30분을 섞는다"""
    T = [(h, 0, min(30 * h, 360 - 30 * h)) for h in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11)] + [(h, 30, abs(30 * h - 165)) for h in range(1, 12)]
    for h, m, a in T:
        assert F(a) == clock_angle(h, m) and 0 < a < 180
    kind = r.choice(["예각", "둔각"])
    f = (lambda a: a < 90) if kind == "예각" else (lambda a: a > 90)
    while True:
        good = r.choice([t for t in T if f(t[2])])
        opts = [good] + r.sample([t for t in T if not f(t[2])], 4)
        if sum(1 for t in opts if t[1] == 30) >= 3 and good[1] == 30:
            break
    r.shuffle(opts)
    assert sum(1 for t in opts if f(t[2])) == 1
    nm = lambda t: "%d시" % t[0] + (" %d분" % t[1] if t[1] else "")
    return dict(type="mc", prompt="다음 중 시계의 긴바늘과 짧은바늘이 이루는 작은 쪽의 각이 %s인 시각은 어느 것입니까?" % kind,
                choices=[nm(t) for t in opts], answer=str(opts.index(good) + 1),
                why="30분일 때 짧은바늘은 두 숫자의 한가운데(15° 더 간 곳)에 있다. " + ", ".join("%s %d°" % (nm(t), t[2]) for t in opts) + " → %s은 %s." % (kind, nm(good)),
                topic="시계와 각도", level="상")


def q11(r):
    body = None
    while body is None:
        ang = rand_angles(r, 5, 80, 140)
        k = r.randrange(5)
        ans = ang[k]
        giv = [v for i, v in enumerate(ang) if i != k]
        labels = [("㉠" if i == k else DEG(v)) for i, v in enumerate(ang)]
        body, S = draw_polygon(r, ang, 240, 150, labels, names=False)
    wrong = [360 - sum(giv) if 360 - sum(giv) > 0 else ans + 20, 720 - sum(giv), ans + 10, ans - 10, ans + 20]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0, hi=179)
    return dict(type="mc", prompt="오각형의 네 각의 크기가 %s일 때, 나머지 한 각 ㉠의 크기는 몇 도입니까?" % ", ".join(DEG(v) for v in giv), figure=svg(240, 150, body),
                choices=ch, answer=an, why="오각형은 삼각형 3개로 나뉘므로 다섯 각의 합은 180 × 3 = 540°: 540 − %s = %d°." % (" − ".join(map(str, giv)), ans),
                topic="오각형의 다섯 각의 합", level="상")


def cevian_fig(r, A, B1, B2, C, show):
    """삼각형 ㄱㄴㄷ, 변 ㄱㄷ 위의 점 ㄹ. 각: ㄱ=A, ㄱㄴㄹ=B1, ㄹㄴㄷ=B2, ㄷ=C (수학 좌표로 계산)"""
    Bp, Cp = (0.0, 0.0), (1.0, 0.0)
    B = B1 + B2
    # A: B에서 각 B, C에서 각 C
    t = math.tan
    xa = t(math.radians(C)) / (t(math.radians(B)) + t(math.radians(C))) if B != 90 and C != 90 else None
    Ap = polar(Bp, B, math.sin(math.radians(C)) / math.sin(math.radians(A)))
    # D: C에서 A 쪽으로, B에서 각 B2 방향 직선과 AC의 교점
    d = (math.cos(math.radians(B2)), math.sin(math.radians(B2)))
    e = (Ap[0] - Cp[0], Ap[1] - Cp[1])
    det = d[0] * (-e[1]) - d[1] * (-e[0])
    s = ((Cp[0]) * (-e[1]) - (Cp[1]) * (-e[0])) / det
    Dp = (s * d[0], s * d[1])
    T = fit([Ap, Bp, Cp], 250, 150, 20)
    a, b, c, dd = T(Ap), T(Bp), T(Cp), T(Dp)
    G = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)
    body = '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>' % (a + b + c) + ln(b, dd)
    body += tx(out_at(a, G, 10), "ㄱ") + tx(out_at(b, G, 10), "ㄴ") + tx(out_at(c, G, 10), "ㄷ") + tx(out_at(dd, b, 11), "ㄹ")
    spots = [lab_at(a, b, c, 22), lab_at(b, a, dd, 28), lab_at(b, dd, c, 30), lab_at(c, a, b, 24)]
    if crowded(spots) or math.hypot(a[0] - dd[0], a[1] - dd[1]) < 30 or math.hypot(c[0] - dd[0], c[1] - dd[1]) < 30:
        return None, None
    body += "".join(tx(sp, t) for sp, t in zip(spots, show))
    # 계산한 그림이 맞는지
    def ang(V, P, Q):
        u = (P[0] - V[0], P[1] - V[1]); v = (Q[0] - V[0], Q[1] - V[1])
        return math.degrees(math.acos((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))
    assert abs(ang(Ap, Bp, Cp) - A) < 1e-6 and abs(ang(Bp, Ap, Dp) - B1) < 1e-6 and abs(ang(Bp, Dp, Cp) - B2) < 1e-6 and abs(ang(Cp, Ap, Bp) - C) < 1e-6
    return svg(250, 150, body), ang(Dp, Bp, Cp)


def q12(r):
    while True:
        A = r.randrange(40, 90, 5); C = r.randrange(35, 80, 5); B = 180 - A - C
        if B >= 50:
            B1 = r.randrange(25, B - 24, 5); B2 = B - B1
            if B2 >= 25:
                fig, bdc = cevian_fig(r, A, B1, B2, C, [DEG(A), DEG(B1), "㉠", DEG(C)])
                if fig:
                    break
    ans = B2
    assert abs(bdc - (A + B1)) < 1e-6
    wrong = [180 - A - C, A + B1, 180 - A - B1, B2 + 10, B2 + 5, abs(B2 - 10) or 50]
    ch, an = mc(r, ans, wrong, fmt=DEG, lo=0)
    return dict(type="mc", prompt="삼각형 ㄱㄴㄷ의 변 ㄱㄷ 위에 점 ㄹ을 잡고 선분 ㄴㄹ을 그었습니다. 각 ㄴㄱㄷ이 %s, 각 ㄱㄴㄹ이 %s, 각 ㄱㄷㄴ이 %s일 때, 각 ㉠(각 ㄹㄴㄷ)의 크기는 몇 도입니까?" % (DEG(A), DEG(B1), DEG(C)), figure=fig, choices=ch, answer=an,
                why="삼각형 ㄱㄴㄷ에서 각 ㄱㄴㄷ = 180 − %d − %d = %d°, ㉠ = %d − %d = %d°." % (A, C, B, B, B1, ans), topic="삼각형의 세 각의 합 활용", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    kind = r.choice(["사3", "사2", "삼2"])
    if kind == "사3":
        while True:
            a = r.randrange(30, 175, 5)
            if (360 - a) % 3 == 0 and (360 - a) // 3 < 180:
                break
        ans = (360 - a) // 3
        prompt = "사각형의 네 각 중에서 세 각의 크기가 모두 같고, 나머지 한 각의 크기는 %d°입니다. 크기가 같은 세 각 중 한 각의 크기는 몇 도입니까?" % a
        why = "360 − %d = %d°, %d ÷ 3 = %d°." % (a, 360 - a, 360 - a, ans)
        topic = "사각형의 네 각의 합"
    elif kind == "사2":
        while True:
            a = r.randrange(50, 140, 5); b = r.randrange(50, 140, 5)
            if a != b and (360 - a - b) % 2 == 0 and 50 <= (360 - a - b) // 2 <= 150 and (360 - a - b) // 2 not in (a, b):
                break
        ans = (360 - a - b) // 2
        prompt = "사각형의 네 각 중에서 두 각의 크기는 %d°, %d°이고, 나머지 두 각의 크기는 서로 같습니다. 크기가 같은 두 각 중 한 각의 크기는 몇 도입니까?" % (a, b)
        why = "360 − %d − %d = %d°, %d ÷ 2 = %d°." % (a, b, 360 - a - b, 360 - a - b, ans)
        topic = "사각형의 네 각의 합"
    else:
        while True:
            a = r.randrange(20, 150, 2)
            if a % 10 and a != 60:
                break
        ans = (180 - a) // 2
        prompt = "삼각형의 세 각 중에서 한 각의 크기는 %d°이고, 나머지 두 각의 크기는 서로 같습니다. 크기가 같은 두 각 중 한 각의 크기는 몇 도입니까?" % a
        why = "180 − %d = %d°, %d ÷ 2 = %d°." % (a, 180 - a, 180 - a, ans)
        topic = "삼각형의 세 각의 합"
    return dict(type="short", prompt=prompt, answer=str(ans), accept=["%d°" % ans, "%d도" % ans], unit="°", why=why, topic=topic, level="중")


SQ_NOTE = "(삼각자의 세 각: 30°, 60°, 90° / 45°, 45°, 90°)"


def rt_mark(V, P, Q, d=7):
    """V에서 P, Q 방향의 직각 표시 (SVG 좌표)"""
    def u(A):
        L = math.hypot(A[0] - V[0], A[1] - V[1]); return ((A[0] - V[0]) / L, (A[1] - V[1]) / L)
    a, b = u(P), u(Q)
    p1 = (V[0] + d * a[0], V[1] + d * a[1]); p2 = (V[0] + d * (a[0] + b[0]), V[1] + d * (a[1] + b[1])); p3 = (V[0] + d * b[0], V[1] + d * b[1])
    return '<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" stroke-width="0.9"/>' % (p1 + p2 + p3)


def arc_mark(V, P, Q, rad=12):
    """V에서 P 쪽과 Q 쪽 사이(180° 미만)의 호 (SVG 좌표)"""
    t1 = math.atan2(P[1] - V[1], P[0] - V[0]); t2 = math.atan2(Q[1] - V[1], Q[0] - V[0])
    d = (t2 - t1 + math.pi) % (2 * math.pi) - math.pi
    pts = [(V[0] + rad * math.cos(t1 + d * k / 16), V[1] + rad * math.sin(t1 + d * k / 16)) for k in range(17)]
    return '<polyline points="%s" stroke-width="0.9"/>' % " ".join("%.1f,%.1f" % q for q in pts)


def ang_deg(V, P, Q):
    u = (P[0] - V[0], P[1] - V[1]); v = (Q[0] - V[0], Q[1] - V[1])
    return math.degrees(math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))))


def s14_cross(al, be, ask):
    """한 직선 위에 두 삼각자를 겹쳐 놓음: 왼쪽 ㄱ에 al°, 오른쪽 ㄴ에 be°. 빗변이 ㅁ에서 만남.
    ㉠ = 각 ㄱㅁㄴ = 180 − al − be,  ㉡ = 각 ㄱㅁㄹ(㉠ 옆, 직선 ㄴㄹ 위) = al + be"""
    W = 10.0
    L, R = (0.0, 0.0), (W, 0.0)
    x = W * math.tan(math.radians(be)) / (math.tan(math.radians(al)) + math.tan(math.radians(be)))
    a, b = x + 0.18 * W, (W - x) + 0.18 * W          # 빗변이 두 삼각자 안에서 만나도록, 너무 높지 않게
    P1, T1 = (a, 0.0), (a, a * math.tan(math.radians(al)))
    P2, T2 = (W - b, 0.0), (W - b, b * math.tan(math.radians(be)))
    X = (x, x * math.tan(math.radians(al)))
    assert x < a and W - x < b
    pts = [L, R, P1, T1, P2, T2, X]
    T = fit(pts + [(W / 2, -0.13 * max(T1[1], T2[1], W))], 220, 92, 10)       # 아래 꼭짓점 글자 자리
    S = {k: T(p) for k, p in zip(["L", "R", "P1", "T1", "P2", "T2", "X"], pts)}
    # 그림의 각이 문제의 수와 맞는지
    assert abs(ang_deg(S["L"], S["R"], S["T1"]) - al) < 1e-6 and abs(ang_deg(S["R"], S["L"], S["T2"]) - be) < 1e-6
    assert abs(ang_deg(S["X"], S["L"], S["R"]) - (180 - al - be)) < 1e-6 and abs(ang_deg(S["X"], S["L"], S["T2"]) - (al + be)) < 1e-6
    body = ln((S["L"][0] - 12, S["L"][1]), (S["R"][0] + 12, S["R"][1]))
    body += '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>' % (S["L"] + S["P1"] + S["T1"])
    body += '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>' % (S["R"] + S["P2"] + S["T2"])
    body += rt_mark(S["P1"], S["L"], S["T1"]) + rt_mark(S["P2"], S["R"], S["T2"])
    body += tx((S["L"][0], S["L"][1] + 10), "ㄱ") + tx((S["R"][0], S["R"][1] + 10), "ㄴ")
    body += tx((S["T1"][0] + 9, S["T1"][1]), "ㄷ") + tx((S["T2"][0] - 9, S["T2"][1]), "ㄹ") + tx((S["X"][0], S["X"][1] - 12), "ㅁ")
    if ask == "㉠":
        body += tx(lab_at(S["X"], S["L"], S["R"], 16), "㉠")
    else:
        body += tx(lab_at(S["X"], S["L"], S["T2"], 14), "㉡")
    return svg(220, 92, body)


def s14_join(a, b, ask, a_sq, b_sq):
    """꼭짓점 ㅇ에 두 삼각자의 각 a°, b°를 이어 붙임. 한 변은 직선 위(오른쪽). ㉠ = a + b, ㉡ = 180 − (a + b) (직선 위 나머지 각)"""
    O = (0.0, 0.0)

    def tri(phi, th, s, kind):
        """ㅇ에서 방향 phi, 길이 s인 변 위에 각 th를 둔 삼각자 → (다음 변 끝점, 꼭짓점들, 직각 꼭짓점)"""
        A = (s * math.cos(math.radians(phi)), s * math.sin(math.radians(phi)))
        if th == 90:
            s2 = s if kind == 45 else s * math.sqrt(3)
            B = (s2 * math.cos(math.radians(phi + 90)), s2 * math.sin(math.radians(phi + 90)))
            return B, [O, A, B], O, (A, B)
        s2 = s / math.cos(math.radians(th))
        B = (s2 * math.cos(math.radians(phi + th)), s2 * math.sin(math.radians(phi + th)))
        return B, [O, A, B], A, (O, B)
    B1, t1, r1, rr1 = tri(0, a, 1.0, a_sq)
    L1 = math.hypot(*B1)
    B2, t2, r2, rr2 = tri(a, b, L1, b_sq)
    pts = t1 + t2 + [(-0.6 * max(L1, 1), 0.0)]
    ext = max(max(abs(q[0]) for q in pts), max(abs(q[1]) for q in pts))
    top = max(q[1] for q in pts)
    T = fit(pts + [(0.0, -0.13 * ext), (0.0, top + 0.1 * ext)], 200, 96, 8)       # 위·아래 꼭짓점 글자 자리
    P = lambda q: T(q)
    body = ln(P((-0.6 * max(L1, 1), 0.0)), P(t1[1])) if ask == "㉡" else ""
    for t, rv, (u1, u2) in ((t1, r1, rr1), (t2, r2, rr2)):
        body += '<polygon points="%s"/>' % " ".join("%.1f,%.1f" % P(q) for q in t)
        body += rt_mark(P(rv), P(u1), P(u2))
    Os, A1s, B2s = P(O), P(t1[1]), P(B2)
    assert abs(ang_deg(Os, A1s, B2s) - (a + b)) < 1e-6
    body += tx((Os[0], Os[1] + 10), "ㅇ") + tx((A1s[0] + 6, A1s[1] + 10), "ㄱ")
    Bs = P(B1)
    body += tx((Bs[0] + 9, Bs[1] - 2), "ㄴ") + tx((B2s[0] - 4, B2s[1] - 9), "ㄷ")
    if ask == "㉠":
        body += arc_mark(Os, A1s, B2s, 11) + tx(lab_at(Os, A1s, B2s, 21), "㉠")
    else:
        Ls = P((-0.6 * max(L1, 1), 0.0))
        body += arc_mark(Os, Ls, B2s, 11) + tx(lab_at(Os, Ls, B2s, 21), "㉡")
    return svg(200, 96, body)


def s14(r):
    """(12/20 현행) 시계 짧은바늘 0.5°/분 계산(경시형) → 삼각자 두 장을 겹치거나 이어 붙여 만든 각 (초4 교과서·단원평가 단골)"""
    if r.random() < 0.5:
        al, be = r.choice([(30, 45), (60, 45), (45, 30), (45, 60)])
        ask = "㉠"          # ㉡(각 ㄱㅁㄹ) 자리는 세로 변과 겹쳐 그림이 헷갈려서 쓰지 않는다
        fig = s14_cross(al, be, ask)
        left = "30°, 60°, 90°" if al != 45 else "45°, 45°, 90°"
        ans = 180 - al - be if ask == "㉠" else al + be
        prompt = ("한 쌍의 삼각자를 그림과 같이 직선 위에 겹쳐 놓았습니다. 두 삼각자의 빗변이 점 ㅁ에서 만날 때, 각 %s의 크기는 몇 도인지 구하시오. %s (풀이 과정을 쓰시오.)"
                  % (ask, SQ_NOTE))
        if ask == "㉠":
            model = ("각 ㅁㄱㄴ은 %d°, 각 ㅁㄴㄱ은 %d°입니다(삼각자의 각). 삼각형 ㄱㄴㅁ의 세 각의 합은 180°이므로 ㉠ = 180° − %d° − %d° = %d°." % (al, be, al, be, ans))
            rub2 = "삼각형 ㄱㄴㅁ의 세 각의 합 180°를 이용하여 식을 세움(180 − %d − %d)" % (al, be)
        else:
            model = ("각 ㅁㄱㄴ은 %d°, 각 ㅁㄴㄱ은 %d°입니다(삼각자의 각). 삼각형 ㄱㄴㅁ에서 각 ㄱㅁㄴ = 180° − %d° − %d° = %d°. 직선이 이루는 각은 180°이므로 ㉡ = 180° − %d° = %d°."
                     % (al, be, al, be, 180 - al - be, 180 - al - be, ans))
            rub2 = "삼각형의 세 각의 합 180°로 각 ㄱㅁㄴ = %d°를 구하고, 직선이 이루는 각 180°를 이용함" % (180 - al - be)
        keyp = ["각 ㅁㄱㄴ = %d°, 각 ㅁㄴㄱ = %d°" % (al, be), "%s = %d°" % (ask, ans)]
        rub1 = "삼각자의 각을 찾아 각 ㅁㄱㄴ = %d°, 각 ㅁㄴㄱ = %d°라고 씀" % (al, be)
        topic = "삼각자를 겹쳐 만든 각"
        assert ans == (180 - al - be if ask == "㉠" else al + be) and 0 < ans < 180
    else:
        a, b, a_sq, b_sq = r.choice([(30, 45, 30, 45), (60, 45, 30, 45), (45, 30, 45, 30), (45, 60, 45, 30), (90, 45, 30, 45), (90, 30, 45, 30), (90, 60, 45, 30), (45, 90, 45, 30)])
        ask = r.choice(["㉠", "㉡"]) if a + b < 180 else "㉠"
        if a + b == 90 or a + b > 150:
            ask = "㉠"
        fig = s14_join(a, b, ask, a_sq, b_sq)
        ans = a + b if ask == "㉠" else 180 - a - b
        if ask == "㉠":
            prompt = "한 쌍의 삼각자를 그림과 같이 꼭짓점 ㅇ에서 변끼리 꼭 맞게 이어 붙였습니다. 각 ㉠(각 ㄱㅇㄷ)의 크기는 몇 도인지 구하시오. %s (풀이 과정을 쓰시오.)" % SQ_NOTE
            model = "각 ㄱㅇㄴ은 %d°, 각 ㄴㅇㄷ은 %d°입니다(삼각자의 각). ㉠ = %d° + %d° = %d°." % (a, b, a, b, ans)
            rub2 = "두 각을 더하는 식을 세움(%d + %d)" % (a, b)
        else:
            prompt = ("한 쌍의 삼각자를 그림과 같이 꼭짓점 ㅇ에서 변끼리 꼭 맞게 이어 붙이고, 변 ㅇㄱ을 늘여 직선을 그었습니다. 각 ㉡의 크기는 몇 도인지 구하시오. %s (풀이 과정을 쓰시오.)"
                      % SQ_NOTE)
            model = "각 ㄱㅇㄴ은 %d°, 각 ㄴㅇㄷ은 %d°이므로 각 ㄱㅇㄷ = %d° + %d° = %d°. 직선이 이루는 각은 180°이므로 ㉡ = 180° − %d° = %d°." % (a, b, a, b, a + b, a + b, ans)
            rub2 = "각 ㄱㅇㄷ = %d°를 구하고 직선이 이루는 각 180°를 이용함(180 − %d)" % (a + b, a + b)
        keyp = ["각 ㄱㅇㄴ = %d°, 각 ㄴㅇㄷ = %d°" % (a, b), "%s = %d°" % (ask, ans)]
        rub1 = "삼각자의 각을 찾아 각 ㄱㅇㄴ = %d°, 각 ㄴㅇㄷ = %d°라고 씀" % (a, b)
        topic = "삼각자를 이어 붙여 만든 각"
    prompt = prompt
    return dict(type="essay", prompt=prompt, figure=fig, answer="%d°" % ans, h=24, model=model, keyPoints=keyp,
                rubric=[{"text": rub1, "points": 3}, {"text": rub2, "points": 3}, {"text": "%s = %d°" % (ask, ans), "points": 2}],
                topic=topic, level="중상")


def quad_diag_fig(a1, b, c1, a2, c2):
    """사각형 ㄱㄴㄷㄹ, 대각선 ㄱㄷ. 삼각형 ㄱㄴㄷ(ㄱ=a1, ㄴ=b, ㄷ=c1), 삼각형 ㄱㄷㄹ(ㄱ=a2, ㄷ=c2)."""
    Ap, Cp = (0.0, 1.0), (0.0, -1.0)   # 임시: A 위, C 아래 → 나중에 회전 필요 없음(fit)
    L = 2.0
    # 삼각형 ACB: B는 왼쪽. A에서 AC 방향(아래, -90°)에서 시계 방향으로 a1 → 왼쪽
    AB = L * math.sin(math.radians(c1)) / math.sin(math.radians(b))
    Bp = polar(Ap, -90 - a1, AB)
    AD = L * math.sin(math.radians(c2)) / math.sin(math.radians(180 - a2 - c2))
    Dp = polar(Ap, -90 + a2, AD)
    pts = [Ap, Bp, Cp, Dp]
    for i, want in enumerate([a1 + a2, b, c1 + c2, 180 - a2 - c2]):
        assert abs(angle_at(pts, i) - want) < 1e-6, (i, angle_at(pts, i), want)
    T = fit(pts, 220, 140, 20)
    S = [T(p) for p in pts]
    return S


def s15(r):
    while True:
        a1 = r.randrange(30, 80, 5); b = r.randrange(50, 110, 5); c1 = 180 - a1 - b
        a2 = r.randrange(30, 80, 5); c2 = r.randrange(30, 80, 5); d = 180 - a2 - c2
        if c1 >= 30 and d >= 50 and a1 + a2 < 160 and c1 + c2 < 160 and a1 != a2:
            S = quad_diag_fig(a1, b, c1, a2, c2)
            spots = [lab_at(S[0], S[1], S[2], 24), lab_at(S[1], S[0], S[2], 18), lab_at(S[3], S[2], S[0], 18)]
            if not crowded(spots):
                break
    G = (sum(p[0] for p in S) / 4, sum(p[1] for p in S) / 4)
    body = '<polygon points="%s"/>' % " ".join("%.1f,%.1f" % p for p in S) + ln(S[0], S[2])
    body += "".join(tx(out_at(p, G, 10), KO[i]) for i, p in enumerate(S))
    body += "".join(tx(sp, t) for sp, t in zip(spots, [DEG(a1), DEG(b), DEG(d)]))
    prompt = ("사각형 ㄱㄴㄷㄹ에 대각선 ㄱㄷ을 그었습니다. 각 ㄴㄱㄷ은 %d°, 각 ㄱㄴㄷ은 %d°, 각 ㄴㄷㄹ은 %d°, 각 ㄱㄹㄷ은 %d°입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 각 ㄱㄷㄴ의 크기는 몇 도입니까?\n(2) 각 ㄷㄱㄹ의 크기는 몇 도입니까?") % (a1, b, c1 + c2, d)
    model = "(1) 삼각형 ㄱㄴㄷ에서 180 − %d − %d = %d°. (2) 각 ㄱㄷㄹ = %d − %d = %d°, 삼각형 ㄱㄷㄹ에서 각 ㄷㄱㄹ = 180 − %d − %d = %d°." % (
        a1, b, c1, c1 + c2, c1, c2, c2, d, a2)
    return dict(type="essay", prompt=prompt, figure=svg(220, 140, body), answer="(1) %d° (2) %d°" % (c1, a2), h=36, model=model,
                keyPoints=["(1) %d°" % c1, "각 ㄱㄷㄹ %d°" % c2, "(2) %d°" % a2],
                rubric=[{"text": "삼각형 ㄱㄴㄷ의 세 각의 합 180°를 이용함", "points": 2}, {"text": "(1) %d°" % c1, "points": 2},
                        {"text": "각 ㄱㄷㄹ = %d − %d = %d°를 구함" % (c1 + c2, c1, c2), "points": 3}, {"text": "(2) %d°" % a2, "points": 3}],
                topic="삼각형으로 나누어 각 구하기", level="상")


def s16_fig(a, b, c, o, d):
    # O 원점, OA 방향 150°(왼쪽 위), OB 방향 150°+o (왼쪽 아래 쪽으로)
    O = (0.0, 0.0)
    tA = 180 - o / 2; tB = 180 + o / 2
    OA = math.sin(math.radians(b)) / math.sin(math.radians(o)); OB = math.sin(math.radians(a)) / math.sin(math.radians(o))
    Ap, Bp = polar(O, tA, OA), polar(O, tB, OB)
    sc = 1.0
    OC = sc * math.sin(math.radians(d)) / math.sin(math.radians(o)); OD = sc * math.sin(math.radians(c)) / math.sin(math.radians(o))
    Cp, Dp = polar(O, tA + 180, OC), polar(O, tB + 180, OD)
    def ang(V, P, Q):
        u = (P[0] - V[0], P[1] - V[1]); v = (Q[0] - V[0], Q[1] - V[1])
        return math.degrees(math.acos((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))
    assert abs(ang(Ap, O, Bp) - a) < 1e-6 and abs(ang(Bp, O, Ap) - b) < 1e-6 and abs(ang(Cp, O, Dp) - c) < 1e-6 and abs(ang(Dp, O, Cp) - d) < 1e-6
    T = fit([Ap, Bp, Cp, Dp], 250, 130, 18)
    A_, B_, C_, D_, O_ = T(Ap), T(Bp), T(Cp), T(Dp), T(O)
    body = ln(A_, C_) + ln(B_, D_) + ln(A_, B_) + ln(C_, D_)
    body += tx(out_at(A_, O_, 10), "ㄱ") + tx(out_at(B_, O_, 10), "ㄴ") + tx(out_at(C_, O_, 10), "ㄷ") + tx(out_at(D_, O_, 10), "ㄹ")
    body += tx((O_[0], O_[1] - 12), "ㅇ")
    spots = [lab_at(A_, O_, B_, 20), lab_at(B_, O_, A_, 20), lab_at(C_, O_, D_, 20), lab_at(D_, O_, C_, 18)]
    if crowded(spots + [(O_[0], O_[1] - 12)]):
        return None
    body += "".join(tx(sp, t) for sp, t in zip(spots, [DEG(a), DEG(b), DEG(c), "㉠"]))
    return body


def s16(r):
    while True:
        a = r.randrange(35, 85, 5); b = r.randrange(35, 85, 5); c = r.randrange(35, 90, 5)
        o = 180 - a - b; d = 180 - c - o
        if 40 <= o <= 100 and d >= 35 and c != a and d != b:
            body = s16_fig(a, b, c, o, d)
            if body:
                break
    prompt = ("두 선분 ㄱㄷ과 ㄴㄹ이 점 ㅇ에서 만나고, 선분 ㄱㄴ과 선분 ㄷㄹ을 그었습니다. 각 ㅇㄱㄴ은 %s, 각 ㅇㄴㄱ은 %s, 각 ㅇㄷㄹ은 %s입니다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 각 ㄱㅇㄴ의 크기는 몇 도입니까?\n(2) 각 ㉠(각 ㅇㄹㄷ)의 크기는 몇 도입니까?") % (DEG(a), DEG(b), DEG(c))
    model = ("(1) 삼각형 ㄱㄴㅇ에서 180 − %d − %d = %d°. (2) 직선 ㄱㄷ이 이루는 각은 180°이므로 각 ㄴㅇㄷ = 180 − %d = %d°, 직선 ㄴㄹ에서 각 ㄷㅇㄹ = 180 − %d = %d°. "
             "삼각형 ㄷㄹㅇ에서 ㉠ = 180 − %d − %d = %d°.") % (a, b, o, o, 180 - o, 180 - o, o, c, o, d)
    return dict(type="essay", prompt=prompt, figure=svg(250, 130, body), answer="(1) %d° (2) %d°" % (o, d), h=44, model=model,
                keyPoints=["(1) %d°" % o, "각 ㄷㅇㄹ = 각 ㄱㅇㄴ = %d° (직선 180° 이용)" % o, "(2) %d°" % d],
                rubric=[{"text": "삼각형 ㄱㄴㅇ의 세 각의 합으로 (1) %d°를 구함" % o, "points": 4},
                        {"text": "직선이 이루는 각 180°를 이용하여 각 ㄷㅇㄹ = %d°임을 설명함" % o, "points": 5},
                        {"text": "삼각형 ㄷㄹㅇ에서 (2) %d°를 구함" % d, "points": 5}],
                topic="직선과 삼각형의 각", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
