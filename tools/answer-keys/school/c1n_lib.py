#!/usr/bin/env python3
"""미적분1 새 소단원(2차: c1-limit · c1-diffapp · c1-int) ① 개념 · ② 연산 생성기 공통 도구 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
다항식 계산(Fraction, 계수는 낮은 차수 → 높은 차수), 표기(pstr · I(정적분 기호) · LX(극한 기호) · jo(조사)), 정답 번호를 고르게 놓는 mc.
gen_c1-int.py 의 도구를 그대로 옮기고 fresh(한 장에 같은 문제 두 번 금지) · acc(정답 표기 여러 가지)를 더했다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


# ---------------------------------------------------------------- 정답 번호 고르게 (검수 I팀, 12/15)
# 한 회차의 선택형 12문항에 정답 자리 ①~⑤를 2~3번씩 나눠 준다(문항 내용의 난수 순서는 건드리지 않는다).
# 오답은 주어진 후보(학생 실수 유형)를 먼저 쓰고, 정답보다 작은/큰 쪽이 모자랄 때만 '정답 ± 같은 간격' 값으로 채운다.
import random as _rnd
_mc_common = mc


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    return r._slots.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, fill=True):
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    f = fmt or fs

    def ok(w):
        if not isinstance(w, (int, F)) or isinstance(w, bool) or w == ans:
            return False
        if (lo is not None and not w > lo) or (hi is not None and not w <= hi):
            return False
        try:
            return f(w) != f(ans)
        except Exception:
            return False
    cands = []
    for w in wrong:
        if isinstance(w, F) and w.denominator == 1 and isinstance(ans, int):
            w = int(w)
        if ok(w) and w not in cands:
            cands.append(w)
    pos_only = ans > 0 and all(w > 0 for w in cands)
    lows, highs = [w for w in cands if w < ans], [w for w in cands if w > ans]
    if fill:
        if isinstance(ans, F) and ans.denominator > 1:
            step = F(1, ans.denominator)
        else:
            gaps = [abs(w - ans) for w in cands if F(w).denominator == 1]
            step = int(min(gaps)) if gaps else 1
        k = 1
        while (len(lows) < 4 or len(highs) < 4) and k <= 40:
            for c, side in ((ans - step * k, lows), (ans + step * k, highs)):
                if len(side) < 4 and ok(c) and c not in lows and c not in highs and (c > 0 or not pos_only):
                    side.append(c)
            k += 1
    t = _slot(r)
    t = min(max(t, 4 - len(highs)), len(lows))
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def bogi_opts(r, key, sets=("ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ")):
    """<보기> ㄱㄴㄷ 선택지 5개: 정답 조합이 놓일 자리를 고르게"""
    sets = list(sets)
    ki = sets.index(key)
    lows, highs = sets[:ki], sets[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=sets.index)
    return opts, str(opts.index(key) + 1)
# ----------------------------------------------------------------



# ---------------------------------------------------------------- 다항식 도구 (계수: 낮은 차수 → 높은 차수)
def P(*c): return [F(x) for x in c]
def ev(c, x):
    s = F(0)
    for a in reversed(c):
        s = s * x + a
    return s
def der(c): return [i * c[i] for i in range(1, len(c))] or [F(0)]
def add(a, b):
    n = max(len(a), len(b)); return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
def sc(a, k): return [x * k for x in a]
def mul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r
def pdiv(a, b):
    a = list(a); q = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        k = a[-1] / b[-1]; d = len(a) - len(b); q[d] = k
        for i, y in enumerate(b):
            a[i + d] -= k * y
        a.pop()
    return q, (a or [F(0)])
def pstr(c, v="x"):
    out = []
    for i in range(len(c) - 1, -1, -1):
        a = F(c[i])
        if a == 0:
            continue
        m = "" if i == 0 else v if i == 1 else "%s^%d" % (v, i)
        k = abs(a)
        ks = fs(k) if (k != 1 or i == 0) else ""
        out.append(("−" if a < 0 else "+", ks + m))
    if not out:
        return "0"
    s = ("−" if out[0][0] == "−" else "") + out[0][1]
    for sg, t in out[1:]:
        s += " %s %s" % (sg, t)
    return s
def num(x):  # 식 안의 수: 음수면 괄호
    return "(" + fs(x).replace("-", "−") + ")" if F(x) < 0 else fs(x)
def lin(v, k):  # x − k 꼴
    k = F(k)
    return v if k == 0 else "%s − %s" % (v, fs(k)) if k > 0 else "%s + %s" % (v, fs(-k))
def near(a, b, tol=1e-4):
    return abs(float(a) - float(b)) < tol
H = F(1, 10 ** 7)
def lc(*terms):
    """lc((3, "a"), (-1, "b"), (5, "")) → "3a − b + 5" """
    out = []
    for k, v in terms:
        k = F(k)
        if k == 0:
            continue
        body = (fs(abs(k)) if (abs(k) != 1 or not v) else "") + v
        out.append(("−" if k < 0 else "+", body))
    if not out:
        return "0"
    s = ("−" if out[0][0] == "−" else "") + out[0][1]
    for sg, t in out[1:]:
        s += " %s %s" % (sg, t)
    return s



def jo(s, a, b):
    """수식 뒤 조사: 받침이 있으면 b, 없으면 a. 예) jo("x^2 + 3", "와", "과") → "x^2 + 3과" (ㄹ받침은 '로')"""
    import re
    t = str(s).rstrip()
    m = re.search(r"\[\[(\d+)/(\d+)\]\]$", t)
    if m:
        t = m.group(1)                      # 분수는 분자를 마지막에 읽음
    t = t.rstrip(")]} ")
    if re.search(r"\^\(?\d+$", str(s).rstrip(")")):
        last = "곱"                          # 제곱
    else:
        last = t[-1] if t else "가"
    if last.isdigit():
        mm = re.search(r"(\d+)$", t)
        n = mm.group(1).lstrip("0") or "0"
        if n == "0":
            last = "영"
        elif n[-1] == "0":
            last = "십"
        else:
            last = "영일이삼사오육칠팔구"[int(n[-1])]
    elif last.isalpha() and last.isascii():
        last = {"l": "엘", "m": "엠", "n": "엔", "r": "알"}.get(last.lower(), "이")
    code = ord(last) - 0xAC00
    jong = code % 28 if 0 <= code < 11172 else 0
    if a == "로" and jong == 8:              # ㄹ받침 + 로
        return s + "로"
    return s + (b if jong else a)


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
SUB = str.maketrans("0123456789-−xt", "₀₁₂₃₄₅₆₇₈₉₋₋ₓₜ")


def I(a, b):
    """정적분 기호: ∫_{아래끝}^{위끝}"""
    return "∫_{%s}^{%s}" % (str(a).replace("-", "−"), str(b).replace("-", "−"))      # 인쇄기가 아래끝·위끝을 ∫ 옆에 쌓아 그린다


def at(s):
    """정답 칸·모범답안용: [[1/2]]x → (1/2)x, [[5/2]] → 5/2"""
    import re
    s = re.sub(r"\[\[(\d+)/(\d+)\]\](?=[a-z(])", r"(\1/\2)", s)
    return re.sub(r"\[\[(\d+)/(\d+)\]\]", r"\1/\2", s)


def LX(a, v="x"):
    return "lim_{%s→%s}" % (v, str(a).replace("-", "−"))


def defint(c, a, b):
    G = itg(c)
    return ev(G, b) - ev(G, a)


def itg(c): return [F(0)] + [F(c[i]) / (i + 1) for i in range(len(c))]


def simpson(fn, a, b, n=600):
    a, b = float(a), float(b)
    h = (b - a) / n
    s = fn(a) + fn(b) + sum((4 if i % 2 else 2) * fn(a + i * h) for i in range(1, n))
    return s * h / 3


def fl(c):
    return lambda x: sum(float(k) * x ** i for i, k in enumerate(c))


def solve(A, b):
    A = [list(map(F, row)) + [F(v)] for row, v in zip(A, b)]
    n = len(A)
    for i in range(n):
        piv = next(j for j in range(i, n) if A[j][i] != 0)
        A[i], A[piv] = A[piv], A[i]
        for j in range(n):
            if j != i and A[j][i] != 0:
                k = A[j][i] / A[i][i]
                A[j] = [x - k * y for x, y in zip(A[j], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def antider_int(r, deg=3):
    """적분하면 정수 계수가 되는 다항식: 3a x^2 + 2b x + c (deg=3)"""
    a = r.choice([-2, -1, 1, 1, 2])
    b = r.randint(-3, 3)
    c = r.randint(-4, 4)
    return P(c, 2 * b, 3 * a)


# ---------------------------------------------------------------- ①② 용 추가 도구
_SEEN = {"r": None, "labels": set()}


def fresh(g):
    """g(r) 이 이 회차(같은 r)에서 이미 나온 label 을 내면 다시 뽑는다"""
    def w(r):
        if _SEEN["r"] is not r:
            _SEEN["r"], _SEEN["labels"] = r, set()
        for _ in range(500):
            it = g(r)
            if it["label"] not in _SEEN["labels"]:
                _SEEN["labels"].add(it["label"])
                return it
        raise AssertionError("서로 다른 문제를 못 만듦: " + g.__name__)
    w.__name__ = g.__name__
    return w


def acc(x):
    """수 정답의 인정 표기: 3/8, [[3/8]], −3/8, -3/8 …"""
    x = F(x)
    p = plain(x)
    out = [p, fs(x), p.replace("-", "−"), fs(x).replace("-", "−")]
    return list(dict.fromkeys(out))


def ans_of(x):
    """(answer, accept)"""
    return plain(F(x)), acc(x)


def mnum(v):
    """문장 속 수: 음수는 − 기호(유니코드)로, 분수는 [[a/b]]"""
    return fs(v).replace("-", "−")


def lim_at(c, a, side=0):
    """다항식 c 의 x → a 극한(= 대입)"""
    return ev(c, a)


# ---------------------------------------------------------------- 도함수의 활용(c1-diffapp)용
def cub(p, q, s=1, c=0):
    """f'(x) = 6s(x − p)(x − q) 인 f(x) = s{2x^3 − 3(p + q)x^2 + 6pqx} + c"""
    return P(c, 6 * s * p * q, -3 * s * (p + q), 2 * s)


