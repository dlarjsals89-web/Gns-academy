#!/usr/bin/env python3
"""공수2-05 집합과 명제 (h2-set) ③ 응용·심화 학교 시험형 생성기 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분.
모든 정답은 코드로 계산하고, 가능한 곳은 전수 조사(부분집합·진리값 표·격자 점검)로 한 번 더 확인한다."""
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


META = dict(unit="h2-set", tag="공수2-05", title="집합과 명제", grade="공통수학2")
M = "−"


def pf(terms):
    """[(계수, '문자'), ...] → 'x^2 − 3x + 2' (계수 1 생략, 0 항 생략)"""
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


def sset(xs):
    xs = sorted(xs)
    return "{" + ", ".join(num(x) for x in xs) + "}" if xs else "∅"


def num(x):
    return (M + str(-x)) if x < 0 else str(x)


def subsets(U):
    U = list(U)
    for k in range(1 << len(U)):
        yield frozenset(U[i] for i in range(len(U)) if k >> i & 1)


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


# ------------------------------------------------------------------ 선택형
def q1(r):
    """원소와 집합 — ∈, ⊂ 의 구별 (옳지 않은 것)"""
    pool_sets = [frozenset(), frozenset({1}), frozenset({2}), frozenset({1, 2}), frozenset({2, 3}), frozenset({1, 3})]

    def disp(o):
        return str(o) if isinstance(o, int) else sset(o)
    for _ in range(500):
        A = set(r.sample([1, 2, 3], r.choice([2, 3])) + r.sample(pool_sets, r.choice([1, 2])))
        st = {}

        def add(t, v):
            assert st.get(t, v) == v
            st[t] = v
        for o in [1, 2, 3, 4] + pool_sets:
            add("%s ∈ A" % disp(o), o in A)
            add("{%s} ⊂ A" % disp(o), o in A)
        for o in pool_sets:
            add("%s ⊂ A" % disp(o), all(i in A for i in o))
        add("n(A) = %d" % len(A), True)
        add("n(A) = %d" % (len(A) + 1), False)
        T = [t for t, v in st.items() if v]
        Fa = [t for t, v in st.items() if not v]
        # 함정 문장 우선: {..} ⊂ A, {..} ∈ A, ∅
        Fa_trap = [t for t in Fa if "{" in t or "∅" in t]
        if len(T) >= 6 and Fa_trap:
            break
    trap_T = [t for t in T if "{" in t or "∅" in t]
    tr = r.sample(trap_T, 2) if len(trap_T) >= 2 else r.sample(T, 2)
    tr += r.sample([t for t in T if t not in tr], 2)
    bad = r.choice(Fa_trap)
    opts = tr[:]
    k = _zpos(r)
    opts.insert(k, bad)
    assert sum(1 for o in opts if not st[o]) == 1 and len(set(opts)) == 5
    Ad = "{" + ", ".join(disp(o) for o in sorted(A, key=lambda o: (not isinstance(o, int), str(o) if not isinstance(o, int) else "%03d" % o))) + "}"
    return dict(type="mc", prompt="집합 A = %s에 대하여 다음 중 옳지 않은 것은?" % Ad, choices=opts, answer=str(k + 1),
                why="A의 원소는 %s이다. ‘%s’는 거짓이다." % (Ad[1:-1], bad), topic="원소와 집합의 포함 관계", level="하")


def q2(r):
    n = r.choice([5, 6, 7])
    U = list(range(1, n + 1))
    kind = r.choice(["포함", "짝수"])
    if kind == "포함":
        a, b, c = r.sample(U, 3)
        cnt = sum(1 for S in subsets(U) if a in S and b in S and c not in S)
        assert cnt == 2 ** (n - 3)
        txt = "%d, %d는 반드시 원소로 갖고 %d는 원소로 갖지 않는 부분집합의 개수는?" % (min(a, b), max(a, b), c)
        wrong = [2 ** (n - 2), 2 ** (n - 1), 2 ** n - 2 ** (n - 3), 2 ** (n - 3) - 1, n - 3]
        why = "%d, %d, %d를 뺀 나머지 %d개의 원소로 만든 부분집합의 개수: 2^(%d) = %d." % (a, b, c, n - 3, n - 3, cnt)
    else:
        ev = sum(1 for x in U if x % 2 == 0)
        cnt = sum(1 for S in subsets(U) if any(x % 2 == 0 for x in S))
        assert cnt == 2 ** n - 2 ** (n - ev)
        txt = "짝수를 적어도 하나 원소로 갖는 부분집합의 개수는?"
        wrong = [2 ** n - 2 ** ev, 2 ** (n - ev), 2 ** n - 2 ** (n - ev) - 1, 2 ** n - 1, 2 ** (n - 1)]
        why = "전체 2^(%d)개에서 홀수만으로 된 부분집합 2^(%d)개를 뺀다: %d." % (n, n - ev, cnt)
    ch, a_ = mc(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="집합 A = {%s}의 부분집합 중에서 %s" % (", ".join(map(str, U)), txt), choices=ch, answer=a_,
                why=why, topic="부분집합의 개수", level="하")


