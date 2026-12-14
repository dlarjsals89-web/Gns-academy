#!/usr/bin/env python3
"""대수-06 수열의 합과 수학적 귀납법 (s-seqsum) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 16).
표기: ∑_{k=1}^{n} (인쇄 화면이 위아래로 쌓아 그림), 아래첨자 a_{k}, 분수 [[a/b]], 루트 √{ }."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None, keep_order=False):
    """mc() 앞에서 정답 위치가 한쪽(늘 ②, 늘 ④ 등)으로 몰리지 않게 정답보다 작은/큰 오답 수를 고르게 맞춘다.
    오답은 주어진 후보(학생 실수)를 먼저 쓰고, 모자라면 정답 근처 값으로 채운다. 최종 검사는 common.mc() 가 한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    cands = []
    for w in wrong:
        if isinstance(w, (int, F)) and ok(w) and w not in cands:
            cands.append(int(w) if isinstance(w, F) and w.denominator == 1 else w)
    step = F(1, F(ans).denominator) if isinstance(ans, F) and F(ans).denominator > 1 else 1
    pos = r.randint(1, 5)
    for _ in range(5):
        below = [w for w in cands if w < ans][:pos - 1]
        above = [w for w in cands if w > ans][:5 - pos]
        k = 1
        while len(below) < pos - 1 and k < 60:
            c = ans - k * step
            if ok(c) and c not in below and c not in cands:
                below.append(c)
            k += 1
        k = 1
        while len(above) < 5 - pos and k < 60:
            c = ans + k * step
            if ok(c) and c not in above and c not in cands:
                above.append(c)
            k += 1
        if len(below) == pos - 1 and len(above) == 5 - pos:
            return mc(r, ans, below + above, fmt=fmt, lo=lo, hi=hi)
        pos = pos + 1 if len(below) < pos - 1 else pos - 1
    return mc(r, ans, wrong, fmt=fmt, lo=lo, hi=hi)

META = dict(unit="s-seqsum", tag="대수-06", title="수열의 합과 수학적 귀납법", grade="대수")



def a_(i, s="a"):
    return "%s_{%s}" % (s, str(i).replace("-", "−"))


def SIG(hi, v="k", lo=1):
    return "∑_{%s=%s}^{%s}" % (v, lo, hi)


