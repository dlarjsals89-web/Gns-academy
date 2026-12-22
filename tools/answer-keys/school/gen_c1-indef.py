#!/usr/bin/env python3
"""미적1-07 「부정적분」(c1-indef) ③ 응용·심화 — 학교 시험형 20회분 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위: 다항함수의 부정적분, 미분과 적분의 관계, 조건으로 적분상수 정하기, 도함수가 주어진 함수 구하기(접선·극값·연속 조건 이용).
정적분(∫ₐᵇ, 넓이)은 다음 단원이므로 쓰지 않는다. 앞 단원(극한·연속·미분·접선·극값)은 선수 지식으로 쓴다.
정답은 Fraction 으로 계산하고 '미분하면 원래 식', sympy 풀이, 대입 검산으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *

META = dict(unit="c1-indef", tag="미적1-07", title="부정적분", grade="미적분1")
DX = "[[d/dx]]"


def chk(Fc, fc):
    assert der(Fc) == [F(x) for x in fc]
    assert sp.expand(sp.integrate(sx(fc), SX) + sx(Fc).subs(SX, 0) - sx(Fc)) == 0


def pt(a, b):
    """'(a, b)를/을' — 점의 좌표 뒤 조사"""
    return "(%s, %s)%s" % (nn(a), nn(b), jo(nn(b), "를", "을")[len(nn(b)):])


def q1(r):
    while True:
        Fc = P(r.randint(-5, 6), r.randint(-5, 5), r.randint(-3, 3), r.choice([1, 2, -1])); t = r.choice([1, 2, -1])
        if Fc[2] != 0 and Fc[0] != 0:
            break
    fc = der(Fc); chk(Fc, fc)
    ans = int(ev(Fc, t))
    ch, a = mc(r, ans, [int(ev(Fc, t) - Fc[0]), int(ev(fc, t)), int(ev(fc, t) + Fc[0]), -ans, int(ev(Fc, -t)), ans + 2])
    return dict(type="mc", prompt="함수 f(x) = ∫ (%s) dx에 대하여 f(0) = %s일 때, f(%s)의 값은?" % (pstr(fc), nn(Fc[0]), nn(t)), choices=ch, answer=a,
                why="f(x) = %s + C이고 f(0) = C = %s이므로 f(x) = %s. f(%s) = %s." % (pstr(Fc[:1] and P(0, *Fc[1:])), nn(Fc[0]), pstr(Fc), nn(t), nn(ans)),
                topic="부정적분과 적분상수", level="하")


def q2(r):
    while True:
        A = r.randint(-5, 5); lead = r.choice([1, 2]); v = 3 * lead + 2 * A; t = r.choice([2, -1, -2, 3])
        if A != 0:
            break
    Fc = P(0, 0, A, lead); f = der(Fc); chk(Fc, f)
    assert ev(f, 1) == v
    ans = int(ev(f, t))
    ch, a = mc(r, ans, [int(ev(Fc, t)), int(ev(f, t) + A), int(ev(P(0, 0, 3 * lead), t)), -ans, int(ev(f, -t)), ans + 4, ans - 2])
    return dict(type="mc", prompt="함수 f(x)가 ∫ f(x) dx = %s + ax^2 + C를 만족시키고 f(1) = %s일 때, f(%s)의 값은? (단, a는 상수, C는 적분상수이다.)" % (pstr(P(0, 0, 0, lead)), nn(v), nn(t)),
                choices=ch, answer=a, why="양변을 미분하면 f(x) = %s + 2ax. f(1) = %s에서 a = %s. f(x) = %s이므로 f(%s) = %s." % (pstr(P(0, 0, 3 * lead)), nn(v), nn(A), pstr(f), nn(t), nn(ans)),
                topic="부정적분의 뜻", level="하")


def q3(r):
    while True:
        A, B, C0 = r.choice([1, 2, 3, 4, -1, -2]), r.choice([x for x in range(-6, 7) if x != 0]), r.choice([x for x in range(-6, 7) if x != 0])
        if len({A, B, C0}) == 3 and A + B + C0 != A * B * C0:
            break
    ans = A + B + C0
    g = P(C0, B, A)
    assert sp.expand(sp.diff(sp.integrate(sx(g), SX), SX) - sx(g)) == 0
    ch, a = mc(r, ans, [A + C0, A + B, B + C0, -ans, A * B * C0, ans + 1, A - B + C0])
    return dict(type="mc", prompt="모든 실수 x에 대하여 %s∫ (ax^2 %s %s + b) dx = %s + cx %s %s 성립할 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (
        DX, "+" if B > 0 else "−", pstr(P(0, abs(B))), pstr(P(0, 0, A)), "+" if C0 > 0 else "−", jo(str(abs(C0)), "가", "이")), choices=ch, answer=a,
        why="%s∫ f(x) dx = f(x)이므로 ax^2 %s %s + b = %s + cx %s %d. 계수를 비교하면 a = %s, c = %s, b = %s이므로 a + b + c = %s." % (
            DX, "+" if B > 0 else "−", pstr(P(0, abs(B))), pstr(P(0, 0, A)), "+" if C0 > 0 else "−", abs(C0), nn(A), nn(B), nn(C0), nn(ans)),
        topic="미분과 적분의 관계", level="중하")


def q4(r):
    while True:
        g = P(0, r.choice([x for x in range(-5, 6) if x != 0]), r.choice([1, 1, 2, -1])); p0, q0 = r.sample([-2, -1, 1, 2, 3], 2); v = r.randint(-6, 9)
        C = v - ev(g, p0)
        if C != 0:
            break
    f = add(g, P(C))
    assert der(f) == der(g) and ev(f, p0) == v
    ans = int(ev(f, q0))
    ch, a = mc(r, ans, [int(ev(g, q0)), int(ev(g, q0) + v), int(ev(g, q0) - C), -ans, int(v), ans + 3, int(ev(der(g), q0))])
    return dict(type="mc", prompt="함수 f(x) = ∫ {%s(%s)} dx에 대하여 f(%s) = %s일 때, f(%s)의 값은?" % (DX, pstr(g), nn(p0), nn(v), nn(q0)), choices=ch, answer=a,
                why="f(x) = %s + C. f(%s) = %s = %s에서 C = %s. 따라서 f(%s) = %s." % (pstr(g), nn(p0), lc((ev(g, p0), ""), (1, "C")), nn(v), nn(C), nn(q0), nn(ans)),
                topic="미분한 뒤 적분", level="중하")


def q5(r):
    while True:
        Fc0 = P(0, r.randint(-5, 5), r.choice([-3, 0, 3, 0, 0]) // 1, r.choice([1, 2, -1]))
        Fc0 = P(0, Fc0[1], r.choice([0, 0, 1, -1, 2]), Fc0[3])
        p0 = r.choice([1, -1, 2]); q0 = r.randint(-6, 8); t = r.choice([x for x in (0, 1, 2, -1, -2, 3) if x != p0])
        C = q0 - ev(Fc0, p0)
        if Fc0[1] != 0 and C != 0:
            break
    fc = der(Fc0); chk(Fc0, fc)
    f = add(Fc0, P(C))
    ans = int(ev(f, t))
    ch, a = mc(r, ans, [int(ev(Fc0, t)), int(ev(Fc0, t) + q0), int(ev(fc, t)), -ans, int(ev(f, t) - 2 * C), ans + 2, ans - 3])
    return dict(type="mc", prompt="곡선 y = f(x) 위의 임의의 점 (x, f(x))에서의 접선의 기울기가 %s이고 이 곡선이 점 %s 지날 때, f(%s)의 값은?" % (pstr(fc), pt(p0, q0), nn(t)), choices=ch, answer=a,
                why="f'(x) = %s이므로 f(x) = %s + C. f(%s) = %s = %s에서 C = %s. f(%s) = %s." % (pstr(fc), pstr(Fc0), nn(p0), lc((ev(Fc0, p0), ""), (1, "C")), nn(q0), nn(C), nn(t), nn(ans)),
                topic="접선의 기울기와 부정적분", level="중")


def q6(r):
    a0 = r.choice([1, 2, 3, -1, -2, -3]); c = r.randint(-5, 6); t = r.choice([2, 4, -2, 6])
    assert sp.cancel((SX ** 2 - a0 * a0) / (SX - a0)) == SX + a0
    f = P(c, a0, F(1, 2)); chk(f, P(a0, 1))
    ans = int(ev(f, t))
    den = lin("x", a0)
    ch, a = mc(r, ans, [int(ev(f, t) - c), int(t + a0), int(ev(P(c, -a0, F(1, 2)), t)), -ans, int(t * t + a0 * t + c), ans + 2, ans - 4])
    return dict(type="mc", prompt="함수 f(x) = ∫ [[x^2/%s]] dx − ∫ [[%d/%s]] dx에 대하여 f(0) = %s일 때, f(%s)의 값은?" % (den, a0 * a0, den, nn(c), nn(t)), choices=ch, answer=a,
                why="f(x) = ∫ [[x^2 − %d/%s]] dx = ∫ (%s) dx = %s + C. f(0) = %s에서 C = %s이므로 f(%s) = %s." % (a0 * a0, den, lin("x", -a0), pstr(P(0, a0, F(1, 2))), nn(c), nn(c), nn(t), nn(ans)),
                topic="부정적분의 성질", level="중")


def q7(r):
    while True:
        A = r.choice([x for x in range(-5, 6) if x != 0]); c = r.randint(-4, 5)
        f = P(c, 0, A, 2)
        d1 = ev(f, 1)
        if d1 != c:
            break
    chk(P(0, 0, A, 2), P(0, 2 * A, 6))
    a_ = sp.Symbol("a")
    assert sp.solve(2 + a_ + c - int(d1), a_) == [A]
    ans = int(ev(f, 2))
    ch, a = mc(r, ans, [int(16 + 4 * A), int(ev(f, 2) - 2 * c), int(ev(P(0, 2 * A, 6), 2)), -ans, int(16 + 2 * A + c), ans + 4, ans - 2])
    return dict(type="mc", prompt="함수 f(x)에 대하여 f'(x) = 6x^2 + 2ax이고 f(0) = %s, f(1) = %s일 때, f(2)의 값은? (단, a는 상수이다.)" % (nn(c), nn(d1)), choices=ch, answer=a,
                why="f(x) = 2x^3 + ax^2 + C. f(0) = %s에서 C = %s, f(1) = %s = %s에서 a = %s. f(2) = %s = %s." % (nn(c), nn(c), lc((2 + c, ""), (1, "a")), nn(d1), nn(A), lc((16 + c, ""), (4, "a")), nn(ans)),
                topic="도함수와 함숫값으로 함수 구하기", level="중")


def xf(r):
    """F(x) = xf(x) − (Ax^3 + Bx^2) (F 는 f 의 부정적분) → f'(x) = 3Ax + 2B"""
    while True:
        A = r.choice([2, 4, -2, 6]); B = r.choice([x for x in range(-4, 5) if x != 0]); v = r.randint(-5, 8); t = r.choice([2, -1, 3, 0, -2])
        f = P(0, 2 * B, F(3 * A, 2))
        C = v - ev(f, 1)
        if C != 0:
            f = add(f, P(C))
            Fc = add(mul(P(0, 1), f), P(0, 0, -B, -A))          # xf(x) − Ax^3 − Bx^2
            assert der(Fc) == f and ev(f, 1) == v
            return A, B, v, t, f


