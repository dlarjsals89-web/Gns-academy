#!/usr/bin/env python3
"""대수-02 「지수함수와 로그함수」(s-expfn) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 15)."""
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


META = dict(unit="s-expfn", tag="대수-02", title="지수함수와 로그함수", grade="대수")

M = "−"
SUBD = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
RIDX = {2: "", 3: "³", 4: "⁴", 5: "⁵"}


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


def lg(b, x):
    return "log%s %s" % (str(b).translate(SUBD), x)


def lgp(b, a):
    """log₂ (x − 3) / log₂ x (괄호는 필요할 때만)"""
    return lg(b, "x" if a == 0 else "(" + sh("x", a) + ")")


def sh(v, a):
    """'x − 3', 'x + 2', 'x'"""
    if a == 0:
        return v
    return "%s %s %d" % (v, "−" if a > 0 else "+", abs(a))


def cst(c):
    """' + 3', ' − 2', ''"""
    if c == 0:
        return ""
    return " %s %s" % ("+" if c > 0 else "−", plain(abs(F(c))))


def poly(cs, v="x"):
    n = len(cs) - 1
    out = []
    for i, c in enumerate(cs):
        d = n - i
        if c == 0:
            continue
        a = abs(c)
        body = ("" if (a == 1 and d > 0) else plain(a)) + (v if d >= 1 else "") + ("^%d" % d if d >= 2 else "")
        out.append(((M if c < 0 else "") if not out else (" − " if c < 0 else " + ")) + body)
    return "".join(out) if out else "0"


def pt(x, y):
    return "(%s, %s)" % (num(x), num(y))


# ------------------------------------------------------------------ 선택형
def q1(r):
    b = r.choice([F(2), F(3), F(1, 2), F(1, 3), F(4)])
    p, q = r.randint(-3, 3), r.randint(-4, 4)
    bs = str(b) if b.denominator == 1 else "(%s)" % fs(b)
    ex = "x" if p == 0 else sh("x", p)
    f = "y = %s^(%s)%s" % (bs, ex, cst(q)) if p else "y = %s^x%s" % (bs, cst(q))
    inc = b > 1
    T = ["정의역은 실수 전체의 집합이다.", "치역은 {y | y > %s}이다." % num(q), "그래프의 점근선은 직선 y = %s이다." % num(q),
         "그래프는 점 %s 지난다." % jo(pt(p, q + 1), "을"), "x의 값이 증가하면 y의 값은 %s한다." % ("증가" if inc else "감소")]
    Fs = ["정의역은 {x | x > %s}이다." % num(p), "치역은 {y | y > %s}이다." % num(q + 1), "그래프의 점근선은 직선 x = %s이다." % num(p),
          "그래프는 점 %s 지난다." % jo(pt(p + 1, q + 1), "을"), "x의 값이 증가하면 y의 값은 %s한다." % ("감소" if inc else "증가")]
    # 판정 검산: 점 (p+1, q+1)은 지나지 않는다
    assert b ** 1 + q != q + 1 and b ** 0 + q == q + 1
    bad = r.randrange(5)
    ch = [Fs[i] if i == bad else T[i] for i in range(5)]
    return dict(type="mc", prompt="함수 %s에 대한 설명으로 옳지 않은 것은?" % f, choices=ch, answer=str(bad + 1),
                why="%s의 그래프를 x축 방향으로 %s, y축 방향으로 %s만큼 평행이동한 것. 점근선 y = %s, 점 %s 지난다." % ("y = %s^x" % bs, num(p), num(q), num(q), jo(pt(p, q + 1), "을")),
                topic="지수함수의 그래프와 성질", level="하")


def graph_fig(f, xr, yr, asym, P, lab):
    """좌표축 + 곡선 + 점근선(점선) + 곡선 위의 점 P 와 축까지의 점선. asym = ("x", p) 또는 ("y", q). 글자 11px, 가로 250px."""
    W, H, pad = 250, 190, 14
    (x0, x1), (y0, y1) = xr, yr
    X = lambda x: pad + (x - x0) / (x1 - x0) * (W - 2 * pad)
    Y = lambda y: H - pad - (y - y0) / (y1 - y0) * (H - 2 * pad)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">' % (W, H, W, H)]
    ln = lambda a, b, c, d, extra="": o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"%s/>' % (a, b, c, d, extra))
    tx = lambda x, y, t, anc="middle", it=False: o.append('<text x="%.1f" y="%.1f" text-anchor="%s"%s>%s</text>' % (x, y, anc, ' font-style="italic"' if it else "", t))
    ln(X(x0), Y(0), X(x1), Y(0)); ln(X(0), Y(y0), X(0), Y(y1))                                   # 축
    o.append('<path d="M%.1f %.1f l-6 -3 v6 z"/>' % (X(x1) + 2, Y(0))); o.append('<path d="M%.1f %.1f l-3 6 h6 z"/>' % (X(0), Y(y1) - 2))
    yl = asym[0] == "x" and asym[1] < 0            # 점근선이 y축 왼쪽에 있으면 y 글자는 축 오른쪽에
    try:
        yend = f(x1)
    except (ValueError, OverflowError):
        yend = None
    xup = yend is not None and yend < 0 and Y(yend) - Y(0) < 22      # 곡선이 오른쪽 끝에서 x축 바로 아래를 지나면 x 글자는 축 위에
    tx(X(x1) - 1, Y(0) + (-6 if xup else 13), "x", "end", True); tx(X(0) + (7 if yl else -7), Y(y1) + 8, "y", "start" if yl else "end", True); tx(X(0) - 6, Y(0) + 13, "O", "end")
    dash = ' stroke-dasharray="4 3"'
    if asym[0] == "x":
        ln(X(asym[1]), Y(y0), X(asym[1]), Y(y1), dash); tx(X(asym[1]) + (-4 if asym[1] < 0 else 4), Y(y1) + 10, "x = %s" % num(asym[1]), "end" if asym[1] < 0 else "start")
    else:
        ln(X(x0), Y(asym[1]), X(x1), Y(asym[1]), dash); tx(X(x0) + 2, Y(asym[1]) + (13 if asym[1] < 0 else -5), "y = %s" % num(asym[1]), "start")
    pts, n = [], 400
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        try:
            y = f(x)
        except (ValueError, ZeroDivisionError, OverflowError):
            continue
        if y0 <= y <= y1:
            pts.append("%.1f,%.1f" % (X(x), Y(y)))
    o.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="1.4"/>' % " ".join(pts))
    px, py = P
    ln(X(px), Y(py), X(px), Y(0), dash); ln(X(px), Y(py), X(0), Y(py), dash)
    o.append('<circle cx="%.1f" cy="%.1f" r="2.4"/>' % (X(px), Y(py)))
    tx(X(px), Y(0) + (13 if py > 0 else -5), num(px)); tx(X(0) + (-5 if px > 0 else 5), Y(py) + 4, num(py), "end" if px > 0 else "start")
    if py > 0:
        tx(X(px) - 6, Y(py) - 6, "A", "end")        # 증가하는 곡선의 왼쪽 위는 비어 있다
    else:
        tx(X(px) + 6, Y(py) + 14, "A", "start")
    o.append("</svg>")
    return "".join(o)


