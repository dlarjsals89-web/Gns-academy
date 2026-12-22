"""미적2-08 「치환적분과 부분적분」(c2-int) 새 생성기(①②③) 공용 — 정적분 모음(식 + 표기 + 구간)과 검산. 2층 문제 검수팀 미적2-2팀(2026-12-22).
범위: 치환적분법(일차식 치환 ∫f(ax+b)dx, g(x) = t 치환, ∫f'(x)/f(x)dx, 삼각·지수·로그·무리 치환), 부분적분법(한 번·두 번).
넓이·부피·속도(c2-intapp), 정적분과 급수의 합(c2-intapp 로 본다)은 넣지 않는다.
모든 값은 sympy 적분으로 계산하고 mpmath 수치적분으로 한 번 더 확인한다."""
import mpmath
import sympy as sp
from c2new_lib import *          # noqa: F401,F403
from c2new_lib import X, T, E, PI, R, show, pl, acc, val, near, lin, poly, co, ex, M, NF, F, quad
from c2diff_lib import V, okv, frac

PI6, PI4, PI3, PI2 = PI / 6, PI / 4, PI / 3, PI / 2
INT = "∫_{%s}^{%s} %s dx"


def itxt(body, lo, hi):
    return INT % (show(lo), show(hi), body)


def cf(c, body, paren=False):
    """계수 c 를 앞에 붙인 표기: cf(1,'x')='x', cf(3,'sin x')='3sin x' → 삼각·ln 앞은 한 칸"""
    if c == 1:
        return body
    sp_ = " " if body[:3] in ("sin", "cos", "tan", "ln ", "ln(") else ""
    return (M if c == -1 else NF(c)) + sp_ + body


# ------------------------------------------------------------------ 치환적분
def s_linpow(r):
    while True:
        a, b, n = r.choice([1, 2, 3, -1, 2]), r.choice([1, -1, 2, -2, 0, 3]), r.choice([2, 3, 4, 5])
        lo, hi = r.choice([(0, 1), (0, 1), (1, 2), (-1, 0), (0, 2)])
        if b != 0 and abs(a * hi + b) <= 3 and abs(a * lo + b) <= 3:
            return (a * X + b) ** n, "(%s)^%d" % (lin(a, b), n), lo, hi


def s_linfn(r):
    k = r.randrange(5)
    a = r.choice([2, 3, 4])
    if k == 0:
        b = r.choice([0, 0, 1, -1])
        return sp.exp(a * X + b), ex(a, q=b), 0, 1
    if k == 1:
        return sp.sin(a * X), "sin %s" % co(a), 0, r.choice([PI / a, PI / (2 * a), PI / (3 * a)])
    if k == 2:
        return sp.cos(a * X), "cos %s" % co(a), 0, r.choice([PI / (2 * a), PI / (6 * a), PI / (4 * a) if a != 3 else PI / 6])
    if k == 3:
        b, c = r.choice([1, 1, 2, 3]), r.choice([1, 2, 3, 4, 6])
        hi = r.choice([h for h in (1, 2, 3, 4) if (a * h + b) % b == 0])
        return c / (a * X + b), frac(c, lin(a, b)), 0, hi
    return sp.exp(-a * X), ex(-a), 0, 1


def s_poly(r):
    """kx(x^2 + c)^n, kx^2(x^3 + c)^n"""
    if r.random() < 0.75:
        c, n, k = r.choice([1, -1, 2, -2]), r.choice([2, 3, 4]), r.choice([1, 2, 4, 6, 3])
        lo, hi = r.choice([(0, 1), (1, 2)]) if c == -2 else (0, 1)
        return k * X * (X ** 2 + c) ** n, "%s(%s)^%d" % (co(k), poly([(1, 2), (c, 0)]), n), lo, hi
    c, n, k = r.choice([1, -1]), r.choice([2, 3]), r.choice([1, 3, 6])
    return k * X ** 2 * (X ** 3 + c) ** n, "%s(%s)^%d" % (co(k, "x^2"), poly([(1, 3), (c, 0)]), n), 0, 1


def s_exp(r):
    k = r.randrange(4)
    c = r.choice([1, 2, 4, 6])
    if k == 0:
        return c * X * sp.exp(X ** 2), "%se^(x^2)" % co(c), 0, 1
    if k == 1:
        return c * X * sp.exp(-X ** 2), "%se^(−x^2)" % co(c), 0, 1
    if k == 2:
        return c * sp.exp(sp.sin(X)) * sp.cos(X), "%se^(sin x) cos x" % ("" if c == 1 else c), 0, r.choice([PI2, PI6, PI])
    return c * X ** 2 * sp.exp(X ** 3), "%se^(x^3)" % co(c, "x^2"), 0, 1


