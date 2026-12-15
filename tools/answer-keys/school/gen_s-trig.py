#!/usr/bin/env python3
"""대수-03 「삼각함수」(s-trig) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 15)."""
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


META = dict(unit="s-trig", tag="대수-03", title="삼각함수", grade="대수")

M = "−"
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
QN = {1: "제1사분면", 2: "제2사분면", 3: "제3사분면", 4: "제4사분면"}


def jo(s, kind):
    """조사 붙이기: kind = 을/이/은/으로/와 (받침 있는 꼴로 적는다)"""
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


def cst(c):
    if c == 0:
        return ""
    return " %s %s" % ("+" if c > 0 else "−", plain(abs(F(c))))


def coef(a, s):
    """계수 a와 문자열 s: 1 → s, −1 → −s, 2 → 2s"""
    if a == 1:
        return s
    if a == -1:
        return M + s
    return num(a) + s


SIN6 = {0: F(0), 1: F(1, 2), 3: F(1), 5: F(1, 2), 6: F(0), 7: F(-1, 2), 9: F(-1), 11: F(-1, 2)}      # sin(kπ/6), 유리수인 것만
COS6 = {0: F(1), 2: F(1, 2), 3: F(0), 4: F(-1, 2), 6: F(-1), 8: F(-1, 2), 9: F(0), 10: F(1, 2)}       # cos(kπ/6)


def sin6(k):
    return SIN6.get(k % 12)


def cos6(k):
    return COS6.get(k % 12)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        al = r.choice([x for x in range(20, 350, 10) if x % 90])
        ns = r.sample([-2, -1, 1, 2, 3], 4)
        trues = [al + 360 * n for n in ns]
        bad = r.choice([360 * r.choice([-1, 1, 2]) - al, al + 180 + 360 * r.choice([-2, -1, 1])])
        opts = trues + [bad]
        if len(set(opts)) == 5 and (bad - al) % 360 != 0 and all((t - al) % 360 == 0 for t in trues):
            break
    # 오답 4개가 모두 '동경이 일치하는 각'이어야 하므로 채움값을 쓰는 mc() 대신 common.mc 를 그대로 쓴다
    ch, an = _mc_common(r, bad, trues, fmt=lambda v: num(v) + "°")
    return dict(type="mc", prompt="다음 중 %d°와 동경이 일치하지 않는 각은?" % al, choices=ch, answer=an,
                why="%d° + 360° × n (n은 정수) 꼴이 아닌 것: %s°." % (al, num(bad)), topic="일반각", level="하")


def q2(r):
    while True:
        rr = r.randint(2, 12)
        c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(5, 4), F(4, 3), F(3, 2)])
        S = rr * rr * c / 2
        l = rr * c
        if S.denominator > 4:
            continue
        break
    assert math.isclose(math.sqrt(2 * float(S) * math.pi / (float(c) * math.pi)), rr)
    ch, an = mc(r, l, [l / 2, rr * rr * c, 2 * l, S, l + c], fmt=pis, lo=0)
    prompt = "중심각의 크기가 %s이고 넓이가 %s인 부채꼴의 호의 길이는?" % (pis(c), pis(S))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="[[1/2]]r^2 × %s = %s에서 r = %d. 호의 길이 l = rθ = %s." % (pis(c), pis(S), rr, pplain(l)), topic="부채꼴의 호의 길이와 넓이", level="하")


TRI = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (6, 8, 10)]


def q3(r):
    a, b, h = r.choice(TRI)
    a *= r.choice([1, -1]); b *= r.choice([1, -1])
    s, c, t = F(b, h), F(a, h), F(b, a)
    exprs = {"sinθ + cosθ": (s + c, [s - c, c - s, -s - c, F(abs(b) + abs(a), h)]),
             "sinθ − cosθ": (s - c, [s + c, c - s, -s - c, F(abs(b) - abs(a), h)]),
             "sinθ × tanθ": (s * t, [-s * t, c * t, s / t, F(b * b, abs(a) * h)]),
             "cosθ + tanθ": (c + t, [-c + t, c - t, s + t, F(abs(a), h) + F(abs(b), abs(a))])}
    e = r.choice(list(exprs))
    ans, wrong = exprs[e]
    assert math.isclose(float(s), b / math.hypot(a, b)) and math.isclose(float(c), a / math.hypot(a, b))
    ch, an = mc(r, ans, wrong, fmt=num)
    prompt = "원점 O와 점 P(%s, %s)에 대하여 동경 OP가 나타내는 각의 크기를 θ라 할 때, %s의 값은?" % (num(a), num(b), e)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="OP = %d이므로 sinθ = %s, cosθ = %s, tanθ = %s. %s = %s." % (h, plain(s), plain(c), plain(t), e, plain(ans)), topic="삼각함수의 정의", level="하")


