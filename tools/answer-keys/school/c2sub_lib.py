"""미적분Ⅱ 소단원 4개(c2-series · c2-expdiff · c2-trigdiff · c2-intfn) ①②③ 생성기 공용 도우미 — 2층 문제 검수팀 미적2팀(2026-12-22).
c2app_lib 의 표기·보기 도구(show, pl, acc, mcS …)를 그대로 쓰고, 극한·급수·정적분의 수치 검산 도구만 더한다."""
import math
import mpmath
import sympy as sp
from fractions import Fraction as F
from c2app_lib import *  # noqa: F401,F403
from c2app_lib import _SEEN  # noqa: F401

SUM = "∑_{n=1}^{∞} "
LIMN = "lim_{n→∞} "
LIM0 = "lim_{x→0} "
LIMI = "lim_{x→∞} "


def Q(x):
    """Fraction/int → sympy Rational"""
    x = F(x)
    return sp.Rational(x.numerator, x.denominator)


def racc(x):
    return acc(Q(x))


def numlim(f, x0, side=0, var=X):
    """수치 극한(검산용): x0 가까이에서 mpmath 로 계산. x0 = sp.oo 도 가능."""
    g = sp.lambdify(var, f, "mpmath")
    mpmath.mp.dps = 40
    if x0 == sp.oo:
        return float(g(mpmath.mpf(10) ** 7))
    h = mpmath.mpf(10) ** (-7)
    x0 = mpmath.mpmathify(sp.N(x0, 40))
    if side > 0:
        return float(g(x0 + h))
    if side < 0:
        return float(g(x0 - h))
    return float((g(x0 + h) + g(x0 - h)) / 2)


def chk_lim(f, x0, ans, side=0, eps=2e-5, var=X):
    v = numlim(f, x0, side, var)
    assert abs(v - val(ans)) <= eps * max(1.0, abs(val(ans))), ("극한 검산 실패", f, x0, ans, v)


def chk_d(f, x0, m, eps=1e-6):
    """미분계수 수치 검산"""
    g = sp.lambdify(X, f, "mpmath")
    mpmath.mp.dps = 40
    v = float(mpmath.diff(g, mpmath.mpmathify(sp.N(x0, 40))))
    assert abs(v - val(m)) <= eps * max(1.0, abs(val(m))), ("미분 검산 실패", f, x0, m, v)


def chk_int(f, a, b, ans, pts=(), eps=1e-9):
    """정적분 수치 검산 (pts: 꺾이는 점)"""
    g = sp.lambdify(X, f, "mpmath")
    mpmath.mp.dps = 30
    grid = [mpmath.mpmathify(sp.N(t, 30)) for t in [a] + list(pts) + [b]]
    v = float(mpmath.quad(g, grid))
    assert abs(v - val(ans)) <= eps * max(1.0, abs(val(ans))), ("정적분 검산 실패", f, a, b, ans, v)


def psum(term, N=4000):
    """급수 부분합(float): term(n) 은 Fraction/float"""
    return math.fsum(float(term(n)) for n in range(1, N + 1))


def geo(a, r):
    """등비급수의 합 a/(1−r) — 부분합으로 검산"""
    a, r = F(a), F(r)
    assert abs(r) < 1
    s = a / (1 - r)
    t, acc_ = float(a), 0.0
    for _ in range(3000):
        acc_ += t
        t *= float(r)
    assert abs(acc_ - float(s)) < 1e-7 * max(1.0, abs(float(s))), (a, r)
    return s


def pw(base, e="n"):
    """거듭제곱 표기: 3^n, ([[2/3]])^n, (−[[1/2]])^(n−1)"""
    base = F(base)
    b = N(base)
    if base < 0 or base.denominator != 1:
        b = "(%s)" % b
    return "%s^%s" % (b, e if len(e) == 1 else "(%s)" % e)


def ang(e):
    """각 표기: π/6 → [[π/6]], 0 → 0"""
    return show(e)


def sq_show(p6, p2, den):
    """(p6√6 + p2√2)/den 꼴 표기 → (문제 표기, 정답표 표기, 허용 표기들)"""
    def one(c, s, first):
        a = abs(c)
        body = ("" if a == 1 else str(a)) + s
        if first:
            return (M if c < 0 else "") + body
        return (" %s " % M if c < 0 else " + ") + body
    parts_s = one(p6, "√{6}", True) + one(p2, "√{2}", False)
    parts_p = parts_s.replace("√{6}", "√6").replace("√{2}", "√2").replace(M, "-")
    alt = (one(p2, "√{2}", True) + one(p6, "√{6}", False)).replace("√{6}", "√6").replace("√{2}", "√2").replace(M, "-")
    s = "[[%s/%d]]" % (parts_s, den)
    p = "(%s)/%d" % (parts_p, den)
    accs = [p, s, "(%s)/%d" % (alt, den), p.replace(" ", ""), ("(%s)/%d" % (alt, den)).replace(" ", ""), p.replace("-", M)]
    if p6 < 0 and p2 < 0:      # 둘 다 음수면 − 를 분수 앞으로
        s2, p2_, a2 = sq_show(-p6, -p2, den)
        return M + s2, "-" + p2_, ["-" + p2_, M + s2, M + p2_] + accs
    return s, p, accs


def mcq(r, ans, wrong, lo=None, hi=None, pad=True):
    """mcS + 보기 채우기 규칙: 유리수 정답은 ±1·±2·2배·절반, 상수항이 없는 무리수(−12e, ln 3 …)는 배수, 그 밖(3e − 1 …)은 ±정수.
    (c2app_lib.mcS 의 기본 채우기는 3e − [[3/2]] 같은 어색한 보기를 만들 수 있어 여기서 직접 채운다.)"""
    ans = sp.nsimplify(ans) if isinstance(ans, (int, float)) else sp.sympify(ans)
    pool = list(wrong)
    if pad:
        if ans.is_Rational:
            pool += [ans + 1, ans - 1, ans + 2, ans - 2, 2 * ans, ans / 2, -ans, ans + 3, ans - 3, ans + R(1, 2), ans - R(1, 2)]
        elif sp.expand(ans).as_coeff_Add()[0] == 0:
            pool += [ans * k for k in (2, R(1, 2), 3, R(3, 2), R(1, 3), R(2, 3), 4, -1, R(1, 4))]
        else:
            pool += [ans + 1, ans - 1, ans + 2, ans - 2, ans + 3, ans - 3, ans + 4, ans - 4]
    return mcS(r, ans, pool, lo=lo, hi=hi, pad=False)
