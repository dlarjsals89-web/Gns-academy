#!/usr/bin/env python3
"""미적1-04 「접선의 방정식과 평균값 정리」(c1-tan) ③ 응용·심화 — 학교 시험형 20회분 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위: 접선의 방정식(곡선 위의 점·기울기·곡선 밖의 점·공통접선), 롤의 정리, 평균값 정리. 증가·감소·극값·최대최소는 다음 단원이므로 쓰지 않는다.
정답은 Fraction 으로 계산하고 tang() 의 중근 검산, sympy 풀이, 전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *

META = dict(unit="c1-tan", tag="미적1-04", title="접선의 방정식과 평균값 정리", grade="미적분1")
MVT = mvt_list()


def cubic(r, lead=(1, 1, -1, 2)):
    while True:
        f = P(r.randint(-4, 4), r.randint(-4, 4), r.choice([-3, -2, -1, 0, 1, 2, 3]), r.choice(lead))
        if 2 <= sum(1 for c in f if c != 0) <= 3:
            return f


def quadr(r):
    return P(r.randint(-4, 4), r.randint(-5, 5), r.choice([1, 1, -1, 2]))


def ms(m, t):
    """m(x − t) 표기"""
    return "%s(%s)" % ("" if m == 1 else "−" if m == -1 else nn(m), lin("x", t))


def q1(r):
    while True:
        f = cubic(r); t = r.choice([-2, -1, 1, 2])
        m, n = tang(f, t)
        if m != 0 and n != 0 and m + n != 0 and m != n:
            break
    y0 = ev(f, t); ans = int(m + n)
    ch, a = mc(r, ans, [int(m - n), int(m + y0), int(m + y0 + m * t), int(n - m), -ans, int(m)])
    return dict(type="mc", prompt="곡선 y = %s 위의 점 (%s, %s)에서의 접선의 방정식을 y = mx + n이라 할 때, m + n의 값은? (단, m, n은 상수이다.)" % (pstr(f), nn(t), nn(y0)),
                choices=ch, answer=a, why="y' = %s이므로 m = %s. %s = %s에서 n = %s. m + n = %s." % (pstr(der(f)), nn(m), lin("y", y0), ms(m, t), nn(n), nn(ans)),
                topic="접선의 방정식", level="하")


def q2(r):
    while True:
        f = quadr(r); t = r.choice([-3, -2, -1, 1, 2, 3])
        m, n = tang(f, t)
        if m != 0 and n != 0 and n != f[0]:
            break
    assert sp.solve(sp.diff(sx(f), SX) - int(m), SX) == [t]
    ch, a = mc(r, int(n), [int(ev(f, t)), int(ev(f, t) + m * t), int(-n), int(f[0]), int(n + m), int(t)])
    return dict(type="mc", prompt="곡선 y = %s에 접하고 기울기가 %s인 직선의 y절편은?" % (pstr(f), nn(m)), choices=ch, answer=a,
                why="y' = %s = %s에서 x = %s, 접점은 (%s, %s). 접선은 %s = %s, 즉 y = %s이므로 y절편은 %s." % (pstr(der(f)), nn(m), nn(t), nn(t), nn(ev(f, t)), lin("y", ev(f, t)), ms(m, t), line_s(m, n), nn(n)),
                topic="기울기가 주어진 접선", level="하")


def q3(r):
    while True:
        f = quadr(r) if r.random() < 0.5 else cubic(r, (1, -1)); t = r.choice([-2, -1, 1, 2])
        m, n = tang(f, t)
        if abs(m) <= 9 and (m not in (0, 1, -1) or (m != 0 and r.random() < 0.3)):
            y0 = ev(f, t); ans = y0 + F(t) / m
            if ans != y0 and ans != n:
                break
    assert (-1 / m) * (0 - t) + y0 == ans and (-1 / m) * m == -1
    ch, a = mc(r, ans, [n, y0 - F(t) / m, y0 + t * m, y0 - t * m, -ans, y0])
    return dict(type="mc", prompt="곡선 y = %s 위의 점 (%s, %s 지나고 이 점에서의 접선에 수직인 직선의 y절편은?" % (pstr(f), nn(t), jo(nn(y0) + ")", "를", "을").replace(")를", ")를").replace(")을", ")을") if False else nn(y0) + ")" + jo(nn(y0), "를", "을")[len(nn(y0)):]), choices=ch, answer=a,
                why="접선의 기울기가 f'(%s) = %s이므로 수직인 직선의 기울기는 %s. 직선 %s = %s의 y절편은 %s." % (nn(t), nn(m), nn(-1 / m), lin("y", y0), ms(-1 / m, t), nn(ans)),
                topic="접선에 수직인 직선", level="중하")


def q4(r):
    while True:
        t = r.choice([-2, -1, 1, 2]); A = r.randint(-5, 5); B = r.randint(-5, 5)
        f = P(B, A, 0, 1)
        m, n = tang(f, t); c = ev(f, t)
        if A != 0 and B != 0 and A + B != 0 and A + B != A * B:
            break
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([3 * t * t + a_ - int(m), t ** 3 + a_ * t + b_ - int(c)], [a_, b_])
    assert sol[a_] == A and sol[b_] == B
    ans = A + B
    ch, a = mc(r, ans, [A - B, B - A, A * B, -ans, A, B, int(m + c)])
    return dict(type="mc", prompt="곡선 y = x^3 + ax + b 위의 점 (%s, %s)에서의 접선의 기울기가 %s일 때, a + b의 값은? (단, a, b는 상수이다.)" % (nn(t), nn(c), nn(m)), choices=ch, answer=a,
                why="y' = 3x^2 + a이므로 %s = %s에서 a = %s. 점 (%s, %s 지나므로 %s = %s에서 b = %s. a + b = %s." % (lc((3 * t * t, ""), (1, "a")), nn(m), nn(A), nn(t), nn(c) + ")" + jo(nn(c), "를", "을")[len(nn(c)):], lc((t ** 3 + A * t, ""), (1, "b")), nn(c), nn(B), nn(ans)),
                topic="접선과 미정계수", level="중하")


def q5(r):
    if r.random() < 0.5:
        while True:
            f = quadr(r); a0 = r.randint(-3, 3); b0 = a0 + r.choice([1, 2, 3, 4, 5])
            if f[1] != 0:
                break
        S = (ev(f, b0) - ev(f, a0)) / (b0 - a0); c = F(a0 + b0, 2)
        assert ev(der(f), c) == S
        kind = "평균값 정리"
        why = "[[f(%s) − f(%s)/%s − %s]] = %s이고 f'(x) = %s이므로 f'(c) = %s에서 c = %s." % (nn(b0), nn(a0), nn(b0), num(a0), nn(S), pstr(der(f)), nn(S), nn(c))
    else:
        k = r.choice([1, 2, -1, -2]); c0 = r.randint(-4, 4)
        f = P(c0, 0, -3 * k, 1)
        a0, b0 = sorted([0, 3 * k]); c = F(2 * k)
        assert ev(f, a0) == ev(f, b0) and [x for x in rat_roots(der(f)) if a0 < x < b0] == [c]
        kind = "롤의 정리"
        why = "f(%s) = f(%s) = %s이고 f'(x) = %s = %s이므로 열린구간 (%s, %s)에서 f'(c) = 0인 c = %s." % (nn(a0), nn(b0), nn(c0), pstr(der(f)), "3x(%s)" % lin("x", 2 * k), nn(a0), nn(b0), nn(c))
    ch, a = mc(r, c, [F(a0 + b0, 2) + 1, c + F(1, 2), c - F(1, 2), c - 1, F(b0), -c, c + 1, c + 2, c - 2])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 닫힌구간 [%s, %s]에서 %s를 만족시키는 실수 c의 값은?" % (pstr(f), nn(a0), nn(b0), kind), choices=ch, answer=a, why=why,
                topic=kind, level="중하")


def q6(r):
    while True:
        t = r.choice([1, 2, -1, -2, 3]); c = r.randint(-9, 9)
        h = c - 2 * t ** 3
        if abs(h) <= 60 and c != 0:
            break
    f = P(c, 0, 0, 1)
    m, n = tang(f, t)
    assert n == h and [u for u in range(-12, 13) if tang(f, u)[1] == h] == [t]
    slope = r.random() < 0.6
    ans = int(m) if slope else int(ev(f, t))
    ch, a = mc(r, ans, [int(ev(f, t)) if slope else int(m), 3 * t, t * t, -ans, int(m) + 3, ans + c, 2 * t ** 3])
    pt = "원점" if h == 0 else "점 (0, %s)" % nn(h)
    return dict(type="mc", prompt="%s에서 곡선 y = %s에 그은 접선의 %s?" % (pt, pstr(f), "기울기는" if slope else "접점의 y좌표는"), choices=ch, answer=a,
                why="접점을 (t, %s)이라 하면 접선은 y = 3t^2(x − t) + %s. 이 직선이 %s 지나므로 %s = −2t^3 %s %d, t = %s. 따라서 기울기는 %s, 접점은 (%s, %s)." % (
                    pstr(f, "t"), pstr(f, "t"), "원점을" if h == 0 else pt + jo(nn(h), "를", "을")[len(nn(h)):], nn(h), "+" if c > 0 else "−", abs(c), nn(t), nn(m), nn(t), nn(ev(f, t))),
                topic="곡선 밖의 점에서 그은 접선", level="중")


def q7(r):
    while True:
        b, c, d = r.randint(-3, 3), r.randint(-4, 4), r.randint(-4, 4)
        t = r.choice([-2, -1, 1, 2])
        f = P(d, c, b, 1); s = -2 * t - b
        if s != t and s != 0 and (b != 0 or c != 0):
            break
    m, n = tang(f, t)
    diff = add(f, sc(P(n, m), -1))
    assert diff == mul(mul(P(-t, 1), P(-t, 1)), P(-s, 1)) and ev(f, s) == m * s + n
    ch, a = mc(r, s, [-s, t, -2 * t, 2 * t + b, -t - b, s + 1, s - 1, -2 * t + b])
    return dict(type="mc", prompt="곡선 y = %s 위의 점 (%s, %s)에서의 접선이 이 곡선과 다시 만나는 점의 x좌표는?" % (pstr(f), nn(t), nn(ev(f, t))), choices=ch, answer=a,
                why="접선은 y = %s. %s = %s에서 %s = 0이므로 다시 만나는 점의 x좌표는 %s." % (line_s(m, n), pstr(f), line_s(m, n), fac2(t, s), nn(s)),
                topic="접선과 곡선의 교점", level="중")


def two_tan(r):
    """f'(x) = m 인 x 가 t1, t2 (정수)인 삼차함수 x^3 + bx^2 + cx + d 와 두 접선 y = mx + k1, y = mx + k2"""
    while True:
        t1, t2 = sorted(r.sample(range(-3, 4), 2))
        if (t1 + t2) % 2:
            continue
        m = r.choice([x for x in range(-6, 10) if x != 0]); d = r.randint(-3, 3)
        f = P(d, 3 * t1 * t2 + m, F(-3 * (t1 + t2), 2), 1)
        k1, k2 = tang(f, t1)[1], tang(f, t2)[1]
        if abs(f[1]) <= 12 and k1 != k2 and k1 * k2 != 0:
            assert tang(f, t1)[0] == m == tang(f, t2)[0]
            assert sorted(sp.solve(sp.diff(sx(f), SX) - m, SX)) == [t1, t2]
            return f, m, t1, t2, k1, k2


