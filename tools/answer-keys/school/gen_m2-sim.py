#!/usr/bin/env python3
"""중2-11 도형의 닮음 ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 9).
닮음의 성질, 삼각형의 닮음 조건, 직각삼각형의 닮음, 평행선과 선분의 길이의 비, 중점연결정리, 삼각형의 무게중심, 닮은 도형의 넓이의 비, 닮은 입체도형의 겉넓이·부피의 비.
값은 코드로 계산하고 좌표로 한 번 더 확인한다."""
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


META = dict(unit="m2-sim", tag="중2-11", title="도형의 닮음", grade="중2")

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


def area(*pts):
    s = 0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def ang_at(P, v, a, b):
    V, A, B = P[v], P[a], P[b]
    t1 = math.atan2(A[1] - V[1], A[0] - V[0]); t2 = math.atan2(B[1] - V[1], B[0] - V[0])
    d = abs(math.degrees(t1 - t2)) % 360
    return min(d, 360 - d)


def cm(ch, u="cm"):
    return [v + " " + u for v in ch]


def along(P, Q, t):
    return (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t)


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    while True:
        m, n = r.sample(range(2, 7), 2)
        if gcd(m, n) == 1:
            break
    a, b, c = [m * r.randint(2, 4) for _ in range(3)]
    while not (a < b + c and b < a + c and c < a + b and len({a, b, c}) == 3):
        a, b, c = [m * r.randint(2, 5) for _ in range(3)]
    k = F(n, m)
    ask = r.choice(["EF", "둘레"])
    if ask == "EF":
        ans = a * k; txt = "EF의 길이는?"; wrong = [F(a) * m / n, ans + 1, ans - 1, F(a + n - m), c * k]
    else:
        ans = (a + b + c) * k; txt = "△DEF의 둘레의 길이는?"; wrong = [F(a + b + c), (a + b + c) * k * k, ans + n, ans - n, F(a + b + c) * m / n]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="△ABC ∽ △DEF이고 AB = %d cm, BC = %d cm, CA = %d cm, DE = %s cm일 때, %s" % (c, a, b, fs(c * k), txt),
                choices=cm(ch), answer=an, why="닮음비는 AB : DE = %d : %s = %d : %d. %s = %s cm." % (c, plain(c * k), m, n, ask, plain(ans)),
                topic="닮음의 성질", level="하")


def q2(r):
    while True:
        p, q, s = sorted(r.sample(range(3, 10), 3))
        if p + q > s:
            break
    k = F(r.choice([3, 4, 5, 6]), r.choice([1, 2]))        # k = 1(같은 삼각형)이 되지 않게
    good = sorted([p * k, q * k, s * k])
    if any(x.denominator != 1 for x in good):
        k = F(2); good = [p * 2, q * 2, s * 2]
    good = [int(x) for x in good]
    bads = set()
    tries = 0
    while len(bads) < 4 and tries < 500:
        tries += 1
        t = list(good)
        t[r.randrange(3)] += r.choice([-2, -1, 1, 2])
        t = sorted(t)
        prop = F(t[0], p) == F(t[1], q) == F(t[2], s)
        if t[0] > 0 and t[0] + t[1] > t[2] and not prop:
            bads.add(tuple(t))
    assert len(bads) == 4
    bads = list(bads)[:4]
    opts = [tuple(good)] + bads
    r.shuffle(opts)
    for o in opts:
        assert (F(o[0], p) == F(o[1], q) == F(o[2], s)) == (o == tuple(good))
    lines = ["%d cm, %d cm, %d cm" % o for o in opts]
    return dict(type="mc", prompt="세 변의 길이가 %d cm, %d cm, %d cm인 삼각형과 닮은 삼각형의 세 변의 길이는?" % (p, q, s), choices=lines, answer=str(opts.index(tuple(good)) + 1),
                why="세 쌍의 대응변의 길이의 비가 모두 같아야 한다(SSS 닮음): %d : %d : %d = %d : %d : %d." % (p, q, s, *good), topic="삼각형의 닮음 조건", level="하")