SG = {1: (1, 1, 1), 2: (1, -1, -1), 3: (-1, -1, 1), 4: (-1, 1, -1)}
EX = {"sinθ cosθ": lambda s, c, t: s * c, "sinθ tanθ": lambda s, c, t: s * t, "cosθ tanθ": lambda s, c, t: c * t,
      "sinθ": lambda s, c, t: s, "cosθ": lambda s, c, t: c, "tanθ": lambda s, c, t: t}


def q4(r):
    while True:
        qd = r.randint(1, 4)
        e1, e2 = r.sample(list(EX), 2)
        s1 = EX[e1](*SG[qd]); s2 = EX[e2](*SG[qd])
        hits = [q for q in range(1, 5) if EX[e1](*SG[q]) == s1 and EX[e2](*SG[q]) == s2]
        if hits == [qd]:
            break
    # 실제 각으로 검산
    th = math.radians(90 * (qd - 1) + 37)
    s, c = math.sin(th), math.cos(th)
    assert (EX[e1](s, c, s / c) > 0) == (s1 > 0) and (EX[e2](s, c, s / c) > 0) == (s2 > 0)
    opts = [QN[1], QN[2], QN[3], QN[4], "제1사분면 또는 제3사분면" if qd in (2, 4) else "제2사분면 또는 제4사분면"]
    prompt = "%s %s 0, %s %s 0을 동시에 만족시키는 θ는 제몇사분면의 각인가?" % (e1, ">" if s1 > 0 else "<", e2, ">" if s2 > 0 else "<")
    return dict(type="mc", prompt=prompt, choices=opts, answer=str(qd),
                why="사분면별 부호(sin, cos, tan): 제1사분면(+, +, +), 제2사분면(+, −, −), 제3사분면(−, −, +), 제4사분면(−, +, −). 두 조건을 모두 만족시키는 것은 %s." % QN[qd],
                topic="삼각함수의 부호", level="하")


def q5(r):
    k = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(4, 3), F(5, 4), F(-2, 3), F(6, 5)])
    sc = (k * k - 1) / 2
    what = r.choice(["sinθ cosθ", "sin^3 θ + cos^3 θ", "tanθ + [[1/tanθ]]", "(sinθ − cosθ)^2"])
    vals = {"sinθ cosθ": (sc, [(k * k + 1) / 2, k * k - 1, (1 - k * k) / 2, k * k / 2]),
            "sin^3 θ + cos^3 θ": (k ** 3 - 3 * sc * k, [k ** 3, k * (1 + sc), k ** 3 + 3 * sc * k, k * (1 - 2 * sc)]),
            "tanθ + [[1/tanθ]]": (1 / sc, [sc, -1 / sc, 2 / sc, 1 / (k * k)]),
            "(sinθ − cosθ)^2": (1 - 2 * sc, [1 + 2 * sc, k * k, 2 + k * k, 1 - sc])}
    ans, wrong = vals[what]
    # 실제 θ로 검산: sinθ+cosθ = √2 sin(θ+π/4) = k
    th = math.asin(float(k) / math.sqrt(2)) - math.pi / 4
    s, c = math.sin(th), math.cos(th)
    real = {"sinθ cosθ": s * c, "sin^3 θ + cos^3 θ": s ** 3 + c ** 3, "tanθ + [[1/tanθ]]": s / c + c / s, "(sinθ − cosθ)^2": (s - c) ** 2}[what]
    assert math.isclose(real, float(ans), rel_tol=1e-9, abs_tol=1e-12)
    ch, an = mc(r, ans, wrong, fmt=num)
    prompt = "sinθ + cosθ = %s일 때, %s의 값은?" % (num(k), what)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="양변을 제곱하면 1 + 2sinθ cosθ = %s → sinθ cosθ = %s. %s = %s." % (plain(k * k), plain(sc), what.replace("[[1/tanθ]]", "1/tanθ"), plain(ans)),
                topic="삼각함수 사이의 관계", level="중")


