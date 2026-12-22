#!/usr/bin/env python3
"""미적2-04 「삼각함수의 미분」(c2-trigdiff) ③ 응용·심화 학교 시험형 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
학교 내신·전국연합 모의고사 빈출 유형: 덧셈정리(값, 이차방정식의 근, 두 직선이 이루는 각, 도형), 삼각함수의 극한(기본 극한·1 − cos·치환·미정계수·도형),
sin x, cos x 의 미분과 곱의 미분법, 미분가능성. tan x 의 도함수·합성함수의 미분·삼각함수의 합성은 넣지 않는다.
정답은 Fraction/sympy 로 계산하고 수치(각·좌표 계산, 극한 대입, 수치 미분)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from fractions import Fraction as F
import sympy as sp
from common import run
from c2trig_lib import *

META = dict(unit="c2-trigdiff", tag="미적2-04", title="삼각함수의 미분", grade="기하·미적분2")
TH = sp.Symbol("θ", positive=True)


def q1(r):
    d = special(r)
    if d["fn"] == "tan":
        cands = [(val(e), show(e)) for e in (2 - sp.sqrt(3), 2 + sp.sqrt(3), -2 + sp.sqrt(3), -2 - sp.sqrt(3), sp.sqrt(3) - 1, 1 - sp.sqrt(3), sp.sqrt(3) + 1, sp.sqrt(3) / 3)]
    else:
        cands = special_choices()
    ch, an = mcV(r, (d["v"], d["s"]), cands)
    return dict(type="mc", prompt="%s의 값은?" % d["txt"], choices=ch, answer=an, why=d["why"] + " 값은 %s." % d["s"], topic="덧셈정리로 구하는 삼각함수의 값", level="하")


def q2(r):
    f, txt, ans, why = lim_trig(r, r.choice([0, 1, 2, 3, 4]))
    ch, an = mcq(r, ans, [1 / ans, ans + 1, ans - 1, 2 * ans, ans / 2])
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why + " 값은 %s." % show(ans), topic="삼각함수의 극한", level="하")


def q3(r):
    f, txt, x0, m = d_at(r, 0)
    ch, an = mcq(r, m, [-m, m + 1, m - 1])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 f'(%s)의 값은?" % (txt, show(x0)), choices=ch, answer=an,
                why="(sin x)' = cos x, (cos x)' = −sin x로 미분한 뒤 x = %s%s 대입하면 %s." % (show(x0), jo(show(x0), "을", "를"), show(m)), topic="삼각함수의 미분", level="하")


def q4(r):
    d = add_rat(r)
    need = "cos α = %s, %s" % (N(d["ca"]), ("sin β = %s" % N(d["sb"])) if d["give_cos_b"] else ("cos β = %s" % N(d["cb"])))
    wrong = [Q(v) for k, v in d["vals"].items() if k != d["key"]] + [Q(-d["ans"]), Q(d["sa"] * d["cb"]), Q(d["sa"] + d["sb"])]
    ch, an = mcq(r, Q(d["ans"]), wrong, lo=-1, hi=1, pad=False)
    return dict(type="mc", prompt="%s이고 %s일 때, %s의 값은?" % (d["cond"], d["given"], d["key"]), choices=ch, answer=an,
                why="%s. %s = %s = %s." % (need, d["key"], d["form"], N(d["ans"])), topic="삼각함수의 덧셈정리", level="중")


def q5(r):
    if r.random() < 0.5:
        a, b, pm, ans = tan_add(r)
        prompt = "tan α = %s, tan β = %s일 때, tan(α %s β)의 값은?" % (N(a), N(b), "+" if pm > 0 else M)
        wrong = [Q((a - pm * b) / (1 + pm * a * b)), Q(a + pm * b), Q((a + pm * b) / (1 + pm * a * b)) if 1 + pm * a * b else Q(0), Q(-ans), Q(1 / ans) if ans else Q(1)]
        why = "tan(α %s β) = [[tan α %s tan β/1 %s tan α tan β]] = %s." % ("+" if pm > 0 else M, "+" if pm > 0 else M, M if pm > 0 else "+", N(ans))
        topic = "탄젠트의 덧셈정리"
    else:
        m1, m2, ans = two_lines(r)
        k1, k2 = r.choice([1, 2, 3, -1, -2]), r.choice([1, 4, -3, 5, -1])
        l1 = "y = %s %s %d" % (co(m1), sgn_txt(k1), abs(k1))
        l2 = "y = %s %s %d" % (co(m2), sgn_txt(k2), abs(k2))
        prompt = "두 직선 %s, %s%s 이루는 예각의 크기를 θ라 할 때, tan θ의 값은?" % (l1, l2, jo(str(abs(k2)), "이", "가"))
        wrong = [Q(abs((m1 + m2) / (1 - m1 * m2))) if 1 - m1 * m2 else Q(1), Q(abs(m1 - m2)), Q(1 / ans), Q(abs(m1 * m2)), Q(ans / 2), Q(ans * 2)]
        why = "두 직선이 x축의 양의 방향과 이루는 각을 α, β라 하면 tan α = %s, tan β = %s. tan θ = |tan(α − β)| = %s." % (N(m1), N(m2), N(ans))
        topic = "두 직선이 이루는 각"
    ch, an = mcq(r, Q(ans), wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic=topic, level="중")


def q6(r):
    f, txt, ans, why = lim_trig(r, r.choice([5, 6, 11]))
    ch, an = mcq(r, ans, [2 * ans, ans / 2, 4 * ans, ans / 4, ans + 1])
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why + " 값은 %s." % show(ans), topic="1 − cos x 꼴의 극한", level="중")


def q7(r):
    f, txt, x0, m = d_at(r, r.choice([1, 2]))
    ch, an = mcq(r, m, [-m, m + 1, m - 1, 2 * m])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 f'(%s)의 값은?" % (txt, show(x0)), choices=ch, answer=an,
                why="곱의 미분법으로 f'(x)를 구한 뒤 x = %s%s 대입하면 %s." % (show(x0), jo(show(x0), "을", "를"), show(m)), topic="곱의 미분법과 삼각함수", level="중")


def q8(r):
    while True:
        p, q = r.choice([2, 3, 4, 5, 6, 7, 8]), r.choice([2, 3, 4, 5, 6, -1, -2, -3, F(1, 2), F(1, 3)])
        if p * p - 4 * q > 0 and q != 1:
            break
    ans = F(p) / (1 - q)
    t1, t2 = (p + math.sqrt(p * p - 4 * q)) / 2, (p - math.sqrt(p * p - 4 * q)) / 2
    assert abs(math.tan(math.atan(t1) + math.atan(t2)) - float(ans)) < 1e-9
    qq = F(q)
    if qq.denominator == 1:
        eq = poly([(1, 2), (-p, 1), (qq, 0)])
    else:
        eq = poly([(qq.denominator, 2), (-p * qq.denominator, 1), (qq.numerator, 0)])
    ch, an = mcq(r, Q(ans), [Q(F(p) / (1 + q)) if q != -1 else Q(p), Q(-ans), Q(F(q) / (1 - p)) if p != 1 else Q(0), Q(F(p)), Q(1 / ans)])
    return dict(type="mc", prompt="이차방정식 %s = 0의 두 근이 tan α, tan β일 때, tan(α + β)의 값은?" % eq, choices=ch, answer=an,
                why="근과 계수의 관계에서 tan α + tan β = %d, tan α tan β = %s. tan(α + β) = %d ÷ (1 − %s) = %s." % (p, N(qq), p, par(N(qq)), N(ans)), topic="탄젠트의 덧셈정리와 이차방정식", level="중")


def q9(r):
    k = r.randrange(2)
    if k == 0:
        b = r.choice([1, 2, 3, 4, 5, 6])
        c = sp.Rational(b * b, 2)
        f = (1 - sp.cos(b * X)) / X ** 2
        assert sp.limit(f, X, 0) == c
        chk_lim(f, 0, c, eps=1e-5)
        assert abs(numlim((R(11, 10) - sp.cos(b * X)) / X ** 2, 0, side=1)) > 1e6
        prompt = "두 상수 a, b (b > 0)에 대하여 %s[[a − cos bx/x^2]] = %s일 때, a + b의 값은?" % (LIM0, show(c))
        ans = 1 + b
        why = "분모 → 0이므로 분자 → 0: a = 1. [[1 − cos bx/x^2]] → [[b^2/2]] = %s에서 b = %d." % (show(c), b)
        extra = [b, b * b, 1 + b * b, 2 + b, 2 * b]
    else:
        c, d = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4, 5])
        a = c * d
        f = (a * X) / sp.sin(c * X)
        assert sp.limit(f, X, 0) == d
        chk_lim(f, 0, d, eps=1e-5)
        assert abs(numlim((a * X + R(1, 10)) / sp.sin(c * X), 0, side=1)) > 1e4
        prompt = "두 상수 a, b에 대하여 %s[[ax + b/%s]] = %d일 때, a + b의 값은?" % (LIM0, tr("sin", c), d)
        ans = a
        why = "분모 → 0이므로 분자 → 0: b = 0. [[ax/%s]] → [[a/%d]] = %d에서 a = %d." % (tr("sin", c), c, d, a)
        extra = [d, c + d, a + 1, a - 1, c]
    ch, an = ints(r, ans, extra)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="삼각함수의 극한과 미정계수", level="중상")


def q10(r):
    """x ≥ 0: a sin x + b cos x (+ c) / x < 0: 이차식 — 미분가능 조건"""
    p, q, s_ = r.choice([1, 2, 3, -1, -2, 4]), r.choice([1, 2, 3, 4, -1, -2, -3, 5]), r.choice([1, -1, 2])
    a_, b_ = sp.symbols("a b")
    left = s_ * X ** 2 + p * X + q
    right = a_ * sp.sin(X) + b_ * sp.cos(X)
    sol = sp.solve([right.subs(X, 0) - left.subs(X, 0), sp.diff(right, X).subs(X, 0) - sp.diff(left, X).subs(X, 0)], [a_, b_], dict=True)
    assert sol == [{a_: p, b_: q}]
    g = right.subs({a_: p, b_: q})
    h = 1e-6
    assert abs(val(g.subs(X, h)) - val(left.subs(X, -h))) < 1e-4 and abs((val(g.subs(X, h)) - val(g.subs(X, 0))) / h - (val(left.subs(X, 0)) - val(left.subs(X, -h))) / h) < 1e-4
    what, ans = r.choice([("a + b", p + q), ("ab", p * q), ("a − b", p - q)])
    ch, an = ints(r, ans, [p, q, p + q, p * q, p - q, q - p])
    return dict(type="mc", prompt="함수 f(x)가 x < 0일 때 f(x) = %s이고, x ≥ 0일 때 f(x) = a sin x + b cos x이다. f(x)가 x = 0에서 미분가능할 때, %s의 값은? (단, a, b는 상수이다.)" % (poly([(s_, 2), (p, 1), (q, 0)]), what),
                choices=ch, answer=an, why="연속: b = %s. x > 0에서 f'(x) = a cos x − b sin x이므로 x = 0에서 미분계수가 같으려면 a = %s." % (N(q), N(p)), topic="미분가능성", level="중상")


def q11(r):
    rad = r.choice([1, 2, 3, 4, 6])
    k = r.randrange(4)
    th = 1e-4
    A_, P_ = (rad, 0.0), (rad * math.cos(th), rad * math.sin(th))
    H_ = (P_[0], 0.0)
    AH, PH, AP = A_[0] - H_[0], P_[1], math.dist(A_, P_)
    head = "중심이 원점 O이고 반지름의 길이가 %d인 원 위에 두 점 A(%d, 0), P가 있고 ∠AOP = θ (0 < θ < [[π/2]])이다. 점 P에서 x축에 내린 수선의 발을 H라 할 때, " % (rad, rad)
    if k == 0:
        ans, numv = sp.Rational(rad, 2), AH / th ** 2
        ask = "lim_{θ→0+} [[AH/θ^2]]의 값은? (단, AH는 선분 AH의 길이이다.)"
        why = "AH = %s(1 − cos θ)이므로 [[AH/θ^2]] → %s × [[1/2]] = %s." % (rad if rad > 1 else "", rad, show(ans))
        wrong = [sp.Integer(rad), sp.Rational(rad, 4), sp.Integer(2 * rad), sp.Rational(rad * rad, 2), sp.Rational(rad * rad, 4)]
    elif k == 1:
        ans, numv = sp.Rational(rad * rad, 4), (AH * PH / 2) / th ** 3
        ask = "삼각형 APH의 넓이를 S(θ)라 하자. lim_{θ→0+} [[S(θ)/θ^3]]의 값은?"
        why = "PH = %s sin θ, AH = %s(1 − cos θ)이므로 S(θ) = [[%d/2]] sin θ (1 − cos θ). [[sin θ/θ]] → 1, [[1 − cos θ/θ^2]] → [[1/2]]이므로 %s." % (rad if rad > 1 else "", rad if rad > 1 else "", rad * rad, show(ans))
        wrong = [sp.Rational(rad * rad, 2), sp.Rational(rad, 4), sp.Rational(rad * rad, 8), sp.Integer(rad * rad), sp.Rational(rad, 2)]
    elif k == 2:
        ans, numv = sp.Integer(rad * rad), AP ** 2 / th ** 2
        ask = "lim_{θ→0+} [[AP^2/θ^2]]의 값은? (단, AP는 선분 AP의 길이이다.)"
        why = "AP^2 = AH^2 + PH^2 = %s(1 − cos θ)^2 + %ssin^2 θ = %d(1 − cos θ). [[1 − cos θ/θ^2]] → [[1/2]]이므로 %d." % ("" if rad == 1 else rad * rad, "" if rad == 1 else "%d " % (rad * rad), 2 * rad * rad, rad * rad)
        wrong = [sp.Rational(rad * rad, 2), sp.Integer(2 * rad * rad), sp.Integer(rad), sp.Rational(rad * rad, 4), sp.Integer(4 * rad * rad), sp.Integer(rad * rad + 1)]
    else:
        ans, numv = sp.Rational(rad, 2), (AH * PH / 2) / (th * PH ** 2)
        ask = "삼각형 APH의 넓이를 S(θ)라 하자. lim_{θ→0+} [[S(θ)/θ × PH^2]]의 값은? (단, PH는 선분 PH의 길이이다.)"
        ans = sp.Rational(1, 4)
        why = "S(θ) = [[1/2]] × AH × PH이므로 [[S(θ)/θ × PH^2]] = [[AH/2θ × PH]] = [[1 − cos θ/2θ sin θ]] → [[1/2]] × [[1/2]] = [[1/4]]."
        wrong = [sp.Rational(1, 2), sp.Rational(1, 8), sp.Integer(1), sp.Rational(rad, 4), sp.Rational(rad, 2), sp.Rational(1, 3)]
    assert abs(numv - val(ans)) < 1e-3 * max(1, val(ans)), (k, numv, ans)
    ch, an = mcq(r, ans, wrong, lo=0, pad=False)
    return dict(type="mc", prompt=head + ask, choices=ch, answer=an, why=why, topic="삼각함수의 극한의 활용(도형)", level="상")


def q12(r):
    if r.random() < 0.5:
        while True:
            p, q, d = r.choice([2, 3, 4, 6]), r.choice([3, 4, 5, 6, 8]), r.choice([1, 2, 3])
            if d < q:
                break
        ans = F(p * (q - d), p * p + q * d)
        # 좌표: B(0,0), A(0,p), C(q,0), D(d,0)
        angc, angd = math.atan2(q, p), math.atan2(d, p)
        assert abs(math.tan(angc - angd) - float(ans)) < 1e-12
        prompt = "∠B = 90°인 직각삼각형 ABC에서 AB = %d, BC = %d이다. 변 BC 위의 점 D가 BD = %d를 만족시킬 때, ∠DAC = θ라 하자. tan θ의 값은?" % (p, q, d)
        prompt = prompt.replace("BD = %d를" % d, "BD = %d%s" % (d, jo(str(d), "을", "를")))
        why = "∠BAC = α, ∠BAD = β라 하면 tan α = %s, tan β = %s이고 θ = α − β. tan θ = [[tan α − tan β/1 + tan α tan β]] = %s." % (fs(F(q, p)), fs(F(d, p)), fs(ans))
        wrong = [Q(F(q - d, p)), Q(F(q + d, p) / (1 - F(q * d, p * p))) if p * p != q * d else Q(1), Q(F(q, p) - F(d, p)), Q(1 / ans), Q(ans / 2), Q(ans * 2)]
    else:
        while True:
            a, e, f_ = r.choice([2, 3, 4, 6]), r.choice([1, 2, 3]), r.choice([1, 2, 3, 4])
            if e < a and f_ < a:
                break
        t1, t2 = F(e, a), F(f_, a)
        ans = (1 - t1 * t2) / (t1 + t2)
        # 좌표: A(0,0), B(a,0), C(a,a), D(0,a), E(a,e) (BC 위), F(f,a) (DC 위)
        ang = math.atan2(a, f_) - math.atan2(e, a)
        assert abs(math.tan(ang) - float(ans)) < 1e-12 and 0 < ang < math.pi / 2
        prompt = "한 변의 길이가 %d인 정사각형 ABCD에서 변 BC 위의 점 E와 변 CD 위의 점 F가 BE = %d, DF = %d를 만족시킨다. ∠EAF = θ라 할 때, tan θ의 값은?" % (a, e, f_)
        prompt = prompt.replace("DF = %d를" % f_, "DF = %d%s" % (f_, jo(str(f_), "을", "를")))
        why = "∠BAE = α, ∠DAF = β라 하면 tan α = %s, tan β = %s이고 θ = 90° − (α + β). tan θ = [[1/tan(α + β)]] = [[1 − tan α tan β/tan α + tan β]] = %s." % (fs(t1), fs(t2), fs(ans))
        wrong = [Q((t1 + t2) / (1 - t1 * t2)), Q(1 - t1 * t2), Q(1 / (t1 + t2)), Q(ans / 2), Q(ans * 2), Q((1 + t1 * t2) / (t1 + t2))]
    ch, an = mcq(r, Q(ans), wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="덧셈정리의 활용(도형)", level="상")


def s13(r):
    k = r.randrange(3)
    if k == 0:
        n = r.choice([4, 5, 6, 7, 8, 9, 10])
        f = sum(sp.sin(j * X) for j in range(1, n + 1)) / X
        ans = n * (n + 1) // 2
        txt = "%s[[sin x + sin 2x + sin 3x + ⋯ + sin %dx/x]]" % (LIM0, n)
        why = "각 항 [[sin kx/x]] → k이므로 1 + 2 + ⋯ + %d = %d." % (n, ans)
    elif k == 1:
        while True:
            a, b, c = r.choice([1, 2, 3, 4, 6]), r.choice([1, 2, 3, 4]), r.choice([1, 2, 4])
            if (2 * a * b) % (c * c) == 0:
                break
        f = sp.sin(a * X) * sp.tan(b * X) / (1 - sp.cos(c * X))
        ans = 2 * a * b // (c * c)
        txt = "%s[[%s %s/1 − %s]]" % (LIM0, tr("sin", a), tr("tan", b), tr("cos", c))
        why = "분자·분모를 x^2으로 나누면 분자 → %d × %d, 분모 → [[%d/2]]이므로 %d." % (a, b, c * c, ans)
    else:
        n = r.choice([4, 5, 6, 7, 8])
        f = sum(sp.tan(j * X) for j in range(1, n + 1)) / sp.sin(X)
        ans = n * (n + 1) // 2
        txt = "%s[[tan x + tan 2x + tan 3x + ⋯ + tan %dx/sin x]]" % (LIM0, n)
        why = "분자·분모를 x로 나누면 분자 → 1 + 2 + ⋯ + %d = %d, 분모 → 1." % (n, ans)
    chk_lim(f, 0, ans, eps=1e-5)
    return dict(type="short", prompt="%s의 값을 구하시오." % txt, answer=str(ans), accept=[], why=why, topic="삼각함수의 극한", level="중상")


def s14(r):
    while True:
        d = add_rat(r)
        if "[[π/2]] < " in d["cond"]:      # 둔각이 하나는 있도록(부호 판단이 필요)
            break
    need = "cos α = %s, %s" % (N(d["ca"]), ("sin β = %s" % N(d["sb"])) if d["give_cos_b"] else ("cos β = %s" % N(d["cb"])))
    return dict(type="essay", prompt="%s이고 %s일 때, %s의 값을 구하시오. (풀이 과정을 쓰시오.)" % (d["cond"], d["given"], d["key"]), answer=plain(d["ans"]), h=50,
                model="sin^2 θ + cos^2 θ = 1과 각의 범위에서 %s. 덧셈정리에서 %s = %s이므로 값을 대입하면 %s." % (need, d["key"], d["form"], N(d["ans"])),
                keyPoints=[need, "%s = %s" % (d["key"], d["form"]), "답 %s" % N(d["ans"])],
                rubric=[{"text": "각의 범위에 맞는 부호로 %s" % need, "points": 4}, {"text": "덧셈정리 %s = %s를 바르게 씀" % (d["key"], d["form"]), "points": 2}, {"text": "값 %s" % N(d["ans"]), "points": 2}],
                topic="삼각함수의 덧셈정리", level="중")


def s15(r):
    while True:
        a, b = r.choice([2, 3, 4, 5, 6]), r.choice([1, 2, 3, 4, 5])
        if a > b:
            break
    v1 = sp.Rational(a * a, 2)
    f1 = (1 - sp.cos(a * X)) / X ** 2
    f2 = (sp.cos(b * X) - sp.cos(a * X)) / X ** 2
    v2 = sp.Rational(a * a - b * b, 2)
    assert sp.limit(f1, X, 0) == v1 and sp.limit(f2, X, 0) == v2
    chk_lim(f1, 0, v1, eps=1e-5); chk_lim(f2, 0, v2, eps=1e-5)
    ca, cb = tr("cos", a), tr("cos", b)
    prompt = "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s[[1 − %s/x^2]]의 값을 구하시오.\n(2) (1)의 방법을 이용하여 %s[[%s − %s/x^2]]의 값을 구하시오." % (LIM0, ca, LIM0, cb, ca)
    model = ("(1) 분자·분모에 1 + %s를 곱하면 [[sin^2 %s/x^2(1 + %s)]] = ([[%s/%s]])^2 × %d × [[1/1 + %s]] → %d × [[1/2]] = %s. "
             "(2) %s − %s = (1 − %s) − (1 − %s)이고 (1)과 같은 방법으로 %s[[1 − %s/x^2]] = %s이므로 구하는 값은 %s − %s = %s.") % (
        ca, co(a), ca, tr("sin", a), co(a), a * a, ca, a * a, show(v1), cb, ca, ca, cb, LIM0, cb, show(sp.Rational(b * b, 2)), show(v1), show(sp.Rational(b * b, 2)), show(v2))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (pl(v1), pl(v2)), h=64, model=model,
                keyPoints=["1 + %s를 곱함" % ca, "(1) %s" % show(v1), "(1 − %s) − (1 − %s)" % (ca, cb), "(2) %s" % show(v2)],
                rubric=[{"text": "(1) 분자·분모에 1 + %s를 곱해 sin^2 %s 꼴로 바꿈" % (ca, co(a)), "points": 3}, {"text": "(1) 극한값 %s" % show(v1), "points": 2},
                        {"text": "(2) 분자를 (1 − %s) − (1 − %s)로 고침(같은 뜻의 변형이면 인정)" % (ca, cb), "points": 3}, {"text": "(2) 극한값 %s" % show(v2), "points": 2}],
                topic="1 − cos x 꼴의 극한", level="중상")


def s16(r):
    b, a = r.choice([1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 3, 4, 5])
    a_ = sp.Symbol("a")
    k = r.randrange(2)
    S, C_ = sp.sin(X), sp.cos(X)
    if k == 0:
        fa = b * X * S + a_ * C_
        txt = "%s + a cos x" % ct(b, "x sin x")
        dtxt = "(%s − a) sin x + %s" % (b, ct(b, "x cos x"))
        assert sp.simplify(sp.diff(fa, X) - ((b - a_) * S + b * X * C_)) == 0
        kval = sp.Integer(b - a)
        eq = "%d − a = %s" % (b, N(b - a))
        lim_txt = "[[f'(x)/x]] = (%d − a)[[sin x/x]] + %s → %d − a + %d" % (b, ct(b, "cos x"), b, b)
    else:
        fa = b * X ** 2 * S + a_ * C_
        txt = "%s + a cos x" % ct(b, "x^2 sin x")
        dtxt = "(%s − a) sin x + %s" % (co(2 * b), ct(b, "x^2 cos x"))
        assert sp.simplify(sp.diff(fa, X) - ((2 * b * X - a_) * S + b * X ** 2 * C_)) == 0
        kval = b * PI - a
        eq = "%s − a = %s" % (show(b * PI), show(kval))
        lim_txt = "[[f'(x)/x]] = (%s − a)[[sin x/x]] + %s → −a" % (co(2 * b), ct(b, "x cos x"))
    f = fa.subs(a_, a)
    d = sp.diff(f, X)
    assert sp.simplify(d.subs(X, PI / 2) - kval) == 0
    sol = sp.solve(sp.diff(fa, X).subs(X, PI / 2) - kval, a_)
    assert sol == [a]
    lim = sp.limit(d / X, X, 0)
    chk_lim(d / X, 0, lim, eps=1e-5)
    chk_d(f, PI / 2, kval)
    prompt = ("함수 f(x) = %s에 대하여 다음 물음에 답하시오. (단, a는 상수이다.) (풀이 과정을 쓰시오.)\n(1) f'(x)를 구하시오.\n(2) f'([[π/2]]) = %s일 때, a의 값을 구하시오.\n(3) (2)의 a에 대하여 %s[[f'(x)/x]]의 값을 구하시오.") % (txt, show(kval), LIM0)
    model = "(1) 곱의 미분법에서 f'(x) = %s. (2) x = [[π/2]]를 대입하면 %s이므로 a = %s. (3) %s이므로 a = %s을 넣으면 %s." % (dtxt, eq, N(a), lim_txt, N(a), show(lim))
    model = model.replace("a = %s을 넣으면" % N(a), "a = %s%s 넣으면" % (N(a), jo(str(abs(a)), "을", "를")))
    return dict(type="essay", prompt=prompt, answer="(1) f'(x) = %s (2) a = %s (3) %s" % (dtxt, plain(a), pl(lim)), h=72, model=model,
                keyPoints=["f'(x) = %s" % dtxt, "a = %s" % N(a), "극한 %s" % show(lim)],
                rubric=[{"text": "(1) 곱의 미분법과 (cos x)' = −sin x를 바르게 적용함", "points": 2}, {"text": "(1) f'(x) = %s (같은 식이면 인정)" % dtxt, "points": 3},
                        {"text": "(2) x = [[π/2]]를 대입한 식 %s" % eq, "points": 2}, {"text": "(2) a = %s" % N(a), "points": 2},
                        {"text": "(3) [[sin x/x]] → 1을 이용하여 극한을 계산함", "points": 3}, {"text": "(3) 극한값 %s" % show(lim), "points": 2}],
                topic="삼각함수의 미분과 극한", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
