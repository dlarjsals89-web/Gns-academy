#!/usr/bin/env python3
"""공수2-07 「유리함수」(h2-ratfn, 3차 — 좁아진 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 공통2-함수팀, 2026-12-23).
범위: 유리식의 뜻과 계산(약분·통분·부분분수), 유리함수의 정의역·치역, y = k/x 와 y = k/(x − p) + q 의 그래프·점근선·평행이동·대칭, 역함수.
무리식·무리함수는 넣지 않는다. 정답은 Fraction 으로 계산하고 대입으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from h2fn_lib import *

META = dict(unit="h2-ratfn", tag="공수2-07", title="유리함수", grade="공통수학2")
NZ = lambda lo, hi: [x for x in range(lo, hi + 1) if x != 0]
TEST = (F(7), F(-11, 3), F(13, 5), F(-9, 2))


def std_fn(r):
    """y = K/(x − p) + q = (ax + b)/(x + c): a = q, c = −p, b = K − pq (K ≠ 0)"""
    while True:
        K = r.choice(NZ(-8, 8)); p = r.choice(NZ(-5, 5)); q = r.choice(NZ(-5, 5))
        a, c, b = q, -p, K - p * q
        if b != 0 and p != q:
            break
    for x in TEST:
        assert F(K) / (x - p) + q == F(a * x + b) / (x + c)
    return K, p, q, a, b, c


def f1(r):
    k = r.randrange(6)
    if k == 3:
        return dict(prompt="곡선이 어떤 직선에 한없이 가까워질 때, 이 직선을 그 곡선의 ( )이라 한다.", answer="점근선", accept=[], topic="점근선의 뜻")
    if k == 4:
        return dict(prompt="유리함수 y = f(x)에서 f(x)가 x에 대한 다항식일 때, 이 함수를 ( )라 한다.", answer="다항함수", accept=[], topic="유리함수의 뜻")
    if k == 5:
        return dict(prompt="유리함수의 정의역이 주어지지 않으면 분모가 ( )이 아닌 실수 전체를 정의역으로 한다.", answer="0", accept=["영"], topic="유리함수의 정의역")
    if k == 0:
        return dict(prompt="두 다항식 A, B (B ≠ 0)에 대하여 [[A/B]] 꼴로 나타낸 식을 ( )이라 한다.", answer="유리식", accept=[], topic="유리식의 뜻")
    if k == 1:
        return dict(prompt="유리식 중에서 다항식이 아닌 식을 ( )이라 한다.", answer="분수식", accept=[], topic="유리식의 뜻")
    return dict(prompt="함수 y = f(x)에서 f(x)가 x에 대한 유리식인 함수를 ( )라 한다.", answer="유리함수", accept=[], topic="유리함수의 뜻")


def f2(r):
    a, b = r.sample(NZ(-6, 6), 2)
    top = pmul([-a, 1], [-b, 1])
    for x in TEST:
        assert pev(top, x) / (x - a) == x - b
    ans = xp(b)
    return dict(prompt="유리식 [[%s/%s]]를 약분하면 ( )이다. (단, x ≠ %s)" % (pstr(top), xp(a), num(a)), answer=ans, accept=variants(ans), topic="유리식의 약분")


def f3(r):
    a, b = r.sample(NZ(-5, 5), 2)
    sgn_ = r.choice([1, -1])
    top = [b + sgn_ * a, 1 + sgn_]           # (x + b) ± (x + a)
    for x in TEST:
        assert 1 / (x + a) + sgn_ / (x + b) == pev(top, x) / ((x + a) * (x + b))
    ans = pstr(top)
    return dict(prompt="[[1/%s]] %s [[1/%s]]을 분모 (%s)(%s)로 통분하여 계산하면 분자는 ( )이다." % (xp(-a), "+" if sgn_ > 0 else M, xp(-b), xp(-a), xp(-b)), answer=ans, accept=variants(ans), topic="유리식의 덧셈과 뺄셈")


def f4(r):
    if r.random() < 0.5:
        d = r.choice([2, 3, 4, 5, 6, 7, 8, 9])
        for x in TEST:
            assert 1 / (x * (x + d)) == F(1, d) * (1 / x - 1 / (x + d))
        return dict(prompt="[[1/x(x + %d)]] = k([[1/x]] − [[1/x + %d]])이 항등식일 때, 상수 k = ( )이다." % (d, d), answer=plain(F(1, d)), accept=acc(F(1, d)), topic="부분분수로의 변형")
    a = r.choice([1, 2, 3, 4]); d = r.choice([2, 3, 4, 5, 6])
    b = a + d
    for x in TEST:
        assert 1 / ((x + a) * (x + b)) == F(1, d) * (1 / (x + a) - 1 / (x + b))
    return dict(prompt="[[1/(x + %d)(x + %d)]] = k([[1/x + %d]] − [[1/x + %d]])이 항등식일 때, 상수 k = ( )이다." % (a, b, a, b), answer=plain(F(1, d)), accept=acc(F(1, d)), topic="부분분수로의 변형")


def f5(r):
    K, p, q, a, b, c = std_fn(r)
    if r.random() < 0.5:
        return dict(prompt="유리함수 y = %s의 정의역은 {x | x ≠ ( )인 실수}이다." % rat(a, b, c), answer=num(p), accept=acc(p), topic="유리함수의 정의역")
    return dict(prompt="유리함수 y = %s%s의 정의역은 {x | x ≠ ( )인 실수}이다." % (kfr(K, xp(p)), plus(q)), answer=num(p), accept=acc(p), topic="유리함수의 정의역")


def f6(r):
    k = r.choice(NZ(-9, 9))
    Q = {quad_of(x, F(k) / x) for x in (F(1, 3), F(5), F(-1, 3), F(-5))}
    ans = "1, 3" if k > 0 else "2, 4"
    assert Q == ({1, 3} if k > 0 else {2, 4})
    if r.random() < 0.5:
        return dict(prompt="유리함수 y = %s의 그래프는 제( )사분면에 있다." % kfr(k, "x"), answer=ans, accept=[ans.replace(" ", ""), ans.replace(",", "과" if k > 0 else "와")], topic="y = k/x의 그래프")
    return dict(prompt="유리함수 y = [[k/x]] (k ≠ 0)의 그래프는 k %s 0이면 제( )사분면에 있다." % (">" if k > 0 else "<"), answer=ans,
                accept=[ans.replace(" ", ""), ans.replace(",", "과" if k > 0 else "와")], topic="y = k/x의 그래프")


def f7(r):
    K, p, q, a, b, c = std_fn(r)
    fn = "%s%s" % (kfr(K, xp(p)), plus(q))
    if r.random() < 0.5:
        return dict(prompt="유리함수 y = %s의 그래프의 점근선의 방정식은 x = ( ), y = %s이다." % (fn, num(q)), answer=num(p), accept=acc(p), topic="유리함수의 점근선")
    return dict(prompt="유리함수 y = %s의 그래프의 점근선의 방정식은 x = %s, y = ( )이다." % (fn, num(p)), answer=num(q), accept=acc(q), topic="유리함수의 점근선")


def f8(r):
    K, p, q, a, b, c = std_fn(r)
    if r.random() < 0.5:
        return dict(prompt="유리함수 y = %s의 그래프의 점근선의 방정식은 x = %s, y = ( )이다." % (rat(a, b, c), num(p)), answer=num(q), accept=acc(q), topic="y = (ax + b)/(x + c)의 점근선")
    return dict(prompt="유리함수 y = %s의 그래프의 점근선의 방정식은 x = ( ), y = %s이다." % (rat(a, b, c), num(q)), answer=num(p), accept=acc(p), topic="y = (ax + b)/(x + c)의 점근선")


def f9(r):
    K, p, q, a, b, c = std_fn(r)
    return dict(prompt="%s = [[k/%s]]%s가 x에 대한 항등식일 때, 상수 k = ( )이다." % (rat(a, b, c), xp(p), plus(q)), answer=num(K), accept=acc(K), topic="y = k/(x − p) + q 꼴로 변형")


def f10(r):
    K, p, q, a, b, c = std_fn(r)
    fn = "%s%s" % (kfr(K, xp(p)), plus(q))
    if r.random() < 0.5:
        return dict(prompt="y = %s의 그래프는 y = %s의 그래프를 x축의 방향으로 ( )만큼, y축의 방향으로 %s만큼 평행이동한 것이다." % (fn, kfr(K, "x"), num(q)),
                    answer=num(p), accept=acc(p), topic="유리함수의 그래프의 평행이동")
    return dict(prompt="y = %s의 그래프는 y = %s의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 ( )만큼 평행이동한 것이다." % (fn, kfr(K, "x"), num(p)),
                answer=num(q), accept=acc(q), topic="유리함수의 그래프의 평행이동")


def f11(r):
    K, p, q, a, b, c = std_fn(r)
    f = lambda x: F(K) / (x - p) + q
    assert all(f(p + t) + f(p - t) == 2 * q for t in (1, F(2, 3), 5))
    fn = ("%s%s" % (kfr(K, xp(p)), plus(q))) if r.random() < 0.5 else rat(a, b, c)
    ans = "(%s, %s)" % (num(p), num(q))
    return dict(prompt="유리함수 y = %s의 그래프는 두 점근선의 교점인 점 ( )에 대하여 대칭이다." % fn, answer=ans,
                accept=[ans, ans.replace(" ", ""), "%s, %s" % (num(p), num(q)), ans.replace("−", "-")], topic="유리함수의 그래프의 대칭")


def f12(r):
    K, p, q, a, b, c = std_fn(r)
    up = r.random() < 0.5
    f = lambda x: F(K) / (x - p) + q
    if up:
        m = q - p
        for x in (F(9), F(-7, 2)):
            assert f(f(x) - m) == x + m
        ans = pf([(1, "x"), (m, "")])
    else:
        n = p + q
        for x in (F(9), F(-7, 2)):
            assert f(n - f(x)) == n - x
        ans = pf([(-1, "x"), (n, "")])
    return dict(prompt="유리함수 y = %s%s의 그래프는 기울기가 %s인 직선 y = ( )에 대하여 대칭이다." % (kfr(K, xp(p)), plus(q), "1" if up else "−1"),
                answer=ans, accept=variants(ans) + ["y = " + ans], topic="유리함수의 그래프의 대칭")


def f13(r):
    K, p, q, a, b, c = std_fn(r)
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="유리함수 y = %s의 치역은 {y | y ≠ ( )인 실수}이다." % rat(a, b, c), answer=num(q), accept=acc(q), topic="유리함수의 치역")
    f = lambda x: F(K) / (x - p) + q
    inc = f(p + 1) < f(p + 2)
    assert inc == (K < 0) and (f(p - 2) < f(p - 1)) == inc
    side = "x > %s" % num(p) if k == 1 else "x < %s" % num(p)
    return dict(prompt="y = %s%s은 %s에서 x의 값이 증가하면 y의 값은 ( )한다." % (kfr(K, xp(p)), plus(q), side),
                answer="증가" if inc else "감소", accept=[], topic="유리함수의 증가와 감소")


def f14(r):
    K, p, q, a, b, c = std_fn(r)
    f = lambda x: F(a * x + b) / (x + c)
    g = lambda y: F(-c * y + b) / (y - a)
    assert all(g(f(F(t))) == t for t in range(-7, 8) if t != -c)
    if r.random() < 0.5:
        return dict(prompt="함수 f(x) = %s의 역함수는 f^(−1)(x) = [[%s/( )]]이다." % (rat(a, b, c), pf([(-c, "x"), (b, "")])),
                    answer=xp(a), accept=variants(xp(a)), topic="유리함수의 역함수")
    return dict(prompt="함수 y = %s의 역함수의 그래프의 점근선의 방정식은 x = ( ), y = %s이다." % (rat(a, b, c), num(-c)),
                answer=num(a), accept=acc(a), topic="유리함수의 역함수")


def f15(r):
    K, p, q, a, b, c = std_fn(r)
    if r.random() < 0.5:
        v = F(b, c)
        assert F(a * 0 + b) / (0 + c) == v
        return dict(prompt="유리함수 y = %s의 그래프의 y절편은 ( )이다." % rat(a, b, c), answer=num(v), accept=acc(v), topic="유리함수의 그래프의 절편")
    v = F(-b, a)
    assert a * v + b == 0 and v != -c
    return dict(prompt="유리함수 y = %s의 그래프의 x절편은 ( )이다." % rat(a, b, c), answer=num(v), accept=acc(v), topic="유리함수의 그래프의 절편")


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        a, b = r.sample(NZ(-5, 5), 2)
        A = r.choice([1, 2, 3]); B = r.choice([1, 2, 3, -1, -2])
        top = [A * b + B * a, A + B]
        if A + B != 0 and top[0] != 0 and -top[0] != (A + B) * a and -top[0] != (A + B) * b:
            break
    for x in TEST:
        assert F(A) / (x + a) + F(B) / (x + b) == pev(top, x) / ((x + a) * (x + b))
    t1 = "[[%d/%s]]" % (A, xp(-a)); t2 = "[[%d/%s]]" % (abs(B), xp(-b))
    expr = "%s %s %s" % (t1, "+" if B > 0 else M, t2)
    den = "(%s)(%s)" % (xp(-a), xp(-b))
    n1 = "%s(%s)" % ("" if A == 1 else A, xp(-b)); n2 = "%s(%s)" % ("" if abs(B) == 1 else abs(B), xp(-a))
    ans = "[[%s/%s]]" % (pstr(top), den)
    return dict(prompt="%s를 계산하여 하나의 유리식으로 나타내시오. (풀이 과정을 쓰시오.)" % expr,
                model="분모를 %s로 통분하면\n%s = [[%s %s %s/%s]]\n분자를 정리하면 %s이므로 답은 %s." % (den, expr, n1, "+" if B > 0 else M, n2, den, pstr(top), ans),
                keyPoints=["공통분모 %s" % den, "분자 %s %s %s" % (n1, "+" if B > 0 else M, n2), "답 %s" % ans],
                rubric=[{"text": "분모를 %s로 통분" % den, "points": 2}, {"text": "분자를 %s %s %s로 세움" % (n1, "+" if B > 0 else M, n2), "points": 1},
                        {"text": "분자를 정리하여 %s" % ans, "points": 2}], h=58)


def e2(r):
    K, p, q, a, b, c = std_fn(r)
    fn = rat(a, b, c)
    std = "%s%s" % (kfr(K, xp(p)), plus(q))
    mid = "[[%s(%s) %s/%s]]" % ("" if a == 1 else M if a == -1 else num(a), xp(p), ("+ %d" % K) if K > 0 else "%s %d" % (M, -K), xp(p))
    return dict(prompt="유리함수 y = %s를 y = [[k/x − p]] + q 꼴로 나타내고, 그래프의 점근선의 방정식과 정의역, 치역을 구하시오. (풀이 과정을 쓰시오.)" % fn,
                model="y = %s = %s = %s\n따라서 점근선의 방정식은 x = %s, y = %s이다.\n정의역은 {x | x ≠ %s인 실수}, 치역은 {y | y ≠ %s인 실수}이다." % (fn, mid, std, num(p), num(q), num(p), num(q)),
                keyPoints=["y = %s" % std, "점근선 x = %s, y = %s" % (num(p), num(q)), "정의역 x ≠ %s, 치역 y ≠ %s" % (num(p), num(q))],
                rubric=[{"text": "y = %s 꼴로 변형" % std, "points": 2}, {"text": "점근선의 방정식 x = %s, y = %s" % (num(p), num(q)), "points": 2},
                        {"text": "정의역 {x | x ≠ %s인 실수}, 치역 {y | y ≠ %s인 실수}" % (num(p), num(q)), "points": 1}], h=58)


def e3(r):
    K, p, q, a, b, c = std_fn(r)
    f = lambda x: F(a * x + b) / (x + c)
    g = lambda y: F(-c * y + b) / (y - a)
    assert all(g(f(F(t))) == t for t in range(-7, 8) if t != -c) and all(f(g(F(t))) == t for t in range(-7, 8) if t != a)
    fn = rat(a, b, c)
    inv = "[[%s/%s]]" % (pf([(-c, "x"), (b, "")]), xp(a))
    invy = "[[%s/%s]]" % (pf([(-c, "y"), (b, "")]), pf([(1, "y"), (-a, "")]))
    return dict(prompt="함수 f(x) = %s의 역함수 f^(−1)(x)를 구하시오. (풀이 과정을 쓰시오.)" % fn,
                model="y = %s로 놓고 x에 대하여 푼다.\ny(%s) = %s에서 xy %s = %s, 즉 (%s)x = %s이므로 x = %s.\nx와 y를 서로 바꾸면 y = %s. 따라서 f^(−1)(x) = %s." % (
                    fn, pf([(1, "x"), (c, "")]), pf([(a, "x"), (b, "")]), ("+ %sy" % ("" if c == 1 else c)) if c > 0 else "%s %sy" % (M, "" if c == -1 else -c), pf([(a, "x"), (b, "")]),
                    pf([(1, "y"), (-a, "")]), pf([(-c, "y"), (b, "")]), invy, inv, inv),
                keyPoints=["y(%s) = %s" % (pf([(1, "x"), (c, "")]), pf([(a, "x"), (b, "")])), "x = %s" % invy, "f^(−1)(x) = %s" % inv],
                rubric=[{"text": "y = f(x)에서 분모를 없애고 x에 대하여 정리: (%s)x = %s" % (pf([(1, "y"), (-a, "")]), pf([(-c, "y"), (b, "")])), "points": 2},
                        {"text": "x = %s" % invy, "points": 1}, {"text": "x와 y를 바꾸어 f^(−1)(x) = %s" % inv, "points": 2}], h=62)


if __name__ == "__main__":
    run_concept(META, [J(g) for g in (f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15)], [J(g) for g in (e1, e2, e3)])