def q3(r):
    """[12/20 교체] 3번(넓이비가 10·16번과 겹침) → 닮은 입체도형의 겉넓이의 비·부피의 비"""
    while True:
        m, n = r.sample(range(1, 6), 2)
        if gcd(m, n) == 1 and m < n:
            break
    solid = r.choice(["직육면체", "원기둥", "사각뿔", "삼각기둥", "원뿔"])
    kind = r.choice(["부피", "겉넓이", "부피역", "비"])
    if kind == "부피":
        V = m ** 3 * r.randint(1, 4)
        ans = F(V * n ** 3, m ** 3); u = "cm^3"
        txt = "작은 %s의 부피가 %d cm^3일 때, 큰 %s의 부피는?" % (solid, V, solid)
        wrong = [F(V * n * n, m * m) if (V * n * n) % (m * m) == 0 else ans + n, F(V * n, m) if (V * n) % m == 0 else ans + 2 * n, ans * 2, F(V * (n ** 3 - m ** 3), m ** 3) if V * (n ** 3 - m ** 3) % m ** 3 == 0 else ans - n]
        why = "부피의 비는 %d^3 : %d^3 = %d : %d이므로 %d × [[%d/%d]] = %s cm^3." % (m, n, m ** 3, n ** 3, V, n ** 3, m ** 3, plain(ans))
    elif kind == "부피역":
        V = n ** 3 * r.randint(1, 3)
        ans = F(V * m ** 3, n ** 3); u = "cm^3"
        txt = "큰 %s의 부피가 %d cm^3일 때, 작은 %s의 부피는?" % (solid, V, solid)
        wrong = [F(V * m * m, n * n), F(V * m, n), ans * 2, ans + 1, F(V, n)]
        why = "부피의 비는 %d : %d이므로 %d × [[%d/%d]] = %s cm^3." % (m ** 3, n ** 3, V, m ** 3, n ** 3, plain(ans))
    elif kind == "겉넓이":
        S = m * m * r.randint(2, 9)
        ans = F(S * n * n, m * m); u = "cm^2"
        txt = "작은 %s의 겉넓이가 %d cm^2일 때, 큰 %s의 겉넓이는?" % (solid, S, solid)
        wrong = [F(S * n, m) if (S * n) % m == 0 else ans + n, F(S * n ** 3, m ** 3) if (S * n ** 3) % m ** 3 == 0 else ans + 2 * n, ans * 2, ans - m * n]
        why = "겉넓이의 비는 %d^2 : %d^2 = %d : %d이므로 %d × [[%d/%d]] = %s cm^2." % (m, n, m * m, n * n, S, n * n, m * m, plain(ans))
    else:
        given = r.choice(["겉넓이", "부피"])
        rt = lambda a_, b_: "%d : %d" % (a_, b_)
        if given == "겉넓이":
            txt = "두 %s의 겉넓이의 비가 %d : %d일 때, 두 %s의 부피의 비는?" % (solid, m * m, n * n, solid)
            key = rt(m ** 3, n ** 3)
            why = "겉넓이의 비가 %d^2 : %d^2이므로 닮음비는 %d : %d, 부피의 비는 %d^3 : %d^3 = %s." % (m, n, m, n, m, n, key)
            wl = [rt(m * m, n * n), rt(m, n), rt(m ** 4, n ** 4), rt(m * m * m, n * n), rt(m * m, n ** 3)]
        else:
            txt = "두 %s의 부피의 비가 %d : %d일 때, 두 %s의 겉넓이의 비는?" % (solid, m ** 3, n ** 3, solid)
            key = rt(m * m, n * n)
            why = "부피의 비가 %d^3 : %d^3이므로 닮음비는 %d : %d, 겉넓이의 비는 %d^2 : %d^2 = %s." % (m, n, m, n, m, n, key)
            wl = [rt(m ** 3, n ** 3), rt(m, n), rt(m ** 3, n ** 2), rt(m * m, n ** 3), rt(m, n * n)]
        wl = [w for w in dict.fromkeys(wl) if w != key]
        k = 2
        while len(wl) < 4:
            w = rt(m * k, n * k + 1)
            if w not in wl and w != key:
                wl.append(w)
            k += 1
        ch, an = mcs(r, key, wl)
        return dict(type="mc", prompt=txt, choices=ch, answer=an, why=why, topic="닮은 입체도형의 겉넓이와 부피", level="하")
    ch, an = mc(r, ans, wrong, lo=0)
    iga = "이" if (ord(solid[-1]) - 0xAC00) % 28 else "가"
    return dict(type="mc", prompt="닮음비가 %d : %d인 두 %s%s 있다. %s" % (m, n, solid, iga, txt), choices=cm(ch, u), answer=an, why=why,
                topic="닮은 입체도형의 겉넓이와 부피", level="하")


