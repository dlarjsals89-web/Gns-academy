#!/usr/bin/env python3
"""공수2-07 유리함수와 무리함수 (h2-ratfn) ③ 응용·심화 학교 시험형 생성기 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분.
모든 정답은 코드로 계산하고, 대입·전수 조사(격자점, 교점 개수, 사분면 부호표)로 한 번 더 확인한다."""
import math
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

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


META = dict(unit="h2-ratfn", tag="공수2-07", title="유리함수와 무리함수", grade="공통수학2")
M = "−"


def pf(terms):
    out = ""
    for c, m in terms:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        body = fs(a) if m == "" else ("" if a == 1 else fs(a)) + m
        if not out:
            out = (M if c < 0 else "") + body
        else:
            out += (" %s " % M if c < 0 else " + ") + body
    return out or "0"


def num(x):
    x = F(x)
    return (M + plain(-x)) if x < 0 else plain(x)


def nfs(x):
    x = F(x)
    return (M + fs(-x)) if x < 0 else fs(x)


def xp(p):
    """x − p 꼴"""
    return pf([(1, "x"), (-p, "")])


def rat(a, b, c):
    """(ax + b)/(x + c) 표기"""
    return "[[%s/%s]]" % (pf([(a, "x"), (b, "")]), pf([(1, "x"), (c, "")]))


def kfr(K, den):
    """K/den 분수 표기 — 음수면 앞에 −"""
    return "[[%d/%s]]" % (K, den) if K > 0 else "%s[[%d/%s]]" % (M, -K, den)


def plus(v):
    v = F(v)
    return "" if v == 0 else (" + %s" % fs(v) if v > 0 else " %s %s" % (M, fs(-v)))


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


# ------------------------------------------------------------------ 선택형
def q1(r):
    m = r.choice([2, 3, 4]); d = r.choice([1, 2, 3, 4])
    terms = []
    for i in range(m):
        A = "x" if i == 0 else "(%s)" % pf([(1, "x"), (i * d, "")])
        terms.append("[[1/%s(%s)]]" % (A, pf([(1, "x"), ((i + 1) * d, "")])))
    a, b = m, m * d
    for x in (F(7), F(11, 3), F(-5, 2)):
        lhs = sum(1 / ((x + i * d) * (x + (i + 1) * d)) for i in range(m))
        assert lhs == F(a) / (x * (x + b))
    kind = r.choice(["a + b", "ab"])
    ans = a + b if kind == "a + b" else a * b
    wrong = ([1 + b, a * d + b, m + d, b + b] if kind == "a + b" else [b, d * b, m * d * d, a * (b + d)]) + [ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s = [[a/x(x + b)]]일 때, %s의 값은? (단, a, b는 상수이다.)" % (" + ".join(terms), kind), choices=ch, answer=an,
                why="부분분수로 변형하여 더하면 [[1/%d]]([[1/x]] − [[1/x + %d]]) = [[%d/x(x + %d)]]. a = %d, b = %d." % (d, b, a, b, a, b),
                topic="유리식의 계산(부분분수)", level="하")


