#!/usr/bin/env python3
"""중1-06 좌표평면과 그래프 (m1-coord) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 6).
범위: 순서쌍과 좌표, 사분면, 대칭인 점, 좌표평면 위의 도형, 그래프의 해석 (정비례·반비례는 중1-07에서 다룸)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re as _re
_JO = {"을(를)": ("을", "를"), "이(가)": ("이", "가"), "은(는)": ("은", "는"), "과(와)": ("과", "와"), "(으)로": ("으로", "로"), "이다(다)": ("이다", "다")}


def _bat(s):
    """앞말의 받침: (받침 있음, ㄹ 받침)"""
    t = s.rstrip()
    if t.endswith(")"):                      # '조건(음수의 개수가 짝수)을'처럼 괄호 바로 앞이 한글이면 그 낱말의 받침을 따른다
        d = 0
        for i in range(len(t) - 1, -1, -1):
            d += {")": 1, "(": -1}.get(t[i], 0)
            if d == 0:
                break
        if d == 0 and i > 0 and "가" <= t[i - 1] <= "힣":
            s = t[:i]
    s = s.rstrip(" )")
    if _re.search(r"[\d ](cm|km|mm)(\^[23])?$", s) or s.endswith("%"):
        return (False, False)
    if _re.search(r"[\d ](g|kg)$", s):
        return (True, False)
    if _re.search(r"[\d ]m$", s):
        return (False, False)
    m = _re.search(r"\[\[([^/\]]*)/[^\]]*\]\]$", s)
    if m:
        s = m.group(1)
    if _re.search(r"\^\(?\w+\)?$", s):
        return (True, False)
    s = s.rstrip(" )]}")
    if not s:
        return (False, False)
    c = s[-1]
    if "가" <= c <= "힣":
        j = (ord(c) - 0xAC00) % 28
        return (j > 0, j == 8)
    if c.isdigit():
        return (c in "013678", c in "178")
    if c.lower() in "lmnr":
        return (True, c.lower() == "l")
    return (False, False)


def josa(s):
    out, last = [], 0
    for m in _re.finditer(r"을\(를\)|이\(가\)|은\(는\)|과\(와\)|\(으\)로", s):
        pre = s[:m.start()]
        b, rl = _bat(pre)
        a1, a2 = _JO[m.group(0)]
        if m.group(0) == "(으)로":
            w = "로" if (not b or rl) else "으로"
        else:
            w = a1 if b else a2
        out.append(s[last:m.start()] + w); last = m.end()
    out.append(s[last:])
    s = "".join(out)
    # 수·문자·괄호 바로 뒤에 붙여 쓴 조사(을/를, 은/는, 과/와)도 받침에 맞게 고친다
    def fix(m):
        b, _ = _bat(s[:m.start()])
        g = m.group(1)
        pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}[g]
        return pair[0] if b else pair[1]
    return _re.sub(r"(?<=[0-9A-Za-z)\]%])(을|를|은|는|과|와)(?=[\s,.)]|$)", fix, s)


def _flat(s):
    """교사용 풀이·채점기준에는 [[a/b]] 대신 a/b"""
    def f(m):
        a, b = m.group(1), m.group(2)
        a = "(%s)" % a if _re.search(r"[ +−-]", a.lstrip("-")) else a
        b = "(%s)" % b if _re.search(r"[ +−-]", b) else b
        return a + "/" + b
    return _re.sub(r"\[\[([^/\]]+)/([^\]]+)\]\]", f, s)


def _jfix(o, flat=False):
    if isinstance(o, str):
        o = josa(o)
        return _flat(o) if flat else o
    if isinstance(o, list):
        return [_jfix(x, flat) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("figure", "accept") else _jfix(v, flat or k in ("why", "model", "keyPoints", "rubric", "answer"))) for k, v in o.items()}
    return o


def J(g):
    def w(r):
        return _jfix(g(r))
    w.__name__ = g.__name__
    return w


def nmc(r, ans, wrong, fmt=None, lo=None, hi=None):
    """수 보기: 정답 위치(①~⑤)가 회차마다 고르게 바뀌도록 정답보다 작은/큰 오답 수를 정해 고른다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if ok(w) and w not in given:
            given.append(w)
    r.shuffle(given)
    step = F(1, F(ans).denominator) if F(ans).denominator > 1 else 1
    near = []
    for k in range(1, 12):
        for c in (ans + k * step, ans - k * step):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and c not in given and c not in near:
                near.append(c)
    pool = given + near
    below = [c for c in pool if c < ans]
    above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choice(ts)
    pick = below[:t] + above[:4 - t]
    return mc(r, ans, pick, fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-coord", tag="중1-06", title="좌표평면과 그래프", grade="중1")
QN = {1: "제1사분면", 2: "제2사분면", 3: "제3사분면", 4: "제4사분면", 0: "좌표축 위"}


def quad(x, y):
    if x == 0 or y == 0:
        return 0
    return 1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4


def area(pts):
    n = len(pts)
    return abs(sum(F(pts[i][0]) * pts[(i + 1) % n][1] - F(pts[(i + 1) % n][0]) * pts[i][1] for i in range(n))) / 2


def pt(p):
    return "(%s, %s)" % (fs(p[0]), fs(p[1]))


def shuffled(r, xs):
    xs = list(xs); r.shuffle(xs); return xs


def strmc(r, ans, wrong):
    w = []
    for x in wrong:
        if x != ans and x not in w:
            w.append(x)
    assert len(w) >= 4, (ans, wrong)
    opts = shuffled(r, [ans] + w[:4])
    assert len(set(opts)) == 5 and opts.count(ans) == 1
    return opts, str(opts.index(ans) + 1)


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def bogi(r, cands):
    key = ", ".join("ㄱㄴㄷ"[i] for i, (_, t) in enumerate(cands) if t)
    assert key
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return opts, str(opts.index(key) + 1), {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], c[0]) for i, c in enumerate(cands)]}


