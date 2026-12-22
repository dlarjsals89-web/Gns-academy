#!/usr/bin/env python3
"""확통-07 이산확률분포와 이항분포 (p-dist, 2022 개정 소단원 — 좁아진 새 범위) ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3 = 100점).
범위: 이산확률변수와 확률분포(확률질량함수), 평균(기댓값)·분산·표준편차, E(aX+b)·V(aX+b)·σ(aX+b), 이항분포와 그 평균·분산.
범위 밖(다음 단원 p-normal): 연속확률변수·확률밀도함수·정규분포·표준정규분포 — 쓰지 않는다. (이항분포의 정규분포 근사도 다음 단원.)
(옛 gen_p-dist.py 에서 범위 안 문항 q1·q2·q3·q4·q8·q9·q11·s13·s14·s16 을 가져오고, 확률밀도함수·정규분포 문항 6개는 새 문항으로 바꿨다.)"""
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


META = dict(unit="p-dist", tag="확통-07", title="이산확률분포와 이항분포", grade="확률과 통계")
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
PS = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5)]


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
    """제곱할 값: 음수·분수는 괄호 (−3)^2, (19/5)^2"""
    x = F(x)
    t = plain(abs(x))
    return "(%s%s)" % ("−" if x < 0 else "", t) if (x < 0 or x.denominator != 1) else t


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


# ------------------------------------------------------------------ 옛 생성기에서 가져온 범위 안 문항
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
        ch, an = mc(r, ans, wrong, lo=0, hi=F(99, 100))
    return dict(type="mc", prompt="확률변수 X가 이항분포 B(n, p)를 따르고 E(X) = %s, V(X) = %s일 때, %s의 값은?" % (fs(e), fs(v), ask),
                choices=ch, answer=an, why="np = %s, np(1 − p) = %s에서 1 − p = %s, p = %s, n = %d." % (plain(e), plain(v), plain(1 - p), plain(p), n),
                topic="이항분포의 평균과 분산", level="하")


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
    """(옛 s14 를 넓힘: 2장 또는 3장, 가장 큰 수·가장 작은 수·두 수의 차)"""
    k = r.choice([2, 2, 3])
    n = r.randint(4, 9) if k == 2 else r.randint(5, 9)
    kind = r.choice(["큰 수", "작은 수", "두 수의 차"] if k == 2 else ["큰 수", "작은 수"])
    hands = list(itertools.combinations(range(1, n + 1), k))
    f = {"큰 수": max, "작은 수": min, "두 수의 차": lambda c: c[1] - c[0]}[kind]
    xs = sorted({f(c) for c in hands})
    tot = len(hands)
    cnts = [sum(1 for c in hands if f(c) == x) for x in xs]
    ps = [F(c, tot) for c in cnts]
    e, _, _ = dist_stats(xs, ps)
    # 검산(다른 방법): 경우의 수 공식과 기댓값 공식
    for x, c in zip(xs, cnts):
        assert c == (comb(x - 1, k - 1) if kind == "큰 수" else comb(n - x, k - 1) if kind == "작은 수" else n - x)
    assert e == {"큰 수": F(k * (n + 1), k + 1), "작은 수": F(n + 1, k + 1), "두 수의 차": F(n + 1, 3)}[kind]
    dist = ", ".join("P(X = %d) = %s" % (x, plain(p)) for x, p in zip(xs, ps))
    what = "두 수의 차" if kind == "두 수의 차" else ("두 수 중 " + kind if k == 2 else "세 수 중 가장 " + kind)
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 %d장의 카드를 동시에 뽑을 때, 뽑은 카드에 적힌 %s를 확률변수 X라 하자. "
              "E(X)를 구하시오. (풀이 과정을 쓰시오.)") % (n, n, k, what)
    return dict(type="essay", prompt=prompt, h=48, answer=plain(e),
                model="X가 가질 수 있는 값은 %s. 전체 경우의 수는 %dC%d = %d이고, 각 값이 되는 경우의 수는 차례로 %s이므로 %s. E(X) = %s."
                      % (", ".join(map(str, xs)), n, k, tot, ", ".join(map(str, cnts)), dist, plain(e)),
                keyPoints=["X의 값 %s" % ", ".join(map(str, xs)), "확률분포 %s" % dist, "E(X) = %s" % plain(e)],
                rubric=[{"text": "X가 가질 수 있는 값을 구함: %s" % ", ".join(map(str, xs)), "points": 2},
                        {"text": "확률분포를 구함: %s" % dist, "points": 4},
                        {"text": "E(X) = %s" % plain(e), "points": 2}],
                topic="이산확률변수의 기댓값", level="중상")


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


