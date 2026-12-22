#!/usr/bin/env python3
"""미적2-05 「여러 가지 미분법」(c2-diff) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2-2팀, 2026-12-22).
새 범위: 몫의 미분법(tan·sec·csc·cot, x^n), 합성함수의 미분법(x^α, ln|x|, a^x, log_a x), 매개변수·음함수·역함수의 미분법, 이계도함수.
정답은 sympy 로 계산하고 수치 미분으로 한 번 더 확인한다. ※ 빈칸 15줄이 한 쪽에 들어가도록 문장은 한 줄로 짧게 쓴다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c2diff_lib import X, T, Y, E, PI, R, show, pl, acc, val, near, M, NF, F, pick, pick_param, pick_impl, pick_inv, fam_quot, fam_recip, fam_comp, \
    fam_second, okv, poly, lin, co, par, josa, jo, frac, ex

META = dict(unit="c2-diff", tag="미적2-05", title="여러 가지 미분법", grade="기하·미적분2")


def fx0(x0, d="'"):
    return "f%s(%s)" % (d, show(x0))


def vitem(prompt, v, topic):
    return dict(prompt=prompt, answer=pl(v), accept=acc(v), topic=topic)


# ------------------------------------------------------------------ 빈칸
def b1(r):
    # ※ 빈칸을 분수·지수 안에 두면 줄이 높아져 한 쪽을 넘는다 → 빈칸은 늘 본문 줄에 둔다.
    if r.random() < 0.45:
        f, txt, x0, v = pick(r, fam_quot, kinds=[2, 3, 4, 6])
        return vitem("f(x) = %s일 때, %s = ( )" % (txt, fx0(x0)), v, "몫의 미분법 계산")
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="{[[f(x)/g(x)]]}'의 분모는 {g(x)}^2이고, 분자는 f'(x)g(x) − ( )이다.", answer="f(x)g'(x)", accept=["g'(x)f(x)", "fg'", "g'f", "f(x)g '(x)", "f(x)·g'(x)", "f(x)×g'(x)"], topic="몫의 미분법")
    if k == 1:
        return dict(prompt="{[[1/g(x)]]}'의 분모는 {g(x)}^2이고, 분자는 −( )이다.", answer="g'(x)", accept=["g'", "g '(x)"], topic="몫의 미분법")
    return dict(prompt="{[[f(x)/g(x)]]}'의 분모는 {g(x)}^2이고, 분자는 ( ) − f(x)g'(x)이다.", answer="f'(x)g(x)", accept=["g(x)f'(x)", "f'g", "gf'", "f '(x)g(x)", "f'(x)·g(x)", "f'(x)×g(x)"], topic="몫의 미분법")


def b2(r):
    n = r.choice([2, 3, 4, 5])
    c = r.choice([1, 2, 3])
    f = c / X ** n
    d = sp.diff(f, X)
    assert sp.simplify(d - (-c * n) * X ** (-n - 1)) == 0
    k = r.randrange(2)
    top = frac(c, "x^%d" % n)
    if k == 0:
        return dict(prompt="y = %s이면 y' = ( ) × x^(−%d)이다." % (top, n + 1), answer=str(-c * n), accept=[NF(-c * n)], topic="x^n의 도함수(n은 정수)")
    x0 = r.choice([1, -1])
    v = d.subs(X, x0)
    return dict(prompt="f(x) = %s일 때, f'(%s) = ( )" % (top, NF(x0)), answer=pl(v), accept=acc(v), topic="x^n의 도함수(n은 정수)")


TRIGD = [("(tan x)' = ( )", "sec^2 x", ["sec²x", "sec^2x", "sec² x", "1/cos^2 x", "1/cos²x", "(sec x)^2"], sp.tan(X), sp.sec(X) ** 2),
         ("(sec x)' = sec x × ( )", "tan x", ["tanx"], sp.sec(X), sp.sec(X) * sp.tan(X)),
         ("(csc x)' = −csc x × ( )", "cot x", ["cotx"], sp.csc(X), -sp.csc(X) * sp.cot(X)),
         ("(cot x)' = −( )", "csc^2 x", ["csc²x", "csc^2x", "csc² x", "1/sin^2 x", "1/sin²x", "(csc x)^2"], sp.cot(X), -sp.csc(X) ** 2)]


def b3(r):
    if r.random() < 0.5:
        f, txt, x0, v = pick(r, fam_recip)
        return vitem("f(x) = %s일 때, %s = ( )" % (txt, fx0(x0)), v, "몫의 미분법 계산(삼각함수·x^n)")
    p, a, ac, f, d = r.choice(TRIGD)
    for x in (0.3, 0.7, 1.1):
        assert near(val(sp.diff(f, X).subs(X, x)), val(d.subs(X, x)))
    return dict(prompt=p, answer=a, accept=ac, topic="삼각함수의 도함수(몫의 미분법)")


def b4(r):
    f, txt, x0, v = pick(r, fam_quot, kinds=[0, 0, 1, 5])
    return vitem("f(x) = %s일 때, %s = ( )" % (txt, fx0(x0)), v, "몫의 미분법 계산")


def b5(r):
    if r.random() < 0.5:
        a, ga, gpa, fpg = r.choice([1, 2, 3]), r.choice([4, 5, -1, -2]), r.choice([2, 3, -2, 4, 5]), r.choice([2, 3, -3, 4, -1, 6])
        ans = fpg * gpa      # h'(a) = f'(g(a)) g'(a)
        return dict(prompt="g(%d) = %s, g'(%d) = %s, f'(%s) = %s일 때, h(x) = f(g(x))의 h'(%d) = ( )" % (a, NF(ga), a, NF(gpa), NF(ga), NF(fpg), a),
                    answer=str(ans), accept=[NF(ans)], topic="합성함수의 미분법 계산")
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="y = f(g(x))이면 y' = f'(g(x)) × ( )이다.", answer="g'(x)", accept=["g'", "g '(x)"], topic="합성함수의 미분법")
    if k == 1:
        return dict(prompt="y = f(u), u = g(x)이면 [[dy/dx]] = [[dy/du]] × ( )이다.", answer="du/dx", accept=["[[du/dx]]", "g'(x)"], topic="합성함수의 미분법")
    return dict(prompt="y = {f(x)}^n이면 y' = n{f(x)}^(n−1) × ( )이다.", answer="f'(x)", accept=["f'", "f '(x)"], topic="합성함수의 미분법")


def b6(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[0, 8])
    return vitem("f(x) = %s일 때, %s = ( )" % (txt, fx0(x0)), v, "합성함수의 미분법 계산")


def b7(r):
    a, b = r.choice([2, 3, 4, 5, -2, -3]), r.choice([1, 2, 3, -1, 0])
    k = r.randrange(3)
    if k == 0:
        f = sp.exp(a * X + b)
        assert sp.simplify(sp.diff(f, X) - a * f) == 0
        return dict(prompt="y = %s이면 y' = ( ) × %s이다." % (ex(a, q=b), ex(a, q=b)), answer=str(a), accept=[NF(a)], topic="합성함수의 미분법(지수)")
    if k == 1:
        f = sp.sin(a * X + b)
        assert sp.simplify(sp.diff(f, X) - a * sp.cos(a * X + b)) == 0
        return dict(prompt="y = sin(%s)이면 y' = ( ) × cos(%s)이다." % (lin(a, b), lin(a, b)), answer=str(a), accept=[NF(a)], topic="합성함수의 미분법(삼각)")
    f = sp.cos(a * X + b)
    assert sp.simplify(sp.diff(f, X) + a * sp.sin(a * X + b)) == 0
    return dict(prompt="y = cos(%s)이면 y' = ( ) × sin(%s)이다." % (lin(a, b), lin(a, b)), answer=str(-a), accept=[NF(-a)], topic="합성함수의 미분법(삼각)")


def b8(r):
    f, txt, x0, v = pick(r, fam_comp, kinds=[3, 4, 5, 6])
    return vitem("f(x) = %s일 때, %s = ( )" % (txt, fx0(x0)), v, "합성함수의 미분법 계산(로그·무리)")


def b9(r):
    k = r.randrange(4)
    a = r.choice([2, 3, 5])
    if k == 0:
        assert sp.simplify(sp.diff(sp.log(sp.Abs(X)), X).subs(X, -2) - R(-1, 2)) == 0
        return dict(prompt="(ln |x|)' = ( )", answer="1/x", accept=["[[1/x]]", "x^(-1)", "x^(−1)"], topic="ln|x|의 도함수")
    if k == 1:
        assert sp.simplify(sp.diff(sp.Integer(a) ** X, X) - a ** X * sp.log(a)) == 0
        return dict(prompt="(%d^x)' = %d^x × ( )" % (a, a), answer="ln %d" % a, accept=["ln%d" % a, "log_e %d" % a], topic="a^x의 도함수")
    if k == 2:
        assert sp.simplify(sp.diff(sp.log(X) / sp.log(a), X) - 1 / (X * sp.log(a))) == 0
        return dict(prompt="(log_{%d} x)' = [[1/A]]이라 하면 A = x × ( )이다." % a, answer="ln %d" % a, accept=["ln%d" % a, "log_e %d" % a], topic="log_a x의 도함수")
    p, q = r.choice([(1, 2), (3, 2), (1, 3), (2, 3), (5, 2)])
    al = R(p, q)
    assert sp.simplify(sp.diff(X ** al, X) - al * X ** (al - 1)) == 0
    e2 = "%s%d/%d" % (M if p < q else "", abs(p - q), q)
    return dict(prompt="x > 0에서 y = x^(%d/%d)이면 y' = ( ) × x^(%s)이다." % (p, q, e2), answer="%d/%d" % (p, q),
                accept=["[[%d/%d]]" % (p, q)] + ([str(float(al))] if q == 2 else []), topic="x^α의 도함수(α는 실수)")


def b10(r):
    if r.random() < 0.55:
        xs, ys, txt, t0, m = pick_param(r, kinds=[2, 3, 5])
        return vitem("%s에서 t = %s일 때 [[dy/dx]] = ( )" % (txt, show(t0)), m, "매개변수로 나타낸 함수의 미분 계산")
    k = r.randrange(2)
    if k == 0:
        return dict(prompt="x = f(t), y = g(t)일 때, [[dy/dx]]는 g'(t)를 ( )로 나눈 것이다. (단, f'(t) ≠ 0)", answer="f'(t)", accept=["f'", "f '(t)", "dx/dt", "[[dx/dt]]"], topic="매개변수로 나타낸 함수의 미분법")
    return dict(prompt="x = f(t), y = g(t)일 때, [[dy/dx]]는 ( )를 f'(t)로 나눈 것이다. (단, f'(t) ≠ 0)", answer="g'(t)", accept=["g'", "g '(t)", "dy/dt", "[[dy/dt]]"], topic="매개변수로 나타낸 함수의 미분법")


def b11(r):
    xs, ys, txt, t0, m = pick_param(r, kinds=[0, 0, 1, 4])
    return vitem("%s에서 t = %s일 때 [[dy/dx]] = ( )" % (txt, show(t0)), m, "매개변수로 나타낸 함수의 미분 계산")


def b12(r):
    k = r.randrange(3)
    if k == 0:
        c = r.choice([1, 4, 9, 16, 25])
        m = sp.idiff(X ** 2 + Y ** 2 - c, Y, X)
        assert sp.simplify(m + X / Y) == 0 and sp.diff(Y ** 2, Y) == 2 * Y
        return dict(prompt="x^2 + y^2 = %d의 양변을 x에 대하여 미분하면 2x + ( ) × [[dy/dx]] = 0이다." % c, answer="2y", accept=[], topic="음함수의 미분법")
    Fx, txt, (p, q), m = pick_impl(r, kinds=[0, 2, 3])
    return vitem("곡선 %s 위의 점 (%s, %s)에서 [[dy/dx]] = ( )" % (txt, NF(p), NF(q)), m, "음함수의 미분 계산")


def b13(r):
    if r.random() < 0.5:
        f, txt, dom, k, c, gp = pick_inv(r, kinds=[4, 5, 1])
        return vitem("f(x) = %s%s의 역함수 g(x)에 대하여 g'(%s) = ( )" % (txt, " " + dom if dom else "", show(c)), gp, "역함수의 미분 계산")
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="f(x)의 역함수가 g(x)이고 f(a) = b이면 g'(b) × ( ) = 1이다.", answer="f'(a)", accept=["f '(a)"], topic="역함수의 미분법")
    if k == 1:
        return dict(prompt="역함수의 미분법: [[dy/dx]] × ( ) = 1", answer="dx/dy", accept=["[[dx/dy]]"], topic="역함수의 미분법")
    return dict(prompt="f(x)의 역함수가 g(x)이면 모든 x에 대하여 g'(x) × f'(( )) = 1이다.", answer="g(x)", accept=["g"], topic="역함수의 미분법")


def b14(r):
    f, txt, dom, k, c, gp = pick_inv(r, kinds=[0, 0, 1, 2, 3])
    return vitem("f(x) = %s%s의 역함수 g(x)에 대하여 g'(%s) = ( )" % (txt, " " + dom if dom else "", show(c)), gp, "역함수의 미분 계산")


def b15(r):
    k = r.randrange(3)
    if k == 0:
        f, txt, x0, v = pick(r, fam_second, order=2)
        return vitem("f(x) = %s일 때, %s = ( )" % (txt, fx0(x0, "''")), v, "이계도함수 계산")
    if k == 1:
        a = r.choice([2, 3, 4, -2, -3])
        assert sp.simplify(sp.diff(sp.exp(a * X), X, 2) - a * a * sp.exp(a * X)) == 0
        return dict(prompt="f(x) = %s이면 f''(x) = ( ) × %s이다." % (ex(a), ex(a)), answer=str(a * a), accept=[], topic="이계도함수")
    a = r.choice([2, 3, 4])
    fn = r.choice(["sin", "cos"])
    g = {"sin": sp.sin, "cos": sp.cos}[fn](a * X)
    assert sp.simplify(sp.diff(g, X, 2) + a * a * g) == 0
    return dict(prompt="f(x) = %s %s이면 f''(x) = ( ) × %s %s이다." % (fn, co(a), fn, co(a)), answer=str(-a * a), accept=[NF(-a * a)], topic="이계도함수")


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        a, b, c = r.choice([1, 2, 3, -1]), r.choice([1, 2, -1, -2, 3]), r.choice([1, 2, 3])
        x0 = r.choice([1, -1, 2])
        f = (a * X + b) / (X ** 2 + c)
        v = sp.diff(f, X).subs(X, x0)
        if v != 0 and sp.Rational(v).q <= 25:
            break
    num = sp.expand(a * (X ** 2 + c) - 2 * X * (a * X + b))
    assert sp.simplify(num / (X ** 2 + c) ** 2 - sp.diff(f, X)) == 0
    nt = poly([(num.coeff(X, 2), 2), (num.coeff(X, 1), 1), (num.coeff(X, 0), 0)])
    return dict(prompt="함수 f(x) = %s의 도함수 f'(x)를 구하고, f'(%s)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (frac(lin(a, b), "x^2 + %d" % c), NF(x0)),
                model="몫의 미분법에서 f'(x) = [[%s(x^2 + %d) − (%s) × 2x/(x^2 + %d)^2]] = [[%s/(x^2 + %d)^2]]. x = %s%s 대입하면 f'(%s) = %s."
                % ("" if a == 1 else M if a == -1 else NF(a), c, lin(a, b), c, nt, c, NF(x0), josa(x0), NF(x0), show(v)),
                keyPoints=["몫의 미분법", "f'(x) = (%s)/(x^2 + %d)^2" % (nt, c), "f'(%s) = %s" % (NF(x0), pl(v))],
                rubric=[{"text": "몫의 미분법 공식을 바르게 적용함", "points": 2}, {"text": "f'(x) = (%s)/(x^2 + %d)^2 로 정리함" % (nt, c), "points": 2},
                        {"text": "f'(%s) = %s" % (NF(x0), pl(v)), "points": 1}], h=58)


def e2(r):
    Fx, txt, (p, q), m = pick_impl(r, kinds=[0])
    a = sp.Poly(Fx, X, Y).coeff_monomial(X * Y)
    fx, fy = sp.diff(Fx, X).subs({X: p, Y: q}), sp.diff(Fx, Y).subs({X: p, Y: q})
    ay = co(a, "y"); axy = co(a, "x")
    t1 = "2x %s %s" % ("+" if a > 0 else M, co(abs(a), "y"))
    t2 = "%s + 2y" % co(a, "x")
    return dict(prompt="곡선 %s 위의 점 (%s, %s)에서의 [[dy/dx]]의 값을 구하시오. (풀이 과정을 쓰시오.)" % (txt, NF(p), NF(q)),
                model="양변을 x에 대하여 미분하면 %s + (%s)[[dy/dx]] = 0이므로 [[dy/dx]] = −[[%s/%s]]. x = %s, y = %s%s 대입하면 −[[%s/%s]] = %s."
                % (t1, t2, t1, t2, NF(p), NF(q), josa(q), par(NF(fx)), par(NF(fy)), show(m)),
                keyPoints=["양변을 x에 대하여 미분", "dy/dx = −(%s)/(%s)" % (t1, t2), "답 %s" % pl(m)],
                rubric=[{"text": "양변을 x에 대하여 미분함(xy 항은 곱의 미분법, y^2 항은 2y·dy/dx)", "points": 2},
                        {"text": "dy/dx = −(%s)/(%s)" % (t1, t2), "points": 2}, {"text": "점의 좌표를 대입하여 답 %s" % pl(m), "points": 1}], h=58)


def e3(r):
    a, b, k = r.choice([1, 2, 3, 4, 5]), r.choice([0, 1, 2, -1, -2, 3]), r.choice([1, -1, 2])
    f = X ** 3 + a * X + b
    c = f.subs(X, k)
    fp = 3 * k * k + a
    from c2diff_lib import inv_check
    inv_check(f, k, R(1, fp))
    ft = poly([(1, 3), (a, 1), (b, 0)])
    return dict(prompt="함수 f(x) = %s의 역함수를 g(x)라 할 때, g'(%s)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (ft, NF(c)),
                model="g(%s) = k라 하면 f(k) = %s, 곧 k^3 + %s = %s에서 k = %s. f'(x) = 3x^2 + %d이므로 f'(%s) = %d. 역함수의 미분법에서 g'(%s) = [[1/f'(%s)]] = [[1/%d]]."
                % (NF(c), NF(c), poly([(a, 1), (b, 0)], "k"), NF(c), NF(k), a, NF(k), fp, NF(c), NF(k), fp),
                keyPoints=["g(%s) = %s" % (NF(c), NF(k)), "f'(%s) = %d" % (NF(k), fp), "답 1/%d" % fp],
                rubric=[{"text": "f(k) = %s%s 만족시키는 k = %s%s 찾음(g(%s) = %s)" % (NF(c), josa(c), NF(k), josa(k), NF(c), NF(k)), "points": 2},
                        {"text": "f'(%s) = %d" % (NF(k), fp), "points": 1}, {"text": "역함수의 미분법으로 답 1/%d" % fp, "points": 2}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
