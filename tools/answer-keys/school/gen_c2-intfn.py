#!/usr/bin/env python3
"""미적2-07 「여러 가지 함수의 적분」(c2-intfn) ③ 응용·심화 학교 시험형 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
학교 내신·전국연합 모의고사 빈출 유형: x^n(실수 지수)·1/x·e^x·a^x·sin x·cos x·sec^2 x 의 부정적분과 정적분, 식을 변형하여 적분하기(나눗셈·인수분해·삼각함수 사이의 관계),
f'(x)에서 f(x) 구하기, 정적분으로 정의된 함수, 절댓값이 있는 정적분, 정적분을 포함한 등식. 치환적분법·부분적분법·넓이(다음 단원)는 넣지 않는다.
정답은 sympy 로 계산하고 mpmath 수치 적분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from common import run
from c2intfn_lib import *

META = dict(unit="c2-intfn", tag="미적2-07", title="여러 가지 함수의 적분", grade="기하·미적분2")
K = sp.Symbol("k")


def Imc(fn, topic, level, why=None):
    def g(r):
        for _ in range(60):      # 보기가 지나치게 길어지는 값은 피한다
            d = fn(r)
            if len(show(d["v"])) <= 22:
                break
        v = d["v"]
        ch, an = mcq(r, v, [-v] if v != 0 else [])
        w = why or ("각 항을 적분한 뒤 위끝·아래끝을 대입하면 %s." % show(v))
        if d.get("simp"):
            w = "피적분함수를 %s%s 고쳐서 적분하면 %s." % (d["simp"], jo(d["simp"], "으로", "로"), show(v))
        return dict(type="mc", prompt="%s의 값은?" % itxt(d), choices=ch, answer=an, why=w, topic=topic, level=level)
    return g


def q1(r):
    a, b = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, -1, -2])
    c = r.choice([0, 1, 2, 3, -1])
    g = a / X + b
    c1 = r.choice([E, E ** 2])
    ans = clean(c + sp.integrate(g, (X, 1, c1)))
    chk_int(g, 1, c1, ans - c)
    ch, an = mcq(r, ans, [clean(c + a + b * c1), clean(ans - c), clean(ans + 1)])
    return dict(type="mc", prompt="함수 f(x) = ∫ (%s) dx에 대하여 f(1) = %s일 때, f(%s)의 값은? (단, x > 0)" % (join([cfrac(a, "x"), N(b)]), N(c), show(c1)), choices=ch, answer=an,
                why="f(x) = %s + C. f(1) = %s에서 C = %s. f(%s) = %s." % (join([("%d ln x" % a) if a > 1 else "ln x", co(b)]), N(c), N(c - b), show(c1), show(ans)), topic="1/x의 부정적분", level="하")


def q8(r):
    d = antider(r)
    ch, an = mcq(r, d["ans"], [clean(d["ans"] - d["C"]), clean(d["ans"] + 1), clean(d["ans"] - 1)])
    return dict(type="mc", prompt="함수 f(x)가 f'(x) = %s%s, f(%s) = %s%s 만족시킬 때, f(%s)의 값은?" % (d["txt"], d["dom"], show(d["c0"]), N(d["v0"]), jo(str(abs(d["v0"])), "을", "를"), show(d["c1"])),
                choices=ch, answer=an, why="f(x) = %s + C, 조건에서 C = %s. f(%s) = %s." % (d["Ft"], show(d["C"]), show(d["c1"]), show(d["ans"])), topic="도함수가 주어진 함수", level="중")


def q10(r):
    """정적분으로 정의된 함수: ∫_{c}^{x} f(t) dt = G(x) 에서 상수와 f 구하기"""
    k = r.randrange(4)
    a_ = sp.Symbol("a")
    if k == 0:
        c = r.choice([1, 2, 3, 4, 5])
        G = X * sp.log(X) + a_ * X - c
        gt = "x ln x + ax − %d" % c
        lo, x1, cond = 1, E, " (x > 0)"
        how = "x = 1을 대입하면 0 = a − %d에서 a = %d. 양변을 미분하면 f(x) = ln x + 1 + a." % (c, c)
    elif k == 1:
        c = r.choice([1, 2, 3, -1, -2, 4])
        G = sp.sin(X) + a_ * sp.cos(X) + c
        gt = "sin x + a cos x %s %d" % (sgn_txt(c), abs(c))
        lo, x1, cond = 0, r.choice([PI / 2, PI]), ""
        how = "x = 0을 대입하면 0 = a %s %d에서 a = %s. 양변을 미분하면 f(x) = cos x − a sin x." % (sgn_txt(c), abs(c), N(-c))
    elif k == 2:
        c = r.choice([1, 2, 3, 4, 5])
        G = a_ * sp.exp(X) + X ** 2 - c
        gt = "ae^x + x^2 − %d" % c
        lo, x1, cond = 0, r.choice([1, sp.log(2)]), ""
        how = "x = 0을 대입하면 0 = a − %d에서 a = %d. 양변을 미분하면 f(x) = ae^x + 2x." % (c, c)
    else:
        c = r.choice([1, 2, 3, 4])
        G = a_ * sp.log(X) + X ** 2 - c * X
        gt = "a ln x + x^2 − %s" % co(c)
        # x = 1: 0 = 1 − c 가 되려면 c = 1 이어야 하므로 아래끝을 따로 맞춘다 → 상수항을 a 로
        G = sp.log(X) * c + X ** 2 + a_
        gt = "%s + x^2 + a" % ("ln x" if c == 1 else "%d ln x" % c)
        lo, x1, cond = 1, r.choice([1, 2]), " (x > 0)"
        how = "x = 1을 대입하면 0 = 1 + a에서 a = −1. 양변을 미분하면 f(x) = [[%d/x]] + 2x." % c
    sol = sp.solve(G.subs(X, lo), a_)
    assert len(sol) == 1
    av = sol[0]
    f = sp.diff(G.subs(a_, av), X)
    fv = clean(f.subs(X, x1))
    # 검산: ∫_{lo}^{x} f = G(x)
    for xv in (R(3, 2), 2):
        chk_int(f, lo, xv, G.subs(a_, av).subs(X, xv))
    ans = clean(av + fv)
    ch, an = mcq(r, ans, [fv, clean(fv - av), sp.sympify(av), clean(ans + 1), clean(ans - 1)])
    return dict(type="mc", prompt="연속함수 f(x)가 %s에 대하여 ∫_{%s}^{x} f(t) dt = %s%s 만족시킬 때, a + f(%s)의 값은? (단, a는 상수이다.)" % ("모든 양수 x" if cond else "모든 실수 x", N(lo), gt, jo(gt, "을", "를"), show(x1)),
                choices=ch, answer=an, why="%s 따라서 a = %s, f(%s) = %s이고 합은 %s." % (how, show(av), show(x1), show(fv), show(ans)), topic="정적분으로 정의된 함수", level="중상")


def q11(r):
    d = I_abs(r)
    v = d["v"]
    ch, an = mcq(r, v, [clean(d["p1"] - d["p2"]), clean(d["p2"] - d["p1"]), d["p1"], d["p2"], clean(2 * v)], lo=0)
    return dict(type="mc", prompt="%s의 값은?" % itxt(d), choices=ch, answer=an,
                why="x = %s에서 %s의 부호가 바뀌므로 구간을 나누어 적분한다: %s + (%s) = %s." % (d["cut_t"], d["inner"], show(d["p1"]), show(d["p2"]), show(v)) if len(show(d["p2"])) > 6 else
                "x = %s에서 %s의 부호가 바뀌므로 구간을 나누어 적분한다: %s + %s = %s." % (d["cut_t"], d["inner"], show(d["p1"]), show(d["p2"]), show(v)), topic="절댓값이 있는 정적분", level="상")


def q12(r):
    """f(x) = g(x) + (상수) × ∫ f(t) dt 꼴"""
    for _ in range(200):
        a = r.choice([1, 2, 3, 4, 6])
        kind = r.randrange(4)
        if kind == 0:
            g, gt, lo, hi = a * sp.exp(X), co(a, "e^x"), 0, 1
        elif kind == 1:
            g, gt, lo, hi = a / X ** 2, cfrac(a, "x^2"), 1, 2
        elif kind == 2:
            g, gt, lo, hi = 3 * a * SQ, co(3 * a, "√{x}"), 0, 1
        else:
            g, gt, lo, hi = a * sp.cos(X), ct(a, "cos x"), 0, PI / 2
        tail_k = r.randrange(3)
        if tail_k == 0:
            c = r.choice([2, 3, -1, R(1, 2)])
            if kind == 3:
                continue
            tail, tt = c * K, "%s∫_{%s}^{%s} f(t) dt" % ({-1: M + " ", 2: "+ 2", 3: "+ 3", R(1, 2): "+ [[1/2]]"}[c], N(lo), show(sp.sympify(hi)))
        elif tail_k == 1:
            if kind == 3:
                continue
            tail, tt = K * X, "+ x∫_{%s}^{%s} f(t) dt" % (N(lo), show(sp.sympify(hi)))
        else:
            if kind != 3:
                continue
            tail, tt = K * sp.sin(X), "+ sin x ∫_{0}^{[[π/2]]} f(t) dt"
        eq = sp.integrate(g + tail, (X, lo, hi)) - K
        sol = sp.solve(eq, K)
        if len(sol) != 1:
            continue
        kv = clean(sol[0])
        f = g + tail.subs(K, kv)
        try:
            show(kv)
        except Exception:
            continue
        if sp.denom(sp.together(kv)).free_symbols or not sp.denom(sp.together(kv)).is_Integer:
            continue
        chk_int(f, lo, hi, kv)
        x1 = {0: r.choice([0, 1]), 1: r.choice([1, 2]), 2: r.choice([1, 4]), 3: r.choice([0, PI / 2])}[kind]
        ans = clean(f.subs(X, x1))
        try:
            show(ans)
        except Exception:
            continue
        ch, an = mcq(r, ans, [clean(g.subs(X, x1)), kv, clean(ans + 1), clean(ans - 1), clean(-ans)])
        return dict(type="mc", prompt="연속함수 f(x)가 f(x) = %s %s를 만족시킬 때, f(%s)의 값은?" % (gt, tt, show(sp.sympify(x1))), choices=ch, answer=an,
                    why="∫_{%s}^{%s} f(t) dt = k (상수)로 놓고 f(x)를 %s부터 %s까지 적분하면 k에 대한 일차방정식이 되어 k = %s. 따라서 f(%s) = %s." % (
                        N(lo), show(sp.sympify(hi)), N(lo), show(sp.sympify(hi)), show(kv), show(sp.sympify(x1)), show(ans)), topic="정적분을 포함한 등식", level="상")
    raise AssertionError


def s13(r):
    if r.random() < 0.5:
        a, b, c = r.choice([2, 3, 4, 5, 6]), r.choice([1, 2, 3]), r.choice([1, 2, 3, 4])
        ans = a - 1 + b * c
        g1, g2 = sp.exp(X), c / X
        chk_int(g1, 0, sp.log(a), a - 1); chk_int(g2, 1, E ** b, b * c)
        txt = "∫_{0}^{ln %d} e^x dx + ∫_{1}^{%s} %s dx" % (a, show(E ** b), cfrac(c, "x"))
        why = "[e^x]에서 %d − 1, [%s ln x]에서 %d × %d. 합은 %d." % (a, c if c > 1 else "", c, b, ans)
    else:
        a, b = r.choice([3, 6, 9]), r.choice([1, 2, 3, 4, -1])
        f, t = comb([(a, "sqrt"), (b, "isqrt")])
        d = mk(f, t, 1, 4)
        assert d["v"].is_Integer
        ans = int(d["v"])
        txt = itxt(d)
        why = "∫ √{x} dx = [[2/3]]x√{x}, ∫ [[1/√{x}]] dx = 2√{x}이므로 %d × [[14/3]] %s %d × 2 = %d." % (a, sgn_txt(b), abs(b), ans)
    return dict(type="short", prompt="%s의 값을 구하시오." % txt, answer=str(ans), accept=[N(ans)], why=why, topic="여러 가지 함수의 정적분", level="중")


def s14(r):
    a, b, c = r.choice([2, 4, 6, -2]), r.choice([1, 2, 3, -1, -2]), r.choice([0, 1, 2, 3, -1])
    g = (a * X ** 2 + b) / X
    half = a // 2
    Ft = join([co(half, "x^2"), ("%s ln x" % N(b)) if abs(b) != 1 else ((M if b < 0 else "") + "ln x")])
    Cc = c - half
    ans = clean(half * E ** 2 + b + Cc)
    chk_int(g, 1, E, ans - c)
    assert sp.simplify(sp.diff(half * X ** 2 + b * sp.log(X), X) - g) == 0
    split = join([co(a), cfrac(b, "x")])
    return dict(type="essay", prompt="x > 0에서 정의된 함수 f(x)가 f'(x) = [[%s/x]], f(1) = %s%s 만족시킬 때, f(e)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (poly([(a, 2), (b, 0)]), N(c), jo(str(abs(c)), "을", "를")),
                answer=pl(ans), h=52,
                model="f'(x) = %s이므로 f(x) = %s + C. f(1) = %s에서 %s + C = %s, C = %s. 따라서 f(e) = %s." % (split, Ft, N(c), N(half), N(c), N(Cc), show(ans)),
                keyPoints=["f'(x) = %s" % split, "f(x) = %s + C" % Ft, "C = %s" % N(Cc), "f(e) = %s" % show(ans)],
                rubric=[{"text": "f'(x)를 %s로 나누어 부정적분 %s + C를 구함" % (split, Ft), "points": 4}, {"text": "f(1) = %s에서 적분상수 C = %s" % (N(c), N(Cc)), "points": 2}, {"text": "f(e) = %s" % show(ans), "points": 2}],
                topic="도함수가 주어진 함수", level="중")


def s15(r):
    d = (I_fac if r.random() < 0.5 else I_ident)(r)
    while d["txt"].find("tan^2") >= 0:
        d = I_ident(r)
    prompt = "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 식 %s의 분자를 인수분해하여 이 식을 간단히 하시오.\n(2) 정적분 %s의 값을 구하시오." % (d["txt"], itxt(d))
    how = "분자를 인수분해하여 약분하면" if "e^" in d["txt"] or "^x" in d["txt"] else "sin^2 x + cos^2 x = 1로 분자를 고친 뒤 인수분해하여 약분하면"
    model = "(1) %s %s = %s. (2) ∫_{%s}^{%s} (%s) dx를 계산하면 %s." % (how, d["txt"], d["simp"], show(d["lo"]), show(d["hi"]), d["simp"], show(d["v"]))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (d["simp"], pl(d["v"])), h=62, model=model,
                keyPoints=[how, "%s" % d["simp"], "답 %s" % show(d["v"])],
                rubric=[{"text": "(1) 분자를 인수분해함(삼각함수는 sin^2 x + cos^2 x = 1 이용)", "points": 2}, {"text": "(1) 간단히 한 식 %s" % d["simp"], "points": 3},
                        {"text": "(2) 간단히 한 식의 부정적분을 바르게 구함", "points": 2}, {"text": "(2) 정적분의 값 %s" % show(d["v"]), "points": 3}],
                topic="식을 변형하여 적분하기", level="중상")


def s16(r):
    d = I_abs(r, r.choice([2, 3, 3, 6, 5]))
    inner = d["inner"]
    left_sign = "≥ 0" if d["s1"] > 0 else "≤ 0"
    right_sign = "≤ 0" if d["s1"] > 0 else "≥ 0"
    lo, hi = show(d["lo"]), show(d["hi"])
    prompt = ("정적분 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 구간 [%s, %s]에서 %s = 0을 만족시키는 x의 값을 구하고, 그 값을 경계로 %s의 부호를 조사하시오.\n(2) 정적분의 값을 구하시오.") % (itxt(d), lo, hi, inner, inner)
    model = ("(1) %s = 0에서 x = %s. %s ≤ x ≤ %s에서 %s %s, %s ≤ x ≤ %s에서 %s %s. "
             "(2) 구간을 x = %s에서 나누어 절댓값을 풀면 앞 구간의 적분은 %s, 뒤 구간의 적분은 %s이므로 구하는 값은 %s.") % (
        inner, d["cut_t"], lo, d["cut_t"], inner, left_sign, d["cut_t"], hi, inner, right_sign, d["cut_t"], show(d["p1"]), show(d["p2"]), show(d["v"]))
    return dict(type="essay", prompt=prompt, answer="(1) x = %s (2) %s" % (d["cut_t"].replace("[[", "").replace("]]", ""), pl(d["v"])), h=72, model=model,
                keyPoints=["경계 x = %s" % d["cut_t"], "앞 구간 %s" % show(d["p1"]), "뒤 구간 %s" % show(d["p2"]), "답 %s" % show(d["v"])],
                rubric=[{"text": "(1) 경계 x = %s" % d["cut_t"], "points": 2}, {"text": "(1) 경계의 앞에서 %s %s, 뒤에서 %s %s (등호는 없어도 인정)" % (inner, left_sign, inner, right_sign), "points": 3},
                        {"text": "(2) 구간을 나누어 절댓값을 풀어 쓴 식을 세움", "points": 3}, {"text": "(2) 두 구간의 적분값 %s, %s" % (show(d["p1"]), show(d["p2"])), "points": 3},
                        {"text": "(2) 정적분의 값 %s" % show(d["v"]), "points": 3}],
                topic="절댓값이 있는 정적분", level="상")


if __name__ == "__main__":
    run(META, [q1, Imc(I_exp, "e^x의 정적분", "하"), Imc(I_trig, "sin x, cos x의 정적분", "하"), Imc(I_pow, "x^n의 정적분(유리수·음수 지수)", "중"), Imc(I_ax, "a^x의 정적분", "중"),
               Imc(I_div, "나누어 적분하기", "중"), Imc(I_fac, "인수분해하여 적분하기", "중"), q8, Imc(I_ident, "삼각함수 사이의 관계와 적분", "중상"), q10, q11, q12, s13, s14, s15, s16])