def grid_svg(points, polygon=None, R=5, s=13):
    """좌표평면(-R~R) 위에 점 [(이름, x, y)]을 정확히 찍는다."""
    o = 14
    W = 2 * R * s + 2 * o
    cx = lambda x: o + (x + R) * s
    cy = lambda y: o + (R - y) * s
    g = []
    for k in range(-R, R + 1):
        g.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#ccc" stroke-width="0.7"/>' % (cx(k), cy(-R), cx(k), cy(R)))
        g.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#ccc" stroke-width="0.7"/>' % (cx(-R), cy(k), cx(R), cy(k)))
    g.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#000" stroke-width="1.1"/>' % (cx(-R) - 4, cy(0), cx(R) + 6, cy(0)))
    g.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#000" stroke-width="1.1"/>' % (cx(0), cy(-R) + 4, cx(0), cy(R) - 6))
    t = lambda x, y, s_, a="start": '<text x="%g" y="%g" font-size="10" text-anchor="%s">%s</text>' % (x, y, a, s_)
    g.append(t(cx(R) + 4, cy(0) + 11, "x") + t(cx(0) + 4, cy(R) - 2, "y") + t(cx(0) - 3, cy(0) + 10, "O", "end"))
    for k in (-R + 1, R - 1):
        g.append(t(cx(k), cy(0) + 10, str(k).replace("-", "−"), "middle"))
        g.append(t(cx(0) - 3, cy(k) + 3, str(k).replace("-", "−"), "end"))
    if polygon:
        g.append('<polygon points="%s" fill="#e3e3e3" stroke="#000" stroke-width="1.2"/>' % " ".join("%g,%g" % (cx(x), cy(y)) for x, y in polygon))
    for name, x, y in points:
        g.append('<circle cx="%g" cy="%g" r="2.6" fill="#000"/>' % (cx(x), cy(y)))
        if name:
            g.append(t(cx(x) + 3, cy(y) - 3, name))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, W, W, W, "".join(g))


def graph_svg(series, xmax, ymax, xt, yt, xl, yl, W=230, H=130):
    """꺾은선 그래프: series = [(이름, [(x, y), ...])], 눈금 xt, yt 에 점선."""
    ox, oy = 34, 10
    pw, ph = W - ox - 30, H - oy - 24
    X = lambda x: ox + float(x) / xmax * pw
    Y = lambda y: oy + ph - float(y) / ymax * ph
    g = ['<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#000"/>' % (ox, Y(0), X(xmax) + 10, Y(0)),
         '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#000"/>' % (ox, Y(0), ox, oy - 4)]
    t = lambda x, y, s_, a="middle": '<text x="%g" y="%g" font-size="10" text-anchor="%s">%s</text>' % (x, y, a, s_)
    last = -99
    for v in sorted(xt):
        g.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#999" stroke-dasharray="2,2" stroke-width="0.7"/>' % (X(v), Y(0), X(v), oy))
        low = X(v) - last < 15 and last > -99           # 이웃 눈금 숫자가 붙으면(예: 23, 25) 한 줄 아래에 적는다
        g.append(t(X(v), Y(0) + (20 if low else 11), str(v)))
        last = -99 if low else X(v)
    for v in yt:
        g.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#999" stroke-dasharray="2,2" stroke-width="0.7"/>' % (ox, Y(v), X(xmax), Y(v)))
        g.append(t(ox - 3, Y(v) + 3, str(v), "end"))
    g.append(t(ox - 3, Y(0) + 11, "O", "end"))
    g.append(t(X(xmax) + 24, Y(0) - 4, xl, "end") + t(ox + 4, oy + 2, yl, "start"))
    for name, pts in series:
        g.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="1.6"/>' % " ".join("%g,%g" % (X(x), Y(y)) for x, y in pts))
        if name:
            x, y = pts[-1]
            g.append(t(X(x) + 2, Y(y) - 4, name, "start"))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(g))


