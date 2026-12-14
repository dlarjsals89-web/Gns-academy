#!/usr/bin/env python3
"""대수-05 등차수열과 등비수열 (s-seq) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 16).
표기: 아래첨자 a_{1}, a_{n+1} (인쇄 화면이 아래첨자로 그림), 분수 [[a/b]], 지수 ^(n)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None, keep_order=False):
    """mc() 앞에서 정답 위치가 한쪽(늘 ②, 늘 ④ 등)으로 몰리지 않게 정답보다 작은/큰 오답 수를 고르게 맞춘다.
    오답은 주어진 후보(학생 실수)를 먼저 쓰고, 모자라면 정답 근처 값으로 채운다. 최종 검사는 common.mc() 가 한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    cands = []
    for w in wrong:
        if isinstance(w, (int, F)) and ok(w) and w not in cands:
            cands.append(int(w) if isinstance(w, F) and w.denominator == 1 else w)
    step = F(1, F(ans).denominator) if isinstance(ans, F) and F(ans).denominator > 1 else 1
    pos = r.randint(1, 5)
    for _ in range(5):
        below = [w for w in cands if w < ans][:pos - 1]
        above = [w for w in cands if w > ans][:5 - pos]
        k = 1
        while len(below) < pos - 1 and k < 60:
            c = ans - k * step
            if ok(c) and c not in below and c not in cands:
                below.append(c)
            k += 1
        k = 1
        while len(above) < 5 - pos and k < 60:
            c = ans + k * step
            if ok(c) and c not in above and c not in cands:
                above.append(c)
            k += 1
        if len(below) == pos - 1 and len(above) == 5 - pos:
            return mc(r, ans, below + above, fmt=fmt, lo=lo, hi=hi)
        pos = pos + 1 if len(below) < pos - 1 else pos - 1
    return mc(r, ans, wrong, fmt=fmt, lo=lo, hi=hi)

META = dict(unit="s-seq", tag="대수-05", title="등차수열과 등비수열", grade="대수")



def a_(i, s="a"):
    """a_(i) → a_{1}, a_{n+1} (인쇄 화면이 아래첨자로 그림)"""
    return "%s_{%s}" % (s, str(i).replace("-", "−"))


def sgn(c, first=False):
    """+ 3 / − 3 표기"""
    if first:
        return ("−" if c < 0 else "") + str(abs(c))
    return ("− " if c < 0 else "+ ") + str(abs(c))


def P(v):
    """곱셈·식 속 음수는 괄호: −5 → (−5)"""
    return "(−%d)" % -v if v < 0 else str(v)


def lin_n(a, b, x="n"):
    """an + b 표기: 2n − 3, n + 1, −n, 4n (b = 0이면 생략)"""
    s = ("" if a == 1 else "−" if a == -1 else str(a).replace("-", "−")) + x if a else ""
    if b:
        s = (s + " " + sgn(b)) if s else str(b).replace("-", "−")
    return s or "0"


def gsum(a1, q, n):
    """등비수열의 합 공식 표기: [[a(r^n − 1)/r − 1]] (계수 1·분모 1 생략)"""
    co = "" if a1 == 1 else "−" if a1 == -1 else str(a1).replace("-", "−")
    rr = "(−%d)" % -q if q < 0 else str(q)
    ex = "^n" if n == "n" else "^(%s)" % n
    body = "%s(%s%s − 1)" % (co, rr, ex) if co else "%s%s − 1" % (rr, ex)
    if q - 1 == 1:
        return body
    return "[[%s/%s − 1]]" % (body, rr)


def S(n):
    return a_(n, "S")


# ------------------------------------------------------------------ 선택형
def q1(r):
    """등차수열 두 항 → 다른 항"""
    a1, d = r.randint(-12, 15), r.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6])
    i, j = sorted(r.sample(range(2, 9), 2))
    k = r.randint(12, 25)
    A = lambda n: a1 + (n - 1) * d
    ans = A(k)
    ch, an = mcb(r, ans, [A(k - 1), A(k + 1), a1 + k * d - d * 2, ans + 2 * d, -ans, A(k) - a1])
    return dict(type="mc", prompt="등차수열 {a_{n}}에서 %s = %d, %s = %d일 때, %s의 값은?" % (a_(i), A(i), a_(j), A(j), a_(k)),
                choices=ch, answer=an,
                why="공차 d = (%d − %s) ÷ %d = %d, 첫째항 %d이므로 %s = %d + %d × %s = %d." % (A(j), P(A(i)), j - i, d, a1, a_(k), a1, k - 1, P(d), ans),
                topic="등차수열의 일반항", level="하")


