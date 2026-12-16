#!/usr/bin/env python3
"""초5-07 합동과 대칭 — ③ 응용·심화 학교 시험형 20회 (출제팀 3). 그림은 모두 문제의 수치로 좌표를 계산해 그린다."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t3_e5util import *

# ==== 정답 번호를 ①~⑤에 고르게 (B팀 · common.py 는 그대로 두고 이 단원 안에서 감싼다) ====
# 지금까지 가장 덜 나온 번호를 정답 자리로 정하고, 정답보다 작은 오답 k개 · 큰 오답 4−k개를 고른다(앞에 적힌 '실수 유형' 오답이 먼저 쓰인다).
_mc_common = mc
_POS = [0, 0, 0, 0, 0]


def _pick(r, feas):
    feas = list(feas)
    m = min(_POS[k] for k in feas)
    c = [k for k in feas if _POS[k] == m]
    k = r.choice(c) if r is not None else c[0]
    _POS[k] += 1
    return k


def note(an):
    """손으로 짠 보기의 정답 번호도 세어 두어 다른 문항이 균형을 맞추게 한다."""
    _POS[int(an) - 1] += 1
    return an


def bsorted(r, ans, cands, key=lambda v: v):
    """값(또는 key) 순서로 늘어놓는 보기: (보기 5개, 정답 번호)."""
    used, lows, highs = [ans], [], []
    for c in cands:
        if c in used or key(c) == key(ans):
            continue
        used.append(c)
        (lows if key(c) < key(ans) else highs).append(c)
    feas = [k for k in range(5) if k <= len(lows) and 4 - k <= len(highs)]
    assert feas, ("보기가 모자람", ans, cands)
    k = _pick(r, feas)
    return sorted(lows[:k] + highs[:4 - k] + [ans], key=key), str(k + 1)


def _bmc(r, ans, cands, fmt=None, lo=None, hi=None):
    if fmt is None:
        fmt = fs
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    opts, a = bsorted(r, ans, [c for c in cands if isinstance(c, (int, F)) and not isinstance(c, bool) and ok(c)])
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5 and opts.count(ans) == 1, ("보기 중복", shown)
    return shown, a


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    """common.mc 와 같은 모양. 수 보기는 모자라는 쪽에 '정답 ± 한 칸' 값을 덧붙인다(자연수 답이면 자연수만, 0·음수 없음)."""
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        ch, a = _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        note(a)
        return ch, a
    wrong = list(wrong)
    if isinstance(ans, int) or F(ans).denominator == 1 and all(F(w).denominator == 1 for w in wrong if isinstance(w, (int, F))):
        u = 1
    else:
        u = F(1, F(ans).denominator) if F(ans).denominator > 1 else F(1, 2)
    floor = 0 if (lo is None or lo >= 0) else lo
    extra = [e for k in range(1, 7) for e in (ans + u * k, ans - u * k) if e > floor]
    if u != 1:
        extra += [e for e in (ans + 1, ans - 1, ans + 2) if e > floor]
    return _bmc(r, ans, wrong + extra, fmt=fmt, lo=lo, hi=hi)


def shuffled(r, ans, wrongs):
    """문자열 보기: 오답은 섞고, 정답 자리는 덜 나온 번호로."""
    opts = [ans]
    for w in wrongs:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("보기 부족", ans, wrongs)
    rest = opts[1:]
    r.shuffle(rest)
    k = _pick(r, range(5))
    rest.insert(k, ans)
    return rest, str(k + 1)


smc = shuffled


def by_key(ans, wrongs, key):
    return bsorted(None, ans, wrongs, key)
# ==== (정답 번호 고르게 끝) ====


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


def fit2(pts, W, H, padx, pady):
    """fit() 과 같지만 가로·세로 여백을 따로 준다(변 길이 글자가 왼쪽·오른쪽에서 잘리지 않게)."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    s = min((W - 2 * padx) / max(1e-9, max(xs) - min(xs)), (H - 2 * pady) / max(1e-9, max(ys) - min(ys)))
    ox = (W - s * (max(xs) - min(xs))) / 2; oy = (H - s * (max(ys) - min(ys))) / 2
    return [(ox + (x - min(xs)) * s, H - (oy + (y - min(ys)) * s)) for x, y in pts]


