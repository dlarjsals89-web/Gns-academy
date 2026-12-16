#!/usr/bin/env python3
"""공수2-06 함수 (h2-func) ③ 응용·심화 학교 시험형 생성기 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분.
모든 정답은 코드로 계산하고, 함수의 개수·일대일대응 조건·합성 방정식의 해는 전수 조사/정확한 분수 계산으로 한 번 더 확인한다."""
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


META = dict(unit="h2-func", tag="공수2-06", title="함수", grade="공통수학2")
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


def eul(n):
    """수 뒤의 을/를"""
    d = abs(int(n)) % 10 if F(n).denominator == 1 else F(n).numerator % 10
    if F(n).denominator == 1 and int(n) != 0 and abs(int(n)) % 10 == 0:
        return "을"
    return "를" if d in (2, 4, 5, 9) else "을"


def lin(a, b):
    return pf([(a, "x"), (b, "")])


# ------------------------------------------------------------------ 선택형
RULES = [("x^2", lambda x: x * x), ("x + 1", lambda x: x + 1), ("|x|", lambda x: abs(x)), ("2x − 1", lambda x: 2 * x - 1),
         ("x^2 − 1", lambda x: x * x - 1), ("−x", lambda x: -x), ("x^3", lambda x: x ** 3), ("1 − x", lambda x: 1 - x),
         ("|x − 1|", lambda x: abs(x - 1)), ("x − 1", lambda x: x - 1), ("2x", lambda x: 2 * x), ("−x^2 + 2", lambda x: -x * x + 2)]


def q1(r):
    for _ in range(2000):
        X = sorted(r.sample([-2, -1, 0, 1, 2], r.choice([3, 4])))
        Y = sorted(r.sample(range(-3, 6), r.choice([4, 5, 6])))
        good = [t for t, f in RULES if all(f(x) in Y for x in X)]
        bad = [t for t, f in RULES if not all(f(x) in Y for x in X)]
        if len(good) >= 4 and bad:
            break
    opts = r.sample(good, 4)
    key = r.choice(bad)
    k = _zpos(r)
    opts.insert(k, key)
    f = dict(RULES)[key]
    out = [x for x in X if f(x) not in Y][0]
    ch = ["f(x) = " + o for o in opts]
    return dict(type="mc", prompt="두 집합 X = {%s}, Y = {%s}에 대하여 다음 중 X에서 Y로의 함수가 아닌 것은?" % (", ".join(map(num, X)), ", ".join(map(num, Y))),
                choices=ch, answer=str(k + 1), why="f(x) = %s에서 f(%s) = %s는 Y의 원소가 아니다." % (key, num(out), num(f(out))), topic="함수의 뜻", level="하")


def q2(r):
    while True:
        p, q = r.sample([-3, -2, -1, 1, 2, 3], 2)
        m = r.choice([0, 0, -1, 1, 2, -2])
        a, b = p + q + m, -p * q
        if a != 0 and b != 0:
            break
    # f(x) = x^2 + m x 와 g(x) = ax + b 가 X = {p, q}에서 같다
    for x in (p, q):
        assert x * x + m * x == a * x + b
    kind = r.choice(["a + b", "a − b", "ab"])
    ans = {"a + b": a + b, "a − b": a - b, "ab": a * b}[kind]
    wrong = [{"a + b": -a + b, "a − b": -a - b, "ab": -a * b}[kind], {"a + b": a - b, "a − b": a + b, "ab": a + b}[kind],
             {"a + b": (p + q) + b, "a − b": (p + q) - b, "ab": (p + q) * b}[kind], ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong)
    fx = pf([(1, "x^2"), (m, "x")])
    return dict(type="mc", prompt="집합 X = {%s, %s}를 정의역으로 하는 두 함수 f(x) = %s, g(x) = ax + b가 서로 같은 함수일 때, %s의 값은? (단, a, b는 상수이다.)" % (num(min(p, q)), num(max(p, q)), fx, kind),
                choices=ch, answer=an, why="f(%s) = g(%s), f(%s) = g(%s)에서 a = %d, b = %d." % (num(p), num(p), num(q), num(q), a, b), topic="서로 같은 함수", level="하")


def q3(r):
    a = r.choice([-3, -2, 2, 3]); b = r.randint(-4, 4)
    c = r.randint(-3, 3); d = r.randint(-3, 3)
    f = lambda x: a * x + b
    g = lambda x: x * x + c * x + d
    u, v = r.sample([-2, -1, 1, 2, 3], 2)
    ans = f(g(u)) + g(f(v))
    wrong = [g(f(u)) + f(g(v)), f(g(u)) + f(g(v)), g(f(u)) + g(f(v)), f(u) * g(u) + g(v) * f(v), ans + 2]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="두 함수 f(x) = %s, g(x) = %s에 대하여 (f∘g)(%s) + (g∘f)(%s)의 값은?" % (lin(a, b), pf([(1, "x^2"), (c, "x"), (d, "")]), num(u), num(v)),
                choices=ch, answer=an, why="(f∘g)(%s) = f(%d) = %d, (g∘f)(%s) = g(%d) = %d. 합 %d." % (num(u), g(u), f(g(u)), num(v), f(v), g(f(v)), ans),
                topic="합성함수의 함숫값", level="하")


