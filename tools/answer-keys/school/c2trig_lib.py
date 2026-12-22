"""삼각함수의 미분(c2-trigdiff) ①②③ 공용: 덧셈정리·삼각함수의 극한·sin, cos 의 미분 문제 틀 — 미적2팀(2026-12-22).
범위 주의: 몫의 미분법·합성함수의 미분법은 다음 단원(c2-diff)이므로 tan x 의 도함수, sin 2x 같은 합성함수의 미분은 내지 않는다.
(미분은 sin x, cos x 와 실수배·합·차·곱의 미분법까지. 삼각함수의 합성·반각공식도 쓰지 않는다.)
값은 Fraction/sympy 로 계산하고 math 수치 계산으로 한 번 더 확인한다."""
import math
from fractions import Fraction as F
import sympy as sp
from c2sub_lib import *  # noqa: F401,F403
from c2sub_lib import X, E, PI, R, M, N, co, poly, ex, show, pl, acc, val, chk_lim, chk_d, LIM0, sq_show, Q

TRIP = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]


def sgn_txt(c):
    return "+" if c > 0 else M


def ct(c, t):
    """계수 붙인 삼각함수 항: 3 sin x, −sin x, 2x sin x"""
    if t[:3] in ("sin", "cos", "tan", "sec") and abs(F(c)) != 1:
        return "%s %s" % (N(c), t)
    return co(c, t)


def lincomb(terms):
    """[(계수, '항')] → '2sin x − cos x + 3x'"""
    out = ""
    for c, t in terms:
        if c == 0:
            continue
        body = ct(abs(c), t) if t else N(abs(c))
        out += ((M if c < 0 else "") + body) if not out else (" %s %s" % (sgn_txt(c), body))
    return out or "0"


def special(r):
    """15°, 75°, 105°, 165° 의 sin, cos, tan — 덧셈정리로 구하는 값 → (표기, 값 sympy, 보기 표기, 정답표 표기, 허용, 풀이)"""
    deg = r.choice([15, 75, 105, 165])
    fn = r.choice(["sin", "cos", "tan"])
    rad = {15: "[[π/12]]", 75: "[[5π/12]]", 105: "[[7π/12]]", 165: "[[11π/12]]"}[deg]
    split = {15: (45, 30, -1), 75: (45, 30, 1), 105: (60, 45, 1), 165: (120, 45, 1)}[deg]
    txt = "%s %s" % (fn, "%d°" % deg if r.random() < 0.6 else rad)
    v = float(getattr(math, fn)(math.radians(deg)))
    why = "%d° = %d° %s %d°로 놓고 %s의 덧셈정리를 쓴다." % (deg, split[0], "+" if split[2] > 0 else M, split[1], fn)
    if fn == "tan":
        for e in (2 - sp.sqrt(3), 2 + sp.sqrt(3), -2 + sp.sqrt(3), -2 - sp.sqrt(3)):
            if abs(val(e) - v) < 1e-12:
                return dict(txt=txt, v=v, s=show(e), p=pl(e), acc=acc(e), why=why, fn=fn, e=e)
        raise AssertionError
    for p6 in (1, -1):
        for p2 in (1, -1):
            if abs((p6 * math.sqrt(6) + p2 * math.sqrt(2)) / 4 - v) < 1e-12:
                s, p, a = sq_show(p6, p2, 4)
                return dict(txt=txt, v=v, s=s, p=p, acc=a, why=why, fn=fn, e=None)
    raise AssertionError


def special_choices():
    """sin/cos 15° 계열 보기 후보 (값, 표기)"""
    out = []
    for p6 in (1, -1):
        for p2 in (1, -1):
            out.append(((p6 * math.sqrt(6) + p2 * math.sqrt(2)) / 4, sq_show(p6, p2, 4)[0]))
    out += [((math.sqrt(6) + math.sqrt(2)) / 2, sq_show(1, 1, 2)[0]), ((math.sqrt(6) - math.sqrt(2)) / 2, sq_show(1, -1, 2)[0]),
            ((math.sqrt(3) + 1) / 4, "[[√{3} + 1/4]]"), ((math.sqrt(3) - 1) / 4, "[[√{3} − 1/4]]"), ((1 - math.sqrt(3)) / 4, "[[1 − √{3}/4]]")]
    return out


