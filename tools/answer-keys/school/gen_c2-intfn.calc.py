#!/usr/bin/env python3
"""미적2-07 「여러 가지 함수의 적분」(c2-intfn) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
12유형 × 4문항: x^n(유리수·음수 지수) · 1/x · e^x · a^x · sin x, cos x · 나누어 적분 · sec^2 x, tan^2 x · 인수분해하여 약분 ·
e^(x+a), a^(x+1) · f'(x)와 한 점에서 f 구하기 · 삼각함수 사이의 관계 · 절댓값이 있는 정적분.
치환적분법·부분적분법은 쓰지 않는다. 정답은 sympy 로 계산하고 mpmath 수치 적분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc
from c2intfn_lib import *

META = dict(unit="c2-intfn", tag="미적2-07", title="여러 가지 함수의 적분", grade="기하·미적분2")


def A(e):
    return dict(answer=pl(e), accept=acc(e))


def I(fn):
    @fresh
    def g(r):
        d = fn(r)
        return dict(label=itxt(d), **A(d["v"]))
    return g


@fresh
def dF(r):
    d = antider(r)
    return dict(label="f'(x) = %s, f(%s) = %s일 때, f(%s)" % (d["txt"], show(d["c0"]), N(d["v0"]), show(d["c1"])), **A(d["ans"]))


TYPES = [I(I_pow), I(I_inv), I(I_exp), I(I_ax), I(I_trig), I(I_div), I(I_sec), I(I_fac), I(I_shift), dF, I(I_ident), I(I_abs)]
GENS = [g for g in TYPES for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
