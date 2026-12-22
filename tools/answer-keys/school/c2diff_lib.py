"""미적2-05 「여러 가지 미분법」(c2-diff) 새 생성기(①②③) 공용 — 함수 모음(식 + 표기)과 검산 도구. 2층 문제 검수팀 미적2-2팀(2026-12-22).
범위: 몫의 미분법(tan·sec·csc·cot, x^n(n 정수) 포함), 합성함수의 미분법(x^α, ln|x|, a^x, log_a x 포함), 매개변수·음함수·역함수의 미분법, 이계도함수.
접선의 방정식·극값·그래프(c2-diffapp)는 넣지 않는다. 모든 값은 sympy 로 계산하고 수치 미분으로 한 번 더 확인한다."""
import mpmath
import sympy as sp
from c2new_lib import *          # noqa: F401,F403
from c2new_lib import X, T, Y, E, PI, R, show, pl, acc, val, near, lin, poly, co, ex, M, chk_diff, chk_diff2, NF, F

PI6, PI4, PI3, PI2 = PI / 6, PI / 4, PI / 3, PI / 2


def V(e):
    """값 정리(분모 유리화까지) — show 로 쓸 수 없으면 ValueError"""
    e = sp.simplify(e)
    e = sp.radsimp(sp.nsimplify(e) if not e.has(sp.exp, sp.log, sp.pi) else e)
    show(e); pl(e)
    return e


def okv(e, big=60):
    try:
        v = V(e)
    except Exception:
        return None
    if not v.is_real or abs(val(v)) > big:
        return None
    s = show(v)
    if len(s) > 22:
        return None
    return v


def frac(n, d):
    return "[[%s/%s]]" % (n, d)


def tri(fn, a):
    """sin 2x 표기"""
    return "%s %s" % (fn, co(a))


# ------------------------------------------------------------------ 몫의 미분법
def fam_quot(r, kinds=None):
    """(식, 표기, x0)"""
    k = r.choice(kinds or [0, 0, 1, 2, 3, 4, 5, 6])
    if k == 0:
        while True:
            a, b, c, d = r.choice([1, 2, 3, 4, -1, -2]), r.choice([1, 2, 3, -1, -2, -3, 5]), r.choice([1, 2, 3]), r.choice([1, 2, 3, -1, -2])
            x0 = r.choice([0, 1, -1, 2, -2, 3])
            if a * d - b * c != 0 and c * x0 + d in (1, -1, 2, -2, 3):
                return (a * X + b) / (c * X + d), frac(lin(a, b), lin(c, d)), x0
    if k == 1:
        a, b, c = r.choice([1, 2, 3, -1]), r.choice([0, 1, 2, -1, -2, 3]), r.choice([1, 2, 3, 4])
        return (a * X + b) / (X ** 2 + c), frac(lin(a, b), "x^2 + %d" % c), r.choice([0, 1, -1, 2])
    if k == 2:
        a = r.choice([1, 2, 3, -1, -2])
        x0 = r.choice([x for x in (0, 1, -1, 2, 3) if x + a in (1, -1, 2, -2)])
        return X ** 2 / (X + a), frac("x^2", lin(1, a)), x0
    if k == 3:
        a = r.choice([1, 2, 3])
        return sp.exp(X) / (X + a), frac("e^x", lin(1, a)), r.choice([0, 1, -a + 1])
    if k == 4:
        p = r.choice([1, 2])
        return sp.log(X) / X ** p, frac("ln x", "x" if p == 1 else "x^2"), r.choice([1, E, E ** 2] if p == 1 else [1, E])
    if k == 5:
        c = r.choice([1, 2, 3, 4, 5])
        return c / (X ** 2 + 1), frac(c, "x^2 + 1"), r.choice([1, -1, 2, 3])
    a = r.choice([1, 2, 3])
    return X / sp.exp(a * X), frac("x", ex(a)), r.choice([0, 1, -1])


