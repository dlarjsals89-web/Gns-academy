"""미적분Ⅱ 「도함수의 활용」(c2-diffapp) · 「정적분의 활용」(c2-intapp) ①②③④ 생성기 공용 도우미 — 2층 문제 담당(2026-12-20).
다른 단원은 쓰지 않는다.
· 정답은 sympy 식으로 들고 다닌다. show(식) → 문제·보기 표기([[3e^2/4]], −[[2/e]], 2√{3}, [[3/2]] ln 2, [[π/4]]),
  pl(식) → 정답표 표기(3e^2/4, -2/e, 2√3, 3/2 ln 2), acc(식) → 허용 표기 목록, val(식) → float.
· mcS(): sympy 값 보기 5개(값 순서, 정답 자리는 덜 쓰인 자리부터) · mcT(): 문자열 보기(<보기> ㄱㄴㄷ 등).
· 식 표기 도우미: co, sg, poly, ex, lnx 등."""
import math
import mpmath
import sympy as sp
from fractions import Fraction as F
from common import fs, plain

M = "−"
X, T, Y = sp.symbols("x t y", real=True)
E = sp.E
PI = sp.pi
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
mpmath.mp.dps = 30


# ------------------------------------------------------------------ 값
def val(e):
    return float(sp.N(e, 30))


def near(a, b, eps=1e-8):
    a, b = float(a), float(b)
    return abs(a - b) <= eps * max(1.0, abs(b))


def quad(f, a, b):
    """수치 적분 검산용: f 는 float 함수(또는 sympy 식, 변수 X)"""
    if isinstance(f, sp.Basic):
        g = sp.lambdify(X, f, "mpmath")
    else:
        g = f
    return float(mpmath.quad(g, [float(a), float(b)]))