def q8(r):
    while True:
        f, m, t1, t2, k1, k2 = two_tan(r)
        if k1 + k2 != 0 and k1 + k2 != k1 * k2:
            break
    ans = int(k1 + k2)
    ch, a = mc(r, ans, [int(k1), int(k2), int(k1 - k2), int(k2 - k1), -ans, int(2 * f[0] + m), ans + 2])
    return dict(type="mc", prompt="직선 y = %s + k가 곡선 y = %s에 접하도록 하는 모든 실수 k의 값의 합은?" % (pstr(P(0, m)), pstr(f)), choices=ch, answer=a,
                why="y' = %s = %s에서 x = %s 또는 x = %s. 접점 (%s, %s), (%s, %s)에서의 접선은 y = %s, y = %s이므로 k = %s 또는 k = %s. 합은 %s." % (
                    pstr(der(f)), nn(m), nn(t1), nn(t2), nn(t1), nn(ev(f, t1)), nn(t2), nn(ev(f, t2)), line_s(m, k1), line_s(m, k2), nn(k1), nn(k2), nn(ans)),
                topic="접할 조건", level="중")


def q9(r):
    while True:
        f, a0, b0, cs = r.choice(MVT)
        if b0 - a0 >= 2 and cs[0] != 0:
            break
    c = cs[0]; S = (ev(f, b0) - ev(f, a0)) / (b0 - a0)
    g = add(der(f), P(-S))
    assert ev(g, c) == 0 and [x for x in rat_roots(g) if a0 < x < b0] == [c]
    ask = r.random() < 0.5
    ans = c if ask else S + c
    ch, a = mc(r, ans, [F(a0 + b0, 2) if ask else S + F(a0 + b0, 2), -ans, ans + F(1, 3), ans - F(1, 3), ans + 1, ans - 1, ans + F(2, 3), S if not ask else c + 2])
    others = [x for x in rat_roots(g) if x != c]
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 닫힌구간 [%s, %s]에서 평균값 정리를 만족시키는 실수 c의 값을 α라 할 때, %s의 값은?" % (pstr(f), nn(a0), nn(b0), "α" if ask else "α + f'(α)"),
                choices=ch, answer=a, why="[[f(%s) − f(%s)/%s − %s]] = %s. f'(c) = %s = %s에서 %s = 0%s. %s < c < %s이므로 α = %s%s." % (
                    nn(b0), nn(a0), nn(b0), num(a0), nn(S), pstr(der(f), "c"), nn(S), pstr(g, "c"), (", c = %s 또는 c = %s" % (nn(min(c, others[0])), nn(max(c, others[0])))) if others else "",
                    nn(a0), nn(b0), nn(c), "" if ask else ", f'(α) = %s이므로 α + f'(α) = %s" % (nn(S), nn(ans))),
                topic="평균값 정리", level="중상")


