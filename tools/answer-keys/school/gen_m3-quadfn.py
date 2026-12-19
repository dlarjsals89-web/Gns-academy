#!/usr/bin/env python3
"""중3-04 이차함수 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 10).
교육과정(중3, 2022 개정): 이차함수의 뜻, y = a(x − p)^2 + q 의 그래프와 성질, 평행이동, y = ax^2 + bx + c 의 그래프, 이차함수의 최댓값·최솟값.
[12/20] 2022 개정에서 최댓값·최솟값이 중3으로 내려와 5번(꼭짓점으로 최댓값·최솟값)·12번(활용)에 넣었다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다(common.mc 는 한쪽 후보가 모자라면 정답을 가운데로 당긴다).
    앞의 후보(학생 실수 유형)가 먼저 쓰이고 모자랄 때만 쓰인다. 정답이 양수면 0 이하 값은 보태지 않는다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        if isinstance(ans, int) and F(step).denominator != 1:
            step = 1
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)


META = dict(unit="m3-quadfn", tag="중3-04", title="이차함수", grade="중3")


# ---------------------------------------------------------------- 도우미
def trim(a):
    a = [F(x) for x in a]
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def pm(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def pa(a, b, s=1):
    n = max(len(a), len(b))
    a, b = list(a) + [0] * (n - len(a)), list(b) + [0] * (n - len(b))
    return trim([F(x) + s * F(y) for x, y in zip(a, b)])


def pf(a, v="x"):
    a = trim(a)
    out = ""
    for i in range(len(a) - 1, -1, -1):
        c = a[i]
        if c == 0:
            continue
        m = "" if i == 0 else v if i == 1 else "%s^%d" % (v, i)
        t = (fs(abs(c)) if abs(c) != 1 or not m else "") + m
        out = (("−" if c < 0 else "") + t) if not out else out + (" − " if c < 0 else " + ") + t
    return out or "0"


def cf(a):
    """계수 a 표기 (1 → '', −1 → '−')"""
    a = F(a)
    return "" if a == 1 else "−" if a == -1 else ("−" + fs(-a) if a < 0 else fs(a))


def vform(a, p, q):
    """y = a(x − p)^2 + q"""
    inner = "x" if p == 0 else "(x %s %s)" % ("−" if p > 0 else "+", fs(abs(p)))
    s = "y = %s%s^2" % (cf(a), inner)
    if q:
        s += (" + " if q > 0 else " − ") + fs(abs(q))
    return s


def gform(a, b, c):
    return "y = " + pf([c, b, a])


def mcs(r, ans, wrongs):
    opts = [ans]
    for w in wrongs:
        if len(opts) == 5:
            break
        if w not in opts:
            opts.append(w)
    assert len(opts) == 5, (ans, wrongs)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def nz(lo, hi, r, ex=()):
    while True:
        v = r.randint(lo, hi)
        if v != 0 and v not in ex:
            return v


def pt(x, y):
    return "(%s, %s)" % (fs(x), fs(y))


def graph(f, xr, yr, pts=(), W=210, H=170, ticks=()):
    """좌표축 + 포물선. pts = [(x, y, 글자, dx, dy)]. 축척은 x, y 따로(학교 시험지 그림처럼)"""
    (x0, x1), (y0, y1) = xr, yr
    m = 16
    sx, sy = (W - 2 * m) / (x1 - x0), (H - 2 * m) / (y1 - y0)
    X = lambda x: m + (x - x0) * sx
    Y = lambda y: H - m - (y - y0) * sy
    b = ['<g stroke="#000" stroke-width="1">',
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(x0), Y(0), X(x1), Y(0)),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(0), Y(y0), X(0), Y(y1)),
         '<path d="M %.1f %.1f l -6 -3 l 0 6 z M %.1f %.1f l -3 6 l 6 0 z" fill="#000"/>' % (X(x1), Y(0), X(0), Y(y1)), '</g>',
         '<text x="%.1f" y="%.1f">x</text><text x="%.1f" y="%.1f">y</text><text x="%.1f" y="%.1f">O</text>' % (X(x1) - 4, Y(0) + 13, X(0) + 5, Y(y1) + 8, X(0) - 11, Y(0) + 12)]
    seg, path = [], []
    n = 240
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = f(x)
        if y0 - 0.02 * (y1 - y0) <= y <= y1:
            seg.append("%.1f,%.1f" % (X(x), Y(y)))
        else:
            if len(seg) > 1:
                path.append(seg)
            seg = []
    if len(seg) > 1:
        path.append(seg)
    for s in path:
        b.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="1.5"/>' % " ".join(s))
    for x, y, t, dx, dy, *an in pts:      # an: 글자 맞춤(start/middle/end) — 생략하면 start
        b.append('<circle cx="%.1f" cy="%.1f" r="2.3"/>' % (X(x), Y(y)))
        if t:
            b.append('<text x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (X(x) + dx, Y(y) + dy, an[0] if an else "start", t.replace("-", "−")))
    for tx, lab in ticks:
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/><text x="%.1f" y="%.1f" text-anchor="middle">%s</text>'
                 % (X(tx), Y(0) - 3, X(tx), Y(0) + 3, X(tx), Y(0) + 13, lab))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>' % (W, H, W, H, "".join(b))


def dashed(svg_s, *lines):
    return svg_s


def lab_yint(c, slope, t):
    """y축 위의 점 (0, c) 글자 자리: x축에서 먼 쪽(위/아래), 곡선이 지나가지 않는 쪽(왼/오른)"""
    above = c > 0
    left = (slope > 0) == above
    return (0, c, t, -6 if left else 6, -5 if above else 13, "end" if left else "start")


def lab_vertex(a, p, q, t):
    """꼭짓점 글자 자리: 포물선 바깥쪽(아래로 볼록이면 아래), y축에서 멀어지는 쪽으로"""
    if p == 0:
        return (p, q, t, 6, 13 if a > 0 else -5, "start")
    return (p, q, t, -6 if p > 0 else 6, 13 if a > 0 else -5, "start" if p > 0 else "end")


# ---------------------------------------------------------------- 선택형
def q1(r):
    def mk(yes):
        while True:
            a, b, c = nz(-3, 3, r), nz(-5, 5, r), nz(-6, 6, r)
            t = r.choice(["cancel", "xx", "lin", "frac", "keep", "prod"]) if not yes else r.choice(["keep", "prod", "sq"])
            if t == "cancel":
                e = pa(pm([b, 1], [b, 1]), [0, 0, 1], -1); s = "y = (x %s %d)^2 − x^2" % ("+" if b > 0 else "−", abs(b))
            elif t == "xx":
                e = pa(pm([0, a], [b, 1]), [c, 0, a], -1); s = "y = %sx(x %s %d) − %s" % (cf(a), "+" if b > 0 else "−", abs(b), "(" + pf([c, 0, a]) + ")")
            elif t == "lin":
                e = [c, b]; s = "y = " + pf(e)
            elif t == "frac":
                return "y = [[%d/x^2]]" % abs(c), False
            elif t == "keep":
                e = [c, b, a]; s = "y = " + pf(e)
            elif t == "prod":
                e = pm([b, 1], [c, a]); s = "y = (x %s %d)(%s)" % ("+" if b > 0 else "−", abs(b), pf([c, a]))
            else:
                e = pa(pm([b, 1], [b, 1]), [0, 0, 2], -1); s = "y = (x %s %d)^2 − 2x^2" % ("+" if b > 0 else "−", abs(b))
            if (len(trim(e)) - 1 == 2) == yes:
                return s, yes
    ans = mk(True)[0]
    wr = []
    while len(wr) < 6:
        w = mk(False)[0]
        if w not in wr:
            wr.append(w)
    ch, a = mcs(r, ans, wr)
    return dict(type="mc", prompt="다음 중 y가 x에 대한 이차함수인 것은?", choices=ch, answer=a,
                why="식을 정리했을 때 y = (x에 대한 이차식) 꼴: %s" % ans, topic="이차함수의 뜻", level="하")


def q2(r):
    a = r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)]); p = nz(-4, 4, r); q = nz(-6, 6, r)
    yint = a * p * p + q
    up = a > 0
    T = [("꼭짓점의 좌표는 %s이다." % pt(p, q), "꼭짓점의 좌표는 %s이다." % pt(-p, q)),
         ("축의 방정식은 x = %d이다." % p, "축의 방정식은 x = %d이다." % (-p)),
         ("%s로 볼록한 포물선이다." % ("아래" if up else "위"), "%s로 볼록한 포물선이다." % ("위" if up else "아래")),
         ("y축과 만나는 점의 y좌표는 %s이다." % fs(yint), "y축과 만나는 점의 y좌표는 %s이다." % fs(yint + (1 if yint != -1 else 2))),
         ("x > %d일 때, x의 값이 증가하면 y의 값은 %s한다." % (p, "증가" if up else "감소"), "x > %d일 때, x의 값이 증가하면 y의 값은 %s한다." % (p, "감소" if up else "증가")),
         ("y = %sx^2의 그래프를 평행이동한 것이다." % cf(a), "y = %sx^2의 그래프를 평행이동한 것이다." % cf(-a))]
    # 참·거짓 판정을 수로 다시 확인
    f = lambda x: a * (x - p) ** 2 + q
    assert f(p) == q and f(0) == yint and (f(p + 2) > f(p + 1)) == up and f(p + 3) == f(p - 3)
    pick = r.sample(T, 5)
    bad = r.randrange(5)
    ch = [s[1] if i == bad else s[0] for i, s in enumerate(pick)]
    return dict(type="mc", prompt="이차함수 %s의 그래프에 대한 설명으로 옳지 않은 것은?" % vform(a, p, q), choices=ch, answer=str(bad + 1),
                why="꼭짓점 %s, 축 x = %d, %s로 볼록, y절편 %s." % (pt(p, q), p, "아래" if up else "위", fs(yint)), topic="y = a(x − p)² + q의 그래프", level="하")


def q3(r):
    a = r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)]); p, q = nz(-4, 4, r), nz(-5, 5, r)
    m = nz(-4, 4, r, (p,))
    k = a * (m - p) ** 2 + q
    if k.denominator != 1:
        m = p + 2 if (p + 2) != 0 else p - 2
        k = a * (m - p) ** 2 + q
    wr = [a * (m + p) ** 2 + q, a * (m - p) ** 2 - q, a * m * m + q, a * (m - q) ** 2 + p, k + 1, k - 1]
    ch, an = mc(r, k, wr)
    return dict(type="mc", prompt="이차함수 y = %sx^2의 그래프를 x축의 방향으로 %d만큼, y축의 방향으로 %d만큼 평행이동한 그래프가 점 (%d, k)를 지날 때, k의 값은?" % (cf(a), p, q, m),
                choices=ch, answer=an, why="%s에 x = %d를 대입하면 k = %s." % (vform(a, p, q), m, fs(k)), topic="이차함수의 평행이동", level="하")


def q4(r):
    a = r.choice([1, -1, 2, -2, 3]); p, q = nz(-4, 4, r), r.randint(-7, 7)
    b, c = -2 * a * p, a * p * p + q
    assert -F(b, 2 * a) == p and a * p * p + b * p + c == q
    ans = p + q
    ch, an = mc(r, ans, [-p + q, p - q, p + c, -p + c, ans + 1, ans - 1])
    return dict(type="mc", prompt="이차함수 %s의 그래프의 꼭짓점의 좌표가 (p, q)일 때, p + q의 값은?" % gform(a, b, c), choices=ch, answer=an,
                why="%s = %s이므로 꼭짓점 %s." % (gform(a, b, c), vform(a, p, q).replace("y = ", ""), pt(p, q)), topic="y = ax² + bx + c의 꼭짓점", level="중")


def q5(r):
    """[12/20 교체: 2022 개정 중3에 이차함수의 최댓값·최솟값이 내려옴] 5번(폭 비교 중복) → 꼭짓점으로 최댓값·최솟값"""
    a = r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)])
    while True:
        p, q = nz(-4, 4, r), nz(-8, 8, r)
        b, c = -2 * a * p, a * p * p + q
        if F(b).denominator == 1 and F(c).denominator == 1:
            break
    f = lambda x: a * x * x + b * x + c
    # 전수 확인: 정수 x 에서 꼭짓점 값이 최솟값(최댓값)
    vals = [f(F(x, 2)) for x in range(-40, 41)]
    assert (min(vals) if a > 0 else max(vals)) == q
    word = "최솟값" if a > 0 else "최댓값"
    kind = r.choice(["값", "합"])
    if kind == "값":
        ans = q
        pr = "이차함수 %s의 %s은?" % (gform(a, b, c), word)
        wrong = [-q, c, p, f(-p), q + 1, q - 1]
        why = "%s = %s이므로 x = %s일 때 %s %s." % (gform(a, b, c), vform(a, p, q).replace("y = ", ""), fs(p), word, fs(q))
    else:
        ans = p + q
        pr = "이차함수 %s는 x = m에서 %s M을 가진다. m + M의 값은?" % (gform(a, b, c), word)
        wrong = [-p + q, p - q, p + c, -p + c, ans + 1, ans - 1]
        why = "%s = %s이므로 x = %s일 때 %s %s. m + M = %s." % (gform(a, b, c), vform(a, p, q).replace("y = ", ""), fs(p), word, fs(q), fs(ans))
    ch, an = mc(r, ans, [w for w in wrong if w != ans])
    return dict(type="mc", prompt=pr, choices=ch, answer=an, why=why, topic="이차함수의 최댓값과 최솟값", level="중")


def q6(r):
    p, c = nz(-4, 4, r), nz(-6, 6, r)
    a = -2 * p
    yv = c - p * p
    ask = r.choice(["vy", "ab", "val"])
    if ask == "vy":
        ans, txt = yv, "이 그래프의 꼭짓점의 y좌표는?"
        wr = [c + p * p, c - p, -yv, yv + 1, yv - 1]
    elif ask == "ab":
        ans, txt = a + c, "상수 a, b에 대하여 a + b의 값은?"
        wr = [-a + c, a - c, 2 * p + c, ans + 1, ans - 1]
    else:
        t = nz(-3, 5, r, (p,))
        ans, txt = t * t + a * t + c, "x = %d일 때 y의 값은?" % t
        wr = [t * t - a * t + c, ans + 2, ans - 2, t * t + c, ans + 1]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="이차함수 y = x^2 + ax + b의 그래프의 축의 방정식이 x = %d이고, 그래프가 점 (0, %d)를 지난다. %s" % (p, c, txt),
                choices=ch, answer=an, why="축 x = %d에서 a = %d, 점 (0, %d)에서 b = %d. %s = %s." % (p, a, c, c, gform(1, a, c), vform(1, p, yv).replace("y = ", "")),
                topic="축과 지나는 점", level="중")


def q7(r):
    while True:
        a = r.choice([1, -1, 2, -2, F(1, 2), F(-1, 2)]); p, q = nz(-3, 3, r), nz(-5, 5, r)
        c = a * p * p + q
        if not (c.denominator == 1 and 2 <= abs(c) <= 9):      # (0, c) 글자가 x축에 붙지 않게 |c| ≥ 2
            continue
        if (a > 0) != (q > 0) or (abs(q) >= 3 and r.random() < 0.3):   # 꼭짓점 글자가 x축과 겹치지 않게
            break
    f = lambda x: float(a) * (x - p) ** 2 + float(q)
    ys = [0, float(q), float(c)]
    lo, hi = min(ys + [f(p - 3), f(p + 3)]), max(ys + [f(p - 3), f(p + 3)])
    lo, hi = max(lo, min(ys) - 3), min(hi, max(ys) + 3)
    xr = (min(0, p) - 3.2, max(0, p) + 3.2)
    span = hi - lo
    fig = graph(f, xr, (lo - 0.14 * span - 0.5, hi + 0.3 * span + 0.5), pts=[lab_vertex(a, p, q, "(%d, %d)" % (p, q)), lab_yint(c, -2 * a * p, "(0, %d)" % c)])
    ans = a + p + q
    ch, an = mc(r, ans, [-a + p + q, a - p + q, a + p - q, ans + 1, ans - 1, 2 * a + p + q])
    return dict(type="mc", prompt="그림은 이차함수 y = a(x − p)^2 + q의 그래프이다. 상수 a, p, q에 대하여 a + p + q의 값은? (단, 그림의 두 점은 꼭짓점과 y축과 만나는 점이다.)",
                figure=fig, choices=ch, answer=an,
                why="꼭짓점 (%d, %d)이므로 p = %d, q = %d. 점 (0, %d)를 대입하면 %d = %sa %s %d, a = %s." % (p, q, p, q, c, c, p * p, "+" if q > 0 else "−", abs(q), plain(a)),
                topic="그래프에서 식 구하기", level="중")


def q8(r):
    while True:
        a, b, c = nz(-2, 2, r), nz(-6, 6, r), nz(-6, 6, r)
        f = lambda x: a * x * x + b * x + c
        p = F(-b, 2 * a); q = f(p)
        if abs(p) < 1 or abs(p) > 3 or abs(q) > 9 or q == 0:      # 축이 y축에서 뚜렷이 떨어져야 b의 부호를 읽을 수 있다
            continue
        if abs(f(1)) < 2 or abs(f(-1)) < 2:
            continue
        # 그림에서 부호를 읽을 수 있어야 한다: y절편·x = ±1에서의 높이가 x축에서 12px 이상 떨어지게
        xs = [float(p) - 3.3, float(p) + 3.3]
        xr = (min(xs[0], -1.6), max(xs[1], 1.6))
        ys = [f(x) for x in [xr[0] + i * (xr[1] - xr[0]) / 50 for i in range(51)]] + [0]
        lo, hi = max(min(ys), min(float(q), float(c), 0) - 5), min(max(ys), max(float(q), float(c), 0) + 5)
        px = 138 / (hi - lo + 1)
        if min(abs(c), abs(f(1)), abs(f(-1))) * px < 12:
            continue
        D_ = b * b - 4 * a * c
        if D_ >= 0 and any(abs((-b + sg * math.sqrt(D_)) / (2 * a) - t0) < 0.45 for sg in (1, -1) for t0 in (-1, 0, 1)):
            continue      # 곡선이 눈금 글자(−1, O, 1)를 덮지 않게
        break
    sgn = lambda v: v > 0
    facts = {"a": a, "b": b, "c": c, "ab": a * b, "bc": b * c, "ac": a * c, "abc": a * b * c, "a + b + c": f(1), "a − b + c": f(-1)}
    T, Fl = [], []
    for k, v in facts.items():
        T.append("%s %s 0" % (k, ">" if v > 0 else "<"))
        Fl.append("%s %s 0" % (k, "<" if v > 0 else ">"))
    ans = r.choice(T)
    i0 = T.index(ans)
    ch, an = mcs(r, ans, r.sample([x for i, x in enumerate(Fl) if i != i0], 5))
    pf_ = lambda x: a * x * x + b * x + c
    xs = [float(p) - 3.3, float(p) + 3.3]
    xr = (min(xs[0], -1.6), max(xs[1], 1.6))
    ys = [pf_(x) for x in [xr[0] + i * (xr[1] - xr[0]) / 50 for i in range(51)]] + [0]
    lo, hi = max(min(ys), min(float(q), float(c), 0) - 5), min(max(ys), max(float(q), float(c), 0) + 5)
    fig = graph(pf_, xr, (lo - 0.5, hi + 0.5), ticks=[(1, "1"), (-1, "−1")])
    return dict(type="mc", prompt="이차함수 y = ax^2 + bx + c의 그래프가 그림과 같을 때, 다음 중 옳은 것은? (단, a, b, c는 상수)", figure=fig, choices=ch, answer=an,
                why="%s로 볼록 → a %s 0, 축이 y축의 %s쪽 → b %s 0, y절편 → c %s 0. x = 1, −1에서의 함숫값으로 a + b + c, a − b + c의 부호를 읽는다." % (
                    "아래" if a > 0 else "위", ">" if a > 0 else "<", "오른" if p > 0 else "왼", ">" if b > 0 else "<", ">" if c > 0 else "<"),
                topic="그래프와 a, b, c의 부호", level="중상")


def q9(r):
    kind = r.choice(["touch", "line"])
    a = r.choice([1, -1, 2, -2]); b = 2 * a * nz(-3, 3, r)
    p = F(-b, 2 * a)
    if kind == "touch":
        k = a * p * p
        txt = "이차함수 %s + k의 그래프가 x축과 한 점에서 만날 때, 상수 k의 값은?" % gform(a, b, 0)
        why = "꼭짓점의 y좌표 k − %s = 0이므로 k = %s." % (fs(a * p * p), fs(k))
        assert a * p * p + b * p + k == 0
    else:
        m, n = nz(-3, 3, r), r.randint(-4, 4)
        k = m * p + n - (a * p * p + b * p)
        txt = "이차함수 %s + k의 그래프의 꼭짓점이 직선 y = %s 위에 있을 때, 상수 k의 값은?" % (gform(a, b, 0), pf([n, m]))
        why = "꼭짓점 (%s, %s + k)를 y = %s에 대입하면 k = %s." % (fs(p), fs(a * p * p + b * p), pf([n, m]), fs(k))
        assert a * p * p + b * p + k == m * p + n
    ch, an = mc(r, k, [-k, k + 1, k - 1, k + 2 * a, a * p * p - k if a * p * p - k != k else k + 3])
    return dict(type="mc", prompt=txt.replace("y = ", "y = ").replace(" + k의", " + k의"), choices=ch, answer=an, why=why, topic="꼭짓점의 위치 조건", level="중상")


def q10(r):
    while True:
        a = r.choice([1, -1, F(1, 2), F(-1, 2), 2])
        r1, r2 = sorted(r.sample(range(-5, 7), 2))
        if (r2 - r1) % 2 or abs(r1) < 2 or abs(r2) < 2:       # 근이 원점에 붙으면 글자 A·B와 O가 겹친다
            continue
        p = F(r1 + r2, 2); q = -a * (p - r1) * (p - r2) * -1
        q = a * (p - r1) * (p - r2)
        c = a * r1 * r2
        if q.denominator == 1 and c.denominator == 1 and abs(q) <= 12 and abs(c) <= 12:
            break
    kind = r.choice(["ABC", "ABD"])
    base = r2 - r1
    if kind == "ABC":
        S = F(base) * abs(q) / 2; third, lab = (p, q), "C"
        txt = "x축과 만나는 두 점을 A, B, 꼭짓점을 C라 할 때, △ABC의 넓이는?"
        why = "A(%d, 0), B(%d, 0), C%s. 넓이 = [[1/2]] × %d × %s = %s." % (r1, r2, pt(p, q), base, fs(abs(q)), fs(S))
    else:
        S = F(base) * abs(c) / 2; third, lab = (0, c), "D"
        txt = "x축과 만나는 두 점을 A, B, y축과 만나는 점을 D라 할 때, △ABD의 넓이는?"
        why = "A(%d, 0), B(%d, 0), D(0, %s). 넓이 = [[1/2]] × %d × %s = %s." % (r1, r2, fs(c), base, fs(abs(c)), fs(S))
    # 신발끈 공식으로 다시 계산
    (x3, y3) = third
    S2 = abs(F(r1) * (0 - y3) + F(r2) * (y3 - 0) + x3 * (0 - 0)) / 2
    assert S == S2 and S > 0
    b = -a * (r1 + r2)
    assert a * r1 * r1 + b * r1 + c == 0 and a * p * p + b * p + c == q
    f = lambda x: float(a) * x * x + float(b) * x + float(c)
    xr = (min(r1, 0) - 1.5, max(r2, 0) + 1.5)
    ys = [0, float(q), float(c)]
    span = max(ys) - min(ys)
    fig = graph(f, xr, (min(ys) - 0.15 * span - 1, max(ys) + 0.3 * span + 1),
                pts=[(r1, 0, "A", -5, 13 if a > 0 else -5, "end"), (r2, 0, "B", 5, 13 if a > 0 else -5),
                     lab_vertex(a, p, q, lab) if (kind == "ABC" or p == 0) else lab_yint(c, b, lab)])
    ch, an = mc(r, S, [S * 2, S / 2, F(base) * abs(q if kind == "ABD" else c) / 2, S + base, S - 1], lo=0)
    return dict(type="mc", prompt="이차함수 %s의 그래프가 그림과 같다. %s" % (gform(a, b, c), txt), figure=fig, choices=ch, answer=an,
                why=why, topic="이차함수의 그래프와 도형의 넓이", level="상")


def q11(r):
    while True:
        m, cc, s, t = nz(-4, 4, r), r.randint(-5, 5), nz(-3, 3, r), r.randint(-6, 6)
        if m == s or (t - cc) % (m - s):
            continue
        k = (t - cc) // (m - s)
        if k != 0 and abs(k) <= 6:
            break
    vx, vy = k, m * k + cc
    assert vy == s * vx + t
    cst = "k^2 %s %s" % ("+" if m > 0 else "−", ("%dk" % abs(m)) if abs(m) != 1 else "k")
    if cc:
        cst += (" + %d" % cc) if cc > 0 else (" − %d" % -cc)
    e = "y = x^2 − 2kx + %s" % cst
    ch, an = mc(r, k, [-k, k + 1, k - 1, 2 * k, (t + cc) // (m + s) if m + s and (t + cc) % (m + s) == 0 else k + 2])
    return dict(type="mc", prompt="이차함수 %s의 그래프의 꼭짓점이 직선 y = %s 위에 있을 때, 상수 k의 값은?" % (e, pf([t, s])), choices=ch, answer=an,
                why="y = (x − k)^2 %s이므로 꼭짓점 (k, %s). %s = %s에서 k = %d." % (cst.replace("k^2 ", "", 1), pf([cc, m], "k"), pf([cc, m], "k"), pf([t, s], "k"), k),
                topic="꼭짓점의 위치 조건", level="상")


def q12(r):
    """[12/20 교체] 12번(평행이동 중복) → 최댓값·최솟값의 활용(둘레가 일정한 직사각형, 최댓값 조건으로 미지수, 쏘아 올린 공)"""
    kind = r.choice(["직사각형", "미지수", "미지수", "공"])
    if kind == "직사각형":
        L = 4 * r.randint(5, 20)
        wall = r.random() < 0.4
        if wall:     # 벽을 한 변으로: 세 변의 합 L, 넓이 x(L − 2x)
            area = lambda x: x * (L - 2 * x)
            best = max(area(F(x, 4)) for x in range(1, 2 * L))
            ans = F(L * L, 8)
            assert best == ans
            pr = "길이가 %d m인 철망으로 오른쪽이 벽인 곳에 직사각형 모양의 울타리를 만들려고 한다. 벽 쪽에는 철망을 치지 않을 때, 울타리 안쪽의 넓이의 최댓값은?" % L
            pr = pr.replace("오른쪽이 벽인 곳에", "한 변이 벽에 붙은")
            why = "벽과 수직인 변의 길이를 x m라 하면 넓이 y = x(%d − 2x) = −2(x − %s)^2 + %s. x = %s일 때 최댓값 %s m^2." % (L, fs(F(L, 4)), fs(ans), fs(F(L, 4)), fs(ans))
            wrong = [F(L * L, 16), F(L * L, 4), F(L * L, 12) if (L * L) % 12 == 0 else ans + L, ans - L, ans + 2 * L]
        else:
            area = lambda x: x * (F(L, 2) - x)
            best = max(area(F(x, 2)) for x in range(1, L))
            ans = F(L * L, 16)
            assert best == ans
            pr = "둘레의 길이가 %d cm인 직사각형의 넓이의 최댓값은?" % L
            why = "가로의 길이를 x cm라 하면 세로는 (%d − x) cm이므로 넓이 y = x(%d − x) = −(x − %d)^2 + %s. x = %d일 때 최댓값 %s cm^2." % (L // 2, L // 2, L // 4, fs(ans), L // 4, fs(ans))
            wrong = [F(L * L, 8), F(L * L, 4), F(L // 4 * (L // 4 + 2)), ans - 1, F(L // 2) ** 2 // 2]
        u = " m^2" if wall else " cm^2"
        ch, an = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0)
        return dict(type="mc", prompt=pr, choices=[c + u for c in ch], answer=an, why=why, topic="최댓값·최솟값의 활용", level="상")
    if kind == "미지수":
        while True:
            a = r.choice([1, -1, 2, -2])
            p, M = nz(-4, 4, r), nz(-9, 9, r)
            b = -2 * a * p
            c = a * p * p + M                      # 꼭짓점 (p, M)
            k = c - r.randint(-6, 6)               # 식에 쓰는 상수: y = ax^2 + bx + k + (c − k)…
            shift = c - k
            if shift != 0:
                break
        # y = ax^2 + bx + k 에서 최댓값(최솟값)이 M 이 되는 k (= c)
        word = "최솟값" if a > 0 else "최댓값"
        sols = [t for t in range(-200, 201) if (a * p * p + b * p + t) == M]
        assert sols == [c]
        ask = r.choice(["k", "k+p"])
        ans = c if ask == "k" else c + p
        pr = "이차함수 y = %s + k의 %s이 %d일 때, %s" % (pf([0, b, a]), word, M, "상수 k의 값은?" if ask == "k" else "그때의 x의 값을 m이라 하면 k + m의 값은?")
        why = "y = %s + k = %s(x %s %d)^2 %s + k이므로 x = %d일 때 %s %s + k. %s + k = %d에서 k = %d.%s" % (
            pf([0, b, a]), cf(a), "−" if p > 0 else "+", abs(p), ("− %d" % (a * p * p)) if a * p * p > 0 else ("+ %d" % (-a * p * p)), p, word,
            fs(-a * p * p), fs(-a * p * p), M, c, "" if ask == "k" else " m = %d이므로 k + m = %d." % (p, ans))
        why = why.replace("(x − 0)", "x")
        wrong = [M - a * p * p, M + a * p * p if M + a * p * p != c else c + 2, -c, ans + 1, ans - 1, c - p if ask == "k+p" else c + p]
        ch, an = mc(r, ans, [w for w in wrong if w != ans])
        return dict(type="mc", prompt=pr, choices=ch, answer=an, why=why, topic="최댓값·최솟값과 미지수", level="상")
    while True:
        v = 10 * r.randint(2, 5)
        h0 = r.choice([0, 1, 2, 5, 10])
        tmax = F(v, 10)
        H = h0 + F(v * v, 20)
        if H.denominator == 1:
            break
    h = lambda t: -5 * t * t + v * t + h0
    assert max(h(F(t, 10)) for t in range(0, 100)) == H and h(tmax) == H
    ask = r.choice(["H", "t+H"])
    ans = H if ask == "H" else tmax + H
    pr = ("지면으로부터 %d m 높이에서 " % h0 if h0 else "지면에서 ") + "초속 %d m로 똑바로 위로 쏘아 올린 공의 t초 후의 높이를 h m라 하면 h = −5t^2 + %dt%s이다. " % (v, v, " + %d" % h0 if h0 else "")
    pr += "이 공이 가장 높이 올라갔을 때의 높이는?" if ask == "H" else "이 공은 쏘아 올린 지 a초 후에 최고 높이 b m에 도달한다. a + b의 값은?"
    why = "h = −5(t − %s)^2 + %s이므로 t = %s일 때 최댓값 %s." % (fs(tmax), fs(H), fs(tmax), fs(H)) + ("" if ask == "H" else " a + b = %s." % fs(ans))
    wrong = [H - h0 if h0 else H + 5, F(v * v, 10) + h0, H + 5, H - 5, F(v * v, 5), ans + 1]
    ch, an = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0)
    return dict(type="mc", prompt=pr, choices=[c + (" m" if ask == "H" else "") for c in ch], answer=an, why=why, topic="최댓값·최솟값의 활용", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        a = r.choice([1, 2, -1, -2, F(1, 2), 3]); p, q = nz(-3, 3, r), r.randint(-6, 6)
        c = a * p * p + q
        t = r.choice([x for x in range(-4, 6) if x not in (0, p)])
        v = a * (t - p) ** 2 + q
        if c.denominator == 1 and v.denominator == 1 and abs(v) <= 60:
            break
    return dict(type="short", prompt="꼭짓점의 좌표가 %s이고 점 (0, %s)를 지나는 이차함수의 그래프가 점 (%d, k)를 지날 때, k의 값을 구하시오." % (pt(p, q), fs(c), t),
                answer=plain(v), accept=[plain(v), fs(v)], why="y = a(x − (%d))^2 + (%d)에 (0, %s)를 대입하여 a = %s. x = %d일 때 y = %s." % (p, q, fs(c), plain(a), t, plain(v)),
                topic="이차함수의 식 구하기", level="중")


def s14(r):
    while True:
        a = r.choice([1, 2, -1, -2, 3, -3]); p, q = nz(-3, 3, r), r.randint(-6, 6)
        x1, x2 = r.sample([x for x in range(-4, 6) if x != p and abs(x - p) <= 4], 2)
        if (x1 - p) ** 2 == (x2 - p) ** 2:
            continue
        y1, y2 = a * (x1 - p) ** 2 + q, a * (x2 - p) ** 2 + q
        if abs(y1) <= 40 and abs(y2) <= 40:
            break
    b, c = -2 * a * p, a * p * p + q
    # 연립: y1 = a d1 + q, y2 = a d2 + q  →  a = (y1 − y2)/(d1 − d2)
    d1, d2 = (x1 - p) ** 2, (x2 - p) ** 2
    A = F(y1 - y2, d1 - d2); Q = y1 - A * d1
    assert A == a and Q == q
    ans = gform(a, b, c)
    prompt = "축의 방정식이 x = %d이고, 두 점 (%d, %d), (%d, %d)를 지나는 포물선을 그래프로 하는 이차함수의 식을 y = ax^2 + bx + c 꼴로 나타내시오. (풀이 과정을 쓰시오.)" % (p, x1, y1, x2, y2)
    model = "y = a(x − (%d))^2 + q로 놓으면 %d = %da + q, %d = %da + q. 두 식을 연립하면 a = %d, q = %d. 따라서 %s = %s." % (
        p, y1, d1, y2, d2, a, q, vform(a, p, q), ans.replace("y = ", ""))
    return dict(type="essay", prompt=prompt, answer=ans, h=42, model=model, keyPoints=["y = a(x − %d)^2 + q" % p, "%d = %da + q, %d = %da + q" % (y1, d1, y2, d2), "a = %d, q = %d" % (a, q), ans],
                rubric=[{"text": "축을 이용해 y = a(x − %d)^2 + q 로 놓고 두 점을 대입한 식을 세움" % p, "points": 3},
                        {"text": "연립하여 a = %d, q = %d 를 구함" % (a, q), "points": 3},
                        {"text": "%s 로 나타냄" % ans, "points": 2}],
                topic="이차함수의 식 구하기", level="중상")


def quadrants(a, b, c):
    """그래프가 지나는 사분면 집합 (정확한 판정: 근과 0 사이 구간의 대표점)"""
    D = b * b - 4 * a * c
    cuts = [F(0)]
    if D >= 0:
        sd = math.sqrt(D)
        cuts += [F((-b - sd) / (2 * a)), F((-b + sd) / (2 * a))]
    cuts = sorted(set(cuts))
    reps = [cuts[0] - 10] + [(cuts[i] + cuts[i + 1]) / 2 for i in range(len(cuts) - 1)] + [cuts[-1] + 10]
    reps += [F(-b, 2 * a)]
    res = set()
    for x in reps:
        y = a * x * x + b * x + c
        if x > 0 and y > 0: res.add(1)
        if x < 0 and y > 0: res.add(2)
        if x < 0 and y < 0: res.add(3)
        if x > 0 and y < 0: res.add(4)
    return res


def s15(r):
    while True:
        a = r.choice([1, -1, 2, -2]); p, q = nz(-3, 3, r), nz(-8, 8, r)
        b, c = -2 * a * p, a * p * p + q
        if c == 0:
            continue
        qs = quadrants(a, b, c)
        # 다른 방법: 촘촘한 표본으로 확인
        qs2 = set()
        for i in range(-4000, 4001):
            x = i / 100
            y = a * x * x + b * x + c
            if x > 0 and y > 0: qs2.add(1)
            if x < 0 and y > 0: qs2.add(2)
            if x < 0 and y < 0: qs2.add(3)
            if x > 0 and y < 0: qs2.add(4)
        assert qs == qs2
        if len(qs) == 3:
            break
    miss = ({1, 2, 3, 4} - qs).pop()
    prompt = ("이차함수 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) y = a(x − p)^2 + q 꼴로 나타내고, 꼭짓점의 좌표와 축의 방정식을 구하시오.\n"
              "(2) 이 이차함수의 그래프가 지나지 않는 사분면을 구하시오.") % gform(a, b, c)
    model = "(1) %s이므로 꼭짓점 %s, 축 x = %d. (2) %s로 볼록하고 꼭짓점이 제%d사분면, y축과 만나는 점 (0, %d)이므로 그래프는 제%s사분면을 지나고 제%d사분면은 지나지 않는다." % (
        vform(a, p, q), pt(p, q), p, "아래" if a > 0 else "위", {(1, 1): 1, (-1, 1): 2, (-1, -1): 3, (1, -1): 4}[(1 if p > 0 else -1, 1 if q > 0 else -1)], c,
        ", ".join(map(str, sorted(qs))), miss)
    return dict(type="essay", prompt=prompt, answer="(1) %s, 꼭짓점 %s, 축 x = %d (2) 제%d사분면" % (vform(a, p, q), pt(p, q), p, miss), h=50, model=model,
                keyPoints=[vform(a, p, q), "꼭짓점 %s" % pt(p, q), "축 x = %d" % p, "y절편 %d" % c, "제%d사분면" % miss],
                rubric=[{"text": "%s 로 바르게 변형함" % vform(a, p, q), "points": 3}, {"text": "꼭짓점 %s 과 축 x = %d" % (pt(p, q), p), "points": 2},
                        {"text": "볼록한 방향·꼭짓점·y절편 (0, %d) 을 이용해 그래프의 개형을 설명함" % c, "points": 2},
                        {"text": "(2) 제%d사분면" % miss, "points": 3}],
                topic="그래프의 개형과 사분면", level="상")


def s16(r):
    while True:
        a = r.choice([-1, -1, -2, F(-1, 2), F(-1, 3)])
        al, be = -r.randint(1, 7), r.randint(1, 9)
        if (al + be) % 2 or al + be == 0:
            continue
        p = F(al + be, 2)
        c = a * al * be
        q = a * (p - al) * (p - be)
        if c.denominator == 1 and q.denominator == 1 and q <= 32:
            break
    b = -a * (al + be)
    A, B, Cp, D = (F(al), F(0)), (F(be), F(0)), (F(0), c), (p, q)
    top = sorted([("C", Cp), ("D", D)], key=lambda t: t[1][0])
    name = "A" + top[0][0] + top[1][0] + "B"
    pts = [A, top[0][1], top[1][1], B]
    sh = abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2
    # 다른 방법: x좌표 순서대로 x축 위의 삼각형·사다리꼴로 나누어 더하기
    parts = [(pts[i + 1][0] - pts[i][0]) * (pts[i][1] + pts[i + 1][1]) / 2 for i in range(3)]
    assert sh == sum(parts) and all(x > 0 for x in parts)
    cr = [(pts[(i + 1) % 4][0] - pts[i][0]) * (pts[(i + 2) % 4][1] - pts[(i + 1) % 4][1]) - (pts[(i + 1) % 4][1] - pts[i][1]) * (pts[(i + 2) % 4][0] - pts[(i + 1) % 4][0]) for i in range(4)]
    assert all(x < 0 for x in cr) or all(x > 0 for x in cr)
    f = lambda x: float(a) * x * x + float(b) * x + float(c)
    fig = graph(f, (al - 1.3, be + 1.3), (-0.12 * float(q) - 1, float(q) * 1.28 + 1),
                pts=[(al, 0, "A", -5, -5, "end"), (be, 0, "B", 5, -5), (0, c, "C", -6 if p > 0 else 6, -4, "end" if p > 0 else "start"),
                     (p, q, "D", 0, -6, "middle")], W=200, H=150)
    mid = "오른쪽" if p > 0 else "왼쪽"
    prompt = ("그림과 같이 이차함수 %s의 그래프가 x축과 만나는 두 점을 A, B, y축과 만나는 점을 C, 꼭짓점을 D라 할 때, 다음 물음에 답하시오. (단, 점 A의 x좌표는 음수) (풀이 과정을 쓰시오.)\n"
              "(1) 네 점 A, B, C, D의 좌표를 구하시오.\n(2) 사각형 %s의 넓이를 구하시오.") % (gform(a, b, c), name)
    model = ("(1) y = 0에서 %s(x + %d)(x − %d) = 0이므로 A(%d, 0), B(%d, 0). x = 0에서 C(0, %s). %s이므로 D%s. "
             "(2) 점 D에서 x축에 수선 DH를 그으면 사각형 %s = (x축 위의 삼각형·사다리꼴 세 부분) = %s + %s + %s = %s.") % (
        cf(a), -al, be, al, be, fs(c), vform(a, p, q), pt(p, q), name, fs(parts[0]), fs(parts[1]), fs(parts[2]), fs(sh))
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) A(%d, 0), B(%d, 0), C(0, %s), D%s (2) %s" % (al, be, plain(c), pt(p, q), plain(sh)), h=50, model=model,
                keyPoints=["A(%d, 0), B(%d, 0)" % (al, be), "C(0, %s)" % plain(c), "D%s" % pt(p, q), "넓이를 나누어 구하기", "(2) %s" % plain(sh)],
                rubric=[{"text": "A(%d, 0), B(%d, 0) 을 구함" % (al, be), "points": 3}, {"text": "C(0, %s)" % plain(c), "points": 1},
                        {"text": "꼭짓점 D%s 를 구함" % pt(p, q), "points": 2},
                        {"text": "사각형을 삼각형·사다리꼴 등으로 나누어(또는 큰 도형에서 빼는 등 다른 올바른 방법으로) 넓이의 식을 세움", "points": 4}, {"text": "(2) 넓이 %s" % plain(sh), "points": 4}],
                topic="이차함수의 그래프와 도형", level="최상")


def kp(s):
    import re
    s = re.sub(r"√\{([0-9a-z]+)\}", r"√\1", s)
    s = re.sub(r"√\{(.+?)\}", r"√(\1)", s)
    return re.sub(r"\[\[(.+?)/(.+?)\]\]", lambda m: (m.group(1) if len(m.group(1)) < 4 else "(" + m.group(1) + ")") + "/" + m.group(2), s)


def keyfix(g):
    """정답표용 글(풀이·모범답안·채점기준)은 화면 표기 [[a/b]], √{n} 을 a/b, √n 으로 바꾼다"""
    def w(r):
        it = g(r)
        for k in ("why", "model", "answer"):
            if k in it:
                it[k] = kp(it[k])
        if "keyPoints" in it:
            it["keyPoints"] = [kp(x) for x in it["keyPoints"]]
        if "rubric" in it:
            it["rubric"] = [dict(x, text=kp(x["text"])) for x in it["rubric"]]
        return it
    return w


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
GEN = [keyfix(g) for g in GEN]


# ---------------------------------------------------------------- 표기 다듬기(조사·부호) — 모든 글에 적용
import re as _re
_BAT = set("013678")          # 영 일 삼 육 칠 팔 → 받침 있음
_RIEUL = set("178")           # 일 칠 팔 → ㄹ 받침
_LET_BAT = set("lmnrLMNR")    # 엘 엠 엔 알
_LET_RIEUL = set("lrLR")


def _tail(s):
    """조사 앞 수식의 마지막 소리: (받침 있음, ㄹ 받침)"""
    s = s.rstrip()
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # x^2 → 제곱
        return True, False
    if _re.search(r"(?:\d|\bx|\))\s?m$", s) or s.endswith("cm") or s.endswith("km"):   # 단위 m, cm, km (미터) — "x m로"
        return False, False
    while s.endswith("}") and s[:-1].rstrip().endswith("]]"):     # √{[[90/x]]} → 분수 [[90/x]] 의 분자(구십)로 판정
        s = s[:-1].rstrip()
    if s.endswith("]]"):
        m = _re.search(r"\[\[([^\[\]]*?)/[^\[\]]*\]\]$", s)
        if m:
            return _tail(m.group(1))
    while s and s[-1] in ")}]":
        s = s[:-1].rstrip()
    if not s:
        return False, False
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # √{(a + 2)^2} → 제곱
        return True, False
    c = s[-1]
    if c.isdigit():
        return c in _BAT, c in _RIEUL
    if c in _LET_BAT:
        return True, c in _LET_RIEUL
    return False, False


_PAIR = {"이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "은": ("은", "는"), "는": ("은", "는"),
         "과": ("과", "와"), "와": ("과", "와")}


def fix_josa(t):
    def rep(m):
        body, sp, j = m.group(1), m.group(2), m.group(3)
        if sp and (j == "이" or _re.search(r"\(\d+\)$", m.string[:m.end(1)])):   # "(1) 이 직사각형", "x = 2 이 때" — 지시어 '이'·소문항 번호는 조사가 아니다
            return m.group(0)
        bat, rieul = _tail(m.string[:m.end(1)])
        if j in ("으로", "로"):
            jj = "로" if (not bat or rieul) else "으로"
        else:
            jj = _PAIR[j][0] if bat else _PAIR[j][1]
        return body + jj
    return _re.sub(r"((?:\[\[[^\[\]]*\]\]|[0-9A-Za-z)}°\]π^]+))(\s?)(으로|로|이|가|을|를|은|는|과|와)(?=[\s,.)?]|$)", rep, t)


def fix_sign(t):
    t = _re.sub(r"\+ [-−](?=[\d\[(√a-z])", "− ", t)
    t = _re.sub(r"[−-] [-−](?=[\d\[(√a-z])", "+ ", t)
    t = _re.sub(r"([×÷]) [-−](\d+(?:/\d+)?)", r"\1 (−\2)", t)
    t = _re.sub(r"(?<![\d.\w/])1(?=[a-z](?![a-z]))", "", t)
    t = _re.sub(r" \+ 0(?![\w./(^])", "", t)
    return t


def _pol(t, sign=True):
    if not isinstance(t, str) or t.startswith("<svg"):
        return t
    t = fix_sign(t) if sign else t
    return fix_josa(t)


def polish(g):
    def w(r):
        it = g(r)
        for k in ("prompt", "why", "model", "answer"):
            if k in it:
                it[k] = _pol(it[k])
        if "choices" in it:
            it["choices"] = [_pol(c, sign=False) for c in it["choices"]]
        if "keyPoints" in it:
            it["keyPoints"] = [_pol(x) for x in it["keyPoints"]]
        if "rubric" in it:
            it["rubric"] = [dict(x, text=_pol(x["text"])) for x in it["rubric"]]
        if it.get("box"):
            it["box"] = dict(it["box"], lines=[_pol(x, sign=False) for x in it["box"]["lines"]])
        return it
    return w



# ---- 정답 번호가 ②·③에 몰리지 않게 (12/15 추가 점검) ----
# 회차마다 '정답이 놓일 번호'를 먼저 고르게 뽑고, 그 번호에 정답이 오는 문제가 나올 때까지 같은 문항을 다시 만든다.
# 보기는 손대지 않으므로(억지 오답을 끼워 넣지 않음) 오답은 모두 원래의 '학생 실수' 유형 그대로다.
def balanced(g, tries=150):
    def w(r):
        want = str(r.randrange(5) + 1)
        first = None
        for _ in range(tries):
            try:
                it = g(r)
            except AssertionError:      # 보기 5개를 못 채운 드문 조합 — 다시 뽑는다
                continue
            if it.get("type") != "mc" or it.get("answer") == want:
                return it
            first = first or it
        return first
    return w


GEN = [polish(balanced(g)) for g in GEN]
# ======================================================================
# [12/20 현행 맞춤] 바꾸지 않은 문항이 이미 서버에 올라간 21~40회와 똑같이 나오게 하는 장치.
# 한 회차의 모든 문항이 난수 r 하나를 차례로 쓰므로, 바꾼 문항이 난수를 다르게 쓰면 뒤 문항이 모두 달라진다.
# 그래서 바꾼 자리에서는 옛 문항(_old_…)을 먼저 만들어 r 을 예전과 똑같이 쓰고(결과는 버림),
# 새 문항은 그 시점의 r 상태에서 갈라진 별도 난수 r2 로 만든다.
import random as _keep_rnd


def keep(old, new, name=None):
    def w(r):
        old(r)
        saved = list(_CNT) if "_CNT" in globals() else None          # 정답 번호 고르기 카운터도 예전 그대로 되돌린다
        r2 = _keep_rnd.Random("keep-%s-%r" % (name or new.__name__, r.getstate()[1][:8]))
        it = new(r2)
        if saved is not None:
            _CNT[:] = saved
        return it
    w.__name__ = name or getattr(new, "__name__", "new")
    return w


# ---- 옛 문항(난수 소비용, 12/20 이전 코드 그대로) ----
def _old_q5(r):
    while True:
        pool = [F(1, 3), F(1, 2), F(2, 3), F(3, 4), 1, F(3, 2), 2, F(5, 2), 3, 4, F(1, 4)]
        As = r.sample(pool, 5)
        As = [x * r.choice([1, -1]) for x in As]
        ask = r.choice(["좁은", "넓은"])
        key = (max if ask == "좁은" else min)(As, key=abs)
        if sum(1 for x in As if abs(x) == abs(key)) == 1:
            break
    ch = []
    for x in As:
        p, q = r.randint(-3, 3), r.randint(-4, 4)
        ch.append(vform(x, p, q))
    return dict(type="mc", prompt="다음 이차함수의 그래프 중에서 폭이 가장 %s 것은?" % ask, choices=ch, answer=str(As.index(key) + 1),
                why="x^2의 계수의 절댓값이 클수록 폭이 좁다. 절댓값: " + ", ".join(plain(abs(x)) for x in As) + ".", topic="그래프의 폭", level="중")


def _old_q12(r):
    while True:
        a = r.choice([1, 2, -1, -2, 3]); p1, q1_, p2, q2_ = nz(-4, 4, r), r.randint(-6, 6), nz(-4, 4, r), r.randint(-6, 6)
        if p1 != p2:
            break
    b1, c1 = -2 * a * p1, a * p1 * p1 + q1_
    b2, c2 = -2 * a * p2, a * p2 * p2 + q2_
    m, n = p2 - p1, q2_ - q1_
    # 검산: 평행이동한 식을 전개하면 두 번째 식
    g = lambda x: a * (x - m) ** 2 + b1 * (x - m) + c1 + n
    assert all(g(x) == a * x * x + b2 * x + c2 for x in range(-3, 4))
    ans = m + n
    ch, an = mc(r, ans, [-m + n, m - n, -ans, p1 + p2 + q1_ + q2_, ans + 1, ans - 1])
    return dict(type="mc", prompt="이차함수 %s의 그래프를 x축의 방향으로 m만큼, y축의 방향으로 n만큼 평행이동하면 이차함수 %s의 그래프와 겹쳐진다. m + n의 값은?" % (gform(a, b1, c1), gform(a, b2, c2)),
                choices=ch, answer=an, why="꼭짓점 %s → %s이므로 m = %d, n = %d." % (pt(p1, q1_), pt(p2, q2_), m, n), topic="평행이동과 꼭짓점", level="상")



GEN[4] = polish(keep(balanced(keyfix(_old_q5)), balanced(keyfix(q5)), "q5"))
GEN[11] = polish(keep(balanced(keyfix(_old_q12)), balanced(keyfix(q12)), "q12"))
if __name__ == "__main__":
    run(META, GEN)
