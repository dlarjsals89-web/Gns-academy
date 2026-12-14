#!/usr/bin/env python3
"""초4-15 삼각형과 사각형(e34-tri) ③ 응용·심화 — 학교 시험형 20회분.
범위: 이등변삼각형·정삼각형(변과 각), 예각·직각·둔각삼각형, 수직과 평행·평행선 사이의 거리, 사다리꼴·평행사변형·마름모·직사각형·정사각형의 성질과 관계.
각을 쓰는 그림은 주어진 각으로 좌표를 계산해 그리고, 그림 위의 각을 다시 재어 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

META = dict(unit="e34-tri", tag="초4-15", title="삼각형과 사각형", grade="초4")
DEG = lambda v: "%d°" % v
CM = lambda v: "%d cm" % v


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def ln(a, b, w=1.2, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"%s/>' % (a[0], a[1], b[0], b[1], w, ' stroke-dasharray="3 2"' if dash else "")


def tx(p, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (p[0], p[1] + 4, anchor, s)


def pg(pts, w=1.2):
    return '<polygon points="%s" stroke-width="%s"/>' % (" ".join("%.1f,%.1f" % p for p in pts), w)


def polar(p, deg, L):
    return (p[0] + L * math.cos(math.radians(deg)), p[1] + L * math.sin(math.radians(deg)))


def fit(pts, W, H, m=16):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    s = min((W - 2 * m) / (max(xs) - min(xs) or 1), (H - 2 * m) / (max(ys) - min(ys) or 1))
    ox = (W - s * (max(xs) - min(xs))) / 2; oy = (H - s * (max(ys) - min(ys))) / 2
    return lambda p: (ox + (p[0] - min(xs)) * s, H - oy - (p[1] - min(ys)) * s)


def lab_at(V, P, Q, d=17):
    u = (P[0] - V[0], P[1] - V[1]); v = (Q[0] - V[0], Q[1] - V[1])
    nu, nv = math.hypot(*u), math.hypot(*v)
    b = (u[0] / nu + v[0] / nv, u[1] / nu + v[1] / nv); nb = math.hypot(*b) or 1
    return (V[0] + d * b[0] / nb, V[1] + d * b[1] / nb)


def out_at(V, C, d=10):
    u = (V[0] - C[0], V[1] - C[1]); n = math.hypot(*u) or 1
    return (V[0] + d * u[0] / n, V[1] + d * u[1] / n)


def ang(V, P, Q):
    u = (P[0] - V[0], P[1] - V[1]); v = (Q[0] - V[0], Q[1] - V[1])
    return math.degrees(math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))))


def mcx(r, ans, wrong, fmt, step):
    return mc(r, ans, list(wrong) + [ans + step, ans - step, ans + 2 * step, ans - 2 * step, ans + 3 * step], fmt=fmt, lo=0)


# ---------------------------------------------------------------- 선택형
def q1(r):
    while True:
        a = r.randint(5, 15); b = r.randint(3, 18)
        if b < 2 * a and b != a:
            break
    P = 2 * a + b
    if r.random() < 0.5:
        ch, an = mcx(r, P, [a + b, 2 * b + a, 3 * a, 3 * b, 2 * (a + b)], CM, 2)
        return dict(type="mc", prompt="길이가 같은 두 변이 각각 %d cm이고, 나머지 한 변이 %d cm인 이등변삼각형의 세 변의 길이의 합은 몇 cm입니까?" % (a, b), choices=ch, answer=an,
                    why="%d + %d + %d = %d cm." % (a, a, b, P), topic="이등변삼각형의 변", level="하")
    ch, an = mcx(r, a, [P - b, (P - b) // 2 + 1, P // 3, b, P - 2 * b if P - 2 * b > 0 else a + 3], CM, 1)
    return dict(type="mc", prompt="세 변의 길이의 합이 %d cm인 이등변삼각형이 있습니다. 길이가 다른 한 변이 %d cm일 때, 길이가 같은 한 변은 몇 cm입니까?" % (P, b), choices=ch, answer=an,
                why="(%d − %d) ÷ 2 = %d cm." % (P, b, a), topic="이등변삼각형의 변", level="하")


def q2(r):
    s = r.randint(4, 15)
    if r.random() < 0.5:
        k = r.choice([2, 3, 4])
        P = 3 * s * k
        ch, an = mcx(r, s, [P // 3, P // k, P // (3 * k) + 1, s * 2, P // (4 * k) if P % (4 * k) == 0 else s + 3], CM, 1)
        return dict(type="mc", prompt="길이가 %d cm인 철사를 남김없이 똑같이 나누어 크기가 같은 정삼각형 %d개를 만들었습니다. 정삼각형의 한 변은 몇 cm입니까?" % (P, k), choices=ch, answer=an,
                    why="정삼각형 하나에 %d ÷ %d = %d cm, 한 변은 %d ÷ 3 = %d cm." % (P, k, 3 * s, 3 * s, s), topic="정삼각형의 변", level="하")
    ch, an = mcx(r, 3 * s, [2 * s, 4 * s, s * s, s + 3, 6 * s], CM, 3)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정삼각형의 세 변의 길이의 합은 몇 cm입니까?" % s, choices=ch, answer=an,
                why="세 변의 길이가 모두 같다: %d × 3 = %d cm." % (s, 3 * s), topic="정삼각형의 변", level="하")


def tri_kind(a, b):
    c = 180 - a - b
    m = max(a, b, c)
    return "둔각" if m > 90 else "직각" if m == 90 else "예각"


def q3(r):
    want = r.choice(["둔각", "예각"])
    while True:
        cs = []
        for _ in range(5):
            a = r.randrange(20, 125, 5); b = r.randrange(15, 160 - a, 5)
            cs.append((a, b))
        ks = [tri_kind(a, b) for a, b in cs]
        if ks.count(want) == 1 and len(set(cs)) == 5:
            break
    ch = ["두 각이 %s, %s인 삼각형" % (DEG(a), DEG(b)) for a, b in cs]
    k = ks.index(want)
    return dict(type="mc", prompt="다음 중 %s삼각형은 어느 것입니까?" % want, choices=ch, answer=str(k + 1),
                why="나머지 한 각을 구하면 %s." % ", ".join("%s(%s)" % (DEG(180 - a - b), kk) for (a, b), kk in zip(cs, ks)), topic="각에 따른 삼각형 분류", level="하")


def q4(r):
    if r.random() < 0.5:
        x = r.randrange(40, 140, 5)
        while x == 90:
            x = r.randrange(40, 140, 5)
        ch, an = mcx(r, 180 - x, [x, 360 - x, 90 - x if x < 90 else x - 90, 360 - 2 * x if 0 < 360 - 2 * x < 180 else x + 20], DEG, 10)
        return dict(type="mc", prompt="평행사변형의 한 각의 크기가 %s일 때, 이 각과 이웃한 각의 크기는 몇 도입니까?" % DEG(x), choices=ch, answer=an,
                    why="평행사변형에서 이웃한 두 각의 크기의 합은 180°: 180 − %d = %d°." % (x, 180 - x), topic="평행사변형의 각", level="하")
    a = r.randint(5, 16); b = r.randint(3, 15)
    while a == b:
        b = r.randint(3, 15)
    ch, an = mcx(r, 2 * (a + b), [a + b, a * b, 2 * a + b, 4 * a, 4 * b], CM, 2)
    return dict(type="mc", prompt="이웃한 두 변의 길이가 %d cm, %d cm인 평행사변형의 네 변의 길이의 합은 몇 cm입니까?" % (a, b), choices=ch, answer=an,
                why="마주 보는 두 변의 길이가 같다: (%d + %d) × 2 = %d cm." % (a, b, 2 * (a + b)), topic="평행사변형의 변", level="하")


def iso_svg(top, labels):
    """이등변삼각형(꼭지각 top) — 꼭짓점 ㄱ 위, ㄴ·ㄷ 아래"""
    base = (180 - top) / 2
    B, C = (0.0, 0.0), (2.0, 0.0)
    A = (1.0, math.tan(math.radians(base)))
    T = fit([A, B, C], 190, 100, 14)
    a, b, c = T(A), T(B), T(C)
    assert abs(ang(A, B, C) - top) < 1e-6 and abs(ang(B, A, C) - base) < 1e-6
    G = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)
    body = pg([a, b, c]) + tx(out_at(a, G, 9), "ㄱ") + tx(out_at(b, G, 9), "ㄴ") + tx(out_at(c, G, 9), "ㄷ")
    body += tx(lab_at(a, b, c, 20), labels[0]) + tx(lab_at(b, a, c, 20), labels[1]) + tx(lab_at(c, a, b, 20), labels[2])
    # 같은 변 표시
    for P in (b, c):
        m = ((a[0] + P[0]) / 2, (a[1] + P[1]) / 2); d = (P[1] - a[1], -(P[0] - a[0])); n = math.hypot(*d)
        body += ln((m[0] - 4 * d[0] / n, m[1] - 4 * d[1] / n), (m[0] + 4 * d[0] / n, m[1] + 4 * d[1] / n), w=1)
    return svg(190, 100, body)


def q5(r):
    if r.random() < 0.5:
        top = r.randrange(20, 140, 10) if r.random() < 0.5 else r.randrange(30, 150, 4)
        base = (180 - top) // 2
        assert (180 - top) % 2 == 0
        fig = iso_svg(top, [DEG(top), "㉠", ""])
        ch, an = mcx(r, base, [180 - top, top, 90 - top // 2 + 10, (180 - top) // 3], DEG, 10)
        return dict(type="mc", prompt="그림은 변 ㄱㄴ과 변 ㄱㄷ의 길이가 같은 이등변삼각형입니다. 각 ㄴㄱㄷ이 %s일 때, 각 ㉠의 크기는 몇 도입니까?" % DEG(top), figure=fig,
                    choices=ch, answer=an, why="두 밑각의 크기가 같다: (180 − %d) ÷ 2 = %d°." % (top, base), topic="이등변삼각형의 각", level="중")
    base = r.randrange(25, 85, 5)
    top = 180 - 2 * base
    fig = iso_svg(top, ["㉠", DEG(base), ""])
    ch, an = mcx(r, top, [180 - base, 90 - base if base < 90 else 20, base, 2 * base], DEG, 10)
    return dict(type="mc", prompt="그림은 변 ㄱㄴ과 변 ㄱㄷ의 길이가 같은 이등변삼각형입니다. 각 ㄱㄴㄷ이 %s일 때, 각 ㉠의 크기는 몇 도입니까?" % DEG(base), figure=fig,
                choices=ch, answer=an, why="각 ㄱㄷㄴ도 %d°: 180 − %d − %d = %d°." % (base, base, base, top), topic="이등변삼각형의 각", level="중")


# 사각형 포함 관계: A는 B이다(항상)
IS = {"정사각형": {"정사각형", "직사각형", "마름모", "평행사변형", "사다리꼴"}, "직사각형": {"직사각형", "평행사변형", "사다리꼴"},
      "마름모": {"마름모", "평행사변형", "사다리꼴"}, "평행사변형": {"평행사변형", "사다리꼴"}, "사다리꼴": {"사다리꼴"}}


def q6(r):
    allst = [(a, b) for a in IS for b in IS if a != b]
    tr = [(a, b) for a, b in allst if b in IS[a]]; fa = [(a, b) for a, b in allst if b not in IS[a]]
    want_false = r.random() < 0.6
    good = r.choice(fa if want_false else tr)
    rest = r.sample(tr if want_false else fa, 4)
    items = rest + [good]; r.shuffle(items)
    ch = ["%s은 %s입니다." % (a if a[-1] != "모" else a, b) for a, b in items]
    ch = [c.replace("마름모은", "마름모는").replace("사다리꼴은", "사다리꼴은") for c in ch]
    return dict(type="mc", prompt="다음 중 %s 것은?" % ("옳지 않은" if want_false else "옳은"), choices=ch, answer=str(items.index(good) + 1),
                why="%s: %s" % ("옳지 않은 문장" if want_false else "옳은 문장", ch[items.index(good)]), topic="여러 가지 사각형의 관계", level="중")


def q7(r):
    if r.random() < 0.5:
        a = r.randint(5, 16); b = r.randint(3, 15)
        while a == b:
            b = r.randint(3, 15)
        P = 2 * (a + b)
        ch, an = mcx(r, b, [P - a, P // 2, (P - a) // 2, P // 2 - a + 2, P - 2 * a if P - 2 * a > 0 else b + 4], CM, 1)
        return dict(type="mc", prompt="네 변의 길이의 합이 %d cm인 평행사변형이 있습니다. 한 변의 길이가 %d cm일 때, 이 변과 이웃한 변의 길이는 몇 cm입니까?" % (P, a),
                    choices=ch, answer=an, why="이웃한 두 변의 합은 %d ÷ 2 = %d cm, %d − %d = %d cm." % (P, P // 2, P // 2, a, b), topic="평행사변형의 변", level="중")
    s = r.randint(4, 12); t = r.randint(3, 10)
    while 4 * s % 3:
        s = r.randint(4, 12)
    e = 4 * s // 3
    ch, an = mcx(r, e, [4 * s, s, 3 * s // 4 if (3 * s) % 4 == 0 else e + 2, 4 * s // 2, e - 1], CM, 1)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 마름모와 세 변의 길이의 합이 같은 정삼각형이 있습니다. 이 정삼각형의 한 변은 몇 cm입니까?" % s,
                choices=ch, answer=an, why="마름모는 네 변이 같다: %d × 4 = %d cm, %d ÷ 3 = %d cm." % (s, 4 * s, 4 * s, e), topic="마름모의 변", level="중")


def q8(r):
    a = r.randint(3, 12); b = r.randint(a + 2, a + 15)
    between = r.random() < 0.5
    if between:
        ans = b - a
        txt = "직선 가와 직선 나 사이의 거리는 %d cm, 직선 가와 직선 다 사이의 거리는 %d cm이고, 직선 나는 직선 가와 직선 다 사이에 있습니다. 직선 나와 직선 다 사이의 거리는 몇 cm입니까?" % (a, b)
        ys = [10, 10 + a * 60 / b, 70]
    else:
        ans = a + b
        txt = "직선 나는 직선 가와 직선 다 사이에 있습니다. 직선 가와 직선 나 사이의 거리는 %d cm, 직선 나와 직선 다 사이의 거리는 %d cm일 때, 직선 가와 직선 다 사이의 거리는 몇 cm입니까?" % (a, b)
        ys = [10, 10 + a * 60 / (a + b), 70]
    body = "".join(ln((25, y), (200, y)) + tx((14, y - 1), nm) for y, nm in zip(ys, "가나다"))
    fig = svg(210, 80, body)
    ch, an = mcx(r, ans, [a + b if between else b - a, a, b, 2 * a, ans * 2], CM, 1)
    return dict(type="mc", prompt="세 직선 가, 나, 다는 서로 평행합니다. " + txt, figure=fig, choices=ch, answer=an,
                why="평행선 사이의 거리는 수직인 선분의 길이: %s = %d cm." % ("%d − %d" % (b, a) if between else "%d + %d" % (a, b), ans), topic="평행선 사이의 거리", level="중")


def q9(r):
    k = r.randint(4, 9); s = r.randint(2, 9)
    ans = (k + 2) * s
    h = 26; w = 30
    pts_top, pts_bot = [], []
    body = ""
    for i in range(k):
        x0 = 10 + (i // 2) * w + (0 if i % 2 == 0 else w / 2)
        if i % 2 == 0:
            tri = [(x0, 10 + h), (x0 + w, 10 + h), (x0 + w / 2, 10)]
        else:
            tri = [(x0, 10), (x0 + w, 10), (x0 + w / 2, 10 + h)]
        body += pg(tri, 1)
    fig = svg(int(10 + (k + 1) / 2 * w + 20), h + 20, body)
    ch, an = mcx(r, ans, [3 * k * s, (k + 1) * s, 2 * k * s, (k + 3) * s, (2 * k + 2) * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정삼각형 %d개를 그림과 같이 변끼리 꼭 맞게 한 줄로 이어 붙였습니다. 만든 도형의 둘레는 몇 cm입니까?" % (s, k), figure=fig,
                choices=ch, answer=an, why="둘레는 정삼각형의 변 (%d + 2)개: %d × %d = %d cm." % (k, k + 2, s, ans), topic="정삼각형을 이어 붙인 도형", level="상")


def rhombus_pts(x):
    """마름모 ㄱㄴㄷㄹ (수학 좌표, 반시계): ㄱ에서의 각 x"""
    A = (0.0, 0.0); B = polar(A, 0, 1); D = polar(A, x, 1); C = (B[0] + D[0], B[1] + D[1])
    return A, B, C, D


def q10(r):
    x = r.randrange(40, 140, 4) if r.random() < 0.5 else r.randrange(50, 131, 10)
    while x == 90:
        x = r.randrange(50, 131, 10)
    A, B, C, D = rhombus_pts(x)
    want = (180 - x) // 2
    assert (180 - x) % 2 == 0 and abs(ang(B, A, D) - want) < 1e-6
    # ㄱ 왼쪽 아래(수학 좌표) → 돌려서 그리기: ㄱ을 왼쪽에 두기 위해 그대로
    T = fit([A, B, C, D], 200, 105, 16)
    a, b, c, d = T(A), T(B), T(C), T(D)
    G = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
    body = pg([a, b, c, d]) + ln(b, d) + "".join(tx(out_at(p, G, 9), n) for p, n in zip((a, b, c, d), "ㄱㄴㄷㄹ"))
    body += tx(lab_at(a, b, d, 20), DEG(x)) + tx(lab_at(b, a, d, 18), "㉠")
    fig = svg(200, 105, body)
    ch, an = mcx(r, want, [180 - x, x, x // 2, 90 - x // 2 + 10, 180 - want], DEG, 10)
    return dict(type="mc", prompt="마름모 ㄱㄴㄷㄹ에 선분 ㄴㄹ을 그었습니다. 각 ㄴㄱㄹ이 %s일 때, 각 ㉠(각 ㄱㄴㄹ)의 크기는 몇 도입니까?" % DEG(x), figure=fig,
                choices=ch, answer=an, why="마름모는 네 변이 같으므로 삼각형 ㄱㄴㄹ은 이등변삼각형: (180 − %d) ÷ 2 = %d°." % (x, want), topic="마름모와 이등변삼각형", level="상")


def strip_count(q, kind):
    """1×q 정사각형 띠에서 찾을 수 있는 kind 의 개수(직사각형들 중에서 판정)"""
    n = 0
    for i, j in itertools.combinations(range(q + 1), 2):
        w, h = j - i, 1
        sq = (w == h)
        ok = {"사다리꼴": True, "평행사변형": True, "직사각형": True, "마름모": sq, "정사각형": sq}[kind]
        n += ok
    return n


def q11(r):
    q = r.randint(3, 7)
    kind = r.choice(["사다리꼴", "평행사변형", "사다리꼴", "마름모"])
    ans = strip_count(q, kind)
    assert ans == (comb(q + 1, 2) if kind not in ("마름모", "정사각형") else q)
    c = 24
    body = "".join(ln((10 + j * c, 10), (10 + j * c, 10 + c)) for j in range(q + 1)) + ln((10, 10), (10 + q * c, 10)) + ln((10, 10 + c), (10 + q * c, 10 + c))
    fig = svg(q * c + 20, c + 20, body)
    ch, an = mcx(r, ans, [0, q, comb(q + 1, 2) - q, comb(q + 1, 2), q - 1, comb(q, 2)], lambda v: "%d개" % v, 1)
    return dict(type="mc", prompt="그림은 크기가 같은 정사각형 %d개를 한 줄로 이어 붙인 것입니다. 그림에서 찾을 수 있는 크고 작은 %s 모두 몇 개입니까?" % (q, kind + ("는" if kind == "마름모" else "은")), figure=fig,
                choices=ch, answer=an,
                why=("그림의 사각형은 모두 직사각형이고, 직사각형은 %s이다. 크고 작은 직사각형 %d개." % (kind, ans)) if kind not in ("마름모", "정사각형")
                else "네 변의 길이가 모두 같은 것은 작은 정사각형 %d개뿐이다(정사각형은 마름모)." % q,
                topic="사각형 사이의 관계", level="상")


def q12(r):
    x = r.choice([40, 50, 60, 70, 80, 90, 100, 44, 64, 76, 96, 84])
    want = (120 - x) // 2
    assert (120 - x) % 2 == 0
    # 정삼각형 ㄱㄴㄷ: ㄴ(0,0), ㄷ(1,0), ㄱ 위. 마름모 ㄴㄷㄹㅁ은 아래쪽: ㅁ = ㄴ에서 −x 방향
    B, C = (0.0, 0.0), (1.0, 0.0); A = (0.5, math.sqrt(3) / 2)
    E = polar(B, -x, 1); D = (C[0] + E[0], C[1] + E[1])
    assert abs(ang(B, C, E) - x) < 1e-6 and abs(ang(B, A, E) - (60 + x)) < 1e-6
    assert abs(ang(A, B, E) - want) < 1e-6
    T = fit([A, B, C, D, E], 200, 125, 14)
    a, b, c, d, e = T(A), T(B), T(C), T(D), T(E)
    body = pg([a, b, c]) + pg([b, c, d, e]) + ln(a, e)
    G = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
    body += "".join(tx(out_at(p, G, 9), n) for p, n in zip((a, b, c, d, e), "ㄱㄴㄷㄹㅁ"))
    body += tx(lab_at(b, c, e, 18), DEG(x)) + tx(lab_at(a, b, e, 22), "㉠")
    fig = svg(200, 125, body)
    shape = "정사각형" if x == 90 else "마름모"
    ch, an = mcx(r, want, [180 - 60 - x, (180 - x) // 2, 60 - want if 60 - want > 0 else want + 20, x // 2, 30], DEG, 5)
    return dict(type="mc", prompt="정삼각형 ㄱㄴㄷ의 변 ㄴㄷ에 %s ㄴㄷㄹㅁ을 그림과 같이 붙여 그리고 선분 ㄱㅁ을 그었습니다. 각 ㄷㄴㅁ이 %s일 때, 각 ㉠(각 ㄴㄱㅁ)의 크기는 몇 도입니까?" % (shape, DEG(x)),
                figure=fig, choices=ch, answer=an,
                why="ㄴㄱ = ㄴㄷ = ㄴㅁ이므로 삼각형 ㄱㄴㅁ은 이등변삼각형. 각 ㄱㄴㅁ = 60 + %d = %d°, ㉠ = (180 − %d) ÷ 2 = %d°." % (x, 60 + x, 60 + x, want),
                topic="정삼각형·마름모와 이등변삼각형", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        a = r.randint(5, 14); b = r.randint(3, 20)
        if (3 * a - b) % 2 == 0:
            leg = (3 * a - b) // 2
            if leg > 0 and b < 2 * leg and b != leg:
                break
    return dict(type="short", prompt="한 변의 길이가 %d cm인 정삼각형을 만든 철사를 다시 펴서, 남김없이 모두 사용하여 길이가 다른 한 변이 %d cm인 이등변삼각형을 만들었습니다. 이 이등변삼각형의 길이가 같은 한 변은 몇 cm입니까?" % (a, b),
                answer=str(leg), accept=["%dcm" % leg, "%d cm" % leg], unit="cm", why="철사 %d × 3 = %d cm, (%d − %d) ÷ 2 = %d cm." % (a, 3 * a, 3 * a, b, leg),
                topic="정삼각형과 이등변삼각형의 변", level="중")


def s14(r):
    s = r.randint(4, 15); d = r.randint(2, 9)
    L = s + d; P = 2 * (s + L)
    prompt = "평행사변형에서 긴 변은 짧은 변보다 %d cm 더 깁니다. 이 평행사변형의 네 변의 길이의 합이 %d cm일 때, 짧은 변과 긴 변은 각각 몇 cm인지 구하시오. (풀이 과정을 쓰시오.)" % (d, P)
    model = "평행사변형은 마주 보는 두 변의 길이가 같으므로 짧은 변 + 긴 변 = %d ÷ 2 = %d cm. 짧은 변을 □라 하면 □ + □ + %d = %d, □ + □ = %d, □ = %d. 짧은 변 %d cm, 긴 변 %d cm." % (
        P, P // 2, d, P // 2, P // 2 - d, s, s, L)
    return dict(type="essay", prompt=prompt, answer="짧은 변 %d cm, 긴 변 %d cm" % (s, L), h=36, model=model,
                keyPoints=["이웃한 두 변의 합 %d cm" % (P // 2), "짧은 변 %d cm" % s, "긴 변 %d cm" % L],
                rubric=[{"text": "마주 보는 변이 같음을 이용해 두 변의 합 %d cm를 구함" % (P // 2), "points": 3}, {"text": "짧은 변 %d cm" % s, "points": 3},
                        {"text": "긴 변 %d cm" % L, "points": 2}],
                topic="평행사변형의 변", level="중상")


def s15(r):
    while True:
        P = r.randint(20, 48); a = r.randint(5, 16)
        leg_case = P - 2 * a                       # a 가 같은 변일 때 나머지 변
        if (P - a) % 2:
            continue
        base_case = (P - a) // 2                   # a 가 다른 한 변(밑변)일 때 같은 두 변
        ok1 = 0 < leg_case < 2 * a and leg_case != a
        ok2 = base_case > 0 and a < 2 * base_case and base_case != a
        if ok1 and ok2:
            break
    prompt = ("세 변의 길이의 합이 %d cm인 이등변삼각형이 있습니다. 이 삼각형의 한 변의 길이는 %d cm입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %d cm인 변이 길이가 같은 두 변 중 하나일 때, 나머지 한 변은 몇 cm입니까?\n(2) %d cm인 변이 길이가 다른 한 변일 때, 길이가 같은 두 변은 각각 몇 cm입니까?") % (P, a, a, a)
    model = "(1) 같은 두 변이 %d cm씩이므로 나머지 한 변 = %d − %d − %d = %d cm. (2) 같은 두 변의 합 = %d − %d = %d cm, 한 변은 %d ÷ 2 = %d cm." % (
        a, P, a, a, leg_case, P, a, P - a, P - a, base_case)
    return dict(type="essay", prompt=prompt, answer="(1) %d cm (2) %d cm" % (leg_case, base_case), h=40, model=model,
                keyPoints=["(1) %d cm" % leg_case, "같은 두 변의 합 %d cm" % (P - a), "(2) %d cm" % base_case],
                rubric=[{"text": "(1) 같은 두 변이 %d cm임을 알고 식을 세움" % a, "points": 2}, {"text": "(1) %d cm" % leg_case, "points": 3},
                        {"text": "(2) 같은 두 변의 합 %d cm를 구함" % (P - a), "points": 2}, {"text": "(2) %d cm" % base_case, "points": 3}],
                topic="이등변삼각형의 변", level="상")


def s16(r):
    y = r.choice([70, 72, 76, 80, 84, 88, 90, 92, 96, 100, 104, 108, 110])
    abe = y - 60; bae = (240 - y) // 2; ead = (120 - y) // 2
    assert (240 - y) % 2 == 0
    # 마름모 ㄱㄴㄷㄹ: ㄴ(0,0), ㄷ(1,0), ㄱ = ㄴ에서 y 방향, ㄹ = ㄱ + (1,0). 정삼각형 ㅁㄴㄷ (ㅁ은 위쪽, 마름모 안)
    B, C = (0.0, 0.0), (1.0, 0.0); A = polar(B, y, 1); D = (A[0] + 1, A[1]); E = (0.5, math.sqrt(3) / 2)
    assert abs(ang(B, A, C) - y) < 1e-6 and abs(ang(B, A, E) - abe) < 1e-6 and abs(ang(A, B, E) - bae) < 1e-6 and abs(ang(A, E, D) - ead) < 1e-6
    assert E[1] < A[1]   # ㅁ이 마름모 안
    T = fit([A, B, C, D], 190, 110, 14)
    a, b, c, d, e = T(A), T(B), T(C), T(D), T(E)
    G = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
    body = pg([a, b, c, d]) + pg([e, b, c], 1) + ln(a, e)
    body += "".join(tx(out_at(p, G, 9), n) for p, n in zip((a, b, c, d), "ㄱㄴㄷㄹ")) + tx((e[0], e[1] + 12), "ㅁ")
    prompt = ("마름모 ㄱㄴㄷㄹ 안에 정삼각형 ㅁㄴㄷ을 그리고 선분 ㄱㅁ을 그었습니다. 각 ㄱㄴㄷ이 %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 각 ㄱㄴㅁ의 크기는 몇 도입니까?\n(2) 각 ㅁㄱㄹ의 크기는 몇 도입니까?") % DEG(y)
    model = ("(1) 정삼각형의 한 각은 60°이므로 %d − 60 = %d°. (2) ㄴㄱ = ㄴㄷ(마름모), ㄴㅁ = ㄴㄷ(정삼각형)이므로 ㄴㄱ = ㄴㅁ, 삼각형 ㄱㄴㅁ은 이등변삼각형. "
             "각 ㄴㄱㅁ = (180 − %d) ÷ 2 = %d°. 마름모에서 이웃한 두 각의 합은 180°이므로 각 ㄴㄱㄹ = 180 − %d = %d°. 각 ㅁㄱㄹ = %d − %d = %d°.") % (
        y, abe, abe, bae, y, 180 - y, 180 - y, bae, ead)
    return dict(type="essay", prompt=prompt, figure=svg(190, 110, body), answer="(1) %d° (2) %d°" % (abe, ead), h=44, model=model,
                keyPoints=["(1) %d°" % abe, "삼각형 ㄱㄴㅁ은 이등변삼각형", "각 ㄴㄱㅁ %d°" % bae, "각 ㄴㄱㄹ %d°" % (180 - y), "(2) %d°" % ead],
                rubric=[{"text": "(1) %d − 60 = %d°" % (y, abe), "points": 3}, {"text": "ㄴㄱ = ㄴㅁ이므로 삼각형 ㄱㄴㅁ이 이등변삼각형임을 설명함", "points": 4},
                        {"text": "각 ㄴㄱㅁ = %d°를 구함" % bae, "points": 3}, {"text": "각 ㄴㄱㄹ = %d°를 이용해 (2) %d°를 구함" % (180 - y, ead), "points": 4}],
                topic="마름모·정삼각형과 이등변삼각형", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
