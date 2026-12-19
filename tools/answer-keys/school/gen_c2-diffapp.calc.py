#!/usr/bin/env python3
"""미적2-04 「도함수의 활용」(c2-diffapp) ② 연산 — 48문항, 20회 (2층 문제 담당, 2026-12-20).
12유형 × 4문항: 접선의 기울기 · 접선의 y절편 · 접선의 방정식 · 기울기가 주어진 접선의 접점 · 극값을 갖는 x · 극값 ·
변곡점 · 증가·감소 구간 · 방정식의 실근의 개수 · 부등식이 성립할 조건 · 수직선 위의 속도·가속도 · 평면 위의 속력·가속도의 크기.
정답은 sympy 로 계산하고, 미분은 수치 미분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_calc
from c2app_lib import line, line_acc, X, T, E, R, show, pl, acc, val, near, N, co, poly, ex, fresh, M

META = dict(unit="c2-diffapp", tag="기하미적2-07", title="도함수의 활용", grade="기하·미적분2")


def chk_d(f, x0, m):
    h = 1e-6
    g = sp.lambdify(X, f, "math")
    assert near((g(float(x0) + h) - g(float(x0) - h)) / (2 * h), val(m), 1e-5), (f, x0, m)


def lnarg(a, b):
    return "ln(%s)" % poly([(a, 1), (b, 0)]) if not (a == 1 and b == 0) else "ln x"


def curve(r):
    """(식, 표기, 접점 x0) — 접선의 기울기·y절편이 표기 가능한 값이 되도록"""
    k = r.randrange(8)
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2, 4])
        return sp.exp(a * X), ex(a), r.choice([0, 0, 1])
    if k == 1:
        a, b = r.choice([1, 2, 3]), r.choice([1, 2, 3, -1])
        x0 = r.choice([x for x in (0, 1, 2) if a * x + b > 0])
        return sp.log(a * X + b), lnarg(a, b), x0
    if k == 2:
        return X * sp.exp(X), "xe^x", r.choice([0, 1, -1])
    if k == 3:
        a = r.choice([1, 2, 3])
        return sp.sin(a * X), "sin %s" % co(a), r.choice([0, sp.pi / a])
    if k == 4:
        return X * sp.log(X), "x ln x", r.choice([1, E, E ** 2])
    if k == 5:
        return sp.log(X), "ln x", r.choice([1, E, E ** 2, 2])
    if k == 6:
        a = r.choice([1, 2, 3])
        return sp.exp(X) + a * X, "e^x + %s" % co(a), r.choice([0, 1])
    a = r.choice([2, 3])
    return X - a * sp.cos(X), "x − %dcos x" % a, r.choice([0, sp.pi / 2, sp.pi])


@fresh
def d1(r):
    f, txt, x0 = curve(r)
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    chk_d(f, x0, m)
    return dict(label="곡선 y = %s 위의 x = %s인 점에서의 접선의 기울기" % (txt, show(x0)), answer=pl(m), accept=acc(m))


@fresh
def d2(r):
    f, txt, x0 = curve(r)
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    n = sp.simplify(f.subs(X, x0) - m * x0)
    chk_d(f, x0, m)
    return dict(label="곡선 y = %s 위의 x = %s인 점에서의 접선의 y절편" % (txt, show(x0)), answer=pl(n), accept=acc(n))


@fresh
def d3(r):
    f, txt, x0 = curve(r)
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    n = sp.simplify(f.subs(X, x0) - m * x0)
    chk_d(f, x0, m)
    al = line_acc(m, n)
    return dict(label="곡선 y = %s 위의 x = %s인 점에서의 접선의 방정식" % (txt, show(x0)), answer=al[0], accept=al)


@fresh
def d4(r):
    k = r.randrange(4)
    if k == 0:
        c = r.choice([2, 3, 4, 5, R(1, 2), R(1, 3), R(2, 3)])
        f, txt, m = sp.log(X), "ln x", 1 / sp.Rational(c)
    elif k == 1:
        n = r.choice([1, 2, 3, -1, -2])
        f, txt, m = sp.exp(X), "e^x", sp.exp(n)
    elif k == 2:
        n = r.choice([1, 2, 3, -1, 0])
        f, txt, m = X * sp.log(X), "x ln x", n + 1
    else:
        a = r.choice([2, 3])
        n = r.choice([1, 2, -1])
        f, txt, m = sp.exp(a * X), ex(a), a * sp.exp(a * n)
    sols = [s for s in sp.solve(sp.Eq(sp.diff(f, X), m), X) if s.is_real]
    assert len(sols) == 1
    s = sp.simplify(sols[0])
    return dict(label="곡선 y = %s에 접하고 기울기가 %s인 직선의 접점의 x좌표" % (txt, show(m)), answer=pl(s), accept=acc(s))


def crit_fam(r):
    k = r.randrange(7)
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2, -3])
        return X * sp.exp(a * X), "x" + ex(a)
    if k == 1:
        return X * sp.log(X), "x ln x"
    if k == 2:
        return sp.log(X) / X, "[[ln x/x]]"
    if k == 3:
        a = r.choice([2, 3, 4, 5, 6])
        return sp.exp(X) - a * X, "e^x − %dx" % a
    if k == 4:
        a = r.choice([2, 3, 4, 5, 6])
        return X - a * sp.log(X), "x − %d ln x" % a
    if k == 5:
        a = r.choice([1, 2, -1, -2, 3])
        return (X + a) * sp.exp(X), "(%s)e^x" % poly([(1, 1), (a, 0)])
    a = r.choice([1, 2, 3])
    return X ** 2 - 2 * a * a * sp.log(X), "x^2 − %d ln x" % (2 * a * a)


def one_crit(f):
    cs = [c for c in sp.solve(sp.diff(f, X), X) if c.is_real and (not f.has(sp.log) or c > 0)]
    assert len(cs) == 1, (f, cs)
    c = sp.simplify(cs[0])
    s2 = val(sp.diff(f, X, 2).subs(X, c))
    assert abs(s2) > 1e-9
    return c, ("극솟값" if s2 > 0 else "극댓값")


@fresh
def d5(r):
    f, txt = crit_fam(r)
    c, kind = one_crit(f)
    return dict(label="f(x) = %s가 %s을 갖는 x의 값" % (txt, kind), answer=pl(c), accept=acc(c))


@fresh
def d6(r):
    f, txt = crit_fam(r)
    c, kind = one_crit(f)
    v = sp.simplify(f.subs(X, c))
    v = sp.expand(sp.expand_log(v, force=True))
    return dict(label="f(x) = %s의 %s" % (txt, kind), answer=pl(v), accept=acc(v))


@fresh
def d7(r):
    k = r.randrange(4)
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2, 4])
        f, txt, q = X * sp.exp(a * X), "x" + ex(a), "변곡점의 x좌표"
    elif k == 1:
        a = r.choice([1, 2, 3, 4])
        f, txt, q = sp.log(X ** 2 + a * a), "ln(x^2 + %d)" % (a * a), "변곡점 중 x좌표가 양수인 점의 x좌표"
    elif k == 2:
        a = r.choice([1, 2, -1, 3])
        f, txt, q = (X + a) * sp.exp(-X), "(%s)e^(−x)" % poly([(1, 1), (a, 0)]), "변곡점의 y좌표"
    else:
        a = r.choice([1, 2, 3, 4])
        f = a * X ** 2 + sp.log(X)
        txt = "%s + ln x" % co(a, "x^2")
        q = "변곡점의 x좌표"
    d2 = sp.diff(f, X, 2)
    sols = [s for s in sp.solve(d2, X) if s.is_real and (not f.has(sp.log) or s > 0)]
    if q == "변곡점 중 x좌표가 양수인 점의 x좌표":
        sols = [s for s in sols if s > 0]
    assert len(sols) == 1
    s = sols[0]
    assert val(d2.subs(X, s - R(1, 1000))) * val(d2.subs(X, s + R(1, 1000))) < 0
    ans = s if "x좌표" in q else sp.simplify(f.subs(X, s))
    return dict(label="곡선 y = %s의 %s" % (txt, q), answer=pl(ans), accept=acc(ans))


def ivals(lo, hi, lo_open_only=False):
    """구간 표기 허용 목록: lo < x < hi, lo < x ≤ hi ..."""
    out = []
    def s(v):
        return pl(v)
    if lo is None:
        out = ["x < %s" % s(hi), "x ≤ %s" % s(hi), "x <= %s" % s(hi)]
    elif hi is None:
        out = ["x > %s" % s(lo), "x ≥ %s" % s(lo), "x >= %s" % s(lo)]
    else:
        L = ["<"] if lo_open_only else ["<", "≤"]
        out = ["%s %s x %s %s" % (s(lo), a, b, s(hi)) for a in L for b in ("<", "≤")]
    out += [o.replace("-", M) for o in out] + [o.replace(" ", "") for o in out]
    return list(dict.fromkeys(out))


@fresh
def d8(r):
    k = r.randrange(5)
    if k == 0:
        a = r.choice([1, 2, 3])
        f, txt, word = X * sp.exp(a * X), "x" + ex(a), "증가"
        lo, hi = R(-1, a), None
    elif k == 1:
        a = r.choice([2, 3, 4, 5])
        f, txt, word = X - a * sp.log(X), "x − %d ln x" % a, "감소"
        lo, hi = 0, a
    elif k == 2:
        f, txt, word = sp.log(X) / X, "[[ln x/x]]", "증가"
        lo, hi = 0, E
    elif k == 3:
        a = r.choice([2, 3, 4, 5])
        f, txt, word = sp.exp(X) - a * X, "e^x − %dx" % a, "감소"
        lo, hi = None, sp.log(a)
    else:
        f, txt, word = X ** 2 * sp.exp(X), "x^2e^x", "감소"
        lo, hi = -2, 0
    # 검산: 구간 안 점에서 부호, 밖에서 반대 부호
    d = sp.lambdify(X, sp.diff(f, X), "math")
    inside = (val(lo) + val(hi)) / 2 if lo is not None and hi is not None else (val(lo) + 1 if hi is None else val(hi) - 1)
    sgn = 1 if word == "증가" else -1
    assert sgn * d(inside) > 0
    if hi is not None and (lo is not None or True):
        assert sgn * d(val(hi) + 0.5) < 0 or hi is None
    opn = (k == 1 or k == 2)   # 정의역이 x > 0
    al = ivals(lo, hi, lo_open_only=opn)
    return dict(label="f(x) = %s가 %s하는 x의 값의 범위" % (txt, word), answer=al[0], accept=al)


def count_roots(fn, k, lo, hi, steps=40000):
    n = 0
    xs = [lo + (hi - lo) * i / steps for i in range(steps + 1)]
    prev = None
    for x in xs:
        try:
            v = fn(x) - k
        except (ValueError, ZeroDivisionError, OverflowError):
            prev = None
            continue
        if prev is not None and prev * v < 0 and abs(v - prev) < 5:
            n += 1
        if v == 0:
            n += 1
        prev = v
    return n


@fresh
def d9(r):
    k = r.randrange(3)
    if k == 0:
        kk = r.choice([R(-1, 2), R(-1, 3), R(-1, 4), 1, 2, R(-1, 5), -1])
        lab, fn, lo, hi = "xe^x = %s" % N(kk), (lambda x: x * math.exp(x)), -60, 5
        thr = -1 / math.e
        ans = 0 if kk < thr else (2 if kk < 0 else 1)
    elif k == 1:
        kk = r.choice([R(1, 2), R(1, 3), R(1, 4), R(1, 5), -1, R(-1, 2), 1])
        lab, fn, lo, hi = "[[ln x/x]] = %s" % N(kk), (lambda x: math.log(x) / x), 1e-9, 400
        ans = 1 if kk <= 0 else (2 if kk < 1 / math.e else 0)
    else:
        kk = r.choice([1, 2, 3, 4, -1, -2])
        lab, fn, lo, hi = "e^x = %s" % co(kk, "x"), (lambda x: math.exp(x) / x), -40, 40
        ans = 1 if kk < 0 else (2 if kk > math.e else 0)
    # 수치 검산 (e^x = kx 는 x ≠ 0 에서 e^x/x = k)
    got = count_roots(fn, float(kk), lo, hi) if k != 2 else count_roots(fn, float(kk), -40, -1e-9) + count_roots(fn, float(kk), 1e-9, 40)
    assert got == ans, (lab, got, ans)
    return dict(label="방정식 %s의 서로 다른 실근의 개수" % lab, answer=str(ans), accept=["%d개" % ans])


@fresh
def d10(r):
    k = r.randrange(5)
    if k == 0:
        a = r.choice([1, 2, 3, 4, 5])
        g, txt, rng, want = sp.exp(X) - a * X, "e^x − %s ≥ k" % co(a), "모든 실수 x", "최댓값"
    elif k == 1:
        a = r.choice([1, 2, 3, 4, 5])
        g, txt, rng, want = X - a * sp.log(X), "x − %s ≥ k" % ("ln x" if a == 1 else "%d ln x" % a), "모든 양수 x", "최댓값"
    elif k == 2:
        g, txt, rng, want = X * sp.log(X), "x ln x ≥ k", "모든 양수 x", "최댓값"
    elif k == 3:
        a = r.choice([1, 2, 3])
        g, txt, rng, want = sp.log(X) - a * X, "ln x − %s ≤ k" % co(a), "모든 양수 x", "최솟값"
    else:
        g, txt, rng, want = X * sp.exp(X), "xe^x ≥ k", "모든 실수 x", "최댓값"
    c = [s for s in sp.solve(sp.diff(g, X), X) if s.is_real and (not g.has(sp.log) or s > 0)]
    assert len(c) == 1
    ext = sp.expand(sp.expand_log(sp.simplify(g.subs(X, c[0])), force=True))
    s2 = val(sp.diff(g, X, 2).subs(X, c[0]))
    assert (s2 > 0) == (want == "최댓값")
    return dict(label="%s에 대하여 %s가 성립하는 실수 k의 %s" % (rng, txt, want), answer=pl(ext), accept=acc(ext))


@fresh
def d11(r):
    k = r.randrange(4)
    if k == 0:
        a, b = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4])
        xs, txt = sp.exp(a * T) - b * T, "x = %s − %s" % (ex(a, "t"), co(b, "t"))
        t0 = r.choice([0, sp.log(2)]) if a == 1 else 0
    elif k == 1:
        a = r.choice([1, 2, 3])
        xs, txt = T + a * sp.sin(T), "x = t + %dsin t" % a
        t0 = r.choice([0, sp.pi / 2, sp.pi, sp.pi / 3])
    elif k == 2:
        a = r.choice([1, 2, 4])
        xs, txt = a * sp.log(T + 1) - T, "x = %s − t" % ("ln(t + 1)" if a == 1 else "%d ln(t + 1)" % a)
        t0 = r.choice([0, 1, 3])
    else:
        xs, txt = T * sp.exp(-T), "x = te^(−t)"
        t0 = r.choice([0, 1, 2])
    acc_ = r.random() < 0.5
    q = sp.simplify(sp.diff(xs, T, 2 if acc_ else 1).subs(T, t0))
    q = sp.nsimplify(q) if not q.has(sp.exp) else q
    return dict(label="수직선 위의 점 P의 위치 %s일 때 t = %s에서의 %s" % (txt, show(t0), "가속도" if acc_ else "속도"), answer=pl(q), accept=acc(q))


TRIP = [(4, 3), (6, 8), (8, 6), (12, 5), (8, 15), (12, 9), (6, 8)]


@fresh
def d12(r):
    k = r.randrange(4)
    if k == 0:
        a, w = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3])
        xs, ys = a * sp.cos(w * T), a * sp.sin(w * T)
        txt = "x = %scos %s, y = %ssin %s" % ("" if a == 1 else a, co(w, "t"), "" if a == 1 else a, co(w, "t"))
        t0 = r.choice([0, 1, sp.pi / 4])
    elif k == 1:
        p, q = r.choice(TRIP)
        A = R(p, 2)
        xs, ys = A * T ** 2, q * T
        txt = "x = %s, y = %s" % (poly([(A, 2)], "t"), co(q, "t"))
        t0 = 1
    elif k == 2:
        xs, ys = sp.exp(T) * sp.cos(T), sp.exp(T) * sp.sin(T)
        txt = "x = e^t cos t, y = e^t sin t"
        t0 = sp.log(r.choice([2, 3, 4]))
    else:
        a = r.choice([1, 2, 3])
        xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
        txt = "x = %s, y = %s" % ("t − sin t" if a == 1 else "%d(t − sin t)" % a, "1 − cos t" if a == 1 else "%d(1 − cos t)" % a)
        t0 = r.choice([sp.pi / 3, sp.pi / 2, sp.pi, 2 * sp.pi / 3])
    acc_ = r.random() < 0.4 and k in (0, 3)
    o = 2 if acc_ else 1
    v = sp.sqrt(sp.diff(xs, T, o) ** 2 + sp.diff(ys, T, o) ** 2).subs(T, t0)
    v = sp.nsimplify(sp.simplify(v)) if not v.has(sp.exp) else sp.simplify(v)
    v = sp.radsimp(sp.simplify(v))
    assert near(val(v), math.hypot(val(sp.diff(xs, T, o).subs(T, t0)), val(sp.diff(ys, T, o).subs(T, t0))))
    lab = "점 P(x, y)의 위치 %s일 때 t = %s에서의 %s" % (txt, show(t0), "가속도의 크기" if acc_ else "속력")
    return dict(label=lab, answer=pl(v), accept=acc(v))


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
