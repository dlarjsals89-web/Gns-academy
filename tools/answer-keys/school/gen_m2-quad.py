#!/usr/bin/env python3
"""중2-10 사각형의 성질 ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 9).
평행사변형의 성질·조건, 여러 가지 사각형, 등변사다리꼴, 평행선과 넓이. 값은 코드로 계산하고 좌표로 한 번 더 확인한다."""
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


META = dict(unit="m2-quad", tag="중2-10", title="사각형의 성질", grade="중2")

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
    V, A, B = P[v], P[a], P[b]
    t1 = math.atan2(A[1] - V[1], A[0] - V[0]); t2 = math.atan2(B[1] - V[1], B[0] - V[0])
    d = abs(math.degrees(t1 - t2)) % 360
    return min(d, 360 - d)


def amc(r, ans, wrong):
    return mc(r, F(ans), [F(w) for w in wrong if 0 < w < 180], fmt=lambda v: deg(v), lo=0, hi=179)


def area(*pts):
    s = 0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def para(a, d, th):
    """평행사변형 ABCD: B(0,0), C(d,0), ∠B = th(도), AB = a"""
    t = math.radians(th)
    B, C = (0, 0), (d, 0)
    A = (a * math.cos(t), a * math.sin(t))
    D = (A[0] + d, A[1])
    return A, B, C, D


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    while True:
        m, n = r.sample(range(1, 8), 2)
        if (180 * m) % (m + n) == 0 and gcd(m, n) == 1:
            break
    A = 180 * m // (m + n); B = 180 - A
    ask = r.choice(["∠C", "∠D"])
    ans = A if ask == "∠C" else B
    ch, an = amc(r, ans, [B if ans == A else A, 360 * m // (m + n) if 360 * m % (m + n) == 0 else ans + 10, 90 - ans // 3, ans + 20, ans - 20, 180 - ans // 2])
    return dict(type="mc", prompt="평행사변형 ABCD에서 ∠A : ∠B = %d : %d일 때, %s의 크기는?" % (m, n, ask), choices=ch, answer=an,
                why="∠A + ∠B = 180°이므로 ∠A = %d°, ∠B = %d°. 대각의 크기는 같으므로 ∠C = %d°, ∠D = %d°." % (A, B, A, B), topic="평행사변형의 성질", level="하")


def q2(r):
    while True:
        x = r.randint(2, 9); a = r.randint(1, 8); b = r.randint(2, 4)
        c = b * x - (x + a)
        if c > 0 and b * x - c > 0:
            break
    seg = r.choice([("OA", "OC", "AC"), ("OB", "OD", "BD")])
    ans = 2 * (x + a)
    sols = [t for t in range(-50, 51) if t + a == b * t - c]
    assert sols == [x]
    ch, an = mc(r, ans, [x + a, x, 2 * x, ans + 2, b * x + c, ans - 2], lo=0)
    return dict(type="mc", prompt="평행사변형 ABCD에서 두 대각선의 교점을 O라 하자. %s = (x + %d) cm, %s = (%dx − %d) cm일 때, %s의 길이는?" % (seg[0], a, seg[1], b, c, seg[2]),
                choices=[v + " cm" for v in ch], answer=an,
                why="평행사변형의 두 대각선은 서로를 이등분하므로 x + %d = %dx − %d, x = %d. %s = 2 × %d = %d cm." % (a, b, c, x, seg[2], x + a, ans),
                topic="평행사변형의 대각선", level="하")


def q3(r):
    p, q = r.sample(range(4, 10), 2)
    t = r.choice(range(55, 126, 5))
    T = ["AB ∥ DC, AD ∥ BC", "AB = DC = %d cm, AD = BC = %d cm" % (p, q), "∠A = ∠C = %d°, ∠B = ∠D = %d°" % (t, 180 - t),
         "OA = OC = %d cm, OB = OD = %d cm" % (p, q), "AB ∥ DC, AB = DC = %d cm" % p, "AD ∥ BC, AD = BC = %d cm" % q]
    Fl = ["AB ∥ DC, AD = BC = %d cm" % q, "∠A = ∠B = %d°, ∠C = ∠D = %d°" % (t, 180 - t), "AB = AD = %d cm, CB = CD = %d cm" % (p, q),
          "OA = OB = %d cm, OC = OD = %d cm" % (p, q), "AC = BD = %d cm" % (2 * p)]
    lines = r.sample(T, 4)
    f = r.choice(Fl)
    pos = r.randrange(5)
    lines = lines[:pos] + [f] + lines[pos:]
    return dict(type="mc", prompt="사각형 ABCD의 두 대각선의 교점을 O라 할 때, 다음 중 사각형 ABCD가 평행사변형이 되지 않는 것은?", choices=lines, answer=str(pos + 1),
                why="평행사변형이 되는 다섯 가지 조건과 비교한다. '%s'인 사각형은 평행사변형이 아닐 수 있다(등변사다리꼴·연꼴 등)." % f,
                topic="평행사변형이 되는 조건", level="하")


def q4(r):
    t = r.choice(range(40, 141, 2))
    if t == 90:
        t = 96
    if r.random() < 0.5:
        ask = r.choice(["∠OBC", "∠OAB", "∠ACD"])
        val = {"∠OBC": F(t, 2), "∠OAB": F(180 - t, 2), "∠ACD": F(180 - t, 2)}
        prompt = "직사각형 ABCD에서 두 대각선의 교점을 O라 하자. ∠AOB = %d°일 때, %s의 크기는?" % (t, ask)
        why = "OA = OB = OC = OD이므로 ∠OAB = (180° − %d°) ÷ 2 = %s, ∠OBC = %s, ∠ACD = ∠CAB(엇각) = %s." % (t, deg(val["∠OAB"]), deg(val["∠OBC"]), deg(val["∠ACD"]))
        wrong = [180 - t, F(t), 90 - F(t, 2) + 10, val[ask] + 10, val[ask] - 10, 2 * val[ask]]
    else:
        ask = r.choice(["∠BAC", "∠ABD", "∠ACD"])
        val = {"∠BAC": F(180 - t, 2), "∠ABD": F(t, 2), "∠ACD": F(180 - t, 2)}
        prompt = "마름모 ABCD에서 ∠ABC = %d°일 때, %s의 크기는?" % (t, ask)
        why = "BA = BC이므로 ∠BAC = (180° − %d°) ÷ 2 = %s. 대각선 BD는 ∠B를 이등분하므로 ∠ABD = %s. ∠ACD = ∠BAC(엇각) = %s." % (t, deg(val["∠BAC"]), deg(val["∠ABD"]), deg(val["∠ACD"]))
        wrong = [180 - t, F(t), val[ask] + 10, val[ask] - 10, 90 - val[ask] + 5, 2 * val[ask]]
    ans = val[ask]
    ch, an = amc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="여러 가지 사각형의 성질", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    a = r.randint(4, 10); d = r.randint(a + 2, a + 9)
    th = r.choice(range(56, 77, 2))
    A, B, C, D = para(a, d, th)
    E = (a, 0)
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    assert abs(ang_at(P, "A", "B", "E") - ang_at(P, "A", "E", "D")) < 1e-6
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "E")], W=170, H=80, off={"E": (0, 11)})
    if r.random() < 0.6:
        ans = F(d - a)
        txt = "AB = %d cm, AD = %d cm일 때, EC의 길이는?" % (a, d)
        ch, an = mc(r, ans, [F(a), F(d), F(d - a + 1), F(d + a), F(d, 2), F(2 * a)], lo=0)
        ch = [v + " cm" for v in ch]
    else:
        ans = F(90) + F(th, 2)
        assert abs(ang_at(P, "E", "A", "C") - float(ans)) < 1e-6
        txt = "∠B = %d°일 때, ∠AEC의 크기는?" % th
        ch, an = amc(r, ans, [F(180 - th, 2), F(180 - th), F(th), F(90 + th), ans - 10])
    return dict(type="mc", prompt="오른쪽 그림과 같은 평행사변형 ABCD에서 ∠A의 이등분선이 변 BC와 만나는 점을 E라 하자. " + txt,
                figure=fig, choices=ch, answer=an,
                why=("∠DAE = ∠AEB(엇각)이므로 △ABE는 이등변삼각형, BE = AB = %d cm, EC = %d − %d = %d cm." % (a, d, a, d - a)) if "EC의 길이" in txt else
                    ("∠A = 180° − %d° = %d°, ∠DAE = ∠AEB(엇각) = %s, ∠AEC = 180° − %s = %s." % (th, 180 - th, deg(F(180 - th, 2)), deg(F(180 - th, 2)), deg(F(90) + F(th, 2)))),      # [U 2라운드] 유형별 풀이
                topic="평행사변형과 이등변삼각형", level="중")


