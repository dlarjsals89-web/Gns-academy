#!/usr/bin/env python3
"""미적2-03 「지수함수와 로그함수의 미분」(c2-expdiff) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
12유형 × 4문항: e의 정의 극한(x→0) · e의 정의 극한(x→∞) · ln(1+ax)/bx · (e^(ax)−1)/bx · a^x·log_a 극한 · 섞인 극한 ·
ae^x+다항식의 미분계수 · a ln x+다항식의 미분계수 · (다항식)e^x의 미분계수 · (다항식)ln x의 미분계수 · a^x·log_a x의 미분계수 · 성질로 바꾸어 미분.
합성함수·몫의 미분법은 쓰지 않는다. 정답은 sympy 로 계산하고 수치 대입·수치 미분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_calc
from c2exp_lib import *

META = dict(unit="c2-expdiff", tag="미적2-03", title="지수함수와 로그함수의 미분", grade="기하·미적분2")


def A(e):
    return dict(answer=pl(e), accept=acc(e))


def L(kinds):
    @fresh
    def g(r):
        f, txt, ans, why = lim_basic(r, r.choice(kinds))
        return dict(label=txt, **A(ans))
    return g


def LE(kind):
    @fresh
    def g(r):
        f, txt, x0, ans, _ = lim_e(r, kind)
        return dict(label=txt, **A(ans))
    return g


def D(kind):
    @fresh
    def g(r):
        f, txt, x0, m = d_at(r, kind)
        return dict(label="f'(%s) (단, f(x) = %s)" % (show(x0), txt), **A(m))
    return g


TYPES = [LE(0), LE(1), L([0]), L([1]), L([2, 3, 7]), L([4, 5, 6]), D(0), D(1), D(2), D(3), D(4), D(5)]
GENS = [g for g in TYPES for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
