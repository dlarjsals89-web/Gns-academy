#!/usr/bin/env python3
"""공수2-02 직선의 방정식 ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3). 출제팀 13.
범위: 직선의 방정식, 두 직선의 평행·수직, 점과 직선 사이의 거리(그 활용)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t13_h2util import *

META = dict(unit="h2-line", tag="공수2-02", title="직선의 방정식", grade="공통수학2")
NZ = [-4, -3, -2, -1, 1, 2, 3, 4]


def Lstr(a, b, c, style="fs"):
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return lin([(a, "x"), (b, "y"), (c, "")], "0", style)


def kexpr(a1, a2):
    """a1 k + a2 → '2k + 1'"""
    return lin([(a1, "k"), (a2, "")], None)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); B = (r.randint(-5, 5), r.randint(-5, 5))
        dx, dy = B[0] - A[0], B[1] - A[1]
        if dx and dy and abs(dx) != abs(dy):
            m = F(dy, dx); n = A[1] - m * A[0]
            if n != 0 and m + n != 0:
                break
    assert B[1] == m * B[0] + n
    ans = m + n
    m2 = F(dx, dy); n2 = A[1] - m2 * A[0]
    wr = [m2 + n2, n - m, -m + (A[1] + m * A[0]), m, n, m * n]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="두 점 %s, %s를 지나는 직선의 방정식이 y = mx + n일 때, m + n의 값은? (단, m, n은 상수이다.)" % (P("A", *A), P("B", *B)),
                choices=ch, answer=a, why="기울기 m = %s, y = %s. m + n = %s." % (plain(m), yeq(m, n, "p")[4:], plain(ans)), topic="두 점을 지나는 직선", level="하")


def q2(r):
    while True:
        p, q, rr = r.choice(NZ), r.choice(NZ), r.randint(-6, 6)
        a, b = r.randint(-4, 4), r.randint(-4, 4)
        s = F(-p, q)
        ans = b - s * a
        if abs(p) != abs(q) and gcd(abs(p), abs(q)) == 1 and a != 0 and ans != F(-rr, q):
            break
    sp = F(q, p)
    wr = [b - sp * a, b + s * a, b - (-s) * a, F(-rr, q), ans + 1]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="점 (%d, %d)를 지나고 직선 %s에 평행한 직선의 y절편은?" % (a, b, Lstr(p, q, rr)), choices=ch, answer=an,
                why="기울기 %s, y − (%d) = %s(x − (%d))의 y절편 %s." % (plain(s), b, plain(s), a, plain(ans)), topic="두 직선의 평행", level="하")


def q3(r):
    while True:
        m = F(r.choice(NZ), r.choice([1, 1, 2, 3])); c = r.randint(-5, 5)
        a, b = r.randint(-5, 5), r.randint(-5, 5)
        ans = a + b * m
        if b != 0 and m not in (1, -1) and ans != 0:
            break
    # 확인: 기울기 −1/m 인 직선 y − b = (−1/m)(x − a) 위 (ans, 0)
    assert 0 - b == F(-1) / m * (ans - a)
    wr = [a - b / m, a - b * m, -ans, a + b / m, b + a * m]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="점 (%d, %d)를 지나고 직선 %s에 수직인 직선의 x절편은?" % (a, b, yeq(m, c)), choices=ch, answer=an,
                why="수직인 직선의 기울기 %s. y − (%d) = %s(x − (%d))에 y = 0 대입: x = %s." % (plain(-1 / m), b, plain(-1 / m), a, plain(ans)),
                topic="두 직선의 수직", level="하")


def q4(r):
    while True:
        a, b = r.choice([(3, 4), (4, 3), (3, -4), (4, -3), (5, 12), (12, 5), (5, -12), (8, 6), (6, -8)])
        g = gcd(a, b); a, b = a // g, b // g
        c = r.randint(-9, 9); x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
        nrm = isqrt(a * a + b * b)
        val = a * x0 + b * y0 + c
        if val != 0 and c != 0:
            break
    ans = F(abs(val), nrm)
    wr = [F(abs(val), abs(a) + abs(b)), F(abs(a * x0 + b * y0 - c), nrm), F(abs(val), nrm * nrm), F(abs(a * x0 + b * y0), nrm), F(abs(b * x0 + a * y0 + c), nrm)]
    ch, an = mcb(r, ans, wr, lo=0)
    return dict(type="mc", prompt="점 (%d, %d)와 직선 %s 사이의 거리는?" % (x0, y0, Lstr(a, b, c)), choices=ch, answer=an,
                why="|%d×%d + %d×%d + %d| ÷ √(%d^2 + %s^2) = %d ÷ %d = %s." % (a, x0, b, y0, c, a, b if b > 0 else "(%d)" % b, abs(val), nrm, plain(ans)), topic="점과 직선 사이의 거리", level="중")


def q5(r):
    while True:
        p, q = r.choice(NZ[2:6] + [3, -3]), r.choice(NZ[2:6] + [3, -3])
        v = r.choice([-6, -4, -3, -2, 2, 3, 4, 6]); u = r.randint(-3, 3)
        w1, w2 = r.randint(-5, 5), r.randint(-5, 5)
        al, be = F(v * p, q) - u, F(-v * q, p) - u
        if al.denominator == 1 and be.denominator == 1 and al != be and F(w1) != F(w2) * F(v, q):
            break
    if p < 0:                                            # 시험지에 보이는 식(Lstr)과 풀이의 계수 부호를 맞춤 (α, β는 그대로)
        p, q, w2 = -p, -q, -w2
    # 평행: (al+u)/p = v/q (상수항 비 다름), 수직: (be+u)p + vq = 0
    assert (al + u) * q == v * p and (be + u) * p + v * q == 0
    L1 = lin([(1, "(a %s %d)x" % ("+" if u > 0 else "-", abs(u)) if u else "ax"), (v, "y"), (w1, "")], "0")
    AE = "(a %s %d)" % ("+" if u > 0 else "-", abs(u)) if u else "a"
    L2 = Lstr(p, q, w2)
    ans = al + be
    al2, be2 = F(-v * p, q) - u, F(v * q, p) - u
    wr = [al2 + be, al + be2, al - be, al2 + be2, al * be]
    ch, an = mcb(r, int(ans), [x for x in wr])
    return dict(type="mc", prompt="두 직선 %s, %s가 서로 평행할 때의 상수 a의 값을 α, 서로 수직일 때의 상수 a의 값을 β라 할 때, α + β의 값은?" % (L1, L2),
                choices=ch, answer=an, why="평행: %s : %d = %d : %d (상수항의 비는 다름)에서 α = %s. 수직: %s%s + %d×%d = 0에서 β = %s. α + β = %s."
                % (AE, v, p, q, plain(al), "" if p == 1 else p, AE, v, q, plain(be), plain(ans)),
                topic="두 직선의 평행과 수직", level="중")


def q6(r):
    for _ in range(3000):
        p, x2, y2, y3 = r.randint(-4, 4), r.randint(-4, 5), r.randint(-4, 5), r.randint(-5, 5)
        # A(p, a), B(x2, y2), C(a, y3) 한 직선 위: a^2 − (x2 + y2)a + (x2 − p)y3 + y2 p = 0
        s, pr = x2 + y2, (x2 - p) * y3 + y2 * p
        D = s * s - 4 * pr
        if D <= 0 or not isq(D) or (s + isqrt(D)) % 2:
            continue
        roots = [(s - isqrt(D)) // 2, (s + isqrt(D)) // 2]
        ok = True
        for a in roots:
            A, B, C = (p, a), (x2, y2), (a, y3)
            if len({A, B, C}) < 3 or area2(A, B, C) != 0:
                ok = False
        if ok and pr != 0 and pr != s:
            break
    else:
        raise AssertionError("q6")
    brute = [a for a in range(-60, 61) if area2((p, a), (x2, y2), (a, y3)) == 0]
    assert sorted(brute) == roots
    ans = pr
    wr = [s, -pr, pr + y2, pr - x2, roots[0], roots[1]]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 A(%d, a), B(%d, %d), C(a, %d)가 한 직선 위에 있도록 하는 모든 실수 a의 값의 곱은?" % (p, x2, y2, y3), choices=ch, answer=an,
                why="AB, BC의 기울기가 같다: %s → a = %d 또는 %d, 곱 %d." % (lin([(1, "a^2"), (-s, "a"), (pr, "")], "0", "p"), roots[0], roots[1], pr), topic="세 점이 한 직선 위에 있을 조건", level="중")


def q7(r):
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); B = (r.randint(-5, 5), r.randint(-5, 5))
        dx, dy = B[0] - A[0], B[1] - A[1]
        if dx and dy and (A[0] + B[0]) % 2 == 0 and (A[1] + B[1]) % 2 == 0 and abs(dx) != abs(dy):
            break
    M = (F(A[0] + B[0], 2), F(A[1] + B[1], 2)); s = F(-dx, dy)
    ans = M[1] - s * M[0]
    # 확인: 수직이등분선 위의 점은 A, B에서 같은 거리
    for x in (0, 1, 5):
        Q = (F(x), s * x + ans); assert dist2(Q, A) == dist2(Q, B)
    wr = [M[1] - F(dy, dx) * M[0], M[1] + s * M[0], A[1] - s * A[0], -ans, ans + 1]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="두 점 %s, %s를 이은 선분 AB의 수직이등분선의 y절편은?" % (P("A", *A), P("B", *B)), choices=ch, answer=an,
                why="AB의 중점 %s, AB의 기울기 %s이므로 수직이등분선의 기울기 %s. y절편 %s." % (ptp(*M), plain(F(dy, dx)), plain(s), plain(ans)),
                topic="수직이등분선", level="중")


def q8(r):
    while True:
        p, q = r.randint(-4, 4), r.randint(-4, 4)
        a1, b1, a2, b2 = [r.choice(NZ) for _ in range(4)]
        c1, c2 = -(a1 * p + b1 * q), -(a2 * p + b2 * q)
        if a1 > 0 and a1 * b2 != a2 * b1 and c1 and c2 and p + q != 0 and (p, q) != (0, 0) and abs(a1) + abs(b1) < 6:
            break
    for k in (-2, 0, 1, 3):
        assert (a1 * k + a2) * p + (b1 * k + b2) * q + (c1 * k + c2) == 0
    cst = lin([(c1, "k"), (c2, "")], None)
    eq = "(%s)x + (%s)y %s = 0" % (kexpr(a1, a2), kexpr(b1, b2), ("- " + cst[1:]) if cst.startswith("-") else ("+ " + cst))
    ans = p + q
    wr = [-ans, p - q, q - p, ans + 1, ans - 1, 2 * ans]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="직선 %s는 실수 k의 값에 관계없이 항상 점 (p, q)를 지난다. p + q의 값은?" % eq, choices=ch, answer=an,
                why="k(%s) + (%s) = 0이 k에 관계없이 성립: 두 식을 연립하면 (%d, %d). p + q = %d." % (lin([(a1, "x"), (b1, "y"), (c1, "")], None, "p"), lin([(a2, "x"), (b2, "y"), (c2, "")], None, "p"), p, q, ans),
                topic="정점을 지나는 직선", level="중")


def q9(r):
    while True:
        p, q = r.choice(NZ), r.randint(-4, 4)
        m1, m2 = r.sample([-3, -2, -1, 1, 2, 3], 2)
        c3 = r.randint(-5, 5)
        a3 = F(q - c3, p)
        if a3 not in (m1, m2) and q - m1 * p != 0 and q - m2 * p != 0 and a3 != 0:
            break
    c1, c2 = q - m1 * p, q - m2 * p
    L1, L2 = Lstr(m1, -1, c1), Lstr(m2, -1, c2)
    vals = [F(m1), F(m2), a3]
    # 확인: 각 a에서 평행이거나 교점을 지남
    assert q == a3 * p + c3
    ans = sum(vals)
    wr = [F(m1 + m2), m1 + a3, m2 + a3, ans - 2 * a3, -ans]
    ch, an = mcb(r, ans, wr)
    L3 = "ax - y " + ("+ %d" % c3 if c3 > 0 else "- %d" % -c3 if c3 < 0 else "") + " = 0"
    L3 = L3.replace("y  =", "y =")
    return dict(type="mc", prompt="세 직선 %s, %s, %s가 삼각형을 이루지 않도록 하는 모든 상수 a의 값의 합은?" % (L1, L2, L3), choices=ch, answer=an,
                why="세 번째 직선이 첫째·둘째 직선과 평행할 때 a = %d, %d. 두 직선의 교점 (%d, %d)를 지날 때 a = %s. 합 %s." % (m1, m2, p, q, plain(a3), plain(ans)),
                topic="세 직선의 위치 관계", level="중상")


def q10_old(r):         # (넓이를 이등분하는 직선 — 모의고사형 보강으로 10번에서 빠짐)
    while True:
        A, B, C = [(r.randint(-5, 5), r.randint(-5, 5)) for _ in range(3)]
        M = (F(B[0] + C[0], 2), F(B[1] + C[1], 2))
        if area2(A, B, C) and M[0] != A[0] and M[1] != A[1]:
            m = (M[1] - A[1]) / (M[0] - A[0]); n = A[1] - m * A[0]
            if m + n != 0:
                break
    # 넓이 이등분 확인
    assert area2(A, B, M) == area2(A, M, C) and area2(A, B, M) * 2 == area2(A, B, C)
    ans = m + n
    def line_mn(X, Y):
        if X[0] == Y[0]:
            return None
        mm = (F(Y[1]) - X[1]) / (F(Y[0]) - X[0]); return mm + (X[1] - mm * X[0])
    s_bc = (F(C[1]) - B[1]) / (C[0] - B[0]) if C[0] != B[0] else None
    wr = [line_mn(B, ((A[0] + C[0]) / F(2), (A[1] + C[1]) / F(2))), line_mn(C, ((A[0] + B[0]) / F(2), (A[1] + B[1]) / F(2))),
          (s_bc + A[1] - s_bc * A[0]) if s_bc is not None else None, m - n, -ans, ans + 1]
    ch, an = mcb(r, ans, [w for w in wr if w is not None])
    return dict(type="mc", prompt="세 점 %s, %s, %s를 꼭짓점으로 하는 삼각형 ABC에서 점 A를 지나고 삼각형 ABC의 넓이를 이등분하는 직선의 방정식을 y = mx + n이라 할 때, m + n의 값은?"
                % (P("A", *A), P("B", *B), P("C", *C)), choices=ch, answer=an,
                why="변 BC의 중점 %s를 지나야 한다. 기울기 %s, y절편 %s, m + n = %s." % (ptp(*M), plain(m), plain(n), plain(ans)), topic="넓이를 이등분하는 직선", level="상")


def q11(r):
    while True:
        p, q = r.randint(-4, 4), r.randint(-4, 4); A = (r.randint(-5, 5), r.randint(-5, 5))
        if A[1] != q and (A[0], A[1]) != (p, q) and p != 0 and (A[0] - p) != 0:
            break
    d2 = dist2(A, (p, q))
    # 확인: 기울기 k 직선들 중 최대 거리 = AP (수직일 때)
    kp = -F(A[0] - p, A[1] - q)
    dk = lambda k: F((k * A[0] - A[1] - k * p + q) ** 2, k * k + 1)
    assert dk(kp) == d2 and all(dk(F(t, 7)) <= d2 for t in range(-70, 71))
    cst = lin([(-p, "k"), (q, "")], None)
    eq = "kx - y " + (("- " + cst[1:]) if cst.startswith("-") else ("+ " + cst)) + " = 0"
    wr = [(A[1] - q) ** 2 + 0 * F(1), p * p + q * q, (abs(A[0] - p) + abs(A[1] - q)) ** 2, F(d2, 2), A[0] ** 2 + A[1] ** 2]
    ch, an = mcb(r, d2, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="점 A(%d, %d)와 직선 %s 사이의 거리의 최댓값은? (단, k는 실수이다.)" % (A[0], A[1], eq), choices=ch, answer=an,
                why="직선은 k에 관계없이 점 P(%d, %d)를 지나므로 거리의 최댓값은 AP = %s (AP ⊥ 직선일 때, k = %s)." % (p, q, sqp(d2), plain(kp)),
                topic="점과 직선 사이의 거리의 최대", level="상")


def q12_old(r):         # (넓이가 주어진 삼각형 — 15번 서술형과 겹쳐 뺌)
    for _ in range(5000):
        A = (r.randint(-4, 4), r.randint(-4, 4)); B = (r.randint(-4, 5), r.randint(-4, 5)); c0 = r.randint(-4, 5)
        if B[1] == A[1] or A == B:
            continue
        cross = lambda a: (B[0] - A[0]) * (c0 - A[1]) - (B[1] - A[1]) * (a - A[0])
        a1 = r.randint(-6, 6); K = cross(a1)
        if K == 0:
            continue
        a2 = F(cross(0) + K, B[1] - A[1])          # cross(a2) = −K
        if a2.denominator == 1 and a2 != a1 and abs(a2) <= 15 and abs(K) <= 40:
            break
    else:
        raise AssertionError("q12")
    a2 = int(a2); S = F(abs(K), 2)
    assert cross(a2) == -K
    brute = [a for a in range(-80, 81) if F(area2(A, B, (a, c0)), 2) == S]
    assert sorted(brute) == sorted([a1, a2])
    ans = a1 + a2
    wr = [a1, a2, -ans, ans + 2, ans - 2, a1 * a2]
    ch, an = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, %d)를 꼭짓점으로 하는 삼각형 ABC의 넓이가 %s일 때, 모든 실수 a의 값의 합은?" % (P("A", *A), P("B", *B), c0, fs(S)),
                choices=ch, answer=an, why="직선 AB: %s, AB = %s. 점 C와 직선 AB 사이의 거리를 이용하면 a = %d 또는 %d, 합 %d."
                % (Lstr(*lline(A, B), "p"), sqp(dist2(A, B)), a1, a2, ans), topic="점과 직선 사이의 거리와 넓이", level="상")



# ------------------------------------------------------------------ 모의고사형(검수 G팀 보강): (가)(나) 조건, <보기> ㄱㄴㄷ
SETS7 = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
PAT7 = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)]


def bogi3(r, sts):
    truth = [bool(t) for _, t in sts]
    assert len(sts) == 3 and any(truth)
    key = ", ".join("ㄱㄴㄷ"[i] for i in range(3) if truth[i])
    others = [s for s in SETS7 if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS7.index)
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(sts)]}, opts, str(opts.index(key) + 1), key


def q10(r):
    """(가)(나) — 주어진 직선과 평행(또는 수직)이고, 좌표축과 둘러싸인 삼각형의 넓이가 주어진 직선"""
    r = random.Random("h2-line-10|" + q10_old(r)["prompt"])      # 옛 10번과 같은 만큼 난수를 쓰고 따로 난수를 만든다(다른 문항이 서버본과 달라지지 않게)
    while True:
        p, q = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1), (3, 4), (4, 3), (2, 5), (5, 2)])
        t = r.randint(2, 30); c0 = r.choice([-7, -5, -3, -2, -1, 1, 2, 3, 4, 6])
        S = F(t * t, 2 * p * q)
        if S.denominator == 1 and t % p == 0 and t % q == 0:
            break
    perp = r.random() < 0.5
    # 구하는 직선 l: px + qy = t (t > 0 → 제1사분면을 지난다). 주어진 직선 m: 평행이면 px + qy + c0 = 0, 수직이면 qx − py + c0 = 0
    m_eq = Lstr(q, -p, c0) if perp else Lstr(p, q, c0)
    xi, yi = F(t, p), F(t, q)
    assert xi * yi / 2 == S and xi > 0 and yi > 0
    # 조건을 만족시키는 t 는 ±√(2pqS) 둘뿐이고, 제1사분면을 지나는 것은 t > 0 하나
    sols = [tt for tt in range(-200, 201) if tt != 0 and F(tt * tt, 2 * p * q) == S]
    assert sols == [-t, t]
    kind = r.choice(["합", "y절편", "x절편"])
    ans = xi + yi if kind == "합" else yi if kind == "y절편" else xi
    ask = {"합": "직선 l의 x절편과 y절편의 합은?", "y절편": "직선 l의 y절편은?", "x절편": "직선 l의 x절편은?"}[kind]
    xi2, yi2 = F(t, q), F(t, p)                                   # 평행·수직을 뒤바꾼 실수
    wr = [xi2 + yi2 if kind == "합" else (yi2 if kind == "y절편" else xi2), 2 * S, S, ans * 2, ans / 2, ans + 1, ans - 1]
    ch, an = mcb(r, ans, wr, lo=0)
    return dict(type="mc", prompt="제1사분면을 지나는 직선 l이 다음 조건을 만족시킬 때, %s" % ask,
                box={"title": "", "lines": ["(가) 직선 l은 직선 %s과 %s." % (m_eq, "수직이다" if perp else "평행하다"),
                                            "(나) 직선 l과 x축, y축으로 둘러싸인 부분의 넓이는 %s이다." % fs(S)]},
                choices=ch, answer=an,
                why="(가)에서 직선 l을 %s (k는 상수)로 놓으면 x절편 %s, y절편 %s. (나)에서 [[1/2]] × [[k^2/%d]] = %s, k^2 = %d. 제1사분면을 지나므로 k > 0, k = %d. x절편 %s, y절편 %s."
                    % (lin([(p, "x"), (q, "y")], "k", "p"), "k" if p == 1 else "[[k/%d]]" % p, "k" if q == 1 else "[[k/%d]]" % q, p * q, plain(S), t * t, t, plain(xi), plain(yi)),
                topic="조건을 만족시키는 직선 · 모의고사형 (가)(나)", level="상")


def q12(r):
    """<보기> ㄱㄴㄷ — 두 직선의 수직, 교점, 점과 직선 사이의 거리"""
    r = random.Random("h2-line-12|" + q12_old(r)["prompt"])      # (위 10번과 같은 이유)
    truth = r.choice(PAT7)
    for _ in range(100000):
        a, b = r.choice([(3, 4), (4, 3), (3, -4), (4, -3)])
        if truth[0]:
            a2, b2 = r.choice([(b, -a), (-b, a)])
        else:
            a2, b2 = r.choice([(1, 1), (1, -1), (2, 1), (1, 2), (1, -2), (2, -1), (3, 1), (1, 3)])
        if a2 < 0:
            a2, b2 = -a2, -b2
        p, q = r.randint(-5, 5), r.randint(-5, 5)
        c, c2 = -(a * p + b * q), -(a2 * p + b2 * q)
        x0, y0 = r.randint(-6, 6), r.randint(-6, 6)
        val = abs(a * x0 + b * y0 + c)
        if c and c2 and p != q and p and q and val % 5 == 0 and 0 < val <= 40 and a * b2 - a2 * b != 0 and abs(c) <= 30 and abs(c2) <= 30:
            break
    else:
        raise AssertionError("q12")
    perp = (a * a2 + b * b2 == 0)
    assert perp == bool(truth[0])
    # 교점 다시 계산(연립)
    det = a * b2 - a2 * b
    X, Y = F(b * c2 - b2 * c, det), F(a2 * c - a * c2, det)
    assert (X, Y) == (p, q)
    fp = r.choice([(q, p), (-p, q), (p, -q)])
    assert not (a * fp[0] + b * fp[1] + c == 0 and a2 * fp[0] + b2 * fp[1] + c2 == 0)
    D = val // 5
    fD = r.choice([v for v in (D + 1, D + 2, val, F(abs(a * x0 + b * y0), 5)) if v != D and v > 0 and F(v).denominator == 1])
    s1 = "두 직선 l, m은 서로 수직이다."
    s2 = "두 직선 l, m의 교점의 좌표는 (%d, %d)이다." % ((p, q) if truth[1] else fp)
    s3 = "%s과 직선 l 사이의 거리는 %d이다." % ("원점" if (x0, y0) == (0, 0) else "점 (%d, %d)" % (x0, y0), D if truth[2] else fD)
    box, opts, an, key = bogi3(r, [(s1, perp), (s2, truth[1]), (s3, truth[2])])
    return dict(type="mc", prompt="두 직선 l: %s, m: %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (Lstr(a, b, c), Lstr(a2, b2, c2)),
                box=box, choices=opts, answer=an,
                why="ㄱ. x, y의 계수끼리 곱하여 더하면 %d×%d + %d×%d = %d이므로 %s. ㄴ. 연립하면 교점 (%d, %d). ㄷ. |%d×%d + %d×%d + %d| ÷ 5 = %d. 옳은 것: %s."
                    % (a, a2, b, b2, a * a2 + b * b2, "수직이다" if perp else "수직이 아니다", p, q, a, x0, b, y0, c, D, key),
                topic="두 직선의 위치 관계와 거리 · 모의고사형 <보기>", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p, q = r.randint(-4, 4), r.randint(-4, 4)
        a1, b1, a2, b2 = [r.choice(NZ) for _ in range(4)]
        if a1 * b2 == a2 * b1:
            continue
        c1, c2 = -(a1 * p + b1 * q), -(a2 * p + b2 * q)
        a3, b3, c3 = r.choice(NZ), r.choice(NZ), r.randint(-5, 5)
        m = F(b3, a3); n = q - m * p
        if abs(a3) != abs(b3) and m + n != 0 and (a3 * b1 != a1 * b3) and (a3 * b2 != a2 * b3):
            break
    # 교점 확인 + 수직 확인
    det = a1 * b2 - a2 * b1
    assert (F(b1 * c2 - b2 * c1, det), F(a2 * c1 - a1 * c2, det)) == (p, q) and m * F(-a3, b3) == -1
    ans = m + n
    return dict(type="short", prompt="다음 조건을 만족시키는 직선의 방정식을 y = mx + n이라 할 때, m + n의 값을 구하시오. (단, m, n은 상수이다.)\n(가) 두 직선 %s, %s의 교점을 지난다.\n(나) 직선 %s에 수직이다."
                % (Lstr(a1, b1, c1), Lstr(a2, b2, c2), Lstr(a3, b3, c3)), answer=plain(ans), accept=[fs(ans)],
                why="교점 (%d, %d), 기울기 %s → y = %s, m + n = %s." % (p, q, plain(m), yeq(m, n, "p")[4:], plain(ans)), topic="교점을 지나는 직선과 수직 · 모의고사형 (가)(나)", level="중")


def s14(r):
    while True:
        a, b = r.choice(NZ), r.choice(NZ)
        if gcd(abs(a), abs(b)) != 1 or abs(a) == abs(b) == 1 and r.random() < 0.6:
            continue
        H = (r.randint(-4, 4), r.randint(-4, 4)); t = r.choice([-2, -1, 1, 2])
        c = -(a * H[0] + b * H[1]); A = (H[0] + t * a, H[1] + t * b)
        if c != 0 and max(map(abs, A)) <= 9:
            break
    s = F(b, a); n = A[1] - s * A[0]
    # 연립으로 H 다시 구하기
    # a x + b y = -c, y = s x + n
    x = F(-c - b * n, a + b * s); y = s * x + n
    assert (x, y) == H and (F(A[1] - H[1]) * b == F(A[0] - H[0]) * b * s)
    AH = yeq(s, n, "p")
    return dict(type="essay", prompt="점 A(%d, %d)에서 직선 %s에 내린 수선의 발 H의 좌표를 구하시오. (풀이 과정을 쓰시오.)" % (A[0], A[1], Lstr(a, b, c)),
                answer=ptp(*H), h=46,
                model="주어진 직선의 기울기는 %s이므로 직선 AH의 기울기는 %s. 직선 AH: %s. 주어진 직선과 연립하면 H%s." % (plain(F(-a, b)), plain(s), AH, ptp(*H)),
                keyPoints=["AH의 기울기 " + plain(s), "직선 AH: " + AH, "H" + ptp(*H)],
                rubric=[{"text": "직선 AH의 기울기 %s (수직 조건)" % plain(s), "points": 2}, {"text": "직선 AH의 방정식 %s" % AH, "points": 3},
                        {"text": "연립하여 H%s" % ptp(*H), "points": 3}],
                topic="수선의 발", level="중상")


def s15(r):
    while True:
        A, B, C = [(r.randint(-5, 5), r.randint(-5, 5)) for _ in range(3)]
        if area2(A, B, C) and B[0] != C[0] and B[1] != C[1]:
            break
    a, b, c = lline(B, C)
    bc2 = dist2(B, C); val = abs(a * A[0] + b * A[1] + c)
    d = F(val) / F(isqrt(a * a + b * b)) if isq(a * a + b * b) else None
    S = F(area2(A, B, C), 2)
    # 넓이 = 1/2 × BC × 거리 확인 (제곱으로)
    assert S * S * 4 * (a * a + b * b) == bc2 * val * val
    dtxt = plain(d) if d is not None else ("%d/√%d" % (val, a * a + b * b) if not isq(a * a + b * b) else "")
    d2 = F(val * val, a * a + b * b)
    mslope = F(C[1] - B[1], C[0] - B[0])
    BCeq = Lstr(a, b, c, "p")
    prompt = ("세 점 %s, %s, %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 직선 BC의 방정식을 구하시오.\n(2) 삼각형 ABC의 넓이를 구하시오.") % (P("A", *A), P("B", *B), P("C", *C))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (BCeq, plain(S)), h=52,
                model="(1) 기울기 %s, 직선 BC: %s (%s). (2) BC = %s, 점 A와 직선 BC 사이의 거리 %d/√%d = %s, 넓이 = 1/2 × %s × %s = %s."
                      % (plain(mslope), yeq(mslope, B[1] - mslope * B[0], "p"), BCeq, sqp(bc2), val, a * a + b * b, sqp(d2), sqp(bc2), sqp(d2), plain(S)),
                keyPoints=["직선 BC: " + BCeq, "BC = " + sqp(bc2), "거리 " + sqp(d2), "넓이 " + plain(S)],
                rubric=[{"text": "(1) 직선 BC의 기울기 %s" % plain(mslope), "points": 2}, {"text": "(1) 직선 BC의 방정식 %s (y = mx + n 꼴도 정답)" % BCeq, "points": 2},
                        {"text": "(2) BC = %s" % sqp(bc2), "points": 2}, {"text": "(2) 점 A와 직선 BC 사이의 거리 %s" % sqp(d2), "points": 2},
                        {"text": "(2) 넓이 %s" % plain(S), "points": 2}],
                topic="점과 직선 사이의 거리와 넓이", level="상")


def norm_line(a, b, c):
    g = gcd(gcd(abs(a), abs(b)), abs(c)) or 1
    a, b, c = a // g, b // g, c // g
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return a, b, c


def s16_old(r):          # (각의 이등분선 — 표준 유형이라 2라운드 검수에서 최상 문항을 새로 씀)
    pairs = [((3, 4), (4, -3)), ((3, 4), (4, 3)), ((3, -4), (4, 3)), ((4, 3), (3, -4)), ((3, 4), (-4, 3)), ((4, -3), (3, 4)), ((5, 12), (12, -5)), ((12, 5), (5, -12))]
    while True:
        (a1, b1), (a2, b2) = r.choice(pairs)
        x0, y0 = r.choice(NZ), r.randint(-4, 4)
        c1, c2 = -(a1 * x0 + b1 * y0), -(a2 * x0 + b2 * y0)
        u = norm_line(a1 - a2, b1 - b2, c1 - c2); v = norm_line(a1 + a2, b1 + b2, c1 + c2)
        if u[1] and v[1] and u[0] and v[0] and c1 and c2:
            break
    nrm = isqrt(a1 * a1 + b1 * b1); assert nrm * nrm == a2 * a2 + b2 * b2
    for (a, b, c) in (u, v):
        for x in (-3, 0, 2, 7):
            y = F(-a * x - c, b)
            assert abs(a1 * x + b1 * y + c1) == abs(a2 * x + b2 * y + c2)      # 두 직선까지 거리 같음
    n1, n2 = F(-u[2], u[1]), F(-v[2], v[1])
    S = F(1, 2) * abs(n1 - n2) * abs(x0)
    # 넓이 다시: 세 꼭짓점 (0,n1),(0,n2),(x0,y0)
    assert S == F(area2((0, n1), (0, n2), (x0, y0)), 2) and S > 0
    U, V = Lstr(*u, "p"), Lstr(*v, "p")
    prompt = ("두 직선 %s, %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 두 직선으로부터 같은 거리에 있는 점 P(x, y)가 나타내는 도형의 방정식을 모두 구하시오.\n"
              "(2) (1)에서 구한 도형과 y축으로 둘러싸인 부분의 넓이를 구하시오.") % (Lstr(a1, b1, c1), Lstr(a2, b2, c2))
    return dict(type="essay", prompt=prompt, answer="(1) %s, %s (2) %s" % (U, V, plain(S)), h=68,
                model="(1) |%s| / %d = |%s| / %d에서 %s 또는 %s. (2) 두 직선은 점 (%d, %d)에서 만나고 y절편은 %s, %s이므로 넓이 = 1/2 × %s × %d = %s."
                      % (Lstr(a1, b1, c1, "p")[:-4], nrm, Lstr(a2, b2, c2, "p")[:-4], nrm, U, V, x0, y0, plain(n1), plain(n2), plain(abs(n1 - n2)), abs(x0), plain(S)),
                keyPoints=["거리가 같다는 식(절댓값)", U, V, "y절편 %s, %s" % (plain(n1), plain(n2)), "넓이 " + plain(S)],
                rubric=[{"text": "(1) 점과 직선 사이의 거리 공식으로 |%s| = |%s|을 세움" % (Lstr(a1, b1, c1, "p")[:-4], Lstr(a2, b2, c2, "p")[:-4]), "points": 3},
                        {"text": "(1) 두 직선 %s, %s을 모두 구함 (하나만 구하면 2점)" % (U, V), "points": 4},
                        {"text": "(2) 두 직선의 교점 (%d, %d)와 y절편 %s, %s" % (x0, y0, plain(n1), plain(n2)), "points": 3},
                        {"text": "(2) 넓이 %s" % plain(S), "points": 4}],
                topic="각의 이등분선의 방정식", level="최상")


def s16(r):
    """최상: 정점을 지나는 직선(m 에 관계없이 지나는 점) + 선분과 만날 조건 — 정점이 두 끝점 사이에 있는지에 따라 범위의 꼴이 달라진다(경우 판단)"""
    while True:
        px, py = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 3, 4])
        A = (px + r.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]), r.randint(-6, 7))
        B = (px + r.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]), r.randint(-6, 7))
        if A == B or A[0] == B[0]:
            continue
        mA, mB = F(A[1] - py, A[0] - px), F(B[1] - py, B[0] - px)
        if mA == mB or mA == 0 or mB == 0 or mA.denominator > 3 or mB.denominator > 3 or max(abs(mA), abs(mB)) > 6:
            continue
        if max(map(abs, A + B)) <= 9:
            break
    lo_, hi_ = min(mA, mB), max(mA, mB)
    split = (A[0] - px) * (B[0] - px) < 0            # 정점의 x좌표가 두 끝점 사이 → 직선 x = px 를 넘어 돌아야 하므로 범위가 둘로 갈린다
    # 확인: m 을 촘촘히 바꿔 가며 직선과 선분 AB 가 만나는지(두 끝점이 직선의 반대쪽 또는 직선 위) 직접 판정
    f = lambda m, X: m * (X[0] - px) - (X[1] - py)
    for i in range(-420, 421):
        m = F(i, 60)
        meet = f(m, A) * f(m, B) <= 0
        assert meet == ((m <= lo_ or m >= hi_) if split else (lo_ <= m <= hi_)), (A, B, px, py, m)
    leq = "mx - y %s %sm %s %d = 0" % ("-" if px > 0 else "+", "" if abs(px) == 1 else abs(px), "+" if py > 0 else "-", abs(py))
    ans2 = ("m ≤ %s 또는 m ≥ %s" if split else "%s ≤ m ≤ %s") % (plain(lo_), plain(hi_))
    prompt = ("직선 l: %s과 두 점 %s, %s에 대하여 다음 물음에 답하시오. (단, m은 실수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 직선 l이 m의 값에 관계없이 항상 지나는 점 P의 좌표를 구하시오.\n(2) 직선 l이 선분 AB와 만나도록 하는 m의 값의 범위를 구하시오.") % (leq, P("A", *A), P("B", *B))
    how = ("점 P의 x좌표(%d)가 두 점 A, B의 x좌표 사이에 있으므로, 직선 PA에서 직선 PB까지 선분 AB를 쓸고 지나가려면 y축에 평행한 직선(x = %d)을 넘어야 한다(이 직선은 l로 나타낼 수 없다). 따라서 기울기는 %s 이하이거나 %s 이상" % (px, px, plain(lo_), plain(hi_))
           if split else
           "두 점 A, B가 모두 점 P의 %s에 있으므로, 직선 l이 선분 AB와 만나려면 기울기가 직선 PA와 직선 PB의 기울기 사이에 있어야 한다" % ("오른쪽" if A[0] > px else "왼쪽"))
    return dict(type="essay", prompt=prompt, answer="(1) P%s (2) %s" % (ptp(px, py), ans2), h=70,
                model="(1) m에 대하여 정리하면 m(x %s %d) - (y %s %d) = 0이므로 m의 값에 관계없이 x = %d, y = %d일 때 성립한다. P%s. "
                      "(2) 직선 l은 점 P를 지나고 기울기가 m인 직선이다. 직선 PA의 기울기는 %s, 직선 PB의 기울기는 %s. %s. 답: %s."
                      % ("-" if px > 0 else "+", abs(px), "-" if py > 0 else "+", abs(py), px, py, ptp(px, py), plain(mA), plain(mB), how, ans2),
                keyPoints=["m에 대하여 정리", "P" + ptp(px, py), "PA의 기울기 %s, PB의 기울기 %s" % (plain(mA), plain(mB)), ans2],
                rubric=[{"text": "(1) 식을 m에 대하여 정리함: m(x %s %d) - (y %s %d) = 0" % ("-" if px > 0 else "+", abs(px), "-" if py > 0 else "+", abs(py)), "points": 2},
                        {"text": "(1) P%s" % ptp(px, py), "points": 2},
                        {"text": "(2) 직선 PA의 기울기 %s, 직선 PB의 기울기 %s (두 기울기를 모두 구함)" % (plain(mA), plain(mB)), "points": 4},
                        {"text": "(2) 그림(좌표평면에 P, A, B와 직선을 그림)이나 설명으로 점 P와 선분 AB의 위치를 따져 범위의 꼴을 정함(%s)" % ("두 구간으로 갈림" if split else "두 기울기 사이"), "points": 3},
                        {"text": "(2) %s (등호 포함)" % ans2, "points": 3}],
                topic="정점을 지나는 직선과 선분이 만날 조건", level="최상", src="모의 변형")


if __name__ == "__main__":
    run(META, josa_all([q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]))