def q2(r):
    """그래프 읽기(그림): 점근선과 한 점이 표시된 지수함수·로그함수의 그래프 → 식의 상수 (2라운드 추가)"""
    b = r.choice([2, 3])
    if r.random() < 0.5:
        # y = log_b(x − m) + n : 점근선 x = m, 점 A(m + b^e, n + e)
        while True:
            m = r.choice([-3, -2, 1, 2, 3]); e = r.randint(1, 3 if b == 2 else 2); n = r.choice([-3, -2, -1, 1, 2, 3])
            px, py = m + b ** e, n + e
            zero = m + float(b) ** (-n)                 # x절편: 점 A 오른쪽에서 x축을 다시 지나면 화살표·글자와 겹친다
            ok = px > 0 and py != 0 and abs(py) <= 4 and m + n != 0 and not (px < zero < px + 3.2)
            if m < 0:                                   # 곡선이 y축과 만나는 높이가 0 에 너무 가까우면 O 글자와 겹친다
                ok = ok and px >= 2 and abs(math.log(-m, b) + n) > 0.45
            if ok:
                break
        f = lambda x: math.log(x - m, b) + n
        assert math.isclose(f(px), py, abs_tol=1e-12)
        fig = graph_fig(f, (min(m, 0) - 1.6, px + 2.2), (min(0, py) - 3.2, max(0, py) + 2.4), ("x", m), (px, py), ("y = f(x)", (px + 2.0, f(px + 2.0) - 0.75), "end"))
        ans = m + n
        ch, an = mc(r, ans, [-m + n, m + py, m + n + 1, m + n - 1, px + n, m - n, m + (py - b ** e), m + n + 2, m + n - 2])
        prompt = ("그림은 함수 f(x) = log%s (x − m) + n의 그래프이다. 이 그래프의 점근선이 직선 x = %s이고 그래프가 점 A%s 지날 때, 두 상수 m, n에 대하여 m + n의 값은?"
                  % (str(b).translate(SUBD), num(m), jo(pt(px, py), "을")))
        why = "점근선이 x = m이므로 m = %s. 점 A를 대입하면 %s = %s + n = %d + n → n = %s. m + n = %s." % (num(m), num(py), lg(b, b ** e), e, num(n), num(ans))
        topic = "로그함수의 그래프 읽기"
    else:
        # y = b^(x − m) + n : 점근선 y = n, 점 A(m + e, n + b^e)
        while True:
            n = r.choice([-3, -2, -1, 1, 2, 3]); e = r.randint(1, 2); m = r.randint(-2, 3)
            px, py = m + e, n + b ** e
            if px != 0 and py != 0 and m + n != 0 and py > 0 and abs(px) <= 4 and abs(float(b) ** (-m) + n) > 0.45:   # f(0) 이 0 에 너무 가까우면 O 글자와 겹침
                break
        f = lambda x: b ** (x - m) + n
        assert math.isclose(f(px), py, abs_tol=1e-12)
        fig = graph_fig(f, (min(0, px) - 4.2, max(0, px) + 1.8), (min(0, n) - 1.8, py + 2.2), ("y", n), (px, py), ("y = f(x)", (max(0, px) + 1.7, py + 1.3), "end"))
        ans = m + n
        ch, an = mc(r, ans, [-m + n, px + n, m + n + 1, m + n - 1, m + py, m - n, (px + e) + n, m + n + 2, m + n - 2])
        prompt = ("그림은 함수 f(x) = %d^(x − m) + n의 그래프이다. 이 그래프의 점근선이 직선 y = %s이고 그래프가 점 A%s 지날 때, 두 상수 m, n에 대하여 m + n의 값은?"
                  % (b, num(n), jo(pt(px, py), "을")))
        why = "점근선이 y = n이므로 n = %s. 점 A를 대입하면 %d^(%s − m) = %s − (%s) = %d = %d^%d이므로 %s − m = %d, m = %s. m + n = %s." % (
            num(n), b, num(px), num(py), num(n), b ** e, b, e, num(px), e, num(m), num(ans))
        topic = "지수함수의 그래프 읽기"
    return dict(type="mc", prompt=prompt, figure=fig, choices=ch, answer=an, why=why, topic=topic, level="하")