def sgn(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def poly(cs, x="n"):
    """[A, B, C] → An^2 + Bn + C 표기 (Fraction 허용)"""
    deg = len(cs) - 1
    out = []
    for i, c in enumerate(cs):
        c = F(c); e = deg - i
        if c == 0:
            continue
        mag = abs(c)
        if e == 0:
            body = plain(mag)
        else:
            co = "" if mag == 1 else ("[[%d/%d]]" % (mag.numerator, mag.denominator) if mag.denominator > 1 else str(mag))
            body = co + x + ("^%d" % e if e > 1 else "")
        if not out:
            out.append(("−" if c < 0 else "") + body)
        else:
            out.append(("− " if c < 0 else "+ ") + body)
    return " ".join(out) if out else "0"


def P(v):
    """식 속 음수는 괄호: −3 → (−3)"""
    return "(−%d)" % -v if v < 0 else str(v)


def term(c, x):
    """ + c × x  (c = 0 이면 생략, 음수는 − |c| × x)"""
    return "" if c == 0 else " %s × %s" % (sgn(c), x)


def tri(n):
    return n * (n + 1) // 2


def sq(n):
    return n * (n + 1) * (2 * n + 1) // 6


# ------------------------------------------------------------------ 선택형
def q1(r):
    n = r.choice([10, 15, 20])
    A, B = r.randint(-20, 40), r.randint(-20, 40)
    p, q, c = r.randint(2, 4), r.randint(1, 3), r.choice([-3, -2, -1, 1, 2, 3, 5])
    ans = p * A - q * B + n * c
    ch, an = mcb(r, ans, [p * A - q * B + c, p * A + q * B + n * c, p * A - q * B - n * c, A - B + n * c, p * A - q * B])
    qq = "" if q == 1 else str(q)
    return dict(type="mc", prompt="%s a_{k} = %d, %s b_{k} = %d일 때, %s (%da_{k} − %sb_{k} %s)의 값은?" % (SIG(n), A, SIG(n), B, SIG(n), p, qq, sgn(c)),
                choices=ch, answer=an,
                why="%d × %s − %d × %s %s × %d = %d (상수의 합은 %d번 더함)." % (p, P(A), q, P(B), sgn(c), n, ans, n),
                topic="∑의 성질", level="하")


def q2(r):
    m = r.choice([5, 6, 7, 8, 9, 10, 12])
    a, b = r.randint(1, 4), r.randint(1, 4)
    ans = sum((k + a) * (k - b) for k in range(1, m + 1))
    assert ans == sq(m) + (a - b) * tri(m) - a * b * m
    ch, an = mcb(r, ans, [sq(m) + (a - b) * tri(m) - a * b, sq(m) + (a + b) * tri(m) - a * b * m, sq(m) + (a - b) * tri(m) + a * b * m, tri(m) ** 2 + (a - b) * tri(m) - a * b * m])
    return dict(type="mc", prompt="%s (k + %d)(k − %d)의 값은?" % (SIG(m), a, b), choices=ch, answer=an,
                why="(k + %d)(k − %d) = %s이므로 %d%s − %d × %d = %d." % (a, b, poly([1, a - b, -a * b], "k"), sq(m), term(a - b, tri(m)), a * b, m, ans),
                topic="자연수의 거듭제곱의 합", level="하")


def q3(r):
    kind = r.choice(["A", "B", "C"])
    m = r.randint(5, 20)
    if kind == "A":
        term = lambda k: F(1, k * (k + 1)); txt = "[[1/k(k + 1)]]"
    elif kind == "B":
        term = lambda k: F(1, (2 * k - 1) * (2 * k + 1)); txt = "[[1/(2k − 1)(2k + 1)]]"
    else:
        term = lambda k: F(1, (k + 1) * (k + 2)); txt = "[[1/(k + 1)(k + 2)]]"
    ans = sum(term(k) for k in range(1, m + 1))
    ch, an = mcb(r, ans, [ans * 2, F(m, m + 1), F(m, 2 * m + 1), F(m + 1, m + 2), 1 - ans, F(m, m + 2), ans / 2], lo=0, hi=1)
    return dict(type="mc", prompt="%s %s의 값은?" % (SIG(m), txt), choices=ch, answer=an,
                why="부분분수로 나누어 이웃한 항을 지우면 %s." % plain(ans), topic="분수꼴 수열의 합", level="하")


def q4(r):
    kind = r.choice(["lin", "add"])
    c = r.randint(1, 5)
    t = r.choice([5, 6, 7])
    seq = [c]
    if kind == "lin":
        p, q = r.choice([2, 3]), r.choice([-1, 1, 2, -2])
        for _ in range(t - 1):
            seq.append(p * seq[-1] + q)
        rule = "a_{n+1} = %da_{n} %s" % (p, sgn(q))
    else:
        p, q = r.choice([2, 3]), r.choice([-1, 0, 1, 2])
        for n in range(1, t):
            seq.append(seq[-1] + p * n + q)
        rule = "a_{n+1} = a_{n} + %dn%s" % (p, "" if q == 0 else " " + sgn(q))
    ans = seq[-1]
    ch, an = mcb(r, ans, [seq[-2], seq[-2] + (ans - seq[-2]) * 2, ans + 1, ans - 1, ans + seq[0]])
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 %s일 때, %s의 값은?" % (c, rule, a_(t)),
                choices=ch, answer=an, why="차례로 구하면 %s." % ", ".join(map(str, seq)), topic="수열의 귀납적 정의", level="하")


