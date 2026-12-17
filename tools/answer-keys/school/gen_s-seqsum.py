#!/usr/bin/env python3
"""대수-07 여러 가지 수열 (s-seqsum) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 16 · 2026-12-18 Q팀: 귀납법·점화식 문항을 빼고 계차수열·∑ 보기·홀짝 정의 문항으로 바꿈).
표기: ∑_{k=1}^{n} (인쇄 화면이 위아래로 쌓아 그림), 아래첨자 a_{k}, 분수 [[a/b]], 루트 √{ }."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


_POS = [0]


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None, keep_order=False):
    """mc() 앞에서 정답 위치가 한쪽(늘 ②, 늘 ④ 등)으로 몰리지 않게 정답보다 작은/큰 오답 수를 고르게 맞춘다.
    오답은 주어진 후보(학생 실수)를 먼저 쓰고, 모자라면 정답 근처 값으로 채운다. 최종 검사는 common.mc() 가 한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    cands = []
    for w in wrong:
        if isinstance(w, (int, F)) and ok(w) and w not in cands:
            cands.append(int(w) if isinstance(w, F) and w.denominator == 1 else w)
    step = F(1, F(ans).denominator) if isinstance(ans, F) and F(ans).denominator > 1 else 1
    r.randint(1, 5)   # (난수 흐름 유지용)
    pos = _POS[0] % 5 + 1; _POS[0] += 1   # 정답 자리를 ①~⑤ 차례로 돌려 20회 합계가 고르게(2026-12-18)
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

META = dict(unit="s-seqsum", tag="대수-07", title="여러 가지 수열", grade="대수")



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
    """계차수열이 등차수열인 수열의 제t항 (점화식 없이 계차수열로)"""
    while True:
        a1, b1, d = r.randint(1, 6), r.randint(-2, 4), r.choice([1, 2, 3])
        seq = [a1]
        for k in range(1, 20):
            seq.append(seq[-1] + b1 + (k - 1) * d)
        if len(set(seq[:5])) == 5:
            break
    t = r.randint(9, 14)
    ans = seq[t - 1]
    assert ans == a1 + (t - 1) * b1 + d * (t - 1) * (t - 2) // 2
    bt = b1 + (t - 2) * d
    ch, an = mcb(r, ans, [seq[t - 2], seq[t], a1 + (t - 1) * bt, ans - b1, ans + bt])
    return dict(type="mc", prompt="수열 %s, ⋯의 계차수열이 등차수열일 때, 이 수열의 제%d항은?" % (", ".join(map(str, seq[:5])), t),
                choices=ch, answer=an,
                why="계차수열은 %s, ⋯ (첫째항 %d, 공차 %d)이므로 a_{%d} = %d + %s b_{k} = %d." % (", ".join(str(seq[i + 1] - seq[i]) for i in range(4)), b1, d, t, a1, SIG(t - 1), ans),
                topic="계차수열", level="하")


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


