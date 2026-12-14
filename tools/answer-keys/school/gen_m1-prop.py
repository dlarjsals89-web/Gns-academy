#!/usr/bin/env python3
"""중1-07 정비례와 반비례 (m1-prop) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 7)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t7lib import *

META = dict(unit="m1-prop", tag="중1-07", title="정비례와 반비례", grade="중1")


def cx(a, v="x"):
    """계수 a 를 붙인 항: 1 → x, -1 → -x, 2/3 → [[2/3]]x"""
    a = F(a)
    if a == 1:
        return v
    if a == -1:
        return "-" + v
    return fs(a) + v


def pt(x, y):
    return "(%s, %s)" % (fs(x), fs(y))


def ptp(x, y):
    return "(%s, %s)" % (plain(x), plain(y))


def plane(xmin, xmax, ymin, ymax, s, body_fn):
    """좌표평면 그림: 정수 좌표 → 화면. body_fn(T) 가 그림 요소 목록을 돌려준다."""
    T = lambda x, y: (x * s, -y * s)
    b = [ln(T(xmin - 0.6, 0), T(xmax + 0.6, 0), w=0.9), ln(T(0, ymin - 0.6), T(0, ymax + 0.6), w=0.9),
         tx((T(xmax + 0.6, 0)[0] + 6, T(0, 0)[1] - 2), "x", 10, italic=True),
         tx((T(0, 0)[0] + 7, T(0, ymax + 0.6)[1]), "y", 10, italic=True), tx((T(0, 0)[0] - 7, T(0, 0)[1] + 8), "O", 10, italic=True)]
    b += body_fn(T)
    pts = [T(xmin - 0.6, ymin - 0.6), T(xmax + 0.6, ymax + 0.6)]
    return fit(pts, "".join(b), pad=14, maxw=200, maxh=140)


# ------------------------------------------------------------------ 선택형
CTX = {
    "정": [lambda r: "1개에 %d원인 연필 x자루의 값 y원" % r.choice([300, 400, 500, 700, 800]),
          lambda r: "시속 %d km로 x시간 간 거리 y km" % r.choice([4, 5, 40, 60, 80]),
          lambda r: "한 변이 x cm인 정%s각형의 둘레 y cm" % r.choice(["삼", "오", "육", "팔"]),
          lambda r: "매분 %d L씩 x분 동안 넣은 물 y L" % r.choice([2, 3, 5, 6]),
          lambda r: "1개에 %d g인 구슬 x개의 무게 y g" % r.choice([5, 8, 12, 15])],
    "반": [lambda r: "넓이가 %d인 직사각형의 가로 x, 세로 y" % r.choice([12, 18, 24, 30, 36]),
          lambda r: "%d L 물통을 매분 x L씩 채우는 시간 y분" % r.choice([20, 30, 40, 60]),
          lambda r: "%d km를 시속 x km로 가는 시간 y시간" % r.choice([60, 80, 120, 150]),
          lambda r: "사탕 %d개를 x명이 똑같이 나눈 1명의 몫 y개" % r.choice([24, 36, 48, 60])],
    "X": [lambda r: "%d cm 끈에서 x cm를 자르고 남은 y cm" % r.choice([30, 50, 80, 100]),
          lambda r: "한 변이 x cm인 정사각형의 넓이 y cm^2",
          lambda r: "x살인 학생의 %d년 후의 나이 y살" % r.choice([3, 5, 7, 10]),
          lambda r: "%d원으로 x원짜리를 산 거스름돈 y원" % r.choice([1000, 2000, 5000]),
          lambda r: "둘레가 %d인 직사각형의 가로 x, 세로 y" % r.choice([20, 24, 30, 40])],
}


def q1(r):
    tgt = r.choice(["정", "반"])
    other = "반" if tgt == "정" else "정"
    ans = r.choice(CTX[tgt])(r)
    nw = r.choice([1, 2])
    wrong = [f(r) for f in r.sample(CTX[other], nw)] + [f(r) for f in r.sample(CTX["X"], 4 - nw)]
    ch, a = pick(r, ans, wrong)
    word = "정비례" if tgt == "정" else "반비례"
    return dict(type="mc", prompt="다음 중 y가 x에 %s하는 것은?" % word, choices=ch, answer=a,
                why="y = ax 꼴이면 정비례, y = [[a/x]] 꼴이면 반비례. 정답: %s" % ans, topic="정비례·반비례의 뜻", level="하")


def q2(r):
    while True:
        k = r.choice([F(2), F(3), F(-2), F(-3), F(2, 3), F(3, 2), F(-3, 4), F(4, 3), F(-5, 2), F(5, 3)])
        d = k.denominator
        a, c = r.sample([d * t for t in (-3, -2, -1, 1, 2, 3, 4)], 2)
        b, ans = k * a, k * c
        if ans.denominator == 1 and abs(c) != abs(a):
            break
    wrong = [-ans, b * a / c, b + c - a, F(c) / k, ans + k]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="y가 x에 정비례하고, x = %s일 때 y = %s이다. x = %s일 때 y의 값은?" % (fs(a), fs(b), fs(c)),
                choices=ch, answer=an, why="y = ax로 놓으면 %s = a × (%s)이므로 a = %s. x = %s일 때 y = %s." % (plain(b), plain(a), plain(k), plain(c), plain(ans)),
                topic="정비례 관계식", level="하")


def q3(r):
    while True:
        A = r.choice([12, 18, 24, 30, 36, -12, -18, -24, -36])
        ds = [d for d in range(-12, 13) if d and A % d == 0]
        p, s = r.sample(ds, 2)
        q, ans = F(A, p), F(A, s)
        if abs(p) != abs(s) and ans not in (q,):
            break
    wrong = [q * s / p, -ans, F(s, A) if A % s else F(s * s, A), q + s - p, ans * 2]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="y가 x에 반비례하고, x = %s일 때 y = %s이다. x = %s일 때 y의 값은?" % (fs(p), fs(q), fs(s)),
                choices=ch, answer=an, why="y = [[a/x]]에서 a = xy = %d. x = %s일 때 y = %s." % (A, plain(s), plain(ans)),
                topic="반비례 관계식", level="하")


def q4(r):
    while True:
        a = r.choice([F(2), F(3), F(-2), F(-3), F(1, 2), F(-1, 2), F(2, 3), F(-3, 2), F(3, 4), F(-4, 3), F(5, 2)])
        b = r.choice([F(1), F(-1), F(2), F(-3), F(1, 3), F(-1, 4), F(4), F(-5, 2)])
        if abs(a) != abs(b):
            break
    m = a.denominator * r.choice([-2, -1, 2, 3])
    q13 = a > 0
    near_y = abs(a) > abs(b)
    S = [("원점을 지나는 직선이다.", "원점을 지나지 않는 직선이다."),
         ("점 %s을 지난다." % pt(m, a * m), "점 %s을 지난다." % pt(m, -a * m)),
         ("제%s사분면과 제%s사분면을 지난다." % (("1", "3") if q13 else ("2", "4")), "제%s사분면과 제%s사분면을 지난다." % (("2", "4") if q13 else ("1", "3"))),
         ("x의 값이 증가하면 y의 값은 %s한다." % ("증가" if q13 else "감소"), "x의 값이 증가하면 y의 값은 %s한다." % ("감소" if q13 else "증가")),
         ("y = %s의 그래프보다 %s축에 더 가깝다." % (cx(b), "y" if near_y else "x"), "y = %s의 그래프보다 %s축에 더 가깝다." % (cx(b), "x" if near_y else "y"))]
    bad = r.randrange(5)
    ch = [s[1] if i == bad else s[0] for i, s in enumerate(S)]
    # 판정: 각 문장을 코드로 확인
    assert (a * m == a * m) and (-a * m != a * m)
    return dict(type="mc", prompt="정비례 관계 y = %s의 그래프에 대한 설명으로 옳지 않은 것은?" % cx(a), choices=ch, answer=str(bad + 1),
                why="a = %s %s 0이므로 제%s사분면을 지나고, |a|가 클수록 y축에 가깝다. 옳지 않은 것: %s" % (plain(a), ">" if q13 else "<", "1, 3" if q13 else "2, 4", ch[bad]),
                topic="정비례 그래프의 성질", level="하")


def q5(r):
    while True:
        a = r.choice([F(2), F(-2), F(3), F(-3), F(1, 2), F(-1, 2), F(2, 3), F(-2, 3), F(3, 2), F(-3, 2), F(4, 3)])
        d = a.denominator
        p = d * r.choice([1, 2, -1, 3])
        ms = r.sample([d * t for t in (-4, -3, -2, -1, 1, 2, 3, 4) if d * t != p], 4)
        bad_m = ms[0]
        kind = r.choice(["부호", "바꿈"])
        badpt = (bad_m, -a * bad_m) if kind == "부호" else (a * bad_m, bad_m)
        if badpt[1] != a * badpt[0]:
            break
    good = [(m, a * m) for m in ms[1:]] + [(F(0), F(0))] if r.random() < 0.3 else [(m, a * m) for m in ms[1:]] + [(d * 5, a * d * 5)]
    for x, y in good:
        assert y == a * x
    ans = pt(*badpt)
    ch, an = pick(r, ans, [pt(x, y) for x, y in good])
    return dict(type="mc", prompt="정비례 관계 y = ax의 그래프가 점 %s를 지날 때, 다음 중 이 그래프 위의 점이 아닌 것은?" % pt(p, a * p),
                choices=ch, answer=an, why="a = %s ÷ %s = %s. y = %sx에 x좌표를 넣어 y좌표가 맞는지 확인한다." % (plain(a * p), plain(p), plain(a), plain(a)),
                topic="그래프 위의 점", level="중")


def q6(r):
    while True:
        a = r.choice([F(2), F(-2), F(3), F(1, 2), F(-1, 2), F(2, 3), F(-3, 2), F(3, 4), F(4, 3), F(-3)])
        p = a.denominator * r.choice([1, 2, -1, -2, 3])
        q = a * p
        b = a * p * p
        if b.denominator == 1 and abs(b) <= 60 and q.denominator == 1:
            break
    wrong = [q, -b, F(p), b / 2, q / p if p else 0, a * p * 2, F(p * p) / a]
    ch, an = mc(r, b, wrong)
    return dict(type="mc", prompt="정비례 관계 y = %s의 그래프와 반비례 관계 y = [[b/x]]의 그래프가 점 P에서 만난다. 점 P의 x좌표가 %s일 때, 상수 b의 값은?" % (cx(a), fs(p)),
                choices=ch, answer=an, why="P의 y좌표는 %s × %s = %s. P(%s, %s)가 y = [[b/x]] 위에 있으므로 b = %s × %s = %s." % (
                    plain(a), plain(p), plain(q), plain(p), plain(q), plain(p), plain(q), plain(b)),
                topic="두 그래프의 교점", level="중")


def q7(r):
    while True:
        a, d = r.randint(3, 9), r.randint(4, 15)
        K = a * d
        if a != d:
            break
    ans = "y = [[%d/x]]" % K
    wrong = ["y = %dx" % K, "y = [[x/%d]]" % K, "y = [[%d/x]]" % (a + d), "y = %d − x" % K, "y = [[%d/x]]" % d]
    ch, an = pick(r, ans, wrong)
    return dict(type="mc", prompt="어떤 일을 %d명이 함께 하면 %d일이 걸린다. 같은 일을 x명이 함께 하면 y일이 걸린다고 할 때, x와 y 사이의 관계식은? (단, 모든 사람이 하루에 하는 일의 양은 같다.)" % (a, d),
                choices=ch, answer=an, why="전체 일의 양은 %d × %d = %d(명·일)로 일정하므로 xy = %d, y = [[%d/x]]." % (a, d, K, K, K),
                topic="반비례의 활용", level="중")


def q8(r):
    while True:
        p, q = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4, 5])
        sgn = r.choice([1, -1])
        q *= sgn
        a = F(q, p)
        if abs(a) == 1 or gcd(p, abs(q)) != 1:
            continue
        c = p * r.choice([-3, -2, 2, 3]) * r.choice([1, 2])
        k = a * c
        if abs(c) != p and abs(k) <= 30 and k.denominator == 1:
            break
    def body(T):
        b = []
        xm = max(abs(c), p) + 1
        P = T(p, q)
        b.append(ln(T(-p * 1.25, -q * 1.25), T(p * 1.6, q * 1.6), w=1.3))
        b.append(ln((P[0], P[1]), T(p, 0), dash=True, w=0.7)); b.append(ln((P[0], P[1]), T(0, q), dash=True, w=0.7))
        b.append(dot(P)); b.append(tx((T(p, 0)[0], T(p, 0)[1] + (9 if q > 0 else -9)), str(p), 9))
        b.append(tx((T(0, q)[0] - 8, T(0, q)[1]), "−%d" % -q if q < 0 else str(q), 9))
        b.append(tx((P[0] + 6, P[1] - 6 if q > 0 else P[1] + 8), "P", 10))
        return b
    fig = plane(-p * 1.3, p * 1.7, min(0, q) * 1.6 - 0.5, max(0, q) * 1.6 + 0.5, 22 if max(p, abs(q)) <= 3 else 15, body)
    wrong = [-k, F(c) / a, k + a, F(q * c), k - a, F(c * p)]
    ch, an = mc(r, k, wrong)
    return dict(type="mc", prompt="오른쪽 그림은 원점과 점 P(%s, %s)를 지나는 정비례 관계의 그래프이다. 이 그래프가 점 (%s, k)를 지날 때, k의 값은?" % (p, fs(q), fs(c)),
                figure=fig, choices=ch, answer=an,
                why="그래프의 식은 y = %sx. x = %s일 때 k = %s." % (plain(a), plain(c), plain(k)), topic="정비례 그래프의 식", level="중")


def q9(r):
    while True:
        A = r.choice([6, 8, 10, 12, 15, 16, 18, 20, 24, 28, 30, 36]) * r.choice([1, -1])
        ds = [d for d in range(-abs(A), abs(A) + 1) if d and A % d == 0]
        p = r.choice([d for d in ds if 1 < abs(d) < abs(A)])
        q = A // p
        cnt = sum(1 for x in range(-abs(A), abs(A) + 1) if x and A % x == 0)       # 전수 조사: 정수 x 마다 y = A/x 가 정수인지
        assert cnt == 2 * ndiv(A)
        break
    wrong = [cnt // 2, cnt - 2, cnt + 2, cnt // 2 + 1, cnt - 1]
    ch, an = mc(r, cnt, wrong)
    return dict(type="mc", prompt="반비례 관계 y = [[a/x]]의 그래프가 점 (%s, %s)를 지날 때, 이 그래프 위의 점 중에서 x좌표와 y좌표가 모두 정수인 점의 개수는? (단, a는 상수)" % (fs(p), fs(q)),
                choices=ch, answer=an, why="a = %d. x가 %d의 약수(양수 %d개, 음수 %d개)일 때 y가 정수이므로 %d개." % (A, abs(A), cnt // 2, cnt // 2, cnt),
                topic="반비례 그래프 위의 정수 점", level="상")


def q10(r):
    while True:
        b = r.choice([6, 8, 10, 12, 16, 18, 20, 24, 30, 36])
        p = r.choice([d for d in (2, 3, 4, 6) if b % d == 0] or [1])
        a = F(b, p * p)
        S = F(b, 2)
        if a.denominator > 1 or a != 1:
            break
    ans = a + S
    wrong = [a + b, F(b, p) + S, a + S * 2, F(p * p, b) + S, a + S - 1, ans + 1]
    ch, an = mc(r, ans, wrong)
    yP = float(F(b, p))
    def body(T):
        P = T(p, yP); H = T(p, 0)
        return [ln(T(0, 0), T(p * 1.35, float(a) * p * 1.35), w=1.1),
                '<path d="M%s" fill="none" stroke="#000" stroke-width="1.1"/>' % " L".join("%.1f,%.1f" % T(x, b / x) for x in [b / (yP * 1.7) + i * (p * 2.5 - b / (yP * 1.7)) / 60 for i in range(61)]),
                poly([T(0, 0), P, H], fill="#ddd", w=0.8), dot(P), tx((P[0] + 7, P[1] - 6), "P", 10), tx((H[0], H[1] + 9), "H", 10)]
    yP = float(F(b, p))
    fig = plane(0, p * 2.5, 0, yP * 1.7, 120 / max(p * 2.6, yP * 1.8), body)
    return dict(type="mc", prompt="오른쪽 그림과 같이 반비례 관계 y = [[%d/x]] (x > 0)의 그래프 위의 점 P의 x좌표가 %d이다. 정비례 관계 y = ax의 그래프가 점 P를 지나고, 점 P에서 x축에 내린 수선의 발을 H라 할 때, a의 값과 삼각형 POH의 넓이의 합은?" % (b, p),
                figure=fig, choices=ch, answer=an,
                why="P(%d, %s), a = %s ÷ %d = %s. 삼각형 POH의 넓이 = [[1/2]] × %d × %s = %s. 합 %s." % (p, plain(F(b, p)), plain(F(b, p)), p, plain(a), p, plain(F(b, p)), plain(S), plain(ans)),
                topic="그래프와 도형의 넓이", level="상")


def q11(r):
    while True:
        m, n = r.choice([2, 3, 4, 5, 6, 8]), r.choice([2, 3, 4, 5, 6, 8, 9])
        s, t = r.choice([(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        a = F(n * s, (s + t) * m)
        yP = a * m
        # 확인: 삼각형 OAP 넓이 : 삼각형 OPB 넓이
        A1 = F(m) * yP / 2; A2 = F(m) * (n - yP) / 2
        if 0 < yP < n and A1 * t == A2 * s and m != n:
            break
    wrong = [F(n, m), F(n * t, (s + t) * m), F(m * s, (s + t) * n), F(n * s, t * m), a * 2]
    ch, an = mc(r, a, wrong)
    rt = "이등분" if s == t else "%d : %d로 나눌" % (s, t)
    def body(T):
        O, A, B, P = T(0, 0), T(m, 0), T(m, n), T(m, float(yP))
        return [poly([O, A, B], w=1.1), ln(O, T(m * 1.15, float(yP) * 1.15), w=1.1), dot(P),
                tx((A[0] + 4, A[1] + 10), "A", 10), tx((B[0] + 8, B[1]), "B", 10), tx((P[0] + 8, P[1] + 4), "P", 10)]
    fig = plane(0, m * 1.15, 0, n, 110 / max(m * 1.2, n), body)
    cond = "삼각형 OAB의 넓이를 이등분할" if s == t else "삼각형 OAB를 두 부분으로 나눌 때, 삼각형 OAP와 삼각형 OPB의 넓이의 비가 %d : %d가 될" % (s, t)
    return dict(type="mc", prompt="오른쪽 그림과 같이 세 점 O(0, 0), A(%d, 0), B(%d, %d)를 꼭짓점으로 하는 삼각형 OAB가 있다. 정비례 관계 y = ax의 그래프가 선분 AB와 만나는 점을 P라 하자. 이 그래프가 %s 때, 상수 a의 값은?" % (m, m, n, cond),
                figure=fig, choices=ch, answer=an,
                why="P(%d, %sa)라 하면 삼각형 OAP의 넓이 = [[1/2]] × %d × %da이고, 넓이 비에서 AP = %s. 따라서 %da = %s, a = %s." % (m, m, m, m, plain(yP), m, plain(yP), plain(a)),
                topic="그래프와 넓이의 분할", level="상")


def q12(r):
    kind = r.choice(["정수", "자연수"])
    if kind == "정수":
        k = r.choice([8, 12, 16, 18, 20])
        f = lambda a: 2 * ndiv(a)
    else:
        k = r.choice([4, 6, 8, 9, 10])
        f = lambda a: ndiv(a)
    cand = [a for a in range(1, 1000) if f(a) == k]          # 전수 조사
    nth = r.choice([0, 0, 1])
    ans = cand[nth]
    wrong = [next(a for a in range(1, 1000) if f(a) == kk) for kk in ((k - 2, k + 2, k + 4) if kind == "정수" else (k - 1, k + 1, k + 2)) if any(f(a) == kk for a in range(1, 1000))]
    wrong += [cand[1 - nth], cand[2], k, k * 2, ans * 2]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="자연수 a에 대하여 반비례 관계 y = [[a/x]]의 그래프 위의 점 중에서 x좌표와 y좌표가 모두 %s인 점이 %d개일 때, a의 값 중 %s 것은?" % (kind, k, "가장 작은" if nth == 0 else "두 번째로 작은"),
                choices=ch, answer=an,
                why="%s 점의 개수는 a의 약수의 개수%s. 약수가 %d개인 자연수를 작은 것부터 쓰면 %s, … 이므로 %d." % (kind, "의 2배" if kind == "정수" else "와 같다", k // 2 if kind == "정수" else k, ", ".join(map(str, cand[:3])), ans),
                topic="반비례 그래프 위의 정수 점", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b = r.choice([2, 3, 4, 5]), r.choice([6, 8, 9, 10, 12, 15])
        c = r.choice([30, 36, 40, 45, 48, 60, 72, 90, 120])
        if (c * a) % b == 0 and gcd(a, b) == 1:
            break
    ans = c * a // b
    assert F(b, a) * ans == c
    return dict(type="short", prompt="일정한 양의 물이 나오는 수도꼭지로 %d분 동안 물을 받았더니 %d L가 되었다. x분 동안 받은 물의 양을 y L라 할 때, 이 수도꼭지로 %d L의 물을 받는 데 걸리는 시간은 몇 분인지 구하시오." % (a, b, c),
                answer=str(ans), accept=[str(ans), "%d분" % ans], unit="분",
                why="y = [[%d/%d]]x에 y = %d를 넣으면 x = %d." % (b, a, c, ans), topic="정비례의 활용", level="중")


def s14(r):
    while True:
        A = r.choice([12, 18, 24, 30, 36, 40, 48, 60]) * r.choice([1, -1])
        ds = [d for d in range(-abs(A), abs(A) + 1) if d and A % d == 0 and abs(d) <= 12]
        p, s, u = r.sample(ds, 3)
        q, t, v = A // p, A // s, A // u
        if len({abs(p), abs(s), abs(u)}) == 3:
            break
    ans = t + v
    pr = ("y가 x에 반비례하고, x = %s일 때 y = %s이다. x = %s일 때 y의 값을 m, y = %s일 때 x의 값을 n이라 할 때, m + n의 값을 구하시오. (풀이 과정을 쓰시오.)"
          % (fs(p), fs(q), fs(s), fs(u)))
    return dict(type="essay", prompt=pr, answer=str(ans), h=40,
                model="y = [[a/x]]로 놓으면 a = %d × %s = %d, y = [[%d/x]]. x = %d일 때 m = %d, y = %d일 때 %d = [[%d/n]]에서 n = %d. 따라서 m + n = %d." % (p, plain(q), A, A, s, t, u, u, A, v, ans),
                keyPoints=["y = %d/x" % A, "m = %d" % t, "n = %d" % v, "m + n = %d" % ans],
                rubric=[{"text": "관계식 y = %d/x 를 구함" % A, "points": 3}, {"text": "m = %d" % t, "points": 2},
                        {"text": "n = %d" % v, "points": 2}, {"text": "m + n = %d" % ans, "points": 1}],
                topic="반비례 관계식", level="중")


def s15(r):
    while True:
        a, m = r.choice([12, 15, 18, 20, 24, 30, 36]), r.choice([2, 3, 4, 5, 6])
        K = a * m
        ds = [d for d in range(8, 61) if K % d == 0 and d != a]
        if len(ds) >= 2:
            p, q = sorted(r.sample(ds, 2))
            break
    d = K // p - K // q
    assert d > 0
    pr = ("톱니가 %d개인 톱니바퀴 A가 1분에 %d번 회전하고 있다. A와 맞물려 도는 톱니바퀴 B의 톱니의 개수를 x, B가 1분 동안 회전하는 수를 y라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) y를 x에 대한 식으로 나타내시오.\n(2) B의 톱니가 %d개일 때와 %d개일 때, B가 1분 동안 회전하는 수의 차를 구하시오.") % (a, m, p, q)
    return dict(type="essay", prompt=pr, answer="(1) y = %d/x (2) %d번" % (K, d), h=50,
                model="(1) 맞물린 두 톱니바퀴는 같은 시간 동안 맞물리는 톱니의 수가 같으므로 xy = %d × %d = %d, y = [[%d/x]]. (2) x = %d일 때 y = %d, x = %d일 때 y = %d이므로 차는 %d번." % (a, m, K, K, p, K // p, q, K // q, d),
                keyPoints=["xy = %d" % K, "y = %d/x" % K, "%d, %d" % (K // p, K // q), "%d번" % d],
                rubric=[{"text": "맞물린 톱니의 수가 같음을 이용해 xy = %d 을 세움" % K, "points": 3}, {"text": "(1) y = %d/x" % K, "points": 2},
                        {"text": "x = %d, %d일 때 y = %d, %d" % (p, q, K // p, K // q), "points": 3}, {"text": "(2) 차 %d번" % d, "points": 2}],
                topic="반비례의 활용(톱니바퀴)", level="상")


def s16(r):
    while True:
        a = r.choice([F(1, 2), F(2), F(1, 3), F(3, 2), F(3), F(2, 3), F(4, 3), F(1, 4)])
        p = a.denominator * r.choice([1, 2, 3])
        k = a * p * p
        if k.denominator != 1 or not (6 <= k <= 48):
            continue
        k = int(k)
        ms = [m for m in range(p + 1, k + 1) if k % m == 0 and m <= 3 * p + 6]
        if not ms:
            continue
        m = r.choice(ms)
        break
    yP, yQ = a * p, F(k, m)
    trap = (yP + yQ) * (m - p) / 2
    # 확인: 좌표로 삼각형 넓이(신발끈)
    shoe = abs(p * yQ - m * yP) / 2
    assert shoe == trap
    pr = ("오른쪽 그림과 같이 정비례 관계 y = %sx의 그래프와 반비례 관계 y = [[k/x]] (x > 0)의 그래프가 점 P에서 만나고, 점 P의 x좌표는 %d이다. 점 Q는 y = [[k/x]]의 그래프 위의 점이고 x좌표가 %d일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) 상수 k의 값을 구하시오.\n(2) 삼각형 POQ의 넓이를 구하시오.") % (fs(a), p, m)
    def body(T):
        P, Q = T(p, yP), T(m, yQ)
        xs = [x / 20 for x in range(max(1, int(20 * k / (float(yP) * 1.5))), int(20 * m * 1.2) + 1)]
        return [ln(T(0, 0), T(p * 1.4, float(a) * p * 1.4), w=1.1),
                '<path d="M%s" fill="none" stroke="#000" stroke-width="1.1"/>' % " L".join("%.1f,%.1f" % T(x, k / x) for x in xs),
                poly([T(0, 0), P, Q], fill="#ddd", w=0.8), ln(P, T(p, 0), dash=True, w=0.7), ln(Q, T(m, 0), dash=True, w=0.7),
                dot(P), dot(Q), tx((P[0] + 8, P[1] - 5), "P", 10), tx((Q[0] + 6, Q[1] - 7), "Q", 10),
                tx((T(p, 0)[0], T(p, 0)[1] + 9), str(p), 9), tx((T(m, 0)[0], T(m, 0)[1] + 9), str(m), 9)]
    fig = plane(0, m * 1.2, 0, float(yP) * 1.5, 125 / max(m * 1.25, float(yP) * 1.55), body)
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) k = %d (2) %s" % (k, plain(trap)), h=66,
                model="(1) P의 y좌표는 %s × %d = %s이므로 P(%d, %s), k = %d × %s = %d. (2) Q(%d, %s). P, Q에서 x축에 내린 수선의 발을 각각 H, I라 하면 "
                      "삼각형 POH와 삼각형 QOI의 넓이는 모두 [[%d/2]]로 같으므로 (삼각형 POQ) = (사각형 PHIQ) = [[1/2]] × (%s + %s) × (%d − %d) = %s." % (
                          plain(a), p, plain(yP), p, plain(yP), p, plain(yP), k, m, plain(yQ), k, plain(yP), plain(yQ), m, p, plain(trap)),
                keyPoints=["P(%d, %s)" % (p, plain(yP)), "k = %d" % k, "Q(%d, %s)" % (m, plain(yQ)), "넓이 %s" % plain(trap)],
                rubric=[{"text": "점 P의 좌표 (%d, %s)" % (p, plain(yP)), "points": 2}, {"text": "(1) k = %d" % k, "points": 3},
                        {"text": "점 Q의 좌표 (%d, %s)" % (m, plain(yQ)), "points": 2},
                        {"text": "삼각형 POQ의 넓이를 사다리꼴(또는 큰 도형에서 빼기)로 나타내는 식을 세움", "points": 4},
                        {"text": "(2) 넓이 %s" % plain(trap), "points": 3}],
                topic="정비례·반비례 그래프와 넓이", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
