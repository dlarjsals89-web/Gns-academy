#!/usr/bin/env python3
"""기하미적2-03 「공간도형과 공간좌표」(g-space) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 맞춤).
범위(2022 개정 기하): 직선·평면의 위치 관계, 직선과 평면의 수직, 삼수선의 정리, 정사영, 공간좌표(두 점 사이의 거리, 내분점·중점, 삼각형의 무게중심), 구의 방정식.
외분점은 2022 개정에서 빠졌으므로 넣지 않는다. 공간벡터도 쓰지 않는다.
정답은 Fraction·정확한 무리수(S)로 계산하고 좌표로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
import itertools
import math
from math import gcd, isqrt
from stage_common import run_concept, F, fs, plain

# ③ 생성기의 보조 도구(S, pt, sqr, sph, box_svg, rel, ro, eul …)를 그대로 쓴다
_spec = importlib.util.spec_from_file_location("gspace3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_g-space.py"))
G3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(G3)
S, pt, sqr, sph, poly, box_svg, rel, ro, eul, ga, wa = G3.S, G3.pt, G3.sqr, G3.sph, G3.poly, G3.box_svg, G3.rel, G3.ro, G3.eul, G3.ga, G3.wa
sub, dot3, cross, n2, quad_vec = G3.sub, G3.dot3, G3.cross, G3.n2, G3.quad_vec

META = dict(unit="g-space", tag="기하미적2-03", title="공간도형과 공간좌표", grade="기하·미적분2")

CUBE = {"A": (0, 0, 1), "B": (1, 0, 1), "C": (1, 1, 1), "D": (0, 1, 1), "E": (0, 0, 0), "F": (1, 0, 0), "G": (1, 1, 0), "H": (0, 1, 0)}
EDGES = ["AB", "BC", "CD", "DA", "EF", "FG", "GH", "HE", "AE", "BF", "CG", "DH"]
CUBE_NOTE = "정육면체 ABCD-EFGH"
CUBE_NOTE_L = "정육면체 ABCD-EFGH (윗면 ABCD, 아랫면 EFGH, 모서리 AE, BF, CG, DH)"


def n(x):
    x = F(x)
    return ("−" + plain(-x)) if x < 0 else plain(x)


def acc(x):
    x = F(x)
    out = [plain(x), fs(x)]
    if x < 0:
        out.append("−" + plain(-x))
    return list(dict.fromkeys(out))


def ptx(*c):
    """정답 표기용 좌표 (1, −2, 3/2)"""
    return "(" + ", ".join(n(v) for v in c) + ")"


def ptacc(*c):
    a = "(%s)" % ", ".join(plain(F(v)) for v in c)
    b = "(%s)" % ",".join(plain(F(v)) for v in c)
    return list(dict.fromkeys([a, b, ptx(*c), ptx(*c).replace(" ", "")]))


# ------------------------------------------------------------------ 빈칸
DEF = [("공간에서 만나지도 않고 평행하지도 않은 두 직선은 ( )에 있다고 한다.", "꼬인 위치", ["꼬인위치"]),
       ("서로 다른 두 직선의 위치 관계: 한 점에서 만난다, 평행하다, ( )에 있다.", "꼬인 위치", ["꼬인위치"]),
       ("직선과 평면의 위치 관계: 직선이 평면에 포함된다, 한 점에서 만난다, ( ).", "평행하다", ["평행", "평행하다."]),
       ("서로 다른 두 평면의 위치 관계: 만난다, ( ).", "평행하다", ["평행", "평행하다."]),
       ("서로 다른 두 평면이 만나서 생기는 직선을 두 평면의 ( )이라 한다.", "교선", []),
       ("P에서 평면 α에 내린 수선의 발이 H일 때, PH의 길이를 P와 α 사이의 ( )라 한다.", "거리", [])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="위치 관계 용어")


PLANE = [("한 직선 위에 있지 않은 서로 다른 ( )개의 점은 하나의 평면을 결정한다.", "3", ["세"]),
         ("한 직선과 그 직선 위에 있지 않은 한 점은 ( )의 평면을 결정한다.", "하나", ["1개", "한 개", "1"]),
         ("한 점에서 만나는 두 직선은 하나의 ( )을 결정한다.", "평면", []),
         ("평행한 두 직선은 하나의 ( )을 결정한다.", "평면", []),
         ("꼬인 위치에 있는 두 직선을 모두 포함하는 평면은 ( ).", "없다", ["존재하지 않는다", "0개", "없음"])]


def b2(r):
    p, a, ac = r.choice(PLANE)
    return dict(prompt=p, answer=a, accept=ac, topic="평면의 결정 조건")


def cube_count(X, Y):
    d1 = sub(CUBE[Y], CUBE[X])
    cnt = {"par": 0, "meet": 0, "skew": 0, "same": 0}
    for e in EDGES:
        cnt[rel(CUBE[X], d1, CUBE[e[0]], sub(CUBE[e[1]], CUBE[e[0]]))] += 1
    return cnt


def b3(r):
    while True:
        X, Y = r.sample(sorted(CUBE), 2)
        cnt = cube_count(X, Y)
        ask = r.choice(["skew", "par", "meet"])
        if cnt[ask] >= 1:
            break
    word = {"skew": "꼬인 위치에 있는", "par": "평행한", "meet": "한 점에서 만나는"}[ask]
    return dict(prompt="%s에서 직선 %s%s %s 모서리는 ( )개이다." % (CUBE_NOTE, X + Y, wa(Y), word), answer=str(cnt[ask]), accept=["%d개" % cnt[ask]],
                topic="정육면체의 위치 관계", why="평행 %d, 만남 %d, 꼬인 위치 %d" % (cnt["par"], cnt["meet"], cnt["skew"]))


def line_angle(s1, s2):
    u, v = sub(CUBE[s1[1]], CUBE[s1[0]]), sub(CUBE[s2[1]], CUBE[s2[0]])
    c = abs(dot3(u, v)) / math.sqrt(n2(u) * n2(v))
    return round(math.degrees(math.acos(min(1.0, c))), 6)


SEGS = [a + b for a, b in itertools.combinations(sorted(CUBE), 2)]
ANG_PAIRS = []
for _s1, _s2 in itertools.combinations(SEGS, 2):
    _u, _v = sub(CUBE[_s1[1]], CUBE[_s1[0]]), sub(CUBE[_s2[1]], CUBE[_s2[0]])
    if cross(_u, _v) == (0, 0, 0) or n2(_u) == 3 or n2(_v) == 3:      # 평행·같은 직선, 몸 대각선은 빼기
        continue
    if rel(CUBE[_s1[0]], _u, CUBE[_s2[0]], _v) != "skew":               # 꼬인 위치인 두 직선이 이루는 각만
        continue
    _a = line_angle(_s1, _s2)
    if abs(_a - round(_a)) < 1e-6 and round(_a) in (45, 60, 90):
        ANG_PAIRS.append((_s1, _s2, int(round(_a))))


def b4(r):
    s1, s2, a = r.choice(ANG_PAIRS)
    return dict(prompt="%s에서 두 직선 %s, %s가 이루는 각의 크기는 ( )°이다." % (CUBE_NOTE, s1, s2), answer=str(a), accept=["%d°" % a],
                topic="두 직선이 이루는 각",
                why="한 직선을 평행이동하여 만나게 한 뒤 각을 잰다")


PERP = [("직선 l이 평면 α 위의 만나는 두 직선에 각각 수직이면 직선 l과 평면 α는 서로 ( )이다.", "수직", ["⊥"]),
        ("직선 l이 평면 α에 수직이면 l은 평면 α 위의 ( ) 직선과 수직이다.", "모든", []),
        ("두 직선 l, m이 모두 평면 α에 수직이면 l과 m은 서로 ( )하다.", "평행", []),
        ("직선 l이 두 평면 α, β에 모두 수직이면 α와 β는 서로 ( )하다.", "평행", [])]


def b5(r):
    p, a, ac = r.choice(PERP)
    return dict(prompt=p, answer=a, accept=ac, topic="직선과 평면의 수직")


THREE = [("삼수선의 정리: PO ⊥ α, OH ⊥ l이면 PH ( ) l이다. (l은 α 위의 직선, H는 l 위의 점)", "⊥", ["수직"]),
         ("삼수선의 정리: PO ⊥ α, PH ⊥ l이면 OH ( ) l이다. (l은 α 위의 직선, H는 l 위의 점)", "⊥", ["수직"]),
         ("삼수선의 정리: PH ⊥ l, OH ⊥ l, PO ⊥ OH이면 PO ( ) α이다. (l은 평면 α 위의 직선)", "⊥", ["수직"]),
         ("PO ⊥ α, OH ⊥ l이면 PH ⊥ l이다(l은 평면 α 위의 직선). 이것을 ( )의 정리라 한다.", "삼수선", ["삼수선의 정리"])]


def b6(r):
    p, a, ac = r.choice(THREE)
    return dict(prompt=p, answer=a, accept=ac, topic="삼수선의 정리")


COSV = {30: S(F(1, 2), 3), 45: S(F(1, 2), 2), 60: S(F(1, 2))}


def b7(r):
    th = r.choice([30, 45, 60])
    if r.random() < 0.25:
        return dict(prompt="선분 AB와 평면 α가 이루는 각의 크기가 θ일 때, 정사영 A′B′의 길이는 AB × ( )이다.", answer="cosθ",
                    accept=["cos θ", "cos(θ)"], topic="정사영의 길이(식)")
    L = r.choice([2, 4, 6, 8, 10, 12])
    ans = COSV[th] * L
    return dict(prompt="길이가 %d인 선분과 평면 α가 이루는 각의 크기가 %d°일 때, 정사영의 길이는 ( )이다." % (L, th), answer=ans.txt(), accept=ans.acc(),
                topic="정사영의 길이", why="%d × cos %d° = %s" % (L, th, ans.txt()))


def b8(r):
    th = r.choice([30, 45, 60])
    if r.random() < 0.25:
        return dict(prompt="두 평면이 이루는 각이 θ일 때, 넓이가 S인 도형의 정사영의 넓이는 S × ( )이다.", answer="cosθ",
                    accept=["cos θ", "cos(θ)"], topic="정사영의 넓이(식)")
    A0 = r.choice([4, 6, 8, 12, 16, 18, 20, 24])
    if r.random() < 0.5:
        ans = COSV[th] * A0
        return dict(prompt="두 평면이 이루는 각이 %d°일 때, 넓이가 %d인 도형의 정사영의 넓이는 ( )이다." % (th, A0),
                    answer=ans.txt(), accept=ans.acc(), topic="정사영의 넓이")
    ans = S(A0) / COSV[th]
    return dict(prompt="두 평면이 이루는 각이 %d°이고 정사영의 넓이가 %d일 때, 처음 도형의 넓이는 ( )이다." % (th, A0),
                answer=ans.txt(), accept=ans.acc(), topic="정사영의 넓이(거꾸로)")


def b9(r):
    A = tuple(r.randint(-4, 4) for _ in range(3))
    v, d = quad_vec(r)
    if r.random() < 0.35:
        v = tuple(r.randint(-4, 4) for _ in range(3))
        if v == (0, 0, 0):
            v = (1, 2, -2)
    B = tuple(a + b for a, b in zip(A, v))
    ans = S.sqrt(n2(sub(B, A)))
    return dict(prompt="두 점 A%s, B%s 사이의 거리는 ( )이다." % (pt(*A), pt(*B)), answer=ans.txt(), accept=ans.acc(), topic="두 점 사이의 거리")


REFL = {"xy평면": (1, 1, -1), "yz평면": (-1, 1, 1), "zx평면": (1, -1, 1), "x축": (1, -1, -1), "y축": (-1, 1, -1), "z축": (-1, -1, 1), "원점": (-1, -1, -1)}
FOOT = {"xy평면": (1, 1, 0), "yz평면": (0, 1, 1), "zx평면": (1, 0, 1), "x축": (1, 0, 0), "y축": (0, 1, 0), "z축": (0, 0, 1)}


def b10(r):
    P = tuple(r.choice([x for x in range(-6, 7) if x]) for _ in range(3))
    if r.random() < 0.6:
        o = r.choice(list(REFL))
        Q = tuple(a * s for a, s in zip(P, REFL[o]))
        return dict(prompt="점 P%s%s %s에 대하여 대칭이동한 점의 좌표는 ( )이다." % (pt(*P), eul(P[2]), o), answer=ptx(*Q), accept=ptacc(*Q), topic="대칭이동한 점")
    o = r.choice(list(FOOT))
    Q = tuple(a * s for a, s in zip(P, FOOT[o]))
    return dict(prompt="점 P%s에서 %s에 내린 수선의 발의 좌표는 ( )이다." % (pt(*P), o), answer=ptx(*Q), accept=ptacc(*Q), topic="수선의 발")


def b11(r):
    if r.random() < 0.2:
        return dict(prompt="A(x₁, y₁, z₁), B(x₂, y₂, z₂)일 때, 선분 AB를 m : n으로 내분하는 점의 x좌표는 (mx₂ + nx₁) ÷ ( )이다.",
                    answer="m + n", accept=["m+n", "n + m", "n+m"], topic="내분점 공식")
    while True:
        m, k = r.randint(1, 4), r.randint(1, 4)
        if gcd(m, k) == 1 and m != k:
            break
    A = tuple(r.randint(-6, 6) for _ in range(3))
    B = tuple(r.randint(-6, 6) for _ in range(3))
    P = tuple(F(m * b + k * a, m + k) for a, b in zip(A, B))
    i = r.randrange(3)
    return dict(prompt="A%s, B%s일 때, 선분 AB를 %d : %d%s 내분하는 점의 %s좌표는 ( )이다." % (pt(*A), pt(*B), m, k, ro(k), "xyz"[i]),
                answer=plain(P[i]), accept=acc(P[i]), topic="내분점", why="(%d × %s + %d × %s) ÷ %d" % (m, G3.par(B[i]), k, G3.par(A[i]), m + k))


def b12(r):
    A = tuple(r.randint(-7, 7) for _ in range(3))
    B = tuple(r.randint(-7, 7) for _ in range(3))
    if r.random() < 0.5:
        M = tuple(F(a + b, 2) for a, b in zip(A, B))
        return dict(prompt="A%s, B%s일 때, 선분 AB의 중점의 좌표는 ( )이다." % (pt(*A), pt(*B)), answer=ptx(*M), accept=ptacc(*M), topic="중점", wide=True)
    # 중점이 주어지고 한 끝점 구하기
    M = tuple(F(a + b, 2) for a, b in zip(A, B))
    return dict(prompt="선분 AB의 중점이 M%s, A%s일 때, B의 좌표는 ( )이다." % (pt(*M), pt(*A)), answer=ptx(*B), accept=ptacc(*B), topic="중점(거꾸로)", wide=True)


def b13(r):
    while True:
        A, B, C = (tuple(r.randint(-6, 6) for _ in range(3)) for _ in range(3))
        if cross(sub(B, A), sub(C, A)) != (0, 0, 0):
            break
    G = tuple(F(a + b + c, 3) for a, b, c in zip(A, B, C))
    if r.random() < 0.3:
        return dict(prompt="A(x₁, y₁, z₁), B(x₂, y₂, z₂), C(x₃, y₃, z₃)일 때, △ABC의 무게중심의 z좌표는 ( )이다.",
                    answer="(z₁ + z₂ + z₃)/3", accept=["[[z₁ + z₂ + z₃/3]]", "(z₁+z₂+z₃)/3", "(z1+z2+z3)/3"], topic="무게중심 공식")
    return dict(prompt="A%s, B%s, C%s일 때, △ABC의 무게중심은 ( )이다." % (pt(*A), pt(*B), pt(*C)), answer=ptx(*G), accept=ptacc(*G),
                topic="삼각형의 무게중심", wide=True)


def b14(r):
    c = tuple(r.randint(-5, 5) for _ in range(3))
    s = r.randint(1, 7)
    D = n2(c) - s * s
    eq = poly([(1, "x^2"), (1, "y^2"), (1, "z^2"), (-2 * c[0], "x"), (-2 * c[1], "y"), (-2 * c[2], "z"), (D, "")]) + " = 0"
    for e in ((s, 0, 0), (0, -s, 0), (0, 0, s)):
        x, y, z = (c[i] + e[i] for i in range(3))
        assert x * x + y * y + z * z - 2 * c[0] * x - 2 * c[1] * y - 2 * c[2] * z + D == 0
    if r.random() < 0.5:
        return dict(prompt="구 %s의 반지름의 길이는 ( )이다." % eq, answer=str(s), accept=[], topic="구의 방정식(반지름)")
    return dict(prompt="구 %s의 중심의 좌표는 ( )이다." % eq, answer=ptx(*c), accept=ptacc(*c), topic="구의 방정식(중심)", wide=True)


def b15(r):
    c = tuple(r.choice([x for x in range(-5, 6) if x]) for _ in range(3))
    kind = r.choice(["pt", "xy", "yz", "zx"])
    if kind == "pt":
        P = tuple(a + b for a, b in zip(c, r.choice([(1, 2, 2), (2, -1, 2), (2, 3, 6), (-3, 4, 0), (1, -4, 8), (0, 3, 4)])))
        R2 = n2(sub(P, c))
        return dict(prompt="중심이 C%s이고 점 P%s%s 지나는 구: %s + %s + %s = ( )" % (pt(*c), pt(*P), eul(P[2]), sqr("x", c[0]), sqr("y", c[1]), sqr("z", c[2])),
                    answer=str(R2), accept=[], topic="구의 방정식 세우기")
    i = {"xy": 2, "yz": 0, "zx": 1}[kind]
    R2 = c[i] ** 2
    return dict(prompt="중심이 C%s이고 %s평면에 접하는 구: %s + %s + %s = ( )" % (pt(*c), kind, sqr("x", c[0]), sqr("y", c[1]), sqr("z", c[2])),
                answer=str(R2), accept=[], topic="좌표평면에 접하는 구", why="반지름 = |%s좌표| = %d" % ("xyz"[i], abs(c[i])))


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        X, Y = r.sample(sorted(CUBE), 2)
        if X + Y in EDGES or Y + X in EDGES:
            break
    d1 = sub(CUBE[Y], CUBE[X])
    sk = [e for e in EDGES if rel(CUBE[X], d1, CUBE[e[0]], sub(CUBE[e[1]], CUBE[e[0]])) == "skew"]
    assert len(sk) == 4
    return dict(prompt="꼬인 위치의 뜻을 쓰고, %s에서 모서리 %s%s 꼬인 위치에 있는 모서리를 모두 쓰시오." % (CUBE_NOTE_L, X + Y, wa(Y)),
                model="공간에서 두 직선이 만나지도 않고 평행하지도 않을 때 두 직선은 꼬인 위치에 있다고 한다. 모서리 %s%s 꼬인 위치에 있는 모서리는 %s (4개)." % (X + Y, wa(Y), ", ".join(sk)),
                keyPoints=["만나지도 않고 평행하지도 않다", ", ".join(sk)],
                rubric=[{"text": "꼬인 위치: 만나지도 않고 평행하지도 않은 두 직선이라고 씀 (한 평면 위에 있지 않은 두 직선이라고 써도 인정)", "points": 2},
                        {"text": "꼬인 위치에 있는 모서리 %s를 모두 씀 (하나 빠지거나 틀리면 1점)" % ", ".join(sk), "points": 3}], h=62)


def e2(r):
    """무게중심이 좌표평면 위에 있을 조건 (내분점 공식 이용)"""
    while True:
        A = [r.randint(-5, 5) for _ in range(3)]
        B = [r.randint(-5, 5) for _ in range(3)]
        C = [r.randint(-5, 5) for _ in range(3)]
        pl = r.choice(["xy", "yz", "zx"])
        i = {"xy": 2, "yz": 0, "zx": 1}[pl]
        a = -(B[i] + C[i])
        A[i] = a
        Gs = tuple(F(A[t] + B[t] + C[t], 3) for t in range(3))
        if a != 0 and Gs[i] == 0 and cross(sub(tuple(B), tuple(A)), sub(tuple(C), tuple(A))) != (0, 0, 0):
            break
    sA = ["a" if t == i else str(A[t]) for t in range(3)]
    return dict(prompt="세 점 A(%s), B%s, C%s%s 꼭짓점으로 하는 삼각형 ABC의 무게중심의 좌표를 구하는 방법을 쓰고, 무게중심이 %s평면 위에 있을 때 a의 값과 무게중심의 좌표를 구하시오."
                       % (", ".join(sA), pt(*B), pt(*C), eul(C[2]), pl),
                model="무게중심의 좌표는 세 꼭짓점의 x좌표, y좌표, z좌표의 평균이다. %s평면 위의 점은 %s좌표가 0이므로 (%s) ÷ 3 = 0, a = %d. 무게중심 %s."
                      % (pl, "xyz"[i], " + ".join(["a"] + [G3.par(v) for v in (B[i], C[i]) if v]), a, ptx(*Gs)),
                keyPoints=["좌표의 평균 ((x₁ + x₂ + x₃)/3, …)", "%s좌표 = 0" % "xyz"[i], "a = %d" % a, "무게중심 %s" % ptx(*Gs)],
                rubric=[{"text": "무게중심의 좌표 = 세 꼭짓점 좌표의 평균 ((x₁ + x₂ + x₃)/3, (y₁ + y₂ + y₃)/3, (z₁ + z₂ + z₃)/3)", "points": 2},
                        {"text": "%s평면 위의 점은 %s좌표가 0임을 이용하여 a = %d" % (pl, "xyz"[i], a), "points": 2},
                        {"text": "무게중심의 좌표 %s" % ptx(*Gs), "points": 1}], h=62)


def e3(r):
    c = tuple(r.randint(-5, 5) for _ in range(3))
    s = r.randint(2, 7)
    D = n2(c) - s * s
    eq = poly([(1, "x^2"), (1, "y^2"), (1, "z^2"), (-2 * c[0], "x"), (-2 * c[1], "y"), (-2 * c[2], "z"), (D, "")]) + " = 0"
    pl = r.choice(["xy", "yz", "zx"])
    i = {"xy": 2, "yz": 0, "zx": 1}[pl]
    h = abs(c[i])
    rel_ = "만나서 원이 생긴다" if h < s else ("접한다" if h == s else "만나지 않는다")
    extra = ""
    if h < s:
        extra = " 이때 생기는 원의 반지름의 길이는 √(%d − %d) = %s." % (s * s, h * h, S.sqrt(s * s - h * h).txt())
    return dict(prompt="구 %s의 중심의 좌표와 반지름의 길이를 구하고, 이 구와 %s평면의 위치 관계를 말하시오." % (eq, pl),
                model="완전제곱식으로 고치면 %s이므로 중심 %s, 반지름 %d. 중심에서 %s평면까지의 거리는 |%s좌표| = %d이고 반지름 %d%s 비교하면 %s.%s"
                      % (sph(c, s * s), ptx(*c), s, pl, "xyz"[i], h, s, wa(s), rel_, extra),
                keyPoints=[sph(c, s * s), "중심 %s, 반지름 %d" % (ptx(*c), s), "거리 %d" % h, rel_],
                rubric=[{"text": "완전제곱식 %s으로 변형" % sph(c, s * s), "points": 1}, {"text": "중심 %s, 반지름 %d" % (ptx(*c), s), "points": 2},
                        {"text": "중심과 %s평면 사이의 거리 %d%s 반지름과 비교하여 '%s'라고 판단" % (pl, h, eul(h), rel_), "points": 2}], h=62)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
