#!/usr/bin/env python3
"""대수-07 「여러 가지 수열」(s-seqsum) ④ 도전·킬러 20회분 — 2층 킬러 출제 K2팀 (2026-12-18).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다.
단원 범위: ∑ 와 성질, 거듭제곱의 합, 분수·무리식 꼴 합, 계차수열, 여러 가지 수열의 합. 점화식·수학적 귀납법은 넣지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
from math import gcd, isqrt

META = dict(unit="s-seqsum", tag="대수-07", title="여러 가지 수열", grade="대수")
# ---- K2팀 ④ 도전 공용 조각 (생성기마다 복사 — 공용 모듈을 새로 만들지 않는다) ----
_SLOT = [0, 0, 0, 0, 0]


def mcx(r, ans, cands):
    """ans·cands = (값, 보기 글) 쌍. 값 순서로 보기 5개, 정답 자리(①~⑤)는 지금까지 덜 쓰인 자리부터."""
    v0 = float(ans[0])
    seen = {ans[1]}
    lows, highs = [], []
    for v, s in cands:
        if s in seen or abs(float(v) - v0) < 1e-9 or any(abs(float(v) - float(w)) < 1e-9 for w, _ in lows + highs):
            continue
        seen.add(s)
        (lows if float(v) < v0 else highs).append((v, s))
    lows.sort(key=lambda x: -float(x[0])); highs.sort(key=lambda x: float(x[0]))
    feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
    assert feas, ("보기 후보 부족", ans, cands)
    m = min(_SLOT[t] for t in feas)
    t = r.choice([t for t in feas if _SLOT[t] == m])
    _SLOT[t] += 1
    pick = r.sample(lows[:t + 1], t) + r.sample(highs[:5 - t], 4 - t)
    opts = sorted(pick + [ans], key=lambda x: float(x[0]))
    return [s for _, s in opts], str(opts.index(ans) + 1)


def N(x):
    return fs(x).replace("-", "−")


def ints(r, ans, extra=(), span=6, pos=False):
    c = [(v, N(v)) for v in extra if not pos or v > 0]
    c += [(ans + d, N(ans + d)) for d in range(-span, span + 1) if d and (not pos or ans + d > 0)]
    return mcx(r, (ans, N(ans)), c)


def jo(x, a, b):
    return a if str(x)[-1] in "013678" else b


def SIG(hi, v="k", lo=1):
    return "∑_{%s=%s}^{%s}" % (v, lo, hi)


def poly(cs, x="n"):
    """[A, B, C] → An^2 + Bn + C (정수 계수)"""
    deg = len(cs) - 1
    out = []
    for i, c in enumerate(cs):
        e = deg - i
        if c == 0:
            continue
        mag = abs(c)
        body = str(mag) if e == 0 else ("" if mag == 1 else str(mag)) + x + ("^%d" % e if e > 1 else "")
        out.append((("−" if c < 0 else "") + body) if not out else (("− " if c < 0 else "+ ") + body))
    return " ".join(out) if out else "0"


# 1. S_n = pn^2 + qn + r 에서 ∑ 1/(a_k a_{k+1}) (상수항이 있으면 첫째항만 따로)
def q1(r):
    while True:
        p = r.randint(1, 3); q = r.randint(-p + 1, 6); r0 = r.choice([0, 0, r.randint(-3, 4)])
        a1 = p + q + r0
        a = lambda n: a1 if n == 1 else 2 * p * n + q - p
        if a1 <= 0 or a(2) <= 0:
            continue
        m = r.randint(6, 15)
        ans = sum(F(1, a(k) * a(k + 1)) for k in range(1, m + 1))
        if r0:
            tele = F(1, a(1) * a(2)) + F(1, 2 * p) * (F(1, a(2)) - F(1, a(m + 1)))
        else:
            tele = F(1, 2 * p) * (F(1, a(1)) - F(1, a(m + 1)))
        assert tele == ans
        if ans.denominator > 600:
            continue
        break
    naive = lambda n: 2 * p * n + q - p
    ex = [sum(F(1, naive(k) * naive(k + 1)) for k in range(1, m + 1)) if naive(1) > 0 else ans * 2,
          sum(F(1, a(k) * a(k + 1)) for k in range(1, m)), sum(F(1, a(k) * a(k + 1)) for k in range(1, m + 2)),
          ans * 2, ans * 2 * p if p > 1 else ans * 3, ans / 2, (F(1, a(1)) - F(1, a(m + 1))), ans + F(1, a(1) * a(2))]
    ch, an = mcx(r, (ans, fs(ans)), [(v, fs(v)) for v in ex if v > 0])
    Sx = poly([p, q, r0])
    return dict(type="mc", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = %s일 때, %s [[1/a_{k}a_{k+1}]]의 값은?" % (Sx, SIG(m)),
                choices=ch, answer=an, topic="분수 꼴의 합(S_n과 a_n)",
                why="a_{1} = S_{1} = %d, n ≥ 2일 때 a_{n} = S_{n} − S_{n−1} = %s%s. 부분분수로 나누어 더하면 %s" % (a1, poly([2 * p, q - p]), "(첫째항은 이 식과 다르므로 따로 더한다)" if r0 else "", plain(ans)))


# 2. 등차수열의 무리식 꼴 합 — 합이 자연수가 되는 L 이하의 모든 m (Z조 2라운드: 4점 수준으로 올림)
#    a_1 = t^2, 공차 d → 합 = (√{a_{m+1}} − t)/d. 자연수 ⇔ a_{m+1} = j^2 이고 j − t 가 d 의 양의 배수.
#    함정: j^2 ≡ t^2 (mod d) 이지만 j ≢ t (mod d) 인 m (제곱수이지만 합은 분수)
def q2(r):
    while True:
        d = r.randint(2, 6); t = r.randint(1, 5); L = r.randint(25, 90)
        a = lambda n: t * t + (n - 1) * d
        good, sq = [], []
        for m in range(1, L + 1):
            j = isqrt(a(m + 1))
            if j * j == a(m + 1):
                sq.append(m)
                if (j - t) % d == 0:
                    good.append(m)
        trap = [m for m in sq if m not in good]
        ans = sum(good)
        if not (3 <= len(good) <= 6 and trap and ans <= 1500):
            continue
        i, j2 = sorted(r.sample(range(2, 9), 2))
        break
    nxt = next(m for m in range(L + 1, 10 * L) if isqrt(a(m + 1)) ** 2 == a(m + 1) and (isqrt(a(m + 1)) - t) % d == 0)
    ex = [sum(sq), ans - good[-1], ans + nxt, ans - good[0], sum(sq) - trap[0], ans + trap[0]]
    ch, an = ints(r, ans, [e for e in ex if e > 0 and e != ans], 3, pos=True)
    term = "[[1/√{a_{k}} + √{a_{k+1}}]]"
    return dict(type="mc", prompt="등차수열 {a_{n}}에 대하여 a_{%d} = %d, a_{%d} = %d이다. %s %s의 값이 자연수가 되도록 하는 %d 이하의 모든 자연수 m의 값의 합은?" % (i, a(i), j2, a(j2), SIG("m"), term, L),
                choices=ch, answer=an, topic="무리식 꼴의 합(자연수 조건)",
                why="공차 %d, a_{1} = %d. 분모를 유리화하면 [[√{a_{k+1}} − √{a_{k}}/%d]] → 합 = [[√{a_{m+1}} − %d/%d]]. 자연수이려면 a_{m+1}이 제곱수 j^2이고 j − %d%s %d의 배수 → m = %s (제곱수이지만 합이 분수인 m = %s%s 제외) → 합 %d"
                    % (d, t * t, d, t, d, t, jo(t, "이", "가"), d, ", ".join(map(str, good)), ", ".join(map(str, trap)), jo(trap[-1], "은", "는"), ans))


# 3. 계차수열이 일차식인 수열의 최솟값
def q3(r):
    while True:
        p = r.randint(1, 4); q = r.randint(6, 32); A0 = r.randint(-15, 40)
        a = lambda n: A0 + sum(p * k - q for k in range(1, n))
        vals = [a(n) for n in range(1, 80)]
        ans = min(vals); nstar = vals.index(ans) + 1
        if nstar >= 4 and abs(ans) <= 600 and ans != A0:
            break
    # 닫힌 식으로 다시 확인
    assert all(a(n) == A0 + p * n * (n - 1) // 2 - q * (n - 1) for n in range(1, 60))
    wrong = A0 + sum(p * k - q for k in range(1, nstar + 1))           # 계차를 n항까지 더한 실수
    ex = [a(nstar - 1), a(nstar + 1), wrong, a(nstar) - p, ans + q, a(nstar - 2), a(nstar + 2)]
    ch, an = ints(r, ans, ex, 4)
    return dict(type="mc", prompt="수열 {a_{n}}의 계차수열을 {b_{n}}이라 하자. a_{1} = %s이고 b_{n} = %s일 때, a_{n}의 최솟값은?" % (N(A0), poly([p, -q])),
                choices=ch, answer=an, topic="계차수열",
                why="n ≥ 2일 때 a_{n} = a_{1} + %s b_{k} = %s + %s. b_{n} < 0인 동안 줄어들다가 b_{n} ≥ 0부터 늘어나므로 n = %d일 때 최소 %d" % (SIG("n − 1"), N(A0), "[[%d(n − 1)n/2]] − %d(n − 1)" % (p, q) if p > 1 else "[[(n − 1)n/2]] − %d(n − 1)" % q, nstar, ans))


# 4. ∑ k a_k = n(n+1)(An+B)/C 에서 ∑ a_k 또는 ∑ a_{2k}
def q4(r):
    while True:
        u = r.randint(1, 5); v = r.randint(-4, 6)
        if v == 0 and u == 1:
            continue
        A2, B2, C2 = 2 * u, u + 3 * v, 6
        g = gcd(gcd(A2, abs(B2)), C2) if B2 else gcd(A2, C2)
        A2, B2, C2 = A2 // g, B2 // g, C2 // g
        P = lambda n: F(n * (n + 1) * (A2 * n + B2), C2)
        an = lambda n: u * n + v
        assert all(P(n) == sum(k * an(k) for k in range(1, n + 1)) for n in range(1, 30))
        m = r.randint(8, 20); kind = r.choice(["s", "even"])
        ans = sum(an(k) for k in range(1, m + 1)) if kind == "s" else sum(an(2 * k) for k in range(1, m + 1))
        if 0 < ans <= 999:
            break
    inner = poly([A2, B2])
    Ptxt = "n(n + 1)(%s)" % inner if inner != "n" else "n^2(n + 1)"
    if C2 > 1:
        Ptxt = "[[%s/%d]]" % (Ptxt, C2)
    ask = "%s a_{k}" % SIG(m) if kind == "s" else "%s a_{2k}" % SIG(m)
    wr = lambda n: F(P(n), n)                                           # a_n = P(n)/n 로 착각
    ex = [sum(an(k) for k in range(1, m + 2)) if kind == "s" else sum(an(2 * k) for k in range(1, m + 2)),
          sum(an(k) for k in range(1, m)) if kind == "s" else sum(an(2 * k) for k in range(1, m)),
          int(P(m) / m) if P(m) % m == 0 else ans + u, ans + m, ans - m, ans + u * m, sum(an(k) for k in range(1, 2 * m + 1)) if kind == "even" else ans + 2 * m]
    ch, a_ = ints(r, ans, [e for e in ex if e > 0], 5, pos=True)
    return dict(type="mc", prompt="수열 {a_{n}}이 있다. 모든 자연수 n에 대하여 %s ka_{k} = %s일 때, %s의 값은?" % (SIG("n"), Ptxt, ask),
                choices=ch, answer=a_, topic="∑의 성질(합에서 일반항 구하기)",
                why="n ≥ 2일 때 na_{n} = (n까지의 합) − (n − 1까지의 합) → a_{n} = %s (n = 1에서도 성립). 따라서 구하는 값 %d" % (poly([u, v]), ans))


# 5. ∑ |k^2 − sk + t|
def q5(r):
    while True:
        s = r.randint(5, 17); t = r.randint(2, s * s // 4 - 1)
        disc = s * s - 4 * t
        if disc <= 0:
            continue
        Nn = r.randint(8, 16)
        neg = [k for k in range(1, Nn + 1) if k * k - s * k + t < 0]
        ans = sum(abs(k * k - s * k + t) for k in range(1, Nn + 1))
        if len(neg) >= 3 and max(neg) < Nn - 1 and 50 <= ans <= 999 and min(neg) > 1:
            break
    return dict(type="short", prompt="%s |k^2 − %dk + %d|의 값을 구하시오." % (SIG(Nn), s, t),
                answer=str(ans), topic="절댓값 기호가 있는 ∑",
                why="k = %d, ⋯, %d일 때 k^2 − %dk + %d < 0이므로 그 구간만 부호를 바꾸어 더한다: (전체 합) − 2 × (음수 구간의 합) = %d" % (min(neg), max(neg), s, t, ans))


# 6. 군수열 — 첫째항부터 제N항까지의 합
def group_seq(kind, upto):
    out = []
    g = 1
    while len(out) < upto:
        if kind == "A":
            out += list(range(1, g + 1))
        elif kind == "B":
            out += [g] * g
        elif kind == "C":
            out += list(range(g, 0, -1))
        else:
            out += [2 * i - 1 for i in range(1, g + 1)]
        g += 1
    return out


def q6(r):
    while True:
        kind = r.choice("ABCD"); Nn = r.randint(25, 75)
        seq = group_seq(kind, Nn + 5)
        tri = {g * (g + 1) // 2 for g in range(1, 20)}
        ans = sum(seq[:Nn])
        if Nn not in tri and 50 <= ans <= 999:
            break
    show = ", ".join(map(str, group_seq(kind, 10)[:10]))
    g = max(x for x in range(1, 20) if x * (x + 1) // 2 <= Nn)
    return dict(type="short", prompt="다음과 같이 규칙적으로 나열된 수열에서 첫째항부터 제%d항까지의 합을 구하시오.\n%s, ⋯" % (Nn, show),
                answer=str(ans), topic="군수열",
                why="군으로 묶으면 제g군은 g개. 제%d군까지 %d개이므로 제%d항은 제%d군의 %d번째. 군별 합을 ∑로 더하고 남은 항을 더하면 %d" % (g, g * (g + 1) // 2, Nn, g + 1, Nn - g * (g + 1) // 2, ans))


# 7. ∑ [log_b k] 또는 ∑ [√k]
def q7(r):
    while True:
        kind = r.choice(["log2", "log3", "sqrt"])
        Nn = r.randint(30, 160)
        if kind == "log2":
            f = lambda k: k.bit_length() - 1
            txt = "[log₂k]"
        elif kind == "log3":
            def f(k):
                e = 0
                while 3 ** (e + 1) <= k:
                    e += 1
                return e
            txt = "[log₃k]"
        else:
            f = isqrt; txt = "[√{k}]"
        ans = sum(f(k) for k in range(1, Nn + 1))
        if 60 <= ans <= 999 and f(Nn) == f(Nn + 1):
            break
    return dict(type="short", prompt="실수 x에 대하여 x보다 크지 않은 최대의 정수를 [x]라 할 때, %s %s의 값을 구하시오." % (SIG(Nn), txt),
                answer=str(ans), topic="여러 가지 수열의 합(최대 정수)",
                why="[ ] 안의 값이 같은 k끼리 묶어 (값) × (개수)를 더한다 → %d" % ans)


# 8. 정수 등차수열: a_1 자연수, ∑ a_k = 0, ∑ |a_k| ≤ L → 가능한 a_1 의 합
def q8(r):
    while True:
        Nn = r.randint(6, 15); L = r.randint(60, 400)
        sols = []
        for d in range(-L, L + 1):
            for a1 in range(1, L + 1):
                if 2 * a1 + (Nn - 1) * d != 0:
                    continue
                a = [a1 + (k - 1) * d for k in range(1, Nn + 1)]
                assert sum(a) == 0
                if sum(abs(x) for x in a) <= L:
                    sols.append(a1)
        ans = sum(sols)
        if 3 <= len(sols) <= 8 and 10 <= ans <= 999:
            break
    return dict(type="short", prompt="모든 항이 정수인 등차수열 {a_{n}}이 다음 조건을 만족시킬 때, 가능한 모든 a_{1}의 값의 합을 구하시오.",
                box={"title": "", "lines": ["(가) a_{1}은 자연수이다.", "(나) %s a_{k} = 0" % SIG(Nn), "(다) %s |a_{k}| ≤ %d" % (SIG(Nn), L)]},
                answer=str(ans), topic="∑와 등차수열(경우 세기)",
                why="(나)에서 2a_{1} + %dd = 0 → a_{1} = %s(−d)%s. (다)의 합을 d로 나타내어 조건을 만족시키는 a_{1} = %s → %d" % (Nn - 1, fs(F(Nn - 1, 2)), " (a_{1}이 정수이려면 d는 짝수)" if Nn % 2 == 0 else "", ", ".join(map(str, sols)), ans))


# 9. f(n) = √n 에 가장 가까운 정수
def near(n):
    m = isqrt(n)
    return m if n - m * m <= m else m + 1       # n − m^2 ≤ m ⇔ √n < m + 1/2


def q9(r):
    kind = r.choice(["sum", "inv"])
    if kind == "sum":
        while True:
            Nn = r.randint(20, 75)
            ans = sum(near(k) for k in range(1, Nn + 1))
            if ans <= 999 and near(Nn) == near(Nn + 1):
                break
        pr = "자연수 n에 대하여 √{n}에 가장 가까운 정수를 f(n)이라 할 때, %s f(k)의 값을 구하시오." % SIG(Nn)
        why = "f(n) = m인 n은 m^2 − m + 1부터 m^2 + m까지 2m개 → 묶어서 더하면 %d" % ans
    else:
        while True:
            T = r.randint(6, 40)
            part = F(0); hits = []
            for n in range(1, 3000):
                part += F(1, near(n))
                if part == T:
                    hits.append(n)
            if len(hits) == 1 and hits[0] <= 999:
                break
        ans = hits[0]
        pr = "자연수 n에 대하여 √{n}에 가장 가까운 정수를 f(n)이라 할 때, %s [[1/f(k)]] = %d%s 만족시키는 자연수 m의 값을 구하시오." % (SIG("m"), T, jo(T, "을", "를"))
        why = "f(n) = m인 n은 2m개이므로 그 묶음의 합은 2. %s → m = %d" % ("%d%s 짝수 → 묶음 %d개를 꼭 채울 때" % (T, jo(T, "은", "는"), T // 2) if T % 2 == 0 else "%d%s 홀수 → 묶음 %d개 뒤에 다음 묶음의 절반(%d개)을 더할 때" % (T, jo(T, "은", "는"), T // 2, T // 2 + 1), ans)
    return dict(type="short", prompt=pr, answer=str(ans), topic="여러 가지 수열의 합(가까운 정수)", why=why)


# 10. 각 항이 정해진 네 값 중 하나, ∑a, ∑a^2 → ∑a^3 의 최댓값/최솟값
SETS = [(-1, 0, 1, 2), (-2, -1, 0, 1), (-1, 0, 2, 3), (-2, 0, 1, 2)]


def q10(r):
    while True:
        vs = r.choice(SETS); Nn = r.randint(10, 20)
        cnt = [r.randint(0, Nn) for _ in range(4)]
        if sum(cnt) != Nn:
            continue
        S1 = sum(c * v for c, v in zip(cnt, vs)); S2 = sum(c * v * v for c, v in zip(cnt, vs))
        s3 = set()
        for w in range(Nn + 1):
            for x in range(Nn + 1 - w):
                for y in range(Nn + 1 - w - x):
                    z = Nn - w - x - y
                    c = (w, x, y, z)
                    if sum(ci * v for ci, v in zip(c, vs)) == S1 and sum(ci * v * v for ci, v in zip(c, vs)) == S2:
                        s3.add(sum(ci * v ** 3 for ci, v in zip(c, vs)))
        if len(s3) < 3:
            continue
        kind = r.choice(["최댓값", "최솟값"])
        ans = max(s3) if kind == "최댓값" else min(s3)
        if 1 <= ans <= 999:
            break
    vtxt = ", ".join(N(v) for v in vs)
    return dict(type="short", prompt="수열 {a_{n}}의 첫째항부터 제%d항까지의 각 항은 %s 중 하나이다. %s a_{k} = %s, %s (a_{k})^2 = %d일 때, %s (a_{k})^3의 %s을 구하시오." % (Nn, vtxt, SIG(Nn), N(S1), SIG(Nn), S2, SIG(Nn), kind),
                answer=str(ans), topic="조건을 만족하는 수열의 합(최대·최소)",
                why="각 값이 나오는 개수를 미지수로 두면 개수의 합 = %d, ∑a_{k} = %s, ∑(a_{k})^2 = %d → 한 개수로 나머지를 나타내고 0 이상인 정수 범위에서 ∑(a_{k})^3 = %s 중 %s %d" % (Nn, N(S1), S2, ", ".join(map(str, sorted(s3))), kind, ans))


if __name__ == "__main__":
    run_chal(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10])