def gap_for(P, Q, W, H, padx, pady, px=66):
    """두 도형을 나란히 놓을 때, 그림에서 px 픽셀 이상 떨어지도록 하는 간격(수학 좌표) — 꼭짓점 이름·길이 글자가 서로 섞이지 않게."""
    wd = lambda A: max(x for x, _ in A) - min(x for x, _ in A)
    ht = lambda A: max(y for _, y in A) - min(y for _, y in A)
    return max(px * (wd(P) + wd(Q)) / (W - 2 * padx - px), px * max(ht(P), ht(Q)) / (H - 2 * pady))


def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def inward(p, c, d=15):
    vx, vy = c[0] - p[0], c[1] - p[1]
    n = math.hypot(vx, vy) or 1
    return p[0] + vx / n * d, p[1] + vy / n * d + 4


PADX, PADY = 38, 20


def draw_polys(groups, W=200, H=80, pad=16):
    """groups: [(점들(수학), 이름들, {변 번호: 글}, {꼭짓점 번호: 각 글}, closed)] → svg"""
    allp = [p for g in groups for p in g[0]]
    sp = fit2(allp, W, H, PADX, PADY)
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
        for (x, y), t in zip(_place_angles(s, c, angs), angs.values()):
            body.append(txt(x, y, t, size=10))
    return svg(W, H, "".join(body))


def _tbox(x, y, t):
    """size 10 글자(가운데 정렬, 기준선 y)의 상자 (x0, y0, x1, y1)"""
    w = 5.2 * len(t) + 3
    return (x - w / 2, y - 9, x + w / 2, y + 2)


def _inside(pt, s):
    sg = 0
    for i in range(len(s)):
        a, b = s[i], s[(i + 1) % len(s)]
        cr = (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])
        if abs(cr) < 1e-9:
            continue
        if sg == 0:
            sg = 1 if cr > 0 else -1
        elif (cr > 0) != (sg > 0):
            return False
    return True


def _bisect(s, i, d):
    q = s[i]; a1, a2 = s[i - 1], s[(i + 1) % len(s)]
    u1 = ((a1[0] - q[0]) / math.dist(a1, q), (a1[1] - q[1]) / math.dist(a1, q)); u2 = ((a2[0] - q[0]) / math.dist(a2, q), (a2[1] - q[1]) / math.dist(a2, q))
    n = math.hypot(u1[0] + u2[0], u1[1] + u2[1]) or 1
    return q[0] + (u1[0] + u2[0]) / n * d, q[1] + (u1[1] + u2[1]) / n * d + 4


def _place_angles(s, c, angs):
    """각도 글자 자리: 원래 자리(중심 쪽 17픽셀)를 먼저 쓰고, 글자끼리 겹치거나 도형 밖으로 나가면 각의 이등분선 위 다른 거리로 옮긴다(검수 2라운드)."""
    import itertools
    idx = list(angs)
    if not idx:
        return []
    cands = []
    for i in idx:
        cs = [inward(s[i], c, 17)] + [_bisect(s, i, d) for d in (17, 20, 23, 26, 14, 29)] + [inward(s[i], c, d) for d in (21, 25, 14)]
        cands.append(cs)
    best, bestcost = None, None
    for combo in itertools.product(*[range(len(cs)) for cs in cands]):
        boxes = [_tbox(*cands[k][j], angs[idx[k]]) for k, j in enumerate(combo)]
        cost = 0
        for a in range(len(boxes)):
            x0, y0, x1, y1 = boxes[a]
            cost += 40 * sum(1 for pt in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)) if not _inside(pt, s))
            for b in range(a + 1, len(boxes)):
                u = boxes[b]
                ox = min(x1, u[2]) - max(x0, u[0]) + 3; oy = min(y1, u[3]) - max(y0, u[1]) + 2
                if ox > 0 and oy > 0:
                    cost += 1000 + 10 * ox * oy
        cost += sum(combo)
        if bestcost is None or cost < bestcost:
            best, bestcost = combo, cost
    return [cands[k][j] for k, j in enumerate(best)]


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
CONG_T = ["반지름이 같은 두 원", "둘레가 같은 두 정사각형", "한 변의 길이가 같은 두 정삼각형", "넓이가 같은 두 정사각형", "한 변의 길이가 같은 두 정육각형"]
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


