#!/usr/bin/env python3
"""초4-12 평면도형(e34-plane) ③ 응용·심화 — 학교 시험형 20회분.
범위: 선분·반직선·직선, 각과 직각, 직각삼각형·직사각형·정사각형(변·꼭짓점·둘레), 크고 작은 도형 세기.
모든 정답은 코드로 계산하고, 세기 문항은 좌표·전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

META = dict(unit="e34-plane", tag="초4-12", title="평면도형", grade="초4")
KO = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊ"


# ---------------------------------------------------------------- 그림 도구
def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def ln(x1, y1, x2, y2, w=1.2, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"%s/>' % (x1, y1, x2, y2, w, ' stroke-dasharray="3 2"' if dash else "")


def tx(x, y, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (x, y, anchor, s)


def dot(x, y):
    return '<circle cx="%.1f" cy="%.1f" r="2.3" fill="#000"/>' % (x, y)


def poly(pts, w=1.2):
    return '<polygon points="%s" stroke-width="%s"/>' % (" ".join("%.1f,%.1f" % p for p in pts), w)


def grid_svg(p, q, cell=26):
    w, h = q * cell + 20, p * cell + 20
    b = "".join(ln(10, 10 + i * cell, 10 + q * cell, 10 + i * cell) for i in range(p + 1))
    b += "".join(ln(10 + j * cell, 10, 10 + j * cell, 10 + p * cell) for j in range(q + 1))
    return svg(w, h, b)


def count_rects(p, q):
    return sum(1 for r1, r2 in itertools.combinations(range(p + 1), 2) for c1, c2 in itertools.combinations(range(q + 1), 2))


def count_squares(p, q):
    return sum(1 for r1, r2 in itertools.combinations(range(p + 1), 2) for c1, c2 in itertools.combinations(range(q + 1), 2) if r2 - r1 == c2 - c1)


# ---------------------------------------------------------------- 선택형
TRUE1 = ["선분은 두 점을 곧게 이은 선입니다.", "직선은 양쪽으로 끝없이 늘어납니다.",
         "반직선은 한쪽으로만 끝없이 늘어납니다.", "각은 한 점에서 그은 두 반직선으로 이루어집니다.",
         "직각삼각형에는 직각이 1개 있습니다.", "직사각형은 네 각이 모두 직각입니다.", "정사각형은 네 변의 길이가 모두 같습니다.",
         "정사각형은 직사각형이라고 할 수 있습니다.", "선분 ㄱㄴ과 선분 ㄴㄱ은 같은 선분입니다.", "반직선 ㄱㄴ과 반직선 ㄴㄱ은 서로 다릅니다.",
         "직사각형은 마주 보는 변의 길이가 같습니다.", "선분은 길이를 잴 수 있습니다."]
FALSE1 = ["직선은 길이를 잴 수 있습니다.", "반직선 ㄱㄴ과 반직선 ㄴㄱ은 같습니다.", "직사각형은 모두 정사각형입니다.",
          "직각삼각형에는 직각이 2개 있습니다.", "각의 꼭짓점은 2개입니다.", "선분은 양쪽으로 끝없이 늘어납니다.",
          "정사각형은 두 각만 직각입니다.", "반직선은 두 점을 곧게 이은 선입니다."]


def q1(r):
    tr = r.sample(TRUE1, 4)
    fa = r.choice(FALSE1)
    assert fa not in TRUE1
    ch = tr + [fa]
    r.shuffle(ch)
    return dict(type="mc", prompt="다음 중 옳지 않은 것은?", choices=ch, answer=str(ch.index(fa) + 1),
                why="옳지 않은 문장: " + fa, topic="선분·반직선·직선과 도형의 뜻", level="하")


SHAPES = {"삼각형": 3, "사각형": 4, "오각형": 5, "육각형": 6, "원": 0}


def shape_svg(kind, cx, cy, R=20):
    if kind == "원":
        return '<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (cx, cy, R)
    n = SHAPES[kind]
    off = -math.pi / 2 if n != 4 else -math.pi / 4
    return poly([(cx + R * math.cos(off + 2 * math.pi * k / n), cy + R * math.sin(off + 2 * math.pi * k / n)) for k in range(n)])


def q2(r):
    ks = [r.choice(list(SHAPES)) for _ in range(4)]
    while "원" not in ks and r.random() < 0.6:
        ks[r.randrange(4)] = "원"
    while sum(1 for k in ks if k != "원") < 2:
        ks[r.randrange(4)] = r.choice(["삼각형", "사각형", "오각형", "육각형"])
    ans = sum(SHAPES[k] for k in ks)
    fig = svg(250, 60, "".join(shape_svg(k, 32 + 62 * i, 30) for i, k in enumerate(ks)))
    wrong = [ans + ks.count("원"), ans - 1, ans + 1, ans + 4, len(ks) * 4, ans - 2]
    ch, a = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="다음 도형들에 있는 각은 모두 몇 개입니까?", figure=fig, choices=ch, answer=a,
                why="%s → 각의 수 %s, 합 %d개 (원에는 각이 없다)." % (", ".join(ks), " + ".join(str(SHAPES[k]) for k in ks if SHAPES[k]), ans),
                topic="각의 뜻", level="하")


def q3(r):
    a = r.randint(6, 19); b = r.randint(3, a - 1)
    ans = 2 * (a + b)
    ch, an = mc(r, ans, [a + b, a * b, 2 * a + b, a + 2 * b, 4 * a], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="가로가 %d cm, 세로가 %d cm인 직사각형의 네 변의 길이의 합은 몇 cm입니까?" % (a, b), choices=ch, answer=an,
                why="직사각형은 마주 보는 변의 길이가 같다: %d + %d + %d + %d = %d cm." % (a, b, a, b, ans), topic="직사각형의 변", level="하")


def q4(r):
    s = r.randint(5, 14); L = 4 * s + r.randint(3, 20)
    ans = L - 4 * s
    ch, an = mc(r, ans, [L - 2 * s, L - 3 * s, L - s, ans + 4, ans - 2], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="길이가 %d cm인 철사를 겹치지 않게 사용하여 한 변의 길이가 %d cm인 정사각형을 1개 만들었습니다. 남은 철사는 몇 cm입니까?" % (L, s),
                choices=ch, answer=an, why="정사각형의 네 변 %d × 4 = %d cm, %d − %d = %d cm." % (s, 4 * s, L, 4 * s, ans), topic="정사각형의 변", level="하")


def count_lines(pts, kind):
    segs, lines, rays = set(), set(), set()
    for i, j in itertools.permutations(range(len(pts)), 2):
        (x1, y1), (x2, y2) = pts[i], pts[j]
        dx, dy = x2 - x1, y2 - y1
        g = math.hypot(dx, dy)
        d = (round(dx / g, 6), round(dy / g, 6))
        rays.add((i, d))
        segs.add(frozenset((i, j)))
        # 직선: 그 직선 위에 있는 점들의 집합으로 구별
        lines.add(frozenset(k for k, (x, y) in enumerate(pts) if abs((x - x1) * dy - (y - y1) * dx) < 1e-6 * g))
    return {"선분": len(segs), "직선": len(lines), "반직선": len(rays)}[kind]


def points_fig(n, on_line):
    if on_line:
        pts = [(25 + i * (210 / (n - 1)), 30) for i in range(n)]
        body = ln(10, 30, 250, 30, w=0.6, dash=True)
        lab = [(x, 18) for x, y in pts]
        h = 42
    else:
        pts = [(110 + 32 * math.cos(-math.pi / 2 + 2 * math.pi * k / n), 52 + 32 * math.sin(-math.pi / 2 + 2 * math.pi * k / n)) for k in range(n)]
        body = '<circle cx="110" cy="52" r="32" stroke-width="0.6" stroke-dasharray="3 2"/>'
        lab = [(110 + 43 * math.cos(-math.pi / 2 + 2 * math.pi * k / n), 56 + 43 * math.sin(-math.pi / 2 + 2 * math.pi * k / n)) for k in range(n)]
        h = 104
    body += "".join(dot(x, y) for x, y in pts) + "".join(tx(x, y, KO[i]) for i, (x, y) in enumerate(lab))
    return svg(260 if on_line else 220, h, body), pts


def q5(r):
    on_line = r.random() < 0.4
    n = r.choice([4, 5]) if on_line else r.choice([4, 5, 6])
    kind = r.choice(["선분", "직선"]) if not on_line else r.choice(["선분", "직선", "반직선"])
    fig, pts = points_fig(n, on_line)
    ans = count_lines(pts, kind)
    exp = {"선분": comb(n, 2), "직선": 1 if on_line else comb(n, 2), "반직선": 2 * (n - 1) if on_line else n * (n - 1)}[kind]
    assert ans == exp
    where = "한 직선 위에 점 %d개가 있습니다." % n if on_line else "원 위에 점 %d개가 있습니다." % n
    wrong = [comb(n, 2), n * (n - 1), n, 2 * (n - 1), 1, n - 1, comb(n, 2) + 1]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="%s 이 중 두 점을 이용하여 그을 수 있는 %s은 모두 몇 개입니까?" % (where, kind), figure=fig, choices=ch, answer=an,
                why="%s %s: %d개." % (where, kind, ans) + (" 한 직선 위의 점으로는 직선이 1개뿐이다." if on_line and kind == "직선" else ""),
                topic="선분·직선·반직선의 수", level="중")


def q6(r):
    a = r.randint(3, 9); b = r.randint(2, 8); k = r.randint(3, 5)
    while a == b:
        b = r.randint(2, 8)
    ans = 2 * (k * a + b)
    cw = min(150 // k, 40); ch_ = 30
    body = "".join('<rect x="%d" y="10" width="%d" height="%d"/>' % (10 + i * cw, cw, ch_) for i in range(k))
    body += tx(10 + cw / 2, 52, "%d cm" % a) + tx(10 + k * cw + 18, 29, "%d cm" % b)
    fig = svg(10 + k * cw + 42, 58, body)
    wrong = [k * 2 * (a + b), 2 * (a + b), 2 * (k * a + k * b), k * a + b, 2 * k * a + b]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="가로가 %d cm, 세로가 %d cm인 직사각형 %d개를 그림과 같이 겹치지 않게 이어 붙여 큰 직사각형을 만들었습니다. 만든 큰 직사각형의 네 변의 길이의 합은 몇 cm입니까?" % (a, b, k),
                figure=fig, choices=ch, answer=an, why="큰 직사각형은 가로 %d cm, 세로 %d cm: (%d + %d) × 2 = %d cm." % (k * a, b, k * a, b, ans),
                topic="직사각형 이어 붙이기", level="중")


def q7(r):
    while True:
        a = r.randint(9, 20); b = r.randint(4, a - 3)
        if a - b != b:
            break
    ans = 2 * ((a - b) + b)
    wrong = [2 * (a + b), 2 * (a - b), 4 * b, 4 * (a - b), (a - b) + b, 2 * (a - b) + b]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="가로가 %d cm, 세로가 %d cm인 직사각형 모양의 종이에서 가장 큰 정사각형을 1개 잘라 냈습니다. 남은 직사각형의 네 변의 길이의 합은 몇 cm입니까?" % (a, b),
                choices=ch, answer=an, why="가장 큰 정사각형의 한 변은 %d cm. 남은 직사각형은 가로 %d cm, 세로 %d cm: (%d + %d) × 2 = %d cm." % (b, a - b, b, a - b, b, ans),
                topic="정사각형과 직사각형", level="중")


def fan_svg(k):
    L = 90
    ox, oy = 24 - L * math.cos(math.radians(158)), 98
    angs = [math.radians(8 + i * (150 / (k - 1))) for i in range(k)]
    body = "".join(ln(ox, oy, ox + L * math.cos(t), oy - L * math.sin(t)) for t in angs)
    body += dot(ox, oy) + tx(ox, oy + 13, "ㅇ")
    body += "".join(tx(ox + (L + 10) * math.cos(t), oy - (L + 10) * math.sin(t) + 4, KO[i]) for i, t in enumerate(angs))
    return svg(int(ox + L + 24), 112, body)


def tri_fan_svg(b):
    ax, ay = 110, 10
    xs = [15 + i * (190 / (b - 1)) for i in range(b)]
    body = "".join(ln(ax, ay, x, 85) for x in xs) + ln(xs[0], 85, xs[-1], 85)
    return svg(220, 92, body)


def q8(r):
    if r.random() < 0.5:
        k = r.randint(3, 6)
        ans = sum(1 for _ in itertools.combinations(range(k), 2))
        assert ans == comb(k, 2)
        wrong = [k - 1, k, comb(k, 2) + 1, comb(k, 2) - 1, k * (k - 1), comb(k + 1, 2)]
        ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
        return dict(type="mc", prompt="그림과 같이 점 ㅇ에서 반직선 %d개를 그었습니다. 그림에서 찾을 수 있는 크고 작은 각은 모두 몇 개입니까? (단, 각의 크기는 모두 직각의 2배보다 작습니다.)" % k,
                    figure=fan_svg(k), choices=ch, answer=an, why="두 반직선을 고르면 각이 하나: 작은 각 %d개부터 차례로 %s = %d개." % (k - 1, " + ".join(str(x) for x in range(k - 1, 0, -1)), ans),
                    topic="크고 작은 각 세기", level="중")
    b = r.randint(3, 6)
    ans = comb(b, 2)
    wrong = [b - 1, b, ans + 1, ans - 1, b * (b - 1), comb(b + 1, 2)]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="그림에서 찾을 수 있는 크고 작은 삼각형은 모두 몇 개입니까?", figure=tri_fan_svg(b), choices=ch, answer=an,
                why="밑변 위의 점 %d개 중 2개를 고르면 삼각형 하나: %s = %d개." % (b, " + ".join(str(x) for x in range(b - 1, 0, -1)), ans),
                topic="크고 작은 삼각형 세기", level="중")


def q9(r):
    p, q = r.choice([(1, 4), (1, 5), (1, 6), (2, 3), (2, 4), (2, 5), (3, 3), (2, 6)])
    ans = count_rects(p, q)
    assert ans == comb(p + 1, 2) * comb(q + 1, 2)
    sq = count_squares(p, q)
    wrong = [ans - sq, p * q, sq, ans - p * q, ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="그림은 크기가 같은 정사각형 %d개를 겹치지 않게 이어 붙인 것입니다. 그림에서 찾을 수 있는 크고 작은 직사각형은 모두 몇 개입니까?" % (p * q),
                figure=grid_svg(p, q), choices=ch, answer=an,
                why="정사각형도 직사각형이다. 가로로 고르는 방법 %d가지 × 세로로 고르는 방법 %d가지 = %d개." % (comb(q + 1, 2), comb(p + 1, 2), ans),
                topic="크고 작은 직사각형 세기", level="상")


def q10(r):
    p, q = r.choice([(2, 3), (2, 4), (2, 5), (3, 3), (3, 4), (3, 5), (2, 6), (4, 4)])
    ans = count_squares(p, q)
    wrong = [p * q, ans - 1, ans + 1, count_rects(p, q), p * q + 1, ans + 2]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    parts = [(s, (p - s + 1) * (q - s + 1)) for s in range(1, min(p, q) + 1)]
    return dict(type="mc", prompt="그림은 크기가 같은 작은 정사각형 %d개를 겹치지 않게 이어 붙인 것입니다. 그림에서 찾을 수 있는 크고 작은 정사각형은 모두 몇 개입니까?" % (p * q),
                figure=grid_svg(p, q, cell=20), choices=ch, answer=an,
                why="작은 정사각형 %s개짜리: %s → 합 %d개." % ("·".join(str(s * s) for s, _ in parts), ", ".join("%d개" % c for _, c in parts), ans),
                topic="크고 작은 정사각형 세기", level="상")


def polyomino(r, n):
    cells = {(0, 0)}
    while len(cells) < n:
        x, y = r.choice(sorted(cells))
        dx, dy = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        cells.add((x + dx, y + dy))
    return cells


def boundary(cells):
    E = []
    for x, y in cells:
        for dx, dy, e in ((1, 0, ((x + 1, y), (x + 1, y + 1))), (-1, 0, ((x, y), (x, y + 1))), (0, 1, ((x, y + 1), (x + 1, y + 1))), (0, -1, ((x, y), (x + 1, y)))):
            if (x + dx, y + dy) not in cells:
                E.append(e)
    return E


def q11(r):
    while True:
        n = r.randint(5, 7)
        cells = polyomino(r, n)
        xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
        if max(xs) - min(xs) <= 4 and max(ys) - min(ys) <= 2 and max(xs) - min(xs) >= 2:
            # 구멍이 없는지(둘러싸인 빈칸 없음) — 둘레가 바깥 경계만이 되게
            hole = any((x, y) not in cells and all(((x + a, y + b) in cells) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                       for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1))
            if not hole:
                break
    s = r.randint(2, 6)
    E = boundary(cells)
    shared = sum(1 for (x, y) in cells for d in ((1, 0), (0, 1)) if (x + d[0], y + d[1]) in cells)
    assert len(E) == 4 * n - 2 * shared
    ans = len(E) * s
    mx, my = min(xs), max(ys)
    c = 20
    P = lambda x, y: (12 + (x - mx) * c, 10 + (my + 1 - y) * c)
    body = "".join('<rect x="%.1f" y="%.1f" width="%d" height="%d" stroke-width="0.5" stroke-dasharray="2 2"/>' % (P(x, y + 1) + (c, c)) for x, y in cells)
    body += "".join(ln(*P(*a), *P(*b), w=2.2) for a, b in E)
    W = (max(xs) - mx + 1) * c + 24; H = (max(ys) - min(ys) + 1) * c + 20
    fig = svg(W, H, body)
    wrong = [4 * n * s, (len(E) - 2) * s, (len(E) + 2) * s, n * s, 4 * s * (n - 1)]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정사각형 %d개를 변끼리 꼭 맞게 이어 붙여 그림과 같은 도형을 만들었습니다. 굵은 선의 길이는 몇 cm입니까?" % (s, n),
                figure=fig, choices=ch, answer=an, why="굵은 선은 정사각형의 변 %d개: %d × %d = %d cm." % (len(E), len(E), s, ans),
                topic="정사각형으로 만든 도형의 둘레", level="상")


def q12(r):
    if r.random() < 0.5:
        while True:
            a = r.randint(8, 20); d = r.randint(2, 7); b = a - d
            if (a + b) % 2 == 0 and b > 2:
                break
        ans = (a + b) // 2
        wrong = [a + b, 2 * (a + b), a, b, (a + b) // 2 + 2, 2 * (a + b) // 3]
        ch, an = mc(r, ans, wrong, fmt=lambda v: "%d cm" % v, lo=0)
        return dict(type="mc", prompt="가로가 %d cm이고, 세로가 가로보다 %d cm 짧은 직사각형이 있습니다. 이 직사각형과 네 변의 길이의 합이 같은 정사각형의 한 변의 길이는 몇 cm입니까?" % (a, d),
                    choices=ch, answer=an, why="세로 %d cm, 둘레 (%d + %d) × 2 = %d cm. 정사각형의 한 변은 %d ÷ 4 = %d cm." % (b, a, b, 2 * (a + b), 2 * (a + b), ans),
                    topic="둘레가 같은 정사각형", level="상")
    n = r.randint(3, 6); s = r.randint(2, 9)
    P = (2 * n + 2) * s
    wrong = [P // 4, P // (2 * n), P // (4 * n) if P % (4 * n) == 0 else s + 2, s + 1, s - 1, P // n if P % n == 0 else s * 2]
    ch, an = mc(r, s, wrong, fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="크기가 같은 정사각형 %d개를 한 줄로 겹치지 않게 이어 붙여 직사각형을 만들었습니다. 만든 직사각형의 네 변의 길이의 합이 %d cm일 때, 정사각형의 한 변의 길이는 몇 cm입니까?" % (n, P),
                choices=ch, answer=an, why="직사각형의 둘레는 정사각형의 한 변 %d × 2 + 2 = %d개의 길이이므로 %d ÷ %d = %d cm." % (n, 2 * n + 2, P, 2 * n + 2, s),
                topic="정사각형을 이어 붙인 직사각형", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        a = r.randint(6, 12); b = r.randint(3, a - 1); s = r.randint(3, 8)
        L = 2 * (a + b) + 4 * s + r.randint(2, 15)
        if L <= 99:
            break
    ans = L - 2 * (a + b) - 4 * s
    return dict(type="short", prompt="길이가 %d cm인 철사를 겹치지 않게 사용하여 가로가 %d cm, 세로가 %d cm인 직사각형 1개와 한 변의 길이가 %d cm인 정사각형 1개를 만들었습니다. 남은 철사는 몇 cm입니까?" % (L, a, b, s),
                answer=str(ans), accept=["%dcm" % ans, "%d cm" % ans], unit="cm",
                why="직사각형 %d cm, 정사각형 %d cm 사용: %d − %d − %d = %d cm." % (2 * (a + b), 4 * s, L, 2 * (a + b), 4 * s, ans), topic="직사각형·정사각형의 둘레", level="중")


def s14(r):
    n = r.choice([4, 5, 6, 7])
    fig, pts = points_fig(n, False)
    seg, ray = count_lines(pts, "선분"), count_lines(pts, "반직선")
    assert seg == comb(n, 2) and ray == n * (n - 1)
    ans = seg + ray
    prompt = "원 위에 점 %d개가 있습니다. 이 중 두 점을 이용하여 그을 수 있는 선분의 수와 반직선의 수의 합을 구하시오. (풀이 과정을 쓰시오.)" % n
    model = ("선분은 두 점을 고르면 1개: 한 점에서 그을 수 있는 선분 %d개씩 %d점, 두 번씩 세었으므로 %d × %d ÷ 2 = %d개. "
             "반직선은 시작하는 점이 다르면 다른 반직선이므로 %d × %d = %d개. 합 %d + %d = %d개.") % (n - 1, n, n, n - 1, seg, n, n - 1, ray, seg, ray, ans)
    return dict(type="essay", prompt=prompt, answer="%d개" % ans, h=40, model=model,
                keyPoints=["선분 %d개" % seg, "반직선 %d개 (ㄱㄴ과 ㄴㄱ은 다름)" % ray, "합 %d개" % ans],
                rubric=[{"text": "선분의 수 %d개를 구함" % seg, "points": 3}, {"text": "반직선의 수 %d개를 구함(반직선 ㄱㄴ과 ㄴㄱ이 다름을 앎)" % ray, "points": 3},
                        {"text": "합 %d개" % ans, "points": 2}],
                topic="선분과 반직선의 수", level="중상")


def s15(r):
    p, q = r.choice([(2, 3), (2, 4), (3, 3), (3, 4), (2, 5), (3, 5)])
    sq, rc = count_squares(p, q), count_rects(p, q)
    parts = [(s, (p - s + 1) * (q - s + 1)) for s in range(1, min(p, q) + 1)]
    ans2 = rc - sq
    prompt = ("그림은 크기가 같은 작은 정사각형 %d개를 겹치지 않게 이어 붙인 것입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 그림에서 찾을 수 있는 크고 작은 정사각형은 모두 몇 개입니까?\n(2) 그림에서 찾을 수 있는 크고 작은 직사각형 중 정사각형이 아닌 것은 모두 몇 개입니까?") % (p * q)
    sizes = ", ".join("작은 정사각형 %d개짜리 %d개" % (s * s, c) for s, c in parts)
    model = "(1) %s → %d개. (2) 직사각형은 가로 %d가지 × 세로 %d가지 = %d개(정사각형 포함). 정사각형이 아닌 것은 %d − %d = %d개." % (
        sizes, sq, comb(q + 1, 2), comb(p + 1, 2), rc, rc, sq, ans2)
    return dict(type="essay", prompt=prompt, figure=grid_svg(p, q, cell=17), answer="(1) %d개 (2) %d개" % (sq, ans2), h=40, model=model,
                keyPoints=["크기별 정사각형 수", "(1) %d개" % sq, "직사각형 전체 %d개" % rc, "(2) %d개" % ans2],
                rubric=[{"text": "크기별 정사각형의 수(%s)를 구함" % ", ".join(str(c) for _, c in parts), "points": 3}, {"text": "(1) %d개" % sq, "points": 2},
                        {"text": "정사각형을 포함한 직사각형 전체 %d개를 구함" % rc, "points": 3}, {"text": "(2) %d − %d = %d개" % (rc, sq, ans2), "points": 2}],
                topic="크고 작은 정사각형·직사각형", level="상")


def euclid(a, b):
    out = []
    while b:
        out.append((b, a // b)); a, b = b, a % b
    return out


def s16(r):
    while True:
        a = r.randint(10, 24); b = r.randint(4, a - 1)
        steps = euclid(a, b)
        n = sum(k for _, k in steps)
        if 4 <= n <= 7 and len(steps) >= 3 and a % b:
            break
    sides = [s for s, k in steps for _ in range(k)]
    # 넓이로 한 번 더 확인
    assert sum(s * s for s in sides) == a * b
    tot = sum(4 * s for s in sides)
    prompt = ("가로가 %d cm, 세로가 %d cm인 직사각형 모양의 종이가 있습니다. 이 종이에서 가장 큰 정사각형을 잘라 내고, 남은 직사각형에서 다시 가장 큰 정사각형을 잘라 내는 일을 "
              "남는 종이가 없을 때까지 되풀이하였습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 잘라 낸 정사각형은 모두 몇 개입니까?\n(2) 잘라 낸 정사각형들의 네 변의 길이의 합을 모두 더하면 몇 cm입니까?") % (a, b)
    lst = ", ".join("%d cm %d개" % (s, k) for s, k in steps)
    model = "(1) 한 변이 %s인 정사각형을 차례로 잘라 내므로 모두 %d개. (2) %s = %d cm." % (
        lst, n, " + ".join("%d × 4 × %d" % (s, k) if k > 1 else "%d × 4" % s for s, k in steps), tot)
    return dict(type="essay", prompt=prompt, answer="(1) %d개 (2) %d cm" % (n, tot), h=50, model=model,
                keyPoints=["정사각형의 한 변: %s" % lst, "(1) %d개" % n, "(2) %d cm" % tot],
                rubric=[{"text": "잘라 낸 정사각형의 한 변의 길이를 차례로 구함(%s)" % lst, "points": 5}, {"text": "(1) %d개" % n, "points": 3},
                        {"text": "정사각형마다 네 변의 길이의 합을 구함", "points": 3}, {"text": "(2) %d cm" % tot, "points": 3}],
                topic="직사각형에서 정사각형 잘라 내기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
