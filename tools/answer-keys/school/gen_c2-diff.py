#!/usr/bin/env python3
"""기하미적2-05 여러 가지 미분법 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 19).
정답은 공식(Fraction)으로 계산하고, 수치 미분(중심차분)·수치 극한으로 한 번 더 확인한다.
e, ln 이 들어간 답은 Ex(기호별 계수)로 들고 다니며 보기 문자열과 실제 값을 함께 검사한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math
from common import mc as _mc


def mc(r, ans, wrong, **kw):
    """common.mc 에 정답보다 작은 값·큰 값 예비 오답(2배·절반·부호 반대·근처 값)을 뒤에 덧붙여 정답 번호가 몰리지 않게 (2층 검수팀)"""
    if isinstance(ans, (int, F)) and not kw.get("keep_order"):
        a = F(ans)
        st = F(1) if a.denominator == 1 else F(1, a.denominator)
        pad = [2 * a, a / 2, -a, a - st, a + st, a - 2 * st, a + 2 * st, a - 1, a + 1, a - 3 * st, a + 3 * st, a + 4 * st]
        wrong = list(wrong) + [int(w) if isinstance(ans, int) and w.denominator == 1 else w for w in pad]
    return _mc(r, ans, wrong, **kw)

META = dict(unit="c2-diff", tag="기하미적2-05", title="여러 가지 미분법", grade="기하·미적분2")
M = "−"
VAL = {"": 1.0}


def sym(name, val):
    VAL[name] = val
    return name


class Ex:
    """기호별 유리수 계수의 합. 예: Ex(("e^2", F(1,2)), ("", 3)) = ½e^2 + 3"""
    def __init__(self, *terms):
        self.t = []
        for s, c in terms:
            if F(c) != 0:
                self.t.append((s, F(c)))

    def val(self):
        return sum(float(c) * VAL[s] for s, c in self.t)

    def __str__(self):
        out = []
        for s, c in self.t:
            a = abs(c)
            if s == "":
                body = fs(a)
            elif s == "π":
                body = "π" if a == 1 else ("%dπ" % a.numerator if a.denominator == 1 else "[[%sπ/%d]]" % ("" if a.numerator == 1 else a.numerator, a.denominator))
            else:
                sp = " " if s.startswith("ln") else ""
                body = s if a == 1 else (("%d" % a.numerator) + sp + s if a.denominator == 1 else fs(a) + sp + s)
            out.append(((M if c < 0 else "") if not out else (" %s " % M if c < 0 else " + ")) + body)
        return "".join(out) if out else "0"


def mcE(r, ans, wrongs):
    """정답 자리 t(0~4)를 먼저 정하고 정답보다 작은 오답 t개·큰 오답 4−t개를 고른다(정답 번호가 몰리지 않게, 2층 검수팀)."""
    cands = []
    for w in wrongs:
        if all(str(w) != str(o) and abs(w.val() - o.val()) > 1e-9 for o in [ans] + cands):
            cands.append(w)
    lows = [w for w in cands if w.val() < ans.val()]
    highs = [w for w in cands if w.val() > ans.val()]
    t = r.randrange(5)
    if len(highs) < 4 - t:
        t = 4 - len(highs)
    t = min(t, len(lows))
    opts = [ans] + lows[:t] + highs[:4 - t]
    for w in cands:
        if len(opts) < 5 and w not in opts:
            opts.append(w)
    assert len(opts) == 5, ("보기 부족", str(ans))
    opts.sort(key=lambda e: e.val())
    shown = [str(o) for o in opts]
    assert len(set(shown)) == 5
    return shown, str(opts.index(ans) + 1)


def d1(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def d2(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / (h * h)


def near(x, y, eps=1e-6):
    return abs(float(x) - float(y)) < eps * max(1, abs(float(y)))


def co(c, v):
    """계수 붙인 항: co(1,'x')='x', co(-1,'x')='−x', co(3,'x')='3x'"""
    return (M if c < 0 else "") + ("" if abs(c) == 1 else str(abs(c))) + v


def sg(c, body):
    return (" %s " % M if c < 0 else " + ") + body


def lin(a, b, v="x"):
    """ax + b"""
    return co(a, v) + (sg(b, str(abs(b))) if b else "")


def tsum(terms):
    """[(계수, '항'), ...] → '2 sin x − cos x' (계수 0은 뺀다, 상수항은 항 '' )"""
    out = []
    for c, t in terms:
        if c == 0:
            continue
        a = abs(c)
        body = (str(a) if t == "" else ("" if a == 1 else str(a) + (" " if t[0].isalpha() and t[0] not in "xytab" else "")) + t)
        out.append(((M if c < 0 else "") if not out else (" %s " % M if c < 0 else " + ")) + body)
    return "".join(out) if out else "0"


def ex(p, v="x"):
    """e^(px)"""
    return "e^%s" % v if p == 1 else "e^(%s)" % co(p, v)


def tr(f, q, v="x"):
    return "%s %s" % (f, v) if q == 1 else "%s %d%s" % (f, q, v)


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, b = r.sample(range(1, 7), 2)
    kind = r.randrange(3)
    x = 1e-7
    if kind == 0:
        txt, v = "[[e^(%dx) − 1/%s]]" % (a, co(b, "x")), math.expm1(a * x) / (b * x)
    elif kind == 1:
        txt, v = "[[ln(1 + %s)/%s]]" % (co(a, "x"), co(b, "x")), math.log1p(a * x) / (b * x)
    else:
        txt, v = "[[e^(%dx) − 1/ln(1 + %s)]]" % (a, co(b, "x")), math.expm1(a * x) / math.log1p(b * x)
    txt = txt.replace("e^(1x)", "e^x")
    ans = F(a, b)
    assert near(v, ans, 1e-5)
    ch, an = mc(r, ans, [F(b, a), F(a), F(a * b), F(1, b), F(a + 1, b), 0])
    return dict(type="mc", prompt="lim_{x→0} %s의 값은?" % txt, choices=ch, answer=an,
                why="lim [[e^t − 1/t]] = lim [[ln(1 + t)/t]] = 1을 쓰도록 꼴을 맞추면 [[%d/%d]]." % (a, b), topic="지수·로그함수의 극한", level="하")


def q2(r):
    a, b = r.randint(-4, 5), r.randint(-4, 5)
    while a == 0 and b == 0:
        a, b = r.randint(-4, 5), r.randint(-4, 5)
    if r.random() < 0.5:
        f = lambda x: (x * x + a * x + b) * math.exp(x)
        ans, x0, txt = a + b, 0, "f(x) = (x^2%s%s)e^x" % (sg(a, co(abs(a), "x")) if a else "", sg(b, str(abs(b))) if b else "")
        wrong = [a, b, 2 + a + b, a - b, a + 2 * b, 2 * a + b]
    else:
        f = lambda x: (x * x + a) * math.log(x) + b * x
        ans, x0, txt = 1 + a + b, 1, "f(x) = (x^2%s)ln x%s" % (sg(a, str(abs(a))) if a else "", sg(b, co(abs(b), "x")) if b else "")
        wrong = [b, a + b, 2 + a + b, 1 + b, 2 + b, a + 2 * b]
    if a == 0 and "ln" in txt:
        txt = txt.replace("(x^2)", "x^2 ")
    assert near(d1(f, x0), ans, 1e-6)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="함수 %s에 대하여 f'(%d)의 값은?" % (txt, x0), choices=ch, answer=an,
                why="곱의 미분법으로 f'(x)를 구해 x = %d%s 대입하면 %d." % (x0, "을" if x0 == 0 else "을", ans), topic="지수·로그함수의 도함수", level="하")


TRIP = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]


def q3(r):
    (s1, c1, h1), (s2, c2, h2) = r.sample(TRIP, 2)
    if r.random() < 0.5:
        s1, c1 = c1, s1
    sa, ca = F(s1, h1), F(c1, h1)
    obt = r.random() < 0.5
    cb = F(-c2 if obt else c2, h2)
    sb = F(s2, h2)
    al, be = math.atan2(sa, ca), math.atan2(sb, cb)
    vals = {"sin(α + β)": sa * cb + ca * sb, "sin(α − β)": sa * cb - ca * sb, "cos(α + β)": ca * cb - sa * sb, "cos(α − β)": ca * cb + sa * sb}
    fn = {"sin(α + β)": math.sin(al + be), "sin(α − β)": math.sin(al - be), "cos(α + β)": math.cos(al + be), "cos(α − β)": math.cos(al - be)}
    key = r.choice(list(vals))
    for k in vals:
        assert near(vals[k], fn[k], 1e-12)
    ans = vals[key]
    wrong = [v for k, v in vals.items() if k != key] + [-ans, sa * sb + ca * cb, sa * cb, ca * sb, sa * sb, ca * cb, -sa * cb, -ca * sb]
    ch, an = mc(r, ans, wrong, lo=-1, hi=1)      # 사인·코사인 값이므로 −1 과 1 사이의 보기만 (2라운드: −126/65 같은 보기가 나오던 것)
    prompt = "sin α = %s, cos β = %s일 때, %s의 값은? (단, 0 < α < [[π/2]], %s)" % (fs(sa), fs(cb), key, "[[π/2]] < β < π" if obt else "0 < β < [[π/2]]")
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="cos α = %s, sin β = %s. 덧셈정리로 %s = %s." % (plain(ca), plain(sb), key, plain(ans)), topic="삼각함수의 덧셈정리", level="하")


def q4(r):
    kind = r.randrange(3)
    a, b = r.sample(range(1, 7), 2)
    if kind == 0:
        txt, ans, g = "[[sin %dx/tan %dx]]" % (a, b), F(a, b), lambda x: math.sin(a * x) / math.tan(b * x)
        wrong = [F(b, a), F(a * a, b * b), F(a), F(1, b), 1]
    elif kind == 1:
        txt, ans, g = "[[1 − cos %dx/x^2]]" % a, F(a * a, 2), lambda x: (2 * math.sin(a * x / 2) ** 2) / (x * x)
        wrong = [F(a, 2), F(a * a), F(a * a, 4), 0, F(1, 2), F(3 * a * a, 2), 2 * a * a, F(a * a, 2) + a]
    else:
        txt, ans, g = "[[x sin %dx/1 − cos %dx]]" % (a, b), F(2 * a, b * b), lambda x: x * math.sin(a * x) / (2 * math.sin(b * x / 2) ** 2)
        wrong = [F(a, b * b), F(a, b), F(2 * a, b), F(a * 2, b * b * 2) * 4, F(b * b, 2 * a)]
    txt = txt.replace(" 1x", " x")
    assert near(g(1e-4), ans, 1e-5)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="lim_{x→0} %s의 값은?" % txt, choices=ch, answer=an,
                why="lim [[sin x/x]] = 1을 쓰도록 꼴을 맞춘다(1 − cos x는 sin^2 x ÷ (1 + cos x)로). 값 %s." % plain(ans), topic="삼각함수의 극한", level="하")


def q5(r):
    while True:
        a, b, c = r.randint(1, 5), r.randint(-4, 5), r.randint(1, 4)
        x0 = r.choice([1, 2, -1])
        D = x0 * x0 + c
        ans = F(a * D - (a * x0 + b) * 2 * x0, D * D)
        if ans != 0:
            break
    f = lambda x: (a * x + b) / (x * x + c)
    assert near(d1(f, x0), ans, 1e-7)
    wrong = [F(a * D + (a * x0 + b) * 2 * x0, D * D), F((a * x0 + b) * 2 * x0 - a * D, D * D), F(a, 2 * x0), F(a, D), F(a * D - (a * x0 + b) * 2 * x0, D)]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="함수 f(x) = [[%s/x^2 + %d]]에 대하여 f'(%d)의 값은?" % (lin(a, b), c, x0), choices=ch, answer=an,
                why="f'(x) = [[%s(x^2 + %d) − (%s)·2x/(x^2 + %d)^2]], x = %d 대입: %s." % ("" if a == 1 else a, c, lin(a, b), c, x0, plain(ans)), topic="몫의 미분법", level="중")


def q6(r):
    if r.random() < 0.5:
        while True:
            a, b, k = r.randint(-3, 4), r.randint(1, 6), r.choice([1, 2, 3])
            D = k * k + a * k + b
            if D > 0 and 2 * k + a != 0:
                break
        f = lambda x: math.log(x * x + a * x + b)
        ans = F(2 * k + a, D)
        txt = "ln(x^2%s + %d)" % (sg(a, co(abs(a), "x")) if a else "", b)
        wrong = [F(1, D), F(2 * k + a), F(2 * k, D), F(D, 2 * k + a), F(2 * k + a, D * D)]
        why = "f'(x) = [[2x%s/x^2%s + %d]]" % (sg(a, str(abs(a))) if a else "", sg(a, co(abs(a), "x")) if a else "", b)
    else:
        m, s = r.choice([(m, s) for m in (1, 2, 3, 4) for s in range(m + 1, m + 5)])
        c = s * s - m * m
        k = m
        f = lambda x: math.sqrt(x * x + c)
        ans = F(m, s)
        txt = "√{x^2 + %d}" % c
        wrong = [F(1, 2 * s), F(m, 2 * s), F(s, m), F(2 * m, s), F(1, s)]
        why = "f'(x) = [[x/√{x^2 + %d}]]" % c
    assert near(d1(f, k), ans, 1e-7)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 f'(%d)의 값은?" % (txt, k), choices=ch, answer=an,
                why="합성함수의 미분법: %s, x = %d 대입하면 %s." % (why, k, plain(ans)), topic="합성함수의 미분법", level="중")


def q7(r):
    while True:
        a, b, k = r.randint(-3, 4), r.randint(-4, 5), r.choice([1, 2, -1, 3])
        if 2 * k + a != 0 and 3 * k * k + b != 0:
            break
    ans = F(3 * k * k + b, 2 * k + a)
    X = lambda t: t * t + a * t
    Y = lambda t: t ** 3 + b * t
    assert near(d1(Y, k) / d1(X, k), ans, 1e-6)
    ch, an = mc(r, ans, [F(2 * k + a, 3 * k * k + b), F(3 * k * k + b), F(3 * k + b, 2 * k + a), F(3 * k * k + b, 2 * k), -ans])
    return dict(type="mc", prompt="매개변수 t로 나타낸 곡선 x = t^2%s, y = t^3%s에서 t = %d일 때 [[dy/dx]]의 값은?"
                % (sg(a, co(abs(a), "t")) if a else "", sg(b, co(abs(b), "t")) if b else "", k), choices=ch, answer=an,
                why="[[dy/dx]] = [[3t^2%s/2t%s]], t = %d: %s." % (sg(b, str(abs(b))) if b else "", sg(a, str(abs(a))) if a else "", k, plain(ans)),
                topic="매개변수로 나타낸 함수의 미분법", level="중")


def q8(r):
    while True:
        a, p, q = r.choice([1, 2, 3, -1, -2]), r.randint(-3, 3), r.randint(-3, 3)
        cub = r.random() < 0.5
        if p == 0 or q == 0:
            continue
        if cub:
            c = p * p + a * p * q + q ** 3
            nu, de = -(2 * p + a * q), a * p + 3 * q * q
        else:
            c = p * p + a * p * q + q * q
            nu, de = -(2 * p + a * q), a * p + 2 * q
        if de != 0 and nu != 0:
            break
    ans = F(nu, de)
    # 음함수 위의 점 근처에서 y를 뉴턴법으로 풀어 기울기 확인
    G = (lambda x, y: x * x + a * x * y + y ** 3 - c) if cub else (lambda x, y: x * x + a * x * y + y * y - c)
    def yof(x):
        y = float(q)
        for _ in range(60):
            y -= G(x, y) / ((G(x, y + 1e-7) - G(x, y - 1e-7)) / 2e-7)
        return y
    assert abs(G(p, q)) == 0 and near(d1(yof, p, 1e-4), ans, 1e-5)
    eq = "x^2 %s %sy + %s = %d" % ("+" if a > 0 else M, co(abs(a), "x"), "y^3" if cub else "y^2", c)
    ch, an = mc(r, ans, [-ans, F(de, -nu), F(2 * p + a * q, de), F(-2 * p, de), F(nu, 3 * q * q if cub else 2 * q)])
    return dict(type="mc", prompt="곡선 %s 위의 점 (%d, %d)에서의 접선의 기울기는?" % (eq.replace("+ −", "− "), p, q), choices=ch, answer=an,
                why="양변을 x에 대하여 미분하면 [[dy/dx]] = %s, 점 (%d, %d)을 대입하면 %s." % ("−[[2x%s/%s + %s]]" % (sg(a, co(abs(a), "y")), co(a, "x"), "3y^2" if cub else "2y"), p, q, plain(ans)),
                topic="음함수의 미분법", level="중")


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q9(r):
    """<보기> ㄱㄴㄷ — f(x) = (x + c)e^(ax) 의 도함수·이계도함수 (모의고사형)"""
    a, c = r.choice([1, 2, 3, -1, -2]), r.randint(-2, 3)
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    f = lambda x: (x + c) * math.exp(a * x)
    f1, f2, root = a * c + 1, a * a * c + 2 * a, -c - F(2, a)
    assert near(d1(f, 0), f1, 1e-6) and near(d2(f, 0), f2, 1e-4) and abs(d2(f, float(root))) < 1e-4
    w1, w2, wroot = a * c, a * a * c + a, -c - F(1, a)
    assert w1 != f1 and w2 != f2 and wroot != root and abs(d2(f, float(wroot))) > 1e-3
    nm = lambda v: fs(v).replace("-", M)
    lines = ["ㄱ. f'(0) = %s이다." % nm(f1 if truth[0] else w1), "ㄴ. f''(0) = %s이다." % nm(f2 if truth[1] else w2),
             "ㄷ. 방정식 f''(x) = 0의 해는 x = %s이다." % nm(root if truth[2] else wroot)]
    key = ", ".join("ㄱㄴㄷ"[k] for k, t in enumerate(truth) if t)
    others = [x for x in SETS if x != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    fx = ("x" if c == 0 else "(%s)" % lin(1, c)) + ex(a)
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % fx,
                box={"title": "보기", "lines": lines}, choices=opts, answer=str(opts.index(key) + 1),
                why="f'(x) = (%s)%s, f''(x) = (%s)%s이므로 f'(0) = %s, f''(0) = %s, f''(x) = 0의 해는 x = %s." % (
                    lin(a, a * c + 1), ex(a), lin(a * a, a * a * c + 2 * a), ex(a), nm(f1), nm(f2), plain(root)),
                topic="곱의 미분법과 이계도함수(<보기>)", level="중상")


def q10(r):
    c = r.choice([1, 2])
    if r.random() < 0.6:
        m, k = r.choice([(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (3, 1)])
        E = km = k * m
        s = sym("e" if km == 1 else "e^%d" % km, math.e ** km)
        x0 = math.e ** k
        f = lambda x: c * x ** m * math.log(x)
        coef = c * (k - m * k - 1)
        txt = "%sx%s ln x" % ("" if c == 1 else c, "" if m == 1 else "^%d" % m)
        pt = "x = e" if k == 1 else "x = e^%d" % k
        wrong = [Ex((s, c * (k - m * k + 1))), Ex((s, -coef)), Ex((s, -c * (m * k + 1))), Ex((s, c * k)), Ex((s, coef), ("", 1)), Ex((s, coef - 1))]
        sl = "" if m == 1 else sym("e" if k * (m - 1) == 1 else "e^%d" % (k * (m - 1)), math.e ** (k * (m - 1)))
        why = "y' = %s(%s). x = %s에서 기울기 %s, 접점의 y좌표 %s." % ("" if c == 1 else c, {1: "ln x + 1", 2: "2x ln x + x", 3: "3x^2 ln x + x^2"}[m], pt[4:], str(Ex((sl, c * (m * k + 1)))), str(Ex((s, c * k))))
    else:
        k = r.choice([1, 2, 3])
        s = sym("e" if k == 1 else "e^%d" % k, math.e ** k)
        x0 = k
        f = lambda x: c * x * math.exp(x)
        coef = -c * k * k
        txt = "%sxe^x" % ("" if c == 1 else c)
        pt = "x = %d" % k
        wrong = [Ex((s, c * k * k)), Ex((s, -c * k)), Ex((s, -c * k * (k + 1))), Ex((s, c * k)), Ex((s, coef), ("", 1)), Ex((s, coef - c))]
        why = "x = %d에서 기울기 %s, 접점의 y좌표 %s." % (k, str(Ex((s, c * (k + 1)))), str(Ex((s, c * k))))
    ans = Ex((s, coef))
    wrong += [Ex((s, coef), ("", -1)), Ex((s, 2 * coef)), Ex((s, coef + 2))] + [Ex((s, coef + j)) for j in (-1, 1, -2, 3, -3, 4, -4)]
    slope = d1(f, x0, 1e-6)
    assert near(f(x0) - slope * x0, ans.val(), 1e-6)
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="곡선 y = %s 위의 %s인 점에서의 접선의 y절편은?" % (txt, pt), choices=ch, answer=an,
                why=why + " 접선의 y절편은 %s." % str(ans), topic="접선의 방정식", level="중상")


def q11(r):
    a, b = r.randint(1, 4), r.randint(1, 4)
    c = r.choice([1, 2, -1, -2, 3])
    if r.random() < 0.5:
        f = lambda x: (x * x + c) * math.exp(x - 1)
        fp, f1, txt = 3 + c, 1 + c, "(x^2%s)e^(x−1)" % sg(c, str(abs(c)))
        wrong = [F((a + b) * (2 + c))]
    else:
        f = lambda x: x * x * math.log(x) + c * x
        fp, f1, txt = 1 + c, c, "x^2 ln x%s" % sg(c, co(abs(c), "x"))
        wrong = [F((a + b) * c)]
    ans = F((a + b) * fp)
    h = 1e-6
    assert near((f(1 + a * h) - f(1 - b * h)) / h, ans, 1e-4)
    ch, an = mc(r, ans, wrong + [F((a - b) * fp), F(fp), F((a + b) * f1), F(a * b * fp), F((a + b) * fp + 1)])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 lim_{h→0} [[f(1 + %sh) − f(1 − %sh)/h]]의 값은?" % (txt, "" if a == 1 else a, "" if b == 1 else b),
                choices=ch, answer=an, why="극한값은 (%d + %d)f'(1)이고 f'(1) = %d이므로 %d." % (a, b, fp, ans), topic="미분계수와 극한", level="상")


def q12_cubic(r):
    while True:
        a, b, m = r.randint(1, 5), r.randint(-3, 3), r.choice([1, 2, -1])
        k = m ** 3 + a * m + b
        if k != 0:
            break
    D = 3 * m * m + a
    ans = m + F(k, D)
    f = lambda x: x ** 3 + a * x + b
    def g(y):
        lo, hi = -50.0, 50.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if f(mid) < y: lo = mid
            else: hi = mid
        return lo
    assert near(d1(lambda y: y * g(y), k, 1e-4), ans, 1e-5)
    ch, an = mc(r, ans, [m + F(1, D), F(k, D), F(1, D), F(m + k * D), F(m) - F(k, D), F(m + k, D)])
    return dict(type="mc", prompt="함수 f(x) = x^3 + %s%s의 역함수를 g(x)라 하자. 함수 h(x) = xg(x)에 대하여 h'(%d)의 값은?"
                % (co(a, "x"), sg(b, str(abs(b))) if b else "", k), choices=ch, answer=an,
                why="f(%d) = %d이므로 g(%d) = %d, g'(%d) = [[1/f'(%d)]] = [[1/%d]]. h'(%d) = g(%d) + %s·g'(%d) = %s." % (m, k, k, m, k, m, D, k, k, str(k) if k > 0 else "(%d)" % k, k, plain(ans)),
                topic="역함수의 미분법", level="상")


def q12_cond(r):
    """(가)(나) 조건을 만족시키는 함수의 역함수 — 미분계수의 정의 + 역함수의 미분법 (모의고사형)"""
    x0, p, d = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4, 5]), r.choice([2, 3, 4, 5, 6])
    kind = r.choice(["x^2g", "g/x", "xg"])
    if kind == "x^2g":
        ans, htxt = 2 * p * x0 + F(p * p, d), "x^2g(x)"
        wrong = [2 * p * x0 + p * p * d, F(p * p, d), 2 * p * x0 + F(1, d), 2 * p * x0 + F(p, d), 2 * x0 * x0 + F(x0 * x0, d)]
        calc = "h'(x) = 2xg(x) + x^2g'(x)"
    elif kind == "g/x":
        ans, htxt = (F(p, d) - x0) / (p * p), "[[g(x)/x]]"
        wrong = [(F(p, d) + x0) / (p * p), (x0 - F(p, d)) / (p * p), (F(p) * d - x0) / (p * p), F(1, d * p), (F(p, d) - x0) / p]
        calc = "h'(x) = [[xg'(x) − g(x)/x^2]]"
    else:
        ans, htxt = x0 + F(p, d), "xg(x)"
        wrong = [x0 + p * d, F(p, d), x0 + F(1, d), p + F(x0, d), x0 - F(p, d)]
        calc = "h'(x) = g(x) + xg'(x)"
    # 조건을 만족시키는 실제 함수 f(x) = d(x − x0) + p 로 검산
    g = lambda y: x0 + (y - p) / d
    hh = {"x^2g": lambda y: y * y * g(y), "g/x": lambda y: g(y) / y, "xg": lambda y: y * g(y)}[kind]
    assert near(d1(hh, p, 1e-5), ans, 1e-6)
    ch, an = mc(r, ans, wrong)
    # (가)(나)는 상자(box)에 넣지 않는다: 인쇄 화면 상자 안에서는 lim 기호가 상자 제목 자리로 올라가 버린다(.bogi b 규칙)
    return dict(type="mc", prompt="실수 전체의 집합에서 미분가능한 함수 f(x)가 다음 조건을 만족시킨다.\n(가) 모든 실수 x에 대하여 f'(x) > 0이다.\n(나) lim_{x→%d} [[f(x) − %d/x − %d]] = %d\n함수 f(x)의 역함수를 g(x)라 할 때, 함수 h(x) = %s에 대하여 h'(%d)의 값은?" % (x0, p, x0, d, htxt, p),
                choices=ch, answer=an,
                why="(나)에서 f(%d) = %d, f'(%d) = %d이므로 g(%d) = %d, g'(%d) = [[1/%d]]. %s에 x = %d%s 대입하면 %s." % (
                    x0, p, x0, d, p, x0, p, d, calc, p, "을" if str(p)[-1] in "0136" else "를", plain(ans)),
                topic="역함수의 미분법((가)(나) 조건)", level="상")


def q12(r):
    return q12_cond(r) if r.random() < 0.5 else q12_cubic(r)


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    a, b = r.sample([1, 2, 3, 4, 5, -1, -2, -3], 2)
    at0 = r.random() < 0.4
    f = lambda x: (a * math.sin(x) + b * math.cos(x)) ** 2
    x0 = 0 if at0 else math.pi / 4
    ans = 2 * a * b if at0 else a * a - b * b
    assert near(d1(f, x0), ans, 1e-7)
    expr = tsum([(a, "sin x"), (b, "cos x")])
    return dict(type="short", prompt="함수 f(x) = (%s)^2에 대하여 f'(%s)의 값을 구하시오." % (expr, "0" if at0 else "[[π/4]]"),
                answer=str(ans), accept=[str(ans)], why="f'(x) = 2(%s)(%s), x = %s 대입: %d." % (expr, tsum([(a, "cos x"), (-b, "sin x")]), "0" if at0 else "π/4", ans),
                topic="삼각함수의 도함수", level="중")


def s14(r):
    while True:
        a, p, q = r.choice([1, 2, 3, 4, -1, -2]), r.randint(-3, 3), r.choice([1, 2, -1, -2])
        if p == 0:
            continue
        c = p * p - a * p * q + q ** 3
        nu, de = a * q - 2 * p, 3 * q * q - a * p
        if de != 0 and nu != 0:
            break
    m = F(nu, de)
    n = q - m * p
    G = lambda x, y: x * x - a * x * y + y ** 3 - c
    def yof(x):
        y = float(q)
        for _ in range(60):
            y -= G(x, y) / ((G(x, y + 1e-7) - G(x, y - 1e-7)) / 2e-7)
        return y
    assert G(p, q) == 0 and near(d1(yof, p, 1e-4), m, 1e-5)
    line = "y = %s" % ("%sx" % ("" if m == 1 else (M if m == -1 else fs(m).replace("-", M))) + ((" + " + fs(n)) if n > 0 else (" %s %s" % (M, fs(-n)) if n < 0 else "")))
    eq = "x^2 %s %sy + y^3 = %d" % (M if a > 0 else "+", co(abs(a), "x"), c)
    par = lambda v: fs(v) if v >= 0 else "(%s)" % fs(v)
    L = m.denominator * n.denominator // gcd(m.denominator, n.denominator)
    gen = tsum([(int(m * L), "x"), (-L, "y"), (int(n * L), "")]) + " = 0"   # 일반형 (x의 계수 부호는 그대로)
    assert all(abs(float(m * L * xx - L * (m * xx + n) + n * L)) < 1e-12 for xx in (0, 1, 2))
    model = ("양변을 x에 대하여 미분하면 %s = 0, [[dy/dx]] = [[%s/%s]]. 점 (%d, %d)에서 기울기 %s이므로 접선은 y − %s = %s(x − %s), 곧 %s."
             % (tsum([(2, "x"), (-a, "y"), (-a, "x[[dy/dx]]"), (3, "y^2[[dy/dx]]")]).replace("x[[dy/dx]]", "x·y'").replace("y^2[[dy/dx]]", "y^2·y'"),
                tsum([(a, "y"), (-2, "x")]), tsum([(3, "y^2"), (-a, "x")]), p, q, fs(m), par(q), par(m), par(p), line))
    return dict(type="essay", prompt="곡선 %s 위의 점 (%d, %d)에서의 접선의 방정식을 구하시오. (풀이 과정을 쓰시오.)" % (eq, p, q),
                answer=line, h=48, model=model, keyPoints=["음함수 미분", "기울기 %s" % plain(m), line],
                rubric=[{"text": "양변을 x에 대하여 미분하여 dy/dx를 x, y로 나타냄", "points": 3},
                        {"text": "점 (%d, %d)에서의 기울기 %s" % (p, q, plain(m)), "points": 3}, {"text": "접선의 방정식 %s (같은 직선이면 %s 처럼 정리한 꼴도 정답)" % (line, gen), "points": 2}],
                topic="음함수의 미분법과 접선", level="중상")


def s15(r):
    while True:
        t0, k, p = r.choice([1, 2, 3]), r.randint(-3, 5), r.randint(-3, 3)
        q = 3 * t0 * t0 - 2 * k * t0
        if q > 0:
            break
    roots = [t for t in (F(x, 6) for x in range(1, 200)) if 3 * t * t - 2 * k * t - q == 0]
    assert roots == [t0]
    X, Y = t0 * t0 + p, t0 ** 3 - q * t0
    assert near(d1(lambda t: t ** 3 - q * t, t0) / d1(lambda t: t * t + p, t0), k, 1e-6)
    prompt = ("매개변수 t (t > 0)로 나타낸 곡선 x = t^2%s, y = t^3 %s %st에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) [[dy/dx]]를 t에 대한 식으로 나타내시오.\n(2) 이 곡선 위의 점에서의 접선의 기울기가 %d일 때, 그 점의 좌표를 구하시오." % (sg(p, str(abs(p))) if p else "", M, "" if q == 1 else q, k))
    quad = "3t^2%s − %d = 0" % (sg(-2 * k, co(abs(2 * k), "t")) if k else "", q)
    model = ("(1) [[dx/dt]] = 2t, [[dy/dt]] = 3t^2 − %d이므로 [[dy/dx]] = [[3t^2 − %d/2t]]. (2) [[3t^2 − %d/2t]] = %d에서 %s, t > 0이므로 t = %d. "
             "점의 좌표 (%d, %d)." % (q, q, q, k, quad, t0, X, Y))
    return dict(type="essay", prompt=prompt, answer="(1) (3t^2 − %d)/(2t) (2) (%d, %d)" % (q, X, Y), h=60, model=model,
                keyPoints=["dx/dt = 2t, dy/dt = 3t^2 − %d" % q, "dy/dx = (3t^2 − %d)/(2t)" % q, "t = %d" % t0, "(%d, %d)" % (X, Y)],
                rubric=[{"text": "(1) dx/dt = 2t, dy/dt = 3t^2 − %d" % q, "points": 2}, {"text": "(1) dy/dx = (3t^2 − %d)/(2t)" % q, "points": 2},
                        {"text": "(2) %s을 세움" % quad, "points": 2},
                        {"text": "t > 0인 해 t = %d" % t0, "points": 2}, {"text": "점의 좌표 (%d, %d)" % (X, Y), "points": 2}],
                topic="매개변수로 나타낸 함수의 미분법", level="상")


def s16(r):
    p, q = r.choice([1, 2, 3, -1, -2, -3]), r.choice([1, 2, 3])
    is_sin = r.random() < 0.5
    A, B = -2 * p, p * p + q * q
    QX = "x" if q == 1 else "%dx" % q
    S, C = "sin " + QX, "cos " + QX
    if is_sin:
        f = lambda x: math.exp(p * x) * math.sin(q * x)
        fx = "%s %s" % (ex(p), S)
        f1 = "%s(%s)" % (ex(p), tsum([(p, S), (q, C)]))
        f2 = "%s(%s)" % (ex(p), tsum([(p * p - q * q, S), (2 * p * q, C)]))
    else:
        f = lambda x: math.exp(p * x) * math.cos(q * x)
        fx = "%s %s" % (ex(p), C)
        f1 = "%s(%s)" % (ex(p), tsum([(p, C), (-q, S)]))
        f2 = "%s(%s)" % (ex(p), tsum([(p * p - q * q, C), (-2 * p * q, S)]))
    for x in (0.3, 1.1, -0.7):
        assert near(d2(f, x) + A * d1(f, x) + B * f(x), 0, 1e-3)
    # 유일성: 두 점에서 연립하여 a, b가 하나로 정해짐
    x1, x2 = 0.3, 1.1
    m11, m12, m21, m22 = d1(f, x1), f(x1), d1(f, x2), f(x2)
    det = m11 * m22 - m12 * m21
    assert abs(det) > 1e-3
    aa = (-d2(f, x1) * m22 + d2(f, x2) * m12) / det
    bb = (-d2(f, x2) * m11 + d2(f, x1) * m21) / det
    assert near(aa, A, 1e-3) and near(bb, B, 1e-3)
    prompt = ("함수 f(x) = %s가 모든 실수 x에 대하여 f''(x) + af'(x) + bf(x) = 0을 만족시킬 때, 다음 물음에 답하시오. (단, a, b는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) f'(x)와 f''(x)를 구하시오.\n(2) a, b의 값을 구하시오." % fx)
    e1 = tsum([(2 * p * q, ""), (q, "a")]) if is_sin else tsum([(-2 * p * q, ""), (-q, "a")])
    e2 = tsum([(p * p - q * q, ""), (p, "a"), (1, "b")])
    model = ("(1) f'(x) = %s, f''(x) = %s. (2) f''(x) + af'(x) + bf(x) = 0에 대입하여 %s, %s의 계수를 비교하면 %s의 계수: %s = 0, %s의 계수: %s = 0. 따라서 a = %d, b = %d."
             % (f1, f2, S, C, C if is_sin else S, e1, S if is_sin else C, e2, A, B))
    return dict(type="essay", prompt=prompt, answer="(1) f'(x) = %s, f''(x) = %s (2) a = %d, b = %d" % (f1, f2, A, B), h=72, model=model,
                keyPoints=["f'(x) = %s" % f1, "f''(x) = %s" % f2, "계수 비교", "a = %d, b = %d" % (A, B)],
                rubric=[{"text": "(1) f'(x) = %s (전개·묶는 순서가 달라도 같은 식이면 정답)" % f1, "points": 3}, {"text": "(1) f''(x) = %s (전개·묶는 순서가 달라도 같은 식이면 정답)" % f2, "points": 3},
                        {"text": "(2) 식에 대입하여 sin, cos의 계수를 비교하는 식을 세움", "points": 4},
                        {"text": "a = %d" % A, "points": 2}, {"text": "b = %d" % B, "points": 2}],
                topic="곱·합성함수의 미분과 이계도함수", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
