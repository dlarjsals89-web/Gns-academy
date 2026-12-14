#!/usr/bin/env python3
"""공수1-01 다항식의 연산(h1-poly) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 11)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from poly11 import *
from math import sqrt

META = dict(unit="h1-poly", tag="공수1-01", title="다항식의 연산", grade="공통수학1")
XY = ("x", "y")


def rpoly2(r, n=3):
    """x, y 이차 다항식 (항 n개, 정수 계수)"""
    mons = [(2, 0), (1, 1), (0, 2), (1, 0), (0, 1), (0, 0)]
    while True:
        es = r.sample(mons, n)
        P = Poly({e: r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5]) for e in es}, 2)
        if (2, 0) in P.t or (1, 1) in P.t:
            return P


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        A, B = rpoly2(r, 3), rpoly2(r, 3)
        p, q = r.choice([(2, 1), (3, 1), (1, 2), (2, 3), (3, 2), (1, 3)])
        ans = A * p - B * q
        flip = Poly({e: (-c if i == 0 else c) for i, (e, c) in enumerate(sorted(B.t.items()))}, 2)
        wrong = [A * p + B * q, A * p - B, A - B * q, A * p - flip * q, A * q - B * p, A * p - B * q + Poly({(1, 1): 1}, 2)]
        shown = [pstr(w, XY) for w in [ans] + wrong]
        if len(ans.t) >= 3 and len(set(shown)) >= 5:
            break
    ex = ("%dA" % p if p > 1 else "A") + " − " + ("%dB" % q if q > 1 else "B")
    ch, a = mc(r, shown[0], shown[1:])
    return dict(type="mc", prompt="두 다항식 A = %s, B = %s에 대하여 %s를 계산하면?" % (pstr(A, XY), pstr(B, XY), ex), choices=ch, answer=a,
                why="%s = %s" % (ex, shown[0]), topic="다항식의 덧셈과 뺄셈", level="하")


def q2(r):
    while True:
        a, b, c = r.choice([1, 2, 3, -2]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4]), r.choice([-5, -3, -2, -1, 1, 2, 3, 4])
        d, e, f = r.choice([1, 2, -1, 3]), r.choice([-4, -3, -2, 2, 3, 5]), r.choice([-4, -3, -1, 1, 2, 5])
        P = Poly.from_coeffs([a, b, c]) * Poly.from_coeffs([d, e, f])
        k = r.choice([1, 2])
        ans = int(P.coef(k))
        if k == 2:
            wrong = [b * e, a * f + c * d, a * f + b * e - c * d, a * d, a * e + b * d, -ans]
        else:
            wrong = [b * f, c * e, b * f - c * e, a * e + b * d, -ans, c * f]
        if ans != 0 and len({ans} | set(wrong)) >= 5:
            break
    ex = "(%s)(%s)" % (pstr(Poly.from_coeffs([a, b, c])), pstr(Poly.from_coeffs([d, e, f])))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s의 전개식에서 %s의 계수는?" % (ex, "x^2" if k == 2 else "x"), choices=ch, answer=an,
                why="전개하면 %s이므로 %s의 계수는 %d." % (pstr(P), "x^2" if k == 2 else "x", ans), topic="다항식의 곱셈", level="하")


def q3(r):
    while True:
        D = Poly.from_coeffs([1, r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 4])])
        Q = Poly.from_coeffs([r.choice([1, 2, 3]), r.choice([-4, -3, -2, -1, 1, 2, 3])])
        R = Poly.from_coeffs([r.choice([-3, -2, -1, 1, 2, 4, 5]), r.choice([-5, -4, -2, -1, 1, 3, 6])])
        P = D * Q + R
        q2_, r2_ = P.divmod(D)
        assert q2_ == Q and r2_ == R
        k = r.choice([1, 2, -1])
        ans = int(Q(k) + R(k))
        wrong = [int(Q(k) - R(k)), int(Q(k) * R(k)), int(P(k)), int(Q(k) + R(-k)), int(Q(-k) + R(k)), ans + 2]
        if len(P.t) == 4 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 %s로 나누었을 때의 몫을 Q(x), 나머지를 R(x)라 할 때, Q(%d) + R(%d)의 값은?" % (pstr(P), pstr(D), k, k),
                choices=ch, answer=an,
                why="몫 Q(x) = %s, 나머지 R(x) = %s이므로 Q(%d) + R(%d) = %d." % (pstr(Q), pstr(R), k, k, ans), topic="다항식의 나눗셈", level="하")


def q4(r):
    while True:
        s, p = r.randint(2, 7), r.randint(-6, 6)
        if p != 0 and s * s - 4 * p >= 0:
            break
    kind = r.choice(["2", "3", "d"])
    if kind == "2":
        ans, ex, wrong = s * s - 2 * p, "x^2 + y^2", [s * s - p, s * s + 2 * p, s * s - 4 * p, 2 * s - 2 * p, s * s]
        how = "(x + y)^2 − 2xy"
    elif kind == "3":
        ans, ex, wrong = s ** 3 - 3 * p * s, "x^3 + y^3", [s ** 3 - p * s, s ** 3 + 3 * p * s, s ** 3 - 3 * p, s ** 3 - 2 * p * s, s ** 3]
        how = "(x + y)^3 − 3xy(x + y)"
    else:
        ans, ex, wrong = s * s - 4 * p, "(x − y)^2", [s * s - 2 * p, s * s + 4 * p, s * s - p, s * s + 2 * p, s * s]
        how = "(x + y)^2 − 4xy"
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="두 실수 x, y에 대하여 x + y = %d, xy = %s일 때, %s의 값은?" % (s, num(p), ex), choices=ch, answer=a,
                why="%s = %s = %d." % (ex, how, ans), topic="곱셈 공식의 변형", level="하")


def q5(r):
    kind = r.choice(["m2", "m3", "p2", "p3"])
    if kind[0] == "m":
        k = r.choice([1, 2, 3, 4, -1, -2, -3])
        x = (k + sqrt(k * k + 4)) / 2
        cond = "x − [[1/x]] = %s" % num(k)
        if kind == "m2":
            ans, ex, wrong = k * k + 2, "x^2 + [[1/x^2]]", [k * k - 2, k * k, k * k + 1, 2 * k + 2]
            assert abs(x * x + 1 / x / x - ans) < 1e-9
            how = "(x − [[1/x]])^2 + 2"
        else:
            ans, ex, wrong = k ** 3 + 3 * k, "x^3 − [[1/x^3]]", [k ** 3 - 3 * k, k ** 3, k ** 3 + k, k ** 3 + 3]
            assert abs(x ** 3 - 1 / x ** 3 - ans) < 1e-9
            how = "(x − [[1/x]])^3 + 3(x − [[1/x]])"
    else:
        k = r.choice([3, 4, 5, -3, -4])
        x = (k + sqrt(k * k - 4)) / 2
        cond = "x + [[1/x]] = %s" % num(k)
        if kind == "p2":
            ans, ex, wrong = k * k - 2, "x^2 + [[1/x^2]]", [k * k + 2, k * k, k * k - 1, 2 * k - 2]
            assert abs(x * x + 1 / x / x - ans) < 1e-9
            how = "(x + [[1/x]])^2 − 2"
        else:
            ans, ex, wrong = k ** 3 - 3 * k, "x^3 + [[1/x^3]]", [k ** 3 + 3 * k, k ** 3, k ** 3 - k, k ** 3 - 3]
            assert abs(x ** 3 + 1 / x ** 3 - ans) < 1e-9
            how = "(x + [[1/x]])^3 − 3(x + [[1/x]])"
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="0이 아닌 실수 x에 대하여 %s일 때, %s의 값은?" % (cond, ex), choices=ch, answer=a,
                why="%s = %s = %d." % (ex, how, ans), topic="곱셈 공식의 변형", level="중")


def q6(r):
    while True:
        D = Poly.from_coeffs([1, r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -2, -1, 1, 2, 3, 5])])
        Q = Poly.from_coeffs([r.choice([1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 4])])
        R = Poly.from_coeffs([r.choice([-3, -2, 1, 2, 3, 4]), r.choice([-5, -3, -1, 2, 4, 6])])
        P = D * Q + R
        kind = r.choice(["합", "x2"])
        if kind == "합":
            ans = int(P(1)); ask = "P(x)의 모든 계수의 합은"
            wrong = [int(Q(1) + R(1)), int(D(1) * Q(1) - R(1)), int(D(1) * Q(1)), int(D(1) + Q(1) + R(1)), int(P(-1))]
        else:
            ans = int(P.coef(2)); ask = "P(x)의 x^2의 계수는"
            wrong = [int((D * Q).coef(2) - R.coef(1)), int(D.coef(1)), int(Q.coef(0) + D.coef(1)), int(P.coef(1)), ans + 1, ans - 2]
        if ans != 0 and len({ans} | set(wrong)) >= 5:
            break
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 P(x)를 %s로 나누었을 때의 몫이 %s, 나머지가 %s일 때, %s?" % (pstr(D), pstr(Q), pstr(R), ask), choices=ch, answer=a,
                why="P(x) = (%s)(%s)%s = %s." % (pstr(D), pstr(Q), plus(R), pstr(P)), topic="다항식의 나눗셈", level="중")


def q7(r):
    while True:
        a, b, c = r.sample(range(-4, 7), 3)
        s, t = a + b + c, a * b + b * c + c * a
        if s > 0 and t != 0:
            break
    kind = r.choice(["sq", "pair"])
    if kind == "sq":
        ans, ex = a * a + b * b + c * c, "a^2 + b^2 + c^2"
        assert ans == s * s - 2 * t
        wrong = [s * s - t, s * s + 2 * t, s * s - 3 * t, s * s, 2 * s * s - 2 * t]
        how = "(a + b + c)^2 − 2(ab + bc + ca)"
    else:
        ans, ex = (a + b) ** 2 + (b + c) ** 2 + (c + a) ** 2, "(a + b)^2 + (b + c)^2 + (c + a)^2"
        assert ans == 2 * s * s - 2 * t
        wrong = [s * s - 2 * t, 2 * s * s - t, 2 * s * s + 2 * t, 2 * s * s - 4 * t, s * s + 2 * t]
        how = "2(a^2 + b^2 + c^2) + 2(ab + bc + ca) = 2(a + b + c)^2 − 2(ab + bc + ca)"
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="세 실수 a, b, c에 대하여 a + b + c = %d, ab + bc + ca = %s일 때, %s의 값은?" % (s, num(t), ex), choices=ch, answer=an,
                why="%s = %s = %d." % (ex, how, ans), topic="곱셈 공식의 변형", level="중")


IDS = ["ㄱ", "ㄴ", "ㄷ"]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q8(r):
    x, y = Poly.var(0, 2), Poly.var(1, 2)

    def tmpl(kind):
        a = r.choice([1, 2, 3])
        b = r.choice([2, 3])
        if kind == 0:
            return "(x + %d)^3" % a if a > 1 else "(x + 1)^3", (x + a) ** 3
        if kind == 1:
            return "(x − %sy)^3" % ("" if a == 1 else a), (x - y * a) ** 3
        if kind == 2:
            return "(%sx − %d)(%sx^2 + %dx + %d)" % ("" if a == 1 else a, b, "" if a * a == 1 else a * a, a * b, b * b), (x * a - b) * (x * x * (a * a) + x * (a * b) + b * b)
        if kind == 3:
            return "(x + %dy)(x^2 − %dxy + %dy^2)" % (b, b, b * b), (x + y * b) * (x * x - x * y * b + y * y * (b * b))
        if kind == 4:
            return "(x^2 + %sx + %d)(x^2 − %sx + %d)" % ("" if a == 1 else a, a * a, "" if a == 1 else a, a * a), (x * x + x * a + a * a) * (x * x - x * a + a * a)
        if kind == 5:
            return "(x + y − %d)^2" % b, (x + y - b) ** 2
        return "(x − %d)(x + %d)(x^2 + %d)" % (b, b, b * b), (x - b) * (x + b) * (x * x + b * b)

    while True:
        truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
        kinds = r.sample(range(7), 3)
        lines = []
        ok = True
        for t, k in zip(truth, kinds):
            ls, P = tmpl(k)
            if t:
                Q = P
            else:
                top = max(P.t, key=lambda e: e)
                es = [e for e in P.t if e != top]
                e = r.choice(es)
                Q = P + Poly({e: r.choice([-2, 2, -P.t[e] * 2])}, 2)
            shown = pstr(Q, XY)
            if (Q == P) != bool(t):
                ok = False
            lines.append("%s = %s" % (ls, shown))
        if ok:
            break
    key = ", ".join(IDS[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="옳은 것만을 <보기>에서 있는 대로 고른 것은?", box={"title": "보기", "lines": [IDS[i] + ". " + l for i, l in enumerate(lines)]},
                choices=opts, answer=str(opts.index(key) + 1), why="각 식을 곱셈 공식으로 전개하여 비교한다. 옳은 것: " + key, topic="곱셈 공식", level="중")


def q9(r):
    while True:
        a, b, c = sorted(r.sample(range(1, 13), 3))
        s, t = a + b + c, a * b + b * c + c * a
        n = a * a + b * b + c * c
        if n == s * s - 2 * t and (isqrt(n) ** 2 == n or r.random() < 0.5):
            break
    L, S = 4 * s, 2 * t
    wrong = [s * s - t, s * s - 2 * t + s, s * s - 3 * t if s * s - 3 * t > 0 else n + 4, s * s - t // 2, n + 1, n - 1]
    ch, an = mc(r, n, wrong, fmt=rad, lo=0)
    return dict(type="mc", prompt="모든 모서리의 길이의 합이 %d이고 겉넓이가 %d인 직육면체의 대각선의 길이는?" % (L, S), choices=ch, answer=an,
                why="세 모서리를 a, b, c라 하면 a + b + c = %d, ab + bc + ca = %d. 대각선 √{a^2 + b^2 + c^2} = √{%d^2 − 2×%d} = %s." % (s, t, s, t, rad(n)),
                topic="곱셈 공식의 활용(도형)", level="중상")


def q10(r):
    kind = r.choice(["p", "m"])
    if kind == "p":
        t = r.randint(3, 9)
        m = t * t - 2
        x = (t + sqrt(t * t - 4)) / 2
        ans, ex = t ** 3 - 3 * t, "x^3 + [[1/x^3]]"
        assert abs(x ** 3 + x ** -3 - ans) < 1e-6 and abs(x * x + x ** -2 - m) < 1e-9
        cond, why = "x > 0", "x + [[1/x]] > 0이므로 (x + [[1/x]])^2 = %d + 2 = %d에서 x + [[1/x]] = %d. %s = %d^3 − 3×%d = %d." % (m, t * t, t, ex, t, t, ans)
        wrong = [t ** 3 - t, t ** 3 + 3 * t, m * t, -ans, t ** 3]
    else:
        t = r.randint(1, 8)
        m = t * t + 2
        x = (t + sqrt(t * t + 4)) / 2
        ans, ex = t ** 3 + 3 * t, "x^3 − [[1/x^3]]"
        assert x > 1 and abs(x ** 3 - x ** -3 - ans) < 1e-6 and abs(x * x + x ** -2 - m) < 1e-9
        cond, why = "x > 1", "x > 1이면 x − [[1/x]] > 0이고 (x − [[1/x]])^2 = %d − 2 = %d에서 x − [[1/x]] = %d. %s = %d^3 + 3×%d = %d." % (m, t * t, t, ex, t, t, ans)
        wrong = [t ** 3 - 3 * t, t ** 3 + t, m * t, -ans, t ** 3]
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="%s인 실수 x에 대하여 x^2 + [[1/x^2]] = %d일 때, %s의 값은?" % (cond, m, ex), choices=ch, answer=a, why=why,
                topic="곱셈 공식의 변형", level="상", src="모의 변형")


def q11(r):
    while True:
        a, b = r.sample(range(1, 13), 2)
        L, V = a + b, a ** 3 + b ** 3
        ab = F(L ** 3 - V, 3 * L)
        if ab.denominator == 1:
            break
    ab = int(ab)
    ans = 6 * (L * L - 2 * ab)
    assert ans == 6 * (a * a + b * b)
    wrong = [L * L - 2 * ab, 6 * (L * L - ab), 6 * L * L, 6 * (L * L + 2 * ab), 4 * (L * L - 2 * ab), 6 * (L * L - 3 * ab)]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="길이가 %d인 선분 AB 위의 점 P에 대하여 두 선분 AP, PB를 각각 한 모서리로 하는 두 정육면체의 부피의 합이 %d일 때, 두 정육면체의 겉넓이의 합은? (단, 점 P는 두 점 A, B와 다르다.)" % (L, V),
                choices=ch, answer=an,
                why="AP = a, PB = b라 하면 a + b = %d, a^3 + b^3 = %d. %d = %d^3 − 3ab×%d에서 ab = %d. 겉넓이의 합 6(a^2 + b^2) = 6(%d − %d) = %d." % (L, V, V, L, L, ab, L * L, 2 * ab, ans),
                topic="곱셈 공식의 활용(도형)", level="상", src="모의 변형")


def q12(r):
    while True:
        s, c = r.choice([2, 3, 4, 5, -3, -2]), r.choice([1, -1, 2, -2, 3])
        if s * s - 4 * c < 0:
            continue
        D = Poly.from_coeffs([1, -s, c])
        Q = Poly.from_coeffs([r.choice([1, 2]), r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -2, -1, 1, 3])])
        k = r.choice([-5, -3, -2, 2, 3, 4, 6, 7])
        P = D * Q + k
        if len(P.t) >= 4 and all(abs(v) <= 30 for v in P.t.values()):
            break
    # 실제 근으로 확인
    x0 = (s + sqrt(s * s - 4 * c)) / 2
    assert abs(P(F(0)) - (c * Q(0) + k)) == 0 and abs(sum(float(v) * x0 ** e[0] for e, v in P.t.items()) - k) < 1e-6
    wrong = [k + c, k - c, -k, k + s, int(Q(1)) + k, k * c]
    ch, a = mc(r, k, wrong)
    return dict(type="mc", prompt="%s = 0일 때, %s의 값은?" % (pstr(D), pstr(P)), choices=ch, answer=a,
                why="%s = (%s)(%s)%s이고 %s = 0이므로 값은 %s." % (pstr(P), pstr(D), pstr(Q), plus(k), pstr(D), num(k)), topic="다항식의 나눗셈의 활용", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b, c = r.sample(range(-4, 8), 3)
        s, t, u = a + b + c, a * b + b * c + c * a, a * b * c
        if s > 0 and t != 0 and u != 0:
            break
    ans = (a + b) * (b + c) * (c + a)
    assert ans == s * t - u
    return dict(type="short", prompt="세 실수 a, b, c에 대하여 a + b + c = %d, ab + bc + ca = %s, abc = %s일 때, (a + b)(b + c)(c + a)의 값을 구하시오." % (s, num(t), num(u)),
                answer=pnum(ans), accept=[str(ans)], why="(a + b)(b + c)(c + a) = (a + b + c)(ab + bc + ca) − abc = %d×%s − %s = %s." % (s, par(t), par(u), num(ans)),
                topic="곱셈 공식의 변형", level="중")


def s14(r):
    while True:
        D1 = Poly.from_coeffs([1, r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2])])
        Q1 = Poly.from_coeffs([1, r.choice([-3, -2, -1, 1, 2, 3])])
        R1 = Poly.from_coeffs([r.choice([-3, -2, 1, 2, 4]), r.choice([-4, -1, 1, 3, 5])])
        P = D1 * Q1 + R1
        h = r.choice([-2, -1, 1, 2, 3])
        D2 = Poly.from_coeffs([1, -h])
        Q2, R2 = P.divmod(D2)
        if len(P.t) == 4 and Q2.deg() == 2 and len(Q2.t) == 3 and R2(0) != 0:
            break
    rv = int(R2(0))
    assert rv == P(h)
    prompt = "다항식 P(x)를 %s로 나누었을 때의 몫이 %s, 나머지가 %s이다. P(x)를 %s로 나누었을 때의 몫과 나머지를 구하시오. (풀이 과정을 쓰시오.)" % (pstr(D1), pstr(Q1), pstr(R1), pstr(D2))
    ans = "몫 %s, 나머지 %s" % (pstr(Q2), num(rv))
    return dict(type="essay", prompt=prompt, answer=ans, h=46,
                model="P(x) = (%s)(%s) + (%s) = %s. 이것을 %s로 나누면 몫은 %s, 나머지는 %s이다. (확인: P(%d) = %s)" % (pstr(D1), pstr(Q1), pstr(R1), pstr(P), pstr(D2), pstr(Q2), num(rv), h, num(rv)),
                keyPoints=["P(x) = %s" % pstr(P), "몫 %s" % pstr(Q2), "나머지 %s" % num(rv)],
                rubric=[{"text": "P(x)를 전개하여 구함 (P(x) = %s)" % pstr(P), "points": 3}, {"text": "몫 %s" % pstr(Q2), "points": 3}, {"text": "나머지 %s" % num(rv), "points": 2}],
                topic="다항식의 나눗셈", level="중상")


def s15(r):
    while True:
        d, p = r.randint(1, 6), r.choice([-5, -3, -2, -1, 1, 2, 3, 4, 5, 6])
        if d * d + 4 * p > 0:
            break
    x = (d + sqrt(d * d + 4 * p)) / 2; y = x - d
    a1, a2 = d * d + 2 * p, d ** 3 + 3 * p * d
    assert abs(x * y - p) < 1e-9 and abs(x * x + y * y - a1) < 1e-6 and abs(x ** 3 - y ** 3 - a2) < 1e-6
    prompt = ("두 실수 x, y에 대하여 x − y = %d, xy = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) x^2 + y^2의 값을 구하시오.\n(2) x^3 − y^3의 값을 구하시오.") % (d, num(p))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (pnum(a1), pnum(a2)), h=56,
                model="(1) x^2 + y^2 = (x − y)^2 + 2xy = %d%s = %s. (2) x^3 − y^3 = (x − y)^3 + 3xy(x − y) = %d + 3×%s×%d = %s." % (d * d, plus(2 * p), num(a1), d ** 3, par(p), d, num(a2)),
                keyPoints=["(x − y)^2 + 2xy", "(1) %s" % num(a1), "(x − y)^3 + 3xy(x − y)", "(2) %s" % num(a2)],
                rubric=[{"text": "x^2 + y^2 = (x − y)^2 + 2xy 로 변형", "points": 2}, {"text": "(1) %s" % num(a1), "points": 2},
                        {"text": "x^3 − y^3 = (x − y)^3 + 3xy(x − y) 로 변형", "points": 3}, {"text": "(2) %s" % num(a2), "points": 3}],
                topic="곱셈 공식의 변형", level="상")


def s16(r):
    while True:
        a, b, c = r.sample([-4, -3, -2, -1, 1, 2, 3, 4, 5, 6], 3)
        s, q, m = a + b + c, a * a + b * b + c * c, a * b * c
        t = a * b + b * c + c * a
        if s > 0 and t != 0 and (s * s - q) % 2 == 0:
            break
    assert t == (s * s - q) // 2
    cube = a ** 3 + b ** 3 + c ** 3
    assert cube == 3 * m + s * (q - t)
    prompt = ("세 실수 a, b, c에 대하여 a + b + c = %d, a^2 + b^2 + c^2 = %d, abc = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) ab + bc + ca의 값을 구하시오.\n(2) a^3 + b^3 + c^3의 값을 구하시오.") % (s, q, num(m))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (pnum(t), pnum(cube)), h=70,
                model="(1) (a + b + c)^2 = a^2 + b^2 + c^2 + 2(ab + bc + ca)에서 %d = %d + 2(ab + bc + ca), ab + bc + ca = %s. "
                      "(2) a^3 + b^3 + c^3 − 3abc = (a + b + c)(a^2 + b^2 + c^2 − ab − bc − ca)이므로 a^3 + b^3 + c^3 = 3×%s + %d×(%d − %s) = %s." % (s * s, q, num(t), par(m), s, q, par(t), num(cube)),
                keyPoints=["(a+b+c)^2 전개", "(1) %s" % num(t), "a^3+b^3+c^3−3abc 인수분해 공식", "(2) %s" % num(cube)],
                rubric=[{"text": "(a + b + c)^2 = a^2 + b^2 + c^2 + 2(ab + bc + ca) 를 이용", "points": 2}, {"text": "(1) ab + bc + ca = %s" % num(t), "points": 2},
                        {"text": "a^3 + b^3 + c^3 − 3abc = (a + b + c)(a^2 + b^2 + c^2 − ab − bc − ca) 를 씀", "points": 4},
                        {"text": "값을 대입하여 계산함", "points": 3}, {"text": "(2) %s" % num(cube), "points": 3}],
                topic="곱셈 공식의 변형", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
