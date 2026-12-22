#!/usr/bin/env python3
"""미적1-08 「정적분」(c1-int, 2차 — 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
범위: 정적분의 뜻(F(b) − F(a)), 정적분의 성질, 미적분의 기본정리, 정적분으로 정의된 함수. 부정적분 자체·넓이 활용은 넣지 않는다.
정답은 다항식 적분(Fraction)으로 계산하고 심프슨 수치적분·수치 미분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from c1n_lib import *

META = dict(unit="c1-int", tag="미적1-08", title="정적분", grade="미적분1")


def chk(c, a, b, v):
    assert abs(simpson(fl(c), a, b) - float(v)) < 1e-6, (c, a, b, v)


# ------------------------------------------------------------------ 빈칸
def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="함수 f(x)의 한 부정적분을 F(x)라 하면 %s f(x)dx = F(b) − ( )이다." % I("a", "b"), answer="F(a)", accept=["F(a)"], topic="정적분의 뜻")
    if k == 1:
        return dict(prompt="함수 f(x)의 한 부정적분을 F(x)라 하면 %s f(x)dx = ( ) − F(a)이다." % I("a", "b"), answer="F(b)", accept=["F(b)"], topic="정적분의 뜻")
    a, b = sorted(r.sample(range(-2, 6), 2))
    return dict(prompt="함수 f(x)의 한 부정적분을 F(x)라 할 때, %s f(x)dx = F(%s) − F(k)이면 k = ( )이다." % (I(a, b), mnum(b)), answer=str(a), accept=acc(a), topic="정적분의 뜻")


def f2(r):
    n = r.choice([1, 2, 3])
    k = r.choice([1, 2, 3]) if n > 1 else r.choice([2, 3, 4, 5, 6])
    m = r.choice([1, 1, 2, 3])
    c = P(*([0] * n + [m * (n + 1)]))          # m(n + 1)x^n → m x^(n+1)
    v = defint(c, 0, k)
    assert v == m * k ** (n + 1); chk(c, 0, k, v)
    return dict(prompt="%s %sdx = ( )" % (I(0, k), pstr(c)), answer=str(v), accept=acc(v), topic="정적분의 계산")


def f3(r):
    while True:
        m, n = r.choice([2, 4, 6, -2, -4]), r.randint(-5, 6)
        a, b = sorted(r.sample(range(-2, 5), 2))
        c = P(n, m)
        v = defint(c, a, b)
        if v != 0 and n != 0:
            break
    chk(c, a, b, v)
    return dict(prompt="%s (%s)dx = ( )" % (I(a, b), pstr(c)), answer=plain(v), accept=acc(v), topic="정적분의 계산")


def f4(r):
    a = r.choice([-3, -2, -1, 1, 2, 3, 4, 5])
    c = P(r.randint(-5, 5), r.randint(1, 5), r.choice([1, 2, 3]))
    assert defint(c, a, a) == 0
    if r.random() < 0.5:
        return dict(prompt="%s (%s)dx = ( )" % (I(a, a), pstr(c)), answer="0", accept=["0"], topic="위끝과 아래끝이 같은 정적분")
    return dict(prompt="위끝과 아래끝이 같으면 정적분의 값은 항상 일정하다. 즉, %s f(x)dx = ( )이다." % I("a", "a"), answer="0", accept=["0"], topic="위끝과 아래끝이 같은 정적분")


def f5(r):
    a, b = sorted(r.sample(range(-3, 7), 2))
    A = r.choice([x for x in range(-9, 13) if x])
    # 검산: 상수함수 f = A/(b − a)
    assert defint(P(F(A, b - a)), b, a) == -A
    return dict(prompt="%s f(x)dx = %s일 때, %s f(x)dx = ( )" % (I(a, b), mnum(A), I(b, a)), answer=str(-A), accept=acc(-A), topic="위끝과 아래끝을 바꾼 정적분")


def f6(r):
    while True:
        a, c, b = sorted(r.sample(range(-3, 8), 3))
        A, B = r.choice([x for x in range(-8, 10) if x]), r.choice([x for x in range(-8, 10) if x])
        if A + B != 0 and A != B:
            break
    kind = r.randrange(2)
    m_, n_ = solve([[F(c * c - a * a, 2), c - a], [F(b * b - c * c, 2), b - c]], [A, B])     # 실제 일차함수로 검산
    f0 = P(n_, m_)
    assert defint(f0, a, c) == A and defint(f0, c, b) == B and defint(f0, a, b) == A + B
    if kind == 0:
        return dict(prompt="%s f(x)dx = %s, %s f(x)dx = %s일 때, %s f(x)dx = ( )" % (I(a, c), mnum(A), I(c, b), mnum(B), I(a, b)),
                    answer=str(A + B), accept=acc(A + B), topic="적분 구간 이어 붙이기")
    return dict(prompt="%s f(x)dx = %s, %s f(x)dx = %s일 때, %s f(x)dx = ( )" % (I(a, b), mnum(A + B), I(a, c), mnum(A), I(c, b)),
                answer=str(B), accept=acc(B), topic="적분 구간 이어 붙이기")


def f7(r):
    while True:
        a, b = sorted(r.sample(range(-2, 6), 2))
        A, B = r.choice([x for x in range(-6, 8) if x]), r.choice([x for x in range(-6, 8) if x])
        p, q = r.choice([2, 3, 4, 5]), r.choice([-3, -2, -1, 1, 2, 3])
        v = p * A + q * B
        if v != 0:
            break
    assert defint(add(sc(P(F(A, b - a)), p), sc(P(F(B, b - a)), q)), a, b) == v
    return dict(prompt="%s f(x)dx = %s, %s g(x)dx = %s일 때, %s {%s}dx = ( )" % (I(a, b), mnum(A), I(a, b), mnum(B), I(a, b), lc((p, "f(x)"), (q, "g(x)"))),
                answer=str(v), accept=acc(v), topic="정적분의 성질(실수배·합·차)")


def f8(r):
    a = r.choice([1, 2, 3, 4])
    c = P(0, r.choice([-5, -3, -2, 1, 2, 3, 4, 5]), 0, r.choice([1, 2, 3, 4, -1, -2]))
    assert defint(c, -a, a) == 0
    return dict(prompt="%s (%s)dx = ( )" % (I(-a, a), pstr(c)), answer="0", accept=["0"], topic="홀수 차수 항만 있는 함수의 정적분")


def f9(r):
    a = r.choice([1, 2, 3])
    k = r.randrange(2)
    if k == 0:
        c = P(r.choice([1, 2, 3, 4, 5]), 0, r.choice([3, 6, 9]))
        assert defint(c, -a, a) == 2 * defint(c, 0, a)
        return dict(prompt="%s (%s)dx = ( ) × %s (%s)dx" % (I(-a, a), pstr(c), I(0, a), pstr(c)), answer="2", accept=["2"], topic="짝수 차수 항만 있는 함수의 정적분")
    c = P(r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -2, 2, 4, 6]), r.choice([3, 6]))
    v = defint(c, -a, a)
    if v == 0:
        return f9(r)
    even = [c[0], F(0), c[2]]
    assert v == 2 * defint(even, 0, a); chk(c, -a, a, v)
    return dict(prompt="%s (%s)dx = ( )" % (I(-a, a), pstr(c)), answer=plain(v), accept=acc(v), topic="−a부터 a까지의 정적분")


def f10(r):
    a = r.choice([-2, -1, 0, 1, 2, 3])
    f = P(r.randint(-5, 5), r.choice([-4, -3, -2, 2, 3, 4]), r.choice([1, 2, 3]))
    k = r.choice([x for x in range(-2, 4) if x != a])
    v = ev(f, k)
    G = add(itg(f), P(-ev(itg(f), a)))               # g(x) = ∫_a^x f(t)dt
    h = F(1, 10 ** 6)
    assert abs(float((ev(G, k + h) - ev(G, k - h)) / (2 * h)) - float(v)) < 1e-6 and ev(G, a) == 0
    return dict(prompt="g(x) = %s (%s)dt일 때, g'(%s) = ( )" % (I(a, "x"), pstr(f, "t"), mnum(k)), answer=plain(v), accept=acc(v), topic="정적분으로 정의된 함수의 미분")


def f11(r):
    a = r.choice([-3, -2, -1, 1, 2, 3, 4])
    if r.random() < 0.5:
        return dict(prompt="g(x) = %s f(t)dt이면 g(%s) = ( )이다." % (I(a, "x"), mnum(a)), answer="0", accept=["0"], topic="정적분으로 정의된 함수의 함숫값")
    return dict(prompt="연속함수 f(x)에 대하여 [[d/dx]]%s f(t)dt = ( )이다. (단, a는 상수)" % I("a", "x"), answer="f(x)", accept=["f(x)"], topic="정적분으로 정의된 함수의 미분")


def f12(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3])
        b = r.randint(-4, 4)
        G = P(-(p * p + b * p), b, 1)             # ∫_p^x f = x^2 + bx + c, c 는 x = p 에서 0 이 되게
        k = r.choice([-2, -1, 0, 1, 2, 3])
        f = der(G)
        v = ev(f, k)
        if v != 0 and G[0] != 0:
            break
    assert ev(G, p) == 0 and defint(f, p, k + 5) == ev(G, k + 5)
    return dict(prompt="다항함수 f(x)가 모든 실수 x에 대하여 %s f(t)dt = %s일 때, f(%s) = ( )" % (I(p, "x"), pstr(G), mnum(k)),
                answer=plain(v), accept=acc(v), topic="정적분을 포함한 등식")


def f13(r):
    f = P(r.randint(-5, 5), r.choice([-3, -2, 2, 3, 4]), r.choice([1, 2, 3]))
    a = r.choice([1, 2, 3, -1])
    v = ev(f, a)
    G = itg(f)
    x = a + F(1, 10 ** 6)
    assert abs(float((ev(G, x) - ev(G, a)) / (x - a)) - float(v)) < 1e-4
    return dict(prompt="f(x) = %s일 때, %s [[1/%s]]%s f(t)dt = ( )" % (pstr(f), LX(a), lin("x", a), I(a, "x")), answer=plain(v), accept=acc(v), topic="정적분으로 정의된 함수의 극한")


def f14(r):
    c = r.choice([1, 2, 3, 4])
    a = c - r.choice([1, 2, 3])
    b = c + r.choice([1, 2, 3])
    g = P(-c, 1)
    v = -defint(g, a, c) + defint(g, c, b)
    assert abs(simpson(lambda x: abs(x - c), a, c, 200) + simpson(lambda x: abs(x - c), c, b, 200) - float(v)) < 1e-9
    return dict(prompt="%s |x − %d|dx = ( )" % (I(a, b), c), answer=plain(v), accept=acc(v), topic="절댓값이 있는 함수의 정적분")


def f15(r):
    while True:
        m = r.choice([2, 3, 4])
        p = r.choice([2, 4, 6, 8, -2, -4, -6])
        k = F(p * m * m, 2) / (1 - m)             # f(x) = px + k, k = ∫_0^m f(t)dt
        f = P(k, p)
        if k.denominator == 1:
            break
    assert defint(f, 0, m) == k
    return dict(prompt="다항함수 f(x)가 모든 실수 x에 대하여 f(x) = %s + %s f(t)dt를 만족시킬 때, %s f(t)dt = ( )" % (pstr(P(0, p)), I(0, m), I(0, m)),
                answer=plain(k), accept=acc(k), topic="정적분이 상수인 등식")


# ------------------------------------------------------------------ 서술형 (각 5점)
def e1(r):
    while True:
        g = P(r.randint(-4, 4), r.choice([-4, -2, 2, 4, 6]), r.choice([-3, 3, 6]))
        a, b = sorted(r.sample(range(-2, 4), 2))
        v = defint(g, a, b)
        if v != 0 and g[0] != 0:
            break
    chk(g, a, b, v)
    G = itg(g)
    return dict(prompt="정적분 %s (%s)dx의 값을 구하시오. (풀이 과정을 쓰시오.)" % (I(a, b), pstr(g)),
                model="%s의 한 부정적분은 F(x) = %s.\n%s (%s)dx = F(%s) − F(%s) = %s − %s = %s." % (
                    pstr(g), pstr(G), I(a, b), pstr(g), mnum(b), mnum(a), num(ev(G, b)), num(ev(G, a)), plain(v)),
                keyPoints=["F(x) = %s" % pstr(G), "F(%s) = %s, F(%s) = %s" % (mnum(b), plain(ev(G, b)), mnum(a), plain(ev(G, a))), "답 %s" % plain(v)],
                rubric=[{"text": "부정적분 %s 구함(적분상수는 없어도 됨)" % pstr(G), "points": 2},
                        {"text": "F(%s) − F(%s) = %s − %s 으로 계산" % (mnum(b), mnum(a), num(ev(G, b)), num(ev(G, a))), "points": 2},
                        {"text": "답 %s" % plain(v), "points": 1}], h=56)


def e2(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3])
        b = r.randint(-4, 4)
        k = r.choice([-1, 0, 1, 2, 3])
        c = -(p * p + b * p)
        G = P(c, b, 1)
        f = der(G)
        v = ev(f, k)
        if c != 0 and v != 0 and b != 0:
            break
    assert ev(G, p) == 0 and defint(f, p, 7) == ev(G, 7)
    rhs = lc((1, "x^2"), (b, "x"), (1, "a"))
    return dict(prompt="다항함수 f(x)가 모든 실수 x에 대하여 %s f(t)dt = %s일 때, 상수 a의 값과 f(%s)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (I(p, "x"), rhs, mnum(k)),
                model="양변에 %s 넣으면 좌변은 0이므로 0 = %s, a = %s.\n양변을 x에 대하여 미분하면 f(x) = %s.\n따라서 f(%s) = %s." % (
                    jo("x = %s" % mnum(p), "를", "을"), lc((p * p + b * p, ""), (1, "a")), plain(c), pstr(f), mnum(k), plain(v)),
                keyPoints=["x = %s 대입 → a = %s" % (mnum(p), plain(c)), "f(x) = %s" % pstr(f), "f(%s) = %s" % (mnum(k), plain(v))],
                rubric=[{"text": "x = %s 을 넣어 좌변이 0임을 이용, a = %s" % (mnum(p), plain(c)), "points": 2},
                        {"text": "양변을 미분하여 f(x) = %s" % pstr(f), "points": 2},
                        {"text": "f(%s) = %s" % (mnum(k), plain(v)), "points": 1}], h=58)


def e3(r):
    while True:
        m = r.choice([1, 2, 3])
        p, q = r.choice([3, 6, -3, -6]), r.choice([-4, -2, 0, 2, 4])
        if m == 1:
            continue
        k = (F(p * m ** 3, 3) + F(q * m * m, 2)) / (1 - m)
        f = P(k, q, p)
        t = r.choice([1, 2, -1])
        v = ev(f, t)
        if k != 0 and k.denominator == 1 and v != 0:
            break
    assert defint(f, 0, m) == k; chk(f, 0, m, k)
    base = pstr(P(0, q, p))
    inner = lc((p, "t^2"), (q, "t"), (1, "k"))
    return dict(prompt="다항함수 f(x)가 모든 실수 x에 대하여 f(x) = %s + %s f(t)dt를 만족시킬 때, f(%s)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (base, I(0, m), mnum(t)),
                model="%s f(t)dt = k (k는 상수)로 놓으면 f(x) = %s + k.\nk = %s (%s)dt = %s이므로 k = %s.\n따라서 f(x) = %s이고 f(%s) = %s." % (
                    I(0, m), base, I(0, m), inner, lc((F(p * m ** 3, 3) + F(q * m * m, 2), ""), (m, "k")), plain(k), pstr(f), mnum(t), plain(v)),
                keyPoints=["정적분을 상수 k로 놓음", "k = %s" % plain(k), "f(x) = %s" % pstr(f), "f(%s) = %s" % (mnum(t), plain(v))],
                rubric=[{"text": "%s f(t)dt = k (상수)로 놓고 f(x) = %s + k 로 나타냄" % (I(0, m), base), "points": 2},
                        {"text": "k = %s (%s)dt 를 계산하여 k = %s" % (I(0, m), inner, plain(k)), "points": 2},
                        {"text": "f(%s) = %s" % (mnum(t), plain(v)), "points": 1}], h=62)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