def q6(r):
    while True:
        k1 = r.choice([k for k in list(range(7, 31)) + list(range(-23, -6)) if sin6(k) is not None and k % 6])
        k2 = r.choice([k for k in list(range(4, 20)) + list(range(-14, -3)) if k % 3])
        k3 = r.choice([k for k in list(range(5, 22)) + list(range(-17, -4)) if k % 2])
        v1, v2, v3 = sin6(k1), cos6(2 * k2), (F(1) if k3 % 4 == 1 else F(-1))
        ans = v1 + v2 + v3
        assert math.isclose(math.sin(k1 * math.pi / 6) + math.cos(k2 * math.pi / 3) + math.tan(k3 * math.pi / 4), float(ans), abs_tol=1e-9)
        wrong = [-v1 + v2 + v3, v1 - v2 + v3, v1 + v2 - v3, -v1 - v2 + v3, -ans]
        if len({ans, *wrong}) >= 5:
            break
    ch, an = mc(r, ans, wrong, fmt=num)
    def ang(c):
        s = pis(c)
        return "(%s)" % s if s.startswith(M) else s
    prompt = "sin %s + cos %s + tan %s의 값은?" % (ang(F(k1, 6)), ang(F(k2, 3)), ang(F(k3, 4)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="주기를 이용해 작은 각으로 바꾸면 차례로 %s, %s, %s이므로 합은 %s." % (plain(v1), plain(v2), plain(v3), plain(ans)),
                topic="삼각함수의 성질(일반각)", level="중")


def q7(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([-3, -2, 2, 3, 4])
    b = r.choice([1, 2, 3, 4])
    d = r.randint(-3, 3)
    T = F(2, b)
    f_str = "f(x) = %s %s%s" % (coef(a, fn), "x" if b == 1 else "%dx" % b, cst(d))
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    wT = F(1, b) if (b == 1 or r.random() < 0.5) else F(2 * b)
    assert wT != T
    st1 = "함수 f(x)의 주기는 %s이다." % pis(T if truth[0] else wT)
    mn = d - abs(a)
    st2 = "함수 f(x)의 최솟값은 %s이다." % num(mn if truth[1] else d + abs(a))
    tbl = SIN6 if fn == "sin" else COS6
    k = r.choice([k for k in range(1, 12) if k % 12 in tbl])
    val = tbl[k % 12]
    x0 = F(k, 6 * b)
    v = a * val + d
    vf = (-a * val + d) if val != 0 else d + a
    assert vf != v
    st3 = "f(%s) = %s이다." % (pis(x0), num(v if truth[2] else vf))
    # 실제 계산 검산
    ff = (math.sin if fn == "sin" else math.cos)
    assert math.isclose(a * ff(b * float(x0) * math.pi) + d, float(v), abs_tol=1e-9)
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="함수 %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % f_str,
                box={"title": "보기", "lines": ["ㄱ. " + st1, "ㄴ. " + st2, "ㄷ. " + st3]}, choices=opts, answer=str(opts.index(key) + 1),
                why="주기 [[2π/%d]] = %s, 최솟값 %d − %d = %d, f(%s) = %s." % (b, pplain(T), d, abs(a), mn, pplain(x0), plain(v)),
                topic="삼각함수의 그래프와 성질", level="중")


def graph_svg(fn, a, b, c):
    T = 2 * math.pi / b
    Mv, mv = a + c, -a + c
    ylo, yhi = min(mv, 0) - 0.7, max(Mv, 0) + 0.7
    W, H = 230, 120
    x0, x1 = 22, 214
    sx = (x1 - x0) / (1.2 * T)
    sy = (H - 16) / (yhi - ylo)
    X = lambda x: x0 + x * sx
    Y = lambda y: 8 + (yhi - y) * sy
    f = (math.sin if fn == "sin" else math.cos)
    pts = " ".join("%.1f,%.1f" % (X(i * 1.2 * T / 160), Y(a * f(b * i * 1.2 * T / 160) + c)) for i in range(161))
    lab = lambda v: plain(v).replace("-", "−")
    Tc = F(2, b)
    tl = pplain(Tc).replace("-", "−")
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11">' % (W, H, W, H),
         '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000"/>' % (x0 - 6, Y(0), W - 4, Y(0)),
         '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (x0, H - 2, x0, 2),
         '<text x="%d" y="%.1f">x</text><text x="%d" y="10">y</text>' % (W - 10, Y(0) - 3, x0 + 4),
         '<text x="%d" y="%.1f">O</text>' % (x0 - 11, Y(0) + 11),
         '<polyline fill="none" stroke="#000" stroke-width="1.3" points="%s"/>' % pts]
    for v in (Mv, mv):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000" stroke-dasharray="3,3" stroke-width=".7"/>' % (x0, Y(v), x1, Y(v)))
        s.append('<text x="%d" y="%.1f" text-anchor="end">%s</text>' % (x0 - 3, Y(v) + 4, lab(v)))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-dasharray="3,3" stroke-width=".7"/>' % (X(T), Y(a * f(b * T) + c), X(T), Y(0)))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (X(T) + 2, Y(0) + (12 if Mv + mv >= 0 or Y(0) < H - 14 else -4), tl))
    s.append("</svg>")
    return "".join(s)


