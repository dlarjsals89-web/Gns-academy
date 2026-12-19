#!/usr/bin/env python3
"""중1-01 소인수분해 (m1-prime) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 6)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

import re as _re
_JO = {"을(를)": ("을", "를"), "이(가)": ("이", "가"), "은(는)": ("은", "는"), "과(와)": ("과", "와"), "(으)로": ("으로", "로"), "이다(다)": ("이다", "다")}


def _bat(s):
    """앞말의 받침: (받침 있음, ㄹ 받침)"""
    t = s.rstrip()
    if t.endswith(")"):                      # '조건(음수의 개수가 짝수)을'처럼 괄호 바로 앞이 한글이면 그 낱말의 받침을 따른다
        d = 0
        for i in range(len(t) - 1, -1, -1):
            d += {")": 1, "(": -1}.get(t[i], 0)
            if d == 0:
                break
        if d == 0 and i > 0 and "가" <= t[i - 1] <= "힣":
            s = t[:i]
    s = s.rstrip(" )")
    if _re.search(r"[\d ](cm|km|mm)(\^[23])?$", s) or s.endswith("%"):
        return (False, False)
    if _re.search(r"[\d ](g|kg)$", s):
        return (True, False)
    if _re.search(r"[\d ]m$", s):
        return (False, False)
    m = _re.search(r"\[\[([^/\]]*)/[^\]]*\]\]$", s)
    if m:
        s = m.group(1)
    if _re.search(r"\^\(?\w+\)?$", s):
        return (True, False)
    s = s.rstrip(" )]}")
    if not s:
        return (False, False)
    c = s[-1]
    if "가" <= c <= "힣":
        j = (ord(c) - 0xAC00) % 28
        return (j > 0, j == 8)
    if c.isdigit():
        return (c in "013678", c in "178")
    if c.lower() in "lmnr":
        return (True, c.lower() == "l")
    return (False, False)


def josa(s):
    out, last = [], 0
    for m in _re.finditer(r"을\(를\)|이\(가\)|은\(는\)|과\(와\)|\(으\)로", s):
        pre = s[:m.start()]
        b, rl = _bat(pre)
        a1, a2 = _JO[m.group(0)]
        if m.group(0) == "(으)로":
            w = "로" if (not b or rl) else "으로"
        else:
            w = a1 if b else a2
        out.append(s[last:m.start()] + w); last = m.end()
    out.append(s[last:])
    s = "".join(out)
    # 수·문자·괄호 바로 뒤에 붙여 쓴 조사(을/를, 은/는, 과/와)도 받침에 맞게 고친다
    def fix(m):
        b, _ = _bat(s[:m.start()])
        g = m.group(1)
        pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}[g]
        return pair[0] if b else pair[1]
    return _re.sub(r"(?<=[0-9A-Za-z)\]%])(을|를|은|는|과|와)(?=[\s,.)]|$)", fix, s)


def _flat(s):
    """교사용 풀이·채점기준에는 [[a/b]] 대신 a/b"""
    def f(m):
        a, b = m.group(1), m.group(2)
        a = "(%s)" % a if _re.search(r"[ +−-]", a.lstrip("-")) else a
        b = "(%s)" % b if _re.search(r"[ +−-]", b) else b
        return a + "/" + b
    return _re.sub(r"\[\[([^/\]]+)/([^\]]+)\]\]", f, s)


def _jfix(o, flat=False):
    if isinstance(o, str):
        o = josa(o)
        return _flat(o) if flat else o
    if isinstance(o, list):
        return [_jfix(x, flat) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("figure", "accept") else _jfix(v, flat or k in ("why", "model", "keyPoints", "rubric", "answer"))) for k, v in o.items()}
    return o


def J(g):
    def w(r):
        return _jfix(g(r))
    w.__name__ = g.__name__
    return w


def nmc(r, ans, wrong, fmt=None, lo=None, hi=None):
    """수 보기: 정답 위치(①~⑤)가 회차마다 고르게 바뀌도록 정답보다 작은/큰 오답 수를 정해 고른다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if ok(w) and w not in given:
            given.append(w)
    r.shuffle(given)
    step = F(1, F(ans).denominator) if F(ans).denominator > 1 else 1
    near = []
    for k in range(1, 12):
        for c in (ans + k * step, ans - k * step):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and c not in given and c not in near:
                near.append(c)
    pool = given + near
    below = [c for c in pool if c < ans]
    above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choices(ts, weights=[POS_W[x] for x in ts])[0]          # 자리별 가중치: 단원 전체 정답 번호가 15~25%에 들게
    pick = below[:t] + above[:4 - t]
    return mc(r, ans, pick, fmt=fmt, lo=lo, hi=hi)

POS_W = (0.77, 0.92, 1.16, 1.20, 1.14)
META = dict(unit="m1-prime", tag="중1-01", title="소인수분해", grade="중1")
PR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59]


def isprime(n):
    return n > 1 and all(n % k for k in range(2, isqrt(n) + 1))


def ndiv(n):
    c, k = 0, 1
    while k * k <= n:
        if n % k == 0:
            c += 1 if k * k == n else 2
        k += 1
    return c


def fdict(n):
    d, p = {}, 2
    while n > 1:
        while n % p == 0:
            d[p] = d.get(p, 0) + 1; n //= p
        p += 1
    return d


