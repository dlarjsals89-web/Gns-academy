# -*- coding: utf-8 -*-
"""중1-01 소인수분해 — ③ 응용·심화 (학교 시험형).
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더(전수 조사 등) 확인한다."""
import math, itertools
from fractions import Fraction as F
from gx import *

META = dict(unit="m1-prime", tag="중1-01", title="소인수분해", grade="중1")


# ───────── 단원 도우미
def isp(n): return n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
def fz(n):
    d = {}; p = 2
    while n > 1:
        while n % p == 0: d[p] = d.get(p, 0) + 1; n //= p
        p += 1
    return d
def fs(d):
    if isinstance(d, int): d = fz(d)
    return " × ".join(("%d^%d" % (p, e)) if e > 1 else str(p) for p, e in sorted(d.items()))
def val(d): return math.prod(p ** e for p, e in d.items())
def nd(n): return sum(1 for k in range(1, n + 1) if n % k == 0)          # 전수 조사
def ndf(n): return math.prod(e + 1 for e in fz(n).values())               # 공식
def lcm(*a):
    l = 1
    for x in a: l = l * x // math.gcd(l, x)
    return l
def bat(n): return int(str(n)[-1]) in (0, 1, 3, 6, 7, 8)                   # 받침이 있는가
def J(n, p):
    """수 뒤 조사: J(12, '은') → '12는'."""
    a = {"은": ("은", "는"), "이": ("이", "가"), "을": ("을", "를"), "과": ("과", "와")}
    if p == "로": return "%d%s" % (n, "으로" if int(str(n)[-1]) in (0, 3, 6) else "로")
    return "%d%s" % (n, a[p][0] if bat(n) else a[p][1])


def q1(r):   # 하 · 소수와 합성수 고르기
    k = r.randint(2, 4)
    ps = r.sample([2, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97], k)
    cs = r.sample([9, 15, 21, 27, 33, 39, 49, 51, 57, 63, 69, 77, 81, 87, 91, 93], 6 - k)
    nums = sorted(ps + cs + [1]); kind = r.choice(["소수", "합성수"])
    ans = sum(1 for n in nums if isp(n)) if kind == "소수" else sum(1 for n in nums if n > 1 and not isp(n))
    assert ans == (k if kind == "소수" else 6 - k)
    ws = [w for w in [ans + 1, ans - 1, ans + 2, ans - 2, ans + 3, ans - 3, ans + 4] if 0 <= w <= 7]
    return mc(r, 4, "하", "소수와 합성수", "다음 수 중에서 %s의 개수는?\n%s" % (kind, ",  ".join(map(str, nums))), ans, ws,
              "1은 소수도 합성수도 아니다. 소수: %s." % ", ".join(str(n) for n in nums if isp(n)))


def q2(r):   # 하 · 소인수분해
    while True:
        a, b, c = r.randint(2, 5), r.randint(1, 3), r.choice([5, 7, 11, 13]); N = 2 ** a * 3 ** b * c
        if N <= 1500 and a != b: break
    assert fz(N) == {2: a, 3: b, c: 1}
    ans = a + b + c
    return mc(r, 4, "하", "소인수분해", "%d을 소인수분해하면 2^a × 3^b × c일 때, a + b + c의 값은? (단, a, b는 자연수, c는 3보다 큰 소수)" % N if bat(N) else
              "%d를 소인수분해하면 2^a × 3^b × c일 때, a + b + c의 값은? (단, a, b는 자연수, c는 3보다 큰 소수)" % N, ans,
              [a + b + 1, a * b + c, 2 * a + 3 * b + c, ans + 1, ans - 1, ans + 2, ans - 2, ans + 3, ans + 4], "%d = %s." % (N, fs(N)))