def q4(r):
    while True:
        a, b = r.sample(range(2, 10), 2)
        c = a * r.randint(1, 4)
        if (c * b) % a == 0 and c != a:
            break
    ec = F(c * b, a)
    if r.random() < 0.5:
        ans = ec; txt = "AD = %d cm, DB = %d cm, AE = %d cm일 때, EC의 길이는?" % (a, b, c); wrong = [F(c * a, b), F(c + b - a), ec + 1, F(c * (a + b), a), F(b)]
    else:
        BC = (a + b) * r.randint(1, 3)
        ans = F(BC * a, a + b); txt = "AD = %d cm, DB = %d cm, BC = %d cm일 때, DE의 길이는?" % (a, b, BC); wrong = [F(BC * a, b), F(BC * b, a + b), ans + 1, F(BC, 2), F(BC * b, a)]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="△ABC에서 변 AB, AC 위의 점 D, E에 대하여 DE ∥ BC이다. " + txt, choices=cm(ch), answer=an,
                why="AD : DB = AE : EC, AD : AB = DE : BC를 이용한다 → %s cm." % plain(ans), topic="삼각형에서 평행선과 선분의 길이의 비", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    cands = [(p, c) for p in range(2, 10) for c in range(p + 2, 31) if isqrt(p * c) ** 2 == p * c and isqrt(p * c) < c and isqrt(p * c) + p > c - isqrt(p * c)]
    p, c = r.choice(cands)
    q = isqrt(p * c)
    th = math.radians(r.choice([45, 50, 55, 60]))
    A = (0, 0); B = (c, 0); C = (q * math.cos(th), q * math.sin(th)); D = (p, 0)
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(ang_at(P, "C", "A", "D") - ang_at(P, "B", "A", "C")) < 1e-6
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")], W=160, H=90)
    ask = r.choice(["AB", "BD"])
    ans = F(c) if ask == "AB" else F(c - p)
    ch, an = mc(r, ans, [F(q * q, p) - p if ask == "AB" else F(c), F(q * 2 - p), ans + 1, ans - 1, F(q + p), F(2 * q)], lo=0)
    return dict(type="mc", prompt="오른쪽 그림의 △ABC에서 변 AB 위의 점 D에 대하여 ∠ACD = ∠ABC이다. AD = %d cm, AC = %d cm일 때, %s의 길이는?" % (p, q, ask),
                figure=fig, choices=cm(ch), answer=an,
                why="△ACD ∽ △ABC(AA 닮음)이므로 AC : AB = AD : AC, AC^2 = AD × AB에서 %d = %d × AB, AB = %d cm, BD = %d cm." % (q * q, p, c, c - p),
                topic="AA 닮음", level="중")


def q6(r):
    cands = [(p, q) for p in range(2, 17) for q in range(2, 33) if p != q and isqrt(p * q) ** 2 == p * q and max(p, q) <= 4 * min(p, q)]   # 너무 납작한 그림 제외
    p, q = r.choice(cands)
    h = isqrt(p * q)
    B, C = (0, 0), (p + q, 0); D = (p, 0); A = (p, h)
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(ang_at(P, "A", "B", "C") - 90) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D")], right=[("D", "A", "C"), ("A", "B", "C")], W=160, H=80, off={"D": (0, 9)})
    if r.random() < 0.5:
        ans = F(h); txt = "AD의 길이는?"; u = "cm"; wrong = [F(p + q, 2), F(p * q), ans + 1, ans + 2, F(abs(q - p))]
    else:
        ans = F((p + q) * h, 2); txt = "△ABC의 넓이는?"; u = "cm^2"; wrong = [F((p + q) * h), F(p * q), ans + h, F(p * h, 2), F(q * h, 2)]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 ∠A = 90°인 직각삼각형 ABC의 꼭짓점 A에서 빗변 BC에 내린 수선의 발을 D라 하자. BD = %d cm, DC = %d cm일 때, %s" % (p, q, txt),
                figure=fig, choices=cm(ch, u), answer=an,
                why="△DBA ∽ △DAC(AA 닮음)이므로 AD^2 = BD × DC = %d, AD = %d cm. △ABC = [[1/2]] × %d × %d = %s." % (p * q, h, p + q, h, plain(F((p + q) * h, 2))),
                topic="직각삼각형의 닮음", level="중")