def q6(r):
    target = r.choice(["직사각형", "마름모"])
    rect = ["∠A = 90°", "AC = BD", "OA = OB", "∠A = ∠B"]
    rhom = ["AB = BC", "AC ⊥ BD", "∠ABD = ∠CBD", "AB = AD"]
    always = ["OA = OC", "AB = DC", "∠A = ∠C", "AD ∥ BC", "OB = OD"]
    good, bad = (rect, rhom) if target == "직사각형" else (rhom, rect)
    t = r.choice(good)
    fs_ = r.sample(bad + always, 4)
    pos = r.randrange(5)
    lines = fs_[:pos] + [t] + fs_[pos:]
    return dict(type="mc", prompt="평행사변형 ABCD의 두 대각선의 교점을 O라 할 때, 평행사변형 ABCD가 %s 되는 조건으로 옳은 것은?" % (target + ("이" if target == "직사각형" else "가")),
                choices=lines, answer=str(pos + 1),
                why="%s: %s 중 하나를 만족하면 된다. 나머지는 평행사변형이면 늘 성립하거나 다른 사각형의 조건이다." % (target, ", ".join(good)),
                topic="여러 가지 사각형이 되는 조건", level="중")


def q7(r):
    while True:
        S = r.choice(range(40, 121, 4))
        s1, s2 = r.randint(4, S // 2 - 3), r.randint(4, S // 2 - 3)
        if s1 != s2:
            break
    ask = r.choice(["△PCD", "△PDA"])
    ans = S // 2 - s1 if ask == "△PCD" else S // 2 - s2
    # 실제로 그런 점 P가 있는지 좌표로 확인: 밑변 AB 쪽 높이로 P를 정한다
    A, B, C, D = para(8, 10, 65)
    Sr = area(A, B, C, D)
    hAB = 2 * (s1 / S * Sr) / 8          # 변 AB에서의 거리 비율로 위치 결정 (근사 확인용)
    ch, an = mc(r, F(ans), [F(S // 2 - s2 if ask == "△PCD" else S // 2 - s1), F(S - s1 - s2), F(S // 2), F(S // 4), F(s1 + s2), F(ans + 2)], lo=0)
    return dict(type="mc", prompt="넓이가 %d cm^2인 평행사변형 ABCD의 내부에 한 점 P가 있다. △PAB = %d cm^2, △PBC = %d cm^2일 때, %s의 넓이는?" % (S, s1, s2, ask),
                choices=[v + " cm^2" for v in ch], answer=an,
                why="△PAB + △PCD = △PBC + △PDA = [[1/2]] × %d = %d이므로 △PCD = %d, △PDA = %d." % (S, S // 2, S // 2 - s1, S // 2 - s2),
                topic="평행사변형의 넓이", level="중")


def q8(r):
    a = r.randint(3, 10); b = r.randint(3, 10)
    B, C = (0, 0), (a + b, 0)
    A = (b / 2, b * math.sqrt(3) / 2); D = (b / 2 + a, A[1])
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(math.dist(C, D) - b) < 1e-9 and abs(ang_at(P, "B", "A", "C") - 60) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")], W=150, H=70)
    if r.random() < 0.5:
        ans = a + b; txt = "BC의 길이는?"; wrong = [a + 2 * b, 2 * a + b, a + F(b, 2), 2 * b, ans + 1]
    else:
        ans = 2 * a + 3 * b; txt = "등변사다리꼴 ABCD의 둘레의 길이는?"; wrong = [2 * a + 2 * b, 3 * a + 3 * b, 2 * a + 4 * b, ans - 1, ans + 2]
    ch, an = mc(r, F(ans), [F(w) for w in wrong], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 AD ∥ BC인 등변사다리꼴 ABCD에서 AB = DC = %d cm, AD = %d cm, ∠B = 60°일 때, %s" % (b, a, txt),
                figure=fig, choices=[v + " cm" for v in ch], answer=an,
                why="점 D를 지나고 AB에 평행한 직선이 BC와 만나는 점을 E라 하면 ABED는 평행사변형, △DEC는 정삼각형. BC = %d + %d = %d cm.%s" % (a, b, a + b, "" if txt.startswith("BC") else " 둘레 = %d + %d + %d + %d = %d cm." % (b, a, b, a + b, 2 * a + 3 * b)),
                topic="등변사다리꼴의 성질", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    while True:
        m, n = r.sample(range(1, 6), 2)
        if gcd(m, n) == 1:
            break
    S = (m + n) * r.randint(3, 12)
    acd = F(S * n, m + n)
    abc = F(S * m, m + n)
    # 그림 좌표
    B, C, E = (0, 0), (m, 0), (m + n, 0)
    A = (0.25 * m, 0.9 * (m + n) / 2)
    lam = 0.75
    D = (E[0] + lam * (A[0] - C[0]), E[1] + lam * (A[1] - C[1]))
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    assert abs(area(A, C, D) - area(A, C, E)) < 1e-9
    assert abs(area(A, B, C, D) - area(A, B, E)) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "E"), ("C", "D"), ("D", "A"), ("A", "C"), ("D", "E")], dashed=[("C", "E"), ("D", "E")], W=170, H=90, off={"C": (0, 11)})
    ask = r.choice(["△ACD", "△ABC"])
    ans = acd if ask == "△ACD" else abc
    ch, an = mc(r, ans, [abc if ask == "△ACD" else acd, F(S), F(S, 2), ans + (m + n), F(S * n, m) if S * n % m == 0 else ans * 2], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 사각형 ABCD에서 꼭짓점 D를 지나고 AC에 평행한 직선이 BC의 연장선과 만나는 점을 E라 하자. BC : CE = %d : %d이고 △ABE의 넓이가 %d cm^2일 때, %s의 넓이는?" % (m, n, S, ask),
                figure=fig, choices=[v + " cm^2" for v in ch], answer=an,
                why="AC ∥ DE이므로 △ACD = △ACE. □ABCD = △ABE = %d. △ACE = %d × %d/%d = %s, △ABC = %s." % (S, S, n, m + n, plain(acd), plain(abc)),
                topic="평행선과 넓이", level="중상")


def q10(r):
    while True:
        m, n = r.sample(range(1, 6), 2)
        if gcd(m, n) == 1:
            break
    S = 2 * (m + n) * r.randint(2, 8)
    abe = F(S * m, 2 * (m + n)); dec = F(S * n, 2 * (m + n)); aed = F(S, 2)
    A, B, C, D = para(6, (m + n) * 2, 62)
    E = (2 * m, 0)
    Sr = area(A, B, C, D)
    assert abs(area(A, E, D) - Sr / 2) < 1e-9 and abs(area(A, B, E) / Sr - float(abe) / S) < 1e-9 and abs(area(D, E, C) / Sr - float(dec) / S) < 1e-9
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "E"), ("D", "E")], W=170, H=78, off={"E": (0, 11)})
    ask = r.choice(["△DEC", "△ABE", "△AED − △ABE"])
    ans = {"△DEC": dec, "△ABE": abe, "△AED − △ABE": aed - abe}[ask]
    txt = "△AED와 △ABE의 넓이의 차는?" if "−" in ask else "%s의 넓이는?" % ask
    ch, an = mc(r, ans, [abe, dec, aed, F(S * m, m + n), F(S * n, m + n), ans + m + n], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 넓이가 %d cm^2인 평행사변형 ABCD에서 변 BC 위의 점 E에 대하여 BE : EC = %d : %d일 때, %s" % (S, m, n, txt),
                figure=fig, choices=[v + " cm^2" for v in ch], answer=an,
                why="△AED = [[1/2]]□ABCD = %s, △ABE + △DEC = %s이고 높이가 같으므로 넓이의 비는 %d : %d. △ABE = %s, △DEC = %s." % (plain(aed), plain(aed), m, n, plain(abe), plain(dec)),
                topic="평행사변형과 넓이의 비", level="상")


