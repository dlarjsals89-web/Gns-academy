#!/usr/bin/env python3
"""중2-08 확률 ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 9).
모든 정답은 경우를 하나하나 세어(전수 조사) 계산한다. 중학교 범위: 확률의 뜻·성질, 일어나지 않을 확률,
동시에 일어나지 않는 두 사건(덧셈), 서로 영향을 끼치지 않는 두 사건(곱셈), 연속하여 꺼내기."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

# ---------- 정답 번호 고르게: 보기를 작은 값부터 늘어놓으면 정답이 늘 같은 번호에 올 수 있어서,
#            정답보다 작은 오답 개수(t)를 회차마다 무작위로 정해 오답을 고른 뒤 common.mc 에 넘긴다.
_mc0 = mc


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    if keep_order or not isinstance(ans, (int, F)):
        return _mc0(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    norm = lambda v: int(v) if isinstance(ans, int) and F(v).denominator == 1 else F(v)
    seen, mean_ = {A}, []
    for w in wrong:
        if isinstance(w, (int, F)) and F(w) not in seen and ok(F(w)):
            seen.add(F(w)); mean_.append(F(w))
    fill = []
    if A.denominator > 1:
        steps = [F(1, A.denominator)]
    else:
        a = abs(A)
        steps = [F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10)]
    for k in range(1, 60):
        for c in (A - k * steps[0], A + k * steps[0]):
            if c not in seen and ok(c) and (lo is not None or c > 0 or A <= 0):
                seen.add(c); fill.append(c)
    small = [w for w in mean_ if w < A] + sorted([w for w in fill if w < A], key=lambda v: A - v)
    large = [w for w in mean_ if w > A] + sorted([w for w in fill if w > A], key=lambda v: v - A)
    ts = [t for t in range(5) if t <= len(small) and 4 - t <= len(large)]
    t = r.choice(ts)
    chosen = [norm(v) for v in small[:t] + large[:4 - t]]
    return _mc0(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)


META = dict(unit="m2-prob", tag="중2-08", title="확률", grade="중2")

DICE = list(itertools.product(range(1, 7), repeat=2))


def jo(n, a, b):
    """숫자 n 뒤 조사: 받침 있으면 a(이/을/은/과), 없으면 b(가/를/는/와)"""
    return a if str(n)[-1] in "013678" else b


def red(n, d):
    """7/36 → '7/36', 10/36 → '10/36 = 5/18'"""
    raw = "%d/%d" % (n, d)
    return raw if raw == plain(F(n, d)) else raw + " = " + plain(F(n, d))


def dec_accept(x):
    """허용 답: 3/8, 유한소수면 0.375 도"""
    x = F(x); out = [plain(x)]
    d = x.denominator
    while d % 2 == 0: d //= 2
    while d % 5 == 0: d //= 5
    if d == 1 and x.denominator != 1:
        out.append(("%.6f" % float(x)).rstrip("0"))
    return out
CIRC = "①②③④⑤"


def pm(r, ans, wrong):
    return mc(r, F(ans), [F(w) for w in wrong], lo=0, hi=1)


# ------------------------------------------------------------------ 선택형 1~4 (하)
def q1(r):
    while True:
        R, B, Y = r.randint(2, 7), r.randint(2, 7), r.randint(2, 7)
        if len({R, B, Y}) == 3:
            break
    T = R + B + Y
    kind = r.choice(["빨간 공이 나오지 않을", "노란 공이 나오지 않을", "파란 공 또는 노란 공이 나올"])
    bag = ["빨"] * R + ["파"] * B + ["노"] * Y
    test = {"빨간 공이 나오지 않을": lambda c: c != "빨", "노란 공이 나오지 않을": lambda c: c != "노", "파란 공 또는 노란 공이 나올": lambda c: c in ("파", "노")}[kind]
    fav = sum(1 for c in bag if test(c))
    ans = F(fav, T)
    ch, a = pm(r, ans, [1 - ans, F(fav, T + 1), F(fav - 1, T), F(fav + 1, T), F(R, T), F(Y, T)])
    return dict(type="mc", prompt="빨간 공 %d개, 파란 공 %d개, 노란 공 %d개가 들어 있는 주머니에서 공 한 개를 꺼낼 때, %s 확률은?" % (R, B, Y, kind),
                choices=ch, answer=a, why="전체 %d개 중 조건에 맞는 공 %d개 → %s." % (T, fav, plain(ans)), topic="확률의 뜻", level="하")


def q2(r):
    kind = r.choice(["합", "합", "차", "합이하", "합이상", "곱", "곱"])
    if kind == "합":
        s = r.choice([3, 4, 5, 6, 7, 8, 9, 10, 11])
        fav = sum(1 for a, b in DICE if a + b == s); txt = "두 눈의 수의 합이 %d일" % s
    elif kind == "차":
        s = r.choice([1, 2, 3, 4, 5])
        fav = sum(1 for a, b in DICE if abs(a - b) == s); txt = "두 눈의 수의 차가 %d일" % s
    elif kind == "합이상":
        s = r.choice([9, 10, 11])
        fav = sum(1 for a, b in DICE if a + b >= s); txt = "두 눈의 수의 합이 %d 이상일" % s
    elif kind == "합이하":
        s = r.choice([4, 5, 6])
        fav = sum(1 for a, b in DICE if a + b <= s); txt = "두 눈의 수의 합이 %d 이하일" % s
    else:
        s = r.choice([4, 6, 8, 12, 18, 20, 24])
        fav = sum(1 for a, b in DICE if a * b == s); txt = "두 눈의 수의 곱이 %d일" % s
    ans = F(fav, 36)
    ch, a = pm(r, ans, [F(fav + 1, 36), F(fav - 1, 36), F(fav, 21), F(fav + 2, 36), F(1, 6)])
    return dict(type="mc", prompt="서로 다른 두 개의 주사위를 동시에 던질 때, %s 확률은?" % txt, choices=ch, answer=a,
                why="모든 경우 36가지 중 조건에 맞는 경우 %d가지 → %s." % (fav, plain(ans)), topic="두 주사위의 확률", level="하")


def q3(r):
    N = r.choice([10, 12, 15, 20])
    M = r.choice([3, 4, 5])
    cM = N // M
    k = r.choice([7, 8, 9])
    primes6 = 3
    T = [
        "어떤 사건이 일어날 확률을 p라 하면 0 ≤ p ≤ 1이다.",
        "반드시 일어나는 사건의 확률은 1이다.",
        "절대로 일어나지 않는 사건의 확률은 0이다.",
        "사건 A가 일어날 확률이 p이면 사건 A가 일어나지 않을 확률은 1 − p이다.",
        "1부터 %d까지의 자연수가 하나씩 적힌 카드 중에서 한 장을 뽑을 때, %d 이하의 수가 나올 확률은 1이다." % (N, N),
        "한 개의 주사위를 던질 때, %d의 눈이 나올 확률은 0이다." % k,
        "1부터 %d까지의 자연수가 하나씩 적힌 카드 중에서 한 장을 뽑을 때, %d의 배수가 나올 확률은 %s이다." % (N, M, fs(F(cM, N))),
        "한 개의 주사위를 던질 때, 소수의 눈이 나올 확률은 %s이다." % fs(F(primes6, 6)),
    ]
    Fl = [
        "사건 A가 일어날 확률이 p이면 사건 A가 일어나지 않을 확률은 p − 1이다.",
        "어떤 사건이 일어날 확률은 1보다 클 수도 있다.",
        "한 개의 동전을 던질 때, 앞면과 뒷면이 동시에 나올 확률은 %s이다." % fs(F(1, 2)),
        "1부터 %d까지의 자연수가 하나씩 적힌 카드 중에서 한 장을 뽑을 때, %d의 배수가 나올 확률은 %s이다." % (N, M, fs(F(cM + 1, N))),
        "한 개의 주사위를 던질 때, 소수의 눈이 나올 확률은 %s이다." % fs(F(primes6 - 1, 6)),
        "한 개의 주사위를 던질 때, %d 이하의 눈이 나올 확률은 0이다." % k,
    ]
    # 거짓 문장은 정말 거짓인지 계산으로 확인
    assert F(sum(1 for x in range(1, N + 1) if x % M == 0), N) == F(cM, N) != F(cM + 1, N)
    assert F(sum(1 for x in range(1, 7) if x in (2, 3, 5)), 6) == F(primes6, 6)
    SETS4 = ["ㄱ, ㄴ", "ㄱ, ㄷ", "ㄱ, ㄹ", "ㄴ, ㄷ", "ㄴ, ㄹ", "ㄷ, ㄹ", "ㄱ, ㄴ, ㄷ", "ㄱ, ㄴ, ㄹ", "ㄱ, ㄷ, ㄹ", "ㄴ, ㄷ, ㄹ"]
    clash = lambda x, y: any(w in x and w in y for w in ("배수가 나올", "소수의 눈", "의 눈이 나올", "이하의 눈")) or ("p − 1" in x and "1 − p" in y) or ("1 − p" in x and "p − 1" in y)
    while True:
        nt = r.choice([2, 3])
        pick = [(t, 1) for t in r.sample(T, nt)] + [(f, 0) for f in r.sample(Fl, 4 - nt)]
        if any(clash(x[0], y[0]) for x, y in itertools.combinations(pick, 2)):
            continue
        break
    r.shuffle(pick)
    key = ", ".join("ㄱㄴㄷㄹ"[i] for i, (_, t) in enumerate(pick) if t)
    others = [x for x in SETS4 if x != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS4.index)
    return dict(type="mc", prompt="확률에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷㄹ"[i], t) for i, (t, _) in enumerate(pick)]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="거짓: " + " / ".join(t.replace("[[", "").replace("]]", "") for t, v in pick if not v), topic="확률의 성질", level="하")


def q4(r):
    if r.random() < 0.5:
        n = r.choice([3, 4, 5])
        kind = r.choice(["정확히", "이상", "이하"])
        k = r.randint(1, n - 1)
        outs = list(itertools.product("HT", repeat=n))
        cond = {"정확히": lambda h: h == k, "이상": lambda h: h >= k, "이하": lambda h: h <= k}[kind]
        fav = sum(1 for o in outs if cond(o.count("H")))
        txt = "앞면이 %d개%s 나올" % (k, {"정확히": "", "이상": " 이상", "이하": " 이하"}[kind])
        prompt = "서로 다른 %d개의 동전을 동시에 던질 때, %s 확률은?" % (n, txt)
        tot = 2 ** n
        why = "모든 경우 2^(%d) = %d가지 중 %d가지 → %s." % (n, tot, fav, "%s")
    else:
        n = r.choice([1, 2, 3])
        k = r.randint(0, n) if n > 1 else 1
        dk, dtest = r.choice([("짝수", lambda d: d % 2 == 0), ("소수", lambda d: d in (2, 3, 5)), ("3의 배수", lambda d: d % 3 == 0),
                              ("4 이상", lambda d: d >= 4), ("6의 약수", lambda d: 6 % d == 0)])
        outs = list(itertools.product(itertools.product("HT", repeat=n), range(1, 7)))
        fav = sum(1 for c, d in outs if c.count("H") == k and dtest(d))
        tot = len(outs)
        coin = "동전 한 개" if n == 1 else "서로 다른 동전 %d개" % n
        ctxt = "앞면" if n == 1 else ("모두 뒷면" if k == 0 else "모두 앞면" if k == n else "앞면이 %d개" % k)
        prompt = "%s와 주사위 한 개를 동시에 던질 때, 동전은 %s이 나오고 주사위는 %s의 눈이 나올 확률은?" % (coin, ctxt, dk)
        prompt = prompt.replace("모두 뒷면이 나오고", "모두 뒷면이 나오고").replace("앞면이 %d개이 나오고" % k, "앞면이 %d개 나오고" % k)
        why = "모든 경우 %d × 6 = %d가지 중 %d가지 → %s." % (2 ** n, tot, fav, "%s")
    ans = F(fav, tot)
    ch, a = pm(r, ans, [F(1, n + 1), F(fav, 2 * n + 6), F(fav + 1, tot), F(fav - 1, tot), 1 - ans, F(1, tot), ans * 2])
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why % plain(ans), topic="동전·주사위의 확률", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    m, f = r.choice([(m, f) for m in range(3, 9) for f in range(3, 8) if m != f])
    who, oth = r.choice([("여", "남"), ("남", "여")])
    people = ["남"] * m + ["여"] * f
    pairs = list(itertools.combinations(range(m + f), 2))
    fav = sum(1 for p in pairs if any(people[i] == who for i in p))
    nn = sum(1 for p in pairs if all(people[i] == oth for i in p))
    ans = F(fav, len(pairs))
    assert ans == 1 - F(nn, len(pairs))
    no = m if oth == "남" else f
    ch, a = pm(r, ans, [F(nn, len(pairs)), F(m + f - no, m + f), F(f * m, len(pairs)), 1 - F(no * no, (m + f) ** 2), F(fav - 1, len(pairs))])
    return dict(type="mc", prompt="남학생 %d명과 여학생 %d명 중에서 대표 2명을 뽑을 때, 적어도 한 명은 %s학생이 뽑힐 확률은?" % (m, f, who),
                choices=ch, answer=a, why="1 − (2명 모두 %s학생일 확률) = 1 − %d/%d = %s." % (oth, nn, len(pairs), plain(ans)),
                topic="일어나지 않을 확률", level="중")


def q6(r):
    n = r.choice([4, 5, 6])
    names = "ABCDEF"[:n]
    kind = r.choice(["이웃", "이웃안함", "양끝", "앞", "사이1", "A맨앞B맨뒤아님", "AB양끝", "ABC이웃"])
    perms = list(itertools.permutations(range(n)))
    tests = {"이웃": (lambda p: abs(p.index(0) - p.index(1)) == 1, "A와 B가 이웃하여 설"),
             "이웃안함": (lambda p: abs(p.index(0) - p.index(1)) != 1, "A와 B가 이웃하지 않게 설"),
             "양끝": (lambda p: p.index(0) in (0, n - 1), "A가 맨 앞 또는 맨 뒤에 설"),
             "앞": (lambda p: p.index(0) == 0 and p.index(1) == n - 1, "A가 맨 앞에, B가 맨 뒤에 설"),
             "AB양끝": (lambda p: {p.index(0), p.index(1)} == {0, n - 1}, "A와 B가 양 끝에 설"),
             "ABC이웃": (lambda p: max(p.index(0), p.index(1), p.index(2)) - min(p.index(0), p.index(1), p.index(2)) == 2, "A, B, C 세 명이 모두 이웃하여 설"),
             "사이1": (lambda p: abs(p.index(0) - p.index(1)) == 2, "A와 B 사이에 한 명이 서게 될"),
             "A맨앞B맨뒤아님": (lambda p: p.index(0) == 0 and p.index(1) != n - 1, "A는 맨 앞에 서고 B는 맨 뒤에 서지 않을")}
    t, txt = tests[kind]
    fav = sum(1 for p in perms if t(p))
    ans = F(fav, len(perms))
    ch, a = pm(r, ans, [1 - ans, F(1, n), F(fav // 2, len(perms)), F(2, n - 1), F(1, n - 1), F(fav, len(perms) * 2), F(fav + factorial(n - 2), len(perms))])
    return dict(type="mc", prompt="%s %d명이 한 줄로 설 때, %s 확률은?" % (", ".join(names), n, txt), choices=ch, answer=a,
                why="모든 경우 %d가지 중 %d가지 → %s." % (len(perms), fav, plain(ans)), topic="한 줄로 세우는 확률", level="중")


def q7(r):
    zero = r.random() < 0.5
    cards = list(range(0, 5)) if zero else list(range(1, 6))
    if r.random() < 0.4:
        cards = cards + [cards[-1] + 1]
    nums = [10 * a + b for a, b in itertools.permutations(cards, 2) if a != 0]
    kind = r.choice(["3의 배수", "짝수", "이상", "홀수"])
    if kind == "3의 배수":
        fav = sum(1 for x in nums if x % 3 == 0); txt = "3의 배수일"
    elif kind == "짝수":
        fav = sum(1 for x in nums if x % 2 == 0); txt = "짝수일"
    elif kind == "홀수":
        fav = sum(1 for x in nums if x % 2 == 1); txt = "홀수일"
    else:
        t = r.choice(sorted(set(nums))[len(nums) // 3: 2 * len(nums) // 3])
        fav = sum(1 for x in nums if x >= t); txt = "%d 이상일" % t
    ans = F(fav, len(nums))
    k = len(cards)
    ch, a = pm(r, ans, [F(fav, k * (k - 1)) if zero else F(fav, k * k), F(fav + 1, len(nums)), F(fav - 1, len(nums)), 1 - ans, F(fav, len(nums) + k)])
    return dict(type="mc", prompt="%s의 숫자가 하나씩 적힌 %d장의 카드 중에서 2장을 뽑아 두 자리의 자연수를 만들 때, 그 수가 %s 확률은?" % (", ".join(map(str, cards)), k, txt),
                choices=ch, answer=a, why="만들 수 있는 두 자리 자연수 %d개%s 중 %d개 → %s." % (len(nums), "(십의 자리에 0은 올 수 없음)" if zero else "", fav, plain(ans)),
                topic="카드로 수 만들기", level="중")


def q8(r):
    while True:
        a1, b1, a2, b2 = [r.randint(1, 5) for _ in range(4)]
        if a1 != b1 and a2 != b2 and (a1, b1) != (a2, b2):
            break
    kind = r.choice(["같은", "다른"])
    bagA = ["흰"] * a1 + ["검"] * b1
    bagB = ["흰"] * a2 + ["검"] * b2
    tot = len(bagA) * len(bagB)
    fav = sum(1 for x in bagA for y in bagB if (x == y) == (kind == "같은"))
    ans = F(fav, tot)
    pw = F(a1, a1 + b1) * F(a2, a2 + b2); pk = F(b1, a1 + b1) * F(b2, a2 + b2)
    assert ans == (pw + pk if kind == "같은" else 1 - pw - pk)
    ch, a = pm(r, ans, [1 - ans, pw, pk, F(a1 + a2, a1 + b1 + a2 + b2), F(a1 * a2 + b1 * b2 + 1, tot) if kind == "같은" else F(a1 * b2, tot)])
    return dict(type="mc", prompt="주머니 A에는 흰 공 %d개, 검은 공 %d개가, 주머니 B에는 흰 공 %d개, 검은 공 %d개가 들어 있다. 두 주머니에서 각각 공을 한 개씩 꺼낼 때, 두 공의 색이 %s 확률은?" % (a1, b1, a2, b2, "같을" if kind == "같은" else "다를"),
                choices=ch, answer=a, why="(흰, 흰) %s, (검, 검) %s. %s → %s." % (plain(pw), plain(pk), "두 확률을 더한다" if kind == "같은" else "두 확률의 합을 1에서 뺀다", plain(ans)),
                topic="확률의 덧셈과 곱셈", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    P = [F(1, 2), F(2, 3), F(3, 4), F(3, 5), F(4, 5), F(2, 5), F(5, 6)]
    p, q = r.sample(P, 2)
    kind = r.choice(["적어도", "한 명만", "둘다아님"])
    # 10×10 등 가능한 경우를 표로 세어 확인 (분모의 최소공배수 크기 격자)
    D = p.denominator * q.denominator
    grid = [(i < p * p.denominator, j < q * q.denominator) for i in range(p.denominator) for j in range(q.denominator)]
    if kind == "적어도":
        fav = sum(1 for x, y in grid if x or y); txt = "적어도 한 명은 명중시킬"
    elif kind == "한 명만":
        fav = sum(1 for x, y in grid if x != y); txt = "한 명만 명중시킬"
    else:
        fav = sum(1 for x, y in grid if not x and not y); txt = "두 사람 모두 명중시키지 못할"
    ans = F(fav, D)
    ch, a = pm(r, ans, [p * q, 1 - p * q, (1 - p) * (1 - q), p * (1 - q) + q * (1 - p), p + q - p * q + F(1, D), 1 - ans])
    return dict(type="mc", prompt="A, B 두 사람이 어떤 목표물을 맞힐 확률이 각각 %s, %s이다. 두 사람이 이 목표물을 향해 각각 한 발씩 쏠 때, %s 확률은?" % (fs(p), fs(q), txt),
                choices=ch, answer=a, why="명중하지 못할 확률은 각각 %s, %s이다. 곱셈과 덧셈으로 계산하면 %s." % (plain(1 - p), plain(1 - q), plain(ans)),
                topic="서로 영향을 끼치지 않는 사건", level="중상")


def q10(r):
    kind = r.choice(["해", "직선", "부등식"])
    if kind == "해":
        fav = sum(1 for a, b in DICE if b % a == 0)
        txt = "x에 대한 방정식 ax = b의 해가 자연수일"
        why = "b가 a의 배수인 (a, b)를 센다: %d가지" % fav
    elif kind == "직선":
        while True:
            p, q = r.randint(1, 3), r.randint(1, 3)
            k = r.randint(p + q + 2, 6 * (p + q) - 3)
            fav = sum(1 for a, b in DICE if p * a + q * b == k)
            if 2 <= fav <= 6:
                break
        txt = "일차방정식 %sx + %sy = %d의 그래프가 점 (a, b)를 지날" % (("" if p == 1 else str(p)), ("" if q == 1 else str(q)), k)
        why = "%sa + %sb = %d인 (a, b)를 센다: %d가지" % (("" if p == 1 else str(p)), ("" if q == 1 else str(q)), k, fav)
    else:
        while True:
            p = r.randint(2, 3)
            k = r.randint(5, 14)
            fav = sum(1 for a, b in DICE if p * a + b <= k)
            if 4 <= fav <= 24:
                break
        txt = "부등식 %da + b ≤ %d%s 성립할" % (p, k, jo(k, "이", "가"))
        why = "a의 값마다 b를 센다: %d가지" % fav
    ans = F(fav, 36)
    ch, a = pm(r, ans, [F(fav + 1, 36), F(fav - 1, 36), F(fav + 2, 36), F(fav, 30), 1 - ans])
    return dict(type="mc", prompt="한 개의 주사위를 두 번 던져서 첫 번째에 나오는 눈의 수를 a, 두 번째에 나오는 눈의 수를 b라 할 때, %s 확률은?" % txt,
                choices=ch, answer=a, why=why + " → %s." % plain(ans), topic="방정식·부등식과 확률", level="상", src="모의 변형")


def q11(r):
    while True:
        n = r.choice([3, 4, 5])
        a, b = r.sample([1, 2, 3], 2)
        outs = list(itertools.product((a, -b), repeat=n))
        pos = sorted({sum(o) for o in outs})
        p = r.choice(pos)
        fav = sum(1 for o in outs if sum(o) == p)
        if 1 < fav < 2 ** n - 1 and p != 0:
            break
    ans = F(fav, 2 ** n)
    h = [o.count(a) for o in outs if sum(o) == p][0]
    ch, a2 = pm(r, ans, [F(1, 2 ** n), F(fav, 2 * n), F(fav + 1, 2 ** n), F(h, n), F(fav - 1, 2 ** n), F(1, n + 1)])
    return dict(type="mc", prompt="수직선 위의 원점에 점 P가 있다. 동전 한 개를 던져 앞면이 나오면 점 P를 양의 방향으로 %d만큼, 뒷면이 나오면 음의 방향으로 %d만큼 옮긴다. 동전을 %d번 던진 후 점 P의 좌표가 %d일 확률은?" % (a, b, n, p),
                choices=ch, answer=a2, why="앞면이 h번이면 %sh − %s(%d − h) = %d → h = %d. 앞면이 %d번인 경우 %d가지 → %s." % ("" if a == 1 else a, "" if b == 1 else b, n, p, h, h, fav, plain(ans)),
                topic="점의 이동과 확률", level="상", src="모의 변형")


def q12(r):
    n = r.choice([3, 3, 4])
    names = "ABCDE"[:n]
    kind = r.choice(["비길", "승부", "A만", "한명만", "A이김", "두명만", "A안짐"])
    outs = list(itertools.product(range(3), repeat=n))   # 0 가위 1 바위 2 보 (i가 i+1에게 진다)

    def winners(o):
        s = set(o)
        if len(s) != 2:
            return None
        x, y = s
        w = x if (x - y) % 3 == 1 else y          # (x - y) % 3 == 1 이면 x가 이긴다
        return [i for i in range(n) if o[i] == w]
    if kind == "비길":
        fav = sum(1 for o in outs if winners(o) is None); txt = "비길"
    elif kind == "승부":
        fav = sum(1 for o in outs if winners(o) is not None); txt = "승부가 결정될"
    elif kind == "A만":
        fav = sum(1 for o in outs if winners(o) == [0]); txt = "A만 이길"
    elif kind == "한명만":
        fav = sum(1 for o in outs if winners(o) is not None and len(winners(o)) == 1); txt = "한 사람만 이길"
    elif kind == "두명만":
        fav = sum(1 for o in outs if winners(o) is not None and len(winners(o)) == 2); txt = "두 사람만 이길"
    elif kind == "A안짐":
        fav = sum(1 for o in outs if winners(o) is None or 0 in winners(o)); txt = "A가 지지 않을"
    else:
        fav = sum(1 for o in outs if winners(o) is not None and 0 in winners(o)); txt = "A가 이길(다른 사람과 함께 이기는 경우도 포함)"
    assert winners((1,) + (0,) * (n - 1)) == [0]       # 바위가 가위를 이긴다
    ans = F(fav, 3 ** n)
    ch, a = pm(r, ans, [1 - ans, F(1, 3), F(fav, 3 ** n) * 3 if ans * 3 <= 1 else F(1, 9), F(fav + 3, 3 ** n), F(n, 3 ** n), F(fav - 3, 3 ** n)])
    return dict(type="mc", prompt="%s %d명이 가위바위보를 한 번 할 때, %s 확률은?" % (", ".join(names), n, txt), choices=ch, answer=a,
                why="모든 경우 3^(%d) = %d가지 중 %d가지 → %s." % (n, 3 ** n, fav, plain(ans)), topic="가위바위보의 확률", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    N = r.randint(6, 12)
    k = r.randint(2, min(4, N - 2))
    kind = r.choice(["B만", "적어도", "둘다"])
    tick = [1] * k + [0] * (N - k)
    seq = list(itertools.permutations(range(N), 2))
    if kind == "B만":
        fav = sum(1 for x, y in seq if not tick[x] and tick[y]); txt = "B만 당첨될"
    elif kind == "적어도":
        fav = sum(1 for x, y in seq if tick[x] or tick[y]); txt = "적어도 한 사람은 당첨될"
    else:
        fav = sum(1 for x, y in seq if tick[x] and tick[y]); txt = "두 사람 모두 당첨될"
    ans = F(fav, len(seq))
    return dict(type="short", prompt="%d개의 제비 중 당첨 제비가 %d개 들어 있다. A가 먼저 한 개를 뽑고 B가 나중에 한 개를 뽑을 때, %s 확률을 구하시오. (단, 뽑은 제비는 다시 넣지 않는다.)" % (N, k, txt),
                answer=plain(ans), accept=dec_accept(ans), why="A, B가 뽑는 순서쌍 %d × %d = %d가지 중 %d가지 → %s." % (N, N - 1, len(seq), fav, plain(ans)),
                topic="연속하여 꺼내는 확률", level="중")


def s14(r):
    w, b = r.sample(range(2, 9), 2)
    kind = r.choice(["다를", "다를", "같을", "적어도"])
    T = w + b
    seq = list(itertools.permutations(["흰"] * w + ["검"] * b, 2))
    cnt = lambda f: F(sum(1 for x, y in seq if f(x, y)), len(seq))
    head = "흰 공 %d개와 검은 공 %d개가 들어 있는 주머니에서 공을 한 개씩 두 번 꺼낼 때, " % (w, b)
    tail = " (단, 꺼낸 공은 다시 넣지 않는다.) (풀이 과정을 쓰시오.)"
    pwb = F(w, T) * F(b, T - 1); pbw = F(b, T) * F(w, T - 1); pww = F(w, T) * F(w - 1, T - 1); pbb = F(b, T) * F(b - 1, T - 1)
    assert pwb == cnt(lambda x, y: (x, y) == ("흰", "검")) and pww == cnt(lambda x, y: x == y == "흰") and pbb == cnt(lambda x, y: x == y == "검")
    if kind == "다를":
        ans = cnt(lambda x, y: x != y); assert ans == pwb + pbw
        prompt = head + "두 공의 색이 서로 다를 확률을 구하시오." + tail
        model = ("(흰, 검)일 확률은 %d/%d × %d/%d = %s, (검, 흰)일 확률은 %d/%d × %d/%d = %s. 두 경우는 동시에 일어나지 않으므로 %s + %s = %s."
                 % (w, T, b, T - 1, plain(pwb), b, T, w, T - 1, plain(pbw), plain(pwb), plain(pbw), plain(ans)))
        kp = ["(흰, 검) %s" % plain(pwb), "(검, 흰) %s" % plain(pbw), "답 %s" % plain(ans)]
        rub = [{"text": "첫 번째 흰 공, 두 번째 검은 공일 확률 %d/%d × %d/%d = %s" % (w, T, b, T - 1, plain(pwb)), "points": 3},
               {"text": "첫 번째 검은 공, 두 번째 흰 공일 확률 %d/%d × %d/%d = %s" % (b, T, w, T - 1, plain(pbw)), "points": 3},
               {"text": "두 확률을 더해 %s (수형도·표로 %d가지 중 %d가지를 세어도 인정)" % (plain(ans), T * (T - 1), 2 * w * b), "points": 2}]
    elif kind == "같을":
        ans = cnt(lambda x, y: x == y); assert ans == pww + pbb
        prompt = head + "두 공의 색이 서로 같을 확률을 구하시오." + tail
        model = ("(흰, 흰)일 확률은 %d/%d × %d/%d = %s, (검, 검)일 확률은 %d/%d × %d/%d = %s. 두 경우는 동시에 일어나지 않으므로 %s + %s = %s."
                 % (w, T, w - 1, T - 1, plain(pww), b, T, b - 1, T - 1, plain(pbb), plain(pww), plain(pbb), plain(ans)))
        kp = ["(흰, 흰) %s" % plain(pww), "(검, 검) %s" % plain(pbb), "답 %s" % plain(ans)]
        rub = [{"text": "두 번 모두 흰 공일 확률 %d/%d × %d/%d = %s" % (w, T, w - 1, T - 1, plain(pww)), "points": 3},
               {"text": "두 번 모두 검은 공일 확률 %d/%d × %d/%d = %s" % (b, T, b - 1, T - 1, plain(pbb)), "points": 3},
               {"text": "두 확률을 더해 %s (수형도·표로 %d가지 중 %d가지를 세어도 인정)" % (plain(ans), T * (T - 1), w * (w - 1) + b * (b - 1)), "points": 2}]
    else:
        ans = cnt(lambda x, y: "흰" in (x, y)); assert ans == 1 - pbb
        prompt = head + "적어도 한 번은 흰 공이 나올 확률을 구하시오." + tail
        model = ("두 번 모두 검은 공일 확률은 %d/%d × %d/%d = %s. 따라서 적어도 한 번은 흰 공이 나올 확률은 1 − %s = %s."
                 % (b, T, b - 1, T - 1, plain(pbb), plain(pbb), plain(ans)))
        kp = ["(검, 검) %s" % plain(pbb), "1에서 뺀다", "답 %s" % plain(ans)]
        rub = [{"text": "두 번 모두 검은 공일 확률 %d/%d × %d/%d = %s (또는 세 경우의 확률을 각각 구함: (흰, 흰) %s, (흰, 검) %s, (검, 흰) %s)" % (b, T, b - 1, T - 1, plain(pbb), plain(pww), plain(pwb), plain(pbw)), "points": 4},
               {"text": "1에서 빼거나(또는 세 경우를 더해) 식을 바르게 세움", "points": 2},
               {"text": "답 %s" % plain(ans), "points": 2}]
        for x in rub:
            x["text"] = x["text"].replace("{을}", jo(plain(pbw).split("/")[0], "을", "를"))
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=46, model=model, keyPoints=kp, rubric=rub, topic="연속하여 꺼내는 확률", level="중상")


def s15(r):
    while True:
        x, b = r.randint(2, 12), r.randint(2, 9)
        p = F(x, x + b)
        if p.denominator != x + b and p != F(1, 2):          # 약분되어야 식을 세우는 맛이 있다
            break
    kind = r.choice(["적어도", "같은", "다른"])
    sols = [t for t in range(1, 200) if F(t, t + b) == p]
    assert sols == [x]
    T = x + b
    seq = list(itertools.product(["흰"] * x + ["검"] * b, repeat=2))
    cnt = lambda f: F(sum(1 for s in seq if f(s)), len(seq))
    pw, pb = F(x, T), F(b, T)
    if kind == "적어도":
        q = cnt(lambda s: "흰" in s); assert q == 1 - pb ** 2
        ask = "적어도 한 번은 흰 공이 나올 확률"
        m2 = "두 번 모두 검은 공일 확률은 %s × %s = %s이므로 1 − %s = %s." % (plain(pb), plain(pb), plain(pb ** 2), plain(pb ** 2), plain(q))
        r2 = [{"text": "(2) 두 번 모두 검은 공일 확률 %s × %s = %s" % (plain(pb), plain(pb), plain(pb ** 2)), "points": 3}, {"text": "(2) 1에서 빼서 %s (경우를 나누어 더해도 인정)" % plain(q), "points": 2}]
    elif kind == "같은":
        q = cnt(lambda s: s[0] == s[1]); assert q == pw ** 2 + pb ** 2
        ask = "두 번 모두 같은 색의 공이 나올 확률"
        m2 = "두 번 모두 흰 공일 확률은 %s × %s = %s, 두 번 모두 검은 공일 확률은 %s × %s = %s이므로 %s + %s = %s." % (
            plain(pw), plain(pw), plain(pw ** 2), plain(pb), plain(pb), plain(pb ** 2), plain(pw ** 2), plain(pb ** 2), plain(q))
        r2 = [{"text": "(2) 두 번 모두 흰 공일 확률 %s, 두 번 모두 검은 공일 확률 %s" % (plain(pw ** 2), plain(pb ** 2)), "points": 3}, {"text": "(2) 두 확률을 더해 %s" % plain(q), "points": 2}]
    else:
        q = cnt(lambda s: s[0] != s[1]); assert q == 2 * pw * pb
        ask = "서로 다른 색의 공이 나올 확률"
        m2 = "(흰, 검)일 확률은 %s × %s = %s, (검, 흰)일 확률은 %s × %s = %s이므로 %s + %s = %s." % (
            plain(pw), plain(pb), plain(pw * pb), plain(pb), plain(pw), plain(pw * pb), plain(pw * pb), plain(pw * pb), plain(q))
        r2 = [{"text": "(2) (흰, 검)일 확률 %s, (검, 흰)일 확률 %s" % (plain(pw * pb), plain(pw * pb)), "points": 3}, {"text": "(2) 두 확률을 더해 %s" % plain(q), "points": 2}]
    prompt = ("흰 공 x개와 검은 공 %d개가 들어 있는 주머니에서 공 한 개를 꺼낼 때, 흰 공이 나올 확률이 %s이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) x의 값을 구하시오.\n(2) 이 주머니에서 공 한 개를 꺼내 색을 확인하고 다시 넣은 후 한 개를 또 꺼낼 때, %s을 구하시오.") % (b, fs(p), ask)
    rhs = "x + %d" % b if p.numerator == 1 else "%d(x + %d)" % (p.numerator, b)
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %s" % (x, plain(q)), h=56,
                model="(1) x/(x + %d) = %s에서 %dx = %s, x = %d. (2) 공은 모두 %d개이고 꺼낸 공을 다시 넣으므로 %s" % (b, plain(p), p.denominator, rhs, x, T, m2),
                keyPoints=["x/(x + %d) = %s" % (b, plain(p)), "x = %d" % x, "(2) %s" % plain(q)],
                rubric=[{"text": "(1) 식을 세움: x/(x + %d) = %s" % (b, plain(p)), "points": 3}, {"text": "(1) x = %d" % x, "points": 2}] + r2,
                topic="확률과 미지수", level="상")


def poly_svg(m):
    import math
    cx, cy, R = 60, 60, 36
    pts = []
    for i in range(m):
        t = math.radians({3: 210, 4: 225, 5: 234}[m] + 360 * i / m)      # A에서 시작해 시계 반대 방향
        pts.append((cx + R * math.cos(t), cy - R * math.sin(t)))
    poly = " ".join("%.1f,%.1f" % p for p in pts)
    lab = ""
    for i, (x, y) in enumerate(pts):
        dx, dy = (x - cx) / R * 12, (y - cy) / R * 12 + 4
        lab += '<circle cx="%.1f" cy="%.1f" r="2.4" fill="#000"/><text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % (x, y, x + dx, y + dy, "ABCDE"[i])
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120"><polygon points="%s" fill="none" stroke="#000" stroke-width="1"/>%s</svg>' % (poly, lab))


def s16(r):
    m = r.choice([3, 4, 4, 5, 5])
    names = "ABCDE"[:m]
    kind = r.choice(["도착", "도착", "A안멈춤"])
    t1 = r.randrange(1, m)
    f1 = sum(1 for n in range(1, 7) if n % m == t1)
    p1 = F(f1, 6)
    eyes1 = [n for n in range(1, 7) if n % m == t1]
    shape = {3: "정삼각형", 4: "정사각형", 5: "정오각형"}[m]
    head = ("오른쪽 그림과 같은 %s %s의 꼭짓점 A에 점 P가 있다. 한 개의 주사위를 던져 나온 눈의 수만큼 점 P가 꼭짓점을 따라 %s의 방향(시계 반대 방향)으로 한 칸씩 움직인다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
            "(1) 주사위를 한 번 던졌을 때, 점 P가 꼭짓점 %s에 있을 확률을 구하시오.\n") % (shape, names, "→".join(names) + "→A", names[t1])
    m1 = "(1) 꼭짓점 %s에 있으려면 눈의 수가 %s이어야 하므로 %s. " % (names[t1], ", ".join(map(str, eyes1)), red(f1, 6))
    rub = [{"text": "(1) 조건에 맞는 눈의 수 %s{을} 찾음" % ", ".join(map(str, eyes1)), "points": 2}, {"text": "(1) 확률 %s" % plain(p1), "points": 2}]
    rub[0]["text"] = rub[0]["text"].replace("{을}", jo(eyes1[-1], "을", "를"))
    if kind == "도착":
        t2 = r.randrange(0, m)
        f2 = sum(1 for a, b in DICE if (a + b) % m == t2)
        p2 = F(f2, 36)
        sums2 = sorted({a + b for a, b in DICE if (a + b) % m == t2})
        cnts = ["합 %d: %d가지" % (s_, sum(1 for a, b in DICE if a + b == s_)) for s_ in sums2]
        prompt = head + "(2) 주사위를 두 번 던져 점 P를 이어서 움직였을 때, 점 P가 꼭짓점 %s에 있을 확률을 구하시오." % names[t2]
        model = m1 + "(2) 두 눈의 수의 합이 %s이면 꼭짓점 %s에 있다. %s이므로 모두 %d가지, 확률은 %s." % (
            ", ".join(map(str, sums2)), names[t2], ", ".join(cnts), f2, red(f2, 36))
        kp = ["(1) 눈의 수 %s" % ", ".join(map(str, eyes1)), "(1) %s" % plain(p1), "두 눈의 합 %s" % ", ".join(map(str, sums2)), "(2) %d가지, %s" % (f2, plain(p2))]
        rub += [{"text": "(2) 두 눈의 수의 합이 %s이어야 함을 앎 (표·순서쌍으로 나타내도 인정)" % ", ".join(map(str, sums2)), "points": 4},
                {"text": "(2) 경우의 수 %d가지" % f2, "points": 3}, {"text": "(2) 확률 %s" % plain(p2), "points": 3}]
    else:
        fav = [(a, b) for a, b in DICE if a % m != 0 and (a + b) % m != 0]
        f2 = len(fav); p2 = F(f2, 36)
        bad1 = [n for n in range(1, 7) if n % m == 0]
        good1 = [n for n in range(1, 7) if n % m != 0]
        per = ["첫 번째 %d → 두 번째 %d가지" % (a, sum(1 for x, y in fav if x == a)) for a in good1]
        # 다른 방법(여사건)으로도 확인: 첫 번째에 A, 또는 첫 번째는 A가 아니고 두 번째에 A
        n_first = sum(1 for a, b in DICE if a % m == 0); n_second = sum(1 for a, b in DICE if a % m != 0 and (a + b) % m == 0)
        assert f2 == 36 - n_first - n_second
        prompt = head + "(2) 주사위를 두 번 던져 점 P를 이어서 움직일 때, 점 P가 첫 번째로 움직인 후에도, 두 번째로 움직인 후에도 꼭짓점 A에 있지 않을 확률을 구하시오."
        model = m1 + ("(2) 첫 번째에 A에 오지 않으려면 눈의 수가 %s{이} 아니어야 한다. 두 번째 후에 A에 오지 않으려면 두 눈의 수의 합이 %d의 배수가 아니어야 한다. "
                      "%s이므로 모두 %d가지, 확률은 %s.") % (", ".join(map(str, bad1)), m, ", ".join(per), f2, red(f2, 36))
        model = model.replace("{이}", jo(bad1[-1], "이", "가"))
        kp = ["(1) 눈의 수 %s" % ", ".join(map(str, eyes1)), "(1) %s" % plain(p1), "첫 번째 눈이 %d의 배수가 아님, 두 눈의 합이 %d의 배수가 아님" % (m, m), "(2) %d가지, %s" % (f2, plain(p2))]
        rub += [{"text": "(2) 첫 번째 눈의 수가 %s{이} 아니고(A에 오지 않음), 두 눈의 수의 합이 %d의 배수가 아니어야 함을 앎 (표·순서쌍으로 나타내도 인정)" % (", ".join(map(str, bad1)), m), "points": 4},
                {"text": "(2) 경우의 수 %d가지 (A에 멈추는 경우 %d가지를 36에서 빼도 인정)" % (f2, 36 - f2), "points": 3}, {"text": "(2) 확률 %s" % plain(p2), "points": 3}]
        rub[2]["text"] = rub[2]["text"].replace("{이}", jo(bad1[-1], "이", "가"))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (plain(p1), plain(p2)), h=66, figure=poly_svg(m),
                model=model, keyPoints=kp, rubric=rub, topic="도형 위 점의 이동과 확률", level="최상")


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


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
