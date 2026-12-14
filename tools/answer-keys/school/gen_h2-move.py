#!/usr/bin/env python3
"""공수2-04 도형의 이동 ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3). 출제팀 13.
범위: 점·도형의 평행이동, x축·y축·원점·직선 y = x에 대한 대칭이동과 그 활용(최단 거리 등).
2022 개정 성취기준이 원점·x축·y축·직선 y = x 대칭만 다루므로 점 (a, b)·일반 직선에 대한 대칭은 내지 않는다(검수팀 2층)."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t13_h2util import *

META = dict(unit="h2-move", tag="공수2-04", title="도형의 이동", grade="공통수학2")
NZ = [-4, -3, -2, -1, 1, 2, 3, 4]
NRM = [(3, 4), (4, 3), (3, -4), (4, -3), (5, 12), (12, 5)]
TR = {"x축": lambda p: (p[0], -p[1]), "y축": lambda p: (-p[0], p[1]), "원점": lambda p: (-p[0], -p[1]), "직선 y = x": lambda p: (p[1], p[0])}
TUP = lambda t: pt(*t)


def Lstr(a, b, c, style="fs"):
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return lin([(a, "x"), (b, "y"), (c, "")], "0", style)


def tl(m, n):
    return "x축의 방향으로 %d만큼, y축의 방향으로 %d만큼" % (m, n)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); m, n = r.choice(NZ + [5, -5]), r.choice(NZ + [5, -5])
        B = (A[0] + m, A[1] + n); C = (r.randint(-5, 5), r.randint(-5, 5))
        if C != A and abs(m) != abs(n):
            break
    D = (F(C[0] + m), F(C[1] + n))
    wr = [(F(C[0] - m), F(C[1] - n)), (F(C[0] + n), F(C[1] + m)), (F(C[0] + m), F(C[1] - n)), (F(C[0] - m), F(C[1] + n)), (F(B[0] + C[0]), F(B[1] + C[1]))]
    ch, a = mcb(r, D, wr, fmt=TUP)
    return dict(type="mc", prompt="평행이동 (x, y) → (x + a, y + b)에 의하여 점 (%d, %d)가 점 (%d, %d)로 옮겨질 때, 이 평행이동에 의하여 점 (%d, %d)가 옮겨지는 점의 좌표는?" % (A + B + C),
                choices=ch, answer=a, why="a = %d, b = %d이므로 (%d + %d, %d + %d) = %s." % (m, n, C[0], m, C[1], n, ptp(*D)), topic="점의 평행이동", level="하")


def q2(r):
    names = list(TR)
    while True:
        A = (r.choice(NZ), r.choice(NZ)); t1, t2 = r.sample(names, 2)
        if abs(A[0]) != abs(A[1]):
            break
    ans = TR[t2](TR[t1](A))
    wr = [TR[t1](TR[t2](A)), TR[t1](A), TR[t2](A)] + [TR[u](TR[v](A)) for u in names for v in names if u != v]
    wr = [tuple(map(F, w)) for w in wr if tuple(w) != tuple(ans)]
    ch, a = mcb(r, tuple(map(F, ans)), wr, fmt=TUP)
    return dict(type="mc", prompt="점 (%d, %d)를 %s에 대하여 대칭이동한 후, 다시 %s에 대하여 대칭이동한 점의 좌표는?" % (A[0], A[1], t1, t2), choices=ch, answer=a,
                why="%s 대칭: %s → %s 대칭: %s." % (t1, ptp(*TR[t1](A)), t2, ptp(*ans)), topic="점의 대칭이동", level="하")


def q3(r):
    while True:
        a, b, c = r.choice(NZ), r.choice(NZ), r.randint(-6, 6); m, n = r.choice(NZ), r.choice(NZ)
        ans = F(-c + a * m + b * n, b)
        if gcd(abs(a), abs(b)) == 1 and ans != 0:
            break
    if a < 0:                                            # 시험지 식(Lstr)과 풀이의 부호를 맞춤
        a, b, c = -a, -b, -c
    # 확인: 옮긴 직선 위의 점 (0, ans) 를 거꾸로 옮기면 원래 직선 위
    assert a * (0 - m) + b * (ans - n) + c == 0
    wr = [F(-c - a * m - b * n, b), F(-c + a * m, b), F(-c + b * n, b), F(-c, b), -ans]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="직선 %s를 %s 평행이동한 직선의 y절편은?" % (Lstr(a, b, c), tl(m, n)), choices=ch, answer=an,
                why="x 대신 x − (%d), y 대신 y − (%d): %s(x − (%d)) + %s(y − (%d)) + %d = 0, y절편 %s." % (m, n, a, m, b, n, c, plain(ans)), topic="직선의 평행이동", level="하")


def q4(r):
    while True:
        h, k, rad = r.choice(NZ), r.choice(NZ), r.randint(1, 5); p, q = r.randint(-4, 4), r.randint(-4, 4)
        m, n = p - h, q - k
        if m and n and h * h + k * k != rad * rad and m + n != 0:
            break
    eq, _ = gen_circ(h, k, rad * rad)
    ans = m + n
    wr = [h - p + k - q, p + h + q + k, -h - k, p + q, ans + rad]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="원 %s를 x축의 방향으로 m만큼, y축의 방향으로 n만큼 평행이동하였더니 원 %s와 일치하였다. m + n의 값은?" % (eq, circ_eq(p, q, rad * rad) if (p, q) != (0, 0) else "x^2 + y^2 = %d" % (rad * rad)),
                choices=ch, answer=an, why="중심 (%d, %d)가 (%d, %d)로 옮겨지므로 m = %d, n = %d, m + n = %d." % (h, k, p, q, m, n, ans), topic="원의 평행이동", level="중")


def q5(r):
    for _ in range(5000):
        A = (r.randint(-4, 4), r.randint(-4, 4)); B = (r.randint(-4, 4), r.randint(-4, 4))
        m, n = B[0] - A[0], B[1] - A[1]
        a, c0 = r.choice([1, 2, 3, 4]), r.randint(-6, 6); p, q = r.randint(-5, 5), r.randint(-5, 5)
        if not m or not n or q == n:
            continue
        k = F(-c0 - a * (p - m), q - n)
        if k.denominator == 1 and k != 0 and abs(k) <= 9:
            break
    else:
        raise AssertionError("q5")
    k = int(k)
    assert a * (p - m) + k * (q - n) + c0 == 0
    wr = [F(-c0 - a * (p + m), q + n) if q + n else None, F(-c0 - a * p, q) if q else None, F(c0 - a * (p - m), q - n), -k, k + 1]
    ch, an = mcb(r, k, [w for w in wr if w is not None])
    L = lin([(a, "x"), (1, "ky"), (c0, "")], "0")
    return dict(type="mc", prompt="점 (%d, %d)를 점 (%d, %d)로 옮기는 평행이동에 의하여 직선 %s가 옮겨진 직선이 점 (%d, %d)를 지날 때, 상수 k의 값은?" % (A + B + (L, p, q)),
                choices=ch, answer=an, why="평행이동 (x, y) → (x + %d, y + %d). 옮겨진 직선 %d(x − (%d)) + k(y − (%d)) + %d = 0에 (%d, %d) 대입: k = %d." % (m, n, a, m, n, c0, p, q, k),
                topic="평행이동과 직선", level="중")


def q6(r):
    while True:
        a, b, rad, m = r.randint(-4, 4), r.randint(-4, 4), r.randint(1, 4), r.choice(NZ); s = r.choice([1, 2, 3, -1, -2])
        cx, cy = b + m, a                                  # y = x 대칭 → (b, a) → x축 방향 m → (b + m, a)
        k = cy - s * cx
        if (a, b) != (0, 0) and a != b and k != 0:
            break
    wr = [b - s * (a + m), (a + m) - s * b, a - s * (b - m), -k, b - s * a]
    ch, an = mcb(r, k, wr)
    ceq = circ_eq(a, b, rad * rad)
    return dict(type="mc", prompt="원 %s를 직선 y = x에 대하여 대칭이동한 후, x축의 방향으로 %d만큼 평행이동한 원의 중심이 직선 %s 위에 있을 때, 상수 k의 값은?" % (ceq, m, yeq(s, 0) + " + k"),
                choices=ch, answer=an, why="중심 (%d, %d) → (%d, %d) → (%d, %d). %d = %d×%d + k에서 k = %d." % (a, b, b, a, cx, cy, cy, s, cx, k), topic="원의 대칭이동과 평행이동", level="중")


def q7(r):
    names = list(TR)
    while True:
        a, b, c = r.choice(NZ), r.choice(NZ), r.randint(-6, 6); T = r.choice(names); q = r.randint(-4, 4)
        if gcd(abs(a), abs(b)) != 1 or c == 0:
            continue
        # 대칭이동한 직선: 점 (x, y)가 위에 있을 조건 ⇔ T(x, y)가 원래 직선 위 (모든 T는 자기 역변환)
        on = lambda X, Y, TT=T: (lambda P: a * P[0] + b * P[1] + c)(TR[TT]((X, Y)))
        # on(t, q) = 0 은 t에 대한 일차식
        c1, c0 = on(1, q) - on(0, q), on(0, q)
        if c1 == 0:
            continue
        t = F(-c0, c1)
        if t.denominator == 1 and t != 0:
            break
    t = int(t)
    assert on(t, q) == 0
    wr = []
    for U in names:
        if U == T:
            continue
        o2 = lambda X, Y, UU=U: (lambda P: a * P[0] + b * P[1] + c)(TR[UU]((X, Y)))
        d1 = o2(1, q) - o2(0, q)
        if d1:
            wr.append(F(-o2(0, q), d1))
    wr.append(F(-(b * q + c), a))                         # 대칭이동하지 않음
    wr += [-t, t + 1]
    ch, an = mcb(r, t, wr)
    a2, b2, c2 = {"x축": (a, -b, c), "y축": (-a, b, c), "원점": (-a, -b, c), "직선 y = x": (b, a, c)}[T]
    return dict(type="mc", prompt="직선 %s를 %s에 대하여 대칭이동한 직선이 점 (a, %d)를 지날 때, a의 값은?" % (Lstr(a, b, c), T, q), choices=ch, answer=an,
                why="대칭이동한 직선 %s에 (a, %d) 대입: a = %d." % (Lstr(a2, b2, c2, "p"), q, t), topic="직선의 대칭이동", level="중")


def q8(r):
    """원을 x축·y축·원점·y = x 중 하나에 대하여 대칭이동한 후 평행이동 → 일반형의 A + B + C"""
    names = list(TR)
    while True:
        h, k, rad = r.randint(-4, 4), r.randint(-4, 4), r.randint(1, 4); T = r.choice(names); m, n = r.choice(NZ), r.choice(NZ)
        c1 = TR[T]((h, k)); cx, cy = c1[0] + m, c1[1] + n
        if (h, k) != (0, 0) and c1 != (h, k) and (cx, cy) != (0, 0) and abs(h) != abs(k):
            break
    def S(cx_, cy_):
        _, (A, B, C) = gen_circ(cx_, cy_, rad * rad); return A + B + C
    ans = S(cx, cy)
    # 확인: 원 위의 점 몇 개를 직접 옮겨 새 원 위에 있는지
    for (x, y) in ((h + rad, k), (h - rad, k), (h, k + rad), (h, k - rad)):
        X, Y = TR[T]((x, y)); X, Y = X + m, Y + n
        assert (X - cx) ** 2 + (Y - cy) ** 2 == rad * rad
    tr_first = TR[T]((h + m, k + n))                                  # 평행이동을 먼저 함
    wr = [S(*tr_first), S(h + m, k + n), S(c1[0] - m, c1[1] - n)] + [S(TR[U]((h, k))[0] + m, TR[U]((h, k))[1] + n) for U in names if U != T]
    wr = [w for w in wr if w != ans]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="원 %s를 %s에 대하여 대칭이동한 후, %s 평행이동한 원의 방정식이 x^2 + y^2 + Ax + By + C = 0일 때, A + B + C의 값은? (단, A, B, C는 상수이다.)"
                % (circ_eq(h, k, rad * rad), T, tl(m, n)), choices=ch, answer=an,
                why="중심 (%d, %d) → %s 대칭 (%d, %d) → 평행이동 (%d, %d), 반지름 %d. %s에서 A + B + C = %s."
                % (h, k, T, c1[0], c1[1], cx, cy, rad, gen_circ(cx, cy, rad * rad, "p")[0], plain(ans)),
                topic="원의 대칭이동과 평행이동", level="중")


def scan_min(f, lo, hi, N=4000):
    best = min(f(lo + (hi - lo) * i / N) for i in range(N + 1))
    return best


def q9(r):
    while True:
        A = (r.randint(-3, 6), r.randint(-4, 5)); B = (r.randint(-3, 6), r.randint(-4, 5))
        sA, sB = A[0] - A[1], B[0] - B[1]
        if sA * sB > 0 and A != B and A[0] != B[1]:
            break
    A2 = (A[1], A[0])
    ans = dist2(A2, B)
    num = scan_min(lambda t: math.hypot(t - A[0], t - A[1]) + math.hypot(t - B[0], t - B[1]), -20, 20, 8000)
    assert abs(num - math.sqrt(ans)) < 1e-3
    wr = [dist2(A, B), dist2((A[0], -A[1]), B), dist2((-A[0], -A[1]), B), dist2((A[1], A[0]), (B[1], B[0])) + 2, ans * 2]
    ch, an = mcb(r, ans, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="두 점 %s, %s와 직선 y = x 위를 움직이는 점 P에 대하여 AP + PB의 최솟값은?" % (P("A", *A), P("B", *B)), choices=ch, answer=an,
                why="A를 직선 y = x에 대하여 대칭이동한 점 A'(%d, %d). AP + PB = A'P + PB ≥ A'B = %s." % (A2[0], A2[1], sqp(ans)), topic="대칭이동과 최단 거리", level="중상")


def q10(r):
    kind = "yx"   # (y축으로 하면 최솟값일 때 P = Q = 원점이 되어 삼각형이 안 생김 → 쓰지 않음)
    while True:
        a, b = r.randint(2, 10), r.randint(1, 9)
        if kind == "yx" and b < a or kind == "yaxis":
            break
    A1 = (a, -b)
    A2 = (b, a) if kind == "yx" else (-a, b)
    ans = dist2(A1, A2)
    # 수치 확인: P(x, 0), Q 위를 촘촘히
    def per(x, t):
        Q = (t, t) if kind == "yx" else (0, t)
        return math.hypot(a - x, b) + math.hypot(x - Q[0], Q[1]) + math.hypot(Q[0] - a, Q[1] - b)
    # 교점 계산으로 확인 (선분 A1A2가 x축, 두 번째 직선과 만나는 점)
    def cut_x():
        t = F(b, b + A2[1]) if A2[1] != -b else None
        return A1[0] + t * (A2[0] - A1[0])
    px = cut_x()
    if kind == "yx":
        # A1 + s(A2 - A1) 위의 점이 y = x 위: a + s(b - a) = -b + s(a + b)
        s = F(a + b, (a + b) - (b - a)); Q = (a + s * (b - a), -b + s * (a + b)); assert Q[0] == Q[1] and 0 <= s <= 1
    else:
        s = F(a, 2 * a); Q = (F(0), -b + s * 2 * b)
    assert 0 <= F(b, 2 * b) <= 1 and px >= 0
    Pp = (px, F(0))
    tot = math.sqrt(float(dist2((a, b), Pp))) + math.sqrt(float(dist2(Pp, Q))) + math.sqrt(float(dist2(Q, (a, b))))
    assert abs(tot - math.sqrt(ans)) < 1e-9
    # 몇몇 다른 P, Q보다 작거나 같음
    for x in range(0, 12):
        for t in range(0, 12):
            assert per(x / 2, t / 2) >= math.sqrt(ans) - 1e-9
    second = "직선 y = x" if kind == "yx" else "y축"
    wr = [dist2((a, b), (a, -b)) + dist2((a, b), A2), dist2((a, b), A2), 2 * (a * a + b * b) if kind == "yaxis" else 4 * (a * a + b * b), (a + b) ** 2 * 2 + 1, ans + 4]
    ch, an = mcb(r, ans, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="점 A(%d, %d)와 x축 위의 점 P, %s 위의 점 Q에 대하여 삼각형 APQ의 둘레의 길이의 최솟값은?" % (a, b, second), choices=ch, answer=an,
                why="A를 x축에 대하여 대칭이동한 점 (%d, %d), %s에 대하여 대칭이동한 점 (%d, %d). 둘레 ≥ 두 점 사이의 거리 = %s." % (a, -b, second, A2[0], A2[1], sqp(ans)),
                topic="대칭이동과 최단 거리", level="상")


def q11(r):
    while True:
        a, b, rad, m = r.randint(-4, 4), r.randint(-4, 4), r.randint(1, 4), r.choice(NZ); na, nb = r.choice(NRM)
        n = isqrt(na * na + nb * nb)
        cx, cy = b, a + m                                       # x축 방향 m → (a + m, b) → y = x 대칭 → (b, a + m)
        cs = [-(na * cx + nb * cy) + n * rad, -(na * cx + nb * cy) - n * rad]
        if a != b and max(cs) != 0 and m != 0:
            break
    ans = max(cs)
    for c in cs:
        assert F(abs(na * cx + nb * cy + c), n) == rad
    wrong_center = (b + m, a)                                   # 대칭 먼저, 평행이동 나중으로 착각
    wr = [-(na * wrong_center[0] + nb * wrong_center[1]) + n * rad, min(cs), -(na * (a + m) + nb * b) + n * rad, -(na * cx + nb * cy) + rad, ans + n]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="원 %s를 x축의 방향으로 %d만큼 평행이동한 후, 직선 y = x에 대하여 대칭이동한 원이 직선 %s에 접할 때, 상수 c의 최댓값은?"
                % (circ_eq(a, b, rad * rad), m, lin([(na, "x"), (nb, "y")], None) + " + c = 0"), choices=ch, answer=an,
                why="중심 (%d, %d) → (%d, %d) → (%d, %d), 반지름 %d. |%d + c| / %d = %d에서 c = %d 또는 %d. 최댓값 %d." % (a, b, a + m, b, cx, cy, rad, na * cx + nb * cy, n, rad, cs[0], cs[1], ans),
                topic="원의 이동과 접선", level="상")


def q12(r):
    """원 C와 그것을 x축·y축·원점·y = x에 대하여 대칭이동한 원 C'의 공통인 현의 길이 (반지름이 같으므로 공통현은 두 중심을 이은 선분의 수직이등분선)"""
    names = list(TR)
    while True:
        a, b, rad = r.randint(-4, 4), r.randint(-4, 4), r.randint(2, 6); T = r.choice(names)
        c2 = TR[T]((a, b)); D2 = dist2((a, b), c2)
        if 0 < D2 < 4 * rad * rad and a * b != 0:
            break
    ans = 4 * rad * rad - D2                                          # (공통현의 길이)^2
    # 확인: 두 원의 교점을 직접 구해 거리 계산 (두 식을 빼면 공통현의 직선)
    A1, B1, C1 = -2 * a, -2 * b, a * a + b * b - rad * rad
    A2, B2, C2 = -2 * c2[0], -2 * c2[1], c2[0] ** 2 + c2[1] ** 2 - rad * rad
    u, v, w = A1 - A2, B1 - B2, C1 - C2                               # ux + vy + w = 0
    dd = F(u * a + v * b + w) ** 2 / (u * u + v * v)                  # 중심과 공통현 사이 거리^2
    assert 4 * (rad * rad - dd) == ans and dd * 4 == D2
    wr = [4 * (rad * rad - D2), rad * rad - F(D2, 4), 4 * rad * rad - 2 * D2, 2 * rad * rad - D2, D2, 4 * rad * rad - F(D2, 4), 4 * rad * rad]
    ch, an = mcb(r, ans, wr, fmt=sqf, lo=0)
    Tdesc = T
    return dict(type="mc", prompt="원 C: %s를 %s에 대하여 대칭이동한 원을 C'이라 할 때, 두 원 C, C'의 공통인 현의 길이는?" % (circ_eq(a, b, rad * rad), Tdesc),
                choices=ch, answer=an,
                why="C'의 중심 (%d, %d), 반지름 %d. 두 원의 반지름이 같으므로 공통현은 두 중심을 이은 선분의 수직이등분선이고, 중심과 공통현 사이의 거리는 %s. 현의 길이 2√(%d − %s) = %s."
                % (c2[0], c2[1], rad, sqp(F(D2, 4)), rad * rad, plain(F(D2, 4)), sqp(ans)),
                topic="대칭이동과 공통인 현", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b, m, n = r.randint(-6, 6), r.randint(-6, 6), r.choice(NZ), r.choice(NZ)
        p = 2 * m - a; q = -(m * m - a * m + b + n)
        if a + b != 0 and p != 0 and q != 0:
            break
    # 확인: 여러 x 에서 실제 이동한 그래프와 비교
    f = lambda x: x * x + a * x + b
    g = lambda x: -(f(x - m) + n)
    for x in range(-5, 6):
        assert g(x) == -x * x + p * x + q
    ans = a + b
    return dict(type="short", prompt="포물선 y = x^2 + ax + b를 %s 평행이동한 후, x축에 대하여 대칭이동하였더니 포물선 %s이 되었다. a + b의 값을 구하시오. (단, a, b는 상수이다.)"
                % (tl(m, n), "y = " + lin([(-1, "x^2"), (p, "x"), (q, "")], None)), answer=str(ans), accept=[],
                why="평행이동: y = (x − %d)^2 + a(x − %d) + b + %d, x축 대칭: y = −(…). 비교하면 a = %d, b = %d, a + b = %d." % (m, m, n, a, b, ans),
                topic="포물선의 이동", level="중")


def s14(r):
    while True:
        a, b = r.choice(NRM + [(4, -3), (12, -5)]); n = isqrt(a * a + b * b)
        c, p, q = r.randint(-9, 9), r.randint(-4, 4), r.randint(-4, 4)
        c1 = c - a * p - b * q                                  # 평행이동: ax + by + c1 = 0
        c2 = -c1                                                # 원점 대칭: ax + by - c1 = 0
        if (p or q) and c1 != 0 and c - c2 != 0 and p and q:
            break
    d = F(abs(c - c2), n)
    # 확인: 원래 직선 위의 점을 옮겨 보기
    x0 = F(1); y0 = F(-c - a * x0, b)
    X, Y = x0 + p, y0 + q; assert a * X + b * Y + c1 == 0; assert a * (-X) + b * (-Y) + c2 == 0
    L0, L1, L2 = Lstr(a, b, c), Lstr(a, b, c1, "p"), Lstr(a, b, c2, "p")
    return dict(type="essay", prompt="직선 l: %s를 %s 평행이동한 후, 원점에 대하여 대칭이동한 직선을 l'이라 할 때, 두 직선 l, l' 사이의 거리를 구하시오. (풀이 과정을 쓰시오.)" % (L0, tl(p, q)),
                answer=plain(d), h=46,
                model="평행이동: %s. 원점 대칭(x 대신 −x, y 대신 −y): l': %s. l과 l'은 평행하므로 l 위의 점 (%s, %s)와 l' 사이의 거리 = |%d − (%d)| / %d = %s."
                      % (L1, L2, plain(x0), plain(y0), c, c2, n, plain(d)),
                keyPoints=["평행이동한 직선 " + L1, "l': " + L2, "거리 " + plain(d)],
                rubric=[{"text": "평행이동한 직선 %s" % L1, "points": 3}, {"text": "원점 대칭한 직선 l': %s" % L2, "points": 3}, {"text": "평행한 두 직선 사이의 거리 %s" % plain(d), "points": 2}],
                topic="직선의 이동과 거리", level="중상")


def s15(r):
    while True:
        A = (r.randint(-4, 4), r.randint(1, 6)); B = (r.randint(-4, 6), r.randint(1, 6))
        if A[0] != B[0]:
            break
    A2 = (A[0], -A[1])
    ans2 = dist2(A2, B)
    px = A[0] + F(B[0] - A[0]) * F(A[1], A[1] + B[1])
    num = scan_min(lambda x: math.hypot(x - A[0], A[1]) + math.hypot(x - B[0], B[1]), -20, 20, 8000)
    assert abs(num - math.sqrt(ans2)) < 1e-3
    assert abs(math.hypot(float(px) - A[0], A[1]) + math.hypot(float(px) - B[0], B[1]) - math.sqrt(ans2)) < 1e-9
    a, b_, c = lline(A2, B)
    Leq = Lstr(a, b_, c, "p")
    assert a * px + c == 0
    prompt = ("두 점 %s, %s와 x축 위를 움직이는 점 P에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) AP + PB의 최솟값을 구하시오.\n(2) AP + PB가 최소일 때, 점 P의 좌표를 구하시오.") % (P("A", *A), P("B", *B))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) (%s, 0)" % (sqp(ans2), plain(px)), h=54,
                model="(1) A를 x축에 대하여 대칭이동한 점 A'(%d, %d). AP = A'P이므로 AP + PB = A'P + PB ≥ A'B = %s. (2) 직선 A'B: %s와 x축의 교점 P(%s, 0)."
                      % (A2[0], A2[1], sqp(ans2), Leq, plain(px)),
                keyPoints=["A'(%d, %d)" % A2, "최솟값 A'B = %s" % sqp(ans2), "직선 A'B: " + Leq, "P(%s, 0)" % plain(px)],
                rubric=[{"text": "(1) 대칭점 A'(%d, %d)" % A2, "points": 2}, {"text": "(1) AP + PB ≥ A'B 임을 설명", "points": 2},
                        {"text": "(1) 최솟값 %s" % sqp(ans2), "points": 2}, {"text": "(2) 직선 A'B의 방정식 %s" % Leq, "points": 2},
                        {"text": "(2) P(%s, 0)" % plain(px), "points": 2}],
                topic="대칭이동과 최단 거리", level="상")


