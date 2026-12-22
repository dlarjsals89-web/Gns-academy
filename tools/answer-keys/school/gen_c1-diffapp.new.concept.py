#!/usr/bin/env python3
"""미적1-06 「도함수의 활용」(c1-diffapp, 2차 — 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
범위: 그래프 개형, 최대·최소, 방정식·부등식에의 활용, 속도·가속도. 접선·평균값 정리(c1-tan), 증가·감소·극값 자체(c1-incdec)는 넣지 않는다.
정답은 다항식 계산(Fraction)으로 구하고, 최대최소는 촘촘한 격자, 실근 개수는 sympy(스튀름) 전수 조사, 미분은 수치 미분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from c1n_lib import *

META = dict(unit="c1-diffapp", tag="미적1-06", title="도함수의 활용", grade="미적분1")


def nb(prompt, v, topic):
    return dict(prompt=prompt, answer=plain(v), accept=acc(v), topic=topic)


def closed(r):
    while True:
        p, q = sorted(r.sample(range(-2, 4), 2))
        if q - p > 3:
            continue
        f = cub1(p, q, r.randint(-4, 5)) if (p + q) % 2 == 0 and r.random() < 0.6 else cub(p, q, r.choice([1, -1]), r.randint(-4, 5))
        lo = p - r.choice([0, 1, 2]); hi = q + r.choice([0, 1, 2])
        cv = crit_vals(f, lo, hi)
        M, m = max(cv.values()), min(cv.values())
        if len(set(cv.values())) >= 3 and abs(M) <= 99 and abs(m) <= 99:
            break
    gm, gM = grid_minmax(f, lo, hi)
    assert gm == m and gM == M
    return f, lo, hi, M, m, p, q, cv


def cubic_k(r, gap=2):
    while True:
        p, q = sorted(r.sample(range(-3, 4), 2))
        if q - p > 3:
            continue
        f = cub1(p, q, r.randint(-5, 5)) if (p + q) % 2 == 0 and r.random() < 0.6 else cub(p, q, 1, r.randint(-5, 5))
        M, m = ev(f, p), ev(f, q)
        if M - m >= gap:
            return f, p, q, M, m


def chk_d(x, t, v):
    h = F(1, 10 ** 6)
    assert abs((ev(x, t + h) - ev(x, t - h)) / (2 * h) - v) < F(1, 10 ** 3)


# ------------------------------------------------------------------ 빈칸
def f1(r):
    mx = r.random() < 0.5
    return dict(prompt="닫힌구간 [a, b]에서 f(x)의 극값, f(a), f(b) 중 가장 %s 값이 f(x)의 ( )이다." % ("큰" if mx else "작은"),
                answer="최댓값" if mx else "최솟값", accept=["최댓값", "최대값", "최대"] if mx else ["최솟값", "최소값", "최소"], topic="닫힌구간에서의 최대·최소")


def f2(r):
    f, lo, hi, M, m, p, q, cv = closed(r)
    return nb("[%s, %s]에서 f(x) = %s의 최댓값은 ( )" % (mnum(lo), mnum(hi), pstr(f)), M, "최댓값 구하기")


def f3(r):
    f, lo, hi, M, m, p, q, cv = closed(r)
    return nb("[%s, %s]에서 f(x) = %s의 최솟값은 ( )" % (mnum(lo), mnum(hi), pstr(f)), m, "최솟값 구하기")


def f4(r):
    if r.random() < 0.5:
        return dict(prompt="f(x) = 0의 실근의 개수는 y = f(x)의 그래프와 ( )축의 교점의 개수와 같다.", answer="x", accept=["x", "X"], topic="방정식의 실근과 그래프")
    return dict(prompt="f(x) = k의 실근의 개수는 y = f(x)의 그래프와 직선 y = ( )의 교점의 개수와 같다.", answer="k", accept=["k", "K"], topic="방정식의 실근과 그래프")


def f5(r):
    k = r.randrange(3)
    sign = ["< 0", "= 0", "> 0"][k]
    n = [3, 2, 1][k]
    # 검산: 실제 삼차함수로 확인 (극댓값 M, 극솟값 m 인 x^3 − 3x + c: M = c + 2, m = c − 2)
    c = [0, 2, 5][k]
    f = P(c, -3, 0, 1)
    assert nroots(f) == n and ((c + 2) * (c - 2) < 0, (c + 2) * (c - 2) == 0, (c + 2) * (c - 2) > 0)[k]
    return dict(prompt="삼차함수 f(x)에서 (극댓값) × (극솟값) %s이면 f(x) = 0의 서로 다른 실근은 ( )개" % sign, answer=str(n), accept=[str(n)], topic="삼차방정식의 실근의 개수")


def f6(r):
    want = r.choice([1, 2, 3])
    while True:
        f, p, q, M, m = cubic_k(r, 1)
        n = 3 if M * m < 0 else 2 if M * m == 0 else 1
        if n == want:
            break
    assert nroots(f) == n
    return nb("%s = 0의 서로 다른 실근의 개수는 ( )" % pstr(f), n, "삼차방정식의 실근의 개수")


def f7(r):
    while True:
        f, p, q, M, m = cubic_k(r, 3)
        if M - m - 1 <= 40 and M.denominator == 1:
            break
    lo_hi = r.random() < 0.5
    assert nroots(add(f, P(-(m + F(1, 2))))) == 3 and nroots(add(f, P(-(M - F(1, 2))))) == 3 and nroots(add(f, P(-m))) == 2 and nroots(add(f, P(-M))) == 2
    if lo_hi:
        return nb("%s = k가 서로 다른 세 실근을 가지면 ( ) < k < %s" % (pstr(f), mnum(M)), m, "세 실근을 가질 조건")
    return nb("%s = k가 서로 다른 세 실근을 가지면 %s < k < ( )" % (pstr(f), mnum(m)), M, "세 실근을 가질 조건")


def f8(r):
    if r.random() < 0.5:
        return dict(prompt="어떤 구간에서 f(x) ≥ 0이 항상 성립하려면 그 구간에서 f(x)의 ( )이 0 이상이어야 한다.", answer="최솟값", accept=["최솟값", "최소값", "최소"], topic="부등식의 증명")
    return dict(prompt="f(x) ≥ g(x)가 항상 성립하려면 f(x) − g(x)의 최솟값이 ( ) 이상이어야 한다.", answer="0", accept=["0"], topic="부등식의 증명")


def f9(r):
    while True:
        p, q = r.choice([-3, -2, -1, 0]), r.choice([1, 2, 3])
        f = cub1(p, q) if (p + q) % 2 == 0 else cub(p, q)
        mn = ev(f, q)
        if mn < 0:
            break
    gm, _ = grid_minmax(f, 0, q + 4)
    assert gm == mn and ev(der(f), q + 5) > 0
    return nb("x ≥ 0에서 %s + k ≥ 0이 항상 성립하는 k의 최솟값은 ( )" % pstr(f), -mn, "부등식이 항상 성립할 조건")


def f10(r):
    if r.random() < 0.5:
        return dict(prompt="위치가 x = f(t)인 점 P의 시각 t에서의 속도는 v = ( )이다.", answer="f'(t)", accept=["f'(t)", "f′(t)", "dx/dt", "[[dx/dt]]"], topic="속도")
    return dict(prompt="점 P의 위치 x의 순간변화율 [[dx/dt]]를 점 P의 ( )라 한다.", answer="속도", accept=["속도"], topic="속도")


def pos(r):
    return P(r.choice([0, 0, 1, 2, 4]), r.randint(-6, 6), r.randint(-4, 4), r.choice([1, 1, 2]))


def f11(r):
    x = pos(r); t = r.choice([1, 2, 3])
    v = ev(der(x), t); chk_d(x, t, v)
    return nb("위치가 x = %s인 점 P의 t = %d에서의 속도는 ( )" % (pstr(x, "t"), t), v, "속도 구하기")


def f12(r):
    if r.random() < 0.5:
        return dict(prompt="점 P의 속도 v의 순간변화율 [[dv/dt]]를 점 P의 ( )라 한다.", answer="가속도", accept=["가속도"], topic="가속도")
    return dict(prompt="속도가 v = g(t)인 점 P의 시각 t에서의 가속도는 a = ( )이다.", answer="g'(t)", accept=["g'(t)", "g′(t)", "dv/dt", "[[dv/dt]]"], topic="가속도")


def f13(r):
    x = pos(r); t = r.choice([1, 2, 3])
    a = ev(der(der(x)), t); chk_d(der(x), t, a)
    return nb("위치가 x = %s인 점 P의 t = %d에서의 가속도는 ( )" % (pstr(x, "t"), t), a, "가속도 구하기")


def f14(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="수직선 위의 점 P가 운동 방향을 바꾸는 순간의 속도는 ( )이다.", answer="0", accept=["0"], topic="운동 방향")
    if k == 1:
        return dict(prompt="속도 v > 0이면 점 P는 수직선의 ( )의 방향으로 움직인다. (양, 음 중 하나)", answer="양", accept=["양", "양의 방향", "+"], topic="운동 방향")
    return dict(prompt="속도 v < 0이면 점 P는 수직선의 ( )의 방향으로 움직인다. (양, 음 중 하나)", answer="음", accept=["음", "음의 방향", "−", "-"], topic="운동 방향")


def turn(r):
    """t > 0 에서 운동 방향이 한 번만 바뀌는 위치 함수와 그 시각"""
    k = r.randrange(3)
    if k == 0:
        p = r.choice([1, 2, 3, 4, 5, 6]); s = r.choice([1, -1, 2])
        x = P(r.choice([0, 0, 3, 5]), -2 * p * s, s)
    elif k == 1:
        p = r.choice([1, 2, 3, 4])
        x = P(r.choice([0, 0, 2]), -3 * p * p, 0, 1)
    else:
        p, q = r.choice([1, 2, 3, 4]), r.choice([-1, -2, -3])
        x = cub1(q, p) if (p + q) % 2 == 0 else cub(q, p)
    v = der(x)
    assert [t for t in rat_roots(v) if t > 0] == [F(p)] and ev(v, F(p) - F(1, 3)) * ev(v, F(p) + F(1, 3)) < 0 and nroots(v, 0, None) == 1
    return x, p


def f15(r):
    x, p = turn(r)
    return nb("위치가 x = %s (t ≥ 0)인 점 P가 운동 방향을 바꾸는 시각은 t = ( )" % pstr(x, "t"), p, "운동 방향을 바꾸는 시각")


# ------------------------------------------------------------------ 서술형 (각 5점)
def e1(r):
    f, lo, hi, M, m, p, q, cv = closed(r)
    k6 = der(f)[-1] / 1
    lead = int(der(f)[2])                           # f'(x) = lead(x − p)(x − q)
    assert der(f) == sc(mul(P(-p, 1), P(-q, 1)), lead)
    lst = ", ".join("f(%s) = %s" % (mnum(x_), mnum(v_)) for x_, v_ in sorted(cv.items()))
    return dict(prompt="닫힌구간 [%s, %s]에서 함수 f(x) = %s의 최댓값과 최솟값을 구하시오. (풀이 과정을 쓰시오.)" % (mnum(lo), mnum(hi), pstr(f)),
                model="f'(x) = %s = %s이므로 f'(x) = 0인 x는 %s, %s.\n구간의 양 끝과 구간 안에서 f'(x) = 0인 점의 함숫값을 구하면 %s.\n따라서 최댓값은 %s, 최솟값은 %s."
                % (pstr(der(f)), fac6(lead, p, q), mnum(p), mnum(q), lst, mnum(M), mnum(m)),
                keyPoints=["f'(x) = %s" % fac6(lead, p, q), lst, "최댓값 %s, 최솟값 %s" % (mnum(M), mnum(m))],
                rubric=[{"text": "f'(x) = %s, f'(x) = 0인 x: %s, %s" % (pstr(der(f)), mnum(p), mnum(q)), "points": 2},
                        {"text": "양 끝과 극값을 갖는 점의 함숫값 비교: %s" % lst, "points": 1},
                        {"text": "최댓값 %s" % mnum(M), "points": 1}, {"text": "최솟값 %s" % mnum(m), "points": 1}], h=60)


def e2(r):
    while True:
        f, p, q, M, m = cubic_k(r, 3)
        if M.denominator == 1 and M - m - 1 <= 40:
            break
    lead = int(der(f)[2])
    assert der(f) == sc(mul(P(-p, 1), P(-q, 1)), lead) and lead > 0
    assert nroots(add(f, P(-(m + F(1, 2))))) == 3 and nroots(add(f, P(-(M - F(1, 2))))) == 3 and nroots(add(f, P(-m))) == 2 and nroots(add(f, P(-M))) == 2
    assert nroots(add(f, P(-(M + 1)))) == 1 and nroots(add(f, P(-(m - 1)))) == 1
    return dict(prompt="x에 대한 방정식 %s = k가 서로 다른 세 실근을 갖도록 하는 실수 k의 값의 범위를 구하시오. (풀이 과정을 쓰시오.)" % pstr(f),
                model="f(x) = %s 하면 f'(x) = %s = %s.\nf(x)는 x = %s에서 극댓값 %s, x = %s에서 극솟값 %s 갖는다.\n"
                      "y = f(x)의 그래프와 직선 y = k가 서로 다른 세 점에서 만나려면 k가 극솟값과 극댓값 사이에 있어야 하므로 %s < k < %s."
                % (jo(pstr(f), "라", "이라"), pstr(der(f)), fac6(lead, p, q), mnum(p), mnum(M), mnum(q), jo(mnum(m), "를", "을"), mnum(m), mnum(M)),
                keyPoints=["f'(x) = %s" % fac6(lead, p, q), "극댓값 %s, 극솟값 %s" % (mnum(M), mnum(m)), "%s < k < %s" % (mnum(m), mnum(M))],
                rubric=[{"text": "f'(x) = %s, 극값을 갖는 x: %s, %s" % (pstr(der(f)), mnum(p), mnum(q)), "points": 1},
                        {"text": "극댓값 %s, 극솟값 %s" % (mnum(M), mnum(m)), "points": 2},
                        {"text": "그래프와 직선 y = k가 세 점에서 만날 조건으로 %s < k < %s" % (mnum(m), mnum(M)), "points": 2}], h=60)


def e3(r):
    while True:
        p, q = sorted(r.sample([1, 2, 3, 4, 5], 2))
        if (p + q) % 2 == 0 or r.random() < 0.4:
            break
    x = cub1(p, q, r.choice([0, 0, 2, 5])) if (p + q) % 2 == 0 else cub(p, q, 1, r.choice([0, 0, 2, 5]))
    v, a = der(x), der(der(x))
    lead = int(v[2])
    assert v == sc(mul(P(-p, 1), P(-q, 1)), lead) and nroots(v, 0, None) == 2
    for t in (p, q):
        assert ev(v, F(t) - F(1, 4)) * ev(v, F(t) + F(1, 4)) < 0
    a1, a2 = ev(a, p), ev(a, q)
    return dict(prompt="수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치가 x = %s이다. 점 P가 운동 방향을 바꾸는 시각을 모두 구하고, 각 시각에서의 가속도를 구하시오. (풀이 과정을 쓰시오.)" % pstr(x, "t"),
                model="속도는 v = [[dx/dt]] = %s = %s.\nv = 0인 시각 t = %d, t = %d의 좌우에서 v의 부호가 바뀌므로 이때 운동 방향을 바꾼다.\n가속도는 a = [[dv/dt]] = %s이므로 t = %d일 때 %s, t = %d일 때 %s."
                % (pstr(v, "t"), fac6(lead, p, q, "t"), p, q, pstr(a, "t"), p, mnum(a1), q, mnum(a2)),
                keyPoints=["v = %s" % fac6(lead, p, q, "t"), "t = %d, %d" % (p, q), "a = %s" % pstr(a, "t"), "가속도 %s, %s" % (mnum(a1), mnum(a2))],
                rubric=[{"text": "속도 v = %s 구함" % pstr(v, "t"), "points": 1},
                        {"text": "v = 0이고 부호가 바뀌는 시각 t = %d, t = %d" % (p, q), "points": 2},
                        {"text": "가속도 a = %s 구함" % pstr(a, "t"), "points": 1},
                        {"text": "t = %d일 때 %s, t = %d일 때 %s" % (p, mnum(a1), q, mnum(a2)), "points": 1}], h=60)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