def scalene(r, lo=5, hi=14):
    while True:
        a, b, c = r.sample(range(lo, hi), 3)
        if 2 * min(a, b, c) < max(a, b, c):             # 너무 길쭉한 삼각형은 글자가 겹친다
            continue
        if a + b > c + 1 and b + c > a + 1 and a + c > b + 1:
            x = (a * a - c * c + b * b) / (2 * b)
            if a * a - x * x > (0.35 * b) ** 2:
                return a, b, c


NAME1, NAME2 = ["ㄱ", "ㄴ", "ㄷ"], ["ㄹ", "ㅁ", "ㅂ"]
SIDE1 = ["변 ㄱㄴ", "변 ㄴㄷ", "변 ㄷㄱ"]
SIDE2 = ["변 ㄹㅁ", "변 ㅁㅂ", "변 ㅂㄹ"]


def two_tris(r, P, sides1, angs1=None, sides2=None, angs2=None, W=250, H=80):
    Q = transform(P, r.choice([90, 150, 180, 210, 270, 30]), r.random() < 0.5)
    Q = side_by_side(P, Q, gap=gap_for(P, Q, W, H, PADX, PADY))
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
    while True:
        angs = quad_angles(r)
        P = poly_from_angles(angs, r)
        sd = [math.dist(P[i], P[(i + 1) % 4]) for i in range(4)]
        if min(sd) >= 0.55 * max(sd):                   # 짧은 변 양 끝의 각도 글자가 붙어 보이지 않게
            break
    ask = r.randrange(4)
    shown = [i for i in range(4) if i != ask]
    on2 = r.choice(shown)                           # 하나는 둘째 사각형에 표시
    Q = transform(P, r.choice([90, 180, 270, 60, 120]), r.random() < 0.5)
    Q = side_by_side(P, Q, gap=gap_for(P, Q, 250, 96, PADX, PADY, px=50))
    fig = draw_polys([(P, Q1N, {}, {i: "%d°" % angs[i] for i in shown if i != on2}, True),
                      (Q, Q2N, {}, {on2: "%d°" % angs[on2]}, True)], 250, 96)
    ans = angs[ask]
    ch, an = mc(r, ans, [180 - ans, 360 - sum(angs[i] for i in shown if i != on2), ans + 10, ans - 10, 90, ans + 5, ans - 5, ans + 15, ans - 15, ans + 20, ans - 20, ans + 25, ans - 25], fmt=lambda v: "%d°" % v, lo=29, hi=175)
    given = ", ".join("각 %s은 %d°" % (Q1N[i], angs[i]) for i in shown if i != on2) + ", 각 %s은 %d°" % (Q2N[on2], angs[on2])
    return dict(type="mc", prompt="사각형 ㄱㄴㄷㄹ과 사각형 ㅁㅂㅅㅇ은 서로 합동입니다. %s일 때, 각 %s의 크기는?" % (given, Q2N[ask]), figure=fig, choices=ch, answer=an,
                why="각 %s의 대응각은 각 %s이다. 각 %s = 각 %s = %d°이므로 각 %s = 360° − %d° − %d° − %d° = %d°." % (
                    Q2N[ask], Q1N[ask], Q2N[on2], Q1N[on2], angs[on2], Q1N[ask], *[angs[i] for i in shown], ans),
                topic="합동인 도형의 성질(대응각)", level="중")


def kite_dims(r, a, b):
    w = min(a, b) * r.uniform(0.45, 0.7)
    return w, math.sqrt(a * a - w * w), math.sqrt(b * b - w * w)


def kite_fig(r, a, b, sl, W=150, H=96):
    w, h1, h2 = kite_dims(r, a, b)
    P = kite_pts(w, h1, h2)
    s = fit2(P + [(0, h1 + 1.2), (0, -h2 - 1.2)], W, H, 44, 16)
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
        if a != b and abs(a - b) <= 7 and 20 * min(a, b) >= 11 * max(a, b):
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
        if p != h and 2 * min(p, h) >= max(p, h):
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
SYM_WHY = {"넓이가 같은 두 도형은 항상 합동이다.": "넓이가 같아도 모양이 다르면 합동이 아니다",
           "선대칭도형은 모두 점대칭도형이다.": "정삼각형은 선대칭도형이지만 점대칭도형이 아니다",
           "정삼각형은 점대칭도형이다.": "정삼각형은 180° 돌리면 처음 도형과 겹치지 않는다",
           "점대칭도형의 대칭의 중심은 여러 개일 수 있다.": "대칭의 중심은 항상 1개이다",
           "평행사변형은 모두 선대칭도형이다.": "직사각형도 마름모도 아닌 평행사변형은 선대칭도형이 아니다",
           "선대칭도형의 대칭축은 항상 1개이다.": "정사각형의 대칭축은 4개이다"}