# ------------------------------------------------------------------ 새 문항 (확률밀도함수·정규분포 문항을 대신함)
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def coef(m, v="a"):
    return v if m == 1 else "%d%s" % (m, v)


def q5(r):
    while True:
        xs = r.choice([[0, 1, 2, 3], [1, 2, 3, 4], [-1, 0, 1, 2], [1, 3, 5, 7], [2, 4, 6, 8], [-2, 0, 2, 4]])
        d = r.choice([8, 10, 12, 16, 20])
        u, m = r.randint(1, 3), r.choice([2, 3])
        i, j = r.sample(range(4), 2)
        rest = d - u - m * u
        if rest < 2:
            continue
        c1 = r.randint(1, rest - 1)
        cs = [0] * 4
        cs[i], cs[j] = u, m * u
        o = [t for t in range(4) if t not in (i, j)]
        cs[o[0]], cs[o[1]] = c1, rest - c1
        lo = r.randint(0, 2)
        hi = r.randint(lo + 1, 3) if lo < 3 else 3
        if (lo, hi) == (0, 3):
            continue
        idx = list(range(lo, hi + 1))
        if not (i in idx or j in idx) or (i in idx and j in idx and len(idx) == 2):
            continue
        break
    ps = [F(c, d) for c in cs]
    a = F(u, d)
    known = ps[o[0]] + ps[o[1]]
    assert sum(ps) == 1 and (1 - known) / (1 + m) == a          # 거꾸로: a + ma = 1 − (아는 확률의 합)
    ans = sum(ps[t] for t in idx)
    if lo == 0:
        txt = "P(X ≤ %d)" % xs[hi]
    elif hi == 3:
        txt = "P(X ≥ %d)" % xs[lo]
    else:
        txt = "P(%d ≤ X ≤ %d)" % (xs[lo], xs[hi])
    wrong = [1 - ans, ans - ps[idx[0]] if len(idx) > 1 else ans + ps[(idx[0] + 1) % 4], a, (m + 1) * a, known, ans + a, ans - a]
    wrong = [w for w in wrong if 0 < w < 1]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    row = ["P(X = x)"] + [("a" if t == i else coef(m) if t == j else fs(ps[t])) for t in range(4)] + ["1"]
    return dict(type="mc", prompt="이산확률변수 X의 확률분포를 표로 나타내면 다음과 같다. %s의 값은? (단, a는 상수이다.)" % txt,
                table={"head": ["X"] + [str(x) for x in xs] + ["합계"], "rows": [row]}, choices=ch, answer=an,
                why="확률의 합이 1이므로 a + %s = 1 − %s, a = %s. %s = %s." % (coef(m), plain(known), plain(a), txt, plain(ans)),
                topic="확률분포의 성질", level="중")


