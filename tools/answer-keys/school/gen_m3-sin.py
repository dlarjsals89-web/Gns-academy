#!/usr/bin/env python3
"""중3-05 삼각비 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 10)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math, re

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


META = dict(unit="m3-sin", tag="중3-05", title="삼각비", grade="중3")


# ---------------------------------------------------------------- 수: a + b√2 + c√3 + d√6 (분수 계수)
class Q:
    MUL = {(1, 1): (1, 1), (1, 2): (1, 2), (1, 3): (1, 3), (1, 6): (1, 6), (2, 2): (2, 1), (2, 3): (1, 6), (2, 6): (2, 3),
           (3, 3): (3, 1), (3, 6): (3, 2), (6, 6): (6, 1)}

    def __init__(self, d=None):
        self.d = {k: F(v) for k, v in (d or {}).items() if v != 0}

    @staticmethod
    def of(x, m=1):
        return Q({m: x})

    def __add__(self, o):
        o = o if isinstance(o, Q) else Q.of(o)
        d = dict(self.d)
        for k, v in o.d.items():
            d[k] = d.get(k, 0) + v
        return Q(d)

    __radd__ = __add__

    def __neg__(self):
        return Q({k: -v for k, v in self.d.items()})

    def __sub__(self, o):
        return self + (-(o if isinstance(o, Q) else Q.of(o)))

    def __rsub__(self, o):
        return Q.of(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Q) else Q.of(o)
        d = {}
        for k1, v1 in self.d.items():
            for k2, v2 in o.d.items():
                c, k = Q.MUL[tuple(sorted((k1, k2)))]
                d[k] = d.get(k, 0) + v1 * v2 * c
        return Q(d)

    __rmul__ = __mul__

    def inv(self):
        ks = [k for k in self.d if k != 1]
        assert len(ks) <= 1, "한 종류의 근호만 역수 가능"
        if not ks:
            return Q.of(1 / self.d[1])
        m = ks[0]; a, b = self.d.get(1, F(0)), self.d[m]
        den = a * a - m * b * b
        return Q({1: a / den, m: -b / den})

    def __truediv__(self, o):
        o = o if isinstance(o, Q) else Q.of(o)
        return self * o.inv()

    def __eq__(self, o):
        o = o if isinstance(o, Q) else Q.of(o)
        return self.d == o.d

    def __hash__(self):
        return hash(tuple(sorted(self.d.items())))

    def __float__(self):
        return float(sum(float(v) * math.sqrt(k) for k, v in self.d.items()))

    def show(self, plain_=False):
        if not self.d:
            return "0"
        den = 1
        for v in self.d.values():
            den = den * v.denominator // math.gcd(den, v.denominator)
        parts = []
        for k in (1, 2, 3, 6):
            if k in self.d:
                n = int(self.d[k] * den)
                if k == 1:
                    t = str(abs(n))
                else:
                    t = ("" if abs(n) == 1 else str(abs(n))) + ("√%d" % k if plain_ else "√{%d}" % k)
                parts.append((n < 0, t))
        if parts[0][0] and any(not ng for ng, _ in parts):     # −10 + 10√3 → 10√3 − 10 (양수 항을 앞에)
            parts = [x for x in parts if not x[0]] + [x for x in parts if x[0]]
        s = ""
        for i, (neg, t) in enumerate(parts):
            s += (("−" if neg else "") + t) if i == 0 else ((" − " if neg else " + ") + t)
        if den == 1:
            return s
        if len(parts) == 1 and parts[0][0]:
            inner = parts[0][1]
            return ("−%s/%d" % (inner, den)) if plain_ else "−[[%s/%d]]" % (inner, den)
        return ("(%s)/%d" % (s, den) if len(parts) > 1 else "%s/%d" % (s, den)) if plain_ else "[[%s/%d]]" % (s, den)

    def txt(self):
        return self.show(True)


R2, R3 = Q.of(1, 2), Q.of(1, 3)
H = F(1, 2)
SIN = {0: Q.of(0), 30: Q.of(H), 45: Q.of(H, 2), 60: Q.of(H, 3), 90: Q.of(1)}
COS = {0: Q.of(1), 30: Q.of(H, 3), 45: Q.of(H, 2), 60: Q.of(H), 90: Q.of(0)}
TAN = {0: Q.of(0), 30: Q.of(F(1, 3), 3), 45: Q.of(1), 60: Q.of(1, 3)}
TRIG = {"sin": SIN, "cos": COS, "tan": TAN}
for t, tb in TRIG.items():          # 표와 실제 값 대조
    for a, v in tb.items():
        assert abs(float(v) - getattr(math, t)(math.radians(a))) < 1e-9
SINA = {120: SIN[60], 135: SIN[45], 150: SIN[30]}


def sinq(a):
    return SIN.get(a) or SINA[a]


def mcq(r, ans, wrongs):
    """Q 값 보기 → 값 순 정렬. 정답 자리(①~⑤)를 먼저 고르게 뽑고, 정답보다 작은 오답·큰 오답을 그 수만큼 고른다.
    주어진 오답(학생 실수 유형)을 먼저 쓰고, 한쪽이 모자랄 때만 정답의 배수(양수일 때)·이웃한 정수로 채운다."""
    extra = []
    if float(ans) > 0:
        if set(ans.d) == {1} and ans.d[1].denominator == 1:
            n = int(ans.d[1])
            extra += [Q.of(n + d) for d in (-1, 1, -2, 2, -3, 3, -4, 4) if n + d > 0]
        extra += [ans * Q.of(f) for f in (F(1, 2), 2, F(3, 2), F(2, 3), 3, F(1, 3), F(4, 3), F(3, 4), 4)]
    cand = []
    for w in list(wrongs) + extra:
        if abs(float(w) - float(ans)) > 1e-9 and all(abs(float(w) - float(o)) > 1e-9 for o in cand):
            cand.append(w)
    lows = [w for w in cand if float(w) < float(ans)]; highs = [w for w in cand if float(w) > float(ans)]
    t = r.randrange(5)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = [ans] + lows[:t] + highs[:4 - t]
    assert len(opts) == 5, (ans.txt(), [w.txt() for w in wrongs])
    opts.sort(key=float)
    return [o.show() for o in opts], str(opts.index(ans) + 1)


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


def kp(s):
    s = re.sub(r"√\{([0-9a-z]+)\}", r"√\1", s)
    s = re.sub(r"√\{(.+?)\}", r"√(\1)", s)
    return re.sub(r"\[\[(.+?)/(.+?)\]\]", lambda m: (m.group(1) if re.fullmatch(r"[0-9√]+", m.group(1)) else "(" + m.group(1) + ")") + "/" + m.group(2), s)


def keyfix(g):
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


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>'
            % (w, h, w, h, body))


def tri_svg(P, labels, sides=(), angles=(), right=None, W=200, Hh=130, extra=""):
    """P: 꼭짓점 좌표(수학 좌표) 딕셔너리, labels: 꼭짓점 글자 위치 오프셋, sides: (점1, 점2, 글자, 바깥쪽 방향), angles: (꼭짓점, 이웃1, 이웃2, 글자)"""
    xs = [p[0] for p in P.values()]; ys = [p[1] for p in P.values()]
    sc = min((W - 40) / (max(xs) - min(xs) or 1), (Hh - 36) / (max(ys) - min(ys) or 1))
    X = lambda p: (20 + (p[0] - min(xs)) * sc, Hh - 18 - (p[1] - min(ys)) * sc)
    b = []
    return X, sc, b


def poly_svg(pts, closed=True):
    return '<polyline points="%s" fill="none" stroke="#000" stroke-width="1.3"/>' % " ".join("%.1f,%.1f" % p for p in (pts + [pts[0]] if closed else pts))


def mapper(P, W, Hh, pad=22):
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    sc = min((W - 2 * pad) / ((max(xs) - min(xs)) or 1), (Hh - 2 * pad) / ((max(ys) - min(ys)) or 1))
    ox = (W - (max(xs) - min(xs)) * sc) / 2
    return lambda p: (ox + (p[0] - min(xs)) * sc, Hh - pad - (p[1] - min(ys)) * sc)


def label(p, t, dx, dy):
    return '<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (p[0] + dx, p[1] + dy, t)


def mid_label(p, q, t, away, d=None):
    """변 pq 의 가운데 바깥쪽(away 반대쪽)에 글자. 변에 수직인 방향으로 밀고, 옆으로 밀 때는 글자 시작/끝을 맞춰 변과 겹치지 않게 한다."""
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    nx, ny = -(q[1] - p[1]), q[0] - p[0]
    n = math.hypot(nx, ny) or 1
    nx, ny = nx / n, ny / n
    if nx * (mx - away[0]) + ny * (my - away[1]) < 0:
        nx, ny = -nx, -ny
    anchor = "start" if nx > 0.35 else "end" if nx < -0.35 else "middle"
    if d is None:
        d = 6 if anchor != "middle" else 9
    yy = my + ny * d + (4 if abs(ny) < 0.35 else (9 if ny > 0 else -1))
    return '<text x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (mx + nx * d, yy, anchor, t)


def ang_label(v, p, q, t, d=None):
    a1 = math.atan2(p[1] - v[1], p[0] - v[0]); a2 = math.atan2(q[1] - v[1], q[0] - v[0])
    if d is None:      # 각이 좁을수록 꼭짓점에서 멀리(두 변 사이에 글자가 들어가게), 둔각이면 가까이
        th = abs(a1 - a2); th = min(th, 2 * math.pi - th)
        d = max(13, min(34, 9 / math.tan(max(th, 0.2) / 2) + 8))
    mx, my = math.cos(a1) + math.cos(a2), math.sin(a1) + math.sin(a2)
    n = math.hypot(mx, my) or 1
    return '<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (v[0] + mx / n * d, v[1] + my / n * d + 4, t)


def right_mark(v, p, q, s=7):
    a = ((p[0] - v[0]), (p[1] - v[1])); b = ((q[0] - v[0]), (q[1] - v[1]))
    na, nb = math.hypot(*a), math.hypot(*b)
    a = (a[0] / na * s, a[1] / na * s); b = (b[0] / nb * s, b[1] / nb * s)
    return '<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#000"/>' % (v[0] + a[0], v[1] + a[1], v[0] + a[0] + b[0], v[1] + a[1] + b[1], v[0] + b[0], v[1] + b[1])


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (20, 21, 29)]


# ---------------------------------------------------------------- 선택형
def q1(r):
    a, b, c = r.choice(TRIPLES)
    if r.random() < 0.5:
        a, b = b, a
    # C = 직각, BC = a (A의 대변), AC = b, AB = c
    known = r.choice([("AB", "BC"), ("AB", "AC"), ("BC", "AC")])
    L = {"BC": a, "AC": b, "AB": c}
    val = {("sin", "A"): F(a, c), ("cos", "A"): F(b, c), ("tan", "A"): F(a, b), ("sin", "B"): F(b, c), ("cos", "B"): F(a, c), ("tan", "B"): F(b, a)}
    cand = [(f, v, x) for f in ("sin", "cos", "tan") for v in ("A", "B") for x in {F(a, c), F(b, c), F(a, b), F(b, a)}]
    T = [x for x in cand if val[(x[0], x[1])] == x[2]]
    Fl = [x for x in cand if val[(x[0], x[1])] != x[2]]
    ans = r.choice(T)
    st = lambda x: "%s %s = %s" % (x[0], x[1], fs(x[2]))
    ch, an = mcs(r, st(ans), [st(x) for x in r.sample(Fl, len(Fl))])
    # 그림 (C 직각, 왼쪽 아래 B, 오른쪽 아래 C, 위 A)
    P = {"B": (0, 0), "C": (a, 0), "A": (a, b)}
    m = mapper(list(P.values()), 150, 88, 20)
    S = {k: m(v) for k, v in P.items()}
    body = poly_svg([S["A"], S["B"], S["C"]]) + right_mark(S["C"], S["B"], S["A"])
    body += label(S["A"], "A", 0, -5) + label(S["B"], "B", -8, 10) + label(S["C"], "C", 8, 10)
    cen = ((S["A"][0] + S["B"][0] + S["C"][0]) / 3, (S["A"][1] + S["B"][1] + S["C"][1]) / 3)
    ends = {"AB": ("A", "B"), "BC": ("B", "C"), "AC": ("A", "C")}
    for k in known:
        body += mid_label(S[ends[k][0]], S[ends[k][1]], str(L[k]), cen)
    return dict(type="mc", prompt="그림과 같이 ∠C = 90°인 직각삼각형 ABC에서 %s = %d, %s = %d일 때, 다음 중 옳은 것은?" % (known[0], L[known[0]], known[1], L[known[1]]),
                figure=svg(150, 88, body), choices=ch, answer=an,
                why="피타고라스 정리로 나머지 변을 구하면 BC = %d, AC = %d, AB = %d." % (a, b, c), topic="삼각비의 뜻", level="하")


def q2(r):
    a, b, c = r.choice(TRIPLES)
    if r.random() < 0.5:
        a, b = b, a
    g = math.gcd(a, c)
    sA, cA, tA = F(a, c), F(b, c), F(a, b)
    kind = r.choice(["sum", "prod", "diff"])
    if kind == "sum":
        ans, ex = cA + tA, "cos A + tan A"
        wr = [sA + tA, cA + F(b, a), sA + cA, cA * tA + 1, cA + tA + F(1, c)]
    elif kind == "prod":
        ans, ex = sA * tA, "sin A × tan A"
        wr = [cA * tA, sA * F(b, a), sA * cA, cA * F(b, a), sA * tA * 2]
    else:
        ans, ex = tA - sA, "tan A − sin A"
        wr = [tA - cA, F(b, a) - sA, cA - sA if cA != sA else F(1, c), sA - tA, tA + sA]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="0° < A < 90°이고 sin A = %s일 때, %s의 값은?" % (fs(sA), ex), choices=ch, answer=an,
                why="빗변 %d, 높이 %d인 직각삼각형을 그리면 밑변 %d. cos A = %s, tan A = %s." % (c, a, b, plain(cA), plain(tA)), topic="한 삼각비로 나머지 구하기", level="하")


def q3(r):
    while True:
        f1, f2, f3 = r.choice(["sin", "cos", "tan"]), r.choice(["sin", "cos"]), r.choice(["sin", "cos", "tan"])
        t1, t2, t3 = r.choice([30, 45, 60]), r.choice([30, 45, 60]), r.choice([30, 45, 60])
        sg = r.choice([1, -1])
        v = TRIG[f1][t1] * TRIG[f2][t2] + sg * TRIG[f3][t3]
        sw = {"sin": "cos", "cos": "sin", "tan": "tan"}
        w1 = TRIG[sw[f1]][t1] * TRIG[sw[f2]][t2] + sg * TRIG[sw[f3]][t3]
        w2 = TRIG[f1][t1] * TRIG[f2][t2] - sg * TRIG[f3][t3]
        w3 = TRIG[f1][t1] + TRIG[f2][t2] + sg * TRIG[f3][t3]
        w4 = TRIG[f1][90 - t1 if f1 != "tan" else t1] * TRIG[f2][t2] + sg * TRIG[f3][90 - t3 if f3 != "tan" else t3]
        w5 = v + Q.of(H)
        w6 = v * 2
        try:
            ch, an = mcq(r, v, [w1, w2, w3, w4, w5, w6])
        except AssertionError:
            continue
        break
    e = "%s %d° × %s %d° %s %s %d°" % (f1, t1, f2, t2, "+" if sg > 0 else "−", f3, t3)
    # 다른 방법(소수 계산)으로 확인
    num = getattr(math, f1)(math.radians(t1)) * getattr(math, f2)(math.radians(t2)) + sg * getattr(math, f3)(math.radians(t3))
    assert abs(num - float(v)) < 1e-9
    return dict(type="mc", prompt="%s의 값은?" % e, choices=ch, answer=an, why=kp("%s %d° = %s, %s %d° = %s, %s %d° = %s → %s" % (
        f1, t1, TRIG[f1][t1].show(), f2, t2, TRIG[f2][t2].show(), f3, t3, TRIG[f3][t3].show(), v.show())), topic="특수각의 삼각비", level="하")


def dec(x, k=4):
    x = F(x)
    n = round(x * 10 ** k)
    s = str(abs(n)).rjust(k + 1, "0")
    s = s[:-k] + "." + s[-k:]
    s = s.rstrip("0").rstrip(".")
    return s


def q4(r):
    t = r.randint(22, 68)
    angs = [t - 1, t, t + 1]
    tab = {a: {f: F(round(getattr(math, f)(math.radians(a)) * 10000), 10000) for f in ("sin", "cos", "tan")} for a in angs}
    h = r.choice([10, 20, 100, 50])
    kind = r.choice(["opp", "adj", "tan"])
    if kind == "opp":
        ans = h * tab[t]["sin"]; txt = "AB = %d, ∠B = %d°일 때, AC의 길이는?" % (h, t)
        wr = [h * tab[t]["cos"], h * tab[t]["tan"], h * tab[t + 1]["sin"], h * tab[t - 1]["sin"], h * tab[t]["sin"] / 10]
        why = "AC = %d sin %d° = %d × %s = %s." % (h, t, h, dec(tab[t]["sin"]), dec(ans))
    elif kind == "adj":
        ans = h * tab[t]["cos"]; txt = "AB = %d, ∠B = %d°일 때, BC의 길이는?" % (h, t)
        wr = [h * tab[t]["sin"], h * tab[t]["tan"], h * tab[t + 1]["cos"], h * tab[t - 1]["cos"], h * tab[t]["cos"] / 10]
        why = "BC = %d cos %d° = %d × %s = %s." % (h, t, h, dec(tab[t]["cos"]), dec(ans))
    else:
        ans = h * tab[t]["tan"]; txt = "BC = %d, ∠B = %d°일 때, AC의 길이는?" % (h, t)
        wr = [h * tab[t]["sin"], h * tab[t]["cos"], h * tab[t + 1]["tan"], h * tab[t - 1]["tan"], h * tab[t]["tan"] / 10]
        why = "AC = %d tan %d° = %d × %s = %s." % (h, t, h, dec(tab[t]["tan"]), dec(ans))
    ch, an = mc(r, ans, wr, fmt=dec)
    rows = [["%d°" % a] + ["%.4f" % tab[a][f] for f in ("sin", "cos", "tan")] for a in angs]   # 표는 소수 넷째 자리까지 그대로(0.8290)
    return dict(type="mc", prompt="∠C = 90°인 직각삼각형 ABC에서 %s (단, 아래 삼각비의 표를 이용한다.)" % txt,
                table={"head": ["각", "sin", "cos", "tan"], "rows": rows}, choices=ch, answer=an, why=why, topic="삼각비의 표", level="중")


def unit_fig(x_deg):
    s = 84 if x_deg <= 45 else 64      # 1쪽에 그림이 넷이라 작게(넘침 방지)
    W, Hh = int(28 + s * 1.15 + 20), int(22 + s * max(1.08, math.tan(math.radians(x_deg))) + 16)     # 점 C(높이 tan x)가 그림 안에 들어오게
    O = (28, Hh - 22)
    P = lambda x, y: (O[0] + x * s, O[1] - y * s)
    t = math.radians(x_deg)
    A = P(math.cos(t), math.sin(t)); B = P(math.cos(t), 0); D = P(1, 0); Cc = P(1, math.tan(t))
    b = ['<path d="M %.1f %.1f A %.1f %.1f 0 0 0 %.1f %.1f" fill="none" stroke="#000"/>' % (P(1, 0) + (s, s) + P(0, 1)),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (O + P(1.15, 0)),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (O + P(0, 1.08)),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (O + Cc),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (A + B),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (D + Cc),
         right_mark(B, O, A, 6), right_mark(D, O, Cc, 6),
         label(O, "O", -8, 12), label(A, "A", 0, -9), label(B, "B", 0, 13), label(D, "D", 6, 13), label(Cc, "C", 9, 2),
         label(P(0, 1), "1", -8, 4), ang_label(O, P(1, 0), A, "x", 22)]
    return svg(W, Hh, "".join(b))


def q5(r):
    x = r.choice([35, 40, 50, 55])
    t = math.radians(x)
    y = 90 - x
    seg = {"AB": math.sin(t), "OB": math.cos(t), "CD": math.tan(t), "OC": 1 / math.cos(t), "BD": 1 - math.cos(t)}
    val = {"sin x": math.sin(t), "cos x": math.cos(t), "tan x": math.tan(t), "sin y": math.sin(math.radians(y)), "cos y": math.cos(math.radians(y))}
    T, Fl = [], []
    for f, v in val.items():
        for sname, sv in seg.items():
            if sname in ("OC", "BD"):
                continue
            (T if abs(v - sv) < 1e-12 else Fl).append("%s = %s" % (f, sname))
    bad = r.choice(Fl)
    ch, an = mcs(r, bad, r.sample(T, len(T)))
    return dict(type="mc", prompt="그림과 같이 반지름의 길이가 1인 사분원에서 ∠AOB = x, ∠OAB = y라 할 때, 다음 중 옳지 않은 것은? (단, AB ⊥ OD, CD ⊥ OD)",
                figure=unit_fig(x), choices=ch, answer=an,
                why="OA = OD = 1이므로 sin x = AB, cos x = OB, tan x = [[CD/OD]] = CD, sin y = OB, cos y = AB.", topic="사분원과 삼각비", level="중")


def q6(r):
    a1, a2 = sorted(r.sample(range(10, 81, 5), 2))
    b1 = r.choice([20, 25, 35, 40]); b2 = 90 - b1
    pool = [
        ("sin 0° + cos 0° = 1", math.sin(0) + math.cos(0) == 1),
        ("tan 45° = 1", True), ("cos 90° = 1", False), ("sin 90° = 0", False),
        ("sin %d° < sin %d°" % (a1, a2), math.sin(math.radians(a1)) < math.sin(math.radians(a2))),
        ("cos %d° < cos %d°" % (a1, a2), math.cos(math.radians(a1)) < math.cos(math.radians(a2))),
        ("tan %d° > tan %d°" % (a1, a2), math.tan(math.radians(a1)) > math.tan(math.radians(a2))),
        ("sin %d° = cos %d°" % (b1, b2), abs(math.sin(math.radians(b1)) - math.cos(math.radians(b2))) < 1e-12),
        ("sin %d° = sin %d°" % (b1, b2), abs(math.sin(math.radians(b1)) - math.sin(math.radians(b2))) < 1e-12),
        ("tan %d° > 1" % a2, a2 > 45), ("tan %d° < 1" % a1, a1 < 45),      # tan 45° = 1 — 소수 계산(0.9999…)으로 판정하면 틀린다
        ("sin 60° = 2 sin 30°", abs(math.sin(math.radians(60)) - 2 * math.sin(math.radians(30))) < 1e-12),
        ("cos 60° = [[1/2]] cos 0°", True), ("sin 45° = cos 45°", True),
        ("0° < x < 90°일 때, x의 크기가 커지면 cos x의 값도 커진다.", False),
        ("0° < x < 90°일 때, x의 크기가 커지면 tan x의 값도 커진다.", True),
    ]
    assert abs(math.cos(math.radians(60)) - 0.5 * math.cos(0)) < 1e-12 and abs(math.tan(math.radians(45)) - 1) < 1e-12
    T = [s for s, t in pool if t]; Fl = [s for s, t in pool if not t]
    if r.random() < 0.5:
        ans = r.choice(T); ch, an = mcs(r, ans, r.sample(Fl, 4)); w = "옳은"
    else:
        ans = r.choice(Fl); ch, an = mcs(r, ans, r.sample(T, 4)); w = "옳지 않은"
    return dict(type="mc", prompt="다음 중 %s 것은?" % w, choices=ch, answer=an,
                why="0° ≤ x ≤ 90°에서 x가 커지면 sin x, tan x는 커지고 cos x는 작아진다. sin x = cos(90° − x). 답: %s" % kp(ans), topic="삼각비의 값의 대소와 성질", level="중")


def _fh(q):
    """계수 q 를 h 앞에: 1 → h, √3 → √3h, √3/3 → (√3/3)h"""
    return "h" if q == Q.of(1) else ("%sh" % q.show() if len(q.d) == 1 and "[[" not in q.show() else "(%s)h" % q.show())


def _wu(c, unit):
    """보기에 단위를 붙일 때, 20 + 20√3 처럼 항이 둘이면 괄호로 묶는다: (20 + 20√{3}) m"""
    top = re.sub(r"\[\[.*?\]\]", "F", c)
    return ("(%s) %s" % (c, unit)) if re.search(r" [+−-] ", top) else "%s %s" % (c, unit)


def cot(a):
    return TRIG["cos"][a] / TRIG["sin"][a]


def q7(r):
    al, be = r.choice([(30, 60), (30, 45), (45, 60)])
    d = r.choice([10, 12, 20, 24, 30, 36, 40, 50, 60, 80, 100])
    h = Q.of(d) / (cot(al) - cot(be))
    # 검산: 실제 좌표로
    hf = d / (1 / math.tan(math.radians(al)) - 1 / math.tan(math.radians(be)))
    assert abs(float(h) - hf) < 1e-9
    Wd = [Q.of(d) * TAN[al], Q.of(d) * TAN[be], Q.of(d) / (cot(al) + cot(be)) if True else None, h * 2, h + Q.of(d), Q.of(d) * TAN[be] * TAN[al] if al != 45 else h + Q.of(d, 3)]
    ch, an = mcq(r, h, Wd)
    # 그림
    hb = hf; xb = hb / math.tan(math.radians(be)); xa = xb + d
    pts = [(0, 0), (0, hb), (-xa, 0), (-xb, 0)]
    m = mapper(pts, 226, 98, 17)
    T_, Hd, A_, B_ = [m(p) for p in pts]
    body = '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="2"/>' % (T_ + Hd)
    body += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (A_[0] - 8, A_[1], T_[0] + 12, T_[1])
    body += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-dasharray="3 2"/>' % (A_ + Hd)
    body += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-dasharray="3 2"/>' % (B_ + Hd)
    body += right_mark(T_, A_, Hd, 6) + label(Hd, "P", 8, 4) + label(T_, "H", 8, 12) + label(A_, "A", 0, 13) + label(B_, "B", 0, 13)
    body += ang_label(A_, T_, Hd, "%d°" % al, 30 if al == 30 else 19) + ang_label(B_, T_, Hd, "%d°" % be, 22 if al == 30 else 25) + label(((A_[0] + B_[0]) / 2, A_[1]), "%d m" % d, 0, 27)
    return dict(type="mc", prompt="그림과 같이 탑의 꼭대기 P를 지면 위의 두 지점 A, B에서 올려본각의 크기가 각각 %d°, %d°이고 AB = %d m일 때, 탑의 높이 PH는? (단, 세 점 A, B, H는 한 직선 위에 있다.)" % (al, be, d),
                figure=svg(226, 110, body), choices=[_wu(c, "m") for c in ch], answer=an,
                why=kp("PH = h라 하면 AH = %s, BH = %s. AH − BH = %d에서 h = %s." % (_fh(cot(al)), _fh(cot(be)), d, h.show())), topic="높이 측정", level="중상")


def tri_fig(A, B, C, labs, sides, angs, W=200, Hh=120, rights=()):
    m = mapper([A, B, C], W, Hh)
    a, b, c = m(A), m(B), m(C)
    P = {"A": a, "B": b, "C": c}
    cen = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)
    body = poly_svg([a, b, c])
    off = {"A": (0, -5), "B": (-9, 10), "C": (9, 10)}
    for k in "ABC":
        body += label(P[k], k, *off[k])
    for p, q, t in sides:
        body += mid_label(P[p], P[q], t, cen)
    for v, t in angs:
        o = [k for k in "ABC" if k != v]
        body += ang_label(P[v], P[o[0]], P[o[1]], t)
    return svg(W, Hh, body)


def q8(r):
    th = r.choice([30, 45, 60, 120, 135, 150])
    a, b = r.randint(3, 12), r.randint(3, 12)
    S = Q.of(F(a * b, 2)) * sinq(th)
    assert abs(float(S) - a * b * math.sin(math.radians(th)) / 2) < 1e-9
    wr = [Q.of(a * b) * sinq(th), Q.of(F(a * b, 2)) * (COS[th] if th <= 90 else COS[180 - th]), S + Q.of(1), S * Q.of(H), Q.of(F(a * b, 2)) * TAN[th if th <= 60 else (180 - th if 180 - th <= 60 else 45)]]
    wr.append(S * 3); wr.append(S + Q.of(F(a, 2)))
    ch, an = mcq(r, S, wr)
    B = (0, 0); C = (a, 0); A = (b * math.cos(math.radians(th)), b * math.sin(math.radians(th)))
    fig = tri_fig(A, B, C, None, [("B", "C", "%d cm" % a), ("A", "B", "%d cm" % b)], [("B", "%d°" % th)], W=200 if th < 90 else 210, Hh=96)
    # 1쪽에 그림이 너무 많아 넘친다 → 조건이 글로 다 주어지는 이 문항은 그림 없이 낸다(fig 는 쓰지 않음)
    return dict(type="mc", prompt="삼각형 ABC에서 AB = %d cm, BC = %d cm, ∠B = %d°일 때, △ABC의 넓이는?" % (b, a, th),
                choices=[_wu(c, "cm^2") for c in ch], answer=an,
                why=kp("넓이 = [[1/2]] × %d × %d × sin %s = %s." % (a, b, ("%d°" % th) if th <= 90 else "(180° − %d°)" % th, S.show())), topic="삼각형의 넓이", level="중")


def q9(r):
    th = r.choice([30, 45, 60, 120, 135, 150])
    a, bc = r.randint(4, 12), r.randint(4, 14)
    S = Q.of(a * bc) * sinq(th)
    ans = Q.of(bc)
    # S 가 주어졌을 때 BC = S / (a sin θ)
    assert S / (Q.of(a) * sinq(th)) == ans
    wr = [Q.of(bc + 1), Q.of(bc - 1), Q.of(bc * 2), Q.of(F(bc, 2)), S / Q.of(a), Q.of(bc + 2)]
    ch, an = mcq(r, ans, wr)
    return dict(type="mc", prompt="평행사변형 ABCD에서 AB = %d cm, ∠B = %d°이고 넓이가 %s cm^2일 때, BC의 길이는?" % (a, th, S.show()),
                choices=[c + " cm" for c in ch], answer=an,
                why=kp("넓이 = AB × BC × sin %s이므로 %s = %d × BC × %s, BC = %d." % (("%d°" % th) if th <= 90 else "(180° − %d°)" % th, S.show(), a, sinq(th).show(), bc)),
                topic="평행사변형의 넓이", level="중상")


def surd_of(N):
    k, m = 1, N
    for p in range(2, isqrt(N) + 1):
        while m % (p * p) == 0:
            m //= p * p; k *= p
    return k, m


def surd_text(N, braces=True):
    k, m = surd_of(N)
    if m == 1:
        return str(k)
    return ("" if k == 1 else str(k)) + ("√{%d}" % m if braces else "√%d" % m)


def q10(r):
    th = r.choice([60, 60, 120])
    while True:
        a, c = r.randint(3, 12), r.randint(3, 12)
        N = a * a + c * c - a * c if th == 60 else a * a + c * c + a * c
        if a != c:
            break
    # 좌표로 다시 계산
    A = (c * math.cos(math.radians(th)), c * math.sin(math.radians(th)))
    assert abs(math.hypot(A[0] - a, A[1]) ** 2 - N) < 1e-9
    k, m = surd_of(N)
    val = lambda n: math.sqrt(n)
    ans = (surd_text(N), val(N))
    cands = [a * a + c * c, a * a + c * c - a * c if th == 120 else a * a + c * c + a * c, N + 1, N - 1, N + a, abs(a - c) ** 2 + c, N + 4,
             N - a, N - c, N - 2, N + c, N - 4, N + 2, N - 3, N + 3]
    cands = [n for n in dict.fromkeys(cands) if n > 0 and n != N]
    lows = [n for n in cands if n < N]; highs = [n for n in cands if n > N]
    t = r.randrange(5)
    t = max(min(t, len(lows)), 4 - len(highs))       # 정답 자리를 고르게: 작은 오답 t개 + 큰 오답 4 − t개
    opts = [ans] + [(surd_text(n), val(n)) for n in lows[:t] + highs[:4 - t]]
    assert len(opts) == 5
    opts.sort(key=lambda o: o[1])
    fig = tri_fig(A, (0, 0), (a, 0), None, [("B", "C", str(a)), ("A", "B", str(c))], [("B", "%d°" % th)], W=200, Hh=94)
    return dict(type="mc", prompt="그림과 같은 △ABC에서 AB = %d, BC = %d, ∠B = %d°일 때, AC의 길이는?" % (c, a, th), figure=fig,
                choices=[o[0] for o in opts], answer=str(opts.index(ans) + 1),
                why=kp("점 A에서 직선 BC에 수선 AH를 그으면 AH = %d sin %d° , BH = %d cos %d°, CH = %s. AC = √(AH^2 + CH^2) = %s." % (
                    c, 60, c, 60, ("%d − [[%d/2]]" % (a, c)) if th == 60 else ("%d + [[%d/2]]" % (a, c)), surd_text(N))), topic="삼각형의 변의 길이", level="상")


def q11(r):
    th = r.choice([30, 45, 60, 120, 135, 150])
    p, q = r.randint(4, 14), r.randint(4, 14)
    kind = r.choice(["area", "diag"])
    S = Q.of(F(p * q, 2)) * sinq(th)
    if kind == "area":
        ans = S; txt = ("두 대각선의 길이가 각각 %d, %d이고, " % (p, q) if p != q else "두 대각선의 길이가 모두 %d이고, " % p) + "두 대각선이 이루는 각의 크기가 %d°인 사각형 ABCD의 넓이는?" % th
        wr = [S * 2, Q.of(p * q) * sinq(th) * Q.of(F(1, 4)), S + Q.of(p), Q.of(F(p * q, 2)) * (COS[th] if th <= 90 else COS[180 - th]), S + Q.of(1)]
    else:
        ans = Q.of(q); txt = "넓이가 %s인 사각형 ABCD의 두 대각선이 이루는 각의 크기가 %d°이고 한 대각선의 길이가 %d일 때, 다른 대각선의 길이는?" % (S.show(), th, p)
        wr = [Q.of(2 * q), Q.of(F(q, 2)), Q.of(q + 1), Q.of(q - 1), Q.of(q + 2)]
    ch, an = mcq(r, ans, wr)
    return dict(type="mc", prompt=txt, choices=ch, answer=an, why=kp("사각형의 넓이 = [[1/2]] × (대각선) × (대각선) × sin %s = %s." % (
        ("%d°" % th) if th <= 90 else "(180° − %d°)" % th, S.show())), topic="사각형의 넓이", level="상")


def q12(r):
    kind = r.choice([15, 22.5])
    k = r.randint(1, 6)
    if kind == 15:
        base, ang = 30, "15°"
        tanv = Q({1: 2, 3: -1}); CD = Q.of(k) * Q({1: 2, 3: 1})
        A = (math.sqrt(3), 1)
    else:
        base, ang = 45, "22.5°"
        tanv = Q({2: 1, 1: -1}); CD = Q.of(k) * Q({1: 1, 2: 1})
        A = (1, 1)
    t = math.tan(math.radians(base / 2))
    assert abs(float(tanv) - t) < 1e-9 and abs(float(CD) - k / t) < 1e-9
    ask = r.choice(["tan", "CD", "CD", "area", "area"])
    if ask == "area":      # △ABD = 1/2 × BD × AC (밑변 BD의 높이는 AC)
        ABq = Q.of(k) / SIN[base]
        ans = Q.of(H) * ABq * Q.of(k); txt = "AC = %d일 때, △ABD의 넓이는?" % k
        assert abs(float(ans) - 0.5 * (k / math.sin(math.radians(base))) * k) < 1e-9
        wr = [ans * 2, Q.of(H) * CD * Q.of(k), ans * Q.of(H), ans + Q.of(k), Q.of(H) * Q.of(k * k) * cot(base), ans * 3]
    elif ask == "tan":
        ans = tanv; txt = "tan %s의 값은?" % ang
        wr = [Q({1: 2, 3: 1}) if kind == 15 else Q({1: 1, 2: 1}), tanv * 2, Q({3: 1, 1: -1}) if kind == 15 else Q({2: 1, 1: F(-1, 2)}),
              Q({1: 1, 3: -1}) * Q.of(-1), Q.of(H) * tanv, Q({1: 2, 3: F(-1, 2)})]
    else:
        ans = CD; txt = "AC = %d일 때, CD의 길이는?" % k
        wr = [Q.of(k) * tanv, CD + Q.of(k), CD * Q.of(H), Q.of(k) * (Q({1: 1, 3: 1}) if kind == 15 else Q({2: 1})), CD - Q.of(1), Q.of(2 * k)]
    ch, an = mcq(r, ans, wr)
    # 그림: C(0,0) 직각, B, A, D (D는 CB의 연장선 위, BD = AB)
    sc = 1
    Cc = (0, 0); Bp = (A[0], 0); Ap = (A[0], A[1])
    AB = math.hypot(*A) if False else math.hypot(0, 0)
    # 수학 좌표: C 오른쪽 끝, A 는 C 위, B 는 C 왼쪽, D 는 더 왼쪽
    h = 1.0; bc = 1 / math.tan(math.radians(base)); ab = h / math.sin(math.radians(base))
    P = {"C": (0, 0), "A": (0, h), "B": (-bc, 0), "D": (-bc - ab, 0)}
    m = mapper(list(P.values()), 250, 100, 16)
    S = {kk: m(v) for kk, v in P.items()}
    body = poly_svg([S["D"], S["C"], S["A"]]) + '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/>' % (S["A"] + S["B"])
    body += right_mark(S["C"], S["B"], S["A"], 6)
    body += label(S["A"], "A", 0, -4) + label(S["B"], "B", 0, 13) + label(S["C"], "C", 7, 13) + label(S["D"], "D", -6, 13)
    body += ang_label(S["B"], S["C"], S["A"], "%d°" % base, 20)
    fig = svg(250, 100, body)
    return dict(type="mc", prompt="그림과 같이 ∠C = 90°, ∠ABC = %d°인 직각삼각형 ABC에서 CB의 연장선 위에 BD = BA가 되도록 점 D를 잡았다. %s" % (base, txt),
                figure=fig, choices=ch, answer=an,
                why=kp("△ABD는 이등변삼각형이므로 ∠ADC = %s. AC = 1이라 하면 BC = %s, AB = BD = %s, tan %s = [[AC/CD]] = %s." % (
                    ang, cot(base).show(), (Q.of(1) / SIN[base]).show(), ang, tanv.show())), topic="삼각비의 활용(심화)", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    o, a_, h = r.choice(TRIPLES)
    if r.random() < 0.5:
        o, a_ = a_, o
    kind = r.choice(["sum", "mix", "two"])
    sA, cA, tA = F(o, h), F(a_, h), F(o, a_)
    if kind == "sum":
        ans = h * (sA + cA); e = "%d(sin A + cos A)" % h
    elif kind == "two":
        ans = h * sA + 2 * h * cA; e = "%d sin A + %d cos A" % (h, 2 * h)
    else:
        ans = h * cA + a_ * tA; e = "%d cos A + %d tan A" % (h, a_)
    assert ans.denominator == 1
    return dict(type="short", prompt="0° < A < 90°이고 tan A = %s일 때, %s의 값을 구하시오." % (fs(tA), e), answer=str(ans), accept=[str(ans)],
                why="밑변 %d, 높이 %d인 직각삼각형의 빗변은 %d. sin A = %s, cos A = %s → %d." % (a_, o, h, plain(sA), plain(cA), ans),
                topic="삼각비의 값", level="중")


def s14(r):
    o, a_, h = r.choice(TRIPLES)
    if r.random() < 0.5:
        o, a_ = a_, o
    k = r.randint(1, 3)
    AB = k * h
    AC, BC = k * o, k * a_
    S = F(AC * BC, 2)
    prompt = "∠C = 90°인 직각삼각형 ABC에서 tan B = %s이고 AB = %d일 때, △ABC의 넓이를 구하시오. (풀이 과정을 쓰시오.)" % (fs(F(o, a_)), AB)
    model = "tan B = [[AC/BC]] = %s이므로 AC = %dk, BC = %dk로 놓으면 AB = %dk = %d, k = %d. AC = %d, BC = %d이므로 넓이 = [[1/2]] × %d × %d = %s." % (
        fs(F(o, a_)), o, a_, h, AB, k, AC, BC, BC, AC, plain(S))
    return dict(type="essay", prompt=prompt, answer=plain(S), h=40, model=model, keyPoints=["AC : BC = %d : %d" % (o, a_), "AB = %dk" % h, "AC = %d, BC = %d" % (AC, BC), plain(S)],
                rubric=[{"text": "tan B 를 이용해 AC = %dk, BC = %dk 로 놓고 AB = %dk 를 구함" % (o, a_, h), "points": 3},
                        {"text": "AC = %d, BC = %d 를 구함" % (AC, BC), "points": 3}, {"text": "넓이 %s" % plain(S), "points": 2}],
                topic="삼각비와 직각삼각형", level="중")


def s15(r):
    B = r.choice([45, 60, 30])
    top, leg = r.randint(3, 10), r.choice([2, 4, 6, 8])
    hgt = Q.of(leg) * SIN[B]
    bot = Q.of(top) + Q.of(2 * leg) * COS[B]
    S = (Q.of(top) + bot) * hgt * Q.of(H)
    # 좌표 검산
    hf = leg * math.sin(math.radians(B)); bf = top + 2 * leg * math.cos(math.radians(B))
    assert abs(float(S) - (top + bf) * hf / 2) < 1e-9
    prompt = ("AD ∥ BC이고 AB = DC인 등변사다리꼴 ABCD에서 AD = %d cm, AB = %d cm, ∠B = %d°일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 사다리꼴의 높이를 구하시오.\n(2) 사다리꼴 ABCD의 넓이를 구하시오.") % (top, leg, B)
    model = "(1) 점 A에서 BC에 수선 AH를 그으면 AH = %d sin %d° = %s. (2) BH = %d cos %d° = %s이므로 BC = %d + 2 × %s = %s. 넓이 = [[1/2]] × (%d + %s) × %s = %s." % (
        leg, B, hgt.show(), leg, B, (Q.of(leg) * COS[B]).show(), top, (Q.of(leg) * COS[B]).show(), bot.show(), top, bot.show(), hgt.show(), S.show())
    return dict(type="essay", prompt=prompt, answer="(1) %s cm (2) %s cm^2" % (hgt.show(), S.show() if len(S.d) == 1 else "(%s)" % S.show()), h=50, model=model,
                keyPoints=["높이 %s" % hgt.show(), "BC = %s" % bot.show(), "넓이 %s" % S.show()],
                rubric=[{"text": "(1) 높이 AH = %d sin %d° = %s" % (leg, B, hgt.show()), "points": 3},
                        {"text": "BH = %s 를 구해 BC = %s 를 구함" % ((Q.of(leg) * COS[B]).show(), bot.show()), "points": 4},
                        {"text": "(2) 넓이 %s" % S.show(), "points": 3}],
                topic="삼각비의 활용(도형)", level="상")


def s16(r):
    be, ga = r.choice([(45, 60), (30, 45), (30, 60), (60, 45), (45, 30)])
    a = r.choice([4, 6, 8, 10, 12, 20])
    h = Q.of(a) / (cot(be) + cot(ga))
    S = Q.of(F(a, 2)) * h
    hf = a / (1 / math.tan(math.radians(be)) + 1 / math.tan(math.radians(ga)))
    assert abs(float(h) - hf) < 1e-9
    prompt = ("△ABC에서 ∠B = %d°, ∠C = %d°, BC = %d이다. 꼭짓점 A에서 변 BC에 내린 수선의 발을 H라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) AH = h라 할 때, BH와 CH의 길이를 각각 h를 사용하여 나타내시오.\n(2) h의 값과 △ABC의 넓이를 구하시오.") % (be, ga, a)
    bh, ch = cot(be), cot(ga)
    fmt_h = lambda q: ("h" if q == Q.of(1) else ("%sh" % q.show() if len(q.d) == 1 and "[[" not in q.show() else "(%s)h" % q.show()))   # (√3/3)h — √3/3h 로 쓰면 뜻이 흐려진다
    par_ = lambda q: q.show() if len(q.d) == 1 else "(%s)" % q.show()
    model = "(1) BH = [[h/tan %d°]] = %s, CH = [[h/tan %d°]] = %s. (2) BH + CH = %d이므로 (%s + %s)h = %d, h = %s. 넓이 = [[1/2]] × %d × %s = %s." % (
        be, fmt_h(bh), ga, fmt_h(ch), a, bh.show(), ch.show(), a, h.show(), a, par_(h), S.show())
    return dict(type="essay", prompt=prompt, answer="(1) BH = %s, CH = %s (2) h = %s, 넓이 %s" % (fmt_h(bh), fmt_h(ch), h.show(), S.show()), h=62, model=model,
                keyPoints=["BH = %s" % fmt_h(bh), "CH = %s" % fmt_h(ch), "h = %s" % h.show(), "넓이 %s" % S.show()],
                rubric=[{"text": "(1) BH = %s (h/tan %d° 를 계산한 값, 같은 값이면 인정)" % (fmt_h(bh), be), "points": 2}, {"text": "(1) CH = %s (같은 값이면 인정)" % fmt_h(ch), "points": 2},
                        {"text": "BH + CH = %d 로 식을 세움" % a, "points": 3},
                        {"text": "(2) h = %s (분모를 유리화)" % h.show(), "points": 4}, {"text": "(2) 넓이 %s" % S.show(), "points": 3}],
                topic="삼각비의 활용(높이)", level="최상")


GEN = [keyfix(g) for g in [q1, q2, q3, q4, q6, q5, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]]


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
if __name__ == "__main__":
    run(META, GEN)
