#!/usr/bin/env python3
"""미적2-05 「정적분의 활용」(c2-intapp) ② 연산 — 48문항, 20회 (2층 문제 담당, 2026-12-20).
12유형 × 4문항: 급수의 합 → 정적분 값 · (k/n^2) 꼴 급수의 합 · 곡선과 x축 사이의 넓이 · 부호가 바뀌는 곡선의 넓이 · 두 곡선 사이의 넓이 ·
y축 방향 넓이 · 역함수의 정적분 · 단면이 정사각형인 입체의 부피 · 수직선 위의 위치 · 수직선 위에서 움직인 거리 · 평면 위에서 움직인 거리 두 유형(곡선의 길이는 2022 범위가 불확실하여 빼고 점 P(t, f(t))의 움직인 거리로 바꿈).
정답은 sympy 로 계산하고 수치 적분(mpmath)·수치 급수로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_calc
from c2app_lib import jo, X, T, E, R, PI, show, pl, acc, val, near, quad, N, co, poly, ex, fresh, M

META = dict(unit="c2-intapp", tag="기하미적2-08", title="정적분의 활용", grade="기하·미적분2")
LIM = "lim_{n→∞} "


def riemann(fk, n=3000):
    return sum(fk(k, n) for k in range(1, n + 1))


def pw(base, m):
    """거듭제곱 표기: 밑에 + 가 있으면 m = 1 이어도 괄호를 남긴다 ([[3/n]](1 + [[3k/n]]))"""
    if m == 1:
        return "(%s)" % base if ("+" in base or "−" in base) else base
    return "(%s)^%d" % (base, m)


def tidy(v):
    return sp.expand(sp.expand_log(sp.simplify(v), force=True))


@fresh
def c1(r):
    k = r.randrange(6)
    if k == 0:
        m = r.choice([1, 2, 3, 4, 5])
        lab, v, fk = "∑_{k=1}^{n} [[1/n]]%s" % pw("[[k/n]]", m), R(1, m + 1), (lambda kk, n: (kk / n) ** m / n)
    elif k == 1:
        m = r.choice([1, 2, 3])
        lab, v, fk = "∑_{k=1}^{n} [[1/n]]%s" % pw("1 + [[k/n]]", m), R(2 ** (m + 1) - 1, m + 1), (lambda kk, n: (1 + kk / n) ** m / n)
    elif k == 2:
        h, m = r.choice([2, 3]), r.choice([1, 2, 3])
        lab, v, fk = "∑_{k=1}^{n} [[%d/n]]%s" % (h, pw("1 + [[%dk/n]]" % h, m)), sp.integrate(X ** m, (X, 1, 1 + h)), (lambda kk, n: h / n * (1 + h * kk / n) ** m)
    elif k == 3:
        q = r.choice([1, 2, 3])
        lab, v, fk = "∑_{k=1}^{n} [[1/n]]e^([[%sk/n]])" % ("" if q == 1 else q), (sp.exp(q) - 1) / q, (lambda kk, n: math.exp(q * kk / n) / n)
    elif k == 4:
        q = r.choice([1, 2, 3, 4])
        lab, v, fk = "∑_{k=1}^{n} [[1/n + %sk]]" % ("" if q == 1 else q), sp.log(1 + q) / q, (lambda kk, n: 1 / (n + q * kk))
    else:
        c = r.choice([1, 2, 3])
        lab, v, fk = "∑_{k=1}^{n} [[%sπ/n]]sin [[kπ/n]]" % ("" if c == 1 else c), sp.Integer(2 * c), (lambda kk, n: c * math.pi / n * math.sin(kk * math.pi / n))
    v = tidy(v)
    assert near(riemann(fk), val(v), 2e-3)
    return dict(label=LIM + lab, answer=pl(v), accept=acc(v))


@fresh
def c2(r):
    k = r.randrange(4)
    if k == 0:
        m = r.choice([1, 2, 3])
        lab, v, fk = "∑_{k=1}^{n} [[k^%d/n^%d]]" % (m, m + 1), R(1, m + 1), (lambda kk, n: kk ** m / n ** (m + 1))
        lab = lab.replace("k^1/", "k/")
    elif k == 1:
        lab, v, fk = "∑_{k=1}^{n} [[k/n^2]]e^([[k/n]])", sp.Integer(1), (lambda kk, n: kk / n ** 2 * math.exp(kk / n))
    elif k == 2:
        lab, v, fk = "∑_{k=1}^{n} [[k/n^2]]sin [[kπ/n]]", 1 / PI, (lambda kk, n: kk / n ** 2 * math.sin(kk * math.pi / n))
    else:
        m = r.choice([1, 2])
        lab, v, fk = "∑_{k=1}^{n} [[(n + k)^%d/n^%d]]" % (m, m + 1), sp.integrate((1 + X) ** m, (X, 0, 1)), (lambda kk, n: (n + kk) ** m / n ** (m + 1))
        lab = lab.replace("(n + k)^1/n^2", "n + k/n^2")
    v = tidy(v)
    assert near(riemann(fk), val(v), 2e-3)
    return dict(label=LIM + lab, answer=pl(v), accept=acc(v))


def area_x(f, a, b):
    v = tidy(sp.integrate(f, (X, a, b)))
    assert near(quad(sp.lambdify(X, sp.Abs(f), "mpmath"), a, b), val(v), 1e-8)
    return v


@fresh
def c3(r):
    k = r.randrange(6)
    if k == 0:
        m = r.choice([1, 2, 3]); f, t, a, b = sp.exp(X), "y = e^x", 0, m
    elif k == 1:
        m = r.choice([2, 3, 4, 5]); f, t, a, b = 1 / X, "y = [[1/x]]", 1, m
    elif k == 2:
        c = r.choice([1, 2, 3]); f, t, a, b = c * sp.sin(X), "y = %ssin x" % ("" if c == 1 else c), 0, PI
    elif k == 3:
        f, t, a, b = sp.exp(-X), "y = e^(−x)", 0, sp.log(r.choice([2, 3, 4, 5]))
    elif k == 4:
        m = r.choice([1, 2]); f, t, a, b = sp.log(X), "y = ln x", 1, sp.exp(m)
    else:
        m = r.choice([1, 2]); f, t, a, b = sp.exp(2 * X), "y = e^(2x)", 0, sp.log(r.choice([2, 3]))
    v = area_x(f, a, b)
    return dict(label="곡선 %s%s x축, x = %s, x = %s%s 둘러싸인 넓이" % (t, jo(t, "과", "와"), show(a), show(b), jo(show(b), "으로", "로")), answer=pl(v), accept=acc(v))


@fresh
def c4(r):
    k = r.randrange(4)
    if k == 0:
        m = r.choice([2, 3, 4]); f, t, a, b, z = sp.sin(X), "y = sin x", 0, m * PI / 2, [PI * j for j in range(1, m // 2 + 1) if PI * j < m * PI / 2]
    elif k == 1:
        f, t, a, b, z = sp.log(X), "y = ln x", 1 / E, E, [1]
    elif k == 2:
        f, t, a, b, z = sp.cos(X), "y = cos x", 0, PI, [PI / 2]
    else:
        c = r.choice([2, 3, 4]); f, t, a, b, z = sp.exp(X) - c, "y = e^x − %d" % c, 0, r.choice([sp.log(c) + 1, sp.log(2 * c)]), [sp.log(c)]
    pts = [a] + z + [b]
    v = tidy(sum(sp.Abs(sp.integrate(f, (X, pts[i], pts[i + 1]))) for i in range(len(pts) - 1)))
    af = sp.lambdify(X, sp.Abs(f), "mpmath")
    assert near(sum(quad(af, pts[i], pts[i + 1]) for i in range(len(pts) - 1)), val(v), 1e-8)
    for i in range(len(pts) - 1):      # 각 조각 안에서 부호가 일정한지
        mids = [val(f.subs(X, pts[i] + (pts[i + 1] - pts[i]) * R(j, 20))) for j in range(1, 20)]
        assert all(m_ > 0 for m_ in mids) or all(m_ < 0 for m_ in mids)
    return dict(label="곡선 %s%s x축, x = %s, x = %s%s 둘러싸인 넓이" % (t, jo(t, "과", "와"), show(a), show(b), jo(show(b), "으로", "로")), answer=pl(v), accept=acc(v))


@fresh
def c5(r):
    k = r.randrange(4)
    if k == 0:
        c = r.choice([2, 3, 4, 5]); f, g, a, b, t = sp.exp(X), sp.exp(-X), 0, sp.log(c), "y = e^x, y = e^(−x), x = ln %d" % c
    elif k == 1:
        f, g, a, b, t = sp.sin(X), sp.cos(X), PI / 4, 5 * PI / 4, "y = sin x, y = cos x ([[π/4]] ≤ x ≤ [[5π/4]])"
    elif k == 2:
        m = r.choice([1, 2]); f, g, a, b, t = sp.Integer(1) + 0 * X, 1 / X, 1, sp.exp(m), "y = [[1/x]], y = 1, x = %s" % show(sp.exp(m))
    else:
        f, g, a, b, t = (E - 1) * X + 1, sp.exp(X), 0, 1, "y = e^x, y = (e − 1)x + 1"
    v = tidy(sp.integrate(f - g, (X, a, b)))
    assert near(quad(sp.lambdify(X, sp.Abs(f - g), "mpmath"), a, b), val(v), 1e-8)
    return dict(label="%s%s 둘러싸인 넓이" % (t, jo(t, "으로", "로")), answer=pl(v), accept=acc(v))


@fresh
def c6(r):
    k = r.randrange(3)
    Yy = sp.Symbol("y")
    if k == 0:
        m = r.choice([1, 2, 3]); lab, v = "곡선 y = ln x와 y축, y = 0, y = %d%s 둘러싸인 넓이" % (m, jo(m, "으로", "로")), sp.exp(m) - 1
        assert near(quad(sp.exp(X), 0, m), val(v))
    elif k == 1:
        m = r.choice([2, 3, 4]); lab = "곡선 y = √{x}와 y축, y = %d%s 둘러싸인 넓이" % (m, jo(m, "으로", "로"))
        v = R(m ** 3, 3)
        assert near(quad(X ** 2, 0, m), val(v))
    else:
        c = r.choice([2, 3]); m = r.choice([1, 2])
        lab = "곡선 y = ln(x − %d)과 y축, y = 0, y = %d%s 둘러싸인 넓이" % (c, m, jo(m, "으로", "로"))
        v = sp.exp(m) - 1 + c * m
        assert near(quad(sp.exp(X) + c, 0, m), val(v))
    return dict(label=lab, answer=pl(v), accept=acc(v))


@fresh
def c7(r):
    a, b = r.choice([1, 2, 3, 4]), r.choice([1, 2])
    f = X ** 3 + a * X
    top = f.subs(X, b)
    v = b * top - sp.integrate(f, (X, 0, b))
    # 수치: 역함수를 이분법으로 구해 적분
    def g(y):
        lo, hi = 0.0, 10.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if mid ** 3 + a * mid < y: lo = mid
            else: hi = mid
        return lo
    nn = 4000
    num_ = sum(g(float(top) * (i + 0.5) / nn) for i in range(nn)) * float(top) / nn
    assert near(num_, val(v), 1e-5)
    return dict(label="f(x) = %s의 역함수 g(x)에 대하여 ∫_{0}^{%d} g(x) dx" % (poly([(1, 3), (a, 1)]), top), answer=pl(v), accept=acc(v))


@fresh
def c8(r):
    k = r.randrange(5)
    if k == 0:
        m = r.choice([1, 2, 3]); side, S, a, b = "√{e^x}", sp.exp(X), 0, m
    elif k == 1:
        side, S, a, b = "√{sin x}", sp.sin(X), 0, PI
    elif k == 2:
        m = r.choice([1, 2, 3]); side, S, a, b = "√{[[1/x]]}", 1 / X, 1, sp.exp(m)
    elif k == 3:
        m = r.choice([1, 2]); side, S, a, b = "e^x", sp.exp(2 * X), 0, m
    else:
        side, S, a, b = "√{xe^x}", X * sp.exp(X), 0, r.choice([1, 2])
    v = tidy(sp.integrate(S, (X, a, b)))
    assert near(quad(S, a, b), val(v))
    return dict(label="%s ≤ x ≤ %s에서 x축에 수직인 단면이 한 변의 길이 %s인 정사각형인 입체의 부피" % (show(a), show(b), side), answer=pl(v), accept=acc(v))


@fresh
def c9(r):
    k = r.randrange(4)
    x0 = r.randint(-3, 3)
    if k == 0:
        v, txt, L = sp.exp(T), "e^t", r.choice([1, 2, sp.log(2), sp.log(3)])
    elif k == 1:
        v, txt, L = sp.cos(T), "cos t", r.choice([PI / 2, PI / 6, PI])
    elif k == 2:
        v, txt, L = 1 / (T + 1), "[[1/t + 1]]", r.choice([1, 2, E - 1])
    else:
        v, txt, L = sp.sin(PI * T), "π sin πt", r.choice([R(1, 2), 1, 2])
        v = PI * sp.sin(PI * T)
    pos = tidy(x0 + sp.integrate(v, (T, 0, L)))
    assert near(x0 + quad(sp.lambdify(X, v.subs(T, X), "mpmath"), 0, L), val(pos))
    return dict(label="속도 v(t) = %s, t = 0일 때 위치 %s인 점의 t = %s에서의 위치" % (txt, N(x0), show(L)), answer=pl(pos), accept=acc(pos))


@fresh
def c10(r):
    k = r.randrange(4)
    if k == 0:
        m = r.choice([2, 3, 4]); v, txt, L, z = sp.sin(T), "sin t", m * PI, [j * PI for j in range(1, m)]
    elif k == 1:
        m = r.choice([1, 2, 3]); v, txt, L, z = sp.cos(T), "cos t", m * PI, [PI / 2 + j * PI for j in range(m)]
    elif k == 2:
        c = r.choice([2, 3, 4]); v, txt, L, z = sp.exp(T) - c, "e^t − %d" % c, 2 * sp.log(c), [sp.log(c)]
    else:
        m = r.choice([1, 2]); v, txt, L, z = sp.exp(T) - sp.exp(m), "e^t − %s" % show(sp.exp(m)), 2 * m, [m]
    pts = [sp.Integer(0)] + z + [L]
    d = tidy(sum(sp.Abs(sp.integrate(v, (T, pts[i], pts[i + 1]))) for i in range(len(pts) - 1)))
    g = sp.lambdify(T, v, "math")
    nn = 20000
    assert near(sum(abs(g(val(L) * (i + 0.5) / nn)) for i in range(nn)) * val(L) / nn, val(d), 1e-4)
    return dict(label="속도 v(t) = %s인 점이 t = 0에서 t = %s까지 움직인 거리" % (txt, show(L)), answer=pl(d), accept=acc(d))


@fresh
def c11(r):
    k = r.randrange(5)
    if k == 0:
        a = r.choice([1, 2, 3, 4]); L = r.choice([PI, 2 * PI, PI / 2])
        xs, ys, txt, d = a * sp.cos(T), a * sp.sin(T), "x = %scos t, y = %ssin t" % ("" if a == 1 else a, "" if a == 1 else a), a * L
    elif k == 1:
        L = r.choice([1, 2, 3]); xs, ys, txt = 3 * T ** 2, 3 * T - T ** 3, "x = 3t^2, y = 3t − t^3"
        d = sp.integrate(3 + 3 * T ** 2, (T, 0, L))
    elif k == 2:
        a = r.choice([1, 2, 3]); L = 2 * PI
        xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
        txt = "x = %s, y = %s" % ("t − sin t" if a == 1 else "%d(t − sin t)" % a, "1 − cos t" if a == 1 else "%d(1 − cos t)" % a)
        d = 8 * a
    elif k == 3:
        L = sp.log(r.choice([2, 3, 4])); xs, ys, txt = sp.exp(T) * sp.cos(T), sp.exp(T) * sp.sin(T), "x = e^t cos t, y = e^t sin t"
        d = sp.sqrt(2) * (sp.exp(L) - 1)
    else:
        L = r.choice([sp.sqrt(3), sp.sqrt(8), 2 * sp.sqrt(2)]); xs, ys, txt = T ** 2, R(2, 3) * T ** 3, "x = t^2, y = [[2/3]]t^3"
        d = sp.integrate(2 * T * sp.sqrt(1 + T ** 2), (T, 0, L))
    d = sp.sympify(d)
    d = sp.nsimplify(sp.simplify(d)) if not d.has(sp.exp) else sp.simplify(d)
    d = sp.expand(sp.simplify(d))
    spd = sp.lambdify(T, sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2), "math")
    nn = 20000
    assert near(sum(spd(val(L) * (i + 0.5) / nn) for i in range(nn)) * val(L) / nn, val(d), 1e-6)
    return dict(label="점 P(x, y)의 위치 %s일 때 t = 0에서 t = %s까지 움직인 거리" % (txt, show(L)), answer=pl(d), accept=acc(d))


@fresh
def c12(r):
    """점 P(t, f(t)) 가 움직인 거리 — 속력 √{1 + f'(t)^2} 이 간단해지는 꼴"""
    k = r.randrange(3)
    if k == 0:
        b = r.choice([3, 8, 15, 24]); f, txt, ig, a = R(2, 3) * T ** R(3, 2), "[[2/3]]t√{t}", sp.sqrt(1 + T), 0
    elif k == 1:
        b = r.choice([1, 2, 3]); f, txt, ig, a = R(1, 3) * (T ** 2 + 2) ** R(3, 2), "[[1/3]](t^2 + 2)√{t^2 + 2}", T ** 2 + 1, 0
    else:
        b = sp.log(r.choice([2, 3, 4, 5])); f, txt, ig, a = (sp.exp(T) + sp.exp(-T)) / 2, "[[e^t + e^(−t)/2]]", (sp.exp(T) + sp.exp(-T)) / 2, 0
    full = sp.lambdify(T, sp.sqrt(1 + sp.diff(f, T) ** 2), "math")
    gi = sp.lambdify(T, ig, "math")
    assert all(near(full(tt), gi(tt), 1e-12) for tt in (0.2, 0.9, 1.4))
    v = tidy(sp.integrate(ig, (T, a, b)))
    assert near(quad(full, a, b), val(v))
    return dict(label="점 P(x, y)의 위치 x = t, y = %s일 때 t = %s에서 t = %s까지 움직인 거리" % (txt, show(a), show(b)), answer=pl(v), accept=acc(v))


GENS = [g for g in (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
