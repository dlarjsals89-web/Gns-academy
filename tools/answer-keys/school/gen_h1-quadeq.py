#!/usr/bin/env python3
"""공수1-05 이차방정식(고등)(h1-quadeq) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 11)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from poly11 import *
import cmath

META = dict(unit="h1-quadeq", tag="공수1-05", title="이차방정식(고등)", grade="공통수학1")


def eq(a, b, c, v="x"):
    return pstr(Poly.from_coeffs([a, b, c]), (v,)) + " = 0"


def roots(a, b, c):
    d = cmath.sqrt(b * b - 4 * a * c)
    return (-b + d) / (2 * a), (-b - d) / (2 * a)


def rootstr(p, q, D):
    """p ± q√D (D<0이면 허수) — p, q 분수, D 제곱인수 없는 정수"""
    if D < 0:
        im = "i" if D == -1 else "√{%d}i" % (-D)
    else:
        im = "√{%d}" % D
    qs = "" if q == 1 else fs(q)
    if p == 0:
        return "±" + qs + im
    return num(p) + " ± " + qs + im


def sqfree(n):
    k, m = 1, abs(n)
    d = 2
    while d * d <= m:
        while m % (d * d) == 0:
            m //= d * d; k *= d
        d += 1
    return k, m * (1 if n > 0 else -1)


def _unused_qroots_str(a, b, c):
    """ax^2 + bx + c = 0 의 두 근 표기 (근의 공식)"""
    D = b * b - 4 * a * c
    p = F(-b, 2 * a)
    if D == 0:
        return num(p)
    k, m = sqfree(D)
    q = F(k, 2 * a)
    if abs(m) == 1 and m == 1:
        r1, r2 = p + q, p - q
        return "%s 또는 %s" % (num(min(r1, r2)), num(max(r1, r2)))
    return rootstr(p, abs(q), m)


# ------------------------------------------------------------------ 선택형
def imag(m, i_=True):
    """√m i 표기 (m 양의 정수)"""
    k, mm = sqfree(m)
    base = ("" if k == 1 else str(k)) + ("" if mm == 1 else "√{%d}" % mm)
    if not i_:
        return base or "1"
    return base + "i"


def q1(r):
    while True:
        p, m = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([1, 2, 3, 4, 5, 6, 8, 9])
        b, c = -2 * p, p * p + m
        ans = "%s ± %s" % (num(p), imag(m))
        for z in roots(1, b, c):
            assert abs(z.real - p) < 1e-9 and abs(abs(z.imag) - m ** 0.5) < 1e-9
        wrong = ["%s ± %s" % (num(-p), imag(m)), "%s ± %s" % (num(p), imag(m, False)), "%s ± %s" % (num(2 * p), imag(4 * m)), "%s ± %s" % (num(p), imag(c)),
                 "%s ± %s" % (num(-p), imag(m, False))]
        if len(set(wrong) | {ans}) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차방정식 %s의 근은?" % eq(1, b, c), choices=ch, answer=an,
                why="근의 공식에 의해 x = %s ± √{%d} = %s." % (num(p), -m, ans), topic="이차방정식의 풀이(허근)", level="하")


def q2(r):
    while True:
        a, bb = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]), r.randint(-10, 12)
        # x^2 + 2(k + a)x + k^2 + bb = 0, D/4 = 2ak + a^2 − bb
        k = F(bb - a * a, 2 * a)
        if k.denominator != 1 or k == 0:
            continue
        k = int(k)
        assert (k + a) ** 2 - (k * k + bb) == 0
        wrong = [-k, k + 1, k - 1, F(bb + a * a, 2 * a), 2 * k, k + a]
        wrong = [int(w) if F(w).denominator == 1 else w for w in wrong]
        if len({k} | set(wrong)) >= 5:
            break
    pk = "2(%s)x" % linstr(1, a, "k")
    ch, an = mc(r, k, wrong)
    return dict(type="mc", prompt="x에 대한 이차방정식 x^2 + %s + k^2 %s = 0이 중근을 가질 때, 실수 k의 값은?" % (pk, sgn(bb)[1:]), choices=ch, answer=an,
                why="[[D/4]] = (%s)^2 − (k^2 %s) = %s = 0에서 k = %d." % (linstr(1, a, "k"), sgn(bb)[1:], linstr(2 * a, a * a - bb, "k"), k), topic="판별식", level="하")


def q3(r):
    while True:
        a = r.choice([1, 1, 2, 3])
        b, c = r.choice([-7, -5, -4, -3, -2, 2, 3, 4, 5, 6]), r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 6])
        s, p = F(-b, a), F(c, a)
        kind = r.choice(["sq", "inv", "cube", "dsq"])
        if kind == "sq":
            ans, ex, wrong = s * s - 2 * p, "α^2 + β^2", [s * s + 2 * p, s * s - p, s * s, (-s) ** 2 - 2 * (-p), s * s - 4 * p]
        elif kind == "inv":
            ans, ex, wrong = s / p, "[[1/α]] + [[1/β]]", [p / s, -s / p, s, F(1) / s, (s * s - 2 * p) / p]
        elif kind == "cube":
            ans, ex, wrong = s ** 3 - 3 * s * p, "α^3 + β^3", [s ** 3 + 3 * s * p, s ** 3 - s * p, s ** 3, s ** 3 - 3 * p, -(s ** 3 - 3 * s * p)]
        else:
            ans, ex, wrong = s * s - 4 * p, "(α − β)^2", [s * s + 4 * p, s * s - 2 * p, s * s, 4 * p - s * s, s * s - p]
        z1, z2 = roots(a, b, c)
        val = {"sq": z1 ** 2 + z2 ** 2, "inv": 1 / z1 + 1 / z2, "cube": z1 ** 3 + z2 ** 3, "dsq": (z1 - z2) ** 2}[kind]
        assert abs(val - float(ans)) < 1e-6
        if ans != 0 and len({ans} | set(wrong)) >= 5 and ans.denominator <= 9 and abs(ans) < 200:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차방정식 %s의 두 근을 α, β라 할 때, %s의 값은?" % (eq(a, b, c), ex), choices=ch, answer=an,
                why="α + β = %s, αβ = %s이므로 %s = %s." % (num(s), num(p), ex, num(ans)), topic="근과 계수의 관계", level="하")


def q4(r):
    while True:
        eqs = []
        target = r.choice(["허근", "중근", "서로 다른 두 실근"])
        for _ in range(40):
            a = r.choice([1, 1, 2, 3, -1])
            b, c = r.randint(-6, 6), r.randint(-6, 6)
            D = b * b - 4 * a * c
            kind = "허근" if D < 0 else "중근" if D == 0 else "서로 다른 두 실근"
            eqs.append((eq(a, b, c), kind))
        good = [e for e in eqs if e[1] == target]
        bad = list({e[0]: e for e in eqs if e[1] != target}.values())
        if good and len(bad) >= 4:
            break
    g = r.choice(good)
    opts = r.sample(bad, 4)
    ch, an = mc(r, g[0], [o[0] for o in opts])
    lab = {"허근": "서로 다른 두 허근", "중근": "중근", "서로 다른 두 실근": "서로 다른 두 실근"}[target]
    return dict(type="mc", prompt="다음 이차방정식 중 %s을 갖는 것은?" % lab, choices=ch, answer=an,
                why="판별식 D의 부호를 조사한다. %s만 %s." % (g[0], "D < 0" if target == "허근" else "D = 0" if target == "중근" else "D > 0"), topic="판별식", level="하")


def q5(r):
    while True:
        b, c = r.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5]), r.choice([-6, -5, -3, -2, -1, 1, 2, 3, 4])
        h = r.choice([1, 2, 3, -1, -2])
        kind = r.choice(["shift", "scale"])
        s, p = -b, c
        if kind == "shift":
            S, P = s + 2 * h, p + h * s + h * h
            ex = "α %s, β %s" % (sgn(h)[1:], sgn(h)[1:])
        else:
            S, P = h * s, h * h * p
            if h in (1, -1):
                continue
            ex = "%sα, %sβ" % (num(h), num(h))
        A, B = -S, P
        ans = A + B
        z1, z2 = roots(1, b, c)
        if kind == "shift":
            w1, w2 = z1 + h, z2 + h
        else:
            w1, w2 = h * z1, h * z2
        assert abs((w1 + w2) - S) < 1e-9 and abs(w1 * w2 - P) < 1e-9
        wrong = [S + P, A - B, -ans, S - P, ans + 2, b + c]
        if len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차방정식 %s의 두 근을 α, β라 할 때, %s를 두 근으로 하고 x^2의 계수가 1인 이차방정식이 x^2 + ax + b = 0이다. 상수 a, b에 대하여 a + b의 값은?" % (eq(1, b, c), ex),
                choices=ch, answer=an, why="두 근의 합 %d, 곱 %d이므로 x^2 %s = 0, a + b = %d." % (S, P, pstr(Poly.from_coeffs([1, A, B]))[3:], ans), topic="두 수를 근으로 하는 이차방정식", level="중")


def q6(r):
    while True:
        p, q = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([1, 2, 3])
        a, b = -2 * p, p * p + q * q
        kind = r.choice(["a + b", "ab", "b − a"])
        ans = {"a + b": a + b, "ab": a * b, "b − a": b - a}[kind]
        assert Cx(p, q) * Cx(p, q) + Cx(p, q) * a + b == Cx(0)
        aw, bw = 2 * p, p * p - q * q
        wrong = [{"a + b": aw + b, "ab": aw * b, "b − a": b - aw}[kind], {"a + b": a + bw, "ab": a * bw, "b − a": bw - a}[kind], -ans, ans + 2, {"a + b": aw + bw, "ab": aw * bw, "b − a": bw - aw}[kind]]
        if len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차방정식 x^2 + ax + b = 0의 한 근이 %s일 때, 실수 a, b에 대하여 %s의 값은?" % (cstr(Cx(p, q)), kind), choices=ch, answer=an,
                why="계수가 실수이므로 다른 한 근은 %s. 두 근의 합 %d = −a, 곱 %d = b에서 a = %d, b = %d." % (cstr(Cx(p, -q)), 2 * p, b, a, b),
                topic="켤레근과 근과 계수의 관계", level="중")


def q7(r):
    while True:
        m, d = r.choice([-12, -10, -8, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8, 10, 12]), r.randint(1, 8)
        K2 = d * d + 4 * m
        if K2 <= 0 or isqrt(K2) ** 2 != K2:
            continue
        k = isqrt(K2)
        # x^2 − kx + m = 0 (k > 0) 의 두 근의 차가 d
        z1, z2 = roots(1, -k, m)
        assert abs(abs(z1 - z2) - d) < 1e-9
        wrong = [d * d + m, k + 1, k - 1, isqrt(d * d + 2 * m) if d * d + 2 * m >= 0 else k + 2, 2 * k, d]
        if k > 0 and len({k} | set(wrong)) >= 5:
            break
    ch, an = mc(r, k, wrong)
    return dict(type="mc", prompt="이차방정식 %s의 두 근의 차가 %d일 때, 양수 k의 값은?" % ("x^2 − kx %s = 0" % sgn(m)[1:], d), choices=ch, answer=an,
                why="(α − β)^2 = (α + β)^2 − 4αβ에서 %d = k^2 %s, k^2 = %d이므로 k = %d." % (d * d, sgn(-4 * m)[1:], K2, k), topic="근과 계수의 관계", level="중")


def q8(r):
    def two(lead, pp, t):
        ps = ("− " + num(pp)) if pp > 0 else ("+ " + num(-pp))
        return "%s(x %s − %s)(x %s + %s)" % (lead, ps, t, ps, t)
    while True:
        a = r.choice([1, 1, 2])
        p, m = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([1, 2, 3, 4, 5, 7, 9])
        b, c = -2 * a * p, a * (p * p + m)
        lead = "" if a == 1 else str(a)
        ans = two(lead, p, imag(m))
        for z in roots(a, b, c):
            assert abs(z.real - p) < 1e-9 and abs(abs(z.imag) - m ** 0.5) < 1e-9
        ps = ("− " + num(p)) if p > 0 else ("+ " + num(-p))
        wrong = [two(lead, -p, imag(m)), two(lead, p, imag(m, False)), two(lead, p, imag(4 * m)), two(lead, -p, imag(m, False)),
                 "%s(x %s)^2 + %d" % (lead, ps, m) if a == 1 else two("", p, imag(m))]
        if len(set(wrong) | {ans}) >= 5:
            break
    P = pstr(Poly.from_coeffs([a, b, c]))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차식 %s를 복소수의 범위에서 인수분해한 것은?" % P, choices=ch, answer=an,
                why="%s = 0의 두 근이 x = %s ± %s이므로 %s." % (P, num(p), imag(m), ans), topic="이차식의 인수분해(복소수 범위)", level="중")


def q9(r):
    while True:
        p, q = r.choice([-5, -4, -3, -2, 2, 3, 4, 5]), r.choice([-3, -2, -1, 1, 2, 3, 4])
        u, v = r.choice([-4, -3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 3, 4])
        if u == -p:
            continue
        # α^2 = pα − q  (x^2 − px + q = 0)
        m, n = p + u, v - q         # α^2 + uα + v = mα + n
        val = m * m * q + m * n * p + n * n
        z1, z2 = roots(1, -p, q)
        num_ = (z1 * z1 + u * z1 + v) * (z2 * z2 + u * z2 + v)
        assert abs(num_ - val) < 1e-6
        wrong = [m * m * q - m * n * p + n * n, val + 2 * n, (u + v) ** 2, m * q + n, -val, val + p]
        if val != 0 and len({val} | set(wrong)) >= 5:
            break
    g = pstr(Poly.from_coeffs([1, u, v]), ("α",)), pstr(Poly.from_coeffs([1, u, v]), ("β",))
    ch, an = mc(r, val, wrong)
    return dict(type="mc", prompt="이차방정식 %s의 두 근을 α, β라 할 때, (%s)(%s)의 값은?" % (eq(1, -p, q), g[0], g[1]), choices=ch, answer=an,
                why="α^2 = %s이므로 %s = %s. 같은 방법으로 β도 정리하면 (%s)(%s)을 전개하여 α + β = %d, αβ = %d를 대입: %d." % (
                    pstr(Poly.from_coeffs([p, -q]), ("α",)), g[0], pstr(Poly.from_coeffs([m, n]), ("α",)), pstr(Poly.from_coeffs([m, n]), ("α",)), pstr(Poly.from_coeffs([m, n]), ("β",)), p, q, val),
                topic="근과 계수의 관계의 활용", level="중상")


def q10(r):
    while True:
        r1, r2 = sorted(r.sample(range(-5, 7), 2))
        c0 = r.randint(-6, 6)
        sg = r.choice([1, -1])          # 상수항 = sg*(c0 − k)
        # x^2 + (k − r1)(k − r2) x + sg(c0 − k) = 0 의 두 실근의 절댓값이 같고 부호가 반대
        ok = []
        for k in range(-30, 31):
            B = (k - r1) * (k - r2)
            C = sg * (c0 - k)
            if B == 0 and C < 0:          # 두 근의 합 0, 곱 음수 → 실근이고 부호 반대
                ok.append(k)
        if len(ok) == 1:
            break
    k = ok[0]
    other = r1 if k == r2 else r2
    Bs = pstr(Poly.from_coeffs([1, -(r1 + r2), r1 * r2]), ("k",))
    Cs = pstr(Poly.from_coeffs([-sg, sg * c0]), ("k",))
    wrong = [other, r1 + r2, r1 * r2, -k, k + other if k + other not in (k,) else k + 1, c0]
    ch, an = mc(r, k, wrong)
    return dict(type="mc", prompt="x에 대한 이차방정식 x^2 + (%s)x %s = 0의 두 실근의 절댓값이 같고 부호가 서로 다를 때, 실수 k의 값은?" % (Bs, ("+ (" + Cs + ")") if True else ""),
                choices=ch, answer=an, why="두 근의 합 −(%s) = 0에서 k = %d 또는 k = %d. 두 근의 곱 %s < 0이어야 하므로 k = %d." % (Bs, r1, r2, Cs, k),
                topic="근과 계수의 관계(두 근의 부호)", level="상", src="모의 변형")


def q11(r):
    while True:
        s, p = r.choice([-5, -4, -3, -2, 2, 3, 4, 6]), r.choice([-6, -4, -3, -2, 2, 3, 5])
        m, d = r.choice([2, 3, -2]), r.choice([-3, -1, 1, 2, 3])
        kind = r.choice(["곱", "합"])
        # f(mx + d) = 0 의 근 y: m y + d = α → y = (α − d)/m
        S = F(s - 2 * d, m)
        P = F(p - d * s + d * d, m * m)
        ans = P if kind == "곱" else S
        z1, z2 = roots(1, -s, p)
        y1, y2 = (z1 - d) / m, (z2 - d) / m
        assert abs((y1 * y2 if kind == "곱" else y1 + y2) - float(ans)) < 1e-9
        wrong = ([F(p + d * s + d * d, m * m), F(p, m * m), m * m * p + d, F(p - d * s + d * d, m), -P, P + 1] if kind == "곱"
                 else [F(s + 2 * d, m), F(s, m), m * s + 2 * d, F(s - d, m), -S, S + 1])
        if ans != 0 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차방정식 f(x) = 0의 두 근의 합이 %d, 곱이 %d일 때, 이차방정식 f(%s) = 0의 두 근의 %s은?" % (s, p, linstr(m, d), kind), choices=ch, answer=an,
                why="f(%s) = 0의 근을 t라 하면 %s는 f(x) = 0의 근이므로 t = [[α %s/%d]], [[β %s/%d]] 꼴. 두 근의 %s은 %s." % (linstr(m, d), linstr(m, d, "t"), sgn(-d)[1:], m, sgn(-d)[1:], m, kind, num(ans)),
                topic="근의 변환과 근과 계수의 관계", level="상", src="모의 변형")


def q12(r):
    while True:
        a1, a2 = r.sample(range(-6, 8), 2)          # 갑: x의 계수를 잘못 봄 → 곱 a1·a2 는 맞음
        b1, b2 = r.sample(range(-6, 8), 2)          # 을: 상수항을 잘못 봄 → 합 b1 + b2 는 맞음
        S, P = b1 + b2, a1 * a2
        if a1 + a2 == S or b1 * b2 == P or P == 0 or S == 0:
            continue
        kind = r.choice(["sq", "dsq"])
        ans = S * S - 2 * P if kind == "sq" else S * S - 4 * P
        ex = "α^2 + β^2" if kind == "sq" else "(α − β)^2"
        z1, z2 = roots(1, -S, P)
        assert abs((z1 * z1 + z2 * z2 if kind == "sq" else (z1 - z2) ** 2) - ans) < 1e-9
        As, Bp = a1 + a2, b1 * b2
        wrong = [As * As - 2 * Bp if kind == "sq" else As * As - 4 * Bp, As * As - 2 * P if kind == "sq" else As * As - 4 * P, S * S - 2 * Bp if kind == "sq" else S * S - 4 * Bp, -ans, ans + 2, S * S + 2 * P]
        if len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="x^2의 계수가 1인 이차방정식을 푸는데, 갑은 x의 계수를 잘못 보고 풀어 두 근 %d, %d를 얻었고, 을은 상수항을 잘못 보고 풀어 두 근 %d, %d를 얻었다. 처음 이차방정식의 두 근을 α, β라 할 때, %s의 값은?" % (a1, a2, b1, b2, ex),
                choices=ch, answer=an, why="갑에게서 두 근의 곱 %d, 을에게서 두 근의 합 %d. 처음 방정식은 %s이므로 %s = %d." % (P, S, eq(1, -S, P), ex, ans), topic="근과 계수의 관계의 활용", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        b, c = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4]), r.choice([1, 2, 3, 4, 5, 6, -2, -3])
        s, p = F(-b), F(c)
        kind = r.choice(["frac", "cube"])
        if kind == "frac":
            ans = (s * s - 2 * p) / p; ex = "[[β/α]] + [[α/β]]"
        else:
            ans = s ** 3 - 3 * s * p; ex = "α^3 + β^3"
        z1, z2 = roots(1, b, c)
        val = z2 / z1 + z1 / z2 if kind == "frac" else z1 ** 3 + z2 ** 3
        assert abs(val - float(ans)) < 1e-6
        if ans != 0:
            break
    return dict(type="short", prompt="이차방정식 %s의 두 근을 α, β라 할 때, %s의 값을 구하시오." % (eq(1, b, c), ex), answer=pnum(ans), accept=[fs(ans), pnum(ans), str(ans)],
                why="α + β = %s, αβ = %s. %s = %s." % (num(s), num(p), ex, num(ans)), topic="근과 계수의 관계", level="중")


def s14(r):
    while True:
        a, b = r.choice([-3, -2, -1, 1, 2, 3]), r.randint(-8, 8)
        u, v = sorted(r.sample(range(-6, 9), 2))
        if v - u < 3:
            continue
        # 방정식 ①: x^2 + 2(k + a)x + k^2 + b = 0 → D/4 = 2ak + a^2 − b ≥ 0 (실근)
        # 방정식 ②: x^2 + 2kx + (u+v)k − uv = 0 → D/4 = (k − u)(k − v) < 0 (허근)
        ks = [k for k in range(-60, 61) if 2 * a * k + a * a - b >= 0 and (k - u) * (k - v) < 0]
        if 2 <= len(ks) <= (v - u - 2) and (u + v) != 0 and u * v != 0:
            break
    bound = F(b - a * a, 2 * a)
    cnt = len(ks)
    e1 = "x^2 + 2(%s)x + k^2 %s = 0" % (linstr(1, a, "k"), sgn(b)[1:]) if b else "x^2 + 2(%s)x + k^2 = 0" % linstr(1, a, "k")
    c2 = pstr(Poly.from_coeffs([u + v, -u * v]), ("k",))
    e2 = "x^2 + 2kx + %s = 0" % (c2 if (u + v) > 0 or True else c2)
    e2 = e2.replace("+ −", "− ")
    rng1 = "k %s %s" % ("≥" if a > 0 else "≤", num(bound))
    prompt = "x에 대한 두 이차방정식 %s, %s에서 앞의 방정식은 실근을 갖고, 뒤의 방정식은 허근을 갖도록 하는 정수 k의 개수를 구하시오. (풀이 과정을 쓰시오.)" % (e1, e2)
    return dict(type="essay", prompt=prompt, answer="%d개" % cnt, h=48,
                model="앞의 방정식: [[D/4]] = (%s)^2 − (k^2 %s) = %s ≥ 0에서 %s. 뒤의 방정식: [[D/4]] = k^2 − (%s) = (%s)(%s) < 0에서 %d < k < %d. 공통 범위의 정수 k는 %s로 %d개." % (
                    linstr(1, a, "k"), sgn(b)[1:] if b else "", linstr(2 * a, a * a - b, "k"), rng1, c2, linstr(1, -u, "k"), linstr(1, -v, "k"), u, v, ", ".join(map(str, ks)), cnt),
                keyPoints=["앞: %s" % rng1, "뒤: %d < k < %d" % (u, v), "%d개" % cnt],
                rubric=[{"text": "앞의 방정식의 판별식으로 %s" % rng1, "points": 3}, {"text": "뒤의 방정식의 판별식으로 %d < k < %d" % (u, v), "points": 3},
                        {"text": "공통 범위의 정수 k %d개" % cnt, "points": 2}],
                topic="판별식", level="중상")


def s15(r):
    while True:
        b, c = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]), r.choice([-4, -3, -2, -1, 1, 2, 3, 5])
        s, p = -b, c
        S2, P2 = s * s - 2 * p, p * p
        z1, z2 = roots(1, b, c)
        assert abs(z1 * z1 + z2 * z2 - S2) < 1e-9 and abs((z1 * z1) * (z2 * z2) - P2) < 1e-9
        if S2 != 0:
            break
    E = eq(1, -S2, P2)
    prompt = ("이차방정식 %s의 두 근을 α, β라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) α^2 + β^2의 값을 구하시오.\n(2) α^2, β^2을 두 근으로 하고 x^2의 계수가 1인 이차방정식을 구하시오.") % eq(1, b, c)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (pnum(S2), E), h=56,
                model="(1) α + β = %d, αβ = %d이므로 α^2 + β^2 = (α + β)^2 − 2αβ = %d. (2) 두 근의 합 α^2 + β^2 = %d, 곱 α^2β^2 = (αβ)^2 = %d이므로 %s." % (s, p, S2, S2, P2, E),
                keyPoints=["α + β = %d, αβ = %d" % (s, p), "(1) %d" % S2, "곱 %d" % P2, "(2) %s" % E],
                rubric=[{"text": "근과 계수의 관계 α + β = %d, αβ = %d" % (s, p), "points": 2}, {"text": "(1) α^2 + β^2 = %d" % S2, "points": 2},
                        {"text": "두 근의 합 %d, 곱 %d 을 구함" % (S2, P2), "points": 3}, {"text": "(2) %s" % E, "points": 3}],
                topic="근과 계수의 관계", level="상")


def s16(r):
    while True:
        a = r.choice([-3, -2, -1, 1, 2, 3])
        k1, k2 = r.sample(range(-6, 7), 2)
        bcoef = k1 + k2 + 4 * a
        c = r.randint(-8, 8)
        N = 4 * a * a - 2 * c - 2 * k1 * k2
        # x^2 − 2(k + a)x + k^2 + bk + c = 0 , D/4 = (2a − b)k + a^2 − c
        D = lambda k: (2 * a - bcoef) * k + a * a - c
        if 2 * a - bcoef == 0 or N <= 0:
            continue
        if D(k1) >= 0 and D(k2) < 0:
            break
    # α^2 + β^2 = 4(k+a)^2 − 2(k^2 + bk + c) = N 를 만족시키는 k 전수 확인
    sol = [k for k in range(-40, 41) if 4 * (k + a) ** 2 - 2 * (k * k + bcoef * k + c) == N]
    assert sorted(sol) == sorted([k1, k2])
    real = [k for k in sol if D(k) >= 0]
    assert real == [k1]
    z1, z2 = roots(1, -2 * (k1 + a), k1 * k1 + bcoef * k1 + c)
    assert abs(z1.imag) < 1e-9 and abs(z1.real ** 2 + z2.real ** 2 - N) < 1e-6
    bd = F(c - a * a, 2 * a - bcoef)
    rng = "k %s %s" % ("≥" if 2 * a - bcoef > 0 else "≤", num(bd))
    Cq = pstr(Poly.from_coeffs([1, bcoef, c]), ("k",))
    Bq = linstr(1, a, "k")
    quad_k = Poly.from_coeffs([2, 8 * a - 2 * bcoef, 4 * a * a - 2 * c - N])
    g = quad_k.coeffs()
    prompt = ("x에 대한 이차방정식 x^2 − 2(%s)x + %s = 0이 두 실근 α, β를 가질 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 실수 k의 값의 범위를 구하시오.\n(2) α^2 + β^2 = %d일 때, k의 값을 구하시오.") % (Bq, Cq, N)
    qk = pstr(Poly.from_coeffs([1, F(g[1], 2), F(g[2], 2)]), ("k",))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) k = %d" % (rng.replace("≥", ">=").replace("≤", "<=") if False else rng, k1), h=72,
                model="(1) [[D/4]] = (%s)^2 − (%s) = %s ≥ 0에서 %s. (2) α + β = 2(%s), αβ = %s이므로 α^2 + β^2 = 4(%s)^2 − 2(%s) = %d. 정리하면 %s = 0, (%s)(%s) = 0에서 k = %d 또는 k = %d. (1)의 범위에서 k = %d." % (
                    Bq, Cq, linstr(2 * a - bcoef, a * a - c, "k"), rng, Bq, Cq, Bq, Cq, N, qk, linstr(1, -k1, "k"), linstr(1, -k2, "k"), min(k1, k2), max(k1, k2), k1),
                keyPoints=["판별식 [[D/4]] ≥ 0", "(1) %s" % rng, "α^2 + β^2 = (α + β)^2 − 2αβ", "k = %d 또는 %d" % (k1, k2), "(2) k = %d" % k1],
                rubric=[{"text": "실근 조건 [[D/4]] ≥ 0 을 세움", "points": 2}, {"text": "(1) %s" % rng, "points": 2},
                        {"text": "근과 계수의 관계로 α^2 + β^2 을 k에 대한 식으로 나타냄", "points": 4},
                        {"text": "k = %d 또는 k = %d 을 구함" % (k1, k2), "points": 3}, {"text": "(1)의 범위로 판정하여 k = %d" % k1, "points": 3}],
                topic="판별식과 근과 계수의 관계", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