def q4(r):
    while True:
        a = r.choice([-3, -2, 2, 3, 4]); b = r.randint(-6, 6)
        p, w = r.sample(range(-3, 5), 2)
        u, v = a * p + b, a * w + b
        t = r.choice([x for x in range(-3, 6) if x not in (p, w)])
        z = a * t + b
        if b != 0:
            break
    # f(p) = u, f^{-1}(v) = w → a, b → f^{-1}(z)
    A = F(v - u, w - p); B = u - A * p
    assert A == a and B == b and (z - B) / A == t
    wrong = [a * z + b, F(z + b, a), F(z, a), -t, t + 1, t - 1]
    wrong = [int(x) if F(x).denominator == 1 else F(x) for x in wrong]
    ch, an = mc(r, t, wrong)
    return dict(type="mc", prompt="일차함수 f(x) = ax + b에 대하여 f(%s) = %s, f^(−1)(%s) = %s일 때, f^(−1)(%s)의 값은? (단, a, b는 상수이다.)" % (num(p), num(u), num(v), num(w), num(z)),
                choices=ch, answer=an, why="f(%s) = %s이므로 두 식에서 a = %d, b = %d. f(k) = %s%s 풀면 k = %d." % (num(w), num(v), a, b, num(z), eul(z), t), topic="역함수의 함숫값", level="하")


def q5(r):
    while True:
        a = r.choice([-3, -2, -1, 1, 2, 3]); b = r.randint(-5, 5)
        p = r.randint(-3, 1); q = p + r.randint(2, 4)
        s, t = sorted([a * p + b, a * q + b])
        if b != 0:
            break
    # 일대일대응 X=[p,q] → Y=[s,t] 인 일차함수: 증가면 (p→s, q→t), 감소면 (p→t, q→s)
    sols = []
    for sgn in (1, -1):
        A = F(t - s, q - p) * sgn
        B = (s if sgn > 0 else t) - A * p
        sols.append((A, B))
    cond = "a > 0" if a > 0 else "a < 0"
    A, B = sols[0] if a > 0 else sols[1]
    assert (A, B) == (a, b)
    A2, B2 = sols[1] if a > 0 else sols[0]
    kind = r.choice(["a + b", "ab"])
    ans = a + b if kind == "a + b" else a * b
    w2 = A2 + B2 if kind == "a + b" else A2 * B2
    ch, an = mc(r, ans, [w2, -ans, a - b if kind == "a + b" else a + b, ans + 1, ans - 2])
    return dict(type="mc", prompt="두 집합 X = {x | %s ≤ x ≤ %s}, Y = {y | %s ≤ y ≤ %s}에 대하여 X에서 Y로의 함수 f(x) = ax + b가 일대일대응일 때, %s의 값은? (단, a, b는 상수이고, %s이다.)" % (num(p), num(q), num(s), num(t), kind, cond),
                choices=ch, answer=an, why="%s이므로 f(%s) = %s, f(%s) = %s. a = %d, b = %d." % (cond, num(p), num(s if a > 0 else t), num(q), num(t if a > 0 else s), a, b), topic="일대일대응", level="중")


def q6(r):
    n = r.choice([4, 5, 6])
    Y = range(1, n + 1)
    V = [("일대일함수", lambda f: len(set(f)) == 3),
         ("f(1) < f(2) < f(3)을 만족시키는 함수", lambda f: f[0] < f[1] < f[2]),
         ("f(1) ≤ f(2) ≤ f(3)을 만족시키는 함수", lambda f: f[0] <= f[1] <= f[2]),
         ("치역의 원소의 개수가 2인 함수", lambda f: len(set(f)) == 2),
         ("일대일함수 중 f(1) < f(3)을 만족시키는 함수", lambda f: len(set(f)) == 3 and f[0] < f[2]),
         ("f(1) + f(2) + f(3)이 홀수인 함수", lambda f: sum(f) % 2 == 1)]
    name, cond = r.choice(V)
    allf = list(itertools.product(Y, repeat=3))
    ans = sum(1 for f in allf if cond(f))
    ref = {0: n * (n - 1) * (n - 2), 1: comb(n, 3), 2: comb(n + 2, 3), 3: comb(n, 2) * 6, 4: n * (n - 1) * (n - 2) // 2,
           5: (n ** 3 - (n % 2) * 0) if False else None}
    idx = [v[0] for v in V].index(name)
    if ref.get(idx) is not None:
        assert ref[idx] == ans
    od, ev = (n + 1) // 2, n // 2
    how6 = [
        "f(1), f(2), f(3)이 서로 달라야 하므로 Y의 원소 %d개 중 3개를 골라 차례로 대응시킨다. %d × %d × %d = %d." % (n, n, n - 1, n - 2, ans),
        "Y에서 서로 다른 3개를 고르면 작은 수부터 f(1), f(2), f(3)으로 정해진다. %d개 중 3개를 고르는 조합의 수 %d." % (n, ans),
        "함숫값이 모두 다른 경우(3개를 골라 크기순) %d가지, 두 개만 같은 경우(2개를 고르고 f(1) = f(2) < f(3) 또는 f(1) < f(2) = f(3)) %d × 2 = %d가지, 모두 같은 경우 %d가지. %d + %d + %d = %d." % (
            comb(n, 3), comb(n, 2), 2 * comb(n, 2), n, comb(n, 3), 2 * comb(n, 2), n, ans),
        "치역이 될 두 원소를 고르는 방법 %d가지. X의 세 원소를 그 두 원소에 대응시키는 2^3 = 8가지 중 한 원소로만 가는 2가지를 빼면 6가지. %d × 6 = %d." % (comb(n, 2), comb(n, 2), ans),
        "일대일함수는 %d × %d × %d = %d개이고, 이 가운데 f(1) < f(3)인 것과 f(1) > f(3)인 것이 같은 수만큼 있으므로 %d ÷ 2 = %d." % (n, n - 1, n - 2, n * (n - 1) * (n - 2), n * (n - 1) * (n - 2), ans),
        "Y에 홀수 %d개, 짝수 %d개. 합이 홀수이려면 함숫값이 (홀, 홀, 홀)이거나 홀수가 하나뿐이어야 한다. %d^3 + 3 × %d × %d^2 = %d + %d = %d." % (od, ev, od, od, ev, od ** 3, 3 * od * ev * ev, ans)][idx]
    assert idx != 5 or ans == od ** 3 + 3 * od * ev * ev
    assert idx != 2 or ans == comb(n, 3) + 2 * comb(n, 2) + n
    wrong = [n ** 3, n * (n - 1) * (n - 2), comb(n, 3), comb(n + 2, 3), comb(n, 2) * 6, ans * 2, ans + n]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="두 집합 X = {1, 2, 3}, Y = {%s}에 대하여 X에서 Y로의 함수 f 중에서 %s의 개수는?" % (", ".join(map(str, Y)), name),
                choices=ch, answer=an, why=how6, topic="함수의 개수", level="중")