def q2(r):
    """등비수열 두 항 → 다른 항 (공비 음수 포함)"""
    while True:
        a1, q = r.choice([1, 2, 3, -1, -2, 4]), r.choice([2, 3, -2, -3])
        i = r.randint(1, 3); j = i + 3; k = r.randint(j + 1, j + 3)
        G = lambda n: a1 * q ** (n - 1)
        if abs(G(k)) <= 3000:
            break
    ans = G(k)
    ch, an = mcb(r, ans, [-ans, G(k - 1), G(k + 1), G(j) * q ** (k - j - 1), a1 * abs(q) ** (k - 1)])
    return dict(type="mc", prompt="공비가 실수인 등비수열 {a_{n}}에서 %s = %d, %s = %d일 때, %s의 값은?" % (a_(i), G(i), a_(j), G(j), a_(k)),
                choices=ch, answer=an,
                why="r^3 = %d ÷ (%d) = %d이고 r는 실수이므로 r = %d. %s = %s × r^(%d) = %d." % (G(j), G(i), q ** 3, q, a_(k), a_(j), k - j, ans),
                topic="등비수열의 일반항", level="하")


def q3(r):
    """등차중항·등비중항"""
    while True:
        s = r.choice([1, 2, 3]); m, n = r.sample(range(1, 7), 2)
        p, q = s * m * m, s * n * n
        if (p + q) % 2 == 0 and p != q:
            break
    x, y = (p + q) // 2, s * m * n
    ans = x + y
    ch, an = mcb(r, ans, [x - y, p + q + y, x + 2 * y, 2 * x + y, y + abs(q - p) // 2])
    return dict(type="mc", prompt="%d, x, %d의 세 수가 이 순서대로 등차수열을 이루고, %d, y, %d의 세 수가 이 순서대로 등비수열을 이룬다. y > 0일 때, x + y의 값은?" % (p, q, p, q),
                choices=ch, answer=an,
                why="등차중항 x = (%d + %d) ÷ 2 = %d, 등비중항 y^2 = %d × %d = %d에서 y = %d. 합 %d." % (p, q, x, p, q, y * y, y, ans),
                topic="등차중항과 등비중항", level="하")


def q4(r):
    """등차수열의 합"""
    a1, d = r.randint(-8, 10), r.choice([-3, -2, 2, 3, 4, 5])
    i, j = r.choice([(2, 5), (3, 7), (2, 6), (4, 9), (3, 6)])
    n = r.choice([10, 12, 15, 20])
    A = lambda t: a1 + (t - 1) * d
    ans = sum(A(t) for t in range(1, n + 1))
    assert ans == n * (2 * a1 + (n - 1) * d) // 2
    ch, an = mcb(r, ans, [n * (a1 + A(n)), n * A(n) // 1 - n * d, ans + n * d, ans - n * d, n * (2 * a1 + n * d) // 2])
    return dict(type="mc", prompt="등차수열 {a_{n}}에서 %s = %d, %s = %d일 때, 첫째항부터 제%d항까지의 합은?" % (a_(i), A(i), a_(j), A(j), n),
                choices=ch, answer=an,
                why="d = %d, a_{1} = %d. %s = [[%d{2 × %s + %d × %s}/2]] = %d." % (d, a1, S(n), n, P(a1), n - 1, P(d), ans),
                topic="등차수열의 합", level="하")


def q5(r):
    """등비수열의 합이 처음으로 N보다 커지는 n"""
    a1, q = r.choice([(1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (4, 2), (5, 2)])
    n0 = r.randint(6, 10) if q == 2 else r.randint(4, 7)
    Sn = lambda n: a1 * (q ** n - 1) // (q - 1)
    N = r.randint(Sn(n0 - 1), Sn(n0) - 1)
    ans = min(n for n in range(1, 40) if Sn(n) > N)
    assert ans == n0
    ch, an = mcb(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2], fmt=str, lo=0)
    return dict(type="mc", prompt="첫째항이 %d, 공비가 %d인 등비수열의 첫째항부터 제n항까지의 합이 처음으로 %d보다 커지도록 하는 자연수 n의 값은?" % (a1, q, N),
                choices=ch, answer=an,
                why="%s = %s. %s = %d ≤ %d < %s = %d이므로 n = %d." % (S("n"), gsum(a1, q, "n"), S(n0 - 1), Sn(n0 - 1), N, S(n0), Sn(n0), ans),
                topic="등비수열의 합", level="중")


def q6(r):
    """S_{n} 이 주어질 때 일반항 (상수항 있음)"""
    p, q, c = r.randint(1, 3), r.randint(-4, 5), r.choice([x for x in range(-5, 6) if x])
    Sf = lambda n: p * n * n + q * n + c
    a = lambda n: Sf(n) - Sf(n - 1) if n >= 2 else Sf(1)
    k = r.randint(5, 10)
    ans = a(1) + a(k)
    wrong_a1 = 2 * p - p + q   # 공식에 n = 1 대입(상수항 무시)
    ch, an = mcb(r, ans, [wrong_a1 + a(k), ans - c + 1, Sf(k) + Sf(1), a(1) + a(k + 1), a(1) + a(k - 1)])
    poly = ("" if p == 1 else str(p)) + "n^2" + ("" if q == 0 else " " + ("− " if q < 0 else "+ ") + ("" if abs(q) == 1 else str(abs(q))) + "n") + " " + sgn(c)
    return dict(type="mc", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = %s일 때, a_{1} + %s의 값은?" % (poly, a_(k)),
                choices=ch, answer=an,
                why="a_{1} = S_{1} = %d, n ≥ 2일 때 a_{n} = S_{n} − S_{n−1} = %s이므로 %s = %d. 합 %d." % (a(1), lin_n(2 * p, q - p), a_(k), a(k), ans),
                topic="수열의 합과 일반항", level="중")


def q7(r):
    """등차수열 합의 최댓값"""
    while True:
        a1, d = r.randint(25, 60), -r.choice([2, 3, 4, 5])
        terms = [a1 + i * d for i in range(60)]
        if 0 not in terms:
            break
    sums = [sum(terms[:n]) for n in range(1, 60)]
    ans = max(sums)
    n0 = sums.index(ans) + 1
    assert sums.count(ans) == 1
    ch, an = mcb(r, ans, [sums[n0], sums[n0 - 2], ans + terms[n0], ans + a1, ans - abs(d)])
    return dict(type="mc", prompt="첫째항이 %d, 공차가 %d인 등차수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 할 때, S_{n}의 최댓값은?" % (a1, d),
                choices=ch, answer=an,
                why="a_{n} = %d %s(n − 1) > 0인 n은 %d까지이므로 최댓값은 %s = %d." % (a1, sgn(d), n0, S(n0), ans),
                topic="등차수열의 합의 최대", level="중")


def q8(r):
    """몇 항씩 묶은 합 (등비)"""
    while True:
        g = r.choice([2, 3])
        a1, q = r.choice([1, 2, 3, -1, -2, 4, 5]), r.choice([2, -2, 3])
        G = lambda n: a1 * q ** (n - 1)
        T = lambda s: sum(G(s + t) for t in range(g))
        A, B, ans = T(1), T(1 + g), T(1 + 2 * g)
        if A != 0 and abs(ans) <= 6000:
            break
    assert A != 0 and ans * A == B * B
    ch, an = mcb(r, ans, [2 * B - A, B * q, B * q ** (g - 1), B + (B - A), -ans])
    nm = lambda s: " + ".join(a_(s + t) for t in range(g))
    return dict(type="mc", prompt="등비수열 {a_{n}}에 대하여 %s = %d, %s = %d일 때, %s의 값은?" % (nm(1), A, nm(1 + g), B, nm(1 + 2 * g)),
                choices=ch, answer=an,
                why="%s = r^(%d)(%s)이므로 r^(%d) = %s. 구하는 값 %d × %s = %d." % (nm(1 + g), g, nm(1), g, plain(F(B, A)), B, P(B // A), ans),
                topic="등비수열의 성질", level="중")


def q9(r):
    """a_{3} + a_{7}, a_{2}a_{8} → 항 (등차, 공차 양수)"""
    while True:
        m, d = r.randint(-6, 10), r.randint(1, 5)
        P = (m - 3 * d) * (m + 3 * d)
        if P != 0:
            break
    k = r.randint(9, 15)
    sols = [dd for dd in range(1, 50) if m * m - 9 * dd * dd == P]
    assert sols == [d]
    ans = m + (k - 5) * d
    ch, an = mcb(r, ans, [m + (k - 5) * (-d), m + (k - 4) * d, m + (k - 6) * d, 2 * m + (k - 5) * d, ans + m])
    return dict(type="mc", prompt="공차가 양수인 등차수열 {a_{n}}에 대하여 a_{3} + a_{7} = %d, a_{2} × a_{8} = %d일 때, %s의 값은?" % (2 * m, P, a_(k)),
                choices=ch, answer=an,
                why="a_{5} = %d이고 a_{2} = %d − 3d, a_{8} = %d + 3d이므로 %d − 9d^2 = %d, d = %d. %s = a_{5} + %dd = %d." % (m, m, m, m * m, P, d, a_(k), k - 5, ans),
                topic="등차수열의 성질", level="상")


def q10(r):
    """S_{m}, S_{2m} → S_{3m}"""
    a1, d, m = r.randint(-10, 12), r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([4, 5, 6, 8, 10])
    Sx = lambda n: n * (2 * a1 + (n - 1) * d) // 2
    X, Y = Sx(m), Sx(2 * m)
    ans = Sx(3 * m)
    assert ans == 3 * (Y - X)
    ch, an = mcb(r, ans, [2 * Y - X, X + Y, 3 * Y - 2 * X, 3 * X, Y + (Y - X) + d])
    return dict(type="mc", prompt="등차수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 하자. %s = %d, %s = %d일 때, %s의 값은?" % (S(m), X, S(2 * m), Y, S(3 * m)),
                choices=ch, answer=an,
                why="%s, %s − %s, %s − %s도 등차수열(공차 %d^2d)을 이루므로 %s = 3(%s − %s) = %d." % (S(m), S(2 * m), S(m), S(3 * m), S(2 * m), m, S(3 * m), S(2 * m), S(m), ans),
                topic="등차수열의 합의 성질", level="상")


def q11(r):
    """S_{n} = p·rⁿ + k 가 첫째항부터 등비수열이 되는 k"""
    p, q = r.choice([(p, q) for p in (1, 2, 3, 4, 5) for q in (2, 3, 4) if p != q])
    k = -p
    a = lambda n: (p * q + k) if n == 1 else p * (q - 1) * q ** (n - 1)
    assert a(1) * a(3) == a(2) ** 2 and a(1) == p * (q - 1)
    t = r.choice([2, 3])
    ans = k + a(t)
    ch, an = mcb(r, ans, [p + a(t), a(t), k + a(t + 1), k + p * q ** (t - 1), -1 + a(t)])
    return dict(type="mc", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = %s%d^n + k일 때, 수열 {a_{n}}이 첫째항부터 등비수열을 이루도록 하는 상수 k에 대하여 k + %s의 값은?" % ("" if p == 1 else "%d × " % p, q, a_(t)),
                choices=ch, answer=an,
                why="n ≥ 2일 때 a_{n} = %d × %d^(n−1)이고 a_{1} = %d + k가 %d이어야 하므로 k = %d. %s = %d. 합 %d." % (p * (q - 1), q, p * q, p * (q - 1), k, a_(t), a(t), ans),
                topic="등비수열의 합과 일반항", level="상")


def q12(r):
    """|a_{n}| 의 합 (모의고사형)"""
    while True:
        a1, d = -r.randint(8, 30), r.choice([2, 3, 4, 5])
        A = lambda n: a1 + (n - 1) * d
        n = r.choice([12, 15, 16, 18, 20])
        if A(n) > 0 and any(A(t) < 0 for t in range(1, n)):
            break
    i, j = r.choice([(3, 8), (2, 7), (4, 9), (2, 6)])
    ans = sum(abs(A(t)) for t in range(1, n + 1))
    plainsum = sum(A(t) for t in range(1, n + 1))
    neg = sum(-A(t) for t in range(1, n + 1) if A(t) < 0)
    ch, an = mcb(r, ans, [plainsum, abs(plainsum), ans - 2 * abs(A(1)), plainsum + neg, ans + abs(A(1))])
    terms = " + ".join("|%s|" % a_(t) for t in (1, 2, 3)) + " + ⋯ + |%s|" % a_(n)
    return dict(type="mc", prompt="등차수열 {a_{n}}에서 %s = %d, %s = %d일 때, %s의 값은?" % (a_(i), A(i), a_(j), A(j), terms),
                choices=ch, answer=an,
                why="a_{n} = %d %s(n − 1). 음수인 항의 합 %d, 양수인 항의 합 %d이므로 %d + %d = %d." % (a1, sgn(d), -neg, ans - neg, neg, ans - neg, ans),
                topic="절댓값이 있는 등차수열의 합", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    """세 양수 등비수열: 합과 곱 → 제곱의 합"""
    while True:
        s = r.choice([1, 2, 3, 4]); m, k = r.sample(range(1, 6), 2)
        x, y, z = s * m * m, s * m * k, s * k * k
        if x + y + z <= 100:
            break
    Sm, P = x + y + z, x * y * z
    ans = x * x + y * y + z * z
    yy = round(P ** (1 / 3))
    assert yy ** 3 == P and (Sm - yy) ** 2 - 2 * yy * yy + yy * yy == ans
    return dict(type="short", prompt="세 양수 x, y, z가 이 순서대로 등비수열을 이루고, x + y + z = %d, xyz = %d일 때, x^2 + y^2 + z^2의 값을 구하시오." % (Sm, P),
                answer=str(ans), accept=[str(ans)],
                why="y^2 = xz이므로 y^3 = %d, y = %d. x + z = %d, xz = %d. x^2 + z^2 = %d^2 − 2 × %d = %d, 답 %d." % (P, y, Sm - y, y * y, Sm - y, y * y, ans - y * y, ans),
                topic="등비중항", level="중")


def s14(r):
    """a_{1} + a_{3}, a_{2} + a_{4} → 공비, 첫째항 → S_{6}"""
    a1, q = r.choice([1, 2, 3, 4, 5, -1, -2]), r.choice([2, 3, -2, -3])
    G = lambda n: a1 * q ** (n - 1)
    A, B = G(1) + G(3), G(2) + G(4)
    n = r.choice([5, 6])
    ans = sum(G(t) for t in range(1, n + 1))
    assert ans == a1 * (q ** n - 1) // (q - 1)
    prompt = ("등비수열 {a_{n}}에 대하여 a_{1} + a_{3} = %d, a_{2} + a_{4} = %d일 때, 이 수열의 첫째항부터 제%d항까지의 합을 구하시오. (풀이 과정을 쓰시오.)" % (A, B, n))
    return dict(type="essay", prompt=prompt, answer=str(ans), h=48,
                model="a_{2} + a_{4} = r(a_{1} + a_{3})이므로 r = %d ÷ %s = %d. a_{1}(1 + r^2) = %d에서 a_{1} = %d. %s = %s = %d." % (B, P(A), q, A, a1, S(n), gsum(a1, q, n), ans),
                keyPoints=["공비 %d" % q, "첫째항 %d" % a1, "답 %d" % ans],
                rubric=[{"text": "a_{2} + a_{4} = r(a_{1} + a_{3})에서 공비를 구함 (r = %d)" % q, "points": 3},
                        {"text": "첫째항을 구함 (a_{1} = %d)" % a1, "points": 3},
                        {"text": "등비수열의 합 공식으로 %s = %d" % (S(n), ans), "points": 2}],
                topic="등비수열의 합", level="중상")


def s15(r):
    """a_i, S_j → 첫째항·공차 → S_{n} 최대"""
    while True:
        a1, d = r.randint(20, 45), -r.choice([2, 3, 4, 5])
        A = lambda n: a1 + (n - 1) * d
        if all(A(t) != 0 for t in range(1, 60)):
            break
    i, j = r.choice([(4, 6), (3, 8), (5, 10), (2, 9), (6, 5)])
    Sx = lambda n: n * (2 * a1 + (n - 1) * d) // 2
    Si = Sx(j)
    # 연립: a1 + (i−1)d = A(i), j a1 + j(j−1)/2 d = Si → 해가 하나뿐인지 확인
    sol = [(x, y) for x in range(-100, 101) for y in range(-20, 21) if x + (i - 1) * y == A(i) and 2 * j * x + j * (j - 1) * y == 2 * Si]
    assert sol == [(a1, d)]
    n0 = max(t for t in range(1, 60) if A(t) > 0)
    best = Sx(n0)
    assert best == max(Sx(t) for t in range(1, 80))
    prompt = ("등차수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 할 때, %s = %d, %s = %d이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 이 수열의 첫째항과 공차를 구하시오.\n(2) S_{n}이 최대가 되도록 하는 자연수 n의 값과 그때의 최댓값을 구하시오.") % (a_(i), A(i), S(j), Si)
    return dict(type="essay", prompt=prompt, answer="(1) 첫째항 %d, 공차 %d (2) n = %d, 최댓값 %d" % (a1, d, n0, best), h=60,
                model="(1) a_{1} + %sd = %d, %da_{1} + %dd = %d의 두 식을 연립하면 a_{1} = %d, d = %d. (2) a_{n} = %d %s(n − 1) > 0에서 n ≤ %d이므로 n = %d일 때 최대, %s = %d." % (
                    "" if i == 2 else i - 1, A(i), j, j * (j - 1) // 2, Si, a1, d, a1, sgn(d), n0, n0, S(n0), best),
                keyPoints=["연립방정식", "a_{1} = %d, d = %d" % (a1, d), "양수인 항은 제%d항까지" % n0, "최댓값 %d" % best],
                rubric=[{"text": "%s, %s 를 a_{1}, d 에 대한 식으로 세움" % (a_(i), S(j)), "points": 2},
                        {"text": "(1) 첫째항 %d, 공차 %d" % (a1, d), "points": 3},
                        {"text": "a_{n} > 0 인 n의 범위(n ≤ %d)를 구함" % n0, "points": 3},
                        {"text": "(2) n = %d, 최댓값 %d" % (n0, best), "points": 2}],
                topic="등차수열의 합의 최대", level="상")


def s16(r):
    """a_{1}, aₚ, a_q 가 등비수열 → a_{1}과 d 의 관계, 공비, S_{10}"""
    while True:
        p, qq = r.choice([(2, 4), (3, 9), (3, 7), (4, 10)])
        num, den = (p - 1) ** 2, qq - 2 * p + 1
        if num % den == 0:
            c = num // den   # a1 = c d
            break
    d = r.choice([1, 2, 3, -1, -2, 4])
    a1 = c * d
    A = lambda n: a1 + (n - 1) * d
    assert d != 0 and A(p) ** 2 == A(1) * A(qq) and A(1) != 0
    ratio = F(A(p), A(1))
    assert ratio.denominator == 1 and ratio != 1
    m = r.randint(5, 8)
    T = A(m)
    sols = [dd for dd in range(-50, 51) if dd != 0 and (c * dd + (m - 1) * dd) == T]
    assert sols == [d]
    n = 10
    tot = sum(A(t) for t in range(1, n + 1))
    prompt = ("공차가 0이 아닌 등차수열 {a_{n}}에 대하여 a_{1}, %s, %s의 세 수가 이 순서대로 등비수열을 이룬다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 등차수열 {a_{n}}의 공차를 d라 할 때, a_{1}을 d에 대한 식으로 나타내시오.\n"
              "(2) %s = %d일 때, a_{1}, %s, %s의 세 수가 이루는 등비수열의 공비와 a_{1} + a_{2} + ⋯ + a_{10}의 값을 구하시오.") % (a_(p), a_(qq), a_(m), T, a_(p), a_(qq))
    rel = "a_{1} = d" if c == 1 else "a_{1} = %dd" % c
    co = lambda v: "" if v == 1 else str(v)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) 공비 %d, 합 %d" % (rel, int(ratio), tot), h=72,
                model="(1) (a_{1} + %sd)^2 = a_{1}(a_{1} + %dd)를 정리하면 %sd^2 = %sa_{1}d, d ≠ 0이므로 %s. (2) %s = %dd = %d에서 d = %d, a_{1} = %d. 공비 %s ÷ a_{1} = %d, 합 [[10{2 × %s + 9 × %s}/2]] = %d." % (
                    co(p - 1), qq - 1, co((p - 1) ** 2), co(den), rel, a_(m), c + m - 1, T, d, a1, a_(p), int(ratio), P(a1), P(d), tot),
                keyPoints=["등비중항 식", rel, "d = %d" % d, "공비 %d" % int(ratio), "합 %d" % tot],
                rubric=[{"text": "등비중항으로 (a_{1} + %sd)^2 = a_{1}(a_{1} + %dd)를 세움" % (co(p - 1), qq - 1), "points": 4},
                        {"text": "d ≠ 0 을 이용해 (1) %s" % rel, "points": 3},
                        {"text": "d와 a_{1}의 값을 구함 (d = %d, a_{1} = %d)" % (d, a1), "points": 3},
                        {"text": "공비 %d" % int(ratio), "points": 2},
                        {"text": "a_{1} + a_{2} + ⋯ + a_{10} = %d" % tot, "points": 2}],
                topic="등차수열과 등비수열의 활용", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