def q3(r):
    b = r.choice([2, 3])
    cands = sorted({F(p, q) for q in (2, 3, 4, 5) for p in range(1, 16) if F(1) <= F(p, q) <= F(3) and F(p, q).denominator > 1})
    while True:
        es = r.sample(cands, 3)
        forms = [r.choice(["root", "sq", "inv"]) for _ in range(3)]
        if len(set(forms)) >= 2:
            break
    def show(e, form):
        if form == "root" and e.denominator in RIDX:
            k, m = e.denominator, e.numerator
            return "%s√{%s}" % (RIDX[k], "%d^%d" % (b, m) if m > 1 else str(b))
        if form == "sq" or form == "root":
            return "%d^(%s)" % (b * b, fs(e / 2))
        return "(%s)^(−%s)" % (fs(F(1, b)), fs(e))
    shown = [show(e, f) for e, f in zip(es, forms)]
    vals = [b ** float(e) for e in es]
    # 표시한 식의 실제 값 검산
    for e, f, v in zip(es, forms, vals):
        if f == "root" and e.denominator in RIDX:
            real = (b ** e.numerator) ** (1 / e.denominator)
        elif f in ("sq", "root"):
            real = (b * b) ** float(e / 2)
        else:
            real = (1 / b) ** (-float(e))
        assert math.isclose(real, v, rel_tol=1e-12)
    order = sorted(range(3), key=lambda i: vals[i])
    names = "ABC"
    key = " < ".join(names[i] for i in order)
    perms = [" < ".join(p) for p in itertools.permutations(names)]
    others = [p for p in perms if p != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4])
    prompt = "세 수 A = %s, B = %s, C = %s의 대소 관계로 옳은 것은?" % tuple(shown)
    return dict(type="mc", prompt=prompt, choices=opts, answer=str(opts.index(key) + 1),
                why="모두 밑이 %d인 거듭제곱으로 바꾸면 지수가 차례로 %s이고, 밑이 1보다 크므로 지수가 클수록 크다: %s." % (b, ", ".join(plain(e) for e in es), key),
                topic="지수함수를 이용한 대소 비교", level="하")


def q4(r):
    while True:
        b = r.choice([F(2), F(1, 2), F(3), F(1, 3)])
        a = r.randint(-2, 3)
        c = r.randint(-4, 4)
        p = r.randint(-2, 2)
        q = p + r.randint(2, 4)
        if not (-2 <= p - a and q - a <= 4):
            continue
        break
    f = lambda x: b ** (x - a) + c
    M_, m_ = max(f(p), f(q)), min(f(p), f(q))
    assert all(m_ <= f(F(x, 4)) <= M_ for x in range(4 * p, 4 * q + 1))
    ans = M_ + m_
    wrong = [M_ - m_, ans - c, ans + 1, F(1) / b ** (p - a) + F(1) / b ** (q - a) + 2 * c, (b ** (p + a) + b ** (q + a)) + 2 * c]
    ch, an = mc(r, ans, wrong)
    bs = str(b) if b.denominator == 1 else "(%s)" % fs(b)
    fx = "%s^(%s)%s" % (bs, sh("x", a), cst(c)) if a else "%s^x%s" % (bs, cst(c))
    prompt = "%s ≤ x ≤ %s에서 함수 y = %s의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값은?" % (num(p), num(q), fx)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="밑이 %s이므로 %s. M = %s, m = %s, M + m = %s." % (fs(b), "증가함수: x = %d에서 최대" % q if b > 1 else "감소함수: x = %d에서 최대" % p, plain(M_), plain(m_), plain(ans)),
                topic="지수함수의 최대·최소", level="하")


def q5(r):
    b = r.choice([2, 3])
    while True:
        i, j = sorted(r.sample(range(0, 5 if b == 2 else 4), 2))
        ask = r.choice(["합", "곱"])
        if ask == "곱" and i == 0:
            continue
        break
    t1, t2 = b ** i, b ** j
    m, n = t1 + t2, t1 * t2
    ans = i + j if ask == "합" else i * j
    # 검산: 실제로 두 근
    for x in (i, j):
        assert (b * b) ** x - m * b ** x + n == 0
    wrong = [i * j if ask == "합" else i + j, n, m, ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong, fmt=str)
    prompt = "방정식 %d^x − %d × %d^x + %d = 0의 두 실근을 α, β라 할 때, α%sβ의 값은?" % (b * b, m, b, n, " + " if ask == "합" else "")
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d^x = t (t > 0)로 놓으면 t^2 − %dt + %d = 0, t = %d 또는 %d → x = %d 또는 %d. 따라서 %d." % (b, m, n, t1, t2, i, j, ans),
                topic="지수방정식", level="중")


