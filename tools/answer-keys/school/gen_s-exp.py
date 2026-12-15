#!/usr/bin/env python3
"""대수-01 「지수와 로그」(s-exp) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 15)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

# ---- 정답 번호 고르게 (2층 검수팀 H, 12/15) ------------------------------------------------------------------
# common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 정답 자리를 가운데로 당겨 ②·③에 몰린다.
# 여기서는 정답 자리(①~⑤)를 먼저 정하고 — 지금까지 가장 덜 쓰인 자리부터 — 그 자리에 맞게
# 정답보다 작은 오답·큰 오답을 고른다. 출제자가 준 실수 유형 오답을 먼저 쓰고, 모자란 쪽만 정답 근처 값(같은 간격)으로 채운다.
# 양수 정답에 0·음수 채움값은 넣지 않고, lo/hi 범위도 지킨다. 최종 검사(서로 다른 5개·정답 하나)는 common.mc 가 한다.
_mc_common = mc
_SLOT_USE = [0, 0, 0, 0, 0]


def _pick_slot(r, feasible):
    m = min(_SLOT_USE[t] for t in feasible)
    t = r.choice([t for t in feasible if _SLOT_USE[t] == m])
    _SLOT_USE[t] += 1
    return t


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    if not isnum(ans) or keep_order:
        if keep_order:
            return _mc_common(r, ans, wrong, fmt=fmt, keep_order=True, lo=lo, hi=hi)
        # 문자열 보기: 순서에 뜻이 없으므로 정답 자리를 고르게 정하고 오답은 준 순서대로 둔다
        f = fmt or str
        others = []
        for w in wrong:
            if w != ans and w not in others and len(others) < 4:
                others.append(w)
        assert len(others) == 4, ("보기가 5개가 안 됨", ans, wrong)
        t = _pick_slot(r, range(5))
        opts = others[:t] + [ans] + others[t:]
        shown = [f(o) for o in opts]
        assert len(set(shown)) == 5
        return shown, str(t + 1)
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    norm = lambda v: int(v) if isinstance(v, F) and v.denominator == 1 and isinstance(ans, int) else v
    f = fmt or fs
    given = []
    for w in wrong:
        if isnum(w) and ok(w) and norm(w) not in given:
            given.append(norm(w))
    intonly = isinstance(ans, int) or F(ans).denominator == 1
    if intonly:
        diffs = [abs(w - ans) for w in given if F(w).denominator == 1]
        step = min(diffs) if diffs else 1
        if step > max(3, abs(ans)):       # 오답이 정답에서 아주 멀리만 있으면 1 간격으로
            step = 1
    else:
        step = F(1, F(ans).denominator)
    def fill(side, have):
        out, k = list(have), 1
        while len(out) < 4 and k <= 40:
            c = norm(ans + side * k * step)
            k += 1
            if not ok(c) or c in out or c in given:
                continue
            if ans > 0 and c <= 0:          # 양수 정답에 0·음수 채움값 금지
                continue
            if f(c) in [f(x) for x in out] or f(c) == f(ans):
                continue
            out.append(c)
        return out[:4]
    lows = fill(-1, [w for w in given if w < ans])
    highs = fill(1, [w for w in given if w > ans])
    feasible = [t for t in range(5) if t <= len(lows) and 4 - t <= len(highs)]
    if not feasible:
        return _mc_common(r, ans, wrong, fmt=fmt, lo=lo, hi=hi)
    t = _pick_slot(r, feasible)
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)
# ------------------------------------------------------------------------------------------------------------


META = dict(unit="s-exp", tag="대수-01", title="지수와 로그", grade="대수")

M = "−"
SUBD = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
RIDX = {2: "", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶"}
NAME = {2: "제곱근", 3: "세제곱근", 4: "네제곱근", 5: "다섯제곱근", 6: "여섯제곱근"}
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def num(x):
    """음수 부호를 − 로"""
    s = fs(x)
    return s.replace("-", M)


def lg(b, x):
    return "log%s %s" % (str(b).translate(SUBD), x)


def fe(e):
    """지수 자리 표기: 2^(…) 안에 넣을 문자열"""
    e = F(e)
    return num(e)


def pw(b, e):
    e = F(e)
    if e.denominator == 1 and 0 <= e < 10:
        return "%s^%d" % (b, e)
    return "%s^(%s)" % (b, fe(e))


def poly(cs, v="x"):
    """cs: 높은 차수부터 계수 → '−x^2 + 7x − 10'"""
    n = len(cs) - 1
    out = []
    for i, c in enumerate(cs):
        d = n - i
        if c == 0:
            continue
        a = abs(c)
        body = ("" if (a == 1 and d > 0) else plain(a)) + (v if d >= 1 else "") + ("^%d" % d if d >= 2 else "")
        if not out:
            out.append((M if c < 0 else "") + body)
        else:
            out.append((" − " if c < 0 else " + ") + body)
    return "".join(out) if out else "0"


def lin(t):
    """(ca, cb, c1) → 'a + 2b − 1' (양수 항을 앞에)"""
    terms = [(t[0], "a"), (t[1], "b"), (t[2], "")]
    terms = [x for x in terms if x[0] != 0]
    terms.sort(key=lambda x: x[0] < 0)
    s = ""
    for i, (c, v) in enumerate(terms):
        a = abs(c)
        body = (str(a) if (a != 1 or v == "") else "") + v
        if i == 0:
            s = (M if c < 0 else "") + body
        else:
            s += (" − " if c < 0 else " + ") + body
    return s or "0"


# ------------------------------------------------------------------ 선택형
def q1(r):
    """거듭제곱근 중 실수인 것 — 옳은 것"""
    pool = []
    for k in (2, 3):
        for n in (2, 3, 4, 5, 6):
            if k ** n <= 729:
                for sg in (1, -1):
                    pool.append((sg * k ** n, n, k))
    def truth(x, n, k):
        if n % 2:
            return frozenset([k if x > 0 else -k])
        return frozenset([k, -k]) if x > 0 else frozenset()
    def say(x, n, S):
        xs = num(x)
        if not S:
            tail = "없다."
        elif len(S) == 1:
            tail = "%s뿐이다." % num(list(S)[0])
        else:
            tail = "%s, %s이다." % tuple(num(v) for v in sorted(S, reverse=True))
        return "%s의 %s 중 실수인 것은 %s" % (xs, NAME[n], tail) if S else "%s의 %s 중 실수인 것은 %s" % (xs, NAME[n], tail)
    picks = r.sample(pool, 5)
    good = r.randrange(5)
    ch = []
    for i, (x, n, k) in enumerate(picks):
        T = truth(x, n, k)
        if i == good:
            ch.append(say(x, n, T))
        else:
            alts = [S for S in (frozenset([k]), frozenset([-k]), frozenset([k, -k]), frozenset()) if S != T]
            ch.append(say(x, n, r.choice(alts)))
    # 판정 다시: 옳은 문장은 정확히 하나
    ok = [say(x, n, truth(x, n, k)) == ch[i] for i, (x, n, k) in enumerate(picks)]
    assert ok.count(True) == 1 and ok[good]
    x, n, k = picks[good]
    return dict(type="mc", prompt="다음 중 옳은 것은?", choices=ch, answer=str(good + 1),
                why="n이 홀수이면 실수인 n제곱근은 하나, n이 짝수이면 양수는 2개, 음수는 없다. 옳은 것: %s" % ch[good],
                topic="거듭제곱근", level="하")


def q2(r):
    while True:
        k1, k2 = r.sample([2, 3, 5], 2)
        m1, m2 = r.choice([2, 3]), r.choice([2, 3])
        if k1 ** m1 > 125 or k2 ** m2 > 125:
            continue
        n1 = r.choice([n for n in (-3, -2, -1, 1, 2, 3) if n % m1])
        n2 = r.choice([n for n in (-3, -2, -1, 1, 2, 3) if n % m2])
        op = r.choice(["×", "÷"])
        s2 = n2 if op == "×" else -n2
        ans = F(k1) ** n1 * F(k2) ** s2
        if ans.numerator > 200 or ans.denominator > 200:
            continue
        break
    b1, b2 = k1 ** m1, k2 ** m2
    assert F(b1) ** 1 == F(k1) ** m1
    wrong = [F(k1) ** n1 * F(k2) ** (-s2), F(k1) ** (-n1) * F(k2) ** s2, F(k1) ** (-n1) * F(k2) ** (-s2),
             F(k1) ** (n1 + 1) * F(k2) ** s2, F(b1) ** n1 * F(k2) ** s2]
    ch, a = mc(r, ans, wrong, fmt=num, lo=0)
    prompt = "%s %s %s의 값은?" % (pw(b1, F(n1, m1)), op, pw(b2, F(n2, m2)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="%d = %d^%d, %d = %d^%d으로 바꾸면 %s %s %s = %s." % (b1, k1, m1, b2, k2, m2, pw(k1, n1), op, pw(k2, n2), plain(ans)),
                topic="유리수 지수", level="하")


def q3(r):
    while True:
        b = r.choice([2, 3, 5])
        t = r.choice([1, 2, 3])
        x, y = r.sample(range(2, 31), 2)
        if (x * y) % b ** t:
            continue
        z = x * y // b ** t
        if z < 2 or z > 60 or z in (x, y):
            continue
        if any(v == b ** e for v in (x, y, z) for e in range(1, 7)):
            continue
        break
    assert F(x * y, z) == b ** t
    ch, a = mc(r, t, [t + 1, t - 1, t + 2, -t, 2 * t])
    prompt = "%s + %s %s %s의 값은?" % (lg(b, x), lg(b, y), M, lg(b, z))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="%s = %s = %d." % (lg(b, "[[%d × %d/%d]]" % (x, y, z)), lg(b, b ** t), t), topic="로그의 성질", level="하")


def q4(r):
    while True:
        al = r.randint(-2, 4)
        be = al + r.randint(4, 8)
        a = r.randint(al - 2, al + 3)
        xs = [x for x in range(al + 1, be)]
        cnt = sum(1 for x in xs if x - a > 0 and x - a != 1)
        if cnt < 2 or a + 1 not in xs:
            continue
        break
    w1 = sum(1 for x in xs if x - a > 0)              # 밑 ≠ 1 빠뜨림
    w2 = sum(1 for x in xs if x - a != 1)             # 밑 > 0 빠뜨림
    w3 = len(xs)
    ch, an = mc(r, cnt, [w1, w2, w3, cnt - 1, cnt + 2], fmt=str, lo=0)
    base = "x %s %d" % ("−" if a > 0 else "+", abs(a)) if a else "x"
    arg = poly([-1, al + be, -al * be])
    prompt = "log_{%s}(%s)의 값이 존재하도록 하는 정수 x의 개수는?" % (base, arg)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="밑: %s > 0, %s ≠ 1, 진수: %s > 0 → %d < x < %d. 조건을 모두 만족시키는 정수는 %d개." % (base, base, arg, al, be, cnt),
                topic="로그의 밑과 진수의 조건", level="하")


def fac235(n):
    i = j = k = 0
    while n % 2 == 0: n //= 2; i += 1
    while n % 3 == 0: n //= 3; j += 1
    while n % 5 == 0: n //= 5; k += 1
    assert n == 1
    return i, j, k


def q5(r):
    def L(n):
        i, j, k = fac235(n)
        return (i - k, j, k)
    def L5a(n):          # log 5 = a 로 착각
        i, j, k = fac235(n)
        return (i + k, j, 0)
    def Lsw(n):          # a, b 바꿈
        x = L(n); return (x[1], x[0], x[2])
    pts = [(F(2, 7), F(5, 11)), (F(3, 13), F(1, 17)), (F(4, 9), F(7, 5))]
    def val(nd, p):
        n, d = nd
        dv = d[0] * p[0] + d[1] * p[1] + d[2]
        return None if dv == 0 else (n[0] * p[0] + n[1] * p[1] + n[2]) / dv
    while True:
        B = r.choice([6, 12, 18, 15, 5, 24])
        N = r.choice([12, 18, 24, 45, 75, 20, 36, 54, 72, 15, 30, 40, 48])
        if B == N:
            continue
        cor = (L(N), L(B))
        cands = [(L(B), L(N)), (L5a(N), L5a(B)), (Lsw(N), Lsw(B)), (L(N), (0, 0, 1)), ((L(N)[0] + L(B)[0], L(N)[1] + L(B)[1], L(N)[2] + L(B)[2]), (0, 0, 1)),
                 (tuple(a - b for a, b in zip(L(N), L(B))), (0, 0, 1))]
        key = lambda nd: tuple(val(nd, p) for p in pts)
        ck = key(cor)
        if None in ck or ck[0] == 1:
            continue
        seen, wr = {ck}, []
        for c in cands:
            kk = key(c)
            if None in kk or kk in seen:
                continue
            seen.add(kk); wr.append(c)
        if len(wr) >= 4:
            break
    def show(nd):
        n, d = nd
        return lin(n) if d == (0, 0, 1) else "[[%s/%s]]" % (lin(n), lin(d))
    shown = [show(cor)] + [show(c) for c in wr[:4]]
    assert len(set(shown)) == 5
    ch, a = mc(r, shown[0], shown[1:], fmt=str)
    # float 검산
    lv = math.log10(N) / math.log10(B)
    p = (math.log10(2), math.log10(3))
    n, d = cor
    assert abs((n[0] * p[0] + n[1] * p[1] + n[2]) / (d[0] * p[0] + d[1] * p[1] + d[2]) - lv) < 1e-9
    prompt = "log 2 = a, log 3 = b일 때, %s의 값을 a, b로 나타낸 것은?" % lg(B, N)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="밑을 10으로 바꾸면 [[log %d/log %d]]. log 5 = 1 − a를 이용하면 %s." % (N, B, show(cor).replace("[[", "(").replace("]]", ")")),
                topic="로그의 밑변환", level="중")


def q6(r):
    L2, L3 = F(3010, 10000), F(4771, 10000)
    while True:
        m = r.choice([2, 3, 6, 12, 18, 24, 15, 5, 45, 36])
        n = r.randint(12, 40)
        i, j, k = fac235(m)
        approx = n * (i * L2 + j * L3 + k * (1 - L2))
        true = n * math.log10(m)
        if abs(true - float(approx)) > 0.01:
            continue
        fr = float(approx) - math.floor(float(approx))
        if fr < 0.03 or fr > 0.97:
            continue
        assert math.floor(true) == math.floor(approx)
        break
    if r.random() < 0.5:
        ans = math.floor(approx) + 1
        ch, a = mc(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2], fmt=lambda v: "%d자리" % v)
        prompt = "log 2 = 0.3010, log 3 = 0.4771로 계산할 때, 정수 %s의 자릿수는?" % pw(m, n)
        why = "log %s = %d × log %d = %s이므로 정수 부분이 %d → %d자리." % (pw(m, n), n, m, str(float(approx)), math.floor(approx), ans)
    else:
        c = approx
        ans = math.floor(c) + 1     # (1/m)^n: 상용로그 −c, 정수 부분 −(floor c + 1)
        assert -c - math.floor(-c) > 0
        assert -math.floor(-c) == ans
        ch, a = mc(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2], fmt=lambda v: "소수점 아래 %d째 자리" % v)
        prompt = "log 2 = 0.3010, log 3 = 0.4771로 계산할 때, (%s)^%d의 값을 소수로 나타내면 소수점 아래 몇째 자리에서 처음으로 0이 아닌 숫자가 나타나는가?" % (fs(F(1, m)), n)
        why = "log (%s)^%d = −%s = −%d + %s이므로 정수 부분이 −%d → 소수점 아래 %d째 자리." % (plain(F(1, m)), n, str(float(c)), ans, str(float(ans - c))[:6], ans, ans)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why, topic="상용로그", level="중")


BOGI_T = ["a > 0, b > 0일 때 ³√{a} × ³√{b} = ³√{ab}이다.", "a > 0일 때 (⁴√{a})^3 = ⁴√{a^3}이다.", "−27의 세제곱근 중 실수인 것은 −3뿐이다.",
          "n이 홀수일 때, 실수 a의 n제곱근 중 실수인 것은 오직 하나이다.", "a > 0일 때 ³√{a^2} = a^([[2/3]])이다.", "a > 0일 때 (a^([[1/2]]))^4 = a^2이다."]
BOGI_F = ["16의 네제곱근은 2와 −2뿐이다.", "n이 짝수일 때, 실수 a의 n제곱근 중 실수인 것은 항상 2개이다.", "−8의 세제곱근 중 실수인 것은 없다.",
          "a < 0일 때 √{a^2} = a이다.", "a > 0일 때 항상 (a^2)^3 = a^5이다.", "a > 0일 때 항상 ³√{a} × √{a} = ⁵√{a}이다."]


def q7(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(BOGI_T, 3), r.sample(BOGI_F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="<보기>에서 옳은 것만을 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="거듭제곱근의 성질과 지수법칙으로 하나씩 확인한다(16의 네제곱근은 ±2, ±2i의 4개, a = 2 등 반례).", topic="거듭제곱근의 성질", level="중")


def q8(r):
    while True:
        a, b = r.sample([2, 3, 5], 2)
        p, rr = r.choice([1, 2, 3]), r.choice([1, 2, 3])
        q, s = r.randint(1, 5), r.randint(1, 5)
        if a ** p > 125 or b ** rr > 125 or a ** q > 250 or b ** s > 250:
            continue
        if (p, q) == (1, 1) or (rr, s) == (1, 1) or q == p or s == rr:
            continue
        ans = F(q * s, p * rr)
        if ans.denominator == 1 and ans in (1,):
            continue
        break
    # 실제 값 검산
    v = math.log(b ** q) / math.log(a ** p) * math.log(a ** s) / math.log(b ** rr)
    assert abs(v - float(ans)) < 1e-9
    ch, an = mc(r, ans, [F(p * rr, q * s), F(q + s, p + rr), F(q * s), F(q * s, p + rr), F(q, p) + F(s, rr)], lo=0)
    prompt = "%s × %s의 값은?" % (lg(a ** p, b ** q), lg(b ** rr, a ** s))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s = [[%d/%d]]%s, %s = [[%d/%d]]%s이고 %s × %s = 1이므로 %s." % (lg(a ** p, b ** q), q, p, lg(a, b), lg(b ** rr, a ** s), s, rr, lg(b, a), lg(a, b), lg(b, a), plain(ans)),
                topic="로그의 밑변환", level="중")


def q9(r):
    k = r.choice([2, 3, 4, 5, 6, 7, F(1, 2), F(1, 3)])
    a = r.choice([2, 3, 5])
    kind = r.choice(["+", "−"])
    k = F(k)
    t = k
    if kind == "+":
        ans = t - 1 + 1 / t
        wrong = [t + 1 / t, t + 1 + 1 / t, t * t - 1 + 1 / (t * t), t - 1, t + 1]
    else:
        ans = t + 1 + 1 / t
        wrong = [t + 1 / t, t - 1 + 1 / t, t * t + 1 + 1 / (t * t), t + 1, t - 1]
    # 실제 x로 검산
    x = math.log(float(t)) / (2 * math.log(a))
    num_ = a ** (3 * x) + (1 if kind == "+" else -1) * a ** (-3 * x)
    den = a ** x + (1 if kind == "+" else -1) * a ** (-x)
    assert abs(num_ / den - float(ans)) < 1e-9
    ch, an = mc(r, ans, wrong, lo=0)
    s = "+" if kind == "+" else "−"
    s2 = "−" if kind == "+" else "+"
    prompt = "실수 x에 대하여 %d^(2x) = %s일 때, [[%d^(3x) %s %d^(−3x)/%d^x %s %d^(−x)]]의 값은?" % (a, num(k), a, s, a, a, s, a)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d^x = t로 놓으면 t^3 %s t^(−3) = (t %s t^(−1))(t^2 %s 1 + t^(−2))이므로 (주어진 식) = %d^(2x) %s 1 + %d^(−2x) = %s %s 1 + %s = %s." % (
                    a, s, s, s2, a, s2, a, plain(t), s2, plain(1 / t), plain(ans)),
                topic="지수법칙과 식의 값", level="상")


def q10(r):
    m = r.choice([3, 4, 5, 6, 7, 8])
    what = r.choice(["x + x^(−1)", "x^([[3/2]]) + x^(−[[3/2]])", "x^2 + x^(−2)"])
    s1 = m * m - 2
    vals = {"x + x^(−1)": s1, "x^([[3/2]]) + x^(−[[3/2]])": m ** 3 - 3 * m, "x^2 + x^(−2)": s1 * s1 - 2}
    ans = vals[what]
    # 실제 x로 검산: √x = (m + √(m²−4))/2
    sx = (m + math.sqrt(m * m - 4)) / 2
    x = sx * sx
    real = {"x + x^(−1)": x + 1 / x, "x^([[3/2]]) + x^(−[[3/2]])": x ** 1.5 + x ** -1.5, "x^2 + x^(−2)": x * x + 1 / (x * x)}[what]
    assert abs(real - ans) < 1e-6 * max(1, ans)
    wrong = {"x + x^(−1)": [m * m, m * m + 2, 2 * m, m * m - 1],
             "x^([[3/2]]) + x^(−[[3/2]])": [m ** 3, m ** 3 - m, m ** 3 - 2 * m, m ** 3 + 3 * m],
             "x^2 + x^(−2)": [s1 * s1, s1 * s1 + 2, m ** 4, m ** 4 - 2]}[what]
    ch, an = mc(r, ans, wrong, fmt=str, lo=0)
    prompt = "양수 x에 대하여 x^([[1/2]]) + x^(−[[1/2]]) = %d일 때, %s의 값은?" % (m, what)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="양변을 제곱하면 x + x^(−1) = %d. %s의 값은 %d." % (s1, what, ans), topic="지수법칙과 곱셈 공식", level="상")


def q11(r):
    while True:
        al = r.randint(2, 4)
        be = al + r.randint(2, 5)
        N = be + r.randint(1, 4)
        if N > 12:
            continue
        break
    g = lambda n: -(n - al) * (n - be)
    def f(n, mode=0):
        v = g(n)
        if n % 2:
            if mode == 2 and v < 0:
                return 0
            return 1
        if v > 0:
            return 2
        if v == 0:
            return 2 if mode == 1 else (0 if mode == 3 else 1)
        return 0
    ans = sum(f(n) for n in range(2, N + 1))
    # 다른 방법: 실제 방정식 x^n = g(n)의 실근 개수를 부호로 직접
    def real_roots(n):
        v = g(n)
        cnt = 0
        for sgn in (1, -1):
            # x = sgn * |v|^(1/n)
            if v == 0:
                return 1
            x = sgn * abs(v) ** (1 / n)
            if abs(x ** n - v) < 1e-6 * max(1, abs(v)):
                cnt += 1
        return cnt
    assert ans == sum(real_roots(n) for n in range(2, N + 1))
    wrong = [sum(f(n, 1) for n in range(2, N + 1)), sum(f(n, 2) for n in range(2, N + 1)), sum(f(n, 3) for n in range(2, N + 1)), ans + 1, ans - 1, ans + 2]
    ch, an = mc(r, ans, wrong, fmt=str, lo=0)
    expr = poly([-1, al + be, -al * be], "n")
    prompt = "2 이상의 자연수 n에 대하여 %s의 n제곱근 중 실수인 것의 개수를 f(n)이라 할 때, f(2) + f(3) + f(4) + ⋯ + f(%d)의 값은?" % (expr, N)
    why = "%s = −(n − %d)(n − %d). n이 홀수이면 f(n) = 1, n이 짝수이면 (양수 2, 0이면 1, 음수 0). 합 %d." % (expr, al, be, ans)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="거듭제곱근의 개수(모의고사 변형)", level="상")


def q12(r):
    def root(n):
        for c in range(2, n + 1):
            e, v = 0, 1
            while v < n:
                v *= c; e += 1
            if v == n:
                return c
        return n
    kind = r.choice(["자연수", "유리수"])
    A = r.randint(10, 30)
    B = r.randint(20, 40)
    pairs = [(a, b) for a in range(2, A + 1) for b in range(2, B + 1)]
    if kind == "자연수":
        def ok(a, b):
            v = a
            while v < b:
                v *= a
            return v == b
    else:
        ok = lambda a, b: root(a) == root(b)
    ans = sum(1 for a, b in pairs if ok(a, b))
    # 검산: 실수 계산
    def ok2(a, b):
        x = math.log(b) / math.log(a)
        if kind == "자연수":
            return abs(x - round(x)) < 1e-9 and round(x) >= 1
        return any(abs(x * q - round(x * q)) < 1e-9 for q in range(1, 7))
    assert ans == sum(1 for a, b in pairs if ok2(a, b))
    noeq = sum(1 for a, b in pairs if ok(a, b) and a != b)
    ch, an = mc(r, ans, [noeq, ans + 1, ans - 1, ans + 2, ans - 2], fmt=str, lo=0)
    prompt = "2 ≤ a ≤ %d, 2 ≤ b ≤ %d인 두 자연수 a, b에 대하여 %s가 %s가 되도록 하는 순서쌍 (a, b)의 개수는?" % (A, B, "log_{a} b", kind)
    why = ("b = a^k (k는 자연수) 꼴" if kind == "자연수" else "a = c^p, b = c^q (같은 c의 거듭제곱) 꼴") + "인 순서쌍을 센다: %d개." % ans
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="로그의 값이 정수·유리수일 조건", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    for _ in range(2000):
        p, q = r.sample([2, 3, 5, 6, 7, 10, 4, 9, 8], 2)
        mm, nn = r.choice([1, 2]), r.choice([1, 2])
        s = r.choice([F(1), F(2), F(1, 2), F(3)])
        base = p ** mm * q ** nn
        # c = base^(1/s)
        c = None
        if s.denominator == 1:
            rt = round(base ** (1 / s.numerator))
            for cc in (rt - 1, rt, rt + 1):
                if cc > 1 and cc ** s.numerator == base:
                    c = cc
        else:
            c = base ** s.denominator
        if c is None or c > 5000 or c in (p, q):
            continue
        break
    else:
        raise RuntimeError
    x = math.log(c) / math.log(p); y = math.log(c) / math.log(q)
    assert abs(mm / x + nn / y - float(s)) < 1e-9
    cond = "%s + %s = %s" % ("[[%d/x]]" % mm, "[[%d/y]]" % nn, fs(s))
    return dict(type="short", prompt="두 실수 x, y에 대하여 %s = %s = k, %s일 때, 양수 k의 값을 구하시오." % ("%d^x" % p, "%d^y" % q, cond),
                answer=str(c), accept=[str(c)],
                why="x = %s, y = %s이므로 [[1/x]] = %s, [[1/y]] = %s. %s → log_{k} %d = %s → k = %d." % (lg(p, "k"), lg(q, "k"), "log_{k} %d" % p, "log_{k} %d" % q, cond, base, plain(s), c),
                topic="로그의 정의와 성질", level="중")


def s14(r):
    while True:
        p = r.randint(-6, 6)
        q = r.choice([x for x in range(-6, 7) if x != 0])
        if p * p - 4 * q <= 0 or p == 0:
            continue
        ans = F(p * p - 2 * q, q)
        break
    u = (p + math.sqrt(p * p - 4 * q)) / 2; v = (p - math.sqrt(p * p - 4 * q)) / 2
    assert abs(v / u + u / v - float(ans)) < 1e-9
    eq = "x^2 %s %sx %s %d = 0" % ("−" if p > 0 else "+", "" if abs(p) == 1 else abs(p), "+" if q > 0 else "−", abs(q))
    prompt = "이차방정식 %s의 두 근이 %s, %s일 때, log_{m} n + log_{n} m의 값을 구하시오. (풀이 과정을 쓰시오.)" % (eq, lg(2, "m"), lg(2, "n"))
    model = ("근과 계수의 관계에서 log₂ m + log₂ n = %d, log₂ m × log₂ n = %d. 밑변환 공식으로 log_{m} n + log_{n} m = [[log₂ n/log₂ m]] + [[log₂ m/log₂ n]] "
             "= [[(log₂ m + log₂ n)^2 − 2 log₂ m × log₂ n/log₂ m × log₂ n]] = [[%d − %s/%s]] = %s.") % (p, q, p * p, ("(%s)" % num(2 * q)) if q < 0 else str(2 * q), num(q), num(ans).replace("[[", "").replace("]]", ""))
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=48, model=model,
                keyPoints=["두 근의 합 %d, 곱 %d" % (p, q), "밑변환", "답 %s" % plain(ans)],
                rubric=[{"text": "근과 계수의 관계로 두 근의 합 log₂ m + log₂ n = %d, 두 근의 곱 log₂ m × log₂ n = %d임을 구함" % (p, q), "points": 3},
                        {"text": "밑변환하여 [[(log₂ m)^2 + (log₂ n)^2/log₂ m × log₂ n]] 꼴로 나타냄", "points": 3},
                        {"text": "답 %s" % plain(ans), "points": 2}],
                topic="이차방정식과 로그", level="중상")


def dec(x):
    x = F(x)
    s = "%.4f" % float(x)
    assert F(s) == x
    s = s.rstrip("0").rstrip(".")
    return s


def s15(r):
    L2, L3 = F(3010, 10000), F(4771, 10000)
    i, j = r.choice([(1, 1), (2, 1), (0, 2), (1, 2), (3, 0), (2, 0), (0, 1), (3, 1)])
    c = 2 ** i * 3 ** j
    inc = 10 * (i * L2 + j * L3)
    i2, j2 = r.choice([(1, 0), (0, 1), (1, 1), (2, 0)])
    k2 = r.choice([1, 2, 3])
    c2 = 2 ** i2 * 3 ** j2 * 10 ** k2
    assert c2 != c
    D = 10 * (k2 + i2 * L2 + j2 * L3)
    L1 = r.choice([30, 40, 45, 50, 55, 60])
    Lb = L1 + D
    assert abs(float(D) - 10 * math.log10(c2)) < 0.01
    prompt = ("소리의 세기가 I(W/m^2)일 때, 소리의 크기 L(dB)은 L = 10 log [[I/I₀]] (단, I₀은 상수)이다. log 2 = 0.3010, log 3 = 0.4771로 계산할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 소리의 세기가 %d배가 되면 소리의 크기는 몇 dB 커지는지 구하시오.\n(2) 소리의 크기가 %d dB에서 %s dB로 커졌을 때, 소리의 세기는 몇 배가 되었는지 구하시오.") % (c, L1, dec(Lb))
    ans = "(1) %s dB (2) %d배" % (dec(inc), c2)
    logc = " + ".join(x for x in [("%d log 2" % i if i > 1 else "log 2") if i else "", ("%d log 3" % j if j > 1 else "log 3") if j else ""] if x)
    model = ("(1) 세기가 I에서 %dI로 바뀌면 커진 양은 10 log [[%dI/I₀]] − 10 log [[I/I₀]] = 10 log %d = 10(%s) = %s(dB). "
             "(2) 처음과 나중의 세기를 I₁, I₂라 하면 %s − %d = 10 log [[I₂/I₁]]이므로 log [[I₂/I₁]] = %s = %d + %s = log %d. 따라서 %d배.") % (
        c, c, c, logc, dec(inc), dec(Lb), L1, dec(D / 10), k2, dec(D / 10 - k2), c2, c2)
    return dict(type="essay", prompt=prompt, answer=ans, h=60, model=model,
                keyPoints=["(1) 10 log %d" % c, dec(inc), "(2) log [[I₂/I₁]] = %s" % dec(D / 10), "%d배" % c2],
                rubric=[{"text": "(1) 커진 양이 10 log %d임을 식으로 나타냄" % c, "points": 3}, {"text": "(1) %s dB" % dec(inc), "points": 2},
                        {"text": "(2) 식 10 log [[I₂/I₁]] = %s 세움" % dec(D), "points": 2}, {"text": "(2) log [[I₂/I₁]] = %s 에서 %d배" % (dec(D / 10), c2), "points": 3}],
                topic="상용로그의 활용", level="상")


def s16(r):
    kind = r.choice(["같다", "합이 1"])
    n = r.choice([0, 1, 2, 3])
    if kind == "같다":
        k = r.choice([3, 4, 5, 6, 7]); d = k - 1
        al = [F(j, d) for j in range(0, d)]
        cond_txt = "log x의 소수 부분과 log x^%d의 소수 부분이 같다" % k
        deriv = "log x^%d − log x = %d log x가 정수이므로 %dα가 정수" % (k, d, d)
    else:
        k = r.choice([2, 3, 4, 5, 6]); d = k + 1
        al = [F(j, d) for j in range(1, d)]
        cond_txt = "log x의 소수 부분과 log x^%d의 소수 부분의 합이 1이다" % k
        deriv = "log x + log x^%d = %d log x가 정수이고 α ≠ 0이므로 %dα가 정수" % (k, d, d)
    # 검산: 분모 840 격자에서 조건을 만족하는 α를 모두 찾아 비교
    def frac(x):
        return x - (x.numerator // x.denominator)
    grid = [F(t, 840) for t in range(840)]
    if kind == "같다":
        found = [a for a in grid if frac(k * (n + a)) == a]
    else:
        found = [a for a in grid if a != 0 and frac(k * (n + a)) + a == 1]
    assert found == al, (found, al)
    logs = [n + a for a in al]
    S = sum(logs)
    ex = "10^%d" % S if S.denominator == 1 else "10^([[%d/%d]])" % (S.numerator, S.denominator)
    exp_plain = "10^%d" % S if S.denominator == 1 else "10^(%d/%d)" % (S.numerator, S.denominator)
    # 같은 값의 다른 표기(2라운드 추가): 10^2 = 100, 10^(1/2) = √10, 10^(3/2) = 10√10 — 채점 AI가 이것도 정답으로 보게 한다
    alts = []
    if S.denominator == 1 and S <= 4:
        alts.append(str(10 ** int(S)))
    elif S.denominator == 2 and S.numerator // 2 <= 2:
        h = S.numerator // 2
        alts.append(("" if h == 0 else str(10 ** h)) + "√{10}")
    same = (" (= %s)" % alts[0]) if alts else ""
    lo = "1" if n == 0 else "10^%d" % n if n > 1 else "10"
    hi = "10" if n == 0 else "10^%d" % (n + 1)
    prompt = ("%s ≤ x < %s인 실수 x에 대하여 %s. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) log x의 값을 모두 구하시오.\n(2) 조건을 만족시키는 모든 x의 값의 곱을 구하시오.") % (lo, hi, cond_txt)
    lst = ", ".join(plain(v) for v in logs)
    model = ("(1) log x = %d + α (0 ≤ α < 1)로 놓으면 %s이다. 0 ≤ α < 1에서 α = %s이므로 log x = %s. "
             "(2) 모든 x의 곱을 P라 하면 log P = %s = %s이므로 P = %s.") % (n, deriv, ", ".join(plain(a) for a in al), lst, " + ".join(plain(v) for v in logs), plain(S), exp_plain)
    return dict(type="essay", prompt=prompt, answer="(1) log x = %s (2) %s%s" % (lst, exp_plain, same), accept=[ex] + alts, h=72, model=model,
                keyPoints=["log x = %d + α" % n, deriv, "(1) %s" % lst, "(2) %s" % exp_plain],
                rubric=[{"text": "log x = %d + α (0 ≤ α < 1)로 놓음" % n, "points": 2},
                        {"text": "조건에서 %s임을 보임" % deriv, "points": 3},
                        {"text": "(1) log x의 값을 모두 구함 (log x = %s)" % lst, "points": 3},
                        {"text": "(2) 곱의 상용로그가 log x의 값들의 합(= %s)임을 이용" % plain(S), "points": 3},
                        {"text": "(2) %s%s — 값이 같으면 거듭제곱근 꼴 등 다른 표기도 인정" % (exp_plain, same), "points": 3}],
                topic="상용로그의 정수 부분과 소수 부분", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
