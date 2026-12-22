#!/usr/bin/env python3
"""미적2-04 「삼각함수의 미분」(c2-trigdiff) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
12유형 × 4문항: 15°·75° 계열의 값 · sin(α±β), cos(α±β) · tan(α±β) · 두 직선이 이루는 예각 · sin 2α, cos 2α, tan 2α · sin·tan 극한 ·
1−cos 극한 · 섞인 극한 · 치환하는 극한 · a sin x + b cos x의 미분계수 · x sin x 꼴의 미분계수 · e^x sin x, sin x cos x 꼴의 미분계수.
tan x 의 도함수·합성함수의 미분은 다음 단원이므로 내지 않는다. 정답은 Fraction/sympy 로 계산하고 수치로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_calc
from c2trig_lib import *

META = dict(unit="c2-trigdiff", tag="미적2-04", title="삼각함수의 미분", grade="기하·미적분2")


def A(e):
    return dict(answer=pl(e), accept=acc(e))


def AF(x):
    return dict(answer=plain(x), accept=racc(x))


@fresh
def d1(r):
    d = special(r)
    return dict(label=d["txt"], answer=d["p"], accept=d["acc"])


@fresh
def d2(r):
    d = add_rat(r)
    return dict(label="%s, %s일 때, %s" % (d["cond"], d["given"], d["key"]), **AF(d["ans"]))


@fresh
def d3(r):
    a, b, pm, ans = tan_add(r)
    return dict(label="tan α = %s, tan β = %s일 때, tan(α %s β)" % (N(a), N(b), "+" if pm > 0 else M), **AF(ans))


@fresh
def d4(r):
    m1, m2, ans = two_lines(r)
    return dict(label="두 직선 y = %s, y = %s가 이루는 예각 θ에 대하여 tan θ" % (co(m1), co(m2)), **AF(ans))


@fresh
def d5(r):
    d = dbl(r)
    return dict(label="%s, sin α = %s일 때, %s" % (d["cond"], N(d["s"]), d["key"]), **AF(d["ans"]))


def L(kinds, sub=False):
    @fresh
    def g(r):
        f, txt, ans, why = (lim_sub if sub else lim_trig)(r, r.choice(kinds))
        return dict(label=txt, **A(ans))
    return g


def D(kind):
    @fresh
    def g(r):
        f, txt, x0, m = d_at(r, kind)
        return dict(label="f'(%s) (단, f(x) = %s)" % (show(x0), txt), **A(m))
    return g


TYPES = [d1, d2, d3, d4, d5, L([0, 1, 2, 3, 4]), L([5, 6, 11]), L([7, 8, 9, 10, 12]), L(list(range(7)), sub=True), D(0), D(1), D(2)]
GENS = [g for g in TYPES for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