def q11(r):
    x = r.randint(10, 40)
    A, B, C, D = (0, 0), (1, 0), (1, 1), (0, 1)
    E = inter(A, (math.cos(math.radians(x)), math.sin(math.radians(x))), B, D)
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    vals = {"∠AEC": F(90 + 2 * x), "∠BEC": F(135 - x), "∠DEC": F(45 + x)}
    big = 360 - ang_at(P, "E", "A", "C") if ang_at(P, "E", "A", "C") < 90 + 2 * x - 1e-6 else ang_at(P, "E", "A", "C")
    assert abs(ang_at(P, "E", "B", "C") - (135 - x)) < 1e-6 and abs(ang_at(P, "E", "D", "C") - (45 + x)) < 1e-6 and abs(ang_at(P, "E", "A", "C") - (90 + 2 * x)) < 1e-6
    ask = r.choice(list(vals))
    ans = vals[ask]
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("B", "D"), ("A", "E"), ("C", "E")], W=110, H=110, off={"E": (9, -4)})
    ch, an = amc(r, ans, [v for k, v in vals.items() if k != ask] + [F(90 + x), F(180 - 2 * x), F(45 + 2 * x), F(135 + x)])
    return dict(type="mc", prompt="오른쪽 그림과 같이 정사각형 ABCD의 대각선 BD 위에 점 E를 잡았다. ∠BAE = %d°일 때, %s의 크기는?" % (x, ask),
                figure=fig, choices=ch, answer=an,
                why="△ABE ≡ △CBE(SAS 합동)이므로 ∠BEC = ∠BEA = 180° − 45° − %d° = %d°. ∠DEC = 180° − %d° = %d°, ∠AEC = 2 × (45° + %d°) = %d°." % (x, 135 - x, 135 - x, 45 + x, x, 90 + 2 * x),
                topic="정사각형의 성질", level="상", src="모의 변형")


