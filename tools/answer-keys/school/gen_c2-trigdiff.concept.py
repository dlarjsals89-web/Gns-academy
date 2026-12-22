#!/usr/bin/env python3
"""미적2-04 「삼각함수의 미분」(c2-trigdiff) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
범위(2022 개정 미적분Ⅱ): 삼각함수의 덧셈정리(sin, cos, tan), 삼각함수의 극한(lim sin x/x = 1), 사인함수와 코사인함수의 도함수.
몫·합성함수의 미분법(다음 단원)이 필요한 tan x 의 도함수, sin 2x 의 미분은 내지 않는다. 정답은 Fraction/sympy 로 계산하고 수치로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c2trig_lib import *

META = dict(unit="c2-trigdiff", tag="미적2-04", title="삼각함수의 미분", grade="기하·미적분2")


def A(e):
    return dict(answer=pl(e), accept=acc(e))


def AF(x):
    return dict(answer=plain(x), accept=racc(x))


def f1(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="sin(α + β) = sin α cos β + ( )", answer="cos α sin β", accept=["cosαsinβ", "sin β cos α", "sinβcosα"], wide=True, topic="사인의 덧셈정리")
    if k == 1:
        return dict(prompt="cos(α + β) = cos α cos β − ( )", answer="sin α sin β", accept=["sinαsinβ", "sin β sin α", "sinβsinα"], wide=True, topic="코사인의 덧셈정리")
    if k == 2:
        return dict(prompt="cos(α − β) = cos α cos β + ( )", answer="sin α sin β", accept=["sinαsinβ", "sin β sin α", "sinβsinα"], wide=True, topic="코사인의 덧셈정리")
    return dict(prompt="sin(α − β) = sin α cos β − ( )", answer="cos α sin β", accept=["cosαsinβ", "sin β cos α", "sinβcosα"], wide=True, topic="사인의 덧셈정리")


def f2(r):
    if r.random() < 0.5:
        return dict(prompt="tan(α + β) = [[tan α + tan β/A]]에서 A = ( )", answer="1 - tan α tan β", accept=["1 − tan α tan β", "1-tanαtanβ", "1−tanαtanβ", "1 - tan β tan α"], wide=True, topic="탄젠트의 덧셈정리")
    return dict(prompt="tan(α − β) = [[tan α − tan β/A]]에서 A = ( )", answer="1 + tan α tan β", accept=["1+tanαtanβ", "1 + tan β tan α", "tan α tan β + 1"], wide=True, topic="탄젠트의 덧셈정리")


def f3(r):
    d = special(r)
    return dict(prompt="%s = ( )" % d["txt"], answer=d["p"], accept=d["acc"], wide=True, topic="덧셈정리로 구하는 삼각함수의 값", why=d["why"])


def f4(r):
    d = add_rat(r)
    return dict(prompt="%s이고 %s일 때, %s = ( )이다." % (d["cond"], d["given"], d["key"]), topic="덧셈정리", why=d["form"], **AF(d["ans"]))


def f5(r):
    a, b, pm, ans = tan_add(r)
    return dict(prompt="tan α = %s, tan β = %s일 때, tan(α %s β) = ( )이다." % (N(a), N(b), "+" if pm > 0 else M), topic="탄젠트의 덧셈정리", **AF(ans))


def f6(r):
    m1, m2, ans = two_lines(r)
    return dict(prompt="두 직선 y = %s, y = %s가 이루는 예각의 크기를 θ라 할 때, tan θ = ( )이다." % (co(m1), co(m2)), topic="두 직선이 이루는 각",
                why="tan θ = |[[m − m'/1 + mm']]|", **AF(ans))


def f7(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="%s[[sin x/x]] = ( )이다. (단, x의 단위는 라디안)" % LIM0, answer="1", accept=[], topic="삼각함수의 극한")
    if k == 1:
        return dict(prompt="%s[[tan x/x]] = ( )이다. (단, x의 단위는 라디안)" % LIM0, answer="1", accept=[], topic="삼각함수의 극한")
    return dict(prompt="%s[[sin x/x]] = 1은 x의 단위가 ( )일 때 성립한다." % LIM0, answer="라디안", accept=["rad", "호도법"], topic="삼각함수의 극한")


def f8(r):
    f, txt, ans, why = lim_trig(r, r.choice([0, 1]))
    return dict(prompt="%s = ( )이다." % txt, topic="삼각함수의 극한", why=why, **A(ans))


def f9(r):
    f, txt, ans, why = lim_trig(r, r.choice([2, 3, 4]))
    return dict(prompt="%s = ( )이다." % txt, topic="삼각함수의 극한", why=why, **A(ans))


def f10(r):
    f, txt, ans, why = lim_trig(r, r.choice([5, 6]))
    return dict(prompt="%s = ( )이다." % txt, topic="1 − cos x 꼴의 극한", why=why, **A(ans))


def f11(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="함수 y = sin x의 도함수는 y' = ( )이다.", answer="cos x", accept=["cosx"], topic="사인함수의 도함수")
    if k == 1:
        return dict(prompt="함수 y = cos x의 도함수는 y' = ( )이다.", answer="-sin x", accept=["−sin x", "-sinx", "−sinx"], topic="코사인함수의 도함수")
    a, b = r.choice([2, 3, 4, 5]), r.choice([2, 3, 4, 5])
    assert sp.simplify(sp.diff(a * sp.sin(X) + b * sp.cos(X), X) - (a * sp.cos(X) - b * sp.sin(X))) == 0
    return dict(prompt="함수 y = %d sin x + %d cos x의 도함수는 y' = %d cos x − ( )이다." % (a, b, a), answer="%d sin x" % b, accept=["%dsinx" % b, "%dsin x" % b], topic="삼각함수의 도함수")


def f12(r):
    f, txt, x0, m = d_at(r, 0)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="sin x, cos x의 미분", **A(m))


def f13(r):
    f, txt, x0, m = d_at(r, 1)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="곱의 미분법과 삼각함수", **A(m))


def f14(r):
    f, txt, x0, m = d_at(r, 2)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="곱의 미분법과 삼각함수", **A(m),
                why="sin^2 x = sin x × sin x, cos^2 x = cos x × cos x로 보고 곱의 미분법을 쓴다.")


def f15(r):
    d = dbl(r)
    key = r.choice(["sin 2α", "cos 2α"])
    return dict(prompt="%s이고 sin α = %s일 때, %s = ( )이다." % (d["cond"], N(d["s"]), key), topic="덧셈정리의 활용(2α)",
                why="sin 2α = sin(α + α) = 2 sin α cos α, cos 2α = cos(α + α) = cos^2 α − sin^2 α", **AF(d["vals"][key]))


# ------------------------------------------------------------------ 서술형
def e1(r):
    d = add_rat(r)
    need = "cos α = %s, %s" % (N(d["ca"]), ("sin β = %s" % N(d["sb"])) if d["give_cos_b"] else ("cos β = %s" % N(d["cb"])))
    return dict(prompt="%s이고 %s일 때, %s의 값을 구하시오." % (d["cond"], d["given"], d["key"]),
                model="각의 범위와 sin^2 θ + cos^2 θ = 1에서 %s. 덧셈정리 %s = %s에 대입하면 %s." % (need, d["key"], d["form"], N(d["ans"])),
                keyPoints=[need, "%s = %s" % (d["key"], d["form"]), "답 %s" % N(d["ans"])],
                rubric=[{"text": "각의 범위에 맞게 %s (부호 포함)" % need, "points": 2}, {"text": "덧셈정리 %s = %s를 바르게 씀" % (d["key"], d["form"]), "points": 1}, {"text": "값 %s" % N(d["ans"]), "points": 2}])


def e2(r):
    a = r.choice([1, 2, 3, 4, 5, 6])
    f = (1 - sp.cos(a * X)) / X ** 2
    ans = sp.Rational(a * a, 2)
    assert sp.limit(f, X, 0) == ans
    chk_lim(f, 0, ans, eps=1e-5)
    c = tr("cos", a)
    s_ = tr("sin", a)
    return dict(prompt="극한 %s[[1 − %s/x^2]]의 값을 구하시오. (%s[[sin x/x]] = 1을 이용하는 과정이 드러나게 쓰시오.)" % (LIM0, c, LIM0),
                model="분자·분모에 1 + %s를 곱하면 [[1 − cos^2 %s/x^2(1 + %s)]] = [[sin^2 %s/x^2]] × [[1/1 + %s]] = ([[%s/%s]])^2 × %d × [[1/1 + %s]]. x → 0일 때 [[%s/%s]] → 1, %s → 1이므로 극한값은 %d × [[1/2]] = %s." % (
                    c, co(a), c, co(a), c, s_, co(a), a * a, c, s_, co(a), c, a * a, show(ans)),
                keyPoints=["1 + %s를 곱함" % c, "sin^2 %s 꼴" % co(a), "답 %s" % show(ans)],
                rubric=[{"text": "분자·분모에 1 + %s를 곱하여 sin^2 %s 꼴로 바꿈" % (c, co(a)), "points": 2}, {"text": "[[%s/%s]] → 1을 이용함" % (s_, co(a)), "points": 2}, {"text": "극한값 %s" % show(ans), "points": 1}], h=58)


def e3(r):
    k = r.randrange(3)
    S, C_ = sp.sin(X), sp.cos(X)
    if k == 0:
        a = r.choice([1, 2, 3])
        f, txt = a * X * S, ct(a, "x sin x")
        d1 = "%s × sin x + %s × cos x" % (a, co(a))
        dt = lincomb([(a, "sin x"), (a, "x cos x")])
        x0 = r.choice([PI / 2, PI])
    elif k == 1:
        a = r.choice([1, 2, 3])
        f, txt = a * X * C_, ct(a, "x cos x")
        d1 = "%s × cos x + %s × (−sin x)" % (a, co(a))
        dt = lincomb([(a, "cos x"), (-a, "x sin x")])
        x0 = r.choice([PI / 2, PI])
    else:
        f, txt = sp.exp(X) * S, "e^x sin x"
        d1 = "e^x × sin x + e^x × cos x"
        dt = "e^x(sin x + cos x)"
        x0 = sp.Integer(0)
    m = sp.nsimplify(sp.simplify(sp.diff(f, X).subs(X, x0)))
    chk_d(f, x0, m)
    return dict(prompt="함수 f(x) = %s를 곱의 미분법으로 미분하여 f'(x)를 구하고, f'(%s)의 값을 구하시오." % (txt, show(x0)),
                model="곱의 미분법에서 f'(x) = %s = %s. 따라서 f'(%s) = %s." % (d1, dt, show(x0), show(m)),
                keyPoints=["곱의 미분법", "f'(x) = %s" % dt, "f'(%s) = %s" % (show(x0), show(m))],
                rubric=[{"text": "곱의 미분법을 바르게 적용함: %s" % d1, "points": 2}, {"text": "f'(x) = %s (같은 식이면 인정)" % dt, "points": 1}, {"text": "f'(%s) = %s" % (show(x0), show(m)), "points": 2}], h=55)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
