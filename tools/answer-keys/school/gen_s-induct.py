#!/usr/bin/env python3
"""대수-08 수학적 귀납법 (s-induct) ③ 응용·심화 학교 시험형 20회분 생성기 (Q팀 2026-12-18, 새 단원).
범위: 수열의 귀납적 정의(등차·등비형, 이웃한 세 항, a_{n+1} = a_{n} + f(n), a_{n+1} = a_{n}f(n), a_{n+1} = pa_{n} + q, 주기·홀짝),
      수학적 귀납법(등식·부등식 증명의 빈칸).  모의고사형: 9(부등식 귀납법) · 11(홀짝 정의) · 12(<보기> 주기 수열) · 16(분수 꼴 점화식 + 합).
표기: ∑_{k=1}^{n}, a_{n+1}, 분수 [[a/b]]."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="s-induct", tag="대수-08", title="수학적 귀납법", grade="대수")

_POS = [0]



def _iga(t):
    """X r2: 식 뒤 이/가 — 분수 [[a/b]] 는 분자 끝을 읽음, x^2·x^3(제곱·세제곱)은 '이', 숫자 2·4·5·9 로 끝나면 '가'"""
    import re as _r
    m = _r.search(r"\[\[(.+)/[^/\]]+\]\]$", t)
    s = m.group(1) if m else t
    if _r.search(r"\^\d$", s):
        return "이"
    s = s.rstrip(") }")
    return "가" if s[-1:] in "2459" else "이"

def mcb(r, ans, wrong, fmt=None, lo=None, hi=None):
    """정답 자리를 ①~⑤ 차례로 돌려(20회 합계 고르게) 정답보다 작은/큰 오답 수를 맞춘 뒤 common.mc() 로 최종 검사.
    오답은 주어진 후보(학생 실수)를 먼저 쓰고, 모자라면 정답 근처 값으로 채운다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    cands = []
    for w in wrong:
        if isinstance(w, (int, F)) and ok(w) and w not in cands:
            cands.append(int(w) if isinstance(w, F) and w.denominator == 1 else w)
    step = F(1, F(ans).denominator) if isinstance(ans, F) and F(ans).denominator > 1 else 1
    pos = _POS[0] % 5 + 1; _POS[0] += 1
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


def SIG(hi, v="k", lo=1):
    return "∑_{%s=%s}^{%s}" % (v, lo, hi)


def sgn(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def P(v):
    return "(−%s)" % plain(-v) if v < 0 else plain(v)


def M(v):
    """음수는 유니코드 − 로"""
    return plain(v).replace("-", "−")


def poly(cs, x="n"):
    deg, out = len(cs) - 1, []
    for i, c in enumerate(cs):
        c, e = F(c), deg - i
        if c == 0:
            continue
        mag = abs(c)
        if e == 0:
            body = plain(mag)
        else:
            co = "" if mag == 1 else ("[[%d/%d]]" % (mag.numerator, mag.denominator) if mag.denominator > 1 else str(mag))
            body = co + x + ("^%d" % e if e > 1 else "")
        out.append((("−" if c < 0 else "") if not out else ("− " if c < 0 else "+ ")) + body)
    return " ".join(out) if out else "0"


def run1(a1, step, t):
    s = [F(a1)]
    for n in range(1, t):
        s.append(F(step(s[-1], n)))
    return s


def J(n, pair):
    """숫자·식 뒤 조사: 끝이 0·1·3·6·7·8 또는 n(엔)·}(아래첨자 n 등은 따로) 이면 받침"""
    z = str(n).rstrip()
    last = z[-1]
    if last == "}":   # a_{n} → 엔, a_{n+1} → 일 ...
        last = z[z.rindex("{") + 1:-1][-1]
    return "%s%s" % (n, pair[0] if last in "013678n" else pair[1])


# ------------------------------------------------------------------ 선택형
def q1(r):
    a1, d, t = r.randint(-6, 10), r.choice([x for x in range(-5, 8) if x not in (0, 1)]), r.randint(12, 30)
    form = r.choice([0, 1])
    seq = run1(a1, lambda x, n: x + d, t)
    ans = int(seq[-1])
    assert ans == a1 + (t - 1) * d
    rule = "a_{n+1} = a_{n} %s" % sgn(d) if form == 0 else "a_{n+1} − a_{n} = %s" % M(d)
    ch, an = mcb(r, ans, [a1 + t * d, a1 + (t - 2) * d, t * d, ans + a1, (t - 1) * d])
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %s이고 모든 자연수 n에 대하여 %s 만족시킬 때, a_{%d}의 값은?" % (M(a1), J(rule, "을를"), t),
                choices=ch, answer=an, why="공차가 %s인 등차수열이므로 a_{%d} = %s + %d × %s = %s." % (M(d), t, M(a1), t - 1, P(d), M(ans)),
                topic="등차수열의 귀납적 정의", level="하")