def q7(r):
    for _ in range(5000):
        m, n = r.sample([-3, -2, 2, 3, 4], 2)
        k = r.randint(-2, 3)
        a = r.choice([x for x in range(-8, 9) if x != 0])
        if (a * (n - 1)) % (m - 1):
            continue
        b = a * (n - 1) // (m - 1)
        v = m * k + a
        t = r.choice([x for x in range(-2, 4) if x != k])
        if b != 0 and abs(v) <= 20:
            break
    f = lambda x: m * x + a
    g = lambda x: n * x + b
    assert all(f(g(x)) == g(f(x)) for x in range(-5, 6))
    ans = g(t)
    bw = F(a * (m - 1), n - 1)
    w1 = n * t + bw
    ch, an = mc(r, ans, [w1, n * t - b, n * t + a, ans + n, -ans, ans - 1])
    return dict(type="mc", prompt="두 함수 f(x) = %s, g(x) = %s에 대하여 f∘g = g∘f이고 f(%s) = %s일 때, g(%s)의 값은? (단, a, b는 상수이다.)" % (pf([(m, "x"), (1, "a")]), pf([(n, "x"), (1, "b")]), num(k), num(v), num(t)),
                choices=ch, answer=an, why="f(%s) = %s에서 a = %d. f(g(x)) = g(f(x))에서 %db + a = %da + b, b = %d. g(%s) = %d." % (num(k), num(v), a, m, n, b, num(t), ans),
                topic="합성함수의 성질", level="중")


def comp(*fs_):
    def h(x):
        for f in reversed(fs_):
            x = f(x)
        return x
    return h


def q8(r):
    while True:
        a = r.choice([-2, 2, 3, -3, 4]); b = r.randint(-5, 5)
        c = r.choice([-2, 2, 3, -1]); d = r.randint(-5, 5)
        k = r.randint(-3, 4)
        f = lambda x: a * x + b; fi = lambda y: F(y - b, a)
        g = lambda x: c * x + d; gi = lambda y: F(y - d, c)
        gfi = lambda y: fi(gi(y))                  # (g∘f)^(-1)
        kind = r.randrange(2)
        if kind == 0:
            expr = "(f∘(g∘f)^(−1)∘f)(%s)" % num(k)
            ans = comp(f, gfi, f)(k)
            assert ans == gi(f(k))
            why = "f∘(g∘f)^(−1)∘f = f∘f^(−1)∘g^(−1)∘f = g^(−1)∘f이므로 g^(−1)(f(%s)) = g^(−1)(%d)." % (num(k), f(k))
        else:
            # (f^(-1)∘g)^(-1) = g^(-1)∘f
            inv_fig = lambda y: gi(f(y))
            assert all(fi(g(inv_fig(F(y)))) == y for y in range(-5, 6))
            expr = "((f^(−1)∘g)^(−1)∘f)(%s)" % num(k)
            ans = inv_fig(f(k))
            why = "(f^(−1)∘g)^(−1) = g^(−1)∘f이므로 g^(−1)(f(f(%s))) = g^(−1)(%d)." % (num(k), f(f(k)))
        if F(ans).denominator == 1 and b != 0 and d != 0 and abs(ans) <= 40:
            break
    ans = int(ans)
    wrong = [gi(k), fi(g(k)), f(g(k)), g(f(k)), ans + 1, -ans]
    wrong = [int(x) if F(x).denominator == 1 else F(x) for x in wrong]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="두 함수 f(x) = %s, g(x) = %s에 대하여 %s의 값은?" % (lin(a, b), lin(c, d), expr),
                choices=ch, answer=an, why=why.rstrip(".") + " = %d." % ans, topic="역함수와 합성함수", level="중")


