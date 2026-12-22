#!/usr/bin/env python3
"""공수2-07 「유리함수」(h2-ratfn, 3차 — 좁아진 범위) ② 연산 — 48문항, 20회 (2층 문제 검수팀 공통2-함수팀, 2026-12-23).
12유형 × 4문항: 약분 · 유리식의 덧셈·뺄셈 · 곱셈·나눗셈 · 부분분수의 합 · 함숫값 · 점근선(k/(x − p) + q 꼴) · 점근선((ax + b)/(cx + d) 꼴) ·
k/(x − p) + q 꼴로 변형 · 지나는 점으로 k 구하기 · 제한된 범위의 최대·최소 · 역함수의 함숫값 · x절편·y절편.
무리식·무리함수는 넣지 않는다. 정답은 Fraction 으로 계산하고, 문제의 식과 정답 식에 같은 값을 넣어 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc
from h2fn_lib import *

META = dict(unit="h2-ratfn", tag="공수2-07", title="유리함수", grade="공통수학2")
NZ = lambda lo, hi: [x for x in range(lo, hi + 1) if x != 0]
TEST = (F(7), F(-11, 3), F(13, 5), F(-9, 2), F(17, 7))


def lin_(a):
    """x + a 의 계수 목록"""
    return [F(a), F(1)]


def expr_out(label, top, bot_factors):
    """정답이 유리식(분자 top, 분모 = 일차식들의 곱)"""
    if not bot_factors:
        s = pstr(top)
        return dict(label=label, answer=s, accept=variants(s))
    den = pstr(bot_factors[0]) if len(bot_factors) == 1 else "".join("(%s)" % pstr(b) if b != [0, 1] else "x" for b in bot_factors)
    s = "[[%s/%s]]" % (pstr(top), den)
    full = bot_factors[0]
    for b in bot_factors[1:]:
        full = pmul(full, b)
    alt = "[[%s/%s]]" % (pstr(top), pstr(full))
    return dict(label=label, answer=variants(s)[2], accept=variants(s, alt))


def std_fn(r, big=6):
    while True:
        K = r.choice(NZ(-big, big)); p = r.choice(NZ(-5, 5)); q = r.choice(NZ(-4, 4))
        a, c, b = q, -p, K - p * q
        if b != 0:
            break
    for x in TEST:
        assert F(K) / (x - p) + q == F(a * x + b) / (x + c)
    return K, p, q, a, b, c


@fresh
def d1(r):
    """약분"""
    if r.random() < 0.5:
        a, b = r.sample(NZ(-6, 6), 2)
        top = pmul(lin_(a), lin_(b))
        for x in TEST:
            assert pev(top, x) / (x + a) == x + b
        return expr_out("[[%s/%s]]\n을 약분" % (pstr(top), pstr(lin_(a))), lin_(b), [])
    a, b, c = r.sample(NZ(-5, 5), 3)
    top, bot = pmul(lin_(a), lin_(b)), pmul(lin_(a), lin_(c))
    for x in TEST:
        assert pev(top, x) / pev(bot, x) == (x + b) / (x + c)
    return expr_out("[[%s/%s]]\n을 약분" % (pstr(top), pstr(bot)), lin_(b), [lin_(c)])


@fresh
def d2(r):
    """덧셈·뺄셈"""
    while True:
        a, b = r.sample(range(-5, 6), 2)
        A = r.choice([1, 1, 2, 3]); B = r.choice([1, 1, 2, 3]); sg = r.choice([1, -1])
        top = [A * b + sg * B * a, A + sg * B]
        if top == [0, 0]:
            continue
        # 분자가 분모의 인수와 약분되면 다시 뽑는다
        if top[1] != 0 and (-top[0] == top[1] * a or -top[0] == top[1] * b):
            continue
        break
    for x in TEST:
        assert F(A) / (x + a) + sg * F(B) / (x + b) == pev(top, x) / ((x + a) * (x + b))
    t = lambda k, a_: "[[%d/%s]]" % (k, pstr(lin_(a_)))
    return expr_out("%s %s %s" % (t(A, a), "+" if sg > 0 else M, t(B, b)), top, [lin_(a), lin_(b)])


@fresh
def d3(r):
    """곱셈·나눗셈"""
    k = r.randrange(3)
    if k == 0:
        a, b, c = r.sample(NZ(-6, 6), 3)
        for x in TEST:
            assert (x + a) / (x + b) * ((x + b) / (x + c)) == (x + a) / (x + c)
        return expr_out("[[%s/%s]] × [[%s/%s]]" % (pstr(lin_(a)), pstr(lin_(b)), pstr(lin_(b)), pstr(lin_(c))), lin_(a), [lin_(c)])
    if k == 1:
        a, b, c = r.sample(NZ(-6, 6), 3)
        for x in TEST:
            assert (x + a) / (x + b) / ((x + a) / (x + c)) == (x + c) / (x + b)
        return expr_out("[[%s/%s]] ÷ [[%s/%s]]" % (pstr(lin_(a)), pstr(lin_(b)), pstr(lin_(a)), pstr(lin_(c))), lin_(c), [lin_(b)])
    a = r.choice([1, 2, 3, 4, 5]); b = r.choice([x for x in NZ(-6, 6) if abs(x) != a])
    sq_ = [F(-a * a), F(0), F(1)]
    for x in TEST:
        assert pev(sq_, x) / (x + b) * ((x + b) / (x - a)) == x + a
    return expr_out("[[%s/%s]] × [[%s/%s]]" % (pstr(sq_), pstr(lin_(b)), pstr(lin_(b)), pstr(lin_(-a))), lin_(a), [])


@fresh
def d4(r):
    """부분분수로 나누어 더하기"""
    d = r.choice([1, 2, 3]); s0 = r.choice([0, 0, 1, 2, 3]); m = r.choice([2, 2, 3]) if s0 == 0 else 2
    fac = lambda i: "x" if s0 + i * d == 0 else "(x + %d)" % (s0 + i * d)
    terms = ["[[1/%s%s]]" % (fac(i), fac(i + 1)) for i in range(m)]
    for x in TEST:
        assert sum(1 / ((x + s0 + i * d) * (x + s0 + (i + 1) * d)) for i in range(m)) == F(m) / ((x + s0) * (x + s0 + m * d))
    return expr_out(" + ".join(terms), [F(m)], [lin_(s0), lin_(s0 + m * d)])


@fresh
def d5(r):
    """함숫값"""
    while True:
        K, p, q, a, b, c = std_fn(r, 8)
        dv = r.choice([d for d in range(-8, 9) if d != 0 and K % d == 0])
        u = p + dv
        if abs(u) <= 9:
            break
    v = F(a * u + b, u + c)
    assert v == q + F(K, dv)
    return out("f(x) = %s 일 때\nf(%s)의 값" % (rat(a, b, c), num(u)), v)


@fresh
def d6(r):
    K, p, q, a, b, c = std_fn(r, 9)
    f = lambda x: F(K) / (x - p) + q
    assert abs(f(p + F(1, 10 ** 6))) > 10 ** 5 and abs(f(F(10 ** 7)) - q) < F(1, 10 ** 5)
    s = "x = %s, y = %s" % (num(p), num(q))
    return dict(label="y = %s%s 의\n점근선의 방정식" % (kfr(K, xp(p)), plus(q)), answer=s, accept=variants(s) + ["y = %s, x = %s" % (num(q), num(p))])


@fresh
def d7(r):
    """(ax + b)/(cx + d) 의 점근선 — 분모의 x 계수가 1 또는 2"""
    while True:
        c = r.choice([1, 1, 2]); a = r.choice(NZ(-6, 6)); d = r.choice(NZ(-6, 6)); b = r.choice(NZ(-9, 9))
        if a * d != b * c:
            break
    xa, ya = F(-d, c), F(a, c)
    f = lambda x: F(a * x + b) / (c * x + d)
    assert abs(f(xa + F(1, 10 ** 7))) > 10 ** 4 and abs(f(F(10 ** 8)) - ya) < F(1, 10 ** 5)
    s = "x = %s, y = %s" % (num(xa), num(ya))
    s2 = "x = %s, y = %s" % (nfs(xa), nfs(ya))
    return dict(label="y = [[%s/%s]] 의\n점근선의 방정식" % (pf([(a, "x"), (b, "")]), pf([(c, "x"), (d, "")])), answer=s, accept=list(dict.fromkeys(variants(s) + [s2])))


@fresh
def d8(r):
    K, p, q, a, b, c = std_fn(r, 9)
    return out("%s = [[k/%s]]%s\n일 때 상수 k의 값" % (rat(a, b, c), xp(p), plus(q)), K)


@fresh
def d9(r):
    while True:
        p = r.choice(NZ(-5, 5)); q = r.choice(NZ(-5, 5)); u = r.choice([x for x in range(-6, 7) if x != p]); v = r.choice([x for x in range(-7, 8) if x != q])
        K = (v - q) * (u - p)
        if abs(K) <= 24:
            break
    assert F(K, u - p) + q == v
    assert [k for k in range(-60, 61) if k != 0 and F(k, u - p) + q == v] == [K]
    return out("y = [[k/%s]]%s 의 그래프가\n점 (%s, %s)를 지날 때 k" % (xp(p), plus(q), num(u), num(v)), K)


@fresh
def d10(r):
    """제한된 범위의 최대·최소 — 범위는 점근선의 한쪽"""
    while True:
        K, p, q, a, b, c = std_fn(r, 12)
        divs = [d for d in range(1, 13) if K % d == 0]
        if len(divs) < 2:
            continue
        d1_, d2_ = sorted(r.sample(divs, 2))
        side = r.choice([1, -1])
        x1, x2 = (p + d1_, p + d2_) if side > 0 else (p - d2_, p - d1_)
        if max(abs(x1), abs(x2)) <= 12:
            break
    f = lambda x: F(a * x + b) / (x + c)
    vals = [f(F(x1) + F(i, 60) * (x2 - x1)) for i in range(61)]
    mx = r.random() < 0.5
    v = max(vals) if mx else min(vals)
    assert v in (f(x1), f(x2)) and v.denominator == 1
    return out("%s ≤ x ≤ %s 에서\ny = %s 의 %s" % (num(x1), num(x2), rat(a, b, c), "최댓값" if mx else "최솟값"), v)


@fresh
def d11(r):
    """역함수의 함숫값: f(x0) = v 인 x0"""
    while True:
        K, p, q, a, b, c = std_fn(r, 8)
        dv = r.choice([d for d in range(-8, 9) if d != 0 and K % d == 0])
        x0 = p + dv
        if abs(x0) <= 9:
            break
    v = q + K // dv
    f = lambda x: F(a * x + b) / (x + c)
    assert f(x0) == v and [x for x in range(-60, 61) if x != -c and f(x) == v] == [x0]
    return out("f(x) = %s 일 때\nf^(−1)(%s)의 값" % (rat(a, b, c), num(v)), x0)


@fresh
def d12(r):
    K, p, q, a, b, c = std_fn(r, 9)
    if r.random() < 0.5:
        v = F(b, c)
        assert F(a * 0 + b) / (0 + c) == v
        return out("y = %s 의 그래프의\ny절편" % rat(a, b, c), v)
    v = F(-b, a)
    assert a * v + b == 0 and v + c != 0
    return out("y = %s 의 그래프의\nx절편" % rat(a, b, c), v)


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, [J(g) for g in GENS])
