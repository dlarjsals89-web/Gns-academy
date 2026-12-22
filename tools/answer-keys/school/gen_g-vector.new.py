#!/usr/bin/env python3
"""기하-07 「벡터의 연산」(g-vector, 새 범위) ③ 응용·심화 학교 시험형 20회분 (2층 기하-2팀, 2026-12-22).
범위: 벡터의 뜻, 덧셈·뺄셈·실수배, 평행 조건, 세 점이 한 직선 위에 있을 조건, 위치벡터(내분점·중점·무게중심).
성분·내적은 다음 단원(g-dot)이라 문제와 풀이에 쓰지 않는다. 크기는 도형(정육각형·직사각형·원)의 길이로만 구한다.
정답은 Fraction/정확한 무리수(S)로 계산하고, 임의의 좌표(검산용, 코드 안에서만)로 다시 확인한다.
3·8번은 옛 생성기(gen_g-vector.py)의 범위 안 문항을 그대로 가져왔다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools
import math
from math import gcd
from common import run, F, fs, plain
from g2_lib import GV, S, mc, mcs, mcn, ov, poly, ro, eul, wa, ga, un, num, sg, V, lcv, mcstr, HEXL, hvec, hnorm2

META = dict(unit="g-vector", tag="기하-07", title="벡터의 연산", grade="기하·미적분2")
NP = "영벡터가 아닌 두 벡터 vec{a}, vec{b}가 서로 평행하지 않을 때, "
A0, B0, C0 = (F(0), F(0)), (F(7), F(1)), (F(2), F(5))             # 검산용 삼각형
TRI = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15), (8, 15, 17), (15, 8, 17)]


def pr(x):
    """음수는 괄호: (−3)"""
    return "(%s)" % num(x) if F(x) < 0 else num(x)


def comb(cs, pts):
    return tuple(sum(F(c) * p[i] for c, p in zip(cs, pts)) for i in range(2))


def lvl(g, level):
    def w(r):
        it = g(r)
        it["level"] = level
        return it
    w.__name__ = g.__name__
    return w


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        k1, k2 = r.randint(2, 4), r.randint(2, 4)
        p1, q1_, p2, q2 = (r.choice([-3, -2, -1, 1, 2, 3]) for _ in range(4))
        sgn = r.choice([1, -1])
        Pc, Qc = k1 * p1 + sgn * k2 * p2, k1 * q1_ + sgn * k2 * q2
        if Pc != 0 and Qc != 0 and (p1, q1_) != (p2, q2):
            break
    # 검산: 임의의 a, b 좌표로 양변 비교
    a, b = (F(3), F(-2)), (F(1), F(5))
    lhs = tuple(k1 * (p1 * a[i] + q1_ * b[i]) + sgn * k2 * (p2 * a[i] + q2 * b[i]) for i in range(2))
    assert lhs == tuple(Pc * a[i] + Qc * b[i] for i in range(2))
    cand = [(Pc, Qc), (k1 * p1 - sgn * k2 * p2, k1 * q1_ - sgn * k2 * q2), (Pc, k1 * q1_ + sgn * q2), (k1 * p1 + sgn * p2, Qc), (Qc, Pc), (Pc, -Qc), (-Pc, Qc), (Pc + 1, Qc), (Pc, Qc + 1), (Pc - 1, Qc - 1)]
    cand = [c for c in cand if c != (0, 0)]
    ch, k = mcstr(r, lcv(Pc, Qc), [lcv(*c) for c in cand[1:]])
    return dict(type="mc", prompt="%d(%s) %s %d(%s)%s 간단히 한 것은?" % (k1, lcv(p1, q1_), "+" if sgn > 0 else "−", k2, lcv(p2, q2), "를"), choices=ch, answer=k,
                why="vec{a}의 계수 %d × %s %s %d × %s = %s, vec{b}의 계수 %d × %s %s %d × %s = %s." % (k1, pr(p1), "+" if sgn > 0 else "−", k2, pr(p2), num(Pc), k1, pr(q1_), "+" if sgn > 0 else "−", k2, pr(q2), num(Qc)),
                topic="벡터의 실수배 계산", level="하")


COORD = {"A": (F(1), F(2)), "B": (F(5), F(-1)), "C": (F(-3), F(4)), "D": (F(2), F(7)), "E": (F(-4), F(-3))}


def q2(r):
    P, X, Y, Q = r.sample("ABCDE", 4)
    terms = []
    for s_, e_ in ((P, X), (X, Y), (Y, Q)):
        if r.random() < 0.45:
            terms.append((-1, e_ + s_))
        else:
            terms.append((1, s_ + e_))
    if all(t[0] == 1 for t in terms):
        i = r.randrange(3)
        terms[i] = (-1, terms[i][1][::-1])
    r.shuffle(terms)
    if terms[0][0] == -1:                                            # 맨 앞은 + 항으로
        for i, t in enumerate(terms):
            if t[0] == 1:
                terms[0], terms[i] = terms[i], terms[0]
                break
    expr = ""
    for i, (sg_, nm) in enumerate(terms):
        expr += ("−" if sg_ < 0 else "") + V(nm) if i == 0 else (" − " if sg_ < 0 else " + ") + V(nm)
    tot = tuple(sum(sg_ * (COORD[nm[1]][i] - COORD[nm[0]][i]) for sg_, nm in terms) for i in range(2))
    assert tot == tuple(COORD[Q][i] - COORD[P][i] for i in range(2))
    for a, b in itertools.permutations("ABCDE", 2):                  # 답이 하나뿐인지 (검산 좌표에서)
        if (a, b) != (P, Q):
            assert tuple(COORD[b][i] - COORD[a][i] for i in range(2)) != tot
    ch, k = mcstr(r, V(P + Q), [V(Q + P), V(P + Y), V(X + Q), V(Y + P), V(Q + X), V(X + Y)])
    return dict(type="mc", prompt="평면 위의 서로 다른 다섯 점 A, B, C, D, E에 대하여 %s를 간단히 한 것은?" % expr, choices=ch, answer=k,
                why="−vec{XY} = vec{YX}로 바꾸어 종점과 시점이 이어지게 더하면 vec{%s} + vec{%s} + vec{%s} = vec{%s}." % (P + X, X + Y, Y + Q, P + Q),
                topic="벡터의 덧셈과 뺄셈", level="하")


q3 = lvl(GV.vecfix(GV.q3), "하")


def q4(r):
    s = r.randint(1, 4)
    while True:
        (X, Y), (Z, W) = r.sample(list(itertools.permutations("ABCDEFO", 2)), 2)
        v1, v2 = hvec(X, Y), hvec(Z, W)
        sgn = r.choice([1, 1, -1])
        v = (v1[0] + sgn * v2[0], v1[1] + sgn * v2[1])
        n2_ = hnorm2(v)
        if n2_ in (1, 3, 4, 7, 9, 12) and v1 != v2 and (v1[0] + v2[0], v1[1] + v2[1]) != (0, 0):
            break
    ans = S.sqrt(n2_) * s
    x, y = GV.hex_xy(v)                                              # 실수 좌표로 검산
    assert abs(math.hypot(x, y) * s - ans.val()) < 1e-9
    other = (v1[0] - sgn * v2[0], v1[1] - sgn * v2[1])
    ch, k = mcs(r, ans, [S.sqrt(hnorm2(other)) * s if other != (0, 0) else S(s), S(s), S(s, 3), S(2 * s), S(s, 7), S(3 * s), S(2 * s, 3)])
    return dict(type="mc", prompt="그림과 같이 한 변의 길이가 %d인 정육각형 ABCDEF의 중심을 O라 할 때, |vec{%s} %s vec{%s}|의 값은?" % (s, X + Y, "+" if sgn > 0 else "−", Z + W),
                figure=GV.hex_svg(), choices=ch, answer=k,
                why="같은 벡터로 옮겨 시점과 종점을 이으면 한 벡터가 된다. 정육각형은 한 변의 길이가 %d인 정삼각형 6개로 나뉘므로 그 크기는 %s." % (s, ans.txt()),
                topic="정육각형과 벡터의 크기", level="중")


def q5(r):
    while True:
        m, n = r.randint(-4, 5), r.randint(-4, 5)
        c1, c2, c3, c4 = (r.choice([-2, -1, 1, 2, 3]) for _ in range(4))
        k1, k2 = c1 * m + c2 * n, c3 * m + c4 * n
        if c1 * c4 - c2 * c3 != 0 and m != n and m * n != 0 and k1 != 0 and k2 != 0 and (c1, c2) != (c3, c4):
            break
    sols = [(x, y) for x in range(-30, 31) for y in range(-30, 31) if c1 * x + c2 * y == k1 and c3 * x + c4 * y == k2]
    assert sols == [(m, n)]
    ask = r.choice(["m + n", "mn", "m − n"])
    ans = {"m + n": m + n, "mn": m * n, "m − n": m - n}[ask]
    ch, k = mcn(r, ans, [m + n, m * n, m - n, n - m, -ans, ans + 2])
    lhs = "(%s)vec{a} + (%s)vec{b}" % (poly([(c1, "m"), (c2, "n")]), poly([(c3, "m"), (c4, "n")]))
    return dict(type="mc", prompt=NP + "%s = %s%s 만족시키는 실수 m, n에 대하여 %s의 값은?" % (lhs, lcv(k1, k2), "를", ask), choices=ch, answer=k,
                why="두 벡터가 서로 같을 조건에서 %s = %s, %s = %s. m = %s, n = %s이므로 %s = %s." % (poly([(c1, "m"), (c2, "n")]), num(k1), poly([(c3, "m"), (c4, "n")]), num(k2), num(m), num(n), ask, num(ans)),
                topic="두 벡터가 서로 같을 조건", level="중")


def q6(r):
    while True:
        al, be, ga_, de = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -2, 2, 3, 4, 6]), r.choice([-3, -2, 2, 3, 1]), r.choice([-6, -4, -3, 2, 3, 4, 6])
        t = F(be * ga_, de) - al                                     # (t + al) : be = ga : de
        if t != 0 and t.denominator <= 3 and abs(t) <= 9 and t + al != 0:
            break
    assert (t + al) * de - be * ga_ == 0
    ch, k = mcn(r, t, [F(be * ga_, de) + al, F(be * de, ga_) - al, -t, F(be * ga_, de), t + 1, F(de * ga_, be) - al])
    return dict(type="mc", prompt=NP + "두 벡터 (t %s %d)vec{a} %s, %s가 서로 평행하도록 하는 실수 t의 값은?" % ("+" if al > 0 else "−", abs(al), ("+ " if be > 0 else "− ") + poly([(abs(be), V("b"))]), lcv(ga_, de)),
                choices=ch, answer=k,
                why="한 벡터가 다른 벡터의 실수배이므로 계수의 비가 같다: (t %s %d) : %s = %s : %s. t %s %d = %s, t = %s." % ("+" if al > 0 else "−", abs(al), pr(be), pr(ga_), pr(de), "+" if al > 0 else "−", abs(al), num(F(be * ga_, de)), num(t)),
                topic="벡터의 평행", level="중")


def q7(r):
    while True:
        al, be, ga_, de = r.choice([1, 2, 3, -1, -2]), r.randint(-4, 4), r.choice([1, 2, 3, -1, -2, -3]), r.randint(-4, 4)
        if al + ga_ == 0:
            continue
        t = F(1 - be - de, al + ga_)
        if t.denominator <= 2 and t != 0 and abs(t) <= 6 and (al * t + be) != 0 and (ga_ * t + de) != 0 and al * t + be != 1:
            break
    x, y = al * t + be, ga_ * t + de
    assert x + y == 1
    Cc = comb((x, y), (B0, C0))                                      # O = A0(원점), A = B0, B = C0 로 두고 C 가 직선 AB 위인지
    assert (Cc[0] - B0[0]) * (C0[1] - B0[1]) == (Cc[1] - B0[1]) * (C0[0] - B0[0])
    ch, k = mcn(r, t, [F(-be - de, al + ga_), -t, F(1 - be + de, al - ga_) if al != ga_ else t + 2, t + 1, t - 1, F(be + de, al + ga_)])
    return dict(type="mc", prompt="한 직선 위에 있지 않은 세 점 O, A, B에 대하여 vec{OC} = (%s)vec{OA} + (%s)vec{OB}이다. 세 점 A, B, C가 한 직선 위에 있을 때, 실수 t의 값은?" % (poly([(al, "t"), (be, "")]), poly([(ga_, "t"), (de, "")])),
                choices=ch, answer=k,
                why="vec{AC} = kvec{AB}에서 vec{OC} = (1 − k)vec{OA} + kvec{OB}, 즉 두 계수의 합이 1이다. (%s) + (%s) = 1에서 t = %s." % (poly([(al, "t"), (be, "")]), poly([(ga_, "t"), (de, "")]), num(t)),
                topic="세 점이 한 직선 위에 있을 조건", level="중")


q8 = lvl(GV.vecfix(GV.q8), "중")


def q9(r):
    while True:
        m, n = r.randint(1, 4), r.randint(1, 4)
        if gcd(m, n) == 1:
            break
    x, y = F(m + 2 * n, 3 * (m + n)), F(m, 3 * (m + n))
    D = tuple((n * B0[i] + m * C0[i]) / (m + n) for i in range(2))
    G = tuple((A0[i] + B0[i] + D[i]) / 3 for i in range(2))
    assert G == comb((x, y), (B0, C0))
    ask = r.choice(["x + y", "x − y", "[[x/y]]"])
    ans = {"x + y": x + y, "x − y": x - y, "[[x/y]]": x / y}[ask]
    x2, y2 = F(n, 3 * (m + n)), F(m, 3 * (m + n))                    # 흔한 실수: AB 를 빼먹음
    x3, y3 = F(n, m + n), F(m, m + n)
    alt = lambda a, b: {"x + y": a + b, "x − y": a - b, "[[x/y]]": a / b}[ask]
    ch, k = mcn(r, ans, [alt(x2, y2), alt(x3, y3), alt(y, x), F(1, 3), F(2, 3), ans + F(1, 3)])
    mid = m == n
    return dict(type="mc", prompt="삼각형 ABC에서 변 BC%s 점을 D, 삼각형 ABD의 무게중심을 G라 하자. vec{AG} = xvec{AB} + yvec{AC}일 때, %s의 값은? (단, x, y는 실수이다.)"
                       % ("의 중점인" if mid else "를 %d : %d%s 내분하는" % (m, n, ro(n)), ask), choices=ch, answer=k,
                why="vec{AD} = %svec{AB} + %svec{AC}. 점 A를 시점으로 하면 무게중심은 vec{AG} = [[1/3]](vec{AB} + vec{AD}) = %svec{AB} + %svec{AC}. 답 %s." % (fs(F(n, m + n)), fs(F(m, m + n)), fs(x), fs(y), plain(ans)),
                topic="무게중심의 위치벡터", level="상")


def q10(r):
    w, h, d = r.choice(TRI)
    P = {"A": (F(0), F(0)), "B": (F(w), F(0)), "C": (F(w), F(h)), "D": (F(0), F(h))}
    P["M"] = (F(w), F(h, 2))                                         # 변 BC 의 중점
    P["N"] = (F(w, 2), F(h))                                         # 변 CD 의 중점
    vv = lambda t: (P[t[1]][0] - P[t[0]][0], P[t[1]][1] - P[t[0]][1])
    t1, sgn, t2, how = r.choice([("AM", 1, "AN", "vec{AM} + vec{AN} = [[3/2]](vec{AB} + vec{AD}) = [[3/2]]vec{AC}"),
                                 ("AM", -1, "AN", "vec{AM} − vec{AN} = vec{NM} = [[1/2]]vec{DB}"),
                                 ("MA", 1, "MD", "vec{MA} + vec{MD} = 2vec{MK} (K는 변 AD의 중점) = 2vec{BA}"),
                                 ("NA", 1, "NB", "vec{NA} + vec{NB} = 2vec{NL} (L은 변 AB의 중점) = 2vec{DA}"),
                                 ("AM", 1, "DN", "vec{AM} + vec{DN} = vec{AB} + [[1/2]]vec{AD} + [[1/2]]vec{AB} = [[3/2]]vec{AB} + [[1/2]]vec{AD}")])
    a, b = vv(t1), vv(t2)
    v = (a[0] + sgn * b[0], a[1] + sgn * b[1])
    ans = S.sqrt(v[0] * v[0] + v[1] * v[1])
    ch, k = mcs(r, ans, [S(d), S(F(d, 2)), S(2 * d), S(w), S(h), S(2 * w), S(2 * h), S(F(3 * d, 2)), S(w + h)])
    return dict(type="mc", prompt="%s = %d, %s = %d인 직사각형 ABCD에서 변 BC의 중점을 M, 변 CD의 중점을 N이라 할 때, |vec{%s} %s vec{%s}|의 값은?" % (ov("AB"), w, ov("AD"), h, t1, "+" if sgn > 0 else "−", t2),
                choices=ch, answer=k, why="%s. %s = %d, %s = %d, 대각선의 길이 %d에서 크기는 %s." % (how, "AB", w, "AD", h, d, ans.txt()), topic="직사각형과 벡터의 크기", level="상")


def area2(P, Q, R):
    return abs((Q[0] - P[0]) * (R[1] - P[1]) - (Q[1] - P[1]) * (R[0] - P[0]))


def q11(r):
    while True:
        a, b, c = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5)
        if len({a, b, c}) >= 2 and gcd(gcd(a, b), c) == 1:
            break
    tot = a + b + c
    S0 = tot * r.randint(1, 5)
    Pp = comb((F(a, tot), F(b, tot), F(c, tot)), (A0, B0, C0))
    full = area2(A0, B0, C0)
    part = {"PBC": area2(Pp, B0, C0) / full, "PCA": area2(Pp, C0, A0) / full, "PAB": area2(Pp, A0, B0) / full}
    assert part == {"PBC": F(a, tot), "PCA": F(b, tot), "PAB": F(c, tot)}
    tri = r.choice(["PBC", "PCA", "PAB"])
    ans = S0 * part[tri]
    assert ans.denominator == 1
    ans = int(ans)
    ch, k = mcn(r, ans, [int(S0 * part[x]) for x in part if x != tri] + [S0 // tot * (tot - {"PBC": a, "PCA": b, "PAB": c}[tri]), ans + S0 // tot, ans - S0 // tot], lo=0)
    eq = poly([(a, V("PA")), (b, V("PB")), (c, V("PC"))]) + " = vec{0}"
    return dict(type="mc", prompt="넓이가 %d인 삼각형 ABC의 내부의 점 P가 %s%s 만족시킬 때, 삼각형 %s의 넓이는?" % (S0, eq, "을", tri), choices=ch, answer=k,
                why="점 A를 시점으로 하면 vec{AP} = [[%d/%d]]vec{AB} + [[%d/%d]]vec{AC} = [[%d/%d]] × [[%svec{AB} + %svec{AC}/%d]]. 변 BC를 %d : %d%s 내분하는 점 D에 대하여 AP : PD = %d : %d. "
                    "따라서 △PBC : △PCA : △PAB = %d : %d : %d이고 삼각형 %s의 넓이는 %d." % (b, tot, c, tot, b + c, tot, "" if b == 1 else b, "" if c == 1 else c, b + c, c, b, ro(b), b + c, a, a, b, c, tri, ans),
                topic="위치벡터와 삼각형의 넓이의 비 (모의고사 변형)", level="상")


def q12(r):
    w = r.randint(1, 6)
    while True:
        d, rad = r.randint(2, 12), r.randint(1, 9)
        if d != rad:
            break
    mx = r.random() < 0.5
    ans = 2 * (d + rad) if mx else 2 * abs(d - rad)
    # 좌표 검산: M = (0,0), A = (−w, 0), B = (w, 0), O = (0, d), 원 위의 점 P
    vals = []
    for i in range(7200):
        th = 2 * math.pi * i / 7200
        Px, Py = rad * math.cos(th), d + rad * math.sin(th)
        vals.append(math.hypot((-w - Px) + (w - Px), (0 - Py) + (0 - Py)))
    assert abs((max(vals) if mx else min(vals)) - ans) < 1e-5
    ch, k = mcn(r, ans, [2 * (d + rad) if not mx else 2 * abs(d - rad), d + rad, abs(d - rad), 2 * d, 2 * (d + rad) + 2 * w, d + rad + w, 2 * rad], lo=0)
    return dict(type="mc", prompt="평면 위에 길이가 %d인 선분 AB가 있고, 선분 AB의 중점 M으로부터의 거리가 %d인 점 O가 있다. 점 O를 중심으로 하고 반지름의 길이가 %d인 원 위를 움직이는 점 P에 대하여 |vec{PA} + vec{PB}|의 %s은?"
                       % (2 * w, d, rad, "최댓값" if mx else "최솟값"), choices=ch, answer=k,
                why="M이 선분 AB의 중점이므로 vec{PA} + vec{PB} = 2vec{PM}. 선분 PM의 길이는 %d 이상 %d 이하이므로 %s은 2 × %d = %d." % (abs(d - rad), d + rad, "최댓값" if mx else "최솟값", ans // 2, ans),
                topic="중점의 위치벡터와 크기의 최대·최소 (모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        al = r.choice([1, 2, 3, -1, -2])
        b1_, b2_, g1, g2 = (r.choice([-3, -2, -1, 1, 2, 3, 4]) for _ in range(4))
        d1, d2 = b1_ + g1, b2_ + g2
        if d1 == 0 or d2 == 0:
            continue
        kk = F(al * d2, d1)
        if kk.denominator == 1 and kk != 0 and abs(kk) <= 12 and kk != b2_:
            break
    kk = int(kk)
    assert al * d2 - kk * d1 == 0
    # 검산: 임의의 a, b 로 점을 잡아 A, B, D 가 한 직선 위인지
    a, b = (F(3), F(-2)), (F(1), F(5))
    AB = tuple(al * a[i] + kk * b[i] for i in range(2))
    BD = tuple(d1 * a[i] + d2 * b[i] for i in range(2))
    assert AB[0] * BD[1] - AB[1] * BD[0] == 0
    assert [t for t in range(-40, 41) if al * d2 - t * d1 == 0] == [kk]
    return dict(type="short", prompt=NP + "vec{AB} = %s + kvec{b}, vec{BC} = %s, vec{CD} = %s이다. 세 점 A, B, D가 한 직선 위에 있도록 하는 실수 k의 값을 구하시오." % (poly([(al, V("a"))]), lcv(b1_, b2_), lcv(g1, g2)),
                answer=str(kk), accept=[str(kk), num(kk), "k = %d" % kk, "k=%d" % kk],
                why="vec{BD} = vec{BC} + vec{CD} = %s. vec{AB} = tvec{BD}인 실수 t가 있어야 하므로 %s : k = %s : %s, k = %d." % (lcv(d1, d2), num(al), num(d1), num(d2), kk),
                topic="세 점이 한 직선 위에 있을 조건", level="중")


def s14(r):
    while True:
        p, q, rr, s = (r.choice([-3, -2, -1, 1, 2, 3]) for _ in range(4))
        det = p * s - q * rr
        if abs(det) in (1, 2, 5) and (p, q) != (rr, s):
            x = (F(s, det), F(-q, det))              # x = (s a − q b)/det
            y = (F(-rr, det), F(p, det))
            if all(c.denominator == 1 for c in x + y):
                break
    a, b = (F(3), F(-2)), (F(1), F(5))
    X = comb(x, (a, b)); Y = comb(y, (a, b))
    assert tuple(p * X[i] + q * Y[i] for i in range(2)) == a and tuple(rr * X[i] + s * Y[i] for i in range(2)) == b
    xs, ys = lcv(*x), lcv(*y)
    xt, yt = xs.replace("vec{a}", "a→").replace("vec{b}", "b→"), ys.replace("vec{a}", "a→").replace("vec{b}", "b→")
    e1_, e2_ = poly([(p, V("x")), (q, V("y"))]) + " = vec{a}", poly([(rr, V("x")), (s, V("y"))]) + " = vec{b}"
    return dict(type="essay", prompt="두 벡터 vec{x}, vec{y}가 %s, %s%s 만족시킬 때, vec{x}, vec{y}를 각각 vec{a}, vec{b}로 나타내시오. (풀이 과정을 쓰시오.)" % (e1_, e2_, "를"),
                answer="vec{x} = %s, vec{y} = %s" % (xs, ys), h=48,
                model="두 식을 vec{x}, vec{y}에 대한 연립방정식처럼 푼다. 첫째 식에 %s, 둘째 식에 %s%s 곱하여 빼면 vec{y}가 없어지고 %svec{x} = %s이므로 vec{x} = %s. "
                      "이것을 한 식에 대입하여 정리하면 vec{y} = %s."
                      % (num(s), num(q), eul(q), "" if det == 1 else "−" if det == -1 else num(det), lcv(s, -q), xs, ys),
                keyPoints=["x→ = %s" % xt, "y→ = %s" % yt],
                rubric=[{"text": "두 식에 알맞은 수를 곱해 더하거나 빼서 한 벡터를 없앰 (실수배·덧셈의 성질 이용)", "points": 2},
                        {"text": "x→ = %s" % xt, "points": 3},
                        {"text": "y→ = %s" % yt, "points": 3}],
                topic="벡터의 연산 (연립)", level="중상")


def s15(r):
    while True:
        m, n = r.randint(1, 3), r.randint(1, 3)
        s, t = r.randint(1, 3), r.randint(1, 3)
        if gcd(m, n) == 1 and gcd(s, t) == 1 and (m, n, s, t) != (1, 1, 1, 1):
            break
    mu, la = F(m, m + n), F(s, s + t)                                 # AE = a + mu b,  AF = la a + b
    den = 1 - la * mu
    x, y = (1 - la) / den, (1 - mu) / den
    # 좌표 검산: A = 원점, a = B0, b = C0
    a, b = B0, C0
    AE = comb((1, mu), (a, b)); AF = comb((la, 1), (a, b)); AC = comb((1, 1), (a, b))
    assert tuple(x * AE[i] + y * AF[i] for i in range(2)) == AC
    Bp, Cp, Dp = a, AC, b
    E = tuple((n * Bp[i] + m * Cp[i]) / (m + n) for i in range(2))
    Fp = tuple((t * Dp[i] + s * Cp[i]) / (s + t) for i in range(2))
    assert E == AE and Fp == AF
    ae, af = "vec{a} + %svec{b}" % fs(mu), "%svec{a} + vec{b}" % fs(la)
    aet, aft = "a→ + (%s)b→" % plain(mu), "(%s)a→ + b→" % plain(la)
    return dict(type="essay", prompt="평행사변형 ABCD에서 %s을 E, %s을 F라 하자. vec{AB} = vec{a}, vec{AD} = vec{b}라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                                     "(1) vec{AE}, vec{AF}를 각각 vec{a}, vec{b}로 나타내시오.\n(2) vec{AC} = xvec{AE} + yvec{AF}를 만족시키는 실수 x, y의 값을 구하시오."
                                     % ("변 BC의 중점" if m == n else "변 BC를 %d : %d%s 내분하는 점" % (m, n, ro(n)), "변 DC의 중점" if s == t else "변 DC를 %d : %d%s 내분하는 점" % (s, t, ro(t))),
                answer="(1) vec{AE} = %s, vec{AF} = %s (2) x = %s, y = %s" % (ae, af, plain(x), plain(y)), h=58,
                model="(1) vec{BC} = vec{b}, vec{DC} = vec{a}이므로 vec{AE} = vec{AB} + [[%d/%d]]vec{BC} = %s, vec{AF} = vec{AD} + [[%d/%d]]vec{DC} = %s. "
                      "(2) vec{AC} = vec{a} + vec{b}이고 xvec{AE} + yvec{AF} = (x + %sy)vec{a} + (%sx + y)vec{b}. vec{a}, vec{b}는 영벡터가 아니고 서로 평행하지 않으므로 x + %sy = 1, %sx + y = 1. 연립하여 풀면 x = %s, y = %s."
                      % (m, m + n, ae, s, s + t, af, fs(la), fs(mu), fs(la), fs(mu), fs(x), fs(y)),
                keyPoints=["AE→ = %s" % aet, "AF→ = %s" % aft, "x + (%s)y = 1, (%s)x + y = 1" % (plain(la), plain(mu)), "x = %s, y = %s" % (plain(x), plain(y))],
                rubric=[{"text": "(1) AE→ = %s" % aet, "points": 2}, {"text": "(1) AF→ = %s" % aft, "points": 2},
                        {"text": "(2) AC→ = a→ + b→ 와 두 벡터가 서로 같을 조건으로 x + (%s)y = 1, (%s)x + y = 1" % (plain(la), plain(mu)), "points": 3},
                        {"text": "(2) x = %s, y = %s" % (plain(x), plain(y)), "points": 3}],
                topic="평행사변형과 벡터의 연산", level="상")


def s16(r):
    while True:
        m1, n1, m2, n2 = (r.randint(1, 3) for _ in range(4))
        if gcd(m1, n1) == 1 and gcd(m2, n2) == 1 and (m1, n1) != (m2, n2):
            break
    al, be = F(m1, m1 + n1), F(m2, m2 + n2)                            # OC = al a, OD = be b
    # P on AD: (1 − s)a + s·be b,  P on BC: t·al a + (1 − t) b
    den = 1 - al * be
    s_ = (1 - al) / den
    t_ = (1 - be) / den
    x, y = 1 - s_, s_ * be
    assert x == t_ * al and y == 1 - t_
    # 좌표 검산: O 원점, A = B0, B = C0 — 직선 AD, BC 의 교점
    a, b = B0, C0
    Cc, Dd = tuple(al * v for v in a), tuple(be * v for v in b)
    Pp = comb((x, y), (a, b))
    col = lambda P, Q, R: (Q[0] - P[0]) * (R[1] - P[1]) - (Q[1] - P[1]) * (R[0] - P[0]) == 0
    assert col(a, Dd, Pp) and col(b, Cc, Pp)
    k = 1 / (x + y)                                                    # OQ = k OP, Q 는 AB 위
    Q = tuple(k * v for v in Pp)
    assert col(a, b, Q)
    ratio = F(y, x)                                                    # AQ : QB = y : x
    assert tuple(Q[i] - a[i] for i in range(2)) == tuple(ratio * (b[i] - Q[i]) for i in range(2))
    rn, rd = ratio.numerator, ratio.denominator
    op = "%svec{a} + %svec{b}" % (fs(x), fs(y))
    opt = "(%s)a→ + (%s)b→" % (plain(x), plain(y))
    cdesc = "변 OA의 중점" if (m1, n1) == (1, 1) else "변 OA를 %d : %d%s 내분하는 점" % (m1, n1, ro(n1))
    ddesc = "변 OB의 중점" if (m2, n2) == (1, 1) else "변 OB를 %d : %d%s 내분하는 점" % (m2, n2, ro(n2))
    return dict(type="essay", prompt="삼각형 OAB에서 %s을 C, %s을 D라 하고, 두 선분 AD, BC의 교점을 P라 하자. vec{OA} = vec{a}, vec{OB} = vec{b}라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                                     "(1) 점 P가 선분 AD 위에 있음을 이용하여 vec{OP}를 실수 s와 vec{a}, vec{b}로 나타내고, 선분 BC 위에 있음을 이용하여 실수 t와 vec{a}, vec{b}로 나타내시오.\n"
                                     "(2) vec{OP}를 vec{a}, vec{b}로 나타내시오.\n(3) 직선 OP가 변 AB와 만나는 점을 Q라 할 때, %s : %s를 가장 간단한 자연수의 비로 나타내시오." % (cdesc, ddesc, ov("AQ"), ov("QB")),
                answer="(2) vec{OP} = %s (3) %d : %d" % (op, rn, rd), h=74,
                model="(1) vec{OC} = %svec{a}, vec{OD} = %svec{b}. P가 선분 AD 위에 있으므로 vec{OP} = (1 − s)vec{a} + %ssvec{b}, 선분 BC 위에 있으므로 vec{OP} = %stvec{a} + (1 − t)vec{b}. "
                      "(2) vec{a}, vec{b}는 영벡터가 아니고 서로 평행하지 않으므로 1 − s = %st, %ss = 1 − t. 연립하여 풀면 s = %s, t = %s이고 vec{OP} = %s. "
                      "(3) vec{OQ} = kvec{OP} = %skvec{a} + %skvec{b}이고 Q가 직선 AB 위에 있으므로 계수의 합이 1: k = %s, vec{OQ} = %svec{a} + %svec{b}. 따라서 AQ : QB = %d : %d."
                      % (fs(al), fs(be), fs(be), fs(al), fs(al), fs(be), fs(s_), fs(t_), op, fs(x), fs(y), fs(k), fs(x * k), fs(y * k), rn, rd),
                keyPoints=["OP→ = (1 − s)a→ + (%s)s b→" % plain(be), "OP→ = (%s)t a→ + (1 − t)b→" % plain(al), "s = %s, t = %s" % (plain(s_), plain(t_)), "OP→ = %s" % opt, "AQ : QB = %d : %d" % (rn, rd)],
                rubric=[{"text": "(1) OP→ = (1 − s)a→ + (%s)s b→ (s를 다르게 잡은 같은 뜻의 식도 인정)" % plain(be), "points": 2},
                        {"text": "(1) OP→ = (%s)t a→ + (1 − t)b→ (t를 다르게 잡은 같은 뜻의 식도 인정)" % plain(al), "points": 2},
                        {"text": "(2) 두 벡터가 서로 같을 조건으로 연립방정식을 세워 s = %s, t = %s (자신이 잡은 문자에 맞는 값)" % (plain(s_), plain(t_)), "points": 3},
                        {"text": "(2) OP→ = %s" % opt, "points": 3},
                        {"text": "(3) OQ→ = kOP→ 의 두 계수의 합이 1임을 이용 (k = %s)" % plain(k), "points": 2},
                        {"text": "(3) AQ : QB = %d : %d" % (rn, rd), "points": 2}],
                topic="두 선분의 교점의 위치벡터", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
