#!/usr/bin/env python3
"""미적2-05 「정적분의 활용」(c2-intapp) ③ 응용·심화 학교 시험형 20회 (2층 문제 담당, 2026-12-20).
학교 내신·전국연합 모의고사 빈출 유형: 정적분과 급수의 합(구분구적·<보기>·도형 넓이 합의 극한), 곡선과 x축·두 곡선 사이 넓이(지수·로그·삼각함수),
접선과 곡선 사이의 넓이, y축 방향 넓이와 역함수, 넓이의 이등분, 단면이 정사각형인 입체의 부피, 수직선·평면 위에서 움직인 거리.
회전체의 부피는 2022 개정 범위 밖이라 넣지 않는다. 정답은 sympy 로 계산하고 수치 적분으로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from common import run
from c2app_lib import (mcV, X, T, E, R, PI, show, pl, acc, val, near, quad, N, co, poly, ex, line, mcS, mcSets, ints, jo, M)

META = dict(unit="c2-intapp", tag="기하미적2-08", title="정적분의 활용", grade="기하·미적분2")


def riemann(fk, n=3000):
    return sum(fk(k, n) for k in range(1, n + 1))


def tidy(v):
    return sp.expand(sp.expand_log(sp.simplify(v), force=True))


def pw(base, m):
    """거듭제곱 표기: 밑에 + 가 있으면 m = 1 이어도 괄호를 남긴다 ([[3/n]](1 + [[3k/n]]))"""
    if m == 1:
        return "(%s)" % base if ("+" in base or "−" in base) else base
    return "(%s)^%d" % (base, m)


def absint(f, pts, var=X):
    """조각마다 부호가 일정한지 확인하고 ∫|f| 를 정확히 계산"""
    tot = 0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        mids = [val(f.subs(var, a + (b - a) * R(j, 24))) for j in range(1, 24)]
        assert all(m_ > 0 for m_ in mids) or all(m_ < 0 for m_ in mids), (f, a, b)
        tot += sp.Abs(sp.integrate(f, (var, a, b)))
    v = tidy(tot)
    g = sp.lambdify(var, sp.Abs(f), "mpmath")
    assert near(sum(quad(g, pts[i], pts[i + 1]) for i in range(len(pts) - 1)), val(v), 1e-8)
    return v


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, h, m = r.choice([0, 1, 2]), r.choice([1, 2, 3]), r.choice([1, 2, 3])
    inner = ("[[%sk/n]]" % ("" if h == 1 else h)) if a == 0 else "%d + [[%sk/n]]" % (a, "" if h == 1 else h)
    v = sp.integrate(X ** m, (X, a, a + h))
    assert near(riemann(lambda kk, n: (a + h * kk / n) ** m * h / n), val(v), 3e-3)
    wrong = [sp.integrate(X ** m, (X, 0, h)), sp.integrate(X ** m, (X, a, a + 1)) * h if a else v / h, v / h, v * 2, sp.integrate(X ** m, (X, a, a + h + 1)), sp.integrate(X ** (m + 1), (X, a, a + h)), v + 1, v - 1]
    ch, an = mcS(r, v, wrong, lo=0, pad=True)
    return dict(type="mc", prompt="lim_{n→∞} ∑_{k=1}^{n} [[%d/n]]%s의 값은?" % (h, pw(inner, m)), choices=ch, answer=an,
                why="[[%d/n]] = Δx, %s = x_{k}로 보면 ∫_{%d}^{%d} %s dx = %s." % (h, inner, a, a + h, "x" if m == 1 else "x^%d" % m, show(v)), topic="정적분과 급수의 합", level="하")


def q2(r):
    k = r.randrange(3)
    if k == 0:
        c, p = r.choice([2, 3, 4, 5]), r.choice([1, 2])
        f, txt, a, b = sp.exp(p * X), ex(p), 0, sp.log(c)
    elif k == 1:
        c = r.choice([2, 3, 4])
        f, txt, a, b = 1 / X, "[[1/x]]", 1, sp.exp(c)
    else:
        c = r.choice([2, 3, 4, 5])
        f, txt, a, b = sp.exp(-X), "e^(−x)", 0, sp.log(c)
    v = absint(f, [a, b])
    wrong = [v + 1, v - 1, 2 * v, v / 2, tidy(sp.integrate(f, (X, 0, b)) if a else f.subs(X, b) - f.subs(X, a)), f.subs(X, b), sp.Integer(c), v + R(1, 2)]
    ch, an = mcS(r, v, wrong, lo=0, pad=False)
    return dict(type="mc", prompt="곡선 y = %s와 x축 및 두 직선 x = %s, x = %s%s 둘러싸인 도형의 넓이는?" % (txt, show(a), show(b), jo(show(b), "으로", "로")), choices=ch, answer=an,
                why="넓이 = ∫_{%s}^{%s} %s dx = %s." % (show(a), show(b), txt, show(v)), topic="곡선과 x축 사이의 넓이", level="하")


def q3(r):
    c = r.choice([2, 3, 4, 5, 6])
    a = r.choice([1, 1, 2, 3])
    A = "" if a == 1 else str(a)
    f, g = a * sp.exp(X), a * sp.exp(-X)
    v = absint(f - g, [0, sp.log(c)])
    assert sp.simplify(v - a * R((c - 1) ** 2, c)) == 0
    wrong = [a * (sp.Integer(c) + R(1, c)), a * (sp.Integer(c) - R(1, c)), sp.Integer(a * (c - 1)), a * R((c + 1) ** 2, c), a * R(c - 1, c), v + 1, v / 2, 2 * v]
    ch, an = mcS(r, v, wrong, lo=0, pad=False)
    return dict(type="mc", prompt="두 곡선 y = %se^x, y = %se^(−x)와 직선 x = ln %d%s 둘러싸인 도형의 넓이는?" % (A, A, c, jo(c, "으로", "로")), choices=ch, answer=an,
                why="두 곡선은 x = 0에서 만나고 0 ≤ x ≤ ln %d에서 e^x ≥ e^(−x). %s∫_{0}^{ln %d} (e^x − e^(−x)) dx = %s%d + [[1/%d]] − 2%s = %s." % (c, A, c, A + "(" if A else "", c, c, ")" if A else "", show(v)),
                topic="두 곡선 사이의 넓이", level="하")


def q4(r):
    k = r.randrange(3)
    if k == 0:
        q = r.choice([1, 2, 3])
        s, v, fk = "∑_{k=1}^{n} [[1/n + %sk]]" % ("" if q == 1 else q), sp.log(1 + q) / q, (lambda kk, n: 1 / (n + q * kk))
        wrong = [sp.log(1 + q), sp.log(q) / q if q > 1 else sp.log(3), sp.log(2 + q) / q, sp.log(1 + q) / (q + 1), 2 * sp.log(1 + q) / q, sp.log(1 + q) / q + 1]
        it = "∫_{0}^{1} [[1/1 + %s]] dx" % co(q)
    elif k == 1:
        q = r.choice([1, 2, 3])
        s, v, fk = "∑_{k=1}^{n} [[1/n]]e^([[%sk/n]])" % ("" if q == 1 else q), (sp.exp(q) - 1) / q, (lambda kk, n: math.exp(q * kk / n) / n)
        wrong = [sp.exp(q) - 1, (sp.exp(q) + 1) / q, sp.exp(q) / q, (sp.exp(q) - 1) / (q + 1), (sp.exp(q + 1) - 1) / q, (sp.exp(q) - 2) / q]
        it = "∫_{0}^{1} e^%s dx" % ("x" if q == 1 else "(%s)" % co(q))
    else:
        c = r.choice([1, 2])
        s, v, fk = "∑_{k=1}^{n} [[%sn/n^2 + k^2]]" % ("" if c == 1 else c), c * PI / 4, (lambda kk, n: c * n / (n * n + kk * kk))
        wrong = [c * PI / 2, c * PI / 3, c * PI / 6, c * PI, c * PI / 8, (c + 1) * PI / 4]
        it = "∫_{0}^{1} [[%s/1 + x^2]] dx" % c
    v = tidy(v)
    assert near(riemann(fk), val(v), 2e-3)
    ch, an = mcS(r, v, [tidy(w) for w in wrong], lo=0, pad=False)
    why = "주어진 급수를 [[1/n]] × (x_{k} = [[k/n]]의 식) 꼴로 바꾸면 %s = %s." % (it, show(v))
    if k == 2:
        why += " (x = tan θ로 치환)"
    return dict(type="mc", prompt="lim_{n→∞} %s의 값은?" % s, choices=ch, answer=an, why=why, topic="급수의 합을 정적분으로", level="중")


def q5(r):
    if r.random() < 0.5:
        a, b = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2])
        f = X ** 3 + a * X
        top = f.subs(X, b)
        v = b * top - sp.integrate(f, (X, 0, b))
        wrong = [sp.integrate(f, (X, 0, b)), b * top, v + 1, v - 1, R(top, 2), v * 2, v / 2]
        p = "함수 f(x) = %s의 역함수를 g(x)라 할 때, ∫_{0}^{%d} g(x) dx의 값은?" % (poly([(1, 3), (a, 1)]), top)
        why = "∫_{0}^{%d} g(x) dx = %d × %d − ∫_{0}^{%d} f(x) dx = %s (y축 방향 넓이로 보기)." % (top, b, top, b, show(v))
        def gi(y):
            lo, hi = 0.0, 10.0
            for _ in range(80):
                mid = (lo + hi) / 2
                if mid ** 3 + a * mid < y: lo = mid
                else: hi = mid
            return lo
        assert near(sum(gi(float(top) * (i + 0.5) / 4000) for i in range(4000)) * float(top) / 4000, val(v), 1e-5)
    else:
        m = r.choice([1, 2, 3])
        c = r.choice([0, 1, 2])
        v = tidy(sp.integrate(sp.exp(X) + c, (X, 0, m)))
        fx = "ln x" if c == 0 else "ln(x − %d)" % c
        wrong = [sp.exp(m), sp.exp(m) - 1 + c, sp.exp(m) + c * m, m * sp.exp(m) - sp.exp(m) + 1, v + 1, v - 1, sp.exp(m) - 1 + 2 * c * m]
        p = "곡선 y = %s%s y축 및 두 직선 y = 0, y = %d%s 둘러싸인 도형의 넓이는?" % (fx, jo(fx, "과", "와"), m, jo(m, "으로", "로"))
        why = "x = e^y%s이므로 넓이 = ∫_{0}^{%d} (e^y%s) dy = %s." % ("" if c == 0 else " + %d" % c, m, "" if c == 0 else " + %d" % c, show(v))
        assert near(quad(sp.exp(X) + c, 0, m), val(v))
    ch, an = mcS(r, v, wrong, lo=0, pad=False)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="y축 방향의 넓이·역함수", level="중")


def q6(r):
    if r.random() < 0.6:
        t0 = r.choice([1, 2, -1, sp.log(2), sp.log(3)])
        f = sp.exp(X)
        m = sp.exp(t0)
        tl = m * (X - t0) + m
        lo, hi = (t0, 0) if val(t0) < 0 else (0, t0)
        v = absint(f - tl, [lo, hi])
        p = "곡선 y = e^x 위의 점 (%s, %s)에서의 접선과 곡선 y = e^x 및 y축으로 둘러싸인 도형의 넓이는?" % (show(t0), show(m))
        why = "접선은 y = %s. %s ≤ x ≤ %s에서 곡선이 접선 위에 있으므로(아래로 볼록) 넓이 = ∫_{%s}^{%s} {e^x − (%s)} dx = %s." % (line(m, tidy(m - m * t0)), show(lo), show(hi), show(lo), show(hi), line(m, tidy(m - m * t0)), show(v))
        wrong = [tidy(sp.integrate(f, (X, lo, hi))), tidy(sp.Abs(sp.integrate(tl, (X, lo, hi)))), v + 1, v * 2, v / 2, tidy(v + m / 2), tidy(v + R(1, 2))]
    else:
        k = r.choice([1, 2, 3])
        Yv = sp.Symbol("y")
        # y = ln x 위의 점 (e^k, k) 에서의 접선: x = e^k (y − k + 1)  (y 에 대한 식)
        g = sp.exp(Yv) - sp.exp(k) * (Yv - k + 1)
        v = absint(g.subs(Yv, X), [0, k])
        tl_m = sp.exp(-k)
        p = "곡선 y = ln x 위의 점 (%s, %d)에서의 접선과 곡선 y = ln x 및 x축으로 둘러싸인 도형의 넓이는?" % (show(sp.exp(k)), k)
        why = "접선은 y = %s, 곧 x = %s(y %s). y에 대하여 적분하면 넓이 = ∫_{0}^{%d} {e^y − %s(y %s)} dy = %s." % (
            line(tl_m, k - 1), show(sp.exp(k)), ("− %d" % (k - 1)) if k > 1 else "", k, show(sp.exp(k)), ("− %d" % (k - 1)) if k > 1 else "", show(v))
        why = why.replace("(y )", "y")
        wrong = [tidy(sp.exp(k) - 1), tidy(k * sp.exp(k) - sp.exp(k) + 1), v + 1, v * 2, v / 2, tidy(v + sp.exp(k) / 2), tidy(v + R(1, 2))]
    ch, an = mcS(r, v, wrong, lo=0, pad=True)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="접선과 곡선 사이의 넓이", level="중")


def q7(r):
    k = r.randrange(3)
    if k == 0:
        m = r.choice([1, 2])
        S, side, a, b = X * sp.exp(X), "√{x}e^([[x/2]])", 0, m
        bt = "곡선 y = √{x}e^([[x/2]])와 x축 및 직선 x = %d" % m
    elif k == 1:
        m = r.choice([1, 2])
        S, side, a, b = sp.log(X), "√{ln x}", 1, sp.exp(m)
        bt = "곡선 y = √{ln x}와 x축 및 직선 x = %s" % show(sp.exp(m))
    else:
        c = r.choice([1, 2, 3])
        S, side, a, b = c * c * sp.sin(X), "%s√{sin x}" % ("" if c == 1 else c), 0, PI
        bt = "곡선 y = %s√{sin x} (0 ≤ x ≤ π)와 x축" % ("" if c == 1 else c)
    v = tidy(sp.integrate(S, (X, a, b)))
    assert near(quad(S, a, b), val(v))
    wrong = [v + 1, v - 1, v * 2, v / 2, tidy(sp.integrate(sp.sqrt(S) if k != 2 else c * sp.sqrt(sp.sin(X)), (X, a, b))) if k == 2 else v + R(1, 2), v * sp.sqrt(3) / 4]
    wrong = [w for w in wrong if w.is_real is not False]
    ch, an = mcS(r, v, wrong, lo=0, pad=True)
    return dict(type="mc", prompt="%s%s 둘러싸인 도형을 밑면으로 하는 입체도형이 있다. 이 입체도형을 x축에 수직인 평면으로 자른 단면이 모두 정사각형일 때, 이 입체도형의 부피는?" % (bt, jo(bt, "으로", "로")),
                choices=ch, answer=an, why="x좌표가 x인 단면은 한 변의 길이가 %s인 정사각형이므로 넓이 S(x) = %s. 부피 = ∫_{%s}^{%s} S(x) dx = %s." % (side, ("%ssin x" % ("" if c == 1 else c * c)) if k == 2 else ("xe^x" if k == 0 else "ln x"), show(a), show(b), show(v)),
                topic="입체도형의 부피", level="중")


def q8(r):
    if r.random() < 0.5:
        m = r.choice([1, 2, 3])
        v = sp.exp(T) - sp.exp(m)
        L, z, txt = 2 * m, [m], "e^t − %s" % show(sp.exp(m))
    else:
        c = r.choice([1, 2, 3])
        L = r.choice([2, 3, 4])
        v = PI * sp.sin(PI * T / 2) * c
        txt = "%sπ sin [[πt/2]]" % ("" if c == 1 else c)
        z = [2 * j for j in range(1, L) if 2 * j < L]
    d = absint(v.subs(T, X), [0] + z + [L])
    disp = tidy(sp.integrate(v, (T, 0, L)))
    wrong = [disp, -disp, d + 1, d * 2, d / 2, tidy(d - 2), tidy(sp.Abs(disp) + 1)]
    ch, an = mcS(r, d, wrong, lo=0, pad=True)
    return dict(type="mc", prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t) = %s일 때, t = 0에서 t = %d까지 점 P가 움직인 거리는?" % (txt, L), choices=ch, answer=an,
                why=(("v(t)의 부호가 바뀌는 시각 %s에서 구간을 나누어 ∫|v(t)| dt를 계산하면 %s." % (", ".join("t = %s" % show(zz) for zz in z), show(d))) if z else
                     ("0 ≤ t ≤ %d에서 v(t) ≥ 0이므로 움직인 거리 = ∫_{0}^{%d} v(t) dt = %s." % (L, L, show(d)))) + " (참고: 위치의 변화량은 %s)" % show(disp),
                topic="수직선 위에서 움직인 거리", level="중")


def q9(r):
    k = r.randrange(3)
    if k == 0:
        a, L = r.choice([1, 2, 3]), r.choice([1, 2, 3])
        xs, ys = 3 * a * T ** 2, a * (3 * T - T ** 3)
        txt = "x = %s, y = %s" % (co(3 * a, "t^2"), poly([(3 * a, 1), (-a, 3)], "t"))
        d = sp.integrate(3 * a * (1 + T ** 2), (T, 0, L))
        why = "속력 √{(%s)^2 + (%s)^2} = %s(1 + t^2). 거리 = ∫_{0}^{%d} %s(1 + t^2) dt = %s." % (co(6 * a, "t"), poly([(3 * a, 0), (-3 * a, 2)], "t"), 3 * a, L, 3 * a, show(d))
    elif k == 1:
        c = r.choice([2, 3, 4, 5]); L = sp.log(c)
        xs, ys = sp.exp(T) * sp.cos(T), sp.exp(T) * sp.sin(T)
        txt = "x = e^t cos t, y = e^t sin t"
        d = sp.sqrt(2) * (c - 1)
        why = "속력 √{2}e^t이므로 거리 = ∫_{0}^{ln %d} √{2}e^t dt = %s." % (c, show(d))
    else:
        a = r.choice([1, 2, 3]); L = r.choice([PI, 2 * PI])
        xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
        txt = "x = %s, y = %s" % ("t − sin t" if a == 1 else "%d(t − sin t)" % a, "1 − cos t" if a == 1 else "%d(1 − cos t)" % a)
        d = 4 * a if L == PI else 8 * a
        why = "속력 %s√{2 − 2cos t} = %s sin [[t/2]] (0 ≤ t ≤ 2π). 거리 = ∫_{0}^{%s} %s sin [[t/2]] dt = %s." % ("" if a == 1 else a, 2 * a, show(L), 2 * a, show(d))
    spd = sp.lambdify(T, sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2), "math")
    nn = 20000
    assert near(sum(spd(val(L) * (i + 0.5) / nn) for i in range(nn)) * val(L) / nn, val(d), 1e-6)
    d = sp.sympify(d)
    X1, Y1 = xs.subs(T, L), ys.subs(T, L)
    wrong = [sp.simplify(sp.sqrt(X1 ** 2 + Y1 ** 2)), d + 1, d * 2, d / 2, d - 1, d * sp.sqrt(2) if not d.has(sp.sqrt(2)) else d / sp.sqrt(2), d + 2]
    wrong = [sp.nsimplify(w) if not w.has(sp.exp) else w for w in wrong]
    ch, an = mcS(r, d, wrong, lo=0, pad=True)
    return dict(type="mc", prompt="좌표평면 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 (x, y)가 %s일 때, t = 0에서 t = %s까지 점 P가 움직인 거리는?" % (txt, show(L)),
                choices=ch, answer=an, why=why, topic="평면 위에서 움직인 거리", level="중상")


def q10(r):
    """구분구적 <보기> — 같은 극한을 여러 정적분으로"""
    m = r.choice([2, 3])
    a = r.choice([1, 2])
    S = "lim_{n→∞} ∑_{k=1}^{n} [[1/n]]%s" % pw("%d + [[k/n]]" % a, m)
    v = sp.integrate(X ** m, (X, a, a + 1))
    st = [("%s = ∫_{%d}^{%d} x^%d dx" % (S, a, a + 1, m), "%s = ∫_{0}^{%d} x^%d dx" % (S, a + 1, m)),
          ("%s = ∫_{0}^{1} (x + %d)^%d dx" % (S, a, m), "%s = ∫_{0}^{1} (x + %d)^%d dx" % (S, a + 1, m)),
          ("%s = ∫_{0}^{2} [[1/2]]([[x/2]] + %d)^%d dx" % (S, a, m), "%s = ∫_{0}^{2} ([[x/2]] + %d)^%d dx" % (S, a, m))]
    # 검산: 참인 식은 모두 같은 값, 거짓인 식은 다른 값
    assert sp.simplify(sp.integrate((X + a) ** m, (X, 0, 1)) - v) == 0
    assert sp.simplify(sp.integrate(R(1, 2) * (X / 2 + a) ** m, (X, 0, 2)) - v) == 0
    assert sp.integrate(X ** m, (X, 0, a + 1)) != v and sp.integrate((X + a + 1) ** m, (X, 0, 1)) != v and sp.integrate((X / 2 + a) ** m, (X, 0, 2)) != v
    assert near(riemann(lambda kk, n: (a + kk / n) ** m / n), val(v), 3e-3)
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    lines = ["%s. %s" % ("ㄱㄴㄷ"[i], st[i][0] if truth[i] else st[i][1]) for i in range(3)]
    ch, an = mcSets(r, truth)
    return dict(type="mc", prompt="옳은 것만을 <보기>에서 있는 대로 고른 것은?", box={"title": "보기", "lines": lines}, choices=ch, answer=an,
                why=" ".join([
                    "ㄱ: x_{k} = %d + [[k/n]], Δx = [[1/n]]으로 보면 ∫_{%d}^{%d} x^%d dx이므로 %s" % (a, a, a + 1, m, "옳다." if truth[0] else "주어진 ∫_{0}^{%d} x^%d dx는 구간이 달라 틀리다." % (a + 1, m)),
                    "ㄴ: x_{k} = [[k/n]]으로 보면 ∫_{0}^{1} (x + %d)^%d dx이므로 %s" % (a, m, "옳다." if truth[1] else "주어진 (x + %d)^%d은 틀리다." % (a + 1, m)),
                    "ㄷ: x_{k} = [[2k/n]], Δx = [[2/n]]으로 보면 ∫_{0}^{2} [[1/2]]([[x/2]] + %d)^%d dx이므로 %s" % (a, m, "옳다." if truth[2] else "[[1/2]]이 빠진 주어진 식은 값이 2배라 틀리다."),
                    "극한값은 %s." % show(v)]),
                topic="정적분과 급수의 합(<보기>)", level="중상")


def q11(r):
    if r.random() < 0.5:
        m = r.choice([1, 2])
        em = show(sp.exp(m))
        total = sp.exp(m) - 1
        aa = sp.log((sp.exp(m) + 1) / 2)
        assert sp.simplify(sp.integrate(sp.exp(X), (X, 0, aa)) - total / 2) == 0
        ans = (val(aa), "ln [[%s + 1/2]]" % em)
        cands = [(val(sp.log(sp.exp(m) / 2)), "ln [[%s/2]]" % em), (val(sp.log((sp.exp(m) - 1) / 2)), "ln [[%s − 1/2]]" % em), (m / 2, show(R(m, 2))),
                 (val(sp.log(sp.exp(m) + 1) - 1), "ln (%s + 1) − 1" % em), (val(sp.log(sp.exp(m) + 1)), "ln (%s + 1)" % em), (val(sp.log((sp.exp(m) + 3) / 2)), "ln [[%s + 3/2]]" % em),
                 (val(sp.log((sp.exp(m) + 1) / 4)), "ln [[%s + 1/4]]" % em)]
        p = "곡선 y = e^x와 x축 및 두 직선 x = 0, x = %d%s 둘러싸인 도형의 넓이를 직선 x = a가 이등분할 때, 상수 a의 값은?" % (m, jo(m, "으로", "로"))
        why = "∫_{0}^{a} e^x dx = [[1/2]]∫_{0}^{%d} e^x dx에서 e^a − 1 = [[%s/2]], e^a = [[%s + 1/2]], a = ln [[%s + 1/2]]." % (m, show(total), em, em)
    else:
        m = r.choice([2, 4, 6])
        aa = sp.exp(R(m, 2))
        assert sp.simplify(sp.integrate(1 / X, (X, 1, aa)) - R(m, 2)) == 0
        ws = [sp.exp(m), sp.exp(R(m, 2) + 1), sp.exp(R(m, 2) - 1), sp.Integer(m) / 2, (sp.exp(m) + 1) / 2, sp.exp(m) / 2, sp.exp(R(m, 2)) / 2]
        ans = (val(aa), show(aa))
        cands = [(val(w), show(w)) for w in ws]
        p = "곡선 y = [[1/x]]와 x축 및 두 직선 x = 1, x = %s으로 둘러싸인 도형의 넓이를 직선 x = a가 이등분할 때, 상수 a의 값은?" % show(sp.exp(m))
        why = "∫_{1}^{a} [[1/x]] dx = [[1/2]]∫_{1}^{%s} [[1/x]] dx에서 ln a = %d, a = %s." % (show(sp.exp(m)), m // 2, show(aa))
    ch, an = mcV(r, ans, cands)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="넓이의 이등분", level="상")


def q12(r):
    k = r.randrange(6)
    if k == 0:
        a, b, f, ftxt, P = 0, 1, sp.exp(X), "y = e^x", "P_{k}([[k/n]], e^([[k/n]]))"
    elif k == 1:
        a, b, f, ftxt, P = 1, 2, sp.log(X), "y = ln x", "P_{k}(1 + [[k/n]], ln(1 + [[k/n]]))"
    elif k == 2:
        a, b, f, ftxt, P = 0, 1, sp.exp(2 * X), "y = e^(2x)", "P_{k}([[k/n]], e^([[2k/n]]))"
    elif k == 3:
        a, b, f, ftxt, P = 0, 1, sp.exp(-X), "y = e^(−x)", "P_{k}([[k/n]], e^(−[[k/n]]))"
    elif k == 4:
        a, b, f, ftxt, P = 0, 1, sp.sin(PI * X / 2), "y = sin [[πx/2]]", "P_{k}([[k/n]], sin [[kπ/2n]])"
    else:
        a, b, f, ftxt, P = 0, 1, sp.cos(PI * X / 2), "y = cos [[πx/2]]", "P_{k}([[k/n]], cos [[kπ/2n]])"
    v = tidy(sp.integrate(X * f / 2, (X, a, b)))
    fn = sp.lambdify(X, f, "math")
    assert near(riemann(lambda kk, n: (a + kk / n) * fn(a + kk / n) / 2 / n), val(v), 3e-3)
    wrong = [tidy(2 * v), tidy(v / 2), tidy(sp.integrate(f, (X, a, b))), tidy(sp.integrate(f / 2, (X, a, b))), tidy(v + R(1, 2)), tidy(v - R(1, 4)), tidy(sp.integrate(X * f, (X, a, b)) / 4)]
    ch, an = mcS(r, v, wrong, lo=0, pad=True)
    return dict(type="mc", prompt="자연수 n에 대하여 곡선 %s 위의 점 %s에서 x축에 내린 수선의 발을 H_{k}라 하고, 삼각형 OH_{k}P_{k}의 넓이를 S_{k}라 하자. lim_{n→∞} [[1/n]] ∑_{k=1}^{n} S_{k}의 값은? (단, O는 원점이다.)" % (ftxt, P),
                choices=ch, answer=an,
                why="S_{k} = [[1/2]] × x_{k} × f(x_{k}) (x_{k} = %s)이므로 극한 = ∫_{%d}^{%d} [[1/2]]x%s dx = %s." % ("[[k/n]]" if a == 0 else "1 + [[k/n]]", a, b, {0: "e^x", 1: " ln x", 2: "e^(2x)", 3: "e^(−x)", 4: " sin [[πx/2]]", 5: " cos [[πx/2]]"}[k], show(v)),
                topic="도형의 넓이와 급수의 합", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        k, n = r.choice([2, 3, 4, 5, 6]), r.choice([1, 2, 3])
        v = R(k ** (n + 1), n + 1)
        if v.q in (1, 2, 3) and v < 400:
            break
    S = sp.log(X) ** n / X
    assert near(quad(S, 1, sp.exp(k)), val(v))
    side = "√{[[ln x/x]]}" if n == 1 else "√{[[(ln x)^%d/x]]}" % n
    return dict(type="short", prompt="곡선 y = %s와 x축 및 직선 x = e^%d으로 둘러싸인 도형을 밑면으로 하는 입체도형을 x축에 수직인 평면으로 자른 단면이 모두 정사각형일 때, 이 입체도형의 부피를 구하시오." % (side, k),
                answer=pl(v), accept=acc(v), why="단면의 넓이 S(x) = %s. ln x = t로 치환하면 ∫_{1}^{e^%d} S(x) dx = ∫_{0}^{%d} t^%d dt = %s." % ("[[ln x/x]]" if n == 1 else "[[(ln x)^%d/x]]" % n, k, k, n, show(v)),
                topic="입체도형의 부피", level="중")


def s14(r):
    c, a = r.choice([1, sp.sqrt(3), sp.sqrt(3) / 3]), r.choice([1, 2, 3, 4])
    f, g = a * sp.sin(X), a * c * sp.cos(X)
    sols = sorted(sp.solveset(sp.Eq(f, g), X, sp.Interval(0, 2 * PI)), key=val)
    assert len(sols) == 2
    p1, p2 = sols
    v = absint(f - g, [p1, p2])
    A = "" if a == 1 else str(a)
    cc = sp.nsimplify(a * c)
    gtxt = ("" if cc == 1 else show(cc)) + "cos x"
    model = "%ssin x = %s에서 tan x = %s, 0 ≤ x ≤ 2π에서 x = %s, %s. 이 구간에서 %ssin x ≥ %s이므로 넓이 = ∫_{%s}^{%s} (%ssin x − %s) dx = [−%scos x − %s]_{%s}^{%s} = %s." % (
        A, gtxt, show(c), show(p1), show(p2), A, gtxt, show(p1), show(p2), A, gtxt, A, ("" if cc == 1 else show(cc)) + "sin x", show(p1), show(p2), show(v))
    return dict(type="essay", prompt="0 ≤ x ≤ 2π에서 두 곡선 y = %ssin x, y = %s로 둘러싸인 도형의 넓이를 구하시오. (풀이 과정을 쓰시오.)" % (A, gtxt),
                answer=pl(v), h=48, model=model, keyPoints=["교점 x = %s, %s" % (show(p1), show(p2)), "∫ (sin x − cos x 꼴) dx", show(v)],
                rubric=[{"text": "두 곡선의 교점의 x좌표 %s, %s를 구함" % (show(p1), show(p2)), "points": 3},
                        {"text": "두 곡선의 위아래를 판단하여 넓이를 정적분으로 바르게 나타냄", "points": 3},
                        {"text": "넓이 %s" % show(v), "points": 2}],
                topic="두 곡선 사이의 넓이", level="중상")


def s15(r):
    kk = r.randrange(3)
    m = r.choice([1, 2, 3])
    if kk == 0:
        v = sp.exp(T) - sp.exp(m)
        L, z, txt = 2 * m, m, "e^t − %s" % show(sp.exp(m))
        anti = "e^t − %s%st" % (show(sp.exp(m)), " " if m > 1 else "")
    elif kk == 1:
        v = (T - m) * sp.exp(T)
        L, z, txt = 2 * m, m, "(t − %d)e^t" % m
        anti = "(t − %d)e^t" % (m + 1)
    else:
        v = (T - m) * sp.exp(-T)
        L, z, txt = 2 * m, m, "(t − %d)e^(−t)" % m
        anti = "−(t − %d)e^(−t)" % (m - 1) if m > 1 else "−te^(−t)"
    Fa = {0: sp.exp(T) - sp.exp(m) * T, 1: (T - m - 1) * sp.exp(T), 2: -(T - m + 1) * sp.exp(-T)}[kk]
    assert sp.simplify(sp.diff(Fa, T) - v) == 0          # 풀이에 쓴 부정적분 확인
    assert sp.solve(v, T) == [z]
    disp = tidy(sp.integrate(v, (T, 0, L)))
    d = absint(v.subs(T, X), [0, z, L])
    prompt = ("수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 속도가 v(t) = %s이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 점 P가 운동 방향을 바꾸는 시각을 구하시오.\n(2) t = 0에서 t = %d까지 점 P가 움직인 거리를 구하시오.") % (txt, L)
    model = "(1) v(t) = 0에서 t = %d이고 그 좌우에서 v(t)의 부호가 음에서 양으로 바뀌므로 t = %d. (2) v(t)의 한 부정적분은 %s. 거리 = −∫_{0}^{%d} v(t) dt + ∫_{%d}^{%d} v(t) dt = %s." % (z, z, anti, z, z, L, show(d))
    return dict(type="essay", prompt=prompt, answer="(1) t = %d (2) %s" % (z, pl(d)), h=60, model=model,
                keyPoints=["t = %d" % z, "|v(t)|를 구간을 나누어 적분", show(d)],
                rubric=[{"text": "(1) v(t) = 0인 t = %d의 좌우에서 부호가 바뀜을 보이고 운동 방향을 바꾸는 시각 t = %d" % (z, z), "points": 3},
                        {"text": "(2) 움직인 거리를 ∫_{0}^{%d} |v(t)| dt로 나타내고 t = %d에서 구간을 나눔" % (L, z), "points": 3},
                        {"text": "(2) 부정적분 %s를 이용하여 각 구간의 정적분을 바르게 계산" % anti, "points": 2},
                        {"text": "(2) 움직인 거리 %s (위치의 변화량 %s만 쓰면 이 2점 없음)" % (show(d), show(disp)), "points": 2}],
                topic="수직선 위에서 움직인 거리", level="상")


def s16(r):
    k = r.randrange(3)
    if k == 0:
        c = r.choice([2, 3, 4, 5]); L = sp.log(c)
        xs, ys = sp.exp(T) * sp.cos(T), sp.exp(T) * sp.sin(T)
        txt = "x = e^t cos t, y = e^t sin t"
        vx, vy, spd = "e^t(cos t − sin t)", "e^t(sin t + cos t)", sp.sqrt(2) * sp.exp(T)
        spd_s = "√{2}e^t"
        mid = "{e^t(cos t − sin t)}^2 + {e^t(sin t + cos t)}^2 = 2e^(2t)"
    elif k == 1:
        a = r.choice([1, 2, 3]); L = r.choice([1, 2, 3])
        xs, ys = 3 * a * T ** 2, a * (3 * T - T ** 3)
        txt = "x = %s, y = %s" % (co(3 * a, "t^2"), poly([(3 * a, 1), (-a, 3)], "t"))
        vx, vy, spd = co(6 * a, "t"), poly([(3 * a, 0), (-3 * a, 2)], "t"), 3 * a * (1 + T ** 2)
        spd_s = "%d(1 + t^2)" % (3 * a)
        mid = "(%s)^2 + (%s)^2 = %d(1 + t^2)^2" % (vx, vy, 9 * a * a)
    else:
        a = r.choice([1, 2, 3, 4]); L = 2 * PI
        xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
        txt = "x = %s, y = %s" % ("t − sin t" if a == 1 else "%d(t − sin t)" % a, "1 − cos t" if a == 1 else "%d(1 − cos t)" % a)
        A = "" if a == 1 else str(a)
        vx, vy, spd = "%s(1 − cos t)" % A, "%ssin t" % A, 2 * a * sp.sin(T / 2)
        spd_s = "%d sin [[t/2]]" % (2 * a)
        mid = "%s(2 − 2cos t) = %d sin^2 [[t/2]]" % ("" if a == 1 else str(a * a), 4 * a * a)
    # 속력식 검산
    real_spd = sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2)
    g1, g2 = sp.lambdify(T, real_spd, "math"), sp.lambdify(T, spd, "math")
    assert all(near(g1(tt), g2(tt), 1e-12) for tt in (0.3, 1.2, 2.5, 3.9) if tt <= val(L) + 4)
    d = sp.simplify(sp.integrate(spd, (T, 0, L)))
    nn = 20000
    assert near(sum(g1(val(L) * (i + 0.5) / nn) for i in range(nn)) * val(L) / nn, val(d), 1e-6)
    prompt = ("좌표평면 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 (x, y)가 %s이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 시각 t에서 점 P의 속력을 t에 대한 식으로 나타내시오.\n(2) t = 0에서 t = %s까지 점 P가 움직인 거리를 구하시오.") % (txt, show(L))
    model = "(1) [[dx/dt]] = %s, [[dy/dt]] = %s. (속력)^2 = %s이므로 속력은 %s. (2) 움직인 거리 = ∫_{0}^{%s} %s dt = %s." % (vx, vy, mid, spd_s, show(L), spd_s, show(d))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (spd_s, pl(d)), h=72, model=model,
                keyPoints=["dx/dt = %s, dy/dt = %s" % (vx, vy), "속력 %s" % spd_s, "∫ 속력 dt", show(d)],
                rubric=[{"text": "(1) [[dx/dt]] = %s, [[dy/dt]] = %s" % (vx, vy), "points": 3},
                        {"text": "(1) 속력 √{(dx/dt)^2 + (dy/dt)^2} = %s로 정리함" % spd_s, "points": 3},
                        {"text": "(2) 움직인 거리를 ∫_{0}^{%s} (속력) dt로 나타냄" % show(L), "points": 3},
                        {"text": "(2) 정적분을 바르게 계산함", "points": 2},
                        {"text": "(2) 움직인 거리 %s" % show(d), "points": 3}],
                topic="평면 위에서 움직인 거리", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