def q6(r):
    while True:
        b = r.choice([2, 3])
        c = r.randint(1, 4 if b == 2 else 3)
        a = r.randint(-3, 4)
        bb = r.randint(-3, 4)
        if a == -bb:
            continue
        # (x − a)(x + bb) = b^c
        A1, A0 = bb - a, -a * bb - b ** c
        D = A1 * A1 - 4 * A0
        s = math.isqrt(D) if D >= 0 else -1
        if s < 0 or s * s != D or (-A1 + s) % 2:
            continue
        roots = sorted({(-A1 + s) // 2, (-A1 - s) // 2})
        good = [x for x in roots if x - a > 0 and x + bb > 0]
        if len(roots) != 2 or len(good) != 1:
            continue
        break
    al = good[0]
    other = [x for x in roots if x != al][0]
    assert (al - a) * (al + bb) == b ** c
    ch, an = mc(r, al, [al + other, other, al + 1, al - 1, -al])
    prompt = "방정식 %s + %s = %d의 근을 α라 할 때, α의 값은?" % (lgp(b, a), lgp(b, -bb), c)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="진수 조건 x > %s, x > %s. %s = %d에서 x = %s 또는 x = %s, 진수 조건에 맞는 것은 x = %s." % (num(a), num(-bb), ("x(%s)" % sh("x", -bb) if a == 0 else "x(%s)" % sh("x", a) if bb == 0 else "(%s)(%s)" % (sh("x", a), sh("x", -bb))), b ** c, num(roots[0]), num(roots[1]), num(al)),
                topic="로그방정식과 진수 조건", level="중")


def q7(r):
    while True:
        b = r.choice([2, 3])
        a = r.randint(-3, 4)
        bb = r.randint(-2, 5)
        k = r.choice([1, 2])     # (1/b^k)^(x+bb)
        # (1/b)^(x^2 − a x) ≥ (1/b^k)^(x+bb)  ⇔  x^2 − a x ≤ k(x + bb)
        ok = lambda x: x * x - a * x <= k * (x + bb)
        xs = [x for x in range(-30, 31) if ok(x)]
        if not (3 <= len(xs) <= 10) or ok(-30) or ok(30):
            continue
        break
    ans = len(xs)
    strict = sum(1 for x in range(-30, 31) if x * x - a * x < k * (x + bb))
    nok = sum(1 for x in range(-30, 31) if x * x - a * x <= (x + bb)) if k == 2 else sum(1 for x in range(-30, 31) if x * x - a * x <= 2 * (x + bb))
    # 실제 부등식 검산
    for x in range(-12, 13):
        lhs = F(1, b) ** (x * x - a * x); rhs = F(1, b ** k) ** (x + bb)
        assert (lhs >= rhs) == ok(x)
    ch, an = mc(r, ans, [strict, nok, ans + 1, ans - 1, ans + 2], fmt=str, lo=0)
    e1 = poly([1, -a, 0])
    prompt = "부등식 (%s)^(%s) ≥ (%s)^(%s)의 해 중에서 정수 x의 개수는?" % (fs(F(1, b)), e1, fs(F(1, b ** k)), sh("x", -bb))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="밑을 [[1/%d]]로 맞추면 (%s)^(%s) ≥ (%s)^(%s). 밑이 1보다 작으므로 %s ≤ %s, 정수 %d개." % (b, fs(F(1, b)), e1, fs(F(1, b)), "%d(%s)" % (k, sh("x", -bb)) if k > 1 else sh("x", -bb), e1, "%d(%s)" % (k, sh("x", -bb)) if k > 1 else sh("x", -bb), ans),
                topic="지수부등식", level="중")


def q8(r):
    while True:
        b = r.choice([2, 3])
        a = r.randint(-2, 5)
        bb = r.randint(-1, 8)
        ok = lambda x: x > a and x + bb > 0 and (x - a) ** 2 <= x + bb
        xs = [x for x in range(-40, 41) if ok(x)]
        nodom = [x for x in range(-40, 41) if (x - a) ** 2 <= x + bb]
        if not (2 <= len(xs) <= 9) or len(nodom) == len(xs):
            continue
        break
    # 실수 계산으로 검산
    for x in range(a + 1, a + 15):
        if x + bb > 0:
            assert (math.log(x - a, b) <= math.log(x + bb, b * b) + 1e-12) == ok(x)
    ans = len(xs)
    strict = sum(1 for x in range(-40, 41) if x > a and (x - a) ** 2 < x + bb)
    ch, an = mc(r, ans, [len(nodom), strict, ans + 1, ans - 1, ans + 2], fmt=str, lo=0)
    prompt = "부등식 %s ≤ %s의 해 중에서 정수 x의 개수는?" % (lgp(b, a), lgp(b * b, -bb))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="진수 조건 x > %d. %s = [[1/2]]%s이므로 (%s)^2 ≤ %s. 진수 조건과 함께 정수 %d개." % (a, lgp(b * b, -bb), lgp(b, -bb), sh("x", a), sh("x", -bb), ans),
                topic="로그부등식", level="중")


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def set_choices(r, key):
    """<보기> ㄱㄴㄷ 보기 5개(늘 쓰는 순서)와 정답 번호 — 정답 자리는 덜 쓰인 번호부터"""
    ki = SETS.index(key)
    feas = [t for t in range(5) if t <= ki and 4 - t <= len(SETS) - 1 - ki]
    t = _pick_slot(r, feas)
    opts = r.sample(SETS[:ki], t) + [key] + r.sample(SETS[ki + 1:], 4 - t)
    opts.sort(key=SETS.index)
    assert opts.index(key) == t
    return opts, str(t + 1)