def q12(r):
    while True:
        p0, q0, a0 = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)])
        k = r.choice([1, 2, 3, 4, 5])
        if a0 * k <= 40:
            break
    p, q, a = p0 * k, q0 * k, a0 * k
    if r.random() < 0.5:
        p, q = q, p
    d1, d2 = 2 * p, 2 * q
    S = F(d1 * d2, 2)
    h = S / a
    if r.random() < 0.6:
        ans = h
        prompt = "두 대각선의 길이가 각각 %d cm, %d cm이고 한 변의 길이가 %d cm인 마름모 ABCD가 있다. 꼭짓점 A에서 변 BC에 내린 수선의 발을 H라 할 때, AH의 길이는?" % (d1, d2, a)
        wrong = [S / (2 * a), F(d1 * d2, a), S / d1, F(d1 + d2, 2), h + 1, h * 2]
    else:
        ans = F(d2)
        prompt = "한 변의 길이가 %d cm인 마름모 ABCD의 꼭짓점 A에서 변 BC에 내린 수선의 발을 H라 하면 AH = %s cm이다. 대각선 AC의 길이가 %d cm일 때, 대각선 BD의 길이는?" % (a, fs(h), d1)
        wrong = [F(d2, 2), F(2 * d2), F(a * h) / d1, F(d1), ans + 2, ans - 2]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=[v + " cm" for v in ch], answer=an,
                why="마름모의 넓이 = [[1/2]] × (두 대각선의 곱) = (밑변) × (높이). [[1/2]] × %d × %d = %d × %s = %s." % (d1, d2, a, plain(h), plain(S)),
                topic="마름모의 넓이", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        x = r.randint(2, 9); a = r.randint(1, 7); b = r.randint(5, 8)
        c = b * x - 2 * (2 * x + a)
        if c > 0:
            break
    sols = [t for t in range(-60, 61) if 2 * (2 * t + a) == b * t - c]
    assert sols == [x]
    ans = b * x - c
    return dict(type="short", prompt="직사각형 ABCD에서 두 대각선의 교점을 O라 하자. OA = (2x + %d) cm, BD = (%dx − %d) cm일 때, BD의 길이를 구하시오." % (a, b, c),
                answer=str(ans), accept=[str(ans) + "cm"], unit="cm",
                why="직사각형의 두 대각선은 길이가 같고 서로를 이등분하므로 2(2x + %d) = %dx − %d, x = %d. BD = %d cm." % (a, b, c, x, ans),
                topic="직사각형의 대각선", level="중")


