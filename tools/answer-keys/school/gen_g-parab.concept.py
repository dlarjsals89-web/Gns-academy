#!/usr/bin/env python3
"""기하-01 포물선(g-parab) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하팀, 2026-12-22).
범위: 포물선의 정의, y^2 = 4px · x^2 = 4py 의 초점·준선·축·꼭짓점, 평행이동. 접선은 넣지 않는다(g-conic).
정답은 코드로 계산하고 포물선 위의 점에서 (초점 거리) = (준선 거리)로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from geo_lib import *
META = dict(unit="g-parab", tag="기하-01", title="포물선", grade="기하·미적분2")


def chk(p, vx, h=0, q=0):
    """(y−q)^2 = 4p(x−h) [vx] 또는 (x−h)^2 = 4p(y−q): 초점·준선이 정의를 만족하는지"""
    for t in range(-3, 4):
        if vx:
            X, Y = h + F(t * t, 4 * p), q + t
            assert (X - (h + p)) ** 2 + (Y - q) ** 2 == (X - (h - p)) ** 2
        else:
            X, Y = h + t, q + F(t * t, 4 * p)
            assert (X - h) ** 2 + (Y - (q + p)) ** 2 == (Y - (q - p)) ** 2
    return True


def peq(k, vx=True):
    return ("y^2 = %sx" if vx else "x^2 = %sy") % co(k)


def kp(r, half=False):
    ks = [x for x in range(-24, 25, 4) if x != 0] + ([2, 6, 10, -2, -6, -10] if half else [])
    k = r.choice(ks)
    return k, F(k, 4)


DEF = [("평면 위의 한 점 F와 이 점을 지나지 않는 한 직선 l에 이르는 거리가 같은 점들의 집합을 ( )이라 한다.", "포물선", []),
       ("포물선에서 정의에 쓰이는 정점 F를 포물선의 ( )이라 한다.", "초점", []),
       ("포물선에서 정의에 쓰이는 정직선 l을 포물선의 ( )이라 한다.", "준선", []),
       ("포물선의 초점을 지나고 준선에 수직인 직선을 포물선의 ( )이라 한다.", "축", ["대칭축"]),
       ("포물선과 그 축이 만나는 점을 포물선의 ( )이라 한다.", "꼭짓점", []),
       ("포물선 위의 점에서 초점까지의 거리와 ( )까지의 거리는 항상 같다.", "준선", [])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="포물선의 정의")


def b2(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="포물선의 방정식(공식)")


FORM = [("포물선 y^2 = 4px (p ≠ 0)의 초점의 좌표는 ( )이다.", "(p, 0)", ["(p,0)"]),
        ("포물선 y^2 = 4px (p ≠ 0)의 준선의 방정식은 x = ( )이다.", "−p", ["-p"]),
        ("포물선 x^2 = 4py (p ≠ 0)의 초점의 좌표는 ( )이다.", "(0, p)", ["(0,p)"]),
        ("포물선 x^2 = 4py (p ≠ 0)의 준선의 방정식은 y = ( )이다.", "−p", ["-p"]),
        ("포물선 y^2 = 4px (p ≠ 0)의 축은 ( )축이다.", "x", ["x축"]),
        ("포물선 x^2 = 4py (p ≠ 0)의 축은 ( )축이다.", "y", ["y축"])]


def b3(r):
    k, p = kp(r, True); vx = r.random() < 0.5; chk(p, vx)
    d = abs(2 * p)                      # 초점 (p, 0) 과 준선 x = −p 사이의 거리
    return dict(prompt="포물선 %s의 초점과 준선 사이의 거리는 ( )이다." % peq(k, vx), answer=n(d), accept=acc(d), topic="초점과 준선", why="|2p| = %s" % n(d))


def b4(r):
    k, p = kp(r, True); chk(p, True)
    return dict(prompt="포물선 %s의 초점의 좌표는 (a, 0)이다. 이때 a = ( )이다." % peq(k), answer=n(p), accept=acc(p), topic="초점", why="4p = %s, p = %s" % (n(k), n(p)))


def b5(r):
    k, p = kp(r, True); chk(p, True)
    return dict(prompt="포물선 %s의 준선의 방정식은 x = ( )이다." % peq(k), answer=n(-p), accept=acc(-p), topic="준선", why="p = %s, 준선 x = −p" % n(p))


def b6(r):
    k, p = kp(r, True); chk(p, False)
    return dict(prompt="포물선 %s의 초점의 좌표는 (0, b)이다. 이때 b = ( )이다." % peq(k, False), answer=n(p), accept=acc(p), topic="초점", why="4p = %s, p = %s" % (n(k), n(p)))


def b7(r):
    k, p = kp(r, True); chk(p, False)
    return dict(prompt="포물선 %s의 준선의 방정식은 y = ( )이다." % peq(k, False), answer=n(-p), accept=acc(-p), topic="준선", why="p = %s, 준선 y = −p" % n(p))


def b8(r):
    p = r.randint(1, 7) * r.choice([1, -1]); vx = r.random() < 0.5; chk(p, vx)
    fo = "(%s, 0)" % n(p) if vx else "(0, %s)" % n(p)
    dl = ("x = %s" if vx else "y = %s") % n(-p)
    form = "y^2 = ( )x" if vx else "x^2 = ( )y"
    return dict(prompt="초점이 %s, 준선이 %s인 포물선의 방정식은 %s이다." % (fo, dl, form), answer=n(4 * p), accept=acc(4 * p), topic="포물선의 방정식", why="4p = %s" % n(4 * p))


def b9(r):
    p = r.randint(1, 6); x0 = r.randint(1, 12); vx = r.random() < 0.5
    assert (x0 - p) ** 2 + 4 * p * x0 == (x0 + p) ** 2
    return dict(prompt="포물선 %s 위의 점 P의 %s좌표가 %d일 때, 점 P에서 초점까지의 거리는 ( )이다." % (peq(4 * p, vx), "x" if vx else "y", x0),
                answer=str(x0 + p), topic="포물선의 정의", why="준선까지의 거리 %d + %d" % (x0, p))


def b10(r):
    p = r.randint(1, 6); d = r.randint(p + 1, p + 12); vx = r.random() < 0.5
    assert (d - p - p) ** 2 + 4 * p * (d - p) == d * d
    return dict(prompt="포물선 %s 위의 점 P에서 초점까지의 거리가 %d일 때, 점 P의 %s좌표는 ( )이다." % (peq(4 * p, vx), d, "x" if vx else "y"),
                answer=str(d - p), topic="포물선의 정의", why="%d − %d" % (d, p))


def tr(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3]); h, q = r.randint(-5, 5), r.randint(-5, 5)
        if h != 0 and q != 0 and h != q:
            break
    vx = r.random() < 0.5
    chk(p, vx, h, q)
    eq = "%s = %s(%s)" % ((sqr("y", q), co(4 * p), shift("x", h)) if vx else (sqr("x", h), co(4 * p), shift("y", q)))
    return p, h, q, vx, eq


def b11(r):
    p, h, q, vx, eq = tr(r)
    return dict(prompt="포물선 %s의 꼭짓점의 좌표는 ( )이다." % eq, answer=ptx(h, q), accept=ptacc(h, q), topic="평행이동한 포물선", why="꼭짓점 (0, 0)을 평행이동")


def b12(r):
    p, h, q, vx, eq = tr(r)
    f = (h + p, q) if vx else (h, q + p)
    return dict(prompt="포물선 %s의 초점의 좌표는 ( )이다." % eq, answer=ptx(*f), accept=ptacc(*f), topic="평행이동한 포물선", why="p = %s, 꼭짓점 %s" % (n(p), ptx(h, q)))


def b13(r):
    p, h, q, vx, eq = tr(r)
    d = h - p if vx else q - p
    return dict(prompt="포물선 %s의 준선의 방정식은 %s = ( )이다." % (eq, "x" if vx else "y"), answer=n(d), accept=acc(d), topic="평행이동한 포물선", why="p = %s, 꼭짓점 %s" % (n(p), ptx(h, q)))


def b14(r):
    p, h, q, vx, eq = tr(r)
    d = q if vx else h
    return dict(prompt="포물선 %s의 축의 방정식은 %s = ( )이다." % (eq, "y" if vx else "x"), answer=n(d), accept=acc(d), topic="평행이동한 포물선", why="축은 꼭짓점 %s을 지난다" % ptx(h, q) if str(abs(q))[-1] in "013678" else "축은 꼭짓점 %s를 지난다" % ptx(h, q))


def b15(r):
    while True:
        x0 = r.choice([1, 2, 3, 4, 6, 8, 9]) * r.choice([1, -1]); y0 = r.choice([2, 3, 4, 6, 8]) * r.choice([1, -1])
        k = F(y0 * y0, x0)
        if k.denominator == 1:
            break
    vx = r.random() < 0.5
    P = ptx(x0, y0) if vx else ptx(y0, x0)
    assert (y0 * y0 == k * x0)
    return dict(prompt="포물선 %s가 점 %s%s 지날 때, 상수 k = ( )이다." % ("y^2 = kx" if vx else "x^2 = ky", P, "을" if str(abs(y0 if vx else x0))[-1] in "013678" else "를"),
                answer=n(k), accept=acc(k), topic="포물선의 방정식 구하기", why="%d = k × %s" % (y0 * y0, par(x0)))


# ------------------------------------------------------------------ 서술형
def e1(r):
    p = r.randint(1, 6) * r.choice([1, -1]); vx = r.random() < 0.5; chk(p, vx)
    if vx:
        fo, dl, lhs, rhs, eq = "F(%s, 0)" % n(p), "x = %s" % n(-p), "√{%s + y^2}" % sqr("x", p), "|%s|" % shift("x", -p), peq(4 * p)
    else:
        fo, dl, lhs, rhs, eq = "F(0, %s)" % n(p), "y = %s" % n(-p), "√{x^2 + %s}" % sqr("y", p), "|%s|" % shift("y", -p), peq(4 * p, False)
    return dict(prompt="포물선의 정의를 쓰고, 그 정의를 이용하여 초점이 %s이고 준선이 %s인 포물선의 방정식을 구하시오." % (fo, dl),
                model="포물선은 한 점(초점)과 그 점을 지나지 않는 한 직선(준선)에 이르는 거리가 같은 점들의 집합이다. 포물선 위의 점을 P(x, y)라 하면 PF = (P에서 준선까지의 거리)이므로 %s = %s. 양변을 제곱하여 정리하면 %s."
                      % (lhs, rhs, eq),
                keyPoints=["초점과 준선에 이르는 거리가 같은 점들의 집합", "%s = %s" % (lhs, rhs), eq],
                rubric=[{"text": "포물선의 정의: 초점과 준선에 이르는 거리가 같은 점들의 집합", "points": 2},
                        {"text": "거리의 식 %s = %s를 세움" % (lhs, rhs), "points": 2}, {"text": "정리하여 %s" % eq, "points": 1}], h=62)


def e2(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3]); h, q = r.randint(-4, 4), r.randint(-4, 4)
        if h != 0 and q != 0:
            break
    vx = r.random() < 0.5
    chk(p, vx, h, q)
    if vx:
        eq = poly([(1, "y^2"), (-2 * q, "y"), (-4 * p, "x"), (q * q + 4 * p * h, "")]) + " = 0"
        std = "%s = %s(%s)" % (sqr("y", q), co(4 * p), shift("x", h)); f = (h + p, q); dl = "x = %s" % n(h - p)
    else:
        eq = poly([(1, "x^2"), (-2 * h, "x"), (-4 * p, "y"), (h * h + 4 * p * q, "")]) + " = 0"
        std = "%s = %s(%s)" % (sqr("x", h), co(4 * p), shift("y", q)); f = (h, q + p); dl = "y = %s" % n(q - p)
    return dict(prompt="포물선 %s의 꼭짓점의 좌표, 초점의 좌표, 준선의 방정식을 구하시오." % eq,
                model="완전제곱식으로 고치면 %s. 이것은 포물선 %s를 x축 방향으로 %s만큼, y축 방향으로 %s만큼 평행이동한 것이므로 꼭짓점 %s, 초점 %s, 준선 %s."
                      % (std, peq(4 * p, vx), n(h), n(q), ptx(h, q), ptx(*f), dl),
                keyPoints=[std, "꼭짓점 %s" % ptx(h, q), "초점 %s" % ptx(*f), "준선 %s" % dl],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % std, "points": 2}, {"text": "꼭짓점 %s" % ptx(h, q), "points": 1},
                        {"text": "초점 %s" % ptx(*f), "points": 1}, {"text": "준선 %s" % dl, "points": 1}], h=62)


SQ_PD = [(p, d) for p in range(1, 7) for d in range(p + 1, 21) if isqrt(4 * p * (d - p)) ** 2 == 4 * p * (d - p)]


def e3(r):
    p, d = r.choice(SQ_PD); vx = r.random() < 0.5
    x0, y0 = d - p, isqrt(4 * p * (d - p))
    assert (x0 - p) ** 2 + y0 * y0 == d * d and y0 * y0 == 4 * p * x0
    ax, ox = ("x", "y") if vx else ("y", "x")
    P = ptx(x0, y0) if vx else ptx(y0, x0)
    return dict(prompt="포물선 %s 위의 점 P에서 초점까지의 거리가 %d일 때, 포물선의 정의를 이용하여 제1사분면 위의 점 P의 좌표를 구하시오." % (peq(4 * p, vx), d),
                model="준선은 %s = −%d. 포물선의 정의에서 P와 초점 사이의 거리는 P와 준선 사이의 거리와 같으므로 P의 %s좌표를 t라 하면 t + %d = %d, t = %d. 포물선의 식에 대입하면 %s^2 = %d × %d = %d, %s = %d (제1사분면). 따라서 P%s."
                      % (ax, p, ax, p, d, x0, ox, 4 * p, x0, y0 * y0, ox, y0, P),
                keyPoints=["준선 %s = −%d" % (ax, p), "(초점까지 거리) = (준선까지 거리)", "%s좌표 %d" % (ax, x0), "P%s" % P],
                rubric=[{"text": "준선(%s = −%d)을 구하고 (초점까지의 거리) = (준선까지의 거리)임을 이용" % (ax, p), "points": 2},
                        {"text": "점 P의 %s좌표 %d" % (ax, x0), "points": 1}, {"text": "점 P의 좌표 %s" % P, "points": 2}], h=62)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