def q10(r):
    while True:
        t = r.choice([-2, -1, 1, 2, 3])
        cc = r.choice([1, 1, 2, -1])
        B = 3 * t * t - 2 * cc * t; A = cc * t * t + B * t - t ** 3
        if A != 0 and B != 0 and A + B != 0:
            break
    f, g = P(A, 0, 0, 1), P(0, B, cc)
    assert tang(f, t) == tang(g, t)
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([3 * t * t - 2 * cc * t - b_, t ** 3 + a_ - cc * t * t - b_ * t], [a_, b_])
    assert sol[a_] == A and sol[b_] == B
    ans = A + B
    ch, a = mc(r, ans, [A - B, B - A, A, B, -ans, A * B, ans + t])
    return dict(type="mc", prompt="두 곡선 y = x^3 + a, y = %s + bx가 x = %s인 점에서 만나고, 이 점에서 공통인 접선을 가질 때, a + b의 값은? (단, a, b는 상수이다.)" % (pstr(P(0, 0, cc)), nn(t)), choices=ch, answer=a,
                why="x = %s에서 기울기가 같으므로 %s = %s, b = %s. 함숫값이 같으므로 %s = %s에서 a = %s. a + b = %s." % (
                    nn(t), nn(3 * t * t), lc((2 * cc * t, ""), (1, "b")), nn(B), lc((t ** 3, ""), (1, "a")), nn(cc * t * t + B * t), nn(A), nn(ans)),
                topic="두 곡선의 공통접선", level="중상")