def q9(r):
    while True:
        p = r.randint(-2, 2); q = r.randint(-3, 3)
        f = lambda x: x * x - 2 * p * x + q
        t2 = p + r.randint(1, 3)
        t1 = f(t2)
        if t1 < p + 1 or t1 > 12:
            continue
        m = f(t1)
        if m <= 40:
            break
    lo_ = q - p * p
    assert t1 >= p and t2 >= p and m >= lo_ and t1 >= lo_
    # 역함수: f(x) = y, x ≥ p 인 해 하나
    finv = lambda y: [x for x in range(p, 100) if f(x) == y]
    assert finv(m) == [t1] and finv(t1) == [t2]
    ans = t2
    ch, an = mc(r, ans, [2 * p - t2, t1, 2 * p - t1, ans + 1, f(m) if f(m) < 60 else ans + 3])
    return dict(type="mc", prompt="두 집합 X = {x | x ≥ %s}, Y = {y | y ≥ %s}에 대하여 X에서 Y로의 함수 f(x) = %s의 역함수를 g(x)라 할 때, (g∘g)(%s)의 값은?" % (num(p), num(lo_), pf([(1, "x^2"), (-2 * p, "x"), (q, "")]), num(m)),
                choices=ch, answer=an, why="g(%s) = k라 하면 f(k) = %s (k ≥ %s)에서 k = %s. 다시 g(%s) = l이라 하면 f(l) = %s (l ≥ %s)에서 l = %s. 따라서 (g∘g)(%s) = %s." % (num(m), num(m), num(p), num(t1), num(t1), num(t1), num(p), num(t2), num(m), num(t2)),
                topic="역함수 구하기 (정의역 주의)", level="중상")


def q10(r):
    X = [1, 2, 3, 4]
    perms = list(itertools.permutations(X))
    for _ in range(2000):
        s = perms[r.randrange(24)]
        f = lambda x, s=s: s[x - 1]
        fi = lambda y, s=s: s.index(y) + 1
        cand = []
        for a in X:
            cand.append(("(f∘f)(%d) = %d" % (a, f(f(a))), lambda t, a=a, v=f(f(a)): t[t[a - 1] - 1] == v, 1))
            cand.append(("f^(−1)(%d) = %d" % (a, fi(a)), lambda t, a=a, v=fi(a): t.index(a) + 1 == v, 1))
            cand.append(("f(%d) = %d" % (a, f(a)), lambda t, a=a, v=f(a): t[a - 1] == v, 2))
        for a, b in itertools.combinations(X, 2):
            cand.append(("f(%d) + f(%d) = %d" % (a, b, f(a) + f(b)), lambda t, a=a, b=b, v=f(a) + f(b): t[a - 1] + t[b - 1] == v, 1))
        r.shuffle(cand)
        chosen = []
        alive = perms
        for c in cand:
            if c[2] == 2 and any(x[2] == 2 for x in chosen):
                continue
            nxt = [t for t in alive if c[1](t)]
            if len(nxt) < len(alive):
                chosen.append(c); alive = nxt
            if len(alive) == 1:
                break
        if len(alive) == 1 and len(chosen) == 3:
            break
    assert alive == [s]
    u, v = r.sample(X, 2)
    ans = f(u) + fi(v)
    if any(c[0] in ("f(%d) = %d" % (u, f(u)),) for c in chosen):
        pass
    ch, an = mc(r, ans, [f(u) + f(v), fi(u) + fi(v), fi(u) + f(v), ans + 1, ans - 1], lo=0)
    lines = ["(%s) %s" % ("가나다"[i], c[0]) for i, c in enumerate(chosen)]
    return dict(type="mc", prompt="집합 X = {1, 2, 3, 4}에 대하여 X에서 X로의 함수 f가 일대일대응이고 다음 조건을 만족시킨다. f(%d) + f^(−1)(%d)의 값은?" % (u, v),
                box={"title": "", "lines": lines}, choices=ch, answer=an,
                why="조건을 모두 만족시키는 일대일대응은 f(1), f(2), f(3), f(4) = %s 하나뿐이다. f(%d) = %d, f^(−1)(%d) = %d." % (", ".join(map(str, s)), u, f(u), v, fi(v)),
                topic="일대일대응과 역함수", level="중상")


def solve_pl(V, y):
    """[0,4]에서 꺾은선 f(i)=V[i]에 대해 f(x)=y 의 해 집합(정확한 분수)"""
    out = set()
    for i in range(4):
        y0, y1 = V[i], V[i + 1]
        if min(y0, y1) <= y <= max(y0, y1):
            out.add(i + F(y - y0, y1 - y0))
    return out


