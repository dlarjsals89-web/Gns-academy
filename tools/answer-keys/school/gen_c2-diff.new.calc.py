#!/usr/bin/env python3
"""미적2-05 「여러 가지 미분법」(c2-diff) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2-2팀, 2026-12-22).
12유형 × 4문항: 몫의 미분(일차/일차·이차) · 몫의 미분(지수·로그) · tan·sec·csc·cot·x^(−n) · 합성((ax+b)^n·이차식^n) · 합성(e^(ax+b)·ln·삼각) ·
합성(무리함수·a^x·log_a x 등) · 매개변수(다항·ln) · 매개변수(삼각·지수·분수) · 음함수 · 역함수 · 이계도함수 · 함숫값이 주어진 합성·몫.
정답은 sympy 로 계산하고 수치 미분(중심차분)·수치 역함수로 한 번 더 확인한다(c2diff_lib)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_calc
from c2diff_lib import X, T, Y, show, pl, acc, M, NF, F, pick, pick_param, pick_impl, pick_inv, fam_quot, fam_recip, fam_comp, fam_second, fresh, facc, plain

META = dict(unit="c2-diff", tag="미적2-05", title="여러 가지 미분법", grade="기하·미적분2")


def fit(txt, x0, v, d="'"):
    return dict(label="f(x) = %s일 때, f%s(%s)" % (txt, d, show(x0)), answer=pl(v), accept=acc(v))


@fresh
def t1(r):
    f, txt, x0, v = pick(r, fam_quot, kinds=[0, 0, 1, 2, 5])
    return fit(txt, x0, v)


@fresh
def t2(r):
    f, txt, x0, v = pick(r, fam_quot, kinds=[3, 4, 6])
    return fit(txt, x0, v)


@fresh
def t3(r):
    f, txt, x0, v = pick(r, fam_recip)
    return fit(txt, x0, v)


@fresh
def t4(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[0, 0, 8])
    return fit(txt, x0, v)


@fresh
def t5(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[1, 2, 3, 6])
    return fit(txt, x0, v)


@fresh
def t6(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[4, 5, 7, 9, 10, 11])
    return fit(txt, x0, v)


def pit(txt, t0, m):
    return dict(label="%s에서 t = %s일 때 [[dy/dx]]" % (txt, show(t0)), answer=pl(m), accept=acc(m))


@fresh
def t7(r):
    xs, ys, txt, t0, m = pick_param(r, kinds=[0, 0, 4])
    return pit(txt, t0, m)


@fresh
def t8(r):
    xs, ys, txt, t0, m = pick_param(r, kinds=[1, 1, 2, 3, 5])
    return pit(txt, t0, m)


@fresh
def t9(r):
    Fx, txt, (p, q), m = pick_impl(r)
    return dict(label="곡선 %s 위의 점 (%s, %s)에서의 [[dy/dx]]" % (txt, NF(p), NF(q)), answer=pl(m), accept=acc(m))


@fresh
def t10(r):
    f, txt, dom, k, c, gp = pick_inv(r)
    return dict(label="f(x) = %s%s의 역함수 g(x)의 g'(%s)" % (txt, " " + dom if dom else "", show(c)), answer=pl(gp), accept=acc(gp))


@fresh
def t11(r):
    f, txt, x0, v = pick(r, fam_second, order=2)
    return fit(txt, x0, v, "''")


@fresh
def t12(r):
    """함숫값·미분계수가 주어진 합성함수·몫의 미분 (Fraction 계산)"""
    while True:
        a = r.choice([1, 2, 3])
        fa, fpa, ga, gpa, fpg = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -3, 4]), r.choice([2, 4, -2, 5]), r.choice([1, 2, 3, -2, -1]), r.choice([2, 3, -2, 5, -4])
        k = r.randrange(3)
        if k == 0:
            ans = F(fpg * gpa)
            lab = "g(%d) = %s, g'(%d) = %s, f'(%s) = %s일 때, {f(g(x))}'의 x = %d에서의 값" % (a, NF(ga), a, NF(gpa), NF(ga), NF(fpg), a)
        elif k == 1:
            ans = F(-gpa, ga * ga)
            lab = "g(%d) = %s, g'(%d) = %s일 때, h(x) = [[1/g(x)]]의 h'(%d)" % (a, NF(ga), a, NF(gpa), a)
        else:
            n = r.choice([2, 3])
            ans = F(n * fa ** (n - 1) * fpa)
            lab = "f(%d) = %s, f'(%d) = %s일 때, h(x) = {f(x)}^%d의 h'(%d)" % (a, NF(fa), a, NF(fpa), n, a)
        if ans.denominator <= 25:
            break
    # 독립 검산: 조건을 만족시키는 일차함수 f, g 를 실제로 만들어 sympy 로 미분 (k = 0 은 f 를 이차함수로)
    if k == 0:
        g_ = ga + gpa * (X - a)
        c2 = sp.Symbol("c2")
        f_ = fpg * (X - ga) + 7 * (X - ga) ** 2
        chk = sp.diff(f_.subs(X, g_), X).subs(X, a)
    elif k == 1:
        g_ = ga + gpa * (X - a) - (X - a) ** 2
        chk = sp.diff(1 / g_, X).subs(X, a)
    else:
        f_ = fa + fpa * (X - a) + 2 * (X - a) ** 2
        chk = sp.diff(f_ ** n, X).subs(X, a)
    assert sp.Rational(ans.numerator, ans.denominator) == sp.nsimplify(chk), (lab, ans, chk)
    return dict(label=lab, answer=plain(ans), accept=facc(ans))


GENS = [g for g in (t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
