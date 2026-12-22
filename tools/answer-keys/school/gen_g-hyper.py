#!/usr/bin/env python3
"""기하-03 쌍곡선(g-hyper) — ③ 응용 학교 시험형 20회분 (2층 기하팀, 2026-12-22).
범위: 쌍곡선의 정의(두 초점까지 거리의 차), 표준형, 초점·꼭짓점·주축·점근선, 평행이동, 정의를 이용한 길이·넓이. (타원은 앞 단원이라 써도 된다.)
접선과 '이차곡선과 직선의 위치 관계'는 다음 단원(g-conic)이므로 넣지 않는다.
정답은 Fraction/정확한 무리수(S)로 계산하고, 좌표를 직접 잡아 두 초점까지 거리의 차를 다시 계산해 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_lib import *
META = dict(unit="g-hyper", tag="기하-03", title="쌍곡선", grade="기하·미적분2")

HTRI = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13)]
HYP_AC = [(a, c * c - a * a, c) for a in range(2, 7) for c in range(a + 1, 9) if 2 <= c * c - a * a <= 50]        # 주축의 반 a, 다른 분모 B, c 정수
HYP_SQ = [(a, b) for a in range(2, 8) for b in range(2, 8) if a != b]


def H(A, B, yf):
    """주축 쪽 분모 A, 다른 분모 B. yf 이면 초점이 y축 위: x^2/B − y^2/A = −1"""
    return hyp(B, A, -1) if yf else hyp(A, B)


def chk_hyp(A, B):
    """x^2/A − y^2/B = 1 위의 점에서 |PF − PF′| = 2√A"""
    a, c = math.sqrt(A), math.sqrt(A + B)
    for t in (0.2, 0.7, 1.3, -0.9):
        x, y = a * math.cosh(t), math.sqrt(B) * math.sinh(t)
        assert abs(abs(math.hypot(x - c, y) - math.hypot(x + c, y)) - 2 * a) < 1e-9
    return True


def near_pt(a, B, c, d):
    """오른쪽 가지 위에서 PF = d (F(c,0)) 인 점의 x좌표, y^2 — 정의 검산용"""
    A = a * a
    x = F(a * (d + a), c)
    y2 = B * (x * x / A - 1)
    assert x >= a and y2 >= 0 and (x - c) ** 2 + y2 == d * d and (x + c) ** 2 + y2 == (d + 2 * a) ** 2
    return x, y2


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, B, c = r.choice(HYP_AC); A = a * a; yf = r.random() < 0.4; chk_hyp(A, B)
    ans = 2 * c
    ch, k = mcn(r, ans, [c, 4 * c, 2 * a, A + B, 2 * c + 2, 2 * c - 2, 2 * (c - a)], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s의 두 초점 사이의 거리는?" % H(A, B, yf), choices=ch, answer=k,
                why="c^2 = %d + %d = %d에서 c = %d. 두 초점 사이의 거리는 2c = %d." % (A, B, c * c, c, ans), topic="쌍곡선의 초점", level="하")


def q2(r):
    a, b = r.choice(HYP_SQ); A, B = a * a, b * b; yf = r.random() < 0.5; chk_hyp(A, B)
    ans = 2 * a
    ch, k = mcn(r, ans, [a, 2 * b, b, A, 4 * a, 2 * a + 2 * b, a + b], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s의 주축의 길이는?" % H(A, B, yf), choices=ch, answer=k,
                why="초점이 %s축 위에 있는 쌍곡선이므로 꼭짓점은 %s. 주축의 길이는 2 × %d = %d." % ("y" if yf else "x", "(0, ±%d)" % a if yf else "(±%d, 0)" % a, a, ans),
                topic="쌍곡선의 주축", level="하")


def q3(r):
    while True:
        a, b = r.choice(HYP_SQ)
        if gcd(a, b) == 1 or r.random() < 0.3:
            break
    A, B = a * a, b * b; yf = r.random() < 0.5
    m = F(a, b) if yf else F(b, a)                    # 점근선의 기울기(양수)
    # 검산: 점근선 위의 점 (t, mt) 는 x^2/· − y^2/· = 0 을 만족
    X2, Y2 = (B, A) if yf else (A, B)
    assert F(1, X2) - m * m / Y2 == 0
    ans = m if m.denominator > 1 else int(m)
    ch, k = mc(r, ans, [1 / m, m * m, 1 / (m * m), F(A, B) + 1, 2 * m, m / 2, F(a + b, a), F(1, 2), F(3, 2), F(2), F(1, 3)], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s의 점근선의 방정식이 y = kx, y = −kx일 때, 양수 k의 값은?" % H(A, B, yf), choices=ch, answer=k,
                why="우변을 0으로 놓으면 [[x^2/%d]] = [[y^2/%d]]에서 y = ±%sx. k = %s." % (X2, Y2, co(m), plain(m)), topic="쌍곡선의 점근선", level="하")


def q4(r):
    a, b, c = r.choice(HTRI); yf = r.random() < 0.4
    # 주축의 반 a, 다른 쪽 b. 점근선 기울기: x축 초점이면 b/a, y축 초점이면 a/b
    m = F(a, b) if yf else F(b, a)
    assert a * a + b * b == c * c
    ans = 2 * a
    f = "(0, %d)" % c if yf else "(%d, 0)" % c
    ms = co(m)
    ch, k = mcn(r, ans, [a, 2 * b, 2 * c, b, a + b, 2 * c - 2 * a, 2 * c - 2 * b], lo=0)
    return dict(type="mc", prompt="두 점근선의 방정식이 y = %sx, y = −%sx이고 한 초점의 좌표가 %s인 쌍곡선의 주축의 길이는?" % (ms, ms, f), choices=ch, answer=k,
                why=("초점이 y축 위에 있으므로 [[x^2/p^2]] − [[y^2/q^2]] = −1 꼴이고 [[q/p]] = %s, p^2 + q^2 = %d에서 p = %d, q = %d. 주축의 길이 2q = %d." % (plain(m), c * c, b, a, ans)) if yf else
                    ("[[x^2/p^2]] − [[y^2/q^2]] = 1 꼴이고 [[q/p]] = %s, p^2 + q^2 = %d에서 p = %d, q = %d. 주축의 길이 2p = %d." % (plain(m), c * c, a, b, ans)),
                topic="점근선과 초점", level="중")


def q5(r):
    a, B, c = r.choice([x for x in HYP_AC if x[0] >= 2]); A = a * a
    d = r.randint(c - a + 1, c + a + 4)
    near_pt(a, B, c, d)
    ans = d + 2 * a
    ch, k = mcn(r, ans, [d - 2 * a if d > 2 * a else d + a + c, d + a, d + 2 * c, 2 * a, d + c, d + 4 * a], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s의 두 초점 중 x좌표가 양수인 것을 F, 음수인 것을 F%s이라 하자. 쌍곡선 위의 점 P가 제1사분면 위에 있고 %s = %d일 때, 선분 PF%s의 길이는?"
                % (hyp(A, B), P_, ov("PF"), d, P_), choices=ch, answer=k,
                why="P는 F에 가까운 가지 위에 있으므로 PF′ − PF = (주축의 길이) = %d. PF′ = %d + %d = %d." % (2 * a, d, 2 * a, ans), topic="쌍곡선의 정의", level="중")


def q6(r):
    a, B, c = r.choice(HYP_AC); A = a * a; yf = r.random() < 0.4; chk_hyp(A, B)
    fo = "F(0, %d), F%s(0, −%d)" % (c, P_, c) if yf else "F(%d, 0), F%s(−%d, 0)" % (c, P_, c)
    form = "[[x^2/a^2]] − [[y^2/b^2]] = −1" if yf else "[[x^2/a^2]] − [[y^2/b^2]] = 1"
    X2, Y2 = (B, A) if yf else (A, B)
    ask = r.choice(["a^2", "b^2"])
    ans = X2 if ask == "a^2" else Y2
    ch, k = mcn(r, ans, [A, B, c * c, A + c * c, 4 * A, c * c - 2 * a if c * c > 2 * a else 1, B + 1, B - 1], lo=0)
    return dict(type="mc", prompt="두 초점 %s에서의 거리의 차가 %d인 쌍곡선의 방정식이 %s일 때, %s의 값은? (단, a > 0, b > 0)" % (fo, 2 * a, form, ask), choices=ch, answer=k,
                why="거리의 차 %d%s 주축의 길이이므로 주축의 길이의 반은 %d, 제곱은 %d. 다른 쪽 분모는 c^2 − %d = %d − %d = %d. 따라서 a^2 = %d, b^2 = %d."
                    % (2 * a, ga(2 * a), a, A, A, c * c, A, B, X2, Y2), topic="쌍곡선의 방정식", level="중")


def q7(r):
    a, B, c = r.choice(HYP_AC); A = a * a; yf = r.random() < 0.4; chk_hyp(A, B)
    fo = "(0, %d)" % c if yf else "(%d, 0)" % c
    eq = ("[[x^2/k]] − [[y^2/%d]] = −1" % A) if yf else ("[[x^2/%d]] − [[y^2/k]] = 1" % A)
    ch, k = mcn(r, B, [c * c + A, c * c, c - a, c + A, B + A, 2 * B, B + 2, B - 2], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s의 한 초점의 좌표가 %s일 때, 양수 k의 값은?" % (eq, fo), choices=ch, answer=k,
                why="%d + k = %d^2에서 k = %d." % (A, c, B), topic="쌍곡선의 초점", level="중")


def q8(r):
    while True:
        a, b = r.choice(HYP_SQ)
        if a >= 2 and b >= 2:
            break
    A, B = a * a, b * b; yf = r.random() < 0.4; chk_hyp(A, B)
    c = S.sqrt(A + B)
    m = F(a, b) if yf else F(b, a)
    focT = "두 초점의 좌표는 %s이다." % ("(0, %s), (0, −%s)" % (c, c) if yf else "(%s, 0), (−%s, 0)" % (c, c))
    focF = "두 초점의 좌표는 %s이다." % ("(%s, 0), (−%s, 0)" % (c, c) if yf else "(0, %s), (0, −%s)" % (c, c))
    asT = "점근선의 방정식은 y = %sx, y = −%sx이다." % (fs(m), fs(m))
    asF = "점근선의 방정식은 y = %sx, y = −%sx이다." % (fs(1 / m), fs(1 / m))
    axT, axF = "주축의 길이는 %d이다." % (2 * a), "주축의 길이는 %d이다." % (2 * b)
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    pairs = [(focT, focF), (asT, asF), (axT, axF)]
    lines = [p[0] if t else p[1] for p, t in zip(pairs, truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, ans = sets_mc(r, key)
    return dict(type="mc", prompt="쌍곡선 %s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % H(A, B, yf),
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]}, choices=opts, answer=ans,
                why="c^2 = %d + %d = %d. 초점은 %s축 위, 점근선 y = ±%sx, 주축의 길이 %d." % (A, B, A + B, "y" if yf else "x", co(m), 2 * a), topic="쌍곡선의 성질", level="중")


def q9(r):
    while True:
        a, b = r.choice([(x, y) for x in range(1, 5) for y in range(1, 5) if x != y])
        h, q = r.randint(-3, 3), r.randint(-3, 3)
        if h != 0 and q != 0:
            break
    yf = r.random() < 0.4
    # (x−h)^2/X2 − (y−q)^2/Y2 = ±1, 주축의 반 a
    X2, Y2 = (b * b, a * a) if yf else (a * a, b * b)
    sg = -1 if yf else 1
    g = gcd(X2, Y2); cx, cy = Y2 // g, X2 // g
    const = cx * h * h - cy * q * q - sg * X2 * Y2 // g
    eq = poly([(cx, "x^2"), (-cy, "y^2"), (-2 * cx * h, "x"), (2 * cy * q, "y"), (const, "")]) + " = 0"
    for t in (0.3, -0.8, 1.1):                                # 검산: 표준형 위의 점이 일반형을 만족
        if yf:
            x, y = h + math.sqrt(X2) * math.sinh(t), q + math.sqrt(Y2) * math.cosh(t)
        else:
            x, y = h + math.sqrt(X2) * math.cosh(t), q + math.sqrt(Y2) * math.sinh(t)
        assert abs(cx * x * x - cy * y * y - 2 * cx * h * x + 2 * cy * q * y + const) < 1e-7
    L = 2 * a
    ans = h + q + L
    ch, k = mcn(r, ans, [h + q + a, h + q + 2 * b, -h - q + L, h + q, h + q + a * a, h - q + L], lo=-100)
    return dict(type="mc", prompt="쌍곡선 %s의 중심의 좌표를 (a, b), 주축의 길이를 l이라 할 때, a + b + l의 값은?" % eq, choices=ch, answer=k,
                why="완전제곱식으로 고치면 [[%s/%d]] − [[%s/%d]] = %s. 중심 (%s, %s), 주축의 길이 %d이므로 a + b + l = %s." % (sqr("x", h), X2, sqr("y", q), Y2, "−1" if yf else "1", n(h), n(q), L, n(ans)),
                topic="쌍곡선의 평행이동", level="중상")


CONF = [(A, B, c, a) for A in range(6, 51) for c in range(2, 7) for B in [A - c * c] if B >= 2 for a in range(1, c) if c * c - a * a >= 2]


def q10(r):
    A, B, c, a = r.choice(CONF)                               # 타원 x^2/A + y^2/B = 1 (초점 (±c, 0)), 쌍곡선 주축 2a
    b2 = c * c - a * a
    chk_hyp(a * a, b2)
    assert A - B == a * a + b2
    ch, k = mcn(r, b2, [c * c + a * a, c * c, A - a * a, B - a * a if B > a * a else A + 1, b2 + 2, b2 - 1, a * a], lo=0)
    return dict(type="mc", prompt="타원 %s과 두 초점을 공유하고 주축의 길이가 %d인 쌍곡선의 방정식이 [[x^2/a^2]] − [[y^2/b^2]] = 1일 때, b^2의 값은? (단, a > 0, b > 0)" % (ell(A, B), 2 * a),
                choices=ch, answer=k,
                why="타원의 초점은 c^2 = %d − %d = %d에서 (±%d, 0). 쌍곡선에서 a = %d이고 a^2 + b^2 = %d이므로 b^2 = %d − %d = %d." % (A, B, c * c, c, a, c * c, c * c, a * a, b2),
                topic="초점을 공유하는 타원과 쌍곡선", level="중상")


RATIO = []
for _a, _B, _c in HYP_AC:
    for _m, _n in ((1, 2), (1, 3), (2, 3), (3, 5)):
        _d = F(2 * _a * _m, _n - _m)
        if _d.denominator == 1 and _d > _c - _a:
            RATIO.append((_a, _B, _c, _m, _n, int(_d)))


def q11(r):
    a, B, c, m, nn, d = r.choice(RATIO); A = a * a
    near_pt(a, B, c, d)
    d2 = d + 2 * a
    assert F(d, d2) == F(m, nn)
    ans = d + d2 + 2 * c
    ch, k = mcn(r, ans, [d + d2, d + d2 + c, 2 * d + 2 * c, 2 * d2 + 2 * c, ans + 2 * a, ans - 2 * a, 2 * a + 2 * c], lo=0)
    return dict(type="mc", prompt="쌍곡선 %s의 두 초점을 F, F%s이라 하자. 쌍곡선 위의 점 P에 대하여 %s : %s = %d : %d일 때, 삼각형 PFF%s의 둘레의 길이는?"
                % (hyp(A, B), P_, ov("PF"), ov("PF" + P_), m, nn, P_), choices=ch, answer=k,
                why="PF = %sk, PF′ = %sk라 하면 쌍곡선의 정의에서 PF′ − PF = %sk = %d (주축의 길이)이므로 PF = %d, PF′ = %d. FF′ = 2c = %d. 둘레 %d." % (co(m), co(nn), co(nn - m), 2 * a, d, d2, 2 * c, ans),
                topic="쌍곡선의 정의와 삼각형", level="상")


HANG = [(A, c * c - A, c) for c in range(2, 7) for A in range(2, c * c - 1) if 2 <= c * c - A <= 50]


def q12(r):
    ang = r.choice([60, 120])
    A, B, c = r.choice(HANG); yf = r.random() < 0.3
    cs = F(1, 2) if ang == 60 else F(-1, 2)
    m = F(2 * B) / (1 - cs)                                    # PF·PF′
    area = S(m / 2) * S(F(1, 2), 3)
    a = math.sqrt(A)
    r1 = a + math.sqrt(A + float(m)); r2 = r1 - 2 * a          # r1 − r2 = 2a, r1 r2 = m
    assert abs(r1 * r2 - float(m)) < 1e-9 and r2 >= c - a - 1e-9
    assert abs(r1 * r1 + r2 * r2 - 2 * r1 * r2 * float(cs) - 4 * c * c) < 1e-9
    assert abs(area.val() - B / math.tan(math.radians(ang / 2))) < 1e-9
    ch, k = mcs(r, area, [S(B), S(B, 3), S(F(B, 3), 3), S(F(B, 2), 3), S(2 * B), S(2 * B, 3), S(F(B, 2))])
    return dict(type="mc", prompt="쌍곡선 %s의 두 초점을 F, F%s이라 하자. 쌍곡선 위의 점 P에 대하여 ∠FPF%s = %d°일 때, 삼각형 PFF%s의 넓이는?" % (H(A, B, yf), P_, P_, ang, P_),
                choices=ch, answer=k,
                why="PF = m, PF′ = n이라 하면 |m − n| = %s, 코사인법칙에서 m^2 + n^2 − 2mn cos %d° = FF′^2 = %d. (m − n)^2 = %d%s 변끼리 빼면 %s이므로 mn = %s. 넓이 ½mn sin %d° = %s."
                    % ((S(2) * S.sqrt(A)).txt(), ang, 4 * c * c, 4 * A, eul(4 * A), "mn = %d" % (4 * B) if ang == 60 else "3mn = %d" % (4 * B), plain(m), ang, area.txt()),
                topic="쌍곡선의 정의와 코사인법칙", level="상")


# ------------------------------------------------------------------ 서답형·서술형
TRI13 = [(2, 3, 5), (3, 8, 10), (4, 6, 10), (6, 5, 13), (4, 15, 17), (6, 9, 15), (5, 24, 26), (8, 12, 20)]


def s13(r):
    c, y0, h = r.choice(TRI13)
    assert (2 * c) ** 2 + y0 * y0 == h * h
    ans = h - y0
    A = F(ans * ans, 4); B = c * c - A
    assert B > 0 and F(c * c) / A - F(y0 * y0) / B == 1        # 점이 실제로 그 쌍곡선 위
    yf = r.random() < 0.5; sg = r.choice([1, -1])
    if yf:
        fo, P, last = "F(0, %d), F%s(0, −%d)" % (c, P_, c), "(%d, %s)" % (y0, n(sg * c)), c
    else:
        fo, P, last = "F(%d, 0), F%s(−%d, 0)" % (c, P_, c), "(%s, %d)" % (n(sg * c), y0), y0
    return dict(type="short", prompt="두 점 %s%s 초점으로 하고 점 %s%s 지나는 쌍곡선의 주축의 길이를 구하시오." % (fo, eul(c if yf else 0), P, eul(last)),
                answer=str(ans), accept=[str(ans)],
                why="주어진 점을 P라 하면 한 초점까지의 거리는 %d, 다른 초점까지의 거리는 √(%d^2 + %d^2) = %d. 주축의 길이는 거리의 차 %d − %d = %d." % (y0, 2 * c, y0, h, h, y0, ans),
                topic="쌍곡선의 정의", level="중상")


def s14(r):
    while True:
        a, b, c = r.choice([(3, 4, 5), (4, 3, 5)])
        h, q = r.randint(-3, 3), r.randint(-3, 3)
        if h != 0 and q != 0:
            break
    yf = r.random() < 0.5
    X2, Y2 = (b * b, a * a) if yf else (a * a, b * b)          # 주축의 반 a
    sg = -1 if yf else 1
    g = gcd(X2, Y2); cx, cy = Y2 // g, X2 // g
    const = cx * h * h - cy * q * q - sg * X2 * Y2 // g
    eq = poly([(cx, "x^2"), (-cy, "y^2"), (-2 * cx * h, "x"), (2 * cy * q, "y"), (const, "")]) + " = 0"
    f1, f2 = ((h, q + c), (h, q - c)) if yf else ((h + c, q), (h - c, q))
    m = F(isqrt(Y2), isqrt(X2))
    for t in (0.3, -0.8, 1.1):                                # 검산: 일반형 위의 점에서 두 초점까지 거리의 차 = 2a
        if yf:
            x, y = h + math.sqrt(X2) * math.sinh(t), q + math.sqrt(Y2) * math.cosh(t)
        else:
            x, y = h + math.sqrt(X2) * math.cosh(t), q + math.sqrt(Y2) * math.sinh(t)
        assert abs(cx * x * x - cy * y * y - 2 * cx * h * x + 2 * cy * q * y + const) < 1e-7
        assert abs(abs(math.dist((x, y), f1) - math.dist((x, y), f2)) - 2 * a) < 1e-9
    std = "[[%s/%d]] − [[%s/%d]] = %s" % (sqr("x", h), X2, sqr("y", q), Y2, "−1" if yf else "1")
    stdt = "%s/%d − %s/%d = %s" % (sqr("x", h), X2, sqr("y", q), Y2, "−1" if yf else "1")
    fs_ = "%s, %s" % (ptx(*f1), ptx(*f2))
    asy = "%s = ±%s(%s)" % (shift("y", q), fs(m), shift("x", h))
    asyt = "%s = ±(%s)(%s)" % (shift("y", q), plain(m), shift("x", h))
    return dict(type="essay", prompt="쌍곡선 %s의 두 초점의 좌표와 점근선의 방정식을 구하시오. (풀이 과정을 쓰시오.)" % eq,
                answer="초점 %s, 점근선 %s" % (fs_, asyt), h=48,
                model="완전제곱식으로 고치면 %s. 이것은 쌍곡선 [[x^2/%d]] − [[y^2/%d]] = %s을 x축 방향으로 %s만큼, y축 방향으로 %s만큼 평행이동한 것이다. c^2 = %d + %d = 25에서 c = 5이고 초점은 중심 %s에서 %s축 방향으로 5만큼 떨어져 있으므로 %s. 점근선 y = ±%sx도 같이 평행이동하면 %s."
                      % (std, X2, Y2, "−1" if yf else "1", n(h), n(q), X2, Y2, ptx(h, q), "y" if yf else "x", fs_, fs(m), asy),
                keyPoints=[stdt, "중심 %s" % ptx(h, q), "초점 %s" % fs_, "점근선 %s" % asyt],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % stdt, "points": 3},
                        {"text": "두 초점 %s" % fs_, "points": 3},
                        {"text": "점근선 %s" % asyt, "points": 2}],
                topic="쌍곡선의 평행이동", level="중상")


def s15(r):
    a, b, c = r.choice(HTRI[:4] + [(3, 4, 5), (4, 3, 5)]); A, B = a * a, b * b
    d = r.randint(c - a + 1, c + a + 4)
    near_pt(a, B, c, d)
    m = F(b, a)
    d2 = d + 2 * a
    per = d + d2 + 2 * c
    eqt = "x^2/%d − y^2/%d = 1" % (A, B)
    prompt = ("두 점근선의 방정식이 y = %sx, y = −%sx이고 두 초점이 F(%d, 0), F%s(−%d, 0)인 쌍곡선에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 쌍곡선의 방정식을 구하시오.\n(2) 이 쌍곡선 위의 제1사분면의 점 P에 대하여 %s = %d일 때, 삼각형 PFF%s의 둘레의 길이를 구하시오."
              % (fs(m), fs(m), c, P_, c, ov("PF"), d, P_))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %d" % (eqt, per), h=60,
                model="(1) 쌍곡선을 [[x^2/a^2]] − [[y^2/b^2]] = 1이라 하면 [[b/a]] = %s, a^2 + b^2 = %d에서 a = %d, b = %d. 따라서 %s. (2) P는 F에 가까운 가지 위에 있으므로 PF′ − PF = 2a = %d, PF′ = %d. FF′ = %d이므로 둘레 %d + %d + %d = %d."
                      % (plain(m), c * c, a, b, hyp(A, B), 2 * a, d2, 2 * c, d, d2, 2 * c, per),
                keyPoints=["b/a = %s, a^2 + b^2 = %d" % (plain(m), c * c), eqt, "PF′ = %d" % d2, "둘레 %d" % per],
                rubric=[{"text": "점근선의 기울기 b/a = %s, 초점에서 a^2 + b^2 = %d의 두 식을 세움" % (plain(m), c * c), "points": 3},
                        {"text": "(1) 쌍곡선의 방정식 %s" % eqt, "points": 2},
                        {"text": "(2) 쌍곡선의 정의(PF′ − PF = %d)로 PF′ = %d" % (2 * a, d2), "points": 3},
                        {"text": "(2) 둘레 %d" % per, "points": 2}],
                topic="쌍곡선의 방정식과 정의", level="상")


def s16(r):
    while True:
        c = r.randint(2, 6); A = r.randint(2, c * c - 2); B = c * c - A
        if A != B:
            break
    chk_hyp(A, B)
    X2 = F(A * (c * c + B), c * c); Y2 = c * c - X2            # 원 x^2 + y^2 = c^2 과 쌍곡선의 교점
    assert X2 > 0 and Y2 > 0 and Y2 == F(B * B, c * c) and X2 / A - Y2 / B == 1
    x, y = math.sqrt(X2), math.sqrt(Y2)
    d1, d2 = math.hypot(x - c, y), math.hypot(x + c, y)
    assert abs(d1 * d2 / 2 - B) < 1e-9 and abs(d1 * d1 + d2 * d2 - 4 * c * c) < 1e-9
    s2a = S(2) * S.sqrt(A)
    assert abs(abs(d1 - d2) - s2a.val()) < 1e-9
    area, yP = B, F(B, c)
    prompt = ("쌍곡선 %s의 두 초점을 F, F%s이라 하자. 이 쌍곡선 위의 점 P에 대하여 ∠FPF%s = 90°일 때, 다음 물음에 답하시오. (단, 점 P는 제1사분면 위에 있다.) (풀이 과정을 쓰시오.)\n"
              "(1) |%s − %s|의 값과 %s^2 + %s^2의 값을 구하시오.\n(2) 삼각형 PFF%s의 넓이와 점 P의 y좌표를 구하시오."
              % (hyp(A, B), P_, P_, ov("PF"), ov("PF" + P_), ov("PF"), ov("PF" + P_), P_))
    return dict(type="essay", prompt=prompt, answer="(1) %s, %d (2) 넓이 %d, y좌표 %s" % (s2a.txt(), 4 * c * c, area, plain(yP)), h=72,
                model="c^2 = %d + %d = %d이므로 FF′ = %d. (1) 쌍곡선의 정의에서 |PF − PF′| = 2a = %s, 피타고라스 정리에서 PF^2 + PF′^2 = FF′^2 = %d. "
                      "(2) (PF^2 + PF′^2) − (PF − PF′)^2 = 2PF·PF′에서 PF·PF′ = %d이므로 넓이 ½PF·PF′ = %d. 넓이 = ½ × FF′ × (P의 y좌표)에서 y = %d ÷ %d = %s."
                      % (A, B, c * c, 2 * c, s2a.txt(), 4 * c * c, 2 * B, area, 2 * area, 2 * c, plain(yP)),
                keyPoints=["|PF − PF′| = %s" % s2a.txt(), "PF^2 + PF′^2 = %d" % (4 * c * c), "PF·PF′ = %d" % (2 * B), "넓이 %d" % area, "y좌표 %s" % plain(yP)],
                rubric=[{"text": "(1) |PF − PF′| = 2a = %s" % s2a.txt(), "points": 3},
                        {"text": "(1) 피타고라스 정리로 PF^2 + PF′^2 = %d" % (4 * c * c), "points": 3},
                        {"text": "두 식에서 PF·PF′ = %d" % (2 * B), "points": 3},
                        {"text": "(2) 삼각형 PFF′의 넓이 %d" % area, "points": 2},
                        {"text": "(2) 점 P의 y좌표 %s" % plain(yP), "points": 3}],
                topic="쌍곡선의 정의와 직각삼각형", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