def q8(r):
    A, B, v, t, f = xf(r)
    ans = int(ev(f, t))
    g = P(0, 0, B, A)
    ch, a = mc(r, ans, [int(ev(f, t) - f[0]), int(ev(der(f), t)), int(ev(P(f[0], B, 3 * A), t)), -ans, ans + 3, ans - 2, int(ev(f, t) + f[0])])
    sgn = lambda s_: ("− " + s_[1:]) if s_[0] == "−" else ("+ " + s_)
    gs = pstr(sc(g, -1)); dg = pstr(sc(der(g), -1))
    return dict(type="mc", prompt="다항함수 f(x)의 한 부정적분 F(x)가 F(x) = xf(x) %s 만족시키고 f(1) = %s일 때, f(%s)의 값은?" % (jo(sgn(gs), "를", "을"), nn(v), nn(t)),
                choices=ch, answer=a, why="양변을 미분하면 f(x) = f(x) + xf'(x) %s, 즉 xf'(x) = %s이므로 f'(x) = %s. f(x) = %s + C이고 f(1) = %s에서 C = %s. f(%s) = %s." % (
                    sgn(dg), pstr(der(g)), pstr(der(f)), pstr(P(0, f[1], f[2])), nn(v), nn(f[0]), nn(t), nn(ans)),
                topic="F(x) = xf(x) − … 꼴", level="중상")


