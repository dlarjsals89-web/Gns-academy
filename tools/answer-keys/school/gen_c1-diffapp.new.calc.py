#!/usr/bin/env python3
"""미적1-06 「도함수의 활용」(c1-diffapp, 2차 — 새 범위) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
12유형 × 4문항: 닫힌구간 최댓값 · 최솟값 · 최댓값과 최솟값의 합 · 삼차방정식의 실근 개수 · 세 실근을 갖는 정수 k의 개수 · 두 실근을 갖는 k ·
x ≥ 0에서 성립하는 부등식 · 모든 실수에서 성립하는 부등식 · 속도 · 가속도 · 운동 방향이 바뀌는 시각 · 가속도가 0일 때의 속도.
범위: 그래프 개형, 최대·최소, 방정식·부등식에의 활용, 속도·가속도 (접선·평균값 정리·증가감소·극값 자체는 넣지 않는다).
정답은 다항식 계산(Fraction)으로 구하고, 최대최소는 촘촘한 격자, 실근 개수는 sympy(스튀름) 전수 조사, 미분은 수치 미분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc
from c1n_lib import *

META = dict(unit="c1-diffapp", tag="미적1-06", title="도함수의 활용", grade="미적분1")


def out(label, v):
    return dict(label=label, answer=plain(v), accept=acc(v))


def closed(r):
    """닫힌구간 [lo, hi] 와 삼차함수 f — 끝값·극값 후보가 3개 이상 서로 다르게"""
    while True:
        p, q = sorted(r.sample(range(-2, 4), 2))
        if q - p > 3:
            continue
        if (p + q) % 2 == 0 and r.random() < 0.6:
            f = cub1(p, q, r.randint(-4, 5))
        else:
            f = cub(p, q, r.choice([1, -1]), r.randint(-4, 5))
        lo = p - r.choice([0, 1, 2]); hi = q + r.choice([0, 1, 2])
        if r.random() < 0.3:
            lo, hi = p, q + r.choice([1, 2])
        cv = crit_vals(f, lo, hi)
        M, m = max(cv.values()), min(cv.values())
        if len(set(cv.values())) >= 3 and abs(M) <= 99 and abs(m) <= 99:
            break
    gm, gM = grid_minmax(f, lo, hi)
    assert gm == m and gM == M
    return f, lo, hi, M, m


@fresh
def d1(r):
    f, lo, hi, M, m = closed(r)
    return out("y = %s\n[%s, %s]에서의 최댓값" % (pstr(f), mnum(lo), mnum(hi)), M)


@fresh
def d2(r):
    f, lo, hi, M, m = closed(r)
    return out("y = %s\n[%s, %s]에서의 최솟값" % (pstr(f), mnum(lo), mnum(hi)), m)


@fresh
def d3(r):
    f, lo, hi, M, m = closed(r)
    return out("y = %s\n[%s, %s]: 최댓값 + 최솟값" % (pstr(f), mnum(lo), mnum(hi)), M + m)


def cubic_k(r, need_gap=1):
    while True:
        p, q = sorted(r.sample(range(-3, 4), 2))
        if q - p > 3:
            continue
        if (p + q) % 2 == 0 and r.random() < 0.6:
            f = cub1(p, q, r.randint(-5, 5))
        else:
            f = cub(p, q, 1, r.randint(-5, 5))
        M, m = ev(f, p), ev(f, q)                     # 극댓값, 극솟값
        if M - m >= need_gap and M.denominator == 1 and m.denominator == 1:
            return f, p, q, M, m


@fresh
def d4(r):
    want = r.choice([1, 2, 3])
    while True:
        f, p, q, M, m = cubic_k(r)
        n = 3 if M * m < 0 else 2 if M * m == 0 else 1
        if n == want:
            break
    assert nroots(f) == n
    return out("%s = 0\n서로 다른 실근의 개수" % pstr(f), n)


@fresh
def d5(r):
    while True:
        f, p, q, M, m = cubic_k(r, 3)
        if M - m - 1 <= 40 and sum(1 for x in f if x != 0) <= 3:      # 네 항이면 칸에서 줄이 넘어간다
            break
    v = int(M - m - 1)
    assert sum(1 for k in range(int(m) - 2, int(M) + 3) if nroots(add(f, P(-k))) == 3) == v
    return out("%s = k\n서로 다른 세 실근: 정수 k 수" % pstr(f), v)


@fresh
def d6(r):
    while True:
        f, p, q, M, m = cubic_k(r, 2)
        if M > 0 > m or (M > 0 and m > 0) or (M < 0 and m < 0):
            break
    kind = "양수" if M > 0 > m else "합"
    assert nroots(add(f, P(-M))) == 2 and nroots(add(f, P(-m))) == 2
    assert all(nroots(add(f, P(-k))) != 2 for k in range(int(m) - 3, int(M) + 4) if k not in (M, m))
    if kind == "양수":
        return out("%s = k\n서로 다른 두 실근: 양수 k" % pstr(f), M)
    return out("%s = k\n서로 다른 두 실근: k의 합" % pstr(f), M + m)


@fresh
def d7(r):
    """x ≥ 0 에서 f(x) + k ≥ 0 → k 의 최솟값 = −(x ≥ 0 에서의 최솟값)"""
    while True:
        p, q = r.choice([-3, -2, -1, 0]), r.choice([1, 2, 3])
        f = cub1(p, q) if (p + q) % 2 == 0 else cub(p, q)
        mn = ev(f, q)
        if mn < 0:
            break
    gm, _ = grid_minmax(f, 0, q + 4, 800)
    assert gm == mn and ev(der(f), q + 5) > 0
    return out("%s + k ≥ 0\nx ≥ 0에서 성립: 최소인 k" % pstr(f), -mn)


@fresh
def d8(r):
    if r.random() < 0.5:
        c = r.choice([-2, -1, 1, 2, 3])
        m_ = r.choice([1, 1, 2]) if abs(c) < 3 else 1
        h = P(0, -4 * m_ * c ** 3, 0, 0, m_)
        mn = ev(h, c)
    else:
        a, b = r.choice([-2, -1]), r.choice([1, 2])
        h = P(0, 0, 6 * a * b, -4 * (a + b), 3)
        mn = min(ev(h, a), ev(h, b))
    gm, _ = grid_minmax(h, -7, 7, 560)
    assert gm == mn and nroots(add(h, P(-mn + 1))) == 0 and nroots(add(h, P(-mn))) >= 1
    return out("%s + k ≥ 0\n모든 x에서 성립: 최소인 k" % pstr(h), -mn)


def pos(r):
    return P(r.choice([0, 0, 1, 2, 4]), r.randint(-6, 6), r.randint(-4, 4), r.choice([1, 1, 2]))


def chk_d(x, t, v):
    h = F(1, 10 ** 6)
    assert abs((ev(x, t + h) - ev(x, t - h)) / (2 * h) - v) < F(1, 10 ** 3)


@fresh
def d9(r):
    x = pos(r); t = r.choice([1, 2, 3])
    v = ev(der(x), t); chk_d(x, t, v)
    return out("x = %s\nt = %d에서의 속도" % (pstr(x, "t"), t), v)


@fresh
def d10(r):
    x = pos(r); t = r.choice([1, 2, 3])
    a = ev(der(der(x)), t); chk_d(der(x), t, a)
    return out("x = %s\nt = %d에서의 가속도" % (pstr(x, "t"), t), a)


@fresh
def d11(r):
    """t > 0 에서 운동 방향이 바뀌는 시각(하나뿐인 꼴)"""
    k = r.randrange(3)
    if k == 0:
        p = r.choice([1, 2, 3, 4, 5, 6]); s = r.choice([1, -1, 2])
        x = P(r.choice([0, 0, 3, 5]), -2 * p * s, s)                   # v = 2s(t − p)
    elif k == 1:
        p = r.choice([1, 2, 3, 4])
        x = P(r.choice([0, 0, 2]), -3 * p * p, 0, 1)                   # v = 3(t − p)(t + p)
    else:
        p, q = r.choice([1, 2, 3, 4]), r.choice([-1, -2, -3])
        x = cub1(q, p) if (p + q) % 2 == 0 else cub(q, p)              # v = 3(t − p)(t − q), q < 0
    v = der(x)
    rts = [t for t in rat_roots(v) if t > 0]
    assert rts == [F(p)] and ev(v, F(p) - F(1, 3)) * ev(v, F(p) + F(1, 3)) < 0 and nroots(v, 0, None) == 1
    return out("x = %s (t ≥ 0)\n운동 방향이 바뀌는 시각 t" % pstr(x, "t"), p)


@fresh
def d12(r):
    while True:
        b3 = r.choice([1, 2, 3, 4])                     # a(t) = 6(t − b3)
        x = P(0, r.randint(-6, 9), -3 * b3, 1)
        v, a = der(x), der(der(x))
        if ev(v, b3) != 0:
            break
    assert ev(a, b3) == 0 and rat_roots(a) == [F(b3)]
    return out("x = %s\n가속도가 0일 때의 속도" % pstr(x, "t"), ev(v, b3))


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
