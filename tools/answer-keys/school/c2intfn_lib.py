"""여러 가지 함수의 적분(c2-intfn) ①②③ 공용: 치환·부분적분 '전 단계'의 부정적분·정적분 문제 틀 — 미적2팀(2026-12-22).
범위 주의: 치환적분법·부분적분법은 다음 단원(c2-int)이므로 e^(2x), sin 2x, 1/(x + 1), ln x 의 적분처럼 치환·부분적분이 필요한 것은 내지 않는다.
쓰는 공식: ∫x^n dx (n 은 실수), ∫(1/x) dx = ln|x|, ∫e^x dx, ∫a^x dx = a^x/ln a, ∫sin x dx, ∫cos x dx, ∫sec^2 x dx = tan x 와
식의 변형(전개, 나눗셈, 인수분해, e^(x+a) = e^a e^x, tan^2 x = sec^2 x − 1, sin^2 x + cos^2 x = 1). 넓이·부피(정적분의 활용)는 내지 않는다.
정적분은 sympy.integrate 로 구하고 mpmath 수치 적분으로 한 번 더 확인한다."""
import re
import sympy as sp
from c2sub_lib import *  # noqa: F401,F403
from c2sub_lib import X, E, PI, R, M, N, co, poly, ex, show, pl, acc, val, chk_int
from c2trig_lib import ct, lincomb, sgn_txt

SQ = sp.sqrt(X)


def needs_paren(txt):
    t = re.sub(r"\[\[.*?\]\]", "F", txt)
    t = re.sub(r"\|.*?\|", "A", t)
    t = re.sub(r"\^\([^)]*\)", "", t)
    t = t.lstrip(M)
    return (" + " in t) or (" %s " % M in t)


def itxt(d):
    """정적분 표기"""
    body = "(%s)" % d["txt"] if needs_paren(d["txt"]) else d["txt"]
    return "∫_{%s}^{%s} %s dx" % (show(d["lo"]), show(d["hi"]), body)


def clean(v):
    """sympy 결과 정리: sinh/cosh 를 쓰지 않고, 로그는 펼쳐 ln 2, ln 3 꼴로"""
    v = sp.sympify(v).replace(sp.sinh, lambda z: (sp.exp(z) - sp.exp(-z)) / 2).replace(sp.cosh, lambda z: (sp.exp(z) + sp.exp(-z)) / 2)
    v = sp.expand(sp.expand_log(sp.expand(v), force=True))
    return v


def mk(f, txt, lo, hi, pts=()):
    lo, hi = sp.sympify(lo), sp.sympify(hi)
    v = clean(sp.integrate(f, (X, lo, hi)))
    chk_int(f, lo, hi, v, pts=pts)
    show(v)
    return dict(f=f, txt=txt, lo=lo, hi=hi, v=v)


def cfrac(c, den):
    """c/den 표기: [[3/x^2]], −[[1/√{x}]]"""
    c = sp.Rational(c)
    top = str(abs(c.p))
    bot = ("" if c.q == 1 else str(c.q)) + den
    return (M if c < 0 else "") + "[[%s/%s]]" % (top, bot)


def join(parts):
    """['3√{x}', '−[[2/x]]', ...] → '3√{x} − [[2/x]]'"""
    out = ""
    for p in parts:
        if not out:
            out = p
        elif p.startswith(M):
            out += " %s %s" % (M, p[1:])
        else:
            out += " + " + p
    return out


PW = {  # 거듭제곱 항: (sympy, 계수 c 를 붙인 표기 함수)
    "sqrt": (SQ, lambda c: co(c, "√{x}")),
    "xsqrt": (X * SQ, lambda c: co(c, "x√{x}")),
    "isqrt": (1 / SQ, lambda c: cfrac(c, "√{x}")),
    "ix2": (1 / X ** 2, lambda c: cfrac(c, "x^2")),
    "ix3": (1 / X ** 3, lambda c: cfrac(c, "x^3")),
    "x": (X, lambda c: co(c)),
    "x2": (X ** 2, lambda c: co(c, "x^2")),
    "one": (sp.Integer(1), lambda c: N(c)),
    "ix": (1 / X, lambda c: cfrac(c, "x")),
}


def comb(terms):
    f = sum(sp.Rational(c) * PW[k][0] for c, k in terms)
    return f, join([PW[k][1](c) for c, k in terms])