def q2(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
        c = r.choice([x for x in range(-6, 7) if x != 0])
        a, b = q, -p
        if c != a * b:
            break
    # y = (ax + c)/(x + b) = a + (c − ab)/(x + b) 의 점근선 x = −b, y = a
    assert -b == p and a == q
    kind = r.choice(["a + b", "ab", "a − b"])
    val = lambda A, B: {"a + b": A + B, "ab": A * B, "a − b": A - B}[kind]
    ans = val(a, b)
    wrong = [val(q, p), val(p, -q), val(-q, p), val(p, q), ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="유리함수 y = [[ax %s %d/x + b]]의 그래프의 점근선의 방정식이 x = %s, y = %s일 때, %s의 값은? (단, a, b는 상수이다.)" % ("+" if c > 0 else M, abs(c), num(p), num(q), kind),
                choices=ch, answer=an, why="y = a + [[%d − ab/x + b]] 꼴이므로 점근선은 x = −b, y = a. b = %d, a = %d." % (c, b, a),
                topic="유리함수의 점근선", level="하")


def q3(r):
    while True:
        a = r.choice([1, 2, 3, 4]); p = r.randint(-3, 3); q = r.randint(-3, 3)
        m = r.choice([1, 2, 3, 4, 6])
        if (m * m) % a == 0:
            break
    k = p + m * m // a
    v = q + m
    b, c = -a * p, q
    f = lambda x: math.isqrt(a * x + b) + c
    assert a * k + b == m * m and f(k) == v
    ans = a + b + c
    ch, an = mc(r, ans, [a - b + c, a + b - c, -a * p - q + a, a * p + q + a, ans + 1, ans - 2])
    return dict(type="mc", prompt="무리함수 y = √{ax + b} + c의 정의역이 {x | x ≥ %s}, 치역이 {y | y ≥ %s}이고, 그래프가 점 (%s, %s)를 지날 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (num(p), num(q), num(k), num(v)),
                choices=ch, answer=an, why="c = %d, ax + b ≥ 0에서 −[[b/a]] = %d. 점 대입: √{a(%s)} = %d에서 a = %d, b = %d." % (c, p, num(k - p), m, a, b),
                topic="무리함수의 정의역과 치역", level="하")


def q4(r):
    while True:
        k = r.choice([x for x in range(-6, 7) if x != 0]); p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.randint(-4, 4)
        a, b, c = q, k - p * q, -p
        if q != 0:
            break
    for x in (F(10), F(-7, 3)):
        assert F(k) / (x - p) + q == (a * x + b) / (x + c)
    ans = a + b + c
    ch, an = mc(r, ans, [q + (k + p * q) + p, q + k - p * q + p, -q + k + p * q - p, ans + 1, ans - 1, k + p + q])
    return dict(type="mc", prompt="유리함수 y = [[%d/x]]의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 함수 y = [[ax + b/x + c]]의 그래프와 일치할 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (k, num(p), num(q)) if k > 0 else
                "유리함수 y = −[[%d/x]]의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 함수 y = [[ax + b/x + c]]의 그래프와 일치할 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (-k, num(p), num(q)),
                choices=ch, answer=an, why="y = %s%s = [[%s/%s]]. a = %d, b = %d, c = %d." % (kfr(k, xp(p)), plus(q), pf([(a, "x"), (b, "")]), xp(p), a, b, c),
                topic="유리함수의 평행이동", level="하")


def q5(r):
    while True:
        p = r.randint(-3, 3); a = r.choice([x for x in range(-3, 4) if x != 0])
        K = r.choice([x for x in range(-12, 13) if x != 0])
        divs = [d for d in range(1, 13) if K % d == 0]
        if len(divs) < 2:
            continue
        d1, d2 = sorted(r.sample(divs, 2))
        m, n = p + d1, p + d2
        b = K - a * p     # y = (ax + b)/(x − p) = a + K/(x − p)
        break
    f = lambda x: (a * x + b) / F(x - p)
    vals = [f(F(m) + F(i, 50) * (n - m)) for i in range(51)]
    Mx, mn = max(vals), min(vals)
    assert Mx == max(f(m), f(n)) and mn == min(f(m), f(n))
    kind = r.choice(["최댓값", "최솟값", "합"])
    ans = Mx if kind == "최댓값" else mn if kind == "최솟값" else Mx + mn
    oth = mn if kind == "최댓값" else Mx
    wrong = [oth, a, Mx - mn, f(m) + f(n) - a, ans + 1, ans - 1] if kind != "합" else [Mx - mn, Mx + mn - a, 2 * Mx, 2 * mn, ans + 1, ans + a]
    ch, an = mc(r, ans, wrong)
    q = "최댓값은?" if kind == "최댓값" else "최솟값은?" if kind == "최솟값" else "최댓값과 최솟값의 합은?"
    return dict(type="mc", prompt="%s ≤ x ≤ %s에서 함수 y = %s의 %s" % (num(m), num(n), "[[%s/%s]]" % (pf([(a, "x"), (b, "")]), xp(p)), q),
                choices=ch, answer=an, why="y = %s%s이고 이 구간에서 %s하므로 x = %s일 때 %s, x = %s일 때 %s." % (kfr(K, xp(p)), plus(a), "감소" if K > 0 else "증가", num(m), num(f(m)), num(n), num(f(n))),
                topic="유리함수의 최대·최소", level="중")


def q6(r):
    while True:
        m = r.randint(-3, 3); n = r.randint(-3, 3)
        a = r.choice([1, 2, 3, 4, 5, 6, 8, 9])
        u = m + r.randint(1, 5)
        if (a * (u - m)) != math.isqrt(a * (u - m)) ** 2:
            continue
        v = math.isqrt(a * (u - m)) + n
        if m != 0 and n != 0:
            break
    # √{a(x−m)} + n 이 (u, v) 지남 → a = (v−n)^2/(u−m)
    assert F((v - n) ** 2, u - m) == a
    wrong = [F((v + n) ** 2, u - m), F((v - n) ** 2, u + m) if u + m != 0 else a + 2, F(v - n, u - m), F((v - n) ** 2, u) if u != 0 else a + 3, a + 1, a * 2]
    wrong = [int(w) if F(w).denominator == 1 else F(w) for w in wrong]
    ch, an = mc(r, a, wrong, lo=0)
    return dict(type="mc", prompt="무리함수 y = √{ax}의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 점 (%s, %s)를 지날 때, 상수 a의 값은?" % (num(m), num(n), num(u), num(v)),
                choices=ch, answer=an, why="y = √{a(x %s %d)} %s %d에 (%s, %s)를 대입하면 √{%sa} = %d, a = %d." % ("−" if m >= 0 else "+", abs(m), "+" if n >= 0 else "−", abs(n), num(u), num(v), "" if u - m == 1 else u - m, v - n, a),
                topic="무리함수의 평행이동", level="중")


def quadrants(a, b, c):
    """y = (ax+b)/(x+c) 가 지나는 사분면 — 부호가 바뀌는 점(0, 점근선, x절편) 사이마다 대표점으로 정확히 판정"""
    crit = {F(0), F(-c)}
    if a != 0:
        crit.add(F(-b, a))
    cs = sorted(crit)
    tests = [cs[0] - 1, cs[-1] + 1] + [(cs[i] + cs[i + 1]) / 2 for i in range(len(cs) - 1)]
    out = set()
    for x in tests:
        if x == -c:
            continue
        y = (a * x + b) / (x + c)
        if x == 0 or y == 0:
            continue
        out.add(1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4)
    return out


def q7(r):
    while True:
        a = r.choice([x for x in range(-3, 4) if x != 0]); c = r.choice([x for x in range(-3, 4) if x != 0]); b = r.randint(-6, 6)
        K = b - a * c
        if K != 0 and b != 0:
            break
    Q = quadrants(a, b, c)
    # 넓게 점검
    Q2 = set()
    for i in range(-4000, 4001):
        x = F(i, 100)
        if x == -c or x == 0:
            continue
        y = (a * x + b) / (x + c)
        if y != 0:
            Q2.add(1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4)
    assert Q == Q2
    st = []
    st.append(("점근선의 방정식은 x = %s, y = %s이다." % (num(-c), num(a)), True))
    st.append(("점근선의 방정식은 x = %s, y = %s이다." % (num(c), num(a)), False))
    st.append(("그래프는 점 (%s, %s)에 대하여 대칭이다." % (num(-c), num(a)), True))
    st.append(("그래프는 점 (%s, %s)에 대하여 대칭이다." % (num(a), num(-c)), a == -c))
    st.append(("x > %s에서 x의 값이 증가하면 y의 값은 감소한다." % num(-c), K > 0))
    st.append(("그래프를 평행이동하면 y = %s의 그래프와 겹쳐진다." % ("[[%d/x]]" % K if K > 0 else "−[[%d/x]]" % -K), True))
    st.append(("그래프를 평행이동하면 y = %s의 그래프와 겹쳐진다." % ("[[%d/x]]" % -K if K < 0 else "−[[%d/x]]" % K), False))
    for qd in (1, 2, 3, 4):
        st.append(("그래프는 제%d사분면을 지나지 않는다." % qd, qd not in Q))
    st.append(("치역은 {y | y ≠ %s인 실수}이다." % num(a), True))
    st.append(("정의역은 {x | x ≠ %s인 실수}이다." % num(c), False))
    for _ in range(2000):
        pick = r.sample(st, 3)
        truth = tuple(v for _, v in pick)
        if any(truth) and len({t for t, _ in pick}) == 3 and sum(1 for t, _ in pick if "사분면" in t) == 1 and sum(1 for t, _ in pick if "점근선" in t) <= 1 \
                and sum(1 for t, _ in pick if "겹쳐진다" in t) <= 1 and sum(1 for t, _ in pick if "대칭" in t) <= 1:
            break
    else:
        raise AssertionError("q7 보기 고르기 실패")
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, an7 = pick_sets(r, key, SETS)
    return dict(type="mc", prompt="유리함수 y = %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % rat(a, b, c),
                box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(pick)]},
                choices=opts, answer=an7,
                why="y = %s%s이므로 점근선은 x = %s, y = %s이고 그래프는 점 (%s, %s)에 대하여 대칭이며, y = %s의 그래프를 평행이동한 것이다(x > %s에서 %s). 지나는 사분면은 %s. 따라서 %s 옳은 것은 %s." % (
                    kfr(K, pf([(1, "x"), (c, "")])), plus(a), num(-c), num(a), num(-c), num(a), ("[[%d/x]]" % K if K > 0 else "−[[%d/x]]" % -K), num(-c), "감소" if K > 0 else "증가",
                    ", ".join("제%d" % x for x in sorted(Q)) + "사분면", ", ".join("%s은 %s" % ("ㄱㄴㄷ"[i], "옳고" if t else "옳지 않고") for i, t in enumerate(truth)) + ",", key),
                topic="유리함수의 그래프의 성질", level="중")


