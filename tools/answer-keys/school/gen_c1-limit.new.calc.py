#!/usr/bin/env python3
"""미적1-01 「함수의 극한」(c1-limit, 2차 — 새 범위) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
12유형 × 4문항: 다항식 대입 · 분수식 대입 · 0/0(인수분해) · 0/0(세제곱·약분) · ∞/∞ · 통분 · 무리식 0/0(분자 유리화) · 무리식 0/0(분모 유리화) ·
∞ − ∞ · 근호가 있는 ∞/∞ · 좌·우극한(절댓값) · 미정계수.
범위: 함수의 극한만 (연속·사잇값 정리는 넣지 않는다). 정답은 식으로 계산(Fraction)하고 sympy 의 limit 으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_calc
from c1n_lib import *

META = dict(unit="c1-limit", tag="미적1-01", title="함수의 극한", grade="미적분1")
X = sp.Symbol("x", real=True)


def sx(c):
    """Fraction 계수 다항식 → sympy 식"""
    return sum(sp.Rational(F(k).numerator, F(k).denominator) * X ** i for i, k in enumerate(c))


def chk(expr, a, v, side="+-"):
    """sympy 로 극한을 다시 계산해 v 와 같은지 확인"""
    a_ = sp.oo if a == "∞" else -sp.oo if a == "−∞" else sp.Integer(a)
    v_ = sp.Rational(F(v).numerator, F(v).denominator)
    if a_ in (sp.oo, -sp.oo):
        assert sp.limit(expr, X, a_) == v_, (expr, a, v)
    else:
        for d in side:
            assert sp.limit(expr, X, a_, d) == v_, (expr, a, v, d)


def out(label, v):
    return dict(label=label, answer=plain(v), accept=acc(v))


def xm(a):
    return lin("x", a)


@fresh
def d1(r):
    while True:
        c = P(r.randint(-6, 6), r.randint(-5, 5), r.choice([-2, -1, 1, 2, 3]))
        a = r.choice([-3, -2, -1, 1, 2, 3])
        v = ev(c, a)
        if c[1] != 0 or c[0] != 0:
            break
    chk(sx(c), a, v)
    return out("%s (%s)" % (LX(a), pstr(c)), v)


@fresh
def d2(r):
    while True:
        top = P(r.randint(-6, 6), r.randint(-4, 4), r.choice([0, 1, 1, 2]))
        bot = P(r.choice([x for x in range(-5, 6) if x]), r.choice([1, 1, 2, 3]))
        a = r.choice([-2, -1, 0, 1, 2, 3])
        if ev(bot, a) == 0 or ev(top, a) == 0 or sum(1 for x in top if x != 0) < 2:
            continue
        v = ev(top, a) / ev(bot, a)
        break
    chk(sx(top) / sx(bot), a, v)
    return out("%s [[%s/%s]]" % (LX(a), pstr(top), pstr(bot)), v)


@fresh
def d3(r):
    a, b = r.sample([x for x in range(-6, 7) if x], 2)
    k = r.choice([1, 1, 1, 2, 3])
    top = sc(mul(P(-a, 1), P(-b, 1)), k)
    v = k * (a - b)
    chk(sx(top) / (X - a), a, v)
    return out("%s [[%s/%s]]" % (LX(a), pstr(top), xm(a)), v)


@fresh
def d4(r):
    if r.random() < 0.4:
        a = r.choice([-3, -2, -1, 1, 2, 3])
        top = P(-a ** 3, 0, 0, 1)
        v = F(3 * a * a)
        chk(sx(top) / (X - a), a, v)
        return out("%s [[%s/%s]]" % (LX(a), pstr(top), xm(a)), v)
    while True:
        a, b, c = r.sample([x for x in range(-5, 6)], 3)
        top, bot = mul(P(-a, 1), P(-b, 1)), mul(P(-a, 1), P(-c, 1))
        if a != 0:
            break
    v = F(a - b, a - c)
    chk(sx(top) / sx(bot), a, v)
    return out("%s [[%s/%s]]" % (LX(a), pstr(top), pstr(bot)), v)


@fresh
def d5(r):
    while True:
        dt, db = r.choice([(2, 2), (2, 2), (1, 1), (3, 3), (1, 2), (2, 3)])
        top = [F(r.randint(-5, 5)) for _ in range(dt)] + [F(r.choice([1, 2, 3, 4, 5, 6, -2, -3]))]
        bot = [F(r.randint(-5, 5)) for _ in range(db)] + [F(r.choice([1, 2, 3, 4, 5]))]
        if db == 3:
            bot[1] = F(0)
        if dt == 3:
            top[1] = F(0)
        if sum(1 for x in top if x != 0) >= 2 and sum(1 for x in bot if x != 0) == 2 and sum(1 for x in top if x != 0) <= 3:
            break
    v = top[-1] / bot[-1] if dt == db else F(0)
    at = r.choice(["∞", "∞", "∞", "−∞"])
    chk(sx(top) / sx(bot), at, v)
    return out("%s [[%s/%s]]" % (LX(at), pstr(top), pstr(bot)), v)


@fresh
def d6(r):
    a = r.choice([-5, -4, -3, -2, 2, 3, 4, 5, 1, -1])
    v = F(-1, a * a)
    expr = (1 / (X + a) - sp.Rational(1, a)) / X
    chk(expr, 0, v)
    return out("%s [[1/x]]([[1/%s]] %s [[1/%d]])" % (LX(0), xm(-a), "−" if a > 0 else "+", abs(a)), v)


@fresh
def d7(r):
    c = r.choice([1, 2, 3, 4, 5, 6])
    a = r.choice([x for x in range(-5, 10) if c * c - x > 0])
    b = c * c - a
    v = F(1, 2 * c)
    chk((sp.sqrt(X + b) - c) / (X - a), a, v)
    return out("%s [[√{%s} − %d/%s]]" % (LX(a), pstr(P(b, 1)), c, "x" if a == 0 else xm(a)), v)


@fresh
def d8(r):
    c = r.choice([1, 2, 3, 4, 5])
    a = r.choice([x for x in range(-5, 9) if c * c - x > 0 and x != 0])
    b = c * c - a
    if r.random() < 0.6:
        v = F(2 * c)
        chk((X - a) / (sp.sqrt(X + b) - c), a, v)
        return out("%s [[%s/√{%s} − %d]]" % (LX(a), xm(a), pstr(P(b, 1)), c), v)
    v = F(4 * a * c)
    chk((X * X - a * a) / (sp.sqrt(X + b) - c), a, v)
    return out("%s [[%s/√{%s} − %d]]" % (LX(a), pstr(P(-a * a, 0, 1)), pstr(P(b, 1)), c), v)


@fresh
def d9(r):
    a = r.choice([x for x in range(-9, 10) if x])
    if r.random() < 0.6:
        b = r.choice([0, 0, 1, 2, 3, -1, -2])
        v = F(a, 2)
        chk(sp.sqrt(X * X + a * X + b) - X, "∞", v)
        return out("%s (√{%s} − x)" % (LX("∞"), pstr(P(b, a, 1))), v)
    c = r.choice([x for x in range(-9, 10) if x and x != a])
    v = F(a - c, 2)
    chk(sp.sqrt(X * X + a * X) - sp.sqrt(X * X + c * X), "∞", v)
    return out("%s (√{%s} − √{%s})" % (LX("∞"), pstr(P(0, a, 1)), pstr(P(0, c, 1))), v)


@fresh
def d10(r):
    a = r.choice([1, 2, 3, 4, 5, 6, -2, -3, -4])
    b = r.choice([x for x in range(-5, 6) if x])
    c = r.choice([1, 2, 3, 4, 5, 7])
    d = r.choice([0, 0, 1, 2, 3])
    k = r.choice([1, 1, 4, 9])                   # √(k x^2 + c) → √k · x
    rt = {1: 1, 4: 2, 9: 3}[k]
    v = F(a, rt + d)
    den = sp.sqrt(k * X * X + c) + d * X
    chk((a * X + b) / den, "∞", v)
    den_s = "√{%s}" % pstr(P(c, 0, k)) + ("" if d == 0 else " + %sx" % ("" if d == 1 else d))
    return out("%s [[%s/%s]]" % (LX("∞"), pstr(P(b, a)), den_s), v)


@fresh
def d11(r):
    a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
    side = r.choice(["+", "−"])
    sg = 1 if side == "+" else -1
    if r.random() < 0.5:
        b = r.choice([x for x in range(-5, 7) if x != -a and x != a and x])      # (x − a)(x + b)/|x − a| → ±(a + b)
        top = mul(P(-a, 1), P(b, 1))
        v = F(sg * (a + b))
    else:
        top = P(-a * a, 0, 1)
        v = F(sg * 2 * a)
    expr = sx(top) / sp.Abs(X - a)
    chk(expr, a, v, side="+" if side == "+" else "-")
    return out("%s [[%s/|%s|]]" % (LX("%s%s" % (mnum(a), side)), pstr(top), xm(a)), v)


@fresh
def d12(r):
    """lim (x^2 + ax + b)/(x − c) = L 일 때 a (또는 b)"""
    c = r.choice([-3, -2, -1, 1, 2, 3, 4])
    Lv = r.choice([x for x in range(-6, 9) if x])
    rr = c - Lv                                  # x^2 + ax + b = (x − c)(x − rr)
    a, b = -(c + rr), c * rr
    assert c * c + a * c + b == 0
    chk((X * X + a * X + b) / (X - c), c, Lv)
    sols = [(aa, bb) for aa in range(-40, 41) for bb in range(-80, 81) if c * c + aa * c + bb == 0 and 2 * c + aa == Lv]
    assert sols == [(a, b)]
    which = r.choice(["a", "b"])
    return out("%s [[x^2 + ax + b/%s]] = %s\n일 때 상수 %s의 값" % (LX(c), xm(c), mnum(Lv), which), a if which == "a" else b)


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