def q3(r):
    while True:
        N = r.choice([12, 15, 18, 20])
        m = r.choice([12, 18, 20, 24, 30, 36])
        k = r.choice([2, 3, 4])
        U = set(range(1, N + 1))
        A = {x for x in U if m % x == 0}
        B = {x for x in U if x % k == 0}
        ops = {
            "A ∩ B^(C)": A - B,
            "A^(C) ∩ B": B - A,
            "(A ∪ B) − (A ∩ B)": (A | B) - (A & B),
            "A − B": A - B,
        }
        name = r.choice(list(ops))
        S = ops[name]
        if 2 <= len(S) <= 8 and A & B:
            break
    kind = r.choice(["개수", "합"])
    val = len(S) if kind == "개수" else sum(S)
    f = len if kind == "개수" else sum
    wrong = [f(A & B), f(A | B), f(A - B) if name != "A − B" and name != "A ∩ B^(C)" else f(B - A), f(U - (A | B)), f((A | B) - (A & B)), f(A)]
    ch, a = mc(r, val, wrong, lo=0)
    q = "집합 %s의 원소의 개수는?" % name if kind == "개수" else "집합 %s의 모든 원소의 합은?" % name
    return dict(type="mc", prompt="전체집합 U = {x | x는 %d 이하의 자연수}의 두 부분집합 A = {x | x는 %d의 약수}, B = {x | x는 %d의 배수}에 대하여 %s" % (N, m, k, q),
                choices=ch, answer=a, why="A = %s, B = %s이므로 %s = %s." % (sset(A), sset(B), name, sset(S)), topic="집합의 연산", level="하")


def q4(r):
    while True:
        N = r.choice([30, 32, 35, 36, 40])
        a, b = r.randint(12, N - 8), r.randint(10, N - 10)
        c = r.randint(2, 8)
        both = a + b - (N - c)
        if 2 <= both < min(a, b) - 1:
            break
    kind = r.choice(["둘 다", "수학만", "하나만"])
    ans = {"둘 다": both, "수학만": a - both, "하나만": a + b - 2 * both}[kind]
    q = {"둘 다": "두 과목을 모두 좋아하는 학생 수는?", "수학만": "수학만 좋아하는 학생 수는?", "하나만": "두 과목 중 한 과목만 좋아하는 학생 수는?"}[kind]
    wrong = [both, a - both, b - both, a + b - 2 * both, N - c, a + b - N, both + c]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="어느 반 학생 %d명 중에서 수학을 좋아하는 학생은 %d명, 영어를 좋아하는 학생은 %d명이고, 두 과목을 모두 좋아하지 않는 학생은 %d명이다. 이 반에서 %s" % (N, a, b, c, q),
                choices=ch, answer=an, why="n(A∪B) = %d − %d = %d, n(A∩B) = %d + %d − %d = %d." % (N, c, N - c, a, b, N - c, both),
                topic="유한집합의 원소의 개수", level="하")


# ---- 명제 판별용: 실수 격자 / 자연수 범위에서 반례를 찾는다
G1 = [F(i, 4) for i in range(-48, 49)]
G2 = [F(i, 2) for i in range(-24, 25)]


def holds1(p, q):
    return all(q(x) for x in G1 if p(x))


def holds2(p, q):
    return all(q(x, y) for x in G2 for y in G2 if p(x, y))