def at(pts, x):
    """꺾은선 위에서 x에서의 값"""
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2 and x2 > x1:
            return F(y1) + F(y2 - y1, x2 - x1) * (x - x1)
    raise ValueError


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        a, b = r.randint(-6, 9), r.randint(-6, 9)
        p, q = r.randint(-5, 5), r.choice([2, 3])
        s1 = a - p                     # (a - p, q b) = (s1, b + c)
        c = q * b - b
        if p and c and a and b and s1:
            break
    assert [(x, y) for x in range(-30, 31) for y in range(-30, 31) if (x - p, q * y) == (s1, y + c)] == [(a, b)]
    ask = r.choice(["a + b", "a - b", "ab"])
    ans = {"a + b": a + b, "a - b": a - b, "ab": a * b}[ask]
    w = [{"a + b": a - b, "a - b": a + b, "ab": a + b}[ask], ans + 2 * p, -ans, ans + 1, ans - 1]
    ch, an = nmc(r, ans, w)
    return dict(type="mc", prompt="두 순서쌍 (a %s %d, %db), (%d, b %s %d)이(가) 서로 같을 때, %s의 값은?" % ("-" if p > 0 else "+", abs(p), q, s1, "+" if c > 0 else "-", abs(c), ask),
                choices=ch, answer=an, why="a %s %d = %d에서 a = %d, %db = b %s %d에서 b = %d. %s = %d." % ("-" if p > 0 else "+", abs(p), s1, a, q, "+" if c > 0 else "-", abs(c), b, ask, ans),
                topic="순서쌍", level="하")


def q2(r):
    while True:
        P = [(r.randint(-4, 4), r.randint(-4, 4)) for _ in range(5)]
        if len(set(P)) == 5 and all(x != y and x != -y and x and y for x, y in P) and not set(P) & {(3, -1), (-4, -1), (-1, 4), (-1, -4)}:      # 이름표가 눈금 숫자와 겹치는 자리 제외
            break
    kind = r.choice(["옳게", "옳지 않게"])
    names = "ABCDE"
    good = r.randrange(5)
    lines = []
    for i, (x, y) in enumerate(P):
        right = (i == good) if kind == "옳게" else (i != good)
        if right:
            lines.append("%s%s" % (names[i], pt((x, y))))
        else:
            wx, wy = r.choice([(y, x), (-x, y), (x, -y), (-y, -x)])
            assert (wx, wy) != (x, y)
            lines.append("%s%s" % (names[i], pt((wx, wy))))
    return dict(type="mc", prompt="다음 좌표평면 위의 점 A, B, C, D, E의 좌표를 나타낸 것으로 %s 것은?" % ("옳은" if kind == "옳게" else "옳지 않은"),
                figure=grid_svg([(names[i], x, y) for i, (x, y) in enumerate(P)]), choices=lines, answer=str(good + 1),
                why="좌표는 (x좌표, y좌표) 순서: %s." % ", ".join("%s%s" % (names[i], pt(p)) for i, p in enumerate(P)), topic="점의 좌표", level="하")


def q3(r):
    k = r.choice([1, 2, 3, 4])
    sx, sy = {1: (1, 1), 2: (-1, 1), 3: (-1, -1), 4: (1, -1)}[k]
    ans = (sx * r.randint(1, 7), sy * r.randint(1, 7))
    wrong = []
    while len(wrong) < 6:
        kind = r.random()
        if kind < 0.2:
            p = (0, r.choice([-1, 1]) * r.randint(1, 6)) if r.random() < 0.5 else (r.choice([-1, 1]) * r.randint(1, 6), 0)
        else:
            kk = r.choice([j for j in (1, 2, 3, 4) if j != k])
            ax, ay = {1: (1, 1), 2: (-1, 1), 3: (-1, -1), 4: (1, -1)}[kk]
            p = (ax * r.randint(1, 7), ay * r.randint(1, 7))
        if quad(*p) != k and pt(p) not in [pt(w) for w in wrong]:
            wrong.append(p)
    ch, an = strmc(r, pt(ans), [pt(w) for w in wrong])
    assert sum(1 for c in ch if quad(*[int(v) for v in c.strip("()").split(", ")]) == k) == 1
    return dict(type="mc", prompt="다음 중 %s 위의 점은?" % QN[k], choices=ch, answer=an,
                why="%s 위의 점은 x좌표가 %s, y좌표가 %s이다. 축 위의 점은 어느 사분면에도 속하지 않는다." % (QN[k], "양수" if sx > 0 else "음수", "양수" if sy > 0 else "음수"),
                topic="사분면", level="하")


def q4(r):
    while True:
        axis = r.choice(["x축", "y축"])
        p, q, m, n = r.choice([1, 2, 3]), r.randint(-6, 6), r.choice([1, 2, 3]), r.randint(-6, 6)
        # 점 (p a + q, m a + n)
        if axis == "x축":
            a = F(-n, m)
        else:
            a = F(-q, p)
        if a.denominator == 1 and a != 0 and q and n:
            X, Y = p * a + q, m * a + n
            if (X if axis == "x축" else Y) != 0:
                break
    a = int(a)
    ask = r.choice(["좌표", "a"])
    def ex(c, d):
        return ("a" if c == 1 else "%da" % c) + (" + %d" % d if d > 0 else " - %d" % -d)
    P = (p * a + q, m * a + n)
    if ask == "a":
        ans = a; w = [-a, a + 1, a - 1, F(-q, p) if axis == "x축" else F(-n, m), 2 * a]
        w = [v for v in w if F(v).denominator == 1]
        ch, an = nmc(r, ans, w)
        q_ = "a의 값은?"
    else:
        ans = pt(P)
        wl = [pt((P[1], P[0])), pt((-P[0], P[1])), pt((P[0], -P[1])), pt((P[0] + 1, P[1])), pt((P[0], P[1] + 1)), pt((0, P[0] + P[1]))]
        ch, an = strmc(r, ans, wl)
        q_ = "이 점의 좌표는?"
    return dict(type="mc", prompt="점 (%s, %s)이(가) %s 위의 점일 때, %s" % (ex(p, q), ex(m, n), axis, q_), choices=ch, answer=an,
                why="%s 위의 점은 %s좌표가 0이므로 %s = 0, a = %d. 점의 좌표는 %s." % (axis, "y" if axis == "x축" else "x", ex(m, n) if axis == "x축" else ex(p, q), a, pt(P)),
                topic="좌표축 위의 점", level="하")