def fam_recip(r):
    """tan·sec·csc·cot 와 x^n(n은 음의 정수) — (식, 표기, x0)"""
    k = r.choice([0, 0, 1, 2, 3, 4, 4])
    if k == 0:
        return sp.tan(X), "tan x", r.choice([0, PI6, PI4, PI3])
    if k == 1:
        return sp.sec(X), "sec x", r.choice([PI6, PI4, PI3])
    if k == 2:
        return sp.csc(X), "csc x", r.choice([PI6, PI4, PI3])
    if k == 3:
        return sp.cot(X), "cot x", r.choice([PI6, PI4, PI3, PI2])
    a, n = r.choice([1, 2, 3, 4, 6]), r.choice([1, 2, 3])
    b = r.choice([0, 1, 2, 3])
    txt = frac(a, "x" if n == 1 else "x^%d" % n) + (" + %s" % co(b) if b else "")
    return a / X ** n + b * X, txt, r.choice([1, -1, 2])


# ------------------------------------------------------------------ 합성함수의 미분법
SQ = [(0, 1), (0, 4), (3, 16), (4, 9), (1, 3), (2, 5), (1, 8), (2, 12), (3, 7), (4, 20)]      # (x0, c): x0^2 + c 가 제곱수


def fam_comp(r, kinds=None):
    k = r.choice(kinds or list(range(12)))
    if k == 0:
        while True:
            a, b, n = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, -3, 5]), r.choice([3, 4, 5])
            x0 = r.choice([0, 1, -1, 2])
            if a * x0 + b in (1, -1, 2, -2):
                return (a * X + b) ** n, "(%s)^%d" % (lin(a, b), n), x0
    if k == 1:
        a, x0 = r.choice([2, 3, 4, -1, -2]), r.choice([0, 1, -1])
        b = r.choice([kk - a * x0 for kk in (0, 1, 2, -1)])
        return sp.exp(a * X + b), ex(a, q=b), x0
    if k == 2:
        a = r.choice([2, 3, 4])
        fn = r.choice(["sin", "cos", "tan"])
        x0 = r.choice([0, PI / (3 * a), PI / (6 * a), PI / a] if fn != "tan" else [0, PI / (4 * a), PI / (3 * a), PI / a])
        return {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan}[fn](a * X), tri(fn, a), x0
    if k == 3:
        while True:
            a, b, x0 = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3, -1, -2]), r.choice([0, 1, 2])
            if a * x0 + b > 0:
                return sp.log(a * X + b), "ln(%s)" % lin(a, b), x0
    if k == 4:
        while True:
            a, b, x0 = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, 4, 5, 6, -1, -2, 0]), r.choice([0, 1, 2, 3, 4])
            if a * x0 + b in (1, 4, 9) and b != 0:
                return sp.sqrt(a * X + b), "√{%s}" % lin(a, b), x0
    if k == 5:
        x0, c = r.choice([z for z in SQ if z[0] != 0])
        return sp.sqrt(X ** 2 + c), "√{x^2 + %d}" % c, x0
    if k == 6:
        c = r.choice([1, 2, 3, 4, 5])
        return sp.log(X ** 2 + c), "ln(x^2 + %d)" % c, r.choice([1, -1, 2, 3])
    if k == 7:
        a = r.choice([1, 2, -1, -2, 0])
        x0 = r.choice([x for x in (0, 1, -1, 2) if abs(x * x + a * x) <= 3])
        return sp.exp(X ** 2 + a * X), "e^(%s)" % poly([(1, 2), (a, 1)]), x0
    if k == 8:
        while True:
            a, b, n, x0 = r.choice([1, 2, -1, -2, 3]), r.choice([1, 2, -1, -2, 3, -3]), r.choice([2, 3]), r.choice([0, 1, -1, 2])
            if x0 * x0 + a * x0 + b in (1, -1, 2, -2, 3):
                return (X ** 2 + a * X + b) ** n, "(%s)^%d" % (poly([(1, 2), (a, 1), (b, 0)]), n), x0
    if k == 9:
        fn, n = r.choice(["sin", "cos"]), r.choice([2, 2, 3])
        return {"sin": sp.sin, "cos": sp.cos}[fn](X) ** n, "%s^%d x" % (fn, n), r.choice([PI6, PI4, PI3])
    if k == 10:
        a = r.choice([2, 3])
        if r.random() < 0.5:
            return sp.Integer(a) ** X, "%d^x" % a, r.choice([0, 1, 2])
        return sp.log(X) / sp.log(a), "log_{%d} x" % a, r.choice([1, 2, 3, 4])
    c = r.choice([1, 2, 3])
    if r.random() < 0.5:
        return sp.exp(c * sp.sin(X)), "e^(%s)" % ("sin x" if c == 1 else "%d sin x" % c), r.choice([0, PI])
    return sp.log(sp.sin(X)), "ln(sin x)", r.choice([PI6, PI4, PI3, PI2])


