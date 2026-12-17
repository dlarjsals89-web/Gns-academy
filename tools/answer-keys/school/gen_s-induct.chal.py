#!/usr/bin/env python3
"""대수-08 「수학적 귀납법」(s-induct) ④ 도전·킬러 20회분 — 2층 킬러 출제 K2팀 (2026-12-18).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다.
단원 범위: 수열의 귀납적 정의(점화식), 수학적 귀납법(증명 빈칸)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
import sympy as sp

META = dict(unit="s-induct", tag="대수-08", title="수학적 귀납법", grade="대수")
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


def fr_choices(r, ans, extra, span=3):
    c = [(F(v), N(v)) for v in extra]
    if F(ans).denominator == 1:
        c += [(ans + d, N(ans + d)) for d in range(-span, span + 1) if d]
    return mcx(r, (F(ans), N(ans)), c)


def jo(x, a, b):
    return a if str(x)[-1] in "013678" else b


def sg(c):
    """+ c / − c (0 이면 빈 글)"""
    return "" if c == 0 else (" + %d" % c if c > 0 else " − %d" % -c)


def SIG(hi, v="k", lo=1):
    return "∑_{%s=%s}^{%s}" % (v, lo, hi)


def lin(p, q, x="n"):
    s = ("" if p == 1 else str(p)) + x
    if q:
        s += (" + %d" % q) if q > 0 else (" − %d" % -q)
    return s


# 1. (n + u + 2)a_{n+1} = (n + u)a_n → 곱으로 일반항 → ∑a_k(부분분수) 또는 ∑1/a_k(거듭제곱의 합)  (Z조 2라운드: 4점 수준으로 올림)
def q1(r):
    while True:
        u = r.choice([0, 1, 2]); w = u + 2; c = r.randint(1, 6); m = r.randint(8, 20); kind = r.choice(["sum", "inv"])
        a = [None, F(c)]
        for n in range(1, m + 4):
            a.append(a[n] * F(n + u, n + w))
        S = lambda t: sum((a[k] if kind == "sum" else 1 / a[k]) for k in range(1, t + 1))
        ans = S(m)
        # 일반항 a_n = c(1+u)(2+u)/((n+u)(n+u+1)) 와 대조
        assert all(a[n] == F(c * (1 + u) * (2 + u), (n + u) * (n + u + 1)) for n in range(1, m + 3))
        if kind == "sum":
            assert ans == F(c * (2 + u) * m, m + u + 1)
        if ans.denominator <= 60 and ans.numerator <= 5000:
            break
    if kind == "sum":
        ex = [S(m - 1), S(m + 1), S(m - 2), S(m + 2), F(c * (2 + u)), F(c * (2 + u) * m, m + u), F(c * (2 + u) * m, m + u + 2), F(c * (1 + u) * m, m + u + 1)]
        ask = "%s a_{k}" % SIG(m)
        why = "a_{n} = a_{1} × [[%d/%d]] × [[%d/%d]] × ⋯ × [[n − 1 + %d/n + %d]] = [[%d/(n + %d)(n + %d)]] → 부분분수로 나누어 더하면 %s" % (
            1 + u, 3 + u, 2 + u, 4 + u, u, u + 1, c * (1 + u) * (2 + u), u, u + 1, plain(ans)) if u else \
            "a_{n} = a_{1} × [[1/3]] × [[2/4]] × ⋯ × [[n − 1/n + 1]] = [[%d/n(n + 1)]] → 부분분수로 나누어 더하면 %s" % (2 * c, plain(ans))
    else:
        ex = [S(m - 1), S(m + 1), S(m - 2), S(m + 2), ans * 2, ans / 2, ans + 1, ans - 1]
        ask = "%s [[1/a_{k}]]" % SIG(m)
        why = "a_{n} = [[%d/(n + %d)(n + %d)]] (곱으로 약분) → [[1/a_{k}]] = [[(k + %d)(k + %d)/%d]] → 자연수 거듭제곱의 합으로 더하면 %s" % (
            c * (1 + u) * (2 + u), u, u + 1, u, u + 1, c * (1 + u) * (2 + u), plain(ans)) if u else \
            "a_{n} = [[%d/n(n + 1)]] (곱으로 약분) → [[1/a_{k}]] = [[k(k + 1)/%d]] → 자연수 거듭제곱의 합으로 더하면 %s" % (2 * c, 2 * c, plain(ans))
    ch, an = fr_choices(r, ans, [e for e in ex if e > 0], 3)
    return dict(type="mc", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 (%s)a_{n+1} = %sa_{n}을 만족시킬 때, %s의 값은?" % (c, lin(1, w), lin(1, u) if u == 0 else "(%s)" % lin(1, u), ask),
                choices=ch, answer=an, topic="a_{n+1} = f(n)a_{n} 꼴과 ∑", why=why)


# 2. 수학적 귀납법(등식) 빈칸 (가)(나)
k_ = sp.Symbol("k")
EQS = [
    dict(lhs="1 × 2 + 2 × 3 + 3 × 4 + ⋯ + n(n + 1) = [[n(n + 1)(n + 2)/3]]",
         L=lambda n: sum(i * (i + 1) for i in range(1, n + 1)), R=lambda n: sp.Rational(n * (n + 1) * (n + 2), 3),
         hyp="1 × 2 + 2 × 3 + ⋯ + k(k + 1) = [[k(k + 1)(k + 2)/3]]",
         step=["1 × 2 + ⋯ + (k + 1)(k + 2) = [[k(k + 1)(k + 2)/3]] + (가)", "= (k + 1)(k + 2) × (나) = [[(k + 1)(k + 2)(k + 3)/3]]"],
         f=(k_ + 1) * (k_ + 2), g=(k_ + 3) / 3, Rk=k_ * (k_ + 1) * (k_ + 2) / 3,
         chk=lambda f, g: sp.simplify(k_ * (k_ + 1) * (k_ + 2) / 3 + f - (k_ + 1) * (k_ + 2) * g)),
    dict(lhs="1 × 2 + 2 × 2^2 + 3 × 2^3 + ⋯ + n × 2^n = (n − 1)2^(n+1) + 2",
         L=lambda n: sum(i * 2 ** i for i in range(1, n + 1)), R=lambda n: (n - 1) * 2 ** (n + 1) + 2,
         hyp="1 × 2 + 2 × 2^2 + ⋯ + k × 2^k = (k − 1)2^(k+1) + 2",
         step=["1 × 2 + ⋯ + (k + 1)2^(k+1) = (k − 1)2^(k+1) + 2 + (가)", "= (나) × 2^(k+1) + 2 = k × 2^(k+2) + 2"],
         f=(k_ + 1) * 2 ** (k_ + 1), g=2 * k_,
         chk=lambda f, g: sp.simplify((k_ - 1) * 2 ** (k_ + 1) + 2 + f - (g * 2 ** (k_ + 1) + 2))),
    dict(lhs="[[1/1 × 2]] + [[1/2 × 3]] + ⋯ + [[1/n(n + 1)]] = [[n/n + 1]]",
         L=lambda n: sum(sp.Rational(1, i * (i + 1)) for i in range(1, n + 1)), R=lambda n: sp.Rational(n, n + 1),
         hyp="[[1/1 × 2]] + ⋯ + [[1/k(k + 1)]] = [[k/k + 1]]",
         step=["[[1/1 × 2]] + ⋯ + [[1/(k + 1)(k + 2)]] = [[k/k + 1]] + (가)", "= [[(나)/(k + 1)(k + 2)]] = [[k + 1/k + 2]]"],
         f=1 / ((k_ + 1) * (k_ + 2)), g=(k_ + 1) ** 2,
         chk=lambda f, g: sp.simplify(k_ / (k_ + 1) + f - g / ((k_ + 1) * (k_ + 2)))),
    dict(lhs="1^3 + 2^3 + 3^3 + ⋯ + n^3 = {[[n(n + 1)/2]]}^2",
         L=lambda n: sum(i ** 3 for i in range(1, n + 1)), R=lambda n: (n * (n + 1) // 2) ** 2,
         hyp="1^3 + 2^3 + ⋯ + k^3 = {[[k(k + 1)/2]]}^2",
         step=["1^3 + 2^3 + ⋯ + (k + 1)^3 = {[[k(k + 1)/2]]}^2 + (가)", "= [[(k + 1)^2/4]] × (나) = {[[(k + 1)(k + 2)/2]]}^2"],
         f=(k_ + 1) ** 3, g=k_ ** 2 + 4 * k_ + 4,
         chk=lambda f, g: sp.simplify((k_ * (k_ + 1) / 2) ** 2 + f - (k_ + 1) ** 2 / 4 * g)),
    dict(lhs="1 + 3 × 3 + 5 × 3^2 + ⋯ + (2n − 1)3^(n−1) = (n − 1)3^n + 1",
         L=lambda n: sum((2 * i - 1) * 3 ** (i - 1) for i in range(1, n + 1)), R=lambda n: (n - 1) * 3 ** n + 1,
         hyp="1 + 3 × 3 + ⋯ + (2k − 1)3^(k−1) = (k − 1)3^k + 1",
         step=["1 + 3 × 3 + ⋯ + (2k + 1)3^k = (k − 1)3^k + 1 + (가)", "= (나) × 3^k + 1 = k × 3^(k+1) + 1"],
         f=(2 * k_ + 1) * 3 ** k_, g=3 * k_,
         chk=lambda f, g: sp.simplify((k_ - 1) * 3 ** k_ + 1 + f - (g * 3 ** k_ + 1))),
]
_EQ = [0]


def q2(r):
    e = EQS[_EQ[0] % len(EQS)]; _EQ[0] += 1
    assert all(e["L"](n) == e["R"](n) for n in range(1, 15)) and e["chk"](e["f"], e["g"]) == 0
    while True:
        a, b = r.randint(1, 5), r.randint(1, 6)
        fv = sp.nsimplify(e["f"].subs(k_, a)); gv = sp.nsimplify(e["g"].subs(k_, b))
        ans = F(str(fv + gv))
        if ans <= 2000:
            break
    fF = lambda x: F(str(sp.nsimplify(e["f"].subs(k_, x)))); gF = lambda x: F(str(sp.nsimplify(e["g"].subs(k_, x))))
    ex = [fF(a + 1) + gF(b), fF(a) + gF(b + 1), fF(a - 1) + gF(b) if a > 1 else fF(a) * 2 + gF(b), fF(a) + gF(b - 1) if b > 1 else fF(a) + gF(b) * 2, fF(a) * gF(b), fF(b) + gF(a)]
    ch, an = fr_choices(r, ans, [x for x in ex if x > 0])
    box = ["(ⅰ) n = 1일 때, (좌변) = (우변) = %s이므로 성립한다." % N(F(str(e["R"](1)))),
           "(ⅱ) n = k일 때 성립한다고 가정하면 " + e["hyp"] + "이다.",
           "양변에 (가)를 더하면"] + e["step"] + ["따라서 n = k + 1일 때도 성립한다."]
    return dict(type="mc", prompt="다음은 모든 자연수 n에 대하여 등식 %s 이 성립함을 수학적 귀납법으로 증명한 것이다. (가), (나)에 알맞은 식을 각각 f(k), g(k)라 할 때, f(%d) + g(%d)의 값은?" % (e["lhs"], a, b),
                box={"title": "", "lines": box}, choices=ch, answer=an, topic="수학적 귀납법(등식)",
                why="(가) = %s, (나) = %s → f(%d) + g(%d) = %s + %s = %s" % (str(e["f"]).replace("**", "^").replace("*", ""), str(e["g"]).replace("**", "^").replace("*", ""), a, b, str(fv), str(gv), plain(ans)))


# 3. 수학적 귀납법(부등식) 빈칸 (가)=수, (나)=식
INEQ = [
    dict(stmt="n ≥ 2인 모든 자연수 n에 대하여 부등식 1 + [[1/2^2]] + [[1/3^2]] + ⋯ + [[1/n^2]] < 2 − [[1/n]]",
         lines=["(ⅰ) n = 2일 때, (좌변) = (가), (우변) = [[3/2]]이므로 성립한다.",
                "(ⅱ) n = k (k ≥ 2)일 때 성립한다고 가정하면 1 + [[1/2^2]] + ⋯ + [[1/k^2]] < 2 − [[1/k]]이다.",
                "양변에 [[1/(k + 1)^2]]을 더하면 1 + [[1/2^2]] + ⋯ + [[1/(k + 1)^2]] < 2 − [[1/k]] + [[1/(k + 1)^2]]이고,",
                "(2 − [[1/k + 1]]) − (2 − [[1/k]] + [[1/(k + 1)^2]]) = [[1/(나)]] > 0이므로",
                "1 + [[1/2^2]] + ⋯ + [[1/(k + 1)^2]] < 2 − [[1/k + 1]]이다. 따라서 n = k + 1일 때도 성립한다."],
         p=F(5, 4), g=k_ * (k_ + 1) ** 2, n0=2,
         chk=lambda: sp.simplify((2 - 1 / (k_ + 1)) - (2 - 1 / k_ + 1 / (k_ + 1) ** 2) - 1 / (k_ * (k_ + 1) ** 2)) == 0
                     and 1 + sp.Rational(1, 4) == sp.Rational(5, 4) and sp.Rational(5, 4) < sp.Rational(3, 2)),
    dict(stmt="n ≥ 2인 모든 자연수 n에 대하여 부등식 [[1/n + 1]] + [[1/n + 2]] + ⋯ + [[1/2n]] > [[13/24]]",
         lines=["a_{n} = [[1/n + 1]] + [[1/n + 2]] + ⋯ + [[1/2n]]이라 하자.",
                "(ⅰ) n = 2일 때, a_{2} = (가) > [[13/24]]이므로 성립한다.",
                "(ⅱ) n = k (k ≥ 2)일 때 a_{k} > [[13/24]]이라 가정하면",
                "a_{k+1} − a_{k} = [[1/2k + 1]] + [[1/2k + 2]] − [[1/k + 1]] = [[1/(나)]] > 0",
                "이므로 a_{k+1} > a_{k} > [[13/24]]이다. 따라서 n = k + 1일 때도 성립한다."],
         p=F(7, 12), g=(2 * k_ + 1) * (2 * k_ + 2), n0=2,
         chk=lambda: sp.simplify(1 / (2 * k_ + 1) + 1 / (2 * k_ + 2) - 1 / (k_ + 1) - 1 / ((2 * k_ + 1) * (2 * k_ + 2))) == 0
                     and sp.Rational(1, 3) + sp.Rational(1, 4) == sp.Rational(7, 12) > sp.Rational(13, 24)),
    dict(stmt="n ≥ 5인 모든 자연수 n에 대하여 부등식 2^n > n^2",
         lines=["(ⅰ) n = 5일 때, (좌변) = (가), (우변) = 25이므로 성립한다.",
                "(ⅱ) n = k (k ≥ 5)일 때 성립한다고 가정하면 2^k > k^2이다.",
                "양변에 2를 곱하면 2^(k+1) > 2k^2이고,",
                "2k^2 − (k + 1)^2 = (나) > 0 (k ≥ 5)이므로",
                "2^(k+1) > (k + 1)^2이다. 따라서 n = k + 1일 때도 성립한다."],
         p=F(32), g=k_ ** 2 - 2 * k_ - 1, n0=5,
         chk=lambda: sp.expand(2 * k_ ** 2 - (k_ + 1) ** 2 - (k_ ** 2 - 2 * k_ - 1)) == 0 and all(2 ** n > n * n for n in range(5, 60)) and not 2 ** 4 > 16),
    dict(stmt="n ≥ 4인 모든 자연수 n에 대하여 부등식 3^n > n^3",
         lines=["(ⅰ) n = 4일 때, (좌변) = (가), (우변) = 64이므로 성립한다.",
                "(ⅱ) n = k (k ≥ 4)일 때 성립한다고 가정하면 3^k > k^3이다.",
                "양변에 3을 곱하면 3^(k+1) > 3k^3이고,",
                "3k^3 − (k + 1)^3 = (나) > 0 (k ≥ 4)이므로",
                "3^(k+1) > (k + 1)^3이다. 따라서 n = k + 1일 때도 성립한다."],
         p=F(81), g=2 * k_ ** 3 - 3 * k_ ** 2 - 3 * k_ - 1, n0=4,
         chk=lambda: sp.expand(3 * k_ ** 3 - (k_ + 1) ** 3 - (2 * k_ ** 3 - 3 * k_ ** 2 - 3 * k_ - 1)) == 0 and all(2 * x ** 3 - 3 * x ** 2 - 3 * x - 1 > 0 for x in range(4, 80))),
    dict(stmt="n ≥ 3인 모든 자연수 n에 대하여 부등식 2^n > 2n + 1",
         lines=["(ⅰ) n = 3일 때, (좌변) = (가), (우변) = 7이므로 성립한다.",
                "(ⅱ) n = k (k ≥ 3)일 때 성립한다고 가정하면 2^k > 2k + 1이다.",
                "양변에 2를 곱하면 2^(k+1) > 4k + 2이고,",
                "(4k + 2) − (2k + 3) = (나) > 0 (k ≥ 3)이므로",
                "2^(k+1) > 2(k + 1) + 1이다. 따라서 n = k + 1일 때도 성립한다."],
         p=F(8), g=2 * k_ - 1, n0=3,
         chk=lambda: sp.expand((4 * k_ + 2) - (2 * k_ + 3) - (2 * k_ - 1)) == 0),
]
_IN = [0]


def q3(r):
    e = INEQ[_IN[0] % len(INEQ)]; _IN[0] += 1
    assert e["chk"]()
    m = r.randint(e["n0"], e["n0"] + 5)
    gF = lambda x: F(int(e["g"].subs(k_, x)))
    ans = e["p"] + gF(m)
    ex = [e["p"] + gF(m + 1), e["p"] + gF(m - 1), gF(m), e["p"] + gF(m + 2), ans + 1, ans - 1, ans + 2, ans - 2]
    ch, an = fr_choices(r, ans, [x for x in ex if x > 0], 0)
    return dict(type="mc", prompt="다음은 %s이 성립함을 수학적 귀납법으로 증명한 것이다. (가)에 알맞은 수를 p, (나)에 알맞은 식을 g(k)라 할 때, p + g(%d)의 값은?" % (e["stmt"], m),
                box={"title": "", "lines": e["lines"]}, choices=ch, answer=an, topic="수학적 귀납법(부등식)",
                why="(가) = %s, (나) = %s → p + g(%d) = %s + %s = %s" % (plain(e["p"]), str(sp.expand(e["g"])).replace("**", "^").replace("*", "").replace("-", "−"), m, plain(e["p"]), plain(gF(m)), plain(ans)))


# 4. 이웃한 세 항 사이의 관계 (Z조 2라운드: 4점 수준으로 올림)
#    abs : a_{n+2} = |a_{n+1}| − a_n  (주기 9를 스스로 찾아야 함) → 앞 M항의 합
#    diff: a_{n+2} = a_{n+1} − a_n, a_2 모름, 부분합 조건으로 a_2 결정 → a_Q
#    quad: a_{n+2} − 2a_{n+1} + a_n = c, a_1·a_M 으로 a_2 결정 → a_N
def q4(r):
    kind = r.choice(["abs", "diff", "quad"])
    if kind == "abs":
        while True:
            x, y = r.randint(-9, 9), r.randint(-9, 9)
            if x == 0 or y == 0 or x == y or (x > 0 and y > 0):
                continue
            M = r.choice([m_ for m_ in range(30, 100) if m_ % 9])
            a = [None, x, y]
            for n in range(1, M + 12):
                a.append(abs(a[n + 1]) - a[n])
            assert all(a[n + 9] == a[n] for n in range(1, M + 1))
            P = sum(a[1:10]); ans = sum(a[1:M + 1])
            if ans != 0 and P != 0:
                break
        rule = "a_{n+2} = |a_{n+1}| − a_{n}"; head = "a_{1} = %s, a_{2} = %s이고" % (N(x), N(y)); ask = "%s a_{k}" % SIG(M)
        ex = [sum(a[1:M]), sum(a[1:M + 1 + 1]), sum(a[1:M - 1]), P * (M // 9), -ans, ans + x, ans - y, ans + P]
        why = "차례로 구하면 %s → a_{n+9} = a_{n} (9개의 합 %s). %d = 9 × %d + %d → %d × (%s) + (앞 %d개의 합) = %s" % (
            ", ".join(N(v) for v in a[1:12]), N(P), M, M // 9, M % 9, M // 9, N(P), M % 9, N(ans))
    elif kind == "diff":
        while True:
            x = r.randint(-9, 12); y = r.randint(-12, 12)
            if x == 0 or y in (0, x):
                continue
            P = r.choice([m_ for m_ in range(20, 70) if m_ % 6 in (2, 3, 4, 5)])
            Q = r.choice([m_ for m_ in range(40, 130) if m_ % 6 in (0, 2, 3, 5) and m_ != P])
            a = [None, x, y]
            for n in range(1, max(P, Q) + 3):
                a.append(a[n + 1] - a[n])
            Ssum = sum(a[1:P + 1]); ans = a[Q]
            if Ssum != 0 and ans != 0:
                break
        rule = "a_{n+2} = a_{n+1} − a_{n}"; head = "a_{1} = %s이고" % N(x); ask = "a_{%d}" % Q
        ex = [y, y - x, -y, x - y, x, -x, ans + x, ans - x]
        why = "a_{2} = t로 두면 a_{n}: %s, t, t − %s, %s, −t, %s − t, ⋯ (주기 6, 6개의 합 0). %d = 6 × %d + %d → 앞 %d개의 합 = %s → t = %s. a_{%d} = a_{%d} = %s" % (
            N(x), "(%s)" % N(x) if x < 0 else N(x), N(-x), N(x), P, P // 6, P % 6, P % 6, N(Ssum), N(y), Q, Q % 6 or 6, N(ans))
        head += " 모든 자연수 n에 대하여 %s을 만족시킨다. %s a_{k} = %s일 때," % (rule, SIG(P), N(Ssum))
    else:
        while True:
            x = r.randint(-8, 10); b1 = r.randint(-12, 12); c = r.choice([1, 2, 3, -1, -2, -3]); M = r.randint(6, 12); Nq = r.randint(13, 25)
            a = [None, x, x + b1]
            for n in range(1, max(M, Nq) + 2):
                a.append(2 * a[n + 1] - a[n] + c)
            T = a[M]; ans = a[Nq]
            if T != 0 and ans != 0 and abs(ans) <= 999 and b1 != 0:
                break
        rule = "a_{n+2} − 2a_{n+1} + a_{n} = %s" % N(c); head = "a_{1} = %s, a_{%d} = %s이고" % (N(x), M, N(T)); ask = "a_{%d}" % Nq
        ex = [a[Nq - 1], a[Nq + 1], ans + c, ans - c, x + (Nq - 1) * b1, ans + b1, ans - b1]
        why = "b_{n} = a_{n+1} − a_{n}이라 하면 b_{n+1} − b_{n} = %s → b_{n} = b_{1} + (n − 1) × %s. a_{%d} = a_{1} + %db_{1} + %s × [[%d × %d/2]] = %s → b_{1} = %s → a_{%d} = %s" % (
            N(c), "(%s)" % N(c) if c < 0 else N(c), M, M - 1, "(%s)" % N(c) if c < 0 else N(c), M - 1, M - 2, N(T), N(b1), Nq, N(ans))
    ch, an = fr_choices(r, ans, ex, 4)
    if kind == "diff":
        prompt = "수열 {a_{n}}이 %s %s의 값은?" % (head, ask)
    else:
        josa = jo(c, "을", "를") if kind == "quad" else "을"
        prompt = "수열 {a_{n}}이 %s 모든 자연수 n에 대하여 %s%s 만족시킬 때, %s의 값은?" % (head, rule, josa, ask)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, topic="이웃한 세 항 사이의 관계", why=why)


# 5. 홀짝으로 갈라지는 점화식 — a_m = T 가 되는 모든 a_1 의 합 (역추적)
def q5(r):
    while True:
        kind = r.choice(["plus", "plus", "collatz"]); p = r.choice([1, 3, 5, 7]); m = r.randint(5, 8); T = r.randint(1, 24)
        step = (lambda x: x // 2 if x % 2 == 0 else x + p) if kind == "plus" else (lambda x: x // 2 if x % 2 == 0 else 3 * x + 1)
        sols = []
        for a1 in range(1, T * 2 ** (m - 1) + 2):
            x = a1
            for _ in range(m - 1):
                x = step(x)
            if x == T:
                sols.append(a1)
        assert all(s <= T * 2 ** (m - 1) for s in sols)        # 거꾸로 가면 많아야 두 배씩 → 이 범위 밖에는 없다
        ans = sum(sols)
        if 3 <= len(sols) <= 7 and ans <= 999:
            break
    odd = "a_{n} + %d" % p if kind == "plus" else "3a_{n} + 1"
    return dict(type="short", prompt="모든 항이 자연수인 수열 {a_{n}}이 모든 자연수 n에 대하여 다음을 만족시킨다. a_{%d} = %d일 때, 가능한 모든 a_{1}의 값의 합을 구하시오." % (m, T),
                box={"title": "", "lines": ["a_{n+1} = [[a_{n}/2]] (a_{n}이 짝수인 경우)", "a_{n+1} = %s (a_{n}이 홀수인 경우)" % odd]},
                answer=str(ans), topic="수열의 귀납적 정의(역추적)",
                why="a_{%d} = %d에서 거꾸로: a_{n+1} = x이면 a_{n} = 2x(항상 가능) 또는 a_{n} = %s (홀수인 자연수일 때만). 끝까지 따라가면 a_{1} = %s → %d" % (m, T, "x − %d" % p if kind == "plus" else "[[x − 1/3]]", ", ".join(map(str, sols)), ans))


# 6. a_n + a_{n+1} = pn + q → ∑_{k=1}^{2m+1} a_k
def q6(r):
    while True:
        p = r.randint(1, 4); q = r.randint(-3, 6); A0 = r.randint(1, 20); m = r.randint(5, 12)
        Nn = 2 * m + 1
        a = [None, A0]
        for n in range(1, Nn + 2):
            a.append(p * n + q - a[n])
        ans = sum(a[1:Nn + 1])
        assert ans == A0 + sum(p * 2 * j + q for j in range(1, m + 1))
        if 1 <= ans <= 999:
            break
    return dict(type="short", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 a_{n} + a_{n+1} = %s일 때, %s a_{k}의 값을 구하시오." % (A0, lin(p, q), SIG(Nn)),
                answer=str(ans), topic="수열의 귀납적 정의(이웃한 두 항의 합)",
                why="a_{1} + (a_{2} + a_{3}) + (a_{4} + a_{5}) + ⋯ + (a_{%d} + a_{%d}) = %d + %s (%s) = %d" % (Nn - 1, Nn, A0, SIG(m, "j"), lin(2 * p, q, "j"), ans))


# 7. S_n = 2a_n + qn + r → a_m
def q7(r):
    while True:
        q = r.randint(-4, 2); r0 = r.randint(-6, 3); m = r.randint(5, 9)
        a1 = -q - r0
        if a1 - q <= 0 or a1 <= 0:
            continue
        a = [None]; S = 0
        for n in range(1, m + 2):
            an = S - q * n - r0                       # S_{n-1} + a_n = 2a_n + qn + r
            a.append(an); S += an
        assert all(a[n] == (a1 - q) * 2 ** (n - 1) + q for n in range(1, m + 2))
        ans = a[m]
        if 10 <= ans <= 999:
            break
    rhs = "2a_{n}"
    if q:
        rhs += (" + %s" % lin(q, 0)) if q > 0 else (" − %s" % lin(-q, 0))
    if r0:
        rhs += (" + %d" % r0) if r0 > 0 else (" − %d" % -r0)
    return dict(type="short", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 하자. 모든 자연수 n에 대하여 S_{n} = %s일 때, a_{%d}의 값을 구하시오." % (rhs, m),
                answer=str(ans), topic="S_n과 점화식",
                why="n = 1에서 a_{1} = %d. S_{n+1} − S_{n}에서 a_{n+1} = 2a_{n+1} − 2a_{n}%s → a_{n+1} = 2a_{n}%s → %s = %d × 2^(n−1) → a_{%d} = %d" % (a1, sg(q), sg(-q), "a_{n}" + sg(-q) if q else "a_{n}", a1 - q, m, ans))


# 8. 크기에 따라 갈라지는 점화식 — 앞 M항의 합 또는 음수인 항의 개수
def q8(r):
    while True:
        A0 = r.randint(20, 60); p = r.randint(3, 8); q = r.randint(4, 11); M = r.randint(20, 40)
        if p == q:
            continue
        a = [None, A0]
        for n in range(1, M + 1):
            a.append(a[n] - p if a[n] > 0 else a[n] + q)
        kind = r.choice(["sum", "neg"])
        ans = sum(a[1:M + 1]) if kind == "sum" else sum(1 for v in a[1:M + 1] if v < 0)
        if 1 <= ans <= 999 and any(v < 0 for v in a[1:M + 1]):
            break
    ask = "%s a_{k}의 값" % SIG(M) if kind == "sum" else "a_{k} < 0을 만족시키는 %d 이하의 자연수 k의 개수" % M
    return dict(type="short", prompt="수열 {a_{n}}이 a_{1} = %d이고 모든 자연수 n에 대하여 다음을 만족시킬 때, %s%s 구하시오." % (A0, ask, "을" if kind == "sum" else "를"),
                box={"title": "", "lines": ["a_{n+1} = a_{n} − %d (a_{n} > 0인 경우)" % p, "a_{n+1} = a_{n} + %d (a_{n} ≤ 0인 경우)" % q]},
                answer=str(ans), topic="수열의 귀납적 정의(주기)",
                why="차례로 구하면 %s, ⋯ → %d" % (", ".join(map(str, a[1:min(M, 24) + 1])), ans))


# 9. a_{n+2} = a_{n+1} + c a_n, 자연수 a_1·a_2, a_m = T → 순서쌍 개수 또는 a_1 + a_2 최솟값
def q9(r):
    while True:
        c = r.choice([1, 1, 2]); m = r.randint(5, 8); T = r.randint(40, 400)
        sols = []
        for x in range(1, T + 1):
            for y in range(1, T + 1):
                a = [None, x, y]
                for n in range(1, m - 1):
                    a.append(a[n + 1] + c * a[n])
                if a[m] == T:
                    sols.append((x, y))
                if a[m] > T and y > 1:
                    break
        kind = r.choice(["cnt", "min"])
        ans = len(sols) if kind == "cnt" else min(x + y for x, y in sols) if sols else 0
        if 3 <= len(sols) <= 20 and 1 <= ans <= 999:
            break
    rule = "a_{n+2} = a_{n+1} + %sa_{n}" % ("" if c == 1 else "2")
    ask = "순서쌍 (a_{1}, a_{2})의 개수" if kind == "cnt" else "a_{1} + a_{2}의 최솟값"
    return dict(type="short", prompt="모든 항이 자연수인 수열 {a_{n}}이 모든 자연수 n에 대하여 %s을 만족시킨다. a_{%d} = %d일 때, %s%s 구하시오." % (rule, m, T, ask, "를" if kind == "cnt" else "을"),
                answer=str(ans), topic="이웃한 세 항(조건을 만족하는 첫째항)",
                why="a_{%d}%s a_{1}, a_{2}로 나타내면 일차식 → 자연수해 (a_{1}, a_{2}) = %s → %d" % (m, jo(m, "을", "를"), ", ".join("(%d, %d)" % s for s in sols), ans))


# 10. n 에 따라 갈라지는 점화식 — a_m = T 인 모든 a_1 의 합
def q10(r):
    while True:
        q = r.choice([1, 2, 3]); m = r.randint(5, 8); T = r.randint(0, 15)
        def fwd(a1):
            x = a1
            for n in range(1, m):
                x = x - n if x >= n else x + q * n
            return x
        bound = T + m * m + 5
        sols = [a1 for a1 in range(1, bound + 1) if fwd(a1) == T]
        # 거꾸로 가면 한 단계에 많아야 n 만큼 커지므로 a_1 ≤ T + (1 + 2 + ⋯ + (m − 1)) < bound
        assert all(s <= T + m * (m - 1) // 2 for s in sols)
        ans = sum(sols)
        if 2 <= len(sols) <= 6 and 1 <= ans <= 999:
            break
    return dict(type="short", prompt="첫째항이 자연수인 수열 {a_{n}}이 모든 자연수 n에 대하여 다음을 만족시킨다. a_{%d} = %d일 때, 가능한 모든 a_{1}의 값의 합을 구하시오." % (m, T),
                box={"title": "", "lines": ["a_{n+1} = a_{n} − n (a_{n} ≥ n인 경우)", "a_{n+1} = a_{n} + %sn (a_{n} < n인 경우)" % ("" if q == 1 else str(q))]},
                answer=str(ans), topic="수열의 귀납적 정의(역추적)",
                why="a_{n+1} = x에서 거꾸로: a_{n} = x + n (x ≥ 0이면 가능) 또는 a_{n} = x − %sn (0 이상 n 미만일 때만). a_{%d}부터 a_{1}까지 따라가면 a_{1} = %s → %d" % ("" if q == 1 else str(q), m, ", ".join(map(str, sols)), ans))


if __name__ == "__main__":
    run_chal(META, [q1, q2, q4, q3, q5, q6, q7, q8, q9, q10])   # Z조: 증명 상자 두 문항을 왼쪽·오른쪽 단에 나눠 1쪽 왼쪽 단 빽빽함 해소