def q9(r):
    """<보기> ㄱㄴㄷ — f(x) = b^(x − p) − c 의 점근선·지나는 사분면·역함수/최대·최소 (2라운드: 사분면 문항을 보기형으로 넓힘)"""
    while True:
        b = r.choice([F(2), F(3), F(1, 2), F(1, 3)])
        p = r.choice([-2, -1, 1, 2]); c = r.choice([1, 2, 3, 4, 5, 6, 8, 9])
        f = lambda x: float(b) ** (x - p) - c
        f0 = b ** (-p) - c                       # f(0) (유리수로 정확히)
        if f0 == 0:
            continue
        # 지나는 사분면: 그래프 위의 점을 촘촘히 찍어 판정(점근선 y = −c < 0, 단조)
        quads = set()
        for i in range(-60000, 60001):
            x = i / 1000
            if x == 0:
                continue
            y = f(x)
            if abs(y) < 1e-12:
                continue
            quads.add((1 if y > 0 else 4) if x > 0 else (2 if y > 0 else 3))
        if b > 1:
            assert quads == {1, 3} | ({2} if f0 > 0 else {4}), (b, p, c, quads)
        else:
            assert quads == {2, 4} | ({1} if f0 > 0 else {3}), (b, p, c, quads)
        miss = [q for q in (1, 2, 3, 4) if q not in quads]
        assert len(miss) == 1
        bs = num(b) if b > 1 else "(%s)" % num(b)
        fx = "%s^(%s) − %d" % (bs, sh("x", p), c)
        g1 = [("그래프의 점근선은 직선 y = −%d이다." % c, True), ("그래프의 점근선은 직선 y = %d이다." % c, False),
              ("치역은 {y | y > −%d}이다." % c, True), ("치역은 {y | y > %d}이다." % c, False)]
        wrongq = r.choice([q for q in quads])
        g2 = [("그래프는 제%d사분면을 지나지 않는다." % miss[0], True), ("그래프는 제%d사분면을 지나지 않는다." % wrongq, False),
              ("그래프는 제%d사분면을 지난다." % wrongq, True), ("그래프는 제%d사분면을 지난다." % miss[0], False)]
        # 닫힌구간 [p, p + 2] 에서 최댓값·최솟값
        va, vb = b ** 0 - c, b ** 2 - c
        mx, mn = max(va, vb), min(va, vb)
        g3 = [("%d ≤ x ≤ %d에서 함수 f(x)의 최댓값은 %s이다." % (p, p + 2, num(mx)), True), ("%d ≤ x ≤ %d에서 함수 f(x)의 최댓값은 %s이다." % (p, p + 2, num(mn)), False),
              ("%d ≤ x ≤ %d에서 함수 f(x)의 최솟값은 %s이다." % (p, p + 2, num(mn)), True), ("%d ≤ x ≤ %d에서 함수 f(x)의 최솟값은 %s이다." % (p, p + 2, num(mx)), False)]
        xs = [p + 2 * i / 400 for i in range(401)]
        assert math.isclose(max(f(x) for x in xs), float(mx)) and math.isclose(min(f(x) for x in xs), float(mn)) and mx != mn
        pick = [r.choice(g1), r.choice(g2), r.choice(g3)]
        key = ", ".join(nm for nm, (_, t) in zip("ㄱㄴㄷ", pick) if t)
        if key:
            break
    ch, an = set_choices(r, key)
    lines = ["%s. %s" % (nm, st.replace("%d ≤ x" % p, "%s ≤ x" % num(p))) for nm, (st, _) in zip("ㄱㄴㄷ", pick)]
    tf = " ".join("%s %s" % (nm, "참" if t else "거짓") for nm, (_, t) in zip("ㄱㄴㄷ", pick))
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 <보기>에서 옳은 것만을 있는 대로 고른 것은?" % fx,
                box={"title": "보기", "lines": lines}, choices=ch, answer=an,
                why="점근선 y = −%d, 치역 y > −%d. 밑이 %s이므로 %s함수이고 f(0) = %s %s 0이므로 제%d사분면을 지나지 않는다. %s ≤ x ≤ %d에서 최댓값 %s, 최솟값 %s. → %s" % (
                    c, c, num(b), "증가" if b > 1 else "감소", num(f0), ">" if f0 > 0 else "<", miss[0], num(p), p + 2, num(mx), num(mn), tf),
                topic="지수함수의 그래프와 성질(보기)", level="중상")


def q10(r):
    while True:
        b = r.choice([2, 3])
        k = r.randint(2, 6)
        p = r.randint(-3, 0)
        q = r.randint(2, 4 if b == 2 else 3)
        c = r.randint(-3, 5)
        v = F(k, 2)
        if not (p < v < q):
            continue
        break
    g = lambda t: t * t - k * t + c
    Mx = max(g(p), g(q)); mn = g(v)
    for tt in range(8 * p, 8 * q + 1):
        assert mn <= g(F(tt, 8)) <= Mx
    ans = Mx + mn
    ch, an = mc(r, ans, [Mx - mn, g(p) + g(q), Mx + g(k), Mx + g(F(k, 4)), ans + 1])
    lo = fs(F(1, b ** -p)) if p < 0 else str(b ** p)
    prompt = "%s ≤ x ≤ %d에서 함수 y = (%s)^2 − %s%s의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값은?" % (lo, b ** q, lg(b, "x"), lg(b, "x^%d" % k), cst(c))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s = t로 놓으면 %d ≤ t ≤ %d이고 y = t^2 − %dt%s. t = %s에서 최소 %s, t = %d에서 최대 %s. M + m = %s." % (
                    lg(b, "x"), p, q, k, cst(c), plain(v), plain(mn), p if g(p) >= g(q) else q, plain(Mx), plain(ans)),
                topic="로그함수의 최대·최소(치환)", level="상")