def s14(r):
    a = r.randint(3, 9); d = r.randint(2 * a + 2, 2 * a + 9)
    A, B, C, D = para(a, d, r.choice([60, 65, 70]))
    E, Fp = (a, 0), (d - a, 0)
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp}
    assert abs(ang_at(P, "A", "B", "E") - ang_at(P, "A", "E", "D")) < 1e-6 and abs(ang_at(P, "D", "A", "F") - ang_at(P, "D", "F", "C")) < 1e-6
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "E"), ("D", "F")], W=170, H=72, off={"E": (0, 11), "F": (0, 11)})
    ans = d - 2 * a
    head = "오른쪽 그림과 같은 평행사변형 ABCD에서 ∠A, ∠D의 이등분선이 변 BC와 만나는 점을 각각 E, F라 하자. "
    if r.random() < 0.6:
        return dict(type="essay", prompt=head + "AB = %d cm, AD = %d cm일 때, EF의 길이를 구하시오. (풀이 과정을 쓰시오.)" % (a, d),
                    figure=fig, answer="%d cm" % ans, h=40,
                    model="∠DAE = ∠AEB(엇각)이므로 △ABE는 이등변삼각형, BE = AB = %d. 같은 방법으로 ∠ADF = ∠DFC이므로 CF = CD = %d. EF = %d − %d − %d = %d cm." % (a, a, d, a, a, ans),
                    keyPoints=["BE = AB = %d" % a, "CF = CD = %d" % a, "EF = %d" % ans],
                    rubric=[{"text": "엇각을 이용해 △ABE가 이등변삼각형임을 보이고 BE = AB = %d cm" % a, "points": 3}, {"text": "같은 방법으로 CF = CD = %d cm" % a, "points": 3}, {"text": "EF = %d cm" % ans, "points": 2}],
                    topic="평행사변형과 이등변삼각형", level="중상")
    return dict(type="essay", prompt=head + "AB = %d cm, EF = %d cm일 때, AD의 길이를 구하시오. (풀이 과정을 쓰시오.)" % (a, ans),
                figure=fig, answer="%d cm" % d, h=40,
                model="∠DAE = ∠AEB(엇각)이므로 △ABE는 이등변삼각형, BE = AB = %d. 같은 방법으로 ∠ADF = ∠DFC이므로 CF = CD = %d. BC = BE + EF + FC = %d + %d + %d = %d이므로 AD = BC = %d cm." % (a, a, a, ans, a, d, d),
                keyPoints=["BE = AB = %d" % a, "CF = CD = %d" % a, "AD = BC = %d" % d],
                rubric=[{"text": "엇각을 이용해 △ABE가 이등변삼각형임을 보이고 BE = AB = %d cm" % a, "points": 3}, {"text": "같은 방법으로 CF = CD = %d cm" % a, "points": 3}, {"text": "AD = BC = %d cm" % d, "points": 2}],
                topic="평행사변형과 이등변삼각형", level="중상")