def q11(r):
    while True:
        f = P(r.randint(1, 6), 0, r.choice([1, 1, 2, -1])) if r.random() < 0.6 else P(r.randint(-5, 5), 0, 0, 1)
        t = r.choice([-2, -1, 1, 2, 3])
        m, n = tang(f, t)
        if m != 0 and n != 0:
            xi = -n / m
            area = abs(xi * n) / 2
            if area.denominator <= 12 and area.numerator <= 200:
                break
    assert m * xi + n == 0
    ch, a = mc(r, area, [area * 2, area / 2, abs(n * n / m), abs(xi * n) + 1, area + F(1, 2), area + 1, area - F(1, 2)], lo=0)
    return dict(type="mc", prompt="곡선 y = %s 위의 점 (%s, %s)에서의 접선과 x축, y축으로 둘러싸인 삼각형의 넓이는?" % (pstr(f), nn(t), nn(ev(f, t))), choices=ch, answer=a,
                why="접선은 y = %s이고 x절편은 %s, y절편은 %s이다. 넓이는 [[1/2]] × %s × %s = %s." % (line_s(m, n), nn(xi), nn(n), nn(abs(xi)), nn(abs(n)), nn(area)),
                topic="접선과 좌표축으로 둘러싸인 넓이", level="중상")