def q9(r):
    while True:
        p0 = r.choice([1, 2, -1, -2]); L = r.choice([x for x in range(-6, 8) if x != 0]); t = r.choice([x for x in (0, 1, 2, 3, -1, -2, 4) if x != p0])
        A = L - 2 * p0; C = -p0 * p0 - A * p0
        if A != 0:
            break
    f = P(C, A, 1)
    assert ev(f, p0) == 0 and ev(der(f), p0) == L and sp.limit(sx(f) / (SX - p0), SX, p0) == L
    ans = int(ev(f, t))
    ch, a = mc(r, ans, [int(ev(P(0, A, 1), t)), int(ev(f, t) + L), int(t - p0), -ans, int(ev(P(C, L, 1), t)), ans + 2, ans - 3])
    return dict(type="mc", prompt="함수 f(x) = ∫ (2x + a) dx가 lim(x→%s) [[f(x)/%s]] = %s을 만족시킬 때, f(%s)의 값은? (단, a는 상수이다.)" % (nn(p0), lin("x", p0), nn(L), nn(t)), choices=ch, answer=a,
                why="극한값이 존재하고 (분모) → 0이므로 f(%s) = 0이고, 극한값은 f'(%s) = %s = %s. 따라서 a = %s, f(x) = %s + C에서 f(%s) = 0이므로 C = %s. f(%s) = %s." % (
                    nn(p0), nn(p0), lc((2 * p0, ""), (1, "a")), nn(L), nn(A), pstr(P(0, A, 1)), nn(p0), nn(C), nn(t), nn(ans)),
                topic="극한 조건과 부정적분", level="중상")


