#!/usr/bin/env python3
"""미적2-03 「지수함수와 로그함수의 미분」(c2-expdiff) ③ 응용·심화 학교 시험형 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
학교 내신·전국연합 모의고사 빈출 유형: e의 정의를 이용한 극한, 지수·로그함수의 극한(기본 극한·치환·미정계수·도형), e^x, a^x, ln x, log_a x 의 미분,
곱의 미분법, 미분계수의 정의, 미분가능성. 합성함수·몫의 미분법, 접선·극값(다음 단원)은 넣지 않는다.
정답은 sympy 로 계산하고 수치(극한 대입·수치 미분)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from common import run
from c2exp_lib import *

META = dict(unit="c2-expdiff", tag="미적2-03", title="지수함수와 로그함수의 미분", grade="기하·미적분2")
H = sp.Symbol("h")
Tt = sp.Symbol("t", positive=True)


def mult_wrong(ans):
    return [ans / 2, 2 * ans, 3 * ans, ans / 3, 1 / ans, 2 / ans, 4 * ans, ans / 4, 1 / (2 * ans), ans * R(3, 2), ans * R(2, 3)]


def q1(r):
    f, txt, x0, ans, (a, b) = lim_e(r)
    ks = [a * b, a + b, a, b, -a * b, a * b + 1, a * b - 1, 2 * a * b, sp.Rational(b) / a, a * b + 2, a * b - 2]
    ch, an = mcq(r, ans, [sp.exp(k) for k in ks if sp.Rational(k).q == 1], pad=False)
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an,
                why="(1 + t)^([[1/t]]) → e (t → 0) 꼴로 맞추면 지수가 %s이 되어 %s." % (show(sp.Rational(a * b)), show(ans)) if False else
                "(1 + t)^([[1/t]]) → e (t → 0) 꼴로 맞추면 e의 지수가 %s이므로 극한값은 %s." % (show(sp.Rational(a * b)), show(ans)), topic="e의 정의를 이용한 극한", level="하")


def q2(r):
    f, txt, ans, why = lim_basic(r, r.choice([0, 1]))
    ch, an = mcq(r, ans, [1 / ans, -ans, ans + 1, ans - 1, 2 * ans, ans / 2])
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why, topic="지수·로그함수의 극한", level="하")


def q3(r):
    f, txt, x0, m = d_at(r, r.choice([0, 1]))
    ch, an = mcq(r, m, [m + 1, m - 1, m + 2, m - 2, -m, sp.simplify(f.subs(X, x0))])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 f'(%s)의 값은?" % (txt, show(x0)), choices=ch, answer=an,
                why="f'(x) = %s이므로 f'(%s) = %s." % (dtext(f), show(x0), show(m)), topic="지수·로그함수의 미분", level="하")


def dtext(f):
    """도함수 표기(풀이용, 간단한 꼴만)"""
    d = sp.expand(sp.diff(f, X))
    try:
        return show(d)
    except Exception:
        return sp.sstr(d).replace("**", "^").replace("*", "").replace("exp(x)", "e^x").replace("log(x)", "ln x").replace("-", M)


def q4(r):
    k = r.randrange(3)
    if k == 0:
        a, b = r.choice([(3, 2), (4, 3), (5, 2), (5, 3), (4, 2), (6, 5), (7, 3), (5, 4)])
        while True:
            p, q, s_, t = r.choice([1, 2, 3, 4, 5, 6]), r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3]), r.choice([1, 2, -1, -3])
            if p * t != q * s_ and p != s_:
                break
        f = (p * sp.Integer(a) ** X + q * sp.Integer(b) ** X) / (s_ * sp.Integer(a) ** X + t * sp.Integer(b) ** X)
        ans = sp.Rational(p, s_)
        tm = lambda c, base: ("" if abs(c) == 1 else "%d × " % abs(c)) + "%d^x" % base
        txt = "%s[[%s %s %s/%s %s %s]]" % (LIMI, tm(p, a), "+" if q > 0 else M, tm(q, b), tm(s_, a), "+" if t > 0 else M, tm(t, b))
        g = lambda x: (p + q * (b / a) ** x) / (s_ + t * (b / a) ** x)
        assert abs(g(400.0) - float(ans)) < 1e-9
        why = "분자·분모를 %d^x으로 나누면 ([[%d/%d]])^x → 0이므로 극한값은 %s." % (a, b, a, show(ans))
        wrong = [sp.Rational(q, t), sp.Rational(p + q, s_ + t) if s_ + t else 0, sp.Rational(p, t), sp.Rational(q, s_), 0, 1]
        ch, an = mcq(r, ans, wrong)
    elif k == 1:
        base, n = r.choice([(2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (2, 4)])
        c = r.choice([1, 2, 3])
        a = c * base ** n
        b, d = r.choice([1, 3, 5, -1]), r.choice([1, 2, 5, 7])
        f = sp.log(a * X + b, base) - sp.log(c * X + d, base)
        ans = sp.Integer(n)
        assert abs(math.log((a * 1e9 + b) / (c * 1e9 + d), base) - n) < 1e-6
        txt = "%s{log_{%d} (%s) − log_{%d} (%s)}" % (LIMI, base, poly([(a, 1), (b, 0)]), base, poly([(c, 1), (d, 0)]))
        why = "로그의 성질로 log_{%d} [[%s/%s]]로 묶으면 진수가 %d에 가까워지므로 극한값은 log_{%d} %d = %d." % (base, poly([(a, 1), (b, 0)]), poly([(c, 1), (d, 0)]), base ** n, base, base ** n, n)
        ch, an = ints(r, n, [base ** n, n + 1, n - 1, 0, 2 * n], span=4)
    else:
        n, c = r.choice([2, 3, 5, 6, 7]), r.choice([1, 2, 3])
        a = c * n
        b, d = r.choice([1, 3, 5, -1]), r.choice([1, 2, 5, 7])
        ans = sp.log(n)
        assert abs(math.log((a * 1e9 + b) / (c * 1e9 + d)) - math.log(n)) < 1e-6
        txt = "%s{ln(%s) − ln(%s)}" % (LIMI, poly([(a, 1), (b, 0)]), poly([(c, 1), (d, 0)]))
        why = "ln [[%s/%s]]로 묶으면 진수가 %d에 가까워지므로 극한값은 ln %d." % (poly([(a, 1), (b, 0)]), poly([(c, 1), (d, 0)]), n, n)
        ch, an = mcq(r, ans, [sp.log(m_) for m_ in (2, 3, 5, 6, 7, 10, a, n + 1, n - 1 if n > 2 else 11) if m_ > 1] + [sp.Integer(n), sp.Integer(0)], pad=False)
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why, topic="지수·로그함수의 극한(x → ∞)", level="중")


def q5(r):
    f, txt, x0, m = d_at(r, 3)
    ch, an = mcq(r, m, [m + 1, m - 1, sp.simplify(f.subs(X, x0)), 2 * m, m + 2, m - 2])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 f'(%s)의 값은?" % (txt, show(x0)), choices=ch, answer=an,
                why="곱의 미분법으로 f'(x)를 구한 뒤 x = %s%s 대입하면 %s." % (show(x0), jo(show(x0), "을", "를"), show(m)), topic="곱의 미분법과 로그함수", level="중")


def q6(r):
    f, txt, ans, why = lim_basic(r, r.choice([2, 3, 7]))
    ch, an = mcq(r, ans, mult_wrong(ans), pad=False)
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why, topic="밑이 e가 아닌 지수·로그함수의 극한", level="중")


def q7(r):
    while True:
        f, txt, x0, m = d_at(r, r.choice([0, 1, 2, 3]))
        if sp.sympify(x0).is_Integer or x0 == E:      # 분수 x를 넣으면 분수 안에 분수가 들어가 인쇄가 깨진다
            break
    a, b = r.choice([1, 2, 3]), r.choice([1, 2, 3])
    ans = sp.expand((a + b) * m)
    g = (f.subs(X, x0 + a * H) - f.subs(X, x0 - b * H)) / H
    chk_lim(g, 0, ans, var=H, eps=1e-4)
    xs = show(x0)
    p1 = ("%s + %s" % (xs, co(a, "h"))) if x0 != 0 else co(a, "h")
    p2 = ("%s − %s" % (xs, co(b, "h"))) if x0 != 0 else M + co(b, "h")
    ch, an = mcq(r, ans, [sp.expand((a - b) * m) if a != b else sp.expand(a * m), sp.expand(a * m), sp.expand(m), sp.expand(a * b * m), sp.expand((a + b + 1) * m), sp.expand(2 * (a + b) * m)])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 lim_{h→0} [[f(%s) − f(%s)/h]]의 값은?" % (txt, p1, p2), choices=ch, answer=an,
                why="주어진 극한은 (%d + %d)f'(%s)이고 f'(%s) = %s이므로 %s." % (a, b, xs, xs, show(m), show(ans)), topic="미분계수의 정의", level="중")


def q8(r):
    c, d = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4, -1, -2])
    a_, b_ = sp.symbols("a b")
    if r.random() < 0.5:
        av, bv = c * d, -1
        f = (sp.exp(av * X) + bv) / sp.log(1 + c * X)
        txt = "%s[[e^(ax) + b/%s]] = %s" % (LIM0, ln1(c), N(d))
        why = "분모 → 0이므로 분자 → 0: 1 + b = 0에서 b = −1. [[e^(ax) − 1/%s]] → [[a/%d]] = %s에서 a = %s." % (ln1(c), c, N(d), N(av))
        # b ≠ −1 이면 발산함을 수치로 확인
        assert abs(numlim((sp.exp(av * X) + bv + R(1, 10)) / sp.log(1 + c * X), 0, side=1)) > 1e4
    else:
        av, bv = 1, c * d
        f = sp.log(av + bv * X) / (sp.exp(c * X) - 1)
        txt = "%s[[ln(a + bx)/%s − 1]] = %s" % (LIM0, ex(c), N(d))
        why = "분모 → 0이므로 분자 → 0: ln a = 0에서 a = 1. [[ln(1 + bx)/%s − 1]] → [[b/%d]] = %s에서 b = %s." % (ex(c), c, N(d), N(bv))
        assert abs(numlim(sp.log(av + R(1, 10) + bv * X) / (sp.exp(c * X) - 1), 0, side=1)) > 1e4
    assert sp.limit(f, X, 0) == d
    chk_lim(f, 0, d)
    what, ans = r.choice([("a + b", av + bv), ("ab", av * bv), ("a − b", av - bv)])
    ch, an = ints(r, ans, [av + bv, av * bv, av - bv, bv - av, c * d, c * d + 1, d])
    return dict(type="mc", prompt="두 상수 a, b에 대하여 %s일 때, %s의 값은?" % (txt, what), choices=ch, answer=an, why=why, topic="극한과 미정계수", level="중상")


def q9(r):
    a, b = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([-3, -2, -1, 1, 2, 3, 5])
    f = (X ** 2 + a * X + b) * sp.exp(X)
    p = sp.diff(f, X).subs(X, 0)
    q = sp.simplify(sp.diff(f, X).subs(X, 1) / E)
    assert p == a + b and q == 3 + 2 * a + b
    # p, q 에서 a, b 가 하나로 정해지는지 확인
    aa, bb = sp.symbols("a b")
    sol = sp.solve([aa + bb - p, 3 + 2 * aa + bb - q], [aa, bb], dict=True)
    assert sol == [{aa: a, bb: b}]
    what, ans = r.choice([("f(0)", b), ("ab", a * b), ("a − b", a - b)])
    ch, an = ints(r, ans, [a, b, a + b, a * b, a - b, b - a, int(p), int(q)])
    return dict(type="mc", prompt="두 상수 a, b에 대하여 함수 f(x) = (x^2 + ax + b)e^x이 f'(0) = %s, f'(1) = %s%s 만족시킬 때, %s의 값은?" % (N(int(p)), show(q * E), jo(show(q * E), "을", "를"), what), choices=ch, answer=an,
                why="f'(x) = {x^2 + (a + 2)x + a + b}e^x. f'(0) = a + b = %s, f'(1) = (2a + b + 3)e에서 2a + b + 3 = %s. 연립하면 a = %s, b = %s." % (N(int(p)), N(int(q)), N(a), N(b)),
                topic="곱의 미분법과 지수함수", level="중상")


def q10(r):
    d = piece(r, quad_left=True)
    c = d["c"]
    a, b = int(d["a"]), int(d["b"])
    what, ans = r.choice([("a + b", a + b), ("ab", a * b), ("a − b", a - b)])
    ch, an = ints(r, ans, [a, b, a + b, a * b, a - b, b - a])
    cont = ("b = %s" % show(d["gc"])) if c == 0 else ("1 + a + b = %s" % show(d["gc"]))
    der = ("a = %s" % show(d["gd"])) if c == 0 else ("2 + a = %s" % show(d["gd"]))
    return dict(type="mc", prompt="함수 f(x)가 x ≥ %s일 때 f(x) = %s이고, x < %s일 때 f(x) = x^2 + ax + b이다. f(x)가 x = %s에서 미분가능할 때, %s의 값은? (단, a, b는 상수이다.)" % (N(c), d["gt"], N(c), N(c), what),
                choices=ch, answer=an, why="연속: %s. 미분계수: %s. 따라서 a = %s, b = %s." % (cont, der, N(a), N(b)), topic="미분가능성", level="중상")


def q11(r):
    k = r.randrange(3)
    if k == 0:
        a, b = r.choice([(2, 1), (3, 1), (3, 2), (4, 1), (4, 3), (5, 2), (5, 3), (4, 2), (5, 1), (6, 1)])
        ans = sp.Rational(a - b, 2)
        tv = 1e-5
        P_, Q_ = (tv, math.expm1(a * tv)), (tv, math.log1p(b * tv))
        area = abs(P_[0] * Q_[1] - Q_[0] * P_[1]) / 2
        assert abs(area / tv ** 2 - float(ans)) < 1e-3
        prompt = ("양수 t에 대하여 직선 x = t가 두 곡선 y = %s − 1, y = %s와 만나는 점을 각각 P, Q라 하자. 삼각형 OPQ의 넓이를 S(t)라 할 때, lim_{t→0+} [[S(t)/t^2]]의 값은? (단, O는 원점이다.)") % (ex(a), ln1(b))
        why = "PQ = (%s − 1) − %s (x를 t로)이고 높이가 t이므로 S(t) = [[1/2]]t × PQ. [[S(t)/t^2]] = [[1/2]] × [[PQ/t]] → [[1/2]](%d − %d) = %s." % (ex(a), ln1(b), a, b, show(ans))
        wrong = [sp.Integer(a - b), sp.Rational(a + b, 2), sp.Rational(a, 2), sp.Integer(a + b), sp.Rational(a - b, 4), sp.Rational(b, 2), sp.Rational(a * b, 2)]
    elif k == 1:
        c = r.choice([2, 3, 5, 6, 7])
        ans = sp.log(c) / 2
        tv = 1e-6
        area = tv * (c ** tv - 1) / 2
        assert abs(area / tv ** 2 - val(ans)) < 1e-4
        prompt = ("양수 t에 대하여 곡선 y = %d^x − 1 위의 점 P(t, %d^t − 1)에서 x축에 내린 수선의 발을 H라 하자. 삼각형 OPH의 넓이를 S(t)라 할 때, lim_{t→0+} [[S(t)/t^2]]의 값은? (단, O는 원점이다.)") % (c, c)
        why = "S(t) = [[1/2]]t(%d^t − 1)이므로 [[S(t)/t^2]] = [[1/2]] × [[%d^t − 1/t]] → [[1/2]] ln %d." % (c, c, c)
        wrong = [sp.log(c), 2 * sp.log(c), sp.log(c) / 4, 1 / sp.log(c), 1 / (2 * sp.log(c)), sp.Rational(1, 2), sp.Rational(c, 2)]
    else:
        a, b = r.choice([(2, 1), (3, 1), (3, 2), (4, 1), (4, 3), (5, 2), (5, 3), (4, 2), (5, 1), (6, 1)])
        ans = sp.Integer(a + b)
        tv = 1e-6
        assert abs((math.expm1(a * tv) - (-math.log1p(b * tv))) / tv - (a + b)) < 1e-3
        prompt = ("양수 t에 대하여 직선 x = t가 두 곡선 y = %s − 1, y = −%s와 만나는 점을 각각 P, Q라 하자. 선분 PQ의 길이를 l(t)라 할 때, lim_{t→0+} [[l(t)/t]]의 값은?") % (ex(a), ln1(b))
        why = "l(t) = (%s − 1) + %s (x를 t로)이므로 [[l(t)/t]] → %d + %d = %d." % (ex(a), ln1(b), a, b, a + b)
        wrong = [sp.Integer(a - b), sp.Rational(a + b, 2), sp.Integer(a * b), sp.Integer(a), sp.Integer(a + b + 1), sp.Integer(a + b - 1), sp.Integer(2 * (a + b))]
    ch, an = mcq(r, ans, wrong, pad=(k != 1), lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="지수·로그함수의 극한의 활용(도형)", level="상")


def q12(r):
    k = r.randrange(5)
    if k == 0:
        a, n = r.choice([1, 2, 3, 4, 6]), r.choice([2, 3, 4])
        f, x0 = a * sp.log(X) / (X ** n - 1), 1
        txt = "lim_{x→1} [[%s/x^%d − 1]]" % (lnc(a), n)
        why = "x − 1 = t로 놓으면 ln(1 + t)/t → 1이고, x^%d − 1을 x − 1로 나눈 몫은 x → 1일 때 %d에 가까워지므로 극한값은 %s." % (n, n, show(sp.Rational(a, n)))
    elif k == 1:
        c = r.choice([1, 2, 3, 4])
        f, x0 = (sp.exp(X - c) - 1) / (X ** 2 - c * c), c
        txt = "lim_{x→%d} [[e^(x − %d) − 1/x^2 − %d]]" % (c, c, c * c)
        why = "x − %d = t로 놓으면 [[e^t − 1/t]] × [[1/t + %d]] → [[1/%d]]." % (c, 2 * c, 2 * c)
    elif k == 2:
        n = r.choice([1, 2, 3])
        g = X ** n * sp.exp(X)
        f, x0 = (g - E) / (X - 1), 1
        txt = "lim_{x→1} [[%se^x − e/x − 1]]" % poly([(1, n)])
        why = "g(x) = %se^x으로 놓으면 g(1) = e이므로 주어진 극한은 g'(1). g'(x) = (%s)e^x에서 g'(1) = %de." % (poly([(1, n)]), poly([(1, n), (n, n - 1)]), n + 1)
    elif k == 3:
        a = r.choice([1, 2, 3, 4])
        f, x0 = a * (sp.log(X) - 1) / (X - E), E
        txt = "lim_{x→e} [[%s/x − e]]" % ("ln x − 1" if a == 1 else "%d(ln x − 1)" % a)
        why = "g(x) = ln x로 놓으면 주어진 극한은 %sg'(e) = %s." % ("" if a == 1 else a, show(a / E))
    else:
        n = r.choice([1, 2])
        g = X ** n * sp.log(X)
        f, x0 = (g - E ** n) / (X - E), E
        txt = "lim_{x→e} [[%s ln x − %s/x − e]]" % (poly([(1, n)]), show(E ** n))
        why = "g(x) = %s ln x로 놓으면 g(e) = %s이므로 주어진 극한은 g'(e) = %s." % (poly([(1, n)]), show(E ** n), show(sp.simplify(sp.diff(g, X).subs(X, E))))
    ans = sp.simplify(sp.limit(f, X, x0))
    chk_lim(f, x0, ans, eps=1e-4)
    ch, an = mcq(r, ans, mult_wrong(ans) + [ans + 1], pad=False)
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why, topic="치환·미분계수를 이용한 극한", level="상")


def s13(r):
    k = r.randrange(3)
    if k == 0:
        a, b = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, 4])
        f, x0 = X * (sp.log(X + a) - sp.log(X - b)), sp.oo
        txt = "%sx{ln(x + %d) − ln(x − %d)}" % (LIMI, a, b)
        ans = a + b
        mpmath.mp.dps = 40
        v = float(mpmath.mpf(10) ** 9 * (mpmath.log(mpmath.mpf(10) ** 9 + a) - mpmath.log(mpmath.mpf(10) ** 9 - b)))
        assert abs(v - ans) < 1e-5
        why = "x{ln(1 + [[%d/x]]) − ln(1 − [[%d/x]])}로 고치고 [[1/x]] = t로 놓으면 [[ln(1 + %s)/t]] − [[ln(1 − %s)/t]] → %d + %d = %d." % (a, b, co(a, "t"), co(b, "t"), a, b, ans)
    elif k == 1:
        a, b = r.choice([1, 2, 3, 4, 5, 6]), r.choice([1, 2, 3, 4, 5])
        f, x0 = (sp.exp(a * X) - 1) * sp.log(1 + b * X) / X ** 2, 0
        txt = "%s[[(%s − 1)%s/x^2]]" % (LIM0, ex(a), ln1(b))
        ans = a * b
        chk_lim(f, 0, ans, eps=1e-4)
        why = "[[%s − 1/x]] × [[%s/x]] → %d × %d = %d." % (ex(a), ln1(b), a, b, ans)
    else:
        c = r.choice([1, 2, 3])
        m_ = r.choice([2, 3, 4, 5])
        a = r.randint(1, c * m_ - 1)
        b = c * m_ - a
        if a == b:
            a, b = a + 1, b - 1 if b > 1 else b + 1
            m_ = sp.Rational(a + b, c)
        f, x0 = (sp.exp(a * X) + sp.exp(b * X) - 2) / sp.log(1 + c * X), 0
        ans = sp.Rational(a + b, c)
        if ans.q != 1:
            return s13(r)
        ans = int(ans)
        txt = "%s[[%s + %s − 2/%s]]" % (LIM0, ex(a), ex(b), ln1(c))
        chk_lim(f, 0, ans, eps=1e-4)
        why = "분자를 (%s − 1) + (%s − 1)로 나누고 분자·분모를 x로 나누면 [[%d + %d/%d]] = %d." % (ex(a), ex(b), a, b, c, ans)
    return dict(type="short", prompt="%s의 값을 구하시오." % txt, answer=str(ans), accept=[], why=why, topic="지수·로그함수의 극한", level="중상")


def s14(r):
    while True:
        a, b, c = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4, 5])
        if a != b:
            break
    f = (sp.exp(a * X) - sp.exp(-b * X)) / sp.log(1 + c * X)
    ans = sp.Rational(a + b, c)
    assert sp.limit(f, X, 0) == ans
    chk_lim(f, 0, ans)
    txt = "[[%s − %s/%s]]" % (ex(a), ex(-b), ln1(c))
    model = ("분자를 (%s − 1) − (%s − 1)로 고치고 분자·분모를 x로 나누면 %s = {[[%s − 1/x]] − [[%s − 1/x]]} ÷ [[%s/x]]. "
             "%s[[%s − 1/x]] = %d, %s[[%s − 1/x]] = −%d, %s[[%s/x]] = %d이므로 극한값은 [[%d − (−%d)/%d]] = %s.") % (
        ex(a), ex(-b), txt, ex(a), ex(-b), ln1(c), LIM0, ex(a), a, LIM0, ex(-b), b, LIM0, ln1(c), c, a, b, c, show(ans))
    return dict(type="essay", prompt="극한 %s%s의 값을 구하시오. (풀이 과정을 쓰시오.)" % (LIM0, txt), answer=pl(ans), h=52, model=model,
                keyPoints=["분자를 (%s − 1) − (%s − 1)로 변형" % (ex(a), ex(-b)), "기본 극한 %d, −%d, %d" % (a, b, c), "답 %s" % show(ans)],
                rubric=[{"text": "분자를 (%s − 1) − (%s − 1) 꼴로 고치고 분자·분모를 x로 나눔(같은 뜻의 변형이면 인정)" % (ex(a), ex(-b)), "points": 3},
                        {"text": "기본 극한으로 세 극한값 %d, −%d, %d%s 바르게 구함" % (a, b, c, jo(str(c), "을", "를")), "points": 3}, {"text": "극한값 %s" % show(ans), "points": 2}],
                topic="지수·로그함수의 극한", level="중")


def s15(r):
    k = r.randrange(2)
    c = r.choice([1, 2, 3])
    if k == 0:
        a, b = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([-3, -2, -1, 1, 2, 3])
        f = (X ** 2 + a * X + b) * sp.exp(X)
        txt = "(%s)e^x" % poly([(1, 2), (a, 1), (b, 0)])
        dtxt = "(%s)e^x" % poly([(1, 2), (a + 2, 1), (a + b, 0)])
        d1 = "(%s)e^x + (%s)e^x" % (poly([(2, 1), (a, 0)]), poly([(1, 2), (a, 1), (b, 0)]))
        assert sp.expand(sp.diff(f, X) / sp.exp(X) - (X ** 2 + (a + 2) * X + a + b)) == 0
        x0 = r.choice([0, 1])
    else:
        n, a, cc = r.choice([1, 2, 3]), r.choice([1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 3])
        f = a * X ** n * sp.log(X) + cc * X
        txt = "%s ln x %s %s" % (poly([(a, n)]), "+" if cc > 0 else M, co(abs(cc)))
        lead = ("%s ln x + %s" % (poly([(a * n, n - 1)]), poly([(a, n - 1)]))) if n > 1 else ("%s + %d" % (lnc(a), a))
        if n == 1:
            dtxt = "%s %s %d" % (lnc(a), "+" if a + cc > 0 else M, abs(a + cc)) if a + cc else lnc(a)
        else:
            dtxt = "%s %s %d" % (lead, "+" if cc > 0 else M, abs(cc))
        d1 = "%s × ln x + %s × [[1/x]] %s %d" % (poly([(a * n, n - 1)]), poly([(a, n)]), "+" if cc > 0 else M, abs(cc))
        assert sp.simplify(sp.diff(f, X) - (a * n * X ** (n - 1) * sp.log(X) + a * X ** (n - 1) + cc)) == 0
        x0 = r.choice([1, E])
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    chk_d(f, x0, m)
    ans = sp.expand(c * m)
    g = (f.subs(X, x0 + c * H) - f.subs(X, x0)) / H
    chk_lim(g, 0, ans, var=H, eps=1e-4)
    xs = show(x0)
    arg = ("%s + %s" % (xs, co(c, "h"))) if x0 != 0 else co(c, "h")
    prompt = "함수 f(x) = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) f'(x)를 구하시오.\n(2) lim_{h→0} [[f(%s) − f(%s)/h]]의 값을 구하시오." % (txt, arg, xs)
    model = "(1) 곱의 미분법에서 f'(x) = %s = %s. (2) 주어진 극한은 %sf'(%s)이다. f'(%s) = %s이므로 구하는 값은 %s." % (d1, dtxt, "" if c == 1 else c, xs, xs, show(m), show(ans))
    return dict(type="essay", prompt=prompt, answer="(1) f'(x) = %s (2) %s" % (dtxt, pl(ans)), h=62, model=model,
                keyPoints=["곱의 미분법", "f'(x) = %s" % dtxt, "극한 = %sf'(%s)" % ("" if c == 1 else c, xs), "답 %s" % show(ans)],
                rubric=[{"text": "(1) 곱의 미분법을 바르게 적용함: %s" % d1, "points": 3}, {"text": "(1) f'(x) = %s (같은 식이면 인정)" % dtxt, "points": 2},
                        {"text": "(2) 주어진 극한이 %sf'(%s)임을 밝힘" % ("" if c == 1 else c, xs), "points": 3}, {"text": "(2) 극한값 %s" % show(ans), "points": 2}],
                topic="곱의 미분법과 미분계수의 정의", level="중상")


def s16(r):
    d = piece(r, quad_left=True)
    c, g, L = d["c"], d["g"], d["L"]
    a, b = d["a"], d["b"]
    xl, xr = c - 1, c + 1
    vl = sp.simplify(sp.diff(L, X).subs(X, xl))
    vr = sp.simplify(sp.diff(g, X).subs(X, xr))
    vr = sp.expand(sp.expand_log(vr, force=True))
    tot = sp.expand(vl + vr)
    chk_d(L, xl, vl); chk_d(g, xr, vr)
    cont = ("b = %s" % show(d["gc"])) if c == 0 else ("1 + a + b = %s" % show(d["gc"]))
    der = ("a = %s" % show(d["gd"])) if c == 0 else ("2 + a = %s" % show(d["gd"]))
    prompt = ("함수 f(x)가 x ≥ %s일 때 f(x) = %s이고, x < %s일 때 f(x) = x^2 + ax + b이다. f(x)가 x = %s에서 미분가능할 때, 다음 물음에 답하시오. (단, a, b는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) f(x)가 x = %s에서 연속일 조건을 a, b에 대한 식으로 나타내시오.\n(2) a, b의 값을 구하시오.\n(3) f'(%s) + f'(%s)의 값을 구하시오.") % (N(c), d["gt"], N(c), N(c), N(c), N(xl), N(xr))
    model = ("(1) x = %s에서 연속이려면 왼쪽 식과 오른쪽 식의 값이 같아야 하므로 %s. "
             "(2) x < %s에서 f'(x) = 2x + a, x > %s에서 f'(x) = %s이고 x = %s에서 두 값이 같아야 하므로 %s. 따라서 a = %s, b = %s. "
             "(3) f'(%s) = %s, f'(%s) = %s이므로 합은 %s.") % (N(c), cont, N(c), N(c), dtext(g), N(c), der, N(a), N(b), N(xl), show(vl), N(xr), show(vr), show(tot))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) a = %s, b = %s (3) %s" % (cont.replace("[[", "").replace("]]", ""), pl(a), pl(b), pl(tot)), h=72, model=model,
                keyPoints=["연속: %s" % cont, "미분계수: %s" % der, "a = %s, b = %s" % (N(a), N(b)), "합 %s" % show(tot)],
                rubric=[{"text": "(1) 연속 조건 %s" % cont, "points": 4}, {"text": "(2) x = %s의 좌우에서 미분계수가 같은 조건 %s" % (N(c), der), "points": 3}, {"text": "(2) a = %s, b = %s" % (N(a), N(b)), "points": 3},
                        {"text": "(3) f'(%s) = %s, f'(%s) = %s" % (N(xl), show(vl), N(xr), show(vr)), "points": 2}, {"text": "(3) 합 %s" % show(tot), "points": 2}],
                topic="미분가능성과 도함수", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