def s16(r):
    """두 점 A, B (제1사분면)와 y축 위의 점 P, x축 위의 점 Q: AP + PQ + QB의 최솟값 (y축·x축 대칭 두 번)"""
    while True:
        A = (r.randint(1, 6), r.randint(1, 7)); B = (r.randint(1, 7), r.randint(1, 6))
        A2 = (-A[0], A[1]); B2 = (B[0], -B[1])
        t1, t2 = F(A[0], A[0] + B[0]), F(A[1], A[1] + B[1])           # 선분 A'B'이 y축, x축과 만나는 매개변수
        if t1 < t2 and A != B:
            break
    Pp = (F(0), A2[1] + t1 * (B2[1] - A2[1])); Qq = (A2[0] + t2 * (B2[0] - A2[0]), F(0))
    assert Pp[1] > 0 and Qq[0] > 0
    ans2 = dist2(A2, B2)
    tot = lambda y, x: math.hypot(A[0], A[1] - y) + math.hypot(x, y) + math.hypot(B[0] - x, B[1])
    assert abs(tot(float(Pp[1]), float(Qq[0])) - math.sqrt(ans2)) < 1e-9
    best = min(tot(y / 20, x / 20) for y in range(-40, 200) for x in range(-40, 200))
    assert best >= math.sqrt(ans2) - 1e-9 and best - math.sqrt(ans2) < 0.05
    u, v, w = lline(A2, B2); Leq = Lstr(u, v, w, "p")
    assert v * Pp[1] + w == 0 and u * Qq[0] + w == 0
    prompt = ("두 점 %s, %s와 y축 위의 점 P, x축 위의 점 Q에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) AP + PQ + QB의 최솟값을 구하시오.\n(2) AP + PQ + QB가 최소일 때, 두 점 P, Q의 좌표를 구하시오.") % (P("A", *A), P("B", *B))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) P%s, Q%s" % (sqp(ans2), ptp(*Pp), ptp(*Qq)), h=68,
                model="(1) A를 y축에 대하여 대칭이동한 점 A'%s, B를 x축에 대하여 대칭이동한 점 B'%s. AP = A'P, QB = QB'이므로 "
                      "AP + PQ + QB = A'P + PQ + QB' ≥ A'B' = %s (네 점 A', P, Q, B'이 이 순서로 한 직선 위에 있을 때 등호). "
                      "(2) 직선 A'B': %s와 y축의 교점 P%s, x축의 교점 Q%s."
                      % (ptp(*A2), ptp(*B2), sqp(ans2), Leq, ptp(*Pp), ptp(*Qq)),
                keyPoints=["A'" + ptp(*A2), "B'" + ptp(*B2), "최솟값 A'B' = " + sqp(ans2), "직선 A'B': " + Leq, "P" + ptp(*Pp), "Q" + ptp(*Qq)],
                rubric=[{"text": "(1) 대칭점 A'%s, B'%s" % (ptp(*A2), ptp(*B2)), "points": 3},
                        {"text": "(1) AP + PQ + QB = A'P + PQ + QB' ≥ A'B'임을 설명", "points": 3},
                        {"text": "(1) 최솟값 %s" % sqp(ans2), "points": 2},
                        {"text": "(2) 직선 A'B'의 방정식 %s" % Leq, "points": 2},
                        {"text": "(2) P%s" % ptp(*Pp), "points": 2}, {"text": "(2) Q%s" % ptp(*Qq), "points": 2}],
                topic="대칭이동과 최단 거리", level="최상")


if __name__ == "__main__":
    run(META, josa_all([q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]))