def q2(r):
    q, a2 = r.choice([2, 3, -2]), r.randint(1, 6)
    t = r.randint(5, 7) if abs(q) == 2 else r.randint(4, 6)
    a2 = a2 * q
    assert a2 % q == 0
    a1 = a2 // q
    seq = run1(a1, lambda x, n: q * x, t)
    ans = int(seq[-1])
    ch, an = mcb(r, ans, [int(seq[-2]), ans * q, a2 * q ** (t - 1), ans + a2, -ans])
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{2} = %s이고 모든 자연수 n에 대하여 a_{n+1} = %sa_{n}을 만족시킬 때, a_{%d}의 값은?" % (M(a2), P(q), t),
                choices=ch, answer=an, why="공비 %s인 등비수열이고 a_{1} = %s이므로 a_{%d} = %s × %s^(%d) = %s." % (M(q), M(a1), t, M(a1), P(q), t - 1, M(ans)),
                topic="등비수열의 귀납적 정의", level="하")


def q3(r):
    while True:
        u, d = r.randint(-6, 12), r.choice([x for x in range(-4, 6) if x])
        i, j = r.choice([(2, 5), (3, 7), (2, 6), (4, 8), (3, 6)])
        t = r.randint(10, 20)
        a1 = u - (i - 1) * d
        w = a1 + (j - 1) * d
        if u != w:
            break
    ans = a1 + (t - 1) * d
    ch, an = mcb(r, ans, [ans + d, ans - d, u + (t - 1) * d, u + (t - i) * d + d, w + (t - j) * d * 2])
    return dict(type="mc", prompt="수열 {a_{n}}이 모든 자연수 n에 대하여 2a_{n+1} = a_{n} + a_{n+2}를 만족시키고 a_{%d} = %s, a_{%d} = %s일 때, a_{%d}의 값은?" % (i, M(u), j, M(w), t),
                choices=ch, answer=an,
                why="등차수열이므로 공차 d = [[%s/%d]] = %s, a_{1} = %s. a_{%d} = %s + %d × %s = %s." % (M(w - u), j - i, M(d), M(a1), t, M(a1), t - 1, P(d), M(ans)),
                topic="이웃한 세 항(등차중항)", level="하")


def q4(r):
    a1, q = r.randint(1, 5), r.choice([2, 3])
    i, j = r.choice([(1, 3), (2, 4), (1, 5)])
    t = r.randint(j + 1, j + 3) if q == 2 else r.randint(j + 1, j + 2)
    assert t not in (i, j)
    seq = run1(a1, lambda x, n: q * x, 12)
    ai, aj = seq[i - 1], seq[j - 1]
    ans = int(seq[t - 1])
    for n in range(1, 8):
        assert seq[n] ** 2 == seq[n - 1] * seq[n + 1]
    ch, an = mcb(r, ans, [int(seq[t - 2]), int(seq[t]), ans + int(ai), ans - int(ai), ans + int(seq[t - 2])], lo=0)
    return dict(type="mc", prompt="모든 항이 양수인 수열 {a_{n}}이 모든 자연수 n에 대하여 (a_{n+1})^2 = a_{n}a_{n+2}를 만족시키고 a_{%d} = %d, a_{%d} = %d일 때, a_{%d}의 값은?" % (i, ai, j, aj, t),
                choices=ch, answer=an,
                why="등비수열이고 공비 r에 대해 r^(%d) = %d, r > 0이므로 r = %d. a_{%d} = %d." % (j - i, int(aj / ai), q, t, ans),
                topic="이웃한 세 항(등비중항)", level="중")