def q8(r):
    fn = r.choice(["sin", "cos"])
    a = r.randint(1, 4)
    b = r.randint(1, 4)
    c = r.choice([x for x in range(-3, 4) if abs(x) != a])
    Mv, mv = a + c, c - a
    ans = a + b + c
    # 그래프 표본으로 최대·최소·주기 검산
    f = (math.sin if fn == "sin" else math.cos)
    ys = [a * f(b * i * 2 * math.pi / 3600) + c for i in range(3601)]
    assert math.isclose(max(ys), Mv) and math.isclose(min(ys), mv)
    ch, an = mc(r, ans, [(Mv - mv) + b + c, a + F(1, b) + c, a + 2 * b + c, a + b - c, a + b + Mv])
    prompt = ("함수 y = a %s bx + c의 그래프가 그림과 같이 최댓값 %s, 최솟값 %s 갖고 주기가 %s일 때, 세 양수 또는 상수 a, b, c에 대하여 a + b + c의 값은? (단, a > 0, b > 0)" % (fn, num(Mv), jo(num(mv), "을"), pis(F(2, b))))
    prompt = prompt.replace("세 양수 또는 상수 a, b, c", "상수 a, b, c")
    return dict(type="mc", prompt=prompt, figure=graph_svg(fn, a, b, c), choices=ch, answer=an,
                why="a = [[%s − (%s)/2]] = %d, c = [[%s + (%s)/2]] = %s, 주기 [[2π/b]] = %s에서 b = %d. a + b + c = %d." % (
                    num(Mv), num(mv), a, num(Mv), num(mv), num(c), pplain(F(2, b)), b, ans),
                topic="그래프에서 삼각함수 결정", level="중")


def q9(r):
    kind = r.choice(["sin", "cos"])
    while True:
        a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-3, 3)
        g = lambda t: -t * t + a * t + 1 + b
        tv = F(a, 2)
        Mx = g(tv) if abs(tv) <= 1 else max(g(F(1)), g(F(-1)))
        mn = min(g(F(1)), g(F(-1)))
        if Mx != mn:
            break
    # 실수 표본으로 검산
    other = "cos" if kind == "sin" else "sin"
    f = lambda x: (math.sin(x) ** 2 + a * math.cos(x) + b) if kind == "sin" else (math.cos(x) ** 2 + a * math.sin(x) + b)
    ys = [f(i * 2 * math.pi / 7200) for i in range(7201)]
    assert math.isclose(max(ys), float(Mx), abs_tol=1e-6) and math.isclose(min(ys), float(mn), abs_tol=1e-6)
    ch, an = mc(r, mn, [Mx - 2 * abs(a), mn + 1, mn - 1, g(-tv), -Mx, mn + 2])
    prompt = "함수 y = %s^2 x %s %s x + k의 최댓값이 %s일 때, 최솟값은? (단, k는 상수이다.)" % (kind, "+" if a > 0 else "−", (str(abs(a)) if abs(a) != 1 else "") + other, num(Mx))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s x = t (−1 ≤ t ≤ 1)로 놓으면 y = −t^2 %s %st + %s. 최댓값에서 k = %d, 최솟값 %s." % (
                    other, "+" if a > 0 else "−", str(abs(a)) if abs(a) != 1 else "", "1 + k", b, plain(mn)),
                topic="삼각함수의 최대·최소(치환)", level="중상")