def q3(r):   # 하 · 소인수
    while True:
        ps = sorted(r.sample([2, 3, 5, 7, 11, 13], 3)); es = [r.randint(1, 3) for _ in ps]; N = val(dict(zip(ps, es)))
        if 60 <= N <= 700 and max(es) > 1 and sum(p * e for p, e in zip(ps, es)) != sum(ps): break
    assert sorted(p for p in range(2, N + 1) if N % p == 0 and isp(p)) == ps
    if r.random() < .5:
        ans = sum(ps)
        return mc(r, 5, "하", "소인수", "%s의 모든 소인수의 합은?" % N, ans,
                  [sum(p * e for p, e in zip(ps, es)), ans + 1, ps[0] * ps[1] * ps[2], ans - ps[0], ans + 2, ans - 1, ans + 3, ans + 5], "%d = %s이므로 소인수는 %s." % (N, fs(N), ", ".join(map(str, ps))))
    ans = ps[-1] * ps[0]
    return mc(r, 5, "하", "소인수", "%s의 소인수 중에서 가장 큰 수와 가장 작은 수의 곱은?" % N, ans,
              [ps[-1], ps[-1] * ps[1], ps[-1] ** es[-1] * ps[0], ps[0] * ps[1], ans + ps[0], ps[-1] + ps[0], ans + 1, N // ps[0]], "%d = %s이므로 소인수는 %s." % (N, fs(N), ", ".join(map(str, ps))))


def q4(r):   # 중 · 약수의 개수
    if r.random() < .5:
        pool = ["2^6", "3^4", "2^4 × 3", "2^2 × 3^2", "2 × 3 × 5", "2^3 × 7", "3^2 × 5^2", "2^2 × 3 × 5", "2^5 × 3", "2 × 3^3", "5^3 × 7", "2^3 × 3^2", "3 × 5 × 7", "2^4 × 5^2", "2 × 7^2"]
        plain = [36, 48, 54, 60, 64, 72, 80, 81, 90, 96, 100, 108, 120, 125, 128]
        def cnt(s):
            if isinstance(s, int): return nd(s)
            v = 1
            for t in s.split(" × "): v *= int(t.split("^")[0]) ** (int(t.split("^")[1]) if "^" in t else 1)
            assert nd(v) == ndf(v); return nd(v)
        while True:
            ch = r.sample(pool, 3) + r.sample(plain, 2); cs = [cnt(c) for c in ch]
            if cs.count(max(cs)) == 1 and len(set(cs)) >= 4: break
        right = ch[cs.index(max(cs))]
        return mcfix(r, 5, "중", "약수의 개수", "다음 중 약수의 개수가 가장 많은 것은?", str(right), [str(c) for c in ch if c != right],
                     "약수의 개수는 차례로 " + ", ".join("%s → %d개" % (c, n) for c, n in zip(ch, cs)) + ".")
    while True:
        a, b, p = r.randint(2, 5), r.randint(1, 3), r.choice([5, 7, 11]); D = (a + 1) * (b + 1) * 2
        if a != b: break
    assert nd(2 ** a * 3 ** b * p) == D
    return mc(r, 5, "중", "약수의 개수", "2^a × 3^%s%d의 약수의 개수가 %d일 때, 자연수 a의 값은?" % ("%d × " % b if b > 1 else " × ", p, D) if b > 1 else
              "2^a × 3 × %d의 약수의 개수가 %d일 때, 자연수 a의 값은?" % (p, D), a,
              [a + 1, a - 1, a + 2, D // ((b + 1) * 2) + 2, a + 3, a + 4, a - 2 if a > 2 else 8], "(a + 1) × %d × 2 = %d에서 a + 1 = %d." % (b + 1, D, a + 1))


def q5(r):   # 중 · 약수 구하기
    a, b, p = r.randint(2, 4), r.randint(1, 3), r.choice([5, 7]); d = {2: a, 3: b, p: 1}; N = val(d)
    if r.random() < .5:
        divs = [k for k in range(2, N) if N % k == 0 and len(fz(k)) >= 2]
        while True:
            ts = r.sample(divs, 4)
            if any(p in fz(t) for t in ts) and any(fz(t).get(2, 0) == a for t in ts): break
        bad = r.choice([{2: a + 1, 3: 1}, {3: b + 1, p: 1}, {2: 1, p: 2}, {2: a, 3: b + 1}, {2: a + 1, p: 1}])
        assert N % val(bad) != 0 and all(N % t == 0 for t in ts)
        return mcfix(r, 5, "중", "소인수분해와 약수", "다음 중 %s의 약수가 아닌 것은?" % fs(d), fs(bad), [fs(t) for t in ts],
                     "약수는 각 소인수의 지수가 %s의 지수보다 크지 않아야 한다." % fs(d))
    kind = r.choice(["두 번째로 큰 수", "가장 큰 홀수"])
    D = sorted(k for k in range(1, N + 1) if N % k == 0)
    ans = D[-2] if kind[0] == "두" else max(k for k in D if k % 2)
    assert ans == (N // 2 if kind[0] == "두" else 3 ** b * p)
    return mc(r, 5, "중", "소인수분해와 약수", "%s의 약수 중에서 %s는?" % (fs(d), kind), ans,
              [N // 3, N // p, N // 4, 3 ** b * p * 2 if kind[0] == "가" else N - 1, 3 ** b, p, N // 6, 3 * p, N // 2], "%s." % ("가장 작은 소인수 2로 나눈 %s" % fs(N // 2) if kind[0] == "두" else "소인수 2를 모두 뺀 %s" % fs(3 ** b * p)))


def q6(r):   # 중 · 뜻 판별
    n = r.choice([10, 20, 30, 40, 50]); pc = sum(1 for k in range(1, n + 1) if isp(k)); assert pc == {10: 4, 20: 8, 30: 10, 40: 12, 50: 15}[n]
    co = r.choice([(8, 15), (9, 14), (15, 16), (21, 25), (14, 27), (10, 21)]); nco = r.choice([(21, 35), (15, 27), (33, 55), (39, 65), (21, 49), (27, 51)])
    assert math.gcd(*co) == 1 and math.gcd(*nco) > 1
    cp = r.choice([51, 57, 87, 91, 119, 133]); assert not isp(cp)
    pp = r.choice([53, 59, 61, 67, 71, 73, 79, 83, 89, 97]); assert isp(pp)
    T = [("a", "가장 작은 소수는 2이다."), ("b", "소수 중에서 짝수는 2뿐이다."), ("c", "%d 이하의 소수는 %d개이다." % (n, pc)), ("d", "모든 합성수는 약수가 3개 이상이다."),
         ("e", "1은 소수도 아니고 합성수도 아니다."), ("f", "%s %d는 서로소이다." % (J(co[0], "과"), co[1]) if not bat(co[1]) else "%s %d은 서로소이다." % (J(co[0], "과"), co[1])),
         ("g", "서로 다른 두 소수는 항상 서로소이다."), ("h", "%s 소수이다." % J(pp, "은")), ("i", "두 소수의 곱은 항상 합성수이다.")]
    Fs = [("a", "가장 작은 소수는 1이다."), ("b", "모든 소수는 홀수이다."), ("c", "%d 이하의 소수는 %d개이다." % (n, pc + r.choice([-1, 1]))), ("d", "모든 자연수는 약수가 2개 이상이다."),
          ("e", "자연수는 소수와 합성수로만 이루어져 있다."), ("f", "%s %d는 서로소이다." % (J(nco[0], "과"), nco[1]) if not bat(nco[1]) else "%s %d은 서로소이다." % (J(nco[0], "과"), nco[1])),
          ("g", "서로소인 두 자연수는 모두 소수이다."), ("h", "%s 소수이다." % J(cp, "은")), ("i", "두 소수의 합은 항상 짝수이다."), ("j", "서로 다른 두 홀수는 항상 서로소이다.")]
    if r.random() < .5:
        k, right = r.choice(T); ws = r.sample([s for kk, s in Fs if kk != k], 4)
        return mcfix(r, 5, "중", "소수·합성수·서로소의 뜻", "다음 설명 중 옳은 것은?", right, ws, "1은 소수가 아니고, 2는 짝수인 소수이다. 서로소는 최대공약수가 1인 두 수이다.")
    k, right = r.choice(Fs); ws = r.sample([s for kk, s in T if kk != k], 4)
    return mcfix(r, 5, "중", "소수·합성수·서로소의 뜻", "다음 중 옳지 않은 것은?", right, ws, "1은 소수가 아니고, 2는 짝수인 소수이다. 서로소는 최대공약수가 1인 두 수이다.")


def q7(r):   # 중 · 공약수·공배수
    if r.random() < .5:
        while True:
            a, b, c, d = r.randint(1, 4), r.randint(1, 3), r.randint(1, 4), r.randint(1, 3)
            if a != c and b != d and (min(a, c), min(b, d)) != (1, 1): break
        A, B = 2 ** a * 3 ** b * 5, 2 ** c * 3 ** d * 7; g = math.gcd(A, B); ans = (min(a, c) + 1) * (min(b, d) + 1)
        assert ans == sum(1 for k in range(1, g + 1) if A % k == 0 and B % k == 0)
        return mc(r, 5, "중", "공약수의 개수", "두 수 %s, %s의 공약수의 개수는?" % (fs(A), fs(B)), ans,
                  [min(a, c) * min(b, d), (max(a, c) + 1) * (max(b, d) + 1), min(a, c) + min(b, d), ans + 2, ans - 1, ans + 1, ans + 4, ans * 2, ans + 3],
                  "최대공약수는 %s이므로 공약수는 %d × %d = %d(개)." % (fs(g), min(a, c) + 1, min(b, d) + 1, ans))
    A, B = r.choice([(12, 18), (8, 12), (12, 20), (15, 20), (18, 24), (16, 24), (18, 30), (20, 30), (24, 36), (12, 16), (9, 12), (10, 15), (14, 21), (24, 32), (18, 27), (20, 25)])
    L = lcm(A, B); ans = sum(1 for k in range(100, 1000) if k % A == 0 and k % B == 0); assert ans == 999 // L - 99 // L
    return mc(r, 5, "중", "공배수의 개수", "두 수 %d, %d의 공배수 중에서 세 자리 자연수의 개수는?" % (A, B), ans,
              [999 // L, 999 // (A * B) - 99 // (A * B), ans + 1, ans - 1, 999 // L + 1, ans + 2, ans - 2, ans + 3, ans - 3], "공배수는 최소공배수 %d의 배수이다. %d - %d = %d(개)." % (L, 999 // L, 99 // L, ans))


def q8(r):   # 중 · 보기 합답형
    while True:
        a, b, p = r.randint(1, 4), r.randint(1, 3), r.choice([5, 7]); N = 2 ** a * 3 ** b * p
        if 100 <= N <= 1000 and a != b: break
    D = nd(N); assert D == (a + 1) * (b + 1) * 2
    odd = sum(1 for k in range(1, N + 1) if N % k == 0 and k % 2); assert odd == (b + 1) * 2
    x = (2 if a % 2 else 1) * (3 if b % 2 else 1) * p; assert math.isqrt(N * x) ** 2 == N * x
    k1 = r.choice([q for q in [49, 55, 77, 91, 121, 143, 65, 35] if math.gcd(q, N) == 1]); k2 = r.choice([q for q in [35, 49, 55, 65, 77, 91, 85, 119] if math.gcd(q, N) > 1])
    wrongfs = fs({2: a + 1, 3: b, p: 1}) if r.random() < .5 else "%s × %d" % (" × ".join(["2"] * 0 + ["%d^%d" % (4, a // 2)] if a % 2 == 0 and a > 0 else ["2^%d" % a] if a > 1 else ["2"]), 3 ** b * p)
    pool = [("fs", "소인수분해하면 %s이다." % fs(N), True), ("fs", "소인수분해하면 %s이다." % fs({2: a, 3: b + 1, p: 1}), False),
            ("pf", "소인수는 2, 3, %d이다." % p, True), ("pf", "소인수는 1, 2, 3, %d이다." % p, False),
            ("nd", "약수의 개수는 %d이다." % D, True), ("nd", "약수의 개수는 %d이다." % (a * b if a * b not in (D, 1) else D + 2), False),
            ("co", "%s 서로소이다." % J(k1, "과"), True), ("co", "%s 서로소이다." % J(k2, "과"), False),
            ("sq", "%s 곱하면 어떤 자연수의 제곱이 된다." % J(x, "을"), True), ("sq", "%s 곱하면 어떤 자연수의 제곱이 된다." % J(x * 2 if a % 2 == 0 else x // 2, "을"), False),
            ("od", "약수 중에서 홀수는 %d개이다." % odd, True), ("od", "약수 중에서 홀수는 %d개이다." % (b + 1), False)]
    for kind, s, t in pool:
        if kind == "sq":
            v = int(s.split("을")[0].split("를")[0]); assert (math.isqrt(N * v) ** 2 == N * v) == t
    while True:
        st = r.sample(pool, 4)
        if 1 <= sum(t for _, _, t in st) <= 3 and len({k for k, _, _ in st}) == 4: break
    return bogi(r, 5, "중", "소인수분해 종합", "자연수 %d에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % N, [(s, t) for _, s, t in st],
                "%d = %s. 약수 %d개, 홀수인 약수 %d개, 제곱수가 되려면 곱할 가장 작은 수는 %d." % (N, fs(N), D, odd, x))


def q9(r):   # 중상 · 최대공약수·최소공배수와 지수
    while True:
        p, c = r.sample([5, 7, 11], 2); e1, e2 = r.randint(1, 4), r.randint(1, 4); a, b = r.randint(1, 5), r.randint(1, 5)
        if a != e1 and b != e2: break
    A = {2: a, 3: e2, p: 1}; B = {2: e1, 3: b, c: 1}; g = math.gcd(val(A), val(B)); l = lcm(val(A), val(B))
    sol = [(x, y, z) for x in range(1, 8) for y in range(1, 8) for z in (5, 7, 11, 13)
           if math.gcd(2 ** x * 3 ** e2 * p, 2 ** e1 * 3 ** y * z) == g and lcm(2 ** x * 3 ** e2 * p, 2 ** e1 * 3 ** y * z) == l]
    assert sol == [(a, b, c)]
    ans = a + b + c
    f = lambda e, v: ("%d^%s" % (v, e)) if e != 1 else str(v)
    return mc(r, 6, "중상", "최대공약수와 최소공배수", "두 수 2^a × %s × %d, %s × 3^b × c의 최대공약수가 %s, 최소공배수가 %s일 때, a + b + c의 값은? (단, a, b는 자연수, c는 소수)" % (f(e2, 3), p, f(e1, 2), fs(g), fs(l)), ans,
              [e1 + b + c, a + e2 + c, a + b + p, e1 + e2 + c, ans + 1, ans - 1, ans + 2, ans - 2, ans + 3],
              "최대공약수는 지수가 작은 쪽, 최소공배수는 지수가 큰 쪽이다. a = %d, b = %d, c = %d." % (a, b, c))


def q10(r):  # 중상 · 최대공약수·최소공배수의 활용 (도형)
    kind = r.choice(["종이", "벽돌", "나무"])
    if kind == "종이":
        while True:
            g = r.choice([6, 8, 12, 15, 18]); x, y = r.randint(3, 8), r.randint(2, 7)
            if x > y and math.gcd(x, y) == 1: break
        a, b = g * x, g * y; ans = x * y; assert math.gcd(a, b) == g and a * b == ans * g * g
        return mc(r, 6, "중상", "최대공약수의 활용", "가로의 길이가 %d cm, 세로의 길이가 %d cm인 직사각형 모양의 종이를 남는 부분 없이 크기가 같은 정사각형 모양으로 자르려고 한다. 가능한 한 큰 정사각형으로 자를 때, 만들어지는 정사각형의 개수는?" % (a, b), ans,
                  [x + y, g, 2 * (x + y), ans + x, ans - y, ans + y, ans * 2, ans + 1, ans - 1], "정사각형의 한 변의 길이는 최대공약수 %d cm. %d × %d = %d(개)." % (g, x, y, ans))
    if kind == "벽돌":
        while True:
            a, b, c = sorted(r.sample(range(2, 16), 3), reverse=True); L = lcm(a, b, c); ans = (L // a) * (L // b) * (L // c)
            if L <= 120 and 20 <= ans <= 400 and L not in (a, b, c) and L != a * b * c: break
        assert ans * a * b * c == L ** 3
        return mc(r, 6, "중상", "최소공배수의 활용", "가로의 길이, 세로의 길이, 높이가 각각 %d cm, %d cm, %d cm인 직육면체 모양의 벽돌을 같은 방향으로 빈틈없이 쌓아서 가능한 한 작은 정육면체를 만들려고 한다. 이때 필요한 벽돌의 개수는?" % (a, b, c), ans,
                  [L // a + L // b + L // c, L, (L // a) * (L // b), ans + L // a, ans * 2, ans // 2, ans + L // c, ans - L // b, ans + 6],
                  "정육면체의 한 모서리의 길이는 최소공배수 %d cm. %d × %d × %d = %d(개)." % (L, L // a, L // b, L // c, ans))
    while True:
        g = r.choice([6, 8, 12, 14, 16, 18]); x, y = r.randint(3, 9), r.randint(2, 8)
        if x > y and math.gcd(x, y) == 1: break
    a, b = g * x, g * y; ans = 2 * (x + y); assert ans * g == 2 * (a + b)
    return mc(r, 6, "중상", "최대공약수의 활용", "가로의 길이가 %d m, 세로의 길이가 %d m인 직사각형 모양의 땅의 둘레에 일정한 간격으로 나무를 심으려고 한다. 네 모퉁이에는 반드시 나무를 심고 나무의 수를 가능한 한 적게 할 때, 필요한 나무는 모두 몇 그루인가?" % (a, b), ans,
              [ans + 4, ans - 4, x + y, x * y, ans + 2, ans - 2, g, 2 * (x + y + 2) + 2, ans + 6], "간격은 최대공약수 %d m. 둘레 %d m ÷ %d m = %d(그루)." % (g, 2 * (a + b), g, ans))


def q11(r):  # 상 · 나머지 조건
    kind = r.choice(["A", "B", "C"])
    if kind == "A":
        while True:
            g = r.choice([8, 9, 12, 14, 15, 16, 18, 21, 24]); x, y = r.randint(3, 9), r.randint(3, 9); r1, r2 = r.randint(2, 7), r.randint(2, 7)
            if math.gcd(x, y) == 1 and x != y and r1 != r2 and max(r1, r2) < g // 2: break
        A, B = g * x + r1, g * y + r2
        best = max(n for n in range(1, max(A, B) + 1) if A % n == r1 and B % n == r2); assert best == g
        ds = [d for d in range(max(r1, r2) + 1, g) if g % d == 0]
        return mc(r, 6, "상", "나머지와 최대공약수", "어떤 자연수로 %s 나누면 나머지가 %d이고, %s 나누면 나머지가 %d이다. 이러한 자연수 중에서 가장 큰 수는?" % (J(A, "을"), r1, J(B, "을"), r2), g,
                  ds[-1:] + [math.gcd(A, B) if math.gcd(A, B) > 1 else g + 1, g + r1, g - 1, g + 2, g - 2, g + 3, g + 4, g * 2], "%d - %d = %d, %d - %d = %d의 최대공약수 %d." % (A, r1, A - r1, B, r2, B - r2, g))
    while True:
        ns = sorted(r.sample([4, 5, 6, 8, 9, 10, 12, 15, 16, 18], 3)); L = lcm(*ns)
        if 30 <= L <= 180 and L not in ns and L != ns[0] * ns[1] * ns[2]: break
    if kind == "B":
        rm = r.randint(1, ns[0] - 1); ans = next(n for n in range(100, 1000) if all(n % k == rm for k in ns)); assert (ans - rm) % L == 0 and ans - L < 100
        return mc(r, 6, "상", "나머지와 최소공배수", "%d, %d, %d의 어느 수로 나누어도 나머지가 %d인 자연수 중에서 가장 작은 세 자리 자연수는?" % (ns[0], ns[1], ns[2], rm), ans,
                  [ans - rm, ans + L, L + rm if L + rm != ans else ans - L, ans + rm, ans - rm + L, ans + 1, ans - 1, ans + 2 * L], "최소공배수 %d의 배수보다 %d 큰 수 중 가장 작은 세 자리 수." % (L, rm))
    d = r.randint(1, ns[0] - 2); ans = next(n for n in range(1, 10 ** 4) if all(n % k == k - d for k in ns)); assert ans == L - d
    return mc(r, 6, "상", "나머지와 최소공배수", "%s 나누면 %d이 남고, %s 나누면 %d가 남고, %s 나누면 %d이 남는 자연수 중에서 가장 작은 수는?" % (J(ns[0], "로"), ns[0] - d, J(ns[1], "로"), ns[1] - d, J(ns[2], "로"), ns[2] - d) if False else
              "%s 나누면 나머지가 %d, %s 나누면 나머지가 %d, %s 나누면 나머지가 %d인 자연수 중에서 가장 작은 수는?" % (J(ns[0], "로"), ns[0] - d, J(ns[1], "로"), ns[1] - d, J(ns[2], "로"), ns[2] - d), ans,
              [L + d, L, L - 1 if d != 1 else L + 1, 2 * L - d, ans + ns[0], ans - ns[0], ans + 2, L + ns[0] - d], "어느 수로 나누어도 %d가 모자라므로 최소공배수 %d보다 %d 작은 수." % (d, L, d) if not bat(d) else "어느 수로 나누어도 %d이 모자라므로 최소공배수 %d보다 %d 작은 수." % (d, L, d))


def q12(r):  # 상 · 최대공약수와 최소공배수의 관계
    if r.random() < .5:
        while True:
            g = r.choice([4, 6, 8, 12, 15, 18]); x, y = r.randint(2, 7), r.randint(3, 9)
            if x < y and math.gcd(x, y) == 1: break
        l = g * x * y; s = g * (x + y)
        sol = [(A, B) for A in range(g, l + 1, g) for B in range(A + g, l + 1, g) if math.gcd(A, B) == g and lcm(A, B) == l and A + B == s]
        assert sol == [(g * x, g * y)]
        ans = g * (y - x)
        return mc(r, 6, "상", "최대공약수와 최소공배수의 관계", "두 자연수 A, B의 최대공약수가 %d, 최소공배수가 %d이고 A + B = %d일 때, B - A의 값은? (단, A < B)" % (g, l, s), ans,
                  [y - x, ans + g, ans - g if ans > g else ans + 3 * g, l // g - s // g if l // g - s // g > 0 else ans + 5, ans + 2 * g, g * y, g * x, ans + 2, ans * 2],
                  "A = %da, B = %db (a, b는 서로소)라 하면 ab = %d, a + b = %d이므로 a = %d, b = %d." % (g, g, x * y, x + y, x, y))
    g = r.choice([4, 6, 8, 9, 12, 15]); m = r.choice([30, 42, 60, 66, 70, 84, 90, 78])
    pairs = sorted({(min(A, B), max(A, B)) for A in range(g, g * m + 1, g) for B in range(g, g * m + 1, g) if math.gcd(A, B) == g and lcm(A, B) == g * m})
    sums = sorted(A + B for A, B in pairs); ans = sums[0]
    cop = [(x, m // x) for x in range(1, m + 1) if m % x == 0 and x < m // x and math.gcd(x, m // x) == 1]; assert ans == g * min(x + y for x, y in cop) and len(pairs) == len(cop)
    return mc(r, 6, "상", "최대공약수와 최소공배수의 관계", "두 자연수 A, B의 최대공약수가 %d, 최소공배수가 %d일 때, A + B의 값 중에서 가장 작은 값은?" % (g, g * m), ans,
              sums[1:3] + [ans // g, g + g * m, ans + g, ans - g, ans + 2 * g, ans - 2 * g], "A = %da, B = %db (a, b는 서로소), ab = %d. a + b가 가장 작은 경우는 %d + %d." % (g, g, m, min(cop, key=sum)[0], min(cop, key=sum)[1]))


def s1(r):   # 중 · 단답
    if r.random() < .5:
        while True:
            n1, n2 = r.sample([6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 25, 27, 28], 2); d1, d2 = r.sample([5, 7, 9, 11, 13, 15, 25, 35, 49], 2)
            if math.gcd(n1, d1) == 1 and math.gcd(n2, d2) == 1 and math.gcd(n1, n2) > 1 and lcm(d1, d2) != d1 * d2 or (math.gcd(n1, d1) == 1 and math.gcd(n2, d2) == 1 and math.gcd(n1, n2) > 2): break
        ans = F(lcm(d1, d2), math.gcd(n1, n2))
        if ans.denominator == 1: return s1(r)
        assert (ans * F(n1, d1)).denominator == 1 and (ans * F(n2, d2)).denominator == 1
        assert all(not ((F(p, q) * F(n1, d1)).denominator == 1 and (F(p, q) * F(n2, d2)).denominator == 1) or F(p, q) >= ans for q in range(1, 40) for p in range(1, int(ans * q) + 2))
        return short(6, "중", "분수를 자연수로 만들기", "두 분수 [[%d/%d]], [[%d/%d]]의 어느 것에 곱하여도 그 결과가 자연수가 되는 분수 중에서 가장 작은 기약분수를 구하시오." % (n1, d1, n2, d2),
                     num(ans), "분자는 %d, %d의 최소공배수 %d, 분모는 %d, %d의 최대공약수 %d." % (d1, d2, lcm(d1, d2), n1, n2, math.gcd(n1, n2)), accept=["%d/%d" % (ans.numerator, ans.denominator)])
    while True:
        g = r.choice([12, 18, 20, 24, 28, 30, 36, 40, 45, 48]); x, y = r.sample([2, 3, 4, 5, 7], 2)
        if math.gcd(x, y) == 1: break
    A, B = g * x, g * y; ans = sum(1 for n in range(1, A + 1) if A % n == 0 and B % n == 0); assert ans == ndf(g)
    return short(6, "중", "공약수의 개수", "두 분수 [[%d/n]], [[%d/n]]이 모두 자연수가 되도록 하는 자연수 n의 개수를 구하시오." % (A, B), "%d" % ans,
                 "n은 %d, %d의 공약수. 최대공약수 %d = %s의 약수는 %d개." % (A, B, g, fs(g), ans), accept=["%d개" % ans], unit="개")


def s2(r):   # 중상 · 서술: 제곱수 만들기
    while True:
        ps = sorted(r.sample([2, 3, 5, 7], 3)); es = [r.randint(1, 4) for _ in ps]; N = val(dict(zip(ps, es)))
        odd = [p for p, e in zip(ps, es) if e % 2]
        if 100 <= N <= 1200 and 1 <= len(odd) <= 2 and max(es) >= 2: break
    a = math.prod(odd)
    if r.random() < .5:
        b = math.isqrt(N * a); assert b * b == N * a and all(math.isqrt(N * k) ** 2 != N * k for k in range(1, a))
        return essay(8, "중상", "제곱인 수 만들기", "%d에 자연수 a를 곱하여 어떤 자연수 b의 제곱이 되게 하려고 한다. 이를 만족시키는 가장 작은 자연수 a와 그때의 b에 대하여 a + b의 값을 구하시오. (풀이 과정을 쓰시오.)" % N,
                     "%d" % (a + b), [("%d = %s" % (N, fs(N)), 3), ("a = %d" % a, 2), ("b = %d" % b, 2), ("a + b = %d" % (a + b), 1)],
                     "%d = %s.\n지수가 모두 짝수가 되어야 하므로 가장 작은 a = %s = %d.\n이때 %d × %d = %d = %d^2이므로 b = %d.\n따라서 a + b = %d." % (N, fs(N), " × ".join(map(str, odd)), a, N, a, N * a, b, b, a + b), lines=40)
    b = math.isqrt(N // a); assert b * b * a == N and all(N % k or math.isqrt(N // k) ** 2 != N // k for k in range(1, a))
    if b == 1: return s2(r)
    return essay(8, "중상", "제곱인 수 만들기", "%s 자연수 a로 나누어 어떤 자연수 b의 제곱이 되게 하려고 한다. 이를 만족시키는 가장 작은 자연수 a와 그때의 b에 대하여 a + b의 값을 구하시오. (풀이 과정을 쓰시오.)" % J(N, "을"),
                 "%d" % (a + b), [("%d = %s" % (N, fs(N)), 3), ("a = %d" % a, 2), ("b = %d" % b, 2), ("a + b = %d" % (a + b), 1)],
                 "%d = %s.\n지수가 모두 짝수가 되어야 하므로 가장 작은 a = %s = %d.\n이때 %d ÷ %d = %d = %d^2이므로 b = %d.\n따라서 a + b = %d." % (N, fs(N), " × ".join(map(str, odd)), a, N, a, N // a, b, b, a + b), lines=40)


def s3(r):   # 상 · 서술: 최소공배수의 활용 (주기)
    if r.random() < .5:
        a, b, c = r.choice([(12, 15, 20), (10, 12, 15), (15, 18, 30), (8, 12, 30), (10, 24, 40), (9, 15, 18), (20, 24, 30), (12, 20, 30), (18, 20, 45), (12, 45, 60), (10, 15, 18), (15, 20, 24), (9, 12, 18), (16, 20, 40)])
        L = lcm(a, b, c); st = r.choice([6, 7]); end = r.choice([1, 2, 3, 4]) + 12; T = (end - st) * 60
        cnt = sum(1 for t in range(0, T + 1) if t % a == 0 and t % b == 0 and t % c == 0); assert cnt == T // L + 1
        h, m = divmod(st * 60 + L, 60); tm = "오전 %d시%s" % (h, " %d분" % m if m else "") if h < 12 else "오후 %d시%s" % (h - 12 or 12, " %d분" % m if m else "")
        return essay(10, "상", "최소공배수의 활용", "어느 터미널에서 세 노선 A, B, C의 버스가 각각 %d분, %d분, %d분 간격으로 출발한다. 오전 %d시에 세 노선의 버스가 동시에 출발하였을 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 오전 %d시 이후 처음으로 다시 세 노선의 버스가 동시에 출발하는 시각을 구하시오.\n(2) 오전 %d시부터 오후 %d시까지 세 노선의 버스가 동시에 출발하는 횟수를 구하시오. (단, 오전 %d시와 오후 %d시에 출발하는 것도 포함한다.)" % (a, b, c, st, st, st, end - 12, st, end - 12),
                     "(1) %s  (2) %d번" % (tm, cnt), [("%d, %d, %d의 최소공배수 %d을 구함" % (a, b, c, L), 4), ("(1) %s" % tm, 2), ("오전 %d시부터 오후 %d시까지는 %d분임을 구함" % (st, end - 12, T), 2), ("(2) %d번" % cnt, 2)],
                     "%d, %d, %d의 최소공배수는 %d이므로 %d분마다 동시에 출발한다.\n(1) 오전 %d시에서 %d분 후인 %s.\n(2) 오전 %d시부터 오후 %d시까지는 %d분이고 %d ÷ %d의 몫은 %d이므로, 처음 출발을 포함하여 %d + 1 = %d(번)." % (a, b, c, L, L, st, L, tm, st, end - 12, T, T, L, T // L, T // L, cnt), lines=40)
    while True:
        on1, off1, on2, off2 = r.randint(3, 12), r.randint(2, 8), r.randint(3, 12), r.randint(2, 8); p1, p2 = on1 + off1, on2 + off2; L = lcm(p1, p2); M = r.choice([5, 6, 8, 10])
        if p1 != p2 and L not in (p1, p2) and L != p1 * p2 and 30 <= L <= 180 and (M * 60) % L != 0: break
    cnt = sum(1 for t in range(1, M * 60 + 1) if t % p1 == 0 and t % p2 == 0); assert cnt == M * 60 // L
    return essay(10, "상", "최소공배수의 활용", "전구 A는 %d초 동안 켜져 있다가 %d초 동안 꺼지고, 전구 B는 %d초 동안 켜져 있다가 %d초 동안 꺼지는 것을 각각 반복한다. 꺼져 있던 두 전구가 동시에 켜진 순간부터 생각할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 두 전구가 처음으로 다시 동시에 켜지는 것은 몇 초 후인지 구하시오.\n(2) 처음 %d분 동안 두 전구가 다시 동시에 켜지는 것은 모두 몇 번인지 구하시오. (단, 맨 처음 켜진 것은 세지 않는다.)" % (on1, off1, on2, off2, M),
                 "(1) %d초 후  (2) %d번" % (L, cnt), [("A는 %d초마다, B는 %d초마다 켜짐을 밝힘" % (p1, p2), 3), ("(1) 최소공배수 %d초 후" % L, 3), ("%d분 = %d초" % (M, M * 60), 1), ("(2) %d번" % cnt, 3)],
                 "A는 %d + %d = %d(초)마다, B는 %d + %d = %d(초)마다 켜진다.\n(1) %d, %d의 최소공배수는 %d이므로 %d초 후.\n(2) %d분은 %d초이고 %d ÷ %d의 몫은 %d이므로 %d번." % (on1, off1, p1, on2, off2, p2, p1, p2, L, L, M, M * 60, M * 60, L, cnt, cnt), lines=40)


def _mparts(k, lo=2):
    """k 를 lo 이상의 수의 곱으로 쓰는 방법(큰 수부터)."""
    out = [[k]] if k >= lo else []
    for d in range(lo, int(k ** .5) + 1):
        if k % d == 0: out += [p + [d] for p in _mparts(k // d, d)]
    return out


def s4(r):   # 최상 · 서술: 약수의 개수가 정해진 자연수 (경우 나누기)
    k, M = r.choice([(6, 30), (6, 40), (6, 50), (8, 50), (8, 60), (8, 70), (9, 200), (9, 250), (9, 300), (10, 100), (10, 120), (10, 170), (10, 200), (6, 60), (8, 80), (12, 80), (12, 100)])
    forms = sorted([sorted([f - 1 for f in p], reverse=True) for p in _mparts(k)], key=lambda e: (len(e), [-x for x in e]))
    fstr = lambda es: " × ".join(("%s^%d" % (v, e)) if e > 1 else v for v, e in zip("abc", es))
    lst = [n for n in range(1, M + 1) if nd(n) == k]; small = next(n for n in range(1, 10 ** 5) if nd(n) == k)
    assert all(sorted(fz(n).values(), reverse=True) in forms for n in lst) and 3 <= len(lst) <= 9 and lst[0] == small
    mins = [val(dict(zip([2, 3, 5], es))) for es in forms]; assert min(mins) == small
    return essay(14, "최상", "약수의 개수가 정해진 자연수", "약수의 개수가 %d인 자연수에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이러한 자연수를 소인수분해한 꼴을 모두 구하시오. (단, a, b, c는 서로 다른 소수이고, 거듭제곱을 사용하여 나타낸다.)\n(2) 이러한 자연수 중에서 가장 작은 수를 구하시오.\n(3) %d 이하의 자연수 중에서 이러한 수는 모두 몇 개인지 구하시오." % (k, M),
                 "(1) %s  (2) %d  (3) %d개" % (", ".join(fstr(e) for e in forms), small, len(lst)),
                 [("(1) %d을 1보다 큰 자연수의 곱으로 나타내어 꼴 %s을 모두 구함" % (k, ", ".join(fstr(e) for e in forms)), 5), ("(2) 꼴마다 가장 작은 수를 비교하여 %d" % small, 4), ("(3) %s의 %d개" % (", ".join(map(str, lst)), len(lst)), 5)],
                 "(1) 약수의 개수는 (지수 + 1)의 곱이다. %d = %s이므로 %s.\n(2) 꼴마다 가장 작은 수는 차례로 %s이므로 가장 작은 수는 %d.\n(3) %d 이하에서 찾으면 %s의 %d개." % (k, " = ".join(" × ".join(map(str, p)) for p in sorted(_mparts(k), key=len)), ", ".join(fstr(e) for e in forms), ", ".join(map(str, mins)), small, M, ", ".join(map(str, lst)), len(lst)), lines=50)


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
    return spread_answers(r, items)