def q12(r):
    c = F(r.choice([1, 2, 3, F(1, 2), F(1, 3), F(1, 4), 4])); d = r.randint(-3, 3); a0 = r.choice([1, 2, 3, -1, -2, 4])
    ans = d - 1 / (4 * c)
    # 검산: 기울기 m 인 접선 y = mx + d − m^2/(4c) 가 (a0, k) 를 지남 → m^2 − 4c·a0·m + 4c(k − d) = 0, 두 근의 곱 = −1
    M_ = sp.Symbol("m"); cs = sp.Rational(c.numerator, c.denominator); ks = sp.Rational(ans.numerator, ans.denominator)
    roots = sp.solve(M_ * a0 + d - M_ ** 2 / (4 * cs) - ks, M_)
    assert len(roots) == 2 and sp.simplify(roots[0] * roots[1]) == -1
    for mm in roots:                       # 실제로 접하는지(판별식 0)
        assert sp.simplify(sp.discriminant(cs * SX ** 2 + d - (mm * SX + ks - mm * a0), SX)) == 0
    f = P(d, 0, c)
    kd = "k" if d == 0 else "k %s %d" % ("−" if d > 0 else "+", abs(d))
    cf = lambda v: "" if v == 1 else nn(v)
    ch, a = mc(r, ans, [d + 1 / (4 * c), d - 1 / (2 * c), d - c / 4, d - 1 / c, F(d) - 1, d - F(1, 4) if c != 1 else d - F(1, 2), d + 1 / (2 * c)])
    return dict(type="mc", prompt="점 (%s, k)에서 곡선 y = %s에 그은 두 접선이 서로 수직일 때, k의 값은?" % (nn(a0), pstr(f)), choices=ch, answer=a,
                why="접점의 x좌표를 t라 하면 접선의 기울기는 %st이고, 접선 y = %st(x − t) + %s 점 (%s, k)를 지나므로 %s = 0 … ①. ①의 두 근 t₁, t₂에 대하여 두 접선의 기울기의 곱은 %st₁t₂ = −1이고, 근과 계수의 관계에서 t₁t₂ = %s이므로 %s = −1. 따라서 k = %s." % (
                    cf(2 * c), cf(2 * c), jo(pstr(f, "t"), "가", "이"), nn(a0), pstr(P(0, -2 * c * a0, c), "t") + " + " + kd, cf(4 * c * c), ("[[%s/%s]]" % (kd, nn(c)) if c.denominator == 1 and c != 1 else kd if c == 1 else "%s(%s)" % (cf(1 / c), kd) if d != 0 else "%sk" % cf(1 / c)),
                    (kd if 4 * c == 1 else "%s(%s)" % (cf(4 * c), kd) if d != 0 else "%sk" % cf(4 * c)), nn(ans)),
                topic="서로 수직인 두 접선", level="상")


def s13(r):
    while True:
        f = quadr(r); a0 = r.randint(-3, 2); b0 = a0 + r.choice([2, 4])
        c = F(a0 + b0, 2)
        m, n = tang(f, c)
        if m != 0 and n != 0 and f[2] == 1 or (m != 0 and n != 0 and r.random() < 0.3):
            break
    S = (ev(f, b0) - ev(f, a0)) / (b0 - a0)
    assert S == m and sp.solve(sp.diff(sx(f), SX) - int(S), SX) == [sp.Integer(int(c))]
    return dict(type="short", prompt="곡선 y = %s 위의 두 점 A(%s, %s), B(%s, %s)에 대하여 직선 AB와 평행하고 이 곡선에 접하는 직선의 y절편을 구하시오." % (pstr(f), nn(a0), nn(ev(f, a0)), nn(b0), nn(ev(f, b0))),
                answer=plain(n), accept=acc(n),
                why="직선 AB의 기울기는 [[%s − %s/%s − %s]] = %s. y' = %s = %s에서 x = %s, 접점은 (%s, %s). 접선은 y = %s이므로 y절편은 %s." % (
                    nn(ev(f, b0)), num(ev(f, a0)), nn(b0), num(a0), nn(S), pstr(der(f)), nn(S), nn(c), nn(c), nn(ev(f, c)), line_s(m, n), nn(n)),
                topic="평균값 정리와 접선", level="중")


