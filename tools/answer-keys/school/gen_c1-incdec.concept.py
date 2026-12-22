#!/usr/bin/env python3
"""미적1-05 「함수의 증가·감소와 극대·극소」(c1-incdec) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위(2022 개정 미적분Ⅰ): 함수의 증가·감소의 뜻과 판정, 극대·극소의 뜻과 판정, 극값을 가질 조건·미정계수.
그래프의 개형·닫힌구간의 최대최소·방정식과 부등식·속도는 다음 단원(c1-diffapp)이므로 쓰지 않는다.
정답은 Fraction 으로 계산하고 extrema() 의 양옆 값 비교·sympy·전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_concept

META = dict(unit="c1-incdec", tag="미적1-05", title="함수의 증가·감소와 극대·극소", grade="미적분1")


def small_cub(r):
    while True:
        f, p, q, s = cub_pq(r)
        if all(abs(v) <= 30 for x, k, v in extrema(f)):
            return f, p, q, s


def f1(r):
    up = r.random() < 0.5
    return dict(prompt="구간의 임의의 x₁ < x₂에 대하여 f(x₁) ( ) f(x₂)이면 f(x)는 그 구간에서 %s한다. (부등호)" % ("증가" if up else "감소"),
                answer="<" if up else ">", accept=["＜" if up else "＞"], topic="증가·감소의 뜻")


def f2(r):
    k = r.randrange(3)
    if k == 2:
        return dict(prompt="미분가능한 f(x)가 어떤 구간에서 증가하면 그 구간에서 f'(x) ( ) 0이다. (부등호)", answer="≥", accept=[">=", "≧"], topic="증가·감소와 도함수")
    up = k == 0
    return dict(prompt="어떤 구간에서 f'(x) %s 0이면 f(x)는 그 구간에서 ( )한다." % (">" if up else "<"), answer="증가" if up else "감소", accept=[], topic="증가·감소의 판정")


def f3(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="x = a를 포함하는 어떤 열린구간에서 f(x) ≤ f(a)이면 f(x)는 x = a에서 ( )라 한다.", answer="극대", accept=["극대이다"], topic="극대의 뜻")
    if k == 1:
        return dict(prompt="x = a를 포함하는 어떤 열린구간에서 f(x) ≥ f(a)이면 f(x)는 x = a에서 ( )라 한다.", answer="극소", accept=["극소이다"], topic="극소의 뜻")
    return dict(prompt="극댓값과 극솟값을 통틀어 ( )이라 한다.", answer="극값", accept=[], topic="극값")


def f4(r):
    if r.random() < 0.5:
        return dict(prompt="미분가능한 함수 f(x)가 x = a에서 극값을 가지면 f'(a) = ( )이다.", answer="0", accept=[], topic="극값과 미분계수")
    return dict(prompt="f'(a) = 0이어도 x = a의 좌우에서 f'(x)의 ( )가 바뀌지 않으면 극값이 아니다.", answer="부호", accept=[], topic="극값의 판정")


def f5(r):
    mx = r.random() < 0.5
    return dict(prompt="f'(a) = 0이고 x = a의 좌우에서 f'(x)의 부호가 %s으로 바뀌면 f(x)는 x = a에서 ( )이다." % ("양에서 음" if mx else "음에서 양"),
                answer="극대" if mx else "극소", accept=["극댓값" if mx else "극솟값"], topic="극대·극소의 판정")


def f6(r):
    f, p, q, s = small_cub(r)
    word = "감소" if s > 0 else "증가"
    assert sign_on(der(f), p, q) == {-s}
    if r.random() < 0.5:
        return dict(prompt="f(x) = %s %s하는 구간은 [( ), %s]이다." % (jo(pstr(f), "가", "이"), word, nn(q)), answer=str(p), accept=acc(p), topic="증가·감소 구간")
    return dict(prompt="f(x) = %s %s하는 구간은 [%s, ( )]이다." % (jo(pstr(f), "가", "이"), word, nn(p)), answer=str(q), accept=acc(q), topic="증가·감소 구간")


def f7(r):
    f, p, q, s = small_cub(r)
    ex = extrema(f)
    kind = r.choice(["극대", "극소"])
    x = [e[0] for e in ex if e[1] == kind][0]
    return dict(prompt="f(x) = %s x = ( )에서 %s이다." % (jo(pstr(f), "는", "은"), kind), answer=plain(x), accept=acc(x), topic="극대·극소가 되는 x")


def f8(r):
    f, p, q, s = small_cub(r)
    ex = extrema(f)
    kind = r.choice(["극대", "극소"])
    v = [e[2] for e in ex if e[1] == kind][0]
    return dict(prompt="f(x) = %s의 %s은 ( )이다." % (pstr(f), "극댓값" if kind == "극대" else "극솟값"), answer=plain(v), accept=acc(v), topic="극값")


def f9(r):
    k = r.randint(1, 3); c = r.randint(-4, 4)
    cands = [P(c, 0, 0, 1), P(c, -3 * k * k, 0, 1), P(c, 0, -2 * k * k, 0, 1), P(c, 0, 0, 0, 1), P(c, 3 * k, 0, 1), P(c, 0, 0, -1)]
    f = r.choice(cands)
    n = len(extrema(f))
    return dict(prompt="f(x) = %s의 극값의 개수는 ( )이다." % pstr(f), answer=str(n), accept=["%d개" % n] + (["없다"] if n == 0 else []), topic="극값의 개수")


def f10(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="삼차함수 f(x)가 실수 전체에서 증가하면 모든 x에서 f'(x) ( ) 0이다. (부등호)", answer="≥", accept=[">=", "≧"], topic="실수 전체에서 증가할 조건")
    if k == 1:
        return dict(prompt="삼차함수 f(x)가 실수 전체에서 감소하면 모든 x에서 f'(x) ( ) 0이다. (부등호)", answer="≤", accept=["<=", "≦"], topic="실수 전체에서 감소할 조건")
    return dict(prompt="삼차함수 f(x)가 극값을 갖지 않으면 f'(x) = 0의 판별식 D ( ) 0이다. (부등호)", answer="≤", accept=["<=", "≦"], topic="극값을 갖지 않을 조건")


def mono_fam(r):
    """(식 표기, 증가/감소, a 의 범위 끝 B, f'(x) 표기, 판별식 D/4 표기): f(x) = s(c·x^3 + bx) + ax^2 가 실수 전체에서 단조 ⇔ −B ≤ a ≤ B"""
    third = r.random() < 0.6
    m = r.randint(1, 6) if third else r.randint(1, 3)
    c3 = F(1, 3) if third else F(1)                 # x^3 의 계수(절댓값)
    b = m * m if third else 3 * m * m
    B = m if third else 3 * m                        # D/4 = a^2 − 3·c3·b = a^2 − B^2
    s = r.choice([1, -1])
    f = lambda a: P(0, s * b, a, s * c3)
    ok = lambda a: all(s * ev(der(f(a)), F(x, 20)) >= 0 for x in range(-400, 401))
    assert [a for a in range(-25, 26) if ok(a)] == list(range(-B, B + 1)) and not ok(B + F(1, 10)) and not ok(-B - F(1, 10))
    assert B * B == 3 * c3 * b
    lead = pstr(P(0, 0, 0, s * c3)); tail = pstr(P(0, s * b))
    txt = "%s + ax^2 %s %s" % (lead, tail[0] if tail[0] == "−" else "+", tail[1:] if tail[0] == "−" else tail)
    d = "%s + 2ax %s %d" % (pstr(P(0, 0, 3 * s * c3)), "+" if s > 0 else "−", b)
    return txt, ("증가" if s > 0 else "감소"), B, d, "a^2 − %d" % (B * B), s


def f11(r):
    txt, word, B, d, disc, s = mono_fam(r)
    big = r.random() < 0.5
    return dict(prompt="f(x) = %s 실수 전체에서 %s하는 a의 %s은 ( )이다." % (jo(txt, "가", "이"), word, "최댓값" if big else "최솟값"), answer=str(B if big else -B),
                accept=acc(B if big else -B), topic="실수 전체에서 증가·감소할 조건")


def f12(r):
    while True:
        t = r.choice([-2, -1, 1, 2, 3]); c = r.randint(-9, 9)
        A = F(-(3 * t * t + c), 2 * t)
        if A.denominator == 1 and A != 0 and c != 0 and F(c, 3 * t) != t:
            break
    f = P(0, c, A, 1)
    assert t in [e[0] for e in extrema(f)]
    a_ = sp.Symbol("a")
    assert sp.solve(3 * t * t + 2 * a_ * t + c, a_) == [int(A)]
    return dict(prompt="f(x) = x^3 + ax^2 %s %s x = %s에서 극값을 가지면 a = ( )이다." % ("+" if c > 0 else "−", jo(pstr(P(0, abs(c))), "가", "이"), nn(t)), answer=plain(A), accept=acc(A),
                topic="극값과 미정계수")


def f13(r):
    if r.random() < 0.5:
        return dict(prompt="삼차함수 f(x)가 극값을 가지려면 f'(x) = 0이 서로 다른 두 ( )을 가져야 한다.", answer="실근", accept=["실근을"], topic="극값을 가질 조건")
    return dict(prompt="삼차함수 f(x)가 극값을 가지려면 f'(x) = 0의 판별식 D ( ) 0이어야 한다. (부등호)", answer=">", accept=["＞"], topic="극값을 가질 조건")


def f14(r):
    k = r.choice([1, 2]); c = r.randint(-5, 6)
    f = P(c, 0, -2 * k * k, 0, 1)
    ex = extrema(f)
    assert [(e[0], e[1]) for e in ex] == [(-k, "극소"), (0, "극대"), (k, "극소")]
    if r.random() < 0.5:
        return dict(prompt="f(x) = %s의 극댓값은 ( )이다." % pstr(f), answer=str(c), accept=acc(c), topic="사차함수의 극값")
    return dict(prompt="f(x) = %s의 극솟값은 ( )이다." % pstr(f), answer=plain(ex[0][2]), accept=acc(ex[0][2]), topic="사차함수의 극값")


def f15(r):
    a, b = r.sample(range(-4, 5), 2)
    d = mul(P(-a, 1), mul(P(-b, 1), P(-b, 1)))
    f = integ(d)
    ex = extrema(f)
    assert [e[0] for e in ex] == [a]
    return dict(prompt="f'(x) = (%s)(%s)^2일 때, f(x)가 극값을 갖는 x의 값은 ( )이다." % (lin("x", a), lin("x", b)), answer=str(a), accept=acc(a), topic="도함수의 부호와 극값")


# ------------------------------------------------------------------ 서술형
def e1(r):
    f, p, q, s = small_cub(r)
    ex = extrema(f)
    M = [e for e in ex if e[1] == "극대"][0]; m = [e for e in ex if e[1] == "극소"][0]
    d = der(f); lead = d[2]
    prompt = "함수 f(x) = %s의 증가와 감소를 조사하여 극댓값과 극솟값을 구하는 과정을 쓰시오." % pstr(f)
    sg = ("+", "−", "+") if s > 0 else ("−", "+", "−")
    model = ("f'(x) = %s = %s이므로 f'(x) = 0에서 x = %s 또는 x = %s.\nf'(x)의 부호는 x < %s에서 %s, %s < x < %s에서 %s, x > %s에서 %s이다.\n"
             "따라서 x = %s에서 극대이고 극댓값은 %s, x = %s에서 극소이고 극솟값은 %s."
             % (pstr(d), facs(lead, [p, q]), nn(p), nn(q), nn(p), sg[0], nn(p), nn(q), sg[1], nn(q), sg[2], nn(M[0]), nn(M[2]), nn(m[0]), nn(m[2])))
    assert sc(mul(P(-p, 1), P(-q, 1)), lead) == d
    return dict(prompt=prompt, model=model, keyPoints=["f'(x) = 0에서 x = %s, %s" % (nn(p), nn(q)), "부호 변화", "극댓값 %s" % nn(M[2]), "극솟값 %s" % nn(m[2])],
                rubric=[{"text": "f'(x) = 0에서 x = %s, %s" % (nn(p), nn(q)), "points": 2}, {"text": "f'(x)의 부호(증가·감소)를 조사", "points": 1},
                        {"text": "극댓값 %s, 극솟값 %s" % (nn(M[2]), nn(m[2])), "points": 2}], h=54)


def e2(r):
    txt, word, B, d, disc, s = mono_fam(r)
    sign = "≥" if s > 0 else "≤"
    prompt = "함수 f(x) = %s 실수 전체의 집합에서 %s하도록 하는 실수 a의 값의 범위를 구하는 과정을 쓰시오." % (jo(txt, "가", "이"), word)
    model = ("f'(x) = %s.\nf(x)가 실수 전체의 집합에서 %s하려면 모든 실수 x에 대하여 f'(x) %s 0이어야 한다.\n"
             "이차방정식 f'(x) = 0의 판별식을 D라 하면 [[D/4]] = %s ≤ 0. 따라서 −%d ≤ a ≤ %d." % (d, word, sign, disc, B, B))
    return dict(prompt=prompt, model=model, keyPoints=["f'(x) %s 0" % sign, "판별식 D ≤ 0", "−%d ≤ a ≤ %d" % (B, B)],
                rubric=[{"text": "모든 실수 x에서 f'(x) = %s %s 0" % (d, sign), "points": 2}, {"text": "판별식 [[D/4]] = %s ≤ 0" % disc, "points": 2},
                        {"text": "−%d ≤ a ≤ %d" % (B, B), "points": 1}], h=52)


def e3(r):
    p = r.choice([2, -2, 4, -4]); v = r.randint(-6, 8)
    A = F(-3 * p, 2)
    f0 = P(0, 0, A, 1); B = v - ev(f0, p)
    f = add(f0, P(B))
    ex = extrema(f)
    kind_p = [e[1] for e in ex if e[0] == p][0]; other = [e for e in ex if e[0] != p][0]
    assert other[0] == 0 and other[2] == B and kind_p == ("극소" if p > 0 else "극대")
    w1, w2 = ("극솟값", "극댓값") if p > 0 else ("극댓값", "극솟값")
    KIND = {"극댓값": "극대", "극솟값": "극소"}
    prompt = "함수 f(x) = x^3 + ax^2 + b가 x = %s에서 %s %s 가질 때, 상수 a, b의 값과 f(x)의 %s을 구하는 과정을 쓰시오." % (nn(p), w1, jo(nn(v), "를", "을"), w2)
    model = ("f'(x) = 3x^2 + 2ax이고 f'(%s) = 0이므로 %s = 0, a = %s.\nf(%s) = %s에서 %s = %s, b = %s.\n"
             "f'(x) = 3x(%s)이므로 x = 0의 좌우에서 f'(x)의 부호가 바뀌어 f(x)는 x = 0에서 %s이고 %s은 f(0) = %s."
             % (nn(p), lc((3 * p * p, ""), (2 * p, "a")), nn(A), nn(p), nn(v), lc((ev(f0, p), ""), (1, "b")), nn(v), nn(B), lin("x", p), KIND[w2], w2, nn(B)))
    return dict(prompt=prompt, model=model, keyPoints=["f'(%s) = 0 → a = %s" % (nn(p), nn(A)), "b = %s" % nn(B), "%s %s" % (w2, nn(B))],
                rubric=[{"text": "f'(%s) = 0에서 a = %s" % (nn(p), nn(A)), "points": 2}, {"text": "f(%s) = %s에서 b = %s" % (nn(p), nn(v), nn(B)), "points": 1},
                        {"text": "x = 0에서 %s임을 밝히고 %s %s" % (KIND[w2], w2, nn(B)), "points": 2}], h=54)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f6, f3, f4, f5, f7, f8, f9, f15, f14, f10, f13, f11, f12], [e1, e2, e3])
