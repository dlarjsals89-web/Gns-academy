#!/usr/bin/env python3
"""초4-12 평면도형(e34-plane) ③ 응용·심화 — 학교 시험형 20회분.
범위: 선분·반직선·직선, 각과 직각, 직각삼각형·직사각형·정사각형(변·꼭짓점·둘레), 크고 작은 도형 세기.
모든 정답은 코드로 계산하고, 세기 문항은 좌표·전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)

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


STATE = {}        # 5번과 14번이 같은 점 배치(직선 위/원 위)가 되지 않게 기억


def _q5_why(n, on_line, kind, ans):
    """5번 풀이(2라운드: '직선: 21개'뿐이던 풀이를 세는 방법이 보이게 풀어 씀)"""
    pair = "두 점을 고르는 방법은 한 점에서 %d개씩 %d점, 같은 것을 두 번씩 세었으므로 %d × %d ÷ 2 = %d(가지)" % (n - 1, n, n, n - 1, comb(n, 2))
    if kind == "선분":
        return "두 점을 이으면 선분이 하나씩 생긴다. %s → 선분 %d개." % (pair, ans)
    if kind == "직선":
        if on_line:
            return "점이 모두 한 직선 위에 있으므로 어느 두 점을 지나게 그어도 같은 직선이다 → 1개."
        return "원 위의 점은 세 점이 한 직선 위에 있지 않으므로 두 점을 고를 때마다 다른 직선이 생긴다. %s → 직선 %d개." % (pair, ans)
    if on_line:
        return "반직선은 시작하는 점과 방향이 같으면 같은 반직선이다. 양 끝 점에서 1개씩, 사이의 점 %d개에서 양쪽으로 2개씩: 2 + %d × 2 = %d개." % (n - 2, n - 2, ans)
    return "반직선은 시작하는 점이 다르면 다른 반직선이다. 한 점에서 다른 점으로 %d개씩 %d점: %d × %d = %d개." % (n - 1, n, n, n - 1, ans)


def q5(r):
    on_line = r.random() < 0.4
    STATE["q5_on_line"] = on_line
    n = r.choice([4, 5, 6]) if on_line else r.choice([4, 5, 6, 7])
    kind = r.choice(["선분", "직선"]) if not on_line else r.choice(["선분", "직선", "반직선"])
    fig, pts = points_fig(n, on_line)
    ans = count_lines(pts, kind)
    exp = {"선분": comb(n, 2), "직선": 1 if on_line else comb(n, 2), "반직선": 2 * (n - 1) if on_line else n * (n - 1)}[kind]
    assert ans == exp
    where = "한 직선 위에 점 %d개가 있습니다." % n if on_line else "원 위에 점 %d개가 있습니다." % n
    wrong = [comb(n, 2), n * (n - 1), n, 2 * (n - 1), 1, n - 1, comb(n, 2) + 1]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="%s 이 중 두 점을 이용하여 그을 수 있는 %s은 모두 몇 개입니까?" % (where, kind), figure=fig, choices=ch, answer=an,
                why=_q5_why(n, on_line, kind, ans),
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
    ox, oy = 24 - L * math.cos(math.radians(158)), 112      # 위쪽 글자가 잘리지 않게 아래로
    angs = [math.radians(8 + i * (150 / (k - 1))) for i in range(k)]
    body = "".join(ln(ox, oy, ox + L * math.cos(t), oy - L * math.sin(t)) for t in angs)
    body += dot(ox, oy) + tx(ox, oy + 13, "ㅇ")
    body += "".join(tx(ox + (L + 10) * math.cos(t), oy - (L + 10) * math.sin(t) + 4, KO[i]) for i, t in enumerate(angs))
    return svg(int(ox + L + 24), 128, body)


def tri_fan_svg(b):
    ax, ay = 110, 10
    xs = [15 + i * (190 / (b - 1)) for i in range(b)]
    body = "".join(ln(ax, ay, x, 85) for x in xs) + ln(xs[0], 85, xs[-1], 85)
    return svg(220, 92, body)


def q8(r):
    if r.random() < 0.5:
        k = r.randint(3, 7)
        ans = sum(1 for _ in itertools.combinations(range(k), 2))
        assert ans == comb(k, 2)
        wrong = [k - 1, k, comb(k, 2) + 1, comb(k, 2) - 1, k * (k - 1), comb(k + 1, 2)]
        ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
        return dict(type="mc", prompt="그림과 같이 점 ㅇ에서 반직선 %d개를 그었습니다. 그림에서 찾을 수 있는 크고 작은 각은 모두 몇 개입니까? (단, 각의 크기는 모두 직각의 2배보다 작습니다.)" % k,
                    figure=fan_svg(k), choices=ch, answer=an, why="두 반직선을 고르면 각이 하나: 작은 각 %d개부터 차례로 %s = %d개." % (k - 1, " + ".join(str(x) for x in range(k - 1, 0, -1)), ans),
                    topic="크고 작은 각 세기", level="중")
    b = r.randint(3, 7)
    ans = comb(b, 2)
    wrong = [b - 1, b, ans + 1, ans - 1, b * (b - 1), comb(b + 1, 2)]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="그림에서 찾을 수 있는 크고 작은 삼각형은 모두 몇 개입니까?", figure=tri_fan_svg(b), choices=ch, answer=an,
                why="밑변 위의 점 %d개 중 2개를 고르면 삼각형 하나: %s = %d개." % (b, " + ".join(str(x) for x in range(b - 1, 0, -1)), ans),
                topic="크고 작은 삼각형 세기", level="중")


def dissect(r):
    """직사각형을 세로 줄 2~3개로 나누고, 줄마다 가로로 다르게 나눈 그림(변의 단위 조각 집합) → (단위 조각들, 나뉜 직사각형 수, 가로, 세로, 돌렸는지)"""
    while True:
        W, H = 6, 4
        xs = [0] + sorted(r.sample(range(1, W), r.choice([1, 2]))) + [W]
        cuts = [sorted(r.sample(range(1, H), r.choice([0, 1, 1, 2]))) for _ in range(len(xs) - 1)]
        cells = sum(len(c) + 1 for c in cuts)
        if 4 <= cells <= 8 and len({tuple(c) for c in cuts}) >= 2 and min(b - a for a, b in zip(xs, xs[1:])) >= 1:
            break
    E = set()                                   # 단위 조각 ((x, y), (x + 1, y)) 또는 ((x, y), (x, y + 1))
    for x in xs:
        for y in range(H):
            E.add(((x, y), (x, y + 1)))
    for y in (0, H):
        for x in range(W):
            E.add(((x, y), (x + 1, y)))
    for (a, b), cs in zip(zip(xs, xs[1:]), cuts):
        for y in cs:
            for x in range(a, b):
                E.add(((x, y), (x + 1, y)))
    if r.random() < 0.5:                        # 가로·세로를 바꾼 모양
        E = {((p[1], p[0]), (q[1], q[0])) for p, q in E}
        W, H = H, W
    return E, cells, W, H


def count_right_angles(E, W, H):
    """격자점마다 네 방향(동·북·서·남)에 선이 있는지 보고, 이웃한 두 방향에 모두 있으면 직각 1개"""
    tot = 0
    for x in range(W + 1):
        for y in range(H + 1):
            d = [((x, y), (x + 1, y)) in E, ((x, y), (x, y + 1)) in E, ((x - 1, y), (x, y)) in E, ((x, y - 1), (x, y)) in E]
            tot += sum(1 for k in range(4) if d[k] and d[(k + 1) % 4])
    return tot


def q9(r):
    E, cells, W, H = dissect(r)
    ans = count_right_angles(E, W, H)
    assert ans == 4 * cells                     # 나뉜 직사각형마다 직각 4개
    c = 20 if W == 6 else 18
    body = "".join(ln(12 + a[0] * c, 10 + (H - a[1]) * c, 12 + b[0] * c, 10 + (H - b[1]) * c) for a, b in sorted(E))
    fig = svg(W * c + 24, H * c + 20, body)
    wrong = [cells, 4 * cells - 4, 4 * cells + 4, 2 * cells, 4 * cells - 2, 4 * cells + 2, 3 * cells]
    ch, an = mc(r, ans, wrong, fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="그림과 같이 직사각형 1개를 선분으로 나누어 작은 직사각형 여러 개를 만들었습니다. 그림에서 찾을 수 있는 직각은 모두 몇 개입니까?",
                figure=fig, choices=ch, answer=an,
                why="작은 직사각형 %d개마다 직각이 4개씩 있고, 서로 겹치는 직각은 없다: %d × 4 = %d개." % (cells, cells, ans),
                topic="직각 찾기", level="상")


def count_rects_in(cells):
    """칸 집합 안에 온전히 들어가는 크고 작은 직사각형(정사각형 포함)의 수 — 전수 조사"""
    xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
    n = 0
    for x1 in range(min(xs), max(xs) + 1):
        for x2 in range(x1 + 1, max(xs) + 2):
            for y1 in range(min(ys), max(ys) + 1):
                for y2 in range(y1 + 1, max(ys) + 2):
                    if all((x, y) in cells for x in range(x1, x2) for y in range(y1, y2)):
                        n += 1
    return n


def q10(r):
    """두 줄로 붙인(윗줄이 더 짧은) 모양에서 크고 작은 직사각형 세기 — 15번(격자)과 다른 모양"""
    q = r.randint(4, 6); t = r.randint(2, q - 1); o = r.randint(0, q - t)
    cells = {(x, 0) for x in range(q)} | {(x, 1) for x in range(o, o + t)}
    if r.random() < 0.5:                         # 위아래를 뒤집은 모양
        cells = {(x, 1 - y) for x, y in cells}
    ans = count_rects_in(cells)
    assert ans == comb(q + 1, 2) + 2 * comb(t + 1, 2)
    n = q + t
    c = 22
    body = "".join('<rect x="%d" y="%d" width="%d" height="%d"/>' % (12 + x * c, 10 + (1 - y) * c, c, c) for x, y in sorted(cells))
    fig = svg(q * c + 24, 2 * c + 20, body)
    wrong = [n, comb(q + 1, 2) + comb(t + 1, 2), ans - 1, ans + 1, comb(q + 1, 2), ans + t, ans - t, n + 1]
    ch, an = mc(r, ans, [w for w in wrong if w != ans], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="그림은 크기가 같은 정사각형 %d개를 겹치지 않게 이어 붙인 것입니다. 그림에서 찾을 수 있는 크고 작은 직사각형은 모두 몇 개입니까? (단, 정사각형도 직사각형입니다.)" % n,
                figure=fig, choices=ch, answer=an,
                why="긴 줄(정사각형 %d개)에서 %d개, 짧은 줄(정사각형 %d개)에서 %d개, 두 줄에 걸친 것 %d개: %d + %d + %d = %d개." % (
                    q, comb(q + 1, 2), t, comb(t + 1, 2), comb(t + 1, 2), comb(q + 1, 2), comb(t + 1, 2), comb(t + 1, 2), ans),
                topic="크고 작은 직사각형 세기", level="상")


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
    on_line = not STATE.get("q5_on_line", r.random() < 0.5)      # 5번과 다른 배치
    n = r.choice([4, 5, 6, 7]) if on_line else r.choice([4, 5, 6, 7, 8])
    fig, pts = points_fig(n, on_line)
    seg, ray, lin = count_lines(pts, "선분"), count_lines(pts, "반직선"), count_lines(pts, "직선")
    assert seg == comb(n, 2) and ray == (2 * (n - 1) if on_line else n * (n - 1)) and lin == (1 if on_line else comb(n, 2))
    where = "한 직선 위에 점 %d개가 있습니다." % n if on_line else "원 위에 점 %d개가 있습니다." % n
    seg_how = "선분은 두 점을 고르면 1개: 한 점에서 그을 수 있는 선분 %d개씩 %d점, 두 번씩 세었으므로 %d × %d ÷ 2 = %d개. " % (n - 1, n, n, n - 1, seg)
    if on_line:
        ray_how = "반직선은 양 끝 점에서 1개씩, 사이의 점 %d개에서 2개씩이므로 2 + %d × 2 = %d개. " % (n - 2, n - 2, ray)
    else:
        ray_how = "반직선은 시작하는 점이 다르면 다른 반직선이므로 %d × %d = %d개. " % (n, n - 1, ray)
    if r.random() < 0.5 or ray == seg:
        ans = seg + ray; what = "합"; calc = "합 %d + %d = %d개." % (seg, ray, ans)
    else:
        ans = abs(ray - seg); what = "차"; calc = "차 %d − %d = %d개." % (max(ray, seg), min(ray, seg), ans)
    assert ans > 0
    prompt = "%s 이 중 두 점을 이용하여 그을 수 있는 선분의 수와 반직선의 수의 %s 구하시오. (풀이 과정을 쓰시오.)" % (where, "합을" if what == "합" else "차를")
    return dict(type="essay", prompt=prompt, figure=fig, answer="%d개" % ans, h=40, model=seg_how + ray_how + calc,
                keyPoints=["선분 %d개" % seg, "반직선 %d개 (ㄱㄴ과 ㄴㄱ은 다름)" % ray, "%s %d개" % (what, ans)],
                rubric=[{"text": "선분의 수 %d개를 구함" % seg, "points": 3}, {"text": "반직선의 수 %d개를 구함(반직선 ㄱㄴ과 ㄴㄱ이 다름을 앎)" % ray, "points": 3},
                        {"text": "%s %d개" % (what, ans), "points": 2}],
                topic="선분과 반직선의 수", level="중상")


def s15(r):
    p, q = r.choice([(2, 3), (2, 4), (3, 3), (3, 4), (2, 5), (3, 5), (2, 6), (4, 4)])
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
