#!/usr/bin/env python3
"""기하-07 「벡터의 연산」(g-vector, 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하-2팀, 2026-12-22).
범위: 벡터의 뜻(크기·같은 벡터·영벡터·단위벡터), 덧셈·뺄셈·실수배, 평행 조건, 세 점이 한 직선 위에 있을 조건, 위치벡터(내분점·중점·무게중심).
성분과 내적은 다음 단원(g-dot)이라 쓰지 않는다. 크기는 도형(정육각형·직사각형)의 길이로만 구한다. (코드 안의 검산에만 좌표를 쓴다.)
빈칸 문장은 한 줄에 들어가게 짧게 쓴다(1쪽 넘침 방지)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools
from math import gcd
from stage_common import run_concept, F, fs, plain
from g2_lib import S, poly, ro, eul, wa, ga, num, acc, sg, V, lcv, vacc, HEXL, hvec, hnorm2

META = dict(unit="g-vector", tag="기하-07", title="벡터의 연산", grade="기하·미적분2")
HEXN = "정육각형 ABCDEF"
NP = "서로 평행하지 않은 두 벡터 vec{a}, vec{b}에 대하여 "      # (영벡터가 아닌)
TRI = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15), (8, 15, 17), (15, 8, 17)]


def same_as(X, Y):
    """일곱 점 A~F, O 중 두 점을 시점·종점으로 하는 벡터 가운데 XY→ 와 같은 것 (자기 자신 포함)"""
    v = hvec(X, Y)
    return [P + Q for P, Q in itertools.permutations("ABCDEFO", 2) if hvec(P, Q) == v]


# ------------------------------------------------------------------ 빈칸
DEF = [("크기와 방향을 함께 가지는 양을 ( )라 한다.", "벡터", []),
       ("벡터 vec{AB}에서 점 A를 시점, 점 B를 ( )이라 한다.", "종점", []),
       ("벡터 vec{AB}에서 점 A를 ( ), 점 B를 종점이라 한다.", "시점", []),
       ("크기가 1인 벡터를 ( )라 한다.", "단위벡터", ["단위 벡터"]),
       ("시점과 종점이 같은 벡터를 ( )라 한다.", "영벡터", ["영 벡터"]),
       ("두 벡터의 크기와 ( )이 각각 같을 때, 두 벡터는 서로 같다고 한다.", "방향", []),
       ("벡터 vec{AB}의 크기는 선분 AB의 ( )와 같다.", "길이", []),
       ("벡터 −vec{a}는 vec{a}와 크기가 같고 방향이 ( )인 벡터이다.", "반대", [])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="벡터의 뜻")


def b2(r):
    X, Y = r.sample("ABCDPQ", 2)
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="vec{%s} = −( )" % (X + Y), answer=V(Y + X), accept=vacc(Y + X), topic="방향이 반대인 벡터")
    if k == 1:
        return dict(prompt="vec{%s} + vec{%s} = ( )" % (X + Y, Y + X), answer=V("0"), accept=["0", "영벡터", "0→"], topic="영벡터")
    d = r.randint(2, 9)
    return dict(prompt="|vec{%s}| = %d일 때, |vec{%s}| = ( )이다." % (X + Y, d, Y + X), answer=str(d), accept=[], topic="벡터의 크기")


def b3(r):
    P = r.sample("ABCDE", 4)
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="vec{%s} + vec{%s} = ( )" % (P[0] + P[1], P[1] + P[2]), answer=V(P[0] + P[2]), accept=vacc(P[0] + P[2]), topic="벡터의 덧셈")
    if k == 1:
        return dict(prompt="vec{%s} + vec{%s} + vec{%s} = ( )" % (P[0] + P[1], P[1] + P[2], P[2] + P[3]), answer=V(P[0] + P[3]), accept=vacc(P[0] + P[3]), topic="벡터의 덧셈")
    return dict(prompt="vec{%s} + vec{%s} + vec{%s} = ( )" % (P[0] + P[1], P[1] + P[2], P[2] + P[0]), answer=V("0"), accept=["0", "영벡터", "0→"], topic="벡터의 덧셈(영벡터)")


def b4(r):
    O, X, Y = r.sample("OABCP", 3)
    if r.random() < 0.5:
        return dict(prompt="vec{%s} − vec{%s} = ( )" % (O + Y, O + X), answer=V(X + Y), accept=vacc(X + Y), topic="벡터의 뺄셈", why="시점이 같으면 (뒤의 종점)→(앞의 종점)")
    return dict(prompt="vec{%s} = vec{%s} − ( )" % (X + Y, O + Y), answer=V(O + X), accept=vacc(O + X), topic="벡터의 뺄셈")


def b5(r):
    while True:
        k1, k2 = r.randint(2, 4), r.randint(2, 4)
        p1, q1, p2, q2 = (r.choice([-3, -2, -1, 1, 2, 3]) for _ in range(4))
        sgn = r.choice([1, -1])
        Pc, Qc = k1 * p1 + sgn * k2 * p2, k1 * q1 + sgn * k2 * q2
        if Pc != 0 and Qc != 0:
            break
    expr = "%d(%s) %s %d(%s)" % (k1, lcv(p1, q1), "+" if sgn > 0 else "−", k2, lcv(p2, q2))
    if r.random() < 0.5:
        return dict(prompt="%s = ( )vec{a} %s" % (expr, ("+ " if Qc > 0 else "− ") + poly([(abs(Qc), V("b"))])),
                    answer=num(Pc), accept=acc(Pc), topic="벡터의 실수배 계산")
    return dict(prompt="%s = %s + ( )vec{b}" % (expr, poly([(Pc, V("a"))])), answer=num(Qc), accept=acc(Qc), topic="벡터의 실수배 계산")


PAR = [("영벡터가 아닌 두 벡터의 방향이 같거나 반대일 때, 서로 ( )하다고 한다.", "평행", []),
       ("vec{a} ∥ vec{b}이면 vec{b} = ( )vec{a}인 0이 아닌 실수 k가 있다.", "k", []),
       ("세 점 A, B, C가 한 직선 위에 있으면 vec{AC} = k( )인 실수 k가 있다.", "vec{AB}", ["AB", "벡터 AB", "AB→"]),
       ("k < 0일 때, k vec{a}는 vec{a}와 방향이 ( )이다.", "반대", []),
       ("실수 k에 대하여 |k vec{a}| = ( )|vec{a}|이다.", "|k|", ["｜k｜", "k의 절댓값"]),
       ("vec{a}와 방향이 같고 크기가 3배인 벡터는 ( )vec{a}이다.", "3", [])]


def b6(r):
    p, a, ac = r.choice(PAR)
    return dict(prompt=p, answer=a, accept=ac, topic="실수배와 평행")


def b7(r):
    while True:
        c1, c2, d1 = r.choice([-4, -3, -2, 2, 3, 4]), r.choice([-6, -4, -3, -2, 2, 3, 4, 6]), r.choice([1, 2, 3, -1])
        t = F(c2 * d1, c1)
        if t.denominator <= 2:
            break
    assert c1 * t - c2 * d1 == 0                                   # 계수의 비가 같다
    return dict(prompt=NP + "%s, %s + tvec{b}가 평행하면 t = ( )" % (lcv(c1, c2), poly([(d1, V("a"))])), answer=num(t), accept=acc(t), topic="평행 조건(계산)",
                why="%s : %s = %s : t" % (num(c1), num(c2), num(d1)))


def b8(r):
    al, be = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 3])
    m, n = r.randint(-5, 5), r.randint(-5, 5)
    g1, g2 = m + al, n + be
    if g1 == 0 or g2 == 0:
        return b8(r)
    lhs = "(m %s %d)vec{a} + (n %s %d)vec{b}" % ("+" if al > 0 else "−", abs(al), "+" if be > 0 else "−", abs(be))
    which = r.choice("mn")
    ans = m if which == "m" else n
    return dict(prompt=NP + "%s = %s이면 %s = ( )" % (lhs, lcv(g1, g2), which), answer=num(ans), accept=acc(ans), topic="두 벡터가 서로 같을 조건")


POS = [("점 O를 시점으로 하는 벡터 vec{OA}를 점 O에 대한 점 A의 ( )라 한다.", "위치벡터", ["위치 벡터"]),
       ("두 점 A, B의 위치벡터가 vec{a}, vec{b}일 때, vec{AB} = ( ) − vec{a}", "vec{b}", ["b", "벡터 b", "b→"]),
       ("A(vec{a}), B(vec{b})일 때, 선분 AB의 중점의 위치벡터는 ( )(vec{a} + vec{b})", "1/2", ["[[1/2]]", "0.5"]),
       ("삼각형 ABC의 무게중심의 위치벡터는 ( )(vec{a} + vec{b} + vec{c})", "1/3", ["[[1/3]]"]),
       ("선분 AB를 m : n으로 내분하는 점의 위치벡터는 (mvec{b} + nvec{a}) ÷ ( )", "m + n", ["m+n", "n + m", "n+m", "(m + n)", "(m+n)"]),
       ("두 점 A, B의 위치벡터가 vec{a}, vec{b}일 때, vec{BA} = vec{a} − ( )", "vec{b}", ["b", "벡터 b", "b→"])]


def b9(r):
    p, a, ac = r.choice(POS)
    return dict(prompt=p, answer=a, accept=ac, topic="위치벡터")


def b10(r):
    while True:
        m, n = r.randint(1, 5), r.randint(1, 5)
        if gcd(m, n) == 1 and m != n:
            break
    ca, cb = F(n, m + n), F(m, m + n)
    A, B = (F(7), F(1)), (F(2), F(5))                               # 좌표로 검산
    Pm = tuple((m * B[i] + n * A[i]) / (m + n) for i in range(2))
    assert all(Pm[i] == ca * A[i] + cb * B[i] for i in range(2)) and (Pm[0] - A[0]) * n == (B[0] - Pm[0]) * m
    if r.random() < 0.5:
        return dict(prompt="선분 AB를 %d : %d%s 내분하는 점 P에 대하여 vec{OP} = ( )vec{OA} + %svec{OB}" % (m, n, ro(n), fs(cb)), answer=plain(ca), accept=acc(ca), topic="내분점의 위치벡터")
    return dict(prompt="선분 AB를 %d : %d%s 내분하는 점 P에 대하여 vec{OP} = %svec{OA} + ( )vec{OB}" % (m, n, ro(n), fs(ca)), answer=plain(cb), accept=acc(cb), topic="내분점의 위치벡터")


def b11(r):
    s = r.randint(1, 4)
    while True:
        (X, Y), (Z, W) = r.sample(list(itertools.permutations("ABCDEF", 2)), 2)
        v1, v2 = hvec(X, Y), hvec(Z, W)
        sgn = r.choice([1, -1])
        v = (v1[0] + sgn * v2[0], v1[1] + sgn * v2[1])
        if v != (0, 0) and X == Z:
            break
    ans = S.sqrt(hnorm2(v)) * s
    return dict(prompt="한 변의 길이가 %d인 %s에서 |vec{%s} %s vec{%s}| = ( )" % (s, HEXN, X + Y, "+" if sgn > 0 else "−", Z + W), answer=ans.txt(), accept=ans.acc(),
                topic="정육각형과 벡터의 크기")


def b12(r):
    while True:
        X, Y = r.sample("ABCDEFO", 2)
        L = same_as(X, Y)
        if len(L) >= 2:
            break
    return dict(prompt="중심이 O인 %s에서 vec{%s}와 같은 벡터는 vec{%s}를 포함해 ( )개이다." % (HEXN, X + Y, X + Y), answer=str(len(L)), accept=["%d개" % len(L)],
                topic="서로 같은 벡터", why=", ".join(L))


def b13(r):
    w, h, d = r.choice(TRI)
    P = {"A": (0, 0), "B": (w, 0), "C": (w, h), "D": (0, h)}
    vv = lambda t: (P[t[1]][0] - P[t[0]][0], P[t[1]][1] - P[t[0]][1])
    t1, sgn, t2 = r.choice([("AB", 1, "AD"), ("AB", -1, "AD"), ("AB", 1, "BC"), ("AC", 1, "BD"), ("AC", -1, "BD"), ("BA", 1, "BC"), ("AC", 1, "CB"), ("AC", -1, "AB"), ("DB", 1, "AD")])
    a, b = vv(t1), vv(t2)
    v = (a[0] + sgn * b[0], a[1] + sgn * b[1])
    ans = S.sqrt(v[0] * v[0] + v[1] * v[1])
    assert ans.val() > 0
    return dict(prompt="%s = %d, %s = %d인 직사각형 ABCD에서 |vec{%s} %s vec{%s}| = ( )" % ("bar{AB}", w, "bar{AD}", h, t1, "+" if sgn > 0 else "−", t2), answer=ans.txt(), accept=ans.acc(),
                topic="직사각형과 벡터의 크기")


def b14(r):
    k = r.randint(2, 9)
    if r.random() < 0.5:
        ans = F(1, k)
        return dict(prompt="|vec{a}| = %d일 때, vec{a}와 방향이 같은 단위벡터는 ( )vec{a}이다." % k, answer=plain(ans), accept=acc(ans), topic="단위벡터")
    m = r.choice([x for x in range(1, 10) if x != k])
    ans = F(-m, k)
    return dict(prompt="|vec{a}| = %d일 때, vec{a}와 방향이 반대이고 크기가 %d인 벡터는 ( )vec{a}" % (k, m), answer=num(ans), accept=acc(ans), topic="실수배와 크기")


def b15(r):
    k = r.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5), F(3, 5), F(1, 5), F(4, 5), F(3, 2), F(5, 3), F(-1, 2), F(-1, 3), 2, 3, -1, -2])
    ans = 1 - F(k)
    A, B = (F(7), F(1)), (F(2), F(5))                               # 좌표로 검산: C = kA + (1−k)B 가 직선 AB 위
    C = tuple(k * A[i] + ans * B[i] for i in range(2))
    assert (C[0] - A[0]) * (B[1] - A[1]) == (C[1] - A[1]) * (B[0] - A[0])
    return dict(prompt="직선 AB 밖의 점 O와 직선 AB 위의 점 C에 대하여 vec{OC} = %svec{OA} + tvec{OB}이면 t = ( )" % sg(k), answer=num(ans), accept=acc(ans), topic="세 점이 한 직선 위에 있을 조건",
                why="계수의 합이 1 (점 O는 직선 AB 위에 있지 않다)")


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        X, Y = r.sample("ABCDEFO", 2)
        L = same_as(X, Y)
        if len(L) >= 3:
            break
    others = [t for t in L if t != X + Y]
    lst = ", ".join(V(t) for t in others)
    return dict(prompt="두 벡터가 서로 같다는 것의 뜻을 쓰고, 중심이 O인 %s에서 일곱 개의 점 A, B, C, D, E, F, O 중 두 점을 시점과 종점으로 하는 벡터 가운데 vec{%s}와 같은 벡터를 모두 쓰시오. (vec{%s}는 제외)" % (HEXN, X + Y, X + Y),
                model="두 벡터의 크기와 방향이 각각 같을 때 두 벡터는 서로 같다고 한다(시점의 위치는 달라도 된다). vec{%s}와 크기와 방향이 모두 같은 벡터는 %s (%d개)." % (X + Y, lst, len(others)),
                keyPoints=["크기와 방향이 각각 같다", lst],
                rubric=[{"text": "서로 같은 벡터: 크기와 방향이 각각 같은 벡터라고 씀", "points": 2},
                        {"text": "%s를 모두 씀 (하나 빠지거나 틀리면 %d점, 둘 이상 틀리면 0점)" % (lst, 2 if len(others) >= 3 else 1), "points": 3}], h=50)


def e2(r):
    p = r.choice([2, 3, 4, 5, -1, -2, -3, F(1, 2), F(3, 2), F(1, 3), F(5, 2)])
    p = F(p)
    t = 1 - p
    k = t                                                          # AC = k AB
    A, B = (F(7), F(1)), (F(2), F(5))
    C = tuple(p * A[i] + t * B[i] for i in range(2))
    assert all(C[i] - A[i] == k * (B[i] - A[i]) for i in range(2))
    return dict(prompt="서로 다른 세 점 A, B, C가 한 직선 위에 있을 조건을 벡터로 쓰고, vec{OA} = vec{a}, vec{OB} = vec{b}, vec{OC} = %s + tvec{b}일 때 세 점 A, B, C가 한 직선 위에 있도록 하는 실수 t의 값을 구하시오. (단, vec{a}, vec{b}는 영벡터가 아니고 서로 평행하지 않다.)" % poly([(p, V("a"))]),
                model="세 점 A, B, C가 한 직선 위에 있으려면 vec{AC} = kvec{AB}인 실수 k가 있어야 한다. vec{AB} = vec{b} − vec{a}, vec{AC} = vec{OC} − vec{OA} = %s + tvec{b}. "
                      "%s + tvec{b} = −kvec{a} + kvec{b}에서 %s = −k, t = k이므로 t = %s." % (poly([(p - 1, V("a"))]), poly([(p - 1, V("a"))]), sg(p - 1), sg(t)),
                keyPoints=["AC→ = kAB→ (k는 실수)", "AB→ = b→ − a→, AC→ = (%s)a→ + tb→" % num(p - 1), "t = %s" % num(t)],
                rubric=[{"text": "한 직선 위에 있을 조건 AC→ = kAB→ (또는 AB→ = kAC→ 등 같은 뜻의 식)을 씀", "points": 2},
                        {"text": "AB→ = b→ − a→, AC→ = (%s)a→ + tb→로 나타냄" % num(p - 1), "points": 1},
                        {"text": "두 벡터가 서로 같을 조건으로 t = %s (계수의 합이 1임을 이용해도 인정)" % num(t), "points": 2}], h=50)


def e3(r):
    while True:
        m, n = r.randint(1, 4), r.randint(1, 4)
        if gcd(m, n) == 1 and m != n:
            break
    x, y = F(n, 2 * (m + n)), F(m, 2 * (m + n))
    A, B, C = (F(0), F(0)), (F(7), F(1)), (F(2), F(5))
    P = tuple((n * B[i] + m * C[i]) / (m + n) for i in range(2))
    M = tuple((A[i] + P[i]) / 2 for i in range(2))
    assert all(M[i] == x * B[i] + y * C[i] for i in range(2))
    ans = "%svec{AB} + %svec{AC}" % (fs(x), fs(y))
    return dict(prompt="선분 AB를 m : n (m > 0, n > 0)으로 내분하는 점 P의 위치벡터를 두 점 A, B의 위치벡터 vec{a}, vec{b}로 나타내는 공식을 쓰고, 삼각형 ABC에서 변 BC를 %d : %d%s 내분하는 점을 P, 선분 AP의 중점을 M이라 할 때 vec{AM}을 vec{AB}, vec{AC}로 나타내시오." % (m, n, ro(n)),
                model="내분점의 위치벡터: vec{p} = [[mvec{b} + nvec{a}/m + n]]. 점 A를 시점으로 하면 vec{AP} = [[%s/%d]] = %svec{AB} + %svec{AC}. M은 선분 AP의 중점이므로 vec{AM} = [[1/2]]vec{AP} = %s."
                      % (poly([(m, V("AC")), (n, V("AB"))]), m + n, fs(F(n, m + n)), fs(F(m, m + n)), ans),
                keyPoints=["p→ = (mb→ + na→)/(m + n)", "AP→ = (%s)AB→ + (%s)AC→" % (plain(F(n, m + n)), plain(F(m, m + n))), "AM→ = (%s)AB→ + (%s)AC→" % (plain(x), plain(y))],
                rubric=[{"text": "내분점의 위치벡터 p→ = (mb→ + na→)/(m + n)을 씀", "points": 2},
                        {"text": "AP→ = (%s)AB→ + (%s)AC→" % (plain(F(n, m + n)), plain(F(m, m + n))), "points": 2},
                        {"text": "AM→ = (%s)AB→ + (%s)AC→" % (plain(x), plain(y)), "points": 1}], h=50)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
