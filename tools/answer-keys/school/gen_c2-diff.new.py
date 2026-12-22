#!/usr/bin/env python3
"""미적2-05 「여러 가지 미분법」(c2-diff) ③ 응용·심화 학교 시험형 20회 — 새 범위(2022 개정 미적분Ⅱ): 몫의 미분법, 합성함수의 미분법,
매개변수·음함수·역함수의 미분법, 이계도함수. (2층 문제 검수팀 미적2-2팀, 2026-12-22)
지수·로그·삼각함수의 극한과 도함수 공식 자체(c2-expdiff·c2-trigdiff), 접선의 방정식·극값(c2-diffapp)을 묻는 문항은 넣지 않는다.
모든 정답은 sympy 로 계산하고 수치 미분(중심차분)·수치 역함수로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import random
import mpmath
import sympy as sp
from common import run
from c2diff_lib import *       # noqa: F401,F403
from c2diff_lib import X, T, Y, E, PI, R, show, pl, acc, val, near, M, NF, F, mcX, ints, pick, pick_param, pick_impl, pick_inv, fam_quot, fam_recip, fam_comp, \
    fam_second, okv, V, poly, lin, co, par, josa, jo, frac, inv_check, chk_diff

META = dict(unit="c2-diff", tag="미적2-05", title="여러 가지 미분법", grade="기하·미적분2")


def fx0(x0, d="'"):
    return "f%s(%s)" % (d, show(x0))


def D(f, x0, o=1):
    return sp.diff(f, X, o).subs(X, x0)


# ------------------------------------------------------------------ 선택형
def q1(r):
    f, txt, x0, v = pick(r, fam_quot, kinds=[0, 0, 1, 2, 5])
    num, den = sp.fraction(sp.together(f))
    n, d, n1, d1 = [e.subs(X, x0) for e in (num, den, sp.diff(num, X), sp.diff(den, X))]
    assert sp.simplify((n1 * d - n * d1) / d ** 2 - v) == 0          # 몫의 미분법 공식으로 다시 계산
    wrong = [(n1 * d + n * d1) / d ** 2, (n * d1 - n1 * d) / d ** 2, (n1 * d - n * d1) / d, n1 / d1 if d1 != 0 else v + 1, n1 / d]
    ch, a = mcX(r, v, wrong)
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (txt, fx0(x0)), choices=ch, answer=a,
                why="몫의 미분법: f'(x) = [[(분자)'(분모) − (분자)(분모)'/(분모)^2]]. x = %s%s 대입하면 [[%s × %s − %s × %s/%s^2]] = %s."
                % (show(x0), jo(show(x0), "을", "를"), par(show(n1)), par(show(d)), par(show(n)), par(show(d1)), par(show(d)), show(v)), topic="몫의 미분법", level="하")


def q2(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[0, 1, 3])
    k = 0 if f.is_Pow else (1 if f.has(sp.exp) else 3)
    if k == 0:
        base, n = f.as_base_exp()
        a = sp.diff(base, X)
        wrong = [n * base.subs(X, x0) ** (n - 1), a * base.subs(X, x0) ** (n - 1), n * a * base.subs(X, x0) ** n, -v]
        why = "y = (ax + b)^n이면 y' = an(ax + b)^(n−1). f'(%s) = %s." % (show(x0), show(v))
    elif k == 1:
        a = sp.diff(sp.log(f), X)
        wrong = [f.subs(X, x0), v / a ** 2, v * a, -v, a]
        why = "y = e^(ax+b)이면 y' = ae^(ax+b). f'(%s) = %s." % (show(x0), show(v))
    else:
        inner = f.args[0]
        a = sp.diff(inner, X)
        wrong = [1 / inner.subs(X, x0), a * a / inner.subs(X, x0), sp.Integer(a), 1 / (a * inner.subs(X, x0)), -v]
        why = "y = ln(ax + b)이면 y' = [[a/ax + b]]. f'(%s) = %s." % (show(x0), show(v))
    ch, an = mcX(r, v, wrong)
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (txt, fx0(x0)), choices=ch, answer=an, why=why, topic="합성함수의 미분법", level="하")


RECIP_D = {"tan x": "sec^2 x", "sec x": "sec x tan x", "csc x": "−csc x cot x", "cot x": "−csc^2 x"}


def q3(r):
    f, txt, x0, v = pick(r, fam_recip)
    if txt in RECIP_D:
        why = "(%s)' = %s이므로 %s = %s." % (txt, RECIP_D[txt], fx0(x0), show(v))
        wrong = [-v, f.subs(X, x0), 1 / v if v != 0 else 2, v ** 2, v / 2, 2 * v]
    else:
        why = "([[1/x^n]])' = −[[n/x^(n+1)]] (n은 자연수)임을 이용하면 %s = %s." % (fx0(x0), show(v))
        wrong = [-v, f.subs(X, x0), v + 1, v - 2, 2 * v]
    ch, an = mcX(r, v, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (txt, fx0(x0)), choices=ch, answer=an, why=why,
                topic="몫의 미분법(삼각함수·x^n)", level="하")


def q4(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[4, 5, 6, 7, 8, 9, 10, 11])
    wrong = [-v, 2 * v, v / 2, v ** 2 if v != 1 else 3, f.subs(X, x0)]
    ch, an = mcX(r, v, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (txt, fx0(x0)), choices=ch, answer=an,
                why="합성함수의 미분법 {f(g(x))}' = f'(g(x))g'(x)를 쓰면 f'(x) = %s. x = %s%s 대입하면 %s."
                % (dstr(sp.diff(f, X)), show(x0), jo(show(x0), "을", "를"), show(v)), topic="합성함수의 미분법", level="중")


def q5(r):
    xs, ys, txt, t0, m = pick_param(r, kinds=[0, 0, 4])
    dx, dy = sp.diff(xs, T).subs(T, t0), sp.diff(ys, T).subs(T, t0)
    wrong = [dx / dy, dy * dx, dy, dx, -m, dy - dx]
    ch, an = mcX(r, m, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="매개변수 t로 나타낸 곡선 %s에서 t = %s일 때 [[dy/dx]]의 값은?" % (txt, show(t0)), choices=ch, answer=an,
                why="t = %s일 때 [[dx/dt]] = %s, [[dy/dt]] = %s이므로 [[dy/dx]] = %s." % (show(t0), show(dx), show(dy), show(m)),
                topic="매개변수로 나타낸 함수의 미분법", level="중")


def q6(r):
    Fx, txt, (p, q), m = pick_impl(r, kinds=[0, 0, 1, 2, 3])
    a, b = sp.diff(Fx, X).subs({X: p, Y: q}), sp.diff(Fx, Y).subs({X: p, Y: q})
    wrong = [-m, 1 / m, -1 / m, R(a), R(b), -sp.Rational(b, a) if a != 0 else m + 1]
    ch, an = mcX(r, m, wrong)
    return dict(type="mc", prompt="곡선 %s 위의 점 (%s, %s)에서의 [[dy/dx]]의 값은?" % (txt, NF(p), NF(q)), choices=ch, answer=an,
                why="양변을 x에 대하여 미분한 뒤 x = %s, y = %s%s 대입하면 %s %s × [[dy/dx]] = 0이므로 [[dy/dx]] = %s."
                % (NF(p), NF(q), josa(q), NF(a), ("+ %s" % NF(b)) if b > 0 else "%s %s" % (M, NF(-b)), show(m)),
                topic="음함수의 미분법", level="중")


def q7(r):
    """함숫값·미분계수가 주어진 합성함수·몫의 미분"""
    while True:
        a = r.choice([1, 2, 3, -1])
        ga, gpa = r.choice([x for x in (1, 2, 3, 4, -1, -2) if x != a]), r.choice([2, 3, 4, -2, -3, 5])
        fa, fpa, fpg = r.choice([1, 2, 3, -1, -2, 4]), r.choice([1, 2, 3, -1, -3, 5]), r.choice([2, 3, -2, 4, -4, 6])
        k = r.randrange(3)
        if k == 0:      # h = f(g(x))
            ans = F(fpg * gpa)
            given = "g(%s) = %s, g'(%s) = %s, f'(%s) = %s, f'(%s) = %s" % (NF(a), NF(ga), NF(a), NF(gpa), NF(a), NF(fpa), NF(ga), NF(fpg))
            h = "h(x) = f(g(x))"
            wrong = [F(fpa * gpa), F(fpg * ga), F(fpg + gpa), F(fpg), F(fpa * ga)]
            why = "h'(x) = f'(g(x))g'(x)이므로 h'(%s) = f'(g(%s))g'(%s) = f'(%s) × %s = %s × %s = %s." % (NF(a), NF(a), NF(a), NF(ga), par(NF(gpa)), par(NF(fpg)), par(NF(gpa)), NF(ans))
        elif k == 1:    # h = f/g
            ans = F(fpa * ga - fa * gpa, ga * ga)
            given = "f(%s) = %s, f'(%s) = %s, g(%s) = %s, g'(%s) = %s" % (NF(a), NF(fa), NF(a), NF(fpa), NF(a), NF(ga), NF(a), NF(gpa))
            h = "h(x) = [[f(x)/g(x)]]"
            wrong = [F(fpa * ga + fa * gpa, ga * ga), F(fa * gpa - fpa * ga, ga * ga), F(fpa, gpa), F(fpa * ga - fa * gpa, ga), F(fpa * ga - fa * gpa)]
            why = "h'(x) = [[f'(x)g(x) − f(x)g'(x)/{g(x)}^2]]이므로 h'(%s) = [[%s × %s − %s × %s/%s^2]] = %s." % (NF(a), par(NF(fpa)), par(NF(ga)), par(NF(fa)), par(NF(gpa)), par(NF(ga)), NF(ans))
        else:           # h = {f(x)}^3
            n = r.choice([2, 3])
            ans = F(n * fa ** (n - 1) * fpa)
            given = "f(%s) = %s, f'(%s) = %s" % (NF(a), NF(fa), NF(a), NF(fpa))
            h = "h(x) = {f(x)}^%d" % n
            wrong = [F(n * fa ** (n - 1)), F(n * fpa ** (n - 1)), F(fa ** n * fpa), F(n * fa * fpa) if n == 3 else F(fa * fpa), F(fpa ** n)]
            pw = "" if n == 2 else "^%d" % (n - 1)
            why = "h'(x) = %d{f(x)}%s f'(x)이므로 h'(%s) = %d × %s%s × %s = %s." % (n, pw, NF(a), n, par(NF(fa)), pw, par(NF(fpa)), NF(ans))
        if ans.denominator <= 9 and ans != 0:
            break
    ch, an = mcX(r, sp.Rational(ans.numerator, ans.denominator), [sp.Rational(w.numerator, w.denominator) for w in wrong])
    return dict(type="mc", prompt="미분가능한 두 함수 f(x), g(x)가 %s%s 만족시킬 때, 함수 %s에 대하여 h'(%s)의 값은?" % (given, josa(given), h, NF(a)) if k != 2 else
                "미분가능한 함수 f(x)가 %s%s 만족시킬 때, 함수 %s에 대하여 h'(%s)의 값은?" % (given, josa(given), h, NF(a)),
                choices=ch, answer=an, why=why, topic="합성함수·몫의 미분법(함숫값이 주어질 때)", level="중")


def q8(r):
    f, txt, x0, v = pick(r, fam_second, order=2)
    d1 = sp.simplify(D(f, x0))
    wrong = [d1, -v, 2 * v, v / 2, f.subs(X, x0), v + d1]
    ch, an = mcX(r, v, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (txt, fx0(x0, "''")), choices=ch, answer=an,
                why="f'(x)를 구한 뒤 한 번 더 미분하면 f''(x) = %s. %s = %s."
                % (dstr(sp.diff(f, X, 2)), fx0(x0, "''"), show(v)), topic="이계도함수", level="중")


def dstr(e):
    """풀이에 쓰는 도함수 식(정답표에만 실린다): sympy 식을 읽기 쉬운 글로"""
    import re
    s = sp.sstr(sp.simplify(e)).replace("**", "^").replace("*", "·").replace("exp(", "e^(").replace("log(", "ln(").replace("sqrt(", "√(").replace("-", M)
    s = re.sub(r"(\d)·(?=[a-zA-Z(√])", r"\1", s)
    return s.replace("E", "e").replace("pi", "π")


def q9(r):
    xs, ys, txt, t0, m = pick_param(r, kinds=[1, 2, 3, 5])
    dx, dy = sp.simplify(sp.diff(xs, T).subs(T, t0)), sp.simplify(sp.diff(ys, T).subs(T, t0))
    wrong = [dx / dy, -m, -dx / dy, dy, dx, m ** 2 if m != 1 else 2]
    ch, an = mcX(r, m, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="매개변수 t로 나타낸 곡선 %s에서 t = %s일 때 [[dy/dx]]의 값은?" % (txt, show(t0)), choices=ch, answer=an,
                why="t = %s일 때 [[dx/dt]] = %s, [[dy/dt]] = %s이므로 [[dy/dx]] = %s." % (show(t0), show(dx), show(dy), show(m)),
                topic="매개변수로 나타낸 함수의 미분법(삼각·지수)", level="중상")


def q10(r):
    f, txt, dom, k, c, gp = pick_inv(r)
    fp = sp.simplify(D(f, k))
    fpc = D(f, c)
    wrong = [fp, -gp, 1 / fpc if okv(1 / fpc) is not None and fpc != 0 else gp / 2, 2 * gp, gp / 2, 1 / c if c != 0 else gp + 1]
    ch, an = mcX(r, gp, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="함수 f(x) = %s%s의 역함수를 g(x)라 할 때, g'(%s)의 값은?" % (txt, " " + dom if dom else "", show(c)), choices=ch, answer=an,
                why="f(%s) = %s이므로 g(%s) = %s. f'(%s) = %s이므로 g'(%s) = [[1/f'(%s)]] = %s." % (show(k), show(c), show(c), show(k), show(k), show(fp), show(c), show(k), show(gp)),
                topic="역함수의 미분법", level="중상")


def q11(r):
    """미분계수의 정의와 합성함수·몫의 미분"""
    if r.random() < 0.6:
        f, txt, x0, v = pick(r, fam_comp, intx=True, kinds=[0, 1, 3, 4, 5, 6, 7, 8])
    else:
        f, txt, x0, v = pick(r, fam_quot, intx=True)
    kind = r.randrange(2)
    x0i = int(x0)
    at = lambda s: s if x0i == 0 else "%s %s %s" % (NF(x0i), "+" if not s.startswith(M) else M, s.lstrip(M))
    if kind == 0:
        p = r.choice([2, 3, 4, -2])
        ans = okv(p * v)
        lim = "lim_{h→0} [[f(%s) − f(%s)/h]]" % (at(co(p, "h")), NF(x0i))
        g = lambda h: (fnum(f, x0i + p * h) - fnum(f, x0i)) / h
        why = "주어진 극한은 %sf'(%s)이다. f'(%s) = %s이므로 답은 %s." % (NF(p), NF(x0i), NF(x0i), show(v), show(p * v))
        wrong = [v, -p * v, v / p, 2 * v if p != 2 else 3 * v, p * p * v]
    else:
        p, q = r.choice([(1, 1), (2, 1), (1, 2), (3, 1)])
        ans = okv((p + q) * v)
        lim = "lim_{h→0} [[f(%s) − f(%s)/h]]" % (at(co(p, "h")), at(co(-q, "h")))
        g = lambda h: (fnum(f, x0i + p * h) - fnum(f, x0i - q * h)) / h
        why = "주어진 극한은 (%d + %d)f'(%s) = %df'(%s)이다. f'(%s) = %s이므로 답은 %s." % (p, q, NF(x0i), p + q, NF(x0i), NF(x0i), show(v), show((p + q) * v))
        wrong = [v, (p - q) * v if p != q else v / 2, p * v, -(p + q) * v, (p + q + 1) * v, p * q * v]
    if ans is None or ans == 0:
        return q11(r)
    assert near(g(mpmath.mpf("1e-9")), val(ans), 1e-5)
    ch, an = mcX(r, ans, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (txt, lim), choices=ch, answer=an, why=why, topic="미분계수의 정의와 여러 가지 미분법", level="상")


def fnum(f, x):
    return sp.lambdify(X, f, "mpmath")(x)


def q12(r):
    """역함수의 미분법 + 곱·합성"""
    while True:
        a, b, k = r.choice([1, 2, 3, 4, 5]), r.choice([0, 1, 2, -1, -2, 3, -3]), r.choice([1, -1, 2, -2])
        f = X ** 3 + a * X + b
        c = k ** 3 + a * k + b
        fp = 3 * k * k + a
        kind = r.randrange(3)
        if c == 0:
            continue
        if kind == 0:
            ans, h = F(k) + F(c, fp), "h(x) = xg(x)"
            wrong = [F(c, fp), F(k) + F(1, fp), F(k) * F(c, fp), F(k) + F(c) * fp, F(1, fp)]
            why = "h'(x) = g(x) + xg'(x). g(%s) = %s, g'(%s) = [[1/f'(%s)]] = [[1/%d]]이므로 h'(%s) = %s + [[%s/%d]] = %s." % (NF(c), NF(k), NF(c), NF(k), fp, NF(c), NF(k), NF(c), fp, NF(F(k) + F(c, fp)))
        elif kind == 1:
            ans, h = F(2 * k, fp), "h(x) = {g(x)}^2"
            wrong = [F(2 * k), F(1, fp), F(2, fp), F(k * k, fp), F(2 * k * fp), F(-2 * k, fp)]
            why = "h'(x) = 2g(x)g'(x). g(%s) = %s, g'(%s) = [[1/%d]]이므로 h'(%s) = 2 × %s × [[1/%d]] = %s." % (NF(c), NF(k), NF(c), fp, NF(c), par(NF(k)), fp, NF(F(2 * k, fp)))
        else:
            ans, h = (F(c, fp) - k) / (c * c), "h(x) = [[g(x)/x]]"
            wrong = [(F(c, fp) + k) / (c * c), F(1, fp), (F(c, fp) - k) / c, (k - F(c, fp)) / (c * c), F(1, fp) / c]
            why = "h'(x) = [[xg'(x) − g(x)/x^2]]. g(%s) = %s, g'(%s) = [[1/%d]]이므로 h'(%s) = %s." % (NF(c), NF(k), NF(c), fp, NF(c), NF((F(c, fp) - k) / (c * c)))
        if ans.denominator <= 60 and ans != 0 and abs(c) <= 40:
            break
    # 수치 검산: 역함수를 수치로 풀어 h 의 중심차분
    def g(y):
        return sp.nsolve(f - y, X, k, prec=40)
    hh = sp.Rational(1, 10 ** 7)
    H = {0: lambda y: y * g(y), 1: lambda y: g(y) ** 2, 2: lambda y: g(y) / y}[kind]
    assert near((H(c + hh) - H(c - hh)) / (2 * hh), float(ans), 1e-5)
    ch, an = mcX(r, sp.Rational(ans.numerator, ans.denominator), [sp.Rational(w.numerator, w.denominator) for w in wrong])
    return dict(type="mc", prompt="함수 f(x) = %s의 역함수를 g(x)라 하자. 함수 %s에 대하여 h'(%s)의 값은?" % (poly([(1, 3), (a, 1), (b, 0)]), h, NF(c)),
                choices=ch, answer=an, why="f(%s) = %s이므로 g(%s) = %s. " % (NF(k), NF(c), NF(c), NF(k)) + why, topic="역함수의 미분법(곱·몫·합성)", level="상")


# ------------------------------------------------------------------ 서답·서술
_DECK13 = [(p, q) for p in (1, 2, 3, 4, 5, -1, -2, -3) for q in (1, 2, 3, -1, -2, -3) if p != -2 * q]
random.Random("c2-diff-new-deck13").shuffle(_DECK13)


def s13(r):
    p, q = _DECK13.pop()
    a, b = p, -2 * q
    f = (a * X + b) / (X ** 2 + 1)
    assert D(f, 0) == p and D(f, 1) == q
    # 전수 조사: 조건을 만족시키는 (a, b)는 하나뿐
    A, B = sp.symbols("A B")
    g = (A * X + B) / (X ** 2 + 1)
    sol = sp.solve([sp.diff(g, X).subs(X, 0) - p, sp.diff(g, X).subs(X, 1) - q], [A, B], dict=True)
    assert sol == [{A: a, B: b}]
    ans = a + b
    return dict(type="short", prompt="함수 f(x) = [[ax + b/x^2 + 1]]에 대하여 f'(0) = %s, f'(1) = %s일 때, a + b의 값을 구하시오. (단, a, b는 상수이다.)" % (NF(p), NF(q)),
                answer=str(ans), accept=[NF(ans)],
                why="f'(x) = [[a(x^2 + 1) − 2x(ax + b)/(x^2 + 1)^2]]. f'(0) = a = %s, f'(1) = −[[b/2]] = %s에서 b = %s. a + b = %s." % (NF(p), NF(q), NF(b), NF(ans)),
                topic="몫의 미분법과 미정계수", level="중")


def s14(r):
    Fx, txt, (p, q), m = pick_impl(r, kinds=[0, 1, 3, 5])
    a, b = sp.diff(Fx, X).subs({X: p, Y: q}), sp.diff(Fx, Y).subs({X: p, Y: q})
    dexpr = sp.Derivative(Y, X)
    model = ("양변을 x에 대하여 미분한다(y가 들어간 항은 합성함수의 미분법으로 [[dy/dx]]를 곱한다). 미분한 식에 x = %s, y = %s%s 대입하면 "
             "%s %s × [[dy/dx]] = 0. 따라서 [[dy/dx]] = %s." % (NF(p), NF(q), josa(q), NF(a), ("+ %s" % NF(b)) if b > 0 else "%s %s" % (M, NF(-b)), show(m)))
    return dict(type="essay", prompt="곡선 %s 위의 점 (%s, %s)에서의 [[dy/dx]]의 값을 구하시오. (풀이 과정을 쓰시오.)" % (txt, NF(p), NF(q)),
                answer=pl(m), h=48, model=model, keyPoints=["양변을 x에 대하여 미분", "x = %s, y = %s 대입" % (NF(p), NF(q)), "dy/dx = %s" % pl(m)],
                rubric=[{"text": "양변을 x에 대하여 바르게 미분함(y가 있는 항에 dy/dx를 곱함)", "points": 4},
                        {"text": "x = %s, y = %s%s 대입하여 dy/dx에 대한 식을 세움" % (NF(p), NF(q), josa(q)), "points": 2}, {"text": "답 %s" % pl(m), "points": 2}],
                topic="음함수의 미분법", level="중상")


_DECK15 = [(t0, k, p) for t0 in (1, 2, 3) for k in (1, 2, 3, 4) for p in (0, 1, 2, -1, 3) if 3 * t0 * t0 - 2 * k * t0 > 0]
random.Random("c2-diff-new-deck15").shuffle(_DECK15)


def s15(r):
    t0, k, p = _DECK15.pop()
    q = 3 * t0 * t0 - 2 * k * t0
    xs, ys = T ** 2 + p, T ** 3 - q * T
    m = sp.simplify(sp.diff(ys, T) / sp.diff(xs, T))
    sols = [s for s in sp.solve(sp.Eq(m, k), T) if s.is_real and s > 0]
    assert sols == [t0], (sols, t0)
    px, py = xs.subs(T, t0), ys.subs(T, t0)
    xt = poly([(1, 2), (p, 0)], "t")
    yt = poly([(1, 3), (-q, 1)], "t")
    prompt = ("매개변수 t (t > 0)로 나타낸 곡선 x = %s, y = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) [[dy/dx]]를 t에 대한 식으로 나타내시오.\n(2) [[dy/dx]] = %d일 때의 t의 값과 그때의 곡선 위의 점의 좌표를 구하시오." % (xt, yt, k))
    dtxt = "[[3t^2 − %d/2t]]" % q
    model = ("(1) [[dx/dt]] = 2t, [[dy/dt]] = 3t^2 − %d이므로 [[dy/dx]] = %s. (2) %s = %d에서 3t^2 − %dt − %d = 0, (t − %d)(3t + %d) = 0. t > 0이므로 t = %d. "
             "이때 x = %s, y = %s이므로 점 (%s, %s)." % (q, dtxt, dtxt, k, 2 * k, q, t0, q // t0, t0, NF(px), NF(py), NF(px), NF(py)))
    assert sp.expand((T - t0) * (3 * T + q // t0)) == sp.expand(3 * T ** 2 - 2 * k * T - q) and q % t0 == 0
    return dict(type="essay", prompt=prompt, answer="(1) dy/dx = (3t^2 − %d)/(2t) (2) t = %d, 점 (%s, %s)" % (q, t0, NF(px), NF(py)), h=60, model=model,
                keyPoints=["dx/dt = 2t, dy/dt = 3t^2 − %d" % q, "dy/dx = (3t^2 − %d)/(2t)" % q, "t = %d" % t0, "(%s, %s)" % (NF(px), NF(py))],
                rubric=[{"text": "(1) dx/dt = 2t, dy/dt = 3t^2 − %d" % q, "points": 2}, {"text": "(1) dy/dx = (3t^2 − %d)/(2t)" % q, "points": 2},
                        {"text": "(2) 방정식을 풀어 t = %d (t > 0)" % t0, "points": 3}, {"text": "(2) 점의 좌표 (%s, %s)" % (NF(px), NF(py)), "points": 3}],
                topic="매개변수로 나타낸 함수의 미분법", level="상")


_DECK16 = [(a, b, k) for a in (1, 2, 3, 4, 5) for b in (0, 1, 2, -1, -2, 3) for k in (1, -1, 2)]
random.Random("c2-diff-new-deck16").shuffle(_DECK16)


def s16(r):
    """역함수의 도함수와 이계도함수"""
    a, b, k = _DECK16.pop()
    f = X ** 3 + a * X + b
    c = k ** 3 + a * k + b
    fp, fpp = 3 * k * k + a, 6 * k
    g1 = F(1, fp)
    g2 = F(-fpp, fp ** 3)
    # 수치 검산: 역함수를 수치로 풀어 1계·2계 차분
    def g(y):
        return sp.nsolve(f - y, X, k, prec=50)
    h = sp.Rational(1, 10 ** 5)
    assert near((g(c + h) - g(c - h)) / (2 * h), float(g1), 1e-6)
    assert near((g(c + h) - 2 * g(c) + g(c - h)) / (h * h), float(g2), 1e-4)
    ft = poly([(1, 3), (a, 1), (b, 0)])
    prompt = ("함수 f(x) = %s의 역함수를 g(x)라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) g(%s)%s g'(%s)의 값을 구하시오.\n(2) g'(x) = [[1/f'(g(x))]]의 양변을 x에 대하여 미분하여 g''(%s)의 값을 구하시오." % (ft, NF(c), jo(NF(c), "과", "와"), NF(c), NF(c)))
    model = ("(1) f(%s) = %s이므로 g(%s) = %s. f'(x) = 3x^2 + %d이므로 g'(%s) = [[1/f'(%s)]] = [[1/%d]]. "
             "(2) g''(x) = −[[f''(g(x))g'(x)/{f'(g(x))}^2]]. f''(x) = 6x이므로 f''(%s) = %s. g''(%s) = −%s × [[1/%d]] ÷ %d^2 = %s."
             % (NF(k), NF(c), NF(c), NF(k), a, NF(c), NF(k), fp, NF(k), NF(fpp), NF(c), par(NF(fpp)), fp, fp, NF(g2)))
    return dict(type="essay", prompt=prompt, answer="(1) g(%s) = %s, g'(%s) = %s (2) g''(%s) = %s" % (NF(c), NF(k), NF(c), NF(g1), NF(c), NF(g2)), h=72, model=model,
                keyPoints=["g(%s) = %s" % (NF(c), NF(k)), "g'(%s) = 1/%d" % (NF(c), fp), "g''(x) = −f''(g(x))g'(x)/{f'(g(x))}^2", "g''(%s) = %s" % (NF(c), NF(g2))],
                rubric=[{"text": "(1) f(%s) = %s에서 g(%s) = %s" % (NF(k), NF(c), NF(c), NF(k)), "points": 2},
                        {"text": "(1) g'(%s) = 1/f'(%s) = %s" % (NF(c), NF(k), NF(g1)), "points": 3},
                        {"text": "(2) 합성함수·몫의 미분법으로 g''(x) = −f''(g(x))g'(x)/{f'(g(x))}^2 을 구함", "points": 5},
                        {"text": "(2) f''(%s) = %s%s 대입하여 g''(%s) = %s" % (NF(k), NF(fpp), josa(fpp), NF(c), NF(g2)), "points": 4}],
                topic="역함수의 미분법과 이계도함수", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