# ------------------------------------------------------------------ 이계도함수
def fam_second(r):
    k = r.randrange(10)
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2, 0])
        return (X + a) * sp.exp(X), ("(%s)e^x" % lin(1, a)) if a else "xe^x", r.choice([0, 1, -1])
    if k == 1:
        return X ** 2 * sp.log(X), "x^2 ln x", r.choice([1, E])
    if k == 2:
        a = r.choice([2, 3, -2, -3])
        return sp.exp(a * X), ex(a), r.choice([0, 0, sp.Integer(1) if abs(a) == 2 else 0])
    if k == 3:
        a = r.choice([2, 3, 4])
        fn = r.choice(["sin", "cos"])
        return {"sin": sp.sin, "cos": sp.cos}[fn](a * X), tri(fn, a), r.choice([PI / (2 * a), PI / (6 * a), PI / a, PI / (3 * a)])
    if k == 4:
        c = r.choice([1, 3, 4])
        return sp.log(X ** 2 + c), "ln(x^2 + %d)" % c, r.choice([0, 1, -1])
    if k == 5:
        a = r.choice([1, 2, 3])
        return X / (X + a), frac("x", lin(1, a)), r.choice([0, 1 - a, -a - 1])
    if k == 6:
        while True:
            a, b, n, x0 = r.choice([2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, -3, 5]), r.choice([3, 4]), r.choice([0, 1, -1, 2])
            if a * x0 + b in (1, -1, 2, -2):
                return (a * X + b) ** n, "(%s)^%d" % (lin(a, b), n), x0
    if k == 7:
        return X * sp.sin(X), "x sin x", r.choice([0, PI2, PI])
    if k == 8:
        return sp.exp(X) * sp.sin(X), "e^x sin x", r.choice([0, PI2, PI])
    return X * sp.log(X), "x ln x", r.choice([1, 2, E, sp.Rational(1, 2)])


# ------------------------------------------------------------------ 매개변수
def fam_param(r, kinds=None):
    """(x(t), y(t), 표기, t0)"""
    k = r.choice(kinds or [0, 0, 1, 2, 3, 4, 5])
    if k == 0:
        while True:
            a, b, t0 = r.choice([0, 1, 2, 3, -1, -2]), r.choice([0, 1, 2, 3, -1, -2, -3, 4]), r.choice([1, 2, -1, 3])
            if 2 * t0 + a != 0 and 3 * t0 * t0 + b != 0:
                return T ** 2 + a * T, T ** 3 + b * T, "x = %s, y = %s" % (poly([(1, 2), (a, 1)], "t"), poly([(1, 3), (b, 1)], "t")), t0
    if k == 1:
        a, b = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4, 6])
        cf = lambda c, fn: (fn if c == 1 else "%d%s" % (c, fn))
        return a * sp.cos(T), b * sp.sin(T), "x = %s t, y = %s t" % (cf(a, "cos"), cf(b, "sin")), r.choice([PI6, PI4, PI3])
    if k == 2:
        return T - 1 / T, T + 1 / T, "x = t − [[1/t]], y = t + [[1/t]]", r.choice([2, 3, sp.Rational(1, 2)])
    if k == 3:
        return sp.exp(T) + sp.exp(-T), sp.exp(T) - sp.exp(-T), "x = e^t + e^(−t), y = e^t − e^(−t)", sp.log(r.choice([2, 3]))
    if k == 4:
        a = r.choice([0, 1, 2, 3, -1])
        return sp.log(T), T ** 2 + a * T, "x = ln t, y = %s" % poly([(1, 2), (a, 1)], "t"), r.choice([1, 2, 3])
    return T - sp.sin(T), 1 - sp.cos(T), "x = t − sin t, y = 1 − cos t", r.choice([PI3, PI2, 2 * PI3])


