#!/usr/bin/env python3
"""확통-03 확률분포 — ③ 응용·심화 학교 시험형 생성기 (선택형 12 + 서답 1 + 서술 3 = 100점).
범위: 이산확률변수의 확률분포·기댓값·분산·표준편차, E(aX+b)·V(aX+b), 이항분포, 연속확률변수와 확률밀도함수, 정규분포·표준정규분포."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


# ---------------------------------------------------------------- 정답 번호 고르게 (검수 I팀, 12/15)
# 한 회차의 선택형 12문항에 정답 자리 ①~⑤를 2~3번씩 나눠 준다(문항 내용의 난수 순서는 건드리지 않는다).
# 오답은 주어진 후보(학생 실수 유형)를 먼저 쓰고, 정답보다 작은/큰 쪽이 모자랄 때만 '정답 ± 같은 간격' 값으로 채운다.
import random as _rnd
_mc_common = mc


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    return r._slots.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, fill=True):
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    f = fmt or fs

    def ok(w):
        if not isinstance(w, (int, F)) or isinstance(w, bool) or w == ans:
            return False
        if (lo is not None and not w > lo) or (hi is not None and not w <= hi):
            return False
        try:
            return f(w) != f(ans)
        except Exception:
            return False
    cands = []
    for w in wrong:
        if isinstance(w, F) and w.denominator == 1 and isinstance(ans, int):
            w = int(w)
        if ok(w) and w not in cands:
            cands.append(w)
    pos_only = ans > 0 and all(w > 0 for w in cands)
    lows, highs = [w for w in cands if w < ans], [w for w in cands if w > ans]
    if fill:
        if isinstance(ans, F) and ans.denominator > 1:
            step = F(1, ans.denominator)
        else:
            gaps = [abs(w - ans) for w in cands if F(w).denominator == 1]
            step = int(min(gaps)) if gaps else 1
        k = 1
        while (len(lows) < 4 or len(highs) < 4) and k <= 40:
            for c, side in ((ans - step * k, lows), (ans + step * k, highs)):
                if len(side) < 4 and ok(c) and c not in lows and c not in highs and (c > 0 or not pos_only):
                    side.append(c)
            k += 1
        if len(lows) < 4 and ans > 0 and (F(ans).denominator > 1 or any(F(w).denominator > 1 for w in cands)):
            # 양수인 값(넓이·거리)에서 작은 쪽 보기가 모자라면 정답의 1/2, 2/3, 1/3 … 배(계수를 빠뜨린 실수 꼴)로 채운다
            for fct in (F(1, 2), F(2, 3), F(1, 3), F(3, 4), F(1, 4), F(5, 6), F(1, 6)):
                c = ans * fct
                if len(lows) < 4 and ok(c) and c not in lows:
                    lows.append(c)
    t = _slot(r)
    t = min(max(t, 4 - len(highs)), len(lows))
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def bogi_opts(r, key, sets=("ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ")):
    """<보기> ㄱㄴㄷ 선택지 5개: 정답 조합이 놓일 자리를 고르게"""
    sets = list(sets)
    ki = sets.index(key)
    lows, highs = sets[:ki], sets[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=sets.index)
    return opts, str(opts.index(key) + 1)
# ----------------------------------------------------------------

META = dict(unit="p-dist", tag="확통-03", title="확률분포", grade="확률과 통계")
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
PS = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5)]
# 표준정규분포표 P(0 ≤ Z ≤ z) (만분율)
TB = {F(1, 2): 1915, F(1): 3413, F(3, 2): 4332, F(2): 4772, F(5, 2): 4938, F(3): 4987}
ZS = [F(1), F(3, 2), F(2), F(5, 2)]
INF = F(99)


def g(z):
    """P(0 ≤ Z ≤ z) 부호 포함 (만분율), z = ±INF 는 ±5000"""
    if z == 0:
        return 0
    if abs(z) == INF:
        return 5000 if z > 0 else -5000
    return TB[abs(z)] if z > 0 else -TB[abs(z)]


def pz(z1, z2):
    """P(z1 ≤ Z ≤ z2) 만분율"""
    v = g(z2) - g(z1)
    assert 0 < v < 10000
    return v


def zwrong(z1, z2, ans):
    """학생 실수형 오답: 부호를 잘못 봄, 표의 이웃 값을 읽음, 0.5를 빠뜨림/더함, 여사건"""
    out = []
    t1, t2 = abs(g(z1)), abs(g(z2))
    def tryp(a, b):
        try:
            if a < b:
                out.append(pz(a, b))
        except (AssertionError, KeyError):
            pass
    for a, b in [(-z2, -z1), (z1, -z2) if z2 != INF else (-z1, INF), (-z1, z2) if z1 != -INF else (-INF, -z2)]:
        tryp(a, b)
    for z in (z1, z2):
        if z not in (INF, -INF, 0):
            out.append(abs(g(z)))
            out.append(5000 - abs(g(z)))
    out += [t1 + t2, abs(t1 - t2), 10000 - ans, 5000 + min(t1, t2) if min(t1, t2) < 5000 else 0]
    nb = sorted(TB)
    for z in (z1, z2):
        if z not in (INF, -INF, 0):
            i = nb.index(abs(z))
            for j in (i - 1, i + 1):
                if 0 <= j < len(nb):
                    zz = nb[j] if z > 0 else -nb[j]
                    tryp(*((zz, z2) if z is z1 else (z1, zz)))
    seen, res = {ans}, []
    for w in out:
        if 0 < w < 10000 and w not in seen:
            seen.add(w); res.append(w)
    return res


def d4(v):
    """만분율 정수 → 0.xxxx"""
    assert 0 < v < 10000
    return "0.%04d" % v


def zs(z):
    return ("%.1f" % float(z))


def ztable(need):
    need = sorted({abs(z) for z in need if z != 0 and abs(z) != INF})
    cols = sorted(set(need) | set(ZS))
    cols = [z for z in cols if z in TB][:5] if len(set(need) | set(ZS)) > 5 else cols
    for z in need:
        assert z in cols
    return {"head": ["z"] + [zs(z) for z in cols], "rows": [["P(0 ≤ Z ≤ z)"] + [d4(TB[z]) for z in cols]]}


def ro(n):
    """정수 뒤 '로/으로' (0·3·6 → 으로, 1·7·8 ㄹ받침 → 로)"""
    return "%d%s" % (n, "으로" if str(n)[-1] in "036" else "로")


def lin(cs):
    """[(계수, 문자)] → '−a + 2b' (계수 1·0 정리)"""
    out = ""
    for c, v in cs:
        if c == 0:
            continue
        t = (v if abs(c) == 1 else "%d%s" % (abs(c), v))
        out += ((" − " if c < 0 else " + ") + t) if out else (("−" if c < 0 else "") + t)
    return out or "0"


def sq(x):
    return ("(%s)" % plain(x)) if x < 0 else plain(x)


def dist_stats(xs, ps):
    assert sum(ps) == 1 and all(p > 0 for p in ps)
    e = sum(x * p for x, p in zip(xs, ps))
    e2 = sum(x * x * p for x, p in zip(xs, ps))
    return e, e2, e2 - e * e


def binom_pmf(n, p, k):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def binom_stats_brute(n, p):
    ps = [binom_pmf(n, p, k) for k in range(n + 1)]
    return dist_stats(list(range(n + 1)), ps)


_mc = mc


def mc(r, ans, wrong, **kw):
    """common.mc 에 정답 근처 보조 오답(2배·절반·한 칸 차이)을 뒤에 붙여, 정답 번호가 ①~⑤에 고르게 놓이게 한다.
    (그럴듯한 오답이 앞에 있으므로 먼저 쓰이고, 보조 오답은 한쪽이 모자랄 때만 쓰인다.)"""
    w = list(wrong)
    f = kw.get("fmt")
    if f is None or getattr(f, "__name__", "") == "dec":
        if isinstance(ans, int) and f is None:
            w += [ans * 2, ans // 2 if ans % 2 == 0 else ans + 3, ans + 1, ans - 1, ans + 2, ans - 2]
        elif isinstance(ans, F):
            if f is None:
                dd = ans.denominator
                w += [ans * 2, ans / 2, ans + F(1, dd), ans - F(1, dd), ans + F(2, dd), ans - F(2, dd)]
            else:
                w += [ans + F(1, 10), ans - F(1, 10), ans + F(1, 100), ans - F(1, 100), ans * 2, ans / 2]
    return _mc(r, ans, w, **kw)


def bogi_pick(r, cands):
    """ㄱㄴㄷ 보기: 정답 조합이 ①~⑤ 중 고르게 놓이도록 앞뒤 조합 수를 정해 고른다"""
    key = ", ".join("ㄱㄴㄷ"[i] for i, (_, t) in enumerate(cands) if t)
    assert key
    ki = SETS.index(key)
    lows, highs = SETS[:ki], SETS[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    pick = r.sample(lows, t) + r.sample(highs, 4 - t)
    opts = sorted([key] + pick, key=SETS.index)
    assert len(set(opts)) == 5 and opts.index(key) == t
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], s) for i, (s, _) in enumerate(cands)]}, opts, str(opts.index(key) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    n = r.randint(3, 5)
    c = r.randint(0, 2)
    m = r.randint(2, n)
    xs = list(range(1, n + 1))
    k = F(1, sum(x + c for x in xs))
    ps = [k * (x + c) for x in xs]
    assert sum(ps) == 1
    ge = r.random() < .5
    if ge:
        ans = sum(p for x, p in zip(xs, ps) if x >= m); txt = "P(X ≥ %d)" % m
        wrong = [sum(p for x, p in zip(xs, ps) if x > m), 1 - ans, k, k * (m + c), sum(p for x, p in zip(xs, ps) if x >= m - 1)]
    else:
        ans = sum(p for x, p in zip(xs, ps) if x <= m); txt = "P(X ≤ %d)" % m
        wrong = [sum(p for x, p in zip(xs, ps) if x < m), 1 - ans, k, k * (m + c), sum(p for x, p in zip(xs, ps) if x <= m + 1)]
    if ans == 1:
        ans = sum(p for x, p in zip(xs, ps) if x <= m - 1); txt = "P(X ≤ %d)" % (m - 1)
        wrong = [1 - ans, k, k * (m + c), sum(p for x, p in zip(xs, ps) if x <= m - 2) or F(1, 100), ps[0]]
    fx = "kx" if c == 0 else "k(x + %d)" % c
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="이산확률변수 X의 확률질량함수가 P(X = x) = %s (x = %s)일 때, %s의 값은? (단, k는 상수이다.)" % (fx, ", ".join(map(str, xs)), txt),
                choices=ch, answer=an, why="확률의 합이 1이므로 k = %s. %s = %s." % (plain(k), txt, plain(ans)), topic="확률질량함수", level="하")


def q2(r):
    xs = r.choice([[0, 1, 2, 3], [1, 2, 3, 4], [-1, 0, 1, 2], [1, 3, 5, 7], [2, 4, 6, 8], [0, 2, 4, 6]])
    d = r.choice([8, 10, 12])
    while True:
        cut = sorted(r.sample(range(1, d), 3))
        cs = [cut[0], cut[1] - cut[0], cut[2] - cut[1], d - cut[2]]
        if len(set(cs)) >= 3:
            break
    ps = [F(c, d) for c in cs]
    e, e2, v = dist_stats(xs, ps)
    ask = r.choice(["E(X)", "E(X^2)"])
    ans = e if ask == "E(X)" else e2
    wrong = [F(sum(xs), 4), e2 if ask == "E(X)" else e, v, e * e, ans + F(1, d), ans - F(1, d)]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="이산확률변수 X의 확률분포를 표로 나타내면 다음과 같다. %s의 값은?" % ask,
                table={"head": ["X"] + [str(x) for x in xs] + ["합계"], "rows": [["P(X = x)"] + [fs(p) for p in ps] + ["1"]]},
                choices=ch, answer=an, why="%s = %s." % (ask, plain(ans)), topic="기댓값", level="하")


def q3(r):
    while True:
        m = r.randint(-3, 6)
        s = r.randint(1, 4)
        a = r.choice([2, 3, -2, -3, 4])
        b = r.randint(-5, 5)
        if b != 0:
            break
    e2 = s * s + m * m
    kind = r.randrange(3)
    if kind == 0:
        q, ans = "V(%dX %s %d)" % (a, "+" if b > 0 else "−", abs(b)), a * a * s * s
        wrong = [a * s * s, a * a * s * s + b, abs(a) * s, a * e2, a * a * e2]
    elif kind == 1:
        q, ans = "σ(%dX %s %d)" % (a, "+" if b > 0 else "−", abs(b)), abs(a) * s
        wrong = [a * a * s, abs(a) * s + b, a * s * s, abs(a) * s * s + b, a * a * s * s]
    else:
        q, ans = "E(%dX %s %d)" % (a, "+" if b > 0 else "−", abs(b)), a * m + b
        wrong = [a * m, a * m - b, a * e2 + b, a * a * m + b, m + b]
    ch, an = mc(r, ans, wrong, lo=None if kind == 2 else 0)
    q = q.replace("(-", "(−")
    return dict(type="mc", prompt="확률변수 X에 대하여 E(X) = %d, E(X^2) = %d일 때, %s의 값은?" % (m, e2, q), choices=ch, answer=an,
                why="V(X) = %d − %s^2 = %d이므로 %s = %s." % (e2, sq(m), s * s, q, plain(ans)), topic="E(aX+b), V(aX+b)", level="하")


def q4(r):
    while True:
        p = r.choice(PS)
        n = r.randint(4, 60)
        e, v = n * p, n * p * (1 - p)
        if e.denominator == 1 and n <= 60:
            break
    ask = r.choice(["n", "p"])
    if ask == "n":
        ans = n
        wrong = [int(e / (1 - p)) if (e / (1 - p)).denominator == 1 else n + 2, int(e + v) if (e + v).denominator == 1 else n - 2, n * 2, n // 2 if n % 2 == 0 else n + 4, e]
        ch, an = mc(r, ans, wrong, lo=0)
    else:
        ans = p
        wrong = [1 - p, v / e + 0 if v / e != p else F(1, 7), e / (e + v), v / n, p / 2]
        ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="확률변수 X가 이항분포 B(n, p)를 따르고 E(X) = %s, V(X) = %s일 때, %s의 값은?" % (fs(e), fs(v), ask),
                choices=ch, answer=an, why="np = %s, np(1 − p) = %s에서 1 − p = %s, p = %s, n = %d." % (plain(e), plain(v), plain(1 - p), plain(p), n),
                topic="이항분포의 평균과 분산", level="하")


def q5(r):
    k = r.randint(2, 6)
    c1, c2 = sorted(r.sample(range(0, k + 1), 2))
    if (c1, c2) == (0, k):
        c2 = k - 1
    a = F(2, k * k)
    ans = a * F(c2 * c2 - c1 * c1, 2)
    # 사다리꼴 넓이로 한 번 더
    assert ans == (a * c1 + a * c2) * (c2 - c1) / 2 and a * k * k / 2 == 1
    wrong = [F(c2 - c1, k), a * (c2 - c1), ans / 2, a * (c2 * c2 - c1 * c1), 1 - ans]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    rng = "0 ≤ X ≤ %d" % k
    return dict(type="mc", prompt="연속확률변수 X가 갖는 값의 범위는 %s이고, X의 확률밀도함수가 f(x) = ax일 때, P(%d ≤ X ≤ %d)의 값은? (단, a는 상수이다.)" % (rng, c1, c2),
                choices=ch, answer=an, why="넓이의 합이 1이므로 [[1/2]] × %d × %da = 1, a = %s. 구하는 넓이(%s) = %s." % (k, k, plain(a), "삼각형" if c1 == 0 else "사다리꼴", plain(ans)),
                topic="확률밀도함수", level="중")


def q6(r):
    while True:
        m = r.choice([50, 60, 70, 80, 100, 120, 150, 170])
        s = r.choice([2, 4, 6, 8, 10, 12])
        kind = r.randrange(3)
        zz = [F(x, 2) for x in range(-5, 6) if x != 0 and F(abs(x), 2) in (F(1), F(3, 2), F(2), F(5, 2))]
        if kind == 0:
            z1, z2 = sorted(r.sample(zz, 2))
            if z1 > 0 or z2 < 0:
                if r.random() < .5:
                    continue
            txt = "P(%d ≤ X ≤ %d)" % (m + z1 * s, m + z2 * s)
        elif kind == 1:
            z1, z2 = r.choice(zz), INF
            txt = "P(X ≥ %d)" % (m + z1 * s)
        else:
            z1, z2 = -INF, r.choice(zz)
            txt = "P(X ≤ %d)" % (m + z2 * s)
        ans = pz(z1, z2)
        break
    wrong = zwrong(z1, z2, ans)
    assert len(wrong) >= 4
    ch, an = mc(r, ans, wrong, fmt=d4, lo=0, hi=9999)
    used = [z for z in (z1, z2)]
    return dict(type="mc", prompt="확률변수 X가 정규분포 N(%d, %d^2)을 따를 때, 아래 표준정규분포표를 이용하여 구한 %s의 값은?" % (m, s, txt),
                table=ztable(used), choices=ch, answer=an,
                why="Z = (X − %d)/%s 표준화하면 %s = %s." % (m, ro(s), txt, d4(ans)), topic="정규분포의 표준화", level="중")


def q7(r):
    for _ in range(200):
        m1, s1 = r.choice([10, 20, 30, 40, 50]), r.choice([2, 3, 4, 5])
        m2, s2 = m1 + r.choice([-10, -5, 5, 10]), r.choice([2, 3, 4, 5])
        def tA():
            a = m1 - r.choice([1, 2]) * s1
            ok = r.random() < .5
            b = 2 * m1 - a if ok else 2 * m1 - a + r.choice([-1, 1]) * s1
            return "P(X ≤ %d) = P(X ≥ %d)" % (a, b), (a + b == 2 * m1)
        def tB():
            u = r.choice([-2, -1, 1, 2])
            a = m1 + u * s1
            ok = r.random() < .5
            b = m2 + u * s2 if ok else m2 - u * s2
            return "P(X ≤ %d) = P(Y ≤ %d)" % (a, b), F(a - m1, s1) == F(b - m2, s2)
        def tC():
            u, v = r.choice([(1, 2), (2, 1), (1, 1), (F(1, 2), 1), (2, F(3, 2))]) if True else None
            if (u * s1).denominator != 1 or (v * s2).denominator != 1:
                u, v = 1, 2
            a, b = m1 + u * s1, m2 + v * s2
            truth = TB[F(u)] < TB[F(v)]        # P(X ≥ a) = 0.5 − TB[u] > P(Y ≥ b) 이려면 u < v
            return "P(X ≥ %d) > P(Y ≥ %d)" % (a, b), truth
        def tD():
            a = r.choice([2, 3, -2])
            b = r.randint(1, 5)
            ok = r.random() < .5
            val = abs(a) * s1 if ok else a * a * s1
            return "σ(%dX + %d) = %d" % (a, b, val), val == abs(a) * s1
        cands = [f() for f in r.sample([tA, tB, tC, tD], 3)]
        if any(t for _, t in cands):
            break
    box, opts, an = bogi_pick(r, [(s.replace("(-", "(−"), t) for s, t in cands])
    prompt = "두 확률변수 X, Y가 각각 정규분포 N(%d, %d^2), N(%d, %d^2)을 따를 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (m1, s1, m2, s2)
    return dict(type="mc", prompt=prompt, box=box, choices=opts, answer=an,
                why="각각 표준화하여 Z의 값을 비교한다: X는 (X − %d)/%d, Y는 (Y − %d)/%d." % (m1, s1, m2, s2), topic="정규분포의 성질", level="중")


def q8(r):
    evs = [("3의 배수의 눈", F(1, 3)), ("홀수의 눈", F(1, 2)), ("6의 약수의 눈", F(2, 3)), ("5 이상의 눈", F(1, 3)), ("1의 눈", F(1, 6))]
    while True:
        name, p = r.choice(evs)
        n = r.randint(4, 30)
        if (n * p).denominator == 1:
            break
    e, e2, v = binom_stats_brute(n, p)
    assert e == n * p and v == n * p * (1 - p)
    ans = e2
    wrong = [v, e * e, n * p * p + e * e, v + e, e * e - v]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="한 개의 주사위를 %d번 던질 때, %s이 나오는 횟수를 확률변수 X라 하자. E(X^2)의 값은?" % (n, name),
                choices=ch, answer=an, why="X ~ B(%d, %s): E(X) = %s, V(X) = %s, E(X^2) = V(X) + {E(X)}^2 = %s." % (n, plain(p), plain(e), plain(v), plain(ans)),
                topic="이항분포", level="중")


def q9(r):
    while True:
        w, b = r.randint(2, 6), r.randint(2, 6)
        k = r.choice([2, 3])
        if w != b and w + b >= k + 2:
            break
    T = w + b
    cnt = {}
    for c in itertools.combinations(range(T), k):
        x = sum(1 for i in c if i < w)
        cnt[x] = cnt.get(x, 0) + 1
    xs = sorted(cnt)
    ps = [F(cnt[x], comb(T, k)) for x in xs]
    e, e2, v = dist_stats(xs, ps)
    assert e == F(k * w, T)
    pw = F(w, T)
    ans = v
    wrong = [k * pw * (1 - pw), e, e2, e * e, v * 2]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="흰 공 %d개와 검은 공 %d개가 들어 있는 주머니에서 임의로 %d개의 공을 동시에 꺼낼 때, 꺼낸 흰 공의 개수를 확률변수 X라 하자. V(X)의 값은?" % (w, b, k),
                choices=ch, answer=an, why="확률분포: %s. E(X) = %s, E(X^2) = %s, V(X) = %s." % (", ".join("P(X=%d)=%s" % (x, plain(p)) for x, p in zip(xs, ps)), plain(e), plain(e2), plain(v)),
                topic="이산확률변수의 분산", level="중상")


def tri_svg(a, b, scale):
    W, H, ox, oy = 230, 112, 22, 92
    X = lambda x: ox + x * scale
    Y = lambda y: oy - y
    hpx = 62
    pk = (X(b), Y(hpx))
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11">' % (W, H, W, H),
         '<g stroke="#000" stroke-width="1" fill="none">',
         '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (ox - 8, oy, X(a) + 22, oy),
         '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (ox, oy + 8, ox, 10),
         '<polyline points="%d,%d %d,%d %d,%d" stroke-width="1.5"/>' % (ox, oy, pk[0], pk[1], X(a), oy),
         '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke-dasharray="3,2"/>' % (pk[0], pk[1], pk[0], oy),
         '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke-dasharray="3,2"/>' % (ox, pk[1], pk[0], pk[1]), '</g>',
         '<text x="%d" y="%d">O</text>' % (ox - 12, oy + 12), '<text x="%d" y="%d">%d</text>' % (pk[0] - 3, oy + 13, b),
         '<text x="%d" y="%d">%d</text>' % (X(a) - 3, oy + 13, a), '<text x="%d" y="%d">k</text>' % (ox - 11, pk[1] + 4),
         '<text x="%d" y="%d">x</text>' % (X(a) + 24, oy + 4), '<text x="%d" y="%d">y</text>' % (ox + 4, 14),
         '<text x="%d" y="%d">y = f(x)</text>' % (pk[0] + 10, pk[1] + 4), '</svg>']
    return "".join(s)


def q10(r):
    a = r.choice([4, 5, 6, 8])
    b = r.randint(1, a - 1)
    c = r.choice([x for x in range(1, a) if x != b])
    h = F(2, a)
    if c <= b:
        ans = F(c * c, b) * h / 2
    else:
        ans = 1 - F((a - c) ** 2, a - b) * h / 2
    # 수치 적분으로 한 번 더
    f = lambda x: h * x / b if x <= b else h * (a - x) / (a - b)
    N = 20000
    num = sum(f(c * (i + .5) / N) for i in range(N)) * c / N
    assert abs(num - float(ans)) < 1e-6
    wrong = [F(c, a), 1 - ans, ans / h if ans / h < 1 else F(c, a + 1), F(c * c, a * a), F(c * c, 2 * b * a) if c <= b else 1 - F((a - c) ** 2, 2 * (a - b) * a)]
    # 학생 실수 더: 높이 k를 1/a 로 잡음(절반), 꼭짓점까지만 계산 P(X ≤ b), 꼭짓점 뒤를 직사각형(높이 k)으로 계산
    wrong += [ans / 2, F(b, a), (F(b, a) + (c - b) * h) if c > b else F(c, b) * h * c]
    # 정답이 한쪽(큰 값)에 몰려 ③에 쏠리던 것 → 절반은 오른쪽 구간 P(c ≤ X ≤ a)를 묻는다(여사건 값이 오답 후보)
    if r.random() < .5:
        lo_, hi_ = 0, c
    else:
        lo_, hi_ = c, a
        wrong = [ans] + [1 - w for w in wrong if 0 < w < 1]
        ans = 1 - ans
        num2 = sum(f(c + (a - c) * (i + .5) / N) for i in range(N)) * (a - c) / N
        assert abs(num2 - float(ans)) < 1e-6
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="연속확률변수 X가 갖는 값의 범위는 0 ≤ X ≤ %d이고, X의 확률밀도함수 y = f(x)의 그래프가 오른쪽 그림과 같다. P(%d ≤ X ≤ %d)의 값은? (단, k는 상수이다.)" % (a, lo_, hi_),
                figure=tri_svg(a, b, min(28, 170 // a)), choices=ch, answer=an,
                why="삼각형의 넓이 [[1/2]] × %d × k = 1에서 k = %s. 구하는 넓이 = %s." % (a, plain(h), plain(ans)), topic="확률밀도함수의 그래프", level="상")


def q11(r):
    while True:
        xs = r.choice([[0, 1, 2, 3], [1, 2, 3, 4], [-1, 0, 1, 2], [0, 2, 4, 6], [-2, -1, 0, 1]])
        d = r.choice([8, 10, 12])
        cut = sorted(r.sample(range(1, d), 3))
        cs = [cut[0], cut[1] - cut[0], cut[2] - cut[1], d - cut[2]]
        ia, ib = sorted(r.sample(range(4), 2))
        if cs[ia] != cs[ib]:
            break
    ps = [F(c, d) for c in cs]
    e, e2, v = dist_stats(xs, ps)
    # a, b 를 다시 풀어서 하나뿐인지 확인
    rest = [i for i in range(4) if i not in (ia, ib)]
    S = 1 - sum(ps[i] for i in rest)
    T = e - sum(xs[i] * ps[i] for i in rest)
    bb = (T - xs[ia] * S) / (xs[ib] - xs[ia]); aa = S - bb
    assert (aa, bb) == (ps[ia], ps[ib])
    ask = r.choice(["V(X)", "V(2X + 1)", "E(X^2)"])
    ans = {"V(X)": v, "V(2X + 1)": 4 * v, "E(X^2)": e2}[ask]
    wrong = [e2, v, 4 * v, e * e, 2 * v, e2 - e, 4 * v + 1]
    wrong = [w for w in wrong if w != ans]
    ch, an = mc(r, ans, wrong, lo=0)
    row = ["P(X = x)"] + [("a" if i == ia else "b" if i == ib else fs(ps[i])) for i in range(4)] + ["1"]
    return dict(type="mc", prompt="이산확률변수 X의 확률분포를 표로 나타내면 다음과 같다. E(X) = %s일 때, %s의 값은? (단, a, b는 상수이다.)" % (fs(e), ask),
                table={"head": ["X"] + [str(x) for x in xs] + ["합계"], "rows": [row]}, choices=ch, answer=an,
                why="a + b = %s, %s = %s에서 a = %s, b = %s. E(X^2) = %s, V(X) = %s." % (plain(S), lin([(xs[ia], "a"), (xs[ib], "b")]), plain(T), plain(aa), plain(bb), plain(e2), plain(v)),
                topic="확률분포와 분산(수능형)", level="상")


def q12(r):
    while True:
        m = r.choice([20, 30, 40, 50, 60, 100])
        s = r.choice([2, 4, 6, 8, 10])
        a = m - r.choice([1, 2, 3, 5, 7]) * 2
        b = 2 * m - a
        z0 = r.choice([F(-2), F(-1), F(1), F(2), F(3, 2), F(-3, 2)])
        c = m + z0 * s
        pc = pz(-INF, z0)
        za, zb = sorted(r.sample([F(-2), F(-1), F(1), F(2), F(-3, 2), F(3, 2), F(5, 2), F(-5, 2), F(0)], 2))
        if (za * s).denominator == 1 and (zb * s).denominator == 1 and c.denominator == 1 and {abs(za), abs(zb)} != {abs(z0)} and m + za * s > 0 and a > 0:
            break
    lo_, hi_ = m + za * s, m + zb * s
    ans = pz(za, zb)
    # σ 가 하나뿐인지: 표에서 P(X ≤ c) 값이 같은 z는 z0 하나
    zcand = [z for z in [F(x, 2) for x in range(-6, 7) if x] if abs(z) in TB and pz(-INF, z) == pc]
    assert zcand == [z0]
    wrong = zwrong(za, zb, ans)
    assert len(wrong) >= 4
    ch, an = mc(r, ans, wrong, fmt=d4, lo=0, hi=9999)
    prompt = ("확률변수 X가 정규분포 N(m, σ^2)을 따르고 P(X ≤ %d) = P(X ≥ %d), P(X ≤ %d) = %s일 때, 아래 표준정규분포표를 이용하여 구한 P(%d ≤ X ≤ %d)의 값은?"
              % (a, b, c, d4(pc), lo_, hi_))
    return dict(type="mc", prompt=prompt, table=ztable([z0, za, zb]), choices=ch, answer=an,
                why="m = (%d + %d) ÷ 2 = %d. P(Z ≤ %s) = %s에서 (%d − %d)/σ = %s, σ = %d. 구하는 확률 = P(%s ≤ Z ≤ %s) = %s."
                    % (a, b, m, zs(z0), d4(pc), c, m, zs(z0), s, zs(za), zs(zb), d4(ans)),
                topic="정규분포(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p = r.choice(PS)
        n = r.randint(3, 30)
        e = n * p
        if e.denominator != 1:
            continue
        q = 1 - p
        c = binom_pmf(n, p, 1) / binom_pmf(n, p, 0)
        assert c == n * p / q
        if c.denominator <= 9:
            break
    v = n * p * q
    # 거꾸로 풀어 하나뿐인지
    q2 = e / c
    assert q2 == q and (e / (1 - q2)) == n
    return dict(type="short", prompt="확률변수 X가 이항분포 B(n, p)를 따르고 P(X = 1) = %s × P(X = 0), E(X) = %d일 때, V(X)의 값을 구하시오. (단, 0 < p < 1)" % (fs(c), e),
                answer=plain(v), accept=[fs(v)] + ([str(float(v))] if v.denominator in (2, 4, 5, 8, 10, 20, 25, 40, 50) and v.denominator != 1 else []), why="P(X=1)/P(X=0) = np/(1 − p) = %s, np = %d이므로 1 − p = %s, V(X) = np(1 − p) = %s." % (plain(c), e, plain(q), plain(v)),
                topic="이항분포", level="중")


def s14(r):
    n = r.randint(4, 8)
    kind = r.choice(["큰 수", "작은 수", "두 수의 차"])
    pairs = list(itertools.combinations(range(1, n + 1), 2))
    f = {"큰 수": max, "작은 수": min, "두 수의 차": lambda c: c[1] - c[0]}[kind]
    xs = sorted({f(c) for c in pairs})
    ps = [F(sum(1 for c in pairs if f(c) == x), len(pairs)) for x in xs]
    e, _, _ = dist_stats(xs, ps)
    tot = len(pairs)
    form = {"큰 수": "(k − 1)", "작은 수": "(%d − k)" % n, "두 수의 차": "(%d − k)" % n}[kind]
    for x, p in zip(xs, ps):
        assert p == F((x - 1) if kind == "큰 수" else (n - x), tot)
    dist = ", ".join("P(X=%d)=%s" % (x, plain(p)) for x, p in zip(xs, ps))
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 2장의 카드를 동시에 뽑을 때, 뽑은 카드에 적힌 %s를 확률변수 X라 하자. "
              "E(X)를 구하시오. (풀이 과정을 쓰시오.)") % (n, n, kind if kind == "두 수의 차" else "두 수 중 " + kind)
    return dict(type="essay", prompt=prompt, h=48, answer=plain(e),
                model="X가 가질 수 있는 값은 %s. 전체 %dC2 = %d가지, X = k인 경우는 %s가지이므로 %s. E(X) = %s."
                      % (", ".join(map(str, xs)), n, tot, form, dist, plain(e)),
                keyPoints=["X의 값 %s" % ", ".join(map(str, xs)), "확률분포 %s" % dist, "E(X) = %s" % plain(e)],
                rubric=[{"text": "X가 가질 수 있는 값을 구함: %s" % ", ".join(map(str, xs)), "points": 2},
                        {"text": "확률분포를 구함: %s" % dist, "points": 4},
                        {"text": "E(X) = %s" % plain(e), "points": 2}],
                topic="이산확률변수의 기댓값", level="중상")


def s15(r):
    ctx = r.choice([("어느 학교 학생들의 키", "이 학교 학생 중에서 임의로 택한 한 명의 키", "키", "cm", [160, 165, 170, 172], [4, 5, 6, 8]),
                    ("어느 시험 응시자들의 점수", "응시자 중에서 임의로 택한 한 명의 점수", "점수", "점", [60, 65, 70, 72], [4, 6, 8, 10]),
                    ("어느 공장에서 생산하는 제품의 무게", "이 공장의 제품 중에서 임의로 택한 한 개의 무게", "무게", "g", [200, 250, 300, 500], [4, 6, 10, 12]),
                    ("어느 과수원에서 수확한 사과의 무게", "이 사과 중에서 임의로 택한 한 개의 무게", "무게", "g", [300, 320, 350], [10, 12, 20])])
    while True:
        m, s = r.choice(ctx[4]), r.choice(ctx[5])
        z1 = r.choice([F(1, 2), F(1), F(3, 2), F(-1), F(-1, 2)])
        z2 = r.choice([F(1), F(3, 2), F(2), F(5, 2)])
        if abs(z1) != z2 and (z1 * s).denominator == 1 and (z2 * s).denominator == 1:
            break
    a = m + z1 * s
    ans1 = pz(z1, INF)
    top = pz(z2, INF)
    k = m + z2 * s
    pct = "%.2f" % (top / 100)
    assert F(pct) == F(top, 100)
    u = ctx[3]
    U = u if u == "점" else " " + u   # 점수는 붙여 쓴다(72점), g 는 띄운다(200 g)
    prompt = ("%s는 평균이 %d%s, 표준편차가 %d%s인 정규분포를 따른다고 한다. 아래 표준정규분포표를 이용하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s가 %d%s 이상일 확률을 구하시오.\n(2) %s가 상위 %s %% 안에 들려면 몇 %s 이상이어야 하는지 구하시오.") % (
        ctx[0], m, U, s, U, ctx[1], a, U, ctx[2], pct, u)
    return dict(type="essay", prompt=prompt, h=60, table=ztable([z1, z2]), answer="(1) %s (2) %d%s" % (d4(ans1), k, U),
                model="X ~ N(%d, %d^2), Z = (X − %d)/%d. (1) P(X ≥ %d) = P(Z ≥ %s) = %s. (2) P(X ≥ k) = %s, 즉 P(Z ≥ (k − %d)/%d) = 0.5 − %s에서 (k − %d)/%d = %s, k = %d."
                      % (m, s, m, s, a, zs(z1), d4(ans1), d4(top), m, s, d4(TB[z2]), m, s, zs(z2), k),
                keyPoints=["표준화 Z = (X − %d)/%d" % (m, s), "(1) %s" % d4(ans1), "(k − %d)/%d = %s" % (m, s, zs(z2)), "(2) %d" % k],
                rubric=[{"text": "(1) P(X ≥ %d) = P(Z ≥ %s)로 표준화" % (a, zs(z1)), "points": 3}, {"text": "(1) %s" % d4(ans1), "points": 2},
                        {"text": "(2) P(Z ≥ (k − %d)/%d) = %s 에서 (k − %d)/%d = %s" % (m, s, d4(top), m, s, zs(z2)), "points": 3},
                        {"text": "(2) %d%s 이상" % (k, U), "points": 2}],
                topic="정규분포의 활용", level="상")


def s16(r):
    while True:
        p = r.choice(PS)
        n = r.randint(3, 8)
        e = n * p
        a, b = r.choice([2, 3, 4]), r.choice([-1, 1, 2, -2])
        v = n * p * (1 - p)
        e2 = v + e * e
        E1 = a * e + b
        if e.denominator == 1:
            break
    # 거꾸로: E(X) = (E1 − b)/a, V = E2 − E(X)^2, 1 − p = V/E(X), n = E(X)/p
    ex = (E1 - b) / a
    vv = e2 - ex * ex
    pp = 1 - vv / ex
    nn = ex / pp
    assert (pp, nn) == (p, n)
    ans2 = binom_pmf(n, p, 0) + binom_pmf(n, p, 1)
    assert ans2 == sum((p ** sum(t) * (1 - p) ** (n - sum(t)) for t in itertools.product((0, 1), repeat=n) if sum(t) <= 1), F(0))
    sb = ("+ %d" % b) if b > 0 else ("− %d" % -b)
    prompt = ("확률변수 X가 이항분포 B(n, p)를 따르고 E(%dX %s) = %s, E(X^2) = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) n과 p의 값을 각각 구하시오.\n(2) P(X ≤ 1)의 값을 구하시오.") % (a, sb, fs(E1), fs(e2))
    return dict(type="essay", prompt=prompt, h=72, answer="(1) n = %d, p = %s (2) %s" % (n, plain(p), plain(ans2)),
                model="(1) %sE(X) %s = %s에서 E(X) = np = %s. V(X) = E(X^2) − {E(X)}^2 = %s − %s = %s = np(1 − p)이므로 1 − p = %s, p = %s, n = %d. "
                      "(2) P(X ≤ 1) = P(X = 0) + P(X = 1) = (%s)^%d + %d × %s × (%s)^%d = %s."
                      % (a, sb, plain(E1), plain(e), plain(e2), plain(e * e), plain(v), plain(1 - p), plain(p), n,
                         plain(1 - p), n, n, plain(p), plain(1 - p), n - 1, plain(ans2)),
                keyPoints=["E(X) = %s" % plain(e), "V(X) = %s" % plain(v), "n = %d, p = %s" % (n, plain(p)), "(2) %s" % plain(ans2)],
                rubric=[{"text": "E(X) = np = %s임을 구함" % plain(e), "points": 3},
                        {"text": "V(X) = E(X^2) − {E(X)}^2 = %s임을 구함" % plain(v), "points": 3},
                        {"text": "(1) n = %d, p = %s" % (n, plain(p)), "points": 3},
                        {"text": "(2) P(X = 0) + P(X = 1) = %s" % plain(ans2), "points": 5}],
                topic="이항분포의 평균·분산과 확률", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