def prop_pool(r):
    """(문장, 참/거짓) — 각 문장의 참·거짓을 수학적으로 알고, 격자 점검과 맞는지 assert"""
    out = []
    m, n = r.choice([(2, 6), (3, 12), (4, 12), (6, 18), (4, 8), (3, 9)])
    for (a, b) in [(m, n), (n, m)]:
        exp = b % a == 0
        chk = all(b % x == 0 for x in range(1, 200) if a % x == 0)
        assert chk == exp
        out.append(("x가 %d의 약수이면 x는 %d의 약수이다." % (a, b), exp))
        exp2 = a % b == 0
        chk2 = all(x % b == 0 for x in range(1, 2000) if x % a == 0)
        assert chk2 == exp2
        out.append(("x가 %d의 배수이면 x는 %d의 배수이다." % (a, b), exp2))
    c = r.choice([2, 3, 4, 5])
    assert not holds1(lambda x: x * x == c * c, lambda x: x == c)
    out.append(("x^2 = %d이면 x = %d이다." % (c * c, c), False))
    assert holds1(lambda x: x == c, lambda x: x * x == c * c)
    out.append(("x = %s이면 x^2 = %d이다." % (num(-c), c * c), True))
    for cc in (c, -c):
        exp = cc >= 0
        assert holds1(lambda x: x > cc, lambda x: x * x > cc * cc) == exp
        out.append(("x > %s이면 x^2 > %d이다." % (num(cc), cc * cc), exp))
    assert holds2(lambda x, y: x + y > 2 * c, lambda x, y: x > c or y > c)
    out.append(("x + y > %d이면 x > %d 또는 y > %d이다." % (2 * c, c, c), True))
    assert not holds2(lambda x, y: x + y > 2 * c, lambda x, y: x > c and y > c)
    out.append(("x + y > %d이면 x > %d이고 y > %d이다." % (2 * c, c, c), False))
    assert not holds2(lambda x, y: x * y > 0, lambda x, y: x > 0 and y > 0)
    out.append(("xy > 0이면 x > 0이고 y > 0이다.", False))
    assert not holds2(lambda x, y: x * y == 0, lambda x, y: x == 0)
    out.append(("xy = 0이면 x = 0이다.", False))
    assert holds2(lambda x, y: x == 0 and y == 0, lambda x, y: x * y == 0) and holds2(lambda x, y: x * x + y * y == 0, lambda x, y: x == 0 and y == 0)
    out.append(("x^2 + y^2 = 0이면 x = 0이고 y = 0이다.", True))
    assert holds1(lambda x: abs(x) < c, lambda x: x < c) and not holds1(lambda x: x < c, lambda x: abs(x) < c)
    out.append(("|x| < %d이면 x < %d이다." % (c, c), True))
    out.append(("x < %d이면 |x| < %d이다." % (c, c), False))
    assert not holds1(lambda x: x <= c, lambda x: x * x <= c * c)
    out.append(("x ≤ %d이면 x^2 ≤ %d이다." % (c, c * c), False))
    assert not holds2(lambda x, y: x > y, lambda x, y: x * x > y * y)
    out.append(("x > y이면 x^2 > y^2이다.", False))
    return out


def q5(r):
    pool = prop_pool(r)
    want = r.choice([True, False])
    good = [t for t, v in pool if v == want]
    bad = [t for t, v in pool if v != want]
    key = r.choice(good)
    opts = r.sample(bad, 4)
    k = _zpos(r)
    opts.insert(k, key)
    return dict(type="mc", prompt="다음 명제 중 %s인 것은? (단, x, y는 실수이고, 약수와 배수에 대한 명제에서 x는 자연수이다.)" % ("참" if want else "거짓"),
                choices=opts, answer=str(k + 1), why="‘%s’는 %s이다. 나머지는 %s." % (key, "참" if want else "거짓 (반례가 있음)", "반례가 있어 거짓이다" if want else "참이다"),
                topic="명제의 참과 거짓", level="중")


