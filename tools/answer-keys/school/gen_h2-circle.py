#!/usr/bin/env python3
"""공수2-03 원의 방정식 ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3). 출제팀 13.
범위: 원의 방정식(표준형·일반형), 원과 직선의 위치 관계, 원의 접선의 방정식(그 활용)."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t13_h2util import *

META = dict(unit="h2-circle", tag="공수2-03", title="원의 방정식", grade="공통수학2")
NZ = [-4, -3, -2, -1, 1, 2, 3, 4]
NRM = [(3, 4), (4, 3), (3, -4), (4, -3), (5, 12), (12, 5), (5, -12), (12, -5)]


def Lstr(a, b, c, style="fs"):
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return lin([(a, "x"), (b, "y"), (c, "")], "0", style)


def lat_pts(R2):
    s = isqrt(R2)
    return [(x, y) for x in range(-s, s + 1) for y in range(-s, s + 1) if x * x + y * y == R2]


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        h, k, rad = r.choice(NZ), r.choice(NZ), r.randint(1, 5)
        if h * h + k * k != rad * rad and h + k + rad != 0:
            break
    eq, (A, B, C) = gen_circ(h, k, rad * rad)
    assert (-A / 2, -B / 2) == (h, k) and A * A / 4 + B * B / 4 - C == rad * rad
    ans = h + k + rad
    wr = [-h - k + rad, h + k + rad * rad, h + k - rad, -h - k + rad * rad, ans + 1]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="원 %s의 중심의 좌표를 (a, b), 반지름의 길이를 r라 할 때, a + b + r의 값은?" % eq, choices=ch, answer=a,
                why="%s로 고치면 중심 (%d, %d), 반지름 %d. a + b + r = %d." % (circ_eq(h, k, rad * rad, "p"), h, k, rad, ans), topic="원의 방정식의 일반형", level="하")


def q2(r):
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); B = (r.randint(-5, 5), r.randint(-5, 5))
        if A != B and (A[0] + B[0]) % 2 == 0 and (A[1] + B[1]) % 2 == 0 and A[0] != B[0] and A[1] != B[1]:
            break
    a, b = (A[0] + B[0]) // 2, (A[1] + B[1]) // 2
    r2 = dist2(A, B) / 4
    assert r2.denominator == 1 and dist2(A, (a, b)) == r2 == dist2(B, (a, b))
    ans = a + b + r2
    d2 = dist2(A, B)
    wr = [a + b + d2, a + b + d2 / 2, -a - b + r2, a + b + isqrt(int(r2)) if isq(int(r2)) else a + b - r2, ans + 2]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="두 점 %s, %s를 지름의 양 끝 점으로 하는 원의 방정식이 (x − a)^2 + (y − b)^2 = c일 때, a + b + c의 값은?" % (P("A", *A), P("B", *B)),
                choices=ch, answer=an, why="중심은 AB의 중점 (%d, %d), c = (AB/2)^2 = %s. a + b + c = %s." % (a, b, plain(r2), plain(ans)), topic="원의 방정식", level="하")


def q3(r):
    while True:
        a, b = r.choice(NZ), r.choice(NZ)
        if abs(a) != abs(b):
            break
    axis = r.choice(["x", "y"])
    rr = b * b if axis == "x" else a * a
    eq, (A, B, C) = gen_circ(a, b, rr)
    assert C == a * a + b * b - rr
    ans = A + B + C
    other = a * a if axis == "x" else b * b                           # 다른 축에 접한다고 착각
    wr = [-2 * a - 2 * b + other, 2 * a + 2 * b + C, -2 * a - 2 * b + a * a + b * b, -a - b + C, ans + 4]
    ch, an = mcb(r, int(ans), [int(w) for w in wr])
    return dict(type="mc", prompt="중심이 점 (%d, %d)이고 %s축에 접하는 원의 방정식을 x^2 + y^2 + Ax + By + C = 0이라 할 때, A + B + C의 값은? (단, A, B, C는 상수이다.)" % (a, b, axis),
                choices=ch, answer=an, why="반지름 = |중심의 %s좌표| = %d. %s → A = %s, B = %s, C = %s, 합 %s." % ("y" if axis == "x" else "x", isqrt(rr), circ_eq(a, b, rr, "p"), plain(A), plain(B), plain(C), plain(ans)),
                topic="축에 접하는 원", level="하")


def q4(r):
    while True:
        al = r.randint(-3, 3); be = al + r.randint(2, 7); b = r.choice(NZ)
        c = al + be; d = b * b - al * be
        if c != 0:
            break
    # x^2 + y^2 - 2kx + 2by + ck + d = 0 → (x-k)^2 + (y+b)^2 = k^2 + b^2 - ck - d = (k-al)(k-be)
    for k in range(-20, 21):
        assert k * k + b * b - c * k - d == (k - al) * (k - be)
    cnt = sum(1 for k in range(-100, 101) if k * k + b * b - c * k - d <= 0)
    assert cnt == be - al + 1
    cst = lin([(c, "k"), (d, "")], None)
    eq = "x^2 + y^2 - 2kx %s %sy %s = 0" % ("+" if b > 0 else "-", (str(abs(2 * b)) if abs(2 * b) != 1 else ""), ("- " + cst[1:]) if cst.startswith("-") else ("+ " + cst))
    wr = [cnt - 2, cnt - 1, cnt + 1, cnt + 2, be - al + 3]
    ch, an = mcb(r, cnt, wr, lo=0)
    return dict(type="mc", prompt="방정식 %s이 원을 나타내지 않도록 하는 정수 k의 개수는?" % eq, choices=ch, answer=an,
                why="(x − k)^2 + (y %s %d)^2 = %s. 우변이 0 이하이면 원이 아니므로 %s ≤ 0, %d ≤ k ≤ %d: 정수 %d개."
                % ("+" if b > 0 else "-", abs(b), lin([(1, "k^2"), (-c, "k"), (al * be, "")], None, "p"), lin([(1, "k^2"), (-c, "k"), (al * be, "")], None, "p"), al, be, cnt), topic="원이 되기 위한 조건", level="중")


def q5(r):
    while True:
        m, rad = r.choice([1, 2, 3, -1, -2, -3]), r.randint(2, 4)
        h, c0 = r.randint(-3, 3), r.randint(-3, 3)
        T = rad * rad * (m * m + 1)
        if not isq(T):
            break
    def two(k):          # (x-h)^2 + (mx + k - c0)^2 = rad^2 의 판별식 D/4 > 0
        return (m * (k - c0) - h) ** 2 - (1 + m * m) * (h * h + (k - c0) ** 2 - rad * rad) > 0
    cnt = sum(1 for k in range(-200, 201) if two(k))
    assert cnt == sum(1 for k in range(-200, 201) if (m * h - c0 + k) ** 2 < T)
    wr = [cnt - 1, cnt + 2, (cnt - 1) // 2, cnt - 2, cnt + 1]
    ch, an = mcb(r, cnt, wr, lo=0)
    ceq = circ_eq(h, c0, rad * rad) if (h, c0) != (0, 0) else "x^2 + y^2 = %d" % (rad * rad)
    return dict(type="mc", prompt="원 %s와 직선 %s가 서로 다른 두 점에서 만나도록 하는 정수 k의 개수는?" % (ceq, "y = %sx + k" % ("" if m == 1 else "-" if m == -1 else str(m))),
                choices=ch, answer=an, why="중심 (%d, %d)와 직선 사이의 거리 |%d + k|/√%d < %d에서 (k + %d)^2 < %d, 정수 k는 %d개." % (h, c0, m * h - c0, m * m + 1, rad, m * h - c0, T, cnt),
                topic="원과 직선의 위치 관계", level="중")


def q6(r):
    while True:
        R2 = r.choice([5, 10, 13, 17, 25, 20, 26, 29, 34, 40, 45, 50, 52])
        x1, y1 = r.choice([p for p in lat_pts(R2) if p[0] and p[1]])
        if True:
            break
    S = F(R2 * R2, 2 * abs(x1 * y1))
    xi, yi = F(R2, x1), F(R2, y1)
    assert abs(xi * yi) / 2 == S and x1 * x1 + y1 * y1 == R2
    wr = [F(R2, 2 * abs(x1 * y1)), F(R2 * R2, abs(x1 * y1)), F(R2, 2), S + 1, F(R2 * R2, abs(x1) + abs(y1))]
    ch, an = mcb(r, S, wr, lo=0)
    return dict(type="mc", prompt="원 x^2 + y^2 = %d 위의 점 (%d, %d)에서의 접선과 x축, y축으로 둘러싸인 부분의 넓이는?" % (R2, x1, y1), choices=ch, answer=an,
                why="접선 %s. x절편 %s, y절편 %s이므로 넓이 %s." % (lin([(x1, "x"), (y1, "y")], str(R2), "p"), plain(xi), plain(yi), plain(S)),
                topic="원 위의 점에서의 접선", level="중")


def q7(r):
    while True:
        R2, m = r.choice([2, 3, 4, 5, 6, 8, 9, 10, 12]), r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2), F(1, 3), F(-2, 3)])
        T = R2 * (m * m + 1)
        if T.denominator == 1 if isinstance(T, F) else True:
            break
    T = F(T)
    # 확인: y = mx + √T 와 원 사이 판별식 0
    # x^2 + (mx + n)^2 = R2 → (1+m^2)x^2 + 2mnx + n^2 - R2 = 0, D/4 = m^2 n^2 - (1+m^2)(n^2 - R2) = R2(1+m^2) - n^2
    assert R2 * (1 + F(m) ** 2) - T == 0
    wr = [R2 * F(m) ** 2, F(R2) + F(m) ** 2 + 1, T * (F(m) ** 2 + 1), F(R2 * R2) * (F(m) ** 2 + 1), T / 4]
    ch, an = mcb(r, T, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="원 x^2 + y^2 = %d에 접하고 기울기가 %s인 두 직선 중 y절편이 양수인 직선의 y절편은?" % (R2, fs(m)), choices=ch, answer=an,
                why="%s을 원의 방정식에 대입한 이차방정식의 판별식이 0: n^2 = %d(%s + 1) = %s, n = %s." % ("y = " + lin([(m, "x"), (1, "n")], None, "p"), R2, plain(F(m) ** 2), plain(T), sqp(T)),
                topic="기울기가 주어진 접선", level="중")


def q8(r):
    while True:
        h, k = r.randint(-4, 4), r.randint(-4, 4); rad = r.randint(3, 6); a, b = r.choice(NRM)
        n = isqrt(a * a + b * b); d = r.randint(1, rad - 1)
        c = r.choice([1, -1]) * d * n - (a * h + b * k)
        if c != 0 and abs(c) <= 40:
            break
    assert F(abs(a * h + b * k + c), n) == d < rad
    ch2 = 4 * (rad * rad - d * d)
    # 교점을 직접 구해 현의 길이 확인 (실수 계산)
    ux, uy = -b / n, a / n; fx, fy = h - a * (a * h + b * k + c) / n ** 2, k - b * (a * h + b * k + c) / n ** 2
    half = math.sqrt(rad * rad - d * d)
    p1, p2 = (fx + ux * half, fy + uy * half), (fx - ux * half, fy - uy * half)
    assert abs((p1[0] - h) ** 2 + (p1[1] - k) ** 2 - rad * rad) < 1e-9 and abs(a * p2[0] + b * p2[1] + c) < 1e-9
    assert abs((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2 - ch2) < 1e-7
    eq, _ = gen_circ(h, k, rad * rad)
    wr = [rad * rad - d * d, 4 * (rad * rad + d * d), 2 * (rad * rad - d * d), 4 * (rad - d) ** 2, 4 * rad * rad - d * d]
    ch, an = mcb(r, ch2, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="원 %s과 직선 %s이 만나는 두 점을 A, B라 할 때, 선분 AB의 길이는?" % (eq, Lstr(a, b, c)), choices=ch, answer=an,
                why="중심 (%d, %d)와 직선 사이의 거리 %d, 반지름 %d. AB = 2√(%d − %d) = %s." % (h, k, d, rad, rad * rad, d * d, sqp(ch2)), topic="현의 길이", level="중")


def q9_old(r):          # (접선의 길이 — 모의고사형 보강으로 9번에서 빠짐. 접선은 6·7·15번에서 다룬다)
    while True:
        h, k, rad = r.randint(-4, 4), r.randint(-4, 4), r.randint(1, 4)
        p, q = r.randint(-6, 6), r.randint(-6, 6)
        L2 = dist2((p, q), (h, k)) - rad * rad
        if L2 > 0 and (h, k) != (0, 0) and not isq(int(L2)) or (L2 > 0 and r.random() < 0.3 and (h, k) != (0, 0)):
            break
    eq, _ = gen_circ(h, k, rad * rad)
    # 확인: 원 방정식의 좌변에 P를 대입한 값 = 접선 길이의 제곱
    assert p * p + q * q + _[0] * p + _[1] * q + _[2] == L2
    pc2 = dist2((p, q), (h, k))
    wr = [pc2 + rad * rad, pc2, dist2((p, q), (-h, -k)) - rad * rad, pc2 - rad, L2 + 1]
    ch, an = mcb(r, L2, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="점 P(%d, %d)에서 원 %s에 그은 접선의 접점을 T라 할 때, 선분 PT의 길이는?" % (p, q, eq), choices=ch, answer=an,
                why="중심 C(%d, %d), 반지름 %d. PT^2 = PC^2 − r^2 = %s − %d = %s, PT = %s." % (h, k, rad, plain(pc2), rad * rad, plain(L2), sqp(L2)),
                topic="접선의 길이", level="중상")


def q10(r):
    while True:
        r1 = r.randint(2, 5); h, k = r.randint(-5, 5), r.randint(-5, 5); r2 = r.randint(2, 5)
        D2 = h * h + k * k
        if D2 == 0 or not ((r1 - r2) ** 2 < D2 < (r1 + r2) ** 2):
            continue
        # 공통현: x^2+y^2-r1^2 - [(x-h)^2+(y-k)^2-r2^2] = 0 → 2hx + 2ky - (h^2+k^2) + r2^2 - r1^2 = 0
        a, b, c = 2 * h, 2 * k, -D2 + r2 * r2 - r1 * r1
        d2 = F(c * c, a * a + b * b)
        L = 4 * (r1 * r1 - d2)
        if L > 0 and L.denominator == 1:
            break
    eq2, _ = gen_circ(h, k, r2 * r2)
    # 교점을 실수로 구해 확인
    dd = math.sqrt(D2); t = (D2 + r1 * r1 - r2 * r2) / (2 * dd); hh = math.sqrt(r1 * r1 - t * t)
    assert abs(4 * hh * hh - float(L)) < 1e-7
    wr = [r1 * r1 - d2, 2 * (r1 * r1 - d2), 4 * (r2 * r2 - d2), 4 * (r1 * r1 + d2), L + 4]
    ch, an = mcb(r, L, wr, fmt=sqf, lo=0)
    g = gcd(gcd(abs(a), abs(b)), abs(c)) or 1
    return dict(type="mc", prompt="두 원 x^2 + y^2 = %d, %s의 공통인 현의 길이는?" % (r1 * r1, eq2), choices=ch, answer=an,
                why="두 식을 빼면 공통현 %s. 원점과의 거리 d, d^2 = %s. 현의 길이 2√(%d − %s) = %s." % (Lstr(a // g, b // g, c // g, "p"), plain(d2), r1 * r1, plain(d2), sqp(L)),
                topic="두 원의 공통현", level="상")


def q11_old(r):         # (거리의 최대·최소 — 새 9번 ㄷ과 12번에서 다룬다)
    while True:
        h, k, rad = r.randint(-4, 4), r.randint(-4, 4), r.randint(1, 4); a, b = r.choice(NRM)
        n = isqrt(a * a + b * b); c = r.randint(-30, 30)
        d = F(abs(a * h + b * k + c), n)
        if d > rad and c != 0 and d < 12:
            break
    M, m = d + rad, d - rad
    # 확인: 원 위의 점을 촘촘히 돌며 거리의 최대·최소(실수)
    ds = [abs(a * (h + rad * math.cos(t)) + b * (k + rad * math.sin(t)) + c) / n for t in [i * 2 * math.pi / 3600 for i in range(3600)]]
    assert abs(max(ds) - float(M)) < 1e-4 and abs(min(ds) - float(m)) < 1e-4
    ans = M * m
    eq, _ = gen_circ(h, k, rad * rad)
    wr = [M + m, d * d + rad * rad, M * M, (d - rad) ** 2, ans + rad]
    ch, an = mcb(r, ans, wr, lo=0)
    return dict(type="mc", prompt="원 %s 위의 점 P와 직선 %s 사이의 거리의 최댓값을 M, 최솟값을 m이라 할 때, Mm의 값은?" % (eq, Lstr(a, b, c)), choices=ch, answer=an,
                why="중심 (%d, %d)와 직선 사이의 거리 %s, 반지름 %d. M = %s, m = %s, Mm = %s." % (h, k, plain(d), rad, plain(M), plain(m), plain(ans)),
                topic="원 위의 점과 직선 사이의 거리", level="상")


def q12(r):
    while True:
        h, k, rad = r.randint(-3, 3), r.randint(-3, 3), r.randint(1, 4)
        A = (r.randint(-6, 6), r.randint(-6, 6)); u = r.choice(PYV)
        B = (A[0] + u[0], A[1] + u[1])
        a, b, c = lline(A, B)
        n2 = a * a + b * b
        if not isq(n2):
            continue
        d = F(abs(a * h + b * k + c), isqrt(n2)); ab = isqrt(int(dist2(A, B)))
        if d > rad and max(map(abs, B)) <= 10:
            break
    S = F(ab, 2) * (d + rad)
    ar = [float(area2(A, B, (h + rad * math.cos(t), k + rad * math.sin(t)))) / 2 for t in [i * 2 * math.pi / 3600 for i in range(3600)]]
    assert abs(max(ar) - float(S)) < 1e-3
    eq, _ = gen_circ(h, k, rad * rad)
    wr = [F(ab, 2) * (d - rad), ab * (d + rad), F(ab, 2) * d, F(ab, 2) * (d + 2 * rad), S + F(ab, 2)]
    ch, an = mcb(r, S, wr, lo=0)
    return dict(type="mc", prompt="두 점 %s, %s와 원 %s 위의 점 P에 대하여 삼각형 ABP의 넓이의 최댓값은?" % (P("A", *A), P("B", *B), eq), choices=ch, answer=an,
                why="AB = %d, 직선 AB: %s. 중심과 직선 AB 사이의 거리 %s, 높이의 최댓값 %s + %d. 넓이 1/2 × %d × %s = %s." % (ab, Lstr(a, b, c, "p"), plain(d), plain(d), rad, ab, plain(d + rad), plain(S)),
                topic="원 위의 점과 넓이의 최대", level="상")



# ------------------------------------------------------------------ 모의고사형(검수 G팀 보강): <보기> ㄱㄴㄷ, (가)(나) 조건
SETS7 = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
PAT7 = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)]


def bogi3(r, sts):
    """sts: [(문장, 참?)] 3개 → (box, 보기 5개, 정답 번호, 정답 묶음)"""
    truth = [bool(t) for _, t in sts]
    assert len(sts) == 3 and any(truth)
    key = ", ".join("ㄱㄴㄷ"[i] for i in range(3) if truth[i])
    others = [s for s in SETS7 if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS7.index)
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(sts)]}, opts, str(opts.index(key) + 1), key


def q9(r):
    """<보기> ㄱㄴㄷ — 중심·반지름 / 좌표축과의 위치 관계 / 원 위의 점과 직선 사이의 거리의 최댓값"""
    r = random.Random("h2-circle-9|" + q9_old(r)["prompt"])     # 옛 9번과 같은 만큼 난수를 쓰고(다른 문항이 서버본과 달라지지 않게) 따로 난수를 만든다
    REL = ["서로 다른 두 점에서 만난다", "한 점에서 만난다(접한다)", "만나지 않는다"]
    while True:
        h, k, rad = r.choice(NZ), r.choice(NZ), r.randint(2, 5); a, b = r.choice(NRM)
        n = isqrt(a * a + b * b); c = r.randint(-30, 30)
        d = F(abs(a * h + b * k + c), n)
        if c != 0 and d.denominator == 1 and 0 < d <= 9 and h * h + k * k != rad * rad:
            break
    d = int(d)
    eq, (A, B, C) = gen_circ(h, k, rad * rad)
    assert (-A / 2, -B / 2) == (h, k) and A * A / 4 + B * B / 4 - C == rad * rad
    truth = r.choice(PAT7)
    # ㄱ 중심과 반지름
    if truth[0]:
        s1 = "원 C의 중심의 좌표는 (%d, %d)이고, 반지름의 길이는 %d이다." % (h, k, rad)
    else:
        s1 = r.choice(["원 C의 중심의 좌표는 (%d, %d)이고, 반지름의 길이는 %d이다." % (h, k, rad * rad),
                       "원 C의 중심의 좌표는 (%d, %d)이고, 반지름의 길이는 %d이다." % (-h, -k, rad)])
    # ㄴ 좌표축과의 위치 관계 (실제로 교점의 개수를 세어 판정)
    axis = r.choice(["x", "y"])
    dist_axis = abs(k) if axis == "x" else abs(h)
    D4 = rad * rad - dist_axis ** 2                     # y = 0(또는 x = 0)을 대입한 이차방정식의 판별식/4
    real = 0 if D4 > 0 else 1 if D4 == 0 else 2
    cnt = len({(h + s * math.sqrt(D4)) for s in (1, -1)}) if D4 >= 0 else 0
    assert cnt == [2, 1, 0][real]
    s2 = "원 C는 %s축과 %s." % (axis, REL[real] if truth[1] else REL[r.choice([i for i in range(3) if i != real])])
    # ㄷ 원 위의 점과 직선 사이의 거리의 최댓값 = (중심과 직선 사이의 거리) + (반지름)
    M = d + rad
    ds = [abs(a * (h + rad * math.cos(t)) + b * (k + rad * math.sin(t)) + c) / n for t in [i * 2 * math.pi / 3600 for i in range(3600)]]
    assert abs(max(ds) - M) < 1e-4
    fM = r.choice([v for v in (d, abs(d - rad), d + 2 * rad, d + rad * rad) if v != M and v > 0])
    s3 = "원 C 위의 점과 직선 %s 사이의 거리의 최댓값은 %d이다." % (Lstr(a, b, c), M if truth[2] else fM)
    box, opts, an, key = bogi3(r, [(s1, truth[0]), (s2, truth[1]), (s3, truth[2])])
    return dict(type="mc", prompt="원 C: %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % eq, box=box, choices=opts, answer=an,
                why="%s에서 중심 (%d, %d), 반지름 %d. 중심과 %s축 사이의 거리 %d이므로 %s축과 %s. 중심과 직선 사이의 거리 %d, 거리의 최댓값 %d + %d = %d. 옳은 것: %s."
                    % (circ_eq(h, k, rad * rad, "p"), h, k, rad, axis, dist_axis, axis, REL[real], d, d, rad, M, key),
                topic="원의 방정식과 위치 관계 · 모의고사형 <보기>", level="중상")


Q11_PAIRS = [(1, 9), (2, 8), (4, 16), (1, 25), (3, 27), (2, 18), (9, 25), (4, 36), (8, 18), (1, 4), (4, 9), (9, 16), (1, 16), (3, 12), (2, 32), (6, 24), (4, 25), (5, 20)]


def q11(r):
    """(가)(나) 조건을 만족시키는 원 — 축 위의 두 점을 지나고 다른 축에 접하는 원"""
    r = random.Random("h2-circle-11|" + q11_old(r)["prompt"])   # (위 9번과 같은 이유)
    p, q = r.choice(Q11_PAIRS)
    swap = r.random() < 0.5                        # True: y축 위의 두 점을 지나고 x축에 접함
    u = F(p + q, 2); v = isqrt(p * q); rad = u     # 두 점이 놓인 축 방향 좌표 u, 다른 좌표 v
    assert v * v == p * q and (p - u) ** 2 + v * v == rad * rad == (q - u) ** 2 + v * v     # 두 점을 지남
    cen = (v, u) if swap else (u, v)
    assert (cen[1] if swap else cen[0]) == rad                                                 # 접하는 축까지의 거리 = 반지름
    # 조건을 만족시키는 원이 제1사분면에서 하나뿐인지: 중심 (u, t) (t > 0), 반지름 u → t^2 = u^2 − ((q − p)/2)^2
    ts = [t for t in [F(i, 2) for i in range(1, 200)] if (p - u) ** 2 + t * t == u * u]
    assert ts == [F(v)]
    kind = r.choice(["a + b + r", "ab"])
    ans = cen[0] + cen[1] + rad if kind == "a + b + r" else cen[0] * cen[1]
    half = F(q - p, 2)
    if kind == "a + b + r":
        wr = [u + half + half, u + v + half, u + half + u, 2 * u + F(p * q), ans + 1, ans - 1]
    else:
        wr = [u * half, F(p * q), u * u, half * v, ans + 1, ans - 2]
    ch, an = mcb(r, ans, wr, lo=0)
    if swap:
        ga = "원 C는 y축 위의 두 점 A(0, %d), B(0, %d)를 지난다." % (p, q); na = "원 C는 x축에 접한다."
    else:
        ga = "원 C는 x축 위의 두 점 A(%d, 0), B(%d, 0)을 지난다." % (p, q); na = "원 C는 y축에 접한다."
    return dict(type="mc", prompt="중심이 제1사분면 위에 있는 원 C가 다음 조건을 만족시킨다. 원 C의 중심의 좌표를 (a, b), 반지름의 길이를 r라 할 때, %s의 값은?" % kind,
                box={"title": "", "lines": ["(가) " + ga, "(나) " + na]}, choices=ch, answer=an,
                why="중심은 선분 AB의 수직이등분선 위에 있으므로 중심의 %s좌표는 %s이고, %s축에 접하므로 r = %s. 중심에서 A까지의 거리가 r: %s + t^2 = %s에서 t = %d (제1사분면). 중심 (%s, %s), r = %s."
                    % ("y" if swap else "x", plain(u), "x" if swap else "y", plain(u), plain(half * half), plain(u * u), v, plain(cen[0]), plain(cen[1]), plain(rad)),
                topic="조건을 만족시키는 원 · 모의고사형 (가)(나)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p, q = r.randint(1, 8), r.randint(1, 8)
        if p != q:
            break
    sx = r.randint(0, 3)
    sg = [(1, 1), (-1, 1), (-1, -1), (1, -1)][sx]
    X, Y = p * sg[0], q * sg[1]
    kind = r.choice(["합", "곱"])
    # 반지름 t: (x - sg0 t)^2 + (y - sg1 t)^2 = t^2 이 (X, Y)를 지남 → t^2 - 2(p+q)t + p^2 + q^2 = 0
    D = (p + q) ** 2 - (p * p + q * q)
    assert D > 0
    roots = [(p + q) - math.sqrt(D), (p + q) + math.sqrt(D)]
    for t in roots:
        assert t > 0 and abs((X - sg[0] * t) ** 2 + (Y - sg[1] * t) ** 2 - t * t) < 1e-9
    ans = 2 * (p + q) if kind == "합" else p * p + q * q
    return dict(type="short", prompt="다음 조건을 만족시키는 원은 두 개이다. 두 원의 반지름의 길이의 %s을 구하시오.\n(가) 점 (%d, %d)를 지난다.\n(나) x축과 y축에 동시에 접한다." % (kind, X, Y),
                answer=str(ans), accept=[], why="중심 (%s, %s), 반지름 r: r^2 − %dr + %d = 0의 두 근의 %s = %d." % ("r" if sg[0] > 0 else "−r", "r" if sg[1] > 0 else "−r", 2 * (p + q), p * p + q * q, kind, ans),
                topic="두 축에 접하는 원 · 모의고사형 (가)(나)", level="중")


def s14(r):
    while True:
        O = (r.randint(-4, 4), r.randint(-4, 4)); R2 = r.choice([5, 10, 13, 25, 25, 50, 65])
        vs = r.sample(lat_pts(R2), 3)
        A, B, C = [(O[0] + v[0], O[1] + v[1]) for v in vs]
        if area2(A, B, C) and max(map(abs, A + B + C)) <= 11 and O != (0, 0):
            break
    eq, (a, b, c) = gen_circ(O[0], O[1], R2, "p")
    # 연립 재확인: 세 점 대입하여 A, B, C 를 구함 (가우스 소거, Fraction)
    rows = [[F(x), F(y), F(1), F(-(x * x + y * y))] for (x, y) in (A, B, C)]
    for i in range(3):
        piv = next(j for j in range(i, 3) if rows[j][i] != 0); rows[i], rows[piv] = rows[piv], rows[i]
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for j in range(3):
            if j != i:
                rows[j] = [vj - rows[j][i] * vi for vj, vi in zip(rows[j], rows[i])]
    assert (rows[0][3], rows[1][3], rows[2][3]) == (a, b, c)
    sys_txt = "; ".join("%s = 0" % lin([(x, "A"), (y, "B"), (1, "C"), (x * x + y * y, "")], None, "p") for (x, y) in (A, B, C))
    return dict(type="essay", prompt="세 점 %s, %s, %s를 지나는 원의 중심의 좌표와 반지름의 길이를 구하시오. (풀이 과정을 쓰시오.)" % (P("A", *A), P("B", *B), P("C", *C)),
                answer="중심 %s, 반지름 %s" % (ptp(*O), sqp(R2)), h=46,
                model="원을 x^2 + y^2 + Ax + By + C = 0으로 놓고 세 점을 대입: %s. 연립하면 A = %s, B = %s, C = %s. %s이므로 중심 %s, 반지름 %s."
                      % (sys_txt, plain(a), plain(b), plain(c), circ_eq(O[0], O[1], R2, "p"), ptp(*O), sqp(R2)),
                keyPoints=["세 점 대입 연립", "A = %s, B = %s, C = %s" % (plain(a), plain(b), plain(c)), "중심 " + ptp(*O), "반지름 " + sqp(R2)],
                rubric=[{"text": "세 점을 대입한 연립방정식을 세움", "points": 3}, {"text": "A = %s, B = %s, C = %s (원의 방정식 %s)" % (plain(a), plain(b), plain(c), eq), "points": 3},
                        {"text": "중심 %s, 반지름 %s" % (ptp(*O), sqp(R2)), "points": 2}],
                topic="세 점을 지나는 원", level="중상")


S15_CAND = None


def s15_cands():
    global S15_CAND
    if S15_CAND is None:
        S15_CAND = []
        for R2 in (2, 4, 5, 8, 9, 10, 13, 16, 20, 25):
            for p in range(-7, 8):
                for q in range(-7, 8):
                    if p * p + q * q <= R2 or p * p == R2 or p == 0 or q == 0:
                        continue
                    D4 = R2 * (p * p + q * q - R2)
                    if isq(D4):
                        S15_CAND.append((R2, p, q))
    return S15_CAND


def s15(r):
    R2, p, q = r.choice(s15_cands())
    A2, B1, C0 = p * p - R2, -2 * p * q, q * q - R2      # A2 m^2 + B1 m + C0 = 0
    s = isqrt(R2 * (p * p + q * q - R2))
    ms = sorted([F(p * q - s, A2), F(p * q + s, A2)])
    lines = []
    Ts = []
    for m in ms:
        n = q - m * p
        assert n * n == R2 * (m * m + 1)                    # 중심과의 거리 = 반지름
        T = (-m * n / (m * m + 1), n / (m * m + 1))
        assert T[0] ** 2 + T[1] ** 2 == R2 and T[1] == m * T[0] + n
        lines.append(yeq(m, n, "p")); Ts.append(T)
    tt2 = dist2(*Ts)
    OP2 = p * p + q * q; L2 = OP2 - R2
    assert tt2 == F(4 * R2 * L2, OP2)
    quad = lin([(A2, "m^2"), (B1, "m"), (C0, "")], "0", "p")
    prompt = ("점 P(%d, %d)에서 원 x^2 + y^2 = %d에 그은 두 접선의 접점을 각각 A, B라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 두 접선의 방정식을 구하시오.\n(2) 선분 AB의 길이를 구하시오.") % (p, q, R2)
    return dict(type="essay", prompt=prompt, answer="(1) %s, %s (2) %s" % (lines[0], lines[1], sqp(tt2)), h=56,
                model="(1) 접선을 y − (%d) = m(x − (%d))라 하면 원의 중심 (0, 0)과의 거리가 %s: |%s| / √(m^2 + 1) = %s → %s, m = %s 또는 %s. 접선 %s, %s. "
                      "(2) 접점 A%s, B%s (원점에서 접선에 내린 수선의 발), AB = %s."
                      % (q, p, sqp(R2), lin([(-p, "m"), (q, "")], None, "p"), sqp(R2), quad, plain(ms[0]), plain(ms[1]), lines[0], lines[1], ptp(*Ts[0]), ptp(*Ts[1]), sqp(tt2)),
                keyPoints=["접선 y − %d = m(x − %d)" % (q, p), quad, lines[0], lines[1], "AB = " + sqp(tt2)],
                rubric=[{"text": "(1) 접선을 y − (%d) = m(x − (%d))로 놓음" % (q, p), "points": 2},
                        {"text": "(1) 중심과 접선 사이의 거리 = 반지름에서 %s" % quad, "points": 2},
                        {"text": "(1) 두 접선 %s, %s" % (lines[0], lines[1]), "points": 2},
                        {"text": "(2) 두 접점의 좌표 %s, %s (또는 PA = %s를 이용)" % (ptp(*Ts[0]), ptp(*Ts[1]), sqp(L2)), "points": 2},
                        {"text": "(2) AB = %s" % sqp(tt2), "points": 2}],
                topic="원 밖의 점에서 그은 접선", level="상")


def s16(r):
    while True:
        (a, b), mul = r.choice([((1, 1), 1), ((1, -1), 1), ((1, 7), 5), ((7, 1), 5), ((1, -7), 5), ((7, -1), 5)])
        h, k, rad = r.randint(-4, 4), r.randint(-4, 4), r.randint(2, 6)
        if (h, k) == (0, 0):
            continue
        # |a h + b k + c| / √(a^2+b^2) = rad/√2 → |a h + b k + c| = rad √((a^2+b^2)/2) = rad·mul
        assert mul * mul * 2 == a * a + b * b
        cs = sorted([-(a * h + b * k) + rad * mul, -(a * h + b * k) - rad * mul])
        if 0 not in cs:
            break
    eq, _ = gen_circ(h, k, rad * rad)
    Smax = F(rad * rad, 2)
    for c in cs:
        d = abs(a * h + b * k + c) / math.sqrt(a * a + b * b)
        assert abs(d * d - rad * rad / 2) < 1e-9
        # 교점 실제 계산 → 넓이
        n = math.sqrt(a * a + b * b); fx, fy = h - a * (a * h + b * k + c) / n ** 2, k - b * (a * h + b * k + c) / n ** 2
        hf = math.sqrt(rad * rad - d * d); ux, uy = -b / n, a / n
        p1, p2 = (fx + ux * hf, fy + uy * hf), (fx - ux * hf, fy - uy * hf)
        area = abs((p1[0] - h) * (p2[1] - k) - (p2[0] - h) * (p1[1] - k)) / 2
        assert abs(area - float(Smax)) < 1e-9
    fd = lambda d: d * math.sqrt(rad * rad - d * d)
    assert all(fd(rad / math.sqrt(2)) >= fd(rad * i / 100) for i in range(1, 100))
    Lc = lin([(a, "x"), (b, "y")], None) + " + c = 0"
    prompt = ("원 %s과 직선 %s이 서로 다른 두 점 A, B에서 만난다. 원의 중심을 P, 점 P와 직선 사이의 거리를 d라 할 때, 다음 물음에 답하시오. (단, c는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 삼각형 PAB의 넓이를 d에 대한 식으로 나타내시오.\n(2) 삼각형 PAB의 넓이의 최댓값과 그때의 c의 값을 모두 구하시오.") % (eq, Lc)
    return dict(type="essay", prompt=prompt, answer="(1) d√(%d − d^2) (0 < d < %d) (2) 최댓값 %s, c = %d 또는 c = %d" % (rad * rad, rad, plain(Smax), cs[0], cs[1]), h=66,
                model="(1) 중심 P(%d, %d), 반지름 %d. AB = 2√(%d − d^2)이므로 넓이 = 1/2 × 2√(%d − d^2) × d = d√(%d − d^2). "
                      "(2) d^2(%d − d^2) = −(d^2 − %s)^2 + %s이므로 d^2 = %s일 때 넓이의 최댓값 %s. |%s| / √%d = d = %d/√2 → c = %d 또는 %d."
                      % (h, k, rad, rad * rad, rad * rad, rad * rad, rad * rad, plain(F(rad * rad, 2)), plain(F(rad ** 4, 4)), plain(F(rad * rad, 2)), plain(Smax),
                         lin([(a, "×(%d)" % h), (b, "×(%d)" % k)], None, "p").replace("×", "") + " + c" if False else "%d + c" % (a * h + b * k), a * a + b * b, rad, cs[0], cs[1]),
                keyPoints=["AB = 2√(%d − d^2)" % (rad * rad), "넓이 d√(%d − d^2)" % (rad * rad), "최댓값 %s (d^2 = %s)" % (plain(Smax), plain(F(rad * rad, 2))), "c = %d, %d" % tuple(cs)],
                rubric=[{"text": "(1) 현의 길이 AB = 2√(%d − d^2)" % (rad * rad), "points": 3}, {"text": "(1) 넓이 d√(%d − d^2)" % (rad * rad), "points": 3},
                        {"text": "(2) 완전제곱식 등으로 최댓값 %s (d^2 = %s)" % (plain(Smax), plain(F(rad * rad, 2))), "points": 4},
                        {"text": "(2) c = %d, %d를 모두 구함 (하나만 구하면 2점)" % tuple(cs), "points": 4}],
                topic="원과 직선, 넓이의 최대", level="최상")


if __name__ == "__main__":
    run(META, josa_all([q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]))
