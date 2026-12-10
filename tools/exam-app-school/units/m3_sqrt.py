# -*- coding: utf-8 -*-
"""중3-01 제곱근과 실수 — ③ 응용·심화 (학교 시험형).
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더 다른 방법으로 확인한다."""
from fractions import Fraction as F
from decimal import Decimal, getcontext
import math
from gx import *

getcontext().prec = 40
META = dict(unit="m3-sqrt", tag="중3-01", title="제곱근과 실수", grade="중3")
SQF = [2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19, 21, 22, 23]


def sqf(n):
    """n = s^2 × m (m 은 제곱인수가 없는 수) → (s, m)"""
    s, m, d = 1, n, 2
    while d * d <= m:
        while m % (d * d) == 0: m //= d * d; s *= d
        d += 1
    return s, m


def rt(c, n, first=True):
    """항 c√n (c 는 유리수). n 은 간단히 한다."""
    s, m = sqf(n); c = F(c) * s
    if m == 1: return coef(c, "", first)
    a = abs(c)
    body = (("" if a == 1 else str(a.numerator)) + "√{%d}" % m) if a.denominator == 1 else "[[%s√{%d}/%d]]" % ("" if a.numerator == 1 else a.numerator, m, a.denominator)
    if first: return ("-" if c < 0 else "") + body
    return ("- " if c < 0 else "+ ") + body


def sd(q, c, n):
    """q + c√n 의 화면 표기"""
    s, m = sqf(n)
    if c == 0 or m == 1: return num(F(q) + F(c) * s)
    if q == 0: return rt(c, n)
    return num(q) + " " + rt(c, n, False)


def fv(q, c, n): return float(q) + float(c) * math.sqrt(n)
def is_sq(x):
    x = F(x); return x >= 0 and math.isqrt(x.numerator) ** 2 == x.numerator and math.isqrt(x.denominator) ** 2 == x.denominator


def q1(r):   # 하 · 제곱근의 뜻
    k, m, j = r.randint(2, 9), r.randint(2, 9), r.choice([2, 3])
    roots = lambda N: {math.isqrt(N), -math.isqrt(N)} if N > 0 else ({0} if N == 0 else set())
    # (묶음 이름, 문장, 문장이 말하는 값의 집합, 실제 값의 집합)
    S = [("a", "%d의 제곱근은 ±%d이다." % (k * k, k), {k, -k}, roots(k * k)), ("a", "%d의 제곱근은 %d이다." % (k * k, k), {k}, roots(k * k)),
         ("b", "제곱근 %d의 값은 %d이다." % (m * m, m), {m}, {math.isqrt(m * m)}), ("b", "제곱근 %d의 값은 ±%d이다." % (m * m, m), {m, -m}, {math.isqrt(m * m)}),
         ("c", "(-%d)^2의 제곱근은 ±%d이다." % (m, m), {m, -m}, roots((-m) ** 2)), ("c", "(-%d)^2의 제곱근은 -%d이다." % (m, m), {-m}, roots((-m) ** 2)),
         ("d", "√{%d}의 제곱근은 ±%d이다." % (j ** 4, j), {j, -j}, roots(math.isqrt(j ** 4))), ("d", "√{%d}의 제곱근은 ±%d이다." % (j ** 4, j * j), {j * j, -j * j}, roots(math.isqrt(j ** 4))),
         ("e", "0의 제곱근은 0 하나뿐이다.", {0}, roots(0)), ("e", "0의 제곱근은 없다.", set(), roots(0)),
         ("f", "-%d의 제곱근은 없다." % (k * k), set(), roots(-k * k)), ("f", "-%d의 제곱근은 -%d이다." % (k * k, k), {-k}, roots(-k * k)),
         ("g", "√{(-%d)^2}의 값은 %d이다." % (k, k), {k}, {math.isqrt((-k) ** 2)}), ("g", "√{(-%d)^2}의 값은 -%d이다." % (k, k), {-k}, {math.isqrt((-k) ** 2)}),
         ("h", "%d의 음의 제곱근은 -%d이다." % (m * m, m), {-m}, {-math.isqrt(m * m)}), ("h", "%d의 음의 제곱근은 -√{%d}이다." % (m, m), {-math.sqrt(m)}, {-math.sqrt(m)})]
    S = [(g, t, a == b) for g, t, a, b in S]
    want_true = r.random() < .5
    while True:
        one = r.choice([s for s in S if s[2] == want_true]); rest = r.sample([s for s in S if s[2] != want_true], 4)
        if len({s[0] for s in [one] + rest}) == 5: break
    assert one[2] == want_true and all(s[2] != want_true for s in rest)
    return mcfix(r, 4, "하", "제곱근의 뜻", "다음 설명 중 옳은 것은?" if want_true else "다음 중 옳지 않은 것은?", one[1], [s[1] for s in rest],
                 "양수 a의 제곱근은 ±√{a} 두 개이고, '제곱근 a'는 양의 제곱근 √{a} 하나이다. 음수의 제곱근은 없다.")