def s14(r):
    f, m, t1, t2, k1, k2 = two_tan(r)
    prompt = "곡선 y = %s에 접하고 기울기가 %s인 직선의 방정식을 모두 구하시오. (풀이 과정을 쓰시오.)" % (pstr(f), nn(m))
    l1, l2 = line_s(m, k1), line_s(m, k2)
    model = ("f(x) = %s 하면 f'(x) = %s.\nf'(x) = %s에서 %s = 0, x = %s 또는 x = %s.\n접점은 (%s, %s), (%s, %s)이므로 접선의 방정식은 %s = %s, %s = %s.\n따라서 y = %s, y = %s."
             % (jo(pstr(f), "라", "이라"), pstr(der(f)), nn(m), pstr(add(der(f), P(-m))), nn(t1), nn(t2), nn(t1), nn(ev(f, t1)), nn(t2), nn(ev(f, t2)),
                lin("y", ev(f, t1)), ms(m, t1), lin("y", ev(f, t2)), ms(m, t2), l1, l2))
    return dict(type="essay", prompt=prompt, answer="y = %s, y = %s" % (pa(P(k1, m)), pa(P(k2, m))), model=model, h=46,
                keyPoints=["f'(x) = %s" % nn(m), "x = %s, %s" % (nn(t1), nn(t2)), "y = %s" % l1, "y = %s" % l2],
                rubric=[{"text": "f'(x) = %s" % pstr(der(f)), "points": 1}, {"text": "f'(x) = %s에서 접점의 x좌표 %s, %s" % (nn(m), nn(t1), nn(t2)), "points": 3},
                        {"text": "y = %s" % l1, "points": 2}, {"text": "y = %s" % l2, "points": 2}],
                topic="기울기가 주어진 접선", level="중상")


def s15(r):
    while True:
        t1, t2 = sorted(r.sample(range(-4, 5), 2))
        c = r.randint(-3, 4)
        if (t1 + t2) % 2 == 0 and t1 * t2 != 0 and t1 + t2 != 0:
            break
    p0 = (t1 + t2) // 2; q0 = c + t1 * t2
    f = P(c, 0, 1)
    (m1, n1), (m2, n2) = tang(f, t1), tang(f, t2)
    assert m1 * p0 + n1 == q0 == m2 * p0 + n2
    assert [t for t in range(-20, 21) if tang(f, t)[0] * p0 + tang(f, t)[1] == q0] == [t1, t2]
    eq = pstr(mul(P(-t1, 1), P(-t2, 1)), "t")
    prompt = ("점 P(%s, %s)에서 곡선 y = %s에 그은 두 접선에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 두 접점의 x좌표를 모두 구하시오.\n(2) 두 접선의 방정식을 구하시오."
              % (nn(p0), nn(q0), pstr(f)))
    model = ("(1) 접점의 좌표를 (t, %s)이라 하면 y' = 2x이므로 접선의 방정식은 y = 2t(x − t) + %s, 즉 y = 2tx %s.\n"
             "이 직선이 점 P(%s, %s 지나므로 %s = %s, 정리하면 %s = 0. 따라서 t = %s 또는 t = %s.\n"
             "(2) t = %s일 때 y = %s, t = %s일 때 y = %s."
             % (pstr(f, "t"), pstr(f, "t"), "− " + pstr(P(c, 0, -1), "t")[1:], nn(p0), nn(q0) + ")" + jo(nn(q0), "를", "을")[len(nn(q0)):], nn(q0), pstr(P(c, 2 * p0, -1), "t"), eq, nn(t1), nn(t2),
                nn(t1), line_s(m1, n1), nn(t2), line_s(m2, n2)))
    assert ev(P(c, 2 * p0, -1), t1) == q0 and add(P(c - q0, 2 * p0, -1), mul(P(-t1, 1), P(-t2, 1))) == [0, 0, 0]
    return dict(type="essay", prompt=prompt, answer="(1) %s, %s (2) y = %s, y = %s" % (plain(t1), plain(t2), pa(P(n1, m1)), pa(P(n2, m2))), model=model, h=54,
                keyPoints=["접선 y = 2tx − t^2 + …", "%s = 0" % eq, "t = %s, %s" % (nn(t1), nn(t2)), "두 접선"],
                rubric=[{"text": "(1) 접점의 x좌표를 t로 놓고 접선의 방정식을 세움", "points": 3}, {"text": "(1) 점 P의 좌표를 대입하여 %s = 0" % eq, "points": 2},
                        {"text": "(1) t = %s, %s" % (nn(t1), nn(t2)), "points": 1}, {"text": "(2) y = %s" % line_s(m1, n1), "points": 2}, {"text": "(2) y = %s" % line_s(m2, n2), "points": 2}],
                topic="곡선 밖의 점에서 그은 접선", level="상")