def q7(r):
    """[12/20 교체] 7번(중점연결정리가 9·15번과 겹침) → 삼각형의 무게중심 (AG : GD = 2 : 1, 넓이 [[1/6]])"""
    kind = r.choice(["길이", "길이", "넓이", "넓이"])
    B, C = (0.0, 0.0), (6.0, 0.0)
    A = (r.choice([1.6, 2.2, 2.8, 3.6, 4.2]), r.choice([4.2, 4.6, 5.0]))
    D = along(B, C, 0.5); E = along(A, C, 0.5)
    G = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    assert abs(math.dist(A, G) - 2 * math.dist(G, D)) < 1e-9 and abs(math.dist(B, G) - 2 * math.dist(G, E)) < 1e-9
    assert abs(area(G, B, D) - area(A, B, C) / 6) < 1e-9 and abs(area(G, D, C) + area(G, C, E) - area(A, B, C) / 3) < 1e-9
    if kind == "길이":
        sub = r.choice(["AD→AG", "AD→GD", "GD→AD", "AG→GD", "BG→BE"])
        if sub.startswith("AD"):
            L = 3 * r.randint(2, 9)
            ans = F(2 * L, 3) if sub == "AD→AG" else F(L, 3)
            txt = "AD = %d cm일 때, %s의 길이는?" % (L, "AG" if sub == "AD→AG" else "GD")
            wrong = [F(L, 3) if sub == "AD→AG" else F(2 * L, 3), F(L, 2), F(L, 4), ans + 1, F(3 * L, 4)]
            why = "AG : GD = 2 : 1이므로 %s = [[%d/3]] × %d = %s cm." % ("AG" if sub == "AD→AG" else "GD", 2 if sub == "AD→AG" else 1, L, plain(ans))
        elif sub == "GD→AD":
            g = r.randint(2, 9); ans = F(3 * g)
            txt = "GD = %d cm일 때, AD의 길이는?" % g
            wrong = [F(2 * g), F(4 * g), F(g * 3, 2), ans + 1, F(5 * g)]
            why = "AG = 2GD = %d이므로 AD = %d + %d = %d cm." % (2 * g, 2 * g, g, 3 * g)
        elif sub == "AG→GD":
            g = r.randint(2, 9); ans = F(g)
            txt = "AG = %d cm일 때, GD의 길이는?" % (2 * g)
            wrong = [F(2 * g), F(4 * g), F(3 * g), ans + 1, F(g, 2)]
            why = "AG : GD = 2 : 1이므로 GD = [[1/2]] × %d = %d cm." % (2 * g, g)
        else:
            g = r.randint(2, 9); ans = F(3 * g)
            txt = "BG = %d cm일 때, BE의 길이는?" % (2 * g)
            wrong = [F(2 * g), F(4 * g), F(g), ans + 2, F(5 * g)]
            why = "BG : GE = 2 : 1이므로 GE = %d, BE = %d + %d = %d cm." % (g, 2 * g, g, 3 * g)
        u = "cm"
    else:
        S = 6 * r.randint(3, 15)
        sub = r.choice(["GBD", "ABG", "GDCE", "AGE"])
        name = {"GBD": "△GBD", "ABG": "△ABG", "GDCE": "□GDCE", "AGE": "△AGE"}[sub]
        ans = F(S, 6) if sub in ("GBD", "AGE") else F(S, 3)
        txt = "△ABC의 넓이가 %d cm^2일 때, %s의 넓이는?" % (S, name)
        wrong = [F(S, 3) if ans == F(S, 6) else F(S, 6), F(S, 2), F(S, 4), F(S, 9), F(2 * S, 3)]
        why = "세 중선은 △ABC를 넓이가 같은 6개의 삼각형으로 나눈다. %s = %s × %d = %s cm^2." % (
            name, "[[1/6]]" if ans == F(S, 6) else "[[2/6]]", S, plain(ans))
        u = "cm^2"
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "G": G}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("B", "E")], W=150, H=100, off={"D": (0, 9), "G": (8, -6), "E": (8, -2)})
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림에서 점 G는 △ABC의 무게중심이고, 점 D, E는 각각 변 BC, AC의 중점이다. " + txt, figure=fig,
                choices=cm(ch, u), answer=an, why=why, topic="삼각형의 무게중심", level="중")


def q8(r):
    while True:
        a, b = r.sample(range(2, 10), 2)
        c = r.randint(2, 12)
        if (b * c) % a == 0 and c != a:
            break
    x = F(b * c, a)
    Hh = 3.0
    P1, P3 = (0.3, Hh), (1.8, 0.0)
    Q1, Q3 = (2.6, Hh), (4.6, 0.0)
    y1 = Hh * b / (a + b)
    P2 = along(P1, P3, a / (a + b)); Q2 = along(Q1, Q3, a / (a + b))
    assert abs(P2[1] - y1) < 1e-9 and abs(Q2[1] - y1) < 1e-9
    L, Rr = -0.2, 5.2
    P = {"A": P1, "B": P2, "C": P3, "D": Q1, "E": Q2, "F": Q3, "l": (Rr + 0.25, Hh), "m": (Rr + 0.25, y1), "n": (Rr + 0.25, 0.0),
         "_l1": (L, Hh), "_l2": (Rr, Hh), "_m1": (L, y1), "_m2": (Rr, y1), "_n1": (L, 0.0), "_n2": (Rr, 0.0)}
    fig = svgfig(P, [("_l1", "_l2"), ("_m1", "_m2"), ("_n1", "_n2"), ("A", "C"), ("D", "F")], label=["A", "B", "C", "D", "E", "F", "l", "m", "n"], W=170, H=96,
                 off={"A": (-7, -7), "B": (-8, -6), "C": (-7, 8), "D": (-7, -7), "E": (-8, -6), "F": (-7, 8), "l": (0, 0), "m": (0, 0), "n": (0, 0)})
    ch, an = mc(r, x, [F(a * c, b), F(c + b - a), x + 1, x - 1, F(b * (a + c), a)], lo=0)
    return dict(type="mc", prompt="오른쪽 그림에서 l ∥ m ∥ n이고, 두 직선이 세 직선 l, m, n과 각각 점 A, B, C와 D, E, F에서 만난다. AB = %d cm, BC = %d cm, DE = %d cm일 때, EF의 길이는?" % (a, b, c),
                figure=fig, choices=cm(ch), answer=an,
                why="AB : BC = DE : EF이므로 %d : %d = %d : EF, EF = %s cm." % (a, b, c, plain(x)), topic="평행선 사이의 선분의 길이의 비", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    while True:
        a, b = r.randint(4, 14), r.randint(8, 24)
        if b - a >= 0.36 * b and (a + b) % 2 == 0:          # P, Q 사이가 좁으면 글자가 겹친다
            break
    A, D = (0.5 * (b - a) - 1.0, 0.5 * b), (0.5 * (b - a) - 1.0 + a, 0.5 * b); B, C = (0.0, 0.0), (float(b), 0.0)
    M, N = along(A, B, 0.5), along(D, C, 0.5)
    Pp = inter(M, N, B, D); Q = inter(M, N, A, C)
    vals = {"MN": F(a + b, 2), "PQ": F(b - a, 2), "MQ": F(b, 2), "MP": F(a, 2)}
    assert abs(math.dist(M, N) - float(vals["MN"])) < 1e-9 and abs(math.dist(Pp, Q) - float(vals["PQ"])) < 1e-9 and abs(math.dist(M, Q) - float(vals["MQ"])) < 1e-9
    P = {"A": A, "B": B, "C": C, "D": D, "M": M, "N": N, "P": Pp, "Q": Q}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("M", "N"), ("A", "C"), ("B", "D")], W=170, H=100,
                 off={"P": (7, 10), "Q": (-7, 10), "M": (-8, 0), "N": (8, 0)})
    ask = r.choice(["PQ", "MQ", "PQ"])
    ans = vals[ask]
    ch, an = mc(r, ans, [v for k, v in vals.items() if k != ask] + [F(b - a), F(a + b)], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 AD ∥ BC인 사다리꼴 ABCD에서 두 변 AB, DC의 중점을 각각 M, N이라 하고, MN이 BD, AC와 만나는 점을 각각 P, Q라 하자. AD = %d cm, BC = %d cm일 때, %s의 길이는?" % (a, b, ask),
                figure=fig, choices=cm(ch), answer=an,
                why="MN ∥ BC이므로 MQ = [[1/2]]BC = %s, MP = [[1/2]]AD = %s. PQ = MQ − MP = %s cm." % (plain(vals["MQ"]), plain(vals["MP"]), plain(vals["PQ"])),
                topic="사다리꼴과 중점연결정리", level="중상")