def dydx_param(xs, ys, t0):
    dx, dy = sp.diff(xs, T).subs(T, t0), sp.diff(ys, T).subs(T, t0)
    assert sp.simplify(dx) != 0
    m = sp.simplify(dy / dx)
    # 수치 검산: t0 근처 두 점을 이은 기울기
    h = mpmath.mpf("1e-9")
    fx, fy = sp.lambdify(T, xs, "mpmath"), sp.lambdify(T, ys, "mpmath")
    a = mpmath.mpf(val(t0))
    num = (fy(a + h) - fy(a - h)) / (fx(a + h) - fx(a - h))
    assert near(num, val(m), 1e-5), (xs, ys, t0, m, num)
    return m


# ------------------------------------------------------------------ 음함수
def fam_impl(r, kinds=None):
    """(F(x, y) = 0 의 F, 표기, (p, q)) — 점 (p, q) 는 곡선 위, F_y ≠ 0, 기울기 ≠ 0"""
    for _ in range(2000):
        k = r.choice(kinds or [0, 0, 1, 2, 3, 4, 5])
        p, q = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2])
        if k == 0:
            a = r.choice([1, -1, 3, -3, 4])
            c = p * p + a * p * q + q * q
            Fx = X ** 2 + a * X * Y + Y ** 2 - c
            txt = "x^2 %s %sxy + y^2 = %s" % ("+" if a > 0 else M, "" if abs(a) == 1 else abs(a), NF(c))
        elif k == 1:
            a = r.choice([1, 2, 3, -1, -2])
            c = p ** 3 + q ** 3 - a * p * q
            Fx = X ** 3 + Y ** 3 - a * X * Y - c
            txt = "x^3 + y^3 %s %sxy = %s" % (M if a > 0 else "+", "" if abs(a) == 1 else abs(a), NF(c))
        elif k == 2:
            a, b = r.choice([2, 4, -2, -4, 0]), r.choice([2, 4, -2, 6, 0])
            c = p * p + q * q + a * p + b * q
            Fx = X ** 2 + Y ** 2 + a * X + b * Y - c
            txt = "%s = %s" % (" ".join(["x^2 + y^2"] + [("+ " if cc > 0 else M + " ") + co(abs(cc), v) for cc, v in ((a, "x"), (b, "y")) if cc]), NF(c))
        elif k == 3:
            c = p * p * q + p * q * q
            Fx = X ** 2 * Y + X * Y ** 2 - c
            txt = "x^2y + xy^2 = %s" % NF(c)
        elif k == 4:
            q = 0
            Fx = X * sp.exp(Y) + Y - p
            txt = "xe^y + y = %s" % NF(p)
        else:
            p, q = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3])
            a = r.choice([1, 2, 3])
            c = a * p * p - q ** 3 + p * q
            Fx = a * X ** 2 - Y ** 3 + X * Y - c
            txt = "%s %s y^3 + xy = %s" % (co(a, "x^2"), M, NF(c))
        if k in (0, 1, 3) and abs(p) == abs(q):
            continue
        fy = sp.diff(Fx, Y).subs({X: p, Y: q})
        fx = sp.diff(Fx, X).subs({X: p, Y: q})
        if fy == 0 or fx == 0 or abs(c if k != 4 else p) > 60 or (k != 4 and c == 0):
            continue
        assert Fx.subs({X: p, Y: q}) == 0
        return Fx, txt, (p, q)
    raise AssertionError("음함수 곡선을 못 만듦")


def dydx_impl(Fx, pt):
    p, q = pt
    m = sp.simplify(-sp.diff(Fx, X) / sp.diff(Fx, Y)).subs({X: p, Y: q})
    m2 = sp.idiff(Fx, Y, X).subs({X: p, Y: q})
    assert sp.simplify(m - m2) == 0
    # 수치 검산: x = p ± h 에서 곡선 위의 y 를 풀어 기울기
    h = sp.Rational(1, 10 ** 7)
    ya = sp.nsolve(Fx.subs(X, p + h), Y, q, prec=40)
    yb = sp.nsolve(Fx.subs(X, p - h), Y, q, prec=40)
    assert near((ya - yb) / (2 * h), val(m), 1e-5), (Fx, pt, m)
    return sp.nsimplify(m)