def graph_svg(V):
    s, ox, oy = 30, 24, 14
    W, H = ox + 4 * s + 22, oy + 4 * s + 26
    X = lambda x: ox + x * s
    Y = lambda y: oy + (4 - y) * s
    g = []
    for i in range(1, 5):
        g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#999" stroke-dasharray="2,2"/>' % (X(i), Y(0), X(i), Y(4)))
        g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#999" stroke-dasharray="2,2"/>' % (X(0), Y(i), X(4), Y(i)))
        g.append('<text x="%d" y="%d" font-size="11" text-anchor="middle">%d</text>' % (X(i), Y(0) + 13, i))
        g.append('<text x="%d" y="%d" font-size="11" text-anchor="end">%d</text>' % (X(0) - 4, Y(i) + 4, i))
    g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (X(0), Y(0), X(4) + 14, Y(0)))
    g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (X(0), Y(0), X(0), Y(4) - 10))
    g.append('<text x="%d" y="%d" font-size="11">x</text>' % (X(4) + 15, Y(0) + 4))
    g.append('<text x="%d" y="%d" font-size="11">y</text>' % (X(0) + 4, Y(4) - 6))
    g.append('<text x="%d" y="%d" font-size="11" text-anchor="end">O</text>' % (X(0) - 3, Y(0) + 13))
    pts = " ".join("%d,%d" % (X(i), Y(V[i])) for i in range(5))
    g.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="1.6"/>' % pts)
    for i in range(5):
        g.append('<circle cx="%d" cy="%d" r="2.2" fill="#000"/>' % (X(i), Y(V[i])))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(g))


def q11(r):
    for _ in range(5000):
        V = [r.randint(0, 4) for _ in range(5)]
        if any(V[i] == V[i + 1] for i in range(4)) or len(set(V)) < 4:
            continue
        c = r.choice([1, 2, 3, F(1, 2), F(3, 2), F(5, 2)])
        T = solve_pl(V, c)
        sols = set()
        for t in T:
            sols |= solve_pl(V, t)
        n = len(sols)
        if 4 <= n <= 9:
            break
    # 검산: 분모 288 격자에서 직접 f(f(x)) = c 확인
    def fv(x):
        i = min(int(x), 3)
        return V[i] + (V[i + 1] - V[i]) * (x - i)
    brute = [F(j, 288) for j in range(0, 4 * 288 + 1) if fv(fv(F(j, 288))) == c]
    assert set(brute) == sols, (V, c)
    ch, an = mc(r, n, [len(T), n + 1, n - 1, 2 * len(T), n + 2], lo=0)
    return dict(type="mc", prompt="닫힌구간 [0, 4]에서 정의된 함수 y = f(x)의 그래프가 그림과 같다. 방정식 (f∘f)(x) = %s의 서로 다른 실근의 개수는? (단, 그래프는 점 (0, %d), (1, %d), (2, %d), (3, %d), (4, %d)를 차례로 이은 꺾은선이다.)" % ((nfs(c),) + tuple(V)),
                figure=graph_svg(V), choices=ch, answer=an,
                why="f(t) = %s인 t는 %s. 각 t에 대해 f(x) = t의 해를 세면 모두 %d개." % (plain(c), ", ".join(plain(t) for t in sorted(T)), n),
                topic="합성함수와 그래프 · 모의고사 변형", level="상")