def q6(r):
    a, b = r.sample([1, 2, 3, 4, 5], 2)
    hi, lo_ = max(a, b), min(a, b)
    c = r.choice([1, 2, 3])
    P = []   # (p, q, pf, qf, 2변수?, 분류)

    def cls(pfn, qfn, two):
        h = holds2 if two else holds1
        s, n = h(pfn, qfn), h(qfn, pfn)
        return "both" if s and n else "suff" if s else "nec" if n else "none"
    P.append(("x = %d" % c, "x^2 = %d" % (c * c), lambda x: x == c, lambda x: x * x == c * c, False, "suff"))
    P.append(("x^2 = %d" % (c * c), "x = %d" % c, lambda x: x * x == c * c, lambda x: x == c, False, "nec"))
    P.append(("x > %d" % hi, "x > %d" % lo_, lambda x: x > hi, lambda x: x > lo_, False, "suff"))
    P.append(("x > %d" % lo_, "x > %d" % hi, lambda x: x > lo_, lambda x: x > hi, False, "nec"))
    P.append(("xy = 0", "x = 0", lambda x, y: x * y == 0, lambda x, y: x == 0, True, "nec"))
    P.append(("x = 0", "xy = 0", lambda x, y: x == 0, lambda x, y: x * y == 0, True, "suff"))
    P.append(("x^2 + y^2 = 0", "x = 0이고 y = 0", lambda x, y: x * x + y * y == 0, lambda x, y: x == 0 and y == 0, True, "both"))
    P.append(("x > 0이고 y > 0", "x + y > 0이고 xy > 0", lambda x, y: x > 0 and y > 0, lambda x, y: x + y > 0 and x * y > 0, True, "both"))
    P.append(("x + y > 0", "x > 0이고 y > 0", lambda x, y: x + y > 0, lambda x, y: x > 0 and y > 0, True, "nec"))
    P.append(("x + y = 0", "xy = 0", lambda x, y: x + y == 0, lambda x, y: x * y == 0, True, "none"))
    P.append(("|x| = %d" % c, "x^2 = %d" % (c * c), lambda x: abs(x) == c, lambda x: x * x == c * c, False, "both"))
    P.append(("x > %d" % c, "x^2 > %d" % (c * c), lambda x: x > c, lambda x: x * x > c * c, False, "suff"))
    P.append(("x = y", "x^2 = y^2", lambda x, y: x == y, lambda x, y: x * x == y * y, True, "suff"))
    P.append(("xy > 0", "x > 0", lambda x, y: x * y > 0, lambda x, y: x > 0, True, "none"))
    for p_, q_, pfn, qfn, two, k in P:
        assert cls(pfn, qfn, two) == k, (p_, q_)
    target = r.choice(["suff", "nec", "both"])
    name = {"suff": "충분조건이지만 필요조건이 아닌", "nec": "필요조건이지만 충분조건이 아닌", "both": "필요충분조건인"}[target]
    goods = [x for x in P if x[5] == target]
    bads = [x for x in P if x[5] != target]
    key = r.choice(goods)
    opts = r.sample(bads, 4)
    k = _zpos(r)
    opts.insert(k, key)
    texts = ["p: %s,  q: %s" % (o[0], o[1]) for o in opts]
    assert len(set(texts)) == 5
    return dict(type="mc", prompt="두 조건 p, q에 대하여 p가 q이기 위한 %s 것은? (단, x, y는 실수이다.)" % name, choices=texts, answer=str(k + 1),
                why="p ⟹ q, q ⟹ p가 각각 참인지 따진다. " + " ".join("%s [%s]은 %s." % ("①②③④⑤"[i], texts[i].replace(",  ", ", "), {"suff": "p ⟹ q만 참 → 충분조건", "nec": "q ⟹ p만 참 → 필요조건", "both": "둘 다 참 → 필요충분조건", "none": "둘 다 거짓 → 아무 조건도 아님"}[o[5]]) for i, o in enumerate(opts)) + " 따라서 답은 %s." % "①②③④⑤"[k], topic="충분조건과 필요조건", level="중")


def q7(r):
    while True:
        a = r.choice([-3, -2, -1, 1, 2, 3])
        k = r.choice([x for x in range(-7, 8) if x != 0])
        m = -a * a - k * a
        if m != 0 and abs(m) <= 30:
            break
    assert a * a + k * a + m == 0
    wrong = [-k, k + 1, k - 1, m, k + 2, -k + 1]
    ch, an = mc(r, k, wrong)
    expr = "x^2 + kx %s %d" % ("+" if m > 0 else M, abs(m))
    return dict(type="mc", prompt="명제 ‘%s ≠ 0이면 x ≠ %s이다.’가 참이 되도록 하는 상수 k의 값은?" % (expr, num(a)), choices=ch, answer=an,
                why="대우 ‘x = %s이면 %s = 0이다.’가 참이어야 하므로 %d %s %s %s %d = 0, k = %d." % (num(a), expr, a * a, "+" if a > 0 else M, "%dk" % abs(a) if abs(a) != 1 else "k", "+" if m > 0 else M, abs(m), k),
                topic="명제의 대우", level="중")


