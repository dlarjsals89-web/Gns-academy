#!/usr/bin/env python3
"""중2-09 삼각형의 성질 ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 9).
이등변삼각형, 직각삼각형의 합동, 각의 이등분선, 외심·내심. 각과 길이는 코드로 계산하고 좌표로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

# ---------- 정답 번호 고르게: 보기를 작은 값부터 늘어놓으면 정답이 늘 같은 번호에 올 수 있어서,
#            정답보다 작은 오답 개수(t)를 회차마다 무작위로 정해 오답을 고른 뒤 common.mc 에 넘긴다.
_mc0 = mc


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    if keep_order or not isinstance(ans, (int, F)):
        return _mc0(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    norm = lambda v: int(v) if isinstance(ans, int) and F(v).denominator == 1 else F(v)
    seen, mean_ = {A}, []
    for w in wrong:
        if isinstance(w, (int, F)) and F(w) not in seen and ok(F(w)):
            seen.add(F(w)); mean_.append(F(w))
    fill = []
    if A.denominator > 1:
        steps = [F(1, A.denominator)]
    else:
        a = abs(A)
        steps = [F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10)]
    for k in range(1, 60):
        for c in (A - k * steps[0], A + k * steps[0]):
            if c not in seen and ok(c) and (lo is not None or c > 0 or A <= 0):
                seen.add(c); fill.append(c)
    small = [w for w in mean_ if w < A] + sorted([w for w in fill if w < A], key=lambda v: A - v)
    large = [w for w in mean_ if w > A] + sorted([w for w in fill if w > A], key=lambda v: v - A)
    ts = [t for t in range(5) if t <= len(small) and 4 - t <= len(large)]
    t = r.choice(ts)
    chosen = [norm(v) for v in small[:t] + large[:4 - t]]
    return _mc0(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)


META = dict(unit="m2-trig", tag="중2-09", title="삼각형의 성질", grade="중2")

# ---------- 그림 도우미 (좌표로 계산해서 그린다) ----------
import math


def svgfig(P, segs, W=170, H=112, label=None, dashed=(), right=(), extra=None, off=None, texts=()):
    """P: 이름 → (x, y) 수학 좌표. segs: [(이름, 이름)]. right: [(꼭짓점, 이웃1, 이웃2)] 직각 표시.
    texts: [(x, y, 글자)] 수학 좌표에 적을 글자. label: 이름을 적을 점(기본 전부)."""
    xs = [p[0] for p in P.values()]; ys = [p[1] for p in P.values()]
    mx, my = 14, 14
    bw, bh = (max(xs) - min(xs)) or 1, (max(ys) - min(ys)) or 1
    s = min((W - 2 * mx) / bw, (H - 2 * my) / bh)
    w, h = bw * s + 2 * mx, bh * s + 2 * my
    T = lambda p: (mx + (p[0] - min(xs)) * s, my + (max(ys) - p[1]) * s)
    cx = sum(xs) / len(xs); cy = sum(ys) / len(ys)
    out = []
    for a, b in segs:
        (x1, y1), (x2, y2) = T(P[a]), T(P[b])
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"%s/>' % (x1, y1, x2, y2, ' stroke-dasharray="3,2"' if (a, b) in dashed or (b, a) in dashed else ""))
    for v, a, b in right:
        V, A, B = P[v], P[a], P[b]
        def u(Q):
            d = math.hypot(Q[0] - V[0], Q[1] - V[1]); return ((Q[0] - V[0]) / d, (Q[1] - V[1]) / d)
        ua, ub = u(A), u(B); k = 7 / s
        p1 = (V[0] + ua[0] * k, V[1] + ua[1] * k); p3 = (V[0] + ub[0] * k, V[1] + ub[1] * k); p2 = (p1[0] + ub[0] * k, p1[1] + ub[1] * k)
        out.append('<polyline fill="none" points="%s"/>' % " ".join("%.1f,%.1f" % T(q) for q in (p1, p2, p3)))
    lab = []
    for n in (label if label is not None else P.keys()):
        x, y = T(P[n])
        ox, oy = (off or {}).get(n, (None, None))
        if ox is None:
            dx, dy = P[n][0] - cx, P[n][1] - cy
            d = math.hypot(dx, dy) or 1
            ox, oy = dx / d * 9, -dy / d * 9
        lab.append('<text x="%.1f" y="%.1f" text-anchor="middle" dominant-baseline="middle">%s</text>' % (x + ox, y + oy, n))
    for x, y, t in texts:
        X, Y = T((x, y))
        lab.append('<text x="%.1f" y="%.1f" text-anchor="middle" dominant-baseline="middle" font-size="10">%s</text>' % (X, Y, t))
    if extra:
        out.append(extra(T, s))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1" fill="none">%s</g>'
            '<g font-size="11" fill="#000">%s</g></svg>' % (w, h, w, h, "".join(out), "".join(lab)))


def circ_svg(T, s, c, rad):
    X, Y = T(c)
    return '<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (X, Y, rad * s)


def inter(P1, P2, P3, P4):
    """두 직선 P1P2, P3P4의 교점"""
    x1, y1 = P1; x2, y2 = P2; x3, y3 = P3; x4, y4 = P4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def tri_by_angles(B, C, angB, angC):
    """B, C(밑변)와 두 밑각(도)으로 A 위치"""
    tb, tc = math.radians(angB), math.radians(180 - angC)
    return inter(B, (B[0] + math.cos(tb), B[1] + math.sin(tb)), C, (C[0] + math.cos(tc), C[1] + math.sin(tc)))


def tri_by_sides(a, b, c):
    """BC = a, CA = b, AB = c → B(0,0), C(a,0), A"""
    x = (c * c - b * b + a * a) / (2 * a)
    return (x, math.sqrt(max(c * c - x * x, 0)))


def deg(x):
    return "%s°" % plain(x)


def ang_at(P, v, a, b):
    """∠avb (도)"""
    V, A, B = P[v], P[a], P[b]
    t1 = math.atan2(A[1] - V[1], A[0] - V[0]); t2 = math.atan2(B[1] - V[1], B[0] - V[0])
    d = abs(math.degrees(t1 - t2)) % 360
    return min(d, 360 - d)


def amc(r, ans, wrong):
    return mc(r, ans, [w for w in wrong if 0 < w < 180], fmt=lambda v: deg(v), lo=0, hi=179)


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 12, 15), (6, 8, 10), (12, 16, 20), (15, 20, 25), (10, 24, 26)]


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    a = r.choice(range(20, 101, 4))
    base = F(180 - a, 2)
    ext = 180 - base
    if r.random() < 0.5:
        prompt = "AB = AC인 이등변삼각형 ABC에서 ∠A = %d°이다. 변 BC의 연장선 위에 점 D를 ∠ACD가 외각이 되도록 잡을 때, ∠ACD의 크기는?" % a
        ans = ext; wrong = [base, 180 - a, 90 - F(a, 2), a + base - 10, 2 * a, ext + 10]
        why = "∠ACB = (180° − %d°) ÷ 2 = %s이므로 ∠ACD = 180° − %s = %s." % (a, deg(base), deg(base), deg(ext))
    else:
        prompt = "AB = AC인 이등변삼각형 ABC에서 변 BC의 연장선 위에 점 D를 ∠ACD가 외각이 되도록 잡았더니 ∠ACD = %s이었다. ∠A의 크기는?" % deg(ext)
        ans = F(a); wrong = [base, 180 - ext, 2 * (180 - ext), ext - 90, 180 - 2 * base + 10, F(a + 10)]
        why = "∠ACB = 180° − %s = %s, ∠A = 180° − 2 × %s = %d°." % (deg(ext), deg(base), deg(base), a)
    ch, an = amc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="이등변삼각형의 성질", level="하")


def q2(r):
    T = ["AB = DE, ∠A = ∠D", "AB = DE, ∠B = ∠E", "AB = DE, AC = DF", "AB = DE, BC = EF", "AC = DF, BC = EF",
         "AC = DF, ∠A = ∠D", "BC = EF, ∠B = ∠E", "AC = DF, ∠B = ∠E", "BC = EF, ∠A = ∠D"]
    Fl = ["∠A = ∠D, ∠B = ∠E", "∠A = ∠D", "AB = DE", "∠B = ∠E", "AC = DF"]
    lines = r.sample(T, 4)
    f = r.choice(Fl)
    pos = r.randrange(5)
    lines = lines[:pos] + [f] + lines[pos:]
    return dict(type="mc", prompt="∠C = ∠F = 90°인 두 직각삼각형 ABC와 DEF가 합동이 되는 조건이 아닌 것은?",
                choices=lines, answer=str(pos + 1),
                why="RHA·RHS 합동 또는 SAS·ASA 합동이 되는지 확인한다. '%s'만으로는 크기가 정해지지 않는다." % f, topic="직각삼각형의 합동 조건", level="하")


def q3(r):
    m = r.randint(3, 9)
    b = r.randint(40, 75)
    x, y = m, 90 - b
    ans = x + y
    ch, an = mc(r, ans, [2 * m + y, m + b, m + 180 - 2 * b, 2 * m + 180 - 2 * b, m + 90 + b, ans + 5])
    return dict(type="mc", prompt="AB = AC인 이등변삼각형 ABC에서 ∠A의 이등분선이 변 BC와 만나는 점을 D라 하자. BC = %d cm, ∠B = %d°일 때, BD = x cm, ∠BAD = y°라 하면 x + y의 값은?" % (2 * m, b),
                choices=ch, answer=an, why="꼭지각의 이등분선은 밑변을 수직이등분하므로 x = %d, ∠ADB = 90°에서 y = 90 − %d = %d. x + y = %d." % (m, b, y, ans),
                topic="이등변삼각형의 꼭지각의 이등분선", level="하")


def q4(r):
    while True:
        p, q = r.randint(12, 45), r.randint(12, 45)
        if p + q <= 75 and p != q:
            break
    x = 90 - p - q
    names = [("∠OAB", "∠OBC", "∠OCA"), ("∠OBC", "∠OCA", "∠OAB"), ("∠OCA", "∠OAB", "∠OBC")]
    n1, n2, n3 = r.choice(names)
    ch, an = amc(r, F(x), [F(180 - p - q), F(90 - p), F(90 - q), F(p + q), F(2 * x), F(x + 10)])
    return dict(type="mc", prompt="점 O는 △ABC의 외심이다. %s = %d°, %s = %d°일 때, %s의 크기는?" % (n1, p, n2, q, n3), choices=ch, answer=an,
                why="외심에서 ∠OAB + ∠OBC + ∠OCA = 90°이므로 90° − %d° − %d° = %d°." % (p, q, x), topic="삼각형의 외심", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    a = r.choice(range(20, 57, 4))
    C = F(180 - a, 2)
    abd = C - a                      # ∠ABD
    adb = 180 - C                    # ∠ADB
    B, Cc = (0, 0), (1, 0)
    A = tri_by_angles(B, Cc, float(C), float(C))
    D = inter(B, (math.cos(math.radians(a)), math.sin(math.radians(a))), A, Cc)
    P = {"A": A, "B": B, "C": Cc, "D": D}
    assert abs(ang_at(P, "B", "D", "C") - a) < 1e-6 and abs(math.dist(B, D) - math.dist(B, Cc)) < 1e-9
    assert abs(ang_at(P, "B", "A", "D") - float(abd)) < 1e-6 and abs(ang_at(P, "D", "A", "B") - float(adb)) < 1e-6
    fig = svgfig(P, [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D")], W=150, H=120, off={"D": (9, 3)})
    if r.random() < 0.5:
        ask, ans, wrong = "∠ABD", abd, [C, a, C - F(a, 2), 180 - 2 * C, abd + 10, 90 - a]
    else:
        ask, ans, wrong = "∠ADB", adb, [C, 180 - a, 180 - 2 * a, 90 + a, adb - 10, 2 * C - a]
    ch, an = amc(r, ans, wrong)
    return dict(type="mc", prompt="오른쪽 그림과 같이 AB = AC인 이등변삼각형 ABC에서 변 AC 위에 BC = BD가 되도록 점 D를 잡았다. ∠A = %d°일 때, %s의 크기는?" % (a, ask),
                figure=fig, choices=ch, answer=an,
                why="∠C = %s, △BCD도 이등변삼각형이므로 ∠BDC = %s, ∠DBC = %d°. ∠ABD = %s − %d° = %s, ∠ADB = 180° − %s = %s." % (deg(C), deg(C), a, deg(C), a, deg(abd), deg(C), deg(adb)),
                topic="이등변삼각형의 성질 활용", level="중")


def q6(r):
    while True:
        c = r.randint(8, 24)
        cd = r.randint(2, 7)
        if 0.2 < cd / c < 0.285:
            break
    f = lambda t: t * (1 - t * t) / (1 + t * t)
    lo, hi = 0.5, 1.0                         # f는 0.5 근처까지 늘다가 줄어든다 — 줄어드는 쪽 해(∠A가 큰 쪽)를 써야 E가 B에 붙지 않아 그림이 또렷하다
    for _ in range(80):                       # cd/c = cos A × tan(A/2) 를 만족시키는 A를 찾아 그림을 정확히 그린다
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > cd / c else (lo, mid)
    t = lo
    al = 2 * math.atan(t)
    b, a = c * math.cos(al), c * math.sin(al)
    ans = F(c * cd, 2)
    C, B, A = (0, 0), (a, 0), (0, b)
    D = (b * math.tan(al / 2), 0)
    assert abs(D[0] - cd) < 1e-6
    E = (A[0] + (B[0] - A[0]) * b / c, A[1] + (B[1] - A[1]) * b / c)    # AE = AC
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    assert abs(math.dist(D, E) - cd) < 1e-6 and abs(ang_at(P, "A", "C", "D") - ang_at(P, "A", "D", "B")) < 1e-6
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "E")], right=[("C", "A", "B"), ("E", "D", "B")], W=150, H=100)
    ch, an = mc(r, ans, [F(c * cd), F(c * cd, 4), F(c + cd), ans + cd, ans - cd, F((c - cd) * cd, 2)], lo=0)
    return dict(type="mc", prompt="∠C = 90°인 직각삼각형 ABC에서 ∠A의 이등분선이 변 BC와 만나는 점을 D, 점 D에서 변 AB에 내린 수선의 발을 E라 하자. AB = %d cm, CD = %d cm일 때, △ABD의 넓이는?" % (c, cd),
                figure=fig, choices=[x + " cm^2" for x in ch], answer=an,
                why="△ACD ≡ △AED(RHA 합동)이므로 DE = DC = %d cm. △ABD = [[1/2]] × %d × %d = %s cm^2." % (cd, c, cd, plain(ans)),
                topic="각의 이등분선과 직각삼각형의 합동", level="중")


BT = ["삼각형의 외심에서 세 꼭짓점에 이르는 거리는 같다.", "삼각형의 내심에서 세 변에 이르는 거리는 같다.", "직각삼각형의 외심은 빗변의 중점이다.",
      "정삼각형의 외심과 내심은 일치한다.", "둔각삼각형의 외심은 삼각형의 외부에 있다.", "삼각형의 내심은 세 내각의 이등분선의 교점이다.",
      "이등변삼각형의 외심과 내심은 꼭지각의 이등분선 위에 있다.", "삼각형의 외심은 세 변의 수직이등분선의 교점이다."]
BF = ["삼각형의 내심에서 세 꼭짓점에 이르는 거리는 같다.", "삼각형의 외심은 세 내각의 이등분선의 교점이다.", "둔각삼각형의 내심은 삼각형의 외부에 있다.",
      "삼각형의 외심은 항상 삼각형의 내부에 있다.", "직각삼각형의 내심은 빗변의 중점이다.", "삼각형의 외심에서 세 변에 이르는 거리는 같다.",
      "모든 이등변삼각형은 외심과 내심이 일치한다."]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q7(r):
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    tp, fp = r.sample(BT, 3), r.sample(BF, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="삼각형의 외심과 내심에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="외심: 수직이등분선의 교점, 꼭짓점까지 거리 같음. 내심: 내각의 이등분선의 교점, 변까지 거리 같음(항상 내부).", topic="외심과 내심의 성질", level="중")


def q8(r):
    A = r.choice(range(32, 89, 4))
    boc, bic = 2 * A, 90 + F(A, 2)
    if r.random() < 0.5:
        prompt = "점 O, I는 각각 △ABC의 외심과 내심이다. ∠BOC = %d°일 때, ∠BIC의 크기는?" % boc
        ans, wrong = bic, [90 + boc // 2, 180 - A, F(boc, 2), 90 + F(boc, 4) + 10, 180 - F(A, 2), 90 + A]
        why = "∠A = [[1/2]]∠BOC = %d°, ∠BIC = 90° + [[1/2]]∠A = %s." % (A, deg(bic))
    else:
        prompt = "점 O, I는 각각 △ABC의 외심과 내심이다. ∠BIC = %s일 때, ∠BOC의 크기는?" % deg(bic)
        ans, wrong = F(boc), [F(A), 2 * bic - 180 + 10, 180 - A, bic - 90, 2 * (180 - bic), 4 * A - 90]
        why = "90° + [[1/2]]∠A = %s에서 ∠A = %d°, ∠BOC = 2∠A = %d°." % (deg(bic), A, boc)
    ch, an = amc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="외심과 내심의 각", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    p, q = r.sample(range(2, 10), 2)
    B, D, A, E, C = (-q, p), (-q, 0), (0, 0), (p, 0), (p, q)
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    assert abs(math.dist(A, B) - math.dist(A, C)) < 1e-9 and (B[0] * C[0] + B[1] * C[1]) == 0
    fig = svgfig(P, [("D", "E"), ("B", "D"), ("C", "E"), ("A", "B"), ("A", "C"), ("B", "C")], right=[("D", "B", "A"), ("E", "A", "C"), ("A", "B", "C")],
                 W=160, H=90, off={"A": (0, 9), "D": (0, 9), "E": (0, 9)})
    trap = F((p + q) ** 2, 2)
    tri = F(p * p + q * q, 2)
    assert trap - 2 * F(p * q, 2) == tri
    if r.random() < 0.5:
        ask, ans, wrong = "사다리꼴 DBCE", trap, [F((p + q) ** 2), tri, F(p * q), trap + p * q, F(p * p + q * q)]
    else:
        ask, ans, wrong = "△ABC", tri, [trap, F(p * q), F(p * p + q * q), F((p + q) ** 2, 4), tri + p * q]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 ∠BAC = 90°, AB = AC인 직각이등변삼각형 ABC의 꼭짓점 A를 지나는 직선 위에 두 점 B, C에서 내린 수선의 발을 각각 D, E라 하자. BD = %d cm, CE = %d cm일 때, %s의 넓이는?" % (p, q, ask),
                figure=fig, choices=[x + " cm^2" for x in ch], answer=an,
                why="△ABD ≡ △CAE(RHA 합동)이므로 AD = CE = %d, AE = BD = %d, DE = %d. 사다리꼴 = [[1/2]] × (%d + %d) × %d = %s, △ABC = 사다리꼴 − 2 × [[1/2]] × %d × %d = %s." % (q, p, p + q, p, q, p + q, plain(trap), p, q, plain(tri)),
                topic="직각삼각형의 합동 활용", level="중상")


def incenter(A, B, C):
    a, b, c = math.dist(B, C), math.dist(C, A), math.dist(A, B)
    s = a + b + c
    return ((a * A[0] + b * B[0] + c * C[0]) / s, (a * A[1] + b * B[1] + c * C[1]) / s), 2 * abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2 / s


def q10(r):
    while True:
        a, b, c = r.randint(5, 14), r.randint(5, 14), r.randint(5, 14)
        if len({a, b, c}) == 3 and a < b + c and b < a + c and c < a + b and (a + b + c) % 2 == 0 and min(b + c - a, a + c - b, a + b - c) >= 2:
            break
    ask = r.choice(["AD", "BE", "CF"])
    val = {"AD": F(b + c - a, 2), "BE": F(a + c - b, 2), "CF": F(a + b - c, 2)}
    ans = val[ask]
    B = (0, 0); C = (a, 0); A = tri_by_sides(a, b, c)
    I, rad = incenter(A, B, C)
    # 접점 확인
    t = float(val["AD"]) / c
    Dp = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
    assert abs(math.dist(Dp, I) - rad) < 1e-6
    t2 = float(val["BE"]) / a
    Ep = (t2 * a, 0)
    t3 = float(val["CF"]) / b
    Fp = (C[0] + (A[0] - C[0]) * t3, C[1] + (A[1] - C[1]) * t3)
    P = {"A": A, "B": B, "C": C, "D": Dp, "E": Ep, "F": Fp, "I": I}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A")], W=150, H=110, extra=lambda T, s: circ_svg(T, s, I, rad),
                 off={"I": (0, -8), "E": (0, 9)})
    others = [v for k, v in val.items() if k != ask]
    ch, an = mc(r, ans, others + [F(c, 2), F(a + b + c, 2) - ans, ans + 1, ans - 1], lo=0)
    return dict(type="mc", prompt="오른쪽 그림에서 원 I는 △ABC의 내접원이고, 세 점 D, E, F는 접점이다. AB = %d cm, BC = %d cm, CA = %d cm일 때, %s의 길이는?" % (c, a, b, ask),
                figure=fig, choices=[x + " cm" for x in ch], answer=an,
                why="AD = AF = x, BD = BE = y, CE = CF = z로 놓으면 x + y = %d, y + z = %d, z + x = %d. 세 식을 더하면 x + y + z = %s → %s = %s cm." % (c, a, b, plain(F(a + b + c, 2)), ask, plain(ans)),
                topic="내접원과 접선의 길이", level="상")


def q11(r):
    a = r.choice([x for x in range(20, 89, 4) if x != 60])
    Bang = F(180 - a, 2)
    ibc = Bang / 2
    obc = F(90 - a)
    ans = abs(ibc - obc)
    # 좌표로 확인
    B, C = (0, 0), (1, 0)
    A = tri_by_angles(B, C, float(Bang), float(Bang))
    I, _ = incenter(A, B, C)
    O = (0.5, 0.5 * math.tan(math.radians(90 - a)))
    assert abs(math.dist(O, A) - math.dist(O, B)) < 1e-9
    assert abs(ang_at({"B": B, "O": O, "I": I}, "B", "O", "I") - float(ans)) < 1e-6
    ch, an = amc(r, ans, [ibc + obc, ibc, obc, Bang - obc, F(a, 2), F(a, 4)])
    return dict(type="mc", prompt="AB = AC인 이등변삼각형 ABC에서 ∠A = %d°이고, 두 점 O, I는 각각 △ABC의 외심과 내심이다. ∠OBI의 크기는?" % a,
                choices=ch, answer=an,
                why="∠ABC = %s이므로 ∠IBC = %s. ∠BOC = 2∠A = %d°이므로 ∠OBC = (180° − %d°) ÷ 2 = %s. ∠OBI = %s." % (deg(Bang), deg(ibc), 2 * a, 2 * a, deg(obc), deg(ans)),
                topic="외심과 내심의 활용", level="상", src="모의 변형")


def q12(r):
    while True:
        a, b, c = r.randint(6, 15), r.randint(6, 15), r.randint(6, 15)
        if len({a, b, c}) == 3 and a < b + c and b < a + c and c < a + b:
            break
    per = a + b + c
    ans = F(b + c)
    B = (0, 0); C = (a, 0); A = tri_by_sides(a, b, c)
    I, rad = incenter(A, B, C)
    D = inter(A, B, I, (I[0] + 1, I[1])); E = inter(A, C, I, (I[0] + 1, I[1]))
    # DI = DB, EI = EC (엇각) 확인 → 둘레 = AB + AC
    assert abs(math.dist(D, I) - math.dist(D, B)) < 1e-9 and abs(math.dist(E, I) - math.dist(E, C)) < 1e-9
    assert abs(math.dist(A, D) + math.dist(D, E) + math.dist(E, A) - (b + c)) < 1e-9
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "I": I}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("D", "E"), ("I", "B"), ("I", "C")], dashed=[("I", "B"), ("I", "C")], W=150, H=105,
                 off={"I": (0, 9), "D": (-8, 0), "E": (8, 0)})
    ch, an = mc(r, ans, [F(per), F(per - b), F(per - c), F(a), F(per, 2), ans + a // 2], lo=0)
    return dict(type="mc", prompt="오른쪽 그림에서 점 I는 △ABC의 내심이고, 점 I를 지나고 변 BC에 평행한 직선이 AB, AC와 만나는 점을 각각 D, E라 하자. △ABC의 둘레의 길이가 %d cm이고 BC = %d cm일 때, △ADE의 둘레의 길이는?" % (per, a),
                figure=fig, choices=[x + " cm" for x in ch], answer=an,
                why="∠DBI = ∠IBC = ∠DIB(엇각)이므로 DB = DI, 같은 방법으로 EC = EI. △ADE의 둘레 = AB + AC = %d − %d = %d cm." % (per, a, b + c),
                topic="내심과 평행선", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    a0, b0, c0 = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (12, 35, 37), (9, 40, 41)])
    k = r.choice([k for k in range(1, 7) if c0 * k <= 41])
    a, b, c = a0 * k, b0 * k, c0 * k
    if r.random() < 0.5:
        a, b = b, a
    rad = F(a * b, a + b + c)
    assert rad == F(a + b - c, 2)
    return dict(type="short", prompt="∠C = 90°인 직각삼각형 ABC에서 BC = %d cm, CA = %d cm, AB = %d cm일 때, △ABC의 내접원의 반지름의 길이를 구하시오." % (a, b, c),
                answer=plain(rad), accept=[fs(rad), plain(rad) + "cm"], unit="cm",
                why="△ABC = [[1/2]] × %d × %d = %d = [[1/2]] × r × (%d + %d + %d)이므로 r = %s." % (a, b, a * b // 2, a, b, c, plain(rad)),
                topic="내접원의 반지름", level="중")


def s14(r):
    while True:
        t = r.choice(range(100, 171, 2))
        p = r.randint(12, t // 2 - 8)
        B = 90 + p - F(t, 2)
        if 20 <= B <= 85:
            break
    obc = F(180 - t, 2)
    ans = p + obc
    assert ans == B
    # 좌표 확인: 외접원 위의 세 점으로 삼각형을 만들고 각을 잰다
    A_ = F(t, 2); C_ = 180 - A_ - B
    O = (0, 0)
    thB = math.radians(-90 - t / 2); thC = math.radians(-90 + t / 2)
    Bp, Cp = (math.cos(thB), math.sin(thB)), (math.cos(thC), math.sin(thC))
    thA = thC + math.radians(2 * float(B))
    Ap = (math.cos(thA), math.sin(thA))
    P = {"A": Ap, "B": Bp, "C": Cp, "O": O}
    assert abs(ang_at(P, "O", "B", "C") - t) < 1e-6 and abs(ang_at(P, "A", "O", "B") - p) < 1e-6 and abs(ang_at(P, "B", "A", "C") - float(B)) < 1e-6
    prompt = "점 O는 △ABC의 외심이다. ∠BOC = %d°, ∠OAB = %d°일 때, ∠ABC의 크기를 구하시오. (풀이 과정을 쓰시오.)" % (t, p)
    return dict(type="essay", prompt=prompt, answer=deg(ans), h=46,
                model="OA = OB이므로 ∠OBA = ∠OAB = %d°. OB = OC이므로 ∠OBC = (180° − %d°) ÷ 2 = %s. ∠ABC = %d° + %s = %s." % (p, t, deg(obc), p, deg(obc), deg(ans)),
                keyPoints=["∠OBA = %d°" % p, "∠OBC = %s" % deg(obc), "∠ABC = %s" % deg(ans)],
                rubric=[{"text": "OA = OB를 이용해 ∠OBA = %d°" % p, "points": 3}, {"text": "OB = OC를 이용해 ∠OBC = %s" % deg(obc), "points": 3},
                        {"text": "∠ABC = %s" % deg(ans), "points": 2}],
                topic="외심의 성질", level="중상")


def heron_list():
    out = []
    for a in range(4, 31):
        for b in range(a, 31):
            for c in range(b, min(a + b, 31)):
                s2 = (a + b + c)
                v = s2 * (-a + b + c) * (a - b + c) * (a + b - c)     # 16 S^2
                if v <= 0:
                    continue
                S4 = isqrt(v)
                if S4 * S4 == v and S4 % 4 == 0 and len({a, b, c}) >= 2:
                    out.append((a, b, c, S4 // 4))
    return out


HERON = [h for h in heron_list() if h[3] <= 200]


def s15(r):
    x, y, z, S = r.choice(HERON)
    sides = [x, y, z]
    r.shuffle(sides)
    a, b, c = sides                          # BC = a, CA = b, AB = c
    per = a + b + c
    rad = F(2 * S, per)
    ibc = F(a) * rad / 2
    assert ibc + F(b) * rad / 2 + F(c) * rad / 2 == S
    prompt = ("세 변의 길이가 AB = %d cm, BC = %d cm, CA = %d cm이고 넓이가 %d cm^2인 △ABC의 내심을 I라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) △ABC의 내접원의 반지름의 길이를 구하시오.\n(2) △IBC의 넓이를 구하시오.") % (c, a, b, S)
    return dict(type="essay", prompt=prompt, answer="(1) %s cm (2) %s cm^2" % (plain(rad), plain(ibc)), h=56,
                model="(1) 내접원의 반지름을 r라 하면 △ABC = △IAB + △IBC + △ICA = [[1/2]]r(%d + %d + %d) = %d이므로 r = %s. (2) △IBC = [[1/2]] × %d × %s = %s."
                      % (c, a, b, S, plain(rad), a, plain(rad), plain(ibc)),
                keyPoints=["[[1/2]]r(a + b + c) = 넓이", "r = %s" % plain(rad), "△IBC = %s" % plain(ibc)],
                rubric=[{"text": "(1) △ABC = [[1/2]]r × (둘레) 로 식을 세움", "points": 3}, {"text": "(1) r = %s" % plain(rad), "points": 2},
                        {"text": "(2) △IBC의 높이가 r임을 알고 식을 세움", "points": 3}, {"text": "(2) %s" % plain(ibc), "points": 2}],
                topic="내심과 넓이", level="상")


def s16(r):
    a0, b0, c0 = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (12, 35, 37), (9, 40, 41)])
    k = r.choice([2, 4, 6] if c0 == 5 else [1, 2, 3] if c0 == 13 else [1, 2] if c0 <= 25 else [1])
    kind = r.choice(["원", "삼각형"])
    a, b, c = a0 * k, b0 * k, c0 * k
    if r.random() < 0.5:
        a, b = b, a
    R = F(c, 2); rad = F(a + b - c, 2)
    assert rad == F(a * b, a + b + c) and a * a + b * b == c * c
    pi = lambda v: ("π" if v == 1 else "%dπ" % v.numerator if v.denominator == 1 else "%dπ/%d" % (v.numerator, v.denominator))
    sq = lambda v: ("%s^2" % plain(v)) if F(v).denominator == 1 else "(%s)^2" % plain(v)
    head = ("∠C = 90°인 직각삼각형 ABC에서 BC = %d cm, CA = %d cm, AB = %d cm이고, 두 점 O, I는 각각 △ABC의 외심과 내심이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
            "(1) △ABC의 외접원의 반지름의 길이 R과 내접원의 반지름의 길이 r를 각각 구하시오.\n") % (a, b, c)
    m1 = ("(1) 직각삼각형의 외심은 빗변의 중점이므로 R = %d ÷ 2 = %s. △ABC의 넓이 [[1/2]] × %d × %d = %d = [[1/2]] × r × (%d + %d + %d)에서 r = %s. "
          % (c, plain(R), a, b, a * b // 2, a, b, c, plain(rad)))
    rub = [{"text": "(1) 외심이 빗변의 중점임을 이용해 R = %s" % plain(R), "points": 3},
           {"text": "(1) △ABC의 넓이 = [[1/2]] × r × (세 변의 길이의 합) 식을 세움 (접선의 길이를 이용해 r를 구해도 인정)", "points": 3}, {"text": "(1) r = %s" % plain(rad), "points": 2}]
    if kind == "원":
        diff = R * R - rad * rad
        prompt = head + "(2) 외접원의 넓이와 내접원의 넓이의 차를 구하시오."
        model = m1 + "(2) π × %s − π × %s = %s − %s = %s." % (sq(R), sq(rad), pi(R * R), pi(rad * rad), pi(diff))
        ans2 = "%s cm^2" % pi(diff)
        kp = ["외심은 빗변의 중점", "R = %s" % plain(R), "r = %s" % plain(rad), "(2) %s" % pi(diff)]
        rub += [{"text": "(2) 두 원의 넓이 %s, %s" % (pi(R * R), pi(rad * rad)), "points": 3}, {"text": "(2) 차 %s cm^2" % pi(diff), "points": 3}]
    else:
        obc = F(a * b, 4)            # O가 AB의 중점 → △OBC = △ABC ÷ 2
        ibc = F(a, 2) * rad          # 밑변 BC, 높이 r
        # 좌표로 검산: C(0,0), B(a,0), A(0,b), O(a/2, b/2), I(r, r)
        assert obc == F(a, 2) * F(b, 2) and ibc == F(a, 2) * rad and obc > ibc
        d = obc - ibc
        prompt = head + "(2) △OBC의 넓이와 △IBC의 넓이의 차를 구하시오."
        model = m1 + ("(2) 점 O는 변 AB의 중점이므로 △OBC = [[1/2]] × △ABC = %s. △IBC는 밑변이 BC이고 높이가 r이므로 [[1/2]] × %d × %s = %s. 따라서 차는 %s − %s = %s."
                      % (plain(obc), a, plain(rad), plain(ibc), plain(obc), plain(ibc), plain(d)))
        ans2 = "%s cm^2" % plain(d)
        kp = ["R = %s" % plain(R), "r = %s" % plain(rad), "△OBC = %s" % plain(obc), "△IBC = %s" % plain(ibc), "(2) %s" % plain(d)]
        rub += [{"text": "(2) O가 AB의 중점임을 이용해 △OBC = %s (O에서 BC까지의 거리 %s{을} 구해 계산해도 인정)" % (plain(obc), plain(F(b, 2))), "points": 2},
                {"text": "(2) △IBC의 높이가 r임을 이용해 △IBC = %s" % plain(ibc), "points": 2}, {"text": "(2) 차 %s cm^2" % plain(d), "points": 2}]
        rub[3]["text"] = rub[3]["text"].replace("{을}", "을" if plain(F(b, 2)).split("/")[0][-1] in "013678" else "를")
    return dict(type="essay", prompt=prompt, answer="(1) R = %s cm, r = %s cm (2) %s" % (plain(R), plain(rad), ans2), h=70,
                model=model, keyPoints=kp, rubric=rub, topic="외심과 내심의 활용", level="최상")


# ======================================================================
# 정답 번호 고르게 (E팀, 2026-12-15) — 이 파일의 모든 선택형이 여기 mc / mcs / pick_sets 를 거친다.
# common.mc 는 정답보다 작은(큰) 오답 후보가 모자라면 정답을 가운데로 당겨 ②·③에 몰린다.
# 여기서는 20회 × 12문항 동안 번호별 사용 횟수(_CNT)를 세어, 덜 쓴 번호에 정답이 오게 오답을 고른다.
# 오답은 출제자가 준 후보(실수 유형)를 먼저 쓰고, 한쪽이 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(0·음수·범위 밖 값은 보태지 않는다).
import common as _cm
_CNT = [0] * 5


def _least(r, feas, cost=None):
    cost = cost or {}
    best = min(_CNT[t] + cost.get(t, 0) for t in feas)
    return r.choice([t for t in feas if _CNT[t] + cost.get(t, 0) == best])


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = isinstance(ans, (int, F)) and not isinstance(ans, bool)
    wrong = list(wrong)
    if keep_order or not isnum:
        ch, a = _cm.mc(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        _CNT[int(a) - 1] += 1
        return ch, a
    if (fmt is not None and isinstance(ans, int) and len(wrong) == 4 and all(isinstance(w, int) for w in wrong)
            and set(wrong) | {ans} == set(range(5)) and not all(str(k) in str(fmt(k)) for k in range(5))):
        # 보기 번호(0~4)를 넘긴 경우(문장 보기): 정답 자리를 덜 쓴 번호로
        t = _least(r, range(5))
        rest = list(wrong); r.shuffle(rest)
        order = rest[:t] + [ans] + rest[t:]
        shown = [fmt(k) for k in order]
        assert len(set(shown)) == 5
        _CNT[t] += 1
        return shown, str(t + 1)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if isinstance(w, (int, F)) and not isinstance(w, bool) and F(w) != A and ok(F(w)) and F(w) not in given:
            given.append(F(w))
    neg_ok = A <= 0 or any(g <= 0 for g in given)
    if A.denominator > 1:
        step = F(1, A.denominator)
    else:
        a = abs(A)
        step = F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10 if a < 1000 else 50)
        gaps = [abs(g - A) for g in given if g.denominator == 1]
        if gaps and min(gaps) > step and a >= 30:
            step = min(gaps) if min(gaps) <= a / 4 else step
    fills = []
    for k in range(1, 40):
        for c in (A - k * step, A + k * step):
            if c not in given and c not in fills and ok(c) and (neg_ok or c > 0):
                fills.append(c)
    sg, lg = [g for g in given if g < A], [g for g in given if g > A]
    sf = sorted([f for f in fills if f < A], key=lambda v: A - v)
    lf = sorted([f for f in fills if f > A], key=lambda v: v - A)
    feas, cost = [], {}
    for t in range(5):
        if t <= len(sg) + len(sf) and 4 - t <= len(lg) + len(lf):
            feas.append(t)
            cost[t] = 1.5 * (max(0, t - len(sg)) + max(0, 4 - t - len(lg)))
    assert feas, ("보기를 만들 수 없음", ans, wrong)
    t = _least(r, feas, cost)
    chosen = (sg + sf)[:t] + (lg + lf)[:4 - t]
    chosen = [int(c) if (isinstance(ans, int) and c.denominator == 1) else c for c in chosen]
    ch, a = _cm.mc(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)
    assert int(a) - 1 == t, (ans, chosen, a, t)
    _CNT[t] += 1
    return ch, a


def mcs(r, ans, wrong):
    """문자열 보기 5개: 정답 자리를 덜 쓴 번호로, 오답은 섞는다."""
    opts = [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 4, (ans, wrong)
    t = _least(r, range(5))
    r.shuffle(opts)
    order = opts[:t] + [ans] + opts[t:]
    _CNT[t] += 1
    return order, str(t + 1)


def pick_sets(r, key, SETS):
    """<보기> 고르기: SETS 순서(ㄱ, ㄴ, …)를 지키면서 정답 key 가 덜 쓴 번호에 오게 나머지 4개를 고른다."""
    i = SETS.index(key)
    before, after = SETS[:i], SETS[i + 1:]
    feas = [t for t in range(5) if t <= len(before) and 4 - t <= len(after)]
    t = _least(r, feas)
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=SETS.index)
    _CNT[t] += 1
    return opts, str(t + 1)
# ======================================================================


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