def q5(r):
    while True:
        kind = r.choice(["x축", "y축", "원점"])
        x0, y0 = r.randint(-7, 7), r.randint(-7, 7)
        if x0 == 0 or y0 == 0:
            continue
        T = {"x축": (x0, -y0), "y축": (-x0, y0), "원점": (-x0, -y0)}[kind]
        p, q = r.choice([1, 2, 3]), r.randint(-5, 5)
        m, n = r.choice([1, 2]), r.randint(-5, 5)
        a = F(x0 - q, p); b = F(T[1] - n, m)            # A(pa + q, y0), B(T0, mb + n)
        if a.denominator == 1 and b.denominator == 1 and q and n and a and b:
            break
    a, b = int(a), int(b)
    def ex(c, d, v):
        return (v if c == 1 else "%d%s" % (c, v)) + (" + %d" % d if d > 0 else " - %d" % -d)
    ans = a + b
    wT = {"x축": (-x0, y0), "y축": (x0, -y0), "원점": (x0, y0)}[kind]
    wa, wb = F(x0 - q, p), F(wT[1] - n, m)
    w = [wa + wb, -ans, ans + 1, ans - 1, ans + 2]
    w = [v for v in w if F(v).denominator == 1]
    ch, an = nmc(r, ans, w)
    return dict(type="mc", prompt="두 점 A(%s, %d), B(%d, %s)이(가) %s에 대하여 대칭일 때, a + b의 값은?" % (ex(p, q, "a"), y0, T[0], ex(m, n, "b"), kind),
                choices=ch, answer=an,
                why="%s에 대하여 대칭인 점은 %s. %s = %d에서 a = %d, %s = %d에서 b = %d, a + b = %d." % (kind, {"x축": "y좌표의 부호만", "y축": "x좌표의 부호만", "원점": "x, y좌표의 부호가 모두"}[kind] + " 바뀐다",
                                                                                         ex(p, q, "a"), x0, a, ex(m, n, "b"), T[1], b, ans), topic="대칭인 점의 좌표", level="중")


EXPR = [("ab", lambda a, b: a * b), ("a + b", None), ("a - b", lambda a, b: a - b), ("b - a", lambda a, b: b - a), ("-a", lambda a, b: -a), ("-b", lambda a, b: -b),
        ("[[a/b]]", lambda a, b: F(a, b)), ("a^2", lambda a, b: a * a), ("-ab", lambda a, b: -a * b), ("b^2", lambda a, b: b * b)]


def q6(r):
    samp = [(x, y) for x in range(-5, 6) for y in range(-5, 6) if x and y]
    while True:
        k = r.choice([1, 2, 3, 4])
        good = [(n1, f1, n2, f2) for n1, f1 in EXPR for n2, f2 in EXPR if f1 and f2 and n1 != n2]
        n1, f1, n2, f2 = r.choice(good)
        qs = {quad(f1(a, b), f2(a, b)) for a, b in samp if quad(a, b) == k}
        if len(qs) == 1:
            ans = qs.pop()
            if ans != 0:
                break
    ch = [QN[1], QN[2], QN[3], QN[4], QN[0]]
    return dict(type="mc", prompt="점 (a, b)가 %s 위의 점일 때, 점 (%s, %s)는 어디에 있는 점인가?" % (QN[k], n1, n2), choices=ch, answer=str(ch.index(QN[ans]) + 1),
                why="a %s 0, b %s 0이므로 %s %s 0, %s %s 0 → %s." % (">" if k in (1, 4) else "<", ">" if k in (1, 2) else "<", n1, ">" if ans in (1, 4) else "<", n2, ">" if ans in (1, 2) else "<", QN[ans]),
                topic="사분면과 부호", level="중")


def q7(r):
    while True:
        P = [(r.randint(-4, 4), r.randint(-4, 4)) for _ in range(3)]
        S = area(P)
        if S >= 6 and len(set(P)) == 3 and len({x for x, _ in P}) == 3 and len({y for _, y in P}) >= 2:
            break
    xs = [x for x, _ in P]; ys = [y for _, y in P]
    box = (max(xs) - min(xs)) * (max(ys) - min(ys))
    w = [S * 2, F(box), S + 1, S - 1, F(box, 2)]
    ch, an = nmc(r, S, w, lo=0)
    nm = "ABC"
    return dict(type="mc", prompt="좌표평면 위의 세 점 A%s, B%s, C%s를 꼭짓점으로 하는 삼각형 ABC의 넓이는?" % tuple(pt(p) for p in P),
                choices=ch, answer=an,
                why="세 점을 둘러싼 직사각형(넓이 %d)에서 바깥 직각삼각형들의 넓이를 빼면 %s." % (box, plain(S)), topic="좌표평면 위의 도형의 넓이", level="중")