def add_rat(r):
    """sin α, cos β (또는 sin β)가 유리수로 주어질 때 sin(α ± β), cos(α ± β)"""
    (a1, b1, c1), (a2, b2, c2) = r.choice(TRIP), r.choice(TRIP)
    if r.random() < 0.5:
        a1, b1 = b1, a1
    if r.random() < 0.5:
        a2, b2 = b2, a2
    qa, qb = r.choice([1, 1, 2]), r.choice([1, 2])
    sa, ca = F(a1, c1), F(b1, c1) * (1 if qa == 1 else -1)
    sb, cb = F(a2, c2), F(b2, c2) * (1 if qb == 1 else -1)
    al = math.asin(a1 / c1) if qa == 1 else math.pi - math.asin(a1 / c1)
    be = math.asin(a2 / c2) if qb == 1 else math.pi - math.asin(a2 / c2)
    assert abs(math.sin(al) - float(sa)) < 1e-12 and abs(math.cos(al) - float(ca)) < 1e-12 and abs(math.cos(be) - float(cb)) < 1e-12
    key = r.choice(["sin(α + β)", "sin(α − β)", "cos(α + β)", "cos(α − β)"])
    vals = {"sin(α + β)": sa * cb + ca * sb, "sin(α − β)": sa * cb - ca * sb, "cos(α + β)": ca * cb - sa * sb, "cos(α − β)": ca * cb + sa * sb}
    num = {"sin(α + β)": math.sin(al + be), "sin(α − β)": math.sin(al - be), "cos(α + β)": math.cos(al + be), "cos(α − β)": math.cos(al - be)}
    assert all(abs(float(vals[k]) - num[k]) < 1e-12 for k in vals)
    give_cos_b = r.random() < 0.6
    rng = lambda nm, q: ("0 < %s < [[π/2]]" % nm) if q == 1 else ("[[π/2]] < %s < π" % nm)
    given = "sin α = %s, %s" % (N(sa), ("cos β = %s" % N(cb)) if give_cos_b else ("sin β = %s" % N(sb)))
    form = {"sin(α + β)": "sin α cos β + cos α sin β", "sin(α − β)": "sin α cos β − cos α sin β", "cos(α + β)": "cos α cos β − sin α sin β", "cos(α − β)": "cos α cos β + sin α sin β"}[key]
    return dict(sa=sa, ca=ca, sb=sb, cb=cb, key=key, ans=vals[key], vals=vals, given=given, cond="%s, %s" % (rng("α", qa), rng("β", qb)), form=form, give_cos_b=give_cos_b)


def tan_add(r):
    while True:
        a, b = r.choice([F(1, 2), F(1, 3), F(2), F(3), F(1, 4), F(2, 3), F(3, 2), F(1, 5), F(4), F(3, 4), F(5)]), r.choice([F(1, 2), F(1, 3), F(2), F(3), F(1, 4), F(2, 3), F(1), F(1, 5), F(3, 5)])
        pm = r.choice([1, -1])
        if a != b and 1 - pm * a * b != 0:
            break
    ans = (a + pm * b) / (1 - pm * a * b)
    assert abs(math.tan(math.atan(float(a)) + pm * math.atan(float(b))) - float(ans)) < 1e-9
    return a, b, pm, ans


def two_lines(r):
    while True:
        m1, m2 = r.choice([F(1, 2), F(1, 3), F(2), F(3), F(-1, 2), F(-2), F(1, 4), F(-3), F(2, 3), F(3, 2), F(4), F(-1, 3), F(5), F(1)]), r.choice([F(1, 2), F(1, 3), F(2), F(3), F(-1, 2), F(-2), F(-1), F(1, 5), F(-1, 3), F(3, 4)])
        if m1 != m2 and 1 + m1 * m2 != 0:
            break
    ans = abs((m1 - m2) / (1 + m1 * m2))
    d = abs(math.atan(float(m1)) - math.atan(float(m2)))
    d = min(d, math.pi - d)
    assert abs(math.tan(d) - float(ans)) < 1e-9
    return m1, m2, ans


def dbl(r):
    a, b, c = r.choice(TRIP)
    if r.random() < 0.5:
        a, b = b, a
    q = r.choice([1, 1, 2])
    s_, c_ = F(a, c), F(b, c) * (1 if q == 1 else -1)
    al = math.asin(a / c) if q == 1 else math.pi - math.asin(a / c)
    key = r.choice(["sin 2α", "cos 2α", "tan 2α"])
    vals = {"sin 2α": 2 * s_ * c_, "cos 2α": c_ * c_ - s_ * s_}
    vals["tan 2α"] = vals["sin 2α"] / vals["cos 2α"]
    num = {"sin 2α": math.sin(2 * al), "cos 2α": math.cos(2 * al), "tan 2α": math.tan(2 * al)}
    assert all(abs(float(vals[k]) - num[k]) < 1e-9 for k in vals)
    cond = "0 < α < [[π/2]]" if q == 1 else "[[π/2]] < α < π"
    how = {"sin 2α": "sin(α + α) = 2 sin α cos α", "cos 2α": "cos(α + α) = cos^2 α − sin^2 α", "tan 2α": "sin 2α ÷ cos 2α (또는 tan(α + α))"}[key]
    return dict(s=s_, c=c_, key=key, ans=vals[key], vals=vals, cond=cond, how=how)


