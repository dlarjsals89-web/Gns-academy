#!/usr/bin/env python3
"""기하-02 타원(g-ellipse) — ③ 응용 학교 시험형 20회분 (2층 기하팀, 2026-12-22).
범위: 타원의 정의(두 초점까지 거리의 합), 표준형, 초점·장축·단축, 평행이동, 정의를 이용한 길이·넓이.
접선과 '이차곡선과 직선의 위치 관계'는 다음 단원(g-conic)이므로 넣지 않는다.
정답은 Fraction/정확한 무리수(S)로 계산하고, 좌표를 직접 잡거나 타원 위를 촘촘히 훑어 다시 확인(assert)한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_lib import *
META = dict(unit="g-ellipse", tag="기하-02", title="타원", grade="기하·미적분2")

ELL_AC = [(A, A - c * c, c) for A in range(4, 51) for c in range(1, 7) if 2 <= A - c * c]          # x^2/A + y^2/B = 1, c 정수
ELL_SQ = [(a, b) for a in range(2, 8) for b in range(2, 8) if a > b]                                # a, b 정수
ELL_AC2 = [(a, c) for a in range(2, 8) for c in range(1, a) if a * a - c * c >= 2]                  # a, c 정수


def E(A, B, swap):
    """swap 이면 초점이 y축 위(장축이 y축)"""
    return ell(B, A) if swap else ell(A, B)


def dsum(A, B, x, y):
    """타원 x^2/A + y^2/B = 1 (A > B) 위의 점 (x, y) 에서 두 초점까지 거리의 합(실수)"""
    c = math.sqrt(A - B)
    return math.hypot(x - c, y) + math.hypot(x + c, y)


def chk_ell(A, B):
    a = math.sqrt(A)
    for i in range(12):
        t = 0.3 + i * 0.5
        x, y = a * math.cos(t), math.sqrt(B) * math.sin(t)
        assert abs(dsum(A, B, x, y) - 2 * a) < 1e-9
    return True


# ------------------------------------------------------------------ 선택형
def q1(r):
    A, B, c = r.choice(ELL_AC); swap = r.random() < 0.5; chk_ell(A, B)
    ans = 2 * c
    ch, k = mcn(r, ans, [c, 4 * c, 2 * c + 2, c * c, 2 * (c + 1), 2 * (c - 1), A - B], lo=0)
    return dict(type="mc", prompt="타원 %s의 두 초점 사이의 거리는?" % E(A, B, swap), choices=ch, answer=k,
                why="c^2 = %d − %d = %d에서 c = %d. 두 초점 사이의 거리는 2c = %d." % (A, B, c * c, c, ans), topic="타원의 초점", level="하")


def q2(r):
    a, b = r.choice(ELL_SQ); A, B = a * a, b * b; swap = r.random() < 0.5; chk_ell(A, B)
    ask = r.choice(["sum", "diff", "prod"])
    if ask == "sum":
        ans, txt, wrong = 2 * a + 2 * b, "장축의 길이와 단축의 길이의 합은?", [a + b, 2 * a, 2 * b, 4 * a, A + B, 2 * (a - b)]
    elif ask == "diff":
        ans, txt, wrong = 2 * a - 2 * b, "장축의 길이와 단축의 길이의 차는?", [a - b, 2 * a, 2 * b, 2 * a + 2 * b, A - B, a + b]
    else:
        ans, txt, wrong = 4 * a * b, "장축의 길이와 단축의 길이의 곱은?", [a * b, 2 * a * b, A * B, 2 * (a + b), 8 * a * b, A + B]
    ch, k = mcn(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="타원 %s의 %s" % (E(A, B, swap), txt), choices=ch, answer=k,
                why="장축의 길이 2 × %d = %d, 단축의 길이 2 × %d = %d이므로 구하는 값은 %d." % (a, 2 * a, b, 2 * b, ans), topic="장축과 단축", level="하")


def q3(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk_ell(A, B)
    fo = "F(0, %d), F%s(0, −%d)" % (c, P_, c) if swap else "F(%d, 0), F%s(−%d, 0)" % (c, P_, c)
    ask = r.choice(["a2+b2", "b2" if not swap else "a2"])
    X2, Y2 = (B, A) if swap else (A, B)                        # x^2/X2 + y^2/Y2 = 1
    if ask == "a2+b2":
        ans, txt = A + B, "a^2 + b^2"
    elif ask == "b2":
        ans, txt = Y2, "b^2"
    else:
        ans, txt = X2, "a^2"
    ch, k = mcn(r, ans, [A, B, A + c * c, 2 * A, A - c, A + B + c * c, c * c, 4 * A - c * c], lo=0)
    return dict(type="mc", prompt="두 초점 %s에서의 거리의 합이 %d인 타원의 방정식이 [[x^2/a^2]] + [[y^2/b^2]] = 1일 때, %s의 값은? (단, a > 0, b > 0)" % (fo, 2 * a, txt),
                choices=ch, answer=k,
                why="거리의 합 %d이 장축의 길이이므로 장축의 길이의 반은 %d, 제곱은 %d. 다른 쪽 분모는 %d − %d = %d. 따라서 a^2 = %d, b^2 = %d이고 구하는 값은 %d."
                    % (2 * a, a, A, A, c * c, B, X2, Y2, ans) if str(2 * a)[-1] in "013678" else
                    "거리의 합 %d가 장축의 길이이므로 장축의 길이의 반은 %d, 제곱은 %d. 다른 쪽 분모는 %d − %d = %d. 따라서 a^2 = %d, b^2 = %d이고 구하는 값은 %d."
                    % (2 * a, a, A, A, c * c, B, X2, Y2, ans), topic="타원의 방정식", level="하")


def q4(r):
    while True:
        a, c = r.choice([x for x in ELL_AC2 if x[1] >= 2]); A, B = a * a, a * a - c * c
        d = r.randint(a - c + 1, a + c - 1)
        if d != a:
            break
    swap = r.random() < 0.5; chk_ell(A, B)
    ans = 2 * a - d
    # 검산: PF = d 인 점이 실제로 있고 PF′ = 2a − d
    x = F(a * (a - d), c); y2 = B * (1 - x * x / A)
    assert y2 >= 0 and (x - c) ** 2 + y2 == d * d and (x + c) ** 2 + y2 == ans * ans
    ch, k = mcn(r, ans, [2 * a + d, abs(a - d) or a + d, a + d, 2 * c + d, abs(2 * c - d) or 2 * a, 2 * a], lo=0)
    return dict(type="mc", prompt="타원 %s의 두 초점을 F, F%s이라 하자. 타원 위의 점 P에 대하여 %s = %d일 때, 선분 PF%s의 길이는?" % (E(A, B, swap), P_, ov("PF"), d, P_),
                choices=ch, answer=k, why="타원의 정의에서 PF + PF′ = (장축의 길이) = %d이므로 PF′ = %d − %d = %d." % (2 * a, 2 * a, d, ans), topic="타원의 정의", level="중")


def q5(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk_ell(A, B)
    ans = 2 * a + 2 * c
    ch, k = mcn(r, ans, [2 * a, 2 * a + c, a + 2 * c, 4 * a, 2 * c, 2 * a + 4 * c, a + c], lo=0)
    return dict(type="mc", prompt="타원 %s의 두 초점을 F, F%s이라 하자. 타원 위의 점 P에 대하여 삼각형 PFF%s의 둘레의 길이는? (단, 점 P는 %s축 위에 있지 않다.)" % (E(A, B, swap), P_, P_, "y" if swap else "x"),
                choices=ch, answer=k, why="PF + PF′ = (장축의 길이) = %d, FF′ = 2c = %d (c^2 = %d − %d = %d). 둘레 %d." % (2 * a, 2 * c, A, B, c * c, ans), topic="타원의 정의", level="중")


def q6(r):
    A, B, c = r.choice(ELL_AC); swap = r.random() < 0.5; chk_ell(A, B)
    fo = "(0, %d)" % c if swap else "(%d, 0)" % c
    eq = ("[[x^2/%d]] + [[y^2/k]] = 1" % B) if swap else ("[[x^2/k]] + [[y^2/%d]] = 1" % B)
    ch, k = mcn(r, A, [B - c * c if B > c * c else A + 1, B + c, B + 2 * c, c * c, A + c * c, B + 2 * c * c, A - 1], lo=0)
    return dict(type="mc", prompt="타원 %s의 한 초점의 좌표가 %s일 때, 양수 k의 값은?" % (eq, fo), choices=ch, answer=k,
                why="초점이 %s축 위에 있으므로 k > %d이고 k − %d = %d^2. k = %d." % ("y" if swap else "x", B, B, c, A), topic="타원의 초점", level="중")


def q7(r):
    while True:
        a, b = r.choice([(x, y) for x in range(1, 5) for y in range(1, 5) if x != y])
        h, q = r.randint(-3, 3), r.randint(-3, 3)
        if h != 0 and q != 0:
            break
    # b^2(x−h)^2 + a^2(y−q)^2 = a^2 b^2  (x반지름 a, y반지름 b)
    A, B = a * a, b * b
    g = gcd(A, B)
    A1, B1 = A // g, B // g                                   # B1 x^2 + A1 y^2 …
    const = B1 * h * h + A1 * q * q - A1 * B1 * g
    eq = poly([(B1, "x^2"), (A1, "y^2"), (-2 * B1 * h, "x"), (-2 * A1 * q, "y"), (const, "")]) + " = 0"
    for t in range(8):                                        # 검산: 표준형 위의 점이 일반형을 만족
        x, y = h + a * math.cos(t), q + b * math.sin(t)
        assert abs(B1 * x * x + A1 * y * y - 2 * B1 * h * x - 2 * A1 * q * y + const) < 1e-9
    L = 2 * max(a, b)
    ans = h + q + L
    ch, k = mcn(r, ans, [h + q + max(a, b), h + q + 2 * min(a, b), -h - q + L, h + q, h + q + max(A, B), h - q + L], lo=-100)
    return dict(type="mc", prompt="타원 %s의 중심의 좌표를 (a, b), 장축의 길이를 l이라 할 때, a + b + l의 값은?" % eq, choices=ch, answer=k,
                why="완전제곱식으로 고치면 [[%s/%d]] + [[%s/%d]] = 1. 중심 (%s, %s), 장축의 길이 %d이므로 a + b + l = %s." % (sqr("x", h), A, sqr("y", q), B, n(h), n(q), L, n(ans)),
                topic="타원의 평행이동", level="중")


def q8(r):
    a, b = r.choice(ELL_SQ); A, B = a * a, b * b; swap = r.random() < 0.5; chk_ell(A, B)
    c = S.sqrt(A - B)
    focT = "두 초점의 좌표는 %s이다." % ("(0, %s), (0, −%s)" % (c, c) if swap else "(%s, 0), (−%s, 0)" % (c, c))
    focF = "두 초점의 좌표는 %s이다." % ("(%s, 0), (−%s, 0)" % (c, c) if swap else "(0, %s), (0, −%s)" % (c, c))
    pairs = [(focT, focF), ("장축의 길이는 %d이다." % (2 * a), "장축의 길이는 %d이다." % (2 * b if r.random() < 0.5 else a)),
             ("타원 위의 점에서 두 초점까지의 거리의 합은 %d이다." % (2 * a), "타원 위의 점에서 두 초점까지의 거리의 합은 %d이다." % (2 * b if r.random() < 0.5 else A))]
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    lines = [p[0] if t else p[1] for p, t in zip(pairs, truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, ans = sets_mc(r, key)
    return dict(type="mc", prompt="타원 %s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % E(A, B, swap),
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]}, choices=opts, answer=ans,
                why="c^2 = %d − %d = %d이고 초점은 %s축 위에 있다. 장축의 길이와 두 초점까지 거리의 합은 모두 %d이다." % (A, B, A - B, "y" if swap else "x", 2 * a),
                topic="타원의 성질", level="중")


def q9(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk_ell(A, B)
    ans = 4 * a
    # 검산: 초점 F(c, 0) 을 지나는 기울기 1인 직선과 타원의 두 교점으로 직접 둘레 계산
    qa, qb, qc = F(1, A) + F(1, B), F(-2 * c, B), F(c * c, B) - 1
    disc = float(qb * qb - 4 * qa * qc); assert disc > 0
    xs = [(-float(qb) + s * math.sqrt(disc)) / (2 * float(qa)) for s in (1, -1)]
    P = [(x, x - c) for x in xs]
    per = math.dist(P[0], P[1]) + math.hypot(P[0][0] + c, P[0][1]) + math.hypot(P[1][0] + c, P[1][1])
    assert abs(per - ans) < 1e-9
    ch, k = mcn(r, ans, [2 * a, 2 * a + 2 * c, 4 * c, 4 * a + 2 * c, 8 * a, 4 * a - 2 * c, 3 * a], lo=0)
    return dict(type="mc", prompt="타원 %s의 두 초점을 F, F%s이라 하자. 점 F를 지나는 직선이 타원과 만나는 두 점을 A, B라 할 때, 삼각형 ABF%s의 둘레의 길이는?" % (E(A, B, swap), P_, P_),
                choices=ch, answer=k,
                why="AF + AF′ = %d, BF + BF′ = %d이고 AB = AF + BF이므로 둘레는 AF′ + BF′ + AB = %d + %d = %d." % (2 * a, 2 * a, 2 * a, 2 * a, ans),
                topic="타원의 정의(초점을 지나는 현)", level="중상")


def q10(r):
    A, B, c = r.choice(ELL_AC); swap = r.random() < 0.5; chk_ell(A, B)
    ans = A
    a = math.sqrt(A)
    best = max(math.hypot(a * math.cos(t) - c, math.sqrt(B) * math.sin(t)) * math.hypot(a * math.cos(t) + c, math.sqrt(B) * math.sin(t)) for t in [i * math.pi / 1800 for i in range(3600)])
    # 타원 위의 점 (a cos t, b sin t) 에서 PF = a − (c/a)·a cos t = a − c cos t, PF′ = a + c cos t (직접 확인)
    for t in (0.4, 1.1, 2.5):
        x, y = a * math.cos(t), math.sqrt(B) * math.sin(t)
        assert abs(math.hypot(x - c, y) - (a - c * math.cos(t))) < 1e-9
    assert abs(best - ans) < 1e-6
    ch, k = mcn(r, ans, [B, 2 * A, A - c * c + 1 if A - c * c + 1 != B else A + 1, A + B, 4 * A, c * c, A + c], lo=0)
    return dict(type="mc", prompt="타원 %s의 두 초점을 F, F%s이라 하자. 타원 위의 점 P에 대하여 %s × %s의 최댓값은?" % (E(A, B, swap), P_, ov("PF"), ov("PF" + P_)),
                choices=ch, answer=k,
                why="PF + PF′ = %s (일정). 산술평균과 기하평균의 관계에서 PF × PF′ ≤ {(PF + PF′) ÷ 2}^2 = %d이고, 등호는 PF = PF′(단축의 끝점)일 때 성립한다." % ((S(2) * S.sqrt(A)).txt(), A),
                topic="타원의 정의와 최댓값", level="중상")


ISO = [(a, c) for a in range(2, 9) for c in range(1, a) if a < 3 * c and a * a - c * c >= 2 and a * a <= 50]


def q11(r):
    a, c = r.choice(ISO); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk_ell(A, B)
    pf, pf2, ff = 2 * a - 2 * c, 2 * c, 2 * c
    ans = F(pf * pf + ff * ff - pf2 * pf2, 2 * pf * ff)        # 코사인법칙
    assert ans == F(a - c, 2 * c) and 0 < ans < 1
    # 검산: PF′ = 2c 인 점 P 를 좌표로 (초점 F(c,0), F′(−c,0)) — PF′ = a + (c/a)x
    x = F(a * (2 * c - a), c); y2 = B * (1 - x * x / A)
    assert y2 > 0 and (x + c) ** 2 + y2 == pf2 * pf2 and (x - c) ** 2 + y2 == pf * pf
    assert F(c - x, pf) == ans                                 # cos(∠PFF′) = (F에서 F′ 방향 성분)/PF
    ch, k = mc(r, ans, [F(a - c, c), F(c, 2 * a), F(a - c, a), F(c, a), F(a - c, 4 * c), F(2 * c - a, c) if 2 * c > a else F(1, 5), F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4)], lo=0, hi=F(99, 100))
    return dict(type="mc", prompt="타원 %s의 두 초점을 F, F%s이라 하자. 타원 위의 점 P에 대하여 %s = %s일 때, cos(∠PFF%s)의 값은?" % (E(A, B, swap), P_, ov("PF" + P_), ov("FF" + P_), P_),
                choices=ch, answer=k,
                why="FF′ = 2c = %d이므로 PF′ = %d, PF = %d − %d = %d. 이등변삼각형 PF′F에서 꼭짓점 F′에서 변 PF에 내린 수선은 PF를 이등분하므로 cos(∠PFF′) = %d ÷ %d = %s."
                    % (ff, pf2, 2 * a, pf2, pf, pf // 2, ff, plain(ans)), topic="타원의 정의와 삼각형", level="상")


ANG = []
for _A in range(4, 51):
    for _c in range(1, 7):
        _B = _A - _c * _c
        if _B >= 2:
            if 4 * _c * _c >= _A:
                ANG.append((_A, _B, _c, 60))
            if 4 * _c * _c >= 3 * _A:
                ANG.append((_A, _B, _c, 120))


def q12(r):
    ang = r.choice([60, 120])
    A, B, c, _ = r.choice([x for x in ANG if x[3] == ang]); swap = r.random() < 0.5; chk_ell(A, B)
    cs = F(1, 2) if ang == 60 else F(-1, 2)
    m = F(2 * B) / (1 + cs)                                    # PF·PF′
    area = S(m / 2) * S(F(1, 2), 3)                            # ½ m sin θ
    a = math.sqrt(A)
    assert A >= m                                              # r1 + r2 = 2a, r1 r2 = m 인 실수 r1, r2 존재
    r1 = a + math.sqrt(A - float(m)); r2 = 2 * a - r1
    assert abs(r1 * r1 + r2 * r2 - 2 * r1 * r2 * float(cs) - 4 * c * c) < 1e-9 and r2 >= a - c - 1e-9
    assert abs(area.val() - B * math.tan(math.radians(ang / 2))) < 1e-9
    ch, k = mcs(r, area, [S(B), S(B, 3), S(F(B, 3), 3), S(F(B, 2), 3), S(2 * B), S(F(2 * B, 3), 3), S(F(B, 2))])
    return dict(type="mc", prompt="타원 %s의 두 초점을 F, F%s이라 하자. 타원 위의 점 P에 대하여 ∠FPF%s = %d°일 때, 삼각형 PFF%s의 넓이는?" % (E(A, B, swap), P_, P_, ang, P_),
                choices=ch, answer=k,
                why="PF = m, PF′ = n이라 하면 m + n = %s, 코사인법칙에서 m^2 + n^2 − 2mn cos %d° = FF′^2 = %d. (m + n)^2 = %d에서 변끼리 빼면 %s이므로 mn = %s. 넓이 ½mn sin %d° = %s."
                    % ((S(2) * S.sqrt(A)).txt(), ang, 4 * c * c, 4 * A, "3mn = %d" % (4 * B) if ang == 60 else "mn = %d" % (4 * B), plain(m), ang, area.txt()), topic="타원의 정의와 코사인법칙", level="상")


# ------------------------------------------------------------------ 서답형·서술형
TRI13 = [(2, 3, 5), (3, 8, 10), (4, 6, 10), (6, 5, 13), (4, 15, 17), (6, 9, 15), (1, None, None)]
TRI13 = [(c, y, h) for c, y, h in TRI13 if y]


def s13(r):
    c, y0, h = r.choice(TRI13)
    assert (2 * c) ** 2 + y0 * y0 == h * h
    ans = y0 + h                                              # PF = y0 (x좌표가 같음), PF′ = h
    A = F(ans * ans, 4); B = A - c * c
    assert F(c * c) / A + F(y0 * y0) / B == 1                 # 점 P가 실제로 그 타원 위
    swap = r.random() < 0.5
    sg = r.choice([1, -1])
    if swap:
        fo, P = "F(0, %d), F%s(0, −%d)" % (c, P_, c), "(%d, %s)" % (y0, n(sg * c))
    else:
        fo, P = "F(%d, 0), F%s(−%d, 0)" % (c, P_, c), "(%s, %d)" % (n(sg * c), y0)
    return dict(type="short", prompt="두 점 %s%s 초점으로 하고 점 %s%s 지나는 타원의 장축의 길이를 구하시오." % (fo, "을" if str(c)[-1] in "013678" else "를", P, "을" if str(y0 if not swap else c)[-1] in "013678" else "를"),
                answer=str(ans), accept=[str(ans)],
                why="주어진 점을 P라 하면 한 초점까지의 거리는 %d, 다른 초점까지의 거리는 √(%d^2 + %d^2) = %d. 장축의 길이는 거리의 합 %d + %d = %d." % (y0, 2 * c, y0, h, y0, h, ans),
                topic="타원의 정의와 방정식", level="중상")


def s14(r):
    while True:
        a, c = r.choice([(5, 3), (5, 4), (3, 1), (2, 1), (4, 2), (6, 4), (4, 1), (3, 2)])
        h, q = r.randint(-3, 3), r.randint(-3, 3)
        if h != 0 and q != 0:
            break
    A, B = a * a, a * a - c * c
    swap = r.random() < 0.5
    X2, Y2 = (B, A) if swap else (A, B)                        # (x−h)^2/X2 + (y−q)^2/Y2 = 1
    g = gcd(X2, Y2); cx, cy = Y2 // g, X2 // g
    const = cx * h * h + cy * q * q - X2 * Y2 // g
    eq = poly([(cx, "x^2"), (cy, "y^2"), (-2 * cx * h, "x"), (-2 * cy * q, "y"), (const, "")]) + " = 0"
    f1, f2 = ((h, q + c), (h, q - c)) if swap else ((h + c, q), (h - c, q))
    bS = S.sqrt(B)
    for t in range(8):                                        # 검산: 일반형 위의 점에서 두 초점까지 거리의 합 = 2a
        x, y = h + math.sqrt(X2) * math.cos(t + .3), q + math.sqrt(Y2) * math.sin(t + .3)
        assert abs(cx * x * x + cy * y * y - 2 * cx * h * x - 2 * cy * q * y + const) < 1e-8
        assert abs(math.dist((x, y), f1) + math.dist((x, y), f2) - 2 * a) < 1e-9
    std = "[[%s/%d]] + [[%s/%d]] = 1" % (sqr("x", h), X2, sqr("y", q), Y2)
    stdt = "%s/%d + %s/%d = 1" % (sqr("x", h), X2, sqr("y", q), Y2)
    fs_ = "%s, %s" % (ptx(*f1), ptx(*f2))
    short = (S(2) * bS).txt()
    return dict(type="essay", prompt="타원 %s의 두 초점의 좌표와 장축의 길이, 단축의 길이를 구하시오. (풀이 과정을 쓰시오.)" % eq,
                answer="초점 %s, 장축 %d, 단축 %s" % (fs_, 2 * a, short), h=48,
                model="완전제곱식으로 고치면 %s. 이것은 타원 [[x^2/%d]] + [[y^2/%d]] = 1을 x축 방향으로 %s만큼, y축 방향으로 %s만큼 평행이동한 것이다. c^2 = %d − %d = %d에서 c = %d이고 초점은 %s축에 평행한 장축 위에 있으므로 %s. 장축의 길이 %d, 단축의 길이 %s."
                      % (std, X2, Y2, n(h), n(q), A, B, c * c, c, "y" if swap else "x", fs_, 2 * a, short),
                keyPoints=[stdt, "중심 %s" % ptx(h, q), "초점 %s" % fs_, "장축 %d, 단축 %s" % (2 * a, short)],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % stdt, "points": 3},
                        {"text": "두 초점 %s" % fs_, "points": 3},
                        {"text": "장축의 길이 %d, 단축의 길이 %s" % (2 * a, short), "points": 2}],
                topic="타원의 평행이동", level="중상")


def s15(r):
    a, c = r.choice([(x, y) for x, y in ELL_AC2 if x >= 3]); A, B = a * a, a * a - c * c; chk_ell(A, B)
    swap = r.random() < 0.4
    pf = F(B, a); pf2 = 2 * a - pf
    assert F(c * c, A) + pf * pf / B == 1 and (2 * c) ** 2 + pf * pf == pf2 * pf2      # P(c, b^2/a) 가 타원 위, PF′ 직접
    if swap:
        fo, eq, eqt, cond = "F(0, %d), F%s(0, −%d)" % (c, P_, c), ell(B, A), "x^2/%d + y^2/%d = 1" % (B, A), "y좌표가 %d" % c
    else:
        fo, eq, eqt, cond = "F(%d, 0), F%s(−%d, 0)" % (c, P_, c), ell(A, B), "x^2/%d + y^2/%d = 1" % (A, B), "x좌표가 %d" % c
    prompt = ("두 초점이 %s이고 장축의 길이가 %d인 타원에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 타원의 방정식을 구하시오.\n(2) 이 타원 위의 점 P의 %s일 때, 두 선분 PF, PF%s의 길이를 각각 구하시오."
              % (fo, 2 * a, cond, P_))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) PF = %s, PF′ = %s" % (eqt, plain(pf), plain(pf2)), h=60,
                model="(1) 장축의 길이의 반이 %d이고 c = %d이므로 다른 쪽 분모는 %d − %d = %d. 따라서 %s. (2) 점 P의 %s이므로 타원의 식에 대입하면 다른 좌표의 제곱은 %d × (1 − [[%d/%d]]) = %s이므로 PF = %s (선분 PF는 FF′에 수직). 타원의 정의에서 PF′ = %d − %s = %s."
                      % (a, c, A, c * c, B, eq, cond, B, c * c, A, plain(pf * pf), plain(pf), 2 * a, plain(pf), plain(pf2)),
                keyPoints=[eqt, "PF = %s" % plain(pf), "PF + PF′ = %d" % (2 * a), "PF′ = %s" % plain(pf2)],
                rubric=[{"text": "장축의 길이에서 한쪽 분모 %d, c^2 = %d에서 다른 쪽 분모 %d을 구함" % (A, c * c, B) if str(B)[-1] in "013678" else "장축의 길이에서 한쪽 분모 %d, c^2 = %d에서 다른 쪽 분모 %d를 구함" % (A, c * c, B), "points": 3},
                        {"text": "(1) 타원의 방정식 %s" % eqt, "points": 2},
                        {"text": "(2) 좌표를 대입하여 PF = %s" % plain(pf), "points": 3},
                        {"text": "(2) 타원의 정의(PF + PF′ = %d)로 PF′ = %s" % (2 * a, plain(pf2)), "points": 2}],
                topic="타원의 방정식과 정의", level="상")


RIGHT = [(B + c * c, B, c) for c in range(2, 7) for B in range(2, c * c + 1) if B + c * c <= 50]      # c^2 ≥ b^2 → ∠FPF′ = 90° 인 점이 있음


def s16(r):
    A, B, c = r.choice(RIGHT); chk_ell(A, B)
    X2 = F(A * (c * c - B), c * c); Y2 = c * c - X2            # 원 x^2 + y^2 = c^2 과 타원의 교점
    assert X2 >= 0 and Y2 > 0 and Y2 == F(B * B, c * c) and X2 / A + Y2 / B == 1
    x, y = math.sqrt(X2), math.sqrt(Y2)
    d1, d2 = math.hypot(x - c, y), math.hypot(x + c, y)
    assert abs(d1 * d2 / 2 - B) < 1e-9 and abs(d1 * d1 + d2 * d2 - 4 * c * c) < 1e-9
    s2a = S(2) * S.sqrt(A)
    assert abs(d1 + d2 - s2a.val()) < 1e-9
    area, yP = B, F(B, c)
    cond = "(단, 점 P는 제1사분면 위에 있다.)" if X2 > 0 else "(단, 점 P의 y좌표는 양수이다.)"
    prompt = ("타원 %s의 두 초점을 F, F%s이라 하자. 이 타원 위의 점 P에 대하여 ∠FPF%s = 90°일 때, 다음 물음에 답하시오. %s (풀이 과정을 쓰시오.)\n"
              "(1) %s + %s의 값과 %s^2 + %s^2의 값을 구하시오.\n(2) 삼각형 PFF%s의 넓이와 점 P의 y좌표를 구하시오."
              % (ell(A, B), P_, P_, cond, ov("PF"), ov("PF" + P_), ov("PF"), ov("PF" + P_), P_))
    return dict(type="essay", prompt=prompt, answer="(1) %s, %d (2) 넓이 %d, y좌표 %s" % (s2a.txt(), 4 * c * c, area, plain(yP)), h=72,
                model="c^2 = %d − %d = %d이므로 FF′ = %d. (1) 타원의 정의에서 PF + PF′ = 2a = %s, 피타고라스 정리에서 PF^2 + PF′^2 = FF′^2 = %d. "
                      "(2) (PF + PF′)^2 − (PF^2 + PF′^2) = 2PF·PF′에서 PF·PF′ = %d이므로 넓이 ½PF·PF′ = %d. 넓이 = ½ × FF′ × (P의 y좌표)에서 y = %d ÷ %d = %s."
                      % (A, B, c * c, 2 * c, s2a.txt(), 4 * c * c, 2 * B, area, 2 * area, 2 * c, plain(yP)),
                keyPoints=["PF + PF′ = %s" % s2a.txt(), "PF^2 + PF′^2 = %d" % (4 * c * c), "PF·PF′ = %d" % (2 * B), "넓이 %d" % area, "y좌표 %s" % plain(yP)],
                rubric=[{"text": "(1) PF + PF′ = 2a = %s" % s2a.txt(), "points": 3},
                        {"text": "(1) 피타고라스 정리로 PF^2 + PF′^2 = %d" % (4 * c * c), "points": 3},
                        {"text": "두 식에서 PF·PF′ = %d" % (2 * B), "points": 3},
                        {"text": "(2) 삼각형 PFF′의 넓이 %d" % area, "points": 2},
                        {"text": "(2) 점 P의 y좌표 %s" % plain(yP), "points": 3}],
                topic="타원의 정의와 직각삼각형", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