def q5(r):
    a1, t = r.randint(1, 8), r.randint(8, 15)
    kind = r.choice(["lin", "lin", "pow"])
    if kind == "lin":
        p, q = r.randint(1, 3), r.randint(-2, 3)
        f, ft = (lambda n: p * n + q), poly([p, q])
    else:
        t = r.randint(6, 9)
        f, ft = (lambda n: 2 ** n), "2^n"
    seq = run1(a1, lambda x, n: x + f(n), t + 1)
    ans = int(seq[t - 1])
    ch, an = mcb(r, ans, [int(seq[t - 2]), int(seq[t]), a1 + sum(f(k) for k in range(1, t + 1)) - f(t) + f(t - 1) * 2, ans - a1, ans + f(t - 1)])
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 a_{n+1} = a_{n} + %s일 때, a_{%d}의 값은?" % (a1, ft, t),
                choices=ch, answer=an, why="a_{%d} = a_{1} + %s f(k) = %d + %d = %d (f(k) = %s)." % (t, SIG(t - 1), a1, ans - a1, ans, ft.replace("n", "k")),
                topic="a_{n+1} = a_{n} + f(n)", level="중")


def q6(r):
    kind = r.choice(["up", "down", "up2"])
    a1 = r.randint(1, 6)
    if kind == "up":
        t = r.randint(8, 20); f, ft = (lambda n: F(n + 1, n)), "[[n + 1/n]]"
    elif kind == "down":
        t = r.randint(6, 15); f, ft = (lambda n: F(n, n + 1)), "[[n/n + 1]]"
    else:
        t = r.randint(5, 9); f, ft = (lambda n: F(n + 2, n)), "[[n + 2/n]]"
    seq = run1(a1, lambda x, n: f(n) * x, t + 1)
    ans = seq[t - 1]
    ch, an = mcb(r, ans, [seq[t - 2], seq[t], ans * 2, ans / 2, a1 * f(t - 1)], lo=0)
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 a_{n+1} = %sa_{n}일 때, a_{%d}의 값은?" % (a1, ft, t),
                choices=ch, answer=an, why="n = 1, 2, ⋯, %s 넣은 식을 변끼리 곱하면 약분되어 a_{%d} = %s." % (J(t - 1, "을를"), t, plain(ans)),
                topic="a_{n+1} = a_{n}f(n)", level="중")


def q7(r):
    p, q = r.choice([(2, 1), (2, -1), (3, -1), (3, 1), (2, 3), (3, -2)])
    a1 = r.randint(1, 4) if q > 0 else r.randint(2, 5)
    t = r.randint(5, 6) if p == 2 else 5
    seq = run1(a1, lambda x, n: p * x + q, t + 1)
    ans = int(seq[t - 1])
    ch, an = mcb(r, ans, [int(seq[t - 2]), int(seq[t]), ans - q, ans + q, a1 * p ** (t - 1)])
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 a_{n+1} = %da_{n} %s일 때, a_{%d}의 값은?" % (a1, p, sgn(q), t),
                choices=ch, answer=an, why="차례로 %s이므로 a_{%d} = %d." % (", ".join(str(int(x)) for x in seq[:t]), t, ans), topic="a_{n+1} = pa_{n} + q", level="중")


IND = [
    # (등식, n = k 가정 식, (ⅱ) 정리 식, 일반항 term(i), 합 lsum(n), (가) f(k) = term(k+1), (나) g(k) = lsum(k+1), (가)글, (나)글)
    ("1 + 3 + 5 + ⋯ + (2n − 1) = n^2", "1 + 3 + ⋯ + (2k − 1) = k^2", "1 + 3 + ⋯ + (2k − 1) + (가) = k^2 + (가) = (나)",
     lambda i: F(2 * i - 1), lambda n: F(n * n), "2k + 1", "(k + 1)^2"),
    ("1 × 2 + 2 × 3 + ⋯ + n(n + 1) = [[n(n + 1)(n + 2)/3]]", "1 × 2 + ⋯ + k(k + 1) = [[k(k + 1)(k + 2)/3]]",
     "1 × 2 + ⋯ + k(k + 1) + (가) = [[k(k + 1)(k + 2)/3]] + (가) = (나)",
     lambda i: F(i * (i + 1)), lambda n: F(n * (n + 1) * (n + 2), 3), "(k + 1)(k + 2)", "[[(k + 1)(k + 2)(k + 3)/3]]"),
    ("1 + 2 + 2^2 + ⋯ + 2^(n−1) = 2^n − 1", "1 + 2 + ⋯ + 2^(k−1) = 2^k − 1", "1 + 2 + ⋯ + 2^(k−1) + (가) = 2^k − 1 + (가) = (나)",
     lambda i: F(2 ** (i - 1)), lambda n: F(2 ** n - 1), "2^k", "2^(k+1) − 1"),
    ("[[1/1 × 2]] + [[1/2 × 3]] + ⋯ + [[1/n(n + 1)]] = [[n/n + 1]]", "[[1/1 × 2]] + ⋯ + [[1/k(k + 1)]] = [[k/k + 1]]",
     "[[1/1 × 2]] + ⋯ + [[1/k(k + 1)]] + (가) = [[k/k + 1]] + (가) = (나)",
     lambda i: F(1, i * (i + 1)), lambda n: F(n, n + 1), "[[1/(k + 1)(k + 2)]]", "[[k + 1/k + 2]]"),
    ("1^3 + 2^3 + ⋯ + n^3 = [[n^2(n + 1)^2/4]]", "1^3 + ⋯ + k^3 = [[k^2(k + 1)^2/4]]", "1^3 + ⋯ + k^3 + (가) = [[k^2(k + 1)^2/4]] + (가) = (나)",
     lambda i: F(i ** 3), lambda n: F(n * n * (n + 1) ** 2, 4), "(k + 1)^3", "[[(k + 1)^2(k + 2)^2/4]]"),
    ("1^2 + 2^2 + ⋯ + n^2 = [[n(n + 1)(2n + 1)/6]]", "1^2 + ⋯ + k^2 = [[k(k + 1)(2k + 1)/6]]", "1^2 + ⋯ + k^2 + (가) = [[k(k + 1)(2k + 1)/6]] + (가) = (나)",
     lambda i: F(i * i), lambda n: F(n * (n + 1) * (2 * n + 1), 6), "(k + 1)^2", "[[(k + 1)(k + 2)(2k + 3)/6]]"),
]
for _l, _h, _s, term, lsum, _a, _b in IND:
    for n in range(1, 15):
        assert sum(term(i) for i in range(1, n + 1)) == lsum(n)


