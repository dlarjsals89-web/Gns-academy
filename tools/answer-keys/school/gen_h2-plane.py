#!/usr/bin/env python3
"""공수2-01 좌표평면 ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3). 출제팀 13.
범위: 두 점 사이의 거리, 선분의 내분점, 삼각형의 무게중심(내분점의 활용). 외분점은 2022 개정 교육과정 밖이라 내지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t13_h2util import *

META = dict(unit="h2-plane", tag="공수2-01", title="좌표평면", grade="공통수학2")
TUP = lambda t: pt(*t)


def ri(r, a, b, no0=False):
    while True:
        v = r.randint(a, b)
        if not (no0 and v == 0):
            return v


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        A = (ri(r, -5, 5, 1), ri(r, -5, 5, 1)); B = (ri(r, -5, 6, 1), ri(r, -5, 5, 1))
        dx, dy = B[0] - A[0], B[1] - A[1]
        if dx and dy and abs(dx) != abs(dy) and min(A + B) < 0:
            break
    s = dx * dx + dy * dy
    assert s == dist2(A, B)
    wr = [(A[0] + B[0]) ** 2 + (A[1] + B[1]) ** 2, (abs(dx) + abs(dy)) ** 2, abs(dx * dx - dy * dy), (A[0] - B[1]) ** 2 + (A[1] - B[0]) ** 2]
    ch, a = mcb(r, s, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="두 점 %s, %s 사이의 거리는?" % (P("A", *A), P("B", *B)), choices=ch, answer=a,
                why="AB = √((%d)^2 + (%d)^2) = √%d = %s." % (dx, dy, s, sqp(s)), topic="두 점 사이의 거리", level="하")


def q2(r):
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (1, 4)])
    while True:
        A = (r.randint(-5, 4), r.randint(-5, 4))
        u, w = r.randint(-2, 2), r.randint(-2, 2)
        if u and w:
            break
    B = (A[0] + (m + n) * u, A[1] + (m + n) * w)
    Pp = tuple(F(n * A[i] + m * B[i], m + n) for i in range(2))
    assert all(x.denominator == 1 for x in Pp)
    sw = tuple(F(m * A[i] + n * B[i], m + n) for i in range(2))
    mid = tuple(F(A[i] + B[i], 2) for i in range(2))
    wr = [sw, mid, (Pp[1], Pp[0]), (sw[0], Pp[1]), (Pp[0], sw[1]), (-Pp[0], Pp[1]), (Pp[0], -Pp[1])]
    if m != n:
        wr.insert(1, tuple(F(m * B[i] - n * A[i], m - n) for i in range(2)))
    ch, a = mcb(r, Pp, wr, fmt=TUP)
    return dict(type="mc", prompt="두 점 %s, %s에 대하여 선분 AB를 %d : %d로 내분하는 점의 좌표는?" % (P("A", *A), P("B", *B), m, n),
                choices=ch, answer=a, why="((%d×%d + %d×%d)/%d, (%d×%d + %d×%d)/%d) = %s." % (m, B[0], n, A[0], m + n, m, B[1], n, A[1], m + n, ptp(*Pp)),
                topic="선분의 내분점", level="하")


def q3(r):
    while True:
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6)); G = (r.randint(-3, 3), r.randint(-3, 3))
        C = (3 * G[0] - A[0] - B[0], 3 * G[1] - A[1] - B[1])
        if area2(A, B, C) and max(map(abs, C)) <= 12 and A != B:
            break
    assert (A[0] + B[0] + C[0], A[1] + B[1] + C[1]) == (3 * G[0], 3 * G[1])
    ans = C[0] + C[1]
    sg, sa, sb = G[0] + G[1], A[0] + A[1], B[0] + B[1]
    wr = [sg - sa - sb, 3 * sg + sa + sb, 2 * sg - sa - sb, -ans, 3 * sg - sa + sb]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, b)를 꼭짓점으로 하는 삼각형 ABC의 무게중심의 좌표가 %s일 때, a + b의 값은?" % (P("A", *A), P("B", *B), pt(*G)),
                choices=ch, answer=a, why="(%d + %d + a)/3 = %d, (%d + %d + b)/3 = %d에서 a = %d, b = %d. a + b = %d." % (A[0], B[0], G[0], A[1], B[1], G[1], C[0], C[1], ans),
                topic="삼각형의 무게중심", level="하")


def q4(r):
    while True:
        A = (ri(r, -5, 5), ri(r, 1, 6) * r.choice([1, -1])); B = (ri(r, -5, 6), ri(r, -6, 6, 1))
        if A[0] == B[0] or A[1] == B[1]:
            continue
        p = F(B[0] ** 2 + B[1] ** 2 - A[0] ** 2 - A[1] ** 2, 2 * (B[0] - A[0]))
        if p.denominator == 1 and abs(p) <= 9 and p not in (A[0], B[0]):
            break
    p = int(p)
    assert dist2(A, (p, 0)) == dist2(B, (p, 0))
    qy = F(B[0] ** 2 + B[1] ** 2 - A[0] ** 2 - A[1] ** 2, 2 * (B[1] - A[1]))
    wr = [qy, -p, F(A[0] + B[0], 2), p + 1, p - 1]
    ch, a = mcb(r, p, wr)
    return dict(type="mc", prompt="두 점 %s, %s에서 같은 거리에 있는 x축 위의 점 P의 x좌표는?" % (P("A", *A), P("B", *B)), choices=ch, answer=a,
                why="P(p, 0)이라 하면 AP^2 = BP^2에서 (p − %d)^2 + %d = (p − %d)^2 + %d, p = %d." % (A[0], A[1] ** 2, B[0], B[1] ** 2, p),
                topic="두 점 사이의 거리", level="중")


def q5(r):
    while True:
        A, B, C = [(r.randint(-5, 5), r.randint(-5, 5)) for _ in range(3)]
        if area2(A, B, C) and len({A, B, C}) == 3:
            D = (A[0] + C[0] - B[0], A[1] + C[1] - B[1])
            if max(map(abs, D)) <= 10:
                break
    Dl = tuple(map(F, D))
    wr = [tuple(map(F, (A[0] + B[0] - C[0], A[1] + B[1] - C[1]))), tuple(map(F, (B[0] + C[0] - A[0], B[1] + C[1] - A[1]))),
          (F(A[0] + C[0], 2), F(A[1] + C[1], 2)), (Dl[1], Dl[0]), (-Dl[0], Dl[1]), (Dl[0], -Dl[1])]
    ch, a = mcb(r, Dl, wr, fmt=TUP)
    return dict(type="mc", prompt="평행사변형 ABCD의 세 꼭짓점이 %s, %s, %s일 때, 꼭짓점 D의 좌표는?" % (P("A", *A), P("B", *B), P("C", *C)),
                choices=ch, answer=a, why="두 대각선 AC, BD의 중점이 일치하므로 D = A + C − B = %s." % ptp(*D), topic="내분점(중점)의 활용", level="중")


def q6(r):
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); B = (r.randint(-5, 5), r.randint(-5, 5)); c = r.randint(-5, 6)
        if A[0] == B[0] or A[1] == B[1] or c == B[1]:
            continue
        a = B[0] - F((A[1] - B[1]) * (c - B[1]), A[0] - B[0])
        if a.denominator == 1 and abs(a) <= 12:
            break
    a = int(a); C = (a, c)
    assert dist2(A, C) == dist2(A, B) + dist2(B, C) and area2(A, B, C)
    wa = A[0] - F((B[1] - A[1]) * (c - A[1]), B[0] - A[0])
    wr = [wa, B[0] + F((A[1] - B[1]) * (c - B[1]), A[0] - B[0]), -a, a + 1, a - 2]
    ch, an = mcb(r, a, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, %d)를 꼭짓점으로 하는 삼각형 ABC가 ∠B = 90°인 직각삼각형일 때, a의 값은?" % (P("A", *A), P("B", *B), c),
                choices=ch, answer=an, why="AC^2 = AB^2 + BC^2: %d = %d + %d이 되는 a = %d." % (dist2(A, C), dist2(A, B), dist2(B, C), a),
                topic="두 점 사이의 거리와 직각삼각형", level="중")


def q7(r):
    for _ in range(500):
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6))
        # x(t) = A0 + t(B0 - A0) < 0, y(t) = A1 + t(B1 - A1) > 0, 0 < t < 1
        lo, hi = F(0), F(1)
        ok = True
        for (a0, d, sgn) in ((A[0], B[0] - A[0], -1), (A[1], B[1] - A[1], 1)):
            # sgn*(a0 + t d) > 0
            if d == 0:
                ok = ok and sgn * a0 > 0
                continue
            t0 = F(-a0, d)
            if sgn * d > 0:
                lo = max(lo, t0)
            else:
                hi = min(hi, t0)
        if ok and 0 < lo < hi < 1:
            break
    else:
        raise AssertionError("q7")
    # 확인: 구간 안쪽/바깥쪽 몇 점
    for t in (lo + (hi - lo) / 3, (lo + hi) / 2):
        x, y = A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]); assert x < 0 < y
    for t in (lo - F(1, 1000), hi + F(1, 1000)):
        x, y = A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]); assert not (x < 0 < y)
    ans = (lo, hi)
    wr = [(1 - hi, 1 - lo), (F(0), hi), (lo, F(1)), (F(0), lo), (hi, F(1)), (lo / 2, hi / 2)]
    ch, a = mcb(r, ans, wr, fmt=lambda iv: "%s < t < %s" % (fs(iv[0]), fs(iv[1])))
    return dict(type="mc", prompt="두 점 %s, %s에 대하여 선분 AB를 t : (1 − t)로 내분하는 점이 제2사분면 위에 있도록 하는 실수 t의 값의 범위는? (단, 0 < t < 1)" % (P("A", *A), P("B", *B)),
                choices=ch, answer=a, why="내분점 ((1 − t)×%d + t×%d, (1 − t)×%d + t×%d)의 x좌표 < 0, y좌표 > 0을 풀면 %s < t < %s." % (A[0], B[0], A[1], B[1], plain(lo), plain(hi)),
                topic="선분의 내분점", level="중")


def q8(r):
    while True:
        p, q = r.randint(-4, 5), r.randint(-4, 5)
        a1 = r.randint(-5, 6); a2 = p + q - a1
        N = p * p + q * q - 2 * a1 * a2
        if a1 != a2 and N > 0 and a1 * a2 != 0 and not isq(N) and N <= 80:
            break
    sols = [a for a in range(-60, 61) if (p - a) ** 2 + (a - q) ** 2 == N]
    assert sorted(sols) == sorted([a1, a2])
    ans = a1 * a2
    wr = [a1 + a2, 2 * ans, -ans, F(N, 2), p * q]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="두 점 A(%d, a), B(a, %d) 사이의 거리가 %s일 때, 모든 실수 a의 값의 곱은?" % (p, q, sqf(N)), choices=ch, answer=a,
                why="(a − %d)^2 + (%d − a)^2 = %d을 정리하면 2a^2 − %da + %d = 0, 두 근의 곱 %d." % (p, q, N, 2 * (p + q), p * p + q * q - N, ans),
                topic="두 점 사이의 거리", level="중")


def q9(r):
    while True:
        A = (r.randint(-5, 5), ri(r, -5, 5, 1)); B = (r.randint(-5, 6), ri(r, -5, 5, 1))
        if A[0] != B[0] and (A[0] + B[0]) % 2 != 0 or (A[0] != B[0] and r.random() < 0.4):
            break
    S = A[0] ** 2 + A[1] ** 2 + B[0] ** 2 + B[1] ** 2
    f = lambda p: dist2(A, (p, 0)) + dist2(B, (p, 0))
    p0 = F(A[0] + B[0], 2)
    ans = f(p0)
    assert ans == S - F((A[0] + B[0]) ** 2, 2) and all(f(p0 + d) > ans for d in (F(1, 100), F(-1, 100), 1, -1))
    wr = [S, (A[0] - B[0]) ** 2 + A[1] ** 2 + B[1] ** 2, A[1] ** 2 + B[1] ** 2, ans + F(1, 2), f(int(p0) if p0.denominator == 1 else int(p0 + F(1, 2)))]
    ch, a = mcb(r, ans, wr, lo=0)
    return dict(type="mc", prompt="두 점 %s, %s와 x축 위의 점 P에 대하여 AP^2 + BP^2의 최솟값은?" % (P("A", *A), P("B", *B)), choices=ch, answer=a,
                why="P(p, 0): AP^2 + BP^2 = 2p^2 − %dp + %d = 2(p − %s)^2 + %s. 최솟값 %s." % (2 * (A[0] + B[0]), S, plain(p0), plain(ans), plain(ans)),
                topic="거리의 제곱의 최솟값", level="중상")


def q10(r):
    while True:
        a, b, c = r.randint(4, 12), r.randint(3, 10), r.randint(3, 10)
        if a < b + c and b < a + c and c < a + b and b != c and (2 * b * b + 2 * c * c - a * a) > 0:
            break
    am2 = F(2 * b * b + 2 * c * c - a * a, 4)
    x = F(c * c - b * b, 2 * a); y2 = c * c - (x + F(a, 2)) ** 2      # B(−a/2, 0), C(a/2, 0), M = 원점
    assert y2 > 0 and (x - F(a, 2)) ** 2 + y2 == b * b and x * x + y2 == am2
    wr = [F(2 * b * b + 2 * c * c - a * a, 2), F(b * b + c * c - a * a, 2), F(b * b + c * c, 2), F(b * b + c * c - a * a, 4), am2 + F(a * a, 4)]
    ch, an = mcb(r, am2, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="삼각형 ABC에서 AB = %d, AC = %d, BC = %d이고 변 BC의 중점을 M이라 할 때, 선분 AM의 길이는?" % (c, b, a), choices=ch, answer=an,
                why="중선정리 AB^2 + AC^2 = 2(AM^2 + BM^2): %d + %d = 2(AM^2 + %s), AM^2 = %s, AM = %s." % (c * c, b * b, plain(F(a * a, 4)), plain(am2), sqp(am2)),
                topic="중선정리(파푸스의 정리)", level="중상")


def q11(r):
    while True:
        A = (r.randint(-4, 4), r.randint(-4, 4))
        u, v = r.sample(PYV, 2)
        if u[0] * v[1] - u[1] * v[0] == 0:
            continue
        lu, lv = isqrt(u[0] ** 2 + u[1] ** 2), isqrt(v[0] ** 2 + v[1] ** 2)
        if lu == lv:
            continue
        B = (A[0] + u[0], A[1] + u[1]); C = (A[0] + v[0], A[1] + v[1])
        D = tuple(F(lv * B[i] + lu * C[i], lu + lv) for i in range(2))
        if max(map(abs, B + C)) <= 14 and all(x.denominator in (1, 2, 3, 5) for x in D):
            break
    import math
    ang = lambda P1, P2: math.atan2(float(P2[1] - A[1]), float(P2[0] - A[0])) - math.atan2(float(P1[1] - A[1]), float(P1[0] - A[0]))
    t1, t2 = abs(ang(B, D)) % (2 * math.pi), abs(ang(D, C)) % (2 * math.pi)
    t1, t2 = min(t1, 2 * math.pi - t1), min(t2, 2 * math.pi - t2)
    assert abs(t1 - t2) < 1e-9
    ans = D[0] + D[1]
    sw = tuple(F(lu * B[i] + lv * C[i], lu + lv) for i in range(2))
    wr = [sw[0] + sw[1], F(B[0] + C[0] + B[1] + C[1], 2), ans + 1, ans - 1, -ans]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, %s를 꼭짓점으로 하는 삼각형 ABC에서 ∠A의 이등분선이 변 BC와 만나는 점을 D(p, q)라 할 때, p + q의 값은? (단, BD : DC = AB : AC이다.)"
                % (P("A", *A), P("B", *B), P("C", *C)), choices=ch, answer=a,
                why="AB = %d, AC = %d이므로 D는 선분 BC를 %d : %d로 내분하는 점 %s. p + q = %s." % (lu, lv, lu, lv, ptp(*D), plain(ans)),
                topic="내분점과 각의 이등분선", level="상")


def q12(r):
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
    while True:
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6)); G = (r.randint(-3, 3), r.randint(-3, 3))
        C = (3 * G[0] - A[0] - B[0], 3 * G[1] - A[1] - B[1])
        if area2(A, B, C) and max(map(abs, C)) <= 12:
            break
    ip = lambda X, Y: tuple(F(n * X[i] + m * Y[i], m + n) for i in range(2))
    D, E, Fp = ip(A, B), ip(B, C), ip(C, A)
    assert ((D[0] + E[0] + Fp[0]) / 3, (D[1] + E[1] + Fp[1]) / 3) == G
    ans = C[0] + C[1]
    sg, sa, sb = G[0] + G[1], A[0] + A[1], B[0] + B[1]
    wr = [sg - sa - sb, 3 * sg + sa + sb, F(3 * sg * (m + n), m) - sa - sb, 3 * sg - sa + sb, -ans]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, b)를 꼭짓점으로 하는 삼각형 ABC에서 세 변 AB, BC, CA를 각각 %d : %d로 내분하는 점을 D, E, F라 하자. 삼각형 DEF의 무게중심의 좌표가 %s일 때, a + b의 값은?"
                % (P("A", *A), P("B", *B), m, n, pt(*G)), choices=ch, answer=a,
                why="삼각형 DEF의 무게중심은 삼각형 ABC의 무게중심과 같다. (%d + %d + a)/3 = %d, (%d + %d + b)/3 = %d → a + b = %d." % (A[0], B[0], G[0], A[1], B[1], G[1], ans),
                topic="무게중심의 성질", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    want = r.choice([x for x in range(-6, 7) if x])          # 답 P(t, t)가 회차마다 고르게 나오도록 t를 먼저 정함 (검수팀)
    for _ in range(200000):
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6))
        den = 2 * (B[0] + B[1] - A[0] - A[1])
        if den == 0 or A == B:
            continue
        t = F(B[0] ** 2 + B[1] ** 2 - A[0] ** 2 - A[1] ** 2, den)
        if t == want:
            break
    else:
        raise AssertionError("s13")
    t = int(t)
    assert dist2(A, (t, t)) == dist2(B, (t, t))
    sols = [s for s in range(-50, 51) if dist2(A, (s, s)) == dist2(B, (s, s))]
    assert sols == [t]
    return dict(type="short", prompt="두 점 %s, %s에서 같은 거리에 있는 직선 y = x 위의 점 P의 좌표를 구하시오." % (P("A", *A), P("B", *B)),
                answer="(%d, %d)" % (t, t), accept=["(%d,%d)" % (t, t), "P(%d, %d)" % (t, t)],
                why="P(a, a)라 하면 AP^2 = BP^2에서 a = %d." % t, topic="두 점 사이의 거리", level="중")


def lat_pts(R2):
    return [(x, y) for x in range(-isqrt(R2), isqrt(R2) + 1) for y in range(-isqrt(R2), isqrt(R2) + 1) if x * x + y * y == R2]


def eq2(X, Y):
    """PX^2 = PY^2 → ax + by = c (정수, 약분)"""
    a, b, c = 2 * (Y[0] - X[0]), 2 * (Y[1] - X[1]), Y[0] ** 2 + Y[1] ** 2 - X[0] ** 2 - X[1] ** 2
    g = gcd(gcd(abs(a), abs(b)), abs(c)) or 1
    if a < 0 or (a == 0 and b < 0):
        g = -g
    return a // g, b // g, c // g


def s14(r):
    while True:
        O = (r.randint(-3, 3), r.randint(-3, 3)); R2 = r.choice([5, 10, 13, 25, 25, 50, 65])
        vs = r.sample(lat_pts(R2), 3)
        A, B, C = [(O[0] + v[0], O[1] + v[1]) for v in vs]
        if area2(A, B, C) and max(map(abs, A + B + C)) <= 11:
            break
    e1, e2 = eq2(A, B), eq2(B, C)
    det = e1[0] * e2[1] - e1[1] * e2[0]
    x = F(e1[2] * e2[1] - e1[1] * e2[2], det); y = F(e1[0] * e2[2] - e1[2] * e2[0], det)
    assert (x, y) == O and dist2(A, O) == dist2(B, O) == dist2(C, O) == R2
    E1 = lin([(e1[0], "x"), (e1[1], "y")], str(e1[2]), "p"); E2 = lin([(e2[0], "x"), (e2[1], "y")], str(e2[2]), "p")
    return dict(type="essay", prompt="세 점 %s, %s, %s를 꼭짓점으로 하는 삼각형 ABC의 외심의 좌표를 구하시오. (단, 외심은 세 꼭짓점에서 같은 거리에 있는 점이다.) (풀이 과정을 쓰시오.)"
                % (P("A", *A), P("B", *B), P("C", *C)), answer=ptp(*O), h=46,
                model="외심을 P(x, y)라 하면 PA^2 = PB^2에서 %s, PB^2 = PC^2에서 %s. 연립하면 x = %d, y = %d이므로 외심은 %s." % (E1, E2, O[0], O[1], ptp(*O)),
                keyPoints=["PA = PB → " + E1, "PB = PC → " + E2, "외심 " + ptp(*O)],
                rubric=[{"text": "PA^2 = PB^2에서 식 %s 을 세움" % E1, "points": 3}, {"text": "PB^2 = PC^2(또는 PA^2 = PC^2)에서 식 %s 을 세움" % E2, "points": 3},
                        {"text": "외심의 좌표 %s" % ptp(*O), "points": 2}],
                topic="두 점 사이의 거리의 활용", level="중상")


def s15(r):
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (4, 3)])
    while True:
        A = (r.randint(-6, 6), r.randint(-6, 6))
        u, w = r.randint(-2, 2), r.randint(-2, 2)
        B = (A[0] + (m + n) * u, A[1] + (m + n) * w)
        if (u or w) and area2((0, 0), A, B) and max(map(abs, B)) <= 12:
            break
    Pp = tuple(F(n * A[i] + m * B[i], m + n) for i in range(2))
    assert all(x.denominator == 1 for x in Pp)
    assert area2((0, 0), A, Pp) * n == area2((0, 0), Pp, B) * m      # 넓이비 확인
    op2 = Pp[0] ** 2 + Pp[1] ** 2
    prompt = ("원점 O와 두 점 %s, %s에 대하여 선분 AB 위의 점 P가\n(삼각형 OAP의 넓이) : (삼각형 OPB의 넓이) = %d : %d\n일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) AP : PB를 구하시오.\n(2) 점 P의 좌표와 선분 OP의 길이를 구하시오.") % (P("A", *A), P("B", *B), m, n)
    return dict(type="essay", prompt=prompt, answer="(1) %d : %d (2) P%s, OP = %s" % (m, n, ptp(*Pp), sqp(op2)), h=52,
                model="(1) 두 삼각형은 밑변 AP, PB에 대한 높이(점 O와 직선 AB 사이의 거리)가 같으므로 AP : PB = %d : %d. "
                      "(2) P는 선분 AB를 %d : %d로 내분하는 점: ((%d×%d + %d×%d)/%d, (%d×%d + %d×%d)/%d) = %s, OP = %s."
                      % (m, n, m, n, m, B[0], n, A[0], m + n, m, B[1], n, A[1], m + n, ptp(*Pp), ("√%s = %s" % (plain(op2), sqp(op2))) if "√" + plain(op2) != sqp(op2) else sqp(op2)),
                keyPoints=["높이가 같으므로 넓이비 = 밑변의 비", "AP : PB = %d : %d" % (m, n), "P%s" % ptp(*Pp), "OP = %s" % sqp(op2)],
                rubric=[{"text": "(1) 높이가 같음을 이용하여 AP : PB = %d : %d" % (m, n), "points": 3},
                        {"text": "(2) 내분점 공식에 바르게 대입", "points": 3}, {"text": "점 P의 좌표 %s" % ptp(*Pp), "points": 2},
                        {"text": "OP = %s" % sqp(op2), "points": 2}],
                topic="내분점과 넓이의 비", level="상")


def s16(r):
    while True:
        pts = [(r.randint(-5, 6), r.randint(-5, 6)) for _ in range(3)]
        sx, sy = sum(p[0] for p in pts), sum(p[1] for p in pts)
        if area2(*pts) and sx % 3 == 0 and sy % 3 == 0 and sx != 0 and sy != 0:
            break
    A, B, C = pts
    S = sum(p[0] ** 2 + p[1] ** 2 for p in pts)
    f = lambda x, y: sum(dist2(p, (x, y)) for p in pts)
    x1 = F(sx, 3); m1 = f(x1, 0)
    assert m1 == S - F(sx * sx, 3) and all(f(x1 + d, 0) > m1 for d in (F(1, 50), F(-1, 50)))
    G = (F(sx, 3), F(sy, 3)); m2 = f(*G)
    assert m2 == S - F(sx * sx, 3) - F(sy * sy, 3)
    assert all(f(G[0] + dx, G[1] + dy) > m2 for dx in (-F(1, 50), 0, F(1, 50)) for dy in (-F(1, 50), 0, F(1, 50)) if dx or dy)
    prompt = ("세 점 %s, %s, %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 점 P가 x축 위를 움직일 때, PA^2 + PB^2 + PC^2의 최솟값을 구하시오.\n"
              "(2) 점 P가 좌표평면 위를 움직일 때, PA^2 + PB^2 + PC^2의 최솟값과 그때의 점 P의 좌표를 구하시오.") % (P("A", *A), P("B", *B), P("C", *C))
    ex1 = "3x^2 %s %dx + %d" % ("-" if sx > 0 else "+", abs(2 * sx), S)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) 최솟값 %s, P%s" % (plain(m1), plain(m2), ptp(*G)), h=70,
                model="(1) P(x, 0): PA^2 + PB^2 + PC^2 = %s = 3(x %s %s)^2 + %s → 최솟값 %s. "
                      "(2) P(x, y): 3(x %s %s)^2 + 3(y %s %s)^2 + %s → x = %s, y = %s (삼각형 ABC의 무게중심)일 때 최솟값 %s."
                      % (ex1, "-" if G[0] > 0 else "+", plain(abs(G[0])), plain(m1), plain(m1),
                         "-" if G[0] > 0 else "+", plain(abs(G[0])), "-" if G[1] > 0 else "+", plain(abs(G[1])), plain(m2), plain(G[0]), plain(G[1]), plain(m2)),
                keyPoints=["(1) " + ex1, "(1) 최솟값 " + plain(m1), "(2) 무게중심 " + ptp(*G), "(2) 최솟값 " + plain(m2)],
                rubric=[{"text": "(1) PA^2 + PB^2 + PC^2 = %s로 나타냄" % ex1, "points": 3},
                        {"text": "(1) 완전제곱식으로 고쳐 최솟값 %s" % plain(m1), "points": 4},
                        {"text": "(2) x, y에 대한 식을 각각 완전제곱식으로 정리", "points": 3},
                        {"text": "(2) P%s (무게중심)" % ptp(*G), "points": 2}, {"text": "(2) 최솟값 %s" % plain(m2), "points": 2}],
                topic="거리의 제곱의 합의 최솟값", level="최상")


if __name__ == "__main__":
    run(META, josa_all([q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]))