def s_trig(r):
    n, c = r.choice([2, 3, 4]), r.choice([1, 1, 2, 3])
    k = r.randrange(3)
    if k == 0:
        return c * sp.sin(X) ** n * sp.cos(X), cf(c, "sin^%d x cos x" % n), 0, r.choice([PI2, PI6, PI2])
    if k == 1:
        return c * sp.cos(X) ** n * sp.sin(X), cf(c, "cos^%d x sin x" % n), 0, r.choice([PI2, PI3, PI])
    a = r.choice([1, 2, 3])
    return c * (a + sp.sin(X)) ** 2 * sp.cos(X), "%s(%d + sin x)^2 cos x" % ("" if c == 1 else c, a), 0, PI2


def s_ln(r):
    n, c = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4, 6])
    hi = r.choice([E, E, E ** 2, E ** 3])
    k = r.randrange(3)
    if k < 2:
        top = "%sln x" % ("" if c == 1 else "%d " % c) if n == 1 else "%s(ln x)^%d" % ("" if c == 1 else c, n)
        return c * sp.log(X) ** n / X, frac(top, "x"), 1, hi
    a = r.choice([1, 2, 3])
    return c * (sp.log(X) + a) ** 2 / X, frac("%s(ln x + %d)^2" % ("" if c == 1 else c, a), "x"), 1, E


FOF = [(1, 1, 2), (2, 2, 3), (3, 3, 4), (2, 4, 2), (1, 3, R(4, 3)), (3, 1, 10), (2, 1, 5), (1, 2, R(3, 2)), (4, 4, 5), (3, 9, 2)]   # (상한 a, c, (a^2+c)/c)


def s_fof(r):
    """∫ f'(x)/f(x) dx 꼴"""
    k = r.randrange(6)
    c = r.choice([1, 1, 2, 3, 4])
    if k == 0:
        a, d, ratio = r.choice([z for z in FOF if z[2] == int(z[2])])
        return 2 * c * X / (X ** 2 + d), frac(co(2 * c), "x^2 + %d" % d), 0, a
    if k == 1:
        return c * sp.tan(X), cf(c, "tan x"), 0, r.choice([PI4, PI3])
    if k == 2:
        return c * sp.cos(X) / sp.sin(X), frac(cf(c, "cos x"), "sin x"), r.choice([PI6, PI4]), PI2
    if k == 3:
        return c * sp.sin(X) / (1 + sp.cos(X)), frac(cf(c, "sin x"), "1 + cos x"), 0, r.choice([PI2, PI3])
    if k == 4:
        return c * sp.exp(X) / (sp.exp(X) + 1), frac("%se^x" % ("" if c == 1 else c), "e^x + 1"), 0, sp.log(r.choice([3, 5, 7]))
    b = r.choice([1, 3])
    hi = r.choice([h for h in (1, 2, 3) if ((h * h + b * h + 1)) in (3, 5, 7, 11, 13)])
    return c * (2 * X + b) / (X ** 2 + b * X + 1), frac(lin(2 * c, b * c), poly([(1, 2), (b, 1), (1, 0)])), 0, hi


SQR = [(3, 16), (4, 9), (1, 3), (2, 5), (1, 8), (2, 12), (3, 7), (4, 20), (1, 0), (2, 0)]


def s_root(r):
    k = r.randrange(4)
    if k == 0:
        a, c = r.choice([z for z in SQR if z[1] in (16, 9, 3)])
        return X * sp.sqrt(X ** 2 + c), "x√{x^2 + %d}" % c, 0, a
    if k == 1:
        a, c = r.choice([z for z in SQR if z[1] in (16, 9)])
        return X / sp.sqrt(X ** 2 + c), frac("x", "√{x^2 + %d}" % c), 0, a
    if k == 2:
        a, b = r.choice([(1, 1), (2, 1), (3, 1), (1, 4), (5, 4), (4, 1)])
        hi = r.choice([h for h in (1, 2, 3, 4, 5, 6, 8) if sp.sqrt(a * h + b).is_Integer])
        return sp.sqrt(a * X + b), "√{%s}" % lin(a, b), 0, hi
    c = r.choice([1, 2, 3])
    return c * X * sp.sqrt(1 - X ** 2), "%s√{1 − x^2}" % co(c), 0, 1