def q2(r):   # 하 · 제곱근의 성질
    a, b, d = r.sample(range(2, 10), 3); c = r.choice([4, 9, 16, 25, 36, 49, 64, 81])
    T = [("√{(-%d)^2}" % a, a, math.sqrt((-a) ** 2)), ("(-√{%d})^2" % b, b, (-math.sqrt(b)) ** 2), ("-√{%d^2}" % d, -d, -math.sqrt(d ** 2)),
         ("√{%d}" % c, math.isqrt(c), math.sqrt(c)), ("-(√{%d})^2" % d, -d, -(math.sqrt(d)) ** 2), ("-√{(-%d)^2}" % a, -a, -math.sqrt((-a) ** 2)), ("(√{%d})^2" % b, b, math.sqrt(b) ** 2)]
    while True:
        ts = r.sample(T, 3)
        if len({abs(t[1]) for t in ts}) == 3 and any("(-" in t[0] for t in ts): break
    expr = ts[0][0] + "".join((" - " + t[0][1:]) if t[0].startswith("-") else (" + " + t[0]) for t in ts[1:])
    ans = sum(t[1] for t in ts); assert abs(ans - sum(t[2] for t in ts)) < 1e-9
    v = [t[1] for t in ts]
    return mc(r, 4, "하", "제곱근의 성질", "%s 을 계산하면?" % expr, ans,
              [ans - 2 * v[0], ans - 2 * v[1], ans - 2 * v[2], -ans if ans else 1, sum(abs(x) for x in v), ans + 1, ans - 1, ans + 2, ans - 3, ans + 4],
              "차례로 %s 이므로 합은 %d." % (", ".join(num(x) for x in v), ans))


def q3(r):   # 하 · 무리수 찾기
    pool = []
    for n in r.sample(range(2, 60), 6): pool.append(("√{%d}" % n, F(n)))
    for p, q in r.sample([(4, 9), (9, 16), (1, 4), (25, 4), (2, 9), (3, 4), (5, 9), (16, 25), (8, 25), (1, 2), (49, 36), (7, 16)], 4): pool.append(("√{[[%d/%d]]}" % (p, q), F(p, q)))
    for d in r.sample(["0.01", "0.04", "0.09", "0.1", "0.4", "0.9", "1.6", "2.5", "0.16", "0.25", "0.49", "1.44", "1.21", "2.25", "6.4", "4.9", "0.36", "3.6"], 5): pool.append(("√{%s}" % d, F(d)))
    for n in r.sample([4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144], 3): pool.append(("-√{%d}" % n, F(n)))
    while True:
        its = r.sample(pool, 5); cnt = sum(not is_sq(x) for _, x in its) + 1          # π 를 하나 넣는다
        txt = [t for t, _ in its]
        if 2 <= cnt <= 4 and sum(1 for t in txt if "." in t) >= 1 and sum(1 for t in txt if "[[" in t) >= 1 and sum(1 for _, x in its if not is_sq(x)) >= 1: break
    for _, x in its: assert is_sq(x) == (abs(math.sqrt(x) * 60 - round(math.sqrt(float(x)) * 60)) < 1e-9 and abs(round(math.sqrt(float(x)) * 60) ** 2 - x * 3600) < 1e-6)
    txt.insert(r.randint(0, 5), "π")
    irr = [t for t, x in its if not is_sq(x)] + ["π"]
    return mc(r, 5, "하", "유리수와 무리수", "다음 수 중에서 무리수의 개수는?", cnt, [1, 2, 3, 4, 5, 6], "무리수는 %s 의 %d개이다. 근호 안의 수가 어떤 유리수의 제곱이면 유리수이다." % (", ".join(irr), cnt),
              box={"title": None, "lines": [",   ".join(txt)]})


