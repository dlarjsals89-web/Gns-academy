#!/usr/bin/env python3
"""미적2-05 「정적분의 활용」(c2-intapp) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 담당, 2026-12-20).
범위(2022 개정 미적분Ⅱ [12미적Ⅱ-03-04~07]): 정적분과 급수의 합(구분구적), 곡선과 좌표축·두 곡선 사이의 넓이(y축 기준 포함, 지수·로그·삼각함수),
입체도형의 부피(단면의 넓이), 속도와 거리(수직선·평면 위에서 움직인 거리). 곡선의 길이는 2022 범위가 불확실하여 넣지 않는다(교차 검토 12/20).
회전체의 부피는 2022 개정에서 빠졌으므로 넣지 않는다. 정답은 sympy 로 계산하고 수치 적분으로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_concept
from c2app_lib import jo, X, T, E, R, PI, show, pl, acc, val, near, quad, N, co, poly, M

META = dict(unit="c2-intapp", tag="기하미적2-08", title="정적분의 활용", grade="기하·미적분2")


def riemann(fk, n=4000):
    """fk(k, n) 의 k = 1..n 합 (수치 검산용)"""
    return sum(fk(k, n) for k in range(1, n + 1))


# 구분구적 틀: (표기, 정적분 표기, 값(sympy), 수치 함수 fk)
def pw(base, m):
    """거듭제곱 표기: 밑에 + 가 있으면 m = 1 이어도 괄호를 남긴다 ([[3/n]](1 + [[3k/n]]))"""
    if m == 1:
        return "(%s)" % base if ("+" in base or "−" in base) else base
    return "(%s)^%d" % (base, m)


def sums(r):
    """(급수 표기, 정적분 표기, 값, 수치 fk, 풀이 첫머리)"""
    k = r.randrange(7)
    if k == 0:
        m = r.choice([1, 2, 3, 4])
        return ("∑_{k=1}^{n} [[1/n]]%s" % pw("[[k/n]]", m), "∫_{0}^{1} %s dx" % ("x" if m == 1 else "x^%d" % m), R(1, m + 1), lambda kk, n: (kk / n) ** m / n,
                "Δx = [[1/n]], x_{k} = [[k/n]]으로 놓으면 구간 [0, 1]을 n등분한 것이므로")
    if k == 1:
        m = r.choice([1, 2, 3])
        return ("∑_{k=1}^{n} [[1/n]]%s" % pw("1 + [[k/n]]", m), "∫_{1}^{2} %s dx" % ("x" if m == 1 else "x^%d" % m), R(2 ** (m + 1) - 1, m + 1), lambda kk, n: (1 + kk / n) ** m / n,
                "Δx = [[1/n]], x_{k} = 1 + [[k/n]]으로 놓으면 구간 [1, 2]를 n등분한 것이므로")
    if k == 2:
        q = r.choice([1, 2, 3])
        return ("∑_{k=1}^{n} [[1/n]]e^([[%sk/n]])" % ("" if q == 1 else q), "∫_{0}^{1} e^%s dx" % ("x" if q == 1 else "(%s)" % co(q)), (sp.exp(q) - 1) / q, lambda kk, n: math.exp(q * kk / n) / n,
                "Δx = [[1/n]], x_{k} = [[k/n]]으로 놓으면 f(x) = e^%s에 대하여 구간 [0, 1]을 n등분한 것이므로" % ("x" if q == 1 else "(%s)" % co(q)))
    if k == 3:
        q = r.choice([1, 2, 3])
        return ("∑_{k=1}^{n} [[1/n + %sk]]" % ("" if q == 1 else q), "∫_{0}^{1} [[1/1 + %s]] dx" % co(q), sp.log(1 + q) / q, lambda kk, n: 1 / (n + q * kk),
                "[[1/n + %sk]] = [[1/n]] × [[1/1 + %s]] (x_{k} = [[k/n]])으로 바꾸면" % ("" if q == 1 else q, co(q, "x_{k}")))
    if k == 4:
        return ("∑_{k=1}^{n} [[n/n^2 + k^2]]", "∫_{0}^{1} [[1/1 + x^2]] dx", PI / 4, lambda kk, n: n / (n * n + kk * kk),
                "[[n/n^2 + k^2]] = [[1/n]] × [[1/1 + x_{k}^2]] (x_{k} = [[k/n]])으로 바꾸면")
    if k == 5:
        return ("∑_{k=1}^{n} [[π/n]]sin [[kπ/n]]", "∫_{0}^{π} sin x dx", sp.Integer(2), lambda kk, n: math.pi / n * math.sin(kk * math.pi / n),
                "Δx = [[π/n]], x_{k} = [[kπ/n]]으로 놓으면 구간 [0, π]를 n등분한 것이므로")
    h = r.choice([2, 3])
    m = r.choice([1, 2])
    return ("∑_{k=1}^{n} [[%d/n]]%s" % (h, pw("1 + [[%dk/n]]" % h, m)), "∫_{1}^{%d} %s dx" % (1 + h, "x" if m == 1 else "x^%d" % m), sp.integrate(X ** m, (X, 1, 1 + h)), lambda kk, n: h / n * (1 + h * kk / n) ** m,
            "Δx = [[%d/n]], x_{k} = 1 + [[%dk/n]]으로 놓으면 구간 [1, %d]를 n등분한 것이므로" % (h, h, 1 + h))


# ------------------------------------------------------------------ 빈칸
def g1(r):
    a, h = r.choice([0, 1, 2]), r.choice([1, 2, 3])
    inner = ("[[%sk/n]]" % ("" if h == 1 else h)) if a == 0 else "%d + [[%sk/n]]" % (a, "" if h == 1 else h)
    if r.random() < 0.5:
        p = "연속함수 f(x)에 대하여 lim_{n→∞} ∑_{k=1}^{n} f(%s)[[%d/n]] = ∫_{%d}^{( )} f(x) dx이다." % (inner, h, a)
        ans = a + h
    else:
        p = "연속함수 f(x)에 대하여 lim_{n→∞} ∑_{k=1}^{n} f(%s)[[%d/n]] = ∫_{( )}^{%d} f(x) dx이다." % (inner, h, a + h)
        ans = a
    return dict(prompt=p, answer=str(ans), accept=[], topic="정적분과 급수의 합")


def g2(r):
    s, it, v, fk, _ = sums(r)
    assert near(riemann(fk), val(v), 2e-3)
    return dict(prompt="lim_{n→∞} %s = ( )" % s, answer=pl(v), accept=acc(v), topic="급수의 합을 정적분으로")


def g3(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="함수 f(x)가 닫힌구간 [a, b]에서 연속일 때, 곡선 y = f(x)와 x축 및 두 직선 x = a, x = b로 둘러싸인 도형의 넓이는 ∫_{a}^{b} ( ) dx이다.",
                    answer="|f(x)|", accept=["│f(x)│"], topic="곡선과 x축 사이의 넓이")
    if k == 1:
        return dict(prompt="두 함수 f(x), g(x)가 닫힌구간 [a, b]에서 연속일 때, 두 곡선 y = f(x), y = g(x) 및 두 직선 x = a, x = b로 둘러싸인 도형의 넓이는 ∫_{a}^{b} ( ) dx이다.",
                    answer="|f(x) − g(x)|", accept=["|f(x)-g(x)|", "|g(x) − f(x)|", "|g(x)-f(x)|"], topic="두 곡선 사이의 넓이")
    return dict(prompt="함수 g(y)가 닫힌구간 [c, d]에서 연속일 때, 곡선 x = g(y)와 y축 및 두 직선 y = c, y = d로 둘러싸인 도형의 넓이는 ∫_{c}^{d} ( ) dy이다.",
                answer="|g(y)|", accept=[], topic="곡선과 y축 사이의 넓이")


def g4(r):
    k = r.randrange(6)
    if k == 0:
        m = r.choice([1, 2, 3]); f, txt, a, b = sp.exp(X), "y = e^x", 0, m
    elif k == 1:
        m = r.choice([1, 2, 3]); f, txt, a, b = 1 / X, "y = [[1/x]]", 1, sp.exp(m)
    elif k == 2:
        c = r.choice([1, 2, 3]); f, txt, a, b = c * sp.sin(X), "y = %ssin x" % ("" if c == 1 else c), 0, PI
    elif k == 3:
        c = r.choice([1, 2, 3]); f, txt, a, b = c * sp.cos(X), "y = %scos x" % ("" if c == 1 else c), 0, PI / 2
    elif k == 4:
        m = r.choice([2, 3, 4]); f, txt, a, b = sp.exp(-X), "y = e^(−x)", 0, sp.log(m)
    else:
        m = r.choice([2, 3, 5]); f, txt, a, b = 1 / X, "y = [[1/x]]", 1, m
    v = sp.simplify(sp.integrate(f, (X, a, b)))
    assert near(quad(f, a, b), val(v), 1e-9) and all(val(f.subs(X, a + (b - a) * R(i, 10))) >= 0 for i in range(11))
    return dict(prompt="곡선 %s와 x축 및 두 직선 x = %s, x = %s%s 둘러싸인 도형의 넓이는 ( )이다." % (txt, show(a), show(b), jo(show(b), "으로", "로")), answer=pl(v), accept=acc(v), topic="곡선과 x축 사이의 넓이")


def g5(r):
    if r.random() < 0.5:
        k = r.choice([1, 2])
        f = sp.log(X)
        v = sp.simplify(sp.integrate(f, (X, 1, sp.exp(k))))
        assert near(quad(f, 1, sp.exp(k)), val(v))
        p = "곡선 y = ln x와 x축 및 직선 x = %s%s 둘러싸인 도형의 넓이는 ( )이다." % (("e", "로") if k == 1 else ("e^%d" % k, "으로"))
    else:
        k = r.choice([1, 2, 3])
        v = sp.integrate(sp.exp(Y_), (Y_, 0, k))
        p = "곡선 y = ln x와 y축 및 두 직선 y = 0, y = %d%s 둘러싸인 도형의 넓이는 ( )이다." % (k, jo(k, "으로", "로"))
        assert near(quad(sp.exp(X), 0, k), val(v))
    return dict(prompt=p, answer=pl(v), accept=acc(v), topic="로그함수의 그래프와 넓이")


Y_ = sp.Symbol("y")


def g6(r):
    return dict(prompt="함수 f(x)가 닫힌구간 [a, b]에서 증가하고 연속이며 역함수 g(x)를 가질 때, ∫_{a}^{b} f(x) dx + ∫_{f(a)}^{f(b)} g(x) dx = ( )이다. (단, 0 < a < b, f(a) > 0)",
                answer="bf(b) − af(a)", accept=["bf(b)-af(a)", "b f(b) − a f(a)"], topic="역함수와 넓이")


def g7(r):
    if r.random() < 0.5:
        return dict(prompt="닫힌구간 [a, b]에서 x좌표가 x인 점을 지나고 x축에 수직인 평면으로 자른 단면의 넓이가 S(x)인 입체도형의 부피는 V = ∫_{a}^{b} ( ) dx이다.",
                    answer="S(x)", accept=[], topic="입체도형의 부피")
    return dict(prompt="두 입체도형을 x축에 수직인 평면으로 자른 단면의 넓이가 모든 x에서 같으면 두 입체도형의 ( )는 같다.", answer="부피", accept=[], topic="입체도형의 부피")


def g8(r):
    k = r.randrange(4)
    if k == 0:
        m = r.choice([2, 4, 6]); side, S, a, b = "√{x}", X, 0, m
    elif k == 1:
        m = r.choice([1, 2, 3]); side, S, a, b = "√{e^x}", sp.exp(X), 0, m
    elif k == 2:
        side, S, a, b = "√{sin x}", sp.sin(X), 0, PI
    else:
        m = r.choice([1, 2, 3]); side, S, a, b = "√{[[1/x]]}", 1 / X, 1, sp.exp(m)
    v = sp.simplify(sp.integrate(S, (X, a, b)))
    assert near(quad(S, a, b), val(v))
    return dict(prompt="어떤 입체도형을 x축 위의 점 (x, 0) (%s ≤ x ≤ %s)을 지나고 x축에 수직인 평면으로 자른 단면이 한 변의 길이가 %s인 정사각형일 때, 이 입체도형의 부피는 ( )이다." % (show(a), show(b), side),
                answer=pl(v), accept=acc(v), topic="단면의 넓이와 부피")


def g9(r):
    if r.random() < 0.5:
        return dict(prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t)일 때, 시각 t = a에서 t = b까지 점 P의 위치의 변화량은 ∫_{a}^{b} v(t) dt이고, 움직인 거리는 ∫_{a}^{b} ( ) dt이다.",
                    answer="|v(t)|", accept=[], topic="위치의 변화량과 움직인 거리")
    return dict(prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t)이고 시각 t = 0에서의 위치가 x_{0}일 때, 시각 t에서의 위치는 x_{0} + ∫_{0}^{t} ( ) ds이다.",
                answer="v(s)", accept=[], topic="속도와 위치")


def g10(r):
    k = r.randrange(3)
    if k == 0:
        m = r.choice([1, 2, 3, 4])
        v, L, txt, zs = sp.sin(T), m * PI, "sin t", [j * PI for j in range(1, m)]
    elif k == 1:
        m = r.choice([1, 2, 3])
        v, L, txt, zs = sp.cos(T), m * PI, "cos t", [PI / 2 + j * PI for j in range(m)]
    else:
        c = r.choice([2, 3, 4])
        v, L, txt, zs = sp.exp(T) - c, 2 * sp.log(c), "e^t − %d" % c, [sp.log(c)]
    pts = [sp.Integer(0)] + zs + [L]
    dist = sum(sp.Abs(sp.integrate(v, (T, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))
    disp = sp.integrate(v, (T, 0, L))
    dist = sp.expand(sp.expand_log(sp.simplify(dist), force=True)); disp = sp.expand(sp.expand_log(sp.simplify(disp), force=True))
    g = sp.lambdify(T, v, "math")
    nn = 20000
    assert near(sum(abs(g(val(L) * (i + 0.5) / nn)) for i in range(nn)) * val(L) / nn, val(dist), 1e-4)
    ask = r.choice(["거리", "변화량"])
    ans = dist if ask == "거리" else disp
    w = "점 P가 움직인 거리는" if ask == "거리" else "점 P의 위치의 변화량은"
    return dict(prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t) = %s일 때, t = 0에서 t = %s까지 %s ( )이다." % (txt, show(L), w),
                answer=pl(ans), accept=acc(ans), topic="속도와 거리")


def g11(r):
    if r.random() < 0.7:
        return dict(prompt="좌표평면 위를 움직이는 점 P의 시각 t에서의 위치가 (f(t), g(t))일 때, t = a에서 t = b까지 점 P가 움직인 거리는 ∫_{a}^{b} √{{f'(t)}^2 + ( )^2} dt이다.",
                    answer="g'(t)", accept=["{g'(t)}", "dy/dt"], topic="평면 위에서 움직인 거리")
    return dict(prompt="좌표평면 위를 움직이는 점 P의 시각 t = a에서 t = b까지 움직인 거리는 점 P의 속도의 ( )를 t = a부터 t = b까지 정적분한 값이다.",
                answer="크기", accept=["속력"], topic="평면 위에서 움직인 거리")


def g12(r):
    k = r.randrange(3)
    if k == 0:
        a, m = r.choice([1, 2, 3, 4]), r.choice([1, 2])
        xs, ys, L = a * sp.cos(T), a * sp.sin(T), m * PI
        txt = "x = %scos t, y = %ssin t" % ("" if a == 1 else a, "" if a == 1 else a)
    elif k == 1:
        Tm = r.choice([1, 2, 3])
        xs, ys, L = 3 * T ** 2, 3 * T - T ** 3, Tm
        txt = "x = 3t^2, y = 3t − t^3"
    else:
        a = r.choice([1, 2, 3])
        xs, ys, L = a * (T - sp.sin(T)), a * (1 - sp.cos(T)), 2 * PI
        txt = "x = %s, y = %s" % ("t − sin t" if a == 1 else "%d(t − sin t)" % a, "1 − cos t" if a == 1 else "%d(1 − cos t)" % a)
    spd = sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2)
    gs = sp.lambdify(T, spd, "math")
    num_ = sum(gs(val(L) * (i + 0.5) / 20000) for i in range(20000)) * val(L) / 20000
    if k == 0:
        d = a * L
    elif k == 1:
        d = sp.integrate(3 * (1 + T ** 2), (T, 0, L))
    else:
        d = 8 * a
    assert near(num_, val(d), 1e-6)
    return dict(prompt="좌표평면 위를 움직이는 점 P의 시각 t에서의 위치 (x, y)가 %s일 때, t = 0에서 t = %s까지 점 P가 움직인 거리는 ( )이다." % (txt, show(L)),
                answer=pl(d), accept=acc(d), topic="평면 위에서 움직인 거리")


def g13(r):
    """평면 위의 점 P(t, f(t))가 움직인 거리 (속력 √{1 + f'(t)^2} 이 간단해지는 꼴)"""
    k = r.randrange(3)
    if k == 0:
        b = r.choice([3, 8, 15])
        f, txt, a, ig = R(2, 3) * T ** R(3, 2), "[[2/3]]t√{t}", 0, sp.sqrt(1 + T)
    elif k == 1:
        b = r.choice([1, 2, 3])
        f, txt, a, ig = R(1, 3) * (T ** 2 + 2) ** R(3, 2), "[[1/3]](t^2 + 2)√{t^2 + 2}", 0, T ** 2 + 1
    else:
        b = sp.log(r.choice([2, 3, 4]))
        f, txt, a, ig = (sp.exp(T) + sp.exp(-T)) / 2, "[[e^t + e^(−t)/2]]", 0, (sp.exp(T) + sp.exp(-T)) / 2
    full = sp.lambdify(T, sp.sqrt(1 + sp.diff(f, T) ** 2), "math")
    gi = sp.lambdify(T, ig, "math")
    for tt in (0.3, 0.7, 1.1):
        assert near(full(tt), gi(tt), 1e-12)          # 속력식 정리 확인
    v = sp.simplify(sp.integrate(ig, (T, a, b)))
    assert near(quad(full, a, b), val(v))
    return dict(prompt="좌표평면 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 (x, y)가 x = t, y = %s일 때, t = %s에서 t = %s까지 점 P가 움직인 거리는 ( )이다." % (txt, show(a), show(b)),
                answer=pl(v), accept=acc(v), topic="평면 위에서 움직인 거리")


def g14(r):
    k = r.randrange(3)
    if k == 0:
        a = r.choice([1, 2, 3])
        f, g, txt, lo, hi = sp.exp(X), sp.exp(-X), "y = e^x, y = e^(−x)", 0, sp.log(r.choice([2, 3, 4]))
        p = "두 곡선 %s와 직선 x = %s%s 둘러싸인 도형의 넓이는 ( )이다." % (txt, show(hi), jo(show(hi), "으로", "로"))
    elif k == 1:
        f, g, lo, hi = sp.sin(X), sp.cos(X), PI / 4, 5 * PI / 4
        p = "[[π/4]] ≤ x ≤ [[5π/4]]에서 두 곡선 y = sin x, y = cos x로 둘러싸인 도형의 넓이는 ( )이다."
    else:
        f, g, lo, hi = sp.Integer(1), sp.log(X) * 0 + 1 / X, 1, E
        f = 1 + 0 * X
        p = "곡선 y = [[1/x]]와 두 직선 y = 1, x = e로 둘러싸인 도형의 넓이는 ( )이다."
    v = sp.simplify(sp.integrate(f - g, (X, lo, hi)))
    v = sp.expand(sp.expand_log(v, force=True))
    assert near(quad(sp.lambdify(X, sp.Abs(f - g), "mpmath"), lo, hi), val(v))
    return dict(prompt=p, answer=pl(v), accept=acc(v), topic="두 곡선 사이의 넓이")


def g15(r):
    k = r.choice([1, 2, 3, 4])
    lo = r.choice([0, 1])
    f = X ** k
    v = sp.integrate(f, (X, lo, lo + 1))
    s = "∑_{k=1}^{n} [[1/n]]%s" % pw(("" if lo == 0 else "1 + ") + "[[k/n]]", k)
    return dict(prompt="lim_{n→∞} %s = ∫_{%d}^{%d} ( ) dx" % (s, lo, lo + 1), answer=pl(X ** k), accept=list(dict.fromkeys([pl(X ** k), show(X ** k)])), topic="급수의 합을 정적분으로")


# ------------------------------------------------------------------ 서술형
def e1(r):
    s, it, v, fk, head = sums(r)
    assert near(riemann(fk), val(v), 2e-3)
    return dict(prompt="lim_{n→∞} %s의 값을 정적분으로 나타내어 구하시오." % s,
                model="%s (주어진 극한) = %s = %s." % (head, it, show(v)),
                keyPoints=["Δx와 x_{k}를 정함", it, show(v)],
                rubric=[{"text": "급수의 합을 정적분 %s로 바르게 나타냄(같은 값이 되는 다른 꼴의 정적분도 인정)" % it, "points": 3},
                        {"text": "값 %s" % show(v), "points": 2}])


def e2(r):
    if r.random() < 0.5:
        c = r.choice([2, 3, 4, 5])
        f, g, lo, hi = sp.exp(X), sp.exp(-X), 0, sp.log(c)
        v = sp.simplify(sp.integrate(f - g, (X, lo, hi)))
        p = "두 곡선 y = e^x, y = e^(−x)와 직선 x = ln %d%s 둘러싸인 도형의 넓이를 구하시오." % (c, jo(c, "으로", "로"))
        model = "두 곡선은 x = 0에서 만나고, 0 ≤ x ≤ ln %d에서 e^x ≥ e^(−x)이다. 넓이 = ∫_{0}^{ln %d} (e^x − e^(−x)) dx = [e^x + e^(−x)]_{0}^{ln %d} = %d + [[1/%d]] − 2 = %s." % (c, c, c, c, c, show(v))
        key = ["교점 x = 0", "∫_{0}^{ln %d} (e^x − e^(−x)) dx" % c, show(v)]
    else:
        a = r.choice([1, 2, 3])
        f, g, lo, hi = a * sp.sin(X), a * sp.cos(X), PI / 4, 5 * PI / 4
        v = sp.simplify(sp.integrate(f - g, (X, lo, hi)))
        A = "" if a == 1 else str(a)
        p = "두 곡선 y = %ssin x, y = %scos x (0 ≤ x ≤ 2π)로 둘러싸인 도형의 넓이를 구하시오." % (A, A)
        model = "%ssin x = %scos x에서 tan x = 1, x = [[π/4]], [[5π/4]]. 이 사이에서 sin x ≥ cos x이므로 넓이 = ∫_{π/4}^{5π/4} %s(sin x − cos x) dx = %s[−cos x − sin x]_{π/4}^{5π/4} = %s." % (A, A, A, A, show(v))
        key = ["교점 x = [[π/4]], [[5π/4]]", "∫ (sin x − cos x) dx", show(v)]
    assert near(quad(sp.lambdify(X, sp.Abs(f - g), "mpmath"), lo, hi), val(v))
    return dict(prompt=p, model=model, keyPoints=key,
                rubric=[{"text": "두 곡선의 교점(적분 구간)과 위아래를 바르게 정함", "points": 2},
                        {"text": "넓이를 정적분으로 바르게 나타냄: %s" % key[1], "points": 1},
                        {"text": "넓이 %s" % show(v), "points": 2}])


def e3(r):
    m = r.choice([1, 2, 3])
    v = sp.exp(T) - sp.exp(m)
    disp = sp.simplify(sp.integrate(v, (T, 0, 2 * m)))
    dist = sp.simplify(sp.integrate(-v, (T, 0, m)) + sp.integrate(v, (T, m, 2 * m)))
    assert sp.simplify(dist - (sp.exp(m) - 1) ** 2) == 0
    g = sp.lambdify(T, v, "math")
    assert near(sum(abs(g(2 * m * (i + 0.5) / 100000)) for i in range(100000)) * 2 * m / 100000, val(dist), 1e-5)
    em = show(sp.exp(m))
    ask = r.choice(["거리", "둘 다"])
    return dict(prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t) = e^t − %s일 때, t = 0에서 t = %d까지 점 P의 위치의 변화량과 움직인 거리를 각각 구하고, 두 값이 다른 이유를 설명하시오." % (em, 2 * m),
                model="위치의 변화량 = ∫_{0}^{%d} v(t) dt = %s. t = %d에서 v(t)의 부호가 음에서 양으로 바뀌므로(운동 방향이 바뀜) 움직인 거리 = ∫_{0}^{%d} |v(t)| dt = ∫_{0}^{%d} (%s − e^t) dt + ∫_{%d}^{%d} (e^t − %s) dt = %s. 거리는 방향과 관계없이 |v(t)|를 적분하므로 변화량과 다르다." % (
                    2 * m, show(disp), m, 2 * m, m, em, m, 2 * m, em, show(sp.expand(dist))),
                keyPoints=["변화량 %s" % show(disp), "t = %d에서 방향이 바뀜" % m, "거리 %s" % show(sp.expand(dist))],
                rubric=[{"text": "위치의 변화량 %s" % show(disp), "points": 2},
                        {"text": "t = %d에서 운동 방향이 바뀌므로 |v(t)|를 구간을 나누어 적분해야 함을 설명" % m, "points": 1},
                        {"text": "움직인 거리 %s" % show(sp.expand(dist)), "points": 2}])


if __name__ == "__main__":
    run_concept(META, [g1, g15, g2, g3, g4, g5, g14, g6, g7, g8, g9, g10, g11, g12, g13], [e1, e2, e3])