def cub1(p, q, c=0):
    """f'(x) = 3(x − p)(x − q) 인 f(x) = x^3 − (3/2)(p + q)x^2 + 3pqx + c (p + q 가 짝수일 때 정수 계수)"""
    return P(c, 3 * p * q, F(-3 * (p + q), 2), 1)


def rat_roots(c):
    """다항식(분수 계수 허용)의 유리근 전부 (중복 없이)"""
    c = list(c)
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    if len(c) <= 1:
        return []
    from math import lcm
    L_ = 1
    for x in c:
        L_ = lcm(L_, F(x).denominator)
    ci = [int(x * L_) for x in c]
    k = 0
    roots = set()
    while ci[k] == 0:
        roots.add(F(0)); k += 1
    ci = ci[k:]
    if len(ci) == 1:
        return sorted(roots)
    a0, an = abs(ci[0]), abs(ci[-1])
    divs = lambda n: [d for d in range(1, n + 1) if n % d == 0]
    for pp in divs(a0):
        for qq in divs(an):
            for sg in (1, -1):
                x = F(sg * pp, qq)
                if ev(ci, x) == 0:
                    roots.add(x)
    return sorted(roots)


def crit_vals(f, lo, hi):
    """닫힌구간 [lo, hi]에서 f의 후보값 (끝점 + 유리수 임계점)"""
    d = der(f)
    pts = {F(lo), F(hi)}
    for x in rat_roots(d):
        if lo < x < hi:
            pts.add(x)
    return {x: ev(f, x) for x in pts}


