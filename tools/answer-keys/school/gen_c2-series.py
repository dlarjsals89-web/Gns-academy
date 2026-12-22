#!/usr/bin/env python3
"""미적2-02 「급수」(c2-series) ③ 응용·심화 학교 시험형 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
학교 내신·전국연합 모의고사 빈출 유형: 부분합과 급수의 합, 부분분수 급수, 급수와 일반항 사이의 관계, 급수의 성질(<보기>),
등비급수의 합과 수렴 조건, 순환소수, 등비급수의 활용(도형·좌표·공 튀기기). 범위 밖(정적분과 급수)은 넣지 않는다.
정답은 Fraction 으로 계산하고 부분합·도형 시뮬레이션으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from fractions import Fraction as F
import sympy as sp
from common import run
from c2ser_lib import *

META = dict(unit="c2-series", tag="미적2-02", title="급수", grade="기하·미적분2")
RS = geo_pair()
RP = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5), F(3, 5), F(1, 5)]


def q1(r):
    a, c = r.choice([1, 2, 3, 4, 5, 6, 7, 8]), r.choice([1, 2, 3, 4])
    b, d = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([1, 2, 3, 5])
    ans = F(a, c)
    assert abs(float(F(a * 10 ** 7 + b, c * 10 ** 7 + d)) - float(ans)) < 1e-5
    ch, an = mcq(r, Q(ans), [Q(F(b, d)), Q(F(a + b, c + d)), Q(F(a, d)), Q(F(c, a)), Q(F(a + b, c))])
    return dict(type="mc", prompt="급수 %sa_{n}의 제n항까지의 부분합 S_{n}이 S_{n} = [[%s/%s]]일 때, 이 급수의 합은?" % (SUM, ln_(a, b), ln_(c, d)), choices=ch, answer=an,
                why="급수의 합은 부분합의 극한이므로 %sS_{n} = %s." % (LIMN, fs(ans)), topic="부분합과 급수의 합", level="하")


def q2(r):
    a, rt = r.choice([2, 3, 4, 5, 6, 8, 9, 10, 12]), r.choice(RS)
    s = geo(a, rt)
    ch, an = mcq(r, Q(s), [Q(F(a) / (1 + rt)), Q(a * rt / (1 - rt)), Q(F(a) / (1 - rt * rt)), Q(a * (1 - rt)), Q(F(1) / (1 - rt))])
    return dict(type="mc", prompt="첫째항이 %d, 공비가 %s인 등비급수의 합은?" % (a, N(rt)), choices=ch, answer=an,
                why="|공비| < 1이므로 합은 [[a/1 − r]] = %d ÷ (1 − %s) = %s." % (a, par(N(rt)), fs(s)), topic="등비급수의 합", level="하")


def q3(r):
    c, q = r.choice([1, 2, 3, 4, 5, 6]), r.choice([0, 1, 2, 3])
    s, SN = tele(c, 1, q, 1)
    ch, an = mcq(r, Q(s), [Q(F(c, q + 2)), Q(F(c)), Q(F(c, (q + 1) * (q + 2))), Q(F(1, q + 1)), Q(s / 2), Q(s * 2)])
    return dict(type="mc", prompt="급수 %s%s의 합은?" % (SUM, tele_txt(c, 1, q, 1)), choices=ch, answer=an,
                why="일반항 = %s([[1/%s]] − [[1/%s]])이므로 S_{n} = %s([[1/%d]] − [[1/%s]]) → %s." % (c if c > 1 else "", ln_(1, q), ln_(1, q + 1), c if c > 1 else "", q + 1, ln_(1, q + 1), fs(s)),
                topic="부분분수로 구하는 급수의 합", level="하")


def q4(r):
    while True:
        c = r.choice([1, 2, 3, 4, 5, -1, -2])
        p, q, s_, t = r.choice([1, 2, 3, 4]), r.choice([-3, -1, 1, 2, 5]), r.choice([1, 2, 3]), r.choice([-2, -1, 1, 2, 3])
        if s_ * c + t != 0 and p * t != q * s_:
            break
    ans = F(p * c + q, s_ * c + t)
    inner = "a_{n} %s %d" % (M if c > 0 else "+", abs(c))
    num = "%sa_{n} %s %d" % ("" if p == 1 else p, "+" if q > 0 else M, abs(q))
    den = "%sa_{n} %s %d" % ("" if s_ == 1 else s_, "+" if t > 0 else M, abs(t))
    ch, an = mcq(r, Q(ans), [Q(F(p, s_)), Q(F(q, t)), Q(F(-p * c + q, -s_ * c + t)) if -s_ * c + t else Q(0), Q(F(p * c + q)), Q(F(c))])
    return dict(type="mc", prompt="수열 {a_{n}}에 대하여 급수 %s(%s)%s 수렴할 때, %s[[%s/%s]]의 값은?" % (SUM, inner, jo(str(abs(c)), "이", "가"), LIMN, num, den), choices=ch, answer=an,
                why="급수가 수렴하면 일반항의 극한이 0이므로 lim a_{n} = %s. 대입하면 %s." % (N(c), N(ans)), topic="급수와 일반항 사이의 관계", level="중")


def q5(r):
    a, b, c = r.choice(TRI)
    sg_ = r.choice([1, -1])
    k = r.randrange(2)
    if k == 0:
        s = a * geo(F(a, c), F(a, c)) + sg_ * geo(F(b, c), F(b, c))
        term = lambda n: (a ** (n + 1) + sg_ * b ** n) / c ** n
        num = "%d^(n+1) %s %d^n" % (a, "+" if sg_ > 0 else M, b) if a > 1 else "1 %s %d^n" % ("+" if sg_ > 0 else M, b)
        w1 = geo(F(a, c), F(a, c)) + sg_ * geo(F(b, c), F(b, c))
    else:
        s = geo(F(a, c), F(a, c)) + sg_ * b * geo(F(b, c), F(b, c))
        term = lambda n: (a ** n + sg_ * b ** (n + 1)) / c ** n
        num = "%s %s %d^(n+1)" % ("1" if a == 1 else "%d^n" % a, "+" if sg_ > 0 else M, b)
        w1 = geo(F(a, c), F(a, c)) + sg_ * geo(F(b, c), F(b, c))
    assert abs(psum(term, 700) - float(s)) < 1e-9
    w2 = F(1) / (1 - F(a, c)) + sg_ * F(1) / (1 - F(b, c))
    ch, an = mcq(r, Q(s), [Q(w1), Q(w2), Q(s + 1), Q(s - 1), Q(s + F(1, 2)), Q(s - F(1, 2))])
    return dict(type="mc", prompt="%s[[%s/%d^n]]의 값은?" % (SUM, num, c), choices=ch, answer=an,
                why="두 등비급수(공비 %s, %s)로 나누어 각각 [[첫째항/1 − 공비]]로 구하면 %s." % (fs(F(a, c)), fs(F(b, c)), N(s)), topic="등비급수의 합", level="중")


TRI = [(1, 2, 3), (1, 2, 4), (2, 3, 4), (1, 3, 4), (2, 3, 5), (1, 2, 5), (2, 3, 6), (1, 3, 5), (3, 4, 5), (1, 2, 6), (1, 4, 5), (2, 4, 5), (1, 3, 6), (2, 5, 6), (1, 5, 6), (2, 3, 7), (3, 5, 7)]


def q6(r):
    a, b = r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5]), r.choice([2, 3, 4, 5, 6])
    ratio = "[[%s/%d]]" % (poly([(1, 1), (-a, 0)]), b)
    if r.random() < 0.5:
        cnt = sum(1 for x in range(-80, 81) if x == 0 or abs(F(x - a, b)) < 1)
        inside = a - b < 0 < a + b
        assert cnt == 2 * b - 1 + (0 if inside else 1)
        why = "첫째항 x = 0이면 수렴. x ≠ 0이면 −1 < %s < 1, 곧 %s < x < %s. %s 정수는 %d개." % (ratio, N(a - b), N(a + b), "x = 0은 이 범위에 들어 있으므로" if inside else "x = 0을 더하면", cnt)
        return dict(type="mc", prompt="급수 %sx(%s)^(n−1)이 수렴하도록 하는 정수 x의 개수는?" % (SUM, ratio), choices=None,
                    answer=None, why=why, topic="등비급수의 수렴 조건", level="중", _ans=cnt, _extra=[2 * b - 1, 2 * b, 2 * b + 1, 2 * b - 2])
    c = r.choice([2, 3])
    ratio = "[[%s/%d]]" % (poly([(c, 1), (-a, 0)]), b)
    cnt = sum(1 for x in range(-80, 81) if abs(F(c * x - a, b)) < 1)
    lo, hi = F(a - b, c), F(a + b, c)
    assert cnt == sum(1 for x in range(-80, 81) if lo < x < hi)
    why = "−1 < %s < 1에서 %s < x < %s이므로 정수는 %d개." % (ratio, N(lo), N(hi), cnt)
    return dict(type="mc", prompt="등비급수 %s(%s)^n이 수렴하도록 하는 정수 x의 개수는?" % (SUM, ratio), choices=None, answer=None, why=why, topic="등비급수의 수렴 조건", level="중",
                _ans=cnt, _extra=[2 * b - 1, 2 * b, cnt + 1, cnt - 1])


def q6w(r):
    it = q6(r)
    cnt = it.pop("_ans")
    ch, an = ints(r, cnt, it.pop("_extra", []), pos=True)
    it["choices"], it["answer"] = ch, an
    return it


def q7(r):
    a, b = r.choice("1234567"), r.choice("1234567")
    ta, va = rec(a)
    tb, vb = rec(b)
    s = geo(va, vb)
    assert s == F(int(a), 9 - int(b))
    ch, an = mcq(r, Q(s), [Q(va + vb), Q(va * vb), Q(F(int(a), 10 - int(b))), Q(va / (1 + vb)), Q(F(int(a), 9)), Q(F(int(b), 9 - int(a))) if a != "9" else Q(1)])
    return dict(type="mc", prompt="첫째항이 %s, 공비가 %s인 등비급수의 합은?" % (ta, tb), choices=ch, answer=an,
                why="%s = %s, %s = %s이므로 합은 %s ÷ (1 − %s) = %s." % (ta, fs(va), tb, fs(vb), fs(va), fs(vb), fs(s)), topic="순환소수와 등비급수", level="중")


SA, SB, SAB = "급수 ∑a_{n}", "급수 ∑b_{n}", "급수 ∑(a_{n} + b_{n})"
BT = ["%s이 수렴하면 lim a_{n} = 0이다." % SA,
      "lim a_{n} ≠ 0이면 %s은 발산한다." % SA,
      "%s과 %s이 모두 수렴하면 %s도 수렴한다." % (SA, SB, SAB),
      "%s과 %s이 모두 수렴하면 %s도 수렴한다." % (SA, SAB, SB),
      "%s이 수렴하면 급수 ∑2a_{n}도 수렴한다." % SA,
      "급수 ∑(a_{n} − 1)이 수렴하면 lim a_{n} = 1이다.",
      "%s과 %s이 모두 수렴하면 lim a_{n}b_{n} = 0이다." % (SA, SB)]
BF = ["lim a_{n} = 0이면 %s은 수렴한다." % SA,                              # 반례 √(n+1) − √n
      "%s이 수렴하면 %s과 %s도 모두 수렴한다." % (SAB, SA, SB),             # 반례 a_n = 1, b_n = −1
      "%s과 %s이 모두 발산하면 %s도 발산한다." % (SA, SB, SAB),             # 반례 a_n = 1, b_n = −1
      "%s이 수렴하면 급수 ∑(a_{n} + 1)도 수렴한다." % SA,                    # 일반항 → 1
      "%s이 발산하면 lim a_{n} ≠ 0이다." % SA]                               # 반례 √(n+1) − √n


def q8(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(BT, 3), r.sample(BF, 3)
    lines = [(tp if t else fp)[k] for k, t in enumerate(truth)]
    ch, an = mcSets(r, truth)
    return dict(type="mc", prompt="두 수열 {a_{n}}, {b_{n}}에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, ∑a_{n}은 a_{1} + a_{2} + a_{3} + ⋯ 을 뜻한다.)",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]}, choices=ch, answer=an,
                why="참: 급수가 수렴하면 일반항의 극한은 0, 수렴하는 급수끼리의 합·차·실수배도 수렴. 거짓의 반례: a_{n} = √{n + 1} − √{n}(일반항은 0으로 가지만 발산), a_{n} = 1과 b_{n} = −1(합은 수렴, 각각은 발산).",
                topic="급수의 성질(<보기>)", level="중")


def q9(r):
    while True:
        a1, rt = r.randint(1, 9), r.choice(RS)
        A, B = geo(a1, rt), geo(a1 * a1, rt * rt)
        if A.denominator <= 12 and B.denominator <= 30:
            break
    t = B / (A * A)
    rr = (1 - t) / (1 + t)
    assert rr == rt and A * (1 - rr) == a1
    if r.random() < 0.5:
        ans, what = F(a1), "a_{1}"
        wrong = [Q(B / A), Q(A * rt), Q(a1 * rt), Q(rt), Q(a1 + 1), Q(a1 - 1), Q(a1 + 2)]
    else:
        ans, what = rt, "수열 {a_{n}}의 공비"
        wrong = [Q(-rt), Q(t), Q(1 - t), Q(B / A), Q(rt / 2), Q(rt + F(1, 6)), Q(rt - F(1, 6)), Q(1 - rt)]
    ch, an = mcq(r, Q(ans), wrong, pad=(what == "a_{1}"), lo=-1 if what != "a_{1}" else None, hi=1 if what != "a_{1}" else None)
    return dict(type="mc", prompt="등비수열 {a_{n}}에 대하여 %sa_{n} = %s, %sa_{n}^2 = %s일 때, %s의 값은?" % (SUM, fs(A), SUM, fs(B), what), choices=ch, answer=an,
                why="첫째항 a, 공비 r: [[a/1 − r]] = %s, [[a^2/1 − r^2]] = %s. 둘째 식을 첫째 식으로 나누면 [[a/1 + r]] = %s. 연립하면 r = %s, a = %d." % (fs(A), fs(B), fs(B / A), N(rt), a1),
                topic="등비급수의 활용", level="중상")


def q10(r):
    k = r.randrange(5)
    if k == 0:
        c = r.choice([1, 2, 3])
        s, _ = tele(2 * c, 1, 0, 1)
        d = psum(lambda n: c / (n * (n + 1) / 2), 200000)
        assert abs(d - float(s)) < 1e-4
        head = "수열 {a_{n}}의 일반항이 a_{n} = [[%d/1 + 2 + 3 + ⋯ + n]]일 때, %sa_{n}의 값은?" % (c, SUM)
        why = "1 + 2 + ⋯ + n = [[n(n + 1)/2]]이므로 a_{n} = [[%d/n(n + 1)]] = %d([[1/n]] − [[1/n + 1]]). 합은 %s." % (2 * c, 2 * c, fs(s))
    else:
        c, p, q, kk = r.choice([(1, 1, 0, 2), (2, 1, 0, 2), (1, 2, -1, 1), (2, 2, -1, 1), (1, 1, 1, 1), (2, 1, 1, 2), (3, 3, -2, 1), (1, 1, 1, 2), (4, 1, 0, 2), (6, 1, 1, 1), (4, 2, -1, 1), (3, 1, 0, 3), (1, 1, 2, 1), (2, 1, 2, 2)])
        s, _ = tele(c, p, q, kk)
        quad_ = poly([(p * p, 2), (p * (2 * q + p * kk), 1), (q * (q + p * kk), 0)], "n")
        head = "%s[[%d/%s]]의 값은?" % (SUM, c, quad_)
        why = "분모를 인수분해하면 %s%s이므로 [[%d/%s%s]] = %s{[[1/%s]] − [[1/%s]]}. 부분합을 정리하여 극한을 구하면 %s." % (
            fac(p, q), fac(p, q + p * kk), c, fac(p, q), fac(p, q + p * kk), "" if F(c, p * kk) == 1 else fs(F(c, p * kk)), ln_(p, q), ln_(p, q + p * kk), fs(s))
    ch, an = mcq(r, Q(s), [Q(s / 2), Q(s * 2), Q(s + F(1, 2)), Q(s - F(1, 4)), Q(s + F(1, 4)), Q(s * F(3, 2)), Q(s * F(2, 3))], lo=0)
    return dict(type="mc", prompt=head, choices=ch, answer=an, why=why, topic="부분분수로 구하는 급수의 합", level="중상")


def poly_area_perim(pts):
    n = len(pts)
    ar = abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2
    pe = sum(math.dist(pts[i], pts[(i + 1) % n]) for i in range(n))
    return ar, pe


def mid_sim(pts, steps=60):
    """각 변의 중점을 이어 만든 도형을 반복 — 넓이·둘레의 합(수치)"""
    A = P = 0.0
    for _ in range(steps):
        a, p = poly_area_perim(pts)
        A += a; P += p
        n = len(pts)
        pts = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    return A, P


def q11(r):
    k = r.randrange(4)
    a = r.choice([2, 3, 4, 6, 8, 10])
    if k == 0:
        ans = sp.Integer(2 * a * a)
        simA, _ = mid_sim([(0, 0), (a, 0), (a, a), (0, a)])
        assert abs(simA - float(ans)) < 1e-6
        prompt = ("한 변의 길이가 %d인 정사각형 A_{1}이 있다. 정사각형 A_{1}의 각 변의 중점을 이어 정사각형 A_{2}를 만들고, 정사각형 A_{2}의 각 변의 중점을 이어 정사각형 A_{3}을 만든다. "
                  "이와 같은 과정을 한없이 반복할 때, 정사각형 A_{n}의 넓이를 S_{n}이라 하면 %sS_{n}의 값은?") % (a, SUM)
        why = "넓이는 매번 [[1/2]]배가 된다. 첫째항 %d, 공비 [[1/2]]인 등비급수이므로 합은 %d." % (a * a, 2 * a * a)
        wrong = [sp.Integer(a * a), R(3 * a * a, 2), R(4 * a * a, 3), sp.Integer(4 * a * a), sp.Integer(3 * a * a)]
    elif k == 1:
        ans = sp.Integer(6 * a)
        _, simP = mid_sim([(0, 0), (a, 0), (a / 2, a * math.sqrt(3) / 2)])
        assert abs(simP - float(ans)) < 1e-6
        prompt = ("한 변의 길이가 %d인 정삼각형 T_{1}이 있다. 정삼각형 T_{1}의 각 변의 중점을 이어 정삼각형 T_{2}를 만들고, 정삼각형 T_{2}의 각 변의 중점을 이어 정삼각형 T_{3}을 만든다. "
                  "이와 같은 과정을 한없이 반복할 때, 정삼각형 T_{n}의 둘레의 길이를 l_{n}이라 하면 %sl_{n}의 값은?") % (a, SUM)
        why = "둘레의 길이는 매번 [[1/2]]배가 된다. 첫째항 %d, 공비 [[1/2]]인 등비급수이므로 합은 %d." % (3 * a, 6 * a)
        wrong = [sp.Integer(3 * a), sp.Integer(4 * a), R(9 * a, 2), sp.Integer(9 * a), sp.Integer(12 * a), sp.Integer(5 * a)]
    elif k == 2:
        ans = sp.sqrt(3) * a * a / 3
        simA, _ = mid_sim([(0, 0), (a, 0), (a / 2, a * math.sqrt(3) / 2)])
        assert abs(simA - val(ans)) < 1e-6
        prompt = ("한 변의 길이가 %d인 정삼각형 T_{1}이 있다. 정삼각형 T_{1}의 각 변의 중점을 이어 정삼각형 T_{2}를 만들고, 정삼각형 T_{2}의 각 변의 중점을 이어 정삼각형 T_{3}을 만든다. "
                  "이와 같은 과정을 한없이 반복할 때, 정삼각형 T_{n}의 넓이를 S_{n}이라 하면 %sS_{n}의 값은?") % (a, SUM)
        why = "넓이는 매번 [[1/4]]배가 된다. 첫째항 %s, 공비 [[1/4]]인 등비급수이므로 합은 %s × [[4/3]] = %s." % (show(sp.sqrt(3) * a * a / 4), show(sp.sqrt(3) * a * a / 4), show(ans))
        wrong = [sp.sqrt(3) * a * a / 4, sp.sqrt(3) * a * a / 2, sp.sqrt(3) * a * a, sp.sqrt(3) * a * a * R(5, 12), sp.sqrt(3) * a * a * R(2, 3), sp.sqrt(3) * a * a / 6]
    else:
        # 원 C1(반지름 a) → 내접 정사각형 → 그 정사각형에 내접하는 원 C2 …
        ans = 2 * PI * a * a
        rad, tot = float(a), 0.0
        for _ in range(80):
            tot += math.pi * rad * rad
            side = rad * math.sqrt(2)      # 원에 내접하는 정사각형의 한 변
            rad = side / 2                 # 그 정사각형에 내접하는 원의 반지름
        assert abs(tot - val(ans)) < 1e-6
        prompt = ("반지름의 길이가 %d인 원 C_{1}이 있다. 원 C_{1}에 내접하는 정사각형을 그리고, 이 정사각형에 내접하는 원 C_{2}를 그린다. 다시 원 C_{2}에 내접하는 정사각형을 그리고, 이 정사각형에 내접하는 원 C_{3}을 그린다. "
                  "이와 같은 과정을 한없이 반복할 때, 원 C_{n}의 넓이를 S_{n}이라 하면 %sS_{n}의 값은?") % (a, SUM)
        why = "원에 내접하는 정사각형의 한 변은 반지름의 √{2}배, 그 정사각형에 내접하는 원의 반지름은 한 변의 [[1/2]]배이므로 반지름은 [[√{2}/2]]배, 넓이는 [[1/2]]배가 된다. 첫째항 %s, 공비 [[1/2]]이므로 합은 %s." % (show(PI * a * a), show(ans))
        wrong = [PI * a * a, PI * a * a * R(3, 2), PI * a * a * R(4, 3), 4 * PI * a * a, 3 * PI * a * a]
    ch, an = mcq(r, ans, wrong, pad=False)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="등비급수의 활용(도형)", level="상")


def q12(r):
    a, rt = r.choice([5, 10, 13, 20, 25, 26, 39, 50]), r.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4)])
    x, y = F(a) / (1 + rt * rt), F(a) * rt / (1 + rt * rt)
    # 시뮬레이션: 동(+x), 북(+y), 서(−x), 남(−y) 순서로 a, ar, ar², …
    px = py = 0.0
    step = float(a)
    for i in range(400):
        d = i % 4
        px += step * (1 if d == 0 else -1 if d == 2 else 0)
        py += step * (1 if d == 1 else -1 if d == 3 else 0)
        step *= float(rt)
    assert abs(px - float(x)) < 1e-9 and abs(py - float(y)) < 1e-9
    what, ans = r.choice([("p + q", x + y), ("p − q", x - y), ("p", x), ("q", y)])
    wrong = [Q(F(a) / (1 - rt)), Q(F(a) / (1 - rt * rt)), Q(F(a) / (1 + rt)), Q(x + y), Q(x - y), Q(x), Q(y), Q(F(a) * rt / (1 - rt * rt))]
    ch, an = mcq(r, Q(ans), wrong, lo=0)
    return dict(type="mc", prompt=("좌표평면 위의 점 P가 원점 O를 출발하여 x축의 양의 방향으로 %d만큼 움직인 다음, y축의 양의 방향으로 %s만큼, x축의 음의 방향으로 %s만큼, y축의 음의 방향으로 %s만큼 움직인다. "
                                   "이와 같이 직전에 움직인 거리의 %s배만큼씩 반시계 방향으로 90°씩 방향을 바꾸어 가며 한없이 움직일 때, 점 P가 한없이 가까워지는 점의 좌표를 (p, q)라 하자. %s의 값은?")
                % (a, fs(a * rt), fs(a * rt ** 2), fs(a * rt ** 3), fs(rt), what), choices=ch, answer=an,
                why="x좌표: %d − %s + ⋯ 는 첫째항 %d, 공비 −%s인 등비급수 → p = %s. y좌표: 첫째항 %s, 공비 −%s → q = %s." % (a, fs(a * rt ** 2), a, fs(rt * rt), fs(x), fs(a * rt), fs(rt * rt), fs(y)),
                topic="등비급수의 활용(좌표)", level="상")


def s13(r):
    while True:
        c = r.choice([1, 2, 3, 4, 5])
        p, q, s_, t = r.choice([1, 2, 3, 4, 5]), r.choice([-4, -2, 1, 2, 3, 6]), r.choice([1, 2, 3]), r.choice([-3, -2, -1, 1, 2])
        if s_ * c + t > 0 and p * t != q * s_ and F(p * c + q, s_ * c + t).denominator == 1 and F(p * c + q, s_ * c + t) != 0:
            break
    ans = F(p * c + q, s_ * c + t)
    num = "%sa_{n} %s %s" % ("" if p == 1 else p, "+" if q > 0 else M, co(abs(q), "n"))
    den = "%sa_{n} %s %s" % ("" if s_ == 1 else s_, "+" if t > 0 else M, co(abs(t), "n"))
    # 검산: a_n = cn + 1/n (급수 ∑(a_n/n − c) = ∑1/n² 은 수렴) 을 큰 n 에 대입
    n = 10 ** 7
    an_ = c * n + 1 / n
    assert abs((p * an_ + q * n) / (s_ * an_ + t * n) - float(ans)) < 1e-5
    return dict(type="short", prompt="수열 {a_{n}}에 대하여 급수 %s([[a_{n}/n]] − %d)%s 수렴할 때, %s[[%s/%s]]의 값을 구하시오." % (SUM, c, jo(str(c), "이", "가"), LIMN, num, den),
                answer=plain(ans), accept=[N(ans)], why="급수가 수렴하므로 lim [[a_{n}/n]] = %d. 분자·분모를 n으로 나누고 극한을 취하면 [[%d × %d %s %d/%d × %d %s %d]] = %s." % (c, p, c, "+" if q > 0 else M, abs(q), s_, c, "+" if t > 0 else M, abs(t), N(ans)),
                topic="급수와 일반항 사이의 관계", level="중상")


def s14(r):
    c, p, q = r.choice([(1, 2, -1), (2, 2, -1), (1, 3, -2), (3, 3, -2), (1, 2, 1), (2, 2, 1), (4, 2, -1), (6, 3, -2), (3, 3, 1), (1, 3, 1), (4, 2, 1), (6, 2, -1), (9, 3, -2), (6, 2, 1), (1, 4, -3), (4, 4, -3), (8, 4, -3), (2, 4, -1)])
    s, SN = tele(c, p, q, 1)
    co_ = F(c, p)
    lead = "" if co_ == 1 else fs(co_)
    first = fs(F(1, p + q))
    A_, B_ = ln_(p, q), ln_(p, q + p)
    part = "%s([[1/%s]] − [[1/%s]])" % (lead, A_, B_) if lead else "[[1/%s]] − [[1/%s]]" % (A_, B_)
    sn = "%s(%s − [[1/%s]])" % (lead, first, B_) if lead else "%s − [[1/%s]]" % (first, B_)
    assert SN(11) == co_ * (F(1, p + q) - F(1, 11 * p + q + p))
    snp = ("%s(%s - 1/(%s))" % (plain(co_), plain(F(1, p + q)), B_) if lead else "%s - 1/(%s)" % (plain(F(1, p + q)), B_))
    return dict(type="essay", prompt="급수 %s%s의 제n항까지의 부분합 S_{n}을 구하고, 이 급수의 합을 구하시오. (풀이 과정을 쓰시오.)" % (SUM, tele_txt(c, p, q, 1)),
                answer="S_n = %s, 합 %s" % (snp, plain(s)), h=50,
                model="일반항을 부분분수로 나누면 %s = %s. 첫째항부터 제n항까지 더하면 이웃한 항끼리 없어져 S_{n} = %s. 따라서 급수의 합은 %sS_{n} = %s." % (tele_txt(c, p, q, 1), part, sn, LIMN, fs(s)),
                keyPoints=["부분분수 %s" % part, "S_{n} = %s" % sn, "합 %s" % fs(s)],
                rubric=[{"text": "일반항을 %s로 나눔" % part, "points": 3}, {"text": "부분합 S_{n} = %s (같은 식이면 인정)" % sn, "points": 3}, {"text": "부분합의 극한으로 급수의 합 %s%s 구함" % (fs(s), jo(str(s.numerator), "을", "를")), "points": 2}],
                topic="부분분수로 구하는 급수의 합", level="중")


def s15(r):
    a, b = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([2, 3, 4, 6])
    rho = r.choice([F(1, 2), F(1, 3), F(2, 3), F(-1, 2), F(3, 4), F(1, 4), F(-1, 3), F(-2, 3)])
    S = rho / (1 - rho)
    assert geo(rho, rho) == S
    x0 = a + b * rho
    assert a - b < x0 < a + b and F(x0 - a, b) == rho
    ratio = "[[%s/%d]]" % (poly([(1, 1), (-a, 0)]), b)
    prompt = ("등비급수 %s(%s)^n에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 급수가 수렴하도록 하는 x의 값의 범위를 구하시오.\n(2) 이 급수의 합이 %s%s 되도록 하는 x의 값을 구하시오.") % (SUM, ratio, N(S), jo(str(abs(S.numerator)), "이", "가"))
    model = ("(1) 첫째항과 공비가 모두 r = %s인 등비급수이다. 첫째항이 0이면(x = %s) 수렴하고, 그 밖에는 −1 < r < 1일 때 수렴하므로 %s < x < %s. "
             "(2) 합은 [[r/1 − r]] = %s. 이를 풀면 r = %s이므로 %s = %s에서 x = %s. 이 값은 (1)의 범위에 들어 있다.") % (ratio, N(a), N(a - b), N(a + b), N(S), N(rho), ratio, N(rho), N(x0))
    return dict(type="essay", prompt=prompt, answer="(1) %s < x < %s (2) x = %s" % (plain(a - b), plain(a + b), plain(x0)), h=62, model=model,
                keyPoints=["−1 < %s < 1" % ratio, "%s < x < %s" % (N(a - b), N(a + b)), "[[r/1 − r]] = %s" % N(S), "x = %s" % N(x0)],
                rubric=[{"text": "(1) 수렴 조건 −1 < %s < 1을 세움" % ratio, "points": 2}, {"text": "(1) %s < x < %s" % (N(a - b), N(a + b)), "points": 3},
                        {"text": "(2) 합의 식 [[r/1 − r]] = %s%s 세워 r = %s%s 구함" % (N(S), jo(str(abs(S.numerator)), "을", "를"), N(rho), jo(str(abs(rho.numerator)), "을", "를")), "points": 3},
                        {"text": "(2) x = %s (수렴 범위 확인 포함)" % N(x0), "points": 2}],
                topic="등비급수의 수렴 조건과 합", level="중상")


def s16(r):
    h, rt = r.choice([1, 2, 3, 4, 5, 6, 8, 10, 12]), r.choice([F(1, 2), F(2, 3), F(3, 4), F(3, 5), F(1, 3), F(4, 5), F(2, 5)])
    tot = h * (1 + rt) / (1 - rt)
    # 시뮬레이션
    d, cur = float(h), float(h)
    for _ in range(3000):
        cur *= float(rt)
        d += 2 * cur
    assert abs(d - float(tot)) < 1e-7 and tot == h + 2 * geo(h * rt, rt)
    hn = "%s × %s" % (h, pw(rt)) if h != 1 else pw(rt)
    prompt = ("지면으로부터 높이가 %d m인 곳에서 공을 수직으로 떨어뜨렸더니, 공이 지면에 닿을 때마다 떨어진 높이의 %s배만큼 수직으로 튀어 올랐다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 공이 n번째로 지면에 닿은 뒤 튀어 오른 높이 h_{n} (m)을 n에 대한 식으로 나타내시오.\n(2) 공이 멈출 때까지 움직인 거리의 합을 구하시오. (단, 공의 크기는 생각하지 않는다.)") % (h, fs(rt))
    model = ("(1) 튀어 오를 때마다 높이가 %s배가 되므로 h_{n} = %s. "
             "(2) 처음에 %d m를 떨어지고, n번째로 튀어 오른 뒤에는 h_{n}만큼 올라갔다가 h_{n}만큼 내려오므로 움직인 거리의 합은 %d + 2%sh_{n}이다. "
             "%sh_{n}은 첫째항 %s, 공비 %s인 등비급수이므로 그 합은 %s ÷ (1 − %s) = %s. 따라서 %d + 2 × %s = %s (m).") % (
        fs(rt), hn, h, h, SUM, SUM, fs(h * rt), fs(rt), fs(h * rt), fs(rt), fs(geo(h * rt, rt)), h, fs(geo(h * rt, rt)), fs(tot))
    return dict(type="essay", prompt=prompt, answer="(1) h_n = %s (2) %s m" % (hn.replace("[[", "").replace("]]", ""), plain(tot)), h=70, model=model,
                keyPoints=["h_{n} = %s" % hn, "거리 = %d + 2∑h_{n}" % h, "∑h_{n} = %s" % fs(geo(h * rt, rt)), "%s m" % fs(tot)],
                rubric=[{"text": "(1) h_{n} = %s (같은 식이면 인정)" % hn, "points": 3},
                        {"text": "(2) 올라간 거리와 내려온 거리를 모두 생각하여 %d + 2∑h_{n} 꼴의 식을 세움" % h, "points": 4},
                        {"text": "(2) 등비급수 ∑h_{n}의 합 %s%s 바르게 구함" % (fs(geo(h * rt, rt)), jo(str(geo(h * rt, rt).numerator), "을", "를")), "points": 4},
                        {"text": "(2) 움직인 거리의 합 %s m" % fs(tot), "points": 3}],
                topic="등비급수의 활용(실생활)", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6w, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