def q8(r):
    idx = r.randrange(len(IND))
    lhs, hk, step, term, lsum, fs_, gs_ = IND[idx]
    f = lambda k: term(k + 1)
    g = lambda k: lsum(k + 1)
    a, b = r.randint(1, 4), r.randint(1, 4)
    for k in range(1, 12):
        assert g(k) == lsum(k) + f(k)
    ans = f(a) + g(b)
    ch, an = mcb(r, ans, [f(a - 1) + g(b), f(a) + g(b - 1), f(a + 1) + g(b), f(a) + g(b + 1), f(a) * g(b)])
    box = ["(ⅰ) n = 1일 때, (좌변) = (우변)이므로 성립한다.",
           "(ⅱ) n = k일 때 성립한다고 가정하면 " + hk,
           "양변에 (가)를 더하면",
           step,
           "따라서 n = k + 1일 때도 성립한다."]
    return dict(type="mc", prompt="다음은 모든 자연수 n에 대하여 등식 %s%s 성립함을 수학적 귀납법으로 증명한 것이다. (가), (나)에 알맞은 식을 각각 f(k), g(k)라 할 때, f(%d) + g(%d)의 값은?" % (lhs, _iga(lhs), a, b),
                box={"title": "", "lines": box}, choices=ch, answer=an,
                why="(가) = %s, (나) = %s. f(%d) + g(%d) = %s + %s = %s." % (fs_, gs_, a, b, plain(f(a)), plain(g(b)), plain(ans)),
                topic="수학적 귀납법(등식)", level="중")


