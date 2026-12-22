#!/usr/bin/env python3
"""기하-03 쌍곡선(g-hyper) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하팀, 2026-12-22).
범위: 쌍곡선의 정의, 표준형, 초점·꼭짓점·주축·점근선, 평행이동. 접선은 넣지 않는다(g-conic).
정답은 코드로 계산하고 쌍곡선 위의 점에서 두 초점까지 거리의 차로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from geo_lib import *
META = dict(unit="g-hyper", tag="기하-03", title="쌍곡선", grade="기하·미적분2")

HTRI = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13)]
HYP_AC = [(a, c * c - a * a, c) for a in range(2, 7) for c in range(a + 1, 9) if 2 <= c * c - a * a <= 50]
HYP_SQ = [(a, b) for a in range(2, 8) for b in range(2, 8) if a != b]


def H(A, B, yf):
    return hyp(B, A, -1) if yf else hyp(A, B)


def chk(A, B):
    a, c = math.sqrt(A), math.sqrt(A + B)
    for t in (0.2, 0.7, 1.3, -0.9):
        x, y = a * math.cosh(t), math.sqrt(B) * math.sinh(t)
        assert abs(abs(math.hypot(x - c, y) - math.hypot(x + c, y)) - 2 * a) < 1e-9
    return True


DEF = [("평면 위의 서로 다른 두 점 F, F′에서의 거리의 ( )가 일정한 점들의 집합을 쌍곡선이라 한다.", "차", []),
       ("쌍곡선의 정의에 쓰이는 두 정점 F, F′을 쌍곡선의 ( )이라 한다.", "초점", []),
       ("쌍곡선의 두 꼭짓점을 이은 선분을 쌍곡선의 ( )이라 한다.", "주축", []),
       ("쌍곡선의 주축의 중점을 쌍곡선의 ( )이라 한다.", "중심", []),
       ("쌍곡선 위의 점이 한없이 멀어질 때 가까워지는 직선을 쌍곡선의 ( )이라 한다.", "점근선", []),
       ("쌍곡선과 두 초점을 지나는 직선이 만나는 두 점을 쌍곡선의 ( )이라 한다.", "꼭짓점", [])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="쌍곡선의 정의와 용어")


FORM = [("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1의 초점이 (±c, 0)이면 c^2 = ( )이다.", "a^2 + b^2", ["a^2+b^2", "a²+b²", "a² + b²", "b^2 + a^2", "b^2+a^2"]),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1 (a > 0, b > 0)에서 두 초점까지 거리의 차는 ( )이다.", "2a", []),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = −1 (a > 0, b > 0)에서 두 초점까지 거리의 차는 ( )이다.", "2b", []),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1 (a > 0, b > 0)의 주축의 길이는 ( )이다.", "2a", []),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = −1 (a > 0, b > 0)의 초점은 ( )축 위에 있다.", "y", ["y축"]),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1 (a > 0, b > 0)의 두 꼭짓점 사이의 거리는 ( )이다.", "2a", []),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1 (a > 0, b > 0)의 점근선은 y = ±( )x이다.", "b/a", ["[[b/a]]", "(b/a)"])]


def b2(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="쌍곡선의 방정식(공식)")


def b3(r):
    a, B, c = r.choice(HYP_AC); A = a * a; chk(A, B)
    return dict(prompt="쌍곡선 %s의 초점의 좌표가 (c, 0), (−c, 0)일 때, 양수 c = ( )이다." % hyp(A, B), answer=str(c), topic="쌍곡선의 초점", why="c^2 = %d + %d = %d" % (A, B, c * c))


def b4(r):
    a, B, c = r.choice(HYP_AC); A = a * a; chk(A, B)
    return dict(prompt="쌍곡선 %s의 초점의 좌표가 (0, c), (0, −c)일 때, 양수 c = ( )이다." % hyp(B, A, -1), answer=str(c), topic="쌍곡선의 초점", why="c^2 = %d + %d = %d" % (B, A, c * c))


def b5(r):
    a, b = r.choice(HYP_SQ); chk(a * a, b * b)
    return dict(prompt="쌍곡선 %s의 주축의 길이는 ( )이다." % hyp(a * a, b * b), answer=str(2 * a), topic="주축", why="꼭짓점 (±%d, 0)" % a)


def b6(r):
    a, b = r.choice(HYP_SQ); chk(a * a, b * b)
    return dict(prompt="쌍곡선 %s의 주축의 길이는 ( )이다." % hyp(b * b, a * a, -1), answer=str(2 * a), topic="주축", why="꼭짓점 (0, ±%d)" % a)


def b7(r):
    a, b = r.choice(HYP_SQ); yf = r.random() < 0.5
    m = F(a, b) if yf else F(b, a)
    X2, Y2 = (b * b, a * a) if yf else (a * a, b * b)
    assert F(1, X2) - m * m / Y2 == 0
    return dict(prompt="쌍곡선 %s의 점근선의 방정식은 y = ±kx이다. 이때 양수 k = ( )이다." % H(a * a, b * b, yf), answer=plain(m), accept=acc(m), topic="점근선",
                why="x^2/%d = y^2/%d" % (X2, Y2))


def b8(r):
    a, B, c = r.choice(HYP_AC); A = a * a
    d = r.randint(c - a + 1, c + a + 4)
    x = F(a * (d + a), c); y2 = B * (x * x / A - 1)
    assert x > a and y2 > 0 and (x - c) ** 2 + y2 == d * d and (x + c) ** 2 + y2 == (d + 2 * a) ** 2
    return dict(prompt="쌍곡선 %s 위의 점 P와 두 초점 F, F′에서 PF = %d, PF < PF′이면 PF′ = ( )이다." % (hyp(A, B), d),
                answer=str(d + 2 * a), topic="쌍곡선의 정의", why="PF′ − PF = %d" % (2 * a))


def b9(r):
    a, b = r.choice(HYP_SQ); yf = r.random() < 0.5
    return dict(prompt="쌍곡선 %s의 꼭짓점 중 %s좌표가 양수인 점의 %s좌표는 ( )이다." % (H(a * a, b * b, yf), "y" if yf else "x", "y" if yf else "x"), answer=str(a), topic="꼭짓점",
                why="꼭짓점 %s" % ("(0, ±%d)" % a if yf else "(±%d, 0)" % a))


def b10(r):
    a, B, c = r.choice(HYP_AC); A = a * a; chk(A, B)
    return dict(prompt="초점이 (±%d, 0), 주축의 길이가 %d인 쌍곡선 [[x^2/%d]] − [[y^2/k]] = 1에서 k = ( )이다." % (c, 2 * a, A),
                answer=str(B), topic="쌍곡선의 방정식", why="%d − %d" % (c * c, A))


def b11(r):
    a, B, c = r.choice(HYP_AC); A = a * a; chk(A, B)
    return dict(prompt="초점이 (0, ±%d), 거리의 차가 %d인 쌍곡선 [[x^2/k]] − [[y^2/%d]] = −1에서 k = ( )이다." % (c, 2 * a, A),
                answer=str(B), topic="쌍곡선의 방정식", why="%d − %d" % (c * c, A))


def b12(r):
    while True:
        a, b = r.choice(HYP_SQ)
        if gcd(a, b) == 1:
            break
    m = F(b, a)
    assert F(1, a * a) - m * m / (b * b) == 0
    return dict(prompt="점근선이 y = ±%sx인 쌍곡선 [[x^2/%d]] − [[y^2/k]] = 1에서 k = ( )이다." % (fs(m), a * a),
                answer=str(b * b), topic="점근선과 방정식", why="b/a = %s, a = %d → b = %d" % (plain(m), a, b))


def tr(r):
    while True:
        a, b, c = r.choice(HTRI[:2])
        h, q = r.randint(-5, 5), r.randint(-5, 5)
        if h != 0 and q != 0 and h != q:
            break
    yf = r.random() < 0.5
    X2, Y2 = (b * b, a * a) if yf else (a * a, b * b)
    eq = "[[%s/%d]] − [[%s/%d]] = %s" % (sqr("x", h), X2, sqr("y", q), Y2, "−1" if yf else "1")
    f1, f2 = ((h, q + c), (h, q - c)) if yf else ((h + c, q), (h - c, q))
    for t in (0.3, -0.8, 1.1):
        if yf:
            x, y = h + math.sqrt(X2) * math.sinh(t), q + math.sqrt(Y2) * math.cosh(t)
        else:
            x, y = h + math.sqrt(X2) * math.cosh(t), q + math.sqrt(Y2) * math.sinh(t)
        assert abs(abs(math.dist((x, y), f1) - math.dist((x, y), f2)) - 2 * a) < 1e-9
    return a, b, c, h, q, yf, eq, f1, f2


def b13(r):
    a, b, c, h, q, yf, eq, f1, f2 = tr(r)
    return dict(prompt="쌍곡선 %s의 중심의 좌표는 ( )이다." % eq, answer=ptx(h, q), accept=ptacc(h, q), topic="평행이동한 쌍곡선", why="중심 (0, 0)을 평행이동")


def b14(r):
    a, b, c, h, q, yf, eq, f1, f2 = tr(r)
    return dict(prompt="쌍곡선 %s의 두 초점 중 %s좌표가 큰 것의 좌표는 ( )이다." % (eq, "y" if yf else "x"), answer=ptx(*f1), accept=ptacc(*f1), topic="평행이동한 쌍곡선",
                why="c = %d, 중심 %s" % (c, ptx(h, q)))


def b15(r):
    a, b, c, h, q, yf, eq, f1, f2 = tr(r)
    ask = r.choice(["주축의 길이", "두 초점 사이의 거리"])
    v = 2 * a if ask == "주축의 길이" else 2 * c
    return dict(prompt="쌍곡선 %s의 %s는 ( )이다." % (eq, ask), answer=str(v), topic="평행이동한 쌍곡선", why="평행이동해도 길이는 변하지 않는다")


# ------------------------------------------------------------------ 서술형
def e1(r):
    a, B, c = r.choice(HYP_AC); A = a * a; yf = r.random() < 0.4; chk(A, B)
    if yf:
        fo, eq, eqt = "F(0, %d), F′(0, −%d)" % (c, c), hyp(B, A, -1), "x^2/%d − y^2/%d = −1" % (B, A)
    else:
        fo, eq, eqt = "F(%d, 0), F′(−%d, 0)" % (c, c), hyp(A, B), "x^2/%d − y^2/%d = 1" % (A, B)
    return dict(prompt="쌍곡선의 정의를 쓰고, 두 초점 %s에서의 거리의 차가 %d인 쌍곡선의 방정식을 구하시오." % (fo, 2 * a),
                model="쌍곡선은 두 초점에서의 거리의 차가 일정한 점들의 집합이다. 거리의 차가 주축의 길이이므로 주축의 길이의 반은 %d이고, c = %d이므로 다른 쪽 분모는 %d − %d = %d. 초점이 %s축 위에 있으므로 %s."
                      % (a, c, c * c, A, B, "y" if yf else "x", eq),
                keyPoints=["두 초점에서의 거리의 차가 일정", "주축의 길이 %d" % (2 * a), "%d − %d = %d" % (c * c, A, B), eqt],
                rubric=[{"text": "쌍곡선의 정의: 두 초점에서의 거리의 차가 일정한 점들의 집합", "points": 2},
                        {"text": "거리의 차 = 주축의 길이에서 한쪽 분모(= %d), c^2(= %d)에서 이를 빼서 다른 쪽 분모(= %d)를 구함" % (A, c * c, B), "points": 2},
                        {"text": "쌍곡선의 방정식 %s" % eqt, "points": 1}], h=54)


def e2(r):
    a, b, c, h, q, yf, eq0, f1, f2 = tr(r)
    X2, Y2 = (b * b, a * a) if yf else (a * a, b * b)
    sg = -1 if yf else 1
    g = gcd(X2, Y2); cx, cy = Y2 // g, X2 // g
    const = cx * h * h - cy * q * q - sg * X2 * Y2 // g
    eq = poly([(cx, "x^2"), (-cy, "y^2"), (-2 * cx * h, "x"), (2 * cy * q, "y"), (const, "")]) + " = 0"
    for t in (0.3, -0.8, 1.1):
        if yf:
            x, y = h + math.sqrt(X2) * math.sinh(t), q + math.sqrt(Y2) * math.cosh(t)
        else:
            x, y = h + math.sqrt(X2) * math.cosh(t), q + math.sqrt(Y2) * math.sinh(t)
        assert abs(cx * x * x - cy * y * y - 2 * cx * h * x + 2 * cy * q * y + const) < 1e-7
    m = F(isqrt(Y2), isqrt(X2))
    stdt = "%s/%d − %s/%d = %s" % (sqr("x", h), X2, sqr("y", q), Y2, "−1" if yf else "1")
    fs_ = "%s, %s" % (ptx(*f1), ptx(*f2))
    asy = "%s = ±%s(%s)" % (shift("y", q), fs(m), shift("x", h))
    asyt = "%s = ±(%s)(%s)" % (shift("y", q), plain(m), shift("x", h))
    return dict(prompt="쌍곡선 %s의 중심의 좌표, 두 초점의 좌표, 점근선의 방정식을 구하시오." % eq,
                model="완전제곱식으로 고치면 %s. 중심 %s. c^2 = %d + %d = %d에서 c = %d이고 초점은 중심에서 %s축 방향으로 %d만큼 떨어져 있으므로 %s. 점근선은 %s."
                      % (eq0, ptx(h, q), X2, Y2, c * c, c, "y" if yf else "x", c, fs_, asy),
                keyPoints=[stdt, "중심 %s" % ptx(h, q), "초점 %s" % fs_, "점근선 %s" % asyt],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % stdt, "points": 2}, {"text": "중심 %s" % ptx(h, q), "points": 1},
                        {"text": "두 초점 %s" % fs_, "points": 1}, {"text": "점근선 %s" % asyt, "points": 1}], h=54)


BOTH = [(A, B) for A in range(3, 41) for B in range(2, A) if isqrt(A - B) ** 2 == A - B and isqrt(A + B) ** 2 == A + B]
BOTH += [(A, B) for A in range(3, 41) for B in range(2, A) if isqrt(A - B) ** 2 == A - B and (A, B) not in BOTH][::3]


def e3(r):
    A, B = r.choice(BOTH)
    ce, ch_ = S.sqrt(A - B), S.sqrt(A + B)
    chk(A, B)
    assert abs(math.hypot(0 - ce.val(), math.sqrt(B)) * 2 - 2 * math.sqrt(A)) < 1e-9       # 타원 단축 끝점에서 거리의 합 2a
    return dict(prompt="타원 %s과 쌍곡선 %s의 초점의 좌표를 각각 구하고, 두 곡선에서 초점을 구하는 식이 어떻게 다른지 설명하시오." % (ell(A, B), hyp(A, B)),
                model="타원은 c^2 = a^2 − b^2 = %d − %d = %d이므로 초점 (%s, 0), (−%s, 0). 쌍곡선은 c^2 = a^2 + b^2 = %d + %d = %d이므로 초점 (%s, 0), (−%s, 0). 타원은 분모의 차, 쌍곡선은 분모의 합으로 c^2을 구한다."
                      % (A, B, A - B, ce.txt(), ce.txt(), A, B, A + B, ch_.txt(), ch_.txt()),
                keyPoints=["타원 c^2 = %d, 초점 (±%s, 0)" % (A - B, ce.txt()), "쌍곡선 c^2 = %d, 초점 (±%s, 0)" % (A + B, ch_.txt()), "타원은 차, 쌍곡선은 합"],
                rubric=[{"text": "타원의 초점 (%s, 0), (−%s, 0)" % (ce.txt(), ce.txt()), "points": 2},
                        {"text": "쌍곡선의 초점 (%s, 0), (−%s, 0)" % (ch_.txt(), ch_.txt()), "points": 2},
                        {"text": "타원은 c^2 = a^2 − b^2, 쌍곡선은 c^2 = a^2 + b^2임을 설명", "points": 1}], h=54)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