def I_pow(r):
    k = r.randrange(4)
    a, b = r.choice([1, 2, 3, 4, 6]), r.choice([1, 2, 3, -1, -2, 4])
    if k == 0:
        f, t = comb([(a, r.choice(["sqrt", "xsqrt"])), (b, r.choice(["one", "x", "isqrt"]))])
        return mk(f, t, 1, r.choice([4, 9]))
    if k == 1:
        f, t = comb([(a, r.choice(["ix2", "ix3"])), (b, r.choice(["one", "x"]))])
        return mk(f, t, 1, r.choice([2, 3, 4]))
    if k == 2:
        f, t = comb([(a, "isqrt"), (b, r.choice(["x", "one"]))])
        return mk(f, t, r.choice([1, 4]), 9)
    f, t = comb([(a, r.choice(["sqrt", "isqrt"]))])
    return mk(f, t, 0 if "√{x}]]" not in t else 1, r.choice([4, 9]))


def I_inv(r):
    a, b = r.choice([1, 2, 3, 4, 5, -1, -2]), r.choice([0, 0, 1, 2, -1, 3])
    lo, hi = r.choice([(1, E), (1, E ** 2), (1, 2), (E, E ** 2), (1, 3), (2, 4), (1, E ** 3), (1, 4)])
    if b and (hi == 3 or hi == 4):
        k2 = "one"
    else:
        k2 = r.choice(["one", "x"]) if (lo, hi) in [(1, 2), (1, 3), (2, 4), (1, 4)] else "one"
    terms = [(a, "ix")] + ([(b, k2)] if b else [])
    f, t = comb(terms)
    return mk(f, t, lo, hi)


def I_exp(r):
    a, b = r.choice([1, 2, 3, 4, -1, -2]), r.choice([0, 1, 2, 3, -1, -2, 4])
    lo, hi = r.choice([(0, 1), (0, 1), (0, sp.log(2)), (0, sp.log(3)), (-1, 1), (0, 2), (sp.log(2), sp.log(4)), (0, sp.log(5)), (-1, 0)])
    k2 = r.choice(["one", "x"]) if hi in (1, 2) else "one"
    f = a * sp.exp(X) + (b * PW[k2][0] if b else 0)
    t = join([co(a, "e^x")] + ([PW[k2][1](b)] if b else []))
    return mk(f, t, lo, hi)


def I_ax(r):
    base = r.choice([2, 3, 4, 5])
    c = r.choice([0, 0, 1, 2, -1, 3])
    lo, hi = r.choice([(0, 1), (0, 2), (-1, 1), (1, 2), (-1, 0), (0, 3) if base == 2 else (0, 1)])
    k = r.randrange(3)
    if k == 0 or base > 3:
        f, t = sp.Integer(base) ** X + c, join(["%d^x" % base] + ([N(c)] if c else []))
    elif k == 1:
        b2 = {2: 3, 3: 2}[base]
        f, t = sp.Integer(base) ** X + sp.Integer(b2) ** X, "%d^x + %d^x" % (base, b2)
    else:
        f, t = sp.Integer(base) ** X + c * sp.exp(X) if c else sp.Integer(base) ** X, join(["%d^x" % base] + ([co(c, "e^x")] if c else []))
    return mk(f, t, lo, hi)


def I_trig(r):
    a, b = r.choice([1, 2, 3, 4, -1, -2]), r.choice([0, 1, 2, 3, -1, -2, 4])
    c = r.choice([0, 0, 0, 1, 2])
    lo, hi = r.choice([(0, PI / 2), (0, PI), (0, PI / 3), (0, PI / 6), (0, PI / 4), (PI / 6, PI / 2), (PI / 3, PI), (PI / 2, PI), (PI / 6, PI / 3)])
    f = a * sp.sin(X) + b * sp.cos(X) + c
    return mk(f, lincomb([(a, "sin x"), (b, "cos x"), (c, "")]), lo, hi)