def q9(r):
    """모의고사형: n ≥ m 인 모든 자연수에서 B^n > an + b 의 귀납법 증명 빈칸 (가) 처음 값, (나) 그때 좌변 값, (다) 식 f(k)"""
    while True:
        B = r.choice([2, 2, 3])
        a, b = (r.randint(2, 6), r.randint(-2, 6)) if B == 2 else (r.randint(4, 12), r.randint(-3, 8))
        holds = lambda n: B ** n > a * n + b
        m = next(n for n in range(1, 40) if all(holds(x) for x in range(n, 80)))
        if 3 <= m <= 6:
            break
    assert not holds(m - 1)
    for k in range(m, 80):     # (ⅱ)의 부등식 사슬: B·B^k > B(ak + b) ≥ a(k + 1) + b
        assert B * (a * k + b) > a * (k + 1) + b
    f = lambda k: B * a * k + B * b
    c = r.randint(m, m + 3)
    ans = m + B ** m + f(c)
    fk = poly([B * a, B * b], "k")
    box = ["(ⅰ) n = (가)일 때 (좌변) = (나), (우변) = %d이므로 성립한다." % (a * m + b),
           "(ⅱ) n = k (k ≥ (가))일 때 성립한다고 가정하면 %d^k > %s이다." % (B, poly([a, b], "k")),
           "양변에 %d을 곱하면 %d^(k+1) > (다)이고," % (B, B) if B == 3 else "양변에 %d를 곱하면 %d^(k+1) > (다)이고," % (B, B),
           "(다) − {%s} = %s > 0이므로 %d^(k+1) > %s이다." % (poly([a, a + b], "k"), poly([(B - 1) * a, (B - 1) * b - a], "k"), B, poly([a, a + b], "k")),
           "따라서 n = k + 1일 때도 성립한다."]
    for k in range(m, 60):
        assert (B - 1) * a * k + (B - 1) * b - a > 0
    ch, an = mcb(r, ans, [m - 1 + B ** (m - 1) + f(c), m + B ** m + f(c - 1), m + B ** m + a * c + b, m + B ** (m + 1) + f(c), ans + B * a], lo=0)
    return dict(type="mc", prompt="다음은 n ≥ %d인 모든 자연수 n에 대하여 부등식 %d^n > %s%s 성립함을 수학적 귀납법으로 증명한 것이다. (가), (나)에 알맞은 수를 각각 p, q라 하고, (다)에 알맞은 식을 f(k)라 할 때, p + q + f(%d)의 값은?" % (m, B, poly([a, b]), "가" if poly([a, b])[-1] in "2459" else "이", c),
                box={"title": "", "lines": box}, choices=ch, answer=an,
                why="(가) = %d, (나) = %d^(%d) = %d, (다) = %d(%s) = %s. p + q + f(%d) = %d + %d + %d = %d." % (m, B, m, B ** m, B, poly([a, b], "k"), fk, c, m, B ** m, f(c), ans),
                topic="수학적 귀납법(부등식)", level="상")


def q10(r):
    a1, a2 = r.randint(1, 6), r.randint(1, 9)
    kind = r.choice(["fib", "fib2"])
    if kind == "fib":
        st, rule = (lambda x, y: x + y), "a_{n+2} = a_{n+1} + a_{n}"
    else:
        st, rule = (lambda x, y: y + 2 * x), "a_{n+2} = a_{n+1} + 2a_{n}"
    s = [a1, a2]
    while len(s) < 8:
        s.append(st(s[-2], s[-1]))
    i = r.choice([5, 6])
    T, ans = s[i - 1], s[i]
    # a_{2} 가 하나로 정해지는지(1~200 전수)
    def seq_from(x):
        z = [a1, x]
        while len(z) < 8:
            z.append(st(z[-2], z[-1]))
        return z
    sols = [x for x in range(-200, 201) if seq_from(x)[i - 1] == T]
    assert sols == [a2]
    ch, an = mcb(r, ans, [s[i - 2] + T, T + a2, s[i + 1], T * 2, ans - a1])
    return dict(type="mc", prompt="수열 {a_{n}}이 모든 자연수 n에 대하여 %s을 만족시키고 a_{1} = %d, a_{%d} = %d일 때, a_{%d}의 값은?" % (rule, a1, i, T, i + 1),
                choices=ch, answer=an, why="a_{2} = x로 놓고 차례로 구하면 a_{%d}의 값이 x에 대한 일차식 → x = %d. 수열은 %s이므로 a_{%d} = %d." % (i, a2, ", ".join(map(str, s[:i + 1])), i + 1, ans),
                topic="이웃한 세 항의 관계", level="상")


def q11(r):
    """모의고사형: 홀짝에 따라 정의된 수열"""
    while True:
        p = r.choice([3, 5, 7])
        c = r.randint(6, 40)
        m = r.randint(25, 60)
        seq = [c]
        for _ in range(m + 3):
            x = seq[-1]
            seq.append(x // 2 if x % 2 == 0 else x + p)
        if len(set(seq[:6])) == 6 and seq[m - 1] >= 3:
            break
    ans = seq[m - 1]
    ch, an = mcb(r, ans, [seq[m - 2], seq[m], seq[m + 1], seq[m + 2], c], fmt=str, lo=0)
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 다음을 만족시킬 때, a_{%d}의 값은?" % (c, m),
                box={"title": "", "lines": ["a_{n+1} = [[a_{n}/2]] (a_{n}이 짝수일 때)", "a_{n+1} = a_{n} + %d (a_{n}이 홀수일 때)" % p]},
                choices=ch, answer=an,
                why="차례로 %s, ⋯로 되풀이되므로 a_{%d} = %d." % (", ".join(map(str, seq[:12])), m, ans), topic="수열의 귀납적 정의(홀짝)", level="상")