def q10(r):
    k = r.choice([2, 4, 6, -2, -4]); m = r.choice([x for x in range(-5, 6) if x != 0]); t = r.choice([2, 3, -1, -2, 4])
    f = P(0, m, F(k, 2))
    for x in (F(1, 2), 2, -3):
        for y in (1, F(-2, 3), 5):
            assert ev(f, x + y) == ev(f, x) + ev(f, y) + k * x * y
    assert ev(der(f), 0) == m
    ans = int(ev(f, t))
    ch, a = mc(r, ans, [int(k * t * t + m * t), int(ev(f, t) + m), int(F(k, 2) * t * t), -ans, int(k * t + m), ans + 2, ans - 4])
    ks = "+ %s" % pstr(P(0, k), "xy").replace("xyx", "xy") if k > 0 else "− %s" % pstr(P(0, -k), "xy")
    ks = ("+ %dxy" % k) if k > 0 else ("− %dxy" % -k)
    return dict(type="mc", prompt="미분가능한 함수 f(x)가 모든 실수 x, y에 대하여 f(x + y) = f(x) + f(y) %s를 만족시키고 f'(0) = %s일 때, f(%s)의 값은?" % (ks, nn(m), nn(t)), choices=ch, answer=a,
                why="x = y = 0을 대입하면 f(0) = 0. f'(x) = lim(h→0) [[f(x + h) − f(x)/h]] = lim(h→0) [[f(h) %s/h]] = f'(0) %s = %s. 적분하면 f(x) = %s + C이고 f(0) = 0에서 C = 0. f(%s) = %s." % (
                    ks.replace("xy", "xh"), ks.replace("xy", "x"), pstr(der(f)), pstr(f), nn(t), nn(ans)),
                topic="함수방정식과 부정적분", level="중상")


