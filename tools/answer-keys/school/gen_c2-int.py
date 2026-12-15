#!/usr/bin/env python3
"""기하미적2-06 여러 가지 적분법 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 19).
정답은 부정적분 공식(Fraction 계수)으로 계산하고, 심프슨 수치적분으로 한 번 더 확인한다.
e, ln, π, √ 가 들어간 답은 Ex(기호별 유리수 계수)로 들고 다니며 보기 문자열과 실제 값을 함께 검사한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math
from common import mc as _mc


def mc(r, ans, wrong, **kw):
    """common.mc 에 정답보다 작은 값·큰 값 예비 오답(2배·절반·근처 값)을 뒤에 덧붙여 정답 번호가 몰리지 않게 (2층 검수팀)"""
    if isinstance(ans, (int, F)) and not kw.get("keep_order"):
        a = F(ans)
        st = F(1) if a.denominator == 1 else F(1, a.denominator)
        pad = [2 * a, a / 2, a - st, a + st, a - 2 * st, a + 2 * st, a - 1, a + 1, a - 3 * st, a + 3 * st, a + 4 * st]
        wrong = list(wrong) + [int(w) if isinstance(ans, int) and w.denominator == 1 else w for w in pad]
    return _mc(r, ans, wrong, **kw)


def ro(t):
    """식 t 뒤의 조사 '로/으로': 끝 숫자가 0·3·6이면 '으로'"""
    return "으로" if t and t[-1] in "036" else "로"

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


META = dict(unit="c2-int", tag="기하미적2-06", title="여러 가지 적분법", grade="기하·미적분2")
M = "−"
VAL = {"": 1.0}


def sym(name, val):
    VAL[name] = val
    return name


class Ex:
    """기호별 유리수 계수의 합. 상수항은 기호 ''. 예: Ex(("e^2", F(1,2)), ("", 3)) = [[1/2]]e^2 + 3"""
    def __init__(self, *terms):
        self.d = {}
        for s, c in terms:
            self.d[s] = self.d.get(s, F(0)) + F(c)

    def __add__(self, o):
        o = o if isinstance(o, Ex) else Ex(("", o))
        return Ex(*(list(self.d.items()) + list(o.d.items())))

    def __sub__(self, o):
        o = o if isinstance(o, Ex) else Ex(("", o))
        return self + o * -1

    def __mul__(self, k):
        return Ex(*((s, c * F(k)) for s, c in self.d.items()))

    def val(self):
        return sum(float(c) * VAL[s] for s, c in self.d.items())

    def __str__(self):
        items = [(s, c) for s, c in self.d.items() if c != 0 and s != ""] + [(s, c) for s, c in self.d.items() if c != 0 and s == ""]
        if items and items[0][1] < 0:      # 교과서처럼 양수 항을 앞에: −2√{3} + 5 → 5 − 2√{3}
            pos = [it for it in items if it[1] > 0]
            if pos:
                items.remove(pos[0]); items.insert(0, pos[0])
        out = []
        for s, c in items:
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
    """정답 자리 t(0~4)를 먼저 정하고 정답보다 작은 오답 t개·큰 오답 4−t개를 고른다(정답 번호가 몰리지 않게, 2층 검수팀).
    실수 오답 뒤에 예비 오답(기호 계수 ±, 상수 ±)을 붙여 양쪽이 모자라지 않게 한다."""
    pads = []
    syms = [s for s, c in ans.d.items() if s != "" and c != 0]
    for j in (1, F(1, 2), 2, 3):
        for sg_ in (-1, 1):
            pads += [ans + Ex((s, sg_ * j)) for s in syms] + [ans + sg_ * j]
    cands = []
    for w in list(wrongs) + pads:
        if all(str(w) != str(o) and abs(w.val() - o.val()) > 1e-9 for o in [ans] + cands):
            cands.append(w)
    lows = [w for w in cands if w.val() < ans.val()]
    highs = [w for w in cands if w.val() > ans.val()]
    feas = [t for t in range(5) if t <= len(lows) and 4 - t <= len(highs)]
    if feas:
        t = _pick_slot(r, feas)        # 지금까지 덜 쓰인 정답 자리부터
    else:
        t = min(max(r.randrange(5), 4 - len(highs)), len(lows))
    opts = [ans] + lows[:t] + highs[:4 - t]
    for w in cands:
        if len(opts) < 5 and w not in opts:
            opts.append(w)
    assert len(opts) == 5, ("보기 부족", str(ans))
    opts.sort(key=lambda e: e.val())
    shown = [str(o) for o in opts]
    assert len(set(shown)) == 5 and shown.count(str(ans)) == 1
    return shown, str(opts.index(ans) + 1)


def simpson(f, a, b, n=2000):
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return s * h / 3


def near(x, y, eps=1e-7):
    return abs(float(x) - float(y)) < eps * max(1, abs(float(y)))


def co(c, v):
    return (M if c < 0 else "") + ("" if abs(c) == 1 else str(abs(c))) + v


def sg(c, body):
    return (" %s " % M if c < 0 else " + ") + body


def poly(cs, v="x"):
    out = []
    for c, p in cs:
        if c == 0:
            continue
        a = abs(c)
        body = str(a) if p == 0 else ("" if a == 1 else str(a)) + v + ("" if p == 1 else "^%d" % p)
        out.append(((M if c < 0 else "") if not out else (" %s " % M if c < 0 else " + ")) + body)
    return "".join(out) if out else "0"


E = sym("e", math.e)
E2 = sym("e^2", math.e ** 2)
PI = sym("π", math.pi)
R3 = sym("√{3}", math.sqrt(3))


def lnsym(k):
    return sym("ln %d" % k, math.log(k))


def esym(n):
    return E if n == 1 else sym("e^%d" % n, math.e ** n)


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, b = r.randint(-3, 3), r.randint(1, 5)
    ans = Ex((E2, F(1, 2)), (E, a), ("", b - a - F(1, 2)))
    assert near(simpson(lambda x: (x * x + a * x + b) / x, 1, math.e), ans.val())
    wrong = [Ex((E2, F(1, 2)), (E, a), ("", b)), Ex((E2, 1), (E, a), ("", b - a - 1)), Ex((E2, F(1, 2)), (E, a), ("", -a - F(1, 2))),
             Ex((E2, F(1, 2)), (E, a + b), ("", -a - b - F(1, 2))), Ex((E2, F(1, 2)), (E, a), ("", b - a + F(1, 2)))]
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="∫_{1}^{e} [[%s/x]] dx의 값은?" % poly([(1, 2), (a, 1), (b, 0)]), choices=ch, answer=an,
                why="[[%s/x]] = %s로 나누어 적분: [[[1/2]]x^2%s + %sln x]_{1}^(e) = %s." % (poly([(1, 2), (a, 1), (b, 0)]), poly([(1, 1), (a, 0)]) + " + [[%d/x]]" % b,
                                                                              sg(a, co(abs(a), "x")) if a else "", "" if b == 1 else "%d " % b, str(ans)),
                topic="분수함수의 적분", level="하")


def q2(r):
    a, b = r.choice([1, 2, 3, 4, -1, -2]), r.choice([1, 2, 3, 4, -1, -2])
    U, txt, cU, sU = r.choice([(math.pi / 2, "[[π/2]]", Ex(), Ex(("", 1))), (math.pi / 3, "[[π/3]]", Ex(("", F(1, 2))), Ex((R3, F(1, 2)))),
                               (math.pi / 6, "[[π/6]]", Ex((R3, F(1, 2))), Ex(("", F(1, 2)))), (math.pi, "π", Ex(("", -1)), Ex())])
    one = Ex(("", 1))
    ans = (one - cU) * a + sU * b
    assert near(simpson(lambda x: a * math.sin(x) + b * math.cos(x), 0, U), ans.val())
    wrong = [(cU - one) * a + sU * b, (one - cU) * a - sU * b, sU * a + (one - cU) * b, (one + cU) * a + sU * b, cU * a + sU * b, sU * a - (one - cU) * b]
    ch, an = mcE(r, ans, wrong)
    integrand = (co(a, "") + " sin x").strip() + sg(b, (co(abs(b), "") + " cos x").strip())
    return dict(type="mc", prompt="∫_{0}^{%s} (%s) dx의 값은?" % (txt, integrand.replace("  ", " ")), choices=ch, answer=an,
                why="[%s]_{0}^(%s) = %s." % ((co(-a, "") + " cos x").strip() + sg(b, (co(abs(b), "") + " sin x").strip()), txt, str(ans)),
                topic="삼각함수의 정적분", level="하")


def q3(r):
    a, c, n = r.choice([1, 2, 3, 4, 6]), r.choice([1, 2, 3]), r.choice([2, 3])
    ans = F(a, 2 * (n + 1)) * ((1 + c) ** (n + 1) - c ** (n + 1))
    assert near(simpson(lambda x: a * x * (x * x + c) ** n, 0, 1), ans)
    wrong = [F(a, n + 1) * ((1 + c) ** (n + 1) - c ** (n + 1)), F(a, 2 * (n + 1)) * (1 + c) ** (n + 1), F(a, 2 * n) * ((1 + c) ** n - c ** n),
             F(a, 2 * (n + 1)) * ((1 + c) ** (n + 1) + c ** (n + 1)), F(a, 2) * ((1 + c) ** (n + 1) - c ** (n + 1))]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="∫_{0}^{1} %s(x^2 + %d)^%d dx의 값은?" % (co(a, "x"), c, n), choices=ch, answer=an,
                why="x^2 + %d = t로 치환하면 2x dx = dt, ∫_{%d}^{%d} [[%d/2]]t^%d dt = %s." % (c, c, c + 1, a, n, plain(ans)), topic="치환적분법", level="하")


def q4(r):
    a, b = r.choice([(a, b) for a in range(1, 8) for b in range(1, a + 2) if (1 + a) % b == 0 and (1 + a + b) // b >= 2])
    k = (1 + a + b) // b
    s = lnsym(k)
    cc = r.choice([1, 1, 2, 3])
    ans = Ex((s, cc))
    assert near(simpson(lambda x: cc * (2 * x + a) / (x * x + a * x + b), 0, 1), ans.val())
    wrong = [Ex((lnsym(1 + a + b), cc)) if 1 + a + b != k else Ex((lnsym(k + 1), cc)), Ex((s, 2 * cc)), Ex((s, F(cc, 2))), Ex(("", cc * (k - 1))), Ex((lnsym(k + 1), cc)), Ex((s, cc), ("", -1))]
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="∫_{0}^{1} [[%s/%s]] dx의 값은?" % (poly([(2 * cc, 1), (a * cc, 0)]), poly([(1, 2), (a, 1), (b, 0)])), choices=ch, answer=an,
                why="분자가 (분모)'%s이므로 %s[ln(%s)]_{0}^(1) = %s(ln %d − ln %d) = %s." % ("" if cc == 1 else "의 %d배" % cc, "" if cc == 1 else cc, poly([(1, 2), (a, 1), (b, 0)]), "" if cc == 1 else cc, 1 + a + b, b, str(ans)),
                topic="f'(x)/f(x) 꼴의 적분", level="하")


def q5(r):
    if r.random() < 0.5:
        n, c = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4, 6])
        en = esym(n + 1)
        D = (n + 1) ** 2
        ans = Ex((en, F(c * n, D)), ("", F(c, D)))
        g = lambda x: c * x ** n * math.log(x)
        lo, hi, txt = 1, math.e, "∫_{1}^{e} %s ln x dx" % co(c, "x" if n == 1 else "x^%d" % n)
        wrong = [Ex((en, F(c, n + 1))), Ex((en, F(c * n, D)), ("", F(-c, D))), Ex((en, F(c, D)), ("", F(c, D))), Ex((en, F(c * n, n + 1)), ("", F(c, n + 1))),
                 Ex((en, F(c * (n + 2), D)), ("", F(c, D)))]
        why = "u = ln x, v' = %s%s 부분적분: [[[%d/%d]]x^%d ln x − [[%d/%d]]x^%d]_{1}^(e) = %s." % (co(c, "x^%d" % n), ro(co(c, "x^%d" % n)), c, n + 1, n + 1, c, D, n + 1, str(ans))
    else:
        a = r.choice([-3, -2, -1, 0, 2, 3, 4, 5])
        ans = Ex((E, a), ("", 1 - a))
        g = lambda x: (x + a) * math.exp(x)
        lo, hi, txt = 0, 1, "∫_{0}^{1} (%s)e^x dx" % poly([(1, 1), (a, 0)]) if a else "∫_{0}^{1} xe^x dx"
        wrong = [Ex((E, a), ("", -a)), Ex((E, a + 1), ("", -a)), Ex((E, a), ("", a - 1)), Ex((E, a - 1), ("", 1 - a)), Ex((E, 1), ("", a - 1)), Ex((E, a + 1), ("", 1 - a))]
        why = "u = %s, v' = e^x로 부분적분: [(%s)e^x]_{0}^(1) = %s." % (poly([(1, 1), (a, 0)]), poly([(1, 1), (a - 1, 0)]), str(ans))
    assert near(simpson(g, lo, hi), ans.val())
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="%s의 값은?" % txt, choices=ch, answer=an, why=why, topic="부분적분법", level="중")


def q6(r):
    a = r.choice([-3, -2, -1, 1, 2, 3, 4, 5])
    kind = r.randrange(3)
    if kind == 0:
        U, ut, f = math.pi / 2, "[[π/2]]", lambda x: (x + a) * math.cos(x)
        ans = Ex((PI, F(1, 2)), ("", a - 1))
        wrong = [Ex((PI, F(1, 2)), ("", a + 1)), Ex((PI, F(1, 2)), ("", a)), Ex((PI, F(1, 2)), ("", -1)), Ex(("", a - 1)), Ex((PI, 1), ("", a - 1))]
        it = "cos x"
    elif kind == 1:
        U, ut, f = math.pi / 2, "[[π/2]]", lambda x: (x + a) * math.sin(x)
        ans = Ex(("", 1 + a))
        wrong = [Ex((PI, F(1, 2)), ("", a)), Ex(("", a - 1)), Ex(("", a)), Ex((PI, F(1, 2)), ("", 1 + a)), Ex(("", 1 - a))]
        it = "sin x"
    else:
        U, ut, f = math.pi, "π", lambda x: (x + a) * math.sin(x)
        ans = Ex((PI, 1), ("", 2 * a))
        wrong = [Ex((PI, 1), ("", a)), Ex((PI, -1), ("", 2 * a)), Ex((PI, 1)), Ex(("", 2 * a)), Ex((PI, 2), ("", 2 * a))]
        it = "sin x"
    assert near(simpson(f, 0, U), ans.val())
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="∫_{0}^{%s} (%s)%s dx의 값은?" % (ut, poly([(1, 1), (a, 0)]), it), choices=ch, answer=an,
                why="u = %s, v' = %s로 부분적분하면 %s." % (poly([(1, 1), (a, 0)]), it, str(ans)), topic="부분적분법(삼각함수)", level="중")


def q7(r):
    gk = r.randrange(3)
    p = r.choice([-1, -2, -3, 2, 3])
    x0 = r.choice([0, 1])
    if gk == 0:
        g, gt, G, gx = (lambda x: math.exp(x)), "e^x", Ex((E, 1), ("", -1)), [Ex(("", 1)), Ex((E, 1))]
    elif gk == 1:
        L2 = lnsym(2)
        g, gt, G, gx = (lambda x: 1 / (x + 1)), "[[1/x + 1]]", Ex((L2, 1)), [Ex(("", 1)), Ex(("", F(1, 2)))]
    else:
        g, gt, G, gx = (lambda x: math.exp(2 * x)), "e^(2x)", Ex((E2, F(1, 2)), ("", F(-1, 2))), [Ex(("", 1)), Ex((E2, 1))]
    k = G * F(1, 1 - p)
    ans = gx[x0] + k * p
    assert near(simpson(lambda t: g(t) + p * k.val(), 0, 1), k.val(), 1e-9)
    assert near(g(x0) + p * k.val(), ans.val())
    wrong = [gx[x0] + G * p, gx[x0] + k, gx[x0] - k * p, gx[x0] + G * F(p, 1 + p) if p != -1 else gx[x0] + G * F(1, 2), gx[1 - x0] + k * p, k * p]
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="연속함수 f(x)가 모든 실수 x에 대하여 f(x) = %s %s %s∫_{0}^{1} f(t) dt를 만족시킬 때, f(%d)의 값은?"
                % (gt, "+" if p > 0 else M, "" if abs(p) == 1 else abs(p), x0), choices=ch, answer=an,
                why="∫_{0}^{1} f(t) dt = k로 놓으면 f(x) = %s %s %sk, 양변을 0부터 1까지 적분: k = %s %s %sk에서 k = %s. f(%d) = %s."
                % (gt, "+" if p > 0 else M, "" if abs(p) == 1 else abs(p), str(G), "+" if p > 0 else M, "" if abs(p) == 1 else abs(p), str(k), x0, str(ans)),
                topic="정적분을 포함한 등식", level="중")


def lnfrac(num, den):
    g = gcd(num, den); num //= g; den //= g
    return sym("ln %s" % fs(F(num, den)), math.log(num / den))


def q8(r):
    p, q = sorted(r.sample([1, 2, 3, 4, 5], 2))
    cc = r.choice([1, 1, 2, 3])
    Rn, Rd = (1 + p) * q, p * (1 + q)
    ans = Ex((lnfrac(Rn, Rd), cc))
    f = lambda x: cc * (q - p) / ((x + p) * (x + q))
    assert near(simpson(f, 0, 1), ans.val())
    wrong = [Ex((lnfrac(Rd, Rn), cc)), Ex((lnfrac(1 + p, p), cc)), Ex((lnfrac(1 + q, q), cc)), Ex((lnfrac(Rn, Rd), cc * (q - p))) if q - p > 1 else Ex((lnfrac(Rn, Rd), cc + 1)),
             Ex((lnfrac((1 + p) * (1 + q), p * q), cc)), Ex((lnfrac(1 + q, 1 + p), cc)), Ex((lnfrac(Rn, Rd), F(cc, 2)))]
    wrong = [w for w in wrong if abs(w.val()) > 1e-12]
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="∫_{0}^{1} [[%d/(x + %d)(x + %d)]] dx의 값은?" % (cc * (q - p), p, q), choices=ch, answer=an,
                why="[[%d/(x + %d)(x + %d)]] = %s([[1/x + %d]] − [[1/x + %d]])이므로 %s[ln(x + %d) − ln(x + %d)]_{0}^(1) = %s." % (cc * (q - p), p, q, "" if cc == 1 else cc, p, q, "" if cc == 1 else cc, p, q, str(ans)),
                topic="유리함수의 적분(부분분수)", level="중")


def q9(r):
    a, b, c = r.choice([2, 3]), r.randint(1, 4), r.randint(1, 4)
    P, Q = r.randint(2, 9), r.randint(2, 12)
    ans = F(b * Q, a * a) + F(c * P, a)
    # 공식 검산: 임의의 함수 f로 양변을 수치적분
    for f in (lambda t: math.cos(t) + t, lambda t: t * t - 2 * t + 3):
        Pn, Qn = simpson(f, 0, a), simpson(lambda t: t * f(t), 0, a)
        assert near(simpson(lambda x: (b * x + c) * f(a * x), 0, 1), b * Qn / a ** 2 + c * Pn / a, 1e-8)
    wrong = [F(b * Q + c * P), F(b * Q + c * P, a), F(b * Q + c * P, a * a), F(b * Q, a * a) + c * P, F(b * Q, a) + F(c * P, a * a), F(b * Q * a * a + c * P * a)]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="연속함수 f(x)에 대하여 ∫_{0}^{%d} f(x) dx = %d, ∫_{0}^{%d} xf(x) dx = %d일 때, ∫_{0}^{1} (%s)f(%dx) dx의 값은?"
                % (a, P, a, Q, poly([(b, 1), (c, 0)]), a), choices=ch, answer=an,
                why="%dx = t로 치환하면 dx = [[1/%d]]dt, x = [[t/%d]]: [[%d/%d]]∫xf + [[%d/%d]]∫f = %s." % (a, a, a, b, a * a, c, a, plain(ans)),
                topic="치환적분과 함수의 정적분", level="중상")


def q10_parts2(r):
    while True:
        a, b = r.randint(-3, 3), r.randint(-2, 3)
        ans = Ex((E, 1 + b), ("", -(2 - a + b)))
        if abs(ans.val()) > 1e-9 and 1 + b != 0:
            break
    assert near(simpson(lambda x: (x * x + a * x + b) * math.exp(x), 0, 1), ans.val())
    wrong = [Ex((E, 1 + a + b), ("", -b)), Ex((E, 1 + b), ("", 2 - a + b)), Ex((E, 1 + a + b), ("", -(1 + a + b))), Ex((E, 1 + b), ("", -(a + b))),
             Ex((E, b - 1), ("", -(2 - a + b))), Ex((E, 1 + b), ("", -(2 + a + b)))]
    ch, an = mcE(r, ans, wrong)
    return dict(type="mc", prompt="∫_{0}^{1} %se^x dx의 값은?" % ("x^2" if a == 0 and b == 0 else "(%s)" % poly([(1, 2), (a, 1), (b, 0)])), choices=ch, answer=an,
                why="부분적분을 두 번 하면 ∫(%s)e^x dx = (%s)e^x + C. 0부터 1까지: %s." % (poly([(1, 2), (a, 1), (b, 0)]), poly([(1, 2), (a - 2, 1), (2 - a + b, 0)]), str(ans)),
                topic="부분적분법(두 번)", level="중상")


def q10_cond(r):
    """(가)(나) 조건을 만족시키는 함수 — 부분적분 (모의고사형)"""
    while True:
        p, q = r.choice([1, 2, 3, 4]), r.choice([-2, -1, 0, 1, 2, 3])
        c0, c1, B = r.randint(-3, 5), r.randint(-3, 6), r.randint(-4, 8)
        ans = (p + q) * c1 - q * c0 - p * B
        if c0 != c1 and p + q != 0 and ans != 0:
            break
    # 조건을 만족시키는 실제 함수 두 개(이차·삼차)로 검산: f(0) = c0, f(1) = c1, ∫_0^1 f = B
    for extra in (0.0, 5.0):
        # f(x) = c0 + (c1 − c0)x + k x(1 − x) + extra·x(1 − x)(1 − 2x)  (마지막 항은 세 조건에 영향을 주지 않는다)
        k = 6 * (B - (c0 + c1) / 2)
        df = lambda x: (c1 - c0) + k * (1 - 2 * x) + extra * (1 - 6 * x + 6 * x * x)
        ff = lambda x: c0 + (c1 - c0) * x + k * x * (1 - x) + extra * x * (1 - x) * (1 - 2 * x)
        assert near(ff(0), c0) and near(ff(1), c1) and near(simpson(ff, 0, 1), B, 1e-9)
        assert near(simpson(lambda x: (p * x + q) * df(x), 0, 1), ans, 1e-8)
    wrong = [(p + q) * c1 - q * c0 + p * B, (p + q) * c1 - p * B, (p + q) * c1 - q * c0 - B, p * c1 - p * B, (p + q) * c1 + q * c0 - p * B, (p + q) * (c1 - c0) - p * B]
    ch, an = mc(r, ans, wrong)
    lin_ = poly([(p, 1), (q, 0)])
    lin_s = lin_ if q == 0 else "(%s)" % lin_
    # (가)(나)는 상자(box)에 넣지 않는다: 인쇄 화면 상자 안에서는 ∫ 기호가 상자 제목 자리로 올라가 버린다(.bogi b 규칙)
    return dict(type="mc", prompt="실수 전체의 집합에서 미분가능하고 도함수가 연속인 함수 f(x)가 다음 조건을 만족시킨다.\n(가) f(0) = %s, f(1) = %s\n(나) ∫_{0}^{1} f(x) dx = %s\n이때 ∫_{0}^{1} %sf'(x) dx의 값은?" % (
                    str(c0).replace("-", M), str(c1).replace("-", M), str(B).replace("-", M), lin_s),
                choices=ch, answer=an,
                why="u = %s, v' = f'(x)로 부분적분하면 [%sf(x)]_{0}^(1) − %s∫_{0}^{1} f(x) dx = %s." % (
                    lin_, lin_s, "" if p == 1 else p, ("%d" % ans).replace("-", M)),
                topic="부분적분법((가)(나) 조건)", level="상")


def q10(r):
    return q10_cond(r) if r.random() < 0.6 else q10_parts2(r)


def q11(r):
    a, k, c = r.choice([1, 2]), r.choice([2, 3, 4, 5]), r.choice([1, 2, 3])
    L = lnsym(k)
    ans = Ex((L, F(-c, a)), ("", F(c * (k ** a - 1), a * a)))
    x0 = math.log(k)
    num = simpson(lambda t: (x0 - t) * c * math.exp(a * t), 0, x0)
    assert near(num, ans.val())
    wrong = [Ex(("", F(c * (k ** a - 1), a * a))), Ex((L, -c), ("", F(c * (k ** a - 1), a))), Ex((L, F(c, a)), ("", F(c * (k ** a - 1), a * a))),
             Ex(("", F(c * (k ** a - 1), a))), Ex((L, F(-c, a)), ("", F(c * k ** a, a * a))), Ex((L, F(c, a)), ("", F(-c * (k ** a - 1), a * a)))]
    ch, an = mcE(r, ans, wrong)
    gt = ("%se^t" % ("" if c == 1 else c)) if a == 1 else ("%se^(2t)" % ("" if c == 1 else c))
    gt1 = "e^t" if a == 1 else "e^(2t)"
    return dict(type="mc", prompt="함수 f(x) = ∫_{0}^{x} %s(x − t)%s dt에 대하여 f(ln %d)의 값은?" % ("" if c == 1 else c, gt1, k), choices=ch, answer=an,
                why="f(x) = x∫_{0}^{x}%s dt − ∫_{0}^{x}t·%s dt로 나누어 계산하면 f(x) = %s(%s − 1 − %sx), f(ln %d) = %s."
                % (gt, gt, "" if c == a * a else fs(F(c, a * a)), "e^x" if a == 1 else "e^(%dx)" % a, "" if a == 1 else a, k, str(ans)), topic="정적분으로 정의된 함수", level="상")


def q12(r):
    n = r.choice([1, 3, 4])
    p, q = r.sample([1, 2, 3, 4, 5, -1, -2], 2)
    if p + q == 0:
        q = q + 6 if q < 0 else q + 1
    ans = Ex((PI, F(p + q, 4)))
    f = lambda x: (p * math.sin(x) ** n + q * math.cos(x) ** n) / (math.sin(x) ** n + math.cos(x) ** n)
    assert near(simpson(f, 0, math.pi / 2), ans.val())
    wrong = [Ex((PI, F(p + q, 2))), Ex((PI, F(p, 4))), Ex((PI, F(p - q, 4))), Ex((PI, F(p + q, 8))), Ex(("", F(p + q, 2))), Ex((PI, F(p * q, 4)))]
    wrong = [w for w in wrong if abs(w.val()) > 1e-12]
    ch, an = mcE(r, ans, wrong)
    sn = "sin x" if n == 1 else "sin^%d x" % n
    cn = "cos x" if n == 1 else "cos^%d x" % n
    return dict(type="mc", prompt="∫_{0}^{[[π/2]]} [[%s%s/%s + %s]] dx의 값은?" % (co(p, "") + ("" if abs(p) == 1 else " ") + sn, sg(q, co(abs(q), "") + ("" if abs(q) == 1 else " ") + cn), sn, cn), choices=ch, answer=an,
                why="x = [[π/2]] − t로 치환하면 sin과 cos가 바뀐다. 두 식을 더하면 2I = (%d%s)×[[π/2]], I = %s." % (p, sg(q, str(abs(q))), str(ans)),
                topic="치환적분(대칭)", level="상")


# ------------------------------------------------------------------ 서답·서술
# 13·16번: 20회가 서로 다르게 — 가능한 구성을 섞어 한 장씩 뽑는다(무작위 뽑기는 겹쳐서 14/20, 10/20 이었다. 2라운드)
_DECK13 = [(k, n, c) for k in (1, 2, 3) for n in (1, 2, 3) for c in (1, 2, 3, 6) if not (k == 1 and n == 1 and c == 1)]
random.Random("c2-int-deck13").shuffle(_DECK13)
_DECK16 = [(a, b) for a in (1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)) for b in (1, 2, 3)]
random.Random("c2-int-deck16").shuffle(_DECK16)


def s13(r):
    r.choice([1, 2, 3]), r.choice([1, 2, 3]), r.choice([1, 2, 3, 6])     # (난수 흐름 유지용 — 뒤 문항이 바뀌지 않게)
    k, n, c = _DECK13.pop()
    ans = F(c * k ** (n + 1), n + 1)
    assert near(simpson(lambda x: c * math.log(x) ** n / x, 1, math.e ** k, 4000), ans)
    up = "e" if k == 1 else "e^%d" % k
    lnp = "ln x" if n == 1 else "(ln x)^%d" % n
    return dict(type="short", prompt="∫_{1}^{%s} [[%s%s/x]] dx의 값을 구하시오." % (up, "" if c == 1 else c, lnp), answer=plain(ans), accept=[fs(ans)] + ([plain(ans), str(float(ans))] if ans.denominator in (2, 4) else []),
                why="ln x = t로 치환하면 [[1/x]]dx = dt, ∫_{0}^{%d} %st^%d dt = %s." % (k, "" if c == 1 else c, n, plain(ans)), topic="치환적분법(로그)", level="중")


def s14(r):
    a, b = r.choice([1, 2, 3, 4, -2]), r.choice([1, 2, 3, -1, -2, 0])
    ans = Ex((E2, F(a, 4)), ("", F(a, 4) + b))
    assert near(simpson(lambda x: (a * x + b) * math.log(x), 1, math.e), ans.val())
    A = Ex((E2, F(a, 4)), ("", F(a, 4)))
    g4 = gcd(gcd(abs(a), abs(a + 4 * b)), 4)
    comb = "[[%s/%d]]" % (Ex((E2, a // g4), ("", (a + 4 * b) // g4)), 4 // g4) if 4 // g4 > 1 and a + 4 * b != 0 else ""
    same = ("값이 같으면 꼴이 달라도 정답: 예) %s처럼 통분한 꼴, 항의 순서를 바꾼 꼴. 소수 근삿값만 쓰면 이 2점 없음" % comb) if comb else "항의 순서를 바꾼 꼴 등 값이 같으면 정답. 소수 근삿값만 쓰면 이 2점 없음"
    model = ("u = ln x, v' = %s%s 놓으면 u' = [[1/x]], v = %s. ∫_{1}^{e} (%s)ln x dx = [(%s)ln x]_{1}^(e) − ∫_{1}^{e} (%s) dx "
             "= %s − (%s) = %s." % (poly([(a, 1), (b, 0)]), ro(poly([(a, 1), (b, 0)])), poly([(F(a, 2), 2), (b, 1)]).replace(str(F(a, 2)), fs(F(a, 2))), poly([(a, 1), (b, 0)]),
                                 poly([(F(a, 2), 2), (b, 1)]).replace(str(F(a, 2)), fs(F(a, 2))), poly([(F(a, 2), 1), (b, 0)]).replace(str(F(a, 2)), fs(F(a, 2))),
                                 str(Ex((E2, F(a, 2)), (E, b))), str(Ex((E2, F(a, 4)), (E, b), ("", F(-a, 4) - b))), str(ans)))
    return dict(type="essay", prompt="∫_{1}^{e} (%s)ln x dx의 값을 구하시오. (풀이 과정을 쓰시오.)" % poly([(a, 1), (b, 0)]), answer=str(ans), h=48, model=model,
                keyPoints=["u = ln x, v' = %s" % poly([(a, 1), (b, 0)]), "부분적분 공식 적용", str(ans)],
                rubric=[{"text": "u = ln x, v' = %s%s 놓고 부분적분 공식을 바르게 세움" % (poly([(a, 1), (b, 0)]), ro(poly([(a, 1), (b, 0)]))), "points": 3},
                        {"text": "남은 정적분 ∫_{1}^{e} (%s) dx를 계산함" % poly([(F(a, 2), 1), (b, 0)]).replace(str(F(a, 2)), fs(F(a, 2))), "points": 3},
                        {"text": "답 %s (%s)" % (str(ans), same), "points": 2}],
                topic="부분적분법(로그함수)", level="중상")


PR = (2, 3, 5)


def lnratio(num, den):
    """ln(num/den)을 ln 2, ln 3, ln 5의 정수 결합으로"""
    out = Ex()
    for p in PR:
        e = 0
        while num % p == 0:
            num //= p; e += 1
        while den % p == 0:
            den //= p; e -= 1
        if e:
            out = out + Ex((lnsym(p), e))
    assert num == den == 1
    return out


def s15(r):
    while True:
        m, n = sorted(r.sample([1, 2, 3, 4], 2))
        A, B = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, 4])
        p, q = A + B, A * n + B * m
        if p != 0 and q != 0:
            break
    # 항등식의 해가 하나뿐인지 전수 조사
    assert [(x, y) for x in range(-20, 21) for y in range(-20, 21) if x + y == p and x * n + y * m == q] == [(A, B)]
    ans = lnratio(1 + m, m) * A + lnratio(1 + n, n) * B
    assert near(simpson(lambda x: (p * x + q) / ((x + m) * (x + n)), 0, 1), ans.val())
    if str(ans) == "0":
        return s15(r)
    num = poly([(p, 1), (q, 0)])
    R = F(1 + m, m) ** A * F(1 + n, n) ** B      # 답 = ln R (로그 하나로 합친 꼴)
    assert near(math.log(R), ans.val(), 1e-12)
    prompt = ("함수 f(x) = [[%s/(x + %d)(x + %d)]]에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) f(x) = [[a/x + %d]] + [[b/x + %d]]를 만족시키는 상수 a, b의 값을 구하시오.\n"
              "(2) ∫_{0}^{1} f(x) dx의 값을 구하시오." % (num, m, n, m, n))
    lt = lambda c, t: co(c, "") + ("" if abs(c) == 1 else " ") + t
    integ = lt(A, "ln(x + %d)" % m) + sg(B, lt(abs(B), "ln(x + %d)" % n))
    vals = lt(A, "ln " + fs(F(1 + m, m))) + sg(B, lt(abs(B), "ln " + fs(F(1 + n, n))))
    e2 = co(n, "a") + sg(m, co(m, "b"))
    model = ("(1) a(x + %d) + b(x + %d) = %s이므로 a + b = %d, %s = %d. a = %d, b = %d. (2) ∫_{0}^{1} f(x) dx = [%s]_{0}^(1) = %s = %s."
             % (n, m, num, p, e2, q, A, B, integ, vals, str(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) a = %d, b = %d (2) %s" % (A, B, str(ans)), h=60, model=model,
                keyPoints=["항등식 a + b = %d, %s = %d" % (p, e2, q), "a = %d, b = %d" % (A, B), "ln 적분", str(ans)],
                rubric=[{"text": "(1) 통분하여 항등식(계수 비교) a + b = %d, %s = %d%s 세움" % (p, e2, q, "을" if str(q)[-1] in "013678" else "를"), "points": 2},
                        {"text": "a = %d, b = %d" % (A, B), "points": 3},
                        {"text": "(2) %s로 적분하여 대입함" % integ, "points": 3},
                        {"text": "답 %s (값이 같으면 꼴이 달라도 정답: 예) %s, ln %s 처럼 로그를 합치거나 나눈 꼴. 소수 근삿값만 쓰면 이 2점 없음)" % (str(ans), vals, fs(R)), "points": 2}],
                topic="유리함수의 적분(부분분수)", level="상")


def s16(r):
    r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)]), r.choice([1, 2])
    a, b = _DECK16.pop()
    a = F(a)
    ap = "π" if a == 1 else (M + "π" if a == -1 else ("%sπ" % (str(a.numerator).replace("-", M)) if a.denominator == 1 else ("%sπ/%d" % ("" if a.numerator == 1 else M, a.denominator))))
    Es = sym("e^(%s)" % ap, math.exp(float(a) * math.pi))
    D = a * a + b * b
    sgnb = (-1) ** b
    I = Ex((Es, -b * sgnb / D), ("", F(b) / D))
    J = Ex((Es, a * sgnb / D), ("", -a / D))
    assert near(simpson(lambda x: math.exp(float(a) * x) * math.sin(b * x), 0, math.pi, 4000), I.val())
    assert near(simpson(lambda x: math.exp(float(a) * x) * math.cos(b * x), 0, math.pi, 4000), J.val())
    assert near(J.val(), -float(a) / b * I.val(), 1e-9)
    ax = "x" if a == 1 else (M + "x" if a == -1 else ("%sx" % str(a.numerator).replace("-", M) if a.denominator == 1 else "[[%sx/%d]]" % ("" if a.numerator == 1 else M, a.denominator)))
    if a.denominator != 1:
        ax = ("" if a > 0 else M) + "[[x/%d]]" % a.denominator
    ex_ = "e^(%s)" % ax if ax != "x" else "e^x"
    bx = "x" if b == 1 else "%dx" % b
    prompt = ("두 정적분 I = ∫_{0}^{π} %s sin %s dx, J = ∫_{0}^{π} %s cos %s dx에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) I의 값을 구하시오.\n(2) J의 값을 구하시오."
              % (ex_, bx, ex_, bx))
    def cf(k, t):
        """계수 k를 붙인 항: cf(1,'J')='J', cf(-2,'J')='−2J', cf(1/2,'J')='[[1/2]]J'"""
        k = F(k)
        return t if k == 1 else (M + t if k == -1 else fs(k).replace("-", M) + t)

    def st(k, t):
        """뒤에 붙는 항: ' + 2I' / ' − [[1/2]]I'"""
        return (" %s " % (M if k < 0 else "+")) + cf(abs(F(k)), t)
    kba, kia = F(b) / a, 1 / a
    J0 = Ex((Es, sgnb), ("", -1)) * kia
    assert near(J.val(), J0.val() + float(kba) * I.val(), 1e-9) and near(I.val(), -float(kba) * J.val(), 1e-9)
    v = cf(kia, ex_)
    model = ("(1) u = sin %s, v' = %s로 놓으면 v = %s. I = [%s sin %s]_{0}^(π)%s = %s (sin 0 = sin %sπ = 0). "
             "J도 u = cos %s, v' = %s로 부분적분하면 J = [%s cos %s]_{0}^(π)%s = %s%s. "
             "두 식을 연립하면 I = %s. (2) J = %s%s에 I를 대입하면 J = %s."
             % (bx, ex_, v, v, bx, st(-kba, "J"), cf(-kba, "J"), "" if b == 1 else b,
                bx, ex_, v, bx, st(kba, "I"), str(J0), st(kba, "I"), str(I), str(J0), st(kba, "I"), str(J)))
    # 같은 값의 다른 꼴(묶은 꼴): I = (b/D)(1 − (−1)^b e^(aπ)), J = (−a/D)(1 − (−1)^b e^(aπ))
    paren = "(1 %s %s)" % ("+" if sgnb < 0 else M, Es)
    Ib, Jb = cf(F(b) / D, paren), cf(-a / D, paren)
    assert near(float(F(b) / D) * (1 - sgnb * VAL[Es]), I.val()) and near(float(-a / D) * (1 - sgnb * VAL[Es]), J.val())
    same = "값이 같으면 꼴이 달라도 정답: 예) %s, 항의 순서를 바꾼 꼴, 통분한 꼴, %s를 분수·거듭제곱근으로 바꿔 쓴 꼴. 소수 근삿값만 쓰면 이 점수 없음"
    return dict(type="essay", prompt=prompt, answer="(1) I = %s (2) J = %s" % (I, J), h=72, model=model,
                keyPoints=["부분적분 두 번", "I와 J의 관계식", "I = %s" % I, "J = %s" % J],
                rubric=[{"text": "(1) 첫 번째 부분적분으로 I를 J로 나타냄", "points": 3}, {"text": "두 번째 부분적분으로 J를 I로 나타냄", "points": 3},
                        {"text": "연립하여 I = %s (%s)" % (I, same % (Ib, Es)), "points": 3},
                        {"text": "(2) I와 J의 관계식(J = %s 등)을 이용하거나 직접 계산함" % cf(-a / b, "I"), "points": 3},
                        {"text": "J = %s (%s)" % (J, same % (Jb, Es)), "points": 2}],
                topic="부분적분법(되풀이)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
