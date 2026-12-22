#!/usr/bin/env python3
"""미적1-07 「부정적분」(c1-indef) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
12유형 × 4문항: 일차식 · 이차식 · 삼차식의 부정적분 · 곱의 전개 후 적분 · 완전제곱식 적분 · f'(x)와 f(0)으로 f(k) · f'(x)와 f(p)로 f(q) ·
적분 후 미분 · 미분 후 적분 · ∫f(x)dx에서 f(k) · 두 부정적분의 차 · 접선의 기울기로 곡선 구하기.
정답은 Fraction 으로 계산하고 '미분하면 원래 식'·sympy 적분으로 한 번 더 확인한다. 부정적분의 계수가 정수가 되도록 식을 고른다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_calc

META = dict(unit="c1-indef", tag="미적1-07", title="부정적분", grade="미적분1")
DX = "[[d/dx]]"


def out(label, ans):
    return dict(label=label, answer=plain(ans), accept=acc(ans))


def chk(Fc, fc):
    assert der(Fc) == [F(x) for x in fc]
    assert sp.expand(sp.integrate(sx(fc), SX) + sx(Fc).subs(SX, 0) - sx(Fc)) == 0


def expr(label, Fc, fc):
    chk(Fc, fc)
    assert all(F(x).denominator == 1 for x in Fc)
    a, ac = pacc(Fc, " + C")
    return dict(label=label, answer=a, accept=ac)


@fresh
def d1(r):
    Fc = P(0, r.choice([x for x in range(-7, 8) if x != 0]), r.choice([1, 2, 3, -1, -2]))
    fc = der(Fc)
    return expr("∫ (%s) dx" % pstr(fc), Fc, fc)


@fresh
def d2(r):
    Fc = P(0, r.randint(-6, 6), r.choice([x for x in range(-4, 5) if x != 0]), r.choice([1, 2, -1]))
    fc = der(Fc)
    return expr("∫ (%s) dx" % pstr(fc), Fc, fc)


@fresh
def d3(r):
    Fc = P(0, r.randint(-5, 5), r.randint(-3, 3), r.choice([0, 1, -1, 2]), r.choice([1, 2, -1]))
    fc = der(Fc)
    return expr("∫ (%s) dx" % pstr(fc), Fc, fc)


@fresh
def d4(r):
    while True:
        a, b = r.randint(-5, 5), r.randint(-4, 4)
        if a != 0 and b != 0 and (a + 3 * b) % 2 == 0:
            break
    fc = mul(P(a, 3), P(b, 1))
    return expr("∫ (%s)(%s) dx" % (pstr(P(a, 3)), pstr(P(b, 1))), integ(fc), fc)


@fresh
def d5(r):
    a = r.choice([x for x in range(-4, 5) if x != 0])
    if r.random() < 0.6:
        fc = sc(mul(P(a, 1), P(a, 1)), 3)
        return expr("∫ 3(%s)^2 dx" % pstr(P(a, 1)), integ(fc), fc)
    k = r.choice([2, 4])
    fc = sc(mul(P(a, 3), P(a, 3)), F(k, 2)) if a % 2 == 0 else sc(mul(P(a, 3), P(a, 3)), 2)
    lead = int(fc[2] // 9)
    return expr("∫ %s(%s)^2 dx" % ("" if lead == 1 else str(lead), pstr(P(a, 3))), integ(fc), fc)


@fresh
def d6(r):
    Fc = P(r.randint(-6, 6), r.randint(-5, 5), r.choice([1, 2, 3, -1])); t = r.choice([1, 2, -1, -2, 3])
    fc = der(Fc); chk(Fc, fc)
    return out("f'(x) = %s, f(0) = %s일 때\nf(%s)의 값" % (pstr(fc), nn(Fc[0]), nn(t)), ev(Fc, t))


@fresh
def d7(r):
    while True:
        Fc = P(r.randint(-6, 6), r.randint(-4, 4), r.randint(-3, 3), r.choice([1, 2, -1]))
        p0, q0 = r.sample([-2, -1, 1, 2], 2)
        if Fc[1] != 0 or Fc[2] != 0:
            break
    fc = der(Fc); chk(Fc, fc)
    return out("f'(x) = %s,\nf(%s) = %s일 때 f(%s)의 값" % (pstr(fc), nn(p0), nn(ev(Fc, p0)), nn(q0)), ev(Fc, q0))


@fresh
def d8(r):
    g = P(r.randint(-5, 5), r.choice([x for x in range(-5, 6) if x != 0]), r.choice([1, 2, 3, -1])); t = r.choice([1, 2, -1, -2, 3])
    assert sp.diff(sp.integrate(sx(g), SX), SX).subs(SX, t) == ev(g, t)
    return out("∫ (%s) dx를\n미분한 함수 f(x)의 f(%s)의 값" % (pstr(g), nn(t)), ev(g, t))


@fresh
def d9(r):
    g = P(0, r.choice([x for x in range(-5, 6) if x != 0]), r.choice([1, 2, 3, -1])); c = r.randint(-6, 6); t = r.choice([1, 2, -1, -2, 3])
    f = add(g, P(c))
    assert der(f) == der(g) and ev(f, 0) == c
    return out("f(x) = ∫ (%s)′ dx,\nf(0) = %s일 때 f(%s)의 값" % (pstr(g), nn(c), nn(t)), ev(f, t))


@fresh
def d10(r):
    while True:
        Fc = P(0, r.randint(-5, 5), r.randint(-4, 4), r.choice([1, 2, -1])); t = r.choice([1, 2, -1, -2])
        if Fc[1] != 0 or Fc[2] != 0:
            break
    fc = der(Fc); chk(Fc, fc)
    return out("∫ f(x) dx = %s + C일 때\nf(%s)의 값" % (pstr(Fc), nn(t)), ev(fc, t))


@fresh
def d11(r):
    a = r.choice([1, 2, 3, 4, 5]); k = r.choice([1, 1, 3])
    if k == 1:
        fc = add(mul(P(a, 1), P(a, 1)), sc(mul(P(-a, 1), P(-a, 1)), -1))        # 4ax
        assert fc == P(0, 4 * a, 0)
        return expr("∫ (x + %d)^2 dx − ∫ (x − %d)^2 dx" % (a, a), P(0, 0, 2 * a), P(0, 4 * a))
    fc = sc(add(mul(P(a, 1), P(a, 1)), mul(P(-a, 1), P(-a, 1))), F(3, 2))          # 3x^2 + 3a^2
    assert fc == P(3 * a * a, 0, 3)
    return expr("[[3/2]]∫ (x + %d)^2 dx + [[3/2]]∫ (x − %d)^2 dx" % (a, a), P(0, 3 * a * a, 0, 1), P(3 * a * a, 0, 3))


@fresh
def d12(r):
    while True:
        Fc0 = P(0, r.randint(-5, 5), 0, r.choice([1, 2, -1])); p0 = r.choice([1, -1, 2]); q0 = r.randint(-6, 8)
        C = q0 - ev(Fc0, p0)
        if Fc0[1] != 0:
            break
    fc = der(Fc0); chk(Fc0, fc)
    f = add(Fc0, P(C))
    assert ev(f, p0) == q0
    return out("접선의 기울기가 %s이고\n점 (%s, %s)을 지나는 곡선\ny = f(x)의 f(0)의 값" % (pstr(fc), nn(p0), nn(q0)), ev(f, 0)) if False else \
        out("접선의 기울기가 %s,\n점 (%s, %s 지나는 곡선\ny = f(x)에서 f(0)의 값" % (pstr(fc), nn(p0), nn(q0) + ")" + jo(nn(q0), "를", "을")[len(nn(q0)):]), ev(f, 0))


if __name__ == "__main__":
    G = [d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12]
    run_calc(META, [g for g in G for _ in range(4)])
