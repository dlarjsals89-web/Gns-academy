#!/usr/bin/env python3
"""초4-17 다각형(e34-polygon) ③ 응용·심화 — 학교 시험형 20회분.
범위: 다각형·정다각형의 뜻, 변·꼭짓점, 대각선(뜻·개수·사각형 대각선의 성질), 정다각형의 둘레와 한 각(삼각형으로 나누기), 모양 조각으로 만든 도형.
대각선 수는 꼭짓점 쌍을 전수 조사로 한 번 더 센다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

META = dict(unit="e34-polygon", tag="초4-17", title="다각형", grade="초4")
NAME = {3: "삼각형", 4: "사각형", 5: "오각형", 6: "육각형", 7: "칠각형", 8: "팔각형", 9: "구각형", 10: "십각형", 11: "십일각형", 12: "십이각형"}
DEG = lambda v: "%d°" % v
CM = lambda v: "%d cm" % v


def diag(n):
    c = sum(1 for i, j in itertools.combinations(range(n), 2) if (j - i) % n not in (1, n - 1))
    assert c == n * (n - 3) // 2
    return c


def interior(n):
    t = (n - 2) * 180
    assert t % n == 0
    return t // n


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def ln(a, b, w=1.2, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"%s/>' % (a[0], a[1], b[0], b[1], w, ' stroke-dasharray="3 2"' if dash else "")


def tx(p, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (p[0], p[1] + 4, anchor, s)


def pg(pts, w=1.2):
    return '<polygon points="%s" stroke-width="%s"/>' % (" ".join("%.1f,%.1f" % p for p in pts), w)


def reg(n, c, R, rot=None):
    rot = -math.pi / 2 - math.pi / n if rot is None else rot
    return [(c[0] + R * math.cos(rot + 2 * math.pi * k / n), c[1] + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def mcx(r, ans, wrong, fmt, step):
    return mc(r, ans, list(wrong) + [ans + step, ans - step, ans + 2 * step, ans - 2 * step, ans + 3 * step], fmt=fmt, lo=0)


# ---------------------------------------------------------------- 선택형
TRUE1 = ["선분으로만 둘러싸인 도형을 다각형이라고 합니다.", "삼각형에는 대각선을 그을 수 없습니다.", "원은 다각형이 아닙니다.",
         "정사각형의 두 대각선은 길이가 같습니다.", "칠각형의 변은 7개입니다.", "대각선은 이웃하지 않는 두 꼭짓점을 이은 선분입니다.",
         "정육각형은 여섯 변의 길이가 모두 같습니다.", "정다각형은 각의 크기가 모두 같습니다."]
FALSE1 = ["네 변의 길이가 같은 사각형은 모두 정사각형입니다.", "사각형의 대각선은 4개입니다.", "오각형의 꼭짓점은 6개입니다.", "원은 다각형입니다.",
          "변의 길이가 모두 같으면 반드시 정다각형입니다.", "삼각형의 대각선은 3개입니다.", "직사각형은 정다각형입니다."]


def q1(r):
    tr = r.sample(TRUE1, 4); fa = r.choice(FALSE1)
    ch = tr + [fa]; r.shuffle(ch)
    return dict(type="mc", prompt="다음 중 옳지 않은 것은?", choices=ch, answer=str(ch.index(fa) + 1), why="옳지 않은 문장: " + fa,
                topic="다각형·정다각형·대각선의 뜻", level="하")


def q2(r):
    n = r.choice([5, 6, 7, 8, 9, 10]); s = r.randint(3, 15)
    ch, an = mcx(r, n * s, [(n - 1) * s, (n + 1) * s, n + s, 4 * s, 2 * n * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정%s의 모든 변의 길이의 합은 몇 cm입니까?" % (s, NAME[n]), choices=ch, answer=an,
                why="정%s은 변 %d개의 길이가 모두 같다: %d × %d = %d cm." % (NAME[n], n, s, n, n * s), topic="정다각형의 둘레", level="하")


def q3(r):
    n = r.choice([5, 6, 7, 8, 9, 10])
    d = diag(n)
    ch, an = mcx(r, d, [n * (n - 3), n - 3, n * (n - 1) // 2, d + n, d - 1], lambda v: "%d개" % v, 1)
    return dict(type="mc", prompt="%s에 그을 수 있는 대각선은 모두 몇 개입니까?" % NAME[n], choices=ch, answer=an,
                why="한 꼭짓점에서 %d개씩 %d개 꼭짓점, 두 번씩 세었으므로 %d × %d ÷ 2 = %d개." % (n - 3, n, n - 3, n, d), topic="대각선의 수", level="하")


def q4(r):
    n = r.choice([5, 6, 7, 8, 9, 10, 12]); s = r.randint(3, 12)
    L = n * s
    ch, an = mcx(r, s, [L // (n - 1) if L % (n - 1) == 0 else s + 2, L - n, s * 2, (L // (n + 1)) if L % (n + 1) == 0 else s - 2], CM, 1)
    return dict(type="mc", prompt="길이가 %d cm인 철사를 남김없이 모두 사용하여 정%s을 1개 만들었습니다. 이 정%s의 한 변은 몇 cm입니까?" % (L, NAME[n], NAME[n]), choices=ch, answer=an,
                why="변이 %d개: %d ÷ %d = %d cm." % (n, L, n, s), topic="정다각형의 변", level="하")


def q5(r):
    n = r.choice([5, 6, 7, 8, 9, 10])
    d = diag(n)
    cands = [m for m in range(4, 12) if m != n]
    others = r.sample(cands, 4)
    opts = sorted([n] + others)
    ch = [NAME[m] for m in opts]
    assert [diag(m) for m in opts].count(d) == 1
    return dict(type="mc", prompt="그을 수 있는 대각선이 모두 %d개인 다각형은 어느 것입니까?" % d, choices=ch, answer=str(opts.index(n) + 1),
                why="%s: %d × %d ÷ 2 = %d개." % (NAME[n], n, n - 3, d), topic="대각선의 수", level="중")


def q6(r):
    n = r.choice([5, 6, 8, 9, 10, 12])
    a = interior(n)
    ch, an = mcx(r, a, [(n - 2) * 180, 360 // n, 180 - a + 10 if 180 - a + 10 != a else a + 25, (n - 1) * 180 // n if (n - 1) * 180 % n == 0 else a + 15], DEG, 10)
    return dict(type="mc", prompt="정%s의 한 각의 크기는 몇 도입니까? (정%s은 한 꼭짓점에서 대각선을 모두 그으면 삼각형 %d개로 나누어집니다.)" % (NAME[n], NAME[n], n - 2),
                choices=ch, answer=an, why="모든 각의 합 180 × %d = %d°, %d ÷ %d = %d°." % (n - 2, (n - 2) * 180, (n - 2) * 180, n, a), topic="정다각형의 한 각", level="중")


PROPS = {"정사각형": {"같", "수직", "반"}, "직사각형": {"같", "반"}, "마름모": {"수직", "반"}, "평행사변형": {"반"}}
STXT = {"같": "두 대각선의 길이가 같습니다.", "수직": "두 대각선이 서로 수직으로 만납니다.", "반": "한 대각선이 다른 대각선을 똑같이 둘로 나눕니다."}
SUBS = [("ㄱ",), ("ㄷ",), ("ㄱ", "ㄷ"), ("ㄴ", "ㄷ"), ("ㄱ", "ㄴ", "ㄷ")]


def q7(r):
    for _ in range(100):
        shape = r.choice(list(PROPS))
        keys = ["같", "수직", "반"]; r.shuffle(keys)
        lab = dict(zip("ㄱㄴㄷ", keys))
        true_set = tuple(l for l in "ㄱㄴㄷ" if lab[l] in PROPS[shape])
        subs = [("ㄱ",), ("ㄴ",), ("ㄷ",), ("ㄱ", "ㄴ"), ("ㄱ", "ㄷ"), ("ㄴ", "ㄷ"), ("ㄱ", "ㄴ", "ㄷ")]
        if true_set in subs:
            break
    others = [s for s in subs if s != true_set]
    opts = [true_set] + r.sample(others, 4)
    opts.sort(key=lambda t: (len(t), t))
    ch = [", ".join(t) for t in opts]
    return dict(type="mc", prompt="%s의 두 대각선에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % shape,
                box={"title": "보기", "lines": ["%s. %s" % (l, STXT[lab[l]]) for l in "ㄱㄴㄷ"]}, choices=ch, answer=str(opts.index(true_set) + 1),
                why="%s: %s." % (shape, " ".join(STXT[k] for k in ["같", "수직", "반"] if k in PROPS[shape])),
                topic="사각형의 대각선의 성질", level="중")


def tri_shape(k):
    """정삼각형 조각 k개로 만든 도형: (이름, 둘레의 변 수, 그림 꼭짓점들(삼각형 목록))"""
    h = math.sqrt(3) / 2
    up = lambda x, y: [(x, y), (x + 1, y), (x + 0.5, y + h)]
    dn = lambda x, y: [(x + 0.5, y + h), (x + 1.5, y + h), (x + 1, y)]
    if k == 2:
        return "평행사변형", 4, [up(0, 0), dn(0, 0)]
    if k == 3:
        return "사다리꼴", 5, [up(0, 0), dn(0, 0), up(1, 0)]
    if k == 4:
        return "정삼각형", 6, [up(0, 0), dn(0, 0), up(1, 0), up(0.5, h)]
    O = (0.5, h); V = [(0, 0), (1, 0), (1.5, h), (1, 2 * h), (0, 2 * h), (-0.5, h)]
    tris = [[O, V[i], V[(i + 1) % 6]] for i in range(6)]
    return "정육각형", 6, tris


def perim_edges(tris):
    """삼각형들의 바깥 변 수(공유 안 된 변)"""
    key = lambda p: (round(p[0] * 2), round(p[1] / (math.sqrt(3) / 2)))
    cnt = {}
    for t in tris:
        for i in range(3):
            e = frozenset((key(t[i]), key(t[(i + 1) % 3])))
            cnt[e] = cnt.get(e, 0) + 1
    return sum(1 for v in cnt.values() if v == 1)


def q8(r):
    k = r.choice([2, 3, 4, 6]); s = r.randint(3, 12)
    name, e, tris = tri_shape(k)
    assert perim_edges(tris) == e, (k, perim_edges(tris))
    ans = e * s
    xs = [p[0] for t in tris for p in t]; ys = [p[1] for t in tris for p in t]
    sc = 34
    T = lambda p: (12 + (p[0] - min(xs)) * sc, 10 + (max(ys) - p[1]) * sc)
    body = "".join(pg([T(p) for p in t], 1) for t in tris)
    fig = svg(int((max(xs) - min(xs)) * sc + 24), int((max(ys) - min(ys)) * sc + 20), body)
    ch, an = mcx(r, ans, [3 * k * s, (e + 1) * s, (e - 1) * s, 2 * k * s, k * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정삼각형 모양 조각 %d개를 변끼리 꼭 맞게 이어 붙여 그림과 같은 %s을 만들었습니다. 만든 %s의 둘레는 몇 cm입니까?" % (s, k, name, name),
                figure=fig, choices=ch, answer=an, why="둘레는 정삼각형의 변 %d개: %d × %d = %d cm." % (e, e, s, ans), topic="모양 조각으로 만든 다각형", level="중")


def q9(r):
    k = r.randint(2, 8)
    n = k + 3
    d = diag(n)
    ch, an = mcx(r, d, [k * n, k * (k + 3), k * k, n * (n - 1) // 2, d + k], lambda v: "%d개" % v, 1)
    return dict(type="mc", prompt="한 꼭짓점에서 그을 수 있는 대각선이 %d개인 다각형이 있습니다. 이 다각형에 그을 수 있는 대각선은 모두 몇 개입니까?" % k, choices=ch, answer=an,
                why="자기 자신과 이웃한 두 꼭짓점을 빼면 %d개이므로 꼭짓점은 %d개(%s). %d × %d ÷ 2 = %d개." % (k, n, NAME[n], n, k, d), topic="대각선의 수", level="상")


def q10(r):
    n, m = r.sample([3, 4, 5, 6], 2); s = r.randint(3, 10)
    ans = (n + m - 2) * s
    # 그림: 정n각형과 정m각형이 한 변을 공유
    P = (60.0, 70.0); Q = (100.0, 70.0)
    def poly_on(P, Q, k, up):
        pts = [P, Q]; th = math.atan2(Q[1] - P[1], Q[0] - P[0])
        for _ in range(k - 2):
            th += (-1 if up else 1) * 2 * math.pi / k
            last = pts[-1]
            pts.append((last[0] + 40 * math.cos(th), last[1] + 40 * math.sin(th)))
        return pts
    A = poly_on(P, Q, n, True); B = poly_on(Q, P, m, True)
    allp = A + B
    mx, my = min(p[0] for p in allp), min(p[1] for p in allp)
    sh = lambda pts: [(p[0] - mx + 10, p[1] - my + 10) for p in pts]
    W = max(p[0] for p in allp) - mx + 20; H = max(p[1] for p in allp) - my + 20
    fig = svg(int(W), int(H), pg(sh(A)) + pg(sh(B)))
    ch, an = mcx(r, ans, [(n + m) * s, (n + m - 1) * s, (n + m - 4) * s, n * m * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정%s과 정%s을 그림과 같이 한 변끼리 꼭 맞게 이어 붙였습니다. 만든 도형의 둘레는 몇 cm입니까?" % (s, NAME[n], NAME[m]),
                figure=fig, choices=ch, answer=an, why="변 %d + %d개 중 붙인 변 2개를 빼면 %d개: %d × %d = %d cm." % (n, m, n + m - 2, n + m - 2, s, ans),
                topic="정다각형을 이어 붙인 도형", level="상")


def q11(r):
    n = r.choice([5, 6, 7, 8, 9, 10, 11, 12])
    T = n + diag(n)
    assert [m for m in range(3, 30) if m + m * (m - 3) // 2 == T] == [n]
    cands = [m for m in range(4, 13) if m != n]
    opts = sorted([n] + r.sample(cands, 4))
    ch = [NAME[m] for m in opts]
    return dict(type="mc", prompt="어떤 다각형의 변의 수와 대각선의 수를 더하였더니 %d개였습니다. 이 다각형은 어느 것입니까?" % T, choices=ch, answer=str(opts.index(n) + 1),
                why="%s: 변 %d개 + 대각선 %d개 = %d개." % (NAME[n], n, diag(n), T), topic="변과 대각선의 수", level="상")


def q12(r):
    n = r.choice([5, 6, 9, 10, 12])
    a = interior(n)
    want = (180 - a) // 2
    assert (180 - a) % 2 == 0
    c = (70, 62)
    pts = reg(n, c, 50, rot=math.pi / 2)          # 꼭짓점 하나(ㄴ)가 맨 아래
    B = pts[0]; A = pts[1]; C = pts[-1]
    assert abs(B[0] - c[0]) < 1e-9 and B[1] > c[1]
    out = lambda p, d=10: (p[0] + d * (p[0] - c[0]) / 50, p[1] + d * (p[1] - c[1]) / 50)
    body = pg(pts) + ln(A, C)
    body += tx(out(A), "ㄱ") + tx(out(B), "ㄴ") + tx(out(C), "ㄷ")
    fig = svg(140, 128, body)
    ch, an = mcx(r, want, [180 - a, a // 2, 360 // n, a - 90 if a > 90 else want + 20], DEG, 5)
    return dict(type="mc", prompt="정%s에서 이웃한 세 꼭짓점 ㄱ, ㄴ, ㄷ을 잡고 대각선 ㄱㄷ을 그었습니다. 각 ㄴㄱㄷ의 크기는 몇 도입니까?" % NAME[n], figure=fig, choices=ch, answer=an,
                why="정%s의 한 각은 %d°. ㄴㄱ = ㄴㄷ이므로 삼각형 ㄱㄴㄷ은 이등변삼각형: (180 − %d) ÷ 2 = %d°." % (NAME[n], a, a, want),
                topic="정다각형의 각과 대각선", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    n = r.choice([6, 7, 8, 9, 10, 11, 12])
    d = diag(n)
    return dict(type="short", prompt="그을 수 있는 대각선이 모두 %d개인 다각형이 있습니다. 이 다각형의 변은 몇 개입니까?" % d,
                answer=str(n), accept=["%d개" % n, NAME[n]], unit="개", why="%s: %d × %d ÷ 2 = %d. 변은 %d개." % (NAME[n], n, n - 3, d, n),
                topic="대각선의 수", level="중")


def s14(r):
    n = r.choice([5, 6, 8, 9, 10, 12])
    a = interior(n); t = n - 2
    prompt = "정%s의 한 꼭짓점에서 대각선을 모두 그어 삼각형으로 나누는 방법을 이용하여, 정%s의 한 각의 크기를 구하시오. (풀이 과정을 쓰시오.)" % (NAME[n], NAME[n])
    model = "한 꼭짓점에서 대각선 %d개를 그으면 삼각형 %d개로 나누어진다. 모든 각의 크기의 합은 180 × %d = %d°. 정%s은 %d개의 각의 크기가 모두 같으므로 %d ÷ %d = %d°." % (
        n - 3, t, t, t * 180, NAME[n], n, t * 180, n, a)
    return dict(type="essay", prompt=prompt, answer=DEG(a), h=34, model=model,
                keyPoints=["삼각형 %d개" % t, "각의 합 %d°" % (t * 180), "한 각 %d°" % a],
                rubric=[{"text": "삼각형 %d개로 나누어짐을 구함" % t, "points": 3}, {"text": "모든 각의 크기의 합 %d°" % (t * 180), "points": 3},
                        {"text": "한 각 %d°" % a, "points": 2}],
                topic="정다각형의 한 각", level="중상")


def s15(r):
    while True:
        n, m = r.sample([3, 4, 5, 6, 8, 9, 10, 12], 2)
        P = r.choice(range(60, 241, 1))
        if P % n == 0 and P % m == 0 and P // n != P // m:
            break
    a, b = P // n, P // m
    prompt = ("길이가 %d cm인 철사를 남김없이 모두 사용하여 정%s을 1개 만들었습니다. 이 정%s을 다시 펴서, 같은 철사를 남김없이 모두 사용하여 정%s을 1개 만들었습니다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 정%s의 한 변은 몇 cm입니까?\n(2) 정%s의 한 변은 정%s의 한 변보다 몇 cm 더 깁니까?") % (
        P, NAME[n], NAME[n], NAME[m], NAME[n], NAME[n] if a > b else NAME[m], NAME[m] if a > b else NAME[n])
    big, small = max(a, b), min(a, b)
    model = "(1) 정%s은 변이 %d개: %d ÷ %d = %d cm. (2) 정%s의 한 변은 %d ÷ %d = %d cm. 차: %d − %d = %d cm." % (NAME[n], n, P, n, a, NAME[m], P, m, b, big, small, big - small)
    return dict(type="essay", prompt=prompt, answer="(1) %d cm (2) %d cm" % (a, big - small), h=36, model=model,
                keyPoints=["(1) %d cm" % a, "정%s의 한 변 %d cm" % (NAME[m], b), "(2) %d cm" % (big - small)],
                rubric=[{"text": "둘레를 변의 수(%d개)로 나누는 식을 세움" % n, "points": 2}, {"text": "(1) %d cm" % a, "points": 3},
                        {"text": "정%s의 한 변 %d cm를 구함" % (NAME[m], b), "points": 3}, {"text": "(2) %d cm" % (big - small), "points": 2}],
                topic="정다각형의 둘레와 한 변", level="상")


def s16(r):
    n = r.choice([5, 6, 8, 9, 10, 12])
    d = diag(n); a = interior(n)
    assert [m for m in range(3, 40) if m * (m - 3) // 2 == d] == [n]
    prompt = ("변의 길이가 모두 같고 각의 크기가 모두 같은 어떤 다각형에 그을 수 있는 대각선이 모두 %d개입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 이 다각형의 이름을 쓰시오.\n(2) 이 다각형의 한 각의 크기는 몇 도입니까?") % d
    model = ("(1) 꼭짓점이 □개이면 대각선은 □ × (□ − 3) ÷ 2개. %d × 2 = %d = %d × %d이므로 □ = %d, 변과 각의 크기가 모두 같으므로 정%s. "
             "(2) 한 꼭짓점에서 대각선을 그으면 삼각형 %d개: 각의 합 180 × %d = %d°, 한 각 %d ÷ %d = %d°.") % (
        d, 2 * d, n, n - 3, n, NAME[n], n - 2, n - 2, (n - 2) * 180, (n - 2) * 180, n, a)
    return dict(type="essay", prompt=prompt, answer="(1) 정%s (2) %s" % (NAME[n], DEG(a)), h=46, model=model,
                keyPoints=["□ × (□ − 3) ÷ 2 = %d" % d, "(1) 정%s" % NAME[n], "삼각형 %d개, 합 %d°" % (n - 2, (n - 2) * 180), "(2) %s" % DEG(a)],
                rubric=[{"text": "대각선 수를 구하는 방법(꼭짓점 수 × (꼭짓점 수 − 3) ÷ 2)으로 식을 세움", "points": 3},
                        {"text": "(1) 정%s (정다각형임을 밝혀야 함)" % NAME[n], "points": 4},
                        {"text": "삼각형 %d개로 나누어 각의 합 %d°를 구함" % (n - 2, (n - 2) * 180), "points": 4}, {"text": "(2) %s" % DEG(a), "points": 3}],
                topic="대각선의 수와 정다각형의 각", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