def q10(r):
    while True:
        b = r.choice([1, 2, 3, 4])
        a = r.choice([-3, -2, -1, 1, 2, 3])
        c = r.randint(-3, 4)
        v, w = a + c, -a + c
        break
    x0 = F(1, 4 * b)
    T = F(1, b)
    f = lambda x: a * math.tan(b * x) + c
    assert math.isclose(f(float(x0) * math.pi), v, abs_tol=1e-9) and math.isclose(f(-float(x0) * math.pi), w, abs_tol=1e-9)
    ans = a + b + c
    ch, an = mc(r, ans, [a + c + 2 * b, -a + b + c, a + F(1, b) + c, a + b, b + c])
    prompt = "함수 f(x) = a tan bx + c의 주기가 %s이고 f(%s) = %s, f(−%s) = %s일 때, a + b + c의 값은? (단, a, b, c는 상수이고 b > 0)" % (
        pis(T), pis(x0), num(v), pis(x0), num(w))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="주기 [[π/b]] = %s에서 b = %d. f(%s) = a + c = %d, f(−%s) = −a + c = %d → a = %d, c = %d. 합 %d." % (pplain(T), b, pplain(x0), v, pplain(x0), w, a, c, ans),
                topic="탄젠트함수의 그래프", level="중상")


def q11(r):
    fn = r.choice(["sin", "cos"])
    d = r.choice([1, 2, 3, 5, 6, 9, 10, 15])
    rng = r.choice(["in", "0to90", "dto90"])
    if rng == "in":
        ks = range(1, 90 // d)
    elif rng == "0to90":
        ks = range(0, 90 // d + 1)
    else:
        ks = range(1, 90 // d + 1)
    angles = [k * d for k in ks]
    # 짝짓기로 정확한 값: sin^2θ + sin^2(90°−θ) = 1
    def exact(angles):
        S = F(0); rest = sorted(angles)
        used = set()
        for t in rest:
            if t in used:
                continue
            u = 90 - t
            if u != t and u in rest:
                S += 1; used |= {t, u}
            elif u == t:
                S += F(1, 2); used.add(t)
            else:
                v = F(1) if (t == 90) == (fn == "sin") else F(0)
                if t not in (0, 90):
                    raise ValueError
                S += v; used.add(t)
        return S
    ans = exact(angles)
    real = sum((math.sin if fn == "sin" else math.cos)(math.radians(t)) ** 2 for t in angles)
    assert math.isclose(real, float(ans), abs_tol=1e-9)
    n = len(angles)
    ch, an = mc(r, ans, [F(n), F(n + 1, 2), F(n - 1, 2), ans + 1, ans - F(1, 2)], lo=0)
    seq = "%s^2 %d° + %s^2 %d° + %s^2 %d° + ⋯ + %s^2 %d°" % (fn, angles[0], fn, angles[1], fn, angles[2], fn, angles[-1])
    return dict(type="mc", prompt="%s의 값은?" % seq, choices=ch, answer=an,
                why="%s(90° − θ) = %s θ이므로 %s^2 θ + %s^2 (90° − θ) = 1을 이용해 짝을 지으면 %s." % (fn, "cos" if fn == "sin" else "sin", fn, fn, plain(ans)),
                topic="삼각함수의 성질(모의고사 변형)", level="상")


def q12(r):
    fn = r.choice(["sin", "cos"])
    b = r.choice([1, 2, 3])
    P = r.choice([1, 2]) if b == 1 else r.choice([1, 2, 3])
    sign = r.choice([1, -1])
    kv = r.choice([F(1, 3), F(2, 5), F(1, 4), F(3, 4), F(2, 3), F(3, 5)])
    k = sign * kv
    T = F(2, b)
    # 0 ≤ x < P·T 에서 f(bx) = k 의 해: 주기마다 대칭축
    if fn == "sin":
        ax = F(1, 2 * b) if sign > 0 else F(3, 2 * b)
    else:
        ax = F(1, b)
    ans = sum(2 * (ax + j * T) for j in range(P))
    # 수치 검산
    f = (math.sin if fn == "sin" else math.cos)
    xs = []
    N = 200000
    L = float(P * T) * math.pi
    prev = f(0) - float(k)
    for i in range(1, N + 1):
        x = L * i / N
        cur = f(b * x) - float(k)
        if prev == 0 or prev * cur < 0:
            # 이분법
            lo, hi = L * (i - 1) / N, x
            for _ in range(60):
                mid = (lo + hi) / 2
                if (f(b * lo) - float(k)) * (f(b * mid) - float(k)) <= 0:
                    hi = mid
                else:
                    lo = mid
            xs.append((lo + hi) / 2)
        prev = cur
    assert len(xs) == 2 * P and math.isclose(sum(xs) / math.pi, float(ans), abs_tol=1e-6), (xs, ans)
    end = P * T
    wrong = [ans / 2, ans + T, ans - T / 2, 2 * ans, sum(2 * (F(1, 2 * b) * (3 if sign > 0 else 1) + j * T) for j in range(P)) if fn == "sin" else ans + F(1, 2 * b)]
    ch, an = mc(r, ans, wrong, fmt=pis, lo=0)
    fx = "y = %s %s" % (fn, "x" if b == 1 else "%dx" % b)
    prompt = "0 ≤ x < %s에서 함수 %s의 그래프와 직선 y = %s 만나는 모든 점의 x좌표의 합은?" % (pis(end), fx, jo(num(k), "이"))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="한 주기 안의 두 교점은 직선 x = %s(+ 주기의 배수)에 대하여 대칭이므로 두 x좌표의 합은 2 × (대칭축). 모두 더하면 %s." % (pplain(ax), pplain(ans)),
                topic="삼각함수의 그래프의 대칭성(모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    t = r.choice([F(1, 2), F(1), F(2), F(3), F(3, 4), F(4, 3), F(1, 3), F(2, 3), F(3, 2)])
    qd = r.randint(1, 4)
    c = 2 * (1 + t * t)
    tan = t if qd in (1, 3) else -t
    rng = {1: "0 < θ < [[π/2]]", 2: "[[π/2]] < θ < π", 3: "π < θ < [[3π/2]]", 4: "[[3π/2]] < θ < 2π"}[qd]
    th = math.atan(float(t))
    th = {1: th, 2: math.pi - th, 3: math.pi + th, 4: 2 * math.pi - th}[qd]
    assert math.isclose(1 / (1 + math.sin(th)) + 1 / (1 - math.sin(th)), float(c)) and math.isclose(math.tan(th), float(tan))
    prompt = "%s인 θ에 대하여 [[1/1 + sinθ]] + [[1/1 − sinθ]] = %s일 때, tanθ의 값을 구하시오." % (rng, fs(c))
    return dict(type="short", prompt=prompt, answer=plain(tan), accept=[num(tan), plain(tan)] + ([str(float(tan)), str(float(tan)).replace("-", M)] if F(tan).denominator in (2, 4) else []),
                why="통분하면 [[2/cos^2 θ]] = %s → cos^2 θ = %s, tan^2 θ = [[1/cos^2 θ]] − 1 = %s. %s이므로 tanθ = %s." % (plain(c), plain(2 / c), plain(t * t), QN[qd], plain(tan)),
                topic="삼각함수 사이의 관계", level="중")


def s14(r):
    L = r.randint(6, 40)
    rr = F(L, 4)
    S = F(L * L, 16)
    th = 2
    # 표본 검산
    best = max((x * (L - 2 * x) / 2, x) for x in [L * i / 4000 for i in range(1, 2000)])
    assert math.isclose(best[0], float(S), rel_tol=1e-6) and math.isclose(best[1], float(rr), rel_tol=1e-3)
    prompt = "둘레의 길이가 %d인 부채꼴의 넓이가 최대일 때, 이 부채꼴의 반지름의 길이, 넓이의 최댓값, 중심각의 크기를 차례로 구하시오. (풀이 과정을 쓰시오.)" % L
    model = ("반지름의 길이를 r, 호의 길이를 l이라 하면 2r + l = %d에서 l = %d − 2r (0 < r < %s). 넓이 S = [[1/2]]rl = [[1/2]]r(%d − 2r) = −(r − %s)^2 + %s. "
             "따라서 r = %s일 때 최댓값 %s, 이때 l = %s이고 중심각 θ = [[l/r]] = 2(라디안).") % (L, L, plain(F(L, 2)), L, plain(rr), plain(S), plain(rr), plain(S), plain(L - 2 * rr))
    return dict(type="essay", prompt=prompt, answer="반지름 %s, 넓이의 최댓값 %s, 중심각 2(라디안)" % (plain(rr), plain(S)), h=48, model=model,
                keyPoints=["S = [[1/2]]r(%d − 2r)" % L, "r = %s, 최댓값 %s" % (plain(rr), plain(S)), "θ = 2"],
                rubric=[{"text": "넓이를 r에 대한 식 S = [[1/2]]r(%d − 2r) 로 나타냄" % L, "points": 3},
                        {"text": "완전제곱식으로 r = %s 일 때 최댓값 %s" % (plain(rr), plain(S)), "points": 3},
                        {"text": "중심각 2(라디안)", "points": 2}],
                topic="부채꼴의 넓이의 최대", level="중상")


def s15(r):
    a, b, h = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25), (9, 40, 41), (40, 9, 41), (20, 21, 29), (21, 20, 29)])
    qd = r.choice([2, 4])
    s, c = (F(b, h), F(-a, h)) if qd == 2 else (F(-b, h), F(a, h))
    k = s + c
    sc = (k * k - 1) / 2
    assert sc == s * c
    dif = s - c
    # 유일성: z^2 − kz + sc = 0의 두 근 중 사분면 조건에 맞는 배정은 하나
    roots = {s, c}
    cands = [(x, y) for x in roots for y in roots if x != y and ((x > 0 and y < 0) if qd == 2 else (x < 0 and y > 0))]
    assert cands == [(s, c)]
    rng = "[[π/2]] < θ < π" if qd == 2 else "[[3π/2]] < θ < 2π"
    prompt = ("%s인 θ에 대하여 sinθ + cosθ = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) sinθ cosθ의 값을 구하시오.\n(2) sinθ − cosθ의 값을 구하시오." % (rng, num(k)))
    model = ("(1) 양변을 제곱하면 1 + 2sinθ cosθ = %s이므로 sinθ cosθ = %s. (2) (sinθ − cosθ)^2 = 1 − 2sinθ cosθ = %s. "
             "%s에서 sinθ %s 0, cosθ %s 0이므로 sinθ − cosθ %s 0. 따라서 sinθ − cosθ = %s.") % (
        plain(k * k), plain(sc), plain(dif * dif), rng.replace("[[", "").replace("]]", ""), ">" if qd == 2 else "<", "<" if qd == 2 else ">", ">" if qd == 2 else "<", plain(dif))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (plain(sc), plain(dif)), h=60, model=model,
                keyPoints=["제곱: 1 + 2sinθcosθ = %s" % plain(k * k), "(1) %s" % plain(sc), "(sinθ − cosθ)^2 = %s" % plain(dif * dif), "부호 판단", "(2) %s" % plain(dif)],
                rubric=[{"text": "(1) 양변을 제곱하여 sin^2θ + cos^2θ = 1 을 이용함", "points": 2}, {"text": "(1) sinθ cosθ = %s" % plain(sc), "points": 2},
                        {"text": "(2) (sinθ − cosθ)^2 = %s" % plain(dif * dif), "points": 2},
                        {"text": "(2) θ의 범위에서 sinθ − cosθ의 부호를 판단함", "points": 2}, {"text": "(2) sinθ − cosθ = %s" % plain(dif), "points": 2}],
                topic="삼각함수 사이의 관계와 부호", level="상")