def q8(r):
    p = r.choice([x for x in range(-5, 6) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
    # f(x) = √{x − p} + q (x ≥ p) 의 역함수 y = (x − q)^2 + p (x ≥ q) = x^2 + αx + β
    al, be, ga = -2 * q, q * q + p, q
    for t in range(0, 6):
        y = t + q
        xx = p + t * t
        assert y ** 2 + al * y + be == xx and y >= ga
    ans = al + be + ga
    ch, an = mc(r, ans, [2 * q + q * q + p + q, -2 * q + q * q - p + q, -2 * q + q * q + p + p, ans + 1, ans - 2, al + be])
    return dict(type="mc", prompt="함수 y = √{%s} %s의 역함수가 y = x^2 + ax + b (x ≥ c)일 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (xp(p), ("+ %d" % q) if q > 0 else "%s %d" % (M, -q)),
                choices=ch, answer=an, why="y = √{%s} %s에서 x = (y %s %d)^2 %s %d, 치역 y ≥ %s. 역함수 y = %s (x ≥ %s). a = %d, b = %d, c = %d." % (
                    xp(p), ("+ %d" % q) if q > 0 else "%s %d" % (M, -q), "−" if q > 0 else "+", abs(q), "+" if p > 0 else "−", abs(p), num(q), pf([(1, "x^2"), (al, "x"), (be, "")]), num(q), al, be, ga),
                topic="무리함수의 역함수", level="중")


def q9(r):
    while True:
        m = r.choice([x for x in range(-4, 5) if x != 0]); n = r.choice([x for x in range(-4, 5) if x != 0])
        a, c = m, -n
        u = r.randint(-3, 4); v = r.randint(-5, 6)
        if u + c == 0:
            continue
        b = v * (u + c) - a * u
        if b != a * c and b != 0:
            break
    f = lambda x: F(a * x + b, x + c)
    finv = lambda y: F(-c * y + b, y - a)
    assert f(u) == v and all(finv(f(F(t))) == t for t in range(-6, 7) if t != -c and f(F(t)) != a)
    # 역함수의 점근선: x = a, y = −c
    ans = a + b + c
    ch, an = mc(r, ans, [n + b - m, -a + b - c, a + b - c, a - b + c, ans + 1, ans - 1])
    return dict(type="mc", prompt="함수 y = [[ax + b/x + c]]의 그래프가 점 (%s, %s)를 지나고, 이 함수의 역함수의 그래프의 점근선의 방정식이 x = %s, y = %s일 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (num(u), num(v), num(m), num(n)),
                choices=ch, answer=an, why="역함수의 점근선은 원래 점근선 x = −c, y = a를 바꾼 것이므로 a = %d, −c = %d. 점 대입으로 b = %d." % (a, n, b),
                topic="유리함수의 역함수", level="중상")


def q10(r):
    w = r.choice([1, 2, 3, 4, 5])
    K = w * w
    p = r.randint(-3, 3); q = r.choice([x for x in range(-3, 4) if x != 0])
    b = K - q * p       # y = (qx + b)/(x − p) = q + K/(x − p)
    f = lambda t: t + F(K) / t      # 두 점근선까지 거리의 합 (t = x − p > 0)
    ans = 2 * w
    assert f(F(w)) == ans and all(f(F(i, 13)) >= ans for i in range(1, 300))
    ch, an = mc(r, ans, [w, 4 * w, K, 2 * K, K + 1], lo=0)
    return dict(type="mc", prompt="함수 y = %s (x > %s)의 그래프 위의 점 P에서 이 그래프의 두 점근선에 이르는 거리의 합의 최솟값은?" % ("[[%s/%s]]" % (pf([(q, "x"), (b, "")]), xp(p)), num(p)),
                choices=ch, answer=an, why="y = [[%d/%s]]%s, P(t%s, [[%d/t]]%s) (t > 0)로 놓으면 거리의 합 t + [[%d/t]] ≥ 2√{%d} = %d." % (K, xp(p), plus(q), plus(p), K, plus(q), K, K, ans),
                topic="유리함수와 산술·기하평균 · 모의고사 변형", level="중상")


def q11(r):
    while True:
        a = r.choice([1, 2, 4, 8]); p = r.randint(-3, 3)
        if a // 4 - 2 * p != 0 or True:
            break
    al, be = F(-p), F(a, 4) - p
    ans = al + be
    # 검산: k 를 여러 값으로 바꿔 가며 √{a(x−p)} = x + k 의 실근 개수를 직접 센다(t = √{a(x−p)} ≥ 0 의 이차방정식)
    def cnt(k):
        D = a * a - 4 * a * (p + k)
        if D < 0:
            return 0
        sd = math.sqrt(float(D))
        ts = {round((a - sd) / 2, 12), round((a + sd) / 2, 12)}
        return sum(1 for t in ts if t >= -1e-12)
    for i in range(-200, 200):
        k = F(i, 16)
        assert (cnt(k) == 2) == (al <= k < be), (a, p, k)
    # 그래프 직접 점검: 몇 개의 k 에서 x 격자 부호 변화로 교점 개수 확인
    for k in (al + F(1, 32), be - F(1, 64), be + F(1, 8), al - F(1, 4)):
        h = lambda x: math.sqrt(a * (x - p)) - (x + float(k))
        xs = [p + i / 4000 for i in range(0, 4000 * (a + 6))]
        sg = [h(x) > 0 for x in xs]
        ch_ = sum(1 for i in range(len(sg) - 1) if sg[i] != sg[i + 1]) + (1 if abs(h(p)) < 1e-12 else 0)
        assert (ch_ == 2) == (al <= k < be), (a, p, k, ch_)
    ch, an = mc(r, ans, [be, be - al, ans + F(1, 4), ans - F(1, 4), F(a, 4), -ans])
    return dict(type="mc", prompt="무리함수 y = √{%s}의 그래프와 직선 y = x + k가 서로 다른 두 점에서 만나도록 하는 실수 k의 값의 범위가 α ≤ k < β일 때, α + β의 값은?" % pf([(a, "x"), (-a * p, "")]),
                choices=ch, answer=an, why="직선이 시작점 (%s, 0)을 지날 때 k = %s, 접할 때 k = %s. α = %s, β = %s." % (num(p), num(al), num(be), num(al), num(be)),
                topic="무리함수의 그래프와 직선의 위치 관계 · 모의고사 변형", level="상")


def q12(r):
    while True:
        K = r.choice([6, 8, 10, 12, 15, 16, 18, 20, -6, -8, -12, -18])
        p = r.randint(-3, 3); a = r.choice([x for x in range(-3, 4) if x != 0])
        b = K - a * p     # y = (ax + b)/(x − p) = a + K/(x − p)
        if b != 0:
            break
    pts = [(x, F(a * x + b, x - p)) for x in range(p - abs(K) - 2, p + abs(K) + 3) if x != p]
    ans = sum(1 for x, y in pts if y.denominator == 1)
    dK = sum(1 for d in range(1, abs(K) + 1) if K % d == 0)
    assert ans == 2 * dK
    ch, an = mc(r, ans, [dK, 2 * dK - 2, 2 * dK + 2, dK + 1, 2 * dK - 1], lo=0)
    return dict(type="mc", prompt="함수 y = %s의 그래프 위의 점 중에서 x좌표와 y좌표가 모두 정수인 점의 개수는?" % ("[[%s/%s]]" % (pf([(a, "x"), (b, "")]), xp(p))),
                choices=ch, answer=an, why="y = %s%s이므로 %s가 %d의 약수(음수 포함)이어야 한다. %d의 양의 약수 %d개 × 2 = %d." % (kfr(K, xp(p)), plus(a), xp(p), abs(K), abs(K), dK, ans),
                topic="유리함수의 그래프 위의 격자점 · 모의고사 변형", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    s0 = r.choice([1, 1, 4, 9])
    m = r.choice([x for x in range(3, 12) if x * x > s0 + 3])
    n = m * m - 1
    tot = sum(1 / (math.sqrt(x) + math.sqrt(x + 1)) for x in range(s0, n + 1))
    ans = m - isqrt(s0)
    assert abs(tot - ans) < 1e-9
    return dict(type="short", prompt="자연수 x에 대하여 f(x)는 √{x} + √{x + 1}의 역수이다. f(%d) + f(%d) + f(%d) + ⋯ + f(%d)의 값을 구하시오." % (s0, s0 + 1, s0 + 2, n),
                answer=str(ans), accept=[str(ans)], why="분모를 유리화하면 f(x) = √{x + 1} − √{x}이므로 합은 √{%d} − √{%d} = %d." % (n + 1, s0, ans),
                topic="무리식의 계산(분모의 유리화)", level="중")


def s14(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
        u = r.choice([x for x in range(-3, 6) if x != p]); v = r.randint(-5, 6)
        a, c = q, -p
        b = v * (u - p) - q * u
        if b != a * c and v != q:
            break
    f = lambda x: F(a * x + b, x + c)
    assert f(u) == v
    # 대칭 확인: f(p + t) + f(p − t) = 2q
    assert all(f(p + t) + f(p - t) == 2 * q for t in (1, 2, F(1, 3), 5))
    K = b - a * c
    prompt = "유리함수 y = [[ax + b/x + c]]의 그래프가 점 (%s, %s)에 대하여 대칭이고 점 (%s, %s)를 지날 때, 상수 a, b, c의 값을 각각 구하시오. (풀이 과정을 쓰시오.)" % (num(p), num(q), num(u), num(v))
    model = ("y = [[ax + b/x + c]] = [[b − ac/x + c]] + a의 그래프는 두 점근선 x = −c, y = a의 교점에 대하여 대칭이다. 대칭점이 (%s, %s)이므로 c = %s, a = %s. "
             "y = [[%s/%s]]에 x = %s, y = %s를 대입하면 %s = [[%s + b/%s]], b = %s.") % (
        num(p), num(q), num(c), num(a), pf([(a, "x"), (1, "b")]), xp(p), num(u), num(v), num(v), num(a * u), num(u - p), num(b))
    return dict(type="essay", prompt=prompt, answer="a = %s, b = %s, c = %s" % (num(a), num(b), num(c)), h=46, model=model,
                keyPoints=["대칭점 = 점근선의 교점", "c = %d, a = %d" % (c, a), "b = %d" % b],
                rubric=[{"text": "그래프가 두 점근선의 교점 (−c, a)에 대하여 대칭임을 앎", "points": 2},
                        {"text": "a = %s, c = %s" % (num(a), num(c)), "points": 3},
                        {"text": "점 (%s, %s)를 대입하여 b = %s를 구함" % (num(u), num(v), num(b)), "points": 3}],
                topic="유리함수의 그래프의 대칭", level="중상")


def s15(r):
    n = r.randint(1, 6); p = r.choice([x for x in range(-4, 5) if x != 0])
    f = lambda x: math.sqrt(n * (x - p)) + p
    fi_expr = "[[1/%d]](x %s %d)^2 %s %d" % (n, "−" if p > 0 else "+", abs(p), "+" if p > 0 else "−", abs(p)) if n > 1 else "(x %s %d)^2 %s %d" % ("−" if p > 0 else "+", abs(p), "+" if p > 0 else "−", abs(p))
    fi = lambda y: F((y - p) ** 2, n) + p
    for t in range(0, 6):
        y = F(t) + p
        assert abs(f(float(fi(y))) - float(y)) < 1e-9
    # 교점: x = p, p + n
    P1, P2 = (p, p), (p + n, p + n)
    assert abs(f(P2[0]) - P2[1]) < 1e-12 and abs(f(P1[0]) - P1[1]) < 1e-12
    sx = sum(1 for i in range(0, 4000 * (n + 3)) if abs(f(p + i / 4000) - (p + i / 4000)) < 1e-9)
    assert sx == 2
    dist = "%d√{2}" % n if n > 1 else "√{2}"
    root = pf([(n, "x"), (-n * p, "")])
    prompt = ("함수 f(x) = √{%s} %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 역함수 f^(−1)(x)를 구하시오. (정의역도 함께 쓰시오.)\n(2) 두 함수 y = f(x), y = f^(−1)(x)의 그래프의 두 교점 사이의 거리를 구하시오.") % (root, ("+ %d" % p) if p > 0 else "%s %d" % (M, -p))
    model = ("(1) f의 치역은 {y | y ≥ %s}. y = √{%s} %s에서 (y %s %d)^2 = %s, x = %s. x와 y를 바꾸면 f^(−1)(x) = %s (x ≥ %s). "
             "(2) f는 증가함수이므로 교점은 직선 y = x 위에 있다. √{%s} = x %s %d에서 %s = t (t ≥ 0)로 놓으면 %st = t^2, t = 0 또는 %d. 교점 (%s, %s), (%s, %s), 거리 %s.") % (
        num(p), root, ("+ %d" % p) if p > 0 else "%s %d" % (M, -p), "−" if p > 0 else "+", abs(p), root, fi_expr.replace("x", "y"), fi_expr, num(p),
        root, "−" if p > 0 else "+", abs(p), xp(p), "" if n == 1 else n, n, num(p), num(p), num(p + n), num(p + n), dist)
    return dict(type="essay", prompt=prompt, answer="(1) f^(−1)(x) = %s (x ≥ %s) (2) %s" % (fi_expr, num(p), dist), h=58, model=model,
                keyPoints=["(1) %s" % fi_expr, "정의역 x ≥ %s" % num(p), "교점은 y = x 위", "(2) %s" % dist],
                rubric=[{"text": "y = f(x)를 x에 대하여 풀고 x와 y를 바꾸어 f^(−1)(x) = %s를 구함" % fi_expr, "points": 3},
                        {"text": "역함수의 정의역 x ≥ %s (f의 치역)" % num(p), "points": 2},
                        {"text": "f가 증가함수이므로 교점이 직선 y = x 위에 있음을 이용", "points": 2},
                        {"text": "교점 (%s, %s), (%s, %s)와 거리 %s" % (num(p), num(p), num(p + n), num(p + n), dist), "points": 3}],
                topic="무리함수와 역함수의 그래프", level="상")


def s16(r):
    n = r.choice([1, 2, 3]); w = r.choice([1, 2, 3])
    K = n * w * w
    p = r.randint(-3, 3); q = r.randint(-3, 3)
    s = n * w
    c0 = n * p + q
    lo_, hi_ = c0 - 2 * s, c0 + 2 * s
    # (1) 만나지 않는 c 의 범위 — 교점 개수를 직접 센다
    def cnt(c):
        # K/(x − p) + q = −n x + c,  t = x − p:  n t^2 − (c − np − q) t + K = 0
        B = c - n * p - q
        D = B * B - 4 * n * K
        if D < 0:
            return 0
        return 1 if D == 0 else 2
    for i in range(-80, 81):
        c = F(i, 4) + c0
        assert (cnt(c) == 0) == (lo_ < c < hi_)
        # 수치 점검: 점근선 양쪽 가지에서 따로 부호 변화·근접을 본다
        if (i % 9) == 0:
            g = lambda x: K / (x - p) + q - (-n * x + float(c))
            hit = False
            for side in (1, -1):
                xs = [p + side * j / 200 for j in range(1, 8000)]
                vs = [g(x) for x in xs]
                if any(abs(v) < 1e-9 for v in vs) or any((vs[j] > 0) != (vs[j + 1] > 0) for j in range(len(vs) - 1)):
                    hit = True
            assert hit == (cnt(c) > 0) or cnt(c) == 1, (c, hit)
    tx, ty = p + w, q + K // w
    assert F(K, tx - p) + q == ty and -n * tx + hi_ == ty
    prompt = ("함수 y = [[%d/%s]]%s의 그래프와 직선 y = %s에 대하여 다음 물음에 답하시오. (단, c는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 그래프와 직선이 만나지 않도록 하는 c의 값의 범위를 구하시오.\n"
              "(2) 그래프와 직선이 한 점에서 만나도록 하는 c의 값 중 큰 값과 그때의 접점의 좌표를 구하시오.") % (K, xp(p), plus(q), pf([(-n, "x"), (1, "c")]))
    cm = ("c − %d" % c0) if c0 > 0 else ("c + %d" % -c0) if c0 < 0 else "c"
    eq = ("%st^2 − (%s)t + %d = 0" % ("" if n == 1 else n, cm, K)) if c0 != 0 else "%st^2 − ct + %d = 0" % ("" if n == 1 else n, K)
    model = ("%s = t (t ≠ 0)로 놓고 [[%d/t]]%s = %s를 정리하면 %s. "
             "(1) 만나지 않으려면 판별식 < 0: %s^2 − %d < 0, %s < c < %s. "
             "(2) 판별식 = 0에서 c = %s 또는 %s, 큰 값 c = %s. 이때 t = %d, 접점 (%s, %s).") % (
        xp(p), K, plus(q), pf([(-n, "t"), (1, "c"), (-n * p, "")]), eq, "(%s)" % cm if c0 != 0 else "c", 4 * n * K, num(lo_), num(hi_), num(lo_), num(hi_), num(hi_), w, num(tx), num(ty))
    return dict(type="essay", prompt=prompt, answer="(1) %s < c < %s (2) c = %s, 접점 (%s, %s)" % (num(lo_), num(hi_), num(hi_), num(tx), num(ty)), h=70, model=model,
                keyPoints=["이차방정식으로 정리", "판별식 < 0", "(1) %s < c < %s" % (num(lo_), num(hi_)), "(2) c = %s, (%s, %s)" % (num(hi_), num(tx), num(ty))],
                rubric=[{"text": "두 식을 같게 놓고 이차방정식 %s로 정리" % eq, "points": 3},
                        {"text": "만나지 않을 조건을 판별식 < 0으로 세움", "points": 3},
                        {"text": "(1) %s < c < %s" % (num(lo_), num(hi_)), "points": 3},
                        {"text": "(2) 판별식 = 0에서 큰 값 c = %s" % num(hi_), "points": 2},
                        {"text": "(2) 접점 (%s, %s)" % (num(tx), num(ty)), "points": 3}],
                topic="유리함수의 그래프와 직선의 위치 관계", level="최상")



import re as _re
_BAT = set("013678")           # 받침이 있는 숫자 읽기(영·일·삼·육·칠·팔)
_RIEUL = set("178")            # ㄹ 받침(일·칠·팔) → '으로'가 아니라 '로'
_COND = _re.compile(r"[≥≤≠<>]")


def _tail(s):
    """s 끝을 소리 내어 읽을 때의 (받침 있음, ㄹ받침) — 모르면 None.
    분수 [[a/b]]·a/b 는 분자, 괄호·집합은 안의 마지막, 지수 ^2 는 '제곱', (x ≥ 0) 같은 조건 괄호는 건너뛴다."""
    s = s.rstrip()
    if not s:
        return None
    if s.endswith("]]"):
        m = _re.search(r"\[\[([^\]]*?)/([^\]]*)\]\]$", s)
        if m:
            return _tail(m.group(1))
    if _re.search(r"\^(\([^()]*\)|−?-?\d+|[a-z])$", s):
        return (True, False)
    c = s[-1]
    if c in ")}":
        depth = 0
        for i in range(len(s) - 1, -1, -1):
            if s[i] in ")}":
                depth += 1
            elif s[i] in "({":
                depth -= 1
                if depth == 0:
                    inner = s[i + 1:-1]
                    if c == ")" and i > 0 and s[i - 1] == " " and _COND.search(inner):
                        return _tail(s[:i])          # 'x = t (t ≥ 0)로' → t 로 읽음
                    return _tail(inner) if inner.strip() else None
        return None
    m = _re.search(r"(\d+)/(\d+)$", s)
    if m:
        return _tail(m.group(1))
    if c.isdigit():
        return (c in _BAT, c in _RIEUL)
    if c == "∅":
        return (True, False)
    return None


_JP = _re.compile(r"(?<=[0-9\)\}\]∅])(으로|을|를|은|는|과|와|가|로)(?=[\s,.)]|$)")


def _josa(s):
    out, last = [], 0
    for m in _JP.finditer(s):
        t = _tail(s[:m.start()])
        if t is None:
            continue
        bat, rie = t
        j = m.group(1)
        if j in ("으로", "로"):
            new = "로" if (not bat or rie) else "으로"
        elif j == "가":
            new = "이" if bat else "가"       # '이'는 서술격(이다·이면)과 겹치므로 '가'만 고친다
        else:
            pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}[j]
            new = pair[0] if bat else pair[1]
        out.append(s[last:m.start()]); out.append(new); last = m.end()
    out.append(s[last:])
    return "".join(out)


def _fix(o):
    if isinstance(o, str):
        return _josa(o)
    if isinstance(o, list):
        return [_fix(x) for x in o]
    if isinstance(o, dict):
        return {k: (_fix(v) if k != "figure" else v) for k, v in o.items()}
    return o


def J(g):
    return lambda r: _fix(g(r))


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, [J(g) for g in GEN])