def q11(r):
    while True:
        p0, q0 = sorted(r.sample(range(-3, 5), 2)); M = r.randint(-6, 12)
        if (p0 + q0) % 2 == 0 and q0 - p0 <= 4:
            break
    f0 = P(0, 3 * p0 * q0, F(-3 * (p0 + q0), 2), 1)
    f = add(f0, P(M - ev(f0, p0)))
    ex = extrema(f)
    assert [(e[0], e[1]) for e in ex] == [(p0, "극대"), (q0, "극소")] and ex[0][2] == M
    d = der(f)
    ans = int(ex[1][2])
    ch, a = mc(r, ans, [int(M + F((q0 - p0) ** 3, 2)), int(M - (q0 - p0) ** 3), int(ev(f0, q0)), -ans, int(f[0]), ans + 2, ans - 4])
    return dict(type="mc", prompt="함수 f(x)에 대하여 f'(x) = %s이고 f(x)의 극댓값이 %s일 때, f(x)의 극솟값은?" % (pstr(d), nn(M)), choices=ch, answer=a,
                why="f'(x) = %s이므로 x = %s에서 극대, x = %s에서 극소이다. f(x) = %s + C이고 f(%s) = %s = %s에서 C = %s. 극솟값은 f(%s) = %s." % (
                    facs(3, [p0, q0]), nn(p0), nn(q0), pstr(f0), nn(p0), lc((ev(f0, p0), ""), (1, "C")), nn(M), nn(f[0]), nn(q0), nn(ans)),
                topic="도함수와 극값", level="중상")


def q12(r):
    while True:
        a0 = r.choice([x for x in range(-4, 5) if x != 0]); b0 = r.randint(-4, 4); c0 = r.choice([x for x in range(-5, 6) if x != 0])
        t = r.choice([1, 2, -1, 3, -2])
        if a0 != c0:
            break
    f = P(a0, 1); g = P(c0, b0, 1)
    S = add(f, g); Pr = mul(f, g)
    dS, dP = der(S), der(Pr)
    # 검산: 합이 S, 곱이 Pr 인 두 다항식은 {f, g} 뿐 (T^2 − S·T + Pr = (T − f)(T − g))
    T_ = sp.Symbol("T")
    fac = sp.factor(T_ ** 2 - sx(S) * T_ + sx(Pr))
    assert sp.expand(fac - (T_ - sx(f)) * (T_ - sx(g))) == 0
    assert ev(S, 0) == a0 + c0 and ev(Pr, 0) == a0 * c0
    askg = r.random() < 0.6
    ans = int(ev(g, t) if askg else ev(g, t) - ev(f, t))
    ch, a = mc(r, ans, [int(ev(f, t)), int(ev(S, t)), int(ev(g, t) - c0), -ans, int(ev(g, t) if not askg else ev(g, t) - ev(f, t)), ans + 2, ans - 3, int(ev(Pr, t))])
    return dict(type="mc", prompt="두 다항함수 f(x), g(x)가 %s{f(x) + g(x)} = %s, %s{f(x)g(x)} = %s 만족시키고 f(0) = %s, g(0) = %s일 때, %s의 값은?" % (
        DX, pstr(dS), DX, jo(pstr(dP), "를", "을"), nn(a0), nn(c0), ("g(%s)" % nn(t)) if askg else ("g(%s) − f(%s)" % (nn(t), nn(t)))), choices=ch, answer=a,
        why="적분하면 f(x) + g(x) = %s + C₁, f(x)g(x) = %s + C₂. x = 0을 대입하면 C₁ = %s, C₂ = %s. f(x)g(x) = %s = (%s)(%s)이고 f(0) = %s, g(0) = %s이므로 f(x) = %s, g(x) = %s. 구하는 값은 %s." % (
            pstr(P(0, *S[1:])), pstr(P(0, *Pr[1:])), nn(a0 + c0), nn(a0 * c0), pstr(Pr), pstr(f), pstr(g), nn(a0), nn(c0), pstr(f), pstr(g), nn(ans)),
        topic="합과 곱의 도함수가 주어진 두 함수", level="상")


def s13(r):
    while True:
        p0 = r.choice([1, 2, -1, -2, 3]); c = r.randint(-5, 8)
        f = P(c, 0, -3 * p0, 2)
        if ev(f, p0) != 0:
            break
    assert p0 in [e[0] for e in extrema(f)] and der(f) == P(0, -6 * p0, 6)
    ans = ev(f, p0)
    return dict(type="short", prompt="함수 f(x)에 대하여 f'(x) = 6x^2 + ax이고 f(0) = %s이다. f(x)가 x = %s에서 극값을 가질 때, f(%s)의 값을 구하시오. (단, a는 상수이다.)" % (nn(c), nn(p0), nn(p0)),
                answer=plain(ans), accept=acc(ans),
                why="f'(%s) = 0에서 %s = 0, a = %s. f(x) = %s + C이고 f(0) = %s에서 C = %s. f(%s) = %s." % (
                    nn(p0), lc((6 * p0 * p0, ""), (p0, "a")), nn(-6 * p0), pstr(P(0, 0, -3 * p0, 2)), nn(c), nn(c), nn(p0), nn(ans)),
                topic="극값 조건과 부정적분", level="중")


