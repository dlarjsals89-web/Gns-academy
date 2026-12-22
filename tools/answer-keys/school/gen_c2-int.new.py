#!/usr/bin/env python3
"""미적2-08 「치환적분과 부분적분」(c2-int) ③ 응용·심화 학교 시험형 20회 — 새 범위(2022 개정 미적분Ⅱ): 치환적분법, 부분적분법.
(2층 문제 검수팀 미적2-2팀, 2026-12-22) 여러 가지 함수의 기본 부정적분만 묻는 문항(c2-intfn), 넓이·부피·속도와 정적분과 급수(c2-intapp)는 넣지 않는다.
모든 정답은 sympy 적분으로 계산하고 mpmath 수치적분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import random
import sympy as sp
from common import run
from c2int_lib import *        # noqa: F401,F403
from c2int_lib import X, T, E, PI, R, show, pl, acc, val, near, M, NF, F, mcX, quad, pick_int, itxt, okv, V, poly, lin, co, par, josa, jo, frac, cf, \
    s_linpow, s_linfn, s_poly, s_exp, s_trig, s_ln, s_fof, s_root, p_exp, p_ln, p_trig, p_twice, PI2

META = dict(unit="c2-int", tag="미적2-08", title="치환적분과 부분적분", grade="기하·미적분2")


def mcq(r, fam, topic, level, why, extra=()):
    f, txt, lo, hi, v = pick_int(r, fam)
    wrong = list(extra) + [-v, 2 * v, v / 2]
    ch, an = mcX(r, v, [w for w in wrong if okv(w) is not None])
    return dict(type="mc", prompt="%s의 값은?" % itxt(txt, lo, hi), choices=ch, answer=an, why=why + " 값은 %s." % show(v), topic=topic, level=level)


def q1(r):
    fam = r.choice([s_linpow, s_linfn])
    return mcq(r, fam, "치환적분법(일차식 치환)", "하", "ax + b = t로 놓으면 dx = [[1/a]]dt. ∫f(ax + b)dx = [[1/a]]F(ax + b) + C를 써서 계산한다.")


def q2(r):
    return mcq(r, s_poly, "치환적분법(다항식)", "하", "괄호 안의 식을 t로 놓으면 그 도함수가 앞에 곱해져 있으므로 ∫kt^n dt 꼴이 된다. 적분 구간도 t의 값으로 바꾼다.")


def q3(r):
    return mcq(r, s_fof, "치환적분법(f'(x)/f(x) 꼴)", "하", "분자가 분모의 도함수의 상수배이므로 ∫[[f'(x)/f(x)]]dx = ln|f(x)| + C를 쓴다.")


def q4(r):
    return mcq(r, s_trig, "치환적분법(삼각함수)", "중", "sin x(또는 cos x)를 t로 놓으면 cos x dx = dt(또는 −sin x dx = dt)이다. 구간을 t의 값으로 바꾸어 계산한다.")


def q5(r):
    fam = r.choice([s_ln, s_exp])
    return mcq(r, fam, "치환적분법(지수·로그)", "중", "ln x = t(dx/x = dt) 또는 지수의 식을 t로 놓는다. 구간을 t의 값으로 바꾸어 계산한다.")


def q6(r):
    return mcq(r, p_exp, "부분적분법(다항식 × 지수함수)", "중", "다항식을 f(x), 지수함수를 g'(x)로 놓고 ∫f(x)g'(x)dx = f(x)g(x) − ∫f'(x)g(x)dx를 쓴다.")


def q7(r):
    return mcq(r, p_ln, "부분적분법(로그함수)", "중", "ln x를 f(x), 나머지를 g'(x)로 놓고 부분적분한다.")


def q8(r):
    return mcq(r, p_trig, "부분적분법(다항식 × 삼각함수)", "중", "다항식을 f(x), 삼각함수를 g'(x)로 놓고 부분적분한다.")


def q9(r):
    return mcq(r, s_root, "치환적분법(무리함수)", "중상", "근호 안의 식을 t로 놓고 구간을 t의 값으로 바꾸어 ∫t^([[1/2]]) dt 꼴로 계산한다.".replace("^([[1/2]])", "^(1/2)"))


def q10(r):
    """∫f(t)dt, ∫tf(t)dt 가 주어질 때 ∫(px+q)f(kx)dx — 치환 t = kx"""
    while True:
        k, A, B = r.choice([2, 3, 4]), r.choice([2, 3, 4, 6, 8, 9, 12, -4, -6]), r.choice([4, 6, 8, 9, 12, 16, 18, -8, -9])
        p, q = r.choice([1, 2, 3, 4, 6]), r.choice([0, 1, 2, 3, -1, -2])
        ans = F(p * B, k * k) + F(q * A, k)
        if ans.denominator <= 4 and ans != 0:
            break
    # 독립 검산: 조건을 만족시키는 일차함수 f(t) = at + b 를 실제로 만들어 sympy 로 적분
    a_, b_ = sp.symbols("a_ b_")
    sol = sp.solve([sp.integrate(a_ * X + b_, (X, 0, k)) - A, sp.integrate(X * (a_ * X + b_), (X, 0, k)) - B], [a_, b_])
    fx = sol[a_] * X + sol[b_]
    chk = sp.integrate((p * X + q) * fx.subs(X, k * X), (X, 0, 1))
    assert chk == sp.Rational(ans.numerator, ans.denominator)
    wrong = [F(p * B, k) + F(q * A, k), F(p * B) + F(q * A), F(p * B, k * k) + F(q * A), F(p * B + q * A, k), F(p * B, k * k) + F(q * A, k * k)]
    ch, an = mcX(r, sp.Rational(ans.numerator, ans.denominator), [sp.Rational(w.numerator, w.denominator) for w in wrong])
    body = "(%s)" % lin(p, q) if q else co(p)
    return dict(type="mc", prompt="연속함수 f(x)가 ∫_{0}^{%d} f(x) dx = %s, ∫_{0}^{%d} xf(x) dx = %s%s 만족시킬 때, ∫_{0}^{1} %sf(%dx) dx의 값은?" % (k, NF(A), k, NF(B), josa(B), body, k),
                choices=ch, answer=an,
                why="%dx = t로 놓으면 dx = [[1/%d]]dt이고 구간은 0에서 %d까지. ∫_{0}^{1} %sf(%dx) dx = [[1/%d]]∫_{0}^{%d} (%s)f(t) dt = [[1/%d]] × {%s × %s%s} = %s."
                % (k, k, k, body, k, k, k, poly([(F(p, k), 1), (q, 0)], "t"), k, NF(F(p, k)), par(NF(B)),
                   (" + %d × %s" % (q, par(NF(A))) if q > 0 else " %s %d × %s" % (M, -q, par(NF(A)))) if q else "", NF(ans)),
                topic="치환적분법(f(kx) 꼴)", level="중상")


def q11(r):
    """f(0), f(1), ∫f 가 주어질 때 ∫(ax+b)f'(x)dx — 부분적분"""
    while True:
        f0, f1, C = r.choice([0, 1, 2, -1, 3]), r.choice([2, 3, 4, 5, -2, 6]), r.choice([1, 2, 3, 4, -1, 5])
        a, b = r.choice([1, 2, 3, 4]), r.choice([0, 0, 1, -1, 2])
        ans = (a + b) * f1 - b * f0 - a * C
        if ans != 0 and f0 != f1:
            break
    # 독립 검산: 조건을 만족시키는 이차함수를 만들어 sympy 로 적분
    c2 = sp.Symbol("c2")
    g = f0 + (f1 - f0 - c2) * X + c2 * X ** 2
    cc = sp.solve(sp.integrate(g, (X, 0, 1)) - C, c2)[0]
    g = g.subs(c2, cc)
    assert g.subs(X, 0) == f0 and g.subs(X, 1) == f1 and sp.integrate(g, (X, 0, 1)) == C
    assert sp.integrate((a * X + b) * sp.diff(g, X), (X, 0, 1)) == ans
    wrong = [(a + b) * f1 - b * f0 + a * C, (a + b) * f1 - a * C, (a + b) * f1 - b * f0 - C, a * (f1 - f0) - a * C, (a + b) * f1 + b * f0 - a * C, -ans]
    ch, an = mcX(r, sp.Integer(ans), [sp.Integer(w) for w in wrong])
    body = "(%s)" % lin(a, b) if b else co(a)
    return dict(type="mc", prompt="실수 전체의 집합에서 미분가능하고 도함수가 연속인 함수 f(x)가 f(0) = %s, f(1) = %s, ∫_{0}^{1} f(x) dx = %s%s 만족시킬 때, ∫_{0}^{1} %sf'(x) dx의 값은?"
                % (NF(f0), NF(f1), NF(C), josa(C), body), choices=ch, answer=an,
                why="부분적분법에서 ∫_{0}^{1} %sf'(x) dx = [%sf(x)]_{0}^{1} − %s∫_{0}^{1} f(x) dx = %s × %s − %s × %s − %s × %s = %s."
                % (body, body, "" if a == 1 else a, NF(a + b), par(NF(f1)), par(NF(b)), par(NF(f0)), NF(a), par(NF(C)), NF(ans)),
                topic="부분적분법(f'(x)가 들어간 정적분)", level="상")