BOGI = ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q12(r):
    """모의고사형 <보기>: a_{n+1} = 1/(1 − a_{n}) 의 주기 3"""
    c = F(r.choice([2, 3, 4, -1, -2, -3]))
    seq = run1(c, lambda x, n: 1 / (1 - x), 200)
    cyc = seq[:3]
    assert len(set(cyc)) == 3 and all(seq[i] == seq[i + 3] for i in range(150))
    pos = _POS[0] % 5; _POS[0] += 1
    truth = {x: False for x in "ㄱㄴㄷ"}
    for x in BOGI[pos].split(", "):
        truth[x] = True
    # ㄱ
    g = "모든 자연수 n에 대하여 a_{n+3} = a_{n}이다." if truth["ㄱ"] else "모든 자연수 n에 대하여 a_{n+2} = a_{n}이다."
    gap = 3 if truth["ㄱ"] else 2
    assert all(seq[i + gap] == seq[i] for i in range(100)) == truth["ㄱ"]
    # ㄴ
    t = r.randint(20, 99)
    v = seq[t - 1] if truth["ㄴ"] else [x for x in cyc if x != seq[t - 1]][r.randrange(2)]
    n_ = "a_{%d} = %s이다." % (t, fs(v).replace("-", "−"))
    assert (seq[t - 1] == v) == truth["ㄴ"]
    # ㄷ
    N = 3 * r.randint(5, 20) + r.choice([0, 1])
    S = sum(seq[:N])
    sv = S if truth["ㄷ"] else S + r.choice([cyc[0], cyc[1], cyc[2], F(1), F(-1)])
    if not truth["ㄷ"] and sv == S:
        sv = S + 1
    d = "%s a_{k} = %s이다." % (SIG(N), fs(sv).replace("-", "−"))
    assert (sum(seq[:N]) == sv) == truth["ㄷ"]
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %s이고 모든 자연수 n에 대하여 a_{n+1} = [[1/1 − a_{n}]]을 만족시킬 때, <보기>에서 옳은 것만을 있는 대로 고른 것은?" % fs(c).replace("-", "−"),
                box={"title": "보기", "lines": ["ㄱ. " + g, "ㄴ. " + n_, "ㄷ. " + d]}, choices=list(BOGI), answer=str(pos + 1),
                why="a_{1}, a_{2}, a_{3} = %s이고 이후 이 세 값이 차례로 되풀이(주기 3). 한 주기의 합 %s. 옳은 것: %s." % (", ".join(M(x) for x in cyc), M(sum(cyc)), BOGI[pos]),
                topic="주기를 갖는 수열", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        i, j = r.choice([(2, 6), (3, 7), (2, 5), (4, 9), (3, 8)])
        u, d = r.randint(-10, 15), r.choice([x for x in range(-4, 6) if x])
        a1 = u - (i - 1) * d
        w = a1 + (j - 1) * d
        m = r.randint(8, 20)
        ans = sum(a1 + (k - 1) * d for k in range(1, m + 1))
        if ans != 0:
            break
    return dict(type="short", prompt="수열 {a_{n}}이 모든 자연수 n에 대하여 a_{n+2} − a_{n+1} = a_{n+1} − a_{n}을 만족시키고 a_{%d} = %s, a_{%d} = %s일 때, %s a_{k}의 값을 구하시오." % (i, M(u), j, M(w), SIG(m)),
                answer=M(ans), accept=[str(ans), M(ans)],
                why="등차수열, 공차 %s, a_{1} = %s. 합 = [[%d{2 × %s + %d × %s}/2]] = %s." % (M(d), M(a1), m, P(a1), m - 1, P(d), M(ans)),
                topic="이웃한 세 항(등차)", level="중")


