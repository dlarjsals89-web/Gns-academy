#!/usr/bin/env python3
"""중1-09 기본도형 (m1-basic) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 7).
그림의 각은 모두 좌표에서 계산하고, 표시한 각의 크기를 다시 재어 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t7lib import *


# ---- 정답 번호가 ②·③에 몰리지 않게: 정답 자리(①~⑤)를 먼저 고르고, 정답보다 작은/큰 오답을 그 수만큼 고른다 ----
# (common.mc 는 작은/큰 오답 후보가 모자라면 정답을 가운데로 당긴다. 여기서는 실수 유형 오답을 먼저 쓰고, 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다.)
_mc_common = mc
POS_W = (1.00, 1.00, 1.00, 1.00, 1.00)          # 자리별 가중치(단원 전체가 15~25%에 들도록 조정)


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    num = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    if not num(ans) or keep_order:
        if keep_order:
            return _mc_common(r, ans, wrong, fmt=fmt, keep_order=True, lo=lo, hi=hi)
        opts = [ans]
        for w in wrong:
            if w not in opts and len(opts) < 5:
                opts.append(w)
        assert len(opts) == 5, ("보기가 5개가 안 됨", ans, wrong)
        r.shuffle(opts)
        f = fmt or str
        shown = [f(o) for o in opts]
        assert len(set(shown)) == 5
        return shown, str(opts.index(ans) + 1)
    ok = lambda v: num(v) and v != ans and (lo is None or v > lo) and (hi is None or v <= hi) and (v > 0 or ans <= 0)
    f = fmt or fs
    given, seen = [], {f(ans)}
    for w in wrong:
        if ok(w) and f(w) not in seen:
            seen.add(f(w)); given.append(w)
    step = min([abs(w - ans) for w in given] or [1])
    if isinstance(ans, int) and F(step).denominator != 1:
        step = 1
    fill = []
    for k in range(1, 9):
        for c in (ans - step * k, ans + step * k):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and f(c) not in seen:
                seen.add(f(c)); fill.append(c)
    pool = given + fill
    below = [c for c in pool if c < ans]; above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choices(ts, weights=[POS_W[x] for x in ts])[0]
    return _mc_common(r, ans, below[:t] + above[:4 - t], fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-basic", tag="중1-09", title="기본도형", grade="중1")
D = lambda v: "%d°" % v


def near(a, b):
    return abs(a - b) < 1e-6


def ex(k, c, v="x"):
    """(kx + c)° 표기"""
    t = (v if k == 1 else "%d%s" % (k, v))
    if c == 0:
        return t + "°"
    return "(%s %s %d)°" % (t, "+" if c > 0 else "−", abs(c))


def wedge_label(O, a1, a2, text, size=10, rmin=18):
    """두 반직선(수학 각 a1 < a2, 도) 사이에 글자가 선에 닿지 않는 가장 가까운 자리를 찾아 적는다 → (svg, 글자 상자 꼭짓점들)"""
    m = (a1 + a2) / 2
    w = len(text) * size * 0.5 + 3; h = size * 0.95
    def clear(q):
        d = math.hypot(q[0] - O[0], q[1] - O[1])
        ang = math.degrees(math.atan2(-(q[1] - O[1]), q[0] - O[0]))
        da = (ang - m + 180) % 360 - 180
        half = (a2 - a1) / 2
        if abs(da) >= half:
            return False
        return d * math.sin(math.radians(half - abs(da))) >= 2.5          # 가까운 쪽 선까지의 거리
    for rho in range(rmin, 140, 2):
        c = pol(O, rho, m)
        cs = [(c[0] - w / 2, c[1] - h / 2), (c[0] + w / 2, c[1] - h / 2), (c[0] - w / 2, c[1] + h / 2), (c[0] + w / 2, c[1] + h / 2)]
        if all(clear(q) for q in cs):
            return tx(c, text, size), cs, rho
    raise AssertionError("각 라벨 자리를 못 찾음")


# ------------------------------------------------------------------ 입체 (위치 관계)
def proj(p):
    x, y, z = p
    return (x + 0.55 * y, -(z + 0.4 * y))


CUBOID = dict(V={"A": (0, 0, 1), "B": (1.6, 0, 1), "C": (1.6, 1, 1), "D": (0, 1, 1), "E": (0, 0, 0), "F": (1.6, 0, 0), "G": (1.6, 1, 0), "H": (0, 1, 0)},
              E=["AB", "BC", "CD", "DA", "EF", "FG", "GH", "HE", "AE", "BF", "CG", "DH"], hidden="H",
              faces=["ABCD", "EFGH", "ABFE", "BCGF", "CDHG", "DAEH"], off={"B": (9, 8), "H": (-9, -5)})
TRI = dict(V={"A": (0, 0, 1.3), "B": (1.5, 0, 1.3), "C": (0.5, 1.1, 1.3), "D": (0, 0, 0), "E": (1.5, 0, 0), "F": (0.5, 1.1, 0)},
           E=["AB", "BC", "CA", "DE", "EF", "FD", "AD", "BE", "CF"], hidden="F", faces=["ABC", "DEF", "ABED", "BCFE", "CADF"], off={"F": (9, -6)})


def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dotp(a, b): return sum(x * y for x, y in zip(a, b))


def edge_rel(S, e1, e2):
    V = S["V"]
    if set(e1) & set(e2):
        return "만남"
    d1, d2 = sub(V[e1[1]], V[e1[0]]), sub(V[e2[1]], V[e2[0]])
    if all(abs(c) < 1e-9 for c in cross(d1, d2)):
        return "평행"
    assert abs(dotp(cross(d1, d2), sub(V[e2[0]], V[e1[0]]))) > 1e-9      # 한 평면 위에 있지 않음(진짜 꼬인 위치)
    return "꼬인"


def face_rel(S, f, e):
    V = S["V"]
    n = cross(sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]]))
    d = sub(V[e[1]], V[e[0]])
    on = abs(dotp(n, sub(V[e[0]], V[f[0]]))) < 1e-9 and abs(dotp(n, d)) < 1e-9
    if on:
        return "포함"
    if abs(dotp(n, d)) < 1e-9:
        return "평행"
    if all(abs(c) < 1e-9 for c in cross(n, d)):
        return "수직"
    return "만남"


def solid_svg(S, scale=55):
    P = {k: (proj(v)[0] * scale, proj(v)[1] * scale) for k, v in S["V"].items()}
    cx_ = sum(p[0] for p in P.values()) / len(P); cy_ = sum(p[1] for p in P.values()) / len(P)
    b = [ln(P[e[0]], P[e[1]], dash=S["hidden"] in e, w=1.0) for e in S["E"]]
    off = S.get("off", {})
    b += [tx((p[0] + off[k][0], p[1] + off[k][1]), k, 10) if k in off else lab(p, (cx_, cy_), k, 9, 10) for k, p in P.items()]
    return fit(list(P.values()), "".join(b), pad=14, maxw=150, maxh=105)


def nm_edge(e): return e


# ------------------------------------------------------------------ 선택형
def q1(r):
    n = r.randint(3, 7)
    pts = list(range(n))
    lines = 1
    rays = len({(i, (j > i) - (j < i)) for i in pts for j in pts if i != j})
    segs = len({frozenset((i, j)) for i in pts for j in pts if i != j})
    assert rays == 2 * (n - 1) and segs == comb(n, 2)
    names = "ABCDEFG"[:n]
    combo = r.choice([("직선", "반직선"), ("반직선", "선분"), ("직선", "선분"), ("직선", "반직선", "선분")])
    val = {"직선": lines, "반직선": rays, "선분": segs}
    ans = sum(val[c] for c in combo)
    wrong = [ans - 1, ans + 1, sum({"직선": comb(n, 2), "반직선": 2 * comb(n, 2), "선분": comb(n, 2)}[c] for c in combo), ans + n, ans - 2, ans + 2]
    ch, a = mc(r, ans, wrong, lo=0)
    let = "abc"[:len(combo)]
    pr = "한 직선 위에 있는 %d개의 점 %s 중 두 점을 이어 만들 수 있는 서로 다른 %s의 개수를 각각 %s라 할 때, %s의 값은?" % (
        n, ", ".join(names), ", ".join(combo), ", ".join(let), " + ".join(let))
    return dict(type="mc", prompt=pr, choices=ch, answer=a,
                why="%s. 합 %d." % (", ".join({"직선": "직선 1개(모두 같은 직선)", "반직선": "반직선 %d개(양 끝 점은 1개씩, 나머지는 2개씩)" % rays, "선분": "선분 %d개" % segs}[c] for c in combo), ans),
                topic="직선·반직선·선분", level="하")


def q2(r):
    pos = {"A": F(0), "M": F(1, 2), "N": F(3, 4), "B": F(1)}
    segs = ["AM", "MN", "AN", "NB", "MB"]
    while True:
        g, t = r.sample(segs + ["AB"], 2)
        lg = pos[g[1]] - pos[g[0]]; lt = pos[t[1]] - pos[t[0]]
        k = r.randint(3, 16)
        ans = F(k) * lt / lg
        if ans.denominator == 1 and lg != lt:
            break
    wrong = [ans * 2, ans / 2, ans + k, F(k) * lg / lt, ans - k, ans + 2]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="선분 AB 위의 점 M은 선분 AB의 중점이고, 점 N은 선분 MB의 중점이다. 선분 %s의 길이가 %d cm일 때, 선분 %s의 길이는? (단위: cm)" % (g, k, t),
                choices=ch, answer=a, why="AB = 1로 보면 AM = MB = [[1/2]], MN = NB = [[1/4]], AN = [[3/4]]. %s : %s = %s : %s이므로 %s = %s." % (g, t, plain(lg), plain(lt), t, plain(ans)),
                topic="선분의 중점", level="하")


def cross_fig(th, l1, l2, opp=True):
    """두 직선이 O에서 만나 각 th(도)를 이루는 그림. l1: 각 th 자리 라벨, l2: 맞꼭지각(opp) 또는 이웃한 각 자리 라벨"""
    O = (0, 0)
    t1, c1, r1 = wedge_label(O, 0, th, l1, 10)
    t2, c2, r2 = wedge_label(O, 180, 180 + th, l2, 10) if opp else wedge_label(O, th, 180, l2, 10)
    R = max(60, r1 + 14, r2 + 14)
    P1, P2 = pol(O, R, 0), pol(O, R, th)
    Q1, Q2 = pol(O, R, 180), pol(O, R, 180 + th)
    b = [ln(Q1, P1), ln(Q2, P2), arc_mark(O, P1, P2, 12), t1, t2]
    assert near(angle_at(O, P1, P2), th)
    b.append(arc_mark(O, Q1, Q2, 12) if opp else arc_mark(O, P2, Q1, 12))
    return fit([P1, P2, Q1, Q2] + c1 + c2, "".join(b), pad=8, maxw=200, maxh=125)


def q3(r):
    while True:
        x = r.randint(10, 40)
        opp = r.random() < 0.5
        k1, k2 = r.sample([1, 2, 3, 4], 2)
        th = r.randint(40, 140)
        c1 = th - k1 * x
        c2 = (th if opp else 180 - th) - k2 * x
        if abs(c1) <= 60 and abs(c2) <= 60 and 35 <= th <= 145 and c1 != c2:
            break
    assert k1 * x + c1 == th and k2 * x + c2 == (th if opp else 180 - th)
    fig = cross_fig(th, ex(k1, c1), ex(k2, c2), opp)
    sol = x
    wrong = [F(180 - c1 - c2, k1 + k2) if opp else F(c2 - c1, k1 - k2), x + 5, x - 5, x + 10, 2 * x]
    ch, a = mc(r, sol, [w for w in wrong if F(w).denominator == 1], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 두 직선이 한 점에서 만날 때, x의 값은?", figure=fig, choices=ch, answer=a,
                why=("맞꼭지각의 크기는 같으므로 %s = %s, x = %d." if opp else "두 각의 합이 180°이므로 %s + %s = 180°, x = %d.") % (ex(k1, c1), ex(k2, c2), x),
                topic="맞꼭지각", level="하")


def q4(r):
    S = CUBOID
    e = r.choice(S["E"])
    rel = {f: edge_rel(S, e, f) for f in S["E"] if f != e}
    skew = [f for f, v in rel.items() if v == "꼬인"]
    non = [f for f, v in rel.items() if v != "꼬인"]
    assert len(skew) == 4
    ans = r.choice(non)
    ch, a = pick(r, "모서리 " + ans, ["모서리 " + f for f in skew])
    return dict(type="mc", prompt="오른쪽 그림의 직육면체에서 모서리 %s와 꼬인 위치에 있는 모서리가 아닌 것은?" % e, figure=solid_svg(S), choices=ch, answer=a,
                why="모서리 %s와 꼬인 위치에 있는 모서리는 %s이고, %s는 %s." % (e, ", ".join(skew), ans, "평행하다" if rel[ans] == "평행" else "한 점에서 만난다"),
                topic="두 직선의 위치 관계", level="하")


def zig1(a0, a1, ask):
    """평행한 두 직선 l, m 사이의 꺾인 선 S-P-T. a0: S에서의 각, a1: 둘째 선분의 방향(도). ask: 's' 'p' 't' 중 x로 둘 것"""
    H = 100
    S = (0, 0)
    y1 = H * 0.5
    P = (S[0] + y1 / math.tan(math.radians(a0)), y1)
    T = (P[0] + (H - y1) / math.tan(math.radians(a1)), H)
    aS = angle_at(S, (S[0] + 40, 0), P)
    aT = angle_at(T, (T[0] + 40, H), P)
    aP = angle_at(P, S, T)
    xs = [S[0], P[0], T[0]]
    x0, x1 = min(xs) - 45, max(xs) + 55
    lab_ = {"s": D(round(aS)), "p": D(round(aP)), "t": D(round(aT))}
    lab_[ask] = "x"
    b = [ln((x0, 0), (x1, 0)), ln((x0, H), (x1, H)), tx((x1 + 6, 0), "l", 11, italic=True), tx((x1 + 6, H), "m", 11, italic=True),
         poly([S, P, T], close=False), arc_mark(S, (S[0] + 40, 0), P, 13, lab_["s"], 27), arc_mark(T, (T[0] + 40, H), P, 13, lab_["t"], 27),
         arc_mark(P, S, T, 12, lab_["p"], 26)]
    return (aS, aP, aT), fit([(x0, 0), (x1 + 10, H), (x0, -6), (x1, H + 6)], "".join(b), pad=8, maxw=190, maxh=110)


def q5(r):
    while True:
        a0, a1 = r.randint(25, 70), r.randint(110, 155)
        if 60 <= a0 + 180 - a1 <= 150 and a0 != 180 - a1:      # 두 각이 같으면 ∠x 가 주어진 각과 같아져 그림만 보고 맞힐 수 있음
            break
    ask = r.choice(["p", "p", "s", "t"])
    (aS, aP, aT), fig = zig1(a0, a1, ask)
    assert near(aP, aS + aT) and near(aS, a0) and near(aT, 180 - a1)
    ans = round({"s": aS, "p": aP, "t": aT}[ask])
    wrong = [180 - ans, round(abs(aS - aT)) if ask == "p" else round(aP + (aT if ask == "s" else aS)), ans + 10, ans - 10, 360 - round(aP) - (0 if ask == "p" else 0)]
    ch, a = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림에서 l // m일 때, ∠x의 크기는?", figure=fig, choices=ch, answer=a,
                why="꺾인 점을 지나고 l에 평행한 직선을 그으면 엇각에 의해 꺾인 점의 각 = %d° + %d° = %d°. ∠x = %d°." % (round(aS), round(aT), round(aP), ans),
                topic="평행선의 성질", level="중")


def q6(r):
    while True:
        h, m = r.randint(1, 11), r.choice(range(2, 60, 2))
        d = abs(30 * h - F(11, 2) * m) % 360
        ans = min(d, 360 - d)
        if ans.denominator == 1 and 20 <= ans <= 170:
            break
    ans = int(ans)
    # 다른 방법: 12시 방향에서 잰 두 바늘의 각을 따로 계산
    hr = (30 * h + F(m, 2)) % 360; mi = 6 * m
    dd = abs(hr - mi); assert min(dd, 360 - dd) == ans
    wr = abs(30 * h - 6 * m) % 360
    wrong = [min(wr, 360 - wr), 360 - ans, ans + 15, ans - 15, ans + 30]
    ch, a = mc(r, ans, wrong, fmt=D, lo=0, hi=180)
    return dict(type="mc", prompt="시계가 %d시 %d분을 가리킬 때, 시침과 분침이 이루는 각 중에서 작은 쪽의 각의 크기는?" % (h, m), choices=ch, answer=a,
                why="시침은 12시 방향에서 30° × %d + 0.5° × %d = %s°, 분침은 6° × %d = %d°. 차 %d°." % (h, m, plain(hr), m, mi, ans), topic="각의 크기(시계)", level="중")


SPACE_T = ["한 직선에 평행한 서로 다른 두 직선은 서로 평행하다.", "한 평면에 수직인 서로 다른 두 직선은 서로 평행하다.",
           "한 직선에 수직인 서로 다른 두 평면은 서로 평행하다.", "한 평면에 평행한 서로 다른 두 평면은 서로 평행하다.",
           "꼬인 위치에 있는 두 직선은 한 평면 위에 있지 않다.", "서로 다른 두 평면이 만나면 그 교선은 직선이다."]
SPACE_F = ["한 직선에 수직인 서로 다른 두 직선은 서로 평행하다.", "한 평면에 평행한 서로 다른 두 직선은 서로 평행하다.",
           "한 평면에 수직인 서로 다른 두 평면은 서로 평행하다.", "만나지 않는 두 직선은 항상 평행하다.",
           "한 직선에 평행한 서로 다른 두 평면은 서로 평행하다.", "한 평면 위에 있지 않은 두 직선은 한 점에서 만난다."]


def q7(r):
    box, opts, a, key = bogi(r, SPACE_T, SPACE_F)
    return dict(type="mc", prompt="공간에서 서로 다른 직선과 평면의 위치 관계에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?", box=box,
                choices=opts, answer=a, why="거짓인 문장은 직육면체의 모서리와 면에서 반례를 찾는다. 정답: %s" % key, topic="공간에서의 위치 관계", level="중")


def rays_fig(angs, names, labels, perp=None):
    """O에서 나가는 반직선들(수학 각 angs, 이름 names), labels: [(i, j, 글자)] 이웃한 두 반직선 사이 각 표시"""
    O = (0, 0); R = 62
    P = [pol(O, R, a) for a in angs]
    b = [ln(O, p) for p in P] + [lab(p, O, n, 9) for p, n in zip(P, names)] + [tx((0, 10), "O", 10)]
    for i, j, s in labels:
        b.append(arc_mark(O, P[i], P[j], 12 + 3 * (i % 2), s, 28 + (6 if len(s) > 4 else 0), size=9))
    if perp is not None:
        b.append(right_mark(O, P[perp[0]], P[perp[1]], 7))
    return fit(P + [(0, 14)], "".join(b), pad=18, maxw=200, maxh=112)


def q8(r):
    while True:
        p, q, s = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5)
        if 180 % (p + q + s) == 0 and len({p, q, s}) >= 2:
            break
    u = 180 // (p + q + s)
    A, C_, D_ = p * u, q * u, s * u
    angs = [180, 180 - A, 180 - A - C_, 0]
    names = ["A", "C", "D", "B"]
    tgt = r.choice([("∠COD", C_), ("∠AOD", A + C_), ("∠COB", C_ + D_), ("∠DOB", D_)])
    ans = tgt[1]
    fig = rays_fig(angs, names, [])
    wrong = [p * 20, q * 20, 180 - ans, ans + u, ans - u, s * 20]
    ch, a = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림에서 세 점 A, O, B는 한 직선 위에 있고 ∠AOC : ∠COD : ∠DOB = %d : %d : %d일 때, %s의 크기는?" % (p, q, s, tgt[0]),
                figure=fig, choices=ch, answer=a, why="세 각의 합이 180°이므로 한 칸은 180° ÷ %d = %d°. %s = %d°." % (p + q + s, u, tgt[0], ans),
                topic="평각과 각의 비", level="중")


def zig2(a0, a1, a2, ask):
    H = 120
    S = (0, 0)
    y1, y2 = H * 0.33, H * 0.67
    P1 = (S[0] + y1 / math.tan(math.radians(a0)), y1)
    P2 = (P1[0] + (y2 - y1) / math.tan(math.radians(a1)), y2)
    T = (P2[0] + (H - y2) / math.tan(math.radians(a2)), H)
    aS = angle_at(S, (S[0] + 40, 0), P1)
    a1_ = angle_at(P1, S, P2)
    a2_ = angle_at(P2, P1, T)
    aT = angle_at(T, (T[0] - 40, H), P2)
    xs = [S[0], P1[0], P2[0], T[0]]
    x0, x1 = min(xs) - 40, max(xs) + 45
    L = {"s": D(round(aS)), "p1": D(round(a1_)), "p2": D(round(a2_)), "t": D(round(aT))}
    L[ask] = "x"
    b = [ln((x0, 0), (x1, 0)), ln((x0, H), (x1, H)), tx((x1 + 6, 0), "l", 11, italic=True), tx((x1 + 6, H), "m", 11, italic=True),
         poly([S, P1, P2, T], close=False), arc_mark(S, (S[0] + 40, 0), P1, 13, L["s"], 27), arc_mark(P1, S, P2, 11, L["p1"], 25),
         arc_mark(P2, P1, T, 11, L["p2"], 25), arc_mark(T, (T[0] - 40, H), P2, 13, L["t"], 27)]
    return (aS, a1_, a2_, aT), fit([(x0, 0), (x1 + 10, H), (x0, -6), (x1, H + 6)], "".join(b), pad=8, maxw=190, maxh=120)


def q9(r):
    while True:
        a0, a1, a2 = r.randint(30, 65), r.randint(115, 150), r.randint(30, 65)
        if a0 != a2 and abs(a0 - a2) >= 8:
            break
    ask = r.choice(["p1", "p2", "s", "t"])
    (aS, A1, A2, aT), fig = zig2(a0, a1, a2, ask)
    assert near(A1 + aT, aS + A2)
    v = {"s": aS, "p1": A1, "p2": A2, "t": aT}
    ans = round(v[ask])
    others = [round(v[k]) for k in v if k != ask]
    wrong = [sum(others) - 2 * ans if 0 < sum(others) - 2 * ans < 180 else ans + 20, 180 - ans, ans + 10, ans - 10, abs(others[0] - others[1])]
    ch, a = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림에서 l // m일 때, ∠x의 크기는?", figure=fig, choices=ch, answer=a,
                why="두 꺾인 점을 지나고 l에 평행한 직선을 각각 그으면 (오른쪽으로 꺾인 각의 합) = (왼쪽으로 꺾인 각의 합): %d° + %d° = %d° + %d°. ∠x = %d°." % (
                    round(A1), round(aT), round(aS), round(A2), ans), topic="평행선의 성질", level="상")


def q10(r):
    while True:
        al, be = r.randint(30, 80), r.randint(30, 80)
        ga = 180 - al - be
        if ga < 30:
            continue
        x = r.randint(8, 30)
        k1, k2 = r.sample([1, 2, 3], 2)
        c1, c2 = al - k1 * x, ga - k2 * x
        if abs(c1) <= 40 and abs(c2) <= 40 and c1 != 0:
            break
    angs = [0, al, al + be, 180, 180 + al, 180 + al + be]
    O = (0, 0)
    t1, cs1, r1 = wedge_label(O, 0, al, ex(k1, c1), 9)
    t2, cs2, r2 = wedge_label(O, 180 + al, 180 + al + be, D(be), 9, rmin=24)
    t3, cs3, r3 = wedge_label(O, al + be, 180, ex(k2, c2), 9)
    R = max(62, r1 + 14, r3 + 14)
    P = [pol(O, R, a) for a in angs]
    b = [ln(P[0], P[3]), ln(P[1], P[4]), ln(P[2], P[5]),
         arc_mark(O, P[0], P[1], 12), arc_mark(O, P[4], P[5], 12), arc_mark(O, P[2], P[3], 15), t1, t2, t3]
    for i, j, v in [(0, 1, al), (4, 5, be), (2, 3, ga)]:
        assert near(angle_at(O, P[i], P[j]), v)
    fig = fit(P + cs1 + cs2 + cs3, "".join(b), pad=8, maxw=210, maxh=130)
    ans = x
    wrong = [F(180 - c1 - c2, k1 + k2) if (180 - c1 - c2) % (k1 + k2) == 0 and F(180 - c1 - c2, k1 + k2) != x else x + 4,
             F(180 - be - c1 - c2 - be, k1 + k2) if (180 - 2 * be - c1 - c2) % (k1 + k2) == 0 else x + 8, x - 4, x + 6, x - 6]
    ch, a = mc(r, ans, [w for w in wrong if F(w) > 0], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 세 직선이 한 점에서 만날 때, x의 값은?", figure=fig, choices=ch, answer=a,
                why="%d°인 각의 맞꼭지각을 옮기면 한 직선 위의 세 각이 되므로 %s + %d° + %s = 180°, x = %d." % (be, ex(k1, c1), be, ex(k2, c2), x),
                topic="맞꼭지각", level="상")


def q11(r):
    S = TRI
    while True:
        e = r.choice(S["E"]); f = r.choice(S["faces"])
        r1 = r.choice(["꼬인", "평행"]); r2 = r.choice(["평행", "수직"])
        a_ = [g for g in S["E"] if g != e and edge_rel(S, e, g) == r1]
        b_ = [g for g in S["E"] if face_rel(S, f, g) == r2]
        if a_ and b_:
            break
    ans = len(a_) + len(b_)
    w1 = len([g for g in S["E"] if g != e and edge_rel(S, e, g) == "만남"])
    wrong = [ans + 1, ans - 1, ans + 2, w1 + len(b_), len(a_) + len(b_) * 2, ans + 3]
    ch, a = mc(r, ans, wrong, lo=0)
    rel1 = {"꼬인": "꼬인 위치에 있는", "평행": "평행한"}[r1]
    rel2 = {"평행": "평행한", "수직": "수직인"}[r2]
    return dict(type="mc", prompt="오른쪽 그림의 삼각기둥에서 모서리 %s와 %s 모서리의 개수를 a, 면 %s와 %s 모서리의 개수를 b라 할 때, a + b의 값은?" % (e, rel1, f, rel2),
                figure=solid_svg(S), choices=ch, answer=a,
                why="a: %s → %d개, b: %s → %d개. a + b = %d." % (", ".join(a_), len(a_), ", ".join(b_), len(b_), ans), topic="공간에서의 위치 관계", level="상")


def count_lines(n, k, r):
    """n개의 점 중 k개만 한 직선 위(나머지는 어느 세 점도 한 직선 위에 있지 않음) — 실제 좌표로 직선·반직선·선분을 센다"""
    for _ in range(200):
        pts = [(F(i), F(0)) for i in range(k)] + [(F(r.randint(-30, 30), r.randint(2, 9)), F(r.randint(1, 40), r.randint(1, 5))) for _ in range(n - k)]
        if len(set(pts)) < n:
            continue
        col = lambda p, q, s: (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]) == 0
        bad = any(col(*t) for t in itertools.combinations(pts, 3) if not all(p[1] == 0 for p in t))
        if not bad:
            break
    else:
        raise AssertionError("점 배치 실패")
    def nline(p, q):
        a, b = q[1] - p[1], p[0] - q[0]
        c = -(a * p[0] + b * p[1])
        g = next(v for v in (a, b) if v != 0)
        return (a / g, b / g, c / g)
    lines = {nline(p, q) for p, q in itertools.combinations(pts, 2)}
    rays = set()
    for p in pts:
        for q in pts:
            if p != q:
                d = (q[0] - p[0], q[1] - p[1]); g = max(abs(d[0]), abs(d[1]))
                rays.add((p, (d[0] / g, d[1] / g)))
    segs = comb(n, 2)
    return len(lines), len(rays), segs


def q12(r):
    n, k = r.choice([(n, k) for n in (5, 6, 7) for k in (3, 4) if k < n])
    L, R_, S_ = count_lines(n, k, r)
    assert L == comb(n, 2) - comb(k, 2) + 1 and R_ == 2 * (comb(n, 2) - comb(k, 2)) + 2 * (k - 1)
    combo = r.choice([("직선", "반직선"), ("반직선", "선분"), ("직선", "반직선", "선분")])
    val = {"직선": L, "반직선": R_, "선분": S_}
    ans = sum(val[c] for c in combo)
    nai = {"직선": comb(n, 2), "반직선": 2 * comb(n, 2), "선분": comb(n, 2)}
    wrong = [sum(nai[c] for c in combo), ans + 1, ans - 1, ans + 2, ans - 2, ans + k]
    ch, a = mc(r, ans, wrong, lo=0)
    let = "abc"[:len(combo)]
    pr = "평면 위에 %d개의 점이 있다. 이 중 %d개의 점만 한 직선 위에 있고, 그 외에는 어느 세 점도 한 직선 위에 있지 않다. 두 점을 이어 만들 수 있는 서로 다른 %s의 개수를 각각 %s라 할 때, %s의 값은?" % (
        n, k, ", ".join(combo), ", ".join(let), " + ".join(let))
    return dict(type="mc", prompt=pr, choices=ch, answer=a,
                why="직선 %dC2 − %dC2 + 1 = %d, 반직선 2 × (%d − %d) + 2 × %d = %d, 선분 %d. 합 %d." % (n, k, L, comb(n, 2), comb(k, 2), k - 1, R_, S_, ans),
                topic="직선·반직선·선분의 개수", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p, q = r.sample([1, 2, 3, 4, 5], 2)
        L = r.choice([12, 16, 18, 20, 24, 28, 30, 36, 40])
        pos = {"A": F(0), "B": F(L * p, p + q), "C": F(L)}
        pos["M"] = (pos["A"] + pos["B"]) / 2; pos["N"] = (pos["B"] + pos["C"]) / 2
        t = r.choice(["MN", "MB", "BN", "AN", "MC"])
        ans = pos[t[1]] - pos[t[0]]
        if ans.denominator == 1 and pos["B"].denominator == 1:
            break
    return dict(type="short", prompt="선분 AC 위에 AB : BC = %d : %d%s 되도록 점 B를 잡고, 선분 AB의 중점을 M, 선분 BC의 중점을 N이라 하자. AC = %d cm일 때, 선분 %s의 길이를 구하시오." % (p, q, "이" if q in (1, 3) else "가", L, t),
                answer=str(int(ans)), accept=[str(int(ans)), "%d cm" % ans], unit="cm",
                why="AB = %s, BC = %s, AM = MB = %s, BN = NC = %s. %s = %s." % (plain(pos["B"]), plain(L - pos["B"]), plain(pos["M"]), plain(pos["N"] - pos["B"]), t, plain(ans)),
                topic="선분의 중점", level="중")


def s14(r):
    while True:
        a, b = r.randint(30, 75), r.randint(80, 150)
        if 36 <= b - a <= 100:
            break
    B0, C0 = (0, 0), (90, 0)
    A0 = inter(B0, (math.cos(math.radians(a)), -math.sin(math.radians(a))), C0, (math.cos(math.radians(b)), -math.sin(math.radians(b))))
    H = -A0[1]
    k = 80 / H if H > 80 else 1
    B, C = (0, H * k), (90 * k, H * k)
    A = (A0[0] * k, 0)
    Dp, Ep, Fp = (min(B[0], A[0]) - 40, 0), (max(C[0], A[0]) + 40, 0), (C[0] + 45, H * k)
    H = H * k
    assert near(angle_at(A, Dp, B), a) and near(angle_at(C, Fp, A), b) and H > 20
    x = round(angle_at(A, B, C)); assert x == b - a
    body = [ln(Dp, Ep), ln((Dp[0], H), Fp), tx((Ep[0] + 7, 0), "l", 11, italic=True), tx((Fp[0] + 7, H), "m", 11, italic=True),
            poly([A, B, C]), arc_mark(A, Dp, B, 12, D(a), 26, size=9), arc_mark(C, Fp, A, 11, D(b), 25, size=9), arc_mark(A, B, C, 15, "x", 27),
            tx((A[0], -9), "A", 10), tx((B[0] - 4, H + 10), "B", 10), tx((C[0] - 2, H + 10), "C", 10), tx((Dp[0] + 4, -9), "D", 10), tx((Fp[0] - 4, H + 10), "E", 10)]
    fig = fit([Dp, Ep, (Dp[0], H + 12), Fp, (Ep[0] + 12, 0), (Fp[0] + 12, H), (Dp[0], -12)], "".join(body), pad=10, maxw=210, maxh=115)
    pr = "오른쪽 그림에서 l // m이고 점 A는 직선 l 위에, 두 점 B, C는 직선 m 위에 있다. ∠DAB = %d°, ∠ACE = %d°일 때, ∠x = ∠BAC의 크기를 구하시오. (풀이 과정을 쓰시오.)" % (a, b)
    return dict(type="essay", prompt=pr, figure=fig, answer="%d°" % x, h=34,
                model="l // m이므로 엇각의 크기가 같아 ∠ABC = ∠DAB = %d°. ∠ACB = 180° − %d° = %d°. 삼각형 ABC에서 ∠x = 180° − (%d° + %d°) = %d°." % (a, b, 180 - b, a, 180 - b, x),
                keyPoints=["∠ABC = %d° (엇각)" % a, "∠ACB = %d°" % (180 - b), "∠x = %d°" % x],
                rubric=[{"text": "엇각을 이용해 ∠ABC = %d°" % a, "points": 3}, {"text": "∠ACB = %d° (또는 삼각형의 외각 이용)" % (180 - b), "points": 3},
                        {"text": "∠x = %d°" % x, "points": 2}], topic="평행선의 성질", level="중상")


def s15(r):
    p, q = r.choice([1, 2, 4, 5, 8]), r.choice([1, 2, 4, 5, 8])
    cod = 90 // (p + 1); aoc = p * cod
    eob = 90 // (q + 1); doe = q * eob
    assert aoc + cod == 90 and doe + eob == 90
    ans2 = cod + doe
    angs = [180, 180 - aoc, 90, 90 - doe, 0]
    fig = rays_fig(angs, ["A", "C", "D", "E", "B"], [], perp=(2, 4))
    pr = ("오른쪽 그림에서 세 점 A, O, B는 한 직선 위에 있고 OD ⊥ AB이다. ∠AOC = %s∠COD, ∠DOE = %s∠EOB일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) ∠COD의 크기를 구하시오.\n(2) ∠COE의 크기를 구하시오.") % ("" if p == 1 else p, "" if q == 1 else q)
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) %d° (2) %d°" % (cod, ans2), h=40,
                model="(1) ∠AOD = 90°이고 ∠AOC + ∠COD = %d∠COD = 90°이므로 ∠COD = %d°. (2) ∠DOB = 90°에서 ∠DOE + ∠EOB = %d∠EOB = 90°, ∠EOB = %d°, ∠DOE = %d°. ∠COE = %d° + %d° = %d°." % (
                    p + 1, cod, q + 1, eob, doe, cod, doe, ans2),
                keyPoints=["∠AOD = 90°", "(1) %d°" % cod, "∠DOE = %d°" % doe, "(2) %d°" % ans2],
                rubric=[{"text": "∠AOD = 90°임을 이용해 식을 세움", "points": 3}, {"text": "(1) ∠COD = %d°" % cod, "points": 2},
                        {"text": "∠DOE = %d°" % doe, "points": 3}, {"text": "(2) ∠COE = %d°" % ans2, "points": 2}], topic="각의 크기와 수직", level="상")


def s16(r):
    while True:
        a, b = r.choice(range(40, 131, 2)), r.choice(range(40, 131, 2))
        if 80 <= a + b <= 160:
            break
    H = 110
    A = (0, 0)
    best = None
    for dx in range(-120, 121, 4):
        Dd = (dx, H)
        P = inter(A, (math.cos(math.radians(a)), math.sin(math.radians(a))), Dd, (math.cos(math.radians(b)), -math.sin(math.radians(b))))
        Q = inter(A, (math.cos(math.radians(a / 2)), math.sin(math.radians(a / 2))), Dd, (math.cos(math.radians(b / 2)), -math.sin(math.radians(b / 2))))
        if 0.35 * H < P[1] < 0.65 * H and 0.2 * H < Q[1] < 0.8 * H and near(angle_at(P, A, Dd), a + b) and near(angle_at(Q, A, Dd), (a + b) / 2):
            best = (Dd, P, Q); break
    if best is None:
        return s16(r)
    Dd, P, Q = best
    B, C = (max(P[0], Q[0]) + 30, 0), (max(P[0], Q[0]) + 30, H)
    apd, aqd = angle_at(P, A, Dd), angle_at(Q, A, Dd)
    assert near(angle_at(A, B, P), a) and near(angle_at(Dd, C, P), b) and near(apd, a + b) and near(aqd, (a + b) / 2)
    x0 = min(A[0], Dd[0]) - 30
    body = [ln((x0, 0), (B[0] + 10, 0)), ln((x0, H), (C[0] + 10, H)), tx((B[0] + 17, 0), "l", 11, italic=True), tx((C[0] + 17, H), "m", 11, italic=True),
            poly([A, P, Dd], close=False), poly([A, Q, Dd], close=False, dash=True), dot(P, 1.8), dot(Q, 1.8),
            arc_mark(A, B, P, 16), arc_mark(Dd, C, P, 16),          # 각의 크기는 문장에만 적는다(이등분선과 글자가 겹치지 않게)
            tx((A[0] - 3, -9), "A", 10), tx((B[0], -9), "B", 10), tx((Dd[0] - 3, H + 10), "D", 10), tx((C[0], H + 10), "C", 10),
            tx((P[0] - 10, P[1]), "P", 10), tx((Q[0] + 9, Q[1]), "Q", 10)]
    fig = fit([(x0, -12), (B[0] + 22, 0), (x0, H + 12), (C[0] + 22, H), P, Q], "".join(body), pad=10, maxw=210, maxh=120)
    pr = ("오른쪽 그림에서 l // m이고 ∠BAP = %d°, ∠CDP = %d°이다. 반직선 AQ는 ∠BAP의 이등분선, 반직선 DQ는 ∠CDP의 이등분선일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) ∠APD의 크기를 구하시오.\n(2) ∠AQD의 크기를 구하시오.") % (a, b)
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) %d° (2) %d°" % (a + b, (a + b) // 2), h=50,
                model="(1) 점 P를 지나고 l에 평행한 직선을 그으면 엇각의 크기가 같으므로 ∠APD = ∠BAP + ∠CDP = %d° + %d° = %d°. "
                      "(2) ∠BAQ = %d°, ∠CDQ = %d°이고, 점 Q를 지나고 l에 평행한 직선을 그으면 같은 방법으로 ∠AQD = %d° + %d° = %d°." % (a, b, a + b, a // 2, b // 2, a // 2, b // 2, (a + b) // 2),
                keyPoints=["P를 지나는 평행선(보조선)", "(1) %d°" % (a + b), "∠BAQ = %d°, ∠CDQ = %d°" % (a // 2, b // 2), "(2) %d°" % ((a + b) // 2)],
                rubric=[{"text": "점 P를 지나고 l에 평행한 보조선을 그음", "points": 3}, {"text": "엇각을 이용해 ∠APD = ∠BAP + ∠CDP", "points": 2},
                        {"text": "(1) %d°" % (a + b), "points": 2}, {"text": "이등분선으로 ∠BAQ = %d°, ∠CDQ = %d°" % (a // 2, b // 2), "points": 2},
                        {"text": "점 Q에서도 같은 방법을 씀", "points": 3}, {"text": "(2) %d°" % ((a + b) // 2), "points": 2}],
                topic="평행선과 각의 이등분선", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