# ------------------------------------------------------------------ 역함수
def fam_inv(r, kinds=None):
    """(f, 표기, 정의역 설명(없으면 ''), k) — f 는 일대일, g'(f(k)) = 1/f'(k)"""
    kk = r.choice(kinds or [0, 0, 1, 2, 3, 4, 5])
    if kk == 0:
        a, b, k = r.choice([1, 2, 3, 4, 5]), r.choice([0, 1, 2, -1, -2, 3]), r.choice([0, 1, -1, 2])
        return X ** 3 + a * X + b, poly([(1, 3), (a, 1), (b, 0)]), "", k
    if kk == 1:
        a = r.choice([1, 2, 3, 4, 5])
        return sp.exp(X) + a * X, "e^x + %s" % co(a), "", 0
    if kk == 2:
        a = r.choice([1, 2, 3, 4])
        return a * X + sp.log(X), "%s + ln x" % co(a), "(x > 0)", 1
    if kk == 3:
        while True:
            b, c, d, k = r.choice([1, 2, 3, -1, -2, -3]), r.choice([1, 2, 3, 4, 5, 6]), r.choice([0, 1, -1, 2]), r.choice([0, 1, -1, 2])
            if b * b - 3 * c < 0:
                return X ** 3 + b * X ** 2 + c * X + d, poly([(1, 3), (b, 2), (c, 1), (d, 0)]), "", k
    if kk == 4:
        return sp.tan(X), "tan x", "(−[[π/2]] < x < [[π/2]])", r.choice([PI4, PI3, PI6])
    a = r.choice([1, 2, 3, 4])
    return X ** 3 + sp.exp(a * X), "x^3 + %s" % ex(a), "", 0


def inv_check(f, k, gp, lo=None):
    """g'(f(k)) = gp 를 수치로 확인: f(x) = c ± h 를 풀어 역함수 값의 차로 기울기"""
    c = f.subs(X, k)
    h = sp.Rational(1, 10 ** 7)
    xa = sp.nsolve(f - (c + h), X, val(k), prec=40)
    xb = sp.nsolve(f - (c - h), X, val(k), prec=40)
    assert near((xa - xb) / (2 * h), val(gp), 1e-5), (f, k, gp)
    # 일대일(증가) 확인: 도함수가 표본점에서 양수
    d = sp.lambdify(X, sp.diff(f, X), "mpmath")
    pts = [mpmath.mpf(t) / 7 for t in range(-70, 71)]
    for t in pts:
        if lo == "pos" and t <= 0:
            continue
        if lo == "tan" and abs(t) >= 1.5:
            continue
        assert d(t) > 0, (f, t)


# ------------------------------------------------------------------ 뽑기
def pick(r, fam, order=1, intx=False, **kw):
    """fam 에서 (식, 표기, x0, 값) — 값이 표기 가능하고 너무 크지 않을 때까지 다시 뽑는다. 수치 미분으로 검산."""
    for _ in range(500):
        f, txt, x0 = fam(r, **kw) if kw else fam(r)
        x0 = sp.sympify(x0)
        if intx and not x0.is_Integer:
            continue
        v = okv(sp.diff(f, X, order).subs(X, x0))
        if v is None:
            continue
        (chk_diff2 if order == 2 else chk_diff)(f, x0, v)
        return f, txt, x0, v
    raise AssertionError("함수를 못 뽑음")


def pick_param(r, **kw):
    for _ in range(500):
        xs, ys, txt, t0 = fam_param(r, **kw)
        m = okv(dydx_param(xs, ys, t0))
        if m is not None and m != 0:
            return xs, ys, txt, sp.sympify(t0), m
    raise AssertionError


def pick_impl(r, **kw):
    for _ in range(500):
        Fx, txt, pt = fam_impl(r, **kw)
        m = dydx_impl(Fx, pt)
        if okv(m) is not None and sp.Rational(m).q <= 12:
            return Fx, txt, pt, sp.Rational(m)
    raise AssertionError


def pick_inv(r, **kw):
    for _ in range(500):
        f, txt, dom, k = fam_inv(r, **kw)
        k = sp.sympify(k)
        gp = okv(1 / sp.diff(f, X).subs(X, k))
        try:
            c = V(f.subs(X, k))
        except Exception:
            continue
        if gp is None:
            continue
        inv_check(f, k, gp, "pos" if "ln" in txt else "tan" if "tan" in txt else None)
        return f, txt, dom, k, c, gp
    raise AssertionError
