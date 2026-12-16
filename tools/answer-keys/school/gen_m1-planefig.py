#!/usr/bin/env python3
"""중1-11 평면도형의 성질 (m1-planefig) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 7).
다각형(대각선·내각·외각)과 원과 부채꼴. 그림의 각은 좌표로 만들고 다시 재어 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t7lib import *


# ---- 정답 번호가 ②·③에 몰리지 않게: 정답 자리(①~⑤)를 먼저 고르고, 정답보다 작은/큰 오답을 그 수만큼 고른다 ----
# (common.mc 는 작은/큰 오답 후보가 모자라면 정답을 가운데로 당긴다. 여기서는 실수 유형 오답을 먼저 쓰고, 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다.)
_mc_common = mc
POS_W = (1.00, 1.00, 1.00, 1.00, 1.00)          # 자리별 가중치(단원 전체가 15~25%에 들도록 조정)


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    num = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    if not num(ans) or keep_order:
        if keep_order:
            return _mc_common(r, ans, wrong, fmt=fmt, keep_order=True, lo=lo, hi=hi)
        opts = [ans]
        for w in wrong:
            if w not in opts and len(opts) < 5:
                opts.append(w)
        assert len(opts) == 5, ("보기가 5개가 안 됨", ans, wrong)
        r.shuffle(opts)
        f = fmt or str
        shown = [f(o) for o in opts]
        assert len(set(shown)) == 5
        return shown, str(opts.index(ans) + 1)
    ok = lambda v: num(v) and v != ans and (lo is None or v > lo) and (hi is None or v <= hi) and (v > 0 or ans <= 0)
    f = fmt or fs
    given, seen = [], {f(ans)}
    for w in wrong:
        if ok(w) and f(w) not in seen:
            seen.add(f(w)); given.append(w)
    step = min([abs(w - ans) for w in given] or [1])
    if isinstance(ans, int) and F(step).denominator != 1:
        step = 1
    fill = []
    for k in range(1, 9):
        for c in (ans - step * k, ans + step * k):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and f(c) not in seen:
                seen.add(f(c)); fill.append(c)
    pool = given + fill
    below = [c for c in pool if c < ans]; above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choices(ts, weights=[POS_W[x] for x in ts])[0]
    return _mc_common(r, ans, below[:t] + above[:4 - t], fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-planefig", tag="중1-11", title="평면도형의 성질", grade="중1")
D = lambda v: "%d°" % v
NM = {3: "삼", 4: "사", 5: "오", 6: "육", 7: "칠", 8: "팔", 9: "구", 10: "십", 11: "십일", 12: "십이", 13: "십삼", 14: "십사", 15: "십오", 16: "십육", 18: "십팔", 20: "이십"}


def near(a, b):
    return abs(a - b) < 1e-6


def dg(n):
    return n * (n - 3) // 2


def ex(k, c, v="x"):
    t = (v if k == 1 else "%d%s" % (k, v))
    return t + "°" if c == 0 else "(%s %s %d)°" % (t, "+" if c > 0 else "−", abs(c))


def pc(c, k=0):
    """aπ + k 표기"""
    s = pi_s(c)
    return s if k == 0 else "%s %s %d" % (s, "+" if k > 0 else "−", abs(k))


def pcp(c, k=0):
    s = pi_p(c)
    return s if k == 0 else "%s %s %d" % (s, "+" if k > 0 else "−", abs(k))


# ------------------------------------------------------------------ 선택형
def q1(r):
    n = r.randint(6, 16)
    # 전수 조사: 꼭짓점 쌍 중 이웃하지 않는 것
    brute = sum(1 for i, j in itertools.combinations(range(n), 2) if (j - i) % n not in (1, n - 1))
    assert brute == dg(n)
    if r.random() < 0.5:
        ans = dg(n); pr = "%s각형의 대각선의 개수는?" % NM[n]
        wrong = [n * (n - 3), n - 3, n * (n - 1) // 2, dg(n + 1), dg(n - 1)]
        why = "%d × (%d − 3) ÷ 2 = %d" % (n, n, ans)
    else:
        ans = n; pr = "대각선의 개수가 %d인 다각형의 변의 개수는?" % dg(n)
        wrong = [n - 1, n + 1, n + 2, n - 2, n + 3]
        why = "n(n − 3) ÷ 2 = %d에서 n = %d" % (dg(n), n)
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, why=why, topic="다각형의 대각선", level="하")


def q2(r):
    n = r.choice([n for n in range(5, 21) if (180 * (n - 2)) % n == 0 and n in NM])
    kind = r.choice(["내각", "외각", "합"])
    if kind == "내각":
        ans = 180 * (n - 2) // n; pr = "정%s각형의 한 내각의 크기는?" % NM[n]
        wrong = [360 // n, 180 * (n - 2), 180 - 360 // n + 10, 180 * (n - 3) // n if (180 * (n - 3)) % n == 0 else ans - 15, ans + 15]
    elif kind == "외각":
        ans = 360 // n; pr = "정%s각형의 한 외각의 크기는?" % NM[n]
        wrong = [180 * (n - 2) // n, 180 // n if 180 % n == 0 else ans + 5, ans + 10, ans - 10 if ans > 10 else ans + 20, 360 // (n - 1) if 360 % (n - 1) == 0 else ans + 15]
    else:
        ans = 180 * (n - 2); pr = "%s각형의 내각의 크기의 합은?" % NM[n]
        wrong = [180 * n, 180 * (n - 1), 180 * (n - 3), 360 * (n - 2), 360]
    ch, a = mc(r, ans, wrong, fmt=D, lo=0)
    return dict(type="mc", prompt=pr, choices=ch, answer=a,
                why="내각의 합 180° × (n − 2), 외각의 합 360°. 정답 %d°." % ans, topic="다각형의 내각과 외각", level="하")


def q3(r):
    rr = r.randint(3, 12); th = r.choice([30, 40, 45, 60, 72, 90, 120, 135, 150, 210, 240, 270])
    if r.random() < 0.5:
        ans = F(rr * th, 180); pr = "반지름의 길이가 %d cm이고 중심각의 크기가 %d°인 부채꼴의 호의 길이는? (단위: cm)" % (rr, th)
        wrong = [F(rr * rr * th, 360), F(rr * th, 360), F(rr * th, 90), F(rr * th, 90), F(rr * (360 - th), 180)]
        why = "2π × %d × [[%d/360]] = %s" % (rr, th, pi_p(ans))
    else:
        ans = F(rr * rr * th, 360); pr = "반지름의 길이가 %d cm이고 중심각의 크기가 %d°인 부채꼴의 넓이는? (단위: cm^2)" % (rr, th)
        wrong = [F(rr * th, 180), F(rr * rr * th, 180), F(rr * th, 360), F(rr * rr * (360 - th), 360), ans * 2]
        why = "π × %d^2 × [[%d/360]] = %s" % (rr, th, pi_p(ans))
    ch, a = mc(r, ans, wrong, fmt=pi_s, lo=0)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, why=why, topic="부채꼴의 호의 길이와 넓이", level="하")


def q4(r):
    while True:
        al, be = r.randint(35, 80), r.randint(35, 80)
        if al + be >= 150:
            continue
        hA = 100 * math.sin(math.radians(be)) * math.sin(math.radians(al + be)) / math.sin(math.radians(al))   # 꼭짓점 A의 높이
        if hA > 75:
            continue
        x = r.randint(10, 30)
        k1, k2 = r.sample([1, 2, 3], 2)
        c1, c2 = al - k1 * x, al + be - k2 * x
        if abs(c1) <= 40 and abs(c2) <= 50 and c1 != 0 and c2 != 0:
            break
    B, C = (0, 0), (100, 0)
    gm = 180 - al - be
    A = inter(B, (math.cos(math.radians(be)), -math.sin(math.radians(be))), C, (-math.cos(math.radians(gm)), -math.sin(math.radians(gm))))
    Dd = (150, 0)
    assert near(angle_at(A, B, C), al) and near(angle_at(B, A, C), be) and near(angle_at(C, A, Dd), al + be)
    body = poly([A, B, C]) + ln(C, Dd) + arc_mark(A, B, C, 14) + tx(((A[0] * 0.45 + B[0] * 0.55 + A[0] * 0.45 + C[0] * 0.55) / 2, A[1] * 0.45 + 3), ex(k1, c1), 9) + arc_mark(B, A, C, 14, D(be), 26, size=9) \
        + arc_mark(C, A, Dd, 14, ex(k2, c2), 34, size=9) + tx((A[0], A[1] - 9), "A", 10) + tx((B[0] - 6, 8), "B", 10) + tx((C[0], 10), "C", 10) + tx((Dd[0], 10), "D", 10)
    fig = fit([A, B, C, Dd, (Dd[0] + 20, 0), (0, 8), (A[0], A[1] - 8), (-6, 0)], body, pad=12, maxw=210, maxh=115)
    wrong = [F(c2 - c1 - be, k1 - k2) if (c2 - c1 - be) % (k1 - k2) == 0 and F(c2 - c1 - be, k1 - k2) != x else x + 3, F(180 - be - c1 - c2, k1 + k2) if (180 - be - c1 - c2) % (k1 + k2) == 0 else x + 7, x - 5, x + 5, x + 10]
    wrong = [w for w in wrong if F(w) > 0]
    ch, a = mc(r, x, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림의 삼각형 ABC에서 x의 값은? (단, 점 D는 변 BC의 연장선 위의 점)", figure=fig, choices=ch, answer=a,
                why="삼각형의 한 외각의 크기는 이웃하지 않는 두 내각의 크기의 합: %s = %s + %d°, x = %d." % (ex(k2, c2), ex(k1, c1), be, x),
                topic="삼각형의 외각", level="하")


def q5(r):
    n = r.randint(6, 15)
    a, b = n - 3, n - 2
    S = a + b
    head = "어떤 다각형의 한 꼭짓점에서 그을 수 있는 대각선의 개수를 a, 이때 생기는 삼각형의 개수를 b라 하자. a + b = %d일 때, " % S
    if r.random() < 0.5:
        ans = dg(n)
        wrong = [dg(n + 1), dg(n - 1), n * (n - 3), S * (S - 3) // 2 if S > 3 else ans + 5, ans + n]
        ch, an = mc(r, ans, wrong, lo=0)
        return dict(type="mc", prompt=head + "이 다각형의 대각선의 개수는?",
                    choices=ch, answer=an, why="n각형이면 a = n − 3, b = n − 2이므로 2n − 5 = %d, n = %d. 대각선 %d × %d ÷ 2 = %d개." % (S, n, n, n - 3, ans),
                    topic="다각형의 대각선", level="중")
    ans = 180 * (n - 2)
    ch, an = mc(r, ans, [180 * (n - 3), 180 * (n - 1), 180 * n, 180 * (S - 2), 180 * (n - 4)], fmt=D, lo=0)
    return dict(type="mc", prompt=head + "이 다각형의 내각의 크기의 합은?",
                choices=ch, answer=an, why="n각형이면 a = n − 3, b = n − 2이므로 2n − 5 = %d, n = %d. 내각의 크기의 합 180° × (%d − 2) = %d°." % (S, n, n, ans),
                topic="다각형의 대각선과 내각", level="중")


def q6(r):
    while True:
        a, c = r.sample([20, 30, 36, 40, 45, 60, 72, 80, 90, 100, 120, 135, 150], 2)
        L = r.randint(2, 15)
        kind = r.choice(["호의 길이", "넓이"])
        ans = F(L * c, a)
        if ans.denominator == 1 and ans != L:
            break
    un = "cm" if kind == "호의 길이" else "cm^2"
    wrong = [F(L * a, c), ans + L, F(L * c, a) * 2, L + c - a if L + c - a > 0 else ans + 3, ans - 1 if ans > 1 else ans + 4]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="한 원에서 ∠AOB = %d°, ∠COD = %d°이고 부채꼴 AOB의 %s가 %d %s일 때, 부채꼴 COD의 %s는? (단, 점 O는 원의 중심, 단위: %s)" % (a, c, kind, L, un, kind, un),
                choices=ch, answer=an, why="부채꼴의 %s는 중심각의 크기에 정비례: %d : %d = %d : x, x = %s." % (kind, a, c, L, plain(ans)), topic="중심각과 호·넓이", level="중")


CIR_T = ["한 원에서 중심각의 크기가 같은 두 부채꼴의 호의 길이는 같다.", "한 원에서 부채꼴의 넓이는 중심각의 크기에 정비례한다.",
         "한 원에서 길이가 같은 두 현에 대한 중심각의 크기는 같다.", "반원은 부채꼴이면서 활꼴이다.", "한 원에서 가장 긴 현은 지름이다.",
         "한 원에서 부채꼴의 호의 길이는 중심각의 크기에 정비례한다.", "한 원에서 크기가 같은 두 중심각에 대한 현의 길이는 같다.", "원의 중심을 지나는 현은 그 원의 지름이다."]
CIR_F = ["한 원에서 현의 길이는 중심각의 크기에 정비례한다.", "한 원에서 중심각의 크기가 2배가 되면 현의 길이도 2배가 된다.",
         "부채꼴의 넓이는 반지름의 길이에 정비례한다.", "현과 호로 이루어진 도형을 부채꼴이라 한다.", "한 원에서 부채꼴의 호의 길이는 반지름의 길이와 항상 같다.",
         "한 원에서 호의 길이가 2배가 되면 그 호에 대한 현의 길이도 2배가 된다.", "두 반지름과 호로 이루어진 도형을 활꼴이라 한다.", "한 원에서 부채꼴의 넓이는 현의 길이에 정비례한다."]


def q7(r):
    box, opts, a, key = bogi(r, CIR_T, CIR_F)
    return dict(type="mc", prompt="원과 부채꼴에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?", box=box, choices=opts, answer=a,
                why="호의 길이·넓이는 중심각에 정비례, 현의 길이는 정비례하지 않는다. 정답: %s" % key, topic="부채꼴의 성질", level="중")


def q8(r):
    n = r.choice([5, 6, 8, 9, 10, 12, 15, 18, 20])
    g = gcd(n - 2, 2)
    p, q = (n - 2) // g, 2 // g
    assert F(180 * (n - 2), n) / F(360, n) == F(p, q)
    kind = r.choice(["대각선", "꼭짓점"])
    if kind == "대각선":
        ans = dg(n); wh = "대각선의 개수"; wrong = [n * (n - 3), dg(n + 1), dg(n - 1), n - 3, dg(n) + n]
    else:
        ans = 180 * (n - 2); wh = "내각의 크기의 합"; wrong = [180 * n, 180 * (n - 1), 180 * (n - 3), 360 * n // 2 + 180, 360]
    ch, a = mc(r, ans, wrong, fmt=(D if kind != "대각선" else None) or fs, lo=0)
    return dict(type="mc", prompt="한 내각의 크기와 한 외각의 크기의 비가 %d : %d인 정다각형의 %s%s?" % (p, q, wh, "는" if kind == "대각선" else "은"), choices=ch, answer=a,
                why="한 외각 = 180° × [[%d/%d]] = %s°이므로 정%s각형(n = 360 ÷ %s = %d). 정답 %s%s." % (q, p + q, plain(F(180 * q, p + q)), NM[n], plain(F(180 * q, p + q)), n, plain(ans), "개" if kind == "대각선" else "°"),
                topic="정다각형의 내각과 외각", level="중")


def q9(r):
    while True:
        arcs = [2 * r.randint(25, 47) for _ in range(4)]
        arcs.append(360 - sum(arcs))
        if 50 <= arcs[4] <= 94:
            break
    # 원 위의 다섯 점 P0..P4 (호 P_i P_{i+1} = arcs[i]). 별의 꼭짓점 P_i의 각 = 호 P_{i+2}P_{i+3}의 절반(원주각)
    O = (0, 0); R = 60
    ang = [90]
    for a_ in arcs[:-1]:
        ang.append(ang[-1] - a_)
    P = [pol(O, R, t) for t in ang]
    tips = [angle_at(P[i], P[(i + 2) % 5], P[(i + 3) % 5]) for i in range(5)]
    assert near(sum(tips), 180) and all(near(t, round(t)) for t in tips)
    tips = [round(t) for t in tips]
    xi = r.randrange(5)
    ans = tips[xi]
    body = "".join(ln(P[i], P[(i + 2) % 5]) for i in range(5))
    for i in range(5):
        body += arc_mark(P[i], P[(i + 2) % 5], P[(i + 3) % 5], 12, "x" if i == xi else D(tips[i]), 24, size=9)
    body += "".join(tx(pol(O, R + 9, ang[i]), "ABCDE"[i], 10) for i in range(5))
    fig = fit(P + [pol(O, R + 12, t) for t in range(0, 360, 30)], body, pad=6, maxw=150, maxh=125)
    s_o = sum(tips) - ans
    wrong = [360 - s_o if 0 < 360 - s_o < 180 else ans + 20, s_o - 180 if s_o > 180 else ans + 10, ans + 10, ans - 10, 540 - s_o if 0 < 540 - s_o < 180 else ans + 5]
    ch, a = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림에서 ∠x의 크기는?", figure=fig, choices=ch, answer=a,
                why="삼각형의 외각의 성질을 두 번 쓰면 별 모양의 다섯 꼭짓점의 각의 합은 180°. ∠x = 180° − %d° = %d°." % (s_o, ans),
                topic="삼각형의 외각의 활용", level="상")


def q10(r):
    while True:
        th = r.randint(60, 110)
        al = r.randint(25, 180 - th - 25); ga = r.randint(25, 180 - th - 25)
        be, de = 180 - th - al, 180 - th - ga
        if len({al, be, ga, de}) == 4:
            break
    O = (0, 0)
    # 삼각형 OAB: ∠AOB = th, ∠OAB = al, ∠OBA = be (사인법칙으로 길이), 삼각형 OCD는 맞꼭지각 위치
    oa = 50 * math.sin(math.radians(be)) / math.sin(math.radians(th)) * 1.0
    ob = 50 * math.sin(math.radians(al)) / math.sin(math.radians(th))
    A = pol(O, oa * 1.4, 90 + th / 2); B = pol(O, ob * 1.4, 90 - th / 2)
    oc = 45 * math.sin(math.radians(de)) / math.sin(math.radians(th)); od = 45 * math.sin(math.radians(ga)) / math.sin(math.radians(th))
    C = pol(O, oc * 1.4, 270 + th / 2); Dd = pol(O, od * 1.4, 270 - th / 2)
    # A–O–C, B–O–D 가 일직선이 되도록: A(90+th/2) ↔ C(270+th/2) 반대 방향, B(90−th/2) ↔ D(270−th/2)
    assert near(angle_at(A, O, B), al) and near(angle_at(B, O, A), be) and near(angle_at(C, O, Dd), ga) and near(angle_at(Dd, O, C), de)
    xi = r.randrange(4)
    vals = [al, be, ga, de]
    ans = vals[xi]
    L = [D(v) for v in vals]; L[xi] = "x"
    body = poly([A, B, Dd, C]) + ln(A, C) + ln(B, Dd)
    body = ln(A, B) + ln(C, Dd) + ln(A, C) + ln(B, Dd)
    body += arc_mark(A, O, B, 12, L[0], 24, size=9) + arc_mark(B, O, A, 12, L[1], 24, size=9) + arc_mark(C, O, Dd, 12, L[2], 24, size=9) + arc_mark(Dd, O, C, 12, L[3], 24, size=9)
    body += lab(A, O, "A", 8) + lab(B, O, "B", 8) + lab(C, O, "C", 8) + lab(Dd, O, "D", 8)
    fig = fit([A, B, C, Dd], body, pad=14, maxw=160, maxh=120)
    pair = {0: 1, 1: 0, 2: 3, 3: 2}
    wrong = [180 - ans, vals[pair[xi]], abs(vals[2] - vals[3]) if xi < 2 else abs(vals[0] - vals[1]), ans + 10, ans - 10]
    ch, a = mc(r, ans, [w for w in wrong if w > 0], fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림에서 두 선분 AC, BD가 한 점에서 만날 때, ∠x의 크기는?", figure=fig, choices=ch, answer=a,
                why="맞꼭지각의 크기가 같으므로 두 삼각형에서 ∠A + ∠B = ∠C + ∠D (= 180° − 맞꼭지각): %d° + %d° = %d° + %d°. ∠x = %d°." % (al, be, ga, de, ans),
                topic="삼각형의 내각의 활용", level="상")


def q11(r):
    while True:
        R, rr = r.sample(range(3, 13), 2)
        if R < rr:
            R, rr = rr, R
        th = r.choice([60, 72, 90, 120, 135, 150])
        co = F((R + rr) * th, 180)
        if co.denominator <= 3 and rr * 20 >= R * 9:          # 안쪽 반지름이 너무 작으면 각 표시가 색칠한 부분과 겹친다
            break
    k = 2 * (R - rr)
    ans = (co, k)
    wrong = [(co, 0), (co, 2 * (R + rr)), (F(R * th, 180), k), (F(2 * (R + rr) * th, 180), k), (co, R - rr), (F((R * R - rr * rr) * th, 360), k)]
    ch, a = mc(r, ans, wrong, fmt=lambda t: pc(*t))
    O = (0, 0); s = 70 / R
    p1, p2, p3, p4 = pol(O, R * s, 90 - th / 2 + th), pol(O, R * s, 90 - th / 2), pol(O, rr * s, 90 - th / 2), pol(O, rr * s, 90 + th / 2)
    a0, a1 = 90 + th / 2, 90 - th / 2
    lg = 1 if th > 180 else 0
    path = 'M%.1f,%.1f A%.1f,%.1f 0 %d,1 %.1f,%.1f L%.1f,%.1f A%.1f,%.1f 0 %d,0 %.1f,%.1f Z' % (p1[0], p1[1], R * s, R * s, lg, p2[0], p2[1], p3[0], p3[1], rr * s, rr * s, lg, p4[0], p4[1])
    body = '<path d="%s" fill="#ddd" stroke="#000" stroke-width="1"/>' % path + ln(O, p4, dash=True, w=0.6) + ln(O, p3, dash=True, w=0.6) \
        + arc_mark(O, p3, p4, 9, D(th), 20, size=9) + tx((0, 8), "O", 10)
    fig = fit([(0, 10), p1, p2, pol(O, R * s, 90)], body, pad=10, maxw=150, maxh=95)
    return dict(type="mc", prompt="오른쪽 그림은 중심이 O로 같고 반지름의 길이가 각각 %d cm, %d cm인 두 부채꼴(중심각 %d°)로 만든 도형이다. 색칠한 부분의 둘레의 길이는? (단위: cm)" % (R, rr, th),
                figure=fig, choices=ch, answer=a,
                why="큰 호 %s + 작은 호 %s + 선분 2 × (%d − %d) = %s." % (pcp(F(R * th, 180)), pcp(F(rr * th, 180)), R, rr, pcp(co, k)), topic="색칠한 부분의 둘레", level="상")


def q12(r):
    while True:
        a = r.choice([20, 24, 30, 36, 40, 45, 50, 54, 60, 70, 72])
        L = r.randint(2, 12)
        ans = F(L * (180 - 2 * a), a)
        if ans.denominator == 1 and ans > 0:
            break
    O = (0, 0); R = 70
    A, B = pol(O, R, 180), pol(O, R, 0)
    Dd, C = pol(O, R, a), pol(O, R, 2 * a)
    v1, v2 = (C[0] - A[0], C[1] - A[1]), (Dd[0] - O[0], Dd[1] - O[1])
    assert abs(v1[0] * v2[1] - v1[1] * v2[0]) < 1e-6 and near(angle_at(O, A, C), 180 - 2 * a)
    body = '<path d="M%.1f,0 A%d,%d 0 0,1 %.1f,0" fill="none" stroke="#000"/>' % (A[0], R, R, B[0]) + ln(A, B) + ln(A, C) + ln(O, Dd) \
        + arc_mark(O, B, Dd, 12, D(a), 24, size=9) + tx((A[0] - 8, 4), "A", 10) + tx((B[0] + 8, 4), "B", 10) + tx((0, 9), "O", 10) \
        + lab(C, O, "C", 9) + lab(Dd, O, "D", 9)
    fig = fit([A, B, (0, -R), (0, 12), (A[0] - 10, 0), (B[0] + 10, 0), (C[0], C[1] - 8), (Dd[0] + 8, Dd[1] - 8)], body, pad=12, maxw=180, maxh=110)
    wrong = [F(L * (180 - a), a), F(L * 2 * a, a) if F(L * 2 * a, a) != ans else ans + 2, F(L * (180 - 2 * a), 2 * a), ans + L, L * 2 if L * 2 != ans else ans + 1]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 선분 AB를 지름으로 하는 반원 O에서 AC // OD이고 ∠BOD = %d°이다. 호 BD의 길이가 %d cm일 때, 호 AC의 길이는? (단위: cm)" % (a, L),
                figure=fig, choices=ch, answer=an,
                why="AC // OD이므로 ∠OAC = ∠BOD = %d°(동위각). OA = OC이므로 ∠OCA = %d°, ∠AOC = %d°. %d : %d = %d : (호 AC), 호 AC = %s." % (a, a, 180 - 2 * a, a, 180 - 2 * a, L, plain(ans)),
                topic="중심각과 호의 길이", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    n = r.choice([n for n in range(5, 25) if 360 % n == 0])
    e = 360 // n
    ans = dg(n)
    kind = r.randrange(4)
    if kind >= 2 and n <= 12:
        what, val = ("외각", e) if kind == 2 else ("내각", 180 - e)
        return dict(type="short", prompt="대각선의 개수가 %d인 정다각형의 한 %s의 크기를 구하시오." % (ans, what), answer=str(val), accept=[str(val), "%d°" % val, "%d도" % val], unit="°",
                    why="n(n − 3) ÷ 2 = %d에서 n = %d이므로 정%s각형. 한 외각 360° ÷ %d = %d°%s." % (ans, n, NM[n], n, e, "" if kind == 2 else ", 한 내각 180° − %d° = %d°" % (e, val)),
                    topic="정다각형의 대각선과 내각·외각", level="중")
    pr = ("한 외각의 크기가 %d°인 정다각형의 대각선의 개수를 구하시오." % e) if kind % 2 == 0 else ("한 내각의 크기가 %d°인 정다각형의 대각선의 개수를 구하시오." % (180 - e))
    return dict(type="short", prompt=pr, answer=str(ans), accept=[str(ans), "%d개" % ans], unit="개",
                why="360° ÷ %d° = %d이므로 정%s각형. 대각선 %d × %d ÷ 2 = %d개." % (e, n, NM.get(n, str(n)), n, n - 3, ans), topic="정다각형의 외각과 대각선", level="중")


def s14(r):
    while True:
        rr = r.randint(3, 12); th = r.choice([30, 40, 45, 60, 72, 80, 90, 100, 120, 135, 144, 150])
        arc = F(rr * th, 180)
        if arc.denominator <= 2:
            break
    area = F(rr * rr * th, 360)
    assert area == F(1, 2) * rr * arc
    pr = "반지름의 길이가 %d cm이고 호의 길이가 %s cm인 부채꼴의 중심각의 크기와 넓이를 각각 구하시오. (풀이 과정을 쓰시오.)" % (rr, pi_s(arc))
    return dict(type="essay", prompt=pr, answer="중심각 %d°, 넓이 %s cm^2" % (th, pi_p(area)), h=42,
                model="중심각을 x°라 하면 2π × %d × [[x/360]] = %s, x = %d. 넓이 = π × %d^2 × [[%d/360]] = %s (cm^2). (또는 [[1/2]] × %d × %s = %s)" % (
                    rr, pi_p(arc), th, rr, th, pi_p(area), rr, pi_p(arc), pi_p(area)),
                keyPoints=["호의 길이 식", "중심각 %d°" % th, "넓이 %s" % pi_p(area)],
                rubric=[{"text": "호의 길이를 이용한 식을 세움", "points": 3}, {"text": "중심각 %d°" % th, "points": 2},
                        {"text": "넓이 %s cm^2" % pi_p(area), "points": 3}], topic="부채꼴의 중심각과 넓이", level="중상")


def s15(r):
    n = r.choice([7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20])
    S = 180 * (n - 2)
    ans2 = dg(n)
    cond = r.choice(["내각의 크기의 합이 %d°인 다각형" % S, "내각의 크기의 합과 외각의 크기의 합을 더하면 %d°인 다각형" % (S + 360)])
    pr = ("%s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 다각형은 몇 각형인지 구하시오.\n"
          "(2) 이 다각형의 한 꼭짓점에서 그을 수 있는 대각선의 개수와 대각선 전체의 개수를 각각 구하시오.") % cond
    return dict(type="essay", prompt=pr, answer="(1) %s각형 (2) %d개, %d개" % (NM[n], n - 3, ans2), h=46,
                model=("외각의 합은 360°이므로 내각의 합은 %d° − 360° = %d°. " % (S + 360, S) if "외각" in cond else "") + "(1) 180° × (n − 2) = %d°에서 n − 2 = %d, n = %d이므로 %s각형. (2) 한 꼭짓점에서 %d − 3 = %d개, 전체 %d × %d ÷ 2 = %d개." % (S, n - 2, n, NM[n], n, n - 3, n, n - 3, ans2),
                keyPoints=["180(n − 2) = %d" % S, "%s각형" % NM[n], "%d개" % (n - 3), "%d개" % ans2],
                rubric=[{"text": "내각의 합 공식으로 식 180°(n − 2) = %d°" % S, "points": 3}, {"text": "(1) %s각형" % NM[n], "points": 2},
                        {"text": "한 꼭짓점에서 그은 대각선 %d개" % (n - 3), "points": 2}, {"text": "대각선 전체 %d개" % ans2, "points": 3}],
                topic="다각형의 내각과 대각선", level="상")


def s16(r):
    a = r.choice([2, 4, 6, 8, 10, 12, 14, 16])
    kind = r.choice(["leaf", "semi", "arb"])
    s = 90
    if kind == "leaf":
        per = (F(a), 0); area = (F(a * a, 2), -a * a)
        A, B, C, Dd = (0, 0), (0, s), (s, s), (s, 0)
        body = poly([A, B, C, Dd]) + '<path d="M0,0 A%d,%d 0 0,0 %d,%d A%d,%d 0 0,0 0,0 Z" fill="#ccc" stroke="#000"/>' % (s, s, s, s, s, s) \
            + tx((-8, -6), "A", 10) + tx((-8, s + 8), "B", 10) + tx((s + 8, s + 8), "C", 10) + tx((s + 8, -6), "D", 10) + tx((s / 2, s + 11), "%d cm" % a, 10)
        fig = fit([A, B, C, Dd, (0, s + 16), (-12, -10), (s + 12, 0)], body, pad=10, maxw=125, maxh=120)
        desc = "한 변의 길이가 %d cm인 정사각형 ABCD에서 점 B, D를 각각 중심으로 하고 반지름이 정사각형의 한 변인 두 사분원을 그린 것이다" % a
        mper = "색칠한 부분의 둘레는 두 사분원의 호의 길이의 합: 2 × (2π × %d × [[1/4]]) = %s (cm)." % (a, pcp(*per))
        marea = "색칠한 부분의 넓이 = (사분원 넓이) × 2 − (정사각형 넓이) = 2 × (π × %d^2 × [[1/4]]) − %d^2 = %s (cm^2)." % (a, a, pcp(*area))
        rb = [{"text": "둘레가 두 호의 길이의 합임을 앎", "points": 2}, {"text": "(1) 둘레 %s cm" % pcp(*per), "points": 3},
              {"text": "넓이 = 사분원 2개 − 정사각형 으로 식을 세움", "points": 5}, {"text": "(2) 넓이 %s cm^2" % pcp(*area), "points": 4}]
    elif kind == "arb":
        per = (F(2 * a), 0); area = (F(a * a, 4), 0)
        h_ = s / 2
        body = '<path d="M%d,0 A%d,%d 0 0,1 %d,0 A%g,%g 0 0,0 0,0 A%g,%g 0 0,0 %d,0 Z" fill="#ccc" stroke="#000"/>' % (-s, s, s, s, h_, h_, h_, h_, -s) \
            + ln((-s, 0), (s, 0), w=0.7) + tx((-s - 8, 4), "A", 10) + tx((s + 8, 4), "B", 10) + tx((0, 11), "O", 10) + tx((s / 2, 12), "%d cm" % a, 10)
        fig = fit([(-s - 10, 0), (s + 10, 0), (0, -s), (0, 16)], body, pad=10, maxw=170, maxh=110)
        desc = "선분 AB를 지름으로 하는 반원 안에 선분 AO, OB를 각각 지름으로 하는 두 반원을 그린 것이다. 점 O는 선분 AB의 중점이고 OB = %d cm이다" % a
        mper = "둘레 = 큰 반원의 호 π × %d = %s + 작은 반원의 호 2개 2 × (π × %d × [[1/2]]) = %s 이므로 %s (cm)." % (a, pi_p(a), a, pi_p(a), pcp(*per))
        marea = "넓이 = (큰 반원 넓이) − (작은 반원 넓이) × 2 = π × %d^2 × [[1/2]] − 2 × (π × %d^2 × [[1/2]]) = %s − %s = %s (cm^2)." % (a, a // 2, pi_p(F(a * a, 2)), pi_p(F(a * a, 4)), pcp(*area))
        rb = [{"text": "둘레가 큰 반원의 호 + 작은 반원의 호 2개임을 앎", "points": 2}, {"text": "(1) 둘레 %s cm" % pcp(*per), "points": 3},
              {"text": "넓이 = 큰 반원 − 작은 반원 2개 로 식을 세움", "points": 5}, {"text": "(2) 넓이 %s cm^2" % pcp(*area), "points": 4}]
    else:
        per = (F(2 * a), 2 * a); area = (F(a * a, 2), 0)
        O = (0, s)
        body = '<path d="M0,0 A%d,%d 0 0,1 %d,%d L0,%d Z" fill="#ccc" stroke="#000"/>' % (s, s, s, s, s) \
            + '<path d="M0,%d A%g,%g 0 0,0 0,0" fill="#fff" stroke="#000"/>' % (s, s / 2, s / 2) \
            + tx((-8, s + 6), "O", 10) + tx((-8, -4), "A", 10) + tx((s + 8, s + 4), "B", 10) + tx((s / 2, s + 11), "%d cm" % (2 * a), 10)
        fig = fit([(0, 0), (s, s), (0, s + 16), (-14, -8), (s + 12, 0)], body, pad=10, maxw=125, maxh=120)
        desc = "반지름의 길이가 %d cm이고 중심각의 크기가 90°인 부채꼴 AOB에서 반지름 OA를 지름으로 하는 반원을 그린 것이다" % (2 * a)
        mper = "둘레 = 부채꼴의 호 2π × %d × [[1/4]] = %s + 반원의 호 π × %d = %s + 선분 OB %d = %s (cm)." % (2 * a, pi_p(a), a, pi_p(a), 2 * a, pcp(*per))
        marea = "넓이 = (부채꼴 넓이) − (반원 넓이) = π × %d^2 × [[1/4]] − π × %d^2 × [[1/2]] = %s − %s = %s (cm^2)." % (2 * a, a, pi_p(a * a), pi_p(F(a * a, 2)), pcp(*area))
        rb = [{"text": "둘레가 부채꼴의 호 + 반원의 호 + 반지름 한 개임을 앎", "points": 2}, {"text": "(1) 둘레 %s cm" % pcp(*per), "points": 3},
              {"text": "넓이 = 부채꼴 − 반원 으로 식을 세움", "points": 5}, {"text": "(2) 넓이 %s cm^2" % pcp(*area), "points": 4}]
    pr = ("오른쪽 그림은 %s. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 색칠한 부분의 둘레의 길이를 구하시오.\n(2) 색칠한 부분의 넓이를 구하시오.") % desc
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) %s cm (2) %s cm^2" % (pcp(*per), pcp(*area)), h=60,
                model="(1) " + mper + " (2) " + marea, keyPoints=["(1) %s" % pcp(*per), "(2) %s" % pcp(*area)], rubric=rb,
                topic="색칠한 부분의 둘레와 넓이", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
