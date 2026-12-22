#!/usr/bin/env python3
"""미적1-01 「함수의 극한」(c1-limit, 2차 — 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
범위: 극한의 뜻(수렴·극한값), 좌극한·우극한, 극한의 성질, 0/0 · ∞/∞ · ∞ − ∞ 꼴, 무리식, 미정계수, 극한의 대소 관계.
함수의 연속(c1-cont)은 넣지 않는다. 정답은 식으로 계산(Fraction)하고 sympy 의 limit 으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_concept
from c1n_lib import *

META = dict(unit="c1-limit", tag="미적1-01", title="함수의 극한", grade="미적분1")
X = sp.Symbol("x", real=True)


def sx(c):
    return sum(sp.Rational(F(k).numerator, F(k).denominator) * X ** i for i, k in enumerate(c))


def chk(expr, a, v, side="+-"):
    a_ = sp.oo if a == "∞" else -sp.oo if a == "−∞" else sp.Integer(a)
    v_ = sp.Rational(F(v).numerator, F(v).denominator)
    if a_ in (sp.oo, -sp.oo):
        assert sp.limit(expr, X, a_) == v_, (expr, a, v)
    else:
        for d in side:
            assert sp.limit(expr, X, a_, d) == v_, (expr, a, v, d)


def xm(a):
    return lin("x", a)


def num_blank(prompt, v, topic):
    return dict(prompt=prompt, answer=plain(v), accept=acc(v), topic=topic)


# ------------------------------------------------------------------ 빈칸
def f1(r):
    k = r.randrange(5)
    if k == 3:
        return dict(prompt="x → a일 때 f(x)의 값이 한없이 커지면, f(x)는 양의 무한대로 ( )한다고 한다.", answer="발산", accept=["발산"], topic="함수의 발산")
    if k == 4:
        return dict(prompt="x의 값이 한없이 커지는 것을 기호로 x → ( )와 같이 나타낸다.", answer="∞", accept=["∞", "+∞", "무한대"], topic="극한의 기호")
    if k == 0:
        return dict(prompt="x의 값이 a가 아니면서 a에 한없이 가까워질 때 f(x)의 값이 일정한 값 L에 한없이 가까워지면, f(x)는 L에 ( )한다고 한다.",
                    answer="수렴", accept=["수렴"], topic="함수의 수렴")
    if k == 1:
        return dict(prompt="x → a일 때 함수 f(x)가 L에 수렴하면, L을 x = a에서의 함수 f(x)의 ( )이라 한다.", answer="극한값", accept=["극한값", "극한"], topic="극한값")
    return dict(prompt="x → a일 때 함수 f(x)가 어떤 값에도 수렴하지 않으면, f(x)는 ( )한다고 한다.", answer="발산", accept=["발산"], topic="함수의 발산")


def f2(r):
    while True:
        c = P(r.randint(-6, 6), r.randint(-5, 5), r.choice([-2, -1, 1, 2, 3]))
        a = r.choice([-3, -2, -1, 1, 2, 3])
        if c[0] != 0 or c[1] != 0:
            break
    v = ev(c, a)
    chk(sx(c), a, v)
    return num_blank("%s (%s) = ( )" % (LX(a), pstr(c)), v, "다항함수의 극한")


def f3(r):
    k = r.randrange(4)
    left = r.random() < 0.5
    if k == 0:
        return dict(prompt="x = a에서 함수 f(x)의 좌극한과 우극한이 모두 존재하고 그 값이 L로 서로 같으면 %s f(x) = ( )이다." % LX("a"), answer="L", accept=["L"], topic="좌극한과 우극한")
    if k == 1:
        return dict(prompt="기호 x → a%s는 x의 값이 a보다 ( ) 값을 가지면서 a에 한없이 가까워짐을 뜻한다. (큰, 작은 중 하나)" % ("−" if left else "+"),
                    answer="작은" if left else "큰", accept=["작은" if left else "큰"], topic="좌극한과 우극한")
    return dict(prompt="x의 값이 a보다 %s 값을 가지면서 a에 한없이 가까워질 때 f(x)의 값이 L에 한없이 가까워지면, L을 x = a에서의 f(x)의 ( )이라 한다."
                % ("작은" if left else "큰"), answer="좌극한" if left else "우극한", accept=["좌극한" if left else "우극한", "좌극한값" if left else "우극한값"], topic="좌극한과 우극한")


def piece(r):
    """f(x) = x + p (x < t), −x + q (x ≥ t) 꼴 — (표기, 좌극한, 우극한, t)"""
    while True:
        t = r.choice([-2, -1, 0, 1, 2, 3])
        m1, m2 = r.choice([1, 2, -1]), r.choice([-1, -2, 1, 3])
        p, q = r.randint(-4, 5), r.randint(-4, 5)
        Lm, Rm = m1 * t + p, m2 * t + q
        if Lm != Rm and m1 != m2:
            break
    f1_, f2_ = P(p, m1), P(q, m2)
    fn = lambda x: ev(f1_, x) if x < t else ev(f2_, x)          # 검산: t 바로 왼쪽·오른쪽 값
    h = F(1, 10 ** 9)
    assert abs(fn(t - h) - Lm) < F(1, 10 ** 6) and abs(fn(t + h) - Rm) < F(1, 10 ** 6)
    txt = "f(x) = %s (x < %s), %s (x ≥ %s)" % (pstr(f1_), mnum(t), pstr(f2_), mnum(t))
    return txt, Lm, Rm, t, f1_, f2_


def f4(r):
    txt, Lm, Rm, t, _, _ = piece(r)
    left = r.random() < 0.5
    return num_blank("%s일 때, %s f(x) = ( )" % (txt, LX("%s%s" % (mnum(t), "−" if left else "+"))), Lm if left else Rm, "좌극한·우극한 구하기")


def f5(r):
    a = r.choice([-3, -2, -1, 1, 2, 3, 4])
    side = r.choice(["+", "−"])
    k = r.choice([1, 1, 2, 3])
    v = k if side == "+" else -k
    expr = k * sp.Abs(X - a) / (X - a)
    chk(expr, a, v, side="+" if side == "+" else "-")
    top = "|%s|" % xm(a) if k == 1 else "%d|%s|" % (k, xm(a))
    return num_blank("%s [[%s/%s]] = ( )" % (LX("%s%s" % (mnum(a), side)), top, xm(a)), v, "절댓값이 있는 함수의 한쪽 극한")


def f6(r):
    a = r.choice([-2, -1, 1, 2, 3])
    A = r.randint(-5, 7)
    c = r.choice([x for x in range(-5, 6) if x])
    k = A - c
    assert k + c == A
    return num_blank("%s f(x) = %s, %s f(x) = %s이다. %s f(x)의 값이 존재하면 k = ( )"
                     % (LX("%s−" % mnum(a)), mnum(A), LX("%s+" % mnum(a)), lc((1, "k"), (c, "")), LX(a)), k, "극한값이 존재할 조건")


def f7(r):
    while True:
        a = r.choice([-2, -1, 0, 1, 2, 3])
        A, B = r.choice([x for x in range(-6, 8) if x]), r.choice([x for x in range(-6, 8) if x])
        p, q = r.choice([2, 3, 4, 5]), r.choice([-3, -2, -1, 1, 2, 3])
        v = p * A + q * B
        if v != 0:
            break
    # 검산: f(x) = A + (x − a), g(x) = B − (x − a) 로 실제 계산
    chk(p * (A + (X - a)) + q * (B - (X - a)), a, v)
    return num_blank("%s f(x) = %s, %s g(x) = %s일 때, %s {%s} = ( )" % (LX(a), mnum(A), LX(a), mnum(B), LX(a), lc((p, "f(x)"), (q, "g(x)"))), v, "극한의 성질(실수배·합·차)")


def f8(r):
    a = r.choice([-2, -1, 0, 1, 2, 3])
    A = r.choice([x for x in range(-8, 10) if x])
    B = r.choice([x for x in range(-6, 7) if x and abs(x) != 1])
    if r.random() < 0.5:
        v = F(A * B)
        chk((A + (X - a)) * (B - (X - a)), a, v)
        return num_blank("%s f(x) = %s, %s g(x) = %s일 때, %s f(x)g(x) = ( )" % (LX(a), mnum(A), LX(a), mnum(B), LX(a)), v, "극한의 성질(곱)")
    v = F(A, B)
    chk((A + (X - a)) / (B - (X - a)), a, v)
    return num_blank("%s f(x) = %s, %s g(x) = %s일 때, %s [[f(x)/g(x)]] = ( )" % (LX(a), mnum(A), LX(a), mnum(B), LX(a)), v, "극한의 성질(몫)")


def f9(r):
    a, b = r.sample([x for x in range(-6, 7) if x], 2)
    top = mul(P(-a, 1), P(-b, 1))
    v = a - b
    chk(sx(top) / (X - a), a, v)
    return num_blank("%s [[%s/%s]] = ( )" % (LX(a), pstr(top), xm(a)), v, "0/0 꼴의 극한(인수분해)")


def f10(r):
    while True:
        dt = r.choice([2, 2, 1])
        top = [F(r.randint(-5, 5)) for _ in range(dt)] + [F(r.choice([1, 2, 3, 4, 5, 6, -2, -3]))]
        bot = [F(r.randint(-5, 5)), F(0), F(r.choice([1, 2, 3, 4, 5]))]
        if sum(1 for x in top if x != 0) >= 2 and bot[0] != 0:
            break
    v = top[-1] / bot[-1] if dt == 2 else F(0)
    chk(sx(top) / sx(bot), "∞", v)
    return num_blank("%s [[%s/%s]] = ( )" % (LX("∞"), pstr(top), pstr(bot)), v, "∞/∞ 꼴의 극한")


def f11(r):
    c = r.choice([1, 2, 3, 4, 5])
    a = r.choice([x for x in range(-5, 9) if c * c - x > 0])
    b = c * c - a
    v = F(1, 2 * c)
    chk((sp.sqrt(X + b) - c) / (X - a), a, v)
    return num_blank("%s [[√{%s} − %d/%s]] = ( )" % (LX(a), pstr(P(b, 1)), c, xm(a)), v, "무리식의 극한(유리화)")


def f12(r):
    a = r.choice([x for x in range(-9, 10) if x])
    v = F(a, 2)
    chk(sp.sqrt(X * X + a * X) - X, "∞", v)
    return num_blank("%s (√{%s} − x) = ( )" % (LX("∞"), pstr(P(0, a, 1))), v, "∞ − ∞ 꼴의 극한")


def f13(r):
    c = r.choice([-3, -2, -1, 1, 2, 3, 4])
    if r.random() < 0.4:
        return dict(prompt="%s [[f(x)/%s]]의 값이 존재하면, (분모) → 0이므로 %s f(x) = ( )이다." % (LX(c), xm(c), LX(c)), answer="0", accept=["0"], topic="미정계수의 결정")
    rr = r.choice([x for x in range(-5, 6) if x and x != c])
    a, b = -(c + rr), c * rr                   # x^2 + ax + b = (x − c)(x − rr)
    Lv = c - rr
    chk((X * X + a * X + b) / (X - c), c, Lv)
    assert [aa for aa in range(-50, 51) if c * c + aa * c + b == 0] == [a]
    return num_blank("%s [[%s/%s]]의 값이 존재할 때, 상수 a = ( )" % (LX(c), lc((1, "x^2"), (1, "ax"), (b, "")), xm(c)), a, "미정계수의 결정")


def f14(r):
    k = r.choice([1, 2, 3, 5, -2, -4])
    n = r.choice([1, 2, 3])
    if r.random() < 0.5:
        chk(sp.Integer(k) / X ** n, "∞", 0)
        return dict(prompt="%s [[%s/%s]] = ( )" % (LX("∞"), mnum(k), "x" if n == 1 else "x^%d" % n), answer="0", accept=["0"], topic="x → ∞일 때의 극한")
    c = r.randint(-6, 8)
    chk(c + sp.Integer(k) / X ** n, "∞", c)
    return num_blank("%s (%s %s [[%d/%s]]) = ( )" % (LX("∞"), mnum(c), "+" if k > 0 else "−", abs(k), "x" if n == 1 else "x^%d" % n), c, "x → ∞일 때의 극한")


def f15(r):
    a = r.choice([-2, -1, 0, 1, 2, 3])
    A = r.randint(-6, 9)
    g_, h_ = r.choice(["g(x)", "h(x)"]), None
    # 검산: g(x) = A − (x − a)^2 ≤ f(x) = A ≤ h(x) = A + (x − a)^2
    chk(A - (X - a) ** 2, a, A); chk(A + (X - a) ** 2, a, A)
    return num_blank("g(x) ≤ f(x) ≤ h(x)이고 %s g(x) = %s h(x) = %s이면 %s f(x) = ( )" % (LX(a), LX(a), mnum(A), LX(a)), A, "함수의 극한의 대소 관계")


# ------------------------------------------------------------------ 서술형 (각 5점)
def e1(r):
    txt, Lm, Rm, t, f1_, f2_ = piece(r)
    box = "f(x) = %s (x < %s),  f(x) = %s (x ≥ %s)" % (pstr(f1_), mnum(t), pstr(f2_), mnum(t))
    return dict(prompt="함수 %s에 대하여 %s f(x)와 %s f(x)의 값을 각각 구하고, %s f(x)의 값이 존재하는지 판단하시오. (풀이 과정을 쓰시오.)"
                % (box, LX("%s−" % mnum(t)), LX("%s+" % mnum(t)), LX(t)),
                model="x < %s일 때 f(x) = %s이므로 좌극한은 %s.\nx ≥ %s일 때 f(x) = %s이므로 우극한은 %s.\n좌극한과 우극한이 서로 다르므로 %s f(x)의 값은 존재하지 않는다."
                % (mnum(t), pstr(f1_), mnum(Lm), mnum(t), pstr(f2_), mnum(Rm), LX(t)),
                keyPoints=["좌극한 %s" % mnum(Lm), "우극한 %s" % mnum(Rm), "좌극한 ≠ 우극한 → 극한값이 존재하지 않음"],
                rubric=[{"text": "좌극한 %s" % mnum(Lm), "points": 2}, {"text": "우극한 %s" % mnum(Rm), "points": 2},
                        {"text": "좌극한과 우극한이 다르므로 극한값이 존재하지 않는다고 판단", "points": 1}], h=56)


def e2(r):
    if r.random() < 0.5:
        a, b = r.sample([x for x in range(-6, 7) if x], 2)
        k = r.choice([1, 2, 3])
        top = sc(mul(P(-a, 1), P(-b, 1)), k)
        v = F(k * (a - b))
        chk(sx(top) / (X - a), a, v)
        fac = "%s(%s)(%s)" % ("" if k == 1 else k, xm(a), xm(b))
        red = "%s(%s)" % ("" if k == 1 else k, xm(b)) if k != 1 else xm(b)
        return dict(prompt="%s [[%s/%s]]의 값을 구하시오. (풀이 과정을 쓰시오.)" % (LX(a), pstr(top), xm(a)),
                    model="%s 대입하면 0/0 꼴이므로 분자를 인수분해한다.\n%s = %s이므로 [[%s/%s]] = %s (x ≠ %s).\n따라서 극한값은 %s."
                    % (jo("x = %s" % mnum(a), "를", "을"), pstr(top), fac, pstr(top), xm(a), red, mnum(a), fs(v).replace("-", "−")),
                    keyPoints=["분자 = %s" % fac, "약분하면 %s" % red, "답 %s" % plain(v)],
                    rubric=[{"text": "분자 인수분해: %s" % fac, "points": 2}, {"text": "약분한 식: %s" % red, "points": 2}, {"text": "극한값 %s" % plain(v), "points": 1}], h=56)
    c = r.choice([2, 3, 4, 5])
    a = r.choice([x for x in range(-4, 8) if c * c - x > 0 and x])
    b = c * c - a
    v = F(1, 2 * c)
    chk((sp.sqrt(X + b) - c) / (X - a), a, v)
    rt = "√{%s}" % pstr(P(b, 1))
    return dict(prompt="%s [[%s − %d/%s]]의 값을 구하시오. (풀이 과정을 쓰시오.)" % (LX(a), rt, c, xm(a)),
                model="0/0 꼴이므로 분자를 유리화한다. 분자, 분모에 %s 곱하면\n[[(%s) − %d/(%s)(%s + %d)]] = [[1/%s + %d]].\nx → %s일 때 %s → %d이므로 극한값은 [[1/%d]]."
                % (jo("%s + %d" % (rt, c), "를", "을"), pstr(P(b, 1)), c * c, xm(a), rt, c, rt, c, mnum(a), rt, c, 2 * c),
                keyPoints=["분자 유리화: (%s + %d) 곱함" % (rt, c), "[[1/%s + %d]]로 정리" % (rt, c), "답 [[1/%d]]" % (2 * c)],
                rubric=[{"text": "분자, 분모에 (%s + %d) 곱함(분자 유리화)" % (rt, c), "points": 2}, {"text": "약분한 식: [[1/%s + %d]]" % (rt, c), "points": 2},
                        {"text": "극한값 [[1/%d]]" % (2 * c), "points": 1}], h=56)


def e3(r):
    c = r.choice([-3, -2, -1, 1, 2, 3, 4])
    Lv = r.choice([x for x in range(-6, 9) if x])
    rr = c - Lv
    a, b = -(c + rr), c * rr
    chk((X * X + a * X + b) / (X - c), c, Lv)
    sols = [(aa, bb) for aa in range(-40, 41) for bb in range(-80, 81) if c * c + aa * c + bb == 0 and 2 * c + aa == Lv]
    assert sols == [(a, b)]
    return dict(prompt="두 상수 a, b에 대하여 %s [[x^2 + ax + b/%s]] = %s일 때, a, b의 값을 각각 구하시오. (풀이 과정을 쓰시오.)" % (LX(c), xm(c), mnum(Lv)),
                model="x → %s일 때 (분모) → 0이고 극한값이 존재하므로 (분자) → 0이다. 즉 %s = 0, b = %s.\n"
                      "이때 x^2 + ax + b = (%s)(%s)이므로 극한값은 %s = %s, a = %s.\n따라서 a = %s, b = %s."
                % (mnum(c), lc((c * c, ""), (c, "a"), (1, "b")), lc((-c, "a"), (-c * c, "")),
                   xm(c), lc((1, "x"), (1, "a"), (c, "")), lc((2 * c, ""), (1, "a")), mnum(Lv), mnum(a), mnum(a), mnum(b)),
                keyPoints=["(분자) → 0: %s = 0" % lc((c * c, ""), (c, "a"), (1, "b")), "약분 후 극한값 %s = %s" % (lc((2 * c, ""), (1, "a")), mnum(Lv)), "a = %s, b = %s" % (mnum(a), mnum(b))],
                rubric=[{"text": "(분모) → 0 이므로 (분자) → 0, %s = 0" % lc((c * c, ""), (c, "a"), (1, "b")), "points": 2},
                        {"text": "인수분해·약분하여 %s = %s 에서 a = %s" % (lc((2 * c, ""), (1, "a")), mnum(Lv), mnum(a)), "points": 2},
                        {"text": "b = %s" % mnum(b), "points": 1}], h=60)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
