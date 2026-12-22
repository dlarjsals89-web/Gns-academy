#!/usr/bin/env python3
"""미적1-08 「정적분」(c1-int, 2차 — 새 범위) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
12유형 × 4문항: 일차식 · 이차식 · 삼차식의 정적분 · 전개해서 적분 · 구간 이어 붙이기 · 같은 구간 합치기 · 위끝·아래끝 바꾸기 ·
−a~a 정적분(짝·홀 차수) · 절댓값 · 정적분으로 정의된 함수의 미분 · 정적분의 극한 · 정적분을 포함한 등식.
범위: 정적분의 뜻·성질, 미적분의 기본정리, 정적분으로 정의된 함수 (부정적분 자체·넓이 활용은 넣지 않는다).
정답은 다항식 적분(Fraction)으로 계산하고 심프슨 수치적분·수치 미분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc
from c1n_lib import *

META = dict(unit="c1-int", tag="미적1-08", title="정적분", grade="미적분1")


def chk(c, a, b, v):
    assert abs(simpson(fl(c), a, b) - float(v)) < 1e-6, (c, a, b, v)


def out(label, v):
    return dict(label=label, answer=plain(v), accept=acc(v))


@fresh
def d1(r):
    while True:
        c = P(r.randint(-6, 6), r.choice([-6, -4, -3, -2, 1, 2, 3, 4, 5, 6]))
        a, b = sorted(r.sample(range(-3, 6), 2))
        v = defint(c, a, b)
        if v != 0:
            break
    chk(c, a, b, v)
    return out("%s (%s)dx" % (I(a, b), pstr(c)) if c[0] != 0 else "%s %sdx" % (I(a, b), pstr(c)), v)


@fresh
def d2(r):
    while True:
        c = P(r.randint(-5, 5), r.choice([-6, -4, -2, 0, 2, 4, 6]), r.choice([-6, -3, 3, 6, 9, 1, 2]))
        a, b = sorted(r.sample(range(-2, 4), 2))
        v = defint(c, a, b)
        if v != 0 and (c[0] != 0 or c[1] != 0):
            break
    chk(c, a, b, v)
    return out("%s (%s)dx" % (I(a, b), pstr(c)), v)


@fresh
def d3(r):
    while True:
        c = P(r.randint(-4, 4), r.choice([-4, -2, 0, 2, 4]), r.choice([-3, 0, 3, 6]), r.choice([4, -4, 8, 1, 2]))
        a, b = sorted(r.sample(range(-2, 3), 2))
        v = defint(c, a, b)
        if v != 0 and 2 <= sum(1 for x in c if x != 0) <= 3:      # 네 항이면 칸에서 줄이 넘어간다
            break
    chk(c, a, b, v)
    return out("%s (%s)dx" % (I(a, b), pstr(c)), v)


@fresh
def d4(r):
    while True:
        p, q = r.choice([x for x in range(-3, 4) if x]), r.choice([x for x in range(-3, 4) if x])
        a, b = sorted(r.sample(range(-2, 4), 2))
        kind = r.randrange(3)
        if kind == 0:
            c = mul(P(p, 1), P(q, 1)); txt = "(%s)(%s)" % (lin("x", -p), lin("x", -q))
            if p == q:
                txt = "(%s)^2" % lin("x", -p)
        elif kind == 1:
            c = mul(P(0, 1), P(p, 1)); txt = "x(%s)" % lin("x", -p)
        else:
            c = mul(P(0, 3), P(q, 1)); txt = "3x(%s)" % lin("x", -q)
        v = defint(c, a, b)
        if v != 0:
            break
    chk(c, a, b, v)
    return out("%s %sdx" % (I(a, b), txt), v)


@fresh
def d5(r):
    """구간 이어 붙이기: ∫_a^m + ∫_m^b"""
    while True:
        g = P(r.randint(-3, 3), r.choice([-4, -2, 2, 4]), r.choice([-3, 3, 6, 0]))
        a, m, b = sorted(r.sample(range(-2, 5), 3))
        v = defint(g, a, b)
        if v != 0 and g[0] != 0:
            break
    assert defint(g, a, m) + defint(g, m, b) == v; chk(g, a, b, v)
    return out("f(x) = %s일 때\n%s f(x)dx + %s f(x)dx" % (pstr(g), I(a, m), I(m, b)), v)


@fresh
def d6(r):
    """같은 구간의 두 정적분 합치기: ∫f − ∫(f의 한 항) — 적분변수가 x, t 로 달라도 값은 같다"""
    while True:
        big = r.choice([P(0, 0, 0, r.choice([4, -4, 8, 2])), P(0, 0, r.choice([-3, -2, 2, 3, 5]))])      # 지워지는 부분(한 항) — 식이 길면 칸에서 줄이 넘어간다
        d = P(r.randint(-4, 4), r.choice([-4, -2, 2, 4, 6]))
        a, b = sorted(r.sample(range(-1, 4), 2))
        v = defint(d, a, b)
        if v != 0 and d[0] != 0:
            break
    chk(d, a, b, v)
    f1 = add(big, d)
    assert defint(f1, a, b) - defint(big, a, b) == v
    var = r.choice(["x", "t"])
    return out("f(x) = %s일 때\n%s f(x)dx − %s %sd%s" % (pstr(f1), I(a, b), I(a, b), pstr(big, var), var), v)


@fresh
def d7(r):
    """위끝·아래끝 바꾸기: ∫_a^b f − ∫_c^b f = ∫_a^c f / ∫_b^a f"""
    while True:
        g = P(r.randint(-3, 3), r.choice([-4, -2, 2, 4]), r.choice([0, 3, -3, 6]))
        a, c, b = sorted(r.sample(range(-2, 5), 3))
        kind = r.randrange(3)
        if kind == 0:
            v = defint(g, a, c)
            assert defint(g, a, b) - defint(g, c, b) == v
            lab = "f(x) = %s일 때\n%s f(x)dx − %s f(x)dx" % (pstr(g), I(a, b), I(c, b))
            lo, hi = a, c
        elif kind == 1:
            v = defint(g, a, c)
            assert defint(g, a, b) + defint(g, b, c) == v
            lab = "f(x) = %s일 때\n%s f(x)dx + %s f(x)dx" % (pstr(g), I(a, b), I(b, c))
            lo, hi = a, c
        else:
            v = defint(g, b, a)
            lab = "%s (%s)dx" % (I(b, a), pstr(g))
            lo, hi = b, a
        if v != 0 and g[0] != 0:
            break
    chk(g, lo, hi, v)
    return out(lab, v)


@fresh
def d8(r):
    while True:
        g = P(r.choice([-3, -2, -1, 0, 1, 2, 3]), r.choice([-5, -4, -3, 0, 2, 4, 5]), r.choice([-3, 0, 3, 6, 9]), r.choice([-4, -2, 0, 2, 4, 1]))
        a = r.choice([1, 2, 3])
        v = defint(g, -a, a)
        odd = sum(1 for i in (1, 3) if g[i] != 0)
        if odd >= 1 and (g[0] != 0 or g[2] != 0) and sum(1 for x in g if x != 0) <= 3:
            break
    even = [g[0], F(0), g[2]]
    assert v == 2 * defint(even, 0, a); chk(g, -a, a, v)
    return out("%s (%s)dx" % (I(-a, a), pstr(g)), v)


@fresh
def d9(r):
    kind = r.randrange(3)
    if kind == 0:
        c = r.choice([1, 2, 3, 4]); a = c - r.choice([1, 2, 3]); b = c + r.choice([1, 2, 3])
        g = P(-c, 1); txt = "|x − %d|" % c; cuts = [c]
    elif kind == 1:
        c = r.choice([1, 2, 3]); a = r.choice([0, -1]); b = c + r.choice([1, 2])
        g = P(0, -c, 1); txt = "|x^2 − %sx|" % ("" if c == 1 else c); cuts = [0, c]
    else:
        c = r.choice([1, 2, 3]); a = -c - r.choice([1, 2]); b = r.choice([0, 1, 2])
        g = P(c, 1); txt = "|x + %d|" % c; cuts = [-c]
    pts = sorted({F(a), F(b)} | {F(x) for x in cuts if a < x < b})
    v = sum(abs(defint(g, pts[i], pts[i + 1])) for i in range(len(pts) - 1))
    assert abs(sum(simpson(lambda x: abs(fl(g)(x)), pts[i], pts[i + 1], 200) for i in range(len(pts) - 1)) - float(v)) < 1e-8
    return out("%s %sdx" % (I(a, b), txt), v)


@fresh
def d10(r):
    a = r.choice([-2, -1, 0, 1, 2, 3])
    f = P(r.randint(-5, 5), r.choice([-4, -3, -2, 2, 3, 4]), r.choice([0, 1, 2, 3]))
    k = r.choice([x for x in range(-3, 4) if x != a])
    v = ev(f, k)
    G = add(itg(f), P(-ev(itg(f), a)))
    h = F(1, 10 ** 6)
    assert abs(float((ev(G, k + h) - ev(G, k - h)) / (2 * h)) - float(v)) < 1e-6 and ev(G, a) == 0
    return out("g(x) = %s (%s)dt\n일 때 g'(%s)" % (I(a, "x"), pstr(f, "t"), mnum(k)), v)


@fresh
def d11(r):
    f = P(r.randint(-5, 5), r.choice([-4, -3, -2, 2, 3, 4]), r.choice([0, 1, 2, 3]))
    a = r.choice([1, 2, 3, -1, -2])
    G = itg(f)
    if r.random() < 0.6:
        v = ev(f, a)
        x = a + F(1, 10 ** 6)
        assert abs(float((ev(G, x) - ev(G, a)) / (x - a)) - float(v)) < 1e-4
        return out("f(x) = %s일 때\n%s [[1/%s]]%s f(t)dt" % (pstr(f), LX(a), lin("x", a), I(a, "x")), v)
    cc = r.choice([1, 2, 3])
    v = cc * ev(f, a)
    h = F(1, 10 ** 6)
    assert abs(float((ev(G, a + cc * h) - ev(G, a)) / h) - float(v)) < 1e-4
    up = "%s + %sh" % (mnum(a), "" if cc == 1 else cc)
    return out("f(x) = %s일 때\nlim_{h→0} [[1/h]]%s f(x)dx" % (pstr(f), I(a, up)), v)


@fresh
def d12(r):
    if r.random() < 0.5:
        while True:
            p = r.choice([-3, -2, -1, 1, 2, 3])
            b = r.randint(-4, 4)
            G = P(-(p * p + b * p), b, 1)
            k = r.choice([-2, -1, 0, 1, 2, 3])
            f = der(G)
            v = ev(f, k)
            if v != 0 and G[0] != 0:
                break
        assert ev(G, p) == 0 and defint(f, p, k + 5) == ev(G, k + 5)
        return out("%s f(t)dt = %s\n일 때 f(%s)" % (I(p, "x"), pstr(G), mnum(k)), v)
    while True:
        m = r.choice([2, 3, 4])
        p = r.choice([2, 4, 6, 8, -2, -4, -6])
        k = F(p * m * m, 2) / (1 - m)
        f = P(k, p)
        t = r.choice([0, 1, 2, -1])
        if k.denominator == 1:
            break
    assert defint(f, 0, m) == k
    return out("f(x) = %s + %s f(t)dt\n일 때 f(%s)" % (pstr(P(0, p)), I(0, m), mnum(t)), ev(f, t))


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
