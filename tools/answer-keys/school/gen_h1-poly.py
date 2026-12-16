#!/usr/bin/env python3
"""공수1-01 다항식의 연산(h1-poly) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 11)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from poly11 import *
from math import sqrt

# ---- (검수 2라운드) 정답 번호 쏠림 방지: 정답 자리 t(0~4)를 먼저 고르고, 정답보다 작은 오답 t개·큰 오답 4−t개만 넘긴다. ----
# 오답은 문항이 준 후보(실수 유형)를 먼저 쓰고, 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(pad=False 면 보태지 않음).
# 보탠 값은 padok(v) 를 통과해야 한다 — 기본: 후보가 모두 정수면 정수, 후보가 모두 양수면 양수(개수·길이에 0·음수 금지).
_mc_common = mc


def _zpos(r):
    """정답 자리(0~4): 회차마다 0~4를 섞은 묶음에서 차례로 꺼낸다 → 한 회차 안에서도, 20회 전체로도 ①~⑤가 고르게 나온다."""
    deck = getattr(r, "_zdeck", None)
    if not deck:
        deck = [0, 1, 2, 3, 4]
        r.shuffle(deck)
        r._zdeck = deck
    return deck.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, pad=True, padok=None, step=None):
    isnum = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    wrong = list(wrong)
    if not isnum(ans) or keep_order:
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    rng = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = list(dict.fromkeys(w for w in wrong if isnum(w) and w != ans and rng(w)))
    lows, highs = [w for w in given if w < ans], [w for w in given if w > ans]
    if pad:
        allint = all(F(w).denominator == 1 for w in given + [ans])
        allpos = ans > 0 and all(w > 0 for w in given)
        nonneg = ans >= 0 and all(w >= 0 for w in given)
        if step is None:
            step = min([abs(w - ans) for w in given] or [1])
            if allint:
                step = max(1, int(step))
        for k in range(1, 9):
            for c in (ans - step * k, ans + step * k):
                if allint:
                    c = int(c)
                if c in lows or c in highs or not rng(c):
                    continue
                if padok is not None:
                    if not padok(c):
                        continue
                elif (allpos and c <= 0) or (nonneg and c < 0):
                    continue
                (lows if c < ans else highs).append(c)
    t = _zpos(r)
    t = max(4 - len(highs), min(t, len(lows)))
    assert 0 <= t <= len(lows) and 4 - t <= len(highs), ("오답 후보 부족", ans, wrong)
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def mc_pos(r, ans, wrong, fmt=str):
    """문자열(식·문장) 보기: 정답을 r 로 고른 자리에 둔다. 오답은 준 순서대로 4개."""
    opts = []
    for w in wrong:
        if w != ans and w not in opts and len(opts) < 4:
            opts.append(w)
    assert len(opts) == 4, ("보기 부족", ans, wrong)
    opts.insert(_zpos(r), ans)
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5
    return shown, str(opts.index(ans) + 1)


def pick_sets(r, key, allsets):
    """<보기> 조합 보기(ㄱ / ㄴ / ㄱ, ㄴ …): 순서는 관례대로 두되, 정답 자리가 고르게 되도록 함께 실을 오답 4개를 고른다."""
    i = allsets.index(key)
    before, after = allsets[:i], allsets[i + 1:]
    t = _zpos(r)
    t = max(4 - len(after), min(t, len(before)))
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=allsets.index)
    return opts, str(opts.index(key) + 1)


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
    ch, a = mc_pos(r, shown[0], shown[1:])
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
    return dict(type="mc", prompt="다항식 %s를 %s로 나누었을 때의 몫을 Q(x), 나머지를 R(x)라 할 때, Q(%s) + R(%s)의 값은?" % (pstr(P), pstr(D), num(k), num(k)),
                choices=ch, answer=an,
                why="몫 Q(x) = %s, 나머지 R(x) = %s이므로 Q(%s) + R(%s) = %s." % (pstr(Q), pstr(R), num(k), num(k), num(ans)), topic="다항식의 나눗셈", level="하")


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
    if kind != "3":
        wrong = [w for w in wrong if w > 0]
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
    if kind[1] == "2":
        wrong = [w for w in wrong if w > 0]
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
    wrong = [w for w in wrong if w > 0]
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
        shown_true = []
        ok = True
        for t, k in zip(truth, kinds):
            ls, P = tmpl(k)
            shown_true.append((ls, P))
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
    opts, an = pick_sets(r, key, SETS)
    fix = ["%s. %s (%s)" % (IDS[i], "옳다" if t else "옳지 않다", "%s = %s" % (ls, pstr(P, XY))) for i, (t, (ls, P)) in enumerate(zip(truth, shown_true))]
    return dict(type="mc", prompt="옳은 것만을 <보기>에서 있는 대로 고른 것은?", box={"title": "보기", "lines": [IDS[i] + ". " + l for i, l in enumerate(lines)]},
                choices=opts, answer=an, why="곱셈 공식으로 전개하여 비교한다. " + " ".join(fix) + " 따라서 옳은 것은 " + key + ".", topic="곱셈 공식", level="중")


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
        wrong = [t ** 3 - t, t ** 3 + 3 * t, m * t, t ** 3 - 2 * t, t ** 3]
    else:
        t = r.randint(1, 8)
        m = t * t + 2
        x = (t + sqrt(t * t + 4)) / 2
        ans, ex = t ** 3 + 3 * t, "x^3 − [[1/x^3]]"
        assert x > 1 and abs(x ** 3 - x ** -3 - ans) < 1e-6 and abs(x * x + x ** -2 - m) < 1e-9
        cond, why = "x > 1", "x > 1이면 x − [[1/x]] > 0이고 (x − [[1/x]])^2 = %d − 2 = %d에서 x − [[1/x]] = %d. %s = %d^3 + 3×%d = %d." % (m, t * t, t, ex, t, t, ans)
        wrong = [t ** 3 - 3 * t, t ** 3 + t, m * t, t ** 3 + 2 * t, t ** 3]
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
                model="P(x) = (%s)(%s) + (%s) = %s. 이것을 %s로 나누면 몫은 %s, 나머지는 %s이다. (확인: P(%s) = %s)" % (pstr(D1), pstr(Q1), pstr(R1), pstr(P), pstr(D2), pstr(Q2), num(rv), num(h), num(rv)),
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
    """최상: 세 수의 합·제곱의 합·세제곱의 합 → ab+bc+ca, abc → 네제곱의 합 (곱셈 공식을 ab, bc, ca 에 한 번 더 적용)"""
    while True:
        a, b, c = r.sample([-3, -2, -1, 1, 2, 3, 4, 5], 3)
        s, q, u = a + b + c, a * a + b * b + c * c, a ** 3 + b ** 3 + c ** 3
        t, m = a * b + b * c + c * a, a * b * c
        if s > 0 and t != 0 and u > 0 and s != 1:
            break
    assert 2 * t == s * s - q and 3 * m == u - s * (q - t)
    w = t * t - 2 * m * s                     # a^2b^2 + b^2c^2 + c^2a^2
    assert w == (a * b) ** 2 + (b * c) ** 2 + (c * a) ** 2
    four = q * q - 2 * w
    assert four == a ** 4 + b ** 4 + c ** 4
    prompt = ("세 실수 a, b, c가 a + b + c = %d, a^2 + b^2 + c^2 = %d, a^3 + b^3 + c^3 = %d을 만족시킬 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) ab + bc + ca의 값과 abc의 값을 각각 구하시오.\n(2) a^4 + b^4 + c^4의 값을 구하시오.") % (s, q, u)
    prompt = prompt.replace("%d을 만족" % u, "%d%s 만족" % (u, "을" if str(u)[-1] in "013678" else "를"))
    return dict(type="essay", prompt=prompt, answer="(1) ab + bc + ca = %s, abc = %s (2) %s" % (num(t), num(m), num(four)), h=70,
                model="(1) (a + b + c)^2 = a^2 + b^2 + c^2 + 2(ab + bc + ca)에서 %d = %d + 2(ab + bc + ca)이므로 ab + bc + ca = %s. "
                      "a^3 + b^3 + c^3 − 3abc = (a + b + c)(a^2 + b^2 + c^2 − ab − bc − ca)에서 %d − 3abc = %d×(%d − %s) = %s이므로 abc = %s. "
                      "(2) (ab + bc + ca)^2 = a^2b^2 + b^2c^2 + c^2a^2 + 2abc(a + b + c)이므로 a^2b^2 + b^2c^2 + c^2a^2 = %s^2 − 2×%s×%d = %s. "
                      "따라서 a^4 + b^4 + c^4 = (a^2 + b^2 + c^2)^2 − 2(a^2b^2 + b^2c^2 + c^2a^2) = %d^2 − 2×%s = %s."
                      % (s * s, q, num(t), u, s, q, par(t), num(s * (q - t)), num(m), par(t), par(m), s, num(w), q, par(w), num(four)),
                keyPoints=["(a+b+c)^2 전개로 ab+bc+ca = %s" % num(t), "a^3+b^3+c^3−3abc 공식으로 abc = %s" % num(m),
                           "a^2b^2+b^2c^2+c^2a^2 = %s" % num(w), "(2) %s" % num(four)],
                rubric=[{"text": "(a + b + c)^2 = a^2 + b^2 + c^2 + 2(ab + bc + ca) 를 이용해 ab + bc + ca의 값을 구함 (값: %s)" % num(t), "points": 3},
                        {"text": "a^3 + b^3 + c^3 − 3abc = (a + b + c)(a^2 + b^2 + c^2 − ab − bc − ca) 를 이용해 abc의 값을 구함 (값: %s)" % num(m), "points": 4},
                        {"text": "a^2b^2 + b^2c^2 + c^2a^2 = (ab + bc + ca)^2 − 2abc(a + b + c)의 값을 구함 (값: %s, 다른 방법으로 같은 값을 구해도 인정)" % num(w), "points": 4},
                        {"text": "(2) a^4 + b^4 + c^4 = %s" % num(four), "points": 3}],
                topic="곱셈 공식의 변형", level="최상", src="모의 변형")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