def s14(r):
    while True:
        Fc = P(0, r.randint(-5, 5), r.choice([x for x in range(-4, 5) if x != 0]), r.choice([1, 2, -1])); k = r.choice([1, -1, 2, -2]); v = r.randint(-6, 9)
        t = r.choice([x for x in (0, 1, 2, -1, 3) if x != k])
        C = v - ev(Fc, k)
        if C != 0 and Fc[1] != 0:
            break
    fc = der(Fc); chk(Fc, fc)
    f = add(Fc, P(C))
    prompt = "함수 f(x)에 대하여 f'(x) = %s이고 f(%s) = %s일 때, f(x)를 구하고 f(%s)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (pstr(fc), nn(k), nn(v), nn(t))
    model = "f(x) = ∫ (%s) dx = %s + C (C는 적분상수).\nf(%s) = %s이므로 %s.\n따라서 f(x) = %s이고 f(%s) = %s." % (
        pstr(fc), pstr(Fc), nn(k), nn(v), eqc(ev(Fc, k), v, C), pstr(f), nn(t), nn(ev(f, t)))
    return dict(type="essay", prompt=prompt, answer="f(x) = %s, f(%s) = %s" % (pa(f), plain(t), plain(ev(f, t))), model=model, h=44,
                keyPoints=["f(x) = %s + C" % pstr(Fc), "C = %s" % nn(C), "f(x) = %s" % pstr(f), "f(%s) = %s" % (nn(t), nn(ev(f, t)))],
                rubric=[{"text": "f(x) = %s + C" % pstr(Fc), "points": 3}, {"text": "f(%s) = %s에서 C = %s" % (nn(k), nn(v), nn(C)), "points": 2},
                        {"text": "f(x) = %s" % pstr(f), "points": 1}, {"text": "f(%s) = %s" % (nn(t), nn(ev(f, t))), "points": 2}],
                topic="도함수와 함숫값으로 함수 구하기", level="중")


def s15(r):
    A, B, v, t, f = xf(r)
    g = P(0, 0, B, A)
    gs = pstr(sc(g, -1)); dg = pstr(sc(der(g), -1))
    sgn = lambda s_: ("− " + s_[1:]) if s_[0] == "−" else ("+ " + s_)
    prompt = ("다항함수 f(x)의 한 부정적분을 F(x)라 할 때, F(x) = xf(x) %s가 성립한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) f'(x)를 구하시오.\n(2) f(1) = %s일 때, f(x)를 구하시오."
              % (sgn(gs), nn(v)))
    model = ("(1) F'(x) = f(x)이므로 양변을 x에 대하여 미분하면 f(x) = f(x) + xf'(x) %s.\n따라서 xf'(x) = %s이고 f(x)는 다항함수이므로 f'(x) = %s.\n"
             "(2) f(x) = ∫ (%s) dx = %s + C. f(1) = %s이므로 %s.\n따라서 f(x) = %s."
             % (sgn(dg), pstr(der(g)), pstr(der(f)), pstr(der(f)), pstr(P(0, f[1], f[2])), nn(v), eqc(f[1] + f[2], v, f[0]), pstr(f)))
    return dict(type="essay", prompt=prompt, answer="(1) f'(x) = %s (2) f(x) = %s" % (pa(der(f)), pa(f)), model=model, h=54,
                keyPoints=["양변을 미분", "xf'(x) = %s" % pstr(der(g)), "f'(x) = %s" % pstr(der(f)), "f(x) = %s" % pstr(f)],
                rubric=[{"text": "(1) 양변을 미분하여 f(x) = f(x) + xf'(x) %s" % sgn(dg), "points": 3}, {"text": "(1) f'(x) = %s" % pstr(der(f)), "points": 2},
                        {"text": "(2) f(x) = %s + C" % pstr(P(0, f[1], f[2])), "points": 2}, {"text": "(2) C = %s" % nn(f[0]), "points": 2}, {"text": "(2) f(x) = %s" % pstr(f), "points": 1}],
                topic="F(x) = xf(x) − … 꼴", level="상")