def s14(r):
    while True:
        p, q, c = r.choice([2, 4, 6]), r.randint(-3, 5), r.randint(-5, 8)
        if p + q > 0:
            break
    seq = run1(c, lambda x, n: x + p * n + q, 60)
    A, B, C = F(p, 2), q - F(p, 2), c - q
    for n in range(1, 60):
        assert seq[n - 1] == A * n * n + B * n + C
    t = r.randint(10, 20)
    gen = poly([A, B, C])
    step = poly([p, q])
    stepk = poly([p, q], "k")
    return dict(type="essay", prompt="수열 {a_{n}}이 a_{1} = %s이고 모든 자연수 n에 대하여 a_{n+1} = a_{n} + %s 만족시킬 때, 일반항 a_{n}과 a_{%d}의 값을 구하시오. (풀이 과정을 쓰시오.)" % (M(c), J(step, "을를"), t),
                answer="a_{n} = %s, a_{%d} = %s" % (gen, t, M(seq[t - 1])), h=56,
                model="n ≥ 2일 때 a_{n} = a_{1} + %s (%s) = %s + %d × [[(n − 1)n/2]]%s = %s (n = 1일 때도 성립). a_{%d} = %s." % (
                    SIG("n−1"), stepk, M(c), p, "" if q == 0 else " %s(n − 1)" % ("+ " if q == 1 else "− " if q == -1 else sgn(q) + " × "), gen, t, M(seq[t - 1])),
                keyPoints=["a_{n} = a_{1} + ∑ (%s)" % stepk, "a_{n} = %s" % gen, "a_{%d} = %s" % (t, M(seq[t - 1]))],
                rubric=[{"text": "n ≥ 2일 때 a_{n} = a_{1} + %s (%s) 로 나타냄" % (SIG("n−1"), stepk), "points": 3},
                        {"text": "일반항 a_{n} = %s (n = 1일 때도 성립 확인)" % gen, "points": 3},
                        {"text": "a_{%d} = %s" % (t, M(seq[t - 1])), "points": 2}],
                topic="a_{n+1} = a_{n} + f(n)", level="중상")


PROOF = [  # (등식, (ⅰ) 좌변 값, 더하는 항(k+1번째), 더한 뒤 정리, term, lsum)
    ("1 + 2 + 3 + ⋯ + n = [[n(n + 1)/2]]", "k + 1", "[[k(k + 1)/2]] + (k + 1) = [[(k + 1)(k + 2)/2]]", lambda i: F(i), lambda n: F(n * (n + 1), 2)),
    ("2 + 4 + 6 + ⋯ + 2n = n(n + 1)", "2(k + 1)", "k(k + 1) + 2(k + 1) = (k + 1)(k + 2)", lambda i: F(2 * i), lambda n: F(n * (n + 1))),
    ("1 + 3 + 5 + ⋯ + (2n − 1) = n^2", "2k + 1", "k^2 + (2k + 1) = (k + 1)^2", lambda i: F(2 * i - 1), lambda n: F(n * n)),
    ("1 + 2 + 2^2 + ⋯ + 2^(n−1) = 2^n − 1", "2^k", "(2^k − 1) + 2^k = 2^(k+1) − 1", lambda i: F(2 ** (i - 1)), lambda n: F(2 ** n - 1)),
    ("1 × 2 + 2 × 3 + ⋯ + n(n + 1) = [[n(n + 1)(n + 2)/3]]", "(k + 1)(k + 2)", "[[k(k + 1)(k + 2)/3]] + (k + 1)(k + 2) = [[(k + 1)(k + 2)(k + 3)/3]]",
     lambda i: F(i * (i + 1)), lambda n: F(n * (n + 1) * (n + 2), 3)),
    ("1^2 + 2^2 + ⋯ + n^2 = [[n(n + 1)(2n + 1)/6]]", "(k + 1)^2", "[[k(k + 1)(2k + 1)/6]] + (k + 1)^2 = [[(k + 1)(k + 2)(2k + 3)/6]]",
     lambda i: F(i * i), lambda n: F(n * (n + 1) * (2 * n + 1), 6)),
    ("1 + 3 + 3^2 + ⋯ + 3^(n−1) = [[3^n − 1/2]]", "3^k", "[[3^k − 1/2]] + 3^k = [[3^(k+1) − 1/2]]", lambda i: F(3 ** (i - 1)), lambda n: F(3 ** n - 1, 2)),
]
for _t, _a, _b, term, lsum in PROOF:
    for n in range(1, 15):
        assert sum(term(i) for i in range(1, n + 1)) == lsum(n)
ADDJ = {"k + 1": "을", "2(k + 1)": "을", "2k + 1": "을", "2^k": "를", "(k + 1)(k + 2)": "를", "(k + 1)^2": "을", "3^k": "를"}


