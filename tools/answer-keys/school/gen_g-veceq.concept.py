#!/usr/bin/env python3
"""기하-09 벡터와 도형의 방정식(g-veceq) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하팀, 2026-12-22).
범위(평면벡터): 직선의 벡터방정식(방향벡터·두 점·법선벡터), 두 직선의 평행·수직·이루는 각, 원의 벡터방정식.
③ 생성기(gen_g-veceq.py)의 보조 도구를 쓰고, 정답은 좌표를 대입해 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from stage_common import run_concept
from geo_lib import *
_spec = importlib.util.spec_from_file_location("gveq3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_g-veceq.py"))
G3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(G3)
p_, a_, b_, c_, u_, n_, V, vc, Pn, nzv, sym, symt, par_eq, on_line, gen_line, line_txt, nform, PY, DIRS, two_dirs = (
    G3.p_, G3.a_, G3.b_, G3.c_, G3.u_, G3.n_, G3.V, G3.vc, G3.Pn, G3.nzv, G3.sym, G3.symt, G3.par_eq, G3.on_line, G3.gen_line, G3.line_txt, G3.nform, G3.PY, G3.DIRS, G3.two_dirs)
META = dict(unit="g-veceq", tag="기하-09", title="벡터와 도형의 방정식", grade="기하·미적분2")
DIR2 = [d for d in DIRS if d[0] != 1 and abs(d[1]) != 1]


def vacc(v):
    a = "(%s)" % ", ".join(plain(F(x)) for x in v)
    return list(dict.fromkeys([a, a.replace(" ", ""), vc(v), vc(v).replace(" ", "")]))


DEF = [("직선과 평행한, 영벡터가 아닌 벡터를 그 직선의 ( )벡터라 한다.", "방향", ["방향벡터"]),
       ("직선에 수직인, 영벡터가 아닌 벡터를 그 직선의 ( )벡터라 한다.", "법선", ["법선벡터"]),
       ("|%s − %s| = r (r > 0)을 만족시키는 점 P가 나타내는 도형은 ( )이다." % (p_, c_), "원", []),
       ("(%s − %s) · (%s − %s) = 0이 나타내는 원에서 선분 AB는 원의 ( )이다." % (p_, a_, p_, b_), "지름", []),
       ("두 직선이 서로 수직이면 두 직선의 방향벡터의 내적은 ( )이다.", "0", []),
       ("|%s − %s| = |%s − %s|를 만족시키는 점 P는 선분 AB의 ( ) 위에 있다." % (p_, a_, p_, b_), "수직이등분선", ["수직 이등분선"])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="용어")


FORM = [("점 A(%s)를 지나고 방향벡터가 %s인 직선: %s = %s + t( ) (t는 실수)" % (a_, u_, p_, a_), "vec{u}", ["u", "벡터 u"]),
        ("점 A(%s)를 지나고 법선벡터가 %s인 직선: %s · (%s − %s) = ( )" % (a_, n_, n_, p_, a_), "0", []),
        ("중심이 C(%s), 반지름의 길이가 r인 원: |%s − ( )| = r" % (c_, p_), "vec{c}", ["c", "벡터 c"]),
        ("직선 ax + by + c = 0의 법선벡터의 하나는 (a, ( ))이다.", "b", []),
        ("직선 [[x − x₁/l]] = [[y − y₁/m]]의 방향벡터의 하나는 (l, ( ))이다.", "m", []),
        ("두 직선의 방향벡터가 서로 평행하면 두 직선은 평행하거나 ( )한다.", "일치", [])]


def b2(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="공식")


def b3(r):
    A = nzv(r, -6, 6, True); u = r.choice(DIR2)
    hide = r.randrange(2)
    us = "(( ), %s)" % n(u[1]) if hide == 0 else "(%s, ( ))" % n(u[0])
    return dict(prompt="직선 %s의 방향벡터의 하나는 %s이다." % (sym(A, u), us), answer=n(u[hide]), accept=acc(u[hide]), topic="방향벡터")


def b4(r):
    A = nzv(r, -6, 6, True); u = r.choice(DIR2)
    hide = r.randrange(2)
    As = "(( ), %s)" % n(A[1]) if hide == 0 else "(%s, ( ))" % n(A[0])
    assert on_line(A, u, A)
    return dict(prompt="직선 %s은 점 %s을 지난다." % (sym(A, u), As), answer=n(A[hide]), accept=acc(A[hide]), topic="직선이 지나는 점", why="분자가 모두 0이 되는 점")


def b5(r):
    while True:
        nv = nzv(r, -6, 6, True); c = r.randint(-9, 9)
        if nv[0] > 0 and gcd(nv[0], abs(nv[1])) == 1 and abs(nv[1]) != 1:
            break
    return dict(prompt="직선 %s의 법선벡터의 하나는 (%d, ( ))이다." % (line_txt(nv[0], nv[1], c), nv[0]), answer=n(nv[1]), accept=acc(nv[1]), topic="법선벡터")


def b6(r):
    A = nzv(r, -5, 5); u = r.choice(DIRS); t = r.choice([-2, 2, 3, -3])
    Q = (A[0] + t * u[0], A[1] + t * u[1]); assert on_line(A, u, Q)
    return dict(prompt="직선 %s에서 t = %s일 때의 점의 좌표는 ( )이다." % (par_eq(A, u), n(t)), answer=vc(Q), accept=vacc(Q), topic="직선의 벡터방정식")


def b7(r):
    while True:
        A = nzv(r, -5, 5); nv = nzv(r, -5, 5, True)
        a, b, c = gen_line(nv, A)
        if gcd(abs(a), abs(b)) == 1 and a > 0 and c != 0:
            break
    assert a * A[0] + b * A[1] + c == 0
    return dict(prompt="점 %s%s 지나고 법선벡터가 %s인 직선은 %s + ( ) = 0이다." % (Pn(A), eul(A[1]), vc(nv), poly([(a, "x"), (b, "y")])), answer=n(c), accept=acc(c), topic="법선벡터와 직선")


def b8(r):
    while True:
        A, B = nzv(r, -6, 6), nzv(r, -6, 6)
        d = (B[0] - A[0], B[1] - A[1])
        if 0 not in d:
            break
    return dict(prompt="두 점 A%s, B%s%s 지나는 직선의 방향벡터 %s는 ( )이다." % (Pn(A), Pn(B), eul(B[1]), V("AB")), answer=vc(d), accept=vacc(d), topic="두 점을 지나는 직선")


def b9(r):
    u, v = two_dirs(r, False)
    assert u[0] * v[1] - u[1] * v[0] == 0
    return dict(prompt="방향벡터가 %s, (k, %s)인 두 직선이 서로 평행하면 k = ( )이다." % (vc(u), n(v[1])), answer=n(v[0]), accept=acc(v[0]), topic="평행 조건")


def b10(r):
    u, v = two_dirs(r, True)
    assert dot(u, v) == 0
    return dict(prompt="방향벡터가 %s, (k, %s)인 두 직선이 서로 수직이면 k = ( )이다." % (vc(u), n(v[1])), answer=n(v[0]), accept=acc(v[0]), topic="수직 조건")


def b11(r):
    while True:
        u, v = r.sample(PY, 2)
        lu, lv = isqrt(int(dot(u, u))), isqrt(int(dot(v, v)))
        cs = F(abs(int(dot(u, v))), lu * lv)
        if 0 < cs < 1:
            break
    return dict(prompt="방향벡터가 %s, %s인 두 직선이 이루는 예각 θ에 대하여 cos θ = ( )이다." % (vc(u), vc(v)), answer=n(cs), accept=acc(cs), topic="두 직선이 이루는 각",
                why="|%s| ÷ (%d × %d)" % (n(dot(u, v)), lu, lv))


def b12(r):
    C = nzv(r, -6, 6, True); rad = r.randint(2, 9)
    return dict(prompt="C%s일 때 |%s − %s| = %d%s 나타내는 원의 넓이는 ( )π이다." % (Pn(C), p_, c_, rad, ga(rad)), answer=str(rad * rad), topic="원의 벡터방정식")


def b13(r):
    C = nzv(r, -6, 6, True); rad = r.randint(2, 9)
    return dict(prompt="C%s일 때 |%s − %s| = %d: %s + %s = ( )" % (Pn(C), p_, c_, rad, sqr("x", C[0]), sqr("y", C[1])), answer=str(rad * rad), topic="원의 벡터방정식")


def ab_circle(r):
    while True:
        M = nzv(r, -5, 5); d = r.choice(PY)
        A, B = (M[0] + d[0], M[1] + d[1]), (M[0] - d[0], M[1] - d[1])
        if max(map(abs, A + B)) <= 14:
            break
    rad = isqrt(int(dot(d, d)))
    for t in (0.5, 1.9, 3.3):
        x, y = M[0] + rad * math.cos(t), M[1] + rad * math.sin(t)
        assert abs((x - A[0]) * (x - B[0]) + (y - A[1]) * (y - B[1])) < 1e-9
    return A, B, M, rad


def b14(r):
    A, B, M, rad = ab_circle(r)
    return dict(prompt="A%s, B%s일 때 원 (%s − %s) · (%s − %s) = 0의 중심의 좌표는 ( )이다." % (Pn(A), Pn(B), p_, a_, p_, b_), answer=vc(M), accept=vacc(M), topic="지름의 양 끝과 원", why="AB의 중점")


def b15(r):
    A, B, M, rad = ab_circle(r)
    return dict(prompt="A%s, B%s일 때 원 (%s − %s) · (%s − %s) = 0의 반지름의 길이는 ( )이다." % (Pn(A), Pn(B), p_, a_, p_, b_), answer=str(rad), topic="지름의 양 끝과 원", why="AB = %d" % (2 * rad))


# ------------------------------------------------------------------ 서술형
def e1(r):
    A = nzv(r, -5, 5, True); u = r.choice(DIR2)
    return dict(prompt="점 A%s%s 지나고 방향벡터가 %s = %s인 직선 위의 점 P(x, y)에 대하여 %s를 %s와 실수 t로 나타내고, t를 소거하여 직선의 방정식을 구하시오." % (Pn(A), eul(A[1]), u_, vc(u), V("AP"), u_),
                model="%s와 %s가 평행하므로 %s = t%s, 즉 (%s, %s) = t%s. x = %s, y = %s에서 t를 소거하면 %s."
                      % (V("AP"), u_, V("AP"), u_, shift("x", A[0]), shift("y", A[1]), vc(u), poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")]), sym(A, u)),
                keyPoints=["AP = t u", "x = %s, y = %s" % (poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")])), symt(A, u)],
                rubric=[{"text": "%s = t%s (또는 %s = %s + t%s)" % (V("AP"), u_, p_, a_, u_), "points": 2},
                        {"text": "성분으로 x = %s, y = %s" % (poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")])), "points": 1},
                        {"text": "직선의 방정식 %s (같은 직선이면 인정)" % symt(A, u), "points": 2}], h=56)


def e2(r):
    while True:
        A = nzv(r, -5, 5); nv = nzv(r, -5, 5, True)
        a, b, c = gen_line(nv, A)
        if gcd(abs(a), abs(b)) == 1 and c != 0:
            break
    assert a * A[0] + b * A[1] + c == 0
    return dict(prompt="점 A%s%s 지나고 법선벡터가 %s = %s인 직선 위의 점 P(x, y)에 대하여 성립하는 내적의 식을 쓰고, 직선의 방정식을 구하시오." % (Pn(A), eul(A[1]), n_, vc(nv)),
                model="%s가 %s에 수직이므로 %s · %s = 0. 성분으로 쓰면 %s = 0이고 정리하면 %s." % (V("AP"), n_, n_, V("AP"), nform(nv, A), line_txt(a, b, c)),
                keyPoints=["n · AP = 0", "%s = 0" % nform(nv, A), line_txt(a, b, c)],
                rubric=[{"text": "%s · %s = 0 (법선벡터와 %s가 수직)" % (n_, V("AP"), V("AP")), "points": 2},
                        {"text": "성분으로 %s = 0" % nform(nv, A), "points": 2}, {"text": "직선의 방정식 %s (같은 직선이면 인정)" % line_txt(a, b, c), "points": 1}], h=56)


def e3(r):
    A, B, M, rad = ab_circle(r)
    eqt = "%s + %s = %d" % (sqr("x", M[0]), sqr("y", M[1]), rad * rad)
    return dict(prompt="두 점 A%s, B%s의 위치벡터를 %s, %s라 할 때, (%s − %s) · (%s − %s) = 0을 만족시키는 점 P가 나타내는 도형이 무엇인지 까닭과 함께 설명하고, 그 방정식을 구하시오." % (Pn(A), Pn(B), a_, b_, p_, a_, p_, b_),
                model="%s · %s = 0이므로 AP ⊥ BP, 즉 ∠APB = 90°(또는 P가 A, B와 일치)이다. 따라서 점 P는 선분 AB를 지름으로 하는 원 위에 있다. 중심은 AB의 중점 %s, 반지름의 길이는 ½AB = %d이므로 %s."
                      % (V("AP"), V("BP"), vc(M), rad, eqt),
                keyPoints=["AP ⊥ BP", "AB를 지름으로 하는 원", "중심 %s, 반지름 %d" % (vc(M), rad), eqt],
                rubric=[{"text": "%s · %s = 0에서 AP ⊥ BP임을 설명" % (V("AP"), V("BP")), "points": 2}, {"text": "선분 AB를 지름으로 하는 원", "points": 1},
                        {"text": "원의 방정식 %s" % eqt, "points": 2}], h=56)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