def q8(r):
    # 물통 물의 높이: 채우기 → 멈춤 → 빼기
    while True:
        t1 = r.choice([5, 10, 15]); h1 = r.choice([20, 30, 40, 50, 60])
        t2 = t1 + r.choice([5, 10, 15]); t3 = t2 + r.choice([10, 15, 20, 25])
        h3 = r.choice([0, 10, 20])
        if h3 < h1 and t3 <= 50:
            break
    pts = [(0, 0), (t1, h1), (t2, h1), (t3, h3)]
    ask = r.choice(["멈춤", "빼는 시간", "줄어든 높이"])
    if ask == "멈춤":
        ans = t2 - t1; q = "물의 높이가 변하지 않은 시간은 몇 분 동안인가?"; u = "분"; w = [t1, t2, t3 - t2, ans + 5, ans - 5 if ans > 5 else ans + 10]
    elif ask == "빼는 시간":
        ans = t3 - t2; q = "물의 높이가 낮아진 시간은 몇 분 동안인가?"; u = "분"; w = [t3, t2, t2 - t1, ans + 5, ans - 5]
    else:
        ans = h1 - h3; q = "물의 높이가 가장 높을 때와 %d분 후의 물의 높이의 차는 몇 cm인가?" % t3; u = " cm"; w = [h1, h3 if h3 else h1 + 10, ans + 10, ans - 10, h1 + h3]
    assert at(pts, (t1 + t2) / F(2)) == h1
    ch, an = nmc(r, ans, w, lo=0)
    return dict(type="mc", prompt="다음 그래프는 물통에 물을 넣기 시작하여 x분 후의 물의 높이를 y cm라 할 때, x와 y 사이의 관계를 나타낸 것이다. %s" % q,
                figure=graph_svg([("", pts)], t3 + 5, h1 + 10, [t1, t2, t3], sorted({h1, h3} - {0}), "x(분)", "y(cm)", W=220, H=110),
                choices=[c + u for c in ch], answer=an,
                why="그래프가 수평인 구간(%d분~%d분)은 높이가 변하지 않고, %d분~%d분은 높이가 %d cm에서 %d cm로 낮아진다." % (t1, t2, t2, t3, h1, h3), topic="그래프의 해석", level="중")


def walk(r):
    while True:
        t1 = r.choice([10, 15, 20]); d1 = r.choice([600, 800, 900, 1000, 1200, 1500])
        t2 = t1 + r.choice([5, 10, 15]); t3 = t2 + r.choice([10, 15, 20, 30])
        if (d1 * 1) % (t3 - t2) == 0 and d1 % t1 == 0 and t3 <= 60:
            return [(0, 0), (t1, d1), (t2, d1), (t3, 0)]


