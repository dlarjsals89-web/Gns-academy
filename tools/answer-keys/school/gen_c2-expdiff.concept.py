#!/usr/bin/env python3
"""미적2-03 「지수함수와 로그함수의 미분」(c2-expdiff) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
범위(2022 개정 미적분Ⅱ): 지수함수·로그함수의 극한(무리수 e, 자연로그, lim ln(1+x)/x, lim (e^x−1)/x 등), y = e^x, a^x, ln x, log_a x 의 도함수.
합성함수·몫의 미분법(다음 단원)은 쓰지 않는다. 정답은 sympy 로 계산하고 수치(극한 대입·수치 미분)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c2exp_lib import *

META = dict(unit="c2-expdiff", tag="미적2-03", title="지수함수와 로그함수의 미분", grade="기하·미적분2")


def A(e):
    return dict(answer=pl(e), accept=acc(e))


def f1(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="%s(1 + x)^([[1/x]]) = ( )이다." % LIM0, answer="e", accept=[], topic="무리수 e의 정의")
    if k == 1:
        return dict(prompt="%s(1 + [[1/x]])^x = ( )이다." % LIMI, answer="e", accept=[], topic="무리수 e의 정의")
    if k == 2:
        return dict(prompt="무리수 e를 밑으로 하는 로그 log_{e} x를 x의 ( )라 하고, 간단히 ln x로 나타낸다.", answer="자연로그", accept=[], topic="자연로그")
    return dict(prompt="ln e = ( )이다.", answer="1", accept=[], topic="자연로그")


def f2(r):
    f, txt, x0, ans, _ = lim_e(r)
    return dict(prompt="%s = ( )이다." % txt, topic="e의 정의를 이용한 극한", **A(ans))


def f3(r):
    f, txt, ans, why = lim_basic(r, 0)
    return dict(prompt="%s = ( )이다." % txt, topic="로그함수의 극한", why=why, **A(ans))


def f4(r):
    f, txt, ans, why = lim_basic(r, 1)
    return dict(prompt="%s = ( )이다." % txt, topic="지수함수의 극한", why=why, **A(ans))


def f5(r):
    f, txt, ans, why = lim_basic(r, r.choice([2, 3]))
    return dict(prompt="%s = ( )이다." % txt, topic="밑이 e가 아닌 지수·로그함수의 극한", why=why, **A(ans))


def f6(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="함수 y = e^x의 도함수는 y' = ( )이다.", answer="e^x", accept=["eˣ"], topic="지수함수의 도함수")
    if k == 1:
        return dict(prompt="함수 y = ln x의 도함수는 y' = ( )이다.", answer="1/x", accept=["[[1/x]]"], topic="로그함수의 도함수")
    return dict(prompt="함수 y = e^x의 x = 0에서의 미분계수는 ( )이다.", answer="1", accept=[], topic="지수함수의 도함수")


def f7(r):
    base = r.choice([2, 3, 5, 7, 10])
    if r.random() < 0.5:
        assert sp.simplify(sp.diff(sp.Integer(base) ** X, X) - sp.Integer(base) ** X * sp.log(base)) == 0
        return dict(prompt="함수 y = %d^x의 도함수는 y' = %d^x × ( )이다." % (base, base), answer="ln %d" % base, accept=["ln%d" % base, "log_e %d" % base], topic="지수함수의 도함수")
    assert sp.simplify(sp.diff(sp.log(X) / sp.log(base), X) - 1 / (X * sp.log(base))) == 0
    return dict(prompt="함수 y = %s의 도함수는 y' = [[1/x × A]]이고, A = ( )이다." % logb(base), answer="ln %d" % base, accept=["ln%d" % base, "log_e %d" % base], topic="로그함수의 도함수")


def f8(r):
    f, txt, x0, m = d_at(r, 0)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, N(x0)), topic="e^x의 미분", **A(m))


def f9(r):
    a = r.choice([1, 2, 3, 4, 5, -1, -2, -3])
    f = (X + a) * sp.exp(X)
    d = sp.simplify(sp.diff(f, X) / sp.exp(X))
    assert sp.expand(d - (X + a + 1)) == 0
    ans = poly([(1, 1), (a + 1, 0)])
    return dict(prompt="함수 f(x) = (%s)e^x의 도함수는 f'(x) = (A)e^x이고, A = ( )이다." % poly([(1, 1), (a, 0)]), answer=ans.replace(M, "-"),
                accept=[ans, ans.replace(" ", ""), ans.replace(M, "-").replace(" ", "")], topic="곱의 미분법과 e^x", why="(x %s %d)'e^x + (x %s %d)(e^x)'" % ("+" if a > 0 else M, abs(a), "+" if a > 0 else M, abs(a)))


def f10(r):
    f, txt, x0, m = d_at(r, 1)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="ln x의 미분", **A(m))


def f11(r):
    f, txt, x0, m = d_at(r, 5)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="지수·로그의 성질과 미분", **A(m),
                why="e^(x+a) = e^a × e^x, ln ax = ln a + ln x, ln x^n = n ln x, a^(x+1) = a × a^x으로 바꾸어 미분한다.")


def f12(r):
    f, txt, x0, m = d_at(r, 3)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="곱의 미분법과 ln x", **A(m))


def f13(r):
    f, txt, x0, m = d_at(r, 4)
    return dict(prompt="함수 f(x) = %s에 대하여 f'(%s) = ( )이다." % (txt, show(x0)), topic="a^x, log_a x의 미분", **A(m))


def f14(r):
    f, txt, ans, why = lim_basic(r, r.choice([4, 5, 6, 7]))
    return dict(prompt="%s = ( )이다." % txt, topic="지수·로그함수의 극한", why=why, **A(ans))


def f15(r):
    while True:
        f, txt, x0, m = d_at(r, r.choice([0, 1, 2, 3]))
        if sp.sympify(x0).is_Integer or x0 == E:      # 분수 x를 넣으면 분수 안에 분수가 들어가 인쇄가 깨진다
            break
    c = r.choice([1, 2, 3])
    ans = sp.expand(c * m)
    hh = sp.Symbol("h")
    g = (f.subs(X, x0 + c * hh) - f.subs(X, x0)) / hh
    chk_lim(g, 0, ans, var=hh, eps=1e-4)
    return dict(prompt="함수 f(x) = %s에 대하여 lim_{h→0} [[f(%s) − f(%s)/h]] = ( )이다." % (txt, ("%s + %s" % (show(x0), co(c, "h"))) if x0 != 0 else co(c, "h"), show(x0)),
                topic="미분계수의 정의", why="%sf'(%s)" % ("" if c == 1 else c, show(x0)), **A(ans))


# ------------------------------------------------------------------ 서술형
def e1(r):
    a, b = r.choice([1, 2, 3, 4, 5, 6]), r.choice([1, 2, 3, 4, 5])
    k = r.randrange(2)
    if k == 0:
        f, txt = (sp.exp(a * X) - 1) / sp.log(1 + b * X), "[[%s − 1/%s]]" % (ex(a), ln1(b))
        mid = "[[%s − 1/%s]] × [[%s/%s]] × [[%s/%s]]" % (ex(a), co(a), co(b), ln1(b), co(a), co(b))
        base = "%s[[%s − 1/%s]] = 1, %s[[%s/%s]] = 1" % (LIM0, ex(a), co(a), LIM0, ln1(b), co(b))
    else:
        f, txt = sp.log(1 + a * X) / (sp.exp(b * X) - 1), "[[%s/%s − 1]]" % (ln1(a), ex(b))
        mid = "[[%s/%s]] × [[%s/%s − 1]] × [[%s/%s]]" % (ln1(a), co(a), co(b), ex(b), co(a), co(b))
        base = "%s[[%s/%s]] = 1, %s[[%s − 1/%s]] = 1" % (LIM0, ln1(a), co(a), LIM0, ex(b), co(b))
    ans = sp.Rational(a, b)
    assert sp.limit(f, X, 0) == ans
    chk_lim(f, 0, ans)
    return dict(prompt="극한 %s%s의 값을 구하시오. (기본 극한을 어떻게 썼는지 드러나게 쓰시오.)" % (LIM0, txt),
                model="%s = %s 로 바꾼다. %s이므로 극한값은 1 × 1 × %s = %s." % (txt, mid, base, show(ans), show(ans)),
                keyPoints=["기본 극한 꼴로 변형", base, "답 %s" % show(ans)],
                rubric=[{"text": "기본 극한 꼴이 나오도록 식을 %s 꼴로 변형함" % mid, "points": 2}, {"text": "%s을 이용함" % base, "points": 2}, {"text": "극한값 %s" % show(ans), "points": 1}], h=55)


def e2(r):
    k = r.randrange(2)
    if k == 0:
        a, b = r.choice([1, 2, 3, -1, -2, 4]), r.choice([1, 2, 3, -1, -2, -3])
        f = (X ** 2 + a * X + b) * sp.exp(X)
        txt = "(%s)e^x" % poly([(1, 2), (a, 1), (b, 0)])
        dq = poly([(1, 2), (a + 2, 1), (a + b, 0)])
        assert sp.expand(sp.diff(f, X) / sp.exp(X) - (X ** 2 + (a + 2) * X + a + b)) == 0
        x0 = r.choice([0, 1, -1])
        m = sp.simplify(sp.diff(f, X).subs(X, x0))
        chk_d(f, x0, m)
        d1 = "(%s)e^x + (%s)e^x" % (poly([(2, 1), (a, 0)]), poly([(1, 2), (a, 1), (b, 0)]))
        dtxt = "(%s)e^x" % dq
    else:
        n, a = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4])
        f = a * X ** n * sp.log(X)
        txt = "%s ln x" % poly([(a, n)])
        x0 = r.choice([1, E])
        m = sp.simplify(sp.diff(f, X).subs(X, x0))
        chk_d(f, x0, m)
        d1 = "%s × ln x + %s × [[1/x]]" % (poly([(a * n, n - 1)]), poly([(a, n)]))
        dtxt = ("%s ln x + %s" % (poly([(a * n, n - 1)]), poly([(a, n - 1)]))) if n > 1 else ("%s + %d" % (lnc(a), a))
        assert sp.simplify(sp.diff(f, X) - (a * n * X ** (n - 1) * sp.log(X) + a * X ** (n - 1))) == 0
    return dict(prompt="함수 f(x) = %s을 곱의 미분법으로 미분하여 f'(x)를 구하고, f'(%s)의 값을 구하시오." % (txt, show(x0)) if txt.endswith("ln x") is False else
                "함수 f(x) = %s를 곱의 미분법으로 미분하여 f'(x)를 구하고, f'(%s)의 값을 구하시오." % (txt, show(x0)),
                model="곱의 미분법 {u(x)v(x)}' = u'(x)v(x) + u(x)v'(x)에서 f'(x) = %s = %s. 따라서 f'(%s) = %s." % (d1, dtxt, show(x0), show(m)),
                keyPoints=["곱의 미분법", "f'(x) = %s" % dtxt, "f'(%s) = %s" % (show(x0), show(m))],
                rubric=[{"text": "곱의 미분법을 바르게 적용하여 %s%s 씀" % (d1, "을" if d1.endswith("]]") else "를"), "points": 2}, {"text": "f'(x) = %s (정리한 꼴이 달라도 같은 식이면 인정)" % dtxt, "points": 1}, {"text": "f'(%s) = %s" % (show(x0), show(m)), "points": 2}], h=55)


def e3(r):
    d = piece(r, quad_left=False)
    c = d["c"]
    prompt = "함수 f(x)가 x ≥ %s일 때 f(x) = %s이고, x < %s일 때 f(x) = ax + b이다. f(x)가 x = %s에서 미분가능하도록 하는 상수 a, b의 값을 구하시오." % (N(c), d["gt"], N(c), N(c))
    cont = "%s = %s" % ("b" if c == 0 else "a + b", show(d["gc"]))
    model = "x = %s에서 연속이어야 하므로 %s. 또 x = %s의 왼쪽에서의 기울기 a와 오른쪽에서의 미분계수 %s의 값이 같아야 하므로 a = %s. 따라서 a = %s, b = %s." % (N(c), cont, N(c), show(d["gd"]), show(d["a"]), show(d["a"]), show(d["b"]))
    return dict(prompt=prompt, model=model, keyPoints=["연속: %s" % cont, "미분계수: a = %s" % show(d["a"]), "a = %s, b = %s" % (show(d["a"]), show(d["b"]))],
                rubric=[{"text": "x = %s에서 연속인 조건 %s" % (N(c), cont), "points": 2}, {"text": "x = %s의 좌우에서 미분계수가 같은 조건으로 a = %s" % (N(c), show(d["a"])), "points": 2}, {"text": "b = %s" % show(d["b"]), "points": 1}])


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