def q6(r):
    while True:
        n = r.choice([3, 4, 4, 5])
        p = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4)] if n < 5 else [F(1, 2), F(1, 3), F(2, 3)])
        q = 1 - p
        kind = r.randrange(4)
        k = r.randint(1, n - 1)
        if kind == 0:
            txt, pred = "P(X = %d)" % k, (lambda s: s == k)
            wrong = [p ** k * q ** (n - k), comb(n, k) * p ** (n - k) * q ** k, comb(n, k) * p ** k, F(k, n), comb(n, k) * F(1, 2 ** n)]
        elif kind == 1:
            txt, pred = "P(X ≥ 1)", (lambda s: s >= 1)
            wrong = [q ** n, 1 - p ** n, n * p * q ** (n - 1), p ** n, 1 - n * p * q ** (n - 1)]
        elif kind == 2:
            txt, pred = "P(X ≤ 1)", (lambda s: s <= 1)
            wrong = [n * p * q ** (n - 1), q ** n, 1 - q ** n, q ** n + p * q ** (n - 1), 1 - q ** n - n * p * q ** (n - 1)]
        else:
            txt, pred = "P(X ≥ %d)" % (n - 1), (lambda s: s >= n - 1)
            wrong = [n * p ** (n - 1) * q, p ** n, p ** (n - 1) * q + p ** n, 1 - p ** n, 1 - n * p ** (n - 1) * q - p ** n]
        ans = sum(binom_pmf(n, p, s) for s in range(n + 1) if pred(s))
        # 검산: 성공/실패 열 2^n 개를 모두 세기
        brute = F(0)
        for seq in itertools.product((0, 1), repeat=n):
            if pred(sum(seq)):
                brute += p ** sum(seq) * q ** (n - sum(seq))
        assert brute == ans
        wrong = [w for w in wrong if 0 < w < 1 and w != ans]
        if 0 < ans < 1 and len(set(wrong)) >= 3:
            break
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    if kind == 0:
        why = "P(X = %d) = %dC%d × (%s)^%d × (%s)^%d = %s." % (k, n, k, plain(p), k, plain(q), n - k, plain(ans))
    elif kind == 1:
        why = "P(X ≥ 1) = 1 − P(X = 0) = 1 − (%s)^%d = %s." % (plain(q), n, plain(ans))
    elif kind == 2:
        why = "P(X ≤ 1) = P(X = 0) + P(X = 1) = (%s)^%d + %d × %s × (%s)^%d = %s." % (plain(q), n, n, plain(p), plain(q), n - 1, plain(ans))
    else:
        why = "P(X = %d) + P(X = %d) = %d × (%s)^%d × %s + (%s)^%d = %s." % (n - 1, n, n, plain(p), n - 1, plain(q), plain(p), n, plain(ans))
    return dict(type="mc", prompt="확률변수 X가 이항분포 B(%d, %s)을 따를 때, %s의 값은?" % (n, fs(p), txt), choices=ch, answer=an, why=why,
                topic="이항분포의 확률", level="중")


def q7(r):
    while True:
        xs = r.choice([[0, 1, 2, 3], [1, 2, 3, 4], [-1, 0, 1, 2], [0, 2, 4, 6], [1, 3, 5, 7], [-2, 0, 2, 4]])
        d = r.choice([4, 5, 6, 8, 10])
        cut = sorted(r.sample(range(1, d), 3))
        cs = [cut[0], cut[1] - cut[0], cut[2] - cut[1], d - cut[2]]
        ps = [F(c, d) for c in cs]
        e, e2, v = dist_stats(xs, ps)
        a, b = r.choice([2, 3, -2, -3]), r.choice([1, 2, 3, 5])
        we = F(sum(xs), 4)
        wv = r.choice([e2, e2 - e])
        tv = a * a * v
        wt = r.choice([abs(a) * v, a * a * v + b, a * a * e2])
        if e == 0 or we == e or wv == v or wv <= 0 or wt == tv or len(set(cs)) < 2:
            continue
        cands = [("E(X) = %s" % fs(e), True) if r.random() < .5 else ("E(X) = %s" % fs(we), False),
                 ("V(X) = %s" % fs(v), True) if r.random() < .5 else ("V(X) = %s" % fs(wv), False),
                 ("V(%dX + %d) = %s" % (a, b, fs(tv)), True) if r.random() < .5 else ("V(%dX + %d) = %s" % (a, b, fs(wt)), False)]
        if any(t for _, t in cands):
            break
    # 검산: Y = aX + b 의 분포에서 직접 분산을 구해 a^2 V(X) 와 비교
    _, _, vy = dist_stats([a * x + b for x in xs], ps)
    assert vy == tv
    cands = [(s.replace("(-", "(−"), t) for s, t in cands]
    box, opts, an = bogi_pick(r, cands)
    return dict(type="mc", prompt="이산확률변수 X의 확률분포를 표로 나타내면 다음과 같다. 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                table={"head": ["X"] + [str(x) for x in xs] + ["합계"], "rows": [["P(X = x)"] + [fs(p) for p in ps] + ["1"]]},
                box=box, choices=opts, answer=an,
                why="E(X) = %s, E(X^2) = %s, V(X) = %s − %s^2 = %s, V(%s) = %d × %s = %s." % (plain(e), plain(e2), plain(e2), sq(e), plain(v),
                                                                                  ("%dX + %d" % (a, b)).replace("-", "−"), a * a, plain(v), plain(tv)),
                topic="평균·분산의 계산과 성질", level="중")