def q12(r):
    return mcq(r, p_twice, "부분적분법(두 번 적용)", "상", "이차식(또는 (ln x)^2)을 f(x)로 놓고 부분적분법을 두 번 쓴다.")


# ------------------------------------------------------------------ 서답·서술
_DECK13 = [(c, n, k) for c in (1, 2, 3, 4, 6) for n in (1, 2, 3) for k in (1, 2, 3) if (c * k ** (n + 1)) % (n + 1) == 0 and c * k ** (n + 1) // (n + 1) <= 60]
random.Random("c2-int-new-deck13").shuffle(_DECK13)


def s13(r):
    c, n, k = _DECK13.pop()
    f = c * sp.log(X) ** n / X
    hi = E ** k
    v = sp.integrate(f, (X, 1, hi))
    assert v == sp.Rational(c * k ** (n + 1), n + 1) and v.is_Integer
    assert near(quad(f, 1, val(hi)), val(v), 1e-9)
    top = "%sln x" % ("" if c == 1 else "%d " % c) if n == 1 else "%s(ln x)^%d" % ("" if c == 1 else c, n)
    return dict(type="short", prompt="∫_{1}^{%s} [[%s/x]] dx의 값을 구하시오." % (show(hi), top), answer=str(v), accept=[],
                why="ln x = t로 놓으면 [[1/x]]dx = dt이고 구간은 0에서 %d까지. ∫_{0}^{%d} %st^%d dt = %s." % (k, k, "" if c == 1 else c, n, str(v)) if n > 1 else
                "ln x = t로 놓으면 [[1/x]]dx = dt이고 구간은 0에서 %d까지. ∫_{0}^{%d} %st dt = %s." % (k, k, "" if c == 1 else c, str(v)),
                topic="치환적분법(로그)", level="중")


_DECK14 = [(a, b) for a in (2, 4, 6, 8) for b in (1, 2, 3, -1, -2, 4)]
random.Random("c2-int-new-deck14").shuffle(_DECK14)


def s14(r):
    a, b = _DECK14.pop()
    f = (a * X + b) * sp.log(X)
    v = V(sp.integrate(f, (X, 1, E)))
    assert near(quad(f, 1, val(E)), val(v), 1e-9)
    A = sp.Rational(a, 2)
    # 부분적분 단계: [(A x^2 + b x) ln x]_1^e − ∫ (A x + b) dx
    first = A * E ** 2 + b * E
    second = sp.integrate(A * X + b, (X, 1, E))
    assert sp.simplify(first - second - v) == 0
    G = poly([(A, 2), (b, 1)])
    model = ("f(x) = ln x, g'(x) = %s%s 놓으면 f'(x) = [[1/x]], g(x) = %s. ∫_{1}^{e} (%s)ln x dx = [(%s)ln x]_{1}^{e} − ∫_{1}^{e} (%s) dx = (%s) − (%s) = %s."
             % (lin(a, b), jo(lin(a, b), "으로", "로"), G, lin(a, b), G, poly([(A, 1), (b, 0)]), show(first), show(second), show(v)))
    return dict(type="essay", prompt="∫_{1}^{e} (%s)ln x dx의 값을 구하시오. (풀이 과정을 쓰시오.)" % lin(a, b), answer=pl(v), h=48, model=model,
                keyPoints=["f = ln x, g' = %s" % lin(a, b), "부분적분법", "답 %s" % pl(v)],
                rubric=[{"text": "f(x) = ln x, g'(x) = %s%s 놓고 부분적분법의 식을 세움" % (lin(a, b), jo(lin(a, b), "으로", "로")), "points": 3},
                        {"text": "[(%s)ln x]_{1}^{e} = %s, ∫_{1}^{e} (%s) dx = %s%s 각각 계산함" % (G, show(first), poly([(A, 1), (b, 0)]), show(second), jo(show(second), "을", "를")), "points": 3},
                        {"text": "답 %s" % pl(v), "points": 2}],
                topic="부분적분법(로그함수)", level="중상")


def _fam15():
    out = []
    for c in (1, 2, 3, 4, 5, 6, 8):
        out.append(("A", c))
    for c in (1, 2, 3, 4, 5, 6):
        out.append(("B", c))
    for c in (1, 2, 3, 4, 5):
        out.append(("C", c))
    for c in (1, 2, 3, 4):
        out.append(("D", c))
    return out


_DECK15 = _fam15()
random.Random("c2-int-new-deck15").shuffle(_DECK15)


def s15(r):
    """치환적분 뒤 부분적분"""
    kind, c = _DECK15.pop()
    cs = "" if c == 1 else str(c)
    if kind == "A":
        f, lo, hi = c * X ** 3 * sp.exp(X ** 2), 0, 1
        txt, sub = "%sx^3e^(x^2)" % cs, "x^2 = t"
        tint, tf, tlo, thi = "%s∫_{0}^{1} te^t dt" % ("" if c == 2 else show(R(c, 2))), R(c, 2) * T * sp.exp(T), 0, 1
    elif kind == "B":
        f, lo, hi = c * sp.sin(X) * sp.cos(X) * sp.exp(sp.sin(X)), 0, PI2
        txt, sub = "%ssin x cos x e^(sin x)" % (cs + " " if cs else ""), "sin x = t"
        tint, tf, tlo, thi = "%s∫_{0}^{1} te^t dt" % cs, c * T * sp.exp(T), 0, 1
    elif kind == "C":
        f, lo, hi = c * sp.exp(sp.sqrt(X)), 0, 1
        txt, sub = "%se^(√x)" % cs, "√{x} = t"
        tint, tf, tlo, thi = "%s∫_{0}^{1} te^t dt" % (2 * c), 2 * c * T * sp.exp(T), 0, 1
    else:
        f, lo, hi = c * sp.cos(sp.sqrt(X)), 0, PI ** 2 / 4
        txt, sub = "%scos √{x}" % (cs + " " if cs else ""), "√{x} = t"
        tint, tf, tlo, thi = "%s∫_{0}^{[[π/2]]} t cos t dt" % (2 * c), 2 * c * T * sp.cos(T), 0, PI2
    v = V(sp.integrate(tf, (T, tlo, thi)))
    assert near(quad(f, val(lo), val(hi)), val(v), 1e-7), (kind, c, v)           # 원래 정적분을 수치로 직접 계산해 확인
    g = sp.lambdify(T, tf, "mpmath")
    import mpmath
    assert near(mpmath.quad(g, [val(tlo), val(thi)]), val(v), 1e-9)
    if kind == "C":
        txt = "%se^(√{x})" % cs          # 지수 자리의 근호
    his = show(hi)
    prompt = ("정적분 ∫_{0}^{%s} %s dx에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s로 놓고 이 정적분을 t에 대한 정적분으로 나타내시오.\n(2) (1)의 결과에 부분적분법을 써서 정적분의 값을 구하시오."
              % (his, txt, sub))
    inner = "te^t − e^t" if kind != "D" else "t sin t + cos t"
    model = ("(1) %s로 놓으면 %s이고, x = 0일 때 t = 0, x = %s일 때 t = %s이므로 주어진 정적분은 %s. "
             "(2) 부분적분법에서 ∫%s dt = %s + C이므로 값은 %s."
             % (sub, {"A": "2x dx = dt, x^3 dx = [[1/2]]t dt", "B": "cos x dx = dt", "C": "x = t^2, dx = 2t dt", "D": "x = t^2, dx = 2t dt"}[kind],
                his, show(thi), tint, "te^t" if kind != "D" else "t cos t", inner, show(v)))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (tint, pl(v)), h=60, model=model,
                keyPoints=[sub, tint, "부분적분", "답 %s" % pl(v)],
                rubric=[{"text": "(1) %s로 놓고 dx와 dt의 관계를 바르게 구함" % sub, "points": 2}, {"text": "(1) 적분 구간을 t = 0에서 t = %s까지로 바꿈" % pl(thi), "points": 2},
                        {"text": "(1) t에 대한 정적분 %s" % tint, "points": 2}, {"text": "(2) 부분적분법을 바르게 적용함", "points": 2}, {"text": "(2) 답 %s" % pl(v), "points": 2}],
                topic="치환적분법과 부분적분법", level="상")