def q10(r):
    while True:
        m, n = r.sample(range(1, 6), 2)
        if gcd(m, n) == 1:
            break
    S = (m + n) ** 2 * r.randint(1, 4)
    ade = F(S * m * m, (m + n) ** 2); rest = S - ade
    if r.random() < 0.5:
        ans = rest; txt = "△ABC의 넓이가 %d cm^2일 때, 사각형 DBCE의 넓이는?" % S; wrong = [ade, F(S * n * n, (m + n) ** 2), F(S * n, m + n), F(S * m, m + n), rest + m * n]
    else:
        ans = ade; txt = "사각형 DBCE의 넓이가 %s cm^2일 때, △ADE의 넓이는?" % fs(rest); wrong = [F(S), rest * m / n, rest * m * m / (n * n), F(S * m, m + n), ade + 1]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="△ABC에서 변 AB, AC 위의 점 D, E에 대하여 DE ∥ BC이고 AD : DB = %d : %d이다. %s" % (m, n, txt), choices=cm(ch, "cm^2"), answer=an,
                why="△ADE ∽ △ABC, 닮음비 %d : %d → 넓이의 비 %d : %d. △ADE : □DBCE = %d : %d." % (m, m + n, m * m, (m + n) ** 2, m * m, (m + n) ** 2 - m * m),
                topic="닮은 도형의 넓이의 비", level="상")


def q11(r):
    while True:
        L, h = r.choice([(4, 2), (5, 2), (6, 2), (3, 1.5), (4.5, 1.5), (5, 1.6), (6, 1.5), (4.8, 1.6), (3.6, 1.2), (4, 1.6)])
        d = r.choice([2, 3, 4, 5, 6, 8, 9, 10])
        x = F(str(h)) * d / (F(str(L)) - F(str(h)))
        if x.denominator in (1, 2, 4, 5, 10) and x <= 12:
            break
    def num(v):
        v = F(v)
        return plain(v) if v.denominator == 1 else ("%g" % float(v))
    ans = x
    wrong = [F(str(h)) * d / F(str(L)), x + 1, x * 2, F(d) * (F(str(L)) - F(str(h))) / F(str(h)), x + F(1, 2), F(d, 2), x - F(1, 2)]
    ok = lambda v: all(pr in (2, 5) for pr in [f for f in range(2, 30) if v.denominator % f == 0 and all(f % g for g in range(2, f))])
    ch, an = mc(r, ans, [w for w in wrong if ok(F(w))], fmt=num, lo=0)
    assert all(len(c) <= 5 for c in ch), ch
    return dict(type="mc", prompt="높이가 %s m인 가로등에서 %d m 떨어진 곳에 키가 %s m인 학생이 가로등 반대쪽을 보고 서 있다. 가로등 불빛에 의해 생기는 이 학생의 그림자의 길이는?" % (num(L), d, num(h)),
                choices=cm(ch, "m"), answer=an,
                why="그림자의 길이를 x m라 하면 닮음에 의해 %s : %s = (x + %d) : x, x = %s m." % (num(L), num(h), d, num(x)),
                topic="닮음의 활용", level="상", src="모의 변형")


