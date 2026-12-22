#!/usr/bin/env python3
"""미적2-08 「치환적분과 부분적분」(c2-int) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2-2팀, 2026-12-22).
새 범위: 치환적분법(일차식 치환, g(x) = t, f'(x)/f(x) 꼴, 구간 바꾸기), 부분적분법. 넓이·부피와 정적분과 급수는 넣지 않는다.
정답은 sympy 적분으로 계산하고 mpmath 수치적분으로 한 번 더 확인한다. ※ 빈칸 15줄이 한 쪽에 들어가도록 문장은 한 줄로, 빈칸은 분수·지수 밖에 둔다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c2int_lib import X, T, E, PI, R, show, pl, acc, val, near, M, NF, F, quad, pick_int, itxt, okv, V, poly, lin, co, par, josa, jo, frac, cf, ex, \
    s_linpow, s_linfn, s_poly, s_exp, s_trig, s_ln, s_fof, s_root, p_exp, p_ln, p_trig, p_twice, PI2

META = dict(unit="c2-int", tag="미적2-08", title="치환적분과 부분적분", grade="기하·미적분2")


def vit(r, fam, topic):
    f, txt, lo, hi, v = pick_int(r, fam)
    return dict(prompt="%s = ( )" % itxt(txt, lo, hi), answer=pl(v), accept=acc(v), topic=topic)


def isanti(Fx, f):
    """Fx 가 f 의 부정적분인지(미분해서 확인)"""
    return sp.simplify(sp.diff(Fx, X) - f) == 0


# ------------------------------------------------------------------ 빈칸
def b1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="g(x) = t로 놓으면 g'(x)dx = ( )이므로 ∫f(g(x))g'(x)dx = ∫f(t)dt이다.", answer="dt", accept=[], topic="치환적분법")
    if k == 1:
        return dict(prompt="∫f(g(x))g'(x)dx에서 g(x) = t로 놓으면 ∫( )dt가 된다.", answer="f(t)", accept=[], topic="치환적분법")
    return dict(prompt="한 변수를 다른 변수로 바꾸어 적분하는 방법을 ( )적분법이라 한다.", answer="치환", accept=["치환적분법", "치환적분"], topic="치환적분법")


def b2(r):
    a, b = r.choice([2, 3, 4, 5]), r.choice([0, 1, 2, -1, 3])
    k = r.randrange(4)
    if k == 0:
        assert isanti(R(1, a) * sp.exp(a * X + b), sp.exp(a * X + b))
        return dict(prompt="∫%s dx = ( ) × %s + C" % (ex(a, q=b), ex(a, q=b)), answer="1/%d" % a, accept=["[[1/%d]]" % a] + ([str(1 / a)] if a in (2, 4, 5) else []), topic="일차식의 치환")
    if k == 1:
        assert isanti(R(1, a) * sp.sin(a * X), sp.cos(a * X))
        return dict(prompt="∫cos %s dx = ( ) × sin %s + C" % (co(a), co(a)), answer="1/%d" % a, accept=["[[1/%d]]" % a] + ([str(1 / a)] if a in (2, 4, 5) else []), topic="일차식의 치환")
    if k == 2:
        assert isanti(-R(1, a) * sp.cos(a * X), sp.sin(a * X))
        return dict(prompt="∫sin %s dx = ( ) × cos %s + C" % (co(a), co(a)), answer="-1/%d" % a, accept=["−[[1/%d]]" % a, "−1/%d" % a, "-[[1/%d]]" % a] + ([str(-1 / a)] if a in (2, 4, 5) else []), topic="일차식의 치환")
    n = r.choice([2, 3, 4])
    b = b or 1
    assert isanti(R(1, a * (n + 1)) * (a * X + b) ** (n + 1), (a * X + b) ** n)
    return dict(prompt="∫(%s)^%d dx = ( ) × (%s)^%d + C" % (lin(a, b), n, lin(a, b), n + 1), answer="1/%d" % (a * (n + 1)), accept=["[[1/%d]]" % (a * (n + 1))], topic="일차식의 치환")


def b3(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="∫[[f'(x)/f(x)]]dx = ln |( )| + C", answer="f(x)", accept=["f"], topic="f'(x)/f(x) 꼴의 적분")
    if k == 1:
        c = r.choice([1, 2, 3, 4, 5])
        assert isanti(sp.log(X ** 2 + c), 2 * X / (X ** 2 + c))
        return dict(prompt="∫%s dx = ln(( )) + C" % frac("2x", "x^2 + %d" % c), answer="x^2 + %d" % c, accept=["x^2+%d" % c, "x²+%d" % c, "x² + %d" % c], topic="f'(x)/f(x) 꼴의 적분")
    if k == 2:
        assert isanti(-sp.log(sp.cos(X)), sp.tan(X))
        return dict(prompt="∫tan x dx = −ln |( )| + C", answer="cos x", accept=["cosx"], topic="f'(x)/f(x) 꼴의 적분")
    assert isanti(sp.log(sp.exp(X) + 1), sp.exp(X) / (sp.exp(X) + 1))
    return dict(prompt="∫%s dx = ln(( )) + C" % frac("e^x", "e^x + 1"), answer="e^x + 1", accept=["e^x+1"], topic="f'(x)/f(x) 꼴의 적분")


def b4(r):
    """치환할 때 적분 구간 바꾸기"""
    k = r.randrange(4)
    if k == 0:
        c, hi = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3])
        ans = hi * hi + c
        return dict(prompt="∫_{0}^{%d} 2x(x^2 + %d)^3 dx에서 x^2 + %d = t로 놓으면 t의 구간은 %d에서 ( )까지이다." % (hi, c, c, c), answer=str(ans), accept=[], topic="치환과 적분 구간")
    if k == 1:
        n = r.choice([1, 2, 3])
        return dict(prompt="∫_{1}^{e^%d} [[ln x/x]] dx에서 ln x = t로 놓으면 t의 구간은 0에서 ( )까지이다." % n if n > 1 else
                    "∫_{1}^{e} [[ln x/x]] dx에서 ln x = t로 놓으면 t의 구간은 0에서 ( )까지이다.", answer=str(n), accept=[], topic="치환과 적분 구간")
    if k == 2:
        hi, v = r.choice([(PI2, sp.Integer(1)), (PI / 6, R(1, 2))])
        assert sp.sin(hi) == v
        return dict(prompt="∫_{0}^{%s} sin^2 x cos x dx에서 sin x = t로 놓으면 t의 구간은 0에서 ( )까지이다." % show(hi), answer=pl(v), accept=acc(v), topic="치환과 적분 구간")
    a, b, hi = r.choice([(2, 1, 4), (3, 1, 5), (1, 1, 3), (1, 4, 5), (2, 1, 12)])
    ans = a * hi + b
    return dict(prompt="∫_{0}^{%d} √{%s} dx에서 %s = t로 놓으면 t의 구간은 %d에서 ( )까지이다." % (hi, lin(a, b), lin(a, b), b), answer=str(ans), accept=[], topic="치환과 적분 구간")


def b5(r):
    return vit(r, s_poly, "치환적분법 계산(다항식)")


def b6(r):
    return vit(r, s_trig, "치환적분법 계산(삼각함수)")


def b7(r):
    return vit(r, s_fof, "f'(x)/f(x) 꼴의 정적분")


def b8(r):
    return vit(r, r.choice([s_ln, s_exp]), "치환적분법 계산(지수·로그)")


def b9(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="∫f(x)g'(x)dx = f(x)g(x) − ∫( )dx", answer="f'(x)g(x)", accept=["g(x)f'(x)", "f'g", "gf'", "f '(x)g(x)"], topic="부분적분법")
    if k == 1:
        return dict(prompt="∫f(x)g'(x)dx = ( ) − ∫f'(x)g(x)dx", answer="f(x)g(x)", accept=["fg", "g(x)f(x)"], topic="부분적분법")
    return dict(prompt="곱의 미분법에서 얻은 ∫f(x)g'(x)dx = f(x)g(x) − ∫f'(x)g(x)dx를 ( )적분법이라 한다.", answer="부분", accept=["부분적분법", "부분적분"], topic="부분적분법")


def b10(r):
    k = r.randrange(5)
    if k == 0:
        return dict(prompt="∫xe^x dx에서 f(x) = x, g'(x) = e^x으로 놓으면 g(x) = ( )이다.", answer="e^x", accept=[], topic="부분적분법에서 f, g' 정하기")
    if k == 1:
        return dict(prompt="∫x cos x dx에서 f(x) = x, g'(x) = cos x로 놓으면 g(x) = ( )이다.", answer="sin x", accept=["sinx"], topic="부분적분법에서 f, g' 정하기")
    if k == 2:
        return dict(prompt="∫ln x dx에서 f(x) = ln x, g'(x) = 1로 놓으면 g(x) = ( )이다.", answer="x", accept=[], topic="부분적분법에서 f, g' 정하기")
    if k == 3:
        return dict(prompt="∫x sin x dx에서 f(x) = x, g'(x) = sin x로 놓으면 g(x) = ( )이다.", answer="-cos x", accept=["−cos x", "-cosx", "−cosx"], topic="부분적분법에서 f, g' 정하기")
    return dict(prompt="∫x ln x dx에서 f(x) = ln x, g'(x) = x로 놓으면 g(x) = ( )이다.", answer="x^2/2", accept=["[[x^2/2]]", "[[1/2]]x^2", "1/2x^2", "(1/2)x^2", "x²/2", "0.5x^2"], topic="부분적분법에서 f, g' 정하기")


def b11(r):
    k = r.randrange(4)
    if k == 0:
        assert isanti(X * sp.log(X) - X, sp.log(X))
        return dict(prompt="∫ln x dx = x ln x − ( ) + C", answer="x", accept=[], topic="부분적분법의 결과")
    if k == 1:
        assert isanti(X * sp.exp(X) - sp.exp(X), X * sp.exp(X))
        return dict(prompt="∫xe^x dx = xe^x − ( ) + C", answer="e^x", accept=[], topic="부분적분법의 결과")
    if k == 2:
        assert isanti(X * sp.sin(X) + sp.cos(X), X * sp.cos(X))
        return dict(prompt="∫x cos x dx = x sin x + ( ) + C", answer="cos x", accept=["cosx"], topic="부분적분법의 결과")
    assert isanti(-X * sp.cos(X) + sp.sin(X), X * sp.sin(X))
    return dict(prompt="∫x sin x dx = −x cos x + ( ) + C", answer="sin x", accept=["sinx"], topic="부분적분법의 결과")


def b12(r):
    return vit(r, p_exp, "부분적분법 계산(지수)")


def b13(r):
    return vit(r, p_ln, "부분적분법 계산(로그)")


def b14(r):
    return vit(r, p_trig, "부분적분법 계산(삼각)")


def b15(r):
    return vit(r, r.choice([s_linpow, s_linfn, s_root]), "치환적분법 계산(일차식·무리함수)")


# ------------------------------------------------------------------ 서술형
def e1(r):
    c, n, k = r.choice([1, 2, 3]), r.choice([2, 3]), r.choice([1, 2, 3])
    f = 2 * k * X * (X ** 2 + c) ** n
    v = sp.integrate(f, (X, 0, 1))
    assert near(quad(f, 0, 1), val(v), 1e-9)
    tv = sp.integrate(k * T ** n, (T, c, c + 1))
    assert tv == v
    body = "%s(x^2 + %d)^%d" % (co(2 * k), c, n)
    ks = "" if k == 1 else str(k)
    return dict(prompt="∫_{0}^{1} %s dx의 값을 치환적분법으로 구하시오. (풀이 과정을 쓰시오.)" % body,
                model="x^2 + %d = t로 놓으면 2x dx = dt이고, x = 0일 때 t = %d, x = 1일 때 t = %d. 따라서 ∫_{%d}^{%d} %st^%d dt = [[[%s/%d]]t^%d]_{%d}^{%d} = %s."
                .replace("[[[%s/%d]]t^%d]", "[%s t^%d ÷ %d]") % (c, c, c + 1, c, c + 1, ks, n, ks, n + 1, n + 1, c, c + 1, show(v)),
                keyPoints=["x^2 + %d = t, 2x dx = dt" % c, "구간 %d → %d" % (c, c + 1), "답 %s" % pl(v)],
                rubric=[{"text": "x^2 + %d = t로 놓고 2x dx = dt를 구함" % c, "points": 2}, {"text": "적분 구간을 t = %d에서 t = %d까지로 바꿈" % (c, c + 1), "points": 1},
                        {"text": "답 %s" % pl(v), "points": 2}], h=58)


def e2(r):
    n = r.choice([1, 2])
    c = r.choice([1, 2, 3, 4, 5, 6, 8]) if n == 1 else r.choice([1, 3, 6, 9])
    f = c * X ** n * sp.log(X)
    v = V(sp.integrate(f, (X, 1, E)))
    assert near(quad(f, 1, val(E)), val(v), 1e-9)
    G = R(c, n + 1) * X ** (n + 1)
    first = G.subs(X, E)
    second = sp.integrate(G / X, (X, 1, E))
    assert sp.simplify(first - second - v) == 0
    body = "%s ln x" % co(c, "x" if n == 1 else "x^2")
    return dict(prompt="∫_{1}^{e} %s dx의 값을 부분적분법으로 구하시오. (풀이 과정을 쓰시오.)" % body,
                model="f(x) = ln x, g'(x) = %s%s 놓으면 f'(x) = [[1/x]], g(x) = %s. ∫_{1}^{e} %s dx = [%s ln x]_{1}^{e} − ∫_{1}^{e} %s dx = %s − (%s) = %s."
                % (co(c, "x" if n == 1 else "x^2"), jo(co(c, "x" if n == 1 else "x^2"), "으로", "로"), show(G), body, show(G), show(sp.simplify(G / X)), show(first), show(second), show(v)),
                keyPoints=["f = ln x, g' = %s" % co(c, "x" if n == 1 else "x^2"), "부분적분법", "답 %s" % pl(v)],
                rubric=[{"text": "f(x) = ln x, g'(x) = %s%s 놓음" % (co(c, "x" if n == 1 else "x^2"), jo(co(c, "x" if n == 1 else "x^2"), "으로", "로")), "points": 1},
                        {"text": "부분적분법의 식 [%s ln x]_{1}^{e} − ∫_{1}^{e} %s dx 를 세움" % (show(G), show(sp.simplify(G / X))), "points": 2},
                        {"text": "답 %s" % pl(v), "points": 2}], h=58)


def e3(r):
    a, b = r.choice([1, 2, 3, 4]), r.choice([0, 1, 2, -1, 3, -2])
    f = (a * X + b) * sp.exp(X)
    v = V(sp.integrate(f, (X, 0, 1)))
    assert near(quad(f, 0, 1), val(v), 1e-9)
    first = (a + b) * E - b
    second = sp.integrate(a * sp.exp(X), (X, 0, 1))
    assert sp.simplify(first - second - v) == 0
    body = ("(%s)e^x" % lin(a, b)) if b else "%se^x" % co(a)
    return dict(prompt="∫_{0}^{1} %s dx의 값을 부분적분법으로 구하시오. (풀이 과정을 쓰시오.)" % body,
                model="f(x) = %s, g'(x) = e^x으로 놓으면 f'(x) = %d, g(x) = e^x. ∫_{0}^{1} %s dx = [%s]_{0}^{1} − ∫_{0}^{1} %se^x dx = (%s) − (%s) = %s."
                % (lin(a, b), a, body, body, "" if a == 1 else a, show(first), show(second), show(v)),
                keyPoints=["f = %s, g' = e^x" % lin(a, b), "부분적분법", "답 %s" % pl(v)],
                rubric=[{"text": "f(x) = %s, g'(x) = e^x으로 놓음" % lin(a, b), "points": 1},
                        {"text": "부분적분법의 식 [%s]_{0}^{1} − ∫_{0}^{1} %se^x dx 를 세움" % (body, "" if a == 1 else a), "points": 2},
                        {"text": "답 %s" % pl(v), "points": 2}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
