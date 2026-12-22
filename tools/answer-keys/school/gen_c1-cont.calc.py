#!/usr/bin/env python3
"""미적1-02 「함수의 연속」(c1-cont) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
12유형 × 4문항: 약분되는 분수 꼴의 연속 · 구간별 함수의 연속 상수 · (x − p)f(x) 꼴 · 불연속인 x의 합 · 좌극한/우극한 · 연속함수의 극한 ·
닫힌구간 최댓값 · 최솟값 · 실근이 있는 구간 · f(a)f(b) < 0인 정수의 개수 · 무리식 꼴의 연속 · 세제곱 꼴의 연속.
정답은 Fraction 으로 계산하고 sympy 극한/풀이로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_calc

META = dict(unit="c1-cont", tag="미적1-02", title="함수의 연속", grade="미적분1")


def out(label, ans):
    return dict(label=label, answer=plain(ans), accept=acc(ans))


@fresh
def d1(r):
    p = r.choice([x for x in range(-5, 6) if x != 0]); q = r.choice([x for x in range(-5, 6) if x != p])
    s = r.choice([1, 1, 2, -1])
    num = sc(mul(P(-p, 1), P(-q, 1)), s)
    ans = s * (p - q)
    assert sp.limit(sx(num) / (SX - p), SX, p) == ans
    return out("f(x) = [[%s/%s]]\nx = %s에서 연속일 때 f(%s)" % (pstr(num), lin("x", p), nn(p), nn(p)), ans)


@fresh
def d2(r):
    while True:
        p = r.randint(-3, 3); m = r.choice([1, 2, 3, -1, -2, -3])
        g = P(r.randint(-5, 5), r.randint(-3, 3), r.choice([1, 1, -1, 2]))
        k = ev(g, p) - m * p
        if k != 0:
            break
    assert sp.limit(sx(P(k, m)), SX, p, "-") == sx(g).subs(SX, p)
    return out("f(x) = %s + k (x < %s),\n%s (x ≥ %s)\n연속일 때 k의 값" % (pstr(P(0, m)), nn(p), pstr(g), nn(p)), k)


@fresh
def d3(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-6, 7) if x != p and x != 0])
        if p + q != 0:
            break
    g = mul(P(-p, 1), P(-q, 1))
    ans = p - q
    A = sp.Symbol("a")
    a = sp.solve((SX ** 2 + A * SX + g[0]).subs(SX, p), A)[0]
    assert a == g[1] and sp.limit(sx(g) / (SX - p), SX, p) == ans
    return out("(%s)f(x) = x^2 + ax %s %d\n연속함수 f(x)의 f(%s)" % (lin("x", p), "+" if g[0] > 0 else "−", abs(g[0]), nn(p)), ans)


@fresh
def d4(r):
    while True:
        p, q = sorted(r.sample(range(-6, 7), 2))
        if p + q != 0:
            break
    den = mul(P(-p, 1), P(-q, 1))
    top = r.choice(["1", "x", "x + 1", "2x − 1", "3"])
    assert sorted(sp.solve(sx(den), SX)) == [p, q]
    if r.random() < 0.6:
        return out("f(x) = [[%s/%s]]%s\n불연속인 x의 값의 합" % (top, pstr(den), "이" if top in ("1", "3", "x + 1", "2x − 1") else "가"), p + q)
    return out("f(x) = [[%s/%s]]%s\n불연속인 x의 값의 곱" % (top, pstr(den), "이" if top in ("1", "3", "x + 1", "2x − 1") else "가"), p * q)


@fresh
def d5(r):
    p = r.randint(-3, 3)
    g1 = P(r.randint(-5, 5), r.choice([1, 2, 3, -1, -2]))
    g2 = P(r.randint(-5, 5), r.randint(-3, 3), r.choice([1, -1, 2]))
    left = r.random() < 0.5
    ans = ev(g1, p) if left else ev(g2, p)
    assert sp.limit(sx(g1 if left else g2), SX, p, "-" if left else "+") == ans
    return out("f(x) = %s (x < %s),\n%s (x ≥ %s)\nlim(x→%s%s) f(x)의 값" % (pstr(g1), nn(p), pstr(g2), nn(p), nn(p), "−" if left else "+"), ans)


@fresh
def d6(r):
    a = r.randint(-3, 4); v = r.choice([x for x in range(-6, 8) if x != 0])
    k = r.randrange(3)
    if k == 0:
        g = P(r.randint(-4, 4), r.choice([1, 2, 3, -1, -2]))
        return out("f(x)가 연속, f(%s) = %s일 때\nlim(x→%s) (%s)f(x)" % (nn(a), nn(v), nn(a), pstr(g)), ev(g, a) * v)
    if k == 1:
        g = P(r.randint(-4, 4), r.randint(-3, 3), 1)
        return out("f(x)가 연속, f(%s) = %s일 때\nlim(x→%s) {f(x) + %s}" % (nn(a), nn(v), nn(a), pstr(g)), ev(g, a) + v)
    c = r.randint(1, 5)
    return out("f(x)가 연속, f(%s) = %s일 때\nlim(x→%s) [{f(x)}^2 − %d]" % (nn(a), nn(v), nn(a), c), v * v - c)


def quad_ext(f, lo, hi):
    v = -f[1] / (2 * f[2])
    xs = [F(lo), F(hi)] + ([v] if lo < v < hi else [])
    vals = [ev(f, x) for x in xs]
    grid = [ev(f, F(lo) + (F(hi) - F(lo)) * F(i, 240)) for i in range(241)]
    assert max(grid) == max(vals) and min(grid) == min(vals)
    return max(vals), min(vals)


def quad(r):
    p = r.randint(-3, 3); s = r.choice([1, 1, -1, 2])
    f = sc(add(mul(P(-p, 1), P(-p, 1)), P(r.randint(-5, 5))), s)
    lo = p + r.choice([-3, -2, -1, 0, 1]); hi = lo + r.randint(1, 4)
    return f, lo, hi


@fresh
def d7(r):
    f, lo, hi = quad(r)
    return out("f(x) = %s의\n[%s, %s]에서 최댓값" % (pstr(f), nn(lo), nn(hi)), quad_ext(f, lo, hi)[0])


@fresh
def d8(r):
    if r.random() < 0.6:
        f, lo, hi = quad(r)
        return out("f(x) = %s의\n[%s, %s]에서 최솟값" % (pstr(f), nn(lo), nn(hi)), quad_ext(f, lo, hi)[1])
    a = r.randint(-3, 3); c = r.choice([2, 3, 4, 6, 12])
    lo = a + r.randint(1, 3); hi = lo + r.randint(1, 3)
    big = r.random() < 0.5                       # y = c/(x − a)는 x > a에서 감소
    ans = F(c, lo - a) if big else F(c, hi - a)
    grid = [F(c) / (F(lo) + (F(hi) - lo) * F(i, 100) - a) for i in range(101)]
    assert (max(grid) if big else min(grid)) == ans
    return out("f(x) = [[%d/%s]]의\n[%s, %s]에서 %s" % (c, lin("x", a), nn(lo), nn(hi), "최댓값" if big else "최솟값"), ans)


@fresh
def d9(r):
    while True:
        b = r.randint(1, 5); c = r.randint(-40, 40)
        f = P(c, b, 0, 1)
        ns = [n for n in range(-6, 6) if ev(f, n) * ev(f, n + 1) < 0]
        if len(ns) == 1:
            break
    n = ns[0]
    assert len(sp.real_roots(sx(f))) == 1 and n < sp.nsolve(sx(f), SX, n + 0.5) < n + 1
    return out("%s = 0의 실근이\n(n, n + 1)에 있는 정수 n" % pstr(f), n)


@fresh
def d10(r):
    while True:
        a = r.randint(-3, 2); b = a + r.randint(1, 3)
        g = P(0, r.randint(-3, 3), 1)
        u, v = ev(g, a), ev(g, b)
        if abs(u - v) >= 2:
            break
    cnt = sum(1 for k in range(-200, 200) if (u + k) * (v + k) < 0)
    assert cnt == abs(u - v) - 1
    return out("f(x) = %s + k에서\nf(%s)f(%s) < 0인 정수 k의 개수" % (pstr(g), nn(a), nn(b)), cnt)


@fresh
def d11(r):
    p = r.randint(-3, 5); b = r.randint(1, 4)
    a = b * b - p                                 # √(x + a) → b (x → p)
    ans = F(1, 2 * b)
    assert sp.limit((sp.sqrt(SX + a) - b) / (SX - p), SX, p) == sp.Rational(1, 2 * b)
    inside = lin("x", -a)
    return out("f(x) = [[√{%s} − %d/%s]]\nx = %s에서 연속일 때 f(%s)" % (inside, b, lin("x", p), nn(p), nn(p)), ans)


@fresh
def d12(r):
    p = r.choice([1, 2, 3, -1, -2, -3])
    if r.random() < 0.5:
        num = P(-p ** 3, 0, 0, 1); ans = 3 * p * p
    else:
        num = mul(P(-p, 1), P(r.randint(-4, 4), r.randint(-2, 2), 1)); ans = ev(pdiv(num, P(-p, 1))[0], p)
    assert sp.limit(sx(num) / (SX - p), SX, p) == ans
    return out("f(x) = [[%s/%s]]\nx = %s에서 연속일 때 f(%s)" % (pstr(num), lin("x", p), nn(p), nn(p)), ans)


if __name__ == "__main__":
    G = [d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12]
    run_calc(META, [g for g in G for _ in range(4)])