def q12(r):
    while True:
        a, b = r.sample(range(3, 21), 2)
        if a < b and F(2 * a * b, a + b).denominator <= 3:
            break
    ef = F(2 * a * b, a + b)
    A, D = (1.0, 3.0), (1.0 + a, 3.0); B, C = (0.0, 0.0), (float(b), 0.0)
    O = inter(A, C, B, D)
    E = inter(A, B, O, (O[0] + 1, O[1])); Fp = inter(D, C, O, (O[0] + 1, O[1]))
    assert abs(math.dist(E, Fp) - float(ef)) < 1e-9 and abs(math.dist(E, O) - a * b / (a + b)) < 1e-9
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp, "O": O}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D"), ("E", "F")], W=170, H=80, off={"O": (0, -8)})
    ask = r.choice(["EF", "EO"])
    ans = ef if ask == "EF" else ef / 2
    ch, an = mc(r, ans, [F(a + b, 2), F(a + b, 4), ef / 2 if ask == "EF" else ef, F(b - a, 2), ans + 1], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 AD ∥ BC인 사다리꼴 ABCD에서 두 대각선의 교점 O를 지나고 BC에 평행한 직선이 AB, DC와 만나는 점을 각각 E, F라 하자. AD = %d cm, BC = %d cm일 때, %s의 길이는?" % (a, b, ask),
                figure=fig, choices=cm(ch), answer=an,
                why="△OAD ∽ △OCB이므로 AO : OC = %d : %d. △ABC에서 EO : BC = AO : AC = %d : %d, EO = %s. 같은 방법으로 OF = %s, EF = %s cm." % (a, b, a, a + b, plain(ef / 2), plain(ef / 2), plain(ef)),
                topic="사다리꼴에서 평행선과 선분의 비", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        ad, ae, ab = r.randint(3, 9), r.randint(3, 9), r.randint(5, 16)
        if ad < ab and (ab * ad) % ae == 0 and ab * ad // ae > ae + 1 and ad != ae:
            ac = ab * ad // ae
            if ac <= 30:
                break
    ec = ac - ae
    th = math.radians(55)
    A = (0, 0); B = (ab, 0); C = (ac * math.cos(th), ac * math.sin(th))
    D = (ad, 0); E = (ae * math.cos(th), ae * math.sin(th))
    P = {"A": A, "B": B, "C": C, "D": D, "E": E}
    assert abs(ang_at(P, "E", "A", "D") - ang_at(P, "B", "A", "C")) < 1e-6
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("D", "E")], W=150, H=95)
    return dict(type="short", prompt="오른쪽 그림의 △ABC에서 변 AB, AC 위에 각각 점 D, E를 ∠AED = ∠ABC가 되도록 잡았다. AD = %d cm, AE = %d cm, AB = %d cm일 때, EC의 길이를 구하시오." % (ad, ae, ab),
                figure=fig, answer=str(ec), accept=[str(ec) + "cm"], unit="cm",
                why="△AED ∽ △ABC(AA 닮음)이므로 AE : AB = AD : AC, %d : %d = %d : AC, AC = %d. EC = %d − %d = %d cm." % (ae, ab, ad, ac, ac, ae, ec),
                topic="AA 닮음", level="중")