BOGI = ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def _stmt(r, kind, truth):
    """∑ 성질 <보기> 문장 하나 — 상한·수는 회차마다 바뀌고, 참·거짓은 아래 assert 로 직접 계산해 확인"""
    m = r.randint(5, 12)
    S = lambda lo, hi, f: sum(f(k) for k in range(lo, hi + 1))
    if kind == "cube":
        txt = "%s k^3 = (%s k)^2" % (SIG(m), SIG(m)) if truth else "%s k^2 = (%s k)^2" % (SIG(m), SIG(m))
        ok = (S(1, m, lambda k: k ** 3) == S(1, m, lambda k: k) ** 2) if truth else (S(1, m, lambda k: k * k) == S(1, m, lambda k: k) ** 2)
    elif kind == "const":
        c = r.randint(2, 9)
        txt = "%s (k + %d) = %s k + %d" % (SIG(m), c, SIG(m), m * c if truth else c)
        ok = S(1, m, lambda k: k + c) == S(1, m, lambda k: k) + (m * c if truth else c)
    elif kind == "shift":
        txt = "%s k = %s (k + %d)" % (SIG(2 * m, "k", m + 1), SIG(m), m if truth else m + 1)
        ok = S(m + 1, 2 * m, lambda k: k) == S(1, m, lambda k: k + (m if truth else m + 1))
    elif kind == "alt":
        txt = "%s (−1)^k k = %d" % (SIG(2 * m), m if truth else -m)
        ok = S(1, 2 * m, lambda k: (-1) ** k * k) == (m if truth else -m)
    elif kind == "geo":
        txt = "%s 2^k = 2^(%d) − %d" % (SIG(m), m + 1, 2 if truth else 1)
        ok = S(1, m, lambda k: 2 ** k) == 2 ** (m + 1) - (2 if truth else 1)
    elif kind == "prod":
        txt = ("%s k(k + 1) = %s k^2 + %s k" % (SIG(m), SIG(m), SIG(m))) if truth else ("%s k(k + 1) = %s k × %s (k + 1)" % (SIG(m), SIG(m), SIG(m)))
        ok = S(1, m, lambda k: k * (k + 1)) == (S(1, m, lambda k: k * k) + S(1, m, lambda k: k) if truth else S(1, m, lambda k: k) * S(1, m, lambda k: k + 1))
    elif kind == "odd":
        txt = "%s (2k − 1) = %d" % (SIG(m), m * m if truth else m * m + m)
        ok = S(1, m, lambda k: 2 * k - 1) == (m * m if truth else m * m + m)
    assert ok == truth, (kind, truth, txt)
    return txt


def q8(r):
    """모의고사형 <보기> ㄱㄴㄷ — ∑의 성질·거듭제곱의 합 (정답 위치는 5개 중 고르게)"""
    pos = r.randrange(5)
    truth = {"ㄱ": False, "ㄴ": False, "ㄷ": False}
    for x in BOGI[pos].split(", "):
        truth[x] = True
    kinds = r.sample(["cube", "const", "shift", "alt", "geo", "prod", "odd"], 3)
    lines = ["%s. %s" % (x, _stmt(r, kd, truth[x])) for x, kd in zip("ㄱㄴㄷ", kinds)]
    return dict(type="mc", prompt="<보기>에서 옳은 것만을 있는 대로 고른 것은?", box={"title": "보기", "lines": lines},
                choices=list(BOGI), answer=str(pos + 1),
                why="옳은 것: %s. (각 식의 양변을 ∑의 성질과 거듭제곱의 합 공식으로 계산해 비교)" % BOGI[pos], topic="∑의 성질", level="중")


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
    """모의고사형: (가)(나) 홀수 번째·짝수 번째 항을 따로 준 수열의 합"""
    while True:
        p, q = r.randint(1, 4), r.randint(-3, 5)
        kind = r.choice(["sq", "geo", "lin"])
        c = r.randint(-4, 4)
        m = r.randint(5, 10) if kind != "geo" else r.randint(4, 7)
        odd = lambda n: p * n + q
        if kind == "sq":
            even = lambda n: n * n + c; et = "n^2" + ("" if c == 0 else " " + sgn(c))
        elif kind == "geo":
            even = lambda n: 2 ** n + c; et = "2^n" + ("" if c == 0 else " " + sgn(c))
        else:
            c = r.choice([x for x in range(-5, 6) if x not in (0, p)])
            even = lambda n: c * n; et = poly([c, 0])
        if len({odd(1), odd(2), even(1), even(2)}) == 4:
            break
    seq = []
    for n in range(1, m + 1):
        seq += [odd(n), even(n)]
    ans = sum(seq)
    assert ans == sum(odd(n) + even(n) for n in range(1, m + 1))
    ch, an = mcb(r, ans, [ans - even(m), sum(seq[:m]), ans + odd(m + 1), sum(odd(n) for n in range(1, 2 * m + 1)) + sum(even(n) for n in range(1, m + 1)), ans - odd(m)])
    return dict(type="mc", prompt="수열 {a_{n}}이 모든 자연수 n에 대하여 다음 조건을 만족시킬 때, %s a_{k}의 값은?" % SIG(2 * m),
                box={"title": "", "lines": ["(가) a_{2n−1} = %s" % poly([p, q]), "(나) a_{2n} = %s" % et]},
                choices=ch, answer=an,
                why="%s a_{k} = %s (a_{2n−1} + a_{2n}) = %s + %s = %s." % (SIG(2 * m), SIG(m, "n"), str(sum(odd(n) for n in range(1, m + 1))).replace("-", "−"), P(sum(even(n) for n in range(1, m + 1))), str(ans).replace("-", "−")),
                topic="여러 가지 수열의 합", level="상")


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
                        {"text": "지워지고 남는 항을 찾음: [[1/%d]] + [[1/%d]] − [[1/%d]] − [[1/%d]]" % (a + 1, a + 2, N + a + 1, N + a + 2), "points": 3},
                        {"text": "답 %s" % plain(ans), "points": 2}],
                topic="분수꼴 수열의 합", level="중상")


