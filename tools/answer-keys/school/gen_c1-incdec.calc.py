#!/usr/bin/env python3
"""미적1-05 「함수의 증가·감소와 극대·극소」(c1-incdec) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
12유형 × 4문항: 증가 구간 · 감소 구간 · 극대가 되는 x · 극소가 되는 x · 극댓값 · 극솟값 · 극댓값과 극솟값의 차 · 사차함수의 극값 ·
실수 전체에서 증가(감소)하는 정수 a의 개수 · 극값을 갖는 x가 주어질 때 상수 · f'(x)의 식에서 극대·극소가 되는 x · 극값이 주어질 때 상수.
정답은 Fraction 으로 계산하고 extrema() 의 양옆 값 비교·sympy·전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_calc

META = dict(unit="c1-incdec", tag="미적1-05", title="함수의 증가·감소와 극대·극소", grade="미적분1")


def out(label, ans):
    return dict(label=label, answer=plain(ans), accept=acc(ans))


def small_cub(r, want=None):
    while True:
        f, p, q, s = cub_pq(r)
        if all(abs(v) <= 40 for x, k, v in extrema(f)) and (want is None or s == want):
            return f, p, q, s


@fresh
def d1(r):
    f, p, q, s = small_cub(r, -1)
    assert sign_on(der(f), p, q) == {1} and sign_on(der(f), p - 3, p) == {-1} and sign_on(der(f), q, q + 3) == {-1}
    a, ac = rng(p, q)
    return dict(label="f(x) = %s\n증가하는 x의 값의 범위" % jo(pstr(f), "가", "이"), answer=a, accept=ac)


@fresh
def d2(r):
    f, p, q, s = small_cub(r, 1)
    assert sign_on(der(f), p, q) == {-1} and sign_on(der(f), p - 3, p) == {1} and sign_on(der(f), q, q + 3) == {1}
    a, ac = rng(p, q)
    return dict(label="f(x) = %s\n감소하는 x의 값의 범위" % jo(pstr(f), "가", "이"), answer=a, accept=ac)


def ext(r, kind, val):
    f, p, q, s = small_cub(r)
    e = [e for e in extrema(f) if e[1] == kind][0]
    return f, (e[2] if val else e[0])


@fresh
def d3(r):
    f, x = ext(r, "극대", False)
    return out("f(x) = %s\n극대가 되는 x의 값" % jo(pstr(f), "가", "이"), x)


@fresh
def d4(r):
    f, x = ext(r, "극소", False)
    return out("f(x) = %s\n극소가 되는 x의 값" % jo(pstr(f), "가", "이"), x)


@fresh
def d5(r):
    f, v = ext(r, "극대", True)
    return out("f(x) = %s의\n극댓값" % pstr(f), v)


@fresh
def d6(r):
    f, v = ext(r, "극소", True)
    return out("f(x) = %s의\n극솟값" % pstr(f), v)


@fresh
def d7(r):
    f, p, q, s = small_cub(r)
    ex = extrema(f)
    M = [e[2] for e in ex if e[1] == "극대"][0]; m = [e[2] for e in ex if e[1] == "극소"][0]
    assert M > m and M - m == abs(f[3]) * F((q - p) ** 3, 2)
    return out("f(x) = %s의\n극댓값과 극솟값의 차" % pstr(f), M - m)


@fresh
def d8(r):
    k = r.choice([1, 2]); c = r.randint(-5, 6); s = r.choice([1, 1, -1])
    f = sc(P(0, 0, -2 * k * k, 0, 1), s); f = add(f, P(c))
    ex = extrema(f)
    assert len(ex) == 3
    kind = r.choice(["극대", "극소"])
    v = {e[2] for e in ex if e[1] == kind}
    assert len(v) == 1
    return out("f(x) = %s의\n%s" % (pstr(f), "극댓값" if kind == "극대" else "극솟값"), v.pop())


def mono(a, b, s):
    """s·x^3 + ax^2 + s·bx 가 실수 전체에서 단조(s > 0 증가, s < 0 감소)인가"""
    return all(s * (3 * s * F(x, 20) ** 2 + 2 * a * F(x, 20) + s * b) >= 0 for x in range(-400, 401))


@fresh
def d9(r):
    b = r.randint(1, 16); s = r.choice([1, -1])
    cnt = sum(1 for a in range(-20, 21) if mono(a, b, s))
    assert cnt == 2 * isqrt(3 * b) + 1
    f = "x^3 + ax^2 + %s" % pstr(P(0, b)) if s > 0 else "−x^3 + ax^2 − %s" % pstr(P(0, b))
    return out("f(x) = %s\n실수 전체에서 %s하는 정수 a의 개수" % (jo(f, "가", "이"), "증가" if s > 0 else "감소"), cnt)


@fresh
def d10(r):
    while True:
        t = r.choice([-3, -2, -1, 1, 2, 3]); c = r.randint(-12, 12)
        A = F(-(3 * t * t + c), 2 * t)
        if A.denominator == 1 and A != 0 and c != 0 and F(c, 3 * t) != t:
            break
    f = P(0, c, A, 1)
    assert t in [e[0] for e in extrema(f)]
    return out("f(x) = x^3 + ax^2 %s %s\nx = %s에서 극값을 가질 때 a의 값" % ("+" if c > 0 else "−", jo(pstr(P(0, abs(c))), "가", "이"), nn(t)), A)


@fresh
def d11(r):
    a, b, c = r.sample(range(-4, 5), 3)
    s = r.choice([1, -1])
    if r.random() < 0.5:
        d = sc(mul(P(-a, 1), mul(P(-b, 1), P(-b, 1))), s); txt = facs(s, [a, b, b])
    else:
        d = sc(mul(P(-a, 1), mul(P(-b, 1), P(-c, 1))), s); txt = facs(s, [a, b, c])
    ex = extrema(integ(d))
    kinds = sorted({e[1] for e in ex})
    kind = r.choice(kinds)
    xs = [e[0] for e in ex if e[1] == kind]
    if len(xs) == 1:
        return out("f'(x) = %s일 때\nf(x)가 %s인 x의 값" % (txt, kind), xs[0])
    return out("f'(x) = %s일 때\nf(x)가 %s인 x의 값의 합" % (txt, kind), sum(xs))


@fresh
def d12(r):
    a = r.choice([1, 2]); k = r.randint(-9, 9); mx = r.random() < 0.5
    f = P(k, -3 * a * a, 0, 1)
    ex = extrema(f)
    v = [e[2] for e in ex if e[1] == ("극대" if mx else "극소")][0]
    assert v == k + (2 if mx else -2) * a ** 3
    return out("f(x) = %s + k의\n%s이 %s일 때 k의 값" % (pstr(P(0, -3 * a * a, 0, 1)), "극댓값" if mx else "극솟값", nn(v)), k)


if __name__ == "__main__":
    G = [d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12]
    run_calc(META, [g for g in G for _ in range(4)])