def s14(r):
    cands = [(c, p) for c in range(4, 31) for p in range(2, c) if (c * c) % p == 0 and c * c // p - p >= 2 and c * c // p <= 50
             and max(p, c * c // p - p) <= 4 * min(p, c * c // p - p)]            # 너무 납작한 그림 제외
    c, p = r.choice(cands)
    flip = r.random() < 0.5                     # False: AB, BD를 주고 DC / True: AC, CD를 주고 BD
    bc = c * c // p
    dc = bc - p
    B, C = (0, 0), (bc, 0); D = (bc - p, 0) if flip else (p, 0)
    h = math.sqrt(c * c - p * p); A = (D[0], h)
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(ang_at(P, "A", "B", "C") - 90) < 1e-6 and abs(math.dist(A, C if flip else B) - c) < 1e-6
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D")], right=[("D", "A", "C"), ("A", "B", "C")], W=150, H=80, off={"D": (0, 9)})
    s1, s2, s3, v, tri = ("AC", "CD", "BD", "C", "△DAC") if flip else ("AB", "BD", "DC", "B", "△DBA")
    ang2 = "∠ADC" if flip else "∠BDA"
    return dict(type="essay", prompt="오른쪽 그림과 같이 ∠BAC = 90°인 직각삼각형 ABC의 꼭짓점 A에서 빗변 BC에 내린 수선의 발을 D라 하자. %s = %d cm, %s = %d cm일 때, %s의 길이를 구하시오. (풀이 과정을 쓰시오.)" % (s1, c, s2, p, s3),
                figure=fig, answer="%d cm" % dc, h=42,
                model="△ABC와 %s에서 ∠%s는 공통, ∠BAC = %s = 90°이므로 △ABC ∽ %s(AA 닮음). 대응변의 길이의 비가 같으므로 %s^2 = %s × BC, %d = %d × BC, BC = %d. %s = %d − %d = %d cm." % (
                    tri, v, ang2, tri, s1, s2, c * c, p, bc, s3, bc, p, dc),
                keyPoints=["△ABC ∽ %s (AA)" % tri, "%s^2 = %s × BC" % (s1, s2), "BC = %d" % bc, "%s = %d" % (s3, dc)],
                rubric=[{"text": "△ABC ∽ %s 임을 AA 닮음(공통인 각, 직각)으로 보임" % tri, "points": 3}, {"text": "%s^2 = %s × BC (또는 비례식 %s : %s = BC : %s)로 BC = %d cm" % (s1, s2, s1, s2, s1, bc), "points": 3},
                        {"text": "%s = %d cm" % (s3, dc), "points": 2}],
                topic="직각삼각형의 닮음", level="중상")


def s15(r):
    a = 2 * r.randint(4, 12); c = 2 * r.randint(3, 10)
    while True:
        Bang = math.radians(r.randint(50, 85))
        b = round(math.sqrt(a * a + c * c - 2 * a * c * math.cos(Bang)))
        if b != a and b != c and abs(a - c) < b < a + c:
            break
    B = (0, 0); C = (a, 0); A = tri_by_sides(a, b, c)
    D = along(A, B, 0.5); E = along(A, C, 0.5); Fp = along(B, C, 0.5)
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp}
    assert abs(math.dist(D, E) - a / 2) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("D", "E"), ("E", "F")], W=150, H=90, off={"F": (0, 9)})
    per = a + c
    prompt = ("오른쪽 그림과 같이 AB = %d cm, BC = %d cm, CA = %d cm인 △ABC에서 변 AB의 중점 D를 지나고 BC에 평행한 직선이 AC와 만나는 점을 E, 점 E를 지나고 AB에 평행한 직선이 BC와 만나는 점을 F라 하자. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) DE의 길이를 구하시오.\n(2) 사각형 DBFE의 둘레의 길이를 구하시오.") % (c, a, b)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d cm (2) %d cm" % (a // 2, per), h=46,
                model="(1) D가 AB의 중점이고 DE ∥ BC이므로 E는 AC의 중점, DE = [[1/2]]BC = %d cm. (2) DE ∥ BF, DB ∥ EF이므로 DBFE는 평행사변형. DB = %d, BF = DE = %d이므로 둘레 = 2 × (%d + %d) = %d cm."
                      % (a // 2, c // 2, a // 2, c // 2, a // 2, per),
                keyPoints=["E는 AC의 중점", "DE = %d" % (a // 2), "DBFE는 평행사변형", "둘레 %d" % per],
                rubric=[{"text": "(1) 점 E가 AC의 중점임을 앎", "points": 3}, {"text": "(1) DE = %d cm" % (a // 2), "points": 2},
                        {"text": "(2) DBFE가 평행사변형임을 앎", "points": 3}, {"text": "(2) 둘레 %d cm" % per, "points": 2}],
                topic="삼각형의 중점연결정리", level="상")


def s16(r):
    while True:
        a, b = r.sample(range(1, 8), 2)
        if a < b and gcd(a, b) == 1 and b <= 3 * a:
            break
    k = r.randint(2, 7) if b <= 3 else r.randint(1, 4)
    s = a * a * k
    aob = a * b * k; boc = b * b * k
    total = k * (a + b) ** 2
    A, D = (0.6 * (b - a) + 0.4, 1.0 * b), (0.6 * (b - a) + 0.4 + 2 * a, 1.0 * b); B, C = (0.0, 0.0), (2.0 * b, 0.0)
    O = inter(A, C, B, D)
    sc = s / area(A, O, D)
    assert abs(area(B, O, C) * sc - boc) < 1e-6 and abs(area(A, B, C, D) * sc - total) < 1e-6
    P = {"A": A, "B": B, "C": C, "D": D, "O": O}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")], W=160, H=92, off={"O": (0, 11)})
    AD, BC = a * 3, b * 3
    prompt = ("오른쪽 그림과 같이 AD ∥ BC인 사다리꼴 ABCD에서 두 대각선의 교점을 O라 하자. AD = %d cm, BC = %d cm이고 △AOD의 넓이가 %d cm^2일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) △AOD와 △COB의 넓이의 비를 가장 간단한 자연수의 비로 나타내시오.\n(2) 사다리꼴 ABCD의 넓이를 구하시오.") % (AD, BC, s)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d : %d (2) %d cm^2" % (a * a, b * b, total), h=64,
                model="(1) AD ∥ BC이므로 ∠OAD = ∠OCB, ∠ODA = ∠OBC(엇각), △AOD ∽ △COB(AA 닮음). 닮음비 %d : %d = %d : %d이므로 넓이의 비 %d : %d. "
                      "(2) △COB = %d × %d ÷ %d = %d. OA : OC = %d : %d이므로 △AOB = %d × %d ÷ %d = %d, △DOC = △AOB = %d. 넓이 = %d + %d + %d + %d = %d cm^2."
                      % (AD, BC, a, b, a * a, b * b, s, b * b, a * a, boc, a, b, s, b, a, aob, aob, s, boc, aob, aob, total),
                keyPoints=["△AOD ∽ △COB", "넓이의 비 %d : %d" % (a * a, b * b), "△COB = %d" % boc, "△AOB = △DOC = %d" % aob, "넓이 %d" % total],
                rubric=[{"text": "(1) △AOD ∽ △COB(AA 닮음)를 보이고 닮음비 %d : %d" % (a, b), "points": 3}, {"text": "(1) 넓이의 비 %d : %d" % (a * a, b * b), "points": 3},
                        {"text": "(2) △COB = %d cm^2" % boc, "points": 2}, {"text": "(2) 높이가 같은 삼각형의 넓이의 비로 △AOB = △DOC = %d cm^2" % aob, "points": 4},
                        {"text": "(2) 사다리꼴의 넓이 %d cm^2" % total, "points": 2}],
                topic="닮은 도형의 넓이의 비", level="최상")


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
def _old_q3(r):
    while True:
        m, n = r.sample(range(1, 7), 2)
        if gcd(m, n) == 1 and m < n:
            break
    kind = r.choice(["넓이", "넓이역", "둘레"])
    if kind == "넓이":
        S = m * m * r.randint(1, 6)
        ans = F(S * n * n, m * m); txt = "작은 도형의 넓이가 %d cm^2일 때, 큰 도형의 넓이는?" % S; u = "cm^2"
        wrong = [F(S * n, m), F(S * n ** 3, m ** 3) if S * n ** 3 % m ** 3 == 0 else ans + n, ans + m * n, F(S * (n + m)), ans * 2]
    elif kind == "넓이역":
        S = n * n * r.randint(1, 6)
        ans = F(S * m * m, n * n); txt = "큰 도형의 넓이가 %d cm^2일 때, 작은 도형의 넓이는?" % S; u = "cm^2"
        wrong = [F(S * m, n), ans + 1, ans * 2, F(S, n), F(S - n * n + m * m)]
    else:
        P = m * r.randint(3, 9)
        ans = F(P * n, m); txt = "작은 도형의 둘레의 길이가 %d cm일 때, 큰 도형의 둘레의 길이는?" % P; u = "cm"
        wrong = [F(P * n * n, m * m), ans + n, ans - n, F(P + n - m), ans * 2]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="닮음비가 %d : %d인 두 평면도형이 있다. %s" % (m, n, txt), choices=cm(ch, u), answer=an,
                why="둘레의 비는 %d : %d, 넓이의 비는 %d : %d → %s." % (m, n, m * m, n * n, plain(ans)), topic="닮은 도형의 둘레와 넓이", level="하")


def _old_q7(r):
    kind = r.choice(["사각형", "직사각형", "삼각형"])
    if kind == "사각형":
        d1, d2 = r.sample(range(6, 25), 2)
        ans = F(d1 + d2); prompt = "사각형 ABCD에서 두 대각선의 길이가 AC = %d cm, BD = %d cm이다. 네 변 AB, BC, CD, DA의 중점을 각각 E, F, G, H라 할 때, 사각형 EFGH의 둘레의 길이는?" % (d1, d2)
        wrong = [F(2 * (d1 + d2)), F(d1 + d2, 2), F(d1 * d2, 2), ans + 2, F(2 * d1)]
        why = "중점연결정리에서 EF = HG = [[1/2]]AC, EH = FG = [[1/2]]BD → 둘레 = AC + BD = %d cm." % (d1 + d2)
    elif kind == "직사각형":
        d = r.randint(5, 20)
        ans = F(2 * d); prompt = "대각선의 길이가 %d cm인 직사각형 ABCD의 네 변 AB, BC, CD, DA의 중점을 각각 E, F, G, H라 할 때, 사각형 EFGH의 둘레의 길이는?" % d
        wrong = [F(d), F(4 * d), F(d, 2), ans + 2, F(3 * d)]
        why = "EF = FG = GH = HE = [[1/2]] × %d이므로 둘레 = 2 × %d = %d cm (마름모)." % (d, d, 2 * d)
    else:
        while True:
            a, b, c = r.sample(range(6, 25), 3)
            if a < b + c and b < a + c and c < a + b:
                break
        ans = F(a + b + c, 2); prompt = "세 변의 길이가 %d cm, %d cm, %d cm인 △ABC의 세 변의 중점을 연결하여 만든 삼각형의 둘레의 길이는?" % (a, b, c)
        wrong = [F(a + b + c), F(a + b + c, 4), F(a + b + c, 3), ans + 1, ans - 1]
        why = "중점을 이은 선분은 각각 마주 보는 변의 [[1/2]]이므로 둘레는 %d ÷ 2 = %s cm." % (a + b + c, plain(ans))
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=cm(ch), answer=an, why=why, topic="삼각형의 두 변의 중점을 연결한 선분", level="중")



if __name__ == "__main__":
    run(META, [q1, q2, keep(_old_q3, q3), q4, q5, q6, keep(_old_q7, q7), q8, q9, q10, q11, q12, s13, s14, s15, s16])