def q8(r):
    V = "pqr"

    def lit(l):
        return ("∼" if l[1] else "") + V[l[0]]
    lits = [(i, n) for i in range(3) for n in (0, 1)]
    cands = [(X, Y) for X in lits for Y in lits if X[0] != Y[0]]
    assigns = list(itertools.product([0, 1], repeat=3))

    def val(l, a):
        return a[l[0]] ^ l[1]

    def imp(c, a):
        return (not val(c[0], a)) or val(c[1], a)
    for _ in range(500):
        x1, x2, x3 = r.sample(lits, 1)[0], None, None
        others = [i for i in range(3) if i != x1[0]]
        r.shuffle(others)
        y = (others[0], r.randint(0, 1)); z = (others[1], r.randint(0, 1))
        # 사슬 X → Y, Y → Z 를 만들고, 각각을 그대로 또는 대우로 보여 준다
        g = [(x1, y), (y, z)]
        contra0 = lambda c: ((c[1][0], 1 - c[1][1]), (c[0][0], 1 - c[0][1]))
        g = [contra0(c) if r.random() < 0.5 else c for c in g]
        ok = [a for a in assigns if all(imp(c, a) for c in g)]
        if any(len({a[i] for a in ok}) < 2 for i in range(3)):
            continue
        valid = [c for c in cands if all(imp(c, a) for a in ok)]
        contra = lambda c: ((c[1][0], 1 - c[1][1]), (c[0][0], 1 - c[0][1]))
        given_like = set(g) | {contra(c) for c in g}
        new = [c for c in valid if c not in given_like]
        invalid = [c for c in cands if c not in valid]
        if new and len(invalid) >= 4:
            break
    key = r.choice(new)
    opts = r.sample(invalid, 4)
    opts.insert(_zpos(r), key)
    texts = ["%s → %s" % (lit(c[0]), lit(c[1])) for c in opts]
    assert len(set(texts)) == 5 and sum(1 for c in opts if c in valid) == 1
    gt = ", ".join("‘%s → %s’" % (lit(c[0]), lit(c[1])) for c in g)
    return dict(type="mc", prompt="세 조건 p, q, r에 대하여 두 명제 %s가 모두 참일 때, 다음 명제 중 항상 참인 것은?" % gt,
                choices=texts, answer=str(opts.index(key) + 1),
                why="주어진 명제와 그 대우를 이어 붙이면 %s → %s도 참이다(진리값을 모두 따져 확인)." % (lit(key[0]), lit(key[1])), topic="명제의 대우와 삼단논법", level="중")


def q9(r):
    while True:
        N = r.choice([30, 35, 40, 45, 50])
        a, b = r.randint(10, 25), r.randint(10, 25)
        t = r.randint(3, min(a, b) - 2)
        if a + b - t <= N - 3:
            break
    sd = a + b - 2 * t
    ans = N - (a + b - t)
    wrong = [N - (a + b), N - sd, a + b - t, t, N - (a + b - 2 * t) - t, ans + t]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="전체집합 U의 두 부분집합 A, B에 대하여 n(U) = %d, n(A) = %d, n(B) = %d, n((A − B) ∪ (B − A)) = %d일 때, n(A^(C) ∩ B^(C))의 값은?" % (N, a, b, sd),
                choices=ch, answer=an,
                why="n((A−B)∪(B−A)) = n(A) + n(B) − 2n(A∩B)에서 n(A∩B) = %d, n(A∪B) = %d, n(A^(C)∩B^(C)) = %d − %d = %d." % (t, a + b - t, N, a + b - t, ans),
                topic="원소의 개수와 집합의 연산", level="중상")


def q10(r):
    cands = [(a, b, c) for a in range(1, 10) for b in range(1, 17) for c in (1, 2, 3, 4) if isqrt(a * b * c) ** 2 == a * b * c and a * b * c > 1]
    a, b, c = r.choice(cands)
    s = isqrt(a * b * c)
    ans = b + a * c + 2 * s
    f = lambda t: c * t + b + a * c + F(a * b) / t     # t = xy > 0
    t0 = F(s, c)
    assert f(t0) == ans and all(f(F(i, 7)) >= ans for i in range(1, 400))
    ch, an = mc(r, ans, [b + a * c, 2 * s, b + a * c + s, 4 * s, a + b + 2 * s, ans + 2], lo=0)
    cy = "y" if c == 1 else "%dy" % c
    return dict(type="mc", prompt="두 양수 x, y에 대하여 (x + [[%d/y]])(%s + [[%d/x]])의 최솟값은?" % (a, cy, b),
                choices=ch, answer=an,
                why="전개하면 %sxy + [[%d/xy]] + %d이고, 산술평균과 기하평균의 관계에서 %sxy + [[%d/xy]] ≥ 2√{%d} = %d. 최솟값 %d." % ("" if c == 1 else c, a * b, b + a * c, "" if c == 1 else c, a * b, a * b * c, 2 * s, ans),
                topic="절대부등식(산술평균과 기하평균) · 모의고사 변형", level="중상")