def I_div(r):
    a, b = r.choice([1, 2, 3, -1, -2, 4]), r.choice([1, 2, 3, -1, -2, -3, 4])
    k = r.randrange(4)
    lo, hi = r.choice([(1, E), (1, 2), (1, E ** 2), (1, 3), (2, 4)])
    if k == 0:
        f, t = (X ** 2 + a * X + b) / X, "[[%s/x]]" % poly([(1, 2), (a, 1), (b, 0)])
    elif k == 1:
        f, t = (a * X + b) / X ** 2, "[[%s/x^2]]" % poly([(a, 1), (b, 0)])
    elif k == 2:
        f, t = (X ** 3 + b) / X ** 2, "[[%s/x^2]]" % poly([(1, 3), (b, 0)])
        lo, hi = r.choice([(1, 2), (1, 3), (2, 4), (1, 4)])
    else:
        aa = abs(a)
        f, t = (X + aa) ** 2 / X, "[[(%s)^2/x]]" % poly([(1, 1), (aa, 0)])
    return mk(sp.expand(f), t, lo, hi)


def I_sec(r):
    a, b = r.choice([1, 2, 3, 4]), r.choice([0, 0, 1, 2, -1, 3])
    lo, hi = r.choice([(0, PI / 4), (0, PI / 3), (0, PI / 6), (PI / 6, PI / 3), (PI / 4, PI / 3), (PI / 6, PI / 4)])
    k = r.randrange(3)
    S2 = 1 / sp.cos(X) ** 2
    if k == 0:
        f, t = a * S2 + b, join([ct(a, "sec^2 x")] + ([N(b)] if b else []))
        F_ = a * sp.tan(X) + b * X
    elif k == 1:
        f, t = a * sp.tan(X) ** 2, ct(a, "tan^2 x")
        F_ = a * sp.tan(X) - a * X
    else:
        f, t = a * S2 + b * sp.cos(X) if b else a * S2, join([ct(a, "sec^2 x")] + ([ct(b, "cos x")] if b else []))
        F_ = a * sp.tan(X) + b * sp.sin(X)
        lo, hi = 0, r.choice([PI / 3, PI / 6])
    lo, hi = sp.sympify(lo), sp.sympify(hi)
    v = clean(F_.subs(X, hi) - F_.subs(X, lo))
    chk_int(f, lo, hi, v)
    show(v)
    return dict(f=f, txt=t, lo=lo, hi=hi, v=v)


def I_fac(r):
    """인수분해로 약분되는 지수함수 꼴"""
    k = r.randrange(4)
    lo, hi = r.choice([(0, 1), (0, 1), (0, sp.log(2)), (0, sp.log(3)), (0, 2)])
    if k == 0:
        a = r.choice([1, 2, 3, 4])
        f, t, simp, st = (sp.exp(2 * X) - a * a) / (sp.exp(X) + a), "[[e^(2x) − %d/e^x + %d]]" % (a * a, a), sp.exp(X) - a, "e^x − %d" % a
    elif k == 1:
        a = r.choice([4, 5, 6])      # 구간에서 e^x − a ≠ 0 (e^x ≤ e^2 < 7.39 이므로 구간은 [0, 1] 로 고정)
        lo, hi = 0, 1
        f, t, simp, st = (sp.exp(2 * X) - a * a) / (sp.exp(X) - a), "[[e^(2x) − %d/e^x − %d]]" % (a * a, a), sp.exp(X) + a, "e^x + %d" % a
    elif k == 2:
        base = r.choice([2, 3])
        lo, hi = r.choice([(0, 1), (0, 2), (1, 2)])
        f, t, simp, st = (sp.Integer(base * base) ** X - 1) / (sp.Integer(base) ** X + 1), "[[%d^x − 1/%d^x + 1]]" % (base * base, base), sp.Integer(base) ** X - 1, "%d^x − 1" % base
    else:
        a = r.choice([1, 2, 3])
        f, t, simp, st = (sp.exp(2 * X) + 2 * a * sp.exp(X) + a * a) / (sp.exp(X) + a), "[[e^(2x) + %se^x + %d/e^x + %d]]" % (2 * a, a * a, a), sp.exp(X) + a, "e^x + %d" % a
    lo, hi = sp.sympify(lo), sp.sympify(hi)
    # 약분한 식이 원래 식과 같은지(구간 안 여러 점) 확인
    for tt in (R(1, 7), R(1, 2), R(9, 10)):
        xv = lo + (hi - lo) * tt
        assert abs(val(f.subs(X, xv)) - val(simp.subs(X, xv))) < 1e-9
    d = mk(simp, t, lo, hi)
    chk_int(f, lo, hi, d["v"])
    d["simp"] = st
    return d


