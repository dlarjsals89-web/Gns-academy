#!/usr/bin/env python3
"""미적2-01 「수열의 극한」(c2-seq) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2-2팀, 2026-12-22).
새 범위: 수열의 수렴·발산, 극한의 성질, 등비수열의 극한 (급수 없음).
12유형 × 4문항: ∞/∞ 꼴(차수 같음) · ∞/∞ 꼴(곱·차수 다름) · 근호가 있는 ∞/∞ 꼴 · ∞−∞ 꼴(근호 둘) · ∞−∞ 꼴(근호 하나) · 분모에 ∞−∞ 꼴 ·
극한의 성질 · 극한의 성질로 lim a_n 구하기 · 등비수열의 극한(1) · 등비수열의 극한(2) · 등비수열이 수렴하는 정수 x의 개수 · (an+b)a_n 꼴의 활용.
정답은 Fraction 으로 계산하고 큰 n 대입(Decimal 60자리 · Fraction)으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decimal import Decimal, getcontext
from stage_common import run_calc
from c2new_lib import F, fs, plain, M, LIM, facc, NF, cn, josa, poly, sg, near, fresh

META = dict(unit="c2-seq", tag="미적2-01", title="수열의 극한", grade="기하·미적분2")
getcontext().prec = 60
BIG = 10 ** 9
DN = Decimal(10) ** 14


def pn(cs):
    return poly(cs, "n")


def dsq(v):
    return Decimal(v).sqrt()


def dnear(v, ans, eps="1e-9"):
    ans = F(ans)
    assert abs(Decimal(v) - Decimal(ans.numerator) / Decimal(ans.denominator)) < Decimal(eps), (v, ans)


def item(expr, ans):
    return dict(label=LIM + expr, answer=plain(ans), accept=facc(ans))


@fresh
def t1(r):
    a, b, c, d = r.randint(1, 9), r.choice([1, 2, 3, 4, 5, -1, -2, -3]), r.randint(1, 9), r.choice([1, 2, 3, 4, -1, -2])
    deg = r.choice([1, 2, 2])
    m = r.choice([0, 1, 2, -1, -3]) if deg == 2 else 0
    ans = F(a, c)
    assert near(F(a * BIG ** deg + m * BIG + b, c * BIG ** deg + d), ans, 1e-6)
    return item("[[%s/%s]]" % (pn([(a, deg), (m, 1), (b, 0)]), pn([(c, deg), (d, 0)])), ans)


@fresh
def t2(r):
    k = r.randrange(3)
    p, q, s, u = r.randint(1, 4), r.choice([1, 2, 3, -1, -2]), r.randint(1, 4), r.choice([1, 2, -1, -3])
    t, w = r.randint(1, 6), r.randint(1, 6)
    n = BIG
    if k == 0:      # (pn+q)(sn+u)/(tn^2+w)
        ans = F(p * s, t)
        assert near(F((p * n + q) * (s * n + u), t * n * n + w), ans, 1e-6)
        return item("[[(%s)(%s)/%s]]" % (pn([(p, 1), (q, 0)]), pn([(s, 1), (u, 0)]), pn([(t, 2), (w, 0)])), ans)
    if k == 1:      # 분모 차수가 큼 → 0
        assert near(F(p * n + q, t * n * n + w), 0, 1e-6)
        return item("[[%s/%s]]" % (pn([(p, 1), (q, 0)]), pn([(t, 2), (w, 0)])), F(0))
    ans = F(t, p * s)   # tn^2 / ((pn+q)(sn+u))
    assert near(F(t * n * n + w, (p * n + q) * (s * n + u)), ans, 1e-6)
    return item("[[%s/(%s)(%s)]]" % (pn([(t, 2), (w, 0)]), pn([(p, 1), (q, 0)]), pn([(s, 1), (u, 0)])), ans)


@fresh
def t3(r):
    a, b = r.randint(1, 9), r.choice([1, 2, 3, -1, -2])
    c, d, e = r.choice([1, 2, 3]), r.randint(1, 9), r.choice([0, 1, 2, 3])
    ans = F(a, c + e)
    dnear((a * DN + b) / (dsq(c * c * DN * DN + d) + e * DN), ans)
    den = "√{%s}" % pn([(c * c, 2), (d, 0)]) + (" + %s" % cn(e, "n") if e else "")
    return item("[[%s/%s]]" % (pn([(a, 1), (b, 0)]), den), ans)


@fresh
def t4(r):
    a, b = r.sample(range(0, 13), 2)
    if b == 0:
        a, b = b, a
    c = r.choice([1, 1, 2])
    ans = F(a - b, 2 * c)
    dnear(dsq(c * c * DN * DN + a * DN) - dsq(c * c * DN * DN + b * DN), ans)
    t = lambda k: "√{%s}" % pn([(c * c, 2), (k, 1)])
    return item("(%s %s %s)" % (t(a), M, t(b)), ans)


@fresh
def t5(r):
    c, a = r.choice([1, 1, 2, 3]), r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, -1, -2, -3, -4, -6])
    b = r.choice([0, 0, 1, 2, 5])
    ans = F(a, 2 * c)
    dnear(dsq(c * c * DN * DN + a * DN + b) - c * DN, ans)
    return item("(√{%s} %s %s)" % (pn([(c * c, 2), (a, 1), (b, 0)]), M, cn(c, "n")), ans)


@fresh
def t6(r):
    c, a, k = r.choice([1, 1, 2]), r.choice([1, 2, 3, 4, 5, 6, 8]), r.choice([1, 2, 3, 4])
    ans = F(k * 2 * c, a)
    dnear(k / (dsq(c * c * DN * DN + a * DN) - c * DN), ans, "1e-7")
    return item("[[%d/√{%s} %s %s]]" % (k, pn([(c * c, 2), (a, 1)]), M, cn(c, "n")), ans)


@fresh
def t7(r):
    while True:
        al, be = r.choice([1, 2, 3, 4, 5, -1, -2, -3]), r.choice([1, 2, 3, 4, -1, -2])
        p, q = r.choice([1, 2, 3]), r.choice([1, 2, 3, -1, -2])
        k = r.randrange(3)
        if k == 0:
            ans, expr, f = F(p * al + q * be), "(%sa_{n}%s)" % ("" if p == 1 else p, sg(q, cn(abs(q), "b_{n}"))), lambda a, b: p * a + q * b
        elif k == 1:
            ans, expr, f = F(p * al * be + q), "(%sa_{n}b_{n}%s)" % ("" if p == 1 else p, sg(q, str(abs(q)))), lambda a, b: p * a * b + q
        else:
            if be + q == 0:
                continue
            ans, expr, f = F(p * al, be + q), "[[%sa_{n}/b_{n}%s]]" % ("" if p == 1 else p, sg(q, str(abs(q)))), lambda a, b: p * a / (b + q)
        if ans.denominator <= 6:
            break
    e = F(1, BIG)
    assert near(f(al + e, be - e), ans, 1e-6)
    return dict(label="%sa_{n} = %s, %sb_{n} = %s일 때, %s%s" % (LIM, NF(al), LIM, NF(be), LIM, expr), answer=plain(ans), accept=facc(ans))


@fresh
def t8(r):
    while True:
        p, q, s, k = r.randint(1, 4), r.randint(-5, 6), r.choice([1, 2, 3, -1, -2]), r.randint(-3, 6)
        if k == p or q == 0:
            continue
        L = F(q - k * s, k - p)
        if L + s == 0 or L == 0 or L.denominator > 5:
            continue
        break
    assert (p * L + q) / (L + s) == k
    pa = ("" if p == 1 else str(p)) + "a_{n}"
    return dict(label="%s[[%s%s/a_{n}%s]] = %s일 때, %sa_{n}" % (LIM, pa, sg(q, str(abs(q))), sg(s, str(abs(s))), NF(k), LIM),
                answer=plain(L), accept=facc(L))


@fresh
def t9(r):
    p = r.choice([3, 4, 5, 6, 7])
    q = r.choice([x for x in range(2, p)])
    c, d = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3])
    sq = r.choice([1, 1, -1])
    ans = F(c * p, d)
    n = 400
    assert abs(F(c * p ** (n + 1) + (sq * q) ** n, d * p ** n + q ** (n + 1)) - ans) < F(1, 10 ** 20)
    qs = "%d^n" % q if sq > 0 else "(%s%d)^n" % (M, q)
    return item("[[%s%d^(n+1) + %s/%s%d^n + %d^(n+1)]]" % ("" if c == 1 else "%d×" % c, p, qs, "" if d == 1 else "%d×" % d, p, q), ans)


@fresh
def t10(r):
    k = r.randrange(3)
    n = 400
    if k == 0:      # (a^n − b^n)/(a^n + b^n) 꼴에 계수
        a, b = sorted(r.sample([2, 3, 4, 5, 6, 7], 2))
        c, d = r.choice([1, 2, 3, 5]), r.choice([1, 2, 3, 4])
        big_top = r.random() < 0.5
        if big_top:     # 큰 밑 b 의 계수: 분자 c, 분모 d
            ans = F(c, d)
            v = F(c * b ** n - a ** n, d * b ** n + a ** n)
            return_ = "[[%s%d^n %s %d^n/%s%d^n + %d^n]]" % ("" if c == 1 else "%d×" % c, b, M, a, "" if d == 1 else "%d×" % d, b, a)
        else:
            ans = F(-1, d)
            v = F(c * a ** n - b ** n, d * b ** n + a ** n)
            return_ = "[[%s%d^n %s %d^n/%s%d^n + %d^n]]" % ("" if c == 1 else "%d×" % c, a, M, b, "" if d == 1 else "%d×" % d, b, a)
        assert abs(v - ans) < F(1, 10 ** 20)
        return item(return_, ans)
    if k == 1:      # 2^(2n) = 4^n 꼴
        c, d = r.choice([1, 2, 3, 5]), r.choice([1, 2, 3])
        ans = F(c, 4 * d)
        v = F(c * 2 ** (2 * n) + 3 ** n, d * 4 ** (n + 1) - 1)
        assert abs(v - ans) < F(1, 10 ** 20)
        return item("[[%s2^(2n) + 3^n/%s4^(n+1) %s 1]]" % ("" if c == 1 else "%d×" % c, "" if d == 1 else "%d×" % d, M), ans)
    p, c, d = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3]), r.choice([1, 2, 3, 4, 5])     # 지수가 n+2
    ans = F(c * p * p, d)
    v = F(c * p ** (n + 2) + 1, d * p ** n - 1)
    assert abs(v - ans) < F(1, 10 ** 20)
    return item("[[%s%d^(n+2) + 1/%s%d^n %s 1]]" % ("" if c == 1 else "%d×" % c, p, "" if d == 1 else "%d×" % d, p, M), ans)


@fresh
def t11(r):
    while True:
        a, b = r.randint(-5, 9), r.choice([2, 3, 4, 5, 6, 7])
        c = r.choice([1, 1, 2])
        if c == 2 and a % 2 == 0 and b % 2 == 0:
            continue
        break
    xs = [x for x in range(-80, 81) if -1 < F(c * x - a, b) <= 1]
    # 독립 검산: −b < cx − a ≤ b 를 직접 세기
    assert len(xs) == sum(1 for x in range(-80, 81) if -b < c * x - a <= b)
    num = poly([(c, 1), (-a, 0)], "x")
    return dict(label="수열 {([[%s/%d]])^n}이 수렴하는 정수 x의 개수" % (num, b), answer=str(len(xs)), accept=[str(len(xs)) + "개"])


@fresh
def t12(r):
    while True:
        a, b, L = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, 4, 6, 8, 9, 10, 12, -2, -4, -6])
        c, d = r.choice([1, 2, 3, 4, 5, 6]), r.choice([0, 1, 2, -1, 3])
        ans = F(c * L, a)
        if ans.denominator <= 5 and not (c == a and d == b):
            break
    n = BIG
    assert near((c * n + d) * F(L, a * n + b), ans, 1e-6)
    return dict(label="%s(%s)a_{n} = %s일 때, %s%sa_{n}" % (LIM, pn([(a, 1), (b, 0)]), NF(L), LIM, ("(%s)" % pn([(c, 1), (d, 0)])) if d else cn(c, "n")),
                answer=plain(ans), accept=facc(ans))


if __name__ == "__main__":
    gens = []
    for g in (t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12):
        gens += [g] * 4
    run_calc(META, gens)