def q5(r):
    q = r.choice([2, 3])
    c = r.choice([1, 2, 3, -1, -2])
    m = r.randint(4, 8) if q == 2 else r.randint(3, 5)
    ans = sum(q ** k + c * k for k in range(1, m + 1))
    assert ans == (q ** (m + 1) - q) // (q - 1) + c * tri(m)
    ch, an = mcb(r, ans, [(q ** m - 1) // (q - 1) + c * tri(m), (q ** (m + 1) - q) // (q - 1) + c * m, q ** (m + 1) - q + c * tri(m), (q ** (m + 1) - 1) // (q - 1) + c * tri(m)])
    ck = ("− " if c < 0 else "+ ") + ("" if abs(c) == 1 else str(abs(c))) + "k"
    return dict(type="mc", prompt="%s (%d^k %s)의 값은?" % (SIG(m), q, ck), choices=ch, answer=an,
                why="%s %d^k = [[%d(%d^(%d) − 1)/%d]] = %d, %s %s = %d. 합 %d." % (SIG(m), q, q, q, m, q - 1, (q ** (m + 1) - q) // (q - 1), SIG(m), poly([c, 0], "k"), c * tri(m), ans),
                topic="∑의 계산", level="중")


def q6(r):
    a, b, m = r.randint(1, 4), r.randint(1, 4), r.choice([5, 6, 8, 10, 12, 15])
    ans = sum((k + a) ** 2 for k in range(1, m + 1)) - sum((k - b) ** 2 for k in range(1, m + 1))
    assert ans == 2 * (a + b) * tri(m) + (a * a - b * b) * m
    ch, an = mcb(r, ans, [(a + b) * tri(m) + (a * a - b * b) * m, 2 * (a + b) * tri(m) + (a * a + b * b) * m, 2 * (a + b) * tri(m), 2 * (a - b) * tri(m) + (a * a - b * b) * m, 2 * (a + b) * tri(m) + a * a - b * b])
    return dict(type="mc", prompt="%s (k + %d)^2 − %s (k − %d)^2의 값은?" % (SIG(m), a, SIG(m), b), choices=ch, answer=an,
                why="(k + %d)^2 − (k − %d)^2 = %s이므로 %d × %d%s = %d." % (a, b, poly([2 * (a + b), a * a - b * b], "k"), 2 * (a + b), tri(m), term(a * a - b * b, m), ans),
                topic="∑의 성질", level="중")


def q7(r):
    kind = r.choice(["1", "2"])
    if kind == "1":
        a = r.choice([0, 0, 3, 8])
        s0 = isqrt(a + 1)
        top = r.randint(s0 + 2, 11)
        N = top * top - a - 1
        ans = top - s0
        assert abs(sum(1 / (((k + a) ** .5) + (k + a + 1) ** .5) for k in range(1, N + 1)) - ans) < 1e-9
        txt = "[[1/√{k} + √{k + 1}]]" if a == 0 else "[[1/√{k + %d} + √{k + %d}]]" % (a, a + 1)
        wrong = [ans + 2, ans + 1, F(ans, 2), 2 * ans, top, top + s0]
        why = "분모를 유리화하면 √{k + %d} − %s이므로 합은 √{%d} − √{%d} = %d." % (a + 1, "√{k}" if a == 0 else "√{k + %d}" % a, N + a + 1, a + 1, ans)
    else:
        N = r.choice([4, 12, 24, 40, 60])
        ans = F(isqrt(2 * N + 1) - 1, 2)
        assert abs(sum(1 / (((2 * k - 1) ** .5) + (2 * k + 1) ** .5) for k in range(1, N + 1)) - float(ans)) < 1e-9
        txt = "[[1/√{2k − 1} + √{2k + 1}]]"
        wrong = [isqrt(2 * N + 1) - 1, F(isqrt(2 * N + 1) + 1, 2), isqrt(2 * N + 1), F(isqrt(2 * N + 1) - 1, 4), ans + 1]
        why = "분모를 유리화하면 [[√{2k + 1} − √{2k − 1}/2]]이므로 합은 [[√{%d} − 1/2]] = %s." % (2 * N + 1, plain(ans))
    ch, an = mcb(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s %s의 값은?" % (SIG(N), txt), choices=ch, answer=an, why=why, topic="분모의 유리화와 수열의 합", level="중")


IND = [
    # (좌변 n, 우변 n, 좌변 k, (가) 식, (나) 식, f, g)
    ("1 + 3 + 5 + ⋯ + (2n − 1) = n^2", "1 + 3 + ⋯ + (2k − 1) = k^2", "1 + 3 + ⋯ + (2k − 1) + (가) = k^2 + (가) = (나)",
     lambda k: F(2 * k + 1), lambda k: F((k + 1) ** 2), "2k + 1", "(k + 1)^2"),
    ("1 × 2 + 2 × 3 + ⋯ + n(n + 1) = [[n(n + 1)(n + 2)/3]]", "1 × 2 + ⋯ + k(k + 1) = [[k(k + 1)(k + 2)/3]]",
     "1 × 2 + ⋯ + k(k + 1) + (가) = [[k(k + 1)(k + 2)/3]] + (가) = (나)",
     lambda k: F((k + 1) * (k + 2)), lambda k: F((k + 1) * (k + 2) * (k + 3), 3), "(k + 1)(k + 2)", "[[(k + 1)(k + 2)(k + 3)/3]]"),
    ("1 + 2 + 2^2 + ⋯ + 2^(n−1) = 2^n − 1", "1 + 2 + ⋯ + 2^(k−1) = 2^k − 1", "1 + 2 + ⋯ + 2^(k−1) + (가) = 2^k − 1 + (가) = (나)",
     lambda k: F(2 ** k), lambda k: F(2 ** (k + 1) - 1), "2^k", "2^(k+1) − 1"),
    ("[[1/1 × 2]] + [[1/2 × 3]] + ⋯ + [[1/n(n + 1)]] = [[n/n + 1]]", "[[1/1 × 2]] + ⋯ + [[1/k(k + 1)]] = [[k/k + 1]]",
     "[[1/1 × 2]] + ⋯ + [[1/k(k + 1)]] + (가) = [[k/k + 1]] + (가) = (나)",
     lambda k: F(1, (k + 1) * (k + 2)), lambda k: F(k + 1, k + 2), "[[1/(k + 1)(k + 2)]]", "[[k + 1/k + 2]]"),
    ("1^3 + 2^3 + ⋯ + n^3 = [[n^2(n + 1)^2/4]]", "1^3 + ⋯ + k^3 = [[k^2(k + 1)^2/4]]", "1^3 + ⋯ + k^3 + (가) = [[k^2(k + 1)^2/4]] + (가) = (나)",
     lambda k: F((k + 1) ** 3), lambda k: F((k + 1) ** 2 * (k + 2) ** 2, 4), "(k + 1)^3", "[[(k + 1)^2(k + 2)^2/4]]"),
]


def q8(r):
    idx = r.randrange(len(IND))
    lhs, hk, step, f, g, fs_, gs_ = IND[idx]
    a, b = r.randint(1, 4), r.randint(1, 4)
    if idx == 2:
        a, b = r.randint(1, 5), r.randint(1, 3)
    # (가), (나)가 정말 맞는지 여러 k 로 확인
    lsum = {0: lambda n: n * n, 1: lambda n: F(n * (n + 1) * (n + 2), 3), 2: lambda n: 2 ** n - 1, 3: lambda n: F(n, n + 1), 4: lambda n: F(n * n * (n + 1) ** 2, 4)}[idx]
    term = {0: lambda i: 2 * i - 1, 1: lambda i: i * (i + 1), 2: lambda i: 2 ** (i - 1), 3: lambda i: F(1, i * (i + 1)), 4: lambda i: i ** 3}[idx]
    for k in range(1, 12):
        assert sum(F(term(i)) for i in range(1, k + 1)) == lsum(k)
        assert f(k) == term(k + 1) and g(k) == lsum(k) + f(k) == lsum(k + 1)
    ans = f(a) + g(b)
    ch, an = mcb(r, ans, [f(a - 1) + g(b), f(a) + g(b - 1), f(a + 1) + g(b), f(a) + g(b + 1), f(a) * g(b)])
    box = ["(ⅰ) n = 1일 때, (좌변) = (우변)이므로 성립한다.",
           "(ⅱ) n = k일 때 성립한다고 가정하면 " + hk,
           "양변에 (가)를 더하면",
           step,
           "따라서 n = k + 1일 때도 성립한다."]
    return dict(type="mc", prompt="다음은 모든 자연수 n에 대하여 등식 %s 이 성립함을 수학적 귀납법으로 증명한 것이다. (가), (나)에 알맞은 식을 각각 f(k), g(k)라 할 때, f(%d) + g(%d)의 값은?" % (lhs, a, b),
                box={"title": "", "lines": box}, choices=ch, answer=an,
                why="(가) = %s, (나) = %s. f(%d) + g(%d) = %s + %s = %s." % (fs_, gs_, a, b, plain(f(a)), plain(g(b)), plain(ans)),
                topic="수학적 귀납법", level="중")


def q9(r):
    m, c = r.randint(4, 12), r.choice([-2, -1, 0, 1, 2, 3, 4])
    ans = sum(sum(2 * j + c for j in range(1, k + 1)) for k in range(1, m + 1))
    assert ans == sq(m) + (1 + c) * tri(m)
    ch, an = mcb(r, ans, [sq(m) + c * tri(m), 2 * sq(m) + c * tri(m), sq(m) + (1 + c) * tri(m) + m, tri(m) ** 2 + c * tri(m), sum(2 * k + c for k in range(1, m + 1)) * m])
    inner = "2j" + ("" if c == 0 else " " + sgn(c))
    inner_s = inner if c == 0 else "(%s)" % inner
    return dict(type="mc", prompt="%s (%s %s)의 값은?" % (SIG(m), SIG("k", "j"), inner_s), choices=ch, answer=an,
                why="%s %s = %s이므로 %d%s = %d." % (SIG("k", "j"), inner_s, poly([1, 1 + c, 0], "k"), sq(m), term(1 + c, tri(m)), ans),
                topic="∑의 이중 합", level="상")


def q10(r):
    while True:
        p = r.choice([3, 5, 7])
        c = r.randint(6, 40)
        m = r.randint(25, 60)
        seq = [c]
        for _ in range(m + 3):
            x = seq[-1]
            seq.append(x // 2 if x % 2 == 0 else x + p)
        # 앞부분이 순환에 바로 들어가지 않을 것
        # 답이 1·2면 그보다 작은 자연수 보기가 없어 정답이 늘 ①·②에 몰린다 → 답 3 이상만
        if len(set(seq[:6])) == 6 and seq[m - 1] >= 3:
            break
    ans = seq[m - 1]
    ch, an = mcb(r, ans, [seq[m - 2], seq[m], seq[m + 1], seq[m + 2], c], fmt=str, lo=0)
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 다음을 만족시킬 때, %s의 값은?" % (c, a_(m)),
                box={"title": "", "lines": ["a_{n+1} = [[a_{n}/2]] (a_{n}이 짝수일 때)", "a_{n+1} = a_{n} + %d (a_{n}이 홀수일 때)" % p]},
                choices=ch, answer=an,
                why="차례로 %s, …로 되풀이되므로 %s = %d." % (", ".join(map(str, seq[:12])), a_(m), ans), topic="수열의 귀납적 정의", level="상")


def q11(r):
    while True:
        n = r.choice([5, 8, 10])
        p, q = r.randint(1, 3), r.randint(1, 5)
        if 2 * p == q:
            continue
        S = r.randint(-10, 30)
        T = -(-S * S // n) + r.randint(1, 60)
        A = T + 2 * p * S + n * p * p
        B = T + q * S
        if (A - B - n * p * p) % (2 * p - q) == 0:
            break
    ans = (A - B - n * p * p) // (2 * p - q)
    assert ans == S
    w = [S + p, -S, S - p, S + n]
    if (A - B) % (2 * p - q) == 0:
        w.insert(0, (A - B) // (2 * p - q))
    if (A - B - p * p) % (2 * p - q) == 0:
        w.insert(0, (A - B - p * p) // (2 * p - q))
    ch, an = mcb(r, ans, w)
    return dict(type="mc", prompt="수열 {a_{n}}에 대하여 %s (a_{k} + %d)^2 = %d, %s a_{k}(a_{k} + %d) = %d일 때, %s a_{k}의 값은?" % (SIG(n), p, A, SIG(n), q, B, SIG(n)),
                choices=ch, answer=an,
                why="두 식을 빼면 %s(a_{k} + %d)^2 − a_{k}(a_{k} + %d) = %s%s a_{k} + %d = %d. 따라서 %s a_{k} = %d." % (SIG(n), p, q, "" if 2 * p - q == 1 else "−" if 2 * p - q == -1 else 2 * p - q, SIG(n), n * p * p, A - B, SIG(n), ans),
                topic="∑의 성질 활용", level="상")


def q12(r):
    kind = r.choice(["rep", "run"])
    N = r.randint(25, 60)
    seq = []
    g = 1
    while len(seq) < N + 5:
        seq += [g] * g if kind == "rep" else list(range(1, g + 1))
        g += 1
    ans = sum(seq[:N])
    shown = ", ".join(map(str, seq[:10]))
    ch, an = mcb(r, ans, [sum(seq[:N - 1]), sum(seq[:N + 1]), ans + seq[N - 1] + 1, ans - seq[N - 1] - 1, sum(seq[:N - 2])])
    return dict(type="mc", prompt="다음과 같이 규칙적으로 나열된 수열 %s, ⋯에서 첫째항부터 제%d항까지의 합은?" % (shown, N),
                choices=ch, answer=an,
                why="묶음으로 나누면 제%d항은 %d이고, 묶음별 합을 더하면 %d." % (N, seq[N - 1], ans), topic="군수열의 합", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    p, m = r.randint(-2, 4), r.randint(5, 10)
    a = lambda n: (n * n + p * n) - ((n - 1) ** 2 + p * (n - 1))
    ans = sum(k * a(k) for k in range(1, m + 1))
    assert ans == 2 * sq(m) + (p - 1) * tri(m)
    Sx = poly([1, p, 0])
    return dict(type="short", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = %s일 때, %s ka_{k}의 값을 구하시오." % (Sx, SIG(m)),
                answer=str(ans), accept=[str(ans)],
                why="a_{n} = S_{n} − S_{n−1} = %s (a_{1} = S_{1}도 성립). %s (%s) = %d." % (poly([2, p - 1]), SIG(m), poly([2, p - 1, 0], "k"), ans),
                topic="∑와 일반항", level="중")


def s14(r):
    a, N = r.randint(0, 2), r.randint(8, 20)
    ans = sum(F(1, (k + a) * (k + a + 2)) for k in range(1, N + 1))
    alt = F(1, 2) * (F(1, a + 1) + F(1, a + 2) - F(1, N + a + 1) - F(1, N + a + 2))
    assert ans == alt
    den = "k(k + 2)" if a == 0 else "(k + %d)(k + %d)" % (a, a + 2)
    prompt = "%s [[1/%s]]의 값을 구하시오. (풀이 과정을 쓰시오.)" % (SIG(N), den)
    l1 = "k" if a == 0 else "k + %d" % a
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=48,
                model="[[1/%s]] = [[1/2]]([[1/%s]] − [[1/k + %d]]). 이웃하지 않은 두 항씩 지워져 [[1/2]]([[1/%d]] + [[1/%d]] − [[1/%d]] − [[1/%d]]) = %s." % (den, l1, a + 2, a + 1, a + 2, N + a + 1, N + a + 2, plain(ans)),
                keyPoints=["부분분수", "남는 항 4개", "답 %s" % plain(ans)],
                rubric=[{"text": "[[1/%s]] = [[1/2]]([[1/%s]] − [[1/k + %d]]) 로 부분분수 변형" % (den, l1, a + 2), "points": 3},
                        {"text": "지워지고 남는 항 [[1/%d]] + [[1/%d]] − [[1/%d]] − [[1/%d]] 을 찾음" % (a + 1, a + 2, N + a + 1, N + a + 2), "points": 3},
                        {"text": "답 %s" % plain(ans), "points": 2}],
                topic="분수꼴 수열의 합", level="중상")


def s15(r):
    while True:
        p, q, c = r.choice([2, 4]), r.randint(-3, 5), r.randint(-5, 8)
        if p + q > 0:
            break
    seq = [c]
    for n in range(1, 200):
        seq.append(seq[-1] + p * n + q)
    A, B, C = F(p, 2), q - F(p, 2), c - q
    for n in range(1, 50):
        assert seq[n - 1] == A * n * n + B * n + C
    m = r.randint(8, 15)
    T = seq[m - 1]
    assert [i + 1 for i, v in enumerate(seq) if v == T] == [m]
    gen = poly([A, B, C])
    step = "%dn" % p + ("" if q == 0 else " " + sgn(q))
    prompt = ("수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 a_{n+1} = a_{n} + %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 일반항 a_{n}을 구하시오.\n(2) a_{n} = %d인 자연수 n의 값을 구하시오.") % (c, step, T)
    stepk = "%dk" % p + ("" if q == 0 else " " + sgn(q))
    return dict(type="essay", prompt=prompt, answer="(1) a_{n} = %s (2) n = %d" % (gen, m), h=60,
                model="(1) n ≥ 2일 때 a_{n} = a_{1} + %s (%s) = %d + %d × [[(n − 1)n/2]]%s = %s (n = 1일 때도 성립). (2) %s = %d을 풀면 n = %d (n은 자연수)." % (
                    SIG("n − 1"), stepk, c, p, "" if q == 0 else " %s(n − 1)" % ("+ " if q == 1 else "− " if q == -1 else sgn(q)), gen, gen, T, m),
                keyPoints=["a_{n} = a_{1} + ∑ 식", "a_{n} = %s" % gen, "n = %d" % m],
                rubric=[{"text": "a_{n} = a_{1} + %s (%s) 로 세움" % (SIG("n − 1"), stepk), "points": 3},
                        {"text": "(1) a_{n} = %s" % gen, "points": 3},
                        {"text": "방정식 %s = %d 을 세움" % (gen, T), "points": 2},
                        {"text": "(2) n = %d" % m, "points": 2}],
                topic="계차를 이용한 귀납적 정의", level="상")


def s16(r):
    p, q, m = r.randint(-2, 4), r.choice([x for x in range(-6, 7) if x]), r.randint(8, 20)
    Sf = lambda n: n * n + p * n + q
    a = lambda n: Sf(1) if n == 1 else Sf(n) - Sf(n - 1)
    for n in range(2, 40):
        assert a(n) == 2 * n + p - 1 and a(n) > 0
    assert a(1) != 2 + p - 1
    ans = sum(F(1, a(k + 1) * a(k + 2)) for k in range(1, m + 1))
    assert ans == F(1, 2) * (F(1, a(2)) - F(1, a(m + 2)))
    prompt = ("수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) a_{1}의 값과 n ≥ 2일 때의 일반항 a_{n}을 구하시오.\n(2) %s [[1/a_{k+1}a_{k+2}]]의 값을 구하시오.") % (poly([1, p, q]), SIG(m))
    an = poly([2, p - 1])
    return dict(type="essay", prompt=prompt, answer="(1) a_{1} = %d, a_{n} = %s (n ≥ 2) (2) %s" % (a(1), an, plain(ans)), h=72,
                model="(1) a_{1} = S_{1} = %d. n ≥ 2일 때 a_{n} = S_{n} − S_{n−1} = %s. (2) k ≥ 1이면 a_{k+1} = 2k%s, a_{k+2} − a_{k+1} = 2이므로 [[1/a_{k+1}a_{k+2}]] = [[1/2]]([[1/a_{k+1}]] − [[1/a_{k+2}]]). 합 = [[1/2]]([[1/%d]] − [[1/%d]]) = %s." % (
                    a(1), an, "" if p + 1 == 0 else " " + sgn(p + 1), a(2), a(m + 2), plain(ans)),
                keyPoints=["a_{1} = S_{1} = %d" % a(1), "a_{n} = %s (n ≥ 2)" % an, "부분분수", "답 %s" % plain(ans)],
                rubric=[{"text": "a_{1} = S_{1} = %d" % a(1), "points": 2},
                        {"text": "n ≥ 2일 때 a_{n} = S_{n} − S_{n−1} = %s" % an, "points": 3},
                        {"text": "[[1/a_{k+1}a_{k+2}]] = [[1/2]]([[1/a_{k+1}]] − [[1/a_{k+2}]]) 로 변형(첫째항을 따로 생각함)", "points": 3},
                        {"text": "남는 항 [[1/2]]([[1/%d]] − [[1/%d]]) 을 찾음" % (a(2), a(m + 2)), "points": 3},
                        {"text": "답 %s" % plain(ans), "points": 3}],
                topic="합과 일반항의 관계와 분수꼴 합", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