def tr(fn, a):
    return "%s %s" % (fn, co(a))


def lim_trig(r, kind=None):
    kind = r.randrange(13) if kind is None else kind
    a, b, c = r.choice([1, 2, 3, 4, 5, 6]), r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, 4])
    S, C_, Tn = sp.sin, sp.cos, sp.tan
    if kind == 0:
        f, txt, why = S(a * X) / (b * X), "[[%s/%s]]" % (tr("sin", a), co(b)), "sin t/t → 1에서 계수의 비."
    elif kind == 1:
        f, txt, why = Tn(a * X) / (b * X), "[[%s/%s]]" % (tr("tan", a), co(b)), "tan t/t → 1에서 계수의 비."
    elif kind == 2:
        f, txt, why = S(a * X) / S(b * X), "[[%s/%s]]" % (tr("sin", a), tr("sin", b)), "분자·분모를 x로 나누면 계수의 비."
    elif kind == 3:
        f, txt, why = Tn(a * X) / S(b * X), "[[%s/%s]]" % (tr("tan", a), tr("sin", b)), "분자·분모를 x로 나누면 계수의 비."
    elif kind == 4:
        f, txt, why = S(a * X) / Tn(b * X), "[[%s/%s]]" % (tr("sin", a), tr("tan", b)), "분자·분모를 x로 나누면 계수의 비."
    elif kind == 5:
        f, txt, why = (1 - C_(a * X)) / (b * X ** 2), "[[1 − %s/%s]]" % (tr("cos", a), poly([(b, 2)])), "분자·분모에 1 + cos을 곱하면 sin^2 꼴: (1 − cos ax)/x^2 → [[a^2/2]]."
    elif kind == 6:
        f, txt, why = (1 - C_(a * X)) / (X * S(b * X)), "[[1 − %s/x %s]]" % (tr("cos", a), tr("sin", b)), "(1 − cos ax)/x^2 → [[a^2/2]], sin bx/x → b."
    elif kind == 7:
        f, txt, why = (S(a * X) + Tn(b * X)) / (c * X), "[[%s + %s/%s]]" % (tr("sin", a), tr("tan", b), co(c)), "두 분수로 나누어 각각 구한다."
    elif kind == 8:
        f, txt, why = (sp.exp(a * X) - 1) / S(b * X), "[[%s − 1/%s]]" % (ex(a), tr("sin", b)), "분자·분모를 x로 나누면 [[a/b]]."
    elif kind == 9:
        f, txt, why = sp.log(1 + a * X) / Tn(b * X), "[[ln(1 + %s)/%s]]" % (co(a), tr("tan", b)), "분자·분모를 x로 나누면 [[a/b]]."
    elif kind == 10:
        f, txt, why = S(a * X) / (X ** 2 + b * X), "[[%s/%s]]" % (tr("sin", a), poly([(1, 2), (b, 1)])), "분모를 x(x + b)로 묶는다."
    elif kind == 11:
        f, txt, why = X * Tn(a * X) / (1 - C_(b * X)), "[[x %s/1 − %s]]" % (tr("tan", a), tr("cos", b)), "분자·분모를 x^2으로 나눈다."
    else:
        if a == b:
            a = b + 1
        f, txt, why = (S(a * X) - S(b * X)) / (c * X), "[[%s − %s/%s]]" % (tr("sin", a), tr("sin", b), co(c)), "두 분수로 나누어 각각 구한다."
    ans = sp.nsimplify(sp.limit(f, X, 0))
    chk_lim(f, 0, ans, eps=1e-5)
    return f, LIM0 + txt, ans, why


