#!/usr/bin/env python3
"""미적2-05 「정적분의 활용」(c2-intapp) ④ 도전·킬러 20회 (2층 문제 담당, 2026-12-20).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 수능 미적분 준킬러·킬러형:
구분구적(부분적분이 필요한 급수의 극한), 곡선과 현 사이 넓이, 두 곡선 사이를 밑면으로 하는 입체의 부피, 평면 운동의 거리,
급수의 합 p/q, 접선과 곡선 사이 넓이의 극한, 단면이 직각이등변삼각형인 입체, 속력 조건과 움직인 거리, 점 P(t, f(t))가 움직인 거리(속력이 간단해지는 꼴), 역함수의 정적분((가)(나) 조건).
모든 정답은 sympy 로 계산하고 수치 적분·수치 급수로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from math import gcd
import sympy as sp
from stage_common import run_chal
from c2app_lib import X, T, E, R, PI, show, pl, val, near, quad, N, co, poly, ex, mcS, mcV, jo, M

META = dict(unit="c2-intapp", tag="기하미적2-08", title="정적분의 활용", grade="기하·미적분2")


def riemann(fk, n=4000):
    return sum(fk(k, n) for k in range(1, n + 1))


def tidy(v):
    return sp.expand(sp.expand_log(sp.simplify(v), force=True))


def pq(v):
    v = sp.Rational(v)
    return v.p + v.q


# 1. 부분적분이 필요한 급수의 극한
def q1(r):
    k = r.randrange(5)
    if k == 0:
        lab, v, fk, it = "∑_{k=1}^{n} [[k^2/n^3]]e^([[k/n]])", sp.integrate(X ** 2 * sp.exp(X), (X, 0, 1)), (lambda kk, n: kk * kk / n ** 3 * math.exp(kk / n)), "∫_{0}^{1} x^2e^x dx"
    elif k == 1:
        lab, v, fk, it = "∑_{k=1}^{n} [[1/n]]ln(1 + [[k/n]])", sp.integrate(sp.log(1 + X), (X, 0, 1)), (lambda kk, n: math.log(1 + kk / n) / n), "∫_{0}^{1} ln(1 + x) dx"
    elif k == 2:
        lab, v, fk, it = "∑_{k=1}^{n} [[k/n^2]]e^([[2k/n]])", sp.integrate(X * sp.exp(2 * X), (X, 0, 1)), (lambda kk, n: kk / n ** 2 * math.exp(2 * kk / n)), "∫_{0}^{1} xe^(2x) dx"
    elif k == 3:
        lab, v, fk, it = "∑_{k=1}^{n} [[n + k/n^2]]ln(1 + [[k/n]])", sp.integrate((1 + X) * sp.log(1 + X), (X, 0, 1)), (lambda kk, n: (n + kk) / n ** 2 * math.log(1 + kk / n)), "∫_{1}^{2} x ln x dx"
    else:
        lab, v, fk, it = "∑_{k=1}^{n} [[k/n^2]]cos [[kπ/2n]]", sp.integrate(X * sp.cos(PI * X / 2), (X, 0, 1)), (lambda kk, n: kk / n ** 2 * math.cos(kk * math.pi / (2 * n))), "∫_{0}^{1} x cos [[πx/2]] dx"
    v = tidy(v)
    assert near(riemann(fk), val(v), 1e-3)
    # 오답: 부분적분 부호 실수, 적분 구간 실수 등
    wrong = [tidy(v + 1), tidy(v - 1), tidy(2 * v), tidy(v / 2), tidy(-v + 2 * sp.integrate(sp.diff(v, X) + v, (X, 0, 1))) if False else tidy(v + R(1, 2)), tidy(v - R(1, 2)), tidy(v + E - 2) if k != 0 else tidy(E), tidy(v * E) if not v.has(PI) else tidy(v + 2 / PI)]
    ch, an = mcS(r, v, wrong, pad=True)
    return dict(type="mc", prompt="lim_{n→∞} %s의 값은?" % lab, choices=ch, answer=an, topic="정적분과 급수의 합(부분적분)",
                why="x_{k} = %s, Δx = [[1/n]]으로 보면 %s이고, 부분적분법으로 계산하면 %s." % ("1 + [[k/n]]" if k == 3 else "[[k/n]]", it, show(v)))


# 2. 곡선 y = ln x 와 두 점 (1, 0), (k, ln k) 를 잇는 선분으로 둘러싸인 넓이
def q2(r):
    kk = r.choice([2, 3, 4, 5, E, E ** 2])
    a = r.choice([1, 1, 2, 3])
    fx = a * sp.log(X)
    chord = fx.subs(X, kk) / (kk - 1) * (X - 1)
    v = tidy(sp.integrate(fx - chord, (X, 1, kk)))
    g = sp.lambdify(X, fx - chord, "mpmath")
    assert near(quad(g, 1, kk), val(v), 1e-9)
    assert all(val((fx - chord).subs(X, 1 + (kk - 1) * R(j, 10))) > 0 for j in range(1, 10))   # 위로 볼록 → 곡선이 현보다 위
    tot = tidy(sp.integrate(fx, (X, 1, kk)))
    tri = tidy((kk - 1) * fx.subs(X, kk) / 2)
    wrong = [tot, tri, tidy(tot + tri), tidy(v + 1), tidy(2 * v), tidy(v / 2), tidy(v + fx.subs(X, kk) / 2), tidy(v - fx.subs(X, kk) / 2 + 1)]
    wrong = [w for w in wrong if val(w) > 0]
    ch, an = mcS(r, v, wrong, lo=0, pad=True)
    ks = show(kk)
    A = "" if a == 1 else "%d " % a
    return dict(type="mc", prompt="곡선 y = %sln x 위의 두 점 A(1, 0), B(%s, %s)에 대하여 곡선 y = %sln x와 선분 AB로 둘러싸인 도형의 넓이는?" % (A, ks, show(tidy(fx.subs(X, kk))), A),
                choices=ch, answer=an, topic="곡선과 현 사이의 넓이",
                why="곡선이 위로 볼록하므로 곡선이 선분보다 위에 있다. 넓이 = ∫_{1}^{%s} %sln x dx − (삼각형 넓이) = (%s) − (%s) = %s." % (ks, A, show(tot), show(tri), show(v)))


# 3. 두 곡선 y = e^x, y = e^(−x) 와 직선 x = ln k 로 둘러싸인 도형을 밑면으로 하는 입체(단면 정사각형)
def q3(r):
    c = r.choice([2, 3, 4, 5])
    a = r.choice([1, 2])
    L = sp.log(c)
    side = a * (sp.exp(X) - sp.exp(-X))
    v = tidy(sp.integrate(side ** 2, (X, 0, L)))
    assert near(quad(side ** 2, 0, L), val(v))
    wrong = [tidy(sp.integrate(a * a * (sp.exp(2 * X) + sp.exp(-2 * X)), (X, 0, L))), tidy(sp.integrate(a * a * (sp.exp(2 * X) - sp.exp(-2 * X)), (X, 0, L))),
             tidy(sp.integrate(side, (X, 0, L)) ** 2), tidy(v + 2 * a * a * L), tidy(v + a * a * L), tidy(v / 2), tidy(v + 1)]
    wrong = [w for w in wrong if val(w) > 0]
    ch, an = mcS(r, v, wrong, lo=0, pad=True)
    A = "" if a == 1 else str(a)
    return dict(type="mc", prompt="두 곡선 y = %se^x, y = %se^(−x)와 직선 x = ln %d%s 둘러싸인 도형을 밑면으로 하는 입체도형이 있다. 이 입체도형을 x축에 수직인 평면으로 자른 단면이 모두 정사각형일 때, 이 입체도형의 부피는?" % (A, A, c, jo(c, "으로", "로")),
                choices=ch, answer=an, topic="입체도형의 부피",
                why="x좌표가 x인 단면의 한 변의 길이는 %s(e^x − e^(−x))이므로 S(x) = %s(e^(2x) − 2 + e^(−2x)). 부피 = ∫_{0}^{ln %d} S(x) dx = %s." % (A, "" if a == 1 else a * a, c, show(v)))


# 4. 사이클로이드 — 속력이 처음으로 주어진 값이 될 때까지 움직인 거리
def q4(r):
    a = r.choice([1, 2, 3])
    s, t1 = r.choice([(1, PI / 3), (sp.sqrt(2), PI / 2), (sp.sqrt(3), 2 * PI / 3)])
    xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
    spd = 2 * a * sp.sin(T / 2)
    g1 = sp.lambdify(T, sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2), "math")
    assert all(near(g1(tt), val(spd.subs(T, tt)), 1e-12) for tt in (0.3, 1.0, 2.0))
    assert sp.simplify(spd.subs(T, t1) - a * s) == 0
    d = tidy(sp.integrate(spd, (T, 0, t1)))
    assert near(sum(g1(val(t1) * (i + 0.5) / 20000) for i in range(20000)) * val(t1) / 20000, val(d), 1e-6)
    chord = sp.sqrt(sp.simplify(xs.subs(T, t1) ** 2 + ys.subs(T, t1) ** 2))
    others = [tidy(sp.integrate(spd, (T, 0, u))) for u in (PI / 3, PI / 2, 2 * PI / 3, PI) if sp.simplify(u - t1) != 0]
    wrong = others + [tidy(a * s * t1), tidy(2 * d), tidy(d / 2), tidy(d + a)]
    ch, an = mcS(r, d, wrong, lo=0, pad=True)
    sx = "t − sin t" if a == 1 else "%d(t − sin t)" % a
    sy = "1 − cos t" if a == 1 else "%d(1 − cos t)" % a
    return dict(type="mc", prompt="좌표평면 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 (x, y)가 x = %s, y = %s이다. 시각 t = 0에서 점 P의 속력이 처음으로 %s%s 되는 순간까지 점 P가 움직인 거리는?" % (sx, sy, show(a * s), jo(show(a * s), "이", "가")),
                choices=ch, answer=an, topic="평면 위에서 움직인 거리",
                why="속력 = %d sin [[t/2]] (0 ≤ t ≤ 2π). 처음으로 %s%s 되는 시각 t = %s. 거리 = ∫_{0}^{%s} %d sin [[t/2]] dt = %d(1 − cos %s) = %s." % (2 * a, show(a * s), jo(show(a * s), "이", "가"), show(t1), show(t1), 2 * a, 4 * a, show(t1 / 2), show(d)))


# 5. (1/n^(m+1)) ∑ k^m (k = n+1..2n 또는 1..cn) 의 극한 = q/p → p + q
def q5(r):
    while True:
        m = r.choice([1, 2, 3, 4, 5, 6])
        kind = r.randrange(3)
        c = 2
        if kind == 0:
            lab, v, fk = "[[1/n^%d]] ∑_{k=n+1}^{2n} k^%d" % (m + 1, m), sp.integrate(X ** m, (X, 1, 2)), None
            num = lambda n: sum(kk ** m for kk in range(n + 1, 2 * n + 1)) / n ** (m + 1)
        elif kind == 1:
            c = r.choice([2, 3])
            lab, v = "[[1/n^%d]] ∑_{k=1}^{%dn} k^%d" % (m + 1, c, m), sp.integrate(X ** m, (X, 0, c))
            num = lambda n: sum(kk ** m for kk in range(1, c * n + 1)) / n ** (m + 1)
        else:
            lab, v = "∑_{k=1}^{n} [[(n + 2k)^%d/n^%d]]" % (m, m + 1), sp.integrate((1 + 2 * X) ** m, (X, 0, 1))
            num = lambda n: sum((n + 2 * kk) ** m for kk in range(1, n + 1)) / n ** (m + 1)
        lab = lab.replace("k^1", "k").replace("^1/", "/").replace("(n + 2k)/", "n + 2k/")
        ans = pq(v)
        if ans <= 999 and v.q > 1:
            break
    assert near(num(3000), val(v), 2e-3)
    return dict(type="short", prompt="lim_{n→∞} %s = [[q/p]]일 때, p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % lab,
                answer=str(ans), accept=[], topic="급수의 합과 정적분",
                why="급수를 정적분으로 바꾸면 %s. 값 %s이므로 p + q = %d." % ({0: "∫_{1}^{2} x^%d dx" % m, 1: "∫_{0}^{%d} x^%d dx" % (c, m), 2: "∫_{0}^{1} (1 + 2x)^%d dx" % m}[kind].replace("^1 ", " "), show(v), ans))


# 6. 곡선과 접선 사이 넓이 S(t) 의 극한
def q6(r):
    t = sp.Symbol("t", positive=True)
    k = r.randrange(3)
    if k == 0:
        a = r.choice([1, 2, 3, 4, 5])
        f, txt = sp.exp(a * X), ex(a)
    elif k == 1:
        a = r.choice([1, 2, 3, 4])
        f, txt = sp.log(1 + a * X), "ln(1 + %s)" % co(a)
    else:
        a = r.choice([1, 2, 3])
        f, txt = (X + a) * sp.exp(X), "(x + %d)e^x" % a
    tl = sp.diff(f, X).subs(X, t) * (X - t) + f.subs(X, t)
    S = sp.integrate(sp.expand(f - tl), (X, 0, t))
    lim = sp.limit(sp.Abs(S) / t ** 3, t, 0, "+") if False else sp.limit(S / t ** 3, t, 0, "+")
    lim = sp.Abs(lim)
    assert sp.simplify(lim - sp.Abs(sp.diff(f, X, 2).subs(X, 0)) / 6) == 0
    tv = 1e-3
    Sn = quad(sp.lambdify(X, sp.Abs((f - tl).subs(t, tv)), "mpmath"), 0, tv)
    assert near(Sn / tv ** 3, val(lim), 1e-2)
    lim = sp.Rational(lim)
    ans = lim.p + lim.q
    return dict(type="short", prompt="양수 t에 대하여 곡선 y = %s 위의 점 (t, f(t))에서의 접선과 곡선 y = %s 및 y축으로 둘러싸인 도형의 넓이를 S(t)라 하자. lim_{t→0+} [[S(t)/t^3]] = [[q/p]]일 때, p + q의 값을 구하시오. (단, f(x) = %s이고, p와 q는 서로소인 자연수이다.)" % (txt, txt, txt),
                answer=str(ans), accept=[], topic="접선과 곡선 사이 넓이의 극한",
                why="S(t) = |∫_{0}^{t} {f(x) − f(t) − f'(t)(x − t)} dx|. t로 미분하면 S'(t) = |f''(t)| × [[t^2/2]] (적분 안을 t로 미분: −f''(t)(x − t)를 0부터 t까지 적분), S(0) = 0이므로 S(t) = ∫_{0}^{t} [[|f''(u)|u^2/2]] du. |f''(u)|는 u → 0일 때 |f''(0)| = %s에 가까워지므로 [[S(t)/t^3]] → [[|f''(0)|/6]] = %s. p + q = %d." % (show(sp.Abs(sp.diff(f, X, 2).subs(X, 0))), show(lim), ans))


# 7. 단면이 직각이등변삼각형(빗변이 밑면 위)인 입체 — 밑면: y = √{(ln x)^n/x}, x축, x = e^k
def q7(r):
    while True:
        n, kk = r.choice([1, 2, 3]), r.choice([2, 3, 4, 5, 6, 8])
        shape = r.choice(["sq", "hyp", "leg"])
        fac = {"sq": 1, "hyp": R(1, 4), "leg": R(1, 2)}[shape]
        V = fac * R(kk ** (n + 1), n + 1)
        if V.q == 1 and 0 < V <= 999:
            break
    S = sp.log(X) ** n / X
    assert near(val(fac) * quad(S, 1, sp.exp(kk)), val(V))
    side = "√{[[ln x/x]]}" if n == 1 else "√{[[(ln x)^%d/x]]}" % n
    desc = {"sq": "정사각형", "hyp": "빗변이 밑면 위에 있는 직각이등변삼각형", "leg": "빗변이 아닌 한 변이 밑면 위에 있는 직각이등변삼각형"}[shape]
    return dict(type="short", prompt="곡선 y = %s와 x축 및 직선 x = e^%d으로 둘러싸인 도형을 밑면으로 하는 입체도형이 있다. 이 입체도형을 x축에 수직인 평면으로 자른 단면이 모두 %s일 때, 이 입체도형의 부피를 구하시오." % (side, kk, desc),
                answer=str(V), accept=[], topic="입체도형의 부피",
                why="단면의 밑변(선분)의 길이를 l이라 하면 단면의 넓이는 %sl^2. l^2 = %s이고 ln x = u로 치환하면 ∫_{1}^{e^%d} %s dx = [[%d^%d/%d]]. 부피 = %s × [[%d^%d/%d]] = %d." % (
                    {"sq": "", "hyp": "[[1/4]] ", "leg": "[[1/2]] "}[shape], "[[ln x/x]]" if n == 1 else "[[(ln x)^%d/x]]" % n, kk, "[[ln x/x]]" if n == 1 else "[[(ln x)^%d/x]]" % n, kk, n + 1, n + 1,
                    {"sq": "1", "hyp": "[[1/4]]", "leg": "[[1/2]]"}[shape], kk, n + 1, n + 1, V))


# 8. x = 3at^2, y = a(3t − t^3) — 속력이 c 가 될 때까지 움직인 거리
def q8(r):
    a, Tm = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4, 5])
    xs, ys = 3 * a * T ** 2, a * (3 * T - T ** 3)
    spd2 = sp.expand(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2)
    assert sp.simplify(spd2 - (3 * a * (1 + T ** 2)) ** 2) == 0
    c = 3 * a * (1 + Tm * Tm)
    sols = [s for s in sp.solve(sp.Eq(3 * a * (1 + T ** 2), c), T) if s > 0]
    assert sols == [Tm]
    d = sp.integrate(3 * a * (1 + T ** 2), (T, 0, Tm))
    assert d == 3 * a * Tm + a * Tm ** 3 and 0 < d <= 999
    g = sp.lambdify(T, sp.sqrt(spd2), "math")
    assert near(sum(g(Tm * (i + 0.5) / 20000) for i in range(20000)) * Tm / 20000, float(d), 1e-6)
    return dict(type="short", prompt="좌표평면 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 (x, y)가 x = %s, y = %s이다. 점 P의 속력이 %d%s 되는 순간까지 시각 t = 0부터 점 P가 움직인 거리를 구하시오." % (co(3 * a, "t^2"), poly([(3 * a, 1), (-a, 3)], "t"), c, jo(c, "이", "가")),
                answer=str(d), accept=[], topic="평면 위에서 움직인 거리",
                why="속력 √{(%s)^2 + (%s)^2} = %d(1 + t^2) = %d에서 t = %d. 거리 = ∫_{0}^{%d} %d(1 + t^2) dt = %d." % (co(6 * a, "t"), poly([(3 * a, 0), (-3 * a, 2)], "t"), 3 * a, c, Tm, Tm, 3 * a, d))


# 9. 점 P(t, f(t)) 가 움직인 거리 = q/p → p + q (또는 정수). 곡선의 길이는 2022 범위가 불확실하여 평면 운동으로 바꿈
def q9(r):
    for _ in range(100):
        it = _q9(r)
        if it:
            return it
    raise AssertionError("q9")


def _q9(r):
    k = r.randrange(3)
    if k == 0:
        b = r.choice([2, 3, 4, 5, 6])
        f, txt, ig, a = R(1, 3) * (X ** 2 + 2) ** R(3, 2), "[[1/3]](t^2 + 2)√{t^2 + 2}", X ** 2 + 1, 0
    elif k == 1:
        b = r.choice([2, 3, 4])
        f, txt, ig, a = X ** 3 / 6 + 1 / (2 * X), "[[t^3/6]] + [[1/2t]]", X ** 2 / 2 + 1 / (2 * X ** 2), 1
    else:
        b = r.choice([2, 3, 4])
        f, txt, ig, a = X ** 4 / 8 + 1 / (4 * X ** 2), "[[t^4/8]] + [[1/4t^2]]", X ** 3 / 2 + 1 / (2 * X ** 3), 1
    full = sp.lambdify(X, sp.sqrt(1 + sp.diff(f, X) ** 2), "math")
    gi = sp.lambdify(X, ig, "math")
    assert all(near(full(xx), gi(xx), 1e-12) for xx in (1.2, 1.7, 2.5))
    v = sp.integrate(ig, (X, a, b))
    assert near(quad(full, a, b), val(v))
    v = sp.Rational(v)
    ans = v.p + v.q if v.q > 1 else int(v)
    if not 0 < ans <= 999:
        return None
    if v.q > 1:
        p = "좌표평면 위를 움직이는 점 P의 시각 t (t > 0)에서의 위치 (x, y)가 x = t, y = %s이다. 시각 t = %d에서 t = %d까지 점 P가 움직인 거리가 [[q/p]]일 때, p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % (txt, a, b)
    else:
        p = "좌표평면 위를 움직이는 점 P의 시각 t (t > 0)에서의 위치 (x, y)가 x = t, y = %s이다. 시각 t = %d에서 t = %d까지 점 P가 움직인 거리를 구하시오." % (txt, a, b)
    return dict(type="short", prompt=p, answer=str(ans), accept=[], topic="평면 위에서 움직인 거리",
                why="속도 (1, [[dy/dt]])의 크기 √{1 + ([[dy/dt]])^2}에서 1 + ([[dy/dt]])^2이 완전제곱식이 되어 속력 = %s. 거리 = ∫_{%d}^{%d} (%s) dt = %s%s." % (
                    {0: "t^2 + 1", 1: "[[t^2/2]] + [[1/2t^2]]", 2: "[[t^3/2]] + [[1/2t^3]]"}[k], a, b, {0: "t^2 + 1", 1: "[[t^2/2]] + [[1/2t^2]]", 2: "[[t^3/2]] + [[1/2t^3]]"}[k], show(v),
                    (" → p + q = %d" % ans) if v.q > 1 else ""))


# 10. (가) g(c) = 1 (나) g'(c) = 1/d — f(x) = x^3 + ax + b 의 역함수 g 의 정적분
def q10(r):
    while True:
        a, b = r.randint(0, 6), r.randint(-5, 8)
        c = 1 + a + b
        d = 3 + a
        hi = 27 + 3 * a + b
        if c != hi:
            break
    f = X ** 3 + a * X + b
    assert sp.diff(f, X).subs(X, 1) == d and f.subs(X, 1) == c
    ans = 3 * hi - 1 * c - sp.integrate(f, (X, 1, 3))
    assert ans == 60 + 4 * a
    def g(y):
        lo, hi_ = -10.0, 10.0
        for _ in range(90):
            mid = (lo + hi_) / 2
            if mid ** 3 + a * mid + b < y: lo = mid
            else: hi_ = mid
        return lo
    nn = 6000
    num_ = sum(g(c + (hi - c) * (i + 0.5) / nn) for i in range(nn)) * (hi - c) / nn
    assert near(num_, float(ans), 1e-5)
    return dict(type="short", prompt="함수 f(x) = x^3 + ax + b의 역함수를 g(x)라 하자. 두 상수 a, b에 대하여 g(x)가 다음 조건을 만족시킨다.\n(가) g(%s) = 1\n(나) g'(%s) = [[1/%d]]\n∫_{%s}^{%d} g(x) dx의 값을 구하시오." % (N(c), N(c), d, N(c), hi),
                answer=str(ans), accept=[], topic="역함수의 정적분",
                why="(가)에서 f(1) = %s, (나)에서 f'(1) = %d이므로 3 + a = %d, a = %d, b = %s. f(3) = %d이므로 ∫_{f(1)}^{f(3)} g(x) dx = 3f(3) − 1·f(1) − ∫_{1}^{3} f(x) dx = %d − (%s) − %d = %d." % (
                    N(c), d, d, a, N(b), hi, 3 * hi, N(c), sp.integrate(f, (X, 1, 3)), ans))


if __name__ == "__main__":
    run_chal(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10])
