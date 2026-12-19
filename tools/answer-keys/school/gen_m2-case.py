#!/usr/bin/env python3
"""중2-07 경우의 수 — ③ 응용·심화 학교 시험형 20회분 생성기 (2층 문제 검수팀 E, 새로 만듦).
범위: 사건과 경우의 수, 합의 법칙(또는), 곱의 법칙(동시에), 한 줄로 세우기, 자연수 만들기, 대표 뽑기, 길·색칠·도형 개수.
모든 정답은 경우를 하나하나 세어(전수 조사) 구한다. nPr·nCr 기호와 확률은 쓰지 않는다(중2 경우의 수 범위)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-case", tag="중2-07", title="경우의 수", grade="중2")
DICE = list(itertools.product(range(1, 7), repeat=2))


def jo(n, a, b):
    """숫자 뒤 조사: 받침 있으면 a(이/을/은/과), 없으면 b(가/를/는/와)"""
    return a if str(n)[-1] in "013678" else b


# ======================================================================
# 정답 번호 고르게 (E팀, 2026-12-15) — 이 파일의 모든 선택형이 여기 mc / mcs / pick_sets 를 거친다.
# common.mc 는 정답보다 작은(큰) 오답 후보가 모자라면 정답을 가운데로 당겨 ②·③에 몰린다.
# 여기서는 20회 × 12문항 동안 번호별 사용 횟수(_CNT)를 세어, 덜 쓴 번호에 정답이 오게 오답을 고른다.
# 오답은 출제자가 준 후보(실수 유형)를 먼저 쓰고, 한쪽이 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(0·음수·범위 밖 값은 보태지 않는다).
import common as _cm
_CNT = [0] * 5


def _least(r, feas, cost=None):
    cost = cost or {}
    best = min(_CNT[t] + cost.get(t, 0) for t in feas)
    return r.choice([t for t in feas if _CNT[t] + cost.get(t, 0) == best])


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = isinstance(ans, (int, F)) and not isinstance(ans, bool)
    wrong = list(wrong)
    if keep_order or not isnum:
        ch, a = _cm.mc(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        _CNT[int(a) - 1] += 1
        return ch, a
    if (fmt is not None and isinstance(ans, int) and len(wrong) == 4 and all(isinstance(w, int) for w in wrong)
            and set(wrong) | {ans} == set(range(5)) and not all(str(k) in str(fmt(k)) for k in range(5))):
        # 보기 번호(0~4)를 넘긴 경우(문장 보기): 정답 자리를 덜 쓴 번호로
        t = _least(r, range(5))
        rest = list(wrong); r.shuffle(rest)
        order = rest[:t] + [ans] + rest[t:]
        shown = [fmt(k) for k in order]
        assert len(set(shown)) == 5
        _CNT[t] += 1
        return shown, str(t + 1)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if isinstance(w, (int, F)) and not isinstance(w, bool) and F(w) != A and ok(F(w)) and F(w) not in given:
            given.append(F(w))
    neg_ok = A <= 0 or any(g <= 0 for g in given)
    if A.denominator > 1:
        step = F(1, A.denominator)
    else:
        a = abs(A)
        step = F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10 if a < 1000 else 50)
        gaps = [abs(g - A) for g in given if g.denominator == 1]
        if gaps and min(gaps) > step and a >= 30:
            step = min(gaps) if min(gaps) <= a / 4 else step
    fills = []
    for k in range(1, 40):
        for c in (A - k * step, A + k * step):
            if c not in given and c not in fills and ok(c) and (neg_ok or c > 0):
                fills.append(c)
    sg, lg = [g for g in given if g < A], [g for g in given if g > A]
    sf = sorted([f for f in fills if f < A], key=lambda v: A - v)
    lf = sorted([f for f in fills if f > A], key=lambda v: v - A)
    feas, cost = [], {}
    for t in range(5):
        if t <= len(sg) + len(sf) and 4 - t <= len(lg) + len(lf):
            feas.append(t)
            cost[t] = 1.5 * (max(0, t - len(sg)) + max(0, 4 - t - len(lg)))
    assert feas, ("보기를 만들 수 없음", ans, wrong)
    t = _least(r, feas, cost)
    chosen = (sg + sf)[:t] + (lg + lf)[:4 - t]
    chosen = [int(c) if (isinstance(ans, int) and c.denominator == 1) else c for c in chosen]
    ch, a = _cm.mc(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)
    assert int(a) - 1 == t, (ans, chosen, a, t)
    _CNT[t] += 1
    return ch, a


def mcs(r, ans, wrong):
    """문자열 보기 5개: 정답 자리를 덜 쓴 번호로, 오답은 섞는다."""
    opts = [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 4, (ans, wrong)
    t = _least(r, range(5))
    r.shuffle(opts)
    order = opts[:t] + [ans] + opts[t:]
    _CNT[t] += 1
    return order, str(t + 1)


def pick_sets(r, key, SETS):
    """<보기> 고르기: SETS 순서(ㄱ, ㄴ, …)를 지키면서 정답 key 가 덜 쓴 번호에 오게 나머지 4개를 고른다."""
    i = SETS.index(key)
    before, after = SETS[:i], SETS[i + 1:]
    feas = [t for t in range(5) if t <= len(before) and 4 - t <= len(after)]
    t = _least(r, feas)
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=SETS.index)
    _CNT[t] += 1
    return opts, str(t + 1)
# ======================================================================


def nmc(r, ans, wrong, unit=""):
    """개수 보기: 자연수만, 작은 값부터."""
    ws = [w for w in wrong if isinstance(w, int) and w > 0]
    return mc(r, int(ans), ws, fmt=(lambda v: "%d%s" % (v, unit)) if unit else None, lo=0)


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    N = r.choice([10, 12, 15, 18, 20, 24, 30])
    kind = r.choice(["배수", "약수", "소수", "이상이하"])
    if kind == "배수":
        k = r.choice([2, 3, 4, 5, 6]); fav = [x for x in range(1, N + 1) if x % k == 0]; txt = "%d의 배수가 적힌 카드가 나오는" % k
    elif kind == "약수":
        k = r.choice([12, 18, 20, 24, 30, 36]); fav = [x for x in range(1, N + 1) if k % x == 0]; txt = "%d의 약수가 적힌 카드가 나오는" % k
    elif kind == "소수":
        fav = [x for x in range(2, N + 1) if all(x % d for d in range(2, x))]; txt = "소수가 적힌 카드가 나오는"
    else:
        a = r.randint(3, N // 2); b = r.randint(a + 2, N - 1); fav = [x for x in range(1, N + 1) if a <= x <= b]; txt = "%d 이상 %d 이하의 수가 적힌 카드가 나오는" % (a, b)
    ans = len(fav)
    ch, a_ = mc(r, ans, [w for w in (ans + 1, ans - 1, ans + 2, ans - 2, N - ans) if w > 0], lo=0, hi=N)
    return dict(type="mc", prompt="1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 한 장을 뽑을 때, %s 경우의 수는?" % (N, N, txt), choices=ch, answer=a_,
                why="조건에 맞는 수: %s → %d가지." % (", ".join(map(str, fav)), ans), topic="사건과 경우의 수", level="하")


def q2(r):
    while True:
        N = r.choice([20, 24, 30, 36, 40, 50])
        a, b = sorted(r.sample([2, 3, 4, 5, 6, 7, 8, 9], 2))
        A = [x for x in range(1, N + 1) if x % a == 0]; B = [x for x in range(1, N + 1) if x % b == 0]
        both = [x for x in A if x in B]
        if b % a != 0 and len(B) >= 2:
            break
    ans = len(set(A) | set(B))
    assert ans == len(A) + len(B) - len(both)
    ch, a_ = mc(r, ans, [w for w in (len(A) + len(B), len(A) + len(B) + len(both), len(A) * len(B), ans - 1, ans + 1, len(A)) if w > 0], lo=0, hi=N)
    why = "%d의 배수 %d개, %d의 배수 %d개" % (a, len(A), b, len(B))
    why += (", 둘 다인 수(%s) %d개는 한 번만 세므로 %d + %d − %d = %d." % (", ".join(map(str, both)), len(both), len(A), len(B), len(both), ans)) if both else "이고 겹치는 수가 없으므로 %d + %d = %d." % (len(A), len(B), ans)
    return dict(type="mc", prompt="1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 한 장을 뽑을 때, %d의 배수 또는 %d의 배수가 적힌 카드가 나오는 경우의 수는?" % (N, N, a, b),
                choices=ch, answer=a_, why=why, topic="합의 법칙", level="하")


def q3(r):
    kind = r.choice(["옷", "옷3", "메뉴", "문자"])
    if kind == "옷":
        a, b = r.randint(3, 7), r.randint(2, 6)
        prompt = "티셔츠 %d종류와 바지 %d종류가 있다. 티셔츠와 바지를 각각 하나씩 골라 짝지어 입는 경우의 수는?" % (a, b); ans = a * b; wrong = [a + b, a * b + a, a * b - b, a * (b - 1), (a + 1) * b]
        why = "티셔츠를 고르는 %d가지 각각에 대하여 바지를 고르는 방법이 %d가지 → %d × %d = %d." % (a, b, a, b, ans)
    elif kind == "옷3":
        a, b, c = r.randint(2, 5), r.randint(2, 4), r.randint(2, 3)
        prompt = "티셔츠 %d종류, 바지 %d종류, 신발 %d종류가 있다. 티셔츠, 바지, 신발을 각각 하나씩 골라 차려입는 경우의 수는?" % (a, b, c); ans = a * b * c; wrong = [a + b + c, a * b + c, a * b, a * b * c + a, a * b * (c + 1), a * b * c - b]
        why = "%d × %d × %d = %d." % (a, b, c, ans)
    elif kind == "메뉴":
        a, b = r.randint(3, 6), r.randint(3, 6)
        prompt = "어느 분식집에 김밥 %d종류와 라면 %d종류가 있다. 김밥과 라면을 각각 한 종류씩 주문하는 경우의 수는?" % (a, b); ans = a * b; wrong = [a + b, a * b + b, a * b - a, (a - 1) * b, a * (b + 1)]
        why = "%d × %d = %d." % (a, b, ans)
    else:
        a, b = r.randint(3, 6), r.randint(2, 5)
        prompt = "자음 %d개와 모음 %d개가 있다. 자음 한 개와 모음 한 개를 짝지어 만들 수 있는 글자의 개수는?" % (a, b); ans = a * b; wrong = [a + b, a * b + a, a * b - b, a * (b + 1), (a - 1) * b]
        why = "%d × %d = %d." % (a, b, ans)
    ch, a_ = nmc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="곱의 법칙", level="하")


def q4(r):
    n = r.choice([1, 2, 3]); m = r.choice([1, 2]) if n < 3 else 1
    kind = r.choice(["전체", "조건", "조건"])
    coin = "동전 한 개" if n == 1 else "서로 다른 동전 %d개" % n
    die = "주사위 한 개" if m == 1 else "서로 다른 주사위 %d개" % m
    outs = [(c, d) for c in itertools.product("HT", repeat=n) for d in itertools.product(range(1, 7), repeat=m)]
    if kind == "전체":
        ans = len(outs)
        prompt = "%s와 %s를 동시에 던질 때, 일어나는 모든 경우의 수는?" % (coin, die)
        wrong = [2 * n + 6 * m, 2 * n * 6 * m, ans // 2, ans * 2, 2 ** n + 6 ** m, ans + 6]
        why = "동전 %s, 주사위 %s → %d가지." % (" × ".join(["2"] * n), " × ".join(["6"] * m), ans)
    else:
        if m == 1:
            dk, dt = r.choice([("짝수의 눈이", lambda d: d[0] % 2 == 0), ("소수의 눈이", lambda d: d[0] in (2, 3, 5)), ("3의 배수의 눈이", lambda d: d[0] % 3 == 0),
                               ("4 이하의 눈이", lambda d: d[0] <= 4), ("6의 약수의 눈이", lambda d: 6 % d[0] == 0), ("5 이상의 눈이", lambda d: d[0] >= 5)])
        else:
            dk, dt = r.choice([("서로 같은 눈이", lambda d: d[0] == d[1]), ("모두 짝수의 눈이", lambda d: d[0] % 2 == 0 and d[1] % 2 == 0), ("눈의 수의 합이 5가 되게", lambda d: d[0] + d[1] == 5),
                               ("눈의 수의 합이 10 이상이 되게", lambda d: d[0] + d[1] >= 10), ("모두 3의 배수의 눈이", lambda d: d[0] % 3 == 0 and d[1] % 3 == 0)])
        ct, cf = ("앞면이 나오고", lambda c: c == ("H",)) if n == 1 else r.choice([("서로 같은 면이 나오고", lambda c: len(set(c)) == 1), ("앞면이 한 개만 나오고", lambda c: c.count("H") == 1),
                                                                         ("모두 앞면이 나오고", lambda c: c.count("H") == n)])
        fav = [o for o in outs if cf(o[0]) and dt(o[1])]
        ans = len(fav)
        nc = len({o[0] for o in fav}); nd = len({o[1] for o in fav})
        assert nc * nd == ans
        prompt = "%s와 %s를 동시에 던질 때, 동전은 %s 주사위는 %s 나오는 경우의 수는?" % (coin, die, ct, dk)
        wrong = [nc + nd, ans + nd, ans + nc, len(outs), ans * 2, ans - 1, ans + 1]
        why = "동전 %d가지, 주사위 %d가지 → %d × %d = %d." % (nc, nd, nc, nd, ans)
    ch, a_ = nmc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="동전과 주사위", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    kind = r.choice(["합또는", "차", "배수", "곱"])
    if kind == "합또는":
        s, t = sorted(r.sample([3, 4, 5, 6, 8, 9, 10, 11], 2)); fav = [p for p in DICE if sum(p) in (s, t)]
        txt = "두 눈의 수의 합이 %d 또는 %d인" % (s, t); why = "합이 %d인 경우 %d가지, 합이 %d인 경우 %d가지 → %d가지." % (s, sum(1 for p in DICE if sum(p) == s), t, sum(1 for p in DICE if sum(p) == t), len(fav))
    elif kind == "차":
        d = r.choice([1, 2, 3, 4]); fav = [p for p in DICE if abs(p[0] - p[1]) == d]; txt = "두 눈의 수의 차가 %d인" % d; why = "순서쌍을 세면 %d가지." % len(fav)
    elif kind == "배수":
        k = r.choice([4, 5, 6]); fav = [p for p in DICE if sum(p) % k == 0]; txt = "두 눈의 수의 합이 %d의 배수인" % k
        why = "합이 %s인 경우를 각각 세어 더하면 %d가지." % (", ".join(str(x) for x in range(k, 13, k)), len(fav))
    else:
        k = r.choice([6, 12, 4, 8]); fav = [p for p in DICE if p[0] * p[1] == k]; txt = "두 눈의 수의 곱이 %d인" % k; why = "순서쌍 %s → %d가지." % (", ".join("(%d, %d)" % p for p in fav), len(fav))
    ans = len(fav)
    ch, a_ = mc(r, ans, [w for w in (ans + 1, ans - 1, ans + 2, ans // 2 if ans > 3 else ans + 3, ans * 2, ans - 2) if w > 0], lo=0, hi=36)
    return dict(type="mc", prompt="서로 다른 두 개의 주사위를 동시에 던질 때, %s 경우의 수는?" % txt, choices=ch, answer=a_, why=why, topic="두 주사위의 경우의 수", level="중")


def q6(r):
    n = r.choice([4, 5, 5, 6])
    names = "ABCDEF"[:n]
    tests = {"A맨앞": (lambda p: p[0] == "A", "A가 맨 앞에 서는"), "이웃": (lambda p: abs(p.index("A") - p.index("B")) == 1, "A와 B가 이웃하여 서는"),
             "양끝": (lambda p: {p[0], p[-1]} == {"A", "B"}, "A와 B가 양 끝에 서는"), "A끝": (lambda p: "A" in (p[0], p[-1]), "A가 맨 앞 또는 맨 뒤에 서는"),
             "이웃안함": (lambda p: abs(p.index("A") - p.index("B")) != 1, "A와 B가 이웃하지 않게 서는"), "맨앞맨뒤": (lambda p: p[0] == "A" and p[-1] == "B", "A가 맨 앞, B가 맨 뒤에 서는")}
    kind = r.choice(sorted(tests))
    f, txt = tests[kind]
    perms = list(itertools.permutations(names))
    ans = sum(1 for p in perms if f(p))
    tot = len(perms)
    ch, a_ = nmc(r, ans, [tot, tot - ans, ans // 2, ans * 2, factorial(n - 1), factorial(n - 2), ans + factorial(n - 2), 2 * factorial(n - 1)])
    return dict(type="mc", prompt="%s %d명이 한 줄로 설 때, %s 경우의 수는?" % (", ".join(names), n, txt), choices=ch, answer=a_,
                why="한 줄로 서는 모든 경우 %d가지 중 조건에 맞는 것을 세면 %d가지." % (tot, ans), topic="한 줄로 세우기", level="중")


def q7(r):
    zero = r.random() < 0.6
    k = r.choice([4, 5, 6]) if zero else r.choice([4, 5])
    cards = list(range(0, k)) if zero else list(range(1, k + 1))
    L = r.choice([2, 3])
    nums = [int("".join(map(str, p))) for p in itertools.permutations(cards, L) if p[0] != 0]
    kind = r.choice(["전체", "짝수", "홀수", "5의배수"] if zero else ["짝수", "홀수", "이상"])
    name = "두 자리" if L == 2 else "세 자리"
    if kind == "전체":
        fav = nums; txt = "%s의 자연수의 개수는?" % name
    elif kind == "짝수":
        fav = [x for x in nums if x % 2 == 0]; txt = "%s의 자연수 중 짝수의 개수는?" % name
    elif kind == "홀수":
        fav = [x for x in nums if x % 2 == 1]; txt = "%s의 자연수 중 홀수의 개수는?" % name
    elif kind == "5의배수":
        fav = [x for x in nums if x % 5 == 0]; txt = "%s의 자연수 중 5의 배수의 개수는?" % name
    else:
        t = sorted(nums)[len(nums) // 2 + r.randint(-2, 2)]; t = t // 10 * 10 if L == 2 else t // 100 * 100 + 10 * cards[1]
        fav = [x for x in nums if x >= t]; txt = "%s의 자연수 중 %d 이상인 수의 개수는?" % (name, t)
    ans = len(fav)
    allp = len(list(itertools.permutations(cards, L)))
    assert 0 < ans
    ch, a_ = nmc(r, ans, [allp if allp != ans else ans + k, len(cards) ** L, ans + 2, ans - 2, ans + k - 1, len(nums) - ans if len(nums) != ans else ans - 3, ans + 4, ans - 4])
    return dict(type="mc", prompt="%s의 숫자가 하나씩 적힌 %d장의 카드 중에서 %d장을 뽑아 만들 수 있는 %s" % (", ".join(map(str, cards)), k, L, txt), choices=ch, answer=a_,
                why="%s조건에 맞는 수를 자리별로 세면 %d개." % ("맨 앞자리에는 0이 올 수 없다. " if zero else "", ans), topic="자연수 만들기", level="중")


SETS3 = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q8(r):
    def st(kind, truth):
        n = r.choice([4, 5, 6])
        if kind == 0:
            val = n * (n - 1); bad = n * (n - 1) // 2; s = "%d명 중에서 회장 1명, 부회장 1명을 뽑는 경우의 수는 %d이다."
        elif kind == 1:
            val = n * (n - 1) // 2; bad = n * (n - 1); s = "%d명 중에서 대표 2명을 뽑는 경우의 수는 %d이다."
        elif kind == 2:
            n = r.choice([3, 4, 5]); val = factorial(n); bad = n * n if n * n != val else n * (n - 1); s = "%d명을 한 줄로 세우는 경우의 수는 %d이다."
        elif kind == 3:
            val = n * (n - 1) * (n - 2) // 6; bad = n * (n - 1) * (n - 2); s = "%d명 중에서 대표 3명을 뽑는 경우의 수는 %d이다."
        else:
            val = n * (n - 1) // 2; bad = n * (n - 1); s = "%d개 팀이 서로 한 번씩 빠짐없이 경기를 할 때, 치러지는 경기의 수는 %d이다."
        # 전수 조사로 확인
        ppl = range(n)
        chk = {0: len(list(itertools.permutations(ppl, 2))), 1: len(list(itertools.combinations(ppl, 2))), 2: len(list(itertools.permutations(ppl))),
               3: len(list(itertools.combinations(ppl, 3))), 4: len(list(itertools.combinations(ppl, 2)))}[kind]
        assert chk == val and bad != val
        return s % (n, val if truth else bad)
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    kinds = r.sample(range(5), 3)
    lines = [st(k, bool(t)) for k, t in zip(kinds, truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, a_ = pick_sets(r, key, SETS3)
    return dict(type="mc", prompt="경우의 수에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?", box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], l) for i, l in enumerate(lines)]},
                choices=opts, answer=a_, why="뽑는 순서(자격)가 다르면 n × (n − 1), 순서가 상관없는 대표 2명은 그 절반이다. 옳은 것: %s." % key, topic="대표 뽑기·한 줄로 세우기 (보기 고르기)", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def road_svg(a, b, c):
    """A —(a가지)— B —(b가지)— C, A —(c가지, 직접)— C"""
    W, H = 190, 90
    xa, xb, xc, y = 22, 95, 168, 34
    t = []
    def bundle(x1, x2, n, yy, bend):
        for i in range(n):
            off = (i - (n - 1) / 2) * bend
            t.append('<path d="M%d %d Q%.1f %.1f %d %d" fill="none" stroke="#000" stroke-width="1"/>' % (x1, yy, (x1 + x2) / 2, yy + off, x2, yy))
    bundle(xa, xb, a, y, 26); bundle(xb, xc, b, y, 26)
    for i in range(c):
        # A–C 직통 길: 두 길이 A·C 근처에서 붙어 보이지 않게 출발 각도를 다르게(3차 곡선)  [U 2라운드]
        dx, dy = (8, 44) if c == 1 else ((14, 40), (2, 66))[i]
        t.append('<path d="M%d %d C%d %d %d %d %d %d" fill="none" stroke="#000" stroke-width="1"/>' % (xa, y, xa + dx, y + dy, xc - dx, y + dy, xc, y))
    for x, n in ((xa, "A"), (xb, "B"), (xc, "C")):
        t.append('<circle cx="%d" cy="%d" r="9" fill="#fff" stroke="#000"/><text x="%d" y="%d" font-size="11" text-anchor="middle">%s</text>' % (x, y, x, y + 4, n))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(t))


def q9(r):
    a, b, c = r.randint(2, 4), r.randint(2, 4), r.randint(1, 2)
    kind = r.choice(["가기", "왕복", "B거쳐왕복"])
    go = a * b + c
    if kind == "가기":
        ans = go; txt = "A 지점에서 C 지점까지 가는 경우의 수는? (단, 같은 지점은 두 번 지나지 않는다.)"
        why = "B를 거치는 길 %d × %d = %d가지, B를 거치지 않는 길 %d가지 → %d가지." % (a, b, a * b, c, go)
        wrong = [a * b * c, a + b + c, a * b, go + a, go * 2, go - 1]
    elif kind == "왕복":
        ans = a * b * c * 2; txt = "A 지점에서 출발하여 C 지점까지 갔다가 A 지점으로 돌아올 때, 갈 때와 올 때 중 한 번만 B 지점을 거치는 경우의 수는?"
        why = "갈 때 B를 거치고(%d가지) 올 때 거치지 않는 경우(%d가지) %d가지, 그 반대도 %d가지 → %d가지." % (a * b, c, a * b * c, a * b * c, ans)
        # 전수 조사
        routes = [("B", i, j) for i in range(a) for j in range(b)] + [("D", k) for k in range(c)]
        assert sum(1 for g in routes for h in routes if (g[0] == "B") != (h[0] == "B")) == ans
        wrong = [a * b * c, go * go, a * b + c, ans + c, ans * 2, a * b * 2]
    else:
        ans = a * b * b * a; txt = "A 지점에서 출발하여 B 지점을 거쳐 C 지점까지 갔다가, 다시 B 지점을 거쳐 A 지점으로 돌아오는 경우의 수는?"
        why = "갈 때 %d × %d = %d가지, 올 때도 %d가지 → %d × %d = %d가지." % (a, b, a * b, a * b, a * b, a * b, ans)
        wrong = [a * b * 2, a * b, go * go, ans + a * b, a * b * (a * b - 1), ans * 2]
    ch, a_ = nmc(r, ans, wrong)
    return dict(type="mc", prompt="오른쪽 그림과 같이 세 지점 A, B, C를 잇는 길이 있다. " + txt, figure=road_svg(a, b, c), choices=ch, answer=a_, why=why, topic="길을 선택하는 경우의 수", level="중상")


LAYOUTS = {
    "row": (dict(A=(0, 0, 1, 2), B=(1, 0, 1, 2), C=(2, 0, 1, 2), D=(3, 0, 1, 2)), [("A", "B"), ("B", "C"), ("C", "D")], (4, 2)),
    "top": (dict(A=(0, 0, 3, 1), B=(0, 1, 1, 1), C=(1, 1, 1, 1), D=(2, 1, 1, 1)), [("A", "B"), ("A", "C"), ("A", "D"), ("B", "C"), ("C", "D")], (3, 2)),
    "grid": (dict(A=(0, 0, 1, 1), B=(1, 0, 1, 1), C=(0, 1, 1, 1), D=(1, 1, 1, 1)), [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")], (2, 2)),
    "left": (dict(A=(0, 0, 1, 2), B=(1, 0, 2, 1), C=(1, 1, 1, 1), D=(2, 1, 1, 1)), [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D")], (3, 2)),
}


def _adjacent(rects):
    """사각형들이 변을 맞대는 쌍(꼭짓점만 닿는 것은 제외) — 그림에서 직접 계산해 LAYOUTS 의 이웃 목록을 검산"""
    out = set()
    for (n1, (x1, y1, w1, h1)), (n2, (x2, y2, w2, h2)) in itertools.combinations(sorted(rects.items()), 2):
        horiz = (x1 + w1 == x2 or x2 + w2 == x1) and min(y1 + h1, y2 + h2) - max(y1, y2) > 0
        vert = (y1 + h1 == y2 or y2 + h2 == y1) and min(x1 + w1, x2 + w2) - max(x1, x2) > 0
        if horiz or vert:
            out.add((n1, n2))
    return out


def color_svg(name):
    rects, _, (gw, gh) = LAYOUTS[name]
    u = 120 / gw if gw >= 3 else 44
    uh = 30 if gh == 2 and gw >= 3 else 44 if gw == 2 else 30
    t = []
    for n, (x, y, w, h) in rects.items():
        t.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#000" stroke-width="1"/>' % (6 + x * u, 6 + y * uh, w * u, h * uh))
        t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % (6 + (x + w / 2) * u, 6 + (y + h / 2) * uh + 4, n))
    W, H = 12 + gw * u, 12 + gh * uh
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(t))


def q10(r):
    name = r.choice(sorted(LAYOUTS))
    rects, adj, _ = LAYOUTS[name]
    assert _adjacent(rects) == {tuple(sorted(p)) for p in adj}
    k = r.choice([3, 4, 5, 6])
    kind = r.choice(["이웃다르게", "이웃다르게", "모두다르게"]) if k >= 4 else "이웃다르게"
    names = "ABCD"
    cols = list(itertools.product(range(k), repeat=4))
    if kind == "이웃다르게":
        ans = sum(1 for c in cols if all(c[names.index(p)] != c[names.index(q)] for p, q in adj))
        txt = "같은 색을 여러 번 사용해도 되지만 이웃한 영역은 서로 다른 색으로 칠하는 경우의 수는?"
        if name == "row":
            f_ = k * (k - 1) ** 3; why = "A, B, C, D의 순서로 칠하면 %d × %d × %d × %d = %d." % (k, k - 1, k - 1, k - 1, ans)
        elif name == "top":
            f_ = k * (k - 1) * (k - 2) * (k - 2); why = "A, C, B, D의 순서로 칠하면 %d × %d × %d × %d = %d." % (k, k - 1, k - 2, k - 2, ans)
        elif name == "left":
            f_ = k * (k - 1) * (k - 2) * (k - 2); why = "A, B, C, D의 순서로 칠하면 %d × %d × %d × %d = %d." % (k, k - 1, k - 2, k - 2, ans)
        else:
            f_ = k * (k - 1) * (k - 1) + k * (k - 1) * (k - 2) * (k - 2)
            why = "B와 C가 같은 색이면 %d × %d × %d = %d, 다른 색이면 %d × %d × %d × %d = %d. 합하여 %d." % (k, k - 1, k - 1, k * (k - 1) * (k - 1), k, k - 1, k - 2, k - 2, k * (k - 1) * (k - 2) * (k - 2), ans)
        assert f_ == ans
    else:
        ans = sum(1 for c in cols if len(set(c)) == 4)
        txt = "네 영역을 모두 서로 다른 색으로 칠하는 경우의 수는?"
        why = "%s = %d." % (" × ".join(str(k - i) for i in range(4)), ans)
    assert ans > 0
    alld = sum(1 for c in cols if len(set(c)) == 4)
    ch, a_ = nmc(r, ans, [k ** 4, alld if alld not in (0, ans) else ans + k, k * (k - 1) ** 3, k * (k - 1) * (k - 2), ans + k, ans - k, ans * 2, k * (k - 1) * (k - 1) * (k - 2), ans // 2])
    return dict(type="mc", prompt="오른쪽 그림과 같은 A, B, C, D 네 영역을 서로 다른 %d가지 색 중에서 골라 칠하려고 한다. %s" % (k, txt), figure=color_svg(name), choices=ch, answer=a_, why=why,
                topic="색칠하는 경우의 수", level="상")


def q11(r):
    n = r.choice([5, 6, 7, 8])
    kind = r.choice(["선분", "삼각형", "악수", "리그"])
    c2 = len(list(itertools.combinations(range(n), 2))); c3 = len(list(itertools.combinations(range(n), 3)))
    if kind == "선분":
        ans = c2; prompt = "한 원 위에 서로 다른 %d개의 점이 있다. 이 중 두 점을 이어 만들 수 있는 선분의 개수는?" % n
        why = "점 2개를 순서 없이 고르는 것이므로 %d × %d ÷ 2 = %d." % (n, n - 1, ans); wrong = [n * (n - 1), c3, n * 2, ans + n, ans - n, n * n]
    elif kind == "삼각형":
        ans = c3; prompt = "한 원 위에 서로 다른 %d개의 점이 있다. 이 중 세 점을 꼭짓점으로 하는 삼각형의 개수는?" % n
        why = "점 3개를 순서 없이 고르는 것이므로 %d × %d × %d ÷ 6 = %d." % (n, n - 1, n - 2, ans); wrong = [n * (n - 1) * (n - 2), c2, n * (n - 1) * (n - 2) // 2, ans + n, ans - n if ans - n > 0 else ans + 2, n * 3]
    elif kind == "악수":
        ans = c2; prompt = "%d명이 한 사람도 빠짐없이 서로 한 번씩 악수를 할 때, 악수를 하는 횟수는?" % n
        why = "2명을 순서 없이 고르는 것이므로 %d × %d ÷ 2 = %d." % (n, n - 1, ans); wrong = [n * (n - 1), n * n, n * 2, ans + n, ans - n, c3]
    else:
        ans = c2 * 2; prompt = "%d개 팀이 다른 모든 팀과 홈 경기 한 번, 원정 경기 한 번씩을 치르는 대회가 있다. 이 대회에서 치러지는 경기의 수는?" % n
        why = "두 팀이 홈·원정을 바꾸어 두 번 경기하므로 %d × %d = %d." % (n, n - 1, ans); wrong = [c2, n * n, n * 2, ans + n, ans - n, c3]
    ch, a_ = nmc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="순서를 생각하는 경우의 수" if kind == "리그" else "순서를 생각하지 않는 경우의 수", level="상")


def q12(r):
    kind = r.choice(["부등식", "부등식", "직선", "직선", "해", "분수", "곱배수", "합소수"])
    if kind == "부등식":
        while True:
            p = r.randint(2, 3); k = r.randint(6, 15); fav = [(a, b) for a, b in DICE if p * a + b <= k]
            if 4 <= len(fav) <= 24:
                break
        txt = "%da + b ≤ %d%s 성립하는" % (p, k, jo(k, "이", "가")); why = "a = 1, 2, …일 때 가능한 b의 개수를 차례로 세면 %d가지." % len(fav)
    elif kind == "직선":
        while True:
            p, q = r.randint(1, 3), r.randint(1, 3); k = r.randint(6, 24); fav = [(a, b) for a, b in DICE if p * a + q * b == k]
            if 2 <= len(fav) <= 5 and (p, q) != (1, 1):
                break
        txt = "점 (a, b)가 일차방정식 %sx + %sy = %d의 그래프 위에 있는" % ("" if p == 1 else p, "" if q == 1 else q, k); why = "순서쌍 %s → %d가지." % (", ".join("(%d, %d)" % t for t in fav), len(fav))
    elif kind == "해":
        c = r.choice([1, 2]); fav = [(a, b) for a, b in DICE if (c * b) % a == 0]
        txt = "x에 대한 방정식 ax = %sb의 해가 자연수인" % ("" if c == 1 else c); why = "%sb가 a의 배수인 순서쌍을 세면 %d가지." % ("" if c == 1 else c, len(fav))
    elif kind == "곱배수":
        k = r.choice([4, 6, 9, 10]); fav = [(a, b) for a, b in DICE if (a * b) % k == 0]
        txt = "ab가 %d의 배수인" % k; why = "a의 값마다 가능한 b를 세면 %d가지." % len(fav)
    elif kind == "합소수":
        fav = [(a, b) for a, b in DICE if a + b in (2, 3, 5, 7, 11)]
        txt = "a + b가 소수인"; why = "합이 2, 3, 5, 7, 11인 경우가 각각 1, 2, 4, 6, 2가지이므로 %d가지." % len(fav)
    else:
        fav = [(a, b) for a, b in DICE if a < b and gcd(a, b) == 1]
        txt = "[[a/b]]가 1보다 작은 기약분수인"; why = "a < b이고 a, b의 공약수가 1뿐인 순서쌍을 세면 %d가지." % len(fav)
    ans = len(fav)
    ch, a_ = mc(r, ans, [w for w in (ans + 1, ans - 1, ans + 2, ans - 2, 36 - ans, ans + 3) if w > 0], lo=0, hi=36)
    return dict(type="mc", prompt="한 개의 주사위를 두 번 던져서 처음 나온 눈의 수를 a, 나중에 나온 눈의 수를 b라 할 때, %s 경우의 수는?" % txt, choices=ch, answer=a_, why=why,
                topic="조건을 만족시키는 경우의 수", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b, c = r.randint(2, 5), r.randint(2, 6), r.randint(3, 9)        # 100원, 50원, 10원짜리 개수
        T = r.choice(range(200, 100 * a + 50 * b + 1, 50)) if 100 * a + 50 * b >= 200 else 0
        ways = [(x, y, z) for x in range(a + 1) for y in range(b + 1) for z in range(c + 1) if 100 * x + 50 * y + 10 * z == T]
        if T and 3 <= len(ways) <= 9:
            break
    lst = ", ".join("(%d, %d, %d)" % w for w in ways)
    return dict(type="short", prompt="100원짜리 동전 %d개, 50원짜리 동전 %d개, 10원짜리 동전 %d개가 있다. 이 동전들을 사용하여 %d원을 지불하는 방법의 수를 구하시오. (단, 거스름돈은 없다.)" % (a, b, c, T),
                answer=str(len(ways)), accept=[str(len(ways)), "%d가지" % len(ways)], unit="가지",
                why="(100원, 50원, 10원)짜리 개수를 순서쌍으로 쓰면 %s의 %d가지." % (lst, len(ways)), topic="돈을 지불하는 방법의 수", level="중")


def s14(r):
    m, f = r.choice([(2, 3), (3, 2), (3, 3), (2, 4), (4, 2), (3, 4), (4, 3), (2, 2), (4, 4)])
    kind = r.choice(["여이웃", "남이웃", "양끝남", "양끝여"] + (["교대", "교대"] if abs(m - f) <= 1 else []))
    ppl = ["남%d" % i for i in range(m)] + ["여%d" % i for i in range(f)]
    perms = list(itertools.permutations(ppl))
    blk = lambda p, g: (lambda idx: max(idx) - min(idx) == len(idx) - 1)([i for i, x in enumerate(p) if x[0] == g])
    n = m + f
    head = "남학생 %d명과 여학생 %d명이 한 줄로 설 때, " % (m, f)
    if kind == "교대":
        ans = sum(1 for p in perms if all(p[i][0] != p[i + 1][0] for i in range(n - 1)))
        fm, ff = factorial(m), factorial(f)
        prompt = head + "남학생과 여학생이 번갈아 서는 경우의 수를 구하시오. (풀이 과정을 쓰시오.)"
        if m == f:
            assert ans == 2 * fm * ff
            model = "남학생이 맨 앞에 서는 경우(남여남여…): 남학생끼리 %d가지, 여학생끼리 %d가지이므로 %d × %d = %d가지. 여학생이 맨 앞에 서는 경우도 %d가지. 따라서 %d × 2 = %d가지." % (fm, ff, fm, ff, fm * ff, fm * ff, fm * ff, ans)
            rub = [{"text": "맨 앞이 남학생인 경우와 여학생인 경우의 두 가지로 나눔", "points": 3},
                   {"text": "한 경우마다 남학생 자리 %d가지 × 여학생 자리 %d가지 = %d가지" % (fm, ff, fm * ff), "points": 3}, {"text": "두 경우를 더하여 %d가지" % ans, "points": 2}]
        else:
            assert ans == fm * ff
            big = "남" if m > f else "여"
            model = "%s학생이 한 명 더 많으므로 %s학생이 양 끝과 그 사이에 한 자리씩 건너 서야 한다. 남학생끼리 자리를 정하는 경우 %d가지, 여학생끼리 자리를 정하는 경우 %d가지이므로 %d × %d = %d가지." % (big, big, fm, ff, fm, ff, ans)
            rub = [{"text": "%s학생이 한 명 더 많아 %s학생이 맨 앞·맨 뒤에 서는 한 가지 배치뿐임을 앎" % (big, big), "points": 3},
                   {"text": "남학생 자리 %d가지, 여학생 자리 %d가지" % (fm, ff), "points": 3}, {"text": "두 수를 곱하여 %d가지" % ans, "points": 2}]
        kp = ["남학생끼리 %d" % fm, "여학생끼리 %d" % ff, "답 %d" % ans]
    elif kind in ("여이웃", "남이웃"):
        g, gn, on = ("여", f, m) if kind == "여이웃" else ("남", m, f)
        ans = sum(1 for p in perms if blk(p, g))
        assert ans == factorial(on + 1) * factorial(gn)
        prompt = head + "%s학생끼리 모두 이웃하여 서는 경우의 수를 구하시오. (풀이 과정을 쓰시오.)" % g
        model = "%s학생 %d명을 한 묶음으로 생각하면 모두 %d명을 한 줄로 세우는 것이므로 %s = %d가지. 묶음 안에서 %s학생 %d명이 자리를 바꾸는 경우가 %s = %d가지. 따라서 %d × %d = %d가지." % (
            g, gn, on + 1, " × ".join(map(str, range(on + 1, 0, -1))), factorial(on + 1), g, gn, " × ".join(map(str, range(gn, 0, -1))), factorial(gn), factorial(on + 1), factorial(gn), ans)
        rub = [{"text": "%s학생 %d명을 한 묶음으로 보고 %d명을 한 줄로 세우는 경우의 수 %d" % (g, gn, on + 1, factorial(on + 1)), "points": 3},
               {"text": "묶음 안에서 %s학생끼리 자리를 바꾸는 경우의 수 %d" % (g, factorial(gn)), "points": 3}, {"text": "두 수를 곱하여 %d가지" % ans, "points": 2}]
        kp = ["묶음으로 세우기 %d" % factorial(on + 1), "묶음 안 %d" % factorial(gn), "답 %d" % ans]
    else:
        g, gn = ("남", m) if kind == "양끝남" else ("여", f)
        ans = sum(1 for p in perms if p[0][0] == g and p[-1][0] == g)
        assert ans == gn * (gn - 1) * factorial(n - 2)
        prompt = head + "양 끝에 %s학생이 서는 경우의 수를 구하시오. (풀이 과정을 쓰시오.)" % g
        model = "양 끝에 설 %s학생 2명을 골라 세우는 경우가 %d × %d = %d가지. 나머지 %d명을 가운데에 한 줄로 세우는 경우가 %s = %d가지. 따라서 %d × %d = %d가지." % (
            g, gn, gn - 1, gn * (gn - 1), n - 2, " × ".join(map(str, range(n - 2, 0, -1))), factorial(n - 2), gn * (gn - 1), factorial(n - 2), ans)
        rub = [{"text": "양 끝에 %s학생을 세우는 경우의 수 %d × %d = %d" % (g, gn, gn - 1, gn * (gn - 1)), "points": 3},
               {"text": "나머지 %d명을 가운데에 세우는 경우의 수 %d" % (n - 2, factorial(n - 2)), "points": 3}, {"text": "두 수를 곱하여 %d가지" % ans, "points": 2}]
        kp = ["양 끝 %d" % (gn * (gn - 1)), "가운데 %d" % factorial(n - 2), "답 %d" % ans]
    return dict(type="essay", prompt=prompt, answer="%d가지" % ans, h=44, model=model, keyPoints=kp, rubric=rub, topic="조건이 있는 한 줄 세우기", level="중상")


def s15(r):
    while True:
        k = r.choice([5, 5, 6])
        cards = list(range(k)) if r.random() < 0.4 else [0] + sorted(r.sample(range(1, 10), k - 1))
        kind = r.choice(["짝수", "5의배수", "이상", "홀수"])
        ne = [c for c in cards if c and c % 2 == 0]; no_ = [c for c in cards if c % 2 == 1]
        if (kind == "짝수" and ne and no_) or (kind == "홀수" and no_ and ne) or (kind == "5의배수" and 5 in cards) or kind == "이상":
            break
    nums = sorted(int("".join(map(str, p))) for p in itertools.permutations(cards, 3) if p[0] != 0)
    n1 = len(nums)
    assert n1 == (k - 1) * (k - 1) * (k - 2)
    if kind == "짝수":
        fav = [x for x in nums if x % 2 == 0]; ask = "짝수의 개수"
        z = [x for x in fav if x % 10 == 0]; ev = sorted({x % 10 for x in fav if x % 10})
        assert len(z) == (k - 1) * (k - 2) and len(fav) - len(z) == len(ev) * (k - 2) * (k - 2)
        m2 = "일의 자리가 0인 수는 %d × %d = %d개. 일의 자리가 %s인 수는 백의 자리에 0이 올 수 없으므로 %s%d × %d = %d개%s. 따라서 %d + %d = %d개." % (
            k - 1, k - 2, len(z), ", ".join(map(str, ev)), "각각 " if len(ev) > 1 else "", k - 2, k - 2, (k - 2) * (k - 2), ("씩, 모두 %d개" % (len(fav) - len(z))) if len(ev) > 1 else "", len(z), len(fav) - len(z), len(fav))
        r2 = [{"text": "(2) 일의 자리가 0인 경우 %d개" % len(z), "points": 2}, {"text": "(2) 일의 자리가 %s인 경우 %d개 (백의 자리에 0이 올 수 없음을 반영)" % (", ".join(map(str, ev)), len(fav) - len(z)), "points": 2},
              {"text": "(2) 답 %d개" % len(fav), "points": 2}]
    elif kind == "홀수":
        fav = [x for x in nums if x % 2 == 1]; ask = "홀수의 개수"; od = sorted({x % 10 for x in fav})
        assert len(fav) == len(od) * (k - 2) * (k - 2)
        m2 = "일의 자리에 올 수 있는 숫자는 %s의 %d가지. 백의 자리에는 0과 일의 자리 숫자를 뺀 %d가지, 십의 자리에는 남은 %d가지가 올 수 있으므로 %d × %d × %d = %d개." % (
            ", ".join(map(str, od)), len(od), k - 2, k - 2, len(od), k - 2, k - 2, len(fav))
        r2 = [{"text": "(2) 일의 자리에 올 수 있는 숫자 %s (%d가지)" % (", ".join(map(str, od)), len(od)), "points": 2}, {"text": "(2) 백의 자리 %d가지, 십의 자리 %d가지 (0이 맨 앞에 올 수 없음을 반영)" % (k - 2, k - 2), "points": 2},
              {"text": "(2) 답 %d개" % len(fav), "points": 2}]
    elif kind == "5의배수":
        fav = [x for x in nums if x % 5 == 0]; ask = "5의 배수의 개수"
        z = [x for x in fav if x % 10 == 0]; f5 = [x for x in fav if x % 10 == 5]
        m2 = "일의 자리가 0인 수는 %d × %d = %d개." % (k - 1, k - 2, len(z)) + (" 일의 자리가 5인 수는 백의 자리에 0이 올 수 없으므로 %d × %d = %d개. 따라서 %d + %d = %d개." % (k - 2, k - 2, len(f5), len(z), len(f5), len(fav)) if f5 else " 5가 적힌 카드는 없으므로 %d개." % len(fav))
        r2 = [{"text": "(2) 5의 배수는 일의 자리가 0%s임을 앎" % (" 또는 5" if f5 else "(5가 적힌 카드는 없음)"), "points": 2}, {"text": "(2) 경우를 나누어 %s" % ("%d개, %d개" % (len(z), len(f5)) if f5 else "%d × %d" % (k - 1, k - 2)), "points": 2},
              {"text": "(2) 답 %d개" % len(fav), "points": 2}]
    else:
        h = r.choice(cards[1:-1]); t = r.choice([c for c in cards[2:] if c != h]); thr = 100 * h + 10 * t
        g_ = len([c for c in cards if c > h])
        fav = [x for x in nums if x >= thr]; ask = "%d 이상인 수의 개수" % thr
        hi = [x for x in fav if x // 100 > h]; same = [x for x in fav if x // 100 == h]
        assert len(hi) == g_ * (k - 1) * (k - 2)
        m2 = "백의 자리가 %d보다 큰 수는 %d × %d × %d = %d개. 백의 자리가 %d인 수 중 %d 이상인 수는 %d개. 따라서 %d + %d = %d개." % (h, g_, k - 1, k - 2, len(hi), h, thr, len(same), len(hi), len(same), len(fav))
        r2 = [{"text": "(2) 백의 자리가 %d보다 큰 수 %d개" % (h, len(hi)), "points": 2}, {"text": "(2) 백의 자리가 %d인 수 중 %d 이상인 수 %d개" % (h, thr, len(same)), "points": 2}, {"text": "(2) 답 %d개" % len(fav), "points": 2}]
    n2 = len(fav)
    prompt = ("%s의 숫자가 하나씩 적힌 %d장의 카드 중에서 서로 다른 3장을 뽑아 세 자리의 자연수를 만들려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만들 수 있는 세 자리의 자연수의 개수를 구하시오.\n(2) (1)의 수 중에서 %s를 구하시오.") % (", ".join(map(str, cards)), k, ask)
    m1 = "(1) 백의 자리에는 0을 뺀 %d가지, 십의 자리에는 백의 자리 숫자를 뺀 %d가지, 일의 자리에는 남은 %d가지가 올 수 있으므로 %d × %d × %d = %d개. " % (k - 1, k - 1, k - 2, k - 1, k - 1, k - 2, n1)
    return dict(type="essay", prompt=prompt, answer="(1) %d개 (2) %d개" % (n1, n2), h=56, model=m1 + "(2) " + m2,
                keyPoints=["백의 자리에 0이 올 수 없음", "(1) %d" % n1, "(2) %d" % n2],
                rubric=[{"text": "(1) 백의 자리에 0이 올 수 없음을 알고 %d × %d × %d 식을 세움 (수형도로 세어도 인정)" % (k - 1, k - 1, k - 2), "points": 2}, {"text": "(1) 답 %d개" % n1, "points": 2}] + r2,
                topic="자연수 만들기", level="상")


def s16(r):
    n = r.choice([4, 5, 5])
    digs = sorted(r.sample(range(1, 10), n)) if r.random() < 0.5 else list(range(1, n + 1))
    perms = sorted(itertools.permutations(digs))
    val = lambda p: int("".join(map(str, p)))
    lead = r.choice(digs[1:-1] if n == 5 else digs[1:])
    cnt_lead = sum(1 for p in perms if p[0] == lead)
    assert cnt_lead == factorial(n - 1)
    name = "네 자리" if n == 4 else "다섯 자리"
    head = ("%s의 숫자가 하나씩 적힌 %d장의 카드를 모두 한 번씩 사용하여 %s의 자연수를 만들어 작은 수부터 차례로 나열하려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
            "(1) 만의 자리의 숫자가 %d인 수의 개수를 구하시오.\n") % (", ".join(map(str, digs)), n, name, lead)
    if n == 4:
        head = head.replace("만의 자리", "천의 자리")
    top = "천의 자리" if n == 4 else "만의 자리"
    fact = lambda k: " × ".join(map(str, range(k, 0, -1)))
    m1 = "(1) %s가 %d이면 나머지 %d개의 숫자를 한 줄로 나열하면 되므로 %s = %d개. " % (top, lead, n - 1, fact(n - 1), cnt_lead)
    rub = [{"text": "(1) 나머지 %d개의 숫자를 나열하는 경우의 수 %s 식을 세움" % (n - 1, fact(n - 1)), "points": 2}, {"text": "(1) 답 %d개" % cnt_lead, "points": 2}]
    kind = r.choice(["몇번째", "k번째수"])
    # 목표 수: 앞 두 자리가 정해진 뒤에도 뒤쪽이 섞이도록 무작위로 고른다(맨 처음·맨 끝 수는 피한다)
    while True:
        idx = r.randrange(factorial(n - 1) + 2, len(perms) - 2)
        target = perms[idx]
        if target[0] != digs[0] and list(target[1:]) != sorted(target[1:]):
            break
    rank = idx + 1
    assert [val(p) for p in perms].index(val(target)) + 1 == rank
    # 단계별 세기(모범답안): 앞자리부터 더 작은 숫자가 오는 경우의 수를 더한다
    steps, used, tot = [], [], 0
    for i, d in enumerate(target[:-1]):
        smaller = [x for x in digs if x < d and x not in used]
        if smaller:
            c = len(smaller) * factorial(n - 1 - i)
            pre = "".join(map(str, used))
            steps.append(("%s 꼴" % ", ".join(pre + str(x) + "□" * (n - 1 - i) for x in smaller), c))
            tot += c
        used.append(d)
    assert tot + 1 == rank
    stxt = ", ".join("%s: %d개" % s for s in steps)
    if kind == "몇번째":
        prompt = head + "(2) %d%s 작은 수부터 몇 번째 수인지 구하시오." % (val(target), jo(val(target), "은", "는"))
        model = m1 + "(2) %d보다 작은 수를 앞자리부터 차례로 센다. %s. 모두 %s = %d개이므로 %d%s %d번째 수이다." % (
            val(target), stxt, " + ".join(str(c) for _, c in steps), tot, val(target), jo(val(target), "은", "는"), rank)
        ans2 = "%d번째" % rank
        rub += [{"text": "(2) 앞자리 숫자가 더 작은 경우부터 차례로 나누어 셈 (%s)" % stxt, "points": 5}, {"text": "(2) %d보다 작은 수가 %d개임을 구함" % (val(target), tot), "points": 3},
                {"text": "(2) 답 %d번째" % rank, "points": 2}]
        kp = ["(1) %d개" % cnt_lead, "앞자리부터 경우 나누기", "작은 수 %d개" % tot, "(2) %d번째" % rank]
    else:
        prompt = head + "(2) 작은 수부터 %d번째에 오는 수를 구하시오." % rank
        model = m1 + "(2) 앞자리부터 개수를 차례로 센다. %s. 여기까지 모두 %s = %d개이므로 %d번째 수는 그 다음 수인 %d이다." % (stxt, " + ".join(str(c) for _, c in steps), tot, rank, val(target))
        ans2 = str(val(target))
        rub += [{"text": "(2) 앞자리 숫자별로 개수를 차례로 세어 감 (%s)" % stxt, "points": 5}, {"text": "(2) %d번째까지 세고 그 다음 수임을 앎" % tot, "points": 3},
                {"text": "(2) 답 %d" % val(target), "points": 2}]
        kp = ["(1) %d개" % cnt_lead, "앞자리부터 개수 세기", "%d번째까지" % tot, "(2) %d" % val(target)]
    return dict(type="essay", prompt=prompt, answer="(1) %d개 (2) %s" % (cnt_lead, ans2), h=66, model=model, keyPoints=kp, rubric=rub, topic="사전식으로 나열하기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