_DECK16 = [(p, q) for p in (1, 2, 3, 4, 5, 6) for q in (1, 2, 3, 4, 5, -1, -2) if p != q and p + q != 0]
random.Random("c2-int-new-deck16").shuffle(_DECK16)


def s16(r):
    """x = π/2 − t 치환으로 I = J 를 보이는 문제"""
    p, q = _DECK16.pop()
    I = PI / 4
    ans = (p + q) * PI / 4
    num = quad(sp.sin(X) / (sp.sin(X) + sp.cos(X)), 0, val(PI2))
    num2 = quad(sp.cos(X) / (sp.sin(X) + sp.cos(X)), 0, val(PI2))
    assert near(num, val(I), 1e-10) and near(num2, val(I), 1e-10)
    assert near(quad((p * sp.sin(X) + q * sp.cos(X)) / (sp.sin(X) + sp.cos(X)), 0, val(PI2)), val(ans), 1e-10)
    top = "%s %s %s" % (cf(p, "sin x"), "+" if q > 0 else M, cf(abs(q), "cos x"))
    prompt = ("I = ∫_{0}^{[[π/2]]} [[sin x/sin x + cos x]] dx, J = ∫_{0}^{[[π/2]]} [[cos x/sin x + cos x]] dx에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) x = [[π/2]] − t로 놓고 I = J임을 보이시오.\n(2) I + J의 값을 이용하여 I의 값을 구하고, ∫_{0}^{[[π/2]]} [[%s/sin x + cos x]] dx의 값을 구하시오." % top)
    model = ("(1) x = [[π/2]] − t로 놓으면 dx = −dt, x = 0일 때 t = [[π/2]], x = [[π/2]]일 때 t = 0이고 sin x = cos t, cos x = sin t이므로 "
             "I = ∫_{[[π/2]]}^{0} [[cos t/cos t + sin t]] × (−1) dt = ∫_{0}^{[[π/2]]} [[cos t/sin t + cos t]] dt = J. "
             "(2) I + J = ∫_{0}^{[[π/2]]} 1 dx = [[π/2]]이고 I = J이므로 I = [[π/4]]. 구하는 값은 %sI %s %sJ = %s × [[π/4]] = %s."
             % ("" if p == 1 else p, "+" if q > 0 else M, "" if abs(q) == 1 else abs(q), par(NF(p + q)), show(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) 풀이 참조 (2) I = π/4, %s" % pl(ans), h=72, model=model,
                keyPoints=["dx = −dt, 구간 π/2 → 0", "sin x = cos t, cos x = sin t", "I + J = π/2", "I = π/4", pl(ans)],
                rubric=[{"text": "(1) x = π/2 − t에서 dx = −dt와 적분 구간(π/2에서 0까지)을 바르게 바꿈", "points": 3},
                        {"text": "(1) sin x = cos t, cos x = sin t를 써서 I = J임을 보임", "points": 3},
                        {"text": "(2) I + J = π/2", "points": 3}, {"text": "(2) I = π/4", "points": 2}, {"text": "(2) 답 %s" % pl(ans), "points": 3}],
                topic="치환적분법(x = π/2 − t)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