def fstr(d):
    """{2:3, 5:1} → '2^3 × 5'"""
    ps = [p for p in sorted(d) if d[p] > 0]
    if not ps:
        return "1"
    return " × ".join(str(p) if d[p] == 1 else "%d^%d" % (p, d[p]) for p in ps)


def val(d):
    v = 1
    for p, e in d.items():
        v *= p ** e
    return v


def shuffled(r, xs):
    xs = list(xs); r.shuffle(xs); return xs


def strmc(r, ans, wrong):
    """문자열 보기: 정답 + 서로 다른 오답 4개를 섞는다."""
    w = []
    for x in wrong:
        if x != ans and x not in w:
            w.append(x)
    assert len(w) >= 4, (ans, wrong)
    opts = shuffled(r, [ans] + w[:4])
    assert len(set(opts)) == 5 and opts.count(ans) == 1
    return opts, str(opts.index(ans) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        nums = r.sample(range(1, 61), 7)
        if r.random() < 0.5 and 1 not in nums:
            nums[0] = 1
        cnt = sum(1 for x in nums if isprime(x))
        if 2 <= cnt <= 4 and any(x % 2 == 1 and not isprime(x) and x > 1 for x in nums):
            break
    nums = shuffled(r, nums)
    ch, a = nmc(r, cnt, [cnt + 1, cnt - 1, cnt + 2, cnt - 2, cnt + 3], lo=-1)
    ps = [x for x in nums if isprime(x)]
    return dict(type="mc", prompt="다음 수 중에서 소수는 모두 몇 개인가?\n" + ",  ".join(map(str, nums)),
                choices=[c + "개" for c in ch], answer=a,
                why="소수는 %s의 %d개이다. 1은 소수도 합성수도 아니다." % (", ".join(map(str, sorted(ps))), cnt), topic="소수와 합성수", level="하")


def q2(r):
    while True:
        p, q = sorted(r.sample([2, 3, 5, 7], 2))
        a, b = r.randint(3, 7), r.randint(2, 5)
        if p ** a <= 2500 and q ** b <= 2500 and a != b:
            break
    A, B = p ** a, q ** b
    ans = a + b
    ch, an = nmc(r, ans, [a + b + 1, a + b - 1, a * b, ans + 2, ans - 2], lo=0)
    return dict(type="mc", prompt="%d^a = %d, %d^b = %d일 때, 자연수 a, b에 대하여 a + b의 값은?" % (p, A, q, B), choices=ch, answer=an,
                why="%d = %d^%d, %d = %d^%d이므로 a = %d, b = %d, a + b = %d." % (A, p, a, B, q, b, a, b, ans), topic="거듭제곱", level="하")


def q3(r):
    while True:
        a, b = r.randint(1, 4), r.randint(1, 3)
        c = r.choice([5, 7, 11, 13])
        N = 2 ** a * 3 ** b * c
        if 60 <= N <= 1000:
            break
    assert fdict(N) == {2: a, 3: b, c: 1}
    ans = a + b + c
    ch, an = nmc(r, ans, [a + b + 1, ans + 1, ans - 1, a + b + c * 2, ans + 2], lo=0)
    return dict(type="mc", prompt="%d을(를) 소인수분해하면 2^a × 3^b × c일 때, a + b + c의 값은? (단, a, b는 자연수이고 c는 2, 3이 아닌 소수이다.)" % N,
                choices=ch, answer=an, why="%d = %s이므로 a = %d, b = %d, c = %d, 합은 %d." % (N, fstr(fdict(N)), a, b, c, ans),
                topic="소인수분해", level="하")


def q4(r):
    while True:
        e = {2: r.randint(2, 4), 3: r.randint(1, 3), 5: r.randint(1, 2)}
        N = val(e)
        divs = set()
        for i in range(e[2] + 1):
            for j in range(e[3] + 1):
                for k in range(e[5] + 1):
                    d = {2: i, 3: j, 5: k}
                    if sum(1 for v in d.values() if v) >= 2:
                        divs.add(fstr(d))
        good = r.sample(sorted(divs), 4)
        p = r.choice([2, 3, 5])
        bad_d = {2: r.randint(0, e[2]), 3: r.randint(0, e[3]), 5: r.randint(0, e[5])}
        if r.random() < 0.3:
            bad_d[7] = 1
        else:
            bad_d[p] = e[p] + 1
        bad = fstr(bad_d)
        if N % val(bad_d) != 0 and bad not in good and all(N % val(fdict_s(g)) == 0 for g in good):
            break
    ch, an = strmc(r, bad, good)
    return dict(type="mc", prompt="다음 중 %s의 약수가 아닌 것은?" % fstr(e), choices=ch, answer=an,
                why="%s의 약수는 2^a × 3^b × 5^c (a ≤ %d, b ≤ %d, c ≤ %d) 꼴이다. %s은(는) 지수가 넘치거나 다른 소인수가 있다." % (fstr(e), e[2], e[3], e[5], bad),
                topic="소인수분해를 이용한 약수", level="하")


def fdict_s(s):
    d = {}
    for t in s.split(" × "):
        if "^" in t:
            p, k = t.split("^"); d[int(p)] = int(k)
        elif t != "1":
            d[int(t)] = 1
    return d


def q5(r):
    p, q, s = r.choice([(2, 7, 5), (2, 5, 3), (3, 5, 2), (2, 3, 7), (3, 7, 2), (5, 7, 2)])
    a, x = r.randint(2, 4), r.randint(1, 4)
    D = (a + 1) * (x + 1) * 2
    sols = [t for t in range(1, 8) if ndiv(p ** a * q ** t * s) == D]
    assert sols == [x]
    ch, an = nmc(r, x, [x + 1, x - 1, D // (a + 1) // 2, D // (a + 1) - 1, x + 2], lo=0)
    return dict(type="mc", prompt="%d^%d × %d^x × %d의 약수의 개수가 %d일 때, 자연수 x의 값은?" % (p, a, q, s, D), choices=ch, answer=an,
                why="약수의 개수는 (%d + 1)(x + 1)(1 + 1) = %d이므로 x + 1 = %d, x = %d." % (a, D, x + 1, x), topic="약수의 개수", level="중")


def q6(r):
    while True:
        e = {p: r.randint(0, 3) for p in (2, 3, 5, 7)}
        N = val(e)
        k = val({p: v % 2 for p, v in e.items()})
        if 40 <= N <= 1500 and k > 1 and sum(1 for v in e.values() if v) >= 2 and k != N:
            break
    mode = r.choice(["곱", "나눔", "제곱근"])
    brute = next(t for t in range(1, N + 1) if isqrt(N * t) ** 2 == N * t)
    assert brute == k
    if mode == "나눔":
        brute2 = next(t for t in range(1, N + 1) if N % t == 0 and isqrt(N // t) ** 2 == N // t)
        assert brute2 == k
    m = isqrt(N * k)
    if mode == "곱":
        prompt = "%d에 가장 작은 자연수 a를 곱하여 어떤 자연수의 제곱이 되게 하려고 한다. 이때 a의 값은?" % N
        ans, wrong = k, [k * 2, k * 4, min(p for p in e if e[p] % 2), k + 1, N // k]
    elif mode == "나눔":
        prompt = "%d을(를) 가장 작은 자연수 a로 나누어 어떤 자연수의 제곱이 되게 하려고 한다. 이때 a의 값은?" % N
        ans, wrong = k, [k * 2, k * 4, min(p for p in e if e[p] % 2), k + 1, N // k]
    else:
        prompt = "%d에 가장 작은 자연수 a를 곱하여 자연수 b의 제곱이 되게 할 때, a + b의 값은?" % N
        ans, wrong = k + m, [m, k + m * 2, k * 2 + m, k + N * k, m - k]
    ch, an = nmc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d = %s에서 지수가 홀수인 소인수를 모으면 a = %d. " % (N, fstr(fdict(N)), k) + ("%d ÷ %d = %d = %d^2." % (N, k, N // k, isqrt(N // k)) if mode == "나눔" else "%d × %d = %d = %d^2." % (N, k, N * k, m)),
                topic="제곱인 수 만들기", level="중")


def q7(r):
    while True:
        ps = [2, 3, 5, 7]
        A = {p: r.randint(0, 3) for p in ps}
        B = {p: r.randint(0, 3) for p in ps}
        A[2], B[2] = r.randint(1, 3), r.randint(1, 3)
        G = {p: min(A[p], B[p]) for p in ps}
        L = {p: max(A[p], B[p]) for p in ps}
        if sum(1 for p in ps if A[p] != B[p]) >= 2 and sum(1 for p in ps if G[p]) >= 2:
            break
    kind = r.choice(["최대공약수", "최소공배수"])
    ans = fstr(G if kind == "최대공약수" else L)
    other = L if kind == "최대공약수" else G
    wrong = [fstr(other)]
    for p in ps:
        t = dict(G if kind == "최대공약수" else L)
        t[p] = (L if kind == "최대공약수" else G)[p]
        wrong.append(fstr(t))
        t2 = dict(G if kind == "최대공약수" else L); t2[p] = t2[p] + 1
        wrong.append(fstr(t2))
    assert val(G) == gcd(val(A), val(B)) and val(L) == val(A) * val(B) // val(G)
    ch, an = strmc(r, ans, [w for w in wrong if w != ans])
    return dict(type="mc", prompt="두 수 %s, %s의 %s를 소인수의 거듭제곱으로 나타낸 것은?" % (fstr(A), fstr(B), kind), choices=ch, answer=an,
                why="%s는 공통인 소인수의 지수 중 %s 것을 택한다: %s." % (kind, "작은" if kind == "최대공약수" else "큰(모든 소인수)", ans),
                topic="최대공약수와 최소공배수", level="중")


def q8(r):
    while True:
        g = r.choice([12, 18, 24, 30, 36, 40, 48, 60])
        a, b = r.sample([2, 3, 5, 7], 2)
        A, B = g * a, g * b
        if A <= 400 and B <= 400:
            break
    G = gcd(A, B)
    ans = ndiv(G)
    assert sum(1 for k in range(1, A + 1) if A % k == 0 and B % k == 0) == ans
    ch, an = nmc(r, ans, [ans - 1, ans + 1, ans + 2, ndiv(A * B // G), ans - 2], lo=0)
    return dict(type="mc", prompt="두 수 %d, %d의 공약수는 모두 몇 개인가?" % (A, B), choices=[c + "개" for c in ch], answer=an,
                why="공약수는 최대공약수 %d = %s의 약수이므로 %d개." % (G, fstr(fdict(G)), ans), topic="공약수의 개수", level="중")


def q9(r):
    """[2022 개정: 최대공약수·최소공배수 활용 삭제 → 12/20 교체] 약수의 개수 조건으로 □ 구하기"""
    while True:
        p = r.choice([2, 3, 5])
        e = r.randint(2, 4)
        base = p ** e
        D = r.choice([8, 9, 10, 12, 15, 16, 18, 20])
        sols = [x for x in range(2, 400) if ndiv(base * x) == D]
        if len(sols) >= 3:
            break
    kind = r.choice(["min", "min", "second"])
    ans = sols[0] if kind == "min" else sols[1]
    others = [x for x in range(2, 60) if x not in sols]
    wrong = [sols[1] if kind == "min" else sols[0], sols[2], D // (e + 1), D - e - 1] + [x for x in others if ndiv(x) * (e + 1) == D][:3]
    ch, an = nmc(r, ans, [w for w in wrong if w > 0 and w != ans and w not in sols[:2]], lo=1)
    return dict(type="mc", prompt="%d^%d × □의 약수의 개수가 %d일 때, □ 안에 들어갈 수 있는 자연수 중에서 %s 수는?" % (p, e, D, "가장 작은" if kind == "min" else "두 번째로 작은"),
                choices=ch, answer=an,
                why="□ 안에 2부터 차례로 넣어 소인수분해하면 약수의 개수가 %d인 경우는 □ = %s, … 이다. (예: %d^%d × %d = %s, 약수 %d개) 따라서 %s 수는 %d." % (
                    D, ", ".join(map(str, sols[:3])), p, e, ans, fstr(fdict(base * ans)), D, "가장 작은" if kind == "min" else "두 번째로 작은", ans),
                topic="약수의 개수와 미지수", level="상")


def q10(r):
    """[12/20 교체] 제곱인 수 만들기 — 조건에 맞는 a의 개수 / 두 번째로 작은 a"""
    while True:
        e = {p: r.randint(0, 3) for p in (2, 3, 5, 7)}
        N = val(e)
        k = val({p: v % 2 for p, v in e.items()})
        if 24 <= N <= 600 and k > 1 and sum(1 for v in e.values() if v) >= 2 and k != N:
            break
    mode = r.choice(["곱개수", "나눔개수", "두번째"])
    Ls = [L_ for L_ in (100, 200, 300) if L_ // k >= 4]          # a = k × m^2 이 2개 이상 나오게
    if mode == "곱개수" and not Ls:
        mode = "두번째"
    if mode == "나눔개수" and sum(1 for t in range(1, N + 1) if N % t == 0 and isqrt(N // t) ** 2 == N // t) < 2:
        mode = "두번째"
    if mode == "곱개수":
        L = r.choice(Ls)
        sols = [t for t in range(1, L + 1) if isqrt(N * t) ** 2 == N * t]
        assert sols == [k * m * m for m in range(1, isqrt(L // k) + 1)]
        ans = len(sols)
        prompt = "%d × a가 어떤 자연수의 제곱이 되도록 하는 %d 이하의 자연수 a의 개수는?" % (N, L)
        why = "%d = %s이므로 a = %d × (자연수)^2 꼴이다. %d 이하에서 %s의 %d개." % (N, fstr(fdict(N)), k, L, ", ".join(map(str, sols)), ans)
        wrong = [ans + 1, ans - 1, ans + 2, L // k, isqrt(L)]
        unit = "개"
    elif mode == "나눔개수":
        sols = [t for t in range(1, N + 1) if N % t == 0 and isqrt(N // t) ** 2 == N // t]
        ans = len(sols)
        prompt = "[[%d/a]]이(가) 어떤 자연수의 제곱이 되도록 하는 자연수 a의 개수는?" % N
        why = "%d = %s. [[%d/a]]이(가) 제곱수이려면 a = %d × (제곱수) 꼴이고 %d의 약수이어야 한다: a = %s의 %d개." % (N, fstr(fdict(N)), N, k, N, ", ".join(map(str, sols)), ans)
        wrong = [ans + 1, ans - 1, ans + 2, ndiv(N), ndiv(N // k)]
        unit = "개"
    else:
        sols = [t for t in range(1, 50 * N) if isqrt(N * t) ** 2 == N * t][:3]
        ans = sols[1]
        prompt = "%d에 자연수 a를 곱하여 어떤 자연수의 제곱이 되게 하려고 한다. 이러한 a 중에서 두 번째로 작은 수는?" % N
        why = "%d = %s이므로 a = %d × (자연수)^2 꼴: %d, %d, %d, … 따라서 두 번째로 작은 수는 %d." % (N, fstr(fdict(N)), k, sols[0], sols[1], sols[2], ans)
        wrong = [sols[0], sols[2], 2 * k, k + 1, k * 3]
        unit = ""
    ch, an = nmc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0)
    return dict(type="mc", prompt=prompt, choices=[c + unit for c in ch], answer=an, why=why, topic="제곱인 수 만들기", level="상")


def q11(r):
    """[12/20 교체] 최대공약수·최소공배수가 주어질 때 2^a × 3^b 꼴의 미지수"""
    while True:
        a1, b1 = r.randint(1, 4), r.randint(1, 4)
        a2, b2 = r.randint(1, 4), r.randint(1, 4)
        c1 = r.choice([0, 1])
        c2 = 1 - c1 if r.random() < 0.6 else c1
        A = {2: a1, 3: b1, 5: c1}; B = {2: a2, 3: b2, 5: c2}
        G = {p: min(A[p], B[p]) for p in A}; L = {p: max(A[p], B[p]) for p in A}
        if a1 != a2 and b1 != b2:
            break
    # A 의 2 지수 = a, B 의 3 지수 = b 를 모른다 → 최대공약수·최소공배수로 정해지는지 전수 조사
    sols = [(x, y) for x in range(1, 9) for y in range(1, 9)
            if gcd(val({2: x, 3: b1, 5: c1}), val({2: a2, 3: y, 5: c2})) == val(G) and
            val({2: x, 3: b1, 5: c1}) * val({2: a2, 3: y, 5: c2}) // val(G) == val(L)]
    assert sols == [(a1, b2)], sols
    ask = r.choice(["a + b", "a × b"] + ([] if a1 == b2 else ["a − b" if a1 > b2 else "b − a"]))
    ans = {"a + b": a1 + b2, "a × b": a1 * b2, "a − b": a1 - b2, "b − a": b2 - a1}[ask]
    As = fstr({2: 1, 3: b1, 5: c1}).replace("2 ×", "2^a ×", 1) if True else ""
    As = " × ".join(["2^a", "3^%d" % b1 if b1 > 1 else "3"] + (["5"] if c1 else []))
    Bs = " × ".join(["2^%d" % a2 if a2 > 1 else "2", "3^b"] + (["5"] if c2 else []))
    wrong = [a2 + b1, a1 + b1, a2 + b2, ans + 1, ans - 1, ans + 2, a1 * b1]
    ch, an = nmc(r, ans, [w for w in wrong if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt="두 수 %s, %s의 최대공약수가 %s, 최소공배수가 %s일 때, 자연수 a, b에 대하여 %s의 값은?" % (As, Bs, fstr(G), fstr(L), ask),
                choices=ch, answer=an,
                why="최대공약수는 공통인 소인수의 지수 중 작은 것, 최소공배수는 큰 것을 택한다. 2의 지수: min(a, %d) = %d, max(a, %d) = %d → a = %d. 3의 지수: min(%d, b) = %d, max(%d, b) = %d → b = %d. %s = %d." % (
                    a2, G[2], a2, L[2], a1, b1, G[3], b1, L[3], b2, ask, ans),
                topic="최대공약수·최소공배수와 지수", level="상")


def q12(r):
    k = r.choice([3, 4, 6, 6, 8])
    N = r.choice([50, 60, 70, 80, 90, 100])
    ans = sum(1 for n in range(1, N + 1) if ndiv(n) == k)
    ch, an = nmc(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2, ans + 3], lo=0)
    shape = {3: "p^2", 4: "p^3 또는 p × q", 6: "p^5 또는 p^2 × q", 8: "p^7, p^3 × q 또는 p × q × r"}[k]
    return dict(type="mc", prompt="1부터 %d까지의 자연수 중에서 약수의 개수가 %d인 수는 모두 몇 개인가?" % (N, k),
                choices=[c + "개" for c in ch], answer=an,
                why="약수가 %d개인 수는 %s (p, q, r는 서로 다른 소수) 꼴이다. %d 이하에서 세면 %d개." % (k, shape, N, ans), topic="약수의 개수의 활용", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    """[12/20 교체] 약수의 개수가 주어질 때 2^a × 3^b 꼴의 가장 작은 수"""
    while True:
        D = r.choice([6, 8, 9, 10, 12, 15, 16, 18])
        ps = r.choice([(2, 3), (2, 5), (3, 5), (2, 7)])
        cands = [(x, y) for x in range(1, 20) for y in range(1, 20) if (x + 1) * (y + 1) == D]
        if len(cands) >= 2:
            break
    best = min(ps[0] ** x * ps[1] ** y for x, y in cands)
    brute = min(n for n in range(1, best + 1) if ndiv(n) == D and set(fdict(n)) == set(ps))
    assert brute == best
    bx, by = next((x, y) for x, y in cands if ps[0] ** x * ps[1] ** y == best)
    return dict(type="short", prompt="자연수 a, b에 대하여 %d^a × %d^b의 약수의 개수가 %d일 때, %d^a × %d^b의 값 중에서 가장 작은 수를 구하시오." % (ps[0], ps[1], D, ps[0], ps[1]),
                answer=str(best), accept=[str(best)], unit="",
                why="(a + 1)(b + 1) = %d을(를) 만족시키는 (a, b)는 %s. 이 중 가장 작은 수는 %d^%d × %d^%d = %d." % (
                    D, ", ".join("(%d, %d)" % c for c in cands), ps[0], bx, ps[1], by, best),
                topic="약수의 개수와 미지수", level="중")


def s14(r):
    """[12/20 교체] 최대공약수·최소공배수가 주어질 때 세 수의 지수 구하기"""
    while True:
        E = [{2: r.randint(1, 4), 3: r.randint(1, 3), 5: r.randint(0, 2)} for _ in range(3)]
        G = {p: min(e[p] for e in E) for p in (2, 3, 5)}
        L = {p: max(e[p] for e in E) for p in (2, 3, 5)}
        # 미지수: 첫째 수의 3 지수 a, 둘째 수의 2 지수 b, 셋째 수의 5 지수 c — 그 값이 최대공약수 또는 최소공배수로 하나로 정해져야 한다
        ua, ub, uc = E[0][3], E[1][2], E[2][5]
        if uc == 0:
            continue
        def fits(a, b, c):
            X = [{**E[0], 3: a}, {**E[1], 2: b}, {**E[2], 5: c}]
            g = gcd(gcd(val(X[0]), val(X[1])), val(X[2]))
            l = val(X[0]) * val(X[1]) // gcd(val(X[0]), val(X[1])); l = l * val(X[2]) // gcd(l, val(X[2]))
            return g == val(G) and l == val(L)
        sols = [(a, b, c) for a in range(1, 7) for b in range(1, 7) for c in range(1, 7) if fits(a, b, c)]
        def clean(p, who, u):
            o = [E[i][p] for i in range(3) if i != who]
            return (u == G[p] and min(o) > G[p]) or (u == L[p] and max(o) < L[p])
        if sols == [(ua, ub, uc)] and val(L) <= 20000 and clean(3, 0, ua) and clean(2, 1, ub) and clean(5, 2, uc):
            break
    def show(e, unk):
        parts = []
        for p in (2, 3, 5):
            if p == unk[0]:
                parts.append("%d^%s" % (p, unk[1]))
            elif e[p]:
                parts.append(str(p) if e[p] == 1 else "%d^%d" % (p, e[p]))
        return " × ".join(parts)
    n1, n2, n3 = show(E[0], (3, "a")), show(E[1], (2, "b")), show(E[2], (5, "c"))
    ans = ua + ub + uc
    def reason(p, who, u):
        others = [E[i][p] for i in range(3) if i != who]
        if u == G[p] and min(others) > G[p]:
            return "다른 두 수의 %d의 지수는 %s이고 최대공약수의 %d의 지수가 %d이므로 %s = %d" % (p, ", ".join(map(str, others)), p, G[p], "abc"[who], u)
        assert u == L[p] and max(others) < L[p], (p, who, u, others, G, L)
        return "다른 두 수의 %d의 지수는 %s이고 최소공배수의 %d의 지수가 %d이므로 %s = %d" % (p, ", ".join(map(str, others)), p, L[p], "abc"[who], u)
    rs = [reason(3, 0, ua), reason(2, 1, ub), reason(5, 2, uc)]
    prompt = "세 수 %s, %s, %s의 최대공약수가 %s, 최소공배수가 %s일 때, 자연수 a, b, c에 대하여 a + b + c의 값을 구하시오. (풀이 과정을 쓰시오.)" % (n1, n2, n3, fstr(G), fstr(L))
    return dict(type="essay", prompt=prompt, answer=str(ans), h=48,
                model="최대공약수는 공통인 소인수의 지수 중 가장 작은 것, 최소공배수는 모든 소인수의 지수 중 가장 큰 것을 택한다. %s. 따라서 a + b + c = %d + %d + %d = %d." % (
                    ", ".join(rs), ua, ub, uc, ans),
                keyPoints=["a = %d" % ua, "b = %d" % ub, "c = %d" % uc, "a + b + c = %d" % ans],
                rubric=[{"text": "a = %d (지수 비교 근거 포함)" % ua, "points": 2}, {"text": "b = %d (지수 비교 근거 포함)" % ub, "points": 2},
                        {"text": "c = %d (지수 비교 근거 포함)" % uc, "points": 2}, {"text": "a + b + c = %d" % ans, "points": 2}],
                topic="최대공약수·최소공배수와 지수", level="중상")


def s15(r):
    while True:
        G = r.choice([4, 6, 8, 9, 12, 14, 15])
        m = r.choice([6, 10, 12, 15, 18, 20, 30])
        L = G * m
        pairs = [(A, B) for A in range(10, 100) for B in range(A + 1, 100) if gcd(A, B) == G and A * B // G == L]
        if 1 <= len(pairs) <= 2:
            break
    prod = G * L
    assert all(A * B == prod for A, B in pairs)
    ab = [(A // G, B // G) for A, B in pairs]
    ps = ", ".join("(%d, %d)" % p for p in pairs)
    prompt = ("두 자리 자연수 A, B (A < B)의 최대공약수가 %d이고 최소공배수가 %d일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) A × B의 값을 구하시오.\n(2) 이를 만족시키는 두 수 A, B를 순서쌍 (A, B)로 모두 구하시오.") % (G, L)
    allab = [(x, L // G // x) for x in range(1, L // G + 1) if (L // G) % x == 0 and x < L // G // x and gcd(x, L // G // x) == 1]
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %s" % (prod, ps), h=60,
                model="(1) A × B = (최대공약수) × (최소공배수) = %d × %d = %d. (2) A = %da, B = %db (a, b는 서로소, a < b)로 놓으면 %d × a × b = %d에서 a × b = %d. 서로소인 (a, b)는 %s이고, 두 자리 수인 것은 %s."
                      % (G, L, prod, G, G, G, L, L // G, ", ".join("(%d, %d)" % t for t in allab), ps),
                keyPoints=["A × B = %d" % prod, "a × b = %d, a와 b는 서로소" % (L // G), ps],
                rubric=[{"text": "(1) A × B = 최대공약수 × 최소공배수 = %d" % prod, "points": 3},
                        {"text": "A = %da, B = %db (a, b는 서로소)로 놓고 a × b = %d" % (G, G, L // G), "points": 3},
                        {"text": "(2) 두 자리 수 조건을 만족하는 %s을(를) 모두 구함" % ps, "points": 4}],
                topic="최대공약수와 최소공배수의 관계", level="상")


def s16(r):
    while True:
        e = {2: r.randint(2, 4), 3: r.randint(1, 3), 5: r.randint(1, 2)}
        if r.random() < 0.4:
            e[7] = 1
        N = val(e)
        k = r.choice([6, 10, 12, 15, 18, 20])
        if N % k == 0 and 300 <= N <= 3000 and N // k > 1:
            break
    divs = [d for d in range(1, N + 1) if N % d == 0]
    c1 = sum(1 for d in divs if d % k == 0)
    c2 = sum(1 for d in divs if isqrt(d) ** 2 == d)
    assert c1 == ndiv(N // k)
    sq = 1
    for p, v in e.items():
        sq *= v // 2 + 1
    assert sq == c2
    fk = fdict(N // k)
    pr = ", ".join("%d^%d의 지수 0~%d 중 짝수 %d가지" % (p, v, v, v // 2 + 1) for p, v in sorted(e.items()))
    prompt = ("자연수 %d에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %d의 약수 중에서 %d의 배수는 모두 몇 개인지 구하시오.\n"
              "(2) %d의 약수 중에서 어떤 자연수의 제곱이 되는 수는 모두 몇 개인지 구하시오.") % (N, N, k, N)
    return dict(type="essay", prompt=prompt, answer="(1) %d개 (2) %d개" % (c1, c2), h=72,
                model="%d = %s. (1) %d의 배수인 약수는 %d × (%d ÷ %d = %d의 약수) 꼴이다. %d = %s의 약수는 %d개이므로 %d개. (2) 제곱수인 약수는 각 소인수의 지수가 짝수이다. %s이므로 %d개."
                      % (N, fstr(e), k, k, N, k, N // k, N // k, fstr(fk), c1, c1, pr, c2),
                keyPoints=["%d = %s" % (N, fstr(e)), "%d의 약수의 개수 %d" % (N // k, c1), "지수가 모두 짝수", "(2) %d개" % c2],
                rubric=[{"text": "%d을(를) 소인수분해함: %s" % (N, fstr(e)), "points": 3},
                        {"text": "%d의 배수인 약수 = %d × (%d의 약수)임을 앎" % (k, k, N // k), "points": 2},
                        {"text": "(1) %d개" % c1, "points": 3},
                        {"text": "제곱수인 약수는 소인수의 지수가 모두 짝수임을 앎", "points": 3},
                        {"text": "(2) %d개" % c2, "points": 3}],
                topic="약수의 개수의 활용", level="최상")


# ======================================================================
# [12/20 현행 맞춤] 바꾸지 않은 문항이 이미 서버에 올라간 21~40회와 똑같이 나오게 하는 장치.
# 한 회차의 모든 문항이 난수 r 하나를 차례로 쓰므로, 바꾼 문항이 난수를 다르게 쓰면 뒤 문항이 모두 달라진다.
# 그래서 바꾼 자리에서는 옛 문항(_old_…)을 먼저 만들어 r 을 예전과 똑같이 쓰고(결과는 버림),
# 새 문항은 그 시점의 r 상태에서 갈라진 별도 난수 r2 로 만든다.
import random as _keep_rnd


def keep(old, new, name=None):
    def w(r):
        old(r)
        saved = list(_CNT) if "_CNT" in globals() else None          # 정답 번호 고르기 카운터도 예전 그대로 되돌린다
        r2 = _keep_rnd.Random("keep-%s-%r" % (name or new.__name__, r.getstate()[1][:8]))
        it = new(r2)
        if saved is not None:
            _CNT[:] = saved
        return it
    w.__name__ = name or getattr(new, "__name__", "new")
    return w


# ---- 옛 문항(난수 소비용, 12/20 이전 코드 그대로) ----
def _old_q9(r):
    while True:
        G = r.randint(7, 24)
        m = r.sample(range(2, 9), 3)
        if gcd(gcd(m[0], m[1]), m[2]) != 1:
            continue
        r1, r2 = r.randint(1, G - 1), r.randint(1, G - 1)
        a, b, c = G * m[0] + r1, G * m[1] + r2, G * m[2]
        g = gcd(gcd(a - r1, b - r2), c)
        if g == G and r1 != r2 and max(a, b, c) <= 200:
            break
    brute = max(n for n in range(1, a + 1) if a % n == r1 and b % n == r2 and c % n == 0)
    assert brute == G
    ch, an = nmc(r, G, [gcd(a, b) if gcd(a, b) != G else G * 2, G // 2 if G % 2 == 0 else G + 2, G * 2, G - 1, G + 1, G + r1], lo=0)
    return dict(type="mc", prompt="어떤 자연수로 %d을(를) 나누면 %d이(가) 남고, %d을(를) 나누면 %d이(가) 남고, %d을(를) 나누면 나누어떨어진다. 이러한 자연수 중에서 가장 큰 수는?" % (a, r1, b, r2, c),
                choices=ch, answer=an, why="%d, %d, %d의 최대공약수 %d (나머지 %d, %d보다 크다)." % (a - r1, b - r2, c, G, r1, r2),
                topic="최대공약수의 활용", level="상")


def _old_q10(r):
    while True:
        a, b, c = sorted(r.sample(range(3, 13), 3))
        L = a * b // gcd(a, b); L = L * c // gcd(L, c)
        k = r.randint(1, a - 1)
        if 24 <= L <= 300:
            break
    mode = r.choice(["가장 작은 자연수", "가장 작은 세 자리 자연수"])
    lo_ = 1 if mode == "가장 작은 자연수" else 100
    ans = next(x for x in range(lo_, 10000) if x % a == a - k and x % b == b - k and x % c == c - k)
    assert (ans + k) % L == 0
    ch, an = nmc(r, ans, [ans + 2 * k, ans + k, ans + L, ans - L if ans - L > 0 else ans + 2 * L, L + k], lo=0)
    return dict(type="mc", prompt="%d, %d, %d(으)로 나누면 나머지가 각각 %d, %d, %d인 %s는?" % (a, b, c, a - k, b - k, c - k, mode),
                choices=ch, answer=an,
                why="구하는 수에 %d을(를) 더하면 %d, %d, %d의 공배수가 된다. 최소공배수 %d이므로 (%d의 배수) - %d 중 %s: %d." % (k, a, b, c, L, L, k, mode, ans),
                topic="최소공배수의 활용", level="상")


def _old_q11(r):
    while True:
        d1, d2 = r.sample([4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21], 2)
        n1, n2 = r.randint(2, 40), r.randint(2, 40)
        if gcd(n1, d1) == 1 and gcd(n2, d2) == 1 and gcd(n1, n2) > 1 and n1 != n2:
            break
    ans = F(d1 * d2 // gcd(d1, d2), gcd(n1, n2))
    best = None
    for q in range(1, 41):
        for p in range(1, 400):
            f = F(p, q)
            if (F(n1, d1) * f).denominator == 1 and (F(n2, d2) * f).denominator == 1:
                if best is None or f < best:
                    best = f
                break
    assert best == ans
    w = [F(gcd(d1, d2), n1 * n2 // gcd(n1, n2)), F(d1 * d2 // gcd(d1, d2), n1 * n2 // gcd(n1, n2)), F(d1 * d2, gcd(n1, n2)),
         F(gcd(d1, d2), gcd(n1, n2)), F(d1 * d2 // gcd(d1, d2))]
    ch, an = nmc(r, ans, w, lo=0)
    return dict(type="mc", prompt="두 분수 %s, %s의 어느 것에 곱하여도 그 결과가 자연수가 되는 가장 작은 기약분수는?" % (fs(F(n1, d1)), fs(F(n2, d2))),
                choices=ch, answer=an,
                why="분자는 %d, %d의 최소공배수 %d, 분모는 %d, %d의 최대공약수 %d: %s." % (d1, d2, ans.numerator, n1, n2, ans.denominator, plain(ans)),
                topic="최대공약수·최소공배수와 분수", level="상")


def _old_s13(r):
    while True:
        g = r.choice([6, 8, 9, 12, 14, 15, 16, 18, 20, 24])
        a, b = r.sample(range(2, 11), 2)
        if gcd(a, b) == 1 and g * max(a, b) <= 240:
            break
    W, H = g * a, g * b
    ans = a * b
    assert gcd(W, H) == g
    return dict(type="short", prompt="가로의 길이가 %d cm, 세로의 길이가 %d cm인 직사각형 모양의 벽에 크기가 같은 정사각형 모양의 타일을 빈틈없이 붙이려고 한다. 타일을 가능한 한 크게 할 때, 필요한 타일은 모두 몇 장인지 구하시오." % (W, H),
                answer=str(ans), accept=[str(ans), "%d장" % ans], unit="장",
                why="타일 한 변은 %d, %d의 최대공약수 %d cm. (%d ÷ %d) × (%d ÷ %d) = %d × %d = %d장." % (W, H, g, W, g, H, g, a, b, ans),
                topic="최대공약수의 활용", level="중")


def _old_s14(r):
    while True:
        a, b = r.sample(range(12, 61), 2)
        L = a * b // gcd(a, b)
        if 1 < gcd(a, b) < min(a, b) and L <= 400:
            break
    ra, rb = L // a, L // b
    brute = next(t for t in range(1, 1000) if (a * t) % b == 0)
    assert brute == ra
    prompt = ("톱니의 수가 각각 %d개, %d개인 두 톱니바퀴 A, B가 서로 맞물려 돌고 있다. 처음에 맞물렸던 두 톱니가 처음으로 다시 같은 위치에서 맞물리는 것은 "
              "톱니바퀴 A가 몇 바퀴 회전한 후인지 구하시오. (풀이 과정을 쓰시오.)") % (a, b)
    return dict(type="essay", prompt=prompt, answer="%d바퀴" % ra, h=48,
                model="맞물린 톱니의 수는 %d, %d의 공배수이어야 하고, 처음으로 다시 맞물리는 것은 최소공배수 %d개의 톱니가 맞물렸을 때이다. %d = %s, %d = %s이므로 최소공배수는 %s = %d. A는 %d ÷ %d = %d바퀴 회전한다."
                      % (a, b, L, a, fstr(fdict(a)), b, fstr(fdict(b)), fstr(fdict(L)), L, L, a, ra),
                keyPoints=["톱니 수의 최소공배수를 이용", "최소공배수 %d" % L, "%d바퀴" % ra],
                rubric=[{"text": "맞물린 톱니의 수가 %d, %d의 최소공배수임을 앎" % (a, b), "points": 2},
                        {"text": "최소공배수 %d을(를) 구함" % L, "points": 3}, {"text": "A의 회전 수 %d ÷ %d = %d바퀴" % (L, a, ra), "points": 3}],
                topic="최소공배수의 활용", level="중상")



if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, keep(_old_q9, q9), keep(_old_q10, q10), keep(_old_q11, q11), q12,
                               keep(_old_s13, s13), keep(_old_s14, s14), s15, s16)])