def s16(r):
    fn, T = r.choice([("cos", 3), ("cos", 4), ("cos", 6), ("sin", 4), ("cos", 6), ("cos", 3)])
    a = r.randint(1, 4)
    c = r.randint(-2, 4)
    N = r.randint(10, 30)
    b = F(2, T)
    Mv, mv = a + c, c - a
    if fn == "cos":
        tb = {3: [F(1), F(-1, 2), F(-1, 2)], 4: [F(1), F(0), F(-1), F(0)], 6: [F(1), F(1, 2), F(-1, 2), F(-1), F(-1, 2), F(1, 2)]}[T]
    else:
        tb = [F(0), F(1), F(0), F(-1)]
    vals = [a * tb[j % T] + c for j in range(1, N + 1)]
    ans = sum(vals)
    ff = math.cos if fn == "cos" else math.sin
    assert math.isclose(sum(a * ff(float(b) * math.pi * j) + c for j in range(1, N + 1)), float(ans), abs_tol=1e-9)
    assert sum(tb) == 0
    q, rem = divmod(N, T)
    part = sum(vals[:rem]) if rem else F(0)
    per = sum(vals[:T])
    assert per == T * c and ans == q * per + part
    par = lambda x: "(%s)" % num(x) if x < 0 else num(x)
    split = "%d = %d × %d" % (N, T, q) + ("" if rem == 0 else " + %d" % rem)
    calc = "%d × %s" % (q, par(per)) + ("" if rem == 0 or part == 0 else " + %s" % par(part))
    bpi = "[[%dπ/%d]]" % (b.numerator, b.denominator) if b.numerator > 1 else "[[π/%d]]" % b.denominator
    prompt = ("함수 f(x) = a %s bπx + c의 최댓값이 %s, 최솟값이 %s이고 주기가 %d이다. 다음 물음에 답하시오. (단, a > 0, b > 0) (풀이 과정을 쓰시오.)\n"
              "(1) 상수 a, b, c의 값을 구하시오.\n(2) f(1) + f(2) + f(3) + ⋯ + f(%d)의 값을 구하시오.") % (fn, num(Mv), num(mv), T, N)
    fstr = "%s %s %sx%s" % (str(a) if a > 1 else "", fn, bpi, cst(c))
    first = ", ".join("f(%d) = %s" % (j, plain(vals[j - 1])) for j in range(1, T + 1))
    model = ("(1) a = [[(%s) − (%s)/2]] = %d, c = [[(%s) + (%s)/2]] = %d, 주기 [[2π/bπ]] = %d에서 b = %s. f(x) = %s. "
             "(2) 주기가 %d이므로 %s이고 한 주기의 합은 %s. %s이므로 합은 %s = %s.") % (
        num(Mv), num(mv), a, num(Mv), num(mv), c, T, plain(b), fstr.strip(), T, first, num(per), split, calc, num(ans))
    return dict(type="essay", prompt=prompt, answer="(1) a = %d, b = %s, c = %d (2) %s" % (a, plain(b), c, plain(ans)), h=72, model=model,
                keyPoints=["a = %d, b = %s, c = %d" % (a, plain(b), c), "주기 %d마다 같은 값" % T, "한 주기 합 %s" % plain(per), "답 %s" % plain(ans)],
                rubric=[{"text": "(1) a = %d" % a, "points": 2}, {"text": "(1) b = %s" % plain(b), "points": 2}, {"text": "(1) c = %d" % c, "points": 2},
                        {"text": "(2) f(1)부터 f(%d)까지 한 주기의 값을 구하고 그 합이 %s임을 보임" % (T, num(per)), "points": 3},
                        {"text": "(2) 주기성을 이용함 (%s)" % split, "points": 3},
                        {"text": "(2) 답 %s" % plain(ans), "points": 2}],
                topic="삼각함수의 주기성과 함숫값의 합", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
