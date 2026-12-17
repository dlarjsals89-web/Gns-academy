"""s-trig · s-trigfn (대수-03·04) ①②③ 생성기 공용 도우미 — 2층 T팀(2026-12-18). 다른 단원은 쓰지 않는다.
· mc(): 정답 번호 고르게(검수팀 H 감싸개와 같은 방식) · num/pis/pplain/jo 표기 · 특수각의 정확한 값(sympy) 표기 · 연산 한 장 안 중복 막기."""
import math
from fractions import Fraction as F
import sympy as sp
from common import mc as _mc_common, fs, plain

M = "−"
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
QN = {1: "제1사분면", 2: "제2사분면", 3: "제3사분면", 4: "제4사분면"}

# ---- 정답 번호 고르게 -------------------------------------------------------------------------
_SLOT_USE = [0, 0, 0, 0, 0]


def pick_slot(r, feasible=range(5)):
    feasible = list(feasible)
    m = min(_SLOT_USE[t] for t in feasible)
    t = r.choice([t for t in feasible if _SLOT_USE[t] == m])
    _SLOT_USE[t] += 1
    return t


def mc_str(r, ans, wrong, fmt=str):
    """문자열 보기: 정답 자리를 고르게, 오답은 준 순서대로"""
    others = []
    for w in wrong:
        if w != ans and w not in others and len(others) < 4:
            others.append(w)
    assert len(others) == 4, ("보기가 5개가 안 됨", ans, wrong)
    t = pick_slot(r)
    opts = others[:t] + [ans] + others[t:]
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5
    return shown, str(t + 1)


def mc_sorted(r, ans, wrong, key, fmt=str):
    """값 순서가 있는 보기(무리수·π 포함): 정답보다 작은 것 t개·큰 것 4−t개를 골라 작은 값부터. key(x) → float"""
    lows = [w for w in dict.fromkeys(wrong) if key(w) < key(ans) - 1e-12]
    highs = [w for w in dict.fromkeys(wrong) if key(w) > key(ans) + 1e-12]
    feas = [t for t in range(5) if t <= len(lows) and 4 - t <= len(highs)]
    assert feas, ("오답 후보 부족", ans, wrong)
    t = pick_slot(r, feas)
    lows.sort(key=lambda w: -key(w)); highs.sort(key=key)        # 정답에 가까운 것부터
    opts = sorted(lows[:t] + [ans] + highs[:4 - t], key=key)
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5 and len({round(key(o), 9) for o in opts}) == 5
    return shown, str(opts.index(ans) + 1)


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    if not isnum(ans) or keep_order:
        if keep_order:
            return _mc_common(r, ans, wrong, fmt=fmt, keep_order=True, lo=lo, hi=hi)
        return mc_str(r, ans, wrong, fmt or str)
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
        if step > max(3, abs(ans)):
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
            if ans > 0 and c <= 0:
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
    t = pick_slot(r, feasible)
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def kset(r, truth):
    """<보기> ㄱㄴㄷ 참/거짓 → (보기 5개, 정답 번호). 정답 자리 고르게."""
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    assert key, "옳은 것이 하나는 있어야 함"
    for _ in range(200):
        t = pick_slot(r)
        others = [s for s in SETS if s != key]
        r.shuffle(others)
        opts = sorted([key] + others[:4], key=SETS.index)
        if opts.index(key) == t:
            return opts, str(t + 1)
        _SLOT_USE[t] -= 1
    opts = sorted([key] + others[:4], key=SETS.index)
    return opts, str(opts.index(key) + 1)


# ---- 표기 --------------------------------------------------------------------------------------
def num(x):
    return fs(x).replace("-", M)


def pis(c):
    """π의 계수 c → '[[2π/3]]', 'π', '3π', '−[[π/6]]'"""
    c = F(c)
    if c == 0:
        return "0"
    sg = M if c < 0 else ""
    c = abs(c)
    p, q = c.numerator, c.denominator
    top = ("π" if p == 1 else "%dπ" % p)
    return sg + (top if q == 1 else "[[%s/%d]]" % (top, q))


def pplain(c):
    c = F(c)
    if c == 0:
        return "0"
    sg = "-" if c < 0 else ""
    c = abs(c)
    p, q = c.numerator, c.denominator
    top = "π" if p == 1 else "%dπ" % p
    return sg + (top if q == 1 else "%s/%d" % (top, q))


def pacc(c):
    """π 꼴 정답의 허용 표기"""
    c = F(c)
    out = [pplain(c), pis(c), pplain(c).replace("-", M)]
    if c.denominator > 1 and c.numerator != 1:
        out.append(("-" if c < 0 else "") + "%d/%dπ" % (abs(c.numerator), c.denominator))
    if c.denominator > 1 and abs(c.numerator) == 1:
        out.append(("-" if c < 0 else "") + "1/%dπ" % c.denominator)
    return list(dict.fromkeys(out))