def nquad_split(f, pts):
    return sum(quad(f, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def R(a, b=1):
    return sp.Rational(a, b)


# ------------------------------------------------------------------ 표기
def _logfix(e):
    """ln 4 → 2 ln 2 처럼 소수 거듭제곱의 로그만 정리 (ln 6 은 그대로)"""
    def rep(L):
        n = L.args[0]
        if n.is_Integer and n > 1:
            for b in range(2, int(n) + 1):
                k, m = 0, int(n)
                while m % b == 0:
                    m //= b; k += 1
                if m == 1 and k > 1:
                    return k * sp.log(b)
                if m == 1:
                    break
        return L
    return e.replace(lambda z: isinstance(z, sp.log), rep)


def _terms(e):
    e = sp.expand(_logfix(sp.nsimplify(e) if isinstance(e, float) else sp.sympify(e)))
    d = e.as_coefficients_dict()
    out = []
    for mono, c in d.items():
        c = sp.Rational(c)
        if c == 0:
            continue
        # 단항식 안에 남은 유리수 계수 흡수
        cm, rest = mono.as_coeff_Mul()
        c *= sp.Rational(cm)
        out.append((c, rest))
    return out


def _factor_strs(rest):
    """단항식 → (분자 조각들 show, plain), (분모 조각들 show, plain), 종류"""
    num, den = [], []
    for f in sp.Mul.make_args(rest):
        if f == 1:
            continue
        base, ex_ = f.as_base_exp()
        if f == E or isinstance(f, sp.exp):
            n = sp.log(f) if f != E else 1
            n = sp.Rational(n)
            target = num if n > 0 else den
            n = abs(n)
            if n == R(1, 2):
                target.append(("e", "√{e}", "√e"))
                continue
            assert n.q == 1, ("e의 분수 지수", f)
            s = "e" if n == 1 else "e^%d" % n
            target.append(("e", s, s))
            continue
        if base == PI:
            n = sp.Rational(ex_)
            target = num if n > 0 else den
            s = "π" if abs(n) == 1 else "π^%d" % abs(n)
            target.append(("p", s, s))
            continue
        if base.is_Integer and ex_ == R(1, 2):
            num.append(("r", "√{%d}" % base, "√%d" % base))
            continue
        if base.is_Integer and ex_ == R(-1, 2):
            den.append(("r", "√{%d}" % base, "√%d" % base))
            continue
        if isinstance(base, sp.log) and base.args[0].is_Integer:
            n = sp.Rational(ex_)
            target = num if n > 0 else den
            s = "ln %d" % base.args[0] if abs(n) == 1 else "(ln %d)^%d" % (base.args[0], abs(n))
            target.append(("l", s, s))
            continue
        if isinstance(base, sp.Symbol):
            n = sp.Rational(ex_)
            assert n.q == 1, ("분수 지수", f)
            target = num if n > 0 else den
            s = base.name if abs(n) == 1 else "%s^%d" % (base.name, abs(n))
            target.append(("v", s, s))
            continue
        raise ValueError("표기할 수 없는 항: %s" % f)
    order = {"r": 0, "e": 1, "p": 2, "l": 3, "v": 4}
    num.sort(key=lambda z: order[z[0]]); den.sort(key=lambda z: order[z[0]])
    return num, den


def _join(parts, which):
    s = ""
    for k, a, b in parts:
        piece = a if which == 0 else b
        if k == "l" and s:
            s += " "
        elif k == "v" and s and s[-1].isdigit() and "^" in s:
            s += " "
        s += piece
    return s


def _term_show(c, rest):
    num, den = _factor_strs(rest)
    p, q = abs(c.p), c.q
    if not num and not den:
        return fs(F(p, q))
    has_ln = any(k == "l" for k, _, _ in num)
    ns = _join(num, 0)
    ds = _join(den, 0)
    if has_ln and not den:
        lead = "" if (p == 1 and q == 1) else (str(p) if q == 1 else "[[%d/%d]]" % (p, q))
        return lead + (" " if lead else "") + ns
    if num and all(k == "v" for k, _, _ in num) and not den and q > 1:
        return "[[%d/%d]]%s" % (p, q, ns)
    top = ("" if p == 1 and ns else str(p)) + ns
    bot = ("" if q == 1 else str(q)) + ds
    return top if not bot else "[[%s/%s]]" % (top, bot)


def _term_plain(c, rest, ascii_minus=True):
    num, den = _factor_strs(rest)
    p, q = abs(c.p), c.q
    if not num and not den:
        return str(p) if q == 1 else "%d/%d" % (p, q)
    ns = _join(num, 1)
    ds = _join(den, 1)
    has_ln = any(k == "l" for k, _, _ in num)
    if has_ln and not den:
        lead = "" if (p == 1 and q == 1) else (str(p) if q == 1 else "(%d/%d)" % (p, q))
        return lead + ns if not lead else lead + " " + ns
    top = ("" if p == 1 and ns else str(p)) + ns
    bot = ("" if q == 1 else str(q)) + ds
    if not bot:
        return top
    if len(den) + (q > 1) > 1:
        bot = "(%s)" % bot
    return "%s/%s" % (top, bot)


def _ordered(e):
    ts = _terms(e)

    def key(z):
        c, rest = z
        if rest == 1:
            return (5, 0)
        syms = [f for f in sp.Mul.make_args(rest) if f.free_symbols]
        if syms:
            deg = sum(sp.degree(f, list(f.free_symbols)[0]) if f.is_Pow or f.is_Symbol else 1 for f in syms)
            return (-1, -deg)
        s = str(rest)
        epow = 0
        for f in sp.Mul.make_args(rest):
            if f == E:
                epow += 1
            elif isinstance(f, sp.exp):
                epow += int(sp.log(f))
        if epow > 0:
            return (0, -epow)
        if epow < 0:
            return (4, -epow)
        if "pi" in s:
            return (1, 0)
        if "sqrt" in s:
            return (2, 0)
        return (3, 0)
    ts.sort(key=key)
    if ts and ts[0][0] < 0 and not ts[0][1].free_symbols:
        for i, (c, _) in enumerate(ts):
            if c > 0:
                ts.insert(0, ts.pop(i))
                break
    return ts


def _purelog(e):
    e = sp.sympify(e)
    return isinstance(e, sp.log) and e.args[0].is_Integer and e.args[0] > 1


def show(e):
    """문제·보기 표기"""
    if _purelog(e):
        return "ln %d" % sp.sympify(e).args[0]
    ts = _ordered(e)
    if not ts:
        return "0"
    out = ""
    for i, (c, rest) in enumerate(ts):
        body = _term_show(c, rest)
        if i == 0:
            out = (M if c < 0 else "") + body
        else:
            out += (" %s " % M if c < 0 else " + ") + body
    return out


def pl(e):
    """정답표 표기(ASCII 빼기)"""
    if _purelog(e):
        return "ln %d" % sp.sympify(e).args[0]
    ts = _ordered(e)
    if not ts:
        return "0"
    out = ""
    for i, (c, rest) in enumerate(ts):
        body = _term_plain(c, rest)
        if i == 0:
            out = ("-" if c < 0 else "") + body
        else:
            out += (" - " if c < 0 else " + ") + body
    return out


def _alt_log(e):
    """ln 4 → '2 ln 2' 같은 다른 꼴"""
    n = int(sp.sympify(e).args[0])
    for b in range(2, n + 1):
        k, m = 0, n
        while m % b == 0:
            m //= b; k += 1
        if m == 1 and k > 1:
            return "%d ln %d" % (k, b)
        if m == 1:
            break
    return "ln %d" % n


def acc(e):
    """허용 표기: 정답표 꼴, 문제 표기 꼴, 빈칸 없는 꼴, 유리수면 소수(유한소수일 때)"""
    a = [pl(e), show(e), pl(e).replace("-", M), pl(e).replace(" ", ""), show(e).replace(" ", "")]
    if _purelog(e):
        a.append(show(sp.expand_log(sp.sympify(e), force=True) * 1 + 0) if False else _alt_log(e))
    e2 = sp.nsimplify(e)
    if e2.is_Rational and e2.q in (2, 4, 5, 8, 10, 20, 25):
        a.append(str(float(e2)))
    return list(dict.fromkeys(a))


def N(v):
    """정수·Fraction 표기(빼기 −)"""
    return fs(v).replace("-", M)


def jo(word, a, b):
    """받침 있으면 a(이/을/과/으로), 없으면 b. 숫자·π·e·√ 끝 처리"""
    s = str(word).rstrip(")]} ")
    if not s:
        return b
    ch = s[-1]
    import re as _re
    if _re.search(r"\^\(?\d+$", s):       # e^2, x^3 → '제곱'으로 읽음(받침 있음)
        return a
    if ch.isdigit():
        if a == "으로":
            return "으로" if ch in "036" else "로"
        return a if ch in "013678" else b
    if ch in "πe":           # 파이, 이 → 받침 없음
        return b
    if "가" <= ch <= "힣":
        has = (ord(ch) - 0xAC00) % 28
        if a == "으로":
            return "으로" if has and has != 8 else "로"
        return a if has else b
    return b


# ------------------------------------------------------------------ 식 쓰기
def co(c, v="x"):
    """계수 붙인 항: co(1,'x')='x', co(-1,'x')='−x', co(3,'x')='3x', co(F(1,2),'x')='[[1/2]]x'"""
    c = F(c)
    if c == 0:
        return "0"
    a = abs(c)
    body = ("" if a == 1 else fs(a)) + v
    return (M if c < 0 else "") + body


def sg(c, body):
    return (" %s " % M if c < 0 else " + ") + body


def poly(cs, v="x"):
    """[(계수, 차수), ...] → '2x^2 − 3x + 1'"""
    out = []
    for c, e in cs:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        if e == 0:
            body = fs(a)
        else:
            body = ("" if a == 1 else fs(a)) + v + ("" if e == 1 else "^%d" % e)
        out.append(((M if c < 0 else "") if not out else (" %s " % M if c < 0 else " + ")) + body)
    return "".join(out) if out else "0"


def lin(a, b, v="x"):
    return poly([(a, 1), (b, 0)], v)


def ex(p, v="x", q=0):
    """e^(px + q) 표기"""
    if p == 1 and q == 0:
        return "e^%s" % v
    inner = poly([(p, 1), (q, 0)], v)
    return "e^(%s)" % inner


def par(s):
    """음수면 괄호"""
    s = str(s)
    return "(%s)" % s if s.startswith(M) or s.startswith("-") else s


# ------------------------------------------------------------------ 보기
_SLOT = [0, 0, 0, 0, 0]


def _pick(r, feas):
    m = min(_SLOT[t] for t in feas)
    t = r.choice([t for t in feas if _SLOT[t] == m])
    _SLOT[t] += 1
    return t


def mcS(r, ans, wrong, lo=None, hi=None, pad=True):
    """sympy 값 보기 5개. 정답 자리 t(0~4)는 덜 쓰인 자리부터, 정답에 가까운 오답부터. lo<값≤hi 만."""
    ans = sp.nsimplify(ans) if isinstance(ans, (int, float)) else sp.sympify(ans)
    va = val(ans)
    cands = []
    pool = list(wrong)
    if pad:
        st = 1
        for w in (ans + 1, ans - 1, 2 * ans, ans / 2, ans + 2, ans - 2, -ans, ans + R(1, 2), ans - R(1, 2), ans + 3, ans - 3):
            pool.append(w)
    for w in pool:
        w = sp.sympify(w)
        try:
            vw = val(w)
        except Exception:
            continue
        if not math.isfinite(vw):
            continue
        if (lo is not None and vw <= lo) or (hi is not None and vw > hi):
            continue
        if abs(vw - va) < 1e-9 or any(abs(vw - val(c)) < 1e-9 for c in cands):
            continue
        try:
            s = show(w)
        except ValueError:
            continue
        if s == show(ans):
            continue
        cands.append(w)
    lows = sorted([w for w in cands if val(w) < va], key=lambda w: -val(w))
    highs = sorted([w for w in cands if val(w) > va], key=lambda w: val(w))
    # 직접 준 오답을 앞에(가까운 순서는 유지하되 준 오답 우선)
    given = set(map(str, [sp.sympify(w) for w in wrong]))
    lows.sort(key=lambda w: (str(w) not in given, -val(w)))
    highs.sort(key=lambda w: (str(w) not in given, val(w)))
    feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
    if not feas and not pad:
        return mcS(r, ans, wrong, lo=lo, hi=hi, pad=True)
    assert feas, ("보기 후보 부족", ans, wrong)
    t = _pick(r, feas)
    opts = sorted(lows[:t] + [ans] + highs[:4 - t], key=val)
    shown = [show(o) for o in opts]
    assert len(set(shown)) == 5, shown
    return shown, str(opts.index(ans) + 1)


def mcT(r, ans, wrong):
    """문자열 보기: 오답은 준 순서대로 4개, 정답 자리는 고르게"""
    others = []
    for w in wrong:
        if w != ans and w not in others and len(others) < 4:
            others.append(w)
    assert len(others) == 4, ("보기 부족", ans, wrong)
    t = _pick(r, list(range(5)))
    opts = others[:t] + [ans] + others[t:]
    return opts, str(t + 1)


def mcSets(r, truth):
    """ㄱㄴㄷ 참/거짓 → (보기 5개, 정답 번호). 보기는 SETS 순서."""
    key = ", ".join("ㄱㄴㄷ"[k] for k, tt in enumerate(truth) if tt)
    assert key, "옳은 것이 하나도 없음"
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return opts, str(opts.index(key) + 1)


def ints(r, ans, extra=(), span=6, pos=False):
    """정수 정답 보기"""
    ws = [sp.Integer(v) for v in extra] + [sp.Integer(ans + d) for d in range(-span, span + 1) if d]
    if pos:
        ws = [w for w in ws if w > 0]
    return mcS(r, sp.Integer(ans), ws, lo=(0 if pos else None), pad=False)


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


def line(m, n, plain_=False):
    """y = mx + n 의 우변 표기. m 이 여러 항이면 (e + 3)x 처럼 묶는다."""
    m, n = sp.sympify(m), sp.sympify(n)
    f = pl if plain_ else show
    mt = _terms(m)
    if m == 0:
        return f(n)
    if len(mt) > 1:
        s = "(%s)x" % f(m)
    else:
        s = f(m * X)
    if n != 0:
        ns = f(n)
        if len(_terms(n)) == 1 and ns.startswith((M, "-")):
            s += (" - " if plain_ else " %s " % M) + ns[1:]
        else:
            s += " + " + (ns if len(_terms(n)) == 1 else ns)
    return s


def line_acc(m, n):
    a = "y = " + line(m, n, True)
    b = "y = " + line(m, n)
    out = [a, b, a.replace(" ", ""), a.replace("-", M), line(m, n, True)]
    e = m * X + n
    out += ["y = " + pl(e), "y = " + show(e)]
    return list(dict.fromkeys(out))


def mcV(r, ans, cands):
    """(값, 보기 글) 쌍으로 보기 5개 — show 로 못 그리는 식(ln 의 분수 등)용. 값 순서, 정답 자리는 덜 쓰인 자리부터."""
    va = float(ans[0])
    seen, lows, highs = {ans[1]}, [], []
    for v, s in cands:
        v = float(v)
        if s in seen or abs(v - va) < 1e-9 or any(abs(v - float(w)) < 1e-9 for w, _ in lows + highs):
            continue
        seen.add(s)
        (lows if v < va else highs).append((v, s))
    lows.sort(key=lambda z: -z[0]); highs.sort(key=lambda z: z[0])
    feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
    assert feas, ("보기 후보 부족", ans, cands)
    t = _pick(r, feas)
    opts = sorted(lows[:t] + [(va, ans[1])] + highs[:4 - t], key=lambda z: z[0])
    return [s for _, s in opts], str([s for _, s in opts].index(ans[1]) + 1)