def q11(r):
    while True:
        t1 = r.choice([2, 3, 4, 5, 6, 8, 10])
        i = r.choice([1, 2, 3])
        j = r.choice([x for x in range(2, 8) if x != i])
        ans = F(t1 * j, i)
        if ans.denominator != 1 or ans > 60:
            continue
        break
    T = F(t1, i)
    assert math.isclose(2 ** (-float(ans) / float(T)), 1 / 2 ** j)
    ch, an = mc(r, ans, [F(t1 * i, j), F(t1 * 2 ** j, 2 ** i), t1 * (j - i), ans + t1, F(t1 * (j + 1), i)], lo=0)
    prompt = ("어떤 물질은 시간이 지남에 따라 그 양이 줄어든다. 처음 양을 A₀, t시간 후의 양을 A(t)라 하면 A(t) = A₀ × 2^(−[[t/h]]) (h는 양의 상수)가 성립한다. "
              "이 물질이 %d시간 후 처음 양의 %s이 되었을 때, 처음 양의 %s이 되는 것은 몇 시간 후인가?") % (t1, fs(F(1, 2 ** i)), fs(F(1, 2 ** j)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="2^(−%d/h) = 2^(−%d)에서 h = %s. 2^(−t/h) = 2^(−%d)에서 t = %d × %s = %s(시간)." % (t1, i, plain(T), j, j, plain(T), plain(ans)),
                topic="지수함수의 활용(실생활 모델)", level="상")


def q12(r):
    incl = r.choice([True, False])
    cfg = [(2, 1, 3), (2, 1, 4), (2, 2, 4), (2, 2, 5), (2, 1, 5), (2, 3, 5), (3, 1, 3), (3, 1, 4), (3, 2, 4), (4, 1, 3)]
    if incl:
        cfg += [(2, 1, 2), (2, 2, 3), (2, 3, 4), (3, 1, 2), (3, 2, 3), (3, 3, 4), (4, 1, 2), (4, 2, 3)]
    b, a, c = r.choice(cfg)
    assert incl or c >= a + 2   # 내부만 셀 때는 x = a + 1, …, c − 1 인 정수가 있어야 한다
    def lo_ok(x, y):   # y ≥ log_b x  ⇔ b^y ≥ x
        return b ** y >= x if y >= 0 else False if x >= 1 else True
    cnt = 0; alt = 0
    for x in range(a, c + 1):
        for y in range(-5, b ** c + 2):
            on = (y == b ** x) or (b ** y == x if y >= 0 else False)
            inside = y <= b ** x and (y >= 0 and b ** y >= x)
            if incl:
                if inside:
                    cnt += 1
            else:
                if inside and not on and a < x < c:
                    cnt += 1
    # 다른 방법(식으로)
    def lgceil(x):
        e = 0
        while b ** e < x:
            e += 1
        return e
    if incl:
        f2 = sum(b ** x - lgceil(x) + 1 for x in range(a, c + 1))
    else:
        f2 = 0
        for x in range(a + 1, c):
            lo = lgceil(x) + (1 if b ** lgceil(x) == x else 0)
            f2 += (b ** x - 1) - lo + 1
    assert f2 == cnt, (f2, cnt)
    ans = cnt
    tot_incl = sum(b ** x - lgceil(x) + 1 for x in range(a, c + 1))
    tot_excl = 0
    for x in range(a + 1, c):
        lo = lgceil(x) + (1 if b ** lgceil(x) == x else 0)
        tot_excl += (b ** x - 1) - lo + 1
    wrong = [tot_excl if incl else tot_incl, sum(b ** x - lgceil(x) for x in range(a, c + 1)), ans + 1, ans - 1, ans + 2]
    ch, an = mc(r, ans, wrong, fmt=str, lo=0)
    prompt = "두 곡선 y = %d^x, y = %s와 두 직선 x = %d, x = %s 둘러싸인 부분의 %s에 있는 점 중에서 x좌표와 y좌표가 모두 정수인 점의 개수는?" % (
        b, lg(b, "x"), a, jo(c, "으로"), "내부 또는 경계" if incl else "내부(경계 제외)")
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why=("x = %s일 때 %s ≤ y ≤ %d^x인 정수 y를 차례로 세면 모두 %d개." % (", ".join(map(str, range(a, c + 1))), lg(b, "x"), b, ans)) if incl else
                    ("x = %s일 때 %s < y < %d^x인 정수 y를 차례로 세면 모두 %d개." % (", ".join(map(str, range(a + 1, c))), lg(b, "x"), b, ans)),
                topic="지수·로그함수의 그래프와 격자점(모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        b = r.choice([2, 3])
        k = r.randint(2, 6 if b == 2 else 4)
        c = r.randint(-6, 4)
        if k * k - 4 * c <= 0 or c == 0:
            continue
        break
    ans = b ** k
    t1 = (k + math.sqrt(k * k - 4 * c)) / 2; t2 = (k - math.sqrt(k * k - 4 * c)) / 2
    assert math.isclose(b ** t1 * b ** t2, ans)
    prompt = "방정식 (%s)^2 − %s%s = 0의 두 근을 α, β라 할 때, αβ의 값을 구하시오." % (lg(b, "x"), lg(b, "x^%d" % k), cst(c))
    return dict(type="short", prompt=prompt, answer=str(ans), accept=[str(ans)],
                why="%s = t로 놓으면 t^2 − %dt%s = 0 (판별식 > 0). 두 근의 합 %s + %s = %d → %s = %d → αβ = %d." % (lg(b, "x"), k, cst(c), lg(b, "α"), lg(b, "β"), k, lg(b, "αβ"), k, ans),
                topic="로그방정식(치환)과 근과 계수의 관계", level="중")


def s14(r):
    while True:
        b = r.choice([2, 3])
        a = r.randint(-2, 2)
        c = r.randint(-5, 5)
        v1, v2 = r.sample(range(-1, 3), 2)
        if v1 + a < 0 or v2 + a < 0:
            continue
        u1, u2 = b ** (v1 + a) + c, b ** (v2 + a) + c
        sols = [(aa, cc) for aa in range(-8, 9) for cc in range(-30, 31) if F(b) ** (v1 + aa) + cc == u1 and F(b) ** (v2 + aa) + cc == u2]
        if sols != [(a, c)]:
            continue
        break
    ans = a + c
    d = u1 - u2
    prompt = "함수 f(x) = %d^(x + a) + b의 역함수의 그래프가 두 점 %s, %s 지날 때, 상수 a, b에 대하여 a + b의 값을 구하시오. (풀이 과정을 쓰시오.)" % (b, pt(u1, v1), jo(pt(u2, v2), "을"))
    model = ("역함수의 그래프가 점 (p, q)를 지나면 f(q) = p이므로 f(%d) = %d, f(%d) = %d. 즉 %d^(%d + a) + b = %d, %d^(%d + a) + b = %d. "
             "두 식을 빼면 %d^a(%d^%d − %d^%d) = %d이므로 %d^a = %s, a = %d. 대입하면 b = %d. 따라서 a + b = %d.") % (
        v1, u1, v2, u2, b, v1, u1, b, v2, u2, b, b, v1, b, v2, d, b, plain(F(b) ** a), a, c, ans)
    return dict(type="essay", prompt=prompt, answer=str(ans), h=48, model=model,
                keyPoints=["f(%d) = %d, f(%d) = %d" % (v1, u1, v2, u2), "a = %d" % a, "b = %d" % c, "a + b = %d" % ans],
                rubric=[{"text": "역함수의 성질로 두 식 f(%d) = %d, f(%d) = %d 세움" % (v1, u1, v2, u2), "points": 3},
                        {"text": "두 식을 연립하여 a의 값을 구함 (a = %d)" % a, "points": 2}, {"text": "b의 값을 구함 (b = %d)" % c, "points": 2}, {"text": "a + b = %d" % ans, "points": 1}],
                topic="지수함수와 로그함수의 역함수 관계", level="중상")


_DECK15 = [(b, i, j, ask) for b in (2, 3) for i in range(0, 6 if b == 2 else 4) for j in range(i + 1, 6 if b == 2 else 4) for ask in ("차", "제곱합") if (i, j) != (0, 1)]
random.Random("s-expfn-deck15").shuffle(_DECK15)
def s15(r):
    b, i, j, ask = _DECK15.pop()
    m = b ** i + b ** j
    k = b ** (i + j)
    up = F(m * m, 4)
    assert 0 < k < up
    # (1) 검산: 여러 k에서 실근 개수
    def nroots(kk):
        D = m * m - 4 * kk
        if D <= 0:
            return 1 if D == 0 and m > 0 else 0
        t1 = (m + math.sqrt(D)) / 2; t2 = (m - math.sqrt(D)) / 2
        return (t1 > 0) + (t2 > 0)
    for kk in [F(x, 4) for x in range(-8, int(up * 4) + 8)]:
        assert (nroots(kk) == 2) == (0 < kk < up), kk
    prompt = ("x에 대한 방정식 %d^x − %d × %d^x + k = 0에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 이 방정식이 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위를 구하시오.\n(2) k = %d일 때, 두 실근 α, β에 대하여 %s의 값을 구하시오.") % (b * b, m, b, k, "|α − β|" if ask == "차" else "α^2 + β^2")
    res = j - i if ask == "차" else i * i + j * j
    resname = "|α − β|" if ask == "차" else "α^2 + β^2"
    ans = "(1) 0 < k < %s (2) %d" % (plain(up), res)
    model = ("(1) %d^x = t (t > 0)로 놓으면 t^2 − %dt + k = 0이 서로 다른 두 양의 실근을 가져야 한다. 판별식 %d − 4k > 0, 두 근의 합 %d > 0, 두 근의 곱 k > 0이므로 0 < k < %s. "
             "(2) t^2 − %dt + %d = 0에서 t = %d 또는 %d이므로 x = %d 또는 %d. %s = %d.") % (b, m, m * m, m, plain(up), m, k, b ** i, b ** j, i, j, resname, res)
    return dict(type="essay", prompt=prompt, answer=ans, h=60, model=model,
                keyPoints=["t = %d^x > 0 치환" % b, "판별식·합·곱 조건", "0 < k < %s" % plain(up), "(2) %d" % res],
                rubric=[{"text": "(1) %d^x = t (t > 0)로 치환하여 서로 다른 두 양의 실근 조건으로 바꿈" % b, "points": 2},
                        {"text": "(1) 판별식 > 0, 두 근의 합 > 0, 곱 > 0 을 세움", "points": 2},
                        {"text": "(1) 0 < k < %s" % plain(up), "points": 2},
                        {"text": "(2) t = %d, %d에서 두 실근을 구함 (x = %d, %d)" % (b ** i, b ** j, i, j), "points": 3},
                        {"text": "(2) %s = %d" % (resname, res), "points": 1}],
                topic="지수방정식의 실근 조건", level="상")


CFG = [(2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 1), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (5, 1), (5, 2), (6, 1), (6, 2), (7, 1)]


_DECK16 = [(cfg, g) for cfg in CFG for g in ("AB", "k")]
random.Random("s-expfn-deck16").shuffle(_DECK16)


def s16(r):
    (b, p), given = _DECK16.pop()
    m = b ** p - p
    k = p + b ** p
    area = F(b ** (2 * p) - p * p, 2)
    # p>0에서 b^p − p = m 의 해가 하나뿐인지 수치 확인
    f = lambda x: b ** x - x - m
    xs = [i / 1000 for i in range(1, 12000)]
    roots = sum(1 for u, v in zip(xs, xs[1:]) if f(u) == 0 or f(u) * f(v) < 0)
    assert roots == 1 and abs(f(p)) < 1e-9
    # 좌표로 다시 계산
    A = (p, b ** p); B = (b ** p, p)
    assert A[0] + A[1] == k and B[0] + B[1] == k
    assert (A[0] - B[0]) ** 2 + (A[1] - B[1]) ** 2 == 2 * m * m
    assert F(abs(A[0] * B[1] - A[1] * B[0]), 2) == area
    head = ("두 곡선 y = %d^x, y = %s가 직선 y = −x + k와 제1사분면에서 만나는 점을 각각 A, B라 하자. 다음 물음에 답하시오. (단, O는 원점이다.) (풀이 과정을 쓰시오.)\n"
            "(1) 점 A의 x좌표를 a라 할 때, 점 B의 좌표를 a를 써서 나타내고 그 까닭을 쓰시오.\n") % (b, lg(b, "x"))
    sym = ("(1) y = %d^x와 y = %s는 서로 역함수이므로 두 그래프는 직선 y = x에 대하여 대칭이고, 직선 y = −x + k도 y = x에 대하여 대칭이다. "
           "따라서 A(a, %d^a)의 대칭점 B(%d^a, a)가 교점이다. ") % (b, lg(b, "x"), b, b)
    r1 = [{"text": "(1) 두 곡선이 역함수 관계라 y = x에 대하여 대칭이고 직선도 대칭임을 씀", "points": 3}, {"text": "(1) B(%d^a, a)" % b, "points": 2}]
    if given == "AB":
        prompt = head + "(2) 선분 AB의 길이가 %d√{2}일 때, k의 값과 삼각형 OAB의 넓이를 구하시오." % m
        ans = "(1) B(%d^a, a) (2) k = %d, 넓이 %s" % (b, k, plain(area))
        model = sym + ("(2) AB = √{2}(%d^a − a) = %d√{2}에서 %d^a − a = %d. a > 0에서 이 식을 만족시키는 a는 %d 하나뿐이다. A(%d, %d), B(%d, %d)이므로 k = %d. "
                       "넓이 = [[1/2]]|%d × %d − %d × %d| = %s.") % (b, m, b, m, p, p, b ** p, b ** p, p, k, p, p, b ** p, b ** p, plain(area))
        rub = r1 + [{"text": "(2) AB = √{2}(%d^a − a)로 나타내어 a의 값을 구함 (a = %d)" % (b, p), "points": 3},
                    {"text": "(2) k = %d" % k, "points": 3}, {"text": "(2) 삼각형 OAB의 넓이 %s" % plain(area), "points": 3}]
        kp = ["역함수 → y = x 대칭", "B(%d^a, a)" % b, "a = %d" % p, "k = %d" % k, "넓이 %s" % plain(area)]
    else:
        prompt = head + "(2) k = %d일 때, 선분 AB의 길이와 삼각형 OAB의 넓이를 구하시오." % k
        ans = "(1) B(%d^a, a) (2) AB = %d√2, 넓이 %s" % (b, m, plain(area))
        model = sym + ("(2) 점 A가 직선 위에 있으므로 a + %d^a = %d. 왼쪽은 a에 대한 증가함수이므로 a = %d 하나뿐이다. A(%d, %d), B(%d, %d)이므로 AB = √{2}(%d − %d) = %d√{2}. "
                       "넓이 = [[1/2]]|%d × %d − %d × %d| = %s.") % (b, k, p, p, b ** p, b ** p, p, b ** p, p, m, p, p, b ** p, b ** p, plain(area))
        rub = r1 + [{"text": "(2) a + %d^a = %d에서 a의 값을 구함 (a = %d)" % (b, k, p), "points": 3},
                    {"text": "(2) AB = %d√{2}" % m, "points": 3}, {"text": "(2) 삼각형 OAB의 넓이 %s" % plain(area), "points": 3}]
        kp = ["역함수 → y = x 대칭", "B(%d^a, a)" % b, "a = %d" % p, "AB = %d√2" % m, "넓이 %s" % plain(area)]
    return dict(type="essay", prompt=prompt, answer=ans, h=72, model=model, keyPoints=kp, rubric=rub,
                topic="지수함수와 로그함수의 대칭(모의고사 변형)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