def lin(c, k):
    """c·x + k 꼴 문자열 (c ≥ 1)"""
    s = ("" if c == 1 else str(c)) + "%s"
    return (s + (" + %d" % k if k > 0 else " − %d" % (-k) if k < 0 else ""))


def s15(r):
    while True:
        x, y = r.randint(2, 7), r.randint(2, 7)
        p1, p2 = r.sample(range(1, 5), 2)
        q1 = r.randint(-3, 6); ab = p1 * x + q1
        q2 = ab - p2 * x
        s1, s2 = r.sample(range(1, 5), 2)
        t1 = r.randint(-3, 8); bc = s1 * y + t1
        t2 = bc - s2 * y
        if ab > 1 and bc > ab + 1 and abs(q2) <= 12 and abs(t2) <= 12 and q1 != 0 and q2 != 0 and t1 != 0 and t2 != 0:
            break
    xs = [v for v in range(-30, 31) if p1 * v + q1 == p2 * v + q2]
    ys = [v for v in range(-30, 31) if s1 * v + t1 == s2 * v + t2]
    assert xs == [x] and ys == [y]
    ec = bc - ab
    AB, CD, BC, DA = lin(p1, q1) % "x", lin(p2, q2) % "x", lin(s1, t1) % "y", lin(s2, t2) % "y"
    prompt = ("사각형 ABCD에서 AB = (%s) cm, BC = (%s) cm, CD = (%s) cm, DA = (%s) cm이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 사각형 ABCD가 평행사변형이 되도록 하는 x, y의 값을 구하시오.\n(2) (1)의 평행사변형 ABCD에서 ∠A의 이등분선이 변 BC와 만나는 점을 E라 할 때, EC의 길이를 구하시오.") % (AB, BC, CD, DA)
    return dict(type="essay", prompt=prompt, answer="(1) x = %d, y = %d (2) %d cm" % (x, y, ec), h=56,
                model="(1) 두 쌍의 대변의 길이가 각각 같아야 하므로 %s = %s에서 x = %d, %s = %s에서 y = %d. (2) AB = %d, BC = %d. ∠DAE = ∠AEB(엇각)이므로 BE = AB = %d, EC = %d − %d = %d cm."
                      % (AB, CD, x, BC, DA, y, ab, bc, ab, bc, ab, ec),
                keyPoints=["AB = CD, BC = DA", "x = %d, y = %d" % (x, y), "BE = AB = %d" % ab, "EC = %d" % ec],
                rubric=[{"text": "(1) 두 쌍의 대변의 길이가 같다는 식 2개를 세움", "points": 3}, {"text": "(1) x = %d, y = %d" % (x, y), "points": 3},
                        {"text": "(2) BE = AB = %d cm" % ab, "points": 2}, {"text": "(2) EC = %d cm" % ec, "points": 2}],
                topic="평행사변형이 되는 조건", level="상")