def s15(r):
    txt, add, after, term, lsum = PROOF[r.randrange(len(PROOF))]
    assert term(1) == lsum(1)
    v1 = plain(term(1))
    prompt = ("다음은 모든 자연수 n에 대하여 등식\n%s ⋯ ㉠\n이 성립함을 수학적 귀납법으로 증명하는 과정이다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) n = 1일 때 ㉠이 성립함을 보이시오.\n(2) n = k일 때 ㉠이 성립한다고 가정하고, n = k + 1일 때도 ㉠이 성립함을 보이시오.") % txt
    return dict(type="essay", prompt=prompt, answer="증명 (1) 양변 %s (2) 양변에 %s 더해 정리" % (v1, add), h=66,
                model="(1) n = 1일 때 (좌변) = %s, (우변) = %s이므로 성립한다. (2) n = k일 때 성립한다고 가정하고 양변에 %s%s 더하면 %s. 이것은 ㉠의 n에 k + 1을 넣은 식이므로 n = k + 1일 때도 성립한다." % (
                    v1, v1, add, ADDJ[add], after),
                keyPoints=["n = 1: 양변 %s" % v1, "n = k 가정", "%s 더함" % add, "n = k + 1 꼴로 정리"],
                rubric=[{"text": "(1) n = 1일 때 좌변과 우변이 모두 %s임을 계산" % v1, "points": 2},
                        {"text": "(2) n = k일 때 ㉠이 성립한다고 가정하는 식을 씀", "points": 2},
                        {"text": "양변에 (k + 1)번째 항 %s 더함" % (add + ADDJ[add]), "points": 3},
                        {"text": "우변을 정리한 결과: %s" % after.split(" = ")[-1], "points": 2},
                        {"text": "n = k + 1일 때도 성립한다고 결론", "points": 1}],
                topic="수학적 귀납법(증명)", level="상")


def s16(r):
    """최상(모의고사형): a_{n+1} = a_{n}/(1 + d a_{n}) → 1/a_{n} 등차 → ∑ a_{k}a_{k+1} 분수 꼴 합"""
    b, d, m = r.randint(1, 5), r.randint(1, 4), r.randint(6, 15)
    seq = run1(F(1, b), lambda x, n: x / (1 + d * x), m + 2)
    for n in range(1, m + 3):
        assert seq[n - 1] == F(1, d * n + b - d)
    ans = sum(seq[k - 1] * seq[k] for k in range(1, m + 1))
    assert ans == F(1, d) * (F(1, b) - F(1, b + d * m))
    inv = poly([d, b - d])
    a1s = "[[1/%d]]" % b if b > 1 else "1"
    rule = "[[a_{n}/1 + a_{n}]]" if d == 1 else "[[a_{n}/1 + %da_{n}]]" % d
    prompt = ("수열 {a_{n}}이 a_{1} = %s이고 모든 자연수 n에 대하여 a_{n+1} = %s을 만족시킬 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 일반항 a_{n}을 구하시오.\n(2) %s a_{k}a_{k+1}의 값을 구하시오.") % (a1s, rule, SIG(m))
    an_ = "[[1/%s]]" % inv
    return dict(type="essay", prompt=prompt, answer="(1) a_{n} = %s (2) %s" % (an_, plain(ans)), h=76,
                model="(1) 양변의 역수를 취하면 [[1/a_{n+1}]] = [[1/a_{n}]] + %d이므로 {[[1/a_{n}]]}은 첫째항 %d, 공차 %d인 등차수열. [[1/a_{n}]] = %s, a_{n} = %s. "
                      "(2) a_{k}a_{k+1} = [[1/(%s)(%s)]] = [[1/%d]]([[1/%s]] − [[1/%s]]). 합 = [[1/%d]]([[1/%d]] − [[1/%d]]) = %s." % (
                          d, b, d, inv, an_, poly([d, b - d], "k"), poly([d, b], "k"), d, poly([d, b - d], "k"), poly([d, b], "k"), d, b, b + d * m, plain(ans)),
                keyPoints=["역수가 등차수열(공차 %d)" % d, "a_{n} = %s" % an_, "부분분수", "답 %s" % plain(ans)],
                rubric=[{"text": "역수를 취해 [[1/a_{n+1}]] − [[1/a_{n}]] = %d (일정)임을 보임" % d, "points": 3},
                        {"text": "(1) a_{n} = %s" % an_, "points": 3},
                        {"text": "a_{k}a_{k+1} = [[1/%d]]([[1/%s]] − [[1/%s]]) 로 부분분수 변형" % (d, poly([d, b - d], "k"), poly([d, b], "k")), "points": 3},
                        {"text": "지워지고 남는 항을 찾아 [[1/%d]]([[1/%d]] − [[1/%d]]) 꼴로 정리" % (d, b, b + d * m), "points": 3},
                        {"text": "(2) 답 %s" % plain(ans), "points": 2}],
                topic="귀납적 정의와 분수 꼴의 합", level="최상")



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