assert set(SYM_WHY) == set(SYM_F)
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q8(r):
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    tp, fp = r.sample(SYM_T, 3), r.sample(SYM_F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts, _an = bsorted(r, key, others, key=SETS.index)
    return dict(type="mc", prompt="합동과 대칭에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why=" ".join("%s %s." % ("ㄱㄴㄷ"[i], "○" if t else "× (%s)" % SYM_WHY[lines[i]]) for i, t in enumerate(truth)) + " 옳은 것: %s." % key,
                topic="합동과 대칭의 성질", level="중")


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
    ch, an = mc(r, ans, [180 - ans, (180 - x) // 2 if x % 2 == 0 else 90, ans + 10, ans - 10, 90, ans + 5, ans - 5, ans + 15, ans - 15, ans + 20, ans - 20, ans + 25, ans - 25], fmt=lambda v: "%d°" % v, lo=19, hi=175)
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
        if not (w2 > w1 + 1 and H > h2 + 1):
            continue
        pts = [(0, H), (w1, H), (w1, h2), (w2, h2), (w2, 0), (0, 0)]
        s = fit2([(x, y) for x, y in pts] + [(-w2 * 0.6, 0), (0, H + 1.5), (0, -1.5)], 200, 96, 30, 13)
        sc = (s[4][0] - s[5][0]) / w2                   # 1 cm 가 몇 픽셀인지
        if (H - h2) * sc >= 27 and h2 * sc >= 12:       # 세로 변 옆에 글자를 쓸 자리가 있는 모양만
            break
    segs = [w1, H - h2, w2 - w1, h2, w2]
    half = sum(segs)
    ans = 2 * half
    ax = (s[7], s[8])
    hs = s[:6]
    body = [poly(hs[:6], closed=False), dashed(*ax)]
    mid = lambda i: ((hs[i][0] + hs[i + 1][0]) / 2, (hs[i][1] + hs[i + 1][1]) / 2)
    # 글자 자리(선과 겹치지 않게): 윗변 위(대칭축 오른쪽부터) · 위 세로변 오른쪽(위쪽 1/3) · 가운데 가로변 위(왼쪽 끝부터) · 아래 세로변 오른쪽 · 밑변 아래
    T = lambda i: "%d cm" % segs[i]
    body.append(txt(hs[0][0] + 4, hs[0][1] - 4, T(0), anchor="start", size=10))
    body.append(txt(hs[1][0] + 4, hs[1][1] + (hs[2][1] - hs[1][1]) * 0.3 + 4, T(1), anchor="start", size=10))
    body.append(txt(hs[2][0] + 4, hs[2][1] - 4, T(2), anchor="start", size=10))
    body.append(txt(hs[3][0] + 4, mid(3)[1] + 4, T(3), anchor="start", size=10))
    body.append(txt(mid(4)[0], hs[4][1] + 12, T(4), size=10))
    body.append(txt(ax[0][0] - 8, ax[0][1] + 8, "ㄱ")); body.append(txt(ax[1][0] - 8, ax[1][1], "ㄴ"))
    fig = svg(200, 96, "".join(body))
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
        if a != b and abs(a - b) <= 7 and 20 * min(a, b) >= 11 * max(a, b):
            break
    P = 2 * (a + b)
    fig = kite_fig(r, a, b, {0: "%d cm" % a}, 140, 70)
    prompt = "사각형 ㄱㄴㄷㄹ은 직선 ㄱㄷ을 대칭축으로 하는 선대칭도형입니다. 이 도형의 둘레가 %d cm이고 변 ㄱㄴ이 %d cm일 때, 변 ㄴㄷ의 길이는 몇 cm인지 구하시오. (풀이 과정을 쓰시오.)" % (P, a)
    model = "선대칭도형에서 대응변의 길이는 같으므로 변 ㄱㄹ = 변 ㄱㄴ = %d cm, 변 ㄷㄹ = 변 ㄴㄷ. 둘레 %d = %d + %d + (변 ㄴㄷ) × 2이므로 변 ㄴㄷ = (%d − %d) ÷ 2 = %d cm." % (a, P, a, a, P, 2 * a, b)
    return dict(type="essay", prompt=prompt, figure=fig, answer="%d cm" % b, h=32, model=model,
                keyPoints=["대응변 ㄱㄹ = ㄱㄴ, ㄷㄹ = ㄴㄷ", "(%d − %d) ÷ 2" % (P, 2 * a), "%d cm" % b],
                rubric=[{"text": "대응변의 길이가 같음을 이용함 (변 ㄱㄹ = %d cm, 변 ㄷㄹ = 변 ㄴㄷ)" % a, "points": 3},
                        {"text": "식 (%d − %d × 2) ÷ 2 를 세움" % (P, a), "points": 3}, {"text": "답 %d cm" % b, "points": 2}],
                topic="선대칭도형의 성질", level="중상")


HEX = ["ㄱ", "ㄴ", "ㄷ", "ㄹ", "ㅁ", "ㅂ"]


def s15(r):
    while True:
        a, b, c = r.randint(4, 10), r.randint(4, 10), r.randint(4, 10)
        t1, t2, t3 = 0, r.randrange(40, 90, 5), 0
        t3 = t2 + r.randrange(40, 90, 5)
        if t3 < 165 and len({a, b, c}) == 3 and 2 * min(a, b, c) >= max(a, b, c):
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
    s = fit2(pts + [O], 200, 108, 42, 18)
    So = s[6]; s = s[:6]
    body = [poly(s)]
    for i, nm in enumerate(HEX):
        x, y = out_label(s[i], So, 10)
        body.append(txt(x, y, nm))
    for i, t in {0: "%d cm" % a, 1: "%d cm" % b, 2: "%d cm" % c}.items():
        body.append(side_text(s[i], s[(i + 1) % 6], So, t))
    x, y = inward(s[1], So, 17)
    body.append(txt(x, y, "%d°" % angB, size=10))
    body.append('<circle cx="%.1f" cy="%.1f" r="2" fill="#000"/>' % So)
    # 중심 이름 ㅇ 은 각도 글자(꼭짓점 ㄴ 쪽) 반대편에 쓴다
    dx, dy = So[0] - s[1][0], So[1] - s[1][1]; dn = math.hypot(dx, dy) or 1
    body.append(txt(So[0] + dx / dn * 10, So[1] + dy / dn * 10 + 4, "ㅇ"))
    fig = svg(200, 108, "".join(body))
    per = 2 * (a + b + c)
    prompt = ("육각형 ㄱㄴㄷㄹㅁㅂ은 점 ㅇ을 대칭의 중심으로 하는 점대칭도형입니다. 변 ㄱㄴ은 %d cm, 변 ㄴㄷ은 %d cm, 변 ㄷㄹ은 %d cm이고 각 ㄱㄴㄷ은 %d°입니다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 변 ㅁㅂ의 길이와 각 ㄹㅁㅂ의 크기를 구하시오.\n(2) 육각형 ㄱㄴㄷㄹㅁㅂ의 둘레를 구하시오.") % (a, b, c, angB)
    model = ("(1) 점대칭도형에서 대응변의 길이와 대응각의 크기는 같다. 변 ㅁㅂ의 대응변은 변 ㄴㄷ이므로 %d cm, 각 ㄹㅁㅂ의 대응각은 각 ㄱㄴㄷ이므로 %d°. "
             "(2) 변 ㄹㅁ = 변 ㄱㄴ = %d cm, 변 ㅂㄱ = 변 ㄷㄹ = %d cm이므로 둘레는 (%d + %d + %d) × 2 = %d cm.") % (b, angB, a, c, a, b, c, per)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d cm, %d° (2) %d cm" % (b, angB, per), h=40, model=model,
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
    s = fit(P + [(0, h1 + 1.0), (0, -h2 - 1.0)], 150, 106, 14)
    ax = (s[4], s[5]); s = s[:4]
    c = cen(s)
    body = [poly(s), dashed(*ax)]
    for i, nm in enumerate(["ㄱ", "ㄴ", "ㄷ", "ㄹ"]):
        x, y = out_label(s[i], c, 10)
        if i in (0, 2):
            x += 9
        body.append(txt(x, y, nm))
    def bis(i, d):                                    # 꼭짓점 i 의 각의 이등분선 방향으로 d 픽셀 안쪽
        q = s[i]; a1, a2 = s[i - 1], s[(i + 1) % 4]
        u1 = ((a1[0] - q[0]) / math.dist(a1, q), (a1[1] - q[1]) / math.dist(a1, q)); u2 = ((a2[0] - q[0]) / math.dist(a2, q), (a2[1] - q[1]) / math.dist(a2, q))
        n = math.hypot(u1[0] + u2[0], u1[1] + u2[1])
        return q[0] + (u1[0] + u2[0]) / n * d, q[1] + (u1[1] + u2[1]) / n * d
    def alabel(x, y, t):                              # 흰 바탕을 깔아 대칭축(점선)에 글자가 묻히지 않게
        return '<rect x="%.1f" y="%.1f" width="26" height="12" fill="#fff" stroke="none"/>' % (x - 13, y - 9) + txt(x, y, t, size=10)
    # 그림에는 각도 숫자를 적지 않는다(검수 2라운드): 연 모양이 좁아 두 각도 글자가 서로·대칭축과 겹쳐 읽을 수 없는 회차가 많았다. 두 각은 문장에 각 이름으로 적혀 있다.
    fig = svg(150, 106, "".join(body))
    half = A // 2
    prompt = ("사각형 ㄱㄴㄷㄹ은 직선 ㄱㄷ을 대칭축으로 하는 선대칭도형입니다. 각 ㄴㄱㄹ은 %d°, 각 ㄱㄴㄷ은 %d°입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 각 ㄴㄱㄷ과 각 ㄱㄹㄷ의 크기를 각각 구하시오.\n(2) 각 ㄴㄷㄱ의 크기를 구하시오.") % (A, B)
    model = ("(1) 각 ㄴㄱㄷ과 각 ㄹㄱㄷ은 대응각이라 크기가 같으므로(대칭축이 각 ㄴㄱㄹ을 똑같이 둘로 나눔) 각 ㄴㄱㄷ = %d° ÷ 2 = %d°. 각 ㄱㄹㄷ은 각 ㄱㄴㄷ의 대응각이므로 %d°. "
             "(2) 삼각형 ㄱㄴㄷ의 세 각의 합은 180°이므로 각 ㄴㄷㄱ = 180° − %d° − %d° = %d°. "
             "(다른 풀이) 사각형의 네 각의 합은 360°이므로 각 ㄴㄷㄹ = 360° − %d° − %d° − %d° = %d°이고, 대칭축이 이 각을 똑같이 둘로 나누므로 %d° ÷ 2 = %d°.") % (
                 A, half, B, half, B, C // 2, A, B, B, C, C, C // 2)
    assert C % 2 == 0 and 180 - half - B == C // 2
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) 각 ㄴㄱㄷ %d°, 각 ㄱㄹㄷ %d° (2) %d°" % (half, B, C // 2), h=42, model=model,
                keyPoints=["각 ㄴㄱㄷ = %d°" % half, "각 ㄱㄹㄷ = %d° (대응각)" % B, "180° − %d° − %d°" % (half, B), "%d°" % (C // 2)],
                rubric=[{"text": "(1) 각 ㄴㄱㄷ %d° (대칭축이 각 ㄴㄱㄹ을 똑같이 둘로 나눔)" % half, "points": 3}, {"text": "(1) 각 ㄱㄹㄷ %d° (대응각)" % B, "points": 3},
                        {"text": "삼각형 ㄱㄴㄷ의 세 각의 합을 이용한 식 180° − %d° − %d° 를 세움 (또는 각 ㄴㄷㄹ = 360° − %d° − %d° − %d° = %d°를 구해 2로 나눔)" % (half, B, A, B, B, C), "points": 4},
                        {"text": "(2) %d°" % (C // 2), "points": 4}],
                topic="선대칭도형의 성질(대응각)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
