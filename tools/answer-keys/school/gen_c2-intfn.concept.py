#!/usr/bin/env python3
"""미적2-07 「여러 가지 함수의 적분」(c2-intfn) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
범위(2022 개정 미적분Ⅱ): y = x^n (n 은 실수), 1/x, e^x, a^x, sin x, cos x, sec^2 x 의 부정적분과 정적분, 식을 변형하여 적분하기.
치환적분법·부분적분법(다음 단원)이 필요한 적분과 넓이(정적분의 활용)는 내지 않는다. 정답은 sympy 로 계산하고 수치 적분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c2intfn_lib import *

META = dict(unit="c2-intfn", tag="미적2-07", title="여러 가지 함수의 적분", grade="기하·미적분2")


def A(e):
    return dict(answer=pl(e), accept=acc(e))


def D(fn, topic, **kw):
    def g(r):
        d = fn(r)
        why = ("%s%s 고쳐서 적분한다." % (d["simp"], jo(d["simp"], "으로", "로"))) if d.get("simp") else kw.get("why", "")
        return dict(prompt="%s = ( )이다." % itxt(d), topic=topic, why=why, **A(d["v"]))
    return g


def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="∫ [[1/x]] dx = ( ) + C", answer="ln|x|", accept=["ln |x|", "ln｜x｜"], topic="1/x의 부정적분")
    if k == 1:
        return dict(prompt="n ≠ −1인 실수 n에 대하여 ∫ x^n dx = [[1/A]]x^(n+1) + C일 때, A = ( )", answer="n + 1", accept=["n+1", "1 + n", "1+n"], topic="x^n의 부정적분")
    return dict(prompt="∫ x^n dx = [[1/n + 1]]x^(n+1) + C는 n ≠ ( )일 때 성립한다.", answer="-1", accept=["−1"], topic="x^n의 부정적분")


def f2(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="∫ e^x dx = ( ) + C", answer="e^x", accept=["eˣ"], topic="지수함수의 부정적분")
    base = r.choice([2, 3, 5, 7, 10])
    assert sp.simplify(sp.diff(sp.Integer(base) ** X / sp.log(base), X) - sp.Integer(base) ** X) == 0
    return dict(prompt="∫ %d^x dx = [[%d^x/A]] + C일 때, A = ( )" % (base, base), answer="ln %d" % base, accept=["ln%d" % base, "log_e %d" % base], topic="지수함수의 부정적분")


def f3(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="∫ sin x dx = ( ) + C", answer="-cos x", accept=["−cos x", "-cosx", "−cosx"], topic="삼각함수의 부정적분")
    if k == 1:
        return dict(prompt="∫ cos x dx = ( ) + C", answer="sin x", accept=["sinx"], topic="삼각함수의 부정적분")
    if k == 2:
        return dict(prompt="∫ sec^2 x dx = ( ) + C", answer="tan x", accept=["tanx"], topic="삼각함수의 부정적분")
    return dict(prompt="tan^2 x = sec^2 x − 1이므로 ∫ tan^2 x dx = ( ) − x + C", answer="tan x", accept=["tanx"], topic="삼각함수의 부정적분")


def f4(r):
    n = r.choice([2, 3, 4, 5])
    c = sp.Rational(-1, n - 1)
    assert sp.simplify(sp.diff(c * X ** (1 - n), X) - X ** (-n)) == 0
    return dict(prompt="∫ [[1/x^%d]] dx = A × [[1/x%s]] + C일 때, 상수 A = ( )" % (n, "" if n == 2 else "^%d" % (n - 1)), topic="x^n의 부정적분(n이 음의 정수)", **A(c))


def f5(r):
    k = r.randrange(4)
    if k == 0:
        t, body, c, g, G = "√{x}", "x√{x}", R(2, 3), SQ, X * SQ
    elif k == 1:
        t, body, c, g, G = "[[1/√{x}]]", "√{x}", sp.Integer(2), 1 / SQ, SQ
    elif k == 2:
        t, body, c, g, G = "x√{x}", "x^2√{x}", R(2, 5), X * SQ, X ** 2 * SQ
    else:
        a = r.choice([3, 6, 9])
        t, body, c, g, G = "%d√{x}" % a, "x√{x}", sp.Rational(2 * a, 3), a * SQ, X * SQ
    assert sp.simplify(sp.diff(c * G, X) - g) == 0
    return dict(prompt="∫ %s dx = A × %s + C일 때, 상수 A = ( )" % (t, body), topic="x^n의 부정적분(n이 유리수)", **A(c))


def f13(r):
    d = antider(r)
    return dict(prompt="f'(x) = %s%s이고 f(%s) = %s일 때, f(%s) = ( )이다." % (d["txt"], d["dom"], show(d["c0"]), N(d["v0"]), show(d["c1"])), topic="부정적분과 적분상수", **A(d["ans"]))


# ------------------------------------------------------------------ 서술형
def e1(r):
    a, b = r.choice([1, 2, 3, -1, -2, 4]), r.choice([1, 2, 3, -1, -2, -3])
    k = r.randrange(2)
    if k == 0:
        g = (X ** 2 + a * X + b) / X
        t = "[[%s/x]]" % poly([(1, 2), (a, 1), (b, 0)])
        split = join(["x", N(a), cfrac(b, "x")])
        G = X ** 2 / 2 + a * X + b * sp.log(X)
        Gt = join(["[[1/2]]x^2", co(a), ("%s ln|x|" % N(b)) if abs(b) != 1 else ((M if b < 0 else "") + "ln|x|")])
    else:
        g = (a * X + b) / X ** 2
        t = "[[%s/x^2]]" % poly([(a, 1), (b, 0)])
        split = join([cfrac(a, "x"), cfrac(b, "x^2")])
        G = a * sp.log(X) - b / X
        Gt = join([("%s ln|x|" % N(a)) if abs(a) != 1 else ((M if a < 0 else "") + "ln|x|"), cfrac(-b, "x")])
    assert sp.simplify(sp.diff(G, X) - g) == 0
    return dict(prompt="부정적분 ∫ %s dx를 구하시오." % t,
                model="분자의 각 항을 분모로 나누면 %s = %s. 각 항을 적분하면 %s + C (C는 적분상수)." % (t, split, Gt),
                keyPoints=["나누어 %s" % split, "%s + C" % Gt],
                rubric=[{"text": "피적분함수를 %s로 나눔" % split, "points": 2}, {"text": "∫ [[1/x]] dx = ln|x|를 바르게 씀 (ln x로만 쓰면 1점)", "points": 2}, {"text": "%s + C (적분상수 포함)" % Gt, "points": 1}], h=50)


def e2(r):
    d = antider(r)
    fx = "%s %s %s" % (d["Ft"], "+" if val(d["C"]) >= 0 else M, show(abs(d["C"]) if d["C"].is_number and val(d["C"]) < 0 else d["C"])) if d["C"] != 0 else d["Ft"]
    if d["C"].is_number and val(d["C"]) < 0:
        fx = "%s %s %s" % (d["Ft"], M, show(-d["C"]))
    return dict(prompt="함수 f(x)가 f'(x) = %s%s, f(%s) = %s%s 만족시킬 때, f(x)를 구하고 f(%s)의 값을 구하시오." % (d["txt"], d["dom"], show(d["c0"]), N(d["v0"]), jo(str(abs(d["v0"])), "을", "를"), show(d["c1"])),
                model="f(x) = ∫ f'(x) dx = %s + C. f(%s) = %s에서 C = %s이므로 f(x) = %s. 따라서 f(%s) = %s." % (d["Ft"], show(d["c0"]), N(d["v0"]), show(d["C"]), fx, show(d["c1"]), show(d["ans"])),
                keyPoints=["f(x) = %s + C" % d["Ft"], "C = %s" % show(d["C"]), "f(%s) = %s" % (show(d["c1"]), show(d["ans"]))],
                rubric=[{"text": "부정적분 %s + C" % d["Ft"], "points": 2}, {"text": "조건으로 적분상수 C = %s" % show(d["C"]), "points": 1}, {"text": "f(%s) = %s" % (show(d["c1"]), show(d["ans"])), "points": 2}], h=55)


def e3(r):
    d = (I_fac if r.random() < 0.5 else I_ident)(r)
    return dict(prompt="정적분 %s의 값을 구하시오. (피적분함수를 간단히 하는 과정을 쓰시오.)" % itxt(d),
                model="피적분함수를 간단히 하면 %s = %s. 따라서 ∫_{%s}^{%s} (%s) dx = %s." % (d["txt"], d["simp"], show(d["lo"]), show(d["hi"]), d["simp"], show(d["v"])),
                keyPoints=["%s = %s" % (d["txt"], d["simp"]), "답 %s" % show(d["v"])],
                rubric=[{"text": "피적분함수를 %s%s 간단히 함" % (d["simp"], jo(d["simp"], "으로", "로")), "points": 2}, {"text": "간단히 한 식의 부정적분을 바르게 구함", "points": 1}, {"text": "정적분의 값 %s" % show(d["v"]), "points": 2}], h=55)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, D(I_inv, "1/x의 정적분"), D(I_exp, "e^x의 정적분"), D(I_trig, "sin x, cos x의 정적분"), D(I_div, "나누어 적분하기"),
                       D(I_ax, "a^x의 정적분"), D(I_fac, "인수분해하여 적분하기"), D(I_ident, "삼각함수 사이의 관계와 적분"), f13, D(I_pow, "x^n의 정적분(n이 유리수·음수)"),
                       D(I_shift, "지수법칙과 적분", why="e^(x+a) = e^a × e^x, a^(x+1) = a × a^x으로 고쳐서 적분한다.")], [e1, e2, e3])
