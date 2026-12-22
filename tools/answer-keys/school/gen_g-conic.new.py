#!/usr/bin/env python3
"""기하-04 「이차곡선과 직선」(g-conic, 새 범위) ③ 응용·심화 학교 시험형 20회분 (2층 기하-2팀, 2026-12-22).
범위: 이차곡선과 직선의 위치 관계(판별식), 접선의 방정식 — 기울기가 주어진 접선, 곡선 위의 점에서의 접선, 곡선 밖의 점에서 그은 접선.
초점·준선·점근선은 앞 단원 지식으로만 쓴다(그 자체를 묻지 않는다).
정답은 Fraction/정확한 무리수(S)로 계산하고, 접선은 모두 직선을 대입한 이차방정식의 판별식(meet)으로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from collections import defaultdict
from common import run, F, fs, plain
from g2_lib import GC, S, mc, mcs, mcn, bogi_opts, ov, poly, pt, ro, eul, wa, ga, num, sg, lineq, linetxt, meet, on, cname, un, frac_tan, shift

META = dict(unit="g-conic", tag="기하-04", title="이차곡선과 직선", grade="기하·미적분2")
ell, hyp = GC.ell, GC.hyp
ELL_S = [c for c in GC.SLOPE_CANDS if c[0] == "e"]
HYP_S = [c for c in GC.SLOPE_CANDS if c[0] == "h"]
HYP_PTS = [(A, B, x, y) for A in range(2, 41) for B in range(2, 41) for x in range(1, 10) for y in range(1, 10) if x * x * B - y * y * A == A * B]
SL = [1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)]
WORD = {2: "서로 다른 두 점에서 만난다", 1: "접한다", 0: "만나지 않는다"}


# ------------------------------------------------------------------ 선택형
def q1(r):
    p = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    m = F(r.choice(SL))
    n = F(p) / m
    c = ("p", 4 * p)
    assert meet(c, m, n) == (1, True)
    ch, k = mcn(r, n, [-n, F(p) * m, 4 * n, F(p), F(4 * p) * m, 2 * n])
    return dict(type="mc", prompt="직선 %s + k가 %s에 접할 때, 상수 k의 값은?" % (lineq(m, 0), cname(c)), choices=ch, answer=k,
                why="직선의 식을 대입한 이차방정식 (%s + k)^2 = %sx의 판별식이 0 (또는 y = mx + p/m, p = %s)에서 k = %s." % (poly([(m, "x")]), sg(4 * p), num(p), num(n)),
                topic="포물선과 직선이 접할 조건", level="하")


def q2(r):
    p = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    s = r.choice([-3, -2, -1, 1, 2, 3])
    x1, y1 = p * s * s, 2 * p * s
    c = ("p", 4 * p)
    m = F(2 * p, y1)
    n = y1 - m * x1
    assert on(c, x1, y1) and meet(c, m, n) == (1, True)
    if r.random() < 0.5:
        ans = n
        assert ans == F(y1, 2)
        ch, k = mcn(r, ans, [F(y1), F(-x1), F(x1), -ans, 2 * F(y1)])
        return dict(type="mc", prompt="%s 위의 점 %s에서의 접선이 점 (0, a)를 지날 때, a의 값은?" % (cname(c), pt(x1, y1)), choices=ch, answer=k,
                    why="접선 %sy = %s(%s)에 x = 0을 대입하면 y = %s." % (poly([(y1, "")]), sg(2 * p), shift("x", -x1), num(ans)), topic="포물선 위의 점에서의 접선", level="하")
    ans = -n / m
    assert ans == -x1
    ch, k = mcn(r, ans, [F(x1), F(y1), F(y1, 2), F(-y1), 2 * ans])
    return dict(type="mc", prompt="%s 위의 점 %s에서의 접선이 점 (a, 0)을 지날 때, a의 값은?" % (cname(c), pt(x1, y1)), choices=ch, answer=k,
                why="접선 %sy = %s(%s)에 y = 0을 대입하면 x = %s." % (poly([(y1, "")]), sg(2 * p), shift("x", -x1), num(ans)), topic="포물선 위의 점에서의 접선", level="하")


def GC_par(x):
    x = F(x)
    return "(%s)" % sg(x) if x < 0 else fs(x)


def q3(r):
    A, B, x1, y1 = r.choice(GC.ELL_PTS)
    x1, y1 = x1 * r.choice([1, -1]), y1 * r.choice([1, -1])
    m = F(-B * x1, A * y1)
    assert on(("e", A, B), x1, y1) and meet(("e", A, B), m, y1 - m * x1) == (1, True)
    ch, k = mcn(r, m, [-m, F(-A * x1, B * y1), F(A * x1, B * y1), F(-x1, y1), F(-B * y1, A * x1), 1 / m])
    return dict(type="mc", prompt="타원 %s 위의 점 %s에서의 접선의 기울기는?" % (ell(A, B), pt(x1, y1)), choices=ch, answer=k,
                why="접선 %s, 즉 %s이므로 기울기는 %s." % (frac_tan(x1, A, y1, B, "e"), lineq(m, y1 - m * x1), num(m)),
                topic="타원 위의 점에서의 접선", level="하")


def q4(r):
    A, B, x1, y1 = r.choice(HYP_PTS)
    x1, y1 = x1 * r.choice([1, -1]), y1 * r.choice([1, -1])
    c = ("h", A, B)
    m, n = F(B * x1, A * y1), F(-B, y1)
    assert on(c, x1, y1) and y1 == m * x1 + n and meet(c, m, n) == (1, True)
    xi = -n / m
    assert xi == F(A, x1)
    ans = xi + n
    ch, k = mcn(r, ans, [xi - n, -ans, n - xi, F(A, x1) + F(B, x1), F(x1) + y1, xi * n])
    return dict(type="mc", prompt="쌍곡선 %s 위의 점 %s에서의 접선의 x절편을 a, y절편을 b라 할 때, a + b의 값은?" % (hyp(A, B), pt(x1, y1)), choices=ch, answer=k,
                why="접선 %s에서 x절편 a = %s, y절편 b = %s. a + b = %s." % (frac_tan(x1, A, y1, B, "h"), num(xi), num(n), num(ans)),
                topic="쌍곡선 위의 점에서의 접선", level="중")


def q5(r):
    _, A, B, m, s = r.choice([c for c in ELL_S if c[4] <= 9])
    c = ("e", A, B)
    cnt2 = sum(1 for k in range(-40, 41) if meet(c, m, k)[0] == 2)
    cnt1 = sum(1 for k in range(-40, 41) if meet(c, m, k)[0] >= 1)
    assert cnt2 == 2 * s - 1 and cnt1 == 2 * s + 1
    if r.random() < 0.6:
        ans, txt, cond = cnt2, "서로 다른 두 점에서 만나도록", "−%d < k < %d" % (s, s)
        wrong = [2 * s + 1, 2 * s, s, 2 * s - 2, s - 1]
    else:
        ans, txt, cond = cnt1, "만나도록", "−%d ≤ k ≤ %d" % (s, s)
        wrong = [2 * s - 1, 2 * s, s, 2 * s + 2, s + 1]
    ch, k = mcn(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="타원 %s%s 직선 %s + k가 %s 하는 정수 k의 개수는?" % (ell(A, B), wa(1), lineq(m, 0), txt), choices=ch, answer=k,
                why="접할 때 k = ±√(%s + %d) = ±%d. 따라서 %s이고 정수 k는 %d개." % (plain(A * F(m) ** 2), B, s, cond, ans),
                topic="타원과 직선의 위치 관계", level="중")


def q6(r):
    p = r.choice([-6, -4, -3, -2, -1, 1, 2, 3, 4, 6])
    m = F(r.choice([1, 2, -1, -2, F(1, 2), F(-1, 2)]))
    m0 = -1 / m
    c0 = r.choice([x for x in range(-6, 7) if x])
    c = ("p", 4 * p)
    n = F(p) / m
    assert meet(c, m, n) == (1, True) and m * m0 == -1
    ans = -n / m
    assert ans == -F(p) / (m * m)
    ch, k = mcn(r, ans, [-ans, n, -n, -F(p) / (m0 * m0), F(p) / (m0 * m0), F(p)])
    return dict(type="mc", prompt="%s에 접하고 직선 %s에 수직인 직선의 x절편은?" % (cname(c), lineq(m0, c0)), choices=ch, answer=k,
                why="수직이므로 기울기는 %s. 접선은 y = mx + p/m에서 %s이고, x절편은 %s." % (num(m), lineq(m, n), num(ans)),
                topic="포물선의 접선(기울기)", level="중")


def q7(r):
    kind, A, B, m, s = r.choice(GC.SLOPE_CANDS)
    c = (kind, A, B)
    assert meet(c, m, s) == (1, True) and meet(c, m, -s) == (1, True)
    ans = 2 * s
    alt = A * F(m) ** 2 - B if kind == "e" else A * F(m) ** 2 + B
    wrong = [s, 4 * s, s * s, 2 * s + 2, 2 * s - 2]
    if alt > 0 and alt.denominator == 1 and math.isqrt(int(alt)) ** 2 == alt:
        wrong.insert(0, 2 * math.isqrt(int(alt)))
    ch, k = mcn(r, ans, wrong, lo=0)
    form = "y = mx ± √{%s}" % ("a^2m^2 + b^2" if kind == "e" else "a^2m^2 − b^2")
    return dict(type="mc", prompt="%s에 접하고 기울기가 %s인 두 직선이 y축과 만나는 점을 각각 P, Q라 할 때, 선분 PQ의 길이는?" % (cname(c), sg(m)), choices=ch, answer=k,
                why="기울기가 m인 접선 %s에서 %s ± %d. PQ = %d." % (form, lineq(m, 0), s, ans), topic="기울기가 주어진 접선", level="중")


def q8(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    kind = r.choice("eeh")
    _, A, B, m, s = r.choice([c for c in (ELL_S if kind == "e" else HYP_S) if 2 <= c[4] <= 9 and F(c[3]).denominator == 1])
    c = (kind, A, B)
    lines, used, real = [], set(), []
    wants = r.sample([2, 1, 0], 3)
    for i in range(3):
        while True:
            mm = m * r.choice([1, -1])
            if wants[i] == 1:
                n = s * r.choice([1, -1])
            else:
                n = r.randint(-s - 4, s + 4)
            cnt, tan = meet(c, mm, n)
            if cnt == wants[i] and (mm, n) not in used and n != 0:
                break
        used.add((mm, n))
        claim = cnt if truth[i] else r.choice([x for x in (0, 1, 2) if x != cnt])
        assert (claim == meet(c, mm, n)[0]) == bool(truth[i])
        lines.append("직선 %s%s 이 곡선%s %s." % (lineq(mm, n), un(abs(n)), "과" if claim != 1 else "에", WORD[claim]))
        real.append("%s: %s" % (linetxt(mm, n), WORD[cnt]))
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, no = bogi_opts(r, key)
    cond = "|k| < %d이면 두 점, |k| = %d이면 접함, |k| > %d이면 만나지 않음" % (s, s, s) if kind == "e" else "|k| > %d이면 두 점, |k| = %d이면 접함, |k| < %d이면 만나지 않음" % (s, s, s)
    return dict(type="mc", prompt="%s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % cname(c),
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]}, choices=opts, answer=no,
                why="기울기가 ±%s인 직선 y = ±%sx + k는 %s. %s." % (num(abs(m)), "" if abs(m) == 1 else num(abs(m)), cond, " / ".join(real)),
                topic="이차곡선과 직선의 위치 관계", level="중")


def q9(r):
    A, B, x1, y1 = r.choice(GC.ELL_PTS)
    m, n = F(-B * x1, A * y1), F(B, y1)
    assert meet(("e", A, B), m, n) == (1, True) and y1 == m * x1 + n
    ans = abs(n * (-n / m)) / 2
    assert ans == F(A * B, 2 * x1 * y1)
    ch, k = mcn(r, ans, [F(A * B, x1 * y1), F(A, x1) + F(B, y1), F(A * B, 4 * x1 * y1), F(x1 * y1, 2), F(A + B, 2), ans + F(1, 2)])
    return dict(type="mc", prompt="타원 %s 위의 점 %s에서의 접선이 x축, y축과 만나는 점을 각각 P, Q라 할 때, 삼각형 OPQ의 넓이는? (단, O는 원점이다.)" % (ell(A, B), pt(x1, y1)),
                choices=ch, answer=k,
                why="접선 %s → P(%s, 0), Q(0, %s). 넓이 ½ × %s × %s = %s." % (frac_tan(x1, A, y1, B, "e"), plain(F(A, x1)), plain(F(B, y1)), plain(F(A, x1)), plain(F(B, y1)), plain(ans)),
                topic="타원의 접선과 삼각형의 넓이", level="상")


PAR2 = []          # (p, m1, m2, x0, y0): 점 (x0, y0)에서 포물선 y^2 = 4px 에 그은 두 접선의 기울기 m1, m2
for _p in range(1, 7):
    for _m1 in (1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2), F(1, 3), F(-1, 3)):
        for _m2 in (1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2), F(1, 3), F(-1, 3)):
            if F(_m1) < F(_m2):
                _x0, _y0 = F(_p) / (F(_m1) * _m2), F(_p) / _m1 + F(_p) / _m2
                if _x0.denominator == 1 and _y0.denominator == 1 and abs(_x0) <= 12 and abs(_y0) <= 12 and _y0 != 0:
                    PAR2.append((_p, F(_m1), F(_m2), int(_x0), int(_y0)))


def q10(r):
    p, m1, m2, x0, y0 = r.choice(PAR2)
    c = ("p", 4 * p)
    for m in (m1, m2):
        assert meet(c, m, F(p) / m) == (1, True) and y0 == m * x0 + F(p) / m       # 두 접선 모두 점 (x0, y0)을 지난다
    assert x0 * m1 * m1 - y0 * m1 + p == 0 and x0 * m2 * m2 - y0 * m2 + p == 0
    if r.random() < 0.5:
        ans, txt = m1 + m2, "합"
        assert ans == F(y0, x0)
        wrong = [-ans, m1 * m2, F(x0, y0), F(p, x0), F(y0, p)]
    else:
        ans, txt = m1 * m2, "곱"
        assert ans == F(p, x0)
        wrong = [-ans, m1 + m2, F(x0, p), F(4 * p, x0), F(y0, x0) * 2]
    ch, k = mcn(r, ans, wrong)
    return dict(type="mc", prompt="점 %s에서 %s에 그은 두 접선의 기울기의 %s은?" % (pt(x0, y0), cname(c), txt), choices=ch, answer=k,
                why="기울기가 m인 접선 y = mx + [[%d/m]]%s 점 %s%s 지나므로 %s = 0. 두 근(기울기) %s, %s의 %s은 %s."
                    % (p, ga("m"), pt(x0, y0), eul(y0), poly([(x0, "m^2"), (-y0, "m"), (p, "")]), num(m1), num(m2), txt, num(ans)),
                topic="포물선 밖의 점에서 그은 접선", level="상")


HYP_T = []         # (a, b, x1, y1): 쌍곡선 x^2/a^2 − y^2/b^2 = 1 위의 유리점(정수)
for _a in range(1, 13):
    for _b in range(1, 13):
        for _t in (2, 3, F(3, 2), 5):
            _x, _y = F(_a) * (_t + F(1) / _t) / 2, F(_b) * (_t - F(1) / _t) / 2
            if _x.denominator == 1 and _y.denominator == 1 and _a * _a <= 64 and _b * _b <= 64 and (_a, _b) != (1, 1):
                HYP_T.append((_a, _b, int(_x), int(_y)))


def q11(r):
    a, b, x1, y1 = r.choice(HYP_T)
    x1, y1 = x1 * r.choice([1, -1]), y1 * r.choice([1, -1])
    A, B = a * a, b * b
    c = ("h", A, B)
    m, n = F(B * x1, A * y1), F(-B, y1)
    assert on(c, x1, y1) and meet(c, m, n) == (1, True)
    # 접선 y = mx + n 과 점근선 y = ±(b/a)x 의 교점
    pts = []
    for k in (F(b, a), F(-b, a)):
        x = n / (k - m)
        pts.append((x, k * x))
    area = abs(pts[0][0] * pts[1][1] - pts[1][0] * pts[0][1]) / 2
    assert area == a * b
    assert (pts[0][0] + pts[1][0]) / 2 == x1 and (pts[0][1] + pts[1][1]) / 2 == y1      # 접점은 두 교점의 중점
    ans = a * b
    ch, k = mcn(r, ans, [2 * a * b, F(a * b, 2), A + B, abs(x1 * y1), a + b, 4 * a * b], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s 위의 점 %s에서의 접선과 이 쌍곡선의 두 점근선으로 둘러싸인 삼각형의 넓이는?" % (hyp(A, B), pt(x1, y1)), choices=ch, answer=k,
                why="접선 %s, 점근선 y = ±%sx. 교점 %s, %s과 원점이 꼭짓점인 삼각형의 넓이는 %d." % (lineq(m, n), "" if a == b else fs(F(b, a)), pt(*pts[0]), pt(*pts[1]), ans),
                topic="쌍곡선의 접선과 점근선 (모의고사 변형)", level="상")


def q12(r):
    kind = r.choice("pee")
    if kind == "p":
        p = r.randint(1, 6)
        m = F(r.choice([1, 2, 3, F(1, 2), F(3, 4), F(4, 3)]))
        nt = F(p) / m
        d = r.randint(1, 8)
        n = nt + d
        c = ("p", 4 * p)
        assert meet(c, m, nt) == (1, True) and meet(c, m, n)[0] == 0
        ans = S(d) / S.sqrt(1 + m * m)
        txt = "최솟값"
        best = min(abs(float(m) * (t * t / (4 * p)) - t + float(n)) / math.sqrt(1 + float(m) ** 2) for t in [i / 50 for i in range(-10000, 10001)])
        wrong = [S(d), S(n) / S.sqrt(1 + m * m), S(d) / S(1 + m * m), S(d) * S.sqrt(1 + m * m)]
        why = "직선과 평행한 접선은 %s. 두 평행선 사이의 거리 %s ÷ √(1 + %s) = %s." % (lineq(m, nt), d, plain(m * m), ans.txt())
    else:
        _, A, B, m, s = r.choice([x for x in ELL_S if x[3] in (1, -1, 2, -2, 3)])
        m = F(m)
        d = r.randint(1, 8)
        n = (s + d) * r.choice([1, -1])
        c = ("e", A, B)
        assert meet(c, m, s) == (1, True) and meet(c, m, n)[0] == 0
        mx = r.random() < 0.5
        ans = S(d + 2 * s if mx else d) / S.sqrt(1 + m * m)
        txt = "최댓값" if mx else "최솟값"
        ds = [abs(float(m) * math.sqrt(A) * math.cos(t) - math.sqrt(B) * math.sin(t) + n) / math.sqrt(1 + float(m) ** 2) for t in [2 * math.pi * i / 20000 for i in range(20000)]]
        best = max(ds) if mx else min(ds)
        wrong = [S(d if mx else d + 2 * s) / S.sqrt(1 + m * m), S(d + s) / S.sqrt(1 + m * m), S(abs(n)) / S.sqrt(1 + m * m), S(d + 2 * s if mx else d), S(2 * s) / S.sqrt(1 + m * m)]
        why = "직선과 평행한 접선은 %s ± %d. 주어진 직선과의 거리는 %d ÷ √%s, %d ÷ √%s이므로 %s은 %s." % (lineq(m, 0), s, d, plain(1 + m * m), d + 2 * s, plain(1 + m * m), txt, ans.txt())
    assert abs(best - ans.val()) < 1e-4, (best, ans.val())
    ch, k = mcs(r, ans, wrong)
    return dict(type="mc", prompt="%s 위의 점 P와 직선 %s 사이의 거리의 %s은?" % (cname(c), lineq(m, n), txt), choices=ch, answer=k, why=why,
                topic="접선을 이용한 거리의 최대·최소 (모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    kind, A, B, m, s = r.choice([c for c in GC.SLOPE_CANDS if c[4] <= 12])
    n = s * r.choice([1, -1])
    c = (kind, A, B)
    assert meet(c, m, n) == (1, True)
    # 다른 방법: 분모 t (2~200) 가운데 접하게 하는 값은 B 하나뿐
    assert [t for t in range(1, 201) if (kind != "e" or t != A) and meet((kind, A, t), m, n) == (1, True)] == [B]
    if kind == "e":
        eq, name = "[[x^2/%d]] + [[y^2/k]] = 1" % A, "타원"
        why = "접할 조건 n^2 = a^2m^2 + b^2에서 %d = %s + k, k = %d." % (n * n, plain(A * F(m) ** 2), B)
    else:
        eq, name = "[[x^2/%d]] − [[y^2/k]] = 1" % A, "쌍곡선"
        why = "접할 조건 n^2 = a^2m^2 − b^2에서 %d = %s − k, k = %d." % (n * n, plain(A * F(m) ** 2), B)
    return dict(type="short", prompt="직선 %s%s %s %s에 접할 때, 양수 k의 값을 구하시오." % (lineq(m, n), ga(abs(n)), name, eq), answer=str(B), accept=[str(B), "k = %d" % B, "k=%d" % B],
                why=why, topic="접할 조건으로 미지수 구하기", level="중")


def s14(r):
    p = r.randint(1, 5)
    s = r.choice([-3, -2, -1, 1, 2, 3])
    x1, y1 = p * s * s, 2 * p * s
    c = ("p", 4 * p)
    m = F(2 * p, y1)
    n = y1 - m * x1
    assert on(c, x1, y1) and meet(c, m, n) == (1, True)
    T = (-n / m, F(0))
    assert T[0] == -x1
    Fx = p
    area = abs((T[0] - x1) * (0 - y1) - (Fx - x1) * (0 - y1)) / 2          # 신발끈: P, T, F
    assert area == F(x1 + p) * abs(y1) / 2 == p * p * abs(s) * (1 + s * s)
    return dict(type="essay", prompt="%s 위의 점 P%s에서의 접선이 x축과 만나는 점을 T, 이 포물선의 초점을 F라 할 때, 삼각형 PTF의 넓이를 구하시오. (풀이 과정을 쓰시오.)" % (cname(c), pt(x1, y1)),
                answer=plain(area), h=48,
                model="점 P에서의 접선은 %sy = %d(x + %d), 즉 %s. y = 0을 대입하면 T(%s, 0). 초점은 F(%d, 0)이므로 %s = %d + %d = %d. 삼각형 PTF의 넓이는 ½ × %d × %d = %s."
                      % (poly([(y1, "")]), 2 * p, x1, lineq(m, n), sg(-x1), p, ov("TF"), p, x1, p + x1, p + x1, abs(y1), plain(area)),
                keyPoints=["접선 %s" % linetxt(m, n), "T(%s, 0)" % num(-x1), "F(%d, 0), TF = %d" % (p, p + x1), "넓이 %s" % plain(area)],
                rubric=[{"text": "점 P에서의 접선의 방정식 %s (y₁y = 2p(x + x₁) 꼴도 인정)" % linetxt(m, n), "points": 3},
                        {"text": "T(%s, 0)과 초점 F(%d, 0)" % (num(-x1), p), "points": 2},
                        {"text": "삼각형 PTF의 넓이 %s" % plain(area), "points": 3}],
                topic="포물선의 접선과 초점", level="중상")


HT = [c for c in GC.HT_CANDS if c[0] <= 40 and c[1] <= 40]


def s15(r):
    A, B, m, s = r.choice(HT)
    c = ("h", A, B)
    assert meet(c, m, s) == (1, True) and meet(c, m, -s) == (1, True)
    dist = S(2 * s) / S.sqrt(1 + m * m)
    # 다른 방법: 직선 y = mx + s 위의 점 (0, s) 에서 직선 mx − y − s = 0 까지의 거리
    assert dist.sq() == (m * 0 - s - s) ** 2 / (m * m + 1)
    n2_ = A * m * m - B
    assert n2_ == s * s
    t1, t2 = linetxt(m, s), linetxt(m, -s)
    return dict(type="essay", prompt="쌍곡선 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 기울기가 %s인 접선의 방정식을 모두 구하시오.\n(2) (1)에서 구한 두 접선 사이의 거리를 구하시오." % (hyp(A, B), sg(m)),
                answer="(1) %s, %s (2) %s" % (t1, t2, dist.txt()), h=60,
                model="(1) 접선을 %s + n이라 하고 쌍곡선의 식에 대입하여 정리한 x에 대한 이차방정식의 판별식이 0이어야 한다. "
                      "(또는 접선 공식 y = mx ± √{a^2m^2 − b^2}) n^2 = %d × %s − %d = %s, n = ±%s. 따라서 %s, %s. "
                      "(2) 직선 %s 위의 점 (0, %s)에서 다른 직선까지의 거리: %s ÷ √{1 + %s} = %s."
                      % (lineq(m, 0), A, plain(m * m), B, plain(n2_), plain(s), lineq(m, s), lineq(m, -s), lineq(m, s), fs(s), fs(2 * s), plain(m * m), dist.txt()),
                keyPoints=["n^2 = a^2m^2 − b^2 = %s" % plain(n2_), t1, t2, "거리 %s" % dist.txt()],
                rubric=[{"text": "판별식 D = 0 (또는 접선 공식 y = mx ± √(a^2m^2 − b^2))에서 n^2 = %s" % plain(n2_), "points": 3},
                        {"text": "(1) 두 접선 %s, %s" % (t1, t2), "points": 2},
                        {"text": "평행한 두 직선 사이의 거리를 점과 직선 사이의 거리로 세움", "points": 2},
                        {"text": "(2) 거리 %s" % dist.txt(), "points": 3}],
                topic="쌍곡선의 접선", level="상")


_d = defaultdict(list)
for _k, _A, _B, _m, _s in ELL_S:
    _d[(_A, _B)].append((F(_m), _s))
EXT = []           # (A, B, m1, n1, m2, n2, x0, y0): 타원 밖의 점 (x0, y0)에서 그은 두 접선 y = m1x + n1, y = m2x + n2
for (_A, _B), _ls in _d.items():
    _full = [(m, sgn * s) for m, s in _ls for sgn in (1, -1)]
    for _i in range(len(_full)):
        for _j in range(_i + 1, len(_full)):
            (_m1, _n1), (_m2, _n2) = _full[_i], _full[_j]
            if _m1 == _m2:
                continue
            _x0 = F(_n2 - _n1) / (_m1 - _m2)
            _y0 = _m1 * _x0 + _n1
            if _x0.denominator == 1 and _y0.denominator == 1 and _x0 != 0 and _y0 != 0 and _x0 * _x0 != _A and abs(_x0) <= 12 and abs(_y0) <= 12 and _A <= 40 and _B <= 40:
                EXT.append((_A, _B, _m1, _n1, _m2, _n2, int(_x0), int(_y0)))


def s16(r):
    A, B, m1, n1, m2, n2, x0, y0 = r.choice(EXT)
    if m1 > m2:
        m1, n1, m2, n2 = m2, n2, m1, n1
    c = ("e", A, B)
    for m, n in ((m1, n1), (m2, n2)):
        assert meet(c, m, n) == (1, True) and y0 == m * x0 + n
    assert F(x0 * x0, A) + F(y0 * y0, B) > 1                        # 타원 밖의 점
    # 기울기 m 에 대한 이차방정식 (x0^2 − A)m^2 − 2x0y0 m + (y0^2 − B) = 0
    q2, q1_, q0 = x0 * x0 - A, -2 * x0 * y0, y0 * y0 - B
    assert q2 != 0 and all(q2 * m * m + q1_ * m + q0 == 0 for m in (m1, m2))
    g = math.gcd(math.gcd(abs(q2), abs(q1_)), abs(q0)) * (1 if q2 > 0 else -1)
    qeq = poly([(q2 // g, "m^2"), (q1_ // g, "m"), (q0 // g, "")]) + " = 0"
    area = abs(F(n1 - n2) * x0) / 2
    # 신발끈으로 다시: (x0, y0), (0, n1), (0, n2)
    assert area == abs(x0 * (n1 - n2) + 0 * (n2 - y0) + 0 * (y0 - n1)) / F(2)
    t1, t2 = linetxt(m1, n1), linetxt(m2, n2)
    return dict(type="essay", prompt="점 P%s에서 타원 %s에 그은 두 접선에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                                     "(1) 접선의 기울기를 m이라 할 때, m에 대한 이차방정식을 세우고 두 접선의 기울기를 구하시오.\n(2) 두 접선의 방정식을 구하고, 두 접선과 y축으로 둘러싸인 삼각형의 넓이를 구하시오."
                                     % (pt(x0, y0), ell(A, B)),
                answer="(1) %s, 기울기 %s, %s (2) %s, %s, 넓이 %s" % (qeq, num(m1), num(m2), t1, t2, plain(area)), h=74,
                model="(1) 기울기가 m인 타원의 접선은 y = mx ± √{%sm^2 + %d}. 이 직선이 점 P를 지나므로 %s = ±√{%sm^2 + %d}. 양변을 제곱하여 정리하면 %s. "
                      "따라서 m = %s 또는 m = %s. (점 P를 지나는 직선 y = m(x %s) %s%s 대입한 이차방정식의 판별식 D = 0으로 구해도 된다.) "
                      "(2) 점 P를 지나고 기울기가 %s, %s인 직선은 %s, %s. 두 접선의 y절편이 %s, %s이고 점 P의 x좌표가 %s이므로 넓이는 ½ × %s × %s = %s."
                      % ("" if A == 1 else A, B, poly([(y0, ""), (-x0, "m")]), "" if A == 1 else A, B, qeq, num(m1), num(m2),
                         "%s %d" % ("−" if x0 > 0 else "+", abs(x0)), "%s %d" % ("+" if y0 > 0 else "−", abs(y0)), eul(y0),
                         num(m1), num(m2), lineq(m1, n1), lineq(m2, n2), num(n1), num(n2), num(x0), plain(abs(n1 - n2)), abs(x0), plain(area)),
                keyPoints=["접할 조건 (y₀ − mx₀)^2 = a^2m^2 + b^2", qeq, "m = %s, %s" % (num(m1), num(m2)), t1, t2, "넓이 %s" % plain(area)],
                rubric=[{"text": "점 P를 지나는 기울기 m인 직선이 타원에 접할 조건을 세움 (접선 공식 또는 판별식 D = 0)", "points": 3},
                        {"text": "(1) m에 대한 이차방정식 %s (상수배한 식도 인정)" % qeq, "points": 3},
                        {"text": "(1) 두 접선의 기울기 %s, %s" % (num(m1), num(m2)), "points": 2},
                        {"text": "(2) 두 접선의 방정식 %s, %s" % (t1, t2), "points": 3},
                        {"text": "(2) 삼각형의 넓이 %s" % plain(area), "points": 3}],
                topic="타원 밖의 점에서 그은 접선", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