# ------------------------------------------------------------------ 부분적분
def p_exp(r):
    k = r.randrange(4)
    a, b = r.choice([1, 2, 3, -1]), r.choice([0, 1, 2, -1, 3])
    if k == 2:
        a = abs(a)
    if k == 0:
        return (a * X + b) * sp.exp(X), ("(%s)e^x" % lin(a, b)) if b else "%se^x" % co(a), 0, r.choice([1, 1, 2])
    if k == 1:
        c = r.choice([2, 3])
        return X * sp.exp(c * X), "x" + ex(c), 0, 1
    if k == 2:
        return (a * X + b) * sp.exp(-X), ("(%s)e^(−x)" % lin(a, b)) if b else "%se^(−x)" % co(a), 0, 1
    return X * sp.exp(X), "xe^x", 0, sp.log(r.choice([2, 3, 4]))


def p_ln(r):
    k = r.randrange(4)
    if k == 0:
        n = r.choice([0, 1, 2, 3])
        return X ** n * sp.log(X), ["ln x", "x ln x", "x^2 ln x", "x^3 ln x"][n], 1, r.choice([E, E, E ** 2] if n < 2 else [E])
    if k == 1:
        a, b = r.choice([2, 4, 6]), r.choice([1, 2, 3, -1])
        return (a * X + b) * sp.log(X), "(%s)ln x" % lin(a, b), 1, E
    if k == 2:
        return sp.log(X) / X ** 2, frac("ln x", "x^2"), 1, r.choice([E, E ** 2])
    a = r.choice([1, 1, 2])
    return sp.log(X + a), "ln(%s)" % lin(1, a), 0, r.choice([1, E - a] if a == 1 else [E - a])


def p_trig(r):
    k = r.randrange(4)
    a, b = r.choice([1, 2, 3]), r.choice([0, 0, 1, 2, -1])
    body = ("(%s)" % lin(a, b)) if b else co(a)
    if k == 0:
        return (a * X + b) * sp.sin(X), "%s%ssin x" % (body, "" if b else " "), 0, r.choice([PI2, PI])
    if k == 1:
        return (a * X + b) * sp.cos(X), "%s%scos x" % (body, "" if b else " "), 0, r.choice([PI2, PI])
    c = r.choice([2, 3])
    if k == 2:
        return X * sp.sin(c * X), "x sin %s" % co(c), 0, r.choice([PI / c, PI / (2 * c)])
    return X * sp.cos(c * X), "x cos %s" % co(c), 0, r.choice([PI / c, PI / (2 * c)])


def p_twice(r):
    k = r.randrange(5)
    if k == 0:
        a, b = r.choice([0, 1, 2, -1, -2, 3]), r.choice([0, 1, 2, -1, 3])
        p = poly([(1, 2), (a, 1), (b, 0)])
        return (X ** 2 + a * X + b) * sp.exp(X), ("(%s)e^x" % p) if (a or b) else "x^2e^x", 0, 1
    if k == 1:
        return sp.log(X) ** 2, "(ln x)^2", 1, r.choice([E, E ** 2])
    if k == 2:
        return X ** 2 * sp.sin(X), "x^2 sin x", 0, r.choice([PI2, PI])
    if k == 3:
        return X ** 2 * sp.cos(X), "x^2 cos x", 0, r.choice([PI2, PI])
    return X ** 2 * sp.exp(-X), "x^2e^(−x)", 0, r.choice([1, 2])


# ------------------------------------------------------------------ 뽑기
def pick_int(r, fam, big=60, nonzero=True):
    """(식, 표기, 아래끝, 위끝, 값) — sympy 적분값이 표기 가능할 때까지. mpmath 수치적분으로 검산."""
    for _ in range(500):
        f, txt, lo, hi = fam(r)
        lo, hi = sp.sympify(lo), sp.sympify(hi)
        v = okv(sp.integrate(f, (X, lo, hi)), big=big)
        if v is None or (nonzero and v == 0):
            continue
        from c2app_lib import _logfix
        if isinstance(v, sp.log):          # ln 16 → 4 ln 2 (ln 6 처럼 거듭제곱이 아니면 그대로)
            v = _logfix(v)
        num = quad(f, val(lo), val(hi))
        assert near(num, val(v), 1e-9), (f, lo, hi, v, num)
        return f, txt, lo, hi, v
    raise AssertionError("정적분을 못 뽑음: %s" % fam.__name__)
