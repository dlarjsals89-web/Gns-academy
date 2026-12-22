#!/usr/bin/env python3
"""기하-06 공간좌표(g-coord) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하팀, 2026-12-22).
범위: 공간의 점의 좌표(수선의 발·대칭점), 두 점 사이의 거리, 내분점·중점, 무게중심, 구의 방정식. 외분점·공간벡터는 넣지 않는다.
③ 생성기(gen_g-coord.py)의 보조 도구를 그대로 쓰고, 정답은 좌표로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from stage_common import run_concept
from geo_lib import *
_spec = importlib.util.spec_from_file_location("gcoord3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_g-coord.py"))
G3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(G3)
DV, DV3, n2, sub, rpt, sph, sph_gen, on_sphere_gen, sqsum, rat = G3.DV, G3.DV3, G3.n2, G3.sub, G3.rpt, G3.sph, G3.sph_gen, G3.on_sphere_gen, G3.sqsum, G3.rat
PL, AXI, refl_plane, refl_axis, foot_plane, foot_axis = G3.PL, G3.AXI, G3.refl_plane, G3.refl_axis, G3.foot_plane, G3.foot_axis
META = dict(unit="g-coord", tag="기하-06", title="공간좌표", grade="기하·미적분2")


def P(p):
    return pt(*p).replace("-", "−")


def nzp(r, lo=-6, hi=6):
    while True:
        p = rpt(r, lo, hi)
        if 0 not in p and len({abs(v) for v in p}) == 3:
            return p


DEF = [("좌표공간에서 x축과 y축을 포함하는 평면을 ( )평면이라 한다.", "xy", []),
       ("좌표공간에서 y축과 z축을 포함하는 평면을 ( )평면이라 한다.", "yz", []),
       ("xy평면 위의 점은 ( )좌표가 항상 0이다.", "z", []),
       ("yz평면 위의 점은 ( )좌표가 항상 0이다.", "x", []),
       ("x축 위의 점은 y좌표와 ( )좌표가 모두 0이다.", "z", []),
       ("공간에서 한 정점으로부터 일정한 거리에 있는 점들의 집합을 ( )라 한다.", "구", []),
       ("구의 정의에 쓰이는 정점을 구의 ( )이라 한다.", "중심", [])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="좌표공간의 용어")


FORM = [("두 점 A(x₁, y₁, z₁), B(x₂, y₂, z₂)의 중점의 x좌표는 (x₁ + x₂) ÷ ( )이다.", "2", []),
        ("삼각형의 무게중심의 x좌표는 세 꼭짓점의 x좌표의 합을 ( )으로 나눈 값이다.", "3", []),
        ("중심이 (a, b, c), 반지름의 길이가 r인 구: (x − a)^2 + (y − b)^2 + (z − c)^2 = ( )", "r^2", ["r²"]),
        ("원점과 점 (a, b, c) 사이의 거리는 √{a^2 + b^2 + ( )}이다.", "c^2", ["c²"]),
        ("점 (a, b, c)를 xy평면에 대하여 대칭이동한 점의 좌표는 (a, b, ( ))이다.", "−c", ["-c"]),
        ("점 (a, b, c)를 x축에 대하여 대칭이동한 점의 좌표는 (a, ( ), −c)이다.", "−b", ["-b"]),
        ("점 (a, b, c)에서 x축에 내린 수선의 발의 좌표는 (( ), 0, 0)이다.", "a", [])]


def b2(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="공식")


def b3(r):
    p = nzp(r); pl = r.choice(sorted(PL)); q = foot_plane(p, pl)
    assert sum(a * b for a, b in zip(sub(p, q), q)) == 0
    return dict(prompt="점 %s에서 %s평면에 내린 수선의 발의 좌표는 ( )이다." % (P(p), pl), answer=ptx(*q), accept=ptacc(*q), topic="수선의 발")


def b4(r):
    p = nzp(r); ax = r.choice("xyz"); q = foot_axis(p, ax)
    assert sum(a * b for a, b in zip(sub(p, q), q)) == 0
    return dict(prompt="점 %s에서 %s축에 내린 수선의 발의 좌표는 ( )이다." % (P(p), ax), answer=ptx(*q), accept=ptacc(*q), topic="수선의 발")


def b5(r):
    p = nzp(r); pl = r.choice(sorted(PL)); q = refl_plane(p, pl)
    assert foot_plane(p, pl) == tuple(F(a + b, 2) for a, b in zip(p, q))
    return dict(prompt="점 %s%s %s평면에 대하여 대칭이동한 점의 좌표는 ( )이다." % (P(p), eul(p[2]), pl), answer=ptx(*q), accept=ptacc(*q), topic="대칭점")


def b6(r):
    p = nzp(r); ax = r.choice(["x", "y", "z", "원점"])
    q = tuple(-v for v in p) if ax == "원점" else refl_axis(p, ax)
    mid = tuple(F(a + b, 2) for a, b in zip(p, q))
    assert mid == ((0, 0, 0) if ax == "원점" else foot_axis(p, ax))
    return dict(prompt="점 %s%s %s에 대하여 대칭이동한 점의 좌표는 ( )이다." % (P(p), eul(p[2]), ax if ax == "원점" else ax + "축"), answer=ptx(*q), accept=ptacc(*q), topic="대칭점")


def b7(r):
    d = r.choice(DV3); A = rpt(r, -4, 4); B = tuple(a + x for a, x in zip(A, d))
    L = isqrt(int(n2(d))); assert L * L == sum((a - b) ** 2 for a, b in zip(A, B))
    return dict(prompt="두 점 A%s, B%s 사이의 거리는 ( )이다." % (P(A), P(B)), answer=str(L), topic="두 점 사이의 거리", why="√(%s)" % sqsum(d))


def b8(r):
    d = r.choice(DV3); L = isqrt(int(n2(d)))
    return dict(prompt="원점 O와 점 A%s 사이의 거리는 ( )이다." % P(d), answer=str(L), topic="두 점 사이의 거리", why="√(%s)" % sqsum(d))


def b9(r):
    while True:
        A = rpt(r, -6, 6); k = tuple(r.randint(-4, 4) for _ in range(3))
        if sum(v != 0 for v in k) >= 2:
            break
    B = tuple(a + 2 * t for a, t in zip(A, k)); M = tuple(F(a + b, 2) for a, b in zip(A, B))
    assert n2(sub(A, M)) == n2(sub(B, M))
    return dict(prompt="두 점 A%s, B%s에 대하여 선분 AB의 중점의 좌표는 ( )이다." % (P(A), P(B)), answer=ptx(*M), accept=ptacc(*M), topic="중점")


def b10(r):
    while True:
        m, nn = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        A = rpt(r, -5, 5); k = tuple(r.randint(-2, 2) for _ in range(3))
        B = tuple(a + (m + nn) * t for a, t in zip(A, k))
        if 0 not in k:
            break
    Q = tuple(F(m * b + nn * a, m + nn) for a, b in zip(A, B))
    assert all(nn * (q - a) == m * (b - q) for a, b, q in zip(A, B, Q))
    return dict(prompt="A%s, B%s일 때 선분 AB를 %s 내분하는 점의 좌표는 ( )이다." % (P(A), P(B), rat(m, nn)), answer=ptx(*Q), accept=ptacc(*Q), topic="내분점")


def b11(r):
    while True:
        A, B = rpt(r), rpt(r); G = rpt(r, -3, 3)
        C = tuple(3 * g - a - b for g, a, b in zip(G, A, B))
        if all(abs(v) <= 9 for v in C) and G3.tri_ok(A, B, C):
            break
    assert all(F(a + b + c, 3) == g for a, b, c, g in zip(A, B, C, G))
    return dict(prompt="A%s, B%s, C%s일 때 삼각형 ABC의 무게중심의 좌표는 ( )이다." % (P(A), P(B), P(C)), answer=ptx(*G), accept=ptacc(*G), topic="무게중심")


def b12(r):
    c = rpt(r, -6, 6); rad = r.randint(2, 9)
    return dict(prompt="구 %s의 반지름의 길이는 ( )이다." % sph(c, rad * rad), answer=str(rad), topic="구의 방정식")


def b13(r):
    while True:
        c = rpt(r, -6, 6)
        if sum(v != 0 for v in c) >= 2:
            break
    rad = r.randint(2, 9)
    return dict(prompt="구 %s의 중심의 좌표는 ( )이다." % sph(c, rad * rad), answer=ptx(*c), accept=ptacc(*c), topic="구의 방정식")


def b14(r):
    c = rpt(r, -5, 5); d = r.choice(DV); Q = tuple(a + x for a, x in zip(c, d)); r2 = int(n2(d))
    assert n2(sub(Q, c)) == r2
    return dict(prompt="중심이 %s이고 점 %s%s 지나는 구의 반지름의 길이는 ( )이다." % (P(c), P(Q), eul(Q[2])), answer=str(isqrt(r2)), topic="구의 방정식", why="√(%s)" % sqsum(d))


def b15(r):
    while True:
        c = rpt(r, -5, 5); rad = r.randint(2, 7)
        if sum(v != 0 for v in c) >= 2:
            break
    on_sphere_gen(c, rad * rad)
    return dict(prompt="구 %s의 반지름의 길이는 ( )이다." % sph_gen(c, rad * rad), answer=str(rad), topic="구의 방정식(일반형)", why=sph(c, rad * rad), wide=True)


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        A, B = rpt(r, -4, 4), rpt(r, -4, 4); ax = r.choice("xyz"); i = AXI[ax]
        if A[i] == B[i]:
            continue
        t = F(int(n2(B) - n2(A)), 2 * (B[i] - A[i]))
        if t.denominator == 1 and abs(t) <= 9:
            break
    Q = tuple(int(t) if j == i else 0 for j in range(3))
    assert n2(sub(A, Q)) == n2(sub(B, Q))
    Pv = ["0", "0", "0"]; Pv[i] = "t"; oth = [j for j in range(3) if j != i]
    return dict(prompt="좌표공간에서 두 점 사이의 거리를 구하는 공식을 쓰고, 두 점 A%s, B%s에서 같은 거리에 있는 %s축 위의 점 P의 좌표를 구하시오." % (P(A), P(B), ax),
                model="두 점 (x₁, y₁, z₁), (x₂, y₂, z₂) 사이의 거리는 √{(x₂ − x₁)^2 + (y₂ − y₁)^2 + (z₂ − z₁)^2}. P(%s)라 하면 AP^2 = BP^2에서 %s + %d = %s + %d, t = %s. 따라서 P%s."
                      % (", ".join(Pv), sqr("t", A[i]), A[oth[0]] ** 2 + A[oth[1]] ** 2, sqr("t", B[i]), B[oth[0]] ** 2 + B[oth[1]] ** 2, n(t), ptx(*Q)),
                keyPoints=["거리 공식", "P(%s), AP = BP" % ", ".join(Pv), "P%s" % ptx(*Q)],
                rubric=[{"text": "두 점 사이의 거리 공식 √{(x₂ − x₁)^2 + (y₂ − y₁)^2 + (z₂ − z₁)^2}", "points": 2},
                        {"text": "P(%s)로 놓고 AP = BP의 식을 세움" % ", ".join(Pv), "points": 2}, {"text": "P%s" % ptx(*Q), "points": 1}], h=58)


def e2(r):
    while True:
        m, nn = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        A = rpt(r, -5, 5); k = tuple(r.randint(-2, 2) for _ in range(3))
        B = tuple(a + (m + nn) * t for a, t in zip(A, k))
        if 0 not in k:
            break
    Q = tuple(F(m * b + nn * a, m + nn) for a, b in zip(A, B))
    assert all(nn * (q - a) == m * (b - q) for a, b, q in zip(A, B, Q))
    return dict(prompt="두 점 A(x₁, y₁, z₁), B(x₂, y₂, z₂)에 대하여 선분 AB를 m : n으로 내분하는 점의 좌표를 구하는 공식을 쓰고, A%s, B%s일 때 선분 AB를 %s 내분하는 점의 좌표를 구하시오." % (P(A), P(B), rat(m, nn)),
                model="내분점은 ([[mx₂ + nx₁/m + n]], [[my₂ + ny₁/m + n]], [[mz₂ + nz₁/m + n]]). x좌표는 [[%d × %s + %d × %s/%d]] = %s이고 같은 방법으로 구하면 %s."
                      % (m, par(B[0]), nn, par(A[0]), m + nn, n(Q[0]), ptx(*Q)),
                keyPoints=["((mx₂ + nx₁)/(m + n), …)", "x좌표 %s" % n(Q[0]), ptx(*Q)],
                rubric=[{"text": "내분점 공식 ((mx₂ + nx₁)/(m + n), (my₂ + ny₁)/(m + n), (mz₂ + nz₁)/(m + n))", "points": 2},
                        {"text": "공식에 바르게 대입함", "points": 1}, {"text": "내분점 %s" % ptx(*Q), "points": 2}], h=58)


def e3(r):
    while True:
        c = rpt(r, -5, 5); s = r.randint(2, 7)
        if 0 not in c:
            break
    on_sphere_gen(c, s * s)
    pl = r.choice(sorted(PL)); i = PL[pl]; h = abs(c[i])
    rel_ = "만나서 원이 생긴다" if h < s else ("접한다" if h == s else "만나지 않는다")
    extra = " 이때 생기는 원의 반지름의 길이는 √(%d − %d) = %s." % (s * s, h * h, S.sqrt(s * s - h * h).txt()) if h < s else ""
    return dict(prompt="구 %s의 중심의 좌표와 반지름의 길이를 구하고, 이 구와 %s평면의 위치 관계를 말하시오." % (sph_gen(c, s * s), pl),
                model="완전제곱식으로 고치면 %s이므로 중심 %s, 반지름 %d. 중심에서 %s평면까지의 거리는 |%s좌표| = %d이고 반지름 %d%s 비교하면 %s.%s"
                      % (sph(c, s * s), ptx(*c), s, pl, "xyz"[i], h, s, wa(s), rel_, extra),
                keyPoints=[sph(c, s * s), "중심 %s, 반지름 %d" % (ptx(*c), s), "거리 %d" % h, rel_],
                rubric=[{"text": "완전제곱식 %s 꼴로 변형" % sph(c, s * s), "points": 1}, {"text": "중심 %s, 반지름 %d" % (ptx(*c), s), "points": 2},
                        {"text": "중심과 %s평면 사이의 거리 %d%s 반지름과 비교하여 '%s'라고 판단" % (pl, h, eul(h), rel_), "points": 2}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