def grid_minmax(f, lo, hi, n=600):
    """촘촘한 격자에서의 (최솟값, 최댓값) — 검산용"""
    w = F(hi) - F(lo)
    if w.denominator == 1:
        n = int(w) * 120                     # 정수·1/2·1/3 … 점이 모두 격자에 들어가게
    vals = [ev(f, F(lo) + w * F(i, n)) for i in range(n + 1)]
    return min(vals), max(vals)


def nroots(c, lo=None, hi=None):
    """다항식 c = 0 의 서로 다른 실근 개수 (sympy 스튀름 — 정확한 계산). lo/hi 를 주면 열린구간 (lo, hi) 안의 근만."""
    import sympy as sp
    x = sp.Symbol("x", real=True)
    pl_ = sp.Poly(sum(sp.Rational(F(k).numerator, F(k).denominator) * x ** i for i, k in enumerate(c)), x)
    if lo is None and hi is None:
        return pl_.count_roots()
    n = pl_.count_roots(lo, hi)
    for e in (lo, hi):
        if e is not None and ev(c, F(e)) == 0:
            n -= 1
    return n


def fac6(k, p, q, v="x"):
    """k(x − p)(x − q) 표기 — 근이 0이면 (x) 대신 x"""
    a = v if p == 0 else "(%s)" % lin(v, p)
    b = v if q == 0 else "(%s)" % lin(v, q)
    return "%s%s%s" % ("" if k == 1 else "−" if k == -1 else mnum(k), a, b)