def s16(r):
    while True:
        p0 = r.choice([1, 2, -1]); x0 = p0 - r.choice([1, 2]); c = r.randint(-4, 6)
        g1 = P(r.randint(-4, 4), r.choice([2, 4, -2, 6]))                       # x < p0 에서 f'(x)
        g2 = P(r.randint(-5, 5), 0, r.choice([3, -3, 6])) if r.random() < 0.5 else P(r.randint(-5, 5), r.choice([2, -2, 4, -4]))   # x > p0 에서 f'(x)
        t = p0 + r.choice([1, 2])
        if g1[0] != 0 and g2[0] != 0 and g1 != g2:
            F1 = integ(g1); C1 = c - ev(F1, x0); F1 = add(F1, P(C1))
            F2 = integ(g2); C2 = ev(F1, p0) - ev(F2, p0); F2 = add(F2, P(C2))
            if C1 != 0 and C2 != 0 and all(F(x).denominator == 1 for x in F1 + F2):
                break
    assert der(F1) == g1 and der(F2) == g2 and ev(F1, x0) == c and ev(F1, p0) == ev(F2, p0)
    assert sp.limit(sx(F1), SX, p0, "-") == sp.limit(sx(F2), SX, p0, "+")
    ans = ev(F2, t)
    prompt = ("모든 실수 x에서 연속인 함수 f(x)의 도함수가 x < %s일 때 f'(x) = %s, x > %s일 때 f'(x) = %s이고 f(%s) = %s이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) x < %s일 때의 f(x)를 구하시오.\n(2) x ≥ %s일 때의 f(x)를 구하고, f(%s)의 값을 구하시오." % (nn(p0), pstr(g1), nn(p0), pstr(g2), nn(x0), nn(c), nn(p0), nn(p0), nn(t)))
    I1, I2 = P(0, *integ(g1)[1:]), P(0, *integ(g2)[1:])
    model = ("(1) x < %s일 때 f(x) = ∫ (%s) dx = %s + C₁. f(%s) = %s이므로 %sC₁ = %s. 따라서 f(x) = %s.\n"
             "(2) x > %s일 때 f(x) = ∫ (%s) dx = %s + C₂. f(x)가 x = %s에서 연속이므로 lim(x→%s−) f(x) = lim(x→%s+) f(x), 즉 %s = %s에서 C₂ = %s.\n"
             "따라서 x ≥ %s일 때 f(x) = %s이고 f(%s) = %s."
             % (nn(p0), pstr(g1), pstr(I1), nn(x0), nn(c), ("%s = %s, " % (lc((ev(I1, x0), ""), (1, "C₁")), nn(c))) if ev(I1, x0) != 0 else "", nn(C1), pstr(F1),
                nn(p0), pstr(g2), pstr(I2), nn(p0), nn(p0), nn(p0), nn(ev(F1, p0)), lc((ev(I2, p0), ""), (1, "C₂")), nn(C2), nn(p0), pstr(F2), nn(t), nn(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) f(x) = %s (2) f(x) = %s, f(%s) = %s" % (pa(F1), pa(F2), plain(t), plain(ans)), model=model, h=60,
                keyPoints=["x < %s: f(x) = %s" % (nn(p0), pstr(F1)), "x = %s에서 연속" % nn(p0), "x ≥ %s: f(x) = %s" % (nn(p0), pstr(F2)), "f(%s) = %s" % (nn(t), nn(ans))],
                rubric=[{"text": "(1) f(x) = %s + C₁" % pstr(I1), "points": 2}, {"text": "(1) f(%s) = %s에서 C₁ = %s, f(x) = %s" % (nn(x0), nn(c), nn(C1), pstr(F1)), "points": 3},
                        {"text": "(2) x > %s에서 f(x) = %s + C₂" % (nn(p0), pstr(I2)), "points": 2},
                        {"text": "(2) x = %s에서 연속임을 이용하여 C₂ = %s" % (nn(p0), nn(C2)), "points": 4},
                        {"text": "(2) f(x) = %s, f(%s) = %s" % (pstr(F2), nn(t), nn(ans)), "points": 3}],
                topic="구간별로 주어진 도함수와 연속", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