def I_shift(r):
    k = r.randrange(3)
    lo, hi = r.choice([(0, 1), (0, 2), (-1, 0), (-1, 1), (1, 2)])
    if k == 0:
        a = r.choice([1, 2, 3, -1, -2])
        return mk(sp.exp(X + a), ex(1, q=a), lo, hi)
    if k == 1:
        base = r.choice([2, 3])
        return mk(sp.Integer(base) ** (X + 1), "%d^(x+1)" % base, lo, hi)
    a, c = r.choice([1, 2, -1]), r.choice([1, 2, 3])
    return mk(sp.exp(X + a) + c, "%s + %d" % (ex(1, q=a), c), lo, hi)


def I_ident(r):
    """삼각함수 사이의 관계로 간단히 하는 꼴 → 간단히 한 식도 함께"""
    k = r.randrange(5)
    S, C_ = sp.sin(X), sp.cos(X)
    if k == 0:
        lo, hi = r.choice([(0, PI / 2), (0, PI / 6), (0, PI / 3), (0, PI)])
        f, t, simp, st = C_ ** 2 / (1 + S), "[[cos^2 x/1 + sin x]]", 1 - S, "1 − sin x"
    elif k == 1:
        lo, hi = r.choice([(0, PI / 6), (0, PI / 3), (0, PI / 4)])
        f, t, simp, st = C_ ** 2 / (1 - S), "[[cos^2 x/1 − sin x]]", 1 + S, "1 + sin x"
    elif k == 2:
        lo, hi = r.choice([(0, PI / 2), (0, PI / 3), (PI / 3, PI / 2), (0, PI / 6)])
        f, t, simp, st = S ** 2 / (1 + C_), "[[sin^2 x/1 + cos x]]", 1 - C_, "1 − cos x"
    elif k == 3:
        lo, hi = r.choice([(PI / 2, PI), (PI / 3, PI), (PI / 6, PI / 2), (PI / 3, PI / 2)])
        f, t, simp, st = S ** 2 / (1 - C_), "[[sin^2 x/1 − cos x]]", 1 + C_, "1 + cos x"
    else:
        lo, hi = r.choice([(0, PI / 4), (0, PI / 3), (0, PI / 6)])
        a = r.choice([1, 2, 3])
        f, t, simp, st = a * sp.tan(X) ** 2, ct(a, "tan^2 x"), a / C_ ** 2 - a, "%s − %d" % (ct(a, "sec^2 x"), a)
        F_ = a * sp.tan(X) - a * X
        v = clean(F_.subs(X, hi) - F_.subs(X, lo))
        chk_int(f, lo, hi, v)
        return dict(f=f, txt=t, lo=sp.sympify(lo), hi=sp.sympify(hi), v=v, simp=st)
    d = mk(simp, t, lo, hi)
    chk_int(f, lo, hi, d["v"])
    d["simp"] = st
    return d