def lim_sub(r, kind=None):
    """치환이 필요한 극한 (x → π, x → π/2)"""
    kind = r.randrange(7) if kind is None else kind
    a = r.choice([1, 2, 3, 4])
    S, C_, Tn = sp.sin, sp.cos, sp.tan
    if kind == 0:
        f, x0, txt, why = S(a * X) / (X - PI), PI, "lim_{x→π} [[%s/x − π]]" % tr("sin", a), "x − π = t로 놓는다."
    elif kind == 1:
        f, x0, txt, why = Tn(a * X) / (X - PI), PI, "lim_{x→π} [[%s/x − π]]" % tr("tan", a), "x − π = t로 놓으면 tan(aπ + at) = tan at."
    elif kind == 2:
        f, x0, txt, why = a * (1 + C_(X)) / (X - PI) ** 2, PI, "lim_{x→π} [[%s/(x − π)^2]]" % ("1 + cos x" if a == 1 else "%d(1 + cos x)" % a), "x − π = t로 놓으면 1 + cos x = 1 − cos t."
    elif kind == 3:
        f, x0, txt, why = a * C_(X) / (2 * X - PI), PI / 2, "lim_{x→[[π/2]]} [[%s/2x − π]]" % ct(a, "cos x"), "x − [[π/2]] = t로 놓으면 cos x = −sin t."
    elif kind == 4:
        f, x0, txt, why = a * (1 - S(X)) / (2 * X - PI) ** 2, PI / 2, "lim_{x→[[π/2]]} [[%s/(2x − π)^2]]" % ("1 − sin x" if a == 1 else "%d(1 − sin x)" % a), "x − [[π/2]] = t로 놓으면 1 − sin x = 1 − cos t."
    elif kind == 5:
        f, x0, txt, why = (a * (2 * X - PI)) * Tn(X), PI / 2, "lim_{x→[[π/2]]} %s(2x − π) tan x" % ("" if a == 1 else a), "x − [[π/2]] = t로 놓으면 tan x = −[[cos t/sin t]]."
    else:
        f, x0, txt, why = S(a * X) / (PI - X), PI, "lim_{x→π} [[%s/π − x]]" % tr("sin", a), "π − x = t로 놓는다."
    ans = sp.nsimplify(sp.limit(f, X, x0))
    chk_lim(f, x0, ans, eps=1e-4)
    return f, txt, ans, why


ANG = [0, PI / 6, PI / 4, PI / 3, PI / 2, PI]


def d_fn(r, kind=None):
    """미분할 함수 → (식, 표기, 대입할 x 후보)"""
    kind = r.randrange(3) if kind is None else kind
    a, b = r.choice([1, 2, 3, 4, -1, -2, -3]), r.choice([1, 2, 3, -1, -2, 5])
    c = r.choice([0, 0, 1, 2, -1, 3])
    S, C_ = sp.sin(X), sp.cos(X)
    if kind == 0:
        k = r.randrange(3)
        if k == 0:
            return a * S + b * C_ + c * X, lincomb([(a, "sin x"), (b, "cos x"), (c, "x")]), ANG
        if k == 1:
            return a * S + c * X + b, lincomb([(a, "sin x"), (c, "x"), (b, "")]), ANG
        return a * C_ + (c or 2) * X ** 2, lincomb([(a, "cos x"), (c or 2, "x^2")]), [0, PI / 2, PI, PI / 6]
    if kind == 1:
        k = r.randrange(5)
        aa = abs(a)
        if k == 0:
            return aa * X * S, co(aa, "x sin x"), [0, PI / 2, PI]
        if k == 1:
            return aa * X * C_, co(aa, "x cos x"), [0, PI / 2, PI]
        if k == 2:
            return X ** 2 * S, "x^2 sin x", [PI / 2, PI]
        if k == 3:
            return (X + b) * C_, "(%s) cos x" % poly([(1, 1), (b, 0)]), [0, PI / 2, PI]
        return X * S + b * C_, "x sin x %s %s" % (sgn_txt(b), ct(abs(b), "cos x")), [0, PI / 2, PI]
    k = r.randrange(6)
    if k == 0:
        return sp.exp(X) * S, "e^x sin x", [0]
    if k == 1:
        return sp.exp(X) * C_, "e^x cos x", [0]
    if k == 2:
        return sp.exp(X) * (a * S + b * C_), "e^x(%s)" % lincomb([(a, "sin x"), (b, "cos x")]), [0]
    if k == 3:
        aa = abs(a)
        return aa * S * C_, ct(aa, "sin x cos x"), [0, PI / 6, PI / 3, PI / 2, PI]
    if k == 4:
        return S * S + b * X, "sin^2 x %s %s" % (sgn_txt(b), co(abs(b))), [PI / 4, PI / 2, PI, 0]
    return C_ * C_ + b * S, "cos^2 x %s %s" % (sgn_txt(b), ct(abs(b), "sin x")), [0, PI / 4, PI / 2, PI]


def d_at(r, kind=None):
    for _ in range(200):
        f, txt, xs = d_fn(r, kind)
        x0 = r.choice(xs)
        m = sp.nsimplify(sp.simplify(sp.diff(f, X).subs(X, x0)))
        m = sp.expand(m)
        chk_d(f, x0, m)
        try:
            show(m)
        except Exception:
            continue
        return f, txt, x0, m
    raise AssertionError
