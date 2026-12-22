#!/usr/bin/env python3
"""미적2-01 「수열의 극한」(c2-seq) ③ 응용·심화 학교 시험형 20회 — 새 범위(2022 개정): 수열의 수렴·발산, 극한의 성질, 등비수열의 극한.
급수(c2-series)는 넣지 않는다. (2층 문제 검수팀 미적2-2팀, 2026-12-22)
옛 gen_c2-seq.py 에서 범위 안 문항(q1·q2·q3·q5·q6·q11·q12·s14·s16)은 그대로 가져오고, 급수 문항은 새 문항으로 바꿨다.
모든 정답은 Fraction 으로 계산하고 큰 n 대입으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from decimal import Decimal, getcontext
from common import mc as _mc

# ---- 정답 번호 고르게 (2층 검수팀 H, 12/15) ------------------------------------------------------------------
# common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 정답 자리를 가운데로 당겨 ②·③에 몰린다.
# 여기서는 정답 자리(①~⑤)를 먼저 정하고 — 지금까지 가장 덜 쓰인 자리부터 — 그 자리에 맞게
# 정답보다 작은 오답·큰 오답을 고른다. 출제자가 준 실수 유형 오답을 먼저 쓰고, 모자란 쪽만 정답 근처 값(같은 간격)으로 채운다.
# 양수 정답에 0·음수 채움값은 넣지 않고, lo/hi 범위도 지킨다. 최종 검사(서로 다른 5개·정답 하나)는 common.mc 가 한다.
_mc_common = _mc      # common.mc 원본(위의 예비 오답 감싸개는 더 쓰지 않는다 — 개수 문제에 음수·분수 보기가 섞이던 원인)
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



META = dict(unit="c2-seq", tag="미적2-01", title="수열의 극한", grade="기하·미적분2")
M = "−"
LIM = "lim_{n→∞} "


def poly(cs, v="n"):
    """[(계수, 차수), ...] → '3n^2 − 2n + 1'"""
    out = []
    for c, p in cs:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        if p == 0:
            body = fs(a)
        else:
            body = ("" if a == 1 else fs(a)) + v + ("" if p == 1 else "^%d" % p)
        if not out:
            out.append((M if c < 0 else "") + body)
        else:
            out.append((" %s " % M if c < 0 else " + ") + body)
    return "".join(out) if out else "0"


def sgn(c, body):
    """c의 부호로 ' + body' / ' − body' (body 는 절댓값 쪽)"""
    return (" %s " % M if c < 0 else " + ") + body


def josa(x, a="을", b="를"):
    """숫자 x 뒤의 조사(을/를): 끝자리 0,1,3,6,7,8 → 받침 있음"""
    d = str(x)[-1]
    return a if d in "013678" else b


def cn(c, v):
    """계수 1 생략: cn(1,'n^2')='n^2', cn(3,'n')='3n'"""
    return ("" if c == 1 else str(c)) + v


def near(x, y, eps=1e-9):
    return abs(float(x) - float(y)) < eps


def N_(v):
    """정수·분수 표기(빼기 −)"""
    return fs(v).replace("-", M)


def par(v):
    """음수면 괄호"""
    s = N_(v)
    return "(%s)" % s if s.startswith(M) else s


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        p, rr, t = r.randint(1, 4), r.randint(1, 4), r.randint(1, 5)
        q, s, u = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, -1, -3]), r.randint(1, 6)
        ans = F(p * rr, t)
        if ans not in (F(q * s, u), F(p + rr, t)):
            break
    n = 10 ** 9
    assert near(F((p * n + q) * (rr * n + s), t * n * n + u), ans, 1e-6)
    num = "(%s)(%s)" % (poly([(p, 1), (q, 0)]), poly([(rr, 1), (s, 0)]))
    ch, a = mc(r, ans, [F(q * s, u), F(p * rr, u), F(p + rr, t), F(p * rr), F(q * s, t), 0])
    return dict(type="mc", prompt="%s[[%s/%s]]의 값은?" % (LIM, num, poly([(t, 2), (u, 0)])), choices=ch, answer=a,
                why="분자·분모를 n^2으로 나누면 %d × %d ÷ %d = %s." % (p, rr, t, plain(ans)), topic="∞/∞ 꼴의 극한", level="하")


def q2(r):
    a, b = r.sample(range(0, 11), 2)
    if a < b:
        a, b = b, a
    ans = F(a - b, 2)
    getcontext().prec = 60
    n = Decimal(10) ** 12
    v = (n * n + a * n).sqrt() - (n * n + b * n).sqrt()
    assert abs(v - Decimal(ans.numerator) / Decimal(ans.denominator)) < Decimal("1e-9")
    t1 = "√{n^2 + %s}" % cn(a, "n")
    t2 = "n" if b == 0 else "√{n^2 + %s}" % cn(b, "n")
    ch, a2 = mc(r, ans, [F(a - b), F(a + b, 2), F(a - b, 4), 0, F(a - b, 2) + 1])
    return dict(type="mc", prompt="%s(%s %s %s)의 값은?" % (LIM, t1, M, t2), choices=ch, answer=a2,
                why="분모·분자에 켤레식을 곱하면 [[%s/%s + %s]] → %d ÷ 2 = %s." % (cn(a - b, "n"), t1, t2, a - b, plain(ans)),
                topic="∞−∞ 꼴의 극한", level="하")


def q3(r):
    p = r.choice([3, 4, 5, 6])
    q = r.choice([x for x in range(2, p)])
    c = r.choice([1, 2, 3])
    sgn_q = r.choice([1, -1])
    ans = F(c * p)
    n = 300
    qq = sgn_q * q
    val = F(c * p ** (n + 1) + qq ** n, p ** n + q ** (n + 1))
    assert abs(val - ans) < F(1, 10 ** 20)
    qs = "%d^n" % q if sgn_q > 0 else "(%s%d)^n" % (M, q)
    cs = "" if c == 1 else str(c) + "×"
    ch, a = mc(r, ans, [F(c), F(p), F(c * p, q), F(c * p * p), F(c * q), F(c, p)])
    return dict(type="mc", prompt="%s[[%s%d^(n+1) + %s/%d^n + %d^(n+1)]]의 값은?" % (LIM, cs, p, qs, p, q), choices=ch, answer=a,
                why="분자·분모를 %d^n으로 나누면 |%d/%d| < 1인 항은 0으로 간다. %s." % (p, q, p, plain(ans)), topic="등비수열의 극한", level="하")


def q4(r):
    """극한의 성질 — 두 수렴하는 수열의 합·곱·몫"""
    while True:
        al, be = r.choice([1, 2, 3, 4, 5, -1, -2, -3]), r.choice([1, 2, 3, 4, -1, -2])
        p, q, s = r.choice([1, 2, 3]), r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3])
        kind = r.randrange(3)
        if kind == 0:      # (p a_n b_n + q) / (a_n + s)
            if al + s == 0:
                continue
            ans = F(p * al * be + q, al + s)
            expr = "[[%sa_{n}b_{n}%s/a_{n} + %d]]" % ("" if p == 1 else p, sgn(q, str(abs(q))), s)
            wrong = [F(p * al * be - q, al + s), F(p * (al + be) + q, al + s), F(p * al * be + q, al - s) if al != s else ans + 1, F(p * al * be + q), F(al * be + q, al + s)]
            why = "극한의 성질에서 [[%d × %s × %s%s/%s + %d]] = %s." % (p, par(al), par(be), sgn(q, str(abs(q))), par(al), s, plain(ans))
            chk = lambda a, b: F(p * a * b + q, 1) / (a + s)
        elif kind == 1:    # (p a_n + q b_n)(a_n − b_n)
            ans = F((p * al + q * be) * (al - be))
            expr = "(%sa_{n}%s)(a_{n} %s b_{n})" % ("" if p == 1 else p, sgn(q, cn(abs(q), "b_{n}")), M)
            wrong = [F((p * al + q * be) * (al + be)), F((p * al - q * be) * (al - be)), F(p * al + q * be), F(p * al * al - q * be * be), F((al + be) * (al - be))]
            why = "극한의 성질에서 (%d × %s%s × %s)(%s %s %s) = %s." % (p, par(al), sgn(q, str(abs(q))), par(be), par(al), M, par(be), plain(ans))
            chk = lambda a, b: (p * a + q * b) * (a - b)
        else:              # (a_n^2 + q b_n) / (s b_n)
            ans = F(al * al + q * be, s * be)
            expr = "[[a_{n}^2%s/%sb_{n}]]" % (sgn(q, cn(abs(q), "b_{n}")), "" if s == 1 else s)
            wrong = [F(2 * al + q * be, s * be), F(al * al - q * be, s * be), F(al * al + q * be, be) if s != 1 else ans + 1, F(al * al + q, s), F(al + q * be, s * be)]
            why = "극한의 성질에서 [[%s^2%s × %s/%d × %s]] = %s." % (par(al), sgn(q, str(abs(q))), par(be), s, par(be), plain(ans))
            chk = lambda a, b: (a * a + q * b) / (s * b)
        if ans.denominator <= 6 and abs(ans) <= 40:
            break
    e = F(1, 10 ** 9)                     # a_n = α + 1/n, b_n = β − 1/n 을 큰 n에서 대입해 확인
    assert near(chk(al + e, be - e), ans, 1e-6)
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="두 수열 {a_{n}}, {b_{n}}에 대하여 %sa_{n} = %s, %sb_{n} = %s일 때, %s%s의 값은?" % (LIM, N_(al), LIM, N_(be), LIM, expr),
                choices=ch, answer=a, why=why, topic="수열의 극한의 성질", level="하")


def q5(r):
    a, b = r.randint(-3, 9), r.choice([3, 4, 5, 6, 7])
    while a % 2 == 0 and b % 2 == 0:  # (2x − 4)/6 처럼 약분되는 꼴은 다시 뽑는다
        a, b = r.randint(-3, 9), r.choice([3, 4, 5, 6, 7])
    xs = [x for x in range(-60, 61) if -1 < F(2 * x - a, b) <= 1]
    cnt = len(xs)
    alt = len([x for x in range(-60, 61) if -1 <= F(2 * x - a, b) <= 1])
    alt2 = len([x for x in range(-60, 61) if -1 < F(2 * x - a, b) < 1])
    ch, a2 = mc(r, cnt, [alt, alt2, cnt + 1, cnt - 1, cnt + 2, 2 * cnt])
    num = poly([(2, 1), (-a, 0)], "x")
    return dict(type="mc", prompt="수열 {([[%s/%d]])^n}이 수렴하도록 하는 정수 x의 개수는?" % (num, b), choices=ch, answer=a2,
                why="공비 r에 대해 −1 < r ≤ 1이어야 하므로 −%d < %s ≤ %d. 정수 x는 %s의 %d개." % (b, num, b, ", ".join(map(str, xs)), cnt),
                topic="등비수열의 수렴 조건", level="중")


def q6(r):
    while True:
        p, q, s, k = r.randint(1, 4), r.randint(-5, 6), r.choice([1, 2, 3, -1, -2]), r.randint(-3, 6)
        if k == p:
            continue
        L = F(q - k * s, k - p)
        if L + s == 0 or L == 0 or L == k:
            continue
        break
    Ln = L + F(1, 10 ** 12)
    assert near((p * Ln + q) / (Ln + s), k, 1e-6)
    ch, a = mc(r, L, [F(k), F(q + k * s, k - p), F(q - k * s, p - k), F(q, s), F(k * s - q, k + p) if k + p else L + 2])
    pa = ("" if p == 1 else str(p)) + "a_{n}"
    return dict(type="mc", prompt="수렴하는 수열 {a_{n}}이 %s[[%s/a_{n}%s]] = %d%s 만족시킬 때, %sa_{n}의 값은?"
                % (LIM, pa + sgn(q, str(abs(q))) if q else pa, sgn(s, str(abs(s))), k, josa(k), LIM),
                choices=ch, answer=a, why="lim a_{n} = α로 놓으면 [[%sα%s/α%s]] = %d에서 α = %s." % (cn(p, ""), sgn(q, str(abs(q))), sgn(s, str(abs(s))), k, plain(L)),
                topic="극한의 성질", level="중")


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
A_, B_ = "{a_{n}}", "{b_{n}}"
# ※ 인쇄 화면의 <보기> 상자 안에서는 lim_{…} 기호가 상자 제목 자리로 튀어 올라간다 → 상자 안 문장은 기호 없이 말로 쓴다.
# (참/거짓은 수학 사실 — 거짓 문장은 반례를 옆에 적어 둔다. 급수 문장은 쓰지 않는다.)
BOGI_T = ["두 수열 %s, %s이 모두 수렴하면 수열 {a_{n} + b_{n}}도 수렴한다." % (A_, B_),
          "수열 %s이 수렴하면 수열 {a_{n+1} − a_{n}}은 0으로 수렴한다." % A_,
          "두 수열 %s, {a_{n} + b_{n}}이 모두 수렴하면 수열 %s도 수렴한다." % (A_, B_),
          "수열 %s이 수렴하면 수열 {a_{n}^2}도 수렴한다." % A_,
          "두 수열 %s, %s이 모두 수렴하면 수열 {a_{n}b_{n}}도 수렴한다." % (A_, B_),
          "수열 %s이 0으로 수렴하고 수열 %s이 수렴하면 수열 {a_{n}b_{n}}은 0으로 수렴한다." % (A_, B_)]
BOGI_F = ["수열 {a_{n} + b_{n}}이 수렴하면 두 수열 %s, %s은 모두 수렴한다." % (A_, B_),               # 반례: a_n = n, b_n = −n
          "수열 {a_{n}b_{n}}이 수렴하면 두 수열 %s, %s 중 적어도 하나는 수렴한다." % (A_, B_),        # 반례: a_n = b_n = (−1)^n
          "수열 {a_{n}^2}이 수렴하면 수열 %s도 수렴한다." % A_,                                        # 반례: a_n = (−1)^n
          "두 수열 %s, %s이 모두 발산하면 수열 {a_{n} + b_{n}}도 발산한다." % (A_, B_),               # 반례: a_n = n, b_n = −n
          "두 수열 %s, %s이 수렴하고 모든 자연수 n에 대하여 a_{n} < b_{n}이면 수열 %s의 극한값은 수열 %s의 극한값보다 작다." % (A_, B_, A_, B_),   # 반례: a_n = 0, b_n = 1/n
          "수열 %s이 0으로 수렴하면 수열 {a_{n}b_{n}}도 0으로 수렴한다." % A_]                         # 반례: a_n = 1/n, b_n = n
_CLASH = [(3, 2), (0, 0), (0, 3), (4, 1), (5, 5), (4, 5)]      # (참 번호, 거짓 번호): 한 문제에 같이 나오면 서로 힌트가 되는 쌍


def q7(r):
    """<보기> ㄱㄴㄷ — 수열의 수렴과 발산 (모의고사형)"""
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    while True:
        tp, fp = r.sample(BOGI_T, 3), r.sample(BOGI_F, 3)
        lines = [(tp if t else fp)[k] for k, t in enumerate(truth)]
        if not any(BOGI_T[i] in lines and BOGI_F[j] in lines for i, j in _CLASH):
            break
    for k, t in enumerate(truth):
        assert (lines[k] in BOGI_T) == bool(t) and (lines[k] in BOGI_F) != bool(t)
    key = ", ".join("ㄱㄴㄷ"[k] for k, t in enumerate(truth) if t)
    others = [x for x in SETS if x != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="두 수열 {a_{n}}, {b_{n}}에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="수렴하는 수열의 극한의 성질로 참인 것을 확인하고, 거짓인 것은 반례를 든다(a_{n} = (−1)^n, a_{n} = n과 b_{n} = −n, a_{n} = [[1/n]]과 b_{n} = n, a_{n} = 0과 b_{n} = [[1/n]] 등). 옳은 것은 %s." % key,
                topic="수열의 수렴·발산(<보기>)", level="중")


def q8(r):
    """lim (an + b)a_n = L → lim (cn^2 + d)a_n / (en + f)"""
    while True:
        a, b, L = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, -1, -2]), r.choice([2, 3, 4, 6, 8, 9, 12, -4, -6])
        c, d, e, f = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, -1]), r.choice([1, 2, 3]), r.choice([1, 2, -1])
        ans = F(c * L, a * e)
        if ans.denominator <= 4 and ans not in (F(L), F(c * L, e)):
            break
    n = 10 ** 9
    an = F(L, a * n + b)          # 조건을 만족시키는 수열 하나로 확인
    assert near((c * n * n + d) * an / (e * n + f), ans, 1e-6)
    ch, a2 = mc(r, ans, [F(c * L, e), F(c * L * a, e), F(L, a), F(c, e), F(c * L, a), F(L * e, a * c)])
    t1 = poly([(a, 1), (b, 0)])
    t2 = "[[%s/%s]]" % (poly([(c, 2), (d, 0)]), poly([(e, 1), (f, 0)]))
    return dict(type="mc", prompt="수열 {a_{n}}이 %s(%s)a_{n} = %s%s 만족시킬 때, %s%sa_{n}의 값은?" % (LIM, t1, N_(L), josa(L), LIM, t2),
                choices=ch, answer=a2,
                why="na_{n} = (%s)a_{n} × [[n/%s]] → %s × [[1/%d]] = %s. %sa_{n} = [[%s/%s]] × na_{n} → [[%d/%d]] × %s = %s."
                % (t1, t1, N_(L), a, N_(F(L, a)), t2, poly([(c, 2), (d, 0)]), poly([(e, 2), (f, 1)]), c, e, par(F(L, a)), plain(ans)),
                topic="극한의 성질의 활용", level="중")


def q9(r):
    """미정계수 — ∞/∞ 꼴이 수렴할 조건"""
    while True:
        p, q, L, c = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, -1, -2, -3]), r.choice([2, 3, 4, 5, 6, -2, -3]), r.choice([1, 2, 3, 5, -1, -4])
        a, b = 0, p * L
        kind = r.randrange(2)
        break
    n = 10 ** 9
    assert near(F(a * n * n + b * n + c, p * n + q), L, 1e-6)
    # 전수 조사: a ≠ 0이면 발산하므로 a = 0, 그때 b/p = L 인 정수 b는 하나
    assert [B for B in range(-60, 61) if F(B, p) == L] == [b]
    ask = "a + b" if kind == 0 else "b"
    ansv = b
    ch, a2 = mc(r, ansv, [L, p + L, F(L, p) if L % p == 0 and L // p != b else b + 1, b + c, b - q, 2 * b, -b])
    return dict(type="mc", prompt="두 상수 a, b에 대하여 %s[[an^2 + bn%s/%s]] = %s일 때, %s의 값은?" % (LIM, sgn(c, str(abs(c))), poly([(p, 1), (q, 0)]), N_(L), ask),
                choices=ch, answer=a2,
                why="a ≠ 0이면 발산하므로 a = 0. 이때 극한값은 [[b/%d]] = %s이므로 b = %s. 따라서 %s = %s." % (p, N_(L), N_(b), ask, N_(b)),
                topic="극한값이 주어질 때 미정계수", level="중상")


def q10(r):
    """좌표평면 위의 선분의 길이와 ∞ − ∞ 꼴"""
    while True:
        p, k = r.choice([1, 2, 3]), r.randint(2, 15)
        ans = F(k, 2 * p)
        if ans.denominator <= 6:
            break
    getcontext().prec = 60
    n = Decimal(10) ** 12
    v = (p * p * n * n + k * n).sqrt() - p * n
    assert abs(v - Decimal(ans.numerator) / Decimal(ans.denominator)) < Decimal("1e-9")
    ch, a2 = mc(r, ans, [F(k), F(k, p), F(k, 2), F(k, 4 * p), F(k, 2 * p * p), F(2 * k, p)])
    A = "A_{n}(%s, 0)" % cn(p, "n")
    return dict(type="mc", prompt="자연수 n에 대하여 좌표평면 위의 두 점 %s, B_{n}(0, √{%s}) 사이의 거리를 l_{n}이라 할 때, %s(l_{n} %s %s)의 값은?"
                % (A, cn(k, "n"), LIM, M, cn(p, "n")), choices=ch, answer=a2,
                why="l_{n} = √{%s + %s}이므로 l_{n} %s %s = [[%s/√{%s + %s} + %s]] → [[%d/%d]] = %s."
                % (cn(p * p, "n^2"), cn(k, "n"), M, cn(p, "n"), cn(k, "n"), cn(p * p, "n^2"), cn(k, "n"), cn(p, "n"), k, 2 * p, plain(ans)),
                topic="∞ − ∞ 꼴의 활용(선분의 길이)", level="상")


def q11(r):
    p, a, b = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, 4]), r.choice([0, 1, 2, -1, 3])
    u = r.choice([F(1, 2), F(-1, 2), F(1, 3), F(2, 3)])
    v = r.choice([2, 3, -2, -3])

    def f(x):
        x = F(x)
        if abs(x) < 1: return a * x + b
        if abs(x) > 1: return p * x
        return F(p * x + a * x + b, 2)
    for x in (u, v, 1):
        n = 150
        val = F(p * x ** (2 * n + 1) + a * x + b, x ** (2 * n) + 1)
        assert abs(val - f(x)) < F(1, 10 ** 15) or x == 1 and val == f(x)
    ans = f(u) + f(1) + f(v)
    wrong = [f(u) + p + f(v), f(u) + (a + b) + f(v), f(u) + f(v), a * u + b + f(1) + a * v + b, p * u + f(1) + p * v]
    ch, an = mc(r, ans, wrong)
    num = "%sx^(2n+1)%s%s" % ("" if p == 1 else (M if p == -1 else str(p).replace("-", M)), sgn(a, ("" if abs(a) == 1 else str(abs(a))) + "x"), sgn(b, str(abs(b))) if b else "")
    return dict(type="mc", prompt="함수 f(x) = %s[[%s/x^(2n) + 1]]에 대하여 f(%s) + f(1) + f(%d)의 값은?" % (LIM, num, fs(u), v),
                choices=ch, answer=an, why="|x| < 1이면 f(x) = %s, |x| > 1이면 f(x) = %s, f(1) = %s. 합 %s."
                % (poly([(a, 1), (b, 0)], "x"), poly([(p, 1)], "x"), plain(f(1)), plain(ans)), topic="x^n을 포함한 극한으로 정의된 함수", level="상")


def q12(r):
    while True:
        a, b, c = r.randint(1, 5), r.randint(1, 4), r.randint(-4, 4)
        if a * b - c != 0 and a + c != 0:
            break
    def S(n): return F(a * n + c, n + b)
    n = 10 ** 8
    an = S(n) - S(n - 1)
    assert an == F(a * b - c, (n + b) * (n + b - 1))
    ans = F(a * b - c)
    assert near(n * n * an, ans, 1e-4)
    ch, an2 = mc(r, ans, [F(a), F(a * b + c), F(a * b), F(c - a * b), F(a * b - c, 2), F(b)])
    return dict(type="mc", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = [[%s/n + %d]]일 때, %sn^2a_{n}의 값은?" % (poly([(a, 1), (c, 0)]), b, LIM),
                choices=ch, answer=an2, why="n ≥ 2에서 a_{n} = S_{n} − S_{n−1} = [[%d/%s]]이므로 극한은 %d." % (a * b - c, ("n(n + 1)" if b == 1 else "(n + %d)(n + %d)" % (b, b - 1)), a * b - c),
                topic="부분합과 극한", level="상")


# ------------------------------------------------------------------ 서답·서술
_DECK13 = [(c, L) for c in (1, 2, 3, 4) for L in (1, 2, 3, 4, 5, -1, -2, -3)]
random.Random("c2-seq-new-deck13").shuffle(_DECK13)


def s13(r):
    c, L = _DECK13.pop()                 # 20회가 서로 다르게: 가능한 구성을 섞어 한 장씩
    a, b = c * c, 2 * c * L
    # 전수 조사: 극한값이 L이 되는 (a, b)는 하나뿐 — a ≠ c^2이면 발산, a = c^2이면 극한값 b/(2c)
    assert [B for B in range(-80, 81) if F(B, 2 * c) == L] == [b]
    getcontext().prec = 60
    n = Decimal(10) ** 12
    v = (a * n * n + b * n).sqrt() - c * n
    assert abs(v - L) < Decimal("1e-9")
    ans = a + b
    return dict(type="short", prompt="두 상수 a, b에 대하여 %s(√{an^2 + bn} %s %s) = %s일 때, a + b의 값을 구하시오." % (LIM, M, cn(c, "n"), N_(L)),
                answer=str(ans), accept=[N_(ans)],
                why="유리화하면 [[(a %s %d)n^2 + bn/√{an^2 + bn} + %s]]. 수렴하려면 a = %d이고, 이때 극한값은 [[b/%d]] = %s이므로 b = %s. a + b = %s."
                % (M, c * c, cn(c, "n"), a, 2 * c, N_(L), N_(b), N_(ans)), topic="∞ − ∞ 꼴과 미정계수", level="중")


def s14(r):
    while True:
        p = r.randint(1, 4)
        lo, hi = r.randint(1, 5), r.randint(1, 5)
        c, d, e = r.randint(1, 4), r.choice([1, 2, 3, -1]), r.randint(1, 3)
        if p + e != 0 and c * p + d != 0:
            break
    ans = F(c * p + d, p + e)
    n = 10 ** 6
    xn = F(2 * p * n * n + n, 2 * n)  # 부등식 사이의 수열 하나로 확인
    assert F(p * n * n - lo, n) < xn < F(p * n * n + hi * n, n)
    assert near(F(c * xn + d * n, xn + e * n), ans, 1e-5)
    prompt = ("수열 {a_{n}}이 모든 자연수 n에 대하여 %s %s %d < na_{n} < %s + %s을 만족시킬 때, %s[[%sa_{n} %s/a_{n} + %sn]]의 값을 구하시오. (풀이 과정을 쓰시오.)"
              % (cn(p, "n^2"), M, lo, cn(p, "n^2"), cn(hi, "n"), LIM, "" if c == 1 else c, ("+ %sn" % ("" if d == 1 else d)) if d > 0 else "%s %sn" % (M, "" if d == -1 else -d), "" if e == 1 else e))
    model = ("각 변을 n^2으로 나누면 %d − [[%d/n^2]] < [[a_{n}/n]] < %d + [[%d/n]]이고 양 끝의 극한이 모두 %d이므로 b_{n} = [[a_{n}/n]]이라 하면 lim b_{n} = %d. "
             "분자·분모를 n으로 나누면 [[%s%s/b_{n} + %d]] → [[%d × %d%s/%d + %d]] = %s." % (p, lo, p, hi, p, p, cn(c, "b_{n}"), sgn(d, str(abs(d))), e, c, p, sgn(d, str(abs(d))), p, e, plain(ans)))
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=48, model=model,
                keyPoints=["n^2으로 나누어 샌드위치", "lim a_{n}/n = %d" % p, "답 %s" % plain(ans)],
                rubric=[{"text": "각 변을 n^2으로 나누고 수열의 극한의 대소 관계로 lim a_{n}/n = %d%s 구함" % (p, josa(p)), "points": 4},
                        {"text": "구하는 식의 분자·분모를 n으로 나누어 a_{n}/n으로 나타냄", "points": 2}, {"text": "답 %s" % plain(ans), "points": 2}],
                topic="수열의 극한의 대소 관계", level="중상")


_DECK15 = [(c, m, q) for c in (1, 2) for m in ((2, 3, 4, 5) if c == 1 else (3, 4, 5, 6)) for q in (1, 2, 3)]
random.Random("c2-seq-new-deck15").shuffle(_DECK15)


def s15(r):
    """r의 범위에 따른 등비수열의 극한"""
    c, m, q = _DECK15.pop()
    p = m * (1 + q) - c
    assert p > 0

    def f(x, n=400):
        x = F(x)
        return (c * x ** (n + 1) + p) / (x ** n + q)
    lo, mid = F(p, q), F(c + p, 1 + q)
    assert mid == m and lo != m
    for x in (F(1, 2), F(1, 3), F(3, 4)):
        assert abs(f(x) - lo) < F(1, 10 ** 30)
    assert f(1) == mid
    for x in (2, 3, F(3, 2), F(5, 2)):
        assert abs(f(x) - c * x) < F(1, 10 ** 30)
    big = F(m, c)                        # r > 1에서 cr = m
    assert big > 1
    sols = sorted({1, big})
    cr = "r^(n+1)" if c == 1 else "%dr^(n+1)" % c
    expr = "[[%s + %d/r^n + %d]]" % (cr, p, q)
    prompt = ("양수 r에 대하여 %s%s의 값을 f(r)라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 0 < r < 1, r = 1, r > 1일 때 f(r)를 각각 구하시오.\n(2) f(r) = %d%s 만족시키는 양수 r의 값을 모두 구하시오." % (LIM, expr, m, josa(m)))
    ans2 = ", ".join(plain(x) for x in sols)
    model = ("(1) 0 < r < 1이면 r^n → 0이므로 f(r) = %s. r = 1이면 f(1) = [[%d + %d/1 + %d]] = %d. r > 1이면 분자·분모를 r^n으로 나누어 f(r) = %s. "
             "(2) 0 < r < 1에서는 f(r) = %s ≠ %d, r = 1이면 f(1) = %d, r > 1이면 %s = %d에서 r = %s(> 1). 따라서 r = %s."
             % (plain(lo), c, p, q, m, cn(c, "r"), plain(lo), m, m, cn(c, "r"), m, plain(big), ans2))
    return dict(type="essay", prompt=prompt, answer="(1) 0 < r < 1: %s, r = 1: %d, r > 1: %s (2) r = %s" % (plain(lo), m, cn(c, "r"), ans2), h=60, model=model,
                keyPoints=["0<r<1: %s" % plain(lo), "r=1: %d" % m, "r>1: %s" % cn(c, "r"), "r = %s" % ans2],
                rubric=[{"text": "(1) 0 < r < 1일 때 %s, r = 1일 때 %d" % (plain(lo), m), "points": 3},
                        {"text": "(1) r > 1일 때 분자·분모를 r^n으로 나누어 %s" % cn(c, "r"), "points": 3},
                        {"text": "(2) 세 경우를 각각 살펴 r = %s (하나만 찾으면 2점)" % ans2, "points": 4}],
                topic="r의 범위에 따른 등비수열의 극한", level="상")


def s16(r):
    k, c = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, -3])
    t1, t2 = r.choice([F(1, 2), F(-1, 2), F(1, 3)]), r.choice([2, -2, 3])
    a, b = -c, k

    def f(x):
        x = F(x)
        if abs(x) < 1: return a * x * x + b * x + c
        if abs(x) > 1: return k * x
        return F(k * x + a + b * x + c, 2)
    # 연속 조건 확인: x = ±1에서 양쪽 식의 값과 f(±1)이 같다
    for x in (1, -1):
        assert a * x * x + b * x + c == k * x == f(x)
    # 유일성: 연속이 되게 하는 (a, b)는 하나뿐 (전수 조사)
    assert [(A, B) for A in range(-10, 11) for B in range(-10, 11) if A + B + c == k and A - B + c == -k] == [(a, b)]
    for x in (t1, t2):
        n = 120
        assert abs(F(k * x ** (2 * n + 1) + a * x * x + b * x + c, x ** (2 * n) + 1) - f(x)) < F(1, 10 ** 12)
    val = f(t1) + f(t2)
    kx = "x^(2n+1)" if k == 1 else ("%sx^(2n+1)" % (M if k == -1 else str(k).replace("-", M)))
    prompt = ("함수 f(x) = %s[[%s + ax^2 + bx %s %d/x^(2n) + 1]]이 모든 실수 x에서 연속일 때, 다음 물음에 답하시오. (단, a, b는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) |x| < 1, |x| > 1, x = 1, x = −1일 때 f(x)를 각각 a, b를 써서 나타내시오.\n(2) a, b의 값을 구하고, f(%s) + f(%d)의 값을 구하시오."
              % (LIM, kx, "+" if c > 0 else M, abs(c), fs(t1), t2))
    model = ("(1) |x| < 1: ax^2 + bx %s %d, |x| > 1: %s, f(1) = [[%d + a + b/2]], f(−1) = [[%d + a − b/2]]. "
             "(2) x = 1에서 연속: a + b %s %d = %d, x = −1에서 연속: a − b %s %d = %d. a = %d, b = %d. f(%s) + f(%d) = %s + %s = %s."
             % ("+" if c > 0 else M, abs(c), poly([(k, 1)], "x"), k + c, -k + c, "+" if c > 0 else M, abs(c), k, "+" if c > 0 else M, abs(c), -k,
                a, b, plain(t1), t2, plain(f(t1)), plain(f(t2)) if f(t2) >= 0 else "(%s)" % plain(f(t2)), plain(val)))
    return dict(type="essay", prompt=prompt, answer="a = %d, b = %d, f(%s) + f(%d) = %s" % (a, b, plain(t1), t2, plain(val)), h=72, model=model,
                keyPoints=["|x|<1: ax^2+bx%+d" % c, "|x|>1: %s" % poly([(k, 1)], "x"), "a + b + c = %d, a − b + c = %d" % (k, -k), "a = %d, b = %d" % (a, b), plain(val)],
                rubric=[{"text": "(1) |x| < 1일 때 ax^2 + bx %s %d, |x| > 1일 때 %s" % ("+" if c > 0 else M, abs(c), poly([(k, 1)], "x")), "points": 3},
                        {"text": "(1) f(1), f(−1)을 a, b로 바르게 나타냄", "points": 2},
                        {"text": "(2) x = 1, x = −1에서의 연속 조건으로 식 두 개를 세움", "points": 4},
                        {"text": "a = %d, b = %d" % (a, b), "points": 2}, {"text": "f(%s) + f(%d) = %s" % (plain(t1), t2, plain(val)), "points": 3}],
                topic="극한으로 정의된 함수의 연속", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