def q11(r):
    r1 = r.randint(-4, 1)
    r2 = r1 + r.randint(3, 7)
    k = r.randint(1, 3)
    cnt = sum(1 for a in range(-60, 61) if max(a - k, r1) <= min(a + k, r2))
    assert cnt == r2 - r1 + 2 * k + 1
    # 격자 점검: 공통 실수 x 가 실제로 있는지
    for a in range(-20, 21):
        ex = any(abs(x - a) <= k and x * x - (r1 + r2) * x + r1 * r2 <= 0 for x in [F(i, 2) for i in range(-80, 81)])
        assert ex == (max(a - k, r1) <= min(a + k, r2))
    ch, an = mc(r, cnt, [cnt - 2, r2 - r1 + 1, r2 - r1 + k + 1, cnt + 2, cnt - 1, 2 * k + 1], lo=0)
    q = pf([(1, "x^2"), (-(r1 + r2), "x"), (r1 * r2, "")])
    return dict(type="mc", prompt="두 조건 p: |x − a| ≤ %d, q: %s ≤ 0에 대하여 명제 ‘어떤 실수 x에 대하여 p이고 q이다.’가 참이 되도록 하는 정수 a의 개수는?" % (k, q),
                choices=ch, answer=an,
                why="P = {x | a − %d ≤ x ≤ a + %d}, Q = {x | %s ≤ x ≤ %s}. P ∩ Q ≠ ∅이어야 하므로 %s ≤ a ≤ %s, 정수 %d개." % (k, k, num(r1), num(r2), num(r1 - k), num(r2 + k), cnt),
                topic="진리집합과 ‘어떤’을 포함한 명제 · 모의고사 변형", level="상")


