#!/usr/bin/env python3
"""미적2-08 「치환적분과 부분적분」(c2-int) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2-2팀, 2026-12-22).
12유형 × 4문항: 일차식 치환((ax+b)^n) · 일차식 치환(지수·삼각·분수) · 다항식 치환 · 지수 치환 · 삼각 치환 · 로그 치환 · f'(x)/f(x) 꼴 · 무리함수 치환 ·
부분적분(지수) · 부분적분(로그) · 부분적분(삼각) · 부분적분 두 번.
정답은 sympy 적분으로 계산하고 mpmath 수치적분으로 한 번 더 확인한다(c2int_lib.pick_int)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc
from c2int_lib import pl, acc, pick_int, itxt, fresh, s_linpow, s_linfn, s_poly, s_exp, s_trig, s_ln, s_fof, s_root, p_exp, p_ln, p_trig, p_twice

META = dict(unit="c2-int", tag="미적2-08", title="치환적분과 부분적분", grade="기하·미적분2")


def make(fam):
    @fresh
    def g(r):
        f, txt, lo, hi, v = pick_int(r, fam)
        return dict(label=itxt(txt, lo, hi), answer=pl(v), accept=acc(v))
    g.__name__ = "t_" + fam.__name__
    return g


FAMS = [s_linpow, s_linfn, s_poly, s_exp, s_trig, s_ln, s_fof, s_root, p_exp, p_ln, p_trig, p_twice]
GENS = [g for g in map(make, FAMS) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