def q10(r):
    evs = [("3의 배수의 눈", F(1, 3)), ("홀수의 눈", F(1, 2)), ("6의 약수의 눈", F(2, 3)), ("5 이상의 눈", F(1, 3)), ("소수의 눈", F(1, 2)), ("1의 눈", F(1, 6))]
    while True:
        name, p = r.choice(evs)
        n = r.choice([12, 18, 24, 30, 36, 48, 60, 72])
        a, b = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3])
        q = 1 - p
        if (n * p * q).denominator == 1 and a != b:
            break
    ask = r.choice(["E(Y)", "V(Y)"])
    ys = [a * k - b * (n - k) for k in range(n + 1)]
    pm = [binom_pmf(n, p, k) for k in range(n + 1)]
    ey, _, vy = dist_stats(ys, pm)                       # 점수 Y의 분포에서 직접 계산
    assert ey == (a + b) * n * p - b * n and vy == (a + b) ** 2 * n * p * q
    if ask == "E(Y)":
        ans = int(ey)
        wrong = [int(a * n * p), int((a + b) * n * p), int(a * n * p + b * n * q), int((a - b) * n * p), int(a * n * p - b * n)]
        ch, an = mc(r, ans, [w for w in wrong if w != ans])
    else:
        ans = int(vy)
        wrong = [int(a * a * n * p * q), int((a + b) * n * p * q), int((a * a + b * b) * n * p * q), int((a - b) ** 2 * n * p * q), int(n * p * q)]
        ch, an = mc(r, ans, [w for w in wrong if w != ans and w > 0], lo=0)
    prompt = ("한 개의 주사위를 %d번 던지는 게임에서 한 번 던질 때마다 %s이 나오면 %d점을 얻고, 그 외의 눈이 나오면 %d점을 잃는다. "
              "이 게임에서 얻는 점수의 합을 확률변수 Y라 할 때, %s의 값은?") % (n, name, a, b, ask)
    why = ("%s이 나오는 횟수를 X라 하면 X는 이항분포 B(%d, %s)을 따르고 Y = %dX − %s(%d − X) = %dX − %d. E(X) = %s, V(X) = %s이므로 %s = %s."
           % (name, n, plain(p), a, "" if b == 1 else str(b), n, a + b, b * n, plain(n * p), plain(n * p * q), ask, ans))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="이항분포의 활용", level="상")


def q12(r):
    kind = r.randrange(2)
    if kind == 0:
        while True:
            p = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5)])
            m = r.randint(2, 12)                     # m = np
            n = m / p
            if n.denominator == 1 and 6 <= n <= 60:
                n = int(n)
                break
        c = m * m
        # 거꾸로: E(X^2) = V(X) + {E(X)}^2 이므로 (np)^2 = c 인 자연수 n 은 하나뿐
        sols = [t for t in range(1, 400) if (t * p) ** 2 == c]
        assert sols == [n]
        e, e2, v = binom_stats_brute(n, p)
        assert e2 == v + c
        wrong = [int(c / p) if (c / p).denominator == 1 else n + 3, m, 2 * n, n + m, c, n // 2 if n % 2 == 0 else n - 1]
        ch, an = mc(r, n, [w for w in wrong if w != n and w > 0], lo=0)
        return dict(type="mc", prompt="확률변수 X가 이항분포 B(n, %s)을 따르고 E(X^2) = V(X) + %d일 때, 자연수 n의 값은?" % (fs(p), c), choices=ch, answer=an,
                    why="E(X^2) = V(X) + {E(X)}^2이므로 {E(X)}^2 = %d, E(X) = %s × n = %d에서 n = %d." % (c, plain(p), m, n),
                    topic="이항분포의 평균과 분산(수능형)", level="상")
    while True:
        p = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(4, 5), F(1, 6), F(5, 6)])
        n = r.choice([16, 18, 20, 25, 32, 36, 45, 48, 50, 64, 72, 75, 80, 100])
        q = 1 - p
        a, b = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3])
        if (n * p * q).denominator == 1:
            break
    e, e2, v = binom_stats_brute(n, p)                       # 확률질량함수에서 직접 계산
    assert e == n * p and v == n * p * q
    ask = r.choice(["V", "E2"])
    if ask == "V":
        q_txt, ans = "V(%dX + %d)" % (a, b), int(a * a * v)
        wrong = [int(a * v), int(a * a * v) + b, int(a * a * e), int(a * e) + b, int(v), int(a * a * e2)]
    else:
        q_txt, ans = "E(X^2)", int(e2)
        wrong = [int(v), int(e * e), int(e * e - v), int(v + e), int(n * n * p * q), int(e * e + e)]
    ch, an = mc(r, ans, [w for w in wrong if w != ans and w > 0], lo=0)
    nn = str(n).translate(SUB)
    pmf = "P(X = x) = %sCₓ (%s)^x (%s)^(%d−x) (x = 0, 1, 2, …, %d)" % (nn, fs(p), fs(q), n, n)
    return dict(type="mc", prompt="이산확률변수 X의 확률질량함수가 %s일 때, %s의 값은?" % (pmf, q_txt), choices=ch, answer=an,
                why="X는 이항분포 B(%d, %s)을 따르므로 E(X) = %s, V(X) = %s. 따라서 %s = %d." % (n, plain(p), plain(e), plain(v), q_txt, ans),
                topic="이항분포의 확률질량함수(수능형)", level="상")