def s16(r):
    while True:
        f = quadr(r); a0 = r.randint(-2, 2); b0 = a0 + r.choice([2, 3, 4])
        if f[1] != 0:
            break
    S = (ev(f, b0) - ev(f, a0)) / (b0 - a0); c = F(a0 + b0, 2)
    assert ev(der(f), c) == S
    a1 = r.randint(-1, 3); b1 = a1 + r.choice([2, 3, 4, 5]); v = r.randint(-4, 6); M = r.choice([2, 3, 4, 5])
    best = v + M * (b1 - a1)
    # 검산: g(x) = M(x − a1) + v 는 조건을 만족시키고 g(b1) = best. 조건을 만족시키는 다른 이차함수들은 g(b1) ≤ best
    for mm in (M, M - 1, M - F(5, 2), 0, -3):
        assert v + mm * (b1 - a1) <= best
    prompt = ("평균값 정리에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 함수 f(x) = %s에 대하여 닫힌구간 [%s, %s]에서 평균값 정리를 만족시키는 실수 c의 값을 구하시오.\n"
              "(2) 모든 실수 x에서 미분가능한 함수 g(x)가 g(%s) = %s이고 모든 실수 x에 대하여 g'(x) ≤ %s 만족시킬 때, g(%s)의 최댓값을 구하시오."
              % (pstr(f), nn(a0), nn(b0), nn(a1), nn(v), jo(str(M), "를", "을"), nn(b1)))
    model = ("(1) [[f(%s) − f(%s)/%s − %s]] = [[%s − %s/%d]] = %s. f'(x) = %s이므로 f'(c) = %s에서 c = %s.\n"
             "(2) g(x)는 닫힌구간 [%s, %s]에서 연속이고 열린구간 (%s, %s)에서 미분가능하므로 평균값 정리에 의하여 [[g(%s) − g(%s)/%s − %s]] = g'(c)인 c가 (%s, %s)에 존재한다.\n"
             "g'(c) ≤ %d이므로 [[g(%s) − %s/%d]] ≤ %d, g(%s) ≤ %s. g(x) = %s일 때 등호가 성립하므로 최댓값은 %s."
             % (nn(b0), nn(a0), nn(b0), num(a0), nn(ev(f, b0)), num(ev(f, a0)), b0 - a0, nn(S), pstr(der(f)), nn(S), nn(c),
                nn(a1), nn(b1), nn(a1), nn(b1), nn(b1), nn(a1), nn(b1), num(a1), nn(a1), nn(b1), M, nn(b1), num(v), b1 - a1, M, nn(b1), nn(best), pstr(P(v - M * a1, M)), nn(best)))
    assert ev(P(v - M * a1, M), a1) == v and ev(P(v - M * a1, M), b1) == best
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (plain(c), plain(best)), model=model, h=62,
                keyPoints=["평균변화율 %s" % nn(S), "c = %s" % nn(c), "[[g(%s) − g(%s)/%d]] = g'(c) ≤ %d" % (nn(b1), nn(a1), b1 - a1, M), "최댓값 %s" % nn(best)],
                rubric=[{"text": "(1) 평균변화율 %s" % nn(S), "points": 2}, {"text": "(1) f'(c) = %s에서 c = %s" % (nn(S), nn(c)), "points": 3},
                        {"text": "(2) 닫힌구간 [%s, %s]에서 평균값 정리를 적용: [[g(%s) − g(%s)/%d]] = g'(c)" % (nn(a1), nn(b1), nn(b1), nn(a1), b1 - a1), "points": 4},
                        {"text": "(2) g'(c) ≤ %d에서 g(%s) ≤ %s" % (M, nn(b1), nn(best)), "points": 3}, {"text": "(2) 최댓값 %s" % nn(best), "points": 2}],
                topic="평균값 정리의 활용", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