def q9(r):
    pts = walk(r)
    (t0, _), (t1, d1), (t2, _), (t3, _) = pts
    v1, v2 = d1 // t1, d1 // (t3 - t2)
    G = [[("출발한 지 %d분 동안 이동한 거리는 %d m이다." % (t1, d1), True), ("출발한 지 %d분 동안 이동한 거리는 %d m이다." % (t1, d1 // 2), False)],
         [("도중에 멈추어 있었던 시간은 %d분이다." % (t2 - t1), True), ("도중에 멈추어 있었던 시간은 %d분이다." % t2, False)],
         [("집으로 돌아올 때의 속력은 분속 %d m이다." % v2, True), ("집으로 돌아올 때의 속력은 분속 %d m이다." % (v2 + (10 if v2 >= 50 else 5)), False)],
         [("집에 다시 도착한 것은 출발한 지 %d분 후이다." % t3, True), ("집에 다시 도착한 것은 출발한 지 %d분 후이다." % (t3 - t2), False)],
         [("이동한 거리는 모두 %d m이다." % (2 * d1), True), ("이동한 거리는 모두 %d m이다." % d1, False)]]
    if v1 != v2:
        G.append([("갈 때의 속력이 돌아올 때의 속력보다 빠르다.", v1 > v2), ("돌아올 때의 속력이 갈 때의 속력보다 빠르다.", v2 > v1)])
    while True:
        pick = [r.choice(g) for g in r.sample(G, 3)]
        if any(t for _, t in pick):
            break
    opts, a, box = bogi(r, pick)
    return dict(type="mc", prompt="다음 그래프는 민수가 집에서 출발하여 x분 동안 이동했을 때 집으로부터 떨어진 거리를 y m라 할 때, x와 y 사이의 관계를 나타낸 것이다. 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                figure=graph_svg([("", pts)], t3 + 5, d1 + 200, [t1, t2, t3], [d1], "x(분)", "y(m)", W=220, H=110), box=box, choices=opts, answer=a,
                why="0~%d분: 분속 %d m로 %d m 이동, %d~%d분: 멈춤, %d~%d분: 분속 %d m로 집에 돌아옴(총 %d m)." % (t1, v1, d1, t1, t2, t2, t3, v2, 2 * d1),
                topic="그래프의 해석", level="상")


def q10(r):
    while True:
        a, b = r.randint(-4, 4), r.randint(-4, 4)          # A(a, b), B = 원점 대칭(-a, -b)
        c = (r.randint(-4, 4), r.randint(-4, 4))
        if a and b and c not in ((a, b), (-a, -b)):
            S = area([(a, b), (-a, -b), c])
            if S >= 4:
                break
    p = r.choice([1, 2]); q = r.randint(-3, 3)
    # A(p m + q, b), B(-a, n) with m = (a - q)/p
    m = F(a - q, p)
    if m.denominator != 1:
        q = a - p; m = F(1)
    m = int(m)
    ex = ("m" if p == 1 else "%dm" % p) + ("" if q == 0 else (" + %d" % q if q > 0 else " - %d" % -q))
    w = [S * 2, S + 1, S - 1, area([(a, b), (-a, b), c]), area([(a, b), (a, -b), c])]
    ch, an = nmc(r, S, w, lo=0)
    return dict(type="mc", prompt="두 점 A(%s, %d), B(%d, n)은 원점에 대하여 대칭이다. 점 C%s에 대하여 삼각형 ABC의 넓이는?" % (ex, b, -a, pt(c)),
                choices=ch, answer=an, why="원점 대칭이므로 %s = %d, n = %d. A%s, B%s, C%s(으)로 넓이를 구하면 %s." % (ex, a, -b, pt((a, b)), pt((-a, -b)), pt(c), plain(S)),
                topic="대칭인 점과 도형의 넓이", level="상")


def q11(r):
    s = {"a": -1, "b": 1, "c": 1, "d": -1}           # P(a, b) 제2사분면, Q(c, d) 제4사분면
    pool = {"a": lambda a, b, c, d: a, "b": lambda a, b, c, d: b, "c": lambda a, b, c, d: c, "d": lambda a, b, c, d: d,
            "ac": lambda a, b, c, d: a * c, "bd": lambda a, b, c, d: b * d, "ad": lambda a, b, c, d: a * d, "bc": lambda a, b, c, d: b * c,
            "a - c": lambda a, b, c, d: a - c, "c - a": lambda a, b, c, d: c - a, "b - d": lambda a, b, c, d: b - d, "d - b": lambda a, b, c, d: d - b,
            "-a": lambda a, b, c, d: -a, "-d": lambda a, b, c, d: -d, "[[a/d]]": lambda a, b, c, d: F(a, d), "[[c/b]]": lambda a, b, c, d: F(c, b)}
    vals = [1, 2, 3]
    samp = [(-x, y, z, -w) for x in vals for y in vals for z in vals for w in vals]
    def q_of(e1, e2):
        qs = {quad(pool[e1](*t), pool[e2](*t)) for t in samp}
        return qs.pop() if len(qs) == 1 else None
    while True:
        tq = r.choice([1, 2, 3, 4])
        pairs = [(e1, e2) for e1 in pool for e2 in pool if e1 != e2]
        r.shuffle(pairs)
        right = next((p for p in pairs if q_of(*p) == tq), None)
        wr = [p for p in pairs if q_of(*p) not in (None, tq)][:4]
        if right and len(wr) == 4:
            break
    fmt = lambda p: "(%s, %s)" % p
    ch, an = strmc(r, fmt(right), [fmt(p) for p in wr])
    return dict(type="mc", prompt="점 P(a, b)는 제2사분면 위의 점이고 점 Q(c, d)는 제4사분면 위의 점일 때, 다음 중 %s 위의 점은?" % QN[tq], choices=ch, answer=an,
                why="a < 0, b > 0, c > 0, d < 0이므로 각 좌표의 부호를 정하면 %s만 %s 위에 있다." % (fmt(right), QN[tq]), topic="사분면과 부호", level="상")


def q12(r):
    while True:
        D = r.choice([1200, 1500, 1800, 2000, 2400, 3000])
        TA = r.choice([20, 24, 25, 30, 40])
        s = r.choice([4, 5, 6, 8, 10])
        TB = r.choice([k for k in range(s + 5, TA) if D % (k - s) == 0] or [0])
        if not TB:
            continue
        vA, vB = F(D, TA), F(D, TB - s)
        t = vB * s / (vB - vA)
        if vA.denominator == 1 and vB.denominator == 1 and t.denominator == 1 and s < t < TB:
            break
    t = int(t)
    A = [(0, 0), (TA, D)]; B = [(0, 0), (s, 0), (TB, D)]
    assert at(A, t) == at(B, t)
    ask = r.choice(["만남", "거리"])
    if ask == "만남":
        ans = t; u = "분 후"; q = "B가 A를 따라잡는 것은 A가 출발한 지 몇 분 후인가?"
        w = [t + 2, t - 2, TA - TB, s * 2, t + 4]
    else:
        ans = int(D - at(A, TB)); u = " m"; q = "B가 도서관에 도착했을 때, A는 도서관까지 몇 m 남아 있는가?"
        w = [int(at(A, TB)), ans + 100, ans - 100, D - int(vA) * (TB - s), ans + 200]
    ch, an = nmc(r, ans, w, lo=0)
    return dict(type="mc", prompt="다음 그래프는 A가 집에서 출발한 지 x분 후 집에서 도서관 쪽으로 떨어진 거리를 y m라 할 때, A와 B가 같은 길로 집에서 도서관까지 가는 모습을 나타낸 것이다. B는 A보다 %d분 늦게 출발하였다. %s (단, 두 사람의 속력은 각각 일정하다.)" % (s, q),
                figure=graph_svg([("A", A), ("B", B)], TA + 4, D + 300, [s, TB, TA], [D], "x(분)", "y(m)"), choices=[c + u for c in ch], answer=an,
                why="A는 분속 %d m, B는 분속 %d m. %s" % (vA, vB, "%d(x - %d) = %dx에서 x = %d." % (vB, s, vA, t) if ask == "만남" else "%d분일 때 A는 %d m 이동, 남은 거리 %d m." % (TB, at(A, TB), ans)),
                topic="두 그래프의 해석", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        P = [(r.randint(-4, -1), r.randint(1, 4)), (r.randint(-4, -1), r.randint(-4, -1)), (r.randint(1, 4), r.randint(-4, -1)), (r.randint(1, 4), r.randint(1, 4))]
        S = area(P)
        conv = all(((P[(i + 1) % 4][0] - P[i][0]) * (P[(i + 2) % 4][1] - P[i][1]) - (P[(i + 1) % 4][1] - P[i][1]) * (P[(i + 2) % 4][0] - P[i][0])) > 0 for i in range(4))
        if conv and S >= 10:
            break
    return dict(type="short", prompt="좌표평면 위의 네 점 A%s, B%s, C%s, D%s를 꼭짓점으로 하는 사각형 ABCD의 넓이를 구하시오." % tuple(pt(p) for p in P),
                answer=plain(S), accept=[plain(S), fs(S)] + ([str(float(S))] if S.denominator == 2 else []),
                why="사각형을 둘러싼 직사각형에서 바깥 직각삼각형들의 넓이를 빼면 %s." % plain(S), topic="좌표평면 위의 도형의 넓이", level="중")


def s14(r):
    while True:
        kind = r.choice(["x축", "y축"])
        x0, y0 = r.randint(-6, 6), r.randint(-6, 6)
        if not x0 or not y0:
            continue
        B = (x0, -y0) if kind == "x축" else (-x0, y0)
        p, q, m, n = r.choice([1, 2, 3]), r.randint(-5, 5), r.choice([2, 3]), r.randint(-5, 5)
        a = F(x0 - q, p); b = F(B[1] - n, m)
        if a.denominator == 1 and b.denominator == 1 and q and n and a and b:
            break
    a, b = int(a), int(b)
    S = area([(x0, y0), B, (0, 0)])
    def ex(c, d, v):
        return (v if c == 1 else "%d%s" % (c, v)) + (" + %d" % d if d > 0 else " - %d" % -d)
    prompt = ("두 점 A(%s, %d), B(%d, %s)이(가) %s에 대하여 대칭일 때, 상수 a, b의 값과 삼각형 AOB의 넓이를 각각 구하시오. (단, 점 O는 원점이다.) (풀이 과정을 쓰시오.)"
              % (ex(p, q, "a"), y0, B[0], ex(m, n, "b"), kind))
    return dict(type="essay", prompt=prompt, answer="a = %d, b = %d, 넓이 %s" % (a, b, plain(S)), h=48,
                model="%s에 대하여 대칭이면 %s. %s = %d에서 a = %d, %s = %d에서 b = %d. A%s, B%s이므로 삼각형 AOB의 넓이는 [[1/2]] × %d × %d = %s."
                      % (kind, "x좌표는 같고 y좌표의 부호가 반대" if kind == "x축" else "y좌표는 같고 x좌표의 부호가 반대", ex(p, q, "a"), x0, a, ex(m, n, "b"), B[1], b,
                         pt((x0, y0)), pt(B), 2 * abs(y0) if kind == "x축" else 2 * abs(x0), abs(x0) if kind == "x축" else abs(y0), plain(S)),
                keyPoints=["대칭인 점의 좌표 관계", "a = %d, b = %d" % (a, b), "넓이 %s" % plain(S)],
                rubric=[{"text": "%s 대칭인 점의 좌표 관계로 식을 세움" % kind, "points": 2}, {"text": "a = %d, b = %d" % (a, b), "points": 3},
                        {"text": "삼각형 AOB의 넓이 %s" % plain(S), "points": 3}],
                topic="대칭인 점과 넓이", level="중상")


def s15(r):
    while True:
        t1 = r.choice([4, 5, 6, 8, 10]); h1 = r.choice([12, 15, 20, 24, 30])
        t2 = t1 + r.choice([4, 5, 6, 10]); h2 = h1 + r.choice([10, 15, 20, 30])
        if h1 % t1 == 0 and (h2 - h1) % (t2 - t1) == 0 and h1 // t1 != (h2 - h1) // (t2 - t1):
            break
    pts = [(0, 0), (t1, h1), (t2, h2)]
    v1, v2 = h1 // t1, (h2 - h1) // (t2 - t1)
    H = r.choice([k for k in range(h1 + 1, h2) if (k - h1) % v2 == 0])
    tH = t1 + (H - h1) // v2
    assert at(pts, tH) == H
    prompt = ("다음 그래프는 빈 물통에 물을 넣기 시작한 지 x분 후의 물의 높이를 y cm라 할 때, x와 y 사이의 관계를 나타낸 것이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 처음 %d분 동안 물의 높이는 1분에 몇 cm씩 높아졌는지 구하시오.\n(2) 물의 높이가 %d cm가 되는 것은 물을 넣기 시작한 지 몇 분 후인지 구하시오.") % (t1, H)
    return dict(type="essay", prompt=prompt, figure=graph_svg([("", pts)], t2 + 2, h2 + 5, [t1, t2], [h1, h2], "x(분)", "y(cm)", W=210, H=118),
                answer="(1) %d cm (2) %d분 후" % (v1, tH), h=50,
                model="(1) %d분 동안 %d cm 높아졌으므로 1분에 %d ÷ %d = %d (cm)씩. (2) %d분 후부터 %d분 후까지 %d cm 높아졌으므로 1분에 %d cm씩 높아진다. %d cm에서 %d cm까지 %d cm 더 높아져야 하므로 %d ÷ %d = %d(분)이 더 걸린다. 따라서 %d + %d = %d(분 후)."
                      % (t1, h1, h1, t1, v1, t1, t2, h2 - h1, v2, h1, H, H - h1, H - h1, v2, (H - h1) // v2, t1, (H - h1) // v2, tH),
                keyPoints=["(1) %d cm" % v1, "%d분 이후 1분에 %d cm" % (t1, v2), "(2) %d분 후" % tH],
                rubric=[{"text": "그래프에서 %d분 동안 %d cm 높아짐을 읽음" % (t1, h1), "points": 2}, {"text": "(1) 1분에 %d cm" % v1, "points": 2},
                        {"text": "%d분 이후 1분에 %d cm씩 높아짐을 구함" % (t1, v2), "points": 3}, {"text": "(2) %d분 후" % tH, "points": 3}],
                topic="그래프의 해석", level="상")


def s16(r):
    while True:
        x1, y1, y2 = r.randint(-5, -1), r.randint(1, 6), r.randint(-5, -1)
        a = r.randint(2, 7)
        S = (a - x1) * (y1 - y2)
        if S <= 120:
            break
    rect = [(x1, y1), (x1, y2), (a, y2), (a, y1)]
    assert area(rect) == S
    assert [t for t in range(1, 50) if (t - x1) * (y1 - y2) == S] == [a]
    inside = sum(1 for x in range(-20, 21) for y in range(-20, 21) if x1 < x < a and y2 < y < y1)
    onaxis = sum(1 for x in range(-20, 21) for y in range(-20, 21) if x1 < x < a and y2 < y < y1 and quad(x, y) == 0)
    ask = r.choice(["내부", "사분면"])
    if ask == "내부":
        q2 = "(2) 직사각형 ABCD의 내부에 있는 점 중에서 x좌표와 y좌표가 모두 정수인 점의 개수를 구하시오. (단, 변 위의 점은 제외한다.)"
        ans2 = inside
        m2 = "내부의 점은 x좌표가 %d부터 %d까지 %d개, y좌표가 %d부터 %d까지 %d개이므로 %d × %d = %d(개)." % (x1 + 1, a - 1, a - x1 - 1, y2 + 1, y1 - 1, y1 - y2 - 1, a - x1 - 1, y1 - y2 - 1, inside)
        r2 = "x좌표, y좌표가 될 수 있는 정수의 개수 %d개, %d개" % (a - x1 - 1, y1 - y2 - 1)
    else:
        q2 = "(2) 직사각형 ABCD의 내부에 있는 점 중에서 x좌표와 y좌표가 모두 정수이고 어느 사분면에도 속하지 않는 점의 개수를 구하시오. (단, 변 위의 점은 제외한다.)"
        ans2 = onaxis
        nx, ny = a - x1 - 1, y1 - y2 - 1
        assert onaxis == nx + ny - 1
        m2 = "어느 사분면에도 속하지 않는 점은 좌표축 위의 점이다. x축 위의 점 %d개, y축 위의 점 %d개이고 원점이 두 번 세어졌으므로 %d + %d - 1 = %d(개)." % (nx, ny, nx, ny, onaxis)
        r2 = "좌표축 위의 점임을 알고 x축 위 %d개, y축 위 %d개를 셈" % (nx, ny)
    prompt = ("좌표평면 위의 네 점 A%s, B%s, C(a, %d), D(a, %d)를 꼭짓점으로 하는 직사각형 ABCD의 넓이가 %d일 때, 다음 물음에 답하시오. (단, a > 0) (풀이 과정을 쓰시오.)\n"
              "(1) a의 값을 구하시오.\n%s") % (pt(rect[0]), pt(rect[1]), y2, y1, S, q2)
    return dict(type="essay", prompt=prompt, answer="(1) a = %d (2) %d개" % (a, ans2), h=72,
                model="(1) 가로의 길이는 a - (%d) = a + %d, 세로의 길이는 %d - (%d) = %d이므로 %d(a + %d) = %d, a = %d. (2) %s" % (x1, -x1, y1, y2, y1 - y2, y1 - y2, -x1, S, a, m2),
                keyPoints=["가로 a + %d, 세로 %d" % (-x1, y1 - y2), "a = %d" % a, "(2) %d개" % ans2],
                rubric=[{"text": "가로의 길이 a + %d, 세로의 길이 %d을(를) 구함" % (-x1, y1 - y2), "points": 3}, {"text": "넓이에 대한 방정식을 세움", "points": 2},
                        {"text": "(1) a = %d" % a, "points": 3}, {"text": r2, "points": 3}, {"text": "(2) %d개" % ans2, "points": 3}],
                topic="좌표평면 위의 도형", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