def ang(c):
    """함수 인자로 쓰는 각: 음수면 괄호"""
    s = pis(c)
    return "(%s)" % s if s.startswith(M) else s


def jo(s, kind):
    """조사: kind = 을/이/은/으로/와 (받침 있는 꼴로 적는다)"""
    t = str(s).rstrip()
    while t and t[-1] in ")} ":
        t = t[:-1]
    if t.endswith("]]"):
        t = t[t.rindex("[[") + 2:-2].split("/")[0]
    c = t[-1] if t else ""
    bat = c in "0136783" or c in "lmnr"
    rieul = c in "178lr"
    pair = {"을": ("을", "를"), "이": ("이", "가"), "은": ("은", "는"), "와": ("과", "와")}
    if kind == "으로":
        return str(s) + ("으로" if bat and not rieul else "로")
    return str(s) + pair[kind][0 if bat else 1]


def cst(c):
    if c == 0:
        return ""
    return " %s %s" % ("+" if c > 0 else M, plain(abs(F(c))))


def coef(a, s):
    if a == 1:
        return s
    if a == -1:
        return M + s
    return num(a) + s


# ---- 정확한 값 (c√s 꼴) --------------------------------------------------------------------------
def parts(e):
    """sympy 수 → (Fraction c, 정수 s) with e = c√s. c√s 꼴이 아니면 AssertionError"""
    e = sp.nsimplify(sp.radsimp(sp.simplify(e)))
    if e == 0:
        return F(0), 1
    c, rest = e.as_coeff_Mul()
    if rest == 1:
        return F(int(sp.numer(c)), int(sp.denom(c))), 1
    assert rest.is_Pow and rest.exp == sp.Rational(1, 2) and rest.base.is_Integer, ("c√s 꼴 아님", e)
    return F(int(sp.numer(c)), int(sp.denom(c))), int(rest.base)


def xshow(e):
    """문제·보기 표기: [[√{3}/2]], −√{3}, [[1/2]]"""
    c, s = parts(e)
    if s == 1:
        return num(c)
    sg = M if c < 0 else ""
    c = abs(c)
    top = ("" if c.numerator == 1 else str(c.numerator)) + "√{%d}" % s
    return sg + (top if c.denominator == 1 else "[[%s/%d]]" % (top, c.denominator))


def xplain(e):
    """정답 표기: √3/2, -√3, 1/2"""
    c, s = parts(e)
    if s == 1:
        return plain(c)
    sg = "-" if c < 0 else ""
    c = abs(c)
    top = ("" if c.numerator == 1 else str(c.numerator)) + "√%d" % s
    return sg + (top if c.denominator == 1 else "%s/%d" % (top, c.denominator))


def xacc(e):
    a = [xplain(e), xshow(e), xplain(e).replace("-", M), xshow(e).replace(M, "-")]
    c, s = parts(e)
    if s == 1 and c.denominator in (2, 4, 5, 8, 10, 20, 25):
        a.append(str(float(c)))
    if s > 1 and c.denominator > 1:   # √3/3 ↔ 1/√3 꼴도 허용
        k = c * s
        if k.denominator == 1 and abs(k.numerator) == 1:
            a.append(("-" if c < 0 else "") + "1/√%d" % s)
    return list(dict.fromkeys(a))


def fval(e):
    return float(sp.N(e, 30))


def TRIG(fn, c):
    """fn ∈ sin/cos/tan, 각 = cπ (c Fraction) → sympy 정확한 값"""
    x = sp.pi * sp.Rational(c.numerator, c.denominator)
    v = {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan}[fn](x)
    assert v.is_finite, (fn, c)
    return sp.nsimplify(v)


def TRIGD(fn, d):
    return TRIG(fn, F(d, 180))


# ---- 연산: 한 장 안 같은 문제 막기 ----------------------------------------------------------------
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


# ---- y = a fn(bx + cπ) + d 표기 ---------------------------------------------------------------------
def argx(b, c=F(0)):
    """bx + cπ → ' 3x', ' [[x/2]]', '(2x − [[π/3]])'"""
    b, c = F(b), F(c)
    if b == 1:
        s = "x"
    elif b.denominator == 1:
        s = "%dx" % b.numerator
    elif b.numerator == 1:
        s = "[[x/%d]]" % b.denominator
    else:
        s = "[[%dx/%d]]" % (b.numerator, b.denominator)
    if c == 0:
        return " " + s
    return "(%s %s %s)" % (s, "+" if c > 0 else M, pis(abs(c)))


def fexpr(fn, a, b, c=F(0), d=0):
    return coef(a, fn) + argx(b, c) + cst(d)


def period(fn, b):
    return (F(1) if fn == "tan" else F(2)) / abs(F(b))