def s15(r):
    """계차수열 {b_n}의 일반항이 주어진 수열의 일반항 (점화식 없이)"""
    while True:
        p, q, c = r.choice([2, 4]), r.randint(-3, 5), r.randint(-5, 8)
        if p + q > 0:
            break
    b = lambda n: p * n + q
    seq = [c]
    for n in range(1, 200):
        seq.append(seq[-1] + b(n))
    A, B, C = F(p, 2), q - F(p, 2), c - q
    for n in range(1, 50):
        assert seq[n - 1] == A * n * n + B * n + C
    m = r.randint(8, 15)
    T = seq[m - 1]
    assert [i + 1 for i, v in enumerate(seq) if v == T] == [m]
    gen = poly([A, B, C])
    bn = "%dn" % p + ("" if q == 0 else " " + sgn(q))
    bk = "%dk" % p + ("" if q == 0 else " " + sgn(q))
    prompt = ("수열 {a_{n}}의 계차수열을 {b_{n}}이라 하자. a_{1} = %d, b_{n} = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 일반항 a_{n}을 구하시오.\n(2) a_{n} = %d인 자연수 n의 값을 구하시오.") % (c, bn, T)
    return dict(type="essay", prompt=prompt, answer="(1) a_{n} = %s (2) n = %d" % (gen, m), h=60,
                model="(1) n ≥ 2일 때 a_{n} = a_{1} + %s (%s) = %d + %d × [[(n − 1)n/2]]%s = %s (n = 1일 때도 성립). (2) %s = %d에서 n = %d (n은 자연수)." % (
                    SIG("n − 1"), bk, c, p, "" if q == 0 else " %s(n − 1)" % ("+ " if q == 1 else "− " if q == -1 else sgn(q) + " × "), gen, gen, T, m),
                keyPoints=["a_{n} = a_{1} + ∑ b_{k}", "a_{n} = %s" % gen, "n = %d" % m],
                rubric=[{"text": "a_{n} = a_{1} + %s (%s) (n ≥ 2) 로 세움" % (SIG("n − 1"), bk), "points": 3},
                        {"text": "(1) a_{n} = %s (n = 1일 때도 성립함을 확인)" % gen, "points": 3},
                        {"text": "(2) %s = %d인 방정식을 세움" % (gen, T), "points": 2},
                        {"text": "(2) n = %d" % m, "points": 2}],
                topic="계차수열과 일반항", level="상")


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
                        {"text": "남는 항을 찾음: [[1/2]]([[1/%d]] − [[1/%d]])" % (a(2), a(m + 2)), "points": 3},
                        {"text": "답 %s" % plain(ans), "points": 3}],
                topic="합과 일반항의 관계와 분수꼴 합", level="최상")



def _uminus(g):
    """X r2: 학생이 보는 글(prompt·choices·box)의 ASCII '-' (숫자·문자 앞) → '−'. 난수 소비 그대로."""
    import re as _re
    fx = lambda t: _re.sub(r"(?<![A-Za-z])-(?=[\d(a-z\[√])", "−", t) if isinstance(t, str) else t
    def w(r):
        it = g(r)
        for key in ("prompt", "label"):
            if key in it: it[key] = fx(it[key])
        if it.get("choices"): it["choices"] = [fx(c) for c in it["choices"]]
        if it.get("box") and it["box"].get("lines"): it["box"]["lines"] = [fx(l) for l in it["box"]["lines"]]
        return it
    return w


GEN = [_uminus(g) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]]
if __name__ == "__main__":
    run(META, GEN)