def q12(r):
    n = r.choice([4, 5, 6])
    U = list(range(1, n + 1))
    m = r.choice(U)
    kind = r.choice(["포함", "포함제외"])
    if kind == "포함":
        fam = [S for S in subsets(U) if m in S]
        txt = "%d을(를) 반드시 원소로 갖는" % m
        alt = 2 ** (n - 1) * m + 2 ** (n - 2) * (n * (n + 1) // 2 - m)
    else:
        l = r.choice([x for x in U if x != m])
        fam = [S for S in subsets(U) if m in S and l not in S]
        txt = "%d은(는) 원소로 갖고 %d은(는) 원소로 갖지 않는" % (m, l)
        alt = 2 ** (n - 2) * m + 2 ** (n - 3) * (n * (n + 1) // 2 - m - l)
    ans = sum(sum(S) for S in fam)
    assert ans == alt
    T = n * (n + 1) // 2
    ch, an = mc(r, ans, [2 ** (n - 1) * T, 2 ** (n - 2) * T, ans - 2 ** (n - 3) * m, ans + m * 2, len(fam) * T // 2, ans // 2], lo=0)
    for d in range(1, 7):
        bat = d in (1, 3, 6)          # 일·삼·육은 받침이 있다
        txt = txt.replace("%d을(를)" % d, "%d%s" % (d, "을" if bat else "를")).replace("%d은(는)" % d, "%d%s" % (d, "은" if bat else "는"))
    return dict(type="mc", prompt="집합 A = {%s}의 부분집합 중에서 %s 부분집합을 모두 택하여, 각 부분집합의 모든 원소의 합을 구하였다. 이 값들을 모두 더한 값은?" % (", ".join(map(str, U)), txt),
                choices=ch, answer=an,
                why="이런 부분집합은 %d개이다. %d%s 모든 부분집합에 들어 있어 %d번, 넣어도 되고 빼도 되는 나머지 원소(합 %d)는 각각 절반인 %d번씩 더해진다. %d × %d + %d × %d = %d." % (
                    len(fam), m, "은" if m in (1, 3, 6) else "는", len(fam), sum(x for x in U if x != m and (kind == "포함" or x != l)), len(fam) // 2,
                    m, len(fam), sum(x for x in U if x != m and (kind == "포함" or x != l)), len(fam) // 2, ans),
                topic="부분집합과 원소의 합 · 모의고사 변형", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        N = r.choice([30, 35, 40, 45])
        a, b = r.randint(15, N - 5), r.randint(15, N - 5)
        if a + b > N + 2 and a != b:
            break
    feas = [t for t in range(0, N + 1) if t <= min(a, b) and a + b - t <= N]
    Mx, mn = max(feas), min(feas)
    assert Mx == min(a, b) and mn == a + b - N
    ans = Mx + mn
    return dict(type="short", prompt="전체집합 U의 두 부분집합 A, B에 대하여 n(U) = %d, n(A) = %d, n(B) = %d일 때, n(A ∩ B)의 최댓값을 M, 최솟값을 m이라 하자. M + m의 값을 구하시오." % (N, a, b),
                answer=str(ans), accept=[str(ans)],
                why="M = %d (작은 집합이 큰 집합에 포함될 때), m = %d + %d − %d = %d (A ∪ B = U일 때). M + m = %d." % (Mx, a, b, N, mn, ans),
                topic="유한집합의 원소의 개수의 최대·최소", level="중")


def s14(r):
    u, v = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1), (2, 5), (3, 4), (1, 5)])
    s = r.choice([1, 2, 3, 4, 5, 6])
    m, n = u * u, v * v
    ans = F((u + v) ** 2, s)
    a0, b0 = F(s * u, u + v), F(s * v, u + v)
    f = lambda a: F(m) / a + F(n) / (s - a)
    assert f(a0) == ans and a0 + b0 == s
    assert all(f(F(i, 97) * s) >= ans for i in range(1, 97))
    t = lambda c, v_: "[[%d/%s]]" % (c, v_)
    tb = lambda c, v_: "[[%s/%s]]" % ((str(c) if c != 1 else "") + v_.split("/")[0], v_.split("/")[1])
    prompt = "두 양수 a, b에 대하여 a + b = %d일 때, %s + %s의 최솟값을 구하시오. (풀이 과정을 쓰시오.)" % (s, t(m, "a"), t(n, "b"))
    B1, B2 = tb(m, "b/a"), tb(n, "a/b")
    model = ("(%s + %s)(a + b) = %d + %s + %s이고, a > 0, b > 0이므로 %s + %s ≥ 2√{%d} = %d. "
             "따라서 %s(%s + %s) ≥ %d, 최솟값은 %s이다. 등호는 %s = %s, 즉 a = %s, b = %s일 때 성립한다.") % (
        t(m, "a"), t(n, "b"), m + n, B1, B2, B1, B2, m * n, 2 * u * v, "" if s == 1 else s, t(m, "a"), t(n, "b"), (u + v) ** 2, fs(ans), B1, B2, fs(a0), fs(b0))
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=50, model=model,
                keyPoints=["(a + b)를 곱해 전개", "산술평균·기하평균 관계 적용", "최솟값 %s" % plain(ans), "등호 조건 a = %s, b = %s" % (plain(a0), plain(b0))],
                rubric=[{"text": "(%s + %s)(a + b)를 전개하여 %d + %s + %s로 나타냄" % (t(m, "a"), t(n, "b"), m + n, B1, B2), "points": 3},
                        {"text": "산술평균과 기하평균의 관계로 최솟값을 구함: %s" % plain(ans), "points": 3},
                        {"text": "등호 성립 조건을 확인함: a = %s, b = %s" % (plain(a0), plain(b0)), "points": 2}],
                topic="절대부등식의 활용", level="중상")


def s15(r):
    while True:
        n = r.choice([6, 7, 8])
        U = list(range(1, n + 1))
        A = frozenset(r.sample(U, r.randint(3, 4)))
        B = frozenset(r.sample(U, r.randint(3, 4)))
        if A - B and B - A and A & B and len(A | B) < n:
            break
    X1 = [X for X in subsets(U) if A | X == A | B]
    X2 = [X for X in X1 if (A - B) & X]
    assert len(X1) == 2 ** len(A) and len(X2) == 2 ** len(A) - 2 ** len(A & B)
    c1, c2 = len(X1), len(X2)
    prompt = ("전체집합 U = {%s}의 두 부분집합 A = %s, B = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) A ∪ X = A ∪ B를 만족시키는 U의 부분집합 X의 개수를 구하시오.\n"
              "(2) (1)의 집합 X 중에서 (A − B) ∩ X ≠ ∅인 것의 개수를 구하시오.") % (", ".join(map(str, U)), sset(A), sset(B))
    model = ("(1) A ∪ B = %s이므로 X는 B − A = %s를 반드시 포함하고 A ∪ B의 부분집합이다. 나머지 원소 %s 중에서 고르므로 2^(%d) = %d개. "
             "(2) (A − B) ∩ X = ∅인 것은 A − B = %s의 원소를 하나도 갖지 않는 것으로 2^(%d) = %d개. 따라서 %d − %d = %d개.") % (
        sset(A | B), sset(B - A), sset(A), len(A), c1, sset(A - B), len(A & B), 2 ** len(A & B), c1, 2 ** len(A & B), c2)
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %d" % (c1, c2), h=58, model=model,
                keyPoints=["B − A ⊂ X ⊂ A ∪ B", "(1) %d" % c1, "여사건처럼 빼기", "(2) %d" % c2],
                rubric=[{"text": "X가 B − A = %s를 포함하고 A ∪ B의 부분집합임을 앎" % sset(B - A), "points": 3},
                        {"text": "(1) X의 개수 %d" % c1, "points": 2},
                        {"text": "(A − B) ∩ X = ∅인 X의 개수 %d를 구함" % (2 ** len(A & B)), "points": 3},
                        {"text": "(2) %d" % c2, "points": 2}],
                topic="집합의 연산과 부분집합의 개수", level="상")


def s16(r):
    while True:
        k = r.randint(2, 5)
        r1 = r.randint(-3, 1)
        r2 = r1 + r.randint(2, 2 * k - 1)
        if r1 - k <= 1 and r2 - k < r1 + k:
            break
    lo_, hi_ = r2 - k, r1 + k

    def P_in_Q(a):
        return a - k <= r1 and r2 <= a + k

    def Q_in_notP(a):
        return a + k < r1 or a - k > r2
    for a2 in range(-40, 41):         # 반정수까지 확인
        a = F(a2, 2)
        assert P_in_Q(a) == (lo_ <= a <= hi_)
        xs = [F(i, 4) for i in range(-120, 121)]
        Pp = [x for x in xs if x * x - (r1 + r2) * x + r1 * r2 <= 0]
        assert all(abs(x - a) <= k for x in Pp) == P_in_Q(a)
    nat = min(a for a in range(1, 200) if Q_in_notP(a))
    assert nat == r2 + k + 1
    p = pf([(1, "x^2"), (-(r1 + r2), "x"), (r1 * r2, "")])
    q = "x^2 − 2ax + a^2 − %d" % (k * k)
    prompt = ("두 조건 p: %s ≤ 0, q: %s ≤ 0에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) p가 q이기 위한 충분조건이 되도록 하는 실수 a의 값의 범위를 구하시오.\n"
              "(2) q가 ∼p이기 위한 충분조건이 되도록 하는 자연수 a의 최솟값을 구하시오.") % (p, q)
    model = ("p, q의 진리집합을 P, Q라 하면 P = {x | %s ≤ x ≤ %s}, Q = {x | a − %d ≤ x ≤ a + %d}. "
             "(1) P ⊂ Q이어야 하므로 a − %d ≤ %s, %s ≤ a + %d, 즉 %s ≤ a ≤ %s. "
             "(2) Q ⊂ P^(C)이어야 하므로 a + %d < %s 또는 a − %d > %s, 즉 a < %s 또는 a > %s. 자연수 a의 최솟값은 %d.") % (
        num(r1), num(r2), k, k, k, num(r1), num(r2), k, num(lo_), num(hi_), k, num(r1), k, num(r2), num(r1 - k), num(r2 + k), nat)
    return dict(type="essay", prompt=prompt, answer="(1) %s ≤ a ≤ %s (2) %d" % (num(lo_), num(hi_), nat), h=70, model=model,
                keyPoints=["P = [%d, %d]" % (r1, r2), "Q = [a − %d, a + %d]" % (k, k), "(1) %d ≤ a ≤ %d" % (lo_, hi_), "(2) Q ⊂ P^C", "(2) %d" % nat],
                rubric=[{"text": "진리집합 P = {x | %s ≤ x ≤ %s}를 구함" % (num(r1), num(r2)), "points": 2},
                        {"text": "진리집합 Q = {x | a − %d ≤ x ≤ a + %d}를 구함" % (k, k), "points": 2},
                        {"text": "(1) P ⊂ Q에서 a − %d ≤ %s, %s ≤ a + %d를 세움" % (k, num(r1), num(r2), k), "points": 3},
                        {"text": "(1) %s ≤ a ≤ %s" % (num(lo_), num(hi_)), "points": 2},
                        {"text": "(2) Q ⊂ P^(C)에서 a < %s 또는 a > %s를 구함" % (num(r1 - k), num(r2 + k)), "points": 3},
                        {"text": "(2) 자연수 a의 최솟값 %d" % nat, "points": 2}],
                topic="진리집합과 충분조건·필요조건", level="최상")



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