def I_abs(r, kind=None):
    """절댓값이 있는 정적분 → 경계에서 나누어 계산"""
    kind = r.randrange(7) if kind is None else kind
    a = r.choice([1, 2, 3])
    if kind == 0:
        g, t, lo, hi, cut, ct_ = a * sp.cos(X), "|%s|" % ct(a, "cos x"), 0, PI, PI / 2, "[[π/2]]"
    elif kind == 1:
        g, t, lo, hi, cut, ct_ = a * sp.sin(X), "|%s|" % ct(a, "sin x"), r.choice([0, PI / 2]), 2 * PI, PI, "π"
    elif kind == 2:
        k_ = r.choice([1, E])
        g, t = sp.exp(X) - k_, "|e^x − %s|" % show(k_)
        lo, hi, cut, ct_ = (-1, 1, 0, "0") if k_ == 1 else (0, 2, 1, "1")
    elif kind == 3:
        k_ = r.choice([2, 3])
        m_ = r.choice([k_ * k_, k_ * k_, k_ + 1])
        g, t, lo, hi, cut, ct_ = sp.exp(X) - k_, "|e^x − %d|" % k_, 0, sp.log(m_), sp.log(k_), "ln %d" % k_
    elif kind == 4:
        g, t, lo, hi, cut, ct_ = a * (1 / X - 1), "|%s|" % (("[[1/x]] − 1") if a == 1 else "[[%d/x]] − %d" % (a, a)), R(1, 2), 2, 1, "1"
    elif kind == 5:
        c = r.choice([1, 2])
        g, t, lo, hi, cut, ct_ = SQ - c, "|√{x} − %d|" % c, 0, (9 if c == 2 else r.choice([4, 9])), c * c, str(c * c)
    else:
        b = r.choice([PI / 2, PI])
        g, t, lo, hi, cut, ct_ = a * (sp.sin(X) - sp.cos(X)), "|%s|" % ("sin x − cos x" if a == 1 else "%d(sin x − cos x)" % a), 0, b, PI / 4, "[[π/4]]"
    lo, hi, cut = sp.sympify(lo), sp.sympify(hi), sp.sympify(cut)
    assert val(lo) < val(cut) < val(hi) and abs(val(g.subs(X, cut))) < 1e-12
    G = sp.integrate(g, X)
    s1 = 1 if val(g.subs(X, (lo + cut) / 2)) > 0 else -1
    s2 = 1 if val(g.subs(X, (cut + hi) / 2)) > 0 else -1
    assert s1 * s2 == -1
    p1 = s1 * (G.subs(X, cut) - G.subs(X, lo))
    p2 = s2 * (G.subs(X, hi) - G.subs(X, cut))
    fix = clean
    p1, p2 = fix(p1), fix(p2)
    v = fix(p1 + p2)
    chk_int(sp.Abs(g), lo, hi, v, pts=[cut])
    chk_int(sp.Abs(g), lo, cut, p1); chk_int(sp.Abs(g), cut, hi, p2)
    show(v); show(p1); show(p2)
    return dict(f=sp.Abs(g), g=g, txt=t, lo=lo, hi=hi, v=v, cut=cut, cut_t=ct_, p1=p1, p2=p2, s1=s1, inner=t[1:-1])


def antider(r):
    """f'(x) 와 f(c0) 가 주어질 때 f(c1) → dict"""
    k = r.randrange(6)
    a, b = r.choice([1, 2, 3, 4, -1, -2]), r.choice([1, 2, 3, -1, -2])
    v0 = r.choice([0, 1, 2, 3, -1, 5])
    if k == 0:
        g, t, c0, c1, dom = a * sp.exp(X) + b, join([co(a, "e^x"), N(b)]), 0, r.choice([1, 2, sp.log(2)]), ""
        Ft = join([co(a, "e^x"), co(b)])
    elif k == 1:
        g, t, c0, c1, dom = a / X + b * X, join([cfrac(a, "x"), co(b)]), 1, r.choice([E, 2]), " (x > 0)"
        Ft = join([co(a, " ln x") if abs(a) != 1 else (M if a < 0 else "") + "ln x", co(sp.Rational(b, 2), "x^2")])
    elif k == 2:
        g, t, c0, c1, dom = a * sp.cos(X) + b * sp.sin(X), lincomb([(a, "cos x"), (b, "sin x")]), 0, r.choice([PI / 2, PI]), ""
        Ft = lincomb([(a, "sin x"), (-b, "cos x")])
    elif k == 3:
        g, t, c0, c1, dom = a / X ** 2 + b, join([cfrac(a, "x^2"), N(b)]), 1, r.choice([2, 4]), " (x > 0)"
        Ft = join([cfrac(-a, "x"), co(b)])
    elif k == 4:
        aa = abs(a) * 3
        g, t, c0, c1, dom = aa * SQ, co(aa, "√{x}"), 1, r.choice([4, 9]), " (x > 0)"
        Ft = co(sp.Rational(2 * aa, 3), "x√{x}")
    else:
        g, t, c0, c1, dom = a * sp.exp(X) + 2 * b * X, join([co(a, "e^x"), co(2 * b)]), 0, r.choice([1, 2]), ""
        Ft = join([co(a, "e^x"), co(b, "x^2")])
    Fx = sp.integrate(g, X)
    Cc = clean(v0 - Fx.subs(X, c0))
    ans = clean(Fx.subs(X, c1) + Cc)
    chk_int(g, c0, c1, ans - v0)
    show(ans); show(Cc)
    return dict(g=g, txt=t, c0=sp.sympify(c0), c1=sp.sympify(c1), v0=v0, ans=ans, C=Cc, Ft=Ft, dom=dom)
