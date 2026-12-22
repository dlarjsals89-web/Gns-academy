#!/usr/bin/env python3
"""미적1-04 「접선의 방정식과 평균값 정리」(c1-tan) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
12유형 × 4문항: 접선의 기울기 · 접선의 방정식 · 접선의 y절편 · 기울기가 주어진 접선의 접점/y절편 · 접선에 수직인 직선의 기울기 ·
기울기가 주어진 접선의 방정식 · 원점에서 그은 접선의 기울기 · 접할 조건 · 롤의 정리의 c · 평균값 정리의 c(이차) · 평균값 정리의 c(삼차) · 접선의 x절편.
정답은 Fraction 으로 계산하고 tang() 의 중근 검산·sympy 로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_calc

META = dict(unit="c1-tan", tag="미적1-04", title="접선의 방정식과 평균값 정리", grade="미적분1")
MVT = mvt_list()


def out(label, ans):
    return dict(label=label, answer=plain(ans), accept=acc(ans))


def cubic(r, lead=(1, 1, -1, 2)):
    while True:
        f = P(r.randint(-4, 4), r.randint(-4, 4), r.choice([-3, -2, -1, 0, 1, 2, 3]), r.choice(lead))
        if 2 <= sum(1 for c in f if c != 0) <= 3:
            return f


def quadr(r):
    return P(r.randint(-4, 4), r.randint(-5, 5), r.choice([1, 1, -1, 2]))


def curve(r):
    return cubic(r) if r.random() < 0.6 else quadr(r)


@fresh
def d1(r):
    f = curve(r); t = r.choice([-2, -1, 0, 1, 2])
    m, n = tang(f, t)
    return out("y = %s 위의\nx = %s인 점에서의 접선의 기울기" % (pstr(f), nn(t)), m)


@fresh
def d2(r):
    f = curve(r); t = r.choice([-2, -1, 0, 1, 2])
    m, n = tang(f, t)
    a, ac = line_acc(m, n)
    return dict(label="y = %s 위의\nx = %s인 점에서의 접선의 방정식" % (pstr(f), nn(t)), answer=a, accept=ac)


@fresh
def d3(r):
    f = curve(r); t = r.choice([-2, -1, 1, 2])
    m, n = tang(f, t)
    return out("y = %s 위의\nx = %s인 점에서의 접선의 y절편" % (pstr(f), nn(t)), n)


@fresh
def d4(r):
    f = quadr(r); t = r.randint(-3, 3)
    m, n = tang(f, t)
    assert sp.solve(sp.diff(sx(f), SX) - int(m), SX) == [t]
    if r.random() < 0.5:
        return out("y = %s에 접하고\n기울기가 %s인 직선의 접점의 x좌표" % (pstr(f), nn(m)), t)
    return out("y = %s에 접하고\n기울기가 %s인 직선의 y절편" % (pstr(f), nn(m)), n)


@fresh
def d5(r):
    while True:
        f = curve(r); t = r.choice([-2, -1, 0, 1, 2])
        m, n = tang(f, t)
        if m != 0:
            break
    return out("y = %s 위의\nx = %s인 점에서의 접선에\n수직인 직선의 기울기" % (pstr(f), nn(t)), -1 / m)


@fresh
def d6(r):
    f = quadr(r); t = r.randint(-3, 3)
    m, n = tang(f, t)
    a, ac = line_acc(m, n)
    return dict(label="y = %s에 접하고\n기울기가 %s인 직선의 방정식" % (pstr(f), nn(m)), answer=a, accept=ac)


@fresh
def d7(r):
    if r.random() < 0.5:
        k = r.choice([1, 2, 3, 4, 5]); s = r.choice([1, 1, 2])
        f = P(s * k * k, 0, s)                       # y = s(x^2 + k^2): 원점에서 그은 접선의 접점 x = ±k
        m, n = tang(f, k)
        assert n == 0 and [t for t in range(-9, 10) if tang(f, t)[1] == 0] == [-k, k]
        return out("원점에서 y = %s에 그은\n접선의 기울기 중 양수인 것" % pstr(f), m)
    t = r.choice([1, 2, -1, -2, 3])
    f = P(2 * t ** 3, 0, 0, 1)                       # y = x^3 + 2t^3: 원점에서 그은 접선의 접점 x = t
    m, n = tang(f, t)
    assert n == 0 and [u for u in range(-9, 10) if tang(f, u)[1] == 0] == [t]
    return out("원점에서 y = %s에 그은\n접선의 기울기" % pstr(f), m)


@fresh
def d8(r):
    while True:
        f = P(r.randint(-3, 3), r.randint(-4, 4), r.choice([1, 1, -1, 2])); t = r.randint(-3, 3)
        m, n = tang(f, t)
        if m != 0:
            break
    K = sp.Symbol("k")
    assert sp.solve(sp.discriminant(sx(f) - int(m) * SX - K, SX), K) == [sp.Rational(n.numerator, n.denominator)]
    return out("y = %s + k가\ny = %s에 접할 때 k의 값" % (pstr(P(0, m)), pstr(f)), n)


@fresh
def d9(r):
    if r.random() < 0.55:
        p = r.randint(-3, 3); d = r.randint(1, 3); s = r.choice([1, -1, 2])
        f = sc(add(mul(P(-p, 1), P(-p, 1)), P(r.randint(-4, 4))), s)
        a, b, c = p - d, p + d, F(p)
    else:
        k = r.choice([1, 2, -1, -2]); c0 = r.randint(-3, 3)
        f = P(c0, 0, -3 * k, 1)
        a, b = sorted([0, 3 * k]); c = F(2 * k)
    assert ev(f, a) == ev(f, b) and [x for x in rat_roots(der(f)) if a < x < b] == [c]
    return out("f(x) = %s의\n[%s, %s]에서 롤의 정리의 c" % (pstr(f), nn(a), nn(b)), c)


@fresh
def d10(r):
    f = quadr(r); a = r.randint(-3, 3); b = a + r.choice([1, 2, 3, 4])
    S = (ev(f, b) - ev(f, a)) / (b - a)
    c = F(a + b, 2)
    assert ev(der(f), c) == S
    return out("f(x) = %s의\n[%s, %s]에서 평균값 정리의 c" % (pstr(f), nn(a), nn(b)), c)


@fresh
def d11(r):
    f, a, b, cs = r.choice(MVT)
    S = (ev(f, b) - ev(f, a)) / (b - a)
    assert len(cs) == 1 and ev(der(f), cs[0]) == S
    return out("f(x) = %s의\n[%s, %s]에서 평균값 정리의 c" % (pstr(f), nn(a), nn(b)), cs[0])


@fresh
def d12(r):
    while True:
        f = quadr(r) if r.random() < 0.6 else P(r.randint(-3, 3), 0, 0, 1); t = r.choice([-2, -1, 1, 2, 3])
        m, n = tang(f, t)
        if m != 0 and n != 0:
            break
    xi = -n / m
    assert m * xi + n == 0
    return out("y = %s 위의\nx = %s인 점에서의 접선의 x절편" % (pstr(f), nn(t)), xi)


if __name__ == "__main__":
    G = [d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12]
    run_calc(META, [g for g in G for _ in range(4)])