def s15(r):
    while True:
        cnt = [r.randint(1, 3) for _ in range(3)]
        nums = r.choice([[1, 2, 3], [1, 2, 3], [0, 1, 2], [1, 3, 5], [2, 3, 4]])
        N = sum(cnt)
        if N < 5 or len(set(cnt)) == 1:
            continue
        balls = [nums[i] for i in range(3) for _ in range(cnt[i])]
        pairs = list(itertools.combinations(range(N), 2))
        tally = {}
        for i, j in pairs:
            s = balls[i] + balls[j]
            tally[s] = tally.get(s, 0) + 1
        xs = sorted(tally)
        ps = [F(tally[x], len(pairs)) for x in xs]
        e, e2, v = dist_stats(xs, ps)
        if len(xs) >= 4 and v.denominator <= 60:
            break
    # 검산(다른 방법): 공 한 개에 적힌 수의 평균 μ, 분산 s2 → 2개의 합의 평균 2μ, 분산 2·s2·(N−2)/(N−1)
    mu = F(sum(balls), N)
    s2 = F(sum(t * t for t in balls), N) - mu * mu
    assert e == 2 * mu and v == 2 * s2 * F(N - 2, N - 1)
    dist = ", ".join("P(X = %d) = %s" % (x, plain(p)) for x, p in zip(xs, ps))
    vals = ", ".join(map(str, xs))
    prompt = ("%d, %d, %d이 하나씩 적힌 공이 각각 %d개, %d개, %d개 들어 있는 주머니에서 임의로 2개의 공을 동시에 꺼낼 때, 꺼낸 공에 적힌 두 수의 합을 확률변수 X라 하자. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) X의 확률분포를 표로 나타내시오.\n(2) E(X)와 V(X)를 각각 구하시오.") % (nums[0], nums[1], nums[2], cnt[0], cnt[1], cnt[2])
    prompt = prompt.replace("%d이 하나씩" % nums[2], "%d%s 하나씩" % (nums[2], "이" if str(nums[2])[-1] in "013678" else "가"))
    return dict(type="essay", prompt=prompt, h=64, answer="(1) %s (2) E(X) = %s, V(X) = %s" % (dist, plain(e), plain(v)),
                model="(1) 공 %d개에서 2개를 꺼내는 경우의 수는 %dC2 = %d. X가 가질 수 있는 값은 %s이고 %s. (2) E(X) = %s, E(X^2) = %s이므로 V(X) = %s − %s^2 = %s."
                      % (N, N, len(pairs), vals, dist, plain(e), plain(e2), plain(e2), sq(e), plain(v)),
                keyPoints=["X의 값 %s" % vals, dist, "E(X) = %s" % plain(e), "V(X) = %s" % plain(v)],
                rubric=[{"text": "(1) X가 가질 수 있는 값을 모두 구함: %s" % vals, "points": 2},
                        {"text": "(1) 각 확률을 구해 표로 나타냄: %s" % dist, "points": 3},
                        {"text": "(2) E(X) = %s" % plain(e), "points": 2},
                        {"text": "(2) E(X^2) = %s%s 구하고 V(X) = %s" % (plain(e2), "을" if plain(e2)[-1] in "013678" else "를", plain(v)), "points": 3}],
                topic="확률분포와 평균·분산", level="상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
