#!/usr/bin/env python3
"""미적2-04 「도함수의 활용」(c2-diffapp) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 담당, 2026-12-20).
범위(2022 개정 미적분Ⅱ [12미적Ⅱ-02-08~11]): 여러 가지 곡선의 접선의 방정식, 함수의 증가·감소와 극값, 이계도함수와 곡선의 오목·볼록·변곡점,
방정식·부등식에의 활용(xe^x, ln x/x 꼴 실근의 개수), 속도와 가속도(수직선·평면 위의 운동). 정답은 sympy 로 계산·검산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c2app_lib import line, line_acc, X, T, E, R, show, pl, acc, val, near, N, co, poly, ex, jo, M

META = dict(unit="c2-diffapp", tag="기하미적2-07", title="도함수의 활용", grade="기하·미적분2")


def tangent(f, x0):
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    n = sp.simplify(f.subs(X, x0) - m * x0)
    return m, n


def line_ans(m, n):
    e = m * X + n
    return show(e), [pl(e), show(e), "y = " + pl(e), "y=" + pl(e).replace(" ", ""), pl(e).replace(" ", "")]


# ------------------------------------------------------------------ 빈칸
def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="곡선 y = f(x) 위의 점 (a, f(a))에서의 접선의 방정식은 y − f(a) = ( )(x − a)이다.", answer="f'(a)", accept=["f '(a)"], topic="접선의 방정식")
    if k == 1:
        return dict(prompt="곡선 y = f(x) 위의 점 (a, f(a))를 지나고 이 점에서의 접선에 수직인 직선의 기울기는 ( )이다. (단, f'(a) ≠ 0)",
                    answer="-1/f'(a)", accept=["−1/f'(a)", "−[[1/f'(a)]]", "-[[1/f'(a)]]"], topic="접선에 수직인 직선")
    return dict(prompt="매개변수 t로 나타낸 곡선 x = f(t), y = g(t) 위의 t = a인 점에서의 접선의 기울기는 ( )이다. (단, f'(a) ≠ 0)",
                answer="g'(a)/f'(a)", accept=["[[g'(a)/f'(a)]]"], topic="매개변수로 나타낸 곡선의 접선")


def f2(r):
    k = r.choice([1, 2, 3, -1, -2, 4])
    a = r.choice([1, 2, 3, -1, -2])
    cands = [
        (sp.exp(k * X), "e^%s" % ("x" if k == 1 else "(%s)" % co(k)), 0),
        (sp.log(abs(k) * X + 1), "ln(%s + 1)" % co(abs(k)), 0),
        (sp.sin(abs(k) * X), "sin %s" % co(abs(k)), 0),
        (sp.log(X), "ln x", 1),
        (sp.log(X), "ln x", E),
        (X * sp.exp(X), "xe^x", 0),
        (sp.exp(X - a), ex(1, q=-a), a),
        (X * sp.log(X), "x ln x", r.choice([1, E])),
        (sp.exp(X), "e^x", 1),
    ]
    f, txt, x0 = r.choice(cands)
    m, n = tangent(f, x0)
    a_acc = line_acc(m, n) + [line(m, n, True), line(m, n)]
    # 수치 검산
    h = 1e-6
    assert near((val(f.subs(X, x0 + h)) - val(f.subs(X, x0 - h))) / (2 * h), val(m), 1e-6)
    return dict(prompt="곡선 y = %s 위의 x = %s인 점에서의 접선의 방정식은 y = ( )이다." % (txt, show(x0)), answer=line(m, n, True), accept=a_acc, topic="접선의 방정식")


def f3(r):
    k = r.randrange(3)
    if k == 0:
        c = r.choice([2, 3, 4, 5, R(1, 2), R(1, 3)])
        ans = 1 / sp.Rational(c) if False else sp.Rational(c)
        slope = 1 / sp.Rational(c)
        assert sp.diff(sp.log(X), X).subs(X, ans) == slope
        return dict(prompt="곡선 y = ln x에 접하고 기울기가 %s인 직선의 접점의 x좌표는 ( )이다." % show(slope), answer=pl(ans), accept=acc(ans), topic="기울기가 주어진 접선")
    if k == 1:
        n = r.choice([1, 2, 3, -1, -2])
        slope = sp.exp(n)
        return dict(prompt="곡선 y = e^x에 접하고 기울기가 %s인 직선의 접점의 x좌표는 ( )이다." % show(slope), answer=str(n), accept=[N(n)], topic="기울기가 주어진 접선")
    n = r.choice([1, 2, 3, 0, -1])
    slope = n + 1
    ans = sp.exp(n)
    assert sp.simplify(sp.diff(X * sp.log(X), X).subs(X, ans) - slope) == 0
    return dict(prompt="곡선 y = x ln x에 접하고 기울기가 %s인 직선의 접점의 x좌표는 ( )이다." % N(slope), answer=pl(ans), accept=acc(ans), topic="기울기가 주어진 접선")


def f4(r):
    up = r.random() < 0.5
    return dict(prompt="어떤 열린구간에서 미분가능한 함수 f(x)에 대하여 이 구간의 모든 x에서 f'(x) %s 0이면 f(x)는 이 구간에서 ( )한다." % (">" if up else "<"),
                answer="증가" if up else "감소", accept=[], topic="함수의 증가·감소")


def f5(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="미분가능한 함수 f(x)가 x = a에서 극값을 가지면 f'(a) = ( )이다.", answer="0", accept=[], topic="극값의 필요조건")
    mx = k == 1
    return dict(prompt="이계도함수를 갖는 함수 f(x)에서 f'(a) = 0이고 f''(a) %s 0이면 f(x)는 x = a에서 ( )이다. (극대, 극소 중 하나)" % ("<" if mx else ">"),
                answer="극대" if mx else "극소", accept=["극댓값" if mx else "극솟값"], topic="이계도함수와 극값")


def f6(r):
    pos = r.random() < 0.5
    return dict(prompt="어떤 구간에서 f''(x) %s 0이면 곡선 y = f(x)는 이 구간에서 ( )이다. (위로 볼록, 아래로 볼록 중 하나)" % (">" if pos else "<"),
                answer="아래로 볼록" if pos else "위로 볼록", accept=[], topic="곡선의 오목·볼록")


def f7(r):
    if r.random() < 0.5:
        p = "곡선 y = f(x) 위의 점 P에서 곡선의 모양이 위로 볼록에서 아래로 볼록으로, 또는 아래로 볼록에서 위로 볼록으로 바뀔 때, 점 P를 이 곡선의 ( )이라 한다."
    else:
        p = "이계도함수를 갖는 함수 f(x)에서 f''(a) = 0이고 x = a의 좌우에서 f''(x)의 부호가 바뀌면 점 (a, f(a))는 곡선 y = f(x)의 ( )이다."
    return dict(prompt=p, answer="변곡점", accept=[], topic="변곡점")


def crit_kind(f, c):
    s2 = sp.simplify(sp.diff(f, X, 2).subs(X, c))
    assert s2 != 0
    return "극소" if val(s2) > 0 else "극대"


def f8(r):
    k = r.randrange(5)
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2, -3])
        f, txt = X * sp.exp(a * X), "x" + ex(a)
    elif k == 1:
        f, txt = X * sp.log(X), "x ln x"
    elif k == 2:
        f, txt = sp.log(X) / X, "[[ln x/x]]"
    elif k == 3:
        a = r.choice([2, 3, 4, 5])
        f, txt = sp.exp(X) - a * X, "e^x − %dx" % a
    else:
        a = r.choice([2, 3, 4, 5, 6])
        f, txt = X - a * sp.log(X), "x − %d ln x" % a
    cs = [c for c in sp.solve(sp.diff(f, X), X) if c.is_real]
    assert len(cs) == 1
    c = sp.simplify(cs[0])
    kind = crit_kind(f, c)
    return dict(prompt="함수 f(x) = %s는 x = ( )에서 %s값을 갖는다." % (txt, "극솟" if kind == "극소" else "극댓"), answer=pl(c), accept=acc(c), topic="극값을 갖는 x")


def f9(r):
    k = r.randrange(3)
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2])
        f, txt = X * sp.exp(a * X), "y = x" + ex(a)
        cs = sp.solve(sp.diff(f, X, 2), X)
        assert len(cs) == 1
        ans = cs[0]
        p = "곡선 %s의 변곡점의 x좌표는 ( )이다." % txt
    elif k == 1:
        a = r.choice([1, 2, 3, 4, 5])
        f = sp.log(X ** 2 + a * a)
        cs = [c for c in sp.solve(sp.diff(f, X, 2), X) if c > 0]
        assert len(cs) == 1
        ans = cs[0]
        p = "곡선 y = ln(x^2 + %d)의 변곡점 중 x좌표가 양수인 점의 x좌표는 ( )이다." % (a * a)
    else:
        f = X ** 2 * sp.exp(X)
        cs = sp.solve(sp.diff(f, X, 2), X)
        assert len(cs) == 2
        ans = sp.simplify(sum(cs))
        p = "곡선 y = x^2e^x의 두 변곡점의 x좌표의 합은 ( )이다."
    for c in cs:   # 부호가 바뀌는지 확인
        d2 = sp.diff(f, X, 2)
        assert val(d2.subs(X, c - R(1, 1000))) * val(d2.subs(X, c + R(1, 1000))) < 0
    return dict(prompt=p, answer=pl(ans), accept=acc(ans), topic="변곡점의 x좌표")


def f10(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="방정식 xe^x = k가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 ( ) < k < 0이다.", answer="-1/e", accept=["−1/e", "−[[1/e]]", "-e^(-1)"], topic="방정식의 실근의 개수")
    if k == 1:
        return dict(prompt="방정식 ln x = kx가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 0 < k < ( )이다.", answer="1/e", accept=["[[1/e]]", "e^(-1)"], topic="방정식의 실근의 개수")
    if k == 2:
        return dict(prompt="방정식 e^x = kx가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 k > ( )이다.", answer="e", accept=[], topic="방정식의 실근의 개수")
    return dict(prompt="방정식 x^2e^(−x) = k가 서로 다른 세 실근을 갖도록 하는 실수 k의 값의 범위는 0 < k < ( )이다.", answer="4/e^2", accept=["[[4/e^2]]", "4e^(-2)"], topic="방정식의 실근의 개수")


def f11(r):
    k = r.randrange(4)
    if k == 0:
        f, txt, d = X * sp.exp(-X), "xe^(−x)", "극댓값"
    elif k == 1:
        f, txt, d = X * sp.log(X), "x ln x", "극솟값"
    elif k == 2:
        a = r.choice([2, 3, 4, 5])
        f, txt, d = X - a * sp.log(X), "x − %d ln x" % a, "극솟값"
    else:
        a = r.choice([1, 2, 3, -1, -2, 0])
        f, txt, d = (X + a) * sp.exp(X), ("(%s)e^x" % poly([(1, 1), (a, 0)])) if a else "xe^x", "극솟값"
    cs = [c for c in sp.solve(sp.diff(f, X), X) if c.is_real]
    assert len(cs) == 1
    c = cs[0]
    assert (crit_kind(f, c) == "극대") == (d == "극댓값")
    v = sp.simplify(f.subs(X, c))
    return dict(prompt="함수 f(x) = %s의 %s은 ( )이다." % (txt, d), answer=pl(v), accept=acc(v), topic="극값 구하기")


def f12(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="모든 실수 x에 대하여 부등식 e^x ≥ x + k가 성립하도록 하는 실수 k의 최댓값은 ( )이다.", answer="1", accept=[], topic="부등식에의 활용")
    if k == 1:
        return dict(prompt="모든 양수 x에 대하여 부등식 ln x ≤ kx가 성립하도록 하는 실수 k의 최솟값은 ( )이다.", answer="1/e", accept=["[[1/e]]"], topic="부등식에의 활용")
    if k == 2:
        return dict(prompt="모든 양수 x에 대하여 부등식 e^x ≥ kx가 성립하도록 하는 실수 k의 최댓값은 ( )이다.", answer="e", accept=[], topic="부등식에의 활용")
    a = r.choice([2, 3, 4, 5])
    ans = a - a * sp.log(a)
    # 최솟값 확인: x − a ln x 는 x = a 에서 최소
    assert sp.diff(X - a * sp.log(X), X).subs(X, a) == 0
    return dict(prompt="모든 양수 x에 대하여 부등식 x − %d ln x ≥ k가 성립하도록 하는 실수 k의 최댓값은 ( )이다." % a, answer=pl(ans), accept=acc(ans), topic="부등식에의 활용")


def f13(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="수직선 위를 움직이는 점 P의 시각 t에서의 위치가 x = f(t)일 때, 시각 t에서의 점 P의 속도는 ( )이다.", answer="f'(t)", accept=["dx/dt", "[[dx/dt]]"], topic="속도")
    if k == 1:
        return dict(prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t)일 때, 시각 t에서의 점 P의 가속도는 ( )이다.", answer="v'(t)", accept=["dv/dt", "[[dv/dt]]"], topic="가속도")
    return dict(prompt="좌표평면 위를 움직이는 점 P의 시각 t에서의 위치 (x, y)가 x = f(t), y = g(t)일 때, 시각 t에서의 점 P의 속도는 (f'(t), ( ))이다.",
                answer="g'(t)", accept=["dy/dt", "[[dy/dt]]"], topic="평면 위의 운동의 속도")


TRIP = [(4, 3), (6, 8), (8, 6), (12, 5), (8, 15), (12, 9)]


def f14(r):
    k = r.randrange(3)
    if k == 0:
        a, w = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3])
        xs, ys = a * sp.cos(w * T), a * sp.sin(w * T)
        t0 = r.choice([1, 2, sp.pi / 3])
        txt = "x = %dcos %s, y = %dsin %s" % (a, co(w, "t"), a, co(w, "t"))
        t0s = show(t0)
    elif k == 1:
        p, q = r.choice(TRIP)
        A, B = R(p, 2), q
        xs, ys = A * T ** 2, B * T
        t0 = 1
        txt = "x = %s, y = %s" % (poly([(A, 2)], "t"), co(B, "t"))
        t0s = "1"
    else:
        c = r.choice([2, 3, 4, 5])
        xs, ys = sp.exp(T) * sp.cos(T), sp.exp(T) * sp.sin(T)
        t0 = sp.log(c)
        txt = "x = e^t cos t, y = e^t sin t"
        t0s = "ln %d" % c
    sp_ = sp.simplify(sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2).subs(T, t0))
    sp_ = sp.nsimplify(sp.simplify(sp_))
    return dict(prompt="좌표평면 위를 움직이는 점 P의 시각 t에서의 위치 (x, y)가 %s일 때, t = %s에서 점 P의 속력은 ( )이다." % (txt, t0s),
                answer=pl(sp_), accept=acc(sp_), topic="평면 위의 운동의 속력")


def f15(r):
    if r.random() < 0.5:
        k = r.choice([2, 3, 4, 5, 6])
        v = sp.diff(T - k * sp.log(T + 1), T)
        ts = [s for s in sp.solve(v, T) if s > 0]
        assert ts == [k - 1]
        return dict(prompt="수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치가 x = t − %d ln(t + 1)일 때, 점 P가 운동 방향을 바꾸는 시각은 t = ( )이다." % k,
                    answer=str(k - 1), accept=[], topic="운동 방향을 바꾸는 시각")
    k = r.choice([2, 3, 4, 5])
    v = sp.diff(sp.exp(2 * T) - 2 * k * sp.exp(T), T)
    ts = sp.solve(v, T)
    ans = sp.log(k)
    assert any(sp.simplify(s - ans) == 0 for s in ts)
    return dict(prompt="수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치가 x = e^(2t) − %de^t일 때, 점 P가 운동 방향을 바꾸는 시각은 t = ( )이다." % (2 * k),
                answer=pl(ans), accept=acc(ans), topic="운동 방향을 바꾸는 시각")


# ------------------------------------------------------------------ 서술형
def e1(r):
    a = r.choice([0, 1, 2, 3, -1, -2])
    neg = r.random() < 0.5
    if not neg:
        f = (X - a) * sp.exp(X)
        txt = ("(%s)e^x" % poly([(1, 1), (-a, 0)])) if a else "xe^x"
    else:
        f = (X - a) * sp.exp(-X)
        txt = ("(%s)e^(−x)" % poly([(1, 1), (-a, 0)])) if a else "xe^(−x)"
    d = sp.factor(sp.diff(f, X))
    c = sp.solve(sp.diff(f, X), X)
    assert len(c) == 1
    c = c[0]
    kind = crit_kind(f, c)
    v = sp.simplify(f.subs(X, c))
    if not neg:
        dtxt = "f'(x) = e^x + (%s)e^x = (%s)e^x" % (poly([(1, 1), (-a, 0)]), poly([(1, 1), (1 - a, 0)]))
        inc = "x < %s에서 f'(x) < 0이므로 감소, x > %s에서 f'(x) > 0이므로 증가" % (N(c), N(c))
    else:
        dtxt = "f'(x) = e^(−x) − (%s)e^(−x) = (%s)e^(−x)" % (poly([(1, 1), (-a, 0)]), poly([(-1, 1), (1 + a, 0)]))
        inc = "x < %s에서 f'(x) > 0이므로 증가, x > %s에서 f'(x) < 0이므로 감소" % (N(c), N(c))
    assert sp.simplify(sp.diff(f, X) - sp.sympify(0) - d) == 0
    kv = "극솟값" if kind == "극소" else "극댓값"
    return dict(prompt="함수 f(x) = %s의 증가와 감소를 조사하고, 극값을 구하시오." % txt,
                model="%s. %s > 0이므로 f'(x) = 0에서 x = %s. %s. 따라서 x = %s에서 극값을 갖고, %s은 %s이다." % (dtxt, "e^(−x)" if neg else "e^x", N(c), inc, N(c), kv, show(v)),
                keyPoints=[dtxt, inc, "%s %s" % (kv, show(v))],
                rubric=[{"text": "도함수 %s를 바르게 구함" % dtxt.split(" = ")[-1], "points": 2},
                        {"text": "x = %s의 좌우에서 f'(x)의 부호(증가·감소)를 바르게 조사함(증감표로 나타내도 인정)" % N(c), "points": 1},
                        {"text": "x = %s에서 %s %s" % (N(c), kv, show(v)), "points": 2}])


def e2(r):
    c = r.choice([-2, -1, 0, 1, 2, 3, 4])
    pos = r.random() < 0.4
    sgn = 1 if pos else -1
    f = (X + c) * sp.exp(sgn * X)
    ee = "e^x" if pos else "e^(−x)"
    txt = ("(%s)%s" % (poly([(1, 1), (c, 0)]), ee)) if c else "x" + ee
    p = sp.solve(sp.diff(f, X, 2), X)
    pp = -c - 2 if pos else 2 - c
    assert p == [pp]
    p = p[0]
    yv = sp.simplify(f.subs(X, p))
    if pos:
        f1 = "(%s)e^x" % poly([(1, 1), (c + 1, 0)])
        f2 = "(%s)e^x" % poly([(1, 1), (c + 2, 0)])
        assert sp.simplify(sp.diff(f, X, 2) - (X + c + 2) * sp.exp(X)) == 0
        conv = "x < %s에서 y'' < 0 → 위로 볼록, x > %s에서 y'' > 0 → 아래로 볼록" % (N(p), N(p))
        ck = "x < %s에서 위로 볼록, x > %s에서 아래로 볼록" % (N(p), N(p))
    else:
        f1 = "(%s)e^(−x)" % poly([(-1, 1), (1 - c, 0)])
        f2 = "(%s)e^(−x)" % poly([(1, 1), (c - 2, 0)])
        assert sp.simplify(sp.diff(f, X, 2) - (X + c - 2) * sp.exp(-X)) == 0
        conv = "x < %s에서 y'' < 0 → 위로 볼록, x > %s에서 y'' > 0 → 아래로 볼록" % (N(p), N(p))
        ck = "x < %s에서 위로 볼록, x > %s에서 아래로 볼록" % (N(p), N(p))
    return dict(prompt="곡선 y = %s가 위로 볼록한 구간과 아래로 볼록한 구간을 구하고, 변곡점의 좌표를 구하시오." % txt,
                model="y' = %s, y'' = %s. %s > 0이므로 %s. 변곡점은 (%s, %s)." % (f1, f2, ee, conv, N(p), show(yv)),
                keyPoints=["y'' = %s" % f2, ck, "변곡점 (%s, %s)" % (N(p), show(yv))],
                rubric=[{"text": "이계도함수 y'' = %s를 바르게 구함" % f2, "points": 2},
                        {"text": ck, "points": 1},
                        {"text": "변곡점 (%s, %s)" % (N(p), show(yv)), "points": 2}])


EQS = [
    ("ln x = kx", "f(x) = [[ln x/x]] (x > 0)", "f'(x) = [[1 − ln x/x^2]]", "x = e에서 극대이고 극댓값 [[1/e]]", "x → 0+일 때 f(x) → −∞, x → ∞일 때 f(x) → 0", "0 < k < [[1/e]]", "0 < k < 1/e"),
    ("xe^x = k", "f(x) = xe^x", "f'(x) = (x + 1)e^x", "x = −1에서 극소이고 극솟값 −[[1/e]]", "x → −∞일 때 f(x) → 0, x → ∞일 때 f(x) → ∞", "−[[1/e]] < k < 0", "-1/e < k < 0"),
    ("e^x = kx", "f(x) = [[e^x/x]] (x ≠ 0)", "f'(x) = [[(x − 1)e^x/x^2]]", "x = 1에서 극소이고 극솟값 e (x < 0에서는 f(x) < 0이고 감소)", "x → 0+일 때 f(x) → ∞, x → ∞일 때 f(x) → ∞", "k > e", "k > e"),
    ("x = ke^x", "f(x) = xe^(−x)", "f'(x) = (1 − x)e^(−x)", "x = 1에서 극대이고 극댓값 [[1/e]]", "x → −∞일 때 f(x) → −∞, x → ∞일 때 f(x) → 0", "0 < k < [[1/e]]", "0 < k < 1/e"),
]


def e3(r):
    eq, fx, d, ext, lim, ans, ansp = r.choice(EQS)
    # 수치 검산: 범위 안의 k 하나에서 실근 2개, 밖에서 2개 아님
    import math
    g = {"ln x = kx": (lambda x: math.log(x) / x, 1e-6, 60), "xe^x = k": (lambda x: x * math.exp(x), -40, 5),
         "e^x = kx": (lambda x: math.exp(x) / x, 1e-6, 30), "x = ke^x": (lambda x: x * math.exp(-x), -5, 40)}[eq]
    fn, lo, hi = g

    def roots(k):
        n, steps = 0, 200000
        prev = fn(lo) - k
        for i in range(1, steps + 1):
            x = lo + (hi - lo) * i / steps
            if abs(x) < 1e-9:
                continue
            cur = fn(x) - k
            if prev * cur < 0 and abs(cur - prev) < 50:
                n += 1
            prev = cur
        return n
    inside = {"ln x = kx": 0.2, "xe^x = k": -0.2, "e^x = kx": 3.5, "x = ke^x": 0.2}[eq]
    outside = {"ln x = kx": 0.5, "xe^x = k": -0.5, "e^x = kx": 2.0, "x = ke^x": 0.5}[eq]
    assert roots(inside) == 2 and roots(outside) != 2
    return dict(prompt="x에 대한 방정식 %s가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위를 구하고, 그 이유를 함수의 그래프를 이용하여 설명하시오." % eq,
                model="주어진 방정식의 실근은 %s의 그래프와 직선 y = k의 교점의 x좌표와 같다. %s이므로 %s. 또 %s. 그래프와 직선 y = k가 서로 다른 두 점에서 만나는 k의 범위는 %s." % (fx, d, ext, lim, ans),
                keyPoints=[fx + "와 y = k의 교점", d, ext, ans],
                rubric=[{"text": "방정식을 %s의 그래프와 직선 y = k의 교점 문제로 바꿈" % fx, "points": 1},
                        {"text": "도함수로 증가·감소와 극값(%s)을 구하고 그래프의 개형(끝 모양 포함)을 그림" % ext.split("이고 ")[-1], "points": 2},
                        {"text": "%s" % ansp, "points": 2}])


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
