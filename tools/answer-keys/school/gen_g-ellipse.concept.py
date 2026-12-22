#!/usr/bin/env python3
"""기하-02 타원(g-ellipse) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하팀, 2026-12-22).
범위: 타원의 정의, 표준형, 초점·꼭짓점·장축·단축, 평행이동. 접선은 넣지 않는다(g-conic).
정답은 코드로 계산하고 타원 위의 점에서 두 초점까지 거리의 합으로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from geo_lib import *
META = dict(unit="g-ellipse", tag="기하-02", title="타원", grade="기하·미적분2")

ELL_AC = [(A, A - c * c, c) for A in range(4, 51) for c in range(1, 7) if 2 <= A - c * c]
ELL_SQ = [(a, b) for a in range(2, 8) for b in range(2, 8) if a > b]
ELL_AC2 = [(a, c) for a in range(2, 8) for c in range(1, a) if a * a - c * c >= 2]


def E(A, B, swap):
    return ell(B, A) if swap else ell(A, B)


def chk(A, B, h=0, q=0):
    a, c = math.sqrt(A), math.sqrt(A - B)
    for i in range(10):
        t = 0.3 + i * 0.6
        x, y = a * math.cos(t), math.sqrt(B) * math.sin(t)
        assert abs(math.hypot(x - c, y) + math.hypot(x + c, y) - 2 * a) < 1e-9
    return True


DEF = [("평면 위의 서로 다른 두 점 F, F′에서의 거리의 ( )이 일정한 점들의 집합을 타원이라 한다.", "합", []),
       ("타원의 정의에 쓰이는 두 정점 F, F′을 타원의 ( )이라 한다.", "초점", []),
       ("타원의 네 꼭짓점을 이은 두 선분 중 긴 것을 ( )이라 한다.", "장축", []),
       ("타원의 네 꼭짓점을 이은 두 선분 중 짧은 것을 ( )이라 한다.", "단축", []),
       ("타원의 장축과 단축이 만나는 점을 타원의 ( )이라 한다.", "중심", []),
       ("타원의 두 초점은 항상 장축, 단축 중 ( ) 위에 있다.", "장축", ["장"])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="타원의 정의와 용어")


FORM = [("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (a > b > 0)의 초점이 (±c, 0)이면 c^2 = ( )이다.", "a^2 − b^2", ["a^2-b^2", "a²−b²", "a²-b²", "a^2 - b^2"]),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (b > a > 0)의 초점이 (0, ±c)이면 c^2 = ( )이다.", "b^2 − a^2", ["b^2-a^2", "b²−a²", "b²-a²", "b^2 - a^2"]),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (a > b > 0)에서 두 초점까지 거리의 합은 ( )이다.", "2a", []),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (b > a > 0)에서 두 초점까지 거리의 합은 ( )이다.", "2b", []),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (a > b > 0)의 장축의 길이는 ( )이다.", "2a", []),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (a > b > 0)의 단축의 길이는 ( )이다.", "2b", []),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 (b > a > 0)의 초점은 ( )축 위에 있다.", "y", ["y축"])]


def b2(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="타원의 방정식(공식)")


def b3(r):
    A, B, c = r.choice(ELL_AC); chk(A, B)
    return dict(prompt="타원 %s의 초점의 좌표가 (c, 0), (−c, 0)일 때, 양수 c = ( )이다." % ell(A, B), answer=str(c), topic="타원의 초점", why="c^2 = %d − %d = %d" % (A, B, c * c))


def b4(r):
    A, B, c = r.choice(ELL_AC); chk(A, B)
    return dict(prompt="타원 %s의 초점의 좌표가 (0, c), (0, −c)일 때, 양수 c = ( )이다." % ell(B, A), answer=str(c), topic="타원의 초점", why="c^2 = %d − %d = %d" % (A, B, c * c))


def b5(r):
    a, b = r.choice(ELL_SQ); swap = r.random() < 0.5; chk(a * a, b * b)
    return dict(prompt="타원 %s의 장축의 길이는 ( )이다." % E(a * a, b * b, swap), answer=str(2 * a), topic="장축", why="2 × %d" % a)


def b6(r):
    a, b = r.choice(ELL_SQ); swap = r.random() < 0.5; chk(a * a, b * b)
    return dict(prompt="타원 %s의 단축의 길이는 ( )이다." % E(a * a, b * b, swap), answer=str(2 * b), topic="단축", why="2 × %d" % b)


def b7(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk(A, B)
    return dict(prompt="타원 %s 위의 점에서 두 초점까지의 거리의 합은 ( )이다." % E(A, B, swap), answer=str(2 * a), topic="타원의 정의", why="장축의 길이 2 × %d" % a)


def b8(r):
    while True:
        a, c = r.choice([x for x in ELL_AC2 if x[1] >= 2]); A, B = a * a, a * a - c * c
        d = r.randint(a - c + 1, a + c - 1)
        if d != a:
            break
    swap = r.random() < 0.5
    x = F(a * (a - d), c); y2 = B * (1 - x * x / A)
    assert y2 >= 0 and (x - c) ** 2 + y2 == d * d and (x + c) ** 2 + y2 == (2 * a - d) ** 2
    return dict(prompt="타원 %s 위의 점 P와 두 초점 F, F′에서 PF = %d이면 PF′ = ( )이다." % (E(A, B, swap), d), answer=str(2 * a - d), topic="타원의 정의", why="%d − %d" % (2 * a, d))


def b9(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk(A, B)
    return dict(prompt="타원 %s 위의 점 P와 두 초점 F, F′에 대하여 △PFF′의 둘레의 길이는 ( )이다." % E(A, B, swap),
                answer=str(2 * a + 2 * c), topic="타원의 정의", why="2a + 2c = %d + %d" % (2 * a, 2 * c))


def b10(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; chk(A, B)
    return dict(prompt="초점이 (±%d, 0), 장축의 길이가 %d인 타원 [[x^2/%d]] + [[y^2/k]] = 1에서 k = ( )이다." % (c, 2 * a, A),
                answer=str(B), topic="타원의 방정식", why="%d − %d" % (A, c * c))


def b11(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; chk(A, B)
    return dict(prompt="초점이 (0, ±%d), 거리의 합이 %d인 타원 [[x^2/k]] + [[y^2/%d]] = 1에서 k = ( )이다." % (c, 2 * a, A),
                answer=str(B), topic="타원의 방정식", why="%d − %d" % (A, c * c))


def b12(r):
    a, b = r.choice(ELL_SQ); swap = r.random() < 0.5
    X, Y = (b, a) if swap else (a, b)
    ax = r.choice("xy")
    v = X if ax == "x" else Y
    return dict(prompt="타원 %s의 꼭짓점 중 %s좌표가 양수인 점의 %s좌표는 ( )이다." % (E(a * a, b * b, swap), ax, ax), answer=str(v), topic="타원의 꼭짓점",
                why="꼭짓점 (±%d, 0), (0, ±%d)" % (X, Y))


def tr(r):
    while True:
        a, c = r.choice([(5, 3), (5, 4), (3, 1), (2, 1), (4, 2), (6, 4), (4, 1), (3, 2), (4, 3), (6, 2)])
        h, q = r.randint(-5, 5), r.randint(-5, 5)
        if h != 0 and q != 0 and h != q:
            break
    A, B = a * a, a * a - c * c
    swap = r.random() < 0.5
    X2, Y2 = (B, A) if swap else (A, B)
    eq = "[[%s/%d]] + [[%s/%d]] = 1" % (sqr("x", h), X2, sqr("y", q), Y2)
    f1, f2 = ((h, q + c), (h, q - c)) if swap else ((h + c, q), (h - c, q))
    for t in range(6):
        x, y = h + math.sqrt(X2) * math.cos(t + .2), q + math.sqrt(Y2) * math.sin(t + .2)
        assert abs(math.dist((x, y), f1) + math.dist((x, y), f2) - 2 * a) < 1e-9
    return a, c, h, q, swap, eq, f1, f2


def b13(r):
    a, c, h, q, swap, eq, f1, f2 = tr(r)
    return dict(prompt="타원 %s의 중심의 좌표는 ( )이다." % eq, answer=ptx(h, q), accept=ptacc(h, q), topic="평행이동한 타원", why="중심 (0, 0)을 평행이동")


def b14(r):
    a, c, h, q, swap, eq, f1, f2 = tr(r)
    big = "y" if swap else "x"
    return dict(prompt="타원 %s의 두 초점 중 %s좌표가 큰 것의 좌표는 ( )이다." % (eq, big), answer=ptx(*f1), accept=ptacc(*f1), topic="평행이동한 타원", why="c = %d, 중심 %s" % (c, ptx(h, q)))


def b15(r):
    a, c, h, q, swap, eq, f1, f2 = tr(r)
    ask = r.choice(["장축의 길이", "두 초점 사이의 거리"])
    v = 2 * a if ask == "장축의 길이" else 2 * c
    return dict(prompt="타원 %s의 %s는 ( )이다." % (eq, ask), answer=str(v), topic="평행이동한 타원", why="평행이동해도 길이는 변하지 않는다")


# ------------------------------------------------------------------ 서술형
def e1(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.4; chk(A, B)
    if swap:
        fo, eq, eqt = "F(0, %d), F′(0, −%d)" % (c, c), ell(B, A), "x^2/%d + y^2/%d = 1" % (B, A)
    else:
        fo, eq, eqt = "F(%d, 0), F′(−%d, 0)" % (c, c), ell(A, B), "x^2/%d + y^2/%d = 1" % (A, B)
    return dict(prompt="타원의 정의를 쓰고, 두 초점 %s에서의 거리의 합이 %d인 타원의 방정식을 구하시오." % (fo, 2 * a),
                model="타원은 두 초점에서의 거리의 합이 일정한 점들의 집합이다. 거리의 합이 장축의 길이이므로 장축의 길이의 반은 %d이고, c = %d이므로 단축의 길이의 반의 제곱은 %d − %d = %d. 초점이 %s축 위에 있으므로 %s."
                      % (a, c, A, c * c, B, "y" if swap else "x", eq),
                keyPoints=["두 초점에서의 거리의 합이 일정", "장축의 길이 %d" % (2 * a), "%d − %d = %d" % (A, c * c, B), eqt],
                rubric=[{"text": "타원의 정의: 두 초점에서의 거리의 합이 일정한 점들의 집합", "points": 2},
                        {"text": "거리의 합 = 장축의 길이에서 한쪽 분모(= %d), c^2(= %d)을 빼서 다른 쪽 분모(= %d)를 구함" % (A, c * c, B), "points": 2},
                        {"text": "타원의 방정식 %s" % eqt, "points": 1}], h=62)


def e2(r):
    while True:
        a, c = r.choice([(5, 3), (5, 4), (3, 1), (2, 1), (4, 2), (6, 4), (4, 1), (3, 2)])
        h, q = r.randint(-3, 3), r.randint(-3, 3)
        if h != 0 and q != 0:
            break
    A, B = a * a, a * a - c * c
    swap = r.random() < 0.5
    X2, Y2 = (B, A) if swap else (A, B)
    g = gcd(X2, Y2); cx, cy = Y2 // g, X2 // g
    const = cx * h * h + cy * q * q - X2 * Y2 // g
    eq = poly([(cx, "x^2"), (cy, "y^2"), (-2 * cx * h, "x"), (-2 * cy * q, "y"), (const, "")]) + " = 0"
    f1, f2 = ((h, q + c), (h, q - c)) if swap else ((h + c, q), (h - c, q))
    for t in range(8):
        x, y = h + math.sqrt(X2) * math.cos(t + .3), q + math.sqrt(Y2) * math.sin(t + .3)
        assert abs(cx * x * x + cy * y * y - 2 * cx * h * x - 2 * cy * q * y + const) < 1e-8
        assert abs(math.dist((x, y), f1) + math.dist((x, y), f2) - 2 * a) < 1e-9
    std = "[[%s/%d]] + [[%s/%d]] = 1" % (sqr("x", h), X2, sqr("y", q), Y2)
    stdt = "%s/%d + %s/%d = 1" % (sqr("x", h), X2, sqr("y", q), Y2)
    fs_ = "%s, %s" % (ptx(*f1), ptx(*f2))
    return dict(prompt="타원 %s의 중심의 좌표, 두 초점의 좌표, 장축의 길이를 구하시오." % eq,
                model="완전제곱식으로 고치면 %s. 중심 %s. c^2 = %d − %d = %d에서 c = %d이고 장축이 %s축에 평행하므로 초점 %s. 장축의 길이 %d."
                      % (std, ptx(h, q), A, B, c * c, c, "y" if swap else "x", fs_, 2 * a),
                keyPoints=[stdt, "중심 %s" % ptx(h, q), "초점 %s" % fs_, "장축의 길이 %d" % (2 * a)],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % stdt, "points": 2}, {"text": "중심 %s" % ptx(h, q), "points": 1},
                        {"text": "두 초점 %s" % fs_, "points": 1}, {"text": "장축의 길이 %d" % (2 * a), "points": 1}], h=62)


def e3(r):
    a, c = r.choice(ELL_AC2); A, B = a * a, a * a - c * c; swap = r.random() < 0.5; chk(A, B)
    per = 2 * a + 2 * c
    return dict(prompt="타원 %s의 두 초점을 F, F′이라 할 때, 타원 위의 점 P(장축 위에 있지 않음)에 대하여 삼각형 PFF′의 둘레의 길이가 P의 위치에 관계없이 일정한 까닭을 설명하고, 그 값을 구하시오." % E(A, B, swap),
                model="타원의 정의에서 PF + PF′은 장축의 길이와 같으므로 항상 %d이다. 또 c^2 = %d − %d = %d에서 FF′ = 2c = %d (일정). 따라서 둘레는 PF + PF′ + FF′ = %d + %d = %d (일정)."
                      % (2 * a, A, B, c * c, 2 * c, 2 * a, 2 * c, per),
                keyPoints=["PF + PF′ = %d (타원의 정의)" % (2 * a), "FF′ = %d" % (2 * c), "둘레 %d" % per],
                rubric=[{"text": "타원의 정의에서 PF + PF′ = %d (일정)" % (2 * a), "points": 2}, {"text": "FF′ = 2c = %d" % (2 * c), "points": 2}, {"text": "둘레 %d" % per, "points": 1}], h=62)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