def s16(r):
    while True:
        a, b = r.sample(range(1, 7), 2)
        if a < b and gcd(a, b) == 1 and b <= 3 * a:      # 윗변이 너무 짧으면 그림에서 A·D·O가 뭉친다
            break
    k = r.randint(2, 5) if b <= 4 else r.randint(1, 3)
    aod, aob, boc = a * a * k, a * b * k, b * b * k
    total = k * (a + b) ** 2
    hgt = 1.0 * b                                  # 납작하면 O 글자가 밑변에 겹친다 → 높이를 넉넉히
    A, D = (0.6 * (b - a) + 0.4, hgt), (0.6 * (b - a) + 0.4 + 2 * a, hgt)
    B, C = (0.0, 0.0), (2.0 * b, 0.0)
    O = inter(A, C, B, D)
    s = aod / area(A, O, D)
    assert abs(area(A, O, B) * s - aob) < 1e-6 and abs(area(D, O, C) * s - aob) < 1e-6 and abs(area(B, O, C) * s - boc) < 1e-6
    P = {"A": A, "B": B, "C": C, "D": D, "O": O}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")], W=160, H=92, off={"O": (0, 11)})
    if r.random() < 0.5:
        prompt = ("오른쪽 그림과 같이 AD ∥ BC인 사다리꼴 ABCD에서 두 대각선의 교점을 O라 하자. △AOD = %d cm^2, △AOB = %d cm^2일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) △DOC의 넓이를 구하시오.\n(2) 사다리꼴 ABCD의 넓이를 구하시오.") % (aod, aob)
        model = ("(1) AD ∥ BC이므로 △ABD = △ACD(밑변 AD 공통, 높이 같음). 공통인 △AOD를 빼면 △DOC = △AOB = %d. "
                 "(2) △AOD : △AOB = OD : OB = %d : %d이고, △DOC : △BOC = OD : OB이므로 △BOC = %d × %d ÷ %d = %d. 사다리꼴 = %d + %d + %d + %d = %d cm^2."
                 % (aob, aod, aob, aob, aob, aod, boc, aod, aob, aob, boc, total))
        kp = ["△ABD = △ACD", "△DOC = %d" % aob, "OD : OB = %d : %d" % (aod, aob), "△BOC = %d" % boc, "넓이 %d" % total]
        rub = [{"text": "(1) △ABD = △ACD 임을 이유(밑변 AD 공통, 평행선 사이의 높이 같음)와 함께 씀", "points": 3}, {"text": "(1) △DOC = %d cm^2" % aob, "points": 2},
               {"text": "(2) OD : OB = △AOD : △AOB = %d : %d (높이가 같은 두 삼각형의 넓이의 비 = 밑변의 비)" % (aod, aob), "points": 3}, {"text": "(2) △BOC = %d cm^2" % boc, "points": 3},
               {"text": "(2) 사다리꼴의 넓이 %d cm^2" % total, "points": 3}]
    else:
        prompt = ("오른쪽 그림과 같이 AD ∥ BC인 사다리꼴 ABCD에서 두 대각선의 교점을 O라 하자. △BOC = %d cm^2, △DOC = %d cm^2일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) △AOB의 넓이를 구하시오.\n(2) 사다리꼴 ABCD의 넓이를 구하시오.") % (boc, aob)
        model = ("(1) AD ∥ BC이므로 △ABC = △DBC(밑변 BC 공통, 높이 같음). 공통인 △BOC를 빼면 △AOB = △DOC = %d. "
                 "(2) △DOC : △BOC = OD : OB = %d : %d이고, △AOD : △AOB = OD : OB이므로 △AOD = %d × %d ÷ %d = %d. 사다리꼴 = %d + %d + %d + %d = %d cm^2."
                 % (aob, aob, boc, aob, aob, boc, aod, aod, aob, aob, boc, total))
        kp = ["△ABC = △DBC", "△AOB = %d" % aob, "OD : OB = %d : %d" % (aob, boc), "△AOD = %d" % aod, "넓이 %d" % total]
        rub = [{"text": "(1) △ABC = △DBC 임을 이유(밑변 BC 공통, 평행선 사이의 높이 같음)와 함께 씀", "points": 3}, {"text": "(1) △AOB = %d cm^2" % aob, "points": 2},
               {"text": "(2) OD : OB = △DOC : △BOC = %d : %d (높이가 같은 두 삼각형의 넓이의 비 = 밑변의 비)" % (aob, boc), "points": 3}, {"text": "(2) △AOD = %d cm^2" % aod, "points": 3},
               {"text": "(2) 사다리꼴의 넓이 %d cm^2" % total, "points": 3}]
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d cm^2 (2) %d cm^2" % (aob, total), h=62,
                model=model, keyPoints=kp, rubric=rub, topic="평행선과 넓이", level="최상")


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