def q4(r):   # 중 · 근호가 있는 식의 변형
    if r.random() < .5:
        while True:
            i, j = r.randint(1, 5), r.randint(1, 3); n = 2 ** i * 3 ** j
            if (i, j) != (1, 1) and n <= 220: break
        assert abs(math.sqrt(2) ** i * math.sqrt(3) ** j - math.sqrt(n)) < 1e-9
        e = lambda i, j: ("a" if i == 1 else "a^(%d)" % i) + ("b" if j == 1 else "b^(%d)" % j)
        alt = [(j, i), (i + 1, j), (i, j + 1), (i - 1, j), (i, j - 1), (i + 1, j + 1), (i + 2, j), (i - 1, j + 1), (i + 1, j - 1)]
        wr = [e(x, y) for x, y in alt if x >= 1 and y >= 1 and (x, y) != (i, j)] + ["%dab" % (2 if i > 1 else 3), "%da^(2)b" % 3]
        return mc(r, 5, "중", "근호가 있는 식의 변형", "√{2} = a, √{3} = b라 할 때, √{%d}을 a, b를 사용하여 나타내면?" % n, e(i, j), wr,
                  "%d = 2^%d × 3^%d 이므로 √{%d} = (√{2})^%d × (√{3})^%d." % (n, i, j, n, i, j))
    s, m = r.randint(2, 7), r.choice([2, 3, 5, 6, 7]); k, m2 = r.randint(2, 5), r.choice([2, 3, 5, 6, 7]); N = s * s * m; b = k * k * m2
    assert sqf(N) == (s, m) and abs(k * math.sqrt(m2) - math.sqrt(b)) < 1e-9
    return mc(r, 5, "중", "근호가 있는 식의 변형", "√{%d} = a√{%d}, %d√{%d} = √{b}일 때, 자연수 a, b에 대하여 a + b의 값은?" % (N, m, k, m2), s + b,
              [s * s + b, s + k * m2, N // m + b, s + k * k + m2, s + b + m, s + b - 1, s + b + 2, s * b, s + b - 3, s + b + 5], "√{%d} = %d√{%d}, %d√{%d} = √{%d}." % (N, s, m, k, m2, b))


def q5(r):   # 중 · 분모의 유리화와 계산
    while True:
        u, s = r.sample([2, 3, 5], 2); p, q, t = r.choice([1, 2]), r.choice([1, 2, 3]), r.randint(1, 5); m = s * t; a = q * u; b = p * u - t
        if b != 0: break
    A, B = p * p * u * s, q * q * u
    assert abs(math.sqrt(u) * (math.sqrt(A) + math.sqrt(B)) - m / math.sqrt(s) - (a + b * math.sqrt(s))) < 1e-9
    kind = r.choice(["a + b", "a - b", "ab"]); ans = {"a + b": a + b, "a - b": a - b, "ab": a * b}[kind]
    b2 = p * u - m; b3 = p * u + t
    alt = lambda x, y: {"a + b": x + y, "a - b": x - y, "ab": x * y}[kind]
    return mc(r, 5, "중", "분모의 유리화와 식의 계산", "√{%d}(√{%d} + √{%d}) - [[%d/√{%d}]] = a + b√{%d}일 때, 유리수 a, b에 대하여 %s의 값은?" % (u, A, B, m, s, s, kind), ans,
              [alt(a, b2), alt(a, b3), alt(q, b), alt(a, p * u), ans + 1, ans - 1, ans + 2, ans - 2, ans + 3, ans - 4],
              "√{%d} + √{%d} - %s = %s 이므로 a = %d, b = %d." % (u * A, u * B, rt(t, s), sd(a, b, s), a, b))


def q6(r):   # 중 · 실수의 대소 관계
    D = lambda q, c, n: Decimal(q) + Decimal(c) * Decimal(n).sqrt()
    def pair(kind):
        if kind == 0:
            k = r.randint(2, 7); n = k * k + r.choice([-3, -2, -1, 1, 2, 3]); return str(k), "√{%d}" % n, D(k, 0, 1), D(0, 1, n)
        if kind == 1:
            while True:
                k, n, j, m = r.randint(2, 5), r.choice([2, 3, 5, 6, 7]), r.randint(2, 5), r.choice([2, 3, 5, 6, 7])
                if (k, n) != (j, m) and k != j and n != m and abs(k * k * n - j * j * m) <= 12: break
            return "%d√{%d}" % (k, n), "%d√{%d}" % (j, m), D(0, k, n), D(0, j, m)
        if kind == 2:
            k = r.randint(4, 8); j = r.randint(1, k - 2); n = (k - j) ** 2 + r.choice([-2, -1, 1, 2, 3]); return "%d - √{%d}" % (k, n), str(j), D(k, -1, n), D(j, 0, 1)
        if kind == 3:
            a = r.choice([2, 3, 5, 6, 7]); c = r.randint(2, 4); b = c * c + r.choice([-2, -1, 1, 2]); return "√{%d} + √{%d}" % (a, b), "√{%d} + %d" % (a, c), D(0, 1, a) + D(0, 1, b), D(c, 1, a)
        if kind == 4:
            k = r.randint(2, 6); n = k * k + r.choice([-2, -1, 1, 2]); return "-√{%d}" % n, "-%d" % k, D(0, -1, n), D(-k, 0, 1)
        k = r.randint(3, 8); n, m = r.sample([2, 3, 5, 6, 7, 8], 2); return "%d - √{%d}" % (k, n), "%d - √{%d}" % (k, m), D(k, -1, n), D(k, -1, m)
    want_true = r.random() < .5; kinds = r.sample(range(6), 5); out = []
    for i, kd in enumerate(kinds):
        L, R, lv, rv = pair(kd); assert abs(lv - rv) > Decimal("0.001")
        truth = (i == 0) == want_true                      # 첫 문장만 정답 쪽
        op = "<" if (lv < rv) == truth else ">"
        assert ((float(lv) < float(rv)) if op == "<" else (float(lv) > float(rv))) == truth
        out.append("%s %s %s" % (L, op, R))
    return mcfix(r, 5, "중", "실수의 대소 관계", "다음 중 두 실수의 대소 관계가 옳은 것은?" if want_true else "다음 중 두 실수의 대소 관계가 옳지 않은 것은?", out[0], out[1:],
                 "두 수의 차의 부호를 조사하거나, 양수끼리는 제곱하여 비교한다. 음수는 절댓값이 큰 수가 작다.")


def q7(r):   # 중 · 정수 부분과 소수 부분
    while True:
        n = r.choice([2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19]); k = r.randint(1, 7); sg = r.choice([1, -1]); f = math.isqrt(n)
        ip = k + f if sg == 1 else k - f - 1
        if ip >= 1: break
    assert ip == math.floor(k + sg * math.sqrt(n)) and 0 < k + sg * math.sqrt(n) - ip < 1
    bq, bc = k - ip, sg                                    # 소수 부분 = bq + bc√n
    kind = r.choice(["a - b", "2a + b", "a - 2b"]); ca, cb = {"a - b": (1, -1), "2a + b": (2, 1), "a - 2b": (1, -2)}[kind]
    val = lambda a, q, c: sd(ca * a + cb * q, cb * c, n)
    ans = val(ip, bq, bc); assert abs(ca * ip + cb * (k + sg * math.sqrt(n) - ip) - fv(ca * ip + cb * bq, cb * bc, n)) < 1e-9
    wr = [val(ip + 1, k - ip - 1, sg), val(ip - 1, k - ip + 1, sg), val(ip, bq, -bc), val(ip, -bq, bc), val(ip, k, sg), val(ip + 1, bq, bc), val(ip, bq + 1, bc), val(ip + 2, bq, bc), val(ip, bq - 2, bc)]
    return mc(r, 5, "중", "무리수의 정수 부분과 소수 부분", "%d %s √{%d}의 정수 부분을 a, 소수 부분을 b라 할 때, %s의 값은?" % (k, "+" if sg == 1 else "-", n, kind), ans, wr,
              "%d < √{%d} < %d 이므로 a = %d, b = %s." % (f, n, f + 1, ip, sd(bq, bc, n)))


def q8(r):   # 중 · 보기 합답형 (실수의 성질)
    a = r.randint(2, 12); b = a + r.randint(8, 40); cnt = sum(1 for z in range(1, 12) if a < z * z < b); c = cnt + r.choice([0, 0, 1, -1])
    n = r.choice([7, 11, 13, 19, 23, 29, 31, 41, 53]); f = math.isqrt(n); g = f + r.choice([0, 0, 1, -1])
    pool = [("순환하지 않는 무한소수는 모두 무리수이다.", True), ("무한소수는 모두 무리수이다.", False), ("근호를 사용하여 나타낸 수는 모두 무리수이다.", False),
            ("유리수이면서 동시에 무리수인 수는 없다.", True), ("서로 다른 두 유리수 사이에는 무수히 많은 무리수가 있다.", True), ("수직선은 유리수에 대응하는 점만으로 완전히 메울 수 있다.", False),
            ("두 무리수의 합은 항상 무리수이다.", False), ("두 무리수의 곱은 항상 무리수이다.", False), ("모든 실수는 수직선 위의 한 점에 대응한다.", True), ("실수 중에서 유리수가 아닌 수는 모두 무리수이다.", True),
            ("√{%d}과 √{%d} 사이에 있는 정수는 %d개이다." % (a, b, c), c == cnt and c >= 0), ("√{%d}은 %d보다 크고 %d보다 작다." % (n, g, g + 1), g * g < n < (g + 1) ** 2)]
    assert cnt == len([z for z in range(1, 100) if math.sqrt(a) < z < math.sqrt(b)])
    while True:
        st = r.sample(pool, 4)
        if 1 <= sum(t for _, t in st) <= 3 and sum(1 for s, _ in st if "√" in s and "근호" not in s) >= 1 and all(c >= 0 for _ in [0]): break
    return bogi(r, 5, "중", "실수의 성질", "다음 <보기>에서 옳은 것만을 있는 대로 고른 것은?", st, "√{2} + (-√{2}) = 0, √{2} × √{2} = 2 처럼 무리수끼리 더하거나 곱해 유리수가 될 수 있다. √{4} = 2 는 유리수이다.")


def q9(r):   # 중상 · 근호 안이 제곱수가 되는 조건
    kind = r.choice("ABC")
    if kind == "A":
        while True:
            N = 2 ** r.randint(0, 4) * 3 ** r.randint(0, 3) * 5 ** r.randint(0, 2) * 7 ** r.randint(0, 1); s, m = sqf(N)
            if 40 <= N <= 700 and 2 <= m <= 9 and s > 1: break
        ok = [x for x in range(10, 100) if math.isqrt(N * x) ** 2 == N * x]; ans = ok[0]
        t = next(t for t in range(1, 10) if m * t * t >= 10); assert ans == m * t * t
        return mc(r, 6, "중상", "제곱근이 자연수가 될 조건", "√{%dx}가 자연수가 되도록 하는 두 자리 자연수 x 중에서 가장 작은 수는?" % N, ans,
                  [m * (t + 1) ** 2, m * 10 if m * 10 != ans else 11, s * m if 10 <= s * m < 100 else ans + m, ans + 1, ans + 2, ans - 2 if ans > 12 else ans + 6, ans + 4, ans + 5, ans + 8, ans + 9],
                  "%d = %d^2 × %d 이므로 x = %d × (자연수)^2 꼴이다. %s 중 가장 작은 두 자리 수는 %d." % (N, s, m, m, ", ".join(str(m * i * i) for i in range(1, t + 2)), ans))
    if kind == "B":
        K = r.randint(20, 90); xs = [x for x in range(1, K) if K - x > 0 and math.isqrt(K - x) ** 2 == K - x]; cnt = len(xs)
        assert cnt == math.isqrt(K - 1)
        if r.random() < .5:
            return mc(r, 6, "중상", "제곱근이 자연수가 될 조건", "√{%d - x}가 자연수가 되도록 하는 자연수 x의 개수는?" % K, cnt, [cnt + 1, cnt - 1, cnt + 2, cnt - 2 if cnt > 2 else cnt + 3, cnt + 4, cnt + 5, K % 7 + 11],
                      "%d - x = 1, 4, 9, …, %d 일 때이므로 %d개." % (K, cnt * cnt, cnt))
        ans = min(xs) + max(xs); assert ans == (K - cnt * cnt) + (K - 1)
        return mc(r, 6, "중상", "제곱근이 자연수가 될 조건", "√{%d - x}가 자연수가 되도록 하는 자연수 x 중에서 가장 큰 수와 가장 작은 수의 합은?" % K, ans,
                  [K + (K - cnt * cnt), ans - 1, ans + 1, 2 * K - (cnt + 1) ** 2 - 1, ans + 3, ans - 4, ans + 6, ans - 7, ans + 9],
                  "가장 큰 수는 %d - 1 = %d, 가장 작은 수는 %d - %d = %d." % (K, K - 1, K, cnt * cnt, K - cnt * cnt))
    while True:
        N = 2 ** r.randint(1, 5) * 3 ** r.randint(0, 3) * 5 ** r.randint(0, 2); xs = [x for x in range(1, N + 1) if N % x == 0 and math.isqrt(N // x) ** 2 == N // x]
        if 50 <= N <= 800 and 3 <= len(xs) <= 6 and sqf(N)[1] > 1: break
    s, m = sqf(N); assert len(xs) == len([d for d in range(1, s + 1) if s % d == 0]) and min(xs) == m
    return mc(r, 6, "중상", "제곱근이 자연수가 될 조건", "√{[[%d/x]]}가 자연수가 되도록 하는 자연수 x의 개수는?" % N, len(xs),
              [len(xs) + 1, len(xs) - 1, len(xs) + 2, len(xs) - 2 if len(xs) > 2 else len(xs) + 3, len(xs) + 4, len(xs) + 5, 12, 1],
              "%d = %d^2 × %d 이므로 [[%d/x]]는 %d의 약수의 제곱이어야 한다. x = %s 의 %d개." % (N, s, m, N, s, ", ".join(map(str, xs)), len(xs)))


def q10(r):  # 중상 · √(A^2) 꼴 간단히 하기
    if r.random() < .5:
        while True:
            p, q = sorted(r.sample(range(-6, 8), 2)); c1, c2 = r.choice([1, 2, 3]), r.choice([1, -1, 2, -2])
            if q - p >= 2 and p != 0 and q != 0 and (c1, c2) != (1, 1): break
        A, B = c1 - c2, -c1 * p + c2 * q
        for x in [p + F(1, 3), F(p + q, 2), q - F(1, 7)]: assert abs(c1 * abs(float(x - p)) + c2 * abs(float(x - q)) - float(A * x + B)) < 1e-9
        sq = lambda c, k, first: ("" if first else (" + " if c > 0 else " - ")) + ("-" if (first and c < 0) else "") + ("" if abs(c) == 1 else str(abs(c))) + "√{(%s)^2}" % lin(1, -k)
        return mc(r, 6, "중상", "제곱근의 성질과 식의 계산", "%d < x < %d일 때, %s%s 을 간단히 하면?" % (p, q, sq(c1, p, True), sq(c2, q, False)), lin(A, B),
                  [lin(c1 + c2, -c1 * p - c2 * q), lin(-A, -B), lin(c1 - c2, -c1 * p - c2 * q) if c1 != c2 else lin(2, B), lin(c1 + c2, -c1 * p + c2 * q), lin(-c1 - c2, c1 * p + c2 * q), lin(A, -B), lin(A + 1, B), lin(A, B + 2)],
                  "x %s > 0, x %s < 0 이므로 %s." % (coef(-p, ""), coef(-q, ""), lin(A, B)))
    sa = r.choice([1, -1]); sb = -sa; k, m = r.choice([2, 3, 4]), r.choice([2, 3, 5]); e3 = r.choice([1, -1]); e2 = r.choice([1, -1])
    ca, cb = k * sa + e3 * sa, e2 * m * sb - e3 * sa          # |ka| + e2|mb| + e3|a - b|, a - b 의 부호는 sa
    for av, bv in [(1.3 * sa, 0.7 * sb), (0.2 * sa, 4.1 * sb)]: assert abs(abs(k * av) + e2 * abs(m * bv) + e3 * abs(av - bv) - (ca * av + cb * bv)) < 1e-9
    ex = lambda x, y: (coef(x, "a", True) + (" " + coef(y, "b") if y else "")) if x else (coef(y, "b", True) if y else "0")
    return mc(r, 6, "중상", "제곱근의 성질과 식의 계산", "a %s 0, b %s 0일 때, √{(%da)^2} %s √{(%db)^2} %s √{(a - b)^2} 을 간단히 하면?" % ("><"[sa < 0], "><"[sb < 0], k, "+" if e2 > 0 else "-", m, "+" if e3 > 0 else "-"), ex(ca, cb),
              [ex(k + e3, e2 * m - e3), ex(-ca, -cb), ex(ca, -cb), ex(k * sa - e3 * sa, e2 * m * sb + e3 * sa), ex(k * sa, e2 * m * sb), ex(ca, cb + 2 * e3 * sa), ex(-ca, cb), ex(ca + 2, cb), ex(k, m)],
              "%da %s 0, %db %s 0, a - b %s 0 이므로 절댓값 기호를 풀 듯이 부호를 정한다." % (k, "><"[sa < 0], m, "><"[sb < 0], "><"[sa < 0]))


def q11(r):  # 상 · 도형과 근호 계산
    if r.random() < .5:
        while True:
            w, d, h = r.randint(1, 4), r.randint(1, 4), r.randint(1, 5); m1, m2, m3 = r.choice([2, 3, 5, 6]), r.choice([2, 3, 5, 6]), r.choice([2, 3, 5, 7])
            vs, vm = sqf(m1 * m2 * m3); V = w * d * h * vs
            if vm > 1 and m3 > 1 and m1 != m2 and V <= 400 and sqf(m1 * m2)[1] != m3: break
        assert abs(w * math.sqrt(m1) * d * math.sqrt(m2) * h * math.sqrt(m3) - V * math.sqrt(vm)) < 1e-9
        ws, wm = sqf(m1 * m2)
        wr = [rt(h, m1), rt(h, m2), rt(F(V, w * d), vm), rt(F(V, w * d * ws), vm), rt(h + 1, m3), rt(F(h, 2), m3), rt(2 * h, m3), rt(h, m3 * m1), rt(F(h, 3), m3), rt(h + 2, m3)]
        return mc(r, 6, "상", "근호를 포함한 식의 활용", "밑면의 가로의 길이가 √{%d} cm, 세로의 길이가 √{%d} cm인 직육면체의 부피가 %s cm^3일 때, 이 직육면체의 높이는?" % (w * w * m1, d * d * m2, rt(V, vm)),
                  rt(h, m3) + " cm", [x + " cm" for x in wr], "(높이) = %s ÷ (√{%d} × √{%d}) = %s ÷ %s = %s." % (rt(V, vm), w * w * m1, d * d * m2, rt(V, vm), rt(w * d, m1 * m2), rt(h, m3)))
    while True:
        m, k = r.sample([2, 3, 5, 6, 7], 2); u, v, h = r.randint(1, 4), r.randint(2, 6), r.randint(1, 4); S = F((u + v) * h, 2)
        if u < v and sqf(m * k)[1] > 1: break
    assert abs((u * math.sqrt(m) + v * math.sqrt(m)) * h * math.sqrt(k) / 2 - float(S) * math.sqrt(m * k)) < 1e-9
    wr = [rt(2 * S, m * k), rt(F(u * v * h, 2), m * k) if u * v != u + v else rt(S + 1, m * k), rt(S, m), rt(S, k), rt(S / 2, m * k), rt(S + 2, m * k), rt(u * h, m * k) if u * h != S else rt(S + 3, m * k), rt(S * 3, m * k), rt(v * h, m * k) if v * h != S else rt(S + 5, m * k)]
    return mc(r, 6, "상", "근호를 포함한 식의 활용", "윗변의 길이가 √{%d} cm, 아랫변의 길이가 √{%d} cm, 높이가 √{%d} cm인 사다리꼴의 넓이는?" % (u * u * m, v * v * m, h * h * k), rt(S, m * k) + " cm^2", [x + " cm^2" for x in wr],
              "[[1/2]] × (%s + %s) × %s = %s." % (rt(u, m), rt(v, m), rt(h, k), rt(S, m * k)))


def q12(r):  # 상 · 유리수가 될 조건
    while True:
        s = r.choice([2, 3, 5]); p, w = r.choice([2, 3]), r.choice([2, 3]); u, v = r.randint(1, 5), r.randint(1, 9) * r.choice([1, -1]); a = F(-v, p)
        val = -a * u - s * w
        if a.denominator in (1, 2) and val != 0 and val != a: break
    for av in [a, a + 1]:
        e = float(av) * (math.sqrt(s * p * p) - u) + math.sqrt(s) * (v - math.sqrt(s * w * w))
        assert (abs(e - float(val)) < 1e-9) == (av == a)
    ask = r.choice(["val", "sum"]); ans = val if ask == "val" else a + val
    alt = lambda x, y: y if ask == "val" else x + y
    return mc(r, 6, "상", "식의 값이 유리수가 될 조건", "유리수 a에 대하여 a(√{%d} - %d) + √{%d}(%d - √{%d}) 의 값이 유리수 k가 될 때, %s의 값은?" % (s * p * p, u, s, v, s * w * w, "k" if ask == "val" else "a + k"), ans,
              [alt(-a, a * u - s * w), alt(a, -a * u + s * w), alt(a, -s * w), alt(F(-v), v * u - s * w), alt(a, val + 1), alt(a, val - 1), alt(a, val + 2), alt(a, val - 3), alt(a, val + 4)],
              "식을 정리하면 (%s) + (%s)√{%d}. 유리수가 되려면 %s = 0, a = %s, k = %s." % (lin(-u, -s * w, "a"), lin(p, v, "a"), s, lin(p, v, "a"), num(a), num(val)))


def s1(r):   # 중 · 단답: 조건을 모두 만족시키는 자연수
    while True:
        k = r.randint(2, 8); c = r.choice([2, 3, 5, 6, 7]); ok = [n for n in range(k * k + 1, (k + 1) ** 2) if math.isqrt(c * n) ** 2 == c * n]
        if len(ok) == 1: break
    n = ok[0]; assert k < math.sqrt(n) < k + 1 and sqf(n)[1] == c
    return short(6, "중", "조건을 만족시키는 자연수", "다음 조건을 모두 만족시키는 자연수 n의 값을 구하시오.", n, "%d < n < %d 이고 n = %d × (자연수)^2 꼴이므로 n = %d." % (k * k, (k + 1) ** 2, c, n),
                 box={"title": "조건", "lines": ["(가) %d < √{n} < %d" % (k, k + 1), "(나) √{%dn}은 자연수이다." % c]}, accept=["n = %d" % n])


def fig_numline(p, m, n):
    """모눈 위의 기울어진 정사각형 A(p,0) B(p+m,n) C(p+m-n,n+m) D(p-n,m) 과 수직선, 중심 A 인 원의 호."""
    L = math.hypot(m, n); x0 = math.floor(p - L) - 1; x1 = math.ceil(p + L) + 1; top = m + n + 1; u = 13
    W = (x1 - x0) * u + 24; H = top * u + 34
    X = lambda x: 12 + (x - x0) * u; Y = lambda y: 8 + (top - y) * u
    b = []
    for i in range(x0, x1 + 1): b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width=".5"/>' % (X(i), Y(0), X(i), Y(top)))
    for j in range(0, top + 1): b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width=".5"/>' % (X(x0), Y(j), X(x1), Y(j)))
    b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1.2" marker-end="url(#ar)"/>' % (X(x0) - 6, Y(0), X(x1) + 8, Y(0)))
    for i in range(x0, x1 + 1):
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111"/>' % (X(i), Y(0) - 2.5, X(i), Y(0) + 2.5))
        if abs(i - (p - L)) > .45 and abs(i - (p + L)) > .45: b.append('<text x="%.1f" y="%.1f" font-size="8.5" text-anchor="middle">%s</text>' % (X(i), Y(0) + 12, ("−%d" % -i) if i < 0 else i))
    A, B, C, Dd = (p, 0), (p + m, n), (p + m - n, n + m), (p - n, m)
    b.append('<polygon points="%s" fill="#ddd" fill-opacity=".7" stroke="#111" stroke-width="1.3"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in (A, B, C, Dd)))
    R = L * u
    b.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f" fill="none" stroke="#111" stroke-width=".9" stroke-dasharray="3 2"/>' % (X(B[0]), Y(B[1]), R, R, X(p + L), Y(0)))
    b.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f" fill="none" stroke="#111" stroke-width=".9" stroke-dasharray="3 2"/>' % (X(Dd[0]), Y(Dd[1]), R, R, X(p - L), Y(0)))
    for (x, y), lab, dx, dy in ((B, "B", 7, 2), (C, "C", 0, -5), (Dd, "D", -7, 2)): b.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (X(x) + dx, Y(y) + dy, lab))
    b.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">A</text>' % (X(p) - 6, Y(0) - 4))
    for x, lab in ((p - L, "P"), (p + L, "Q")):
        b.append('<circle cx="%.1f" cy="%.1f" r="1.8" fill="#111"/><text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (X(x), Y(0), X(x), Y(0) + 22, lab))
    b.append('<circle cx="%.1f" cy="%.1f" r="1.8" fill="#111"/>' % (X(p), Y(0)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%smm" height="%smm" role="img" font-family="serif"><defs><marker id="ar" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0L6,3L0,6z" fill="#111"/></marker></defs>%s</svg>'
            % (W, H, round(W * .3, 1), round(H * .3, 1), "".join(b)))


def s2(r):   # 중상 · 서술: 수직선 위의 무리수 (그림)
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]); p = r.randint(-2, 3); S = m * m + n * n
    pts = [(p, 0), (p + m, n), (p + m - n, n + m), (p - n, m)]
    area = abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))) / 2
    assert area == S and (m + n) ** 2 - 4 * F(m * n, 2) == S
    P, Q = sd(p, -1, S), sd(p, 1, S)
    return essay(8, "중상", "무리수를 수직선 위에 나타내기",
                 "다음 그림은 한 눈금의 길이가 1인 모눈종이 위에 수직선과 정사각형 ABCD를 그린 것이다. 점 A를 중심으로 하고 선분 AB를 반지름으로 하는 원이 수직선과 만나는 두 점을 왼쪽부터 차례로 P, Q라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 정사각형 ABCD의 넓이와 한 변의 길이를 구하시오.\n(2) 두 점 P, Q에 대응하는 수를 각각 구하시오.",
                 "(1) 넓이 %d, 한 변의 길이 √{%d}  (2) P: %s, Q: %s" % (S, S, P, Q),
                 [("정사각형의 넓이 %d" % S, 3), ("한 변의 길이 √{%d}" % S, 1), ("P에 대응하는 수 %s" % P, 2), ("Q에 대응하는 수 %s" % Q, 2)],
                 "한 변이 %d인 정사각형에서 직각삼각형 4개를 빼면 %d - 4 × [[1/2]] × %d × %d = %d.\n넓이가 %d이므로 한 변의 길이는 √{%d}.\n점 A에 대응하는 수가 %d이고 AP = AQ = √{%d} 이므로 P: %s, Q: %s." % (m + n, (m + n) ** 2, m, n, S, S, S, p, S, P, Q),
                 fig=fig_numline(p, m, n), lines=34)


def s3(r):   # 상 · 서술: 정사각형 타일을 이어 붙인 도형의 둘레 (그림)
    while True:
        m = r.choice([2, 3, 5, 6, 7]); a, b, c = sorted(r.sample(range(1, 7), 3))
        if c * c * m <= 200 and a + b >= c - 1: break
    xs = [0, a, a + b, a + b + c]
    poly = [(0, 0), (xs[3], 0), (xs[3], c), (xs[2], c), (xs[2], b), (xs[1], b), (xs[1], a), (0, a)]
    per = sum(abs(poly[i][0] - poly[(i + 1) % 8][0]) + abs(poly[i][1] - poly[(i + 1) % 8][1]) for i in range(8))
    assert per == 2 * (a + b + c) + 2 * c
    pts = {"_%d" % i: p for i, p in enumerate(poly)}; pts.update({"_a": (xs[1], 0), "_b": (xs[2], 0)})
    fig = fig_poly(pts, labels="".join([]) or [["_%d" % i for i in range(8)]], segs=[("_a", "_6"), ("_b", "_4")], size=(170, 96))
    A = [a * a * m, b * b * m, c * c * m]
    return essay(10, "상", "근호를 포함한 식의 활용 (도형의 둘레)",
                 "넓이가 각각 %d cm^2, %d cm^2, %d cm^2인 정사각형 모양의 타일 세 장을 다음 그림과 같이 한 변이 일직선 위에 놓이도록 이어 붙였다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 세 타일의 한 변의 길이를 각각 a√{b} 꼴로 나타내시오. (단, b는 가장 작은 자연수)\n(2) 이어 붙여 만든 도형의 둘레의 길이를 구하시오." % tuple(A),
                 "(1) %s cm, %s cm, %s cm  (2) %s cm" % (rt(a, m), rt(b, m), rt(c, m), rt(per, m)),
                 [("세 변의 길이 %s, %s, %s" % (rt(a, m), rt(b, m), rt(c, m)), 3), ("둘레가 가로 %s 의 2배와 세로 %s 의 2배의 합임을 밝힘" % (rt(a + b + c, m), rt(c, m)), 4), ("둘레 %s cm" % rt(per, m), 3)],
                 "한 변의 길이는 √{%d} = %s, √{%d} = %s, √{%d} = %s (cm).\n도형의 둘레는 가로가 %s, 세로가 %s 인 직사각형의 둘레와 같다.\n2 × (%s + %s) = %s (cm)." % (A[0], rt(a, m), A[1], rt(b, m), A[2], rt(c, m), rt(a + b + c, m), rt(c, m), rt(a + b + c, m), rt(c, m), rt(per, m)),
                 fig=fig, lines=40)


def s4(r):   # 최상 · 서술: √x 이하의 가장 큰 자연수 (규칙 찾기)
    Nf = lambda x: math.isqrt(x)
    k = r.randint(3, 7)
    while True:
        j = r.randint(3, 6); n = j * j + r.randint(1, 2 * j - 1)
        if j != k: break
    S = sum(Nf(x) for x in range(1, n + 1)); cnt = len([x for x in range(1, 200) if Nf(x) == k]); assert cnt == 2 * k + 1
    full = sum(i * (2 * i + 1) for i in range(1, j)); assert S == full + j * (n - j * j + 1) and sum(Nf(x) for x in range(1, n)) < S < sum(Nf(x) for x in range(1, n + 2))
    return essay(14, "최상", "제곱근과 규칙 찾기",
                 "자연수 x에 대하여 √{x} 이하의 자연수 중에서 가장 큰 수를 N(x)라 하자. 예를 들어 N(5) = 2, N(9) = 3이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) N(x) = %d 을 만족시키는 자연수 x의 개수를 구하시오.\n(2) N(1) + N(2) + N(3) + … + N(n) = %d 을 만족시키는 자연수 n의 값을 구하시오." % (k, S),
                 "(1) %d개  (2) n = %d" % (cnt, n),
                 [("%d ≤ √{x} < %d, 즉 %d ≤ x < %d 임을 밝힘" % (k, k + 1, k * k, (k + 1) ** 2), 3), ("(1) %d개" % cnt, 2), ("N(x) = k 인 x가 (2k + 1)개임을 이용해 N(1)부터 N(%d)까지의 합 %d 를 구함" % (j * j - 1, full), 5), ("남은 %d 를 %d 로 나누어 n = %d" % (S - full, j, n), 4)],
                 "(1) %d ≤ √{x} < %d 에서 %d ≤ x < %d 이므로 %d - %d = %d (개).\n(2) N(x) = k 인 x는 (2k + 1)개이므로 N(x) = 1, 2, …, %d 인 x에 대한 합은 %s = %d.\n%d - %d = %d = %d × %d 이므로 N(x) = %d 인 x를 %d개 더 더한 것이다.\nn = %d + %d - 1 = %d." % (k, k + 1, k * k, (k + 1) ** 2, (k + 1) ** 2, k * k, cnt, j - 1, " + ".join("%d × %d" % (i, 2 * i + 1) for i in range(1, j)), full, S, full, S - full, j, n - j * j + 1, j, n - j * j + 1, j * j, n - j * j + 1, n),
                 lines=50)


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
    return spread_answers(r, items)