def q12(r):
    n = r.choice([4, 5])
    X = list(range(1, n + 1))
    allf = list(itertools.product(X, repeat=n))
    V = [("X의 모든 원소 x에 대하여 (f∘f)(x) = x", lambda f: all(f[f[x] - 1] == x + 1 for x in range(n))),
         ("X의 모든 원소 x에 대하여 (f∘f)(x) = f(x)", lambda f: all(f[f[x] - 1] == f[x] for x in range(n))),
         ("X의 모든 원소 x에 대하여 (f∘f)(x) = x이고, f(1) ≠ 1", lambda f: all(f[f[x] - 1] == x + 1 for x in range(n)) and f[0] != 1),
         ("f는 일대일대응이고, X의 모든 원소 x에 대하여 f(x) ≠ x", lambda f: len(set(f)) == n and all(f[x] != x + 1 for x in range(n))),
         ("X의 모든 원소 x에 대하여 (f∘f∘f)(x) = x", lambda f: all(f[f[f[x] - 1] - 1] == x + 1 for x in range(n))),
         ("X의 모든 원소 x에 대하여 (f∘f)(x) = x이고, f(x) = x인 x가 오직 하나", lambda f: all(f[f[x] - 1] == x + 1 for x in range(n)) and sum(f[x] == x + 1 for x in range(n)) == 1),
         ("함수 f∘f가 상수함수", lambda f: len({f[f[x] - 1] for x in range(n)}) == 1)]
    while True:
        name, cond = r.choice(V)
        ans = sum(1 for f in allf if cond(f))
        if ans >= 2:
            break
    vi = [v_[0] for v_ in V].index(name)
    inv = lambda m_: sum(comb(m_, 2 * j) * (factorial(2 * j) // (2 ** j * factorial(j))) for j in range(m_ // 2 + 1))   # (f∘f)(x) = x 인 함수의 개수
    pairs = lambda j: factorial(2 * j) // (2 ** j * factorial(j))                                                              # 2j개를 둘씩 짝짓는 방법
    if vi == 0:
        parts = ["서로 바뀌는 쌍이 %d개: %d가지" % (j, comb(n, 2 * j) * pairs(j)) for j in range(n // 2 + 1)]
        assert ans == inv(n)
        how12 = "f(f(x)) = x이면 각 원소는 자기 자신으로 가거나(f(a) = a) 다른 원소와 서로 바뀐다(f(a) = b, f(b) = a). %s. 모두 %d개." % (", ".join(parts), ans)
    elif vi == 1:
        parts = ["치역의 원소가 %d개: %d × %d^%d = %d" % (k_, comb(n, k_), k_, n - k_, comb(n, k_) * k_ ** (n - k_)) for k_ in range(1, n + 1)]
        assert ans == sum(comb(n, k_) * k_ ** (n - k_) for k_ in range(1, n + 1))
        how12 = "f(f(x)) = f(x)이면 치역의 원소 y는 모두 f(y) = y이다. 치역이 될 원소를 고르고, 나머지 원소는 치역의 원소 중 하나로 보낸다. %s. 모두 %d개." % (", ".join(parts), ans)
    elif vi == 2:
        assert ans == inv(n) - inv(n - 1)
        how12 = "f(f(x)) = x인 함수는 각 원소가 자기 자신으로 가거나 둘씩 서로 바뀌는 함수로 %d개. 이 중 f(1) = 1인 것은 나머지 %d개의 원소로 만드는 %d개. %d − %d = %d." % (inv(n), n - 1, inv(n - 1), inv(n), inv(n - 1), ans)
    elif vi == 3:
        how12 = "f(1)이 될 수 있는 값은 %d가지. f(1) = k일 때 f(k) = 1인 경우와 f(k) ≠ 1인 경우로 나누어 수형도로 세면 f(1)의 값 하나마다 %d가지. %d × %d = %d." % (n - 1, ans // (n - 1), n - 1, ans // (n - 1), ans)
        assert ans % (n - 1) == 0
    elif vi == 4:
        c3 = comb(n, 3) * 2
        assert ans == 1 + c3
        how12 = "f(f(f(x))) = x이면 f는 일대일대응이고, 각 원소는 자기 자신으로 가거나 세 원소가 a → b → c → a로 돈다(둘이 서로 바뀌면 세 번 합성해 제자리로 오지 않는다). 모두 제자리 1가지, 세 원소가 도는 경우 %d × 2 = %d가지(도는 방향 2가지). 1 + %d = %d." % (comb(n, 3), c3, c3, ans)
    elif vi == 5:
        assert ans == n * pairs((n - 1) // 2)
        how12 = "f(f(x)) = x이면 각 원소는 제자리이거나 둘씩 서로 바뀐다. 제자리인 원소 하나를 고르는 방법 %d가지, 나머지 %d개를 둘씩 짝짓는 방법 %d가지. %d × %d = %d." % (n, n - 1, pairs((n - 1) // 2), n, pairs((n - 1) // 2), ans)
    else:
        parts = ["k = %d: %d × %d^%d = %d" % (k_, comb(n - 1, k_ - 1), k_ - 1, n - k_, comb(n - 1, k_ - 1) * (k_ - 1) ** (n - k_)) for k_ in range(2, n + 1)]
        tot_ = sum(comb(n - 1, k_ - 1) * (k_ - 1) ** (n - k_) for k_ in range(2, n + 1))
        assert ans == n * tot_
        how12 = ("(f∘f)(x) = c(상수)라 하면 f(f(f(c))) = f(c)이고 왼쪽은 (f∘f)(f(c)) = c이므로 f(c) = c이다. 또 모든 x에 대해 f(f(x)) = c이므로 f(x)는 'f의 값이 c인 원소'여야 한다. "
                 "f의 값이 c인 원소가 c를 포함해 k개일 때(나머지 k − 1개를 고름), 그 밖의 %d − k개는 c가 아닌 k − 1개 중 하나로 간다. %s, 합 %d. c를 고르는 방법 %d가지를 곱하면 %d × %d = %d.") % (
            n, ", ".join(parts), tot_, n, n, tot_, ans)
    perm = factorial(n)
    ch, an = mc(r, ans, [perm, ans + n, ans - 2, ans * 2, n ** 2, 2 ** n], lo=0)
    return dict(type="mc", prompt="집합 X = {%s}에 대하여 X에서 X로의 함수 f 중에서 다음 조건을 만족시키는 함수의 개수는?\n(조건) %s이다." % (", ".join(map(str, X)), name),
                choices=ch, answer=an, why=how12, topic="함수의 개수 · 모의고사 변형", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a = r.choice([-3, -2, 2, 3]); b = r.randint(-5, 5)
        p, q = r.randint(-4, 4), r.randint(-6, 6)
        t = r.randint(-3, 3)
        k = a * t + b
        if b != 0:
            break
    f = lambda x: a * x + b
    h = lambda x: x * x + p * x + q
    g = lambda y: h(F(y - b, a))
    assert all(g(f(x)) == h(x) for x in range(-5, 6))
    ans = g(k)
    assert F(ans).denominator == 1
    ans = int(ans)
    return dict(type="short", prompt="두 함수 f(x) = %s, g(x)에 대하여 (g∘f)(x) = %s일 때, g(%s)의 값을 구하시오." % (lin(a, b), pf([(1, "x^2"), (p, "x"), (q, "")]), num(k)),
                answer=str(ans), accept=[str(ans)], why="f(x) = %s인 x = %d이므로 g(%s) = (g∘f)(%d) = %d." % (num(k), t, num(k), t, ans),
                topic="합성함수에서 함수 구하기", level="중")


def s14(r):
    p = r.randint(-3, 2); q = p + r.randint(4, 8)
    rr = r.randint(-4, 4)
    ok = []
    for a in range(p - 10, q + 11):
        s1, s2 = a - p, q - a
        # 두 직선이 (0, rr)에서 만나고 기울기 부호가 같아야 일대일대응(실수 전체 → 실수 전체)
        mono = s1 * s2 > 0
        # 검산: 정수 점에서 값이 겹치는지 / 치역이 전체인지
        xs = list(range(-30, 31))
        fv = [(s1 * x + rr) if x >= 0 else (s2 * x + rr) for x in xs]
        inj = len(set(fv)) == len(fv) and all((fv[i + 1] - fv[i]) * (fv[1] - fv[0]) > 0 for i in range(len(fv) - 1))
        assert inj == mono, a
        if mono:
            ok.append(a)
    assert ok == list(range(p + 1, q))
    cnt = len(ok)
    f1 = "(a %s %d)x%s" % ("−" if p >= 0 else "+", abs(p), "" if rr == 0 else (" + %d" % rr if rr > 0 else " − %d" % -rr)) if p != 0 else "ax%s" % ("" if rr == 0 else (" + %d" % rr if rr > 0 else " − %d" % -rr))
    f2 = "(%d − a)x%s" % (q, "" if rr == 0 else (" + %d" % rr if rr > 0 else " − %d" % -rr)) if q != 0 else "−ax"
    prompt = "실수 전체의 집합에서 정의된 함수 f가\n  f(x) = %s (x ≥ 0),  f(x) = %s (x < 0)\n일 때, f가 일대일대응이 되도록 하는 정수 a의 개수를 구하시오. (풀이 과정을 쓰시오.)" % (f1, f2)
    model = ("두 식은 x = 0에서 값이 %s로 같아 그래프가 이어진다. 일대일대응이 되려면 두 직선의 기울기 a %s %d와 %d − a의 부호가 같아야 한다(둘 다 양수). "
             "(a %s %d)(%d − a) > 0에서 %s < a < %s. 정수 a는 %s로 %d개.") % (
        num(rr), "−" if p >= 0 else "+", abs(p), q, "−" if p >= 0 else "+", abs(p), q, num(p), num(q), ", ".join(map(num, ok)), cnt)
    return dict(type="essay", prompt=prompt, answer="%d개" % cnt, h=46, model=model,
                keyPoints=["x = 0에서 이어짐", "두 기울기 부호가 같음", "%s < a < %s" % (num(p), num(q)), "%d개" % cnt],
                rubric=[{"text": "x = 0에서 두 식의 값이 같아 그래프가 끊어지지 않음을 확인", "points": 2},
                        {"text": "두 직선의 기울기의 부호가 같아야 함 (a %s %d)(%d − a) > 0" % ("−" if p >= 0 else "+", abs(p), q), "points": 3},
                        {"text": "%s < a < %s" % (num(p), num(q)), "points": 2},
                        {"text": "정수 a의 개수 %d" % cnt, "points": 1}],
                topic="일대일대응이 되는 조건", level="중상")


def s15(r):
    while True:
        a = r.choice([-3, -2, 2, 3]); b = r.randint(-5, 5)
        c = r.randint(-6, 4); w = r.randint(1, 4)
        Mv = c + w * w
        if b != 0:
            break
    fi = lambda y: F(y - b, a)
    g = lambda x: x * x + c
    ts = sorted([b + a * w, b - a * w])
    assert all(g(fi(t)) == Mv for t in ts)
    # 이차방정식이므로 해는 최대 2개 — 다른 정수 t 에서는 성립 안 함
    assert [t for t in range(-80, 81) if g(fi(t)) == Mv] == ts
    finv = pf([(F(1, a), "x"), (F(-b, a), "")])
    prompt = ("두 함수 f(x) = %s, g(x) = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) f의 역함수 f^(−1)(x)를 구하시오.\n(2) (g∘f^(−1))(t) = %d%s 만족시키는 실수 t의 값을 모두 구하시오.") % (lin(a, b), pf([(1, "x^2"), (c, "")]), Mv, eul(Mv))
    model = ("(1) y = %s를 x에 대하여 풀면 x = %s. x와 y를 바꾸면 f^(−1)(x) = %s. "
             "(2) g(f^(−1)(t)) = (%s)^2%s = %d에서 (%s)^2 = %d, %s = ±%d. 따라서 t = %s, %s.") % (
        lin(a, b), pf([(F(1, a), "y"), (F(-b, a), "")]), finv, pf([(F(1, a), "t"), (F(-b, a), "")]), ("" if c == 0 else " + %d" % c if c > 0 else " − %d" % -c), Mv,
        pf([(F(1, a), "t"), (F(-b, a), "")]), w * w, pf([(F(1, a), "t"), (F(-b, a), "")]), w, num(ts[0]), num(ts[1]))
    return dict(type="essay", prompt=prompt, answer="(1) f^(−1)(x) = %s (2) t = %s, %s" % (finv, num(ts[0]), num(ts[1])), h=56, model=model,
                keyPoints=["x, y 바꾸기", "(1) %s" % finv, "(%s)^2 = %d" % (pf([(F(1, a), "t"), (F(-b, a), "")]), w * w), "(2) %s, %s" % (num(ts[0]), num(ts[1]))],
                rubric=[{"text": "y = f(x)를 x에 대하여 풀고 x와 y를 바꿈", "points": 2},
                        {"text": "(1) f^(−1)(x) = %s" % finv, "points": 3},
                        {"text": "(2) g(f^(−1)(t)) = %d%s t에 대한 방정식으로 세움" % (Mv, eul(Mv)), "points": 3},
                        {"text": "(2) t = %s, %s (두 값 모두)" % (num(ts[0]), num(ts[1])), "points": 2}],
                topic="역함수와 합성함수", level="상")


def s16(r):
    r1, r2 = r.choice([(r1, r2) for r1 in range(1, 7) for r2 in range(r1 + 1, 11) if r1 + r2 <= 12])
    n = r1 + r2
    c = r1 * r2
    # (1) 교점이 서로 다른 두 개가 되는 c 의 범위: 0 ≤ c < n^2/4 (전수 점검)
    def count(cv):
        D = n * n - 4 * cv
        if D < 0:
            return 0
        import math
        sd = math.sqrt(float(D))
        roots = {round((n - sd) / 2, 9), round((n + sd) / 2, 9)}
        return sum(1 for x in roots if x >= -1e-12)
    hi_ = F(n * n, 4)
    for i in range(-40, 4 * n * n // 4 + 40):
        cv = F(i, 4)
        assert (count(cv) == 2) == (0 <= cv < hi_), (n, cv)
    # (2) P(r1, r1), Q(r2, r2), R(n, 0) 넓이
    P, Q, R = (r1, r1), (r2, r2), (n, 0)
    area = abs(F((Q[0] - P[0]) * (R[1] - P[1]) - (R[0] - P[0]) * (Q[1] - P[1]), 2))
    assert area == F(n * (r2 - r1), 2)
    fx = "[[1/%d]](x^2 + c)" % n
    prompt = ("함수 f(x) = %s (x ≥ 0)의 역함수를 g(x)라 할 때, 다음 물음에 답하시오. (단, c는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 두 함수 y = f(x), y = g(x)의 그래프가 서로 다른 두 점에서 만나도록 하는 c의 값의 범위를 구하시오.\n"
              "(2) c = %d일 때, 두 그래프의 두 교점과 점 (%d, 0)을 꼭짓점으로 하는 삼각형의 넓이를 구하시오.") % (fx, c, n)
    model = ("x ≥ 0에서 f는 증가하므로 y = f(x)와 y = g(x)의 교점은 직선 y = x 위에 있다. f(x) = x에서 x^2 − %dx + c = 0이 서로 다른 두 음이 아닌 실근을 가져야 한다. "
             "(1) 판별식 %d − 4c > 0, 두 근의 곱 c ≥ 0이므로 0 ≤ c < %s. "
             "(2) c = %d이면 x^2 − %dx + %d = 0에서 x = %d, %d. 교점 (%d, %d), (%d, %d). 두 교점 사이의 거리 %s√{2}, 점 (%d, 0)과 직선 y = x 사이의 거리 [[%d/√{2}]]이므로 넓이는 %s.") % (
        n, n * n, fs(hi_), c, n, c, r1, r2, r1, r1, r2, r2, "" if r2 - r1 == 1 else r2 - r1, n, n, fs(area))
    return dict(type="essay", prompt=prompt, answer="(1) 0 ≤ c < %s (2) %s" % (plain(hi_), plain(area)), h=70, model=model,
                keyPoints=["교점은 y = x 위", "x^2 − %dx + c = 0" % n, "(1) 0 ≤ c < %s" % plain(hi_), "교점 (%d, %d), (%d, %d)" % (r1, r1, r2, r2), "(2) %s" % plain(area)],
                rubric=[{"text": "f가 증가함수이므로 두 그래프의 교점이 직선 y = x 위에 있음을 앎", "points": 3},
                        {"text": "f(x) = x에서 이차방정식 x^2 − %dx + c = 0을 세움" % n, "points": 2},
                        {"text": "(1) 판별식과 근의 조건으로 0 ≤ c < %s" % plain(hi_), "points": 3},
                        {"text": "(2) 두 교점 (%d, %d), (%d, %d)를 구함" % (r1, r1, r2, r2), "points": 3},
                        {"text": "(2) 삼각형의 넓이 %s" % plain(area), "points": 3}],
                topic="역함수의 그래프와 교점", level="최상")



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
