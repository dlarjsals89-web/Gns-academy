#!/usr/bin/env python3
"""기하-01 포물선(g-parab) — ③ 응용 학교 시험형 20회분 (2층 기하팀, 2026-12-22).
범위: 포물선의 정의(초점·준선), y^2 = 4px · x^2 = 4py, 평행이동, 정의를 이용한 길이·넓이.
접선과 '이차곡선과 직선의 위치 관계'(판별식)는 다음 단원(g-conic)이므로 넣지 않는다.
정답은 Fraction/정확한 무리수(S)로 계산하고, 좌표를 잡아 (초점까지 거리) = (준선까지 거리)를 다시 계산해 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_lib import *
META = dict(unit="g-parab", tag="기하-01", title="포물선", grade="기하·미적분2")


def on_par(p, x, y):
    """y^2 = 4px 위의 점인지 + 정의 확인(초점 (p,0), 준선 x = −p)"""
    x, y, p = F(x), F(y), F(p)
    return y * y == 4 * p * x and (x - p) ** 2 + y * y == (x + p) ** 2


def peq(k, vx=True):
    """y^2 = kx 또는 x^2 = ky"""
    return ("y^2 = %sx" if vx else "x^2 = %sy") % co(k)


# ------------------------------------------------------------------ 선택형
def q1(r):
    k = r.choice([x for x in range(-24, 25, 4) if x != 0] + [2, 6, 10, -2, -6, -10])
    p = F(k, 4)
    vx = r.random() < 0.5
    ask = r.choice(["a-b", "a+2b"]) if p.denominator == 1 else "a-b"
    ans = p - (-p) if ask == "a-b" else p + 2 * (-p)
    assert on_par(p, p, 2 * p)
    f, d = ("(a, 0)", "x = b") if vx else ("(0, a)", "y = b")
    ch, a = mcn(r, ans, [p, 4 * p, -2 * p, -p, F(0), F(k, 2) + 1, 3 * p])
    return dict(type="mc", prompt="포물선 %s의 초점의 좌표를 %s, 준선의 방정식을 %s라 할 때, %s의 값은?" % (peq(k, vx), f, d, "a − b" if ask == "a-b" else "a + 2b"),
                choices=ch, answer=a,
                why="4p = %s에서 p = %s. 초점의 좌표에서 a = %s, 준선에서 b = %s이므로 구하는 값은 %s." % (n(k), n(p), n(p), n(-p), n(ans)),
                topic="포물선의 초점과 준선", level="하")


def q2(r):
    p = r.choice([1, 2, 3, 4, 5, 6]) * r.choice([1, -1])
    vx = r.random() < 0.5
    k = 4 * p
    fo = "(%d, 0)" % p if vx else "(0, %d)" % p
    dl = ("x = %s" if vx else "y = %s") % n(-p)
    form = "y^2 = kx" if vx else "x^2 = ky"
    assert on_par(p, p, 2 * p)
    ch, a = mcn(r, k, [p, 2 * p, -k, -2 * p, 8 * p, -p])
    return dict(type="mc", prompt="초점이 F%s이고 준선이 %s인 포물선의 방정식이 %s일 때, 상수 k의 값은?" % (fo.replace("-", "−"), dl, form), choices=ch, answer=a,
                why="p = %s이므로 k = 4p = %s." % (n(p), n(k)), topic="포물선의 방정식", level="하")


def q3(r):
    p = r.randint(1, 6)
    x0 = r.randint(1, 12)
    vx = r.random() < 0.5
    ans = x0 + p
    assert (x0 - p) ** 2 + 4 * p * x0 == ans * ans
    ch, a = mcn(r, ans, [x0, abs(x0 - p) or x0 + 2 * p + 1, x0 + 2 * p, x0 + 4 * p, 2 * x0 + p, x0 * p])
    return dict(type="mc", prompt="포물선 %s 위의 점 P의 %s좌표가 %d일 때, 이 포물선의 초점 F에 대하여 선분 PF의 길이는?" % (peq(4 * p, vx), "x" if vx else "y", x0),
                choices=ch, answer=a,
                why="준선은 %s = −%d. 포물선의 정의에서 PF는 P에서 준선까지의 거리와 같으므로 %d + %d = %d." % ("x" if vx else "y", p, x0, p, ans),
                topic="포물선의 정의", level="하")


def q4(r):
    p = r.randint(1, 5)
    s = r.choice([1, 2, 3, F(1, 2), F(3, 2)] if p % 2 == 0 else [1, 2, 3])
    y0 = 2 * p * s * r.choice([1, -1])
    x0 = p * s * s
    assert on_par(p, x0, y0) and F(y0).denominator == 1
    vx = r.random() < 0.5
    given = "(a, %s)" % n(y0) if vx else "(%s, a)" % n(y0)
    fo = "(%d, 0)" % p if vx else "(0, %d)" % p
    dl = ("x = −%d" if vx else "y = −%d") % p
    ch, a = mcn(r, x0, [abs(y0), F(y0 * y0, p), F(y0 * y0, 2 * p), F(y0 * y0, 8 * p), x0 + p, 4 * p])
    return dict(type="mc", prompt="초점이 F%s이고 준선이 %s인 포물선이 점 %s%s 지날 때, a의 값은?" % (fo, dl, given, "를" if True else ""), choices=ch, answer=a,
                why="포물선의 방정식은 %s. 점의 좌표를 대입하면 %s = %da에서 a = %s." % (peq(4 * p, vx), n(F(y0) ** 2), 4 * p, n(x0)),
                topic="포물선의 방정식", level="중")


def q5(r):
    p = r.randint(1, 6)
    d = r.randint(p + 1, p + 12)
    vx = r.random() < 0.5
    ans = d - p
    assert (ans - p) ** 2 + 4 * p * ans == d * d
    ax, other = ("y", "x") if vx else ("x", "y")
    ch, a = mcn(r, ans, [d, d + p, d - 2 * p if d > 2 * p else d + 2 * p, 2 * d - p, F(d, 2), d - p + 2])
    return dict(type="mc", prompt="포물선 %s 위의 점 P와 초점 F에 대하여 %s = %d일 때, 점 P와 %s축 사이의 거리는?" % (peq(4 * p, vx), ov("PF"), d, ax),
                choices=ch, answer=a,
                why="준선 %s = −%d까지의 거리가 PF = %d이므로 P의 %s좌표는 %d − %d = %d. 이것이 %s축까지의 거리이다." % (other, p, d, other, d, p, ans, ax),
                topic="포물선의 정의", level="중")


def q6(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3])
        h, q = r.randint(-4, 4), r.randint(-4, 4)
        if h != 0 and q != 0:
            break
    yt = r.random() < 0.5            # (y − q)^2 = 4p(x − h)
    if yt:
        eq = "%s = %s" % (sqr("y", q), "%s(%s)" % (co(4 * p), shift("x", h)))
        f, dl = (h + p, q), h - p
        why = "y^2 = %sx를 x축 방향으로 %s만큼, y축 방향으로 %s만큼 평행이동한 것이다. 초점 (%s, 0) → (%s, %s), 준선 x = %s → x = %s." % (co(4 * p), n(h), n(q), n(p), n(f[0]), n(f[1]), n(-p), n(dl))
        dv = "x"
    else:
        eq = "%s = %s" % (sqr("x", h), "%s(%s)" % (co(4 * p), shift("y", q)))
        f, dl = (h, q + p), q - p
        why = "x^2 = %sy를 x축 방향으로 %s만큼, y축 방향으로 %s만큼 평행이동한 것이다. 초점 (0, %s) → (%s, %s), 준선 y = %s → y = %s." % (co(4 * p), n(h), n(q), n(p), n(f[0]), n(f[1]), n(-p), n(dl))
        dv = "y"
    for t in range(-3, 4):          # 검산: 곡선 위 점에서 초점 거리 = 준선 거리
        X, Y = (h + F(t * t, 4 * p), q + t) if yt else (h + t, q + F(t * t, 4 * p))
        assert (X - f[0]) ** 2 + (Y - f[1]) ** 2 == ((X if yt else Y) - dl) ** 2
    ans = f[0] + f[1] + dl
    ch, a = mcn(r, ans, [h + q, f[0] + f[1], h + q + dl, f[0] + f[1] - dl, ans + 2 * p, ans - 2 * p, h + q + p])
    return dict(type="mc", prompt="포물선 %s의 초점의 좌표를 (a, b), 준선의 방정식을 %s = c라 할 때, a + b + c의 값은?" % (eq, dv), choices=ch, answer=a,
                why=why + " a + b + c = %s." % n(ans), topic="포물선의 평행이동", level="중")


def q7(r):
    while True:
        p = r.randint(1, 4)
        s, t = r.sample([1, 2, 3, F(1, 2), F(3, 2), -1, -2, -3], 2)
        x1, x2 = p * s * s, p * t * t
        if x1 != x2:
            break
    assert on_par(p, x1, 2 * p * s) and on_par(p, x2, 2 * p * t)
    tot = F(x1 + x2 + 2 * p)
    ans = F(x1 + x2) / 2
    d1 = S.sqrt((x1 - p) ** 2 + (2 * p * s) ** 2); d2 = S.sqrt((x2 - p) ** 2 + (2 * p * t) ** 2)
    assert d1.rat() and d2.rat() and d1.k + d2.k == tot and ans == (tot - 2 * p) / 2
    ans = int(ans) if ans.denominator == 1 else ans
    vx = r.random() < 0.5
    ch, a = mcn(r, ans, [F(tot) / 2, F(tot) - 2 * p, (F(tot) - p) / 2, F(tot) / 2 + p, (F(tot) - 4 * p) / 2 if tot > 4 * p else F(tot) + 1])
    return dict(type="mc", prompt="포물선 %s 위의 서로 다른 두 점 A, B와 초점 F에 대하여 %s + %s = %s일 때, 선분 AB의 중점의 %s좌표는?"
                % (peq(4 * p, vx), ov("AF"), ov("BF"), fs(tot), "x" if vx else "y"), choices=ch, answer=a,
                why="A, B의 %s좌표를 t₁, t₂라 하면 AF + BF = (t₁ + %d) + (t₂ + %d) = %s이므로 t₁ + t₂ = %s. 중점의 %s좌표는 %s."
                    % ("x" if vx else "y", p, p, n(tot), n(tot - 2 * p), "x" if vx else "y", n(ans)), topic="포물선의 정의", level="중")


def q8(r):
    while True:
        x0 = r.choice([1, 2, 3, 4, 6, 8, 9]) * r.choice([1, -1])
        y0 = r.choice([2, 3, 4, 6, 8]) * r.choice([1, -1])
        k = F(y0 * y0, x0)           # y^2 = kx
        p = k / 4
        if p.denominator <= 4 and abs(p) <= 9:
            break
    assert on_par(p, x0, y0)
    vx = r.random() < 0.5
    P = pt(x0, y0) if vx else pt(y0, x0)
    ans = -p
    ans = int(ans) if ans.denominator == 1 else ans
    ch, a = mcn(r, ans, [p, -k, k, -2 * p, 2 * p, -p / 2])
    return dict(type="mc", prompt="꼭짓점이 원점이고 초점이 %s축 위에 있는 포물선이 점 %s%s 지난다. 이 포물선의 준선의 방정식이 %s = k일 때, 상수 k의 값은?"
                % ("x" if vx else "y", P.replace("-", "−"), "을" if str(abs(x0 if not vx else y0))[-1] in "013678" else "를", "x" if vx else "y"), choices=ch, answer=a,
                why="포물선을 %s라 하고 점의 좌표를 대입하면 %d = 4p × %s, p = %s. 준선은 %s = −p = %s."
                    % ("y^2 = 4px" if vx else "x^2 = 4py", y0 * y0, par(x0), n(p), "x" if vx else "y", n(ans)), topic="포물선의 방정식 구하기", level="중")


SQ_PD = [(p, d) for p in range(1, 7) for d in range(p + 1, 21) if isqrt(4 * p * (d - p)) ** 2 == 4 * p * (d - p)]


def q9(r):
    p, d = r.choice(SQ_PD)
    x0, y0 = d - p, isqrt(4 * p * (d - p))
    assert on_par(p, x0, y0) and (x0 - p) ** 2 + y0 * y0 == d * d
    vx = r.random() < 0.5
    ans = F(p * y0, 2)                 # 삼각형 OFP: 밑변 OF = p, 높이 y0
    P, Fp = ((x0, y0), (p, 0)) if vx else ((y0, x0), (0, p))
    assert ans == F(abs(P[0] * Fp[1] - P[1] * Fp[0]), 2)       # 신발끈(원점 포함)
    ans = int(ans) if ans.denominator == 1 else ans
    ch, a = mcn(r, ans, [F(p * y0), F(d * y0, 2), F(p * x0, 2), F(x0 * y0, 2), F(p * d, 2), F(p * y0, 4)])
    return dict(type="mc", prompt="포물선 %s의 초점을 F라 하자. 포물선 위의 점 P에 대하여 %s = %d일 때, 삼각형 OFP의 넓이는? (단, O는 원점이다.)" % (peq(4 * p, vx), ov("PF"), d),
                choices=ch, answer=a,
                why="P의 %s좌표는 %d − %d = %d이고 %s^2 = %d × %d = %d에서 |%s| = %d. 밑변 OF = %d, 높이 %d이므로 넓이 ½ × %d × %d = %s."
                    % ("x" if vx else "y", d, p, x0, "y" if vx else "x", 4 * p, x0, y0 * y0, "y" if vx else "x", y0, p, y0, p, y0, n(ans)),
                topic="포물선의 정의와 넓이", level="중상")


def q10(r):
    p = r.randint(1, 6)
    vx = r.random() < 0.5
    kind = r.choice(["tri", "len", "tri"])
    assert on_par(p, p, 2 * p) and on_par(p, p, -2 * p)
    if kind == "tri":
        ans = 4 * p * p                   # A(p, 2p), B(p, −2p), C(−p, 0)
        assert F(abs((p - (-p)) * (-2 * p - 0) - (p - (-p)) * (2 * p - 0)), 2) == ans
        tail = "준선이 %s축과 만나는 점을 C라 할 때, 삼각형 ABC의 넓이는?" % ("x" if vx else "y")
        why = "초점을 지나고 축에 수직인 직선 위의 점을 포물선의 식에 대입하면 두 점은 초점에서 각각 2p = %d만큼 떨어져 있으므로 AB = %d. 초점과 준선 사이의 거리는 2p = %d이므로 넓이 ½ × %d × %d = %d." % (2 * p, 4 * p, 2 * p, 4 * p, 2 * p, ans)
        wrong = [2 * p * p, 8 * p * p, 4 * p, p * p, 16 * p * p, 6 * p * p]
    else:
        ans = 4 * p
        tail = "선분 AB의 길이는?"
        why = "초점을 지나고 축에 수직인 직선 위의 점을 포물선의 식에 대입하면 두 점은 초점에서 각각 2p = %d만큼 떨어져 있다. AB = 4p = %d." % (2 * p, ans)
        wrong = [2 * p, 8 * p, p, 16 * p, 4 * p + 2, 6 * p]
    ch, a = mcn(r, ans, wrong)
    return dict(type="mc", prompt="포물선 %s의 초점을 지나고 %s축에 수직인 직선이 포물선과 만나는 두 점을 A, B라 하자. %s" % (peq(4 * p, vx), "x" if vx else "y", tail),
                choices=ch, answer=a, why=why, topic="포물선의 초점을 지나는 현", level="중상")


def q11(r):
    while True:
        p = r.randint(1, 5)
        a0, b0 = r.randint(2, 12), r.randint(1, 8)
        if b0 * b0 < 4 * p * a0 and a0 != p:
            break
    ans = a0 + p
    # 검산: 포물선 위의 점을 촘촘히 훑어 PA + PF 의 최솟값
    best = min(math.hypot(t * t / (4 * p) - a0, t - b0) + t * t / (4 * p) + p for t in [i / 200 for i in range(-4000, 4001)])
    assert abs(best - ans) < 1e-3, (best, ans)
    vx = r.random() < 0.5
    A = "(%d, %d)" % ((a0, b0) if vx else (b0, a0))
    ch, a = mcn(r, ans, [a0, a0 + 2 * p, a0 + b0, abs(a0 - p), b0 + p, a0 + p + 1, a0 + p - 1])
    return dict(type="mc", prompt="포물선 %s의 초점을 F라 하자. 점 A%s와 포물선 위의 점 P에 대하여 %s + %s의 최솟값은?" % (peq(4 * p, vx), A, ov("PA"), ov("PF")),
                choices=ch, answer=a,
                why="P에서 준선 %s = −%d에 내린 수선의 발을 H라 하면 PF = PH이므로 PA + PF = PA + PH ≥ (A에서 준선까지의 거리) = %d + %d = %d. (A는 포물선의 안쪽에 있다.)"
                    % ("x" if vx else "y", p, a0, p, ans), topic="포물선의 정의와 최솟값", level="상")


def q12(r):
    p = r.choice([1, 2, 3, 4, 5, 6, 9, 12])
    ang = r.choice([60, 120])
    vx = r.random() < 0.5
    d = F(4 * p) if ang == 60 else F(4 * p, 3)
    c = F(1, 2) if ang == 60 else F(-1, 2)
    x0 = p + d * c                       # P = F + d(cos, sin)
    y2 = d * d * F(3, 4)
    assert y2 == 4 * p * x0 and x0 + p == d
    ans = int(d) if d.denominator == 1 else d
    ax = "x" if vx else "y"
    ch, a = mcn(r, ans, [F(2 * p), F(4 * p), F(4 * p, 3), F(8 * p, 3), F(3 * p), F(2 * p, 3), F(p)])
    return dict(type="mc", prompt="포물선 %s의 초점을 F라 하자. 포물선 위의 점 P에 대하여 반직선 FP가 %s축의 양의 방향과 이루는 각의 크기가 %d°일 때, 선분 PF의 길이는?" % (peq(4 * p, vx), ax, ang),
                choices=ch, answer=a,
                why="PF = d라 하면 P의 %s좌표는 %d %s [[d/2]]. 준선 %s = −%d까지의 거리가 d이므로 %d %s [[d/2]] + %d = d, d = %s."
                    % (ax, p, "+" if ang == 60 else "−", ax, p, p, "+" if ang == 60 else "−", p, n(d)), topic="포물선의 정의와 각", level="상")


# ------------------------------------------------------------------ 서답형·서술형
def s13(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3])
        h, q = r.randint(-4, 4), r.randint(-4, 4)
        if h != 0 and q != 0:
            break
    fx, dl = h + p, h - p
    a_, b_, c_ = -2 * q, -4 * p, q * q + 4 * p * h
    for t in range(-3, 4):
        Y = q + t; X = h + F(t * t, 4 * p)
        assert Y * Y + a_ * Y + b_ * X + c_ == 0 and (X - fx) ** 2 + (Y - q) ** 2 == (X - dl) ** 2
    ans = a_ + b_ + c_
    return dict(type="short", prompt="점 F(%s, %s)와 직선 x = %s에 이르는 거리가 같은 점 P의 자취의 방정식이 y^2 + ay + bx + c = 0일 때, a + b + c의 값을 구하시오. (단, a, b, c는 상수이다.)" % (n(fx), n(q), n(dl)),
                answer=n(ans), accept=acc(ans),
                why="초점 (%s, %s), 준선 x = %s이므로 꼭짓점 (%s, %s), p = %s. %s = %s(%s)를 전개하면 %s = 0. a + b + c = %s."
                    % (n(fx), n(q), n(dl), n(h), n(q), n(p), sqr("y", q), co(4 * p), shift("x", h), poly([(1, "y^2"), (a_, "y"), (b_, "x"), (c_, "")]), n(ans)),
                topic="포물선의 방정식(자취)", level="중상")


def s14(r):
    p, d = r.choice(SQ_PD)
    x0, y0 = d - p, isqrt(4 * p * (d - p))
    vx = r.random() < 0.6
    if vx:
        P0, F0, H0, A0 = (x0, y0), (p, 0), (-p, y0), (-p, 0)
    else:
        P0, F0, H0, A0 = (y0, x0), (0, p), (y0, -p), (0, -p)
    ax, ox = ("x", "y") if vx else ("y", "x")
    quad = [A0, F0, P0, H0]
    area = F(abs(sum(quad[i][0] * quad[(i + 1) % 4][1] - quad[(i + 1) % 4][0] * quad[i][1] for i in range(4))), 2)
    ans = F((2 * p + d) * y0, 2)
    assert area == ans and on_par(p, x0, y0)
    prompt = ("포물선 %s의 초점을 F, 준선이 %s축과 만나는 점을 A라 하자. 포물선 위의 점 P에서 준선에 내린 수선의 발을 H라 할 때, %s = %d이다. 사각형 AFPH의 넓이를 구하시오. (단, 점 P는 제1사분면 위에 있다.) (풀이 과정을 쓰시오.)"
              % (peq(4 * p, vx), ax, ov("PF"), d))
    return dict(type="essay", prompt=prompt, answer=n(ans), h=48,
                model="초점 F%s, 준선 %s = −%d, A%s. 포물선의 정의에서 PH = PF = %d이므로 P의 %s좌표는 %d − %d = %d. %s^2 = %d × %d = %d에서 P의 %s좌표는 %d. 사각형 AFPH는 AF ∥ HP인 사다리꼴이고 AF = %d, HP = %d, 높이 %d이므로 넓이 ½ × (%d + %d) × %d = %s."
                      % (ptx(*F0), ax, p, ptx(*A0), d, ax, d, p, x0, ox, 4 * p, x0, y0 * y0, ox, y0, 2 * p, d, y0, 2 * p, d, y0, n(ans)),
                keyPoints=["PH = PF = %d (포물선의 정의)" % d, "P%s" % ptx(*P0), "AF = %d, 높이 %d" % (2 * p, y0), "넓이 %s" % n(ans)],
                rubric=[{"text": "포물선의 정의(PH = PF)로 점 P의 %s좌표(= %d)를 구함" % (ax, x0), "points": 3},
                        {"text": "점 P의 %s좌표(= %d)를 구함" % (ox, y0), "points": 2},
                        {"text": "사각형 AFPH의 넓이 %s" % n(ans), "points": 3}],
                topic="포물선의 정의 활용", level="중상")


def s15(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3])
        h, q = r.randint(-4, 4), r.randint(-4, 4)
        t = r.choice([2, 4, 6]) * r.choice([1, -1])
        if h != 0 and q != 0 and F(t * t, 4 * p).denominator == 1:
            break
    yt = r.random() < 0.5
    u = F(t * t, 4 * p)                  # 축 방향으로 꼭짓점에서 떨어진 양
    if yt:
        eq = poly([(1, "y^2"), (-2 * q, "y"), (-4 * p, "x"), (q * q + 4 * p * h, "")]) + " = 0"
        std = "%s = %s(%s)" % (sqr("y", q), co(4 * p), shift("x", h))
        V, Fc, dl, dv = (h, q), (h + p, q), h - p, "x"
        P0 = (h + u, q + t)
        given = "y좌표가 %s" % n(P0[1])
    else:
        eq = poly([(1, "x^2"), (-2 * h, "x"), (-4 * p, "y"), (h * h + 4 * p * q, "")]) + " = 0"
        std = "%s = %s(%s)" % (sqr("x", h), co(4 * p), shift("y", q))
        V, Fc, dl, dv = (h, q), (h, q + p), q - p, "y"
        P0 = (h + t, q + u)
        given = "x좌표가 %s" % n(P0[0])
    dist2 = (P0[0] - Fc[0]) ** 2 + (P0[1] - Fc[1]) ** 2
    ans = abs((P0[0] if yt else P0[1]) - dl)
    assert dist2 == ans * ans and ans == abs(u) + abs(p)
    ans = int(ans)
    a1 = "초점 %s, 준선 %s = %s" % (ptx(*Fc), dv, n(dl))
    prompt = ("포물선 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 초점의 좌표와 준선의 방정식을 구하시오.\n(2) 이 포물선 위의 점 P의 %s일 때, 점 P와 초점 사이의 거리를 구하시오." % (eq, given))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %d" % (a1, ans), h=60,
                model="(1) 완전제곱식으로 고치면 %s. 꼭짓점 %s, p = %s이므로 %s. (2) P의 좌표는 %s. 포물선의 정의에서 P와 초점 사이의 거리는 P와 준선 사이의 거리와 같으므로 |%s − (%s)| = %d."
                      % (std, ptx(*V), n(p), a1, ptx(*P0), n(P0[0] if yt else P0[1]), n(dl), ans),
                keyPoints=[std, a1, "P%s" % ptx(*P0), "거리 %d" % ans],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % std, "points": 2},
                        {"text": "(1) 초점 %s" % ptx(*Fc), "points": 2}, {"text": "(1) 준선 %s = %s" % (dv, n(dl)), "points": 2},
                        {"text": "(2) 점 P의 좌표 %s를 구함 (또는 준선까지의 거리로 바꾸어 식을 세움)" % ptx(*P0), "points": 2},
                        {"text": "(2) 거리 %d" % ans, "points": 2}],
                topic="포물선의 평행이동과 정의", level="상")


ORI = [(p, o) for p in range(1, 7) for o in ("x+", "y+", "x-", "y-")]


def s16(r):
    p, o = r.choice(ORI)
    d = 4 * p
    y = S(2 * p) * S.sqrt(3)             # P(3p, 2√3 p)
    assert y.sq() == 4 * p * 3 * p and (3 * p - p) ** 2 + y.sq() == d * d and (2 * p) ** 2 + y.sq() == d * d      # PF = PH = FH = 4p
    area = S(F(d * d, 4)) * S.sqrt(3)
    assert area.sq() == F(3, 16) * d ** 4
    if o == "x+":
        eq, quad, Pt, dl = peq(4 * p), "제1사분면", "(%d, %s)" % (3 * p, y.txt()), "x = −%d" % p
    elif o == "x-":
        eq, quad, Pt, dl = peq(-4 * p), "제2사분면", "(−%d, %s)" % (3 * p, y.txt()), "x = %d" % p
    elif o == "y-":
        eq, quad, Pt, dl = peq(-4 * p, False), "제4사분면", "(%s, −%d)" % (y.txt(), 3 * p), "y = %d" % p
    else:
        eq, quad, Pt, dl = peq(4 * p, False), "제1사분면", "(%s, %d)" % (y.txt(), 3 * p), "y = −%d" % p
    prompt = ("포물선 %s의 초점을 F라 하고, 포물선 위의 점 P에서 준선에 내린 수선의 발을 H라 하자. 삼각형 PFH가 정삼각형일 때, 다음 물음에 답하시오. (단, 점 P는 %s 위에 있다.) (풀이 과정을 쓰시오.)\n"
              "(1) 선분 PF의 길이를 구하시오.\n(2) 점 P의 좌표와 삼각형 PFH의 넓이를 구하시오." % (eq, quad))
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) P%s, 넓이 %s" % (d, Pt, area.txt()), h=72,
                model="준선은 %s이고 초점과 준선 사이의 거리는 %d. (1) 포물선의 정의에서 PH = PF. ∠PHF = 60°이고 선분 PH는 준선에 수직이므로 선분 FH가 준선과 이루는 각은 30°. "
                      "따라서 FH × sin 30° = (초점과 준선 사이의 거리) = %d에서 FH = %d, PF = FH = %d. "
                      "(2) PH = %d이므로 P는 준선에서 %d만큼, 꼭짓점에서 축 방향으로 %d만큼 떨어져 있다. 포물선의 식에 대입하면 P%s. 넓이는 [[√{3}/4]] × %d^2 = %s."
                      % (dl, 2 * p, 2 * p, d, d, d, d, 3 * p, Pt, d, area.txt()),
                keyPoints=["PH = PF (포물선의 정의)", "초점과 준선 사이의 거리 %d" % (2 * p), "PF = %d" % d, "P%s" % Pt, "넓이 %s" % area.txt()],
                rubric=[{"text": "포물선의 정의에서 PH = PF임을 씀", "points": 3},
                        {"text": "초점과 준선 사이의 거리 %d과 정삼각형의 각(또는 FH^2을 좌표로 계산)을 이용해 식을 세움" % (2 * p) if str(2 * p)[-1] in "013678" else "초점과 준선 사이의 거리 %d와 정삼각형의 각(또는 FH^2을 좌표로 계산)을 이용해 식을 세움" % (2 * p), "points": 3},
                        {"text": "(1) PF = %d" % d, "points": 3},
                        {"text": "(2) 점 P의 좌표 %s" % Pt, "points": 2},
                        {"text": "(2) 삼각형 PFH의 넓이 %s" % area.txt(), "points": 3}],
                topic="포물선의 정의와 정삼각형", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
