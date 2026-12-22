#!/usr/bin/env python3
"""공수2-09 「무리함수」(h2-irrfn, 3차 — 새 단원) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 공통2-함수팀, 2026-12-23).
범위: 무리식의 뜻·실수가 될 조건·분모의 유리화, 무리함수의 정의역·치역, y = √{ax} 와 y = √{a(x − p)} + q 의 그래프·평행이동·대칭이동, 역함수.
정답은 정수·분수로 계산하고 대입(실수 계산)으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from h2fn_lib import *

META = dict(unit="h2-irrfn", tag="공수2-09", title="무리함수", grade="공통수학2")
NZ = lambda lo, hi: [x for x in range(lo, hi + 1) if x != 0]


def irr(r, nz=True):
    """y = s√{al(x − p)} + q — (s, al, p, q)"""
    s = r.choice([1, 1, -1]); al = r.choice([1, 2, 3, 4, 5, -1, -2, -3])
    p = r.choice(NZ(-5, 5)); q = r.choice(NZ(-5, 5))
    return s, al, p, q


def fn(s, al, p, q):
    return "%s%s%s" % ("" if s > 0 else M, sqax(al, -al * p), plus(q))


def facd(s, al, p, q):
    """√{a(x − p)} + q 꼴 표기"""
    return "%s√{%s}%s" % ("" if s > 0 else M, xp(p) if al == 1 else "%s(%s)" % (M if al == -1 else num(al), xp(p)), plus(q))


def ev(s, al, p, q, x):
    v = al * (x - p)
    assert v >= 0
    return q + s * math.sqrt(v)


def f1(r):
    k = r.randrange(5)
    if k == 0:
        return dict(prompt="근호 안에 문자가 있고 유리식으로 나타낼 수 없는 식을 ( )이라 한다.", answer="무리식", accept=[], topic="무리식의 뜻")
    if k == 1:
        return dict(prompt="함수 y = f(x)에서 f(x)가 x에 대한 무리식인 함수를 ( )라 한다.", answer="무리함수", accept=[], topic="무리함수의 뜻")
    if k == 2:
        return dict(prompt="무리식의 값이 실수가 되려면 근호 안의 식의 값이 ( ) 이상이어야 한다.", answer="0", accept=["영"], topic="무리식의 값이 실수가 될 조건")
    if k == 3:
        return dict(prompt="무리함수의 정의역은 근호 안의 식의 값이 ( ) 이상이 되는 실수 전체이다.", answer="0", accept=["영"], topic="무리함수의 정의역")
    return dict(prompt="분모에 근호가 있을 때 분모를 유리식으로 고치는 것을 분모의 ( )라 한다.", answer="유리화", accept=[], topic="분모의 유리화")


def f2(r):
    a = r.choice([1, 2, 3, 4, -1, -2, -3]); p = r.choice(NZ(-6, 6))
    b = -a * p
    ok = lambda x: a * x + b >= 0
    assert ok(F(p)) and ok(F(p) + (1 if a > 0 else -1)) and not ok(F(p) - (F(1, 9) if a > 0 else -F(1, 9)))
    return dict(prompt="무리식 %s의 값이 실수가 되도록 하는 x의 값의 범위는 x %s ( )이다." % (sqax(a, b), "≥" if a > 0 else "≤"), answer=num(p), accept=acc(p),
                topic="무리식의 값이 실수가 될 조건")


def f3(r):
    a = r.randint(-6, 4); b = a + r.randint(2, 8)
    if r.random() < 0.5:
        ints = [x for x in range(-30, 31) if x - a >= 0 and b - x >= 0]
        assert ints[0] == a and ints[-1] == b
        return dict(prompt="%s + %s의 값이 실수가 되도록 하는 x의 값의 범위는 %s ≤ x ≤ ( )이다." % (sq(xp(a)), sq(pf([(-1, "x"), (b, "")])), num(a)),
                    answer=num(b), accept=acc(b), topic="무리식의 값이 실수가 될 조건")
    ints = [x for x in range(-30, 31) if x - a > 0 and b - x >= 0]
    assert ints[0] == a + 1 and ints[-1] == b
    return dict(prompt="[[%s/%s]]의 값이 실수가 되도록 하는 x의 값의 범위는 ( ) < x ≤ %s이다." % (sq(pf([(-1, "x"), (b, "")])), sq(xp(a)), num(b)),
                answer=num(a), accept=acc(a), topic="무리식의 값이 실수가 될 조건")


def f4(r):
    c = r.choice([1, 2, 3, 4, 5])
    A_ = sq(pf([(1, "x"), (c, "")]))
    for x in (2.0, 7.5):
        assert abs((math.sqrt(x + c) + math.sqrt(x)) * (math.sqrt(x + c) - math.sqrt(x)) - c) < 1e-9
    if r.random() < 0.5:
        return dict(prompt="(%s + √{x})(%s − √{x}) = ( )" % (A_, A_), answer=str(c), accept=[], topic="무리식의 계산")
    return dict(prompt="[[%d/%s + √{x}]]의 분모를 유리화하면 %s − ( )이다." % (c, A_, A_), answer="√{x}", accept=["√x", "√(x)", "루트 x", "루트x"], topic="분모의 유리화")


def f5(r):
    while True:
        a = r.choice([2, 3, 5, 6, 7, 10, 11]); b = r.choice([1, 2, 3, 4, 5, 6, 7])
        if a > b and isqrt(b) ** 2 != b:
            break
    d = a - b
    assert abs(d / (math.sqrt(a) + math.sqrt(b)) - (math.sqrt(a) - math.sqrt(b))) < 1e-9
    if r.random() < 0.5:
        return dict(prompt="[[%d/√{%d} + √{%d}]]의 분모를 유리화하면 √{%d} − ( )이다." % (d, a, b, a), answer="√{%d}" % b, accept=["√%d" % b, "루트 %d" % b, "루트%d" % b], topic="분모의 유리화")
    return dict(prompt="[[%d/√{%d} − √{%d}]]의 분모를 유리화하면 √{%d} + ( )이다." % (d, a, b, a), answer="√{%d}" % b, accept=["√%d" % b, "루트 %d" % b, "루트%d" % b], topic="분모의 유리화")


def f6(r):
    s, al, p, q = irr(r)
    ev(s, al, p, q, p); ev(s, al, p, q, p + (1 if al > 0 else -1))
    return dict(prompt="무리함수 y = %s의 정의역은 {x | x %s ( )}이다." % (fn(s, al, p, q), "≥" if al > 0 else "≤"), answer=num(p), accept=acc(p), topic="무리함수의 정의역")


def f7(r):
    s, al, p, q = irr(r)
    vals = [ev(s, al, p, q, p + F(i, 3) / al) for i in range(0, 30)]
    assert (min(vals) if s > 0 else max(vals)) == q
    return dict(prompt="무리함수 y = %s의 치역은 {y | y %s ( )}이다." % (fn(s, al, p, q), "≥" if s > 0 else "≤"), answer=num(q), accept=acc(q), topic="무리함수의 치역")


def f8(r):
    s = r.choice([1, -1]); a = r.choice(NZ(-6, 6))
    x = F(1) if a > 0 else F(-1)
    Q = quad_of(x, s * math.sqrt(a * x))
    assert Q == {(1, True): 1, (1, False): 2, (-1, True): 4, (-1, False): 3}[(s, a > 0)]
    return dict(prompt="무리함수 y = %s%s의 그래프는 원점과 제( )사분면을 지난다." % ("" if s > 0 else M, sqax(a, 0)), answer=str(Q), accept=["제%d" % Q, "제%d사분면" % Q], topic="y = ±√{ax}의 그래프")


def f9(r):
    a = r.choice(NZ(-6, 6))
    kind = r.choice(["x축", "y축", "원점"])
    s2, a2 = (-1, a) if kind == "x축" else (1, -a) if kind == "y축" else (-1, -a)
    for t in (F(0), F(2), F(7, 3)):
        x0, y0 = t * t / a, t
        x1, y1 = (x0, -y0) if kind == "x축" else (-x0, y0) if kind == "y축" else (-x0, -y0)
        assert a2 * x1 == y1 * y1 and s2 * y1 >= 0
    ans = "%s%s" % ("" if s2 > 0 else M, sqax(a2, 0))
    flat = ans.replace("{", "").replace("}", "")
    return dict(prompt="y = %s의 그래프를 %s에 대하여 대칭이동한 그래프의 식은 y = ( )이다." % (sqax(a, 0), kind), answer=ans,
                accept=[ans, flat, ans.replace("−", "-"), flat.replace("−", "-"), ans.replace("{", "(").replace("}", ")")], topic="무리함수의 그래프의 대칭이동")


def f10(r):
    s, al, p, q = irr(r)
    base = "%s%s" % ("" if s > 0 else M, sqax(al, 0))
    if r.random() < 0.5:
        return dict(prompt="y = %s의 그래프는 y = %s의 그래프를 x축의 방향으로 ( )만큼, y축의 방향으로 %s만큼 평행이동한 것이다." % (facd(s, al, p, q), base, num(q)),
                    answer=num(p), accept=acc(p), topic="무리함수의 그래프의 평행이동")
    return dict(prompt="y = %s의 그래프는 y = %s의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 ( )만큼 평행이동한 것이다." % (facd(s, al, p, q), base, num(p)),
                answer=num(q), accept=acc(q), topic="무리함수의 그래프의 평행이동")


def f11(r):
    while True:
        s, al, p, q = irr(r)
        if abs(al) != 1:
            break
    for x in (p, p + F(3, al), p + F(8, al)):
        assert al * x - al * p == al * (x - p)
    ans = xp(p)
    return dict(prompt="%s에서 근호 안의 식 %s를 인수분해하면 %s( )이다." % ("y = " + fn(s, al, p, q), pf([(al, "x"), (-al * p, "")]), num(al)),
                answer=ans, accept=variants(ans) + ["(%s)" % ans], topic="y = √{a(x − p)} + q 꼴로 변형")


def f12(r):
    while True:
        s, al, p, q = irr(r)
        g = {1: 1, 2: 2, 3: 3, 4: 2, 5: 5}[abs(al)]
        t = g * r.choice([1, 2])
        u = p + t * t // al
        if t * t % al == 0 and abs(u) <= 20:
            break
    v = q + s * t
    assert abs(ev(s, al, p, q, u) - v) < 1e-9 and al * (u - p) == t * t
    return dict(prompt="함수 f(x) = %s에 대하여 f(%s) = ( )이다." % (fn(s, al, p, q), num(u)), answer=num(v), accept=acc(v), topic="무리함수의 함숫값")


def f13(r):
    while True:
        u = r.choice(NZ(-6, 6)); t = r.choice([1, 2, 3, 4, 5, 6])
        if (t * t) % u == 0:
            break
    a = t * t // u
    assert a * u == t * t
    return dict(prompt="무리함수 y = √{ax}의 그래프가 점 (%s, %d)를 지날 때, 상수 a = ( )이다." % (num(u), t), answer=num(a), accept=acc(a), topic="y = √{ax}의 그래프")


def f14(r):
    p = r.choice(NZ(-6, 6)); q = r.choice(NZ(-6, 6))
    for t in range(0, 6):
        x = p + t * t; y = q + t
        assert (y - q) ** 2 + p == x and y >= q
    body = "(%s)^2%s" % (pf([(1, "x"), (-q, "")]), plus(p))
    if r.random() < 0.5:
        return dict(prompt="함수 y = %s%s의 역함수는 y = %s (x ≥ ( ))이다." % (sq(xp(p)), plus(q), body), answer=num(q), accept=acc(q), topic="무리함수의 역함수")
    return dict(prompt="함수 y = %s%s의 역함수의 정의역은 {x | x ≥ ( )}이다." % (sq(xp(p)), plus(q)), answer=num(q), accept=acc(q), topic="무리함수의 역함수")


def f15(r):
    while True:
        s, al, p, q = irr(r)
        g = {1: 1, 2: 2, 3: 3, 4: 2, 5: 5}[abs(al)]
        j1, j2 = sorted(r.sample([0, 1, 2, 3], 2))
        t1, t2 = g * j1, g * j2
        xa, xb = p + t1 * t1 // al, p + t2 * t2 // al
        if max(abs(xa), abs(xb)) <= 25:
            break
    x1, x2 = min(xa, xb), max(xa, xb)
    vals = [ev(s, al, p, q, x1 + (x2 - x1) * i / 300) for i in range(301)]
    hi_, lo_ = max(q + s * t1, q + s * t2), min(q + s * t1, q + s * t2)
    assert abs(max(vals) - hi_) < 1e-9 and abs(min(vals) - lo_) < 1e-9
    mx = r.random() < 0.5
    return dict(prompt="%s ≤ x ≤ %s에서 함수 y = %s의 %s은 ( )이다." % (num(x1), num(x2), fn(s, al, p, q), "최댓값" if mx else "최솟값"),
                answer=num(hi_ if mx else lo_), accept=acc(hi_ if mx else lo_), topic="무리함수의 최대·최소")


# ------------------------------------------------------------------ 서술형
def e1(r):
    c = r.choice([1, 2, 3, 4, 5, 6]); plusform = r.random() < 0.5
    A_, B_ = sq(pf([(1, "x"), (c, "")])), "√{x}"
    for x in (1.0, 6.5, 12.0):
        u, v = 1 / (math.sqrt(x + c) + math.sqrt(x)), 1 / (math.sqrt(x + c) - math.sqrt(x))
        assert abs(u + v - 2 * math.sqrt(x + c) / c) < 1e-9 and abs(v - u - 2 * math.sqrt(x) / c) < 1e-9
    R_ = A_ if plusform else B_          # 더하면 2√{x + c}/c, (둘째 − 첫째)는 2√{x}/c
    ans = "2%s" % R_ if c == 1 else R_ if c == 2 else "[[2%s/%d]]" % (R_, c)
    d1 = "%s − %s" % (A_, B_) if c == 1 else "[[%s − %s/%d]]" % (A_, B_, c)
    d2 = "%s + %s" % (A_, B_) if c == 1 else "[[%s + %s/%d]]" % (A_, B_, c)
    t1, t2 = "[[1/%s + %s]]" % (A_, B_), "[[1/%s − %s]]" % (A_, B_)
    expr = "%s + %s" % (t1, t2) if plusform else "%s − %s" % (t2, t1)
    return dict(prompt="%s을 간단히 하시오. (단, x > 0) (풀이 과정을 쓰시오.)" % expr,
                model="(%s + %s)(%s − %s) = (x + %d) − x = %d이므로 각 분모를 유리화하면\n%s = %s, %s = %s\n따라서 %s = %s." % (
                    A_, B_, A_, B_, c, c, t1, d1, t2, d2, expr, ans),
                keyPoints=["분모의 유리화", "%s = %s" % (t1, d1), "%s = %s" % (t2, d2), "답 %s" % ans],
                rubric=[{"text": "%s = %s (분모의 유리화)" % (t1, d1), "points": 2}, {"text": "%s = %s (분모의 유리화)" % (t2, d2), "points": 2},
                        {"text": "두 식을 계산하여 %s" % ans, "points": 1}], h=58)


def e2(r):
    while True:
        s, al, p, q = irr(r)
        if abs(al) != 1:
            break
    base = "%s%s" % ("" if s > 0 else M, sqax(al, 0))
    dom = "≥" if al > 0 else "≤"; ran = "≥" if s > 0 else "≤"
    pts = [(p + F(i, 5) ** 2 / al, q + s * F(i, 5)) for i in range(0, 40)]
    assert all((x >= p) if al > 0 else (x <= p) for x, _ in pts) and all((y >= q) if s > 0 else (y <= q) for _, y in pts)
    return dict(prompt="무리함수 y = %s의 그래프는 y = %s의 그래프를 어떻게 평행이동한 것인지 설명하고, 정의역과 치역을 구하시오. (풀이 과정을 쓰시오.)" % (fn(s, al, p, q), base),
                model="y = %s = %s이므로 y = %s의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 것이다.\n근호 안의 식 %s ≥ 0에서 정의역은 {x | x %s %s}.\n%s %s 0이므로 치역은 {y | y %s %s}." % (
                    fn(s, al, p, q), facd(s, al, p, q), base, num(p), num(q), pf([(al, "x"), (-al * p, "")]), dom, num(p), "%s%s" % ("" if s > 0 else M, sqax(al, -al * p)), ran, ran, num(q)),
                keyPoints=["y = %s" % facd(s, al, p, q), "x축 방향 %s, y축 방향 %s" % (num(p), num(q)), "정의역 x %s %s" % (dom, num(p)), "치역 y %s %s" % (ran, num(q))],
                rubric=[{"text": "y = %s 꼴로 변형" % facd(s, al, p, q), "points": 1}, {"text": "x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동" % (num(p), num(q)), "points": 2},
                        {"text": "정의역 {x | x %s %s}" % (dom, num(p)), "points": 1}, {"text": "치역 {y | y %s %s}" % (ran, num(q)), "points": 1}], h=58)


def e3(r):
    a = r.choice([1, 1, 2, 3, 4]); p = r.choice(NZ(-5, 5)); q = r.choice(NZ(-5, 5))
    for t in (F(0), F(1), F(5, 2), F(4)):
        x = p + t * t / a; y = q + t
        assert (y - q) ** 2 / a + p == x and y >= q
    f_ = "%s%s" % (sqax(a, -a * p), plus(q))
    sqr = "(%s)^2" % pf([(1, "x"), (-q, "")])
    inv = "%s%s%s" % ("" if a == 1 else "[[1/%d]]" % a, sqr, plus(p))
    sqy = "(%s)^2" % pf([(1, "y"), (-q, "")])
    return dict(prompt="함수 f(x) = %s의 역함수 f^(−1)(x)를 구하고, 그 정의역을 쓰시오. (풀이 과정을 쓰시오.)" % f_,
                model="%s ≥ 0이므로 f의 치역은 {y | y ≥ %s}이고, 이것이 역함수의 정의역이다.\ny = %s에서 %s = %s. 양변을 제곱하면 %s = %s이므로 x = %s%s%s.\nx와 y를 서로 바꾸면 f^(−1)(x) = %s (x ≥ %s)." % (
                    sqax(a, -a * p), num(q), f_, pf([(1, "y"), (-q, "")]), sqax(a, -a * p), sqy, pf([(a, "x"), (-a * p, "")]), "" if a == 1 else "[[1/%d]]" % a, sqy, plus(p), inv, num(q)),
                keyPoints=["f의 치역 y ≥ %s → 역함수의 정의역" % num(q), "%s = %s" % (sqy, pf([(a, "x"), (-a * p, "")])), "f^(−1)(x) = %s (x ≥ %s)" % (inv, num(q))],
                rubric=[{"text": "y − (상수) = √{ } 꼴로 고쳐 양변을 제곱: %s = %s" % (sqy, pf([(a, "x"), (-a * p, "")])), "points": 2},
                        {"text": "x에 대하여 풀고 x와 y를 바꾸어 f^(−1)(x) = %s" % inv, "points": 2},
                        {"text": "역함수의 정의역 x ≥ %s (f의 치역)" % num(q), "points": 1}], h=62)


if __name__ == "__main__":
    run_concept(META, [J(g) for g in (f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15)], [J(g) for g in (e1, e2, e3)])
