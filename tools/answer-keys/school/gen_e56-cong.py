#!/usr/bin/env python3
"""초5-07 합동과 대칭 — ③ 응용·심화 학교 시험형 20회 (출제팀 3). 그림은 모두 문제의 수치로 좌표를 계산해 그린다."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t3_e5util import *

META = dict(unit="e56-cong", tag="초5-07", title="합동과 대칭", grade="초5")
DEG = math.pi / 180


# ------------------------------------------------------------------ 기하 도구
def tri_from_sides(a, b, c):
    """ㄱㄴ = a, ㄴㄷ = b, ㄷㄱ = c 인 삼각형 꼭짓점 [ㄱ, ㄴ, ㄷ] (수학 좌표)"""
    x = (a * a - c * c + b * b) / (2 * b)
    y = math.sqrt(a * a - x * x)
    return [(x, y), (0.0, 0.0), (float(b), 0.0)]


def tri_from_angles(A, B, base=10.0):
    """각 ㄱ = A, 각 ㄴ = B, ㄴㄷ = base"""
    C = 180 - A - B
    a = base * math.sin(C * DEG) / math.sin(A * DEG)      # ㄱㄴ (각 ㄷ의 대변)
    return [(a * math.cos(B * DEG), a * math.sin(B * DEG)), (0.0, 0.0), (base, 0.0)]


def poly_from_angles(angs, r):
    """내각 angs[0..3] (합 360)인 볼록 사각형. 꼭짓점 V0..V3 (반시계)"""
    assert sum(angs) == 360
    for _ in range(2000):
        dirs, d = [], 0.0
        for i in range(4):
            dirs.append(d)
            d += 180 - angs[(i + 1) % 4]
        l1, l2 = r.uniform(5, 10), r.uniform(5, 10)
        u = [(math.cos(t * DEG), math.sin(t * DEG)) for t in dirs]
        # l1 u0 + l2 u1 + l3 u2 + l4 u3 = 0 → l3, l4
        bx, by = -(l1 * u[0][0] + l2 * u[1][0]), -(l1 * u[0][1] + l2 * u[1][1])
        det = u[2][0] * u[3][1] - u[3][0] * u[2][1]
        if abs(det) < 1e-9:
            continue
        l3 = (bx * u[3][1] - u[3][0] * by) / det
        l4 = (u[2][0] * by - bx * u[2][1]) / det
        if 4 < l3 < 12 and 4 < l4 < 12:
            pts, p = [], (0.0, 0.0)
            for i, l in enumerate([l1, l2, l3, l4]):
                pts.append(p)
                p = (p[0] + l * u[i][0], p[1] + l * u[i][1])
            assert abs(p[0]) < 1e-6 and abs(p[1]) < 1e-6
            for i in range(4):                      # 내각 검산
                a, b, c = pts[i - 1], pts[i], pts[(i + 1) % 4]
                v1 = (a[0] - b[0], a[1] - b[1]); v2 = (c[0] - b[0], c[1] - b[1])
                ang = math.degrees(math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / math.hypot(*v1) / math.hypot(*v2)))
                assert abs(ang - angs[i]) < 1e-6, (ang, angs)
            return pts
    raise RuntimeError("사각형을 못 만듦")


def transform(pts, rot, flip):
    out = []
    for x, y in pts:
        if flip:
            x = -x
        c, s = math.cos(rot * DEG), math.sin(rot * DEG)
        out.append((x * c - y * s, x * s + y * c))
    return out


def side_by_side(P, Q, gap=3.0):
    """P 오른쪽에 Q 를 놓는다"""
    pmx = max(x for x, _ in P); qmn = min(x for x, _ in Q)
    pcy = (max(y for _, y in P) + min(y for _, y in P)) / 2; qcy = (max(y for _, y in Q) + min(y for _, y in Q)) / 2
    return [(x - qmn + pmx + gap, y - qcy + pcy) for x, y in Q]


def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def inward(p, c, d=15):
    vx, vy = c[0] - p[0], c[1] - p[1]
    n = math.hypot(vx, vy) or 1
    return p[0] + vx / n * d, p[1] + vy / n * d + 4


def draw_polys(groups, W=200, H=80, pad=16):
    """groups: [(점들(수학), 이름들, {변 번호: 글}, {꼭짓점 번호: 각 글}, closed)] → svg"""
    allp = [p for g in groups for p in g[0]]
    sp = fit(allp, W, H, pad)
    body, k = [], 0
    for pts, names, sides, angs, closed in groups:
        s = sp[k:k + len(pts)]; k += len(pts)
        c = cen(s)
        body.append(poly(s, closed))
        for i, nm in enumerate(names):
            if nm:
                x, y = out_label(s[i], c, 10)
                body.append(txt(x, y, nm))
        for i, t in sides.items():
            body.append(side_text(s[i], s[(i + 1) % len(s)], c, t))
        for i, t in angs.items():
            x, y = inward(s[i], c, 17)
            body.append(txt(x, y, t, size=10))
    return svg(W, H, "".join(body))


def kite_pts(w, h1, h2):
    """ㄱ(위) ㄴ(왼) ㄷ(아래) ㄹ(오른)"""
    return [(0.0, h1), (-w, 0.0), (0.0, -h2), (w, 0.0)]


def side_text(a, b, c, t, d=5):
    """변 ab 바깥쪽(중심 c 반대)에 길이 글자 — 방향에 따라 왼/오른쪽 정렬해 선과 안 겹치게"""
    mx_, my_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    nx, ny = -(b[1] - a[1]), b[0] - a[0]
    n = math.hypot(nx, ny) or 1
    nx, ny = nx / n, ny / n
    if (mx_ - c[0]) * nx + (my_ - c[1]) * ny < 0:
        nx, ny = -nx, -ny
    x, y = mx_ + nx * d, my_ + ny * d
    anc = "start" if nx > 0.35 else "end" if nx < -0.35 else "middle"
    y += 11 if ny > 0.35 else (-2 if ny < -0.35 else 4)
    return txt(x, y, t, anchor=anc, size=10)


def dashed(a, b):
    return line(a, b, ' stroke-dasharray="4 3"')


# ------------------------------------------------------------------ 문항
CONG_T = ["반지름이 같은 두 원", "둘레가 같은 두 정사각형", "한 변의 길이가 같은 두 정삼각형", "넓이가 같은 두 정사각형", "세 변의 길이가 각각 같은 두 삼각형"]
CONG_F = ["넓이가 같은 두 직사각형", "둘레가 같은 두 직사각형", "세 각의 크기가 각각 같은 두 삼각형", "넓이가 같은 두 삼각형",
          "한 변의 길이가 같은 두 마름모", "둘레가 같은 두 삼각형", "둘레가 같은 두 이등변삼각형"]


def q1(r):
    if r.random() < 0.5:
        ans = r.choice(CONG_T); wrong = r.sample(CONG_F, 4); ask = "두 도형이 항상 합동인 것은?"
    else:
        ans = r.choice(CONG_F); wrong = r.sample(CONG_T, 4); ask = "두 도형이 항상 합동이라고 할 수 없는 것은?"
    ch, an = shuffled(r, ans, wrong)
    return dict(type="mc", prompt="다음 중 " + ask, choices=ch, answer=an,
                why="모양과 크기가 같아야 합동이다. 정사각형·정삼각형·원은 한 길이가 같으면 합동이지만, 넓이나 둘레만 같은 직사각형·삼각형은 모양이 다를 수 있다.",
                topic="합동인 도형", level="하")


BOTH, LINE, POINT, NONE = list("HIOX"), list("AMTUVWY"), list("NSZ"), list("FGJLPR")


def q2(r):
    kind = r.choice(["both", "point", "notline"])
    if kind == "both":
        ans = r.choice(BOTH); wrong = r.sample(LINE, 2) + r.sample(POINT, 1) + r.sample(NONE, 1)
        ask = "선대칭도형이면서 점대칭도형인 것은?"
    elif kind == "point":
        ans = r.choice(POINT + BOTH); wrong = r.sample(LINE, 3) + r.sample(NONE, 1)
        ask = "점대칭도형인 것은?"
    else:
        ans = r.choice(POINT + NONE); wrong = r.sample(LINE + BOTH, 4)
        ask = "선대칭도형이 아닌 것은?"
    ch, an = shuffled(r, ans, wrong)
    return dict(type="mc", prompt="다음 알파벳 중에서 " + ask, choices=ch, answer=an,
                why="선대칭: 접어서 완전히 겹치는 직선이 있다. 점대칭: 한 점을 중심으로 180° 돌렸을 때 겹친다. 조건에 맞는 것은 %s뿐이다." % ans,
                topic="선대칭도형과 점대칭도형", level="하")


AXES = {"정삼각형": 3, "정사각형": 4, "정오각형": 5, "정육각형": 6, "정팔각형": 8, "정사각형이 아닌 직사각형": 2,
        "정사각형이 아닌 마름모": 2, "정삼각형이 아닌 이등변삼각형": 1}
PSYM = {"정삼각형": 0, "정사각형": 1, "정오각형": 0, "정육각형": 1, "정팔각형": 1, "정사각형이 아닌 직사각형": 1,
        "정사각형이 아닌 마름모": 1, "정삼각형이 아닌 이등변삼각형": 0, "직사각형이 아닌 평행사변형": 1}


def q3(r):
    while True:
        names = r.sample(list(AXES), 5)
        vals = [AXES[n] for n in names]
        kind = r.choice(["많은", "적은"])
        t = max(vals) if kind == "많은" else min(vals)
        if vals.count(t) == 1:
            break
    ans = names[vals.index(t)]
    ch, an = shuffled(r, ans, [n for n in names if n != ans])
    return dict(type="mc", prompt="다음 중 대칭축의 개수가 가장 %s 도형은?" % kind, choices=ch, answer=an,
                why=", ".join("%s %d개" % (n, AXES[n]) for n in names) + ".", topic="대칭축", level="하")


def scalene(r, lo=4, hi=14):
    while True:
        a, b, c = r.sample(range(lo, hi), 3)
        if a + b > c + 1 and b + c > a + 1 and a + c > b + 1:
            x = (a * a - c * c + b * b) / (2 * b)
            if a * a - x * x > (0.35 * b) ** 2:
                return a, b, c


NAME1, NAME2 = ["ㄱ", "ㄴ", "ㄷ"], ["ㄹ", "ㅁ", "ㅂ"]
SIDE1 = ["변 ㄱㄴ", "변 ㄴㄷ", "변 ㄷㄱ"]
SIDE2 = ["변 ㄹㅁ", "변 ㅁㅂ", "변 ㅂㄹ"]


def two_tris(r, P, sides1, angs1=None, sides2=None, angs2=None, W=210, H=78):
    Q = transform(P, r.choice([90, 150, 180, 210, 270, 30]), r.random() < 0.5)
    Q = side_by_side(P, Q, gap=0.8 * max(x for x, _ in P))
    return draw_polys([(P, NAME1, sides1, angs1 or {}, True), (Q, NAME2, sides2 or {}, angs2 or {}, True)], W, H)


def q4(r):
    a, b, c = scalene(r)
    P = tri_from_sides(a, b, c)
    L = [a, b, c]
    k = r.randrange(3)
    ans = L[k]
    fig = two_tris(r, P, {0: "%d cm" % a, 1: "%d cm" % b, 2: "%d cm" % c})
    ch, an = mc(r, ans, [x for x in L if x != ans] + [a + b + c - ans, ans + 1], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="삼각형 ㄱㄴㄷ과 삼각형 ㄹㅁㅂ은 서로 합동입니다. %s의 길이는?" % SIDE2[k], figure=fig, choices=ch, answer=an,
                why="%s의 대응변은 %s이므로 %d cm." % (SIDE2[k], SIDE1[k], ans), topic="합동인 도형의 성질(대응변)", level="하")


Q1N, Q2N = ["ㄱ", "ㄴ", "ㄷ", "ㄹ"], ["ㅁ", "ㅂ", "ㅅ", "ㅇ"]


def quad_angles(r):
    while True:
        A, B, C = r.randrange(55, 130, 5), r.randrange(55, 130, 5), r.randrange(55, 130, 5)
        D = 360 - A - B - C
        if 55 <= D <= 135 and len({A, B, C, D}) == 4:
            return [A, B, C, D]


def q5(r):
    angs = quad_angles(r)
    P = poly_from_angles(angs, r)
    ask = r.randrange(4)
    shown = [i for i in range(4) if i != ask]
    on2 = r.choice(shown)                           # 하나는 둘째 사각형에 표시
    Q = side_by_side(P, transform(P, r.choice([90, 180, 270, 60, 120]), r.random() < 0.5), gap=4.0)
    fig = draw_polys([(P, Q1N, {}, {i: "%d°" % angs[i] for i in shown if i != on2}, True),
                      (Q, Q2N, {}, {on2: "%d°" % angs[on2]}, True)], 230, 92)
    ans = angs[ask]
    ch, an = mc(r, ans, [180 - ans, 360 - sum(angs[i] for i in shown if i != on2), ans + 10, ans - 10, 90], fmt=lambda v: "%d°" % v, lo=0)
    given = ", ".join("각 %s은 %d°" % (Q1N[i], angs[i]) for i in shown if i != on2) + ", 각 %s은 %d°" % (Q2N[on2], angs[on2])
    return dict(type="mc", prompt="사각형 ㄱㄴㄷㄹ과 사각형 ㅁㅂㅅㅇ은 서로 합동입니다. %s일 때, 각 %s의 크기는?" % (given, Q2N[ask]), figure=fig, choices=ch, answer=an,
                why="각 %s의 대응각은 각 %s이다. 각 %s = 각 %s = %d°이므로 각 %s = 360° − %d° − %d° − %d° = %d°." % (
                    Q2N[ask], Q1N[ask], Q2N[on2], Q1N[on2], angs[on2], Q1N[ask], *[angs[i] for i in shown], ans),
                topic="합동인 도형의 성질(대응각)", level="중")


def kite_dims(r, a, b):
    w = min(a, b) * r.uniform(0.45, 0.7)
    return w, math.sqrt(a * a - w * w), math.sqrt(b * b - w * w)


def kite_fig(r, a, b, sl, W=130, H=96):
    w, h1, h2 = kite_dims(r, a, b)
    P = kite_pts(w, h1, h2)
    s = fit(P + [(0, h1 + 1.2), (0, -h2 - 1.2)], W, H, 18)
    ax = (s[4], s[5])
    s = s[:4]
    c = cen(s)
    body = [poly(s), dashed(*ax)]
    for i, nm in enumerate(["ㄱ", "ㄴ", "ㄷ", "ㄹ"]):
        x, y = out_label(s[i], c, 10)
        if i in (0, 2):
            x += 9
        body.append(txt(x, y, nm))
    for i, t in sl.items():
        body.append(side_text(s[i], s[(i + 1) % 4], c, t))
    return svg(W, H, "".join(body))


def q6(r):
    while True:
        a, b = r.randint(4, 15), r.randint(4, 15)
        if a != b and abs(a - b) <= 7:
            break
    fig = kite_fig(r, a, b, {0: "%d cm" % a, 1: "%d cm" % b})
    ans = 2 * (a + b)
    ch, an = mc(r, ans, [a + b, 2 * a + b, a + 2 * b, 4 * max(a, b), 4 * min(a, b)], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="사각형 ㄱㄴㄷㄹ은 직선 ㄱㄷ을 대칭축으로 하는 선대칭도형입니다. 변 ㄱㄴ이 %d cm, 변 ㄴㄷ이 %d cm일 때, 이 도형의 둘레는?" % (a, b),
                figure=fig, choices=ch, answer=an,
                why="대응변의 길이가 같으므로 변 ㄱㄹ = %d cm, 변 ㄷㄹ = %d cm. 둘레 (%d + %d) × 2 = %d cm." % (a, b, a, b, ans), topic="선대칭도형의 성질", level="중")


def para(p, h, t):
    """점대칭 사각형(평행사변형): ㄱ=u, ㄴ=v, ㄷ=-u, ㄹ=-v, |u| = p, |v| = h, u와 v 사이 각 t"""
    u = (p * math.cos(150 * DEG), p * math.sin(150 * DEG))
    v = (h * math.cos((150 + t) * DEG), h * math.sin((150 + t) * DEG))
    return [u, v, (-u[0], -u[1]), (-v[0], -v[1])]


def q7(r):
    while True:
        p, h = r.randint(3, 12), r.randint(3, 12)
        if p != h:
            break
    P = para(p, h, r.choice([60, 70, 80, 100, 110]))
    s = fit(P + [(0, 0)], 150, 84, 16)
    O = s[4]; s = s[:4]
    c = O
    body = [poly(s), line(s[0], s[2]), line(s[1], s[3])]
    for i, nm in enumerate(["ㄱ", "ㄴ", "ㄷ", "ㄹ"]):
        x, y = out_label(s[i], c, 10)
        body.append(txt(x, y, nm))
    body.append('<circle cx="%.1f" cy="%.1f" r="2" fill="#000"/>' % O)
    body.append(txt(O[0] + 10, O[1] + 4, "ㅇ"))
    fig = svg(150, 84, "".join(body))
    ans = 2 * p + h
    ch, an = mc(r, ans, [p + h, 2 * p + 2 * h, p + 2 * h if p + 2 * h != ans else ans + 1, 2 * (p + h) + 1], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="사각형 ㄱㄴㄷㄹ은 점 ㅇ을 대칭의 중심으로 하는 점대칭도형입니다. 선분 ㄱㅇ이 %d cm, 선분 ㄴㄹ이 %d cm일 때, 선분 ㄱㄷ과 선분 ㄴㅇ의 길이의 합은?" % (p, 2 * h),
                figure=fig, choices=ch, answer=an,
                why="대응점을 이은 선분은 대칭의 중심에 의해 똑같이 둘로 나뉜다. ㄱㄷ = %d × 2 = %d, ㄴㅇ = %d ÷ 2 = %d → %d cm." % (p, 2 * p, 2 * h, h, ans),
                topic="점대칭도형의 성질", level="중")


SYM_T = ["선대칭도형에서 대응점끼리 이은 선분은 대칭축과 수직으로 만난다.", "점대칭도형에서 대칭의 중심은 1개뿐이다.", "서로 합동인 두 도형은 넓이가 같다.",
         "선대칭도형에서 대응각의 크기는 서로 같다.", "원은 선대칭도형이면서 점대칭도형이다.", "점대칭도형에서 대응변의 길이는 서로 같다."]
SYM_F = ["넓이가 같은 두 도형은 항상 합동이다.", "선대칭도형은 모두 점대칭도형이다.", "정삼각형은 점대칭도형이다.", "점대칭도형의 대칭의 중심은 여러 개일 수 있다.",
         "평행사변형은 모두 선대칭도형이다.", "선대칭도형의 대칭축은 항상 1개이다."]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q8(r):
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    tp, fp = r.sample(SYM_T, 3), r.sample(SYM_F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="합동과 대칭에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="옳은 것: %s. (거짓인 문장은 반례: 정삼각형·연 모양 등)" % key, topic="합동과 대칭의 성질", level="중")


def q9(r):
    x = r.randrange(50, 131, 5)
    while x == 90:
        x = r.randrange(50, 131, 5)
    # 평행사변형 ㄱㄴㄷㄹ: 각 ㄴ = x
    b, a = r.uniform(7, 10), r.uniform(4, 6)
    N = (0.0, 0.0); D = (b, 0.0); G = (a * math.cos(x * DEG), a * math.sin(x * DEG)); R = (G[0] + b, G[1])
    P = [G, N, D, R]
    fig = draw_polys([(P, ["ㄱ", "ㄴ", "ㄷ", "ㄹ"], {}, {1: "%d°" % x}, True)], 170, 70)
    kind = r.choice(["ㄴㄱㄹ", "ㄱㄹㄷ", "ㄴㄷㄹ"])
    ans = x if kind == "ㄱㄹㄷ" else 180 - x
    ch, an = mc(r, ans, [180 - ans, 360 - x, ans + 10, ans - 10, 90], fmt=lambda v: "%d°" % v, lo=0)
    # 그림 검산: 실제 각
    def ang(p, q, s):
        v1 = (p[0] - q[0], p[1] - q[1]); v2 = (s[0] - q[0], s[1] - q[1])
        return math.degrees(math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / math.hypot(*v1) / math.hypot(*v2)))
    real = {"ㄴㄱㄹ": ang(N, G, R), "ㄱㄹㄷ": ang(G, R, D), "ㄴㄷㄹ": ang(N, D, R)}[kind]
    assert abs(real - ans) < 1e-6
    return dict(type="mc", prompt="사각형 ㄱㄴㄷㄹ은 점대칭도형입니다. 각 ㄱㄴㄷ이 %d°일 때, 각 %s의 크기는?" % (x, kind), figure=fig, choices=ch, answer=an,
                why="대응각: 각 ㄱ = 각 ㄷ, 각 ㄴ = 각 ㄹ = %d°. 네 각의 합 360°이므로 각 ㄱ = 각 ㄷ = (360° − %d° × 2) ÷ 2 = %d°. 각 %s = %d°." % (x, x, 180 - x, kind, ans),
                topic="점대칭도형의 성질(대응각)", level="상")


def q10(r):
    a, b, c = scalene(r)
    P = tri_from_sides(a, b, c)
    L = [a, b, c]
    i, j = r.sample(range(3), 2)                    # 첫 삼각형 변 i, 둘째 삼각형 변 j 를 보여 줌
    k = 3 - i - j
    per = a + b + c
    fig = two_tris(r, P, {i: "%d cm" % L[i]}, sides2={j: "%d cm" % L[j]})
    ans = L[k]
    ch, an = mc(r, ans, [per - L[i], per - L[j], L[i], L[j], ans + 2], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="삼각형 ㄱㄴㄷ과 삼각형 ㄹㅁㅂ은 서로 합동이고, 삼각형 ㄹㅁㅂ의 둘레는 %d cm입니다. %s이 %d cm, %s이 %d cm일 때, %s의 길이는?" % (
        per, SIDE1[i], L[i], SIDE2[j], L[j], SIDE1[k]), figure=fig, choices=ch, answer=an,
                why="%s의 대응변 %s도 %d cm. 두 삼각형의 둘레가 같으므로 %s = %d − %d − %d = %d cm." % (SIDE2[j], SIDE1[j], L[j], SIDE1[k], per, L[i], L[j], ans),
                topic="합동인 도형의 성질(대응변)", level="상")


def q11(r):
    """직선을 대칭축으로 하는 선대칭도형의 반쪽 → 완성한 도형의 둘레"""
    while True:
        w1, w2 = r.randint(2, 6), r.randint(4, 10)
        H, h2 = r.randint(6, 12), r.randint(2, 6)
        if w2 > w1 + 1 and H > h2 + 1:
            break
    pts = [(0, H), (w1, H), (w1, h2), (w2, h2), (w2, 0), (0, 0)]
    segs = [w1, H - h2, w2 - w1, h2, w2]
    half = sum(segs)
    ans = 2 * half
    s = fit([(x, y) for x, y in pts] + [(-w2 * 0.6, 0), (0, H + 1.5), (0, -1.5)], 200, 100, 14)
    ax = (s[7], s[8])
    hs = s[:6]
    body = [poly(hs[:6], closed=False), dashed(*ax)]
    mid = lambda i: ((hs[i][0] + hs[i + 1][0]) / 2, (hs[i][1] + hs[i + 1][1]) / 2)
    pos = [(0, -4, "middle"), (4, 4, "start"), (0, 12, "middle"), (4, 4, "start"), (0, 12, "middle")]   # 위·오른쪽·아래·오른쪽·아래
    for i, t in enumerate(segs):
        m = mid(i)
        dx, dy, anc = pos[i]
        body.append(txt(m[0] + dx, m[1] + dy, "%d cm" % t, anchor=anc, size=10))
    body.append(txt(ax[0][0] - 8, ax[0][1] + 8, "ㄱ")); body.append(txt(ax[1][0] - 8, ax[1][1], "ㄴ"))
    fig = svg(200, 100, "".join(body))
    ch, an = mc(r, ans, [half, ans + H, 2 * half - w1, half + H, ans - w2], fmt=lambda v: "%d cm" % v, lo=0)
    return dict(type="mc", prompt="직선 ㄱㄴ을 대칭축으로 하는 선대칭도형의 일부분입니다. 선대칭도형을 완성했을 때, 완성한 도형의 둘레는? (단, 모든 각은 직각입니다.)",
                figure=fig, choices=ch, answer=an,
                why="반쪽 둘레(대칭축 위 부분 제외) %s = %d cm. 반대쪽에 똑같은 길이가 있으므로 %d × 2 = %d cm." % (" + ".join(map(str, segs)), half, half, ans),
                topic="선대칭도형 완성하기", level="상")


def q12(r):
    while True:
        names = r.sample(list(PSYM), 5)
        both = [n for n in names if PSYM[n] and AXES.get(n, 0) > 0]
        if 1 <= len(both) <= 3:
            break
    ans = sum(AXES[n] for n in both)
    allax = sum(AXES.get(n, 0) for n in names)
    lineonly = sum(AXES.get(n, 0) for n in names if not PSYM[n])
    ch, an = mc(r, ans, [allax, lineonly, len(both), ans + 2, ans - 1], lo=0)
    lab = "ㄱㄴㄷㄹㅁ"
    return dict(type="mc", prompt="<보기>의 도형 중에서 선대칭도형이면서 점대칭도형인 것을 모두 찾아 각각의 대칭축의 개수를 더하면?",
                box={"title": "보기", "lines": ["   ".join("%s. %s" % (lab[i], names[i]) for i in range(0, 2)),
                                                 "   ".join("%s. %s" % (lab[i], names[i]) for i in range(2, 4)), "%s. %s" % (lab[4], names[4])]},
                choices=ch, answer=an,
                why="선대칭이면서 점대칭인 것: %s → 대칭축 %s = %d개." % (", ".join(both), " + ".join(str(AXES[n]) for n in both), ans),
                topic="선대칭도형과 점대칭도형", level="상")


def s13(r):
    while True:
        A, B = r.randrange(35, 100, 5), r.randrange(35, 100, 5)
        C = 180 - A - B
        if C >= 30 and len({A, B, C}) == 3:
            break
    return dict(type="short", prompt="삼각형 ㄱㄴㄷ과 삼각형 ㄹㅁㅂ은 서로 합동입니다. 각 ㄱ이 %d°, 각 ㅁ이 %d°일 때, 각 ㅂ의 크기는 몇 도인지 구하시오." % (A, B),
                answer="%d°" % C, accept=[str(C), "%d°" % C, "%d도" % C], unit="°",
                why="각 ㄹ = 각 ㄱ = %d°, 삼각형 세 각의 합 180°이므로 각 ㅂ = 180° − %d° − %d° = %d°." % (A, A, B, C), topic="합동인 도형의 성질(대응각)", level="중")


def s14(r):
    while True:
        a, b = r.randint(4, 15), r.randint(4, 15)
        if a != b and abs(a - b) <= 7:
            break
    P = 2 * (a + b)
    fig = kite_fig(r, a, b, {0: "%d cm" % a}, 120, 80)
    prompt = "사각형 ㄱㄴㄷㄹ은 직선 ㄱㄷ을 대칭축으로 하는 선대칭도형입니다. 이 도형의 둘레가 %d cm이고 변 ㄱㄴ이 %d cm일 때, 변 ㄴㄷ의 길이는 몇 cm인지 구하시오. (풀이 과정을 쓰시오.)" % (P, a)
    model = "선대칭도형에서 대응변의 길이는 같으므로 변 ㄱㄹ = 변 ㄱㄴ = %d cm, 변 ㄷㄹ = 변 ㄴㄷ. 둘레 %d = %d + %d + (변 ㄴㄷ) × 2이므로 변 ㄴㄷ = (%d − %d) ÷ 2 = %d cm." % (a, P, a, a, P, 2 * a, b)
    return dict(type="essay", prompt=prompt, figure=fig, answer="%d cm" % b, h=38, model=model,
                keyPoints=["대응변 ㄱㄹ = ㄱㄴ, ㄷㄹ = ㄴㄷ", "(%d − %d) ÷ 2" % (P, 2 * a), "%d cm" % b],
                rubric=[{"text": "대응변의 길이가 같음을 이용함 (변 ㄱㄹ = %d cm, 변 ㄷㄹ = 변 ㄴㄷ)" % a, "points": 3},
                        {"text": "식 (%d − %d × 2) ÷ 2 를 세움" % (P, a), "points": 3}, {"text": "답 %d cm" % b, "points": 2}],
                topic="선대칭도형의 성질", level="중상")


HEX = ["ㄱ", "ㄴ", "ㄷ", "ㄹ", "ㅁ", "ㅂ"]


def s15(r):
    while True:
        a, b, c = r.randint(3, 10), r.randint(3, 10), r.randint(3, 10)
        t1, t2, t3 = 0, r.randrange(40, 90, 5), 0
        t3 = t2 + r.randrange(40, 90, 5)
        if t3 < 165 and len({a, b, c}) == 3:
            break
    rot = r.choice([0, 15, 30, -15])
    dirs = [t1, t2, t3, t1 + 180, t2 + 180, t3 + 180]
    Ls = [a, b, c, a, b, c]
    pts, p = [], (0.0, 0.0)
    for d, l in zip(dirs, Ls):
        pts.append(p)
        p = (p[0] + l * math.cos((d + rot) * DEG), p[1] + l * math.sin((d + rot) * DEG))
    assert abs(p[0]) < 1e-6 and abs(p[1]) < 1e-6
    angB = 180 - (t2 - t1)
    # 점대칭 검산: 중심에 대해 ㄱ↔ㄹ, ㄴ↔ㅁ, ㄷ↔ㅂ
    O = cen(pts)
    for i in range(3):
        assert abs(pts[i][0] + pts[i + 3][0] - 2 * O[0]) < 1e-6 and abs(pts[i][1] + pts[i + 3][1] - 2 * O[1]) < 1e-6
    s = fit(pts + [O], 160, 96, 16)
    So = s[6]; s = s[:6]
    body = [poly(s)]
    for i, nm in enumerate(HEX):
        x, y = out_label(s[i], So, 10)
        body.append(txt(x, y, nm))
    for i, t in {0: "%d cm" % a, 1: "%d cm" % b, 2: "%d cm" % c}.items():
        body.append(side_text(s[i], s[(i + 1) % 6], So, t))
    x, y = inward(s[1], So, 18)
    body.append(txt(x, y, "%d°" % angB, size=10))
    body.append('<circle cx="%.1f" cy="%.1f" r="2" fill="#000"/>' % So)
    body.append(txt(So[0] + 9, So[1] + 4, "ㅇ"))
    fig = svg(160, 96, "".join(body))
    per = 2 * (a + b + c)
    prompt = ("육각형 ㄱㄴㄷㄹㅁㅂ은 점 ㅇ을 대칭의 중심으로 하는 점대칭도형입니다. 변 ㄱㄴ은 %d cm, 변 ㄴㄷ은 %d cm, 변 ㄷㄹ은 %d cm이고 각 ㄱㄴㄷ은 %d°입니다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 변 ㅁㅂ의 길이와 각 ㄹㅁㅂ의 크기를 구하시오.\n(2) 육각형 ㄱㄴㄷㄹㅁㅂ의 둘레를 구하시오.") % (a, b, c, angB)
    model = ("(1) 점대칭도형에서 대응변의 길이와 대응각의 크기는 같다. 변 ㅁㅂ의 대응변은 변 ㄴㄷ이므로 %d cm, 각 ㄹㅁㅂ의 대응각은 각 ㄱㄴㄷ이므로 %d°. "
             "(2) 변 ㄹㅁ = 변 ㄱㄴ = %d cm, 변 ㅂㄱ = 변 ㄷㄹ = %d cm이므로 둘레는 (%d + %d + %d) × 2 = %d cm.") % (b, angB, a, c, a, b, c, per)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d cm, %d° (2) %d cm" % (b, angB, per), h=52, model=model,
                keyPoints=["변 ㅁㅂ = 변 ㄴㄷ = %d cm" % b, "각 ㄹㅁㅂ = 각 ㄱㄴㄷ = %d°" % angB, "둘레 %d cm" % per],
                rubric=[{"text": "(1) 변 ㅁㅂ %d cm (대응변 ㄴㄷ)" % b, "points": 3}, {"text": "(1) 각 ㄹㅁㅂ %d° (대응각 ㄱㄴㄷ)" % angB, "points": 3},
                        {"text": "둘레를 (%d + %d + %d) × 2 로 세움" % (a, b, c), "points": 2}, {"text": "(2) %d cm" % per, "points": 2}],
                topic="점대칭도형의 성질", level="상")


def s16(r):
    while True:
        A = r.randrange(40, 121, 10)
        B = r.randrange(50, 131, 5)
        C = 360 - A - 2 * B
        if not (30 <= C <= 160 and B - A / 2 < 88 and B > A / 2 + 5):
            continue
        hh1 = 1 / math.tan(A / 2 * DEG); hh2 = math.tan((B - (90 - A / 2)) * DEG)
        if hh1 / (hh1 + hh2) >= 0.28 and hh2 / (hh1 + hh2) >= 0.28:
            break
    # 연 모양 좌표: ㄱ(0,h1) ㄴ(-w,0) ㄷ(0,-h2) ㄹ(w,0)
    w = 5.0
    h1 = w / math.tan(A / 2 * DEG)
    h2 = w * math.tan((B - (90 - A / 2)) * DEG) if B > 90 - A / 2 else None
    # 각 ㄴ = (90 − A/2) + atan(h2 / w) → h2 = w tan(B − (90 − A/2))
    assert h2 is not None and h2 > 0
    P = kite_pts(w, h1, h2)
    def ang(p, q, s):
        v1 = (p[0] - q[0], p[1] - q[1]); v2 = (s[0] - q[0], s[1] - q[1])
        return math.degrees(math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / math.hypot(*v1) / math.hypot(*v2)))
    assert abs(ang(P[1], P[0], P[3]) - A) < 1e-6 and abs(ang(P[0], P[1], P[2]) - B) < 1e-6 and abs(ang(P[1], P[2], P[3]) - C) < 1e-6
    s = fit(P + [(0, h1 + 1.0), (0, -h2 - 1.0)], 140, 104, 14)
    ax = (s[4], s[5]); s = s[:4]
    c = cen(s)
    body = [poly(s), dashed(*ax)]
    for i, nm in enumerate(["ㄱ", "ㄴ", "ㄷ", "ㄹ"]):
        x, y = out_label(s[i], c, 10)
        if i in (0, 2):
            x += 9
        body.append(txt(x, y, nm))
    body.append(txt(s[0][0], s[0][1] + 19, "%d°" % A, size=10))
    body.append(txt(s[1][0] + 11, s[1][1] + 14, "%d°" % B, anchor="start", size=10))
    fig = svg(140, 104, "".join(body))
    half = A // 2
    prompt = ("사각형 ㄱㄴㄷㄹ은 직선 ㄱㄷ을 대칭축으로 하는 선대칭도형입니다. 각 ㄴㄱㄹ은 %d°, 각 ㄱㄴㄷ은 %d°입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 각 ㄴㄱㄷ과 각 ㄱㄹㄷ의 크기를 각각 구하시오.\n(2) 각 ㄴㄷㄹ의 크기를 구하시오.") % (A, B)
    model = ("(1) 대칭축은 대응각을 똑같이 둘로 나누므로 각 ㄴㄱㄷ = %d° ÷ 2 = %d°. 각 ㄱㄹㄷ은 각 ㄱㄴㄷ의 대응각이므로 %d°. "
             "(2) 사각형의 네 각의 합은 360°이므로 각 ㄴㄷㄹ = 360° − %d° − %d° − %d° = %d°.") % (A, half, B, A, B, B, C)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) 각 ㄴㄱㄷ %d°, 각 ㄱㄹㄷ %d° (2) %d°" % (half, B, C), h=56, model=model,
                keyPoints=["각 ㄴㄱㄷ = %d°" % half, "각 ㄱㄹㄷ = %d° (대응각)" % B, "360° − %d° − %d° − %d°" % (A, B, B), "%d°" % C],
                rubric=[{"text": "(1) 각 ㄴㄱㄷ %d° (대칭축이 각을 이등분)" % half, "points": 3}, {"text": "(1) 각 ㄱㄹㄷ %d° (대응각)" % B, "points": 3},
                        {"text": "네 각의 합 360°를 이용한 식 360° − %d° − %d° − %d° 을 세움" % (A, B, B), "points": 4}, {"text": "(2) %d°" % C, "points": 4}],
                topic="선대칭도형의 성질(대응각)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
