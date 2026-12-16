#!/usr/bin/env python3
"""공수1-02 항등식과 나머지정리(h1-rem) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 11)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from poly11 import *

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


META = dict(unit="h1-rem", tag="공수1-02", title="항등식과 나머지정리", grade="공통수학1")
NZ = [-4, -3, -2, -1, 1, 2, 3, 4]


def xm(k):
    """x − k 표기"""
    return linstr(1, -k)


def sub(n):
    return "".join("₀₁₂₃₄₅₆₇₈₉"[int(c)] for c in str(n))


def rcub(r, lo=-5, hi=5, lead=1):
    while True:
        cs = [lead] + [r.randint(lo, hi) for _ in range(3)]
        if cs[-1] != 0 and sum(1 for c in cs if c) >= 3:
            return Poly.from_coeffs(cs)


def solve2(a1, b1, c1, a2, b2, c2):
    """a1 u + b1 v = c1, a2 u + b2 v = c2"""
    d = F(a1 * b2 - a2 * b1)
    assert d != 0
    return (F(c1 * b2 - c2 * b1) / d, F(a1 * c2 - a2 * c1) / d)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        k = r.choice([1, -1, 2])
        f = Poly.from_coeffs([r.choice([1, 2, 3]), r.choice([-5, -3, -1, 1, 2, 4]), r.choice([-4, -2, 1, 3, 5])])
        # f(x) = a(x−k)^2 + b(x−k) + c → x = t + k
        g = f.compose(lin(1, k))       # g(t) = f(t + k)
        a, b, c = [int(v) for v in g.coeffs()]
        assert Poly.from_coeffs([a, b, c]).compose(lin(1, -k)) == f
        kind = r.choice(["합", "곱"])
        ans = a + b + c if kind == "합" else a * b * c
        assert kind == "곱" or ans == f(k + 1)
        wrong = ([int(f(1)), int(f(k)), a + b - c, a - b + c, ans + 2] if kind == "합" else [a * b, -ans, a * b * c + a, b * c, a + b + c])
        if b != 0 and c != 0 and len({ans} | set(wrong)) >= 5:
            break
    t = "(x %s %d)" % ("−" if k > 0 else "+", abs(k))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="등식 %s = a%s^2 + b%s + c가 x에 대한 항등식일 때, 상수 a, b, c에 대하여 %s의 값은?" % (pstr(f), t, t, "a + b + c" if kind == "합" else "abc"),
                choices=ch, answer=an, why="우변을 전개해 계수를 비교하거나 %s = t로 놓고 x = t %s를 대입하면 a = %s, b = %s, c = %s. %s = %s." % (t[1:-1], "+ %d" % k if k > 0 else "− %d" % -k, num(a), num(b), num(c), "a + b + c" if kind == "합" else "abc", num(ans)), topic="항등식과 미정계수", level="하")


def q2(r):
    while True:
        f = rcub(r, -4, 4, r.choice([1, 2]))
        k = r.choice([-3, -2, -1, 2, 3])
        ans = int(f(k))
        wrong = [int(f(-k)), int(f(1)), int(f(0)), ans + 2 * k, -ans]
        if ans != 0 and abs(ans) <= 60 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 %s로 나누었을 때의 나머지는?" % (pstr(f), xm(k)), choices=ch, answer=an,
                why="나머지정리에 의해 나머지는 f(%d) = %d." % (k, ans), topic="나머지정리", level="하")


def q3(r):
    while True:
        k = r.choice([-3, -2, -1, 1, 2, 3])
        b, c = r.choice([-4, -3, -2, -1, 1, 2, 3]), r.choice([-8, -6, -4, 2, 4, 6, 9])
        # x^3 + b x^2 + a x + c 가 x − k로 나누어떨어짐 → a = −(k^3 + b k^2 + c)/k
        a = F(-(k ** 3 + b * k * k + c), k)
        if a.denominator == 1 and a != 0:
            a = int(a); break
    f = Poly.from_coeffs([1, b, a, c])
    assert f(k) == 0 and f.divmod(Poly.from_coeffs([1, -k]))[1] == Poly()
    wrong = [-a, a + 2, a - 2, a + k, a - k, a + 2 * k]
    alt = F(-((-k) ** 3 + b * k * k + c), -k)      # x + k로 착각
    if alt.denominator == 1:
        wrong.insert(0, int(alt))
    ch, an = mc(r, a, wrong)
    shown = "x^3" + mono(F(b), (2,), ("x",), False) + " + ax" + sgn(c)
    return dict(type="mc", prompt="다항식 %s가 %s로 나누어떨어질 때, 상수 a의 값은?" % (shown, xm(k)), choices=ch, answer=an,
                why="인수정리에 의해 f(%s) = 0. %s = 0이므로 a = %s." % (num(k), pstr(Poly({(1,): k, (0,): k ** 3 + b * k * k + c}), ("a",)), num(a)), topic="인수정리", level="하")


def q4(r):
    while True:
        f = rcub(r, -5, 5, r.choice([1, 2]))
        k = r.choice([-2, -1, 1, 2, 3])
        cs = [int(v) for v in f.coeffs()]
        mid, bot = [], [cs[0]]
        for c in cs[1:]:
            m = bot[-1] * k
            mid.append(m); bot.append(c + m)
        q, rem = f.divmod(Poly.from_coeffs([1, -k]))
        assert [int(v) for v in q.coeffs()] == bot[:-1] and rem(0) == bot[-1]
        # 빈칸: a = 둘째 줄 가운데 하나, b = 셋째 줄, c = 나머지
        ia, ib = r.choice([0, 1, 2]), r.choice([1, 2])
        A, B, C = mid[ia], bot[ib], bot[3]
        ans = A + B + C
        wrong = [A + B - C, A - B + C, ans + k, ans - k, -ans, A + B]
        if len({ans} | set(wrong)) >= 5 and A != 0:
            break
    row2 = [""] + [""] + [("a" if i == ia else num(m)) for i, m in enumerate(mid)]
    row3 = [""] + [num(bot[0])] + [("b" if i == ib else ("c" if i == 3 else num(v))) for i, v in enumerate(bot[1:], 1)]
    row1 = [num(k)] + [num(c) for c in cs]
    tbl = {"head": [], "rows": [row1, row2, row3]}
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다음은 조립제법을 이용하여 다항식 %s를 %s로 나누었을 때의 몫과 나머지를 구하는 과정이다. a + b + c의 값은?" % (pstr(f), xm(k)),
                table=tbl, choices=ch, answer=an, why="a = %d, b = %d, c = %d (몫 %s, 나머지 %d)." % (A, B, C, pstr(q), C), topic="조립제법", level="하")


def q5(r):
    while True:
        x0, y0 = r.choice(NZ), r.choice(NZ)
        a1, b1, a2, b2 = [r.choice([-3, -2, -1, 1, 2, 3]) for _ in range(4)]
        if a1 * b2 - a2 * b1 == 0:
            continue
        c1, c2 = -(a1 * x0 + b1 * y0), -(a2 * x0 + b2 * y0)
        if c1 == 0 or c2 == 0:
            continue
        u, v = solve2(a1, b1, -c1, a2, b2, -c2)
        assert (u, v) == (x0, y0)
        kind = r.choice(["합", "곱"])
        ans = x0 + y0 if kind == "합" else x0 * y0
        wrong = [x0 - y0, -ans, y0 * 2 + x0, ans + 1, x0 * y0 + 1 if kind == "합" else x0 + y0]
        if len({ans} | set(wrong)) >= 5:
            break
    k = Poly.var(0, 1)
    def pc(a, b):
        s = pstr(lin(a, b), ("k",))
        return "(%s)" % s
    eq = "%sx + %sy + %s = 0" % (pc(a1, a2), pc(b1, b2), pc(c1, c2))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="등식 %s가 k의 값에 관계없이 항상 성립할 때, 실수 x, y에 대하여 %s의 값은?" % (eq, "x + y" if kind == "합" else "xy"), choices=ch, answer=an,
                why="k에 대하여 정리하면 (%s)k + (%s) = 0이므로 %s = 0, %s = 0. x = %d, y = %d." % (pstr(Poly({(1, 0): a1, (0, 1): b1, (0, 0): c1}, 2), ("x", "y")), pstr(Poly({(1, 0): a2, (0, 1): b2, (0, 0): c2}, 2), ("x", "y")),
                                                                            pstr(Poly({(1, 0): a1, (0, 1): b1, (0, 0): c1}, 2), ("x", "y")), pstr(Poly({(1, 0): a2, (0, 1): b2, (0, 0): c2}, 2), ("x", "y")), x0, y0),
                topic="항등식의 성질", level="중")


def q6(r):
    while True:
        a, rr = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([-5, -3, -2, 2, 3, 4, 6])
        m, d = r.choice([2, 3, -1]), r.choice([-3, -1, 1, 2, 3])
        e = F(a - d, m)            # m e + d = a
        if e.denominator != 1 or e == 0:
            continue
        e = int(e)
        p, q = r.choice([-3, -2, -1, 1, 2]), r.choice([-4, -2, -1, 1, 3, 5])
        g = Poly.from_coeffs([1, p, q])
        ans = int(g(e)) * rr
        wrong = [int(g(a)) * rr, rr, int(g(e)) + rr, int(g(-e)) * rr, -ans]
        if g(e) != 0 and g(e) != 1 and len({ans} | set(wrong)) >= 5:
            break
    inner = pstr(lin(m, d))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 f(x)를 %s로 나누었을 때의 나머지가 %s일 때, 다항식 (%s)f(%s)를 %s로 나누었을 때의 나머지는?" % (xm(a), num(rr), pstr(g), inner, xm(e)),
                choices=ch, answer=an, why="x = %s을 대입하면 %s×f(%s) = %s×%s = %s." % (num(e), par(g(e)), num(a), par(g(e)), par(rr), num(ans)), topic="나머지정리", level="중")


def q7(r):
    while True:
        a, b = sorted(r.sample([-3, -2, -1, 1, 2, 3, 4], 2))
        p, q = r.choice([-3, -2, 1, 2, 3, 4]), r.choice([-5, -3, -1, 1, 2, 4, 5])
        c = r.choice([a, b])
        h = r.choice([-2, -1, 1, 2, 3])
        # f(x+h)을 x − (c − h) 로 나눈 나머지 = f(c) = pc + q
        t = c - h
        ans = p * c + q
        D = Poly.from_coeffs([1, -(a + b), a * b])
        other = a + b - c
        wrong = [p * t + q, p * other + q, p * (c + h) + q, -ans, ans + p, q]
        if t != 0 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 f(x)를 %s로 나누었을 때의 나머지가 %s일 때, f(%s)를 %s로 나누었을 때의 나머지는?" % (pstr(D), linstr(p, q), linstr(1, h), xm(t)),
                choices=ch, answer=an, why="f(x) = (%s)Q(x)%s이므로 f(%s) = %s. 구하는 나머지는 f(%s%s) = f(%s) = %s." % (pstr(D), plus(lin(p, q)), num(c), num(ans), num(t), sgn(h), num(c), num(ans)),
                topic="나머지정리", level="중")


def q8_old(r):          # (몫을 다시 나누는 나머지 — 모의고사형 보강으로 8번에서 빠짐. 6·7번이 같은 계열)
    while True:
        a, b = r.sample([-3, -2, -1, 1, 2, 3, 4], 2)
        r1, r2 = r.choice([-5, -3, -2, 1, 2, 4, 6]), r.choice([-4, -3, -1, 2, 3, 5])
        ans = (b - a) * r2 + r1
        wrong = [r1 + r2, r2, (b + a) * r2 + r1, (a - b) * r2 + r1, r1 * r2, b * r2 + r1]
        if len({ans} | set(wrong)) >= 5:
            break
    # 실제 다항식으로 확인
    Q = Poly.from_coeffs([1, 0, r2 - b * b]) if True else None
    assert Q(b) == r2
    f = Poly.from_coeffs([1, -a]) * Q + r1
    assert f(a) == r1 and f(b) == ans
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 f(x)를 %s로 나누었을 때의 몫을 Q(x), 나머지를 %d라 하자. Q(x)를 %s로 나누었을 때의 나머지가 %d일 때, f(x)를 %s로 나누었을 때의 나머지는?" % (xm(a), r1, xm(b), r2, xm(b)),
                choices=ch, answer=an, why="f(x) = (%s)Q(x)%s에서 f(%s) = %s×Q(%s)%s = %s×%s%s = %s." % (xm(a), sgn(r1), num(b), par(b - a), num(b), sgn(r1), par(b - a), par(r2), sgn(r1), num(ans)), topic="나머지정리", level="중")


def q9(r):
    while True:
        kind = r.choice(["x2-1", "x2-x"])
        n1, n2 = r.sample(range(5, 31), 2)
        c1, c0 = r.choice([1, 2, -1, 3]), r.choice([-3, -2, -1, 1, 2, 4])
        f = Poly({(n1,): 1, (n2,): c1, (0,): c0})
        D = Poly.from_coeffs([1, 0, -1]) if kind == "x2-1" else Poly.from_coeffs([1, -1, 0])
        _, R = f.divmod(D)
        p, q = R.coef(1), R.coef(0)
        k = r.choice([2, 3, -2])
        ans = int(R(k))
        if kind == "x2-1":
            assert p + q == f(1) and -p + q == f(-1)
        else:
            assert q == f(0) and p + q == f(1)
        wrong = [int(f(1)), int(f(1)) * k, int(R(-k)), ans + 2, int(q), int(p) * k]
        if p != 0 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 %s로 나누었을 때의 나머지를 R(x)라 할 때, R(%s)의 값은?" % (pstr(f), pstr(D), num(k)), choices=ch, answer=an,
                why="R(x) = ax + b로 놓고 %s을 대입하면 R(x) = %s, R(%d) = %d." % ("x = 1, x = −1" if kind == "x2-1" else "x = 0, x = 1", pstr(R), k, ans),
                topic="나머지정리의 활용", level="중상")


def q10(r):
    while True:
        a, b, c = sorted(r.sample(range(-3, 5), 3))
        p, q = r.choice([1, 2, 3, -1, -2]), r.choice([0, 0, 1, -2, 3])
        d = r.choice([x for x in range(-3, 7) if x not in (a, b, c)])
        # f(x) − (px + q) = (x−a)(x−b)(x−c)
        f = Poly.from_coeffs([1, -a]) * Poly.from_coeffs([1, -b]) * Poly.from_coeffs([1, -c]) + lin(p, q)
        assert all(f(t) == p * t + q for t in (a, b, c))
        ans = int(f(d))
        wrong = [p * d + q, int((d - a) * (d - b) * (d - c)), ans + 2 * (p * d + q), -ans, ans - q, ans + 6]
        if len({ans} | set(wrong)) >= 5:
            break
    cond = "f(%s) = %s, f(%s) = %s, f(%s) = %s" % (num(a), num(p * a + q), num(b), num(p * b + q), num(c), num(p * c + q))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="최고차항의 계수가 1인 삼차다항식 f(x)가 %s를 만족시킬 때, f(x)를 %s로 나누었을 때의 나머지는?" % (cond, xm(d)), choices=ch, answer=an,
                why="g(x) = f(x) − (%s)라 하면 g(%s) = g(%s) = g(%s) = 0이므로 f(x) = (%s)(%s)(%s)%s. f(%s) = %s." % (linstr(p, q), num(a), num(b), num(c), xm(a), xm(b), xm(c), plus(lin(p, q)), num(d), num(ans)),
                topic="인수정리의 활용", level="상", src="모의 변형")


def q11(r):
    while True:
        g = Poly.from_coeffs([r.choice([1, 2]), r.choice([-2, -1, 1, 2]), r.choice([-2, -1, 1, 2])])
        n = r.choice([3, 4, 5])
        f = g ** n
        N = f.deg()
        kind = r.choice(["even", "odd"])
        cs = {e[0]: v for e, v in f.t.items()}
        if kind == "even":
            ans = sum(v for e, v in cs.items() if e % 2 == 0); assert ans == (f(1) + f(-1)) / 2
        else:
            ans = sum(v for e, v in cs.items() if e % 2 == 1); assert ans == (f(1) - f(-1)) / 2
        ans = int(ans)
        wrong = [int(f(1)), int(f(-1)), int((f(1) + f(-1))), int(f(1) - f(-1)), -ans, int(cs.get(0, 0))]
        if f(1) != f(-1) and ans != 0 and len({ans} | set(wrong)) >= 5 and abs(ans) < 5000:
            break
    idx = [i for i in range(N + 1) if i % 2 == (0 if kind == "even" else 1)]
    ex = " + ".join("a%s" % sub(i) for i in idx) if len(idx) <= 4 else " + ".join("a%s" % sub(i) for i in idx[:3]) + " + … + a%s" % sub(idx[-1])
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="등식 (%s)^%d = a₀ + a₁x + a₂x^2 + … + a%sx^%d이 x에 대한 항등식일 때, %s의 값은?" % (pstr(g), n, sub(N), N, ex),
                choices=ch, answer=an, why="x = 1을 대입하면 %d, x = −1을 대입하면 %d. %s." % (int(f(1)), int(f(-1)), "두 식을 더하여 2로 나누면 %d" % ans if kind == "even" else "두 식을 빼서 2로 나누면 %d" % ans),
                topic="항등식의 계수의 합", level="상")


def q12(r):
    while True:
        kind = r.choice(["A", "B"])
        n = r.randint(4, 12)
        D = Poly.from_coeffs([1, -2, 1])
        if kind == "A":   # x^n + ax + b
            # 나머지: x^n mod (x−1)^2 = nx − (n−1) ; 나머지 = (n + a)x + (b − n + 1) = 0
            a, b = -n, n - 1
            f = Poly({(n,): 1, (1,): a, (0,): b})
            ex = "x^%d + ax + b" % n
        else:             # a x^(n+1) + b x^n + 1
            a, b = n, -(n + 1)
            f = Poly({(n + 1,): a, (n,): b, (0,): 1})
            ex = "ax^%d + bx^%d + 1" % (n + 1, n)
        assert f.divmod(D)[1] == Poly()
        # 다른 (a, b)는 안 되는지 전수 확인
        cnt = 0
        for aa in range(-15, 16):
            for bb in range(-15, 16):
                g = Poly({(n,): 1, (1,): aa, (0,): bb}) if kind == "A" else Poly({(n + 1,): aa, (n,): bb, (0,): 1})
                if g.divmod(D)[1] == Poly():
                    cnt += 1
        assert cnt == 1
        ask = r.choice(["a − b", "ab"])
        ans = a - b if ask == "a − b" else a * b
        wrong = [a + b, -ans, (a - b) + 2, n, n * n, ans + n] if ask == "a − b" else [a + b, -ans, a * a, n * (n - 1), ans + n]
        if len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s가 (x − 1)^2으로 나누어떨어질 때, 상수 a, b에 대하여 %s의 값은?" % (ex, ask), choices=ch, answer=an,
                why=("f(1) = 0에서 1 + a + b = 0, b = −a − 1. 대입하면 f(x) = (x^%d − 1) + a(x − 1) = (x − 1)(x^%d + x^%d + … + x + 1 + a)이고, 이 몫도 x − 1로 나누어떨어져야 하므로 x = 1을 대입하여 %d + a = 0. a = %s, b = %s이므로 %s = %s." % (n, n - 1, n - 2, n, num(a), num(b), ask, num(ans))
                     if kind == "A" else
                     "f(1) = 0에서 a + b + 1 = 0, b = −a − 1. 대입하면 f(x) = ax^%d(x − 1) − (x^%d − 1) = (x − 1){ax^%d − (x^%d + x^%d + … + x + 1)}이고, 이 몫도 x − 1로 나누어떨어져야 하므로 x = 1을 대입하여 a − %d = 0. a = %s, b = %s이므로 %s = %s." % (n, n, n, n - 1, n - 2, n, num(a), num(b), ask, num(ans))),
                topic="인수정리의 활용", level="상", src="모의 변형")



# ------------------------------------------------------------------ 모의고사형(검수 G팀 보강): (가)(나) 조건
def q8(r):
    """(가)(나) — 나머지가 같은 두 일차식 → f(x) = k(x − a)(x − b) + r"""
    while True:
        a, b = sorted(r.sample([-3, -2, -1, 1, 2, 3, 4], 2))
        rr = r.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6])
        k = r.choice([-3, -2, 2, 3, 4])
        c = r.choice([x for x in range(-3, 6) if x not in (a, b)])
        e = r.choice([x for x in range(-4, 7) if x not in (a, b, c)])
        f = Poly.from_coeffs([1, -a]) * Poly.from_coeffs([1, -b]) * k + rr
        d, ans = int(f(c)), int(f(e))
        wrong = [int((e - a) * (e - b) + rr), int(k * (e - a) * (e - b)), ans - 2 * rr, d, -ans, ans + k]
        if abs(d) <= 60 and abs(ans) <= 99 and len({ans} | set(wrong)) >= 5 and d != rr:
            break
    # 조건을 만족시키는 이차식이 하나뿐인지: 세 점 (a, r), (b, r), (c, d)를 지나는 이차식을 연립방정식으로 다시 구한다
    rows = [[F(x * x), F(x), F(1), F(y)] for x, y in ((a, rr), (b, rr), (c, d))]
    for i in range(3):
        piv = next(jj for jj in range(i, 3) if rows[jj][i] != 0); rows[i], rows[piv] = rows[piv], rows[i]
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for jj in range(3):
            if jj != i:
                rows[jj] = [vj - rows[jj][i] * vi for vj, vi in zip(rows[jj], rows[i])]
    assert Poly.from_coeffs([rows[0][3], rows[1][3], rows[2][3]]) == f
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이차식 f(x)가 다음 조건을 만족시킬 때, f(x)를 %s로 나누었을 때의 나머지는?" % xm(e),
                box={"title": "", "lines": ["(가) f(x)를 %s로 나누었을 때의 나머지와 %s로 나누었을 때의 나머지는 모두 %s이다." % (xm(a), xm(b), num(rr)),
                                            "(나) f(x)를 %s로 나누었을 때의 나머지는 %s이다." % (xm(c), num(d))]},
                choices=ch, answer=an,
                why="(가)에서 f(%s) = f(%s) = %s이므로 f(x) − %s는 (%s)(%s)로 나누어떨어진다. f(x) = k(%s)(%s)%s로 놓고 (나) f(%s) = %s를 대입하면 k = %s. 구하는 나머지는 f(%s) = %s."
                    % (num(a), num(b), num(rr), par(rr), xm(a), xm(b), xm(a), xm(b), sgn(rr), num(c), num(d), num(k), num(e), num(ans)),
                topic="인수정리와 조건을 만족시키는 다항식 · 모의고사형 (가)(나)", level="중상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p, q = sorted(r.sample([-3, -2, -1, 1, 2, 3], 2))
        n = r.choice([4, 5])
        c = r.choice([-12, -8, -6, -4, 4, 6, 8, 12])
        # x^n + a x^(n−1)?? → x^n + a x^2 + b x + c, f(p) = f(q) = 0
        a, b = solve2(p * p, p, -(p ** n + c), q * q, q, -(q ** n + c))
        if a.denominator == 1 and b.denominator == 1 and a != 0 and b != 0:
            a, b = int(a), int(b); break
    f = Poly({(n,): 1, (2,): a, (1,): b, (0,): c})
    D = Poly.from_coeffs([1, -p]) * Poly.from_coeffs([1, -q])
    assert f.divmod(D)[1] == Poly()
    ask = r.choice(["a + b", "ab"])
    ans = a + b if ask == "a + b" else a * b
    return dict(type="short", prompt="다항식 x^%d + ax^2 + bx %s가 %s로 나누어떨어질 때, 상수 a, b에 대하여 %s의 값을 구하시오." % (n, sgn(c)[1:], pstr(D), ask),
                answer=pnum(ans), accept=[str(ans)], why="f(%d) = 0, f(%d) = 0에서 a = %d, b = %d." % (p, q, a, b), topic="인수정리", level="중")


def s14(r):
    while True:
        a, b = sorted(r.sample([-3, -2, -1, 1, 2, 3, 4], 2))
        p, q = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([-5, -3, -1, 1, 2, 4])
        r1, r2 = p * a + q, p * b + q
        if r1 != r2 and r1 != 0 and r2 != 0:
            break
    D = Poly.from_coeffs([1, -(a + b), a * b])
    # 확인용 f
    f = D * Poly.from_coeffs([1, 1]) + lin(p, q)
    assert f(a) == r1 and f(b) == r2 and f.divmod(D)[1] == lin(p, q)
    prompt = "다항식 f(x)를 %s로 나누었을 때의 나머지는 %s이고, %s로 나누었을 때의 나머지는 %s이다. f(x)를 %s로 나누었을 때의 나머지를 구하시오. (풀이 과정을 쓰시오.)" % (xm(a), num(r1), xm(b), num(r2), pstr(D))
    R = linstr(p, q)
    AB = lambda t: pstr(Poly({(1, 0): t, (0, 1): 1}, 2), ("a", "b"))
    return dict(type="essay", prompt=prompt, answer=R, h=46,
                model="f(x) = (%s)Q(x) + ax + b로 놓는다. 나머지정리에서 f(%s) = %s, f(%s) = %s이므로 %s = %s, %s = %s. 연립하면 a = %s, b = %s. 나머지는 %s." % (pstr(D), num(a), num(r1), num(b), num(r2), AB(a), num(r1), AB(b), num(r2), num(p), num(q), R),
                keyPoints=["f(x) = (%s)Q(x) + ax + b" % pstr(D), "f(%s) = %s, f(%s) = %s" % (num(a), num(r1), num(b), num(r2)), "나머지 %s" % R],
                rubric=[{"text": "나머지를 ax + b로 놓고 f(x) = (%s)Q(x) + ax + b로 나타냄" % pstr(D), "points": 2},
                        {"text": "나머지정리로 %s = %s, %s = %s를 세움 (그래프·표를 이용해 두 점 (%s, %s), (%s, %s)를 지나는 직선으로 구해도 인정)" % (AB(a), num(r1), AB(b), num(r2), num(a), num(r1), num(b), num(r2)), "points": 3},
                        {"text": "나머지 %s" % R, "points": 3}],
                topic="나머지정리", level="중상")


def s15(r):
    while True:
        k = r.choice([-2, -1, 1, 2, 3])
        f = rcub(r, -5, 5, r.choice([1, 2]))
        g = f.compose(lin(1, k))
        a, b, c, d = [int(v) for v in g.coeffs()]
        if b and c and d and len(f.t) == 4:
            break
    t = "(x %s %d)" % ("−" if k > 0 else "+", abs(k))
    assert Poly.from_coeffs([a, b, c, d]).compose(lin(1, -k)) == f
    _, R = f.divmod(Poly.from_coeffs([1, -k]) ** 2)
    assert R == lin(c, d - c * k)
    Rs = pstr(R)
    prompt = ("등식 %s = a%s^3 + b%s^2 + c%s + d가 x에 대한 항등식일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 상수 a, b, c, d의 값을 구하시오.\n(2) 다항식 %s를 %s^2으로 나누었을 때의 나머지를 구하시오.") % (pstr(f), t, t, t, pstr(f), t)
    return dict(type="essay", prompt=prompt, answer="(1) a = %s, b = %s, c = %s, d = %s (2) %s" % (num(a), num(b), num(c), num(d), Rs), h=58,
                model="(1) 조립제법을 %s로 거듭 나누면(%s로 나눈 나머지 d, 그 몫을 다시 나눈 나머지 c, …) a = %d, b = %d, c = %d, d = %d. "
                      "(2) 우변에서 a%s^3 + b%s^2 부분은 %s^2으로 나누어떨어지므로 나머지는 c%s + d = %s." % (num(k), xm(k), a, b, c, d, t, t, t, t, Rs),
                keyPoints=["조립제법 반복", "a = %d, b = %d, c = %d, d = %d" % (a, b, c, d), "나머지 %s" % Rs],
                rubric=[{"text": "조립제법(또는 수치대입·계수비교)으로 계수를 구하는 과정", "points": 2}, {"text": "(1) a = %d, b = %d, c = %d, d = %d (모두 맞으면 4점, 2~3개 맞으면 2점)" % (a, b, c, d), "points": 4},
                        {"text": "(2) 나머지가 c%s + d 임을 설명" % t, "points": 2}, {"text": "(2) 나머지 %s" % Rs, "points": 2}],
                topic="조립제법과 항등식", level="상")


def s16(r):
    while True:
        a = r.choice([-2, -1, 1, 2])
        b = r.choice([x for x in (-3, -2, -1, 1, 2, 3) if x != a])
        m, n, p = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -2, -1, 1, 3, 5]), r.choice([-2, -1, 1, 2, 3])
        Rm = lin(m, n)
        R = Poly.from_coeffs([1, -a]) ** 2 * p + Rm
        rb = int(R(b))
        if rb != 0 and R.coef(2) != 0 and R.coef(1) != 0:
            break
    D2 = Poly.from_coeffs([1, -a]) ** 2
    D3 = D2 * Poly.from_coeffs([1, -b])
    # 확인: 이런 f 하나
    f = D3 * Poly.from_coeffs([1, 2]) + R
    assert f.divmod(D2)[1] == Rm and f(b) == rb and f.divmod(D3)[1] == R
    sq = "(x %s %d)^2" % ("−" if a > 0 else "+", abs(a))
    prompt = ("다항식 f(x)를 %s으로 나누었을 때의 나머지는 %s이고, %s로 나누었을 때의 나머지는 %s이다. f(x)를 %s(%s)로 나누었을 때의 나머지를 R(x)라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) R(x)를 %s으로 나누었을 때의 나머지를 구하시오.\n(2) R(x)를 구하시오.") % (sq, pstr(Rm), xm(b), num(rb), sq, xm(b), sq)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) R(x) = %s" % (pstr(Rm), pstr(R)), h=72,
                model="f(x) = %s(%s)Q(x) + R(x)이고 R(x)는 이차 이하. (1) %s(%s)Q(x)는 %s으로 나누어떨어지므로 f(x)와 R(x)를 %s으로 나눈 나머지는 같다: %s. "
                      "(2) R(x) = k%s%s로 놓으면 f(%s) = R(%s) = %s에서 %sk = %s. R(x) = %s%s%s = %s." % (sq, xm(b), sq, xm(b), sq, sq, pstr(Rm), sq, plus(Rm), num(b), num(b), num(rb), ("%s = %s, " % (pstr(Poly({(1,): (b - a) ** 2, (0,): m * b + n}), ("k",)), num(rb))) if ((b - a) ** 2, m * b + n) != (1, 0) else "", num(p), {1: "", -1: "−"}.get(p, num(p)), sq, plus(Rm), pstr(R)),
                keyPoints=["f(x)와 R(x)를 %s으로 나눈 나머지가 같음" % sq, "(1) %s" % pstr(Rm), "R(x) = k%s%s" % (sq, plus(Rm)), "R(%s) = %s → k = %s" % (num(b), num(rb), num(p)), "(2) %s" % pstr(R)],
                rubric=[{"text": "f(x) = %s(%s)Q(x) + R(x)로 나타냄" % (sq, xm(b)), "points": 2},
                        {"text": "(1) R(x)를 %s으로 나눈 나머지가 %s임을 설명" % (sq, pstr(Rm)), "points": 4},
                        {"text": "R(x) = k%s%s로 놓음" % (sq, plus(Rm)), "points": 3},
                        {"text": "f(%s) = %s를 이용해 k = %s" % (num(b), num(rb), num(p)), "points": 3}, {"text": "(2) R(x) = %s" % pstr(R), "points": 2}],
                topic="나머지정리의 활용", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
