#!/usr/bin/env python3
"""기하-06 공간좌표(g-coord) — ③ 응용 학교 시험형 20회분 (2층 기하팀, 2026-12-22).
범위: 공간의 점의 좌표(수선의 발·대칭점), 두 점 사이의 거리, 선분의 내분점·중점, 삼각형의 무게중심, 구의 방정식(좌표평면·좌표축과의 관계).
외분점은 2022 개정에서 빠졌으므로 넣지 않는다. 공간벡터·평면의 방정식도 쓰지 않는다.
정답은 Fraction/정확한 무리수(S)로 계산하고, 좌표를 직접 넣거나 촘촘히 훑어 다시 확인(assert)한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_lib import *
META = dict(unit="g-coord", tag="기하-06", title="공간좌표", grade="기하·미적분2")

# 길이가 정수인 변위 (dx, dy, dz) — 성분 둘 이상이 0이 아님
DV = [(x, y, z) for x in range(-9, 10) for y in range(-9, 10) for z in range(-9, 10)
      if (x != 0) + (y != 0) + (z != 0) >= 2 and isqrt(x * x + y * y + z * z) ** 2 == x * x + y * y + z * z and x * x + y * y + z * z <= 121]
DV3 = [d for d in DV if 0 not in d]


def n2(v):
    return sum(F(x) * x for x in v)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def tri_ok(A, B, C):
    """세 점이 한 직선 위에 있지 않음(삼각형이 됨)"""
    u, v = sub(B, A), sub(C, A)
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) != (0, 0, 0)


def rpt(r, lo=-5, hi=5):
    return tuple(r.randint(lo, hi) for _ in range(3))


def sqsum(d):
    """(−6)^2 + 7^2 꼴 (0인 성분은 뺌)"""
    return " + ".join("%s^2" % par(x) for x in d if x != 0)


def rat(m, nn):
    """'1 : 3으로' / '2 : 1로'"""
    return "%d : %d%s" % (m, nn, ro(nn))


def sph(c, r2):
    return "%s + %s + %s = %s" % (sqr("x", c[0]), sqr("y", c[1]), sqr("z", c[2]), fs(r2))


def sph_gen(c, r2):
    """x^2 + y^2 + z^2 + ax + by + cz + d = 0 꼴"""
    D = n2(c) - r2
    return poly([(1, "x^2"), (1, "y^2"), (1, "z^2"), (-2 * c[0], "x"), (-2 * c[1], "y"), (-2 * c[2], "z"), (D, "")]) + " = 0"


def on_sphere_gen(c, r2):
    """일반형이 실제로 중심 c, 반지름^2 r2 인 구인지: 구 위의 점을 넣어 본다"""
    D = n2(c) - r2
    rr = math.sqrt(r2)
    for u in ((1, 0, 0), (0, 1, 0), (0, 0, -1), (0.6, 0.8, 0), (0, -0.6, 0.8)):
        p = [c[i] + rr * u[i] for i in range(3)]
        assert abs(sum(t * t for t in p) - 2 * sum(c[i] * p[i] for i in range(3)) + D) < 1e-9
    return True


PL = {"xy": 2, "yz": 0, "zx": 1}          # 평면 → 0이 되는(부호가 바뀌는) 좌표
AXI = {"x": 0, "y": 1, "z": 2}


def refl_plane(p, pl):
    q = list(p); q[PL[pl]] *= -1
    return tuple(q)


def refl_axis(p, ax):
    return tuple(v if i == AXI[ax] else -v for i, v in enumerate(p))


def foot_plane(p, pl):
    q = list(p); q[PL[pl]] = 0
    return tuple(q)


def foot_axis(p, ax):
    return tuple(v if i == AXI[ax] else 0 for i, v in enumerate(p))


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        p = rpt(r, -6, 6)
        if 0 not in p and len({abs(v) for v in p}) == 3:
            break
    kind = r.choice(["plane", "axis", "origin"])
    if kind == "plane":
        pl = r.choice(sorted(PL)); q = refl_plane(p, pl); how = "%s평면에 대하여 대칭이동한" % pl
        assert all(q[i] + p[i] == 0 if i == PL[pl] else q[i] == p[i] for i in range(3))
    elif kind == "axis":
        ax = r.choice("xyz"); q = refl_axis(p, ax); how = "%s축에 대하여 대칭이동한" % ax
        assert foot_axis(p, ax) == tuple(F(p[i] + q[i], 2) for i in range(3))       # 중점이 축 위의 수선의 발
    else:
        q = tuple(-v for v in p); how = "원점에 대하여 대칭이동한"
    ans = sum(q)
    wrong = [sum(p), -sum(p)] + [sum(refl_plane(p, x)) for x in PL] + [sum(refl_axis(p, x)) for x in "xyz"]
    ch, k = mcn(r, ans, [w for w in wrong if w != ans])
    return dict(type="mc", prompt="점 P%s%s %s 점의 좌표를 (a, b, c)라 할 때, a + b + c의 값은?" % (pt(*p).replace("-", "−"), eul(p[2]), how), choices=ch, answer=k,
                why="대칭이동한 점은 %s이므로 a + b + c = %s." % (ptx(*q), n(ans)), topic="대칭점의 좌표", level="하")


def q2(r):
    d = r.choice(DV3); A = rpt(r, -4, 4); B = tuple(a + x for a, x in zip(A, d))
    ans = isqrt(int(n2(d)))
    assert ans * ans == sum((a - b) ** 2 for a, b in zip(A, B))
    ch, k = mcn(r, ans, [sum(abs(x) for x in d), max(abs(x) for x in d), ans + 1, ans - 1, ans + 2, isqrt(d[0] ** 2 + d[1] ** 2) or ans + 3], lo=0)
    return dict(type="mc", prompt="두 점 A%s, B%s 사이의 거리는?" % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−")), choices=ch, answer=k,
                why="√(%s) = √%d = %d." % (sqsum(d), ans * ans, ans), topic="두 점 사이의 거리", level="하")


def q3(r):
    while True:
        p = rpt(r, -8, 8); ax = r.choice("xyz")
        others = [p[i] for i in range(3) if i != AXI[ax]]
        d2 = others[0] ** 2 + others[1] ** 2
        if 0 not in others and isqrt(d2) ** 2 == d2 and p[AXI[ax]] != 0:
            break
    H = foot_axis(p, ax)
    ans = isqrt(d2)
    assert n2(sub(p, H)) == ans * ans and sum(a * b for a, b in zip(sub(p, H), H)) == 0       # PH ⊥ 축
    ch, k = mcn(r, ans, [abs(others[0]) + abs(others[1]), abs(p[AXI[ax]]), abs(others[0]), abs(others[1]), ans + 1, ans + 2], lo=0)
    return dict(type="mc", prompt="점 P%s에서 %s축에 내린 수선의 발을 H라 할 때, 선분 PH의 길이는?" % (pt(*p).replace("-", "−"), ax), choices=ch, answer=k,
                why="H%s이므로 PH = √(%s^2 + %s^2) = %d." % (ptx(*H), par(others[0]), par(others[1]), ans), topic="좌표축까지의 거리", level="하")


def q4(r):
    while True:
        m, nn = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (3, 4)])
        A = rpt(r, -6, 6); k3 = tuple(r.randint(-3, 3) for _ in range(3))
        B = tuple(a + (m + nn) * t for a, t in zip(A, k3))
        if 0 not in k3 and all(abs(b) <= 12 for b in B):
            break
    P = tuple(F(m * b + nn * a, m + nn) for a, b in zip(A, B))
    # 검산: AP : PB = m : n (벡터로)
    assert all(nn * (p - a) == m * (b - p) for a, b, p in zip(A, B, P))
    ans = int(sum(P))
    Pw = tuple(F(nn * b + m * a, m + nn) for a, b in zip(A, B))
    ch, k = mcn(r, ans, [int(sum(Pw)) if sum(Pw).denominator == 1 else ans + 1, sum(A) + sum(B), F(sum(A) + sum(B), 2), ans + 2, ans - 2, ans + 3])
    return dict(type="mc", prompt="두 점 A%s, B%s에 대하여 선분 AB를 %s 내분하는 점의 좌표를 (a, b, c)라 할 때, a + b + c의 값은?" % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−"), rat(m, nn)),
                choices=ch, answer=k,
                why="내분점은 ([[%d × %s + %d × %s/%d]], …) = %s. a + b + c = %s." % (m, par(B[0]), nn, par(A[0]), m + nn, ptx(*P), n(ans)), topic="선분의 내분점", level="중")


def q5(r):
    while True:
        d = r.choice(DV3); A = list(rpt(r, -4, 4)); i = r.randrange(3)
        A[i] = r.randint(1, 9)
        # A의 i번째 좌표를 미지수 a(양수)로: B_i − a = ±d_i
        B = [A[j] + d[j] for j in range(3)]
        a = A[i]
        other = B[i] + d[i]                                   # 다른 근: (B_i − a)^2 = d_i^2 → a = B_i ∓ d_i
        if a > 0 and other <= 0 and abs(B[i]) <= 9:
            break
    L = isqrt(int(n2(d)))
    sols = [t for t in range(-40, 41) if sum(((t if j == i else A[j]) - B[j]) ** 2 for j in range(3)) == L * L]
    assert [t for t in sols if t > 0] == [a], (sols, a)
    sA = ", ".join("a" if j == i else n(A[j]) for j in range(3))
    ch, k = mcn(r, a, [abs(other) if other != 0 else a + 3, a + 1, a + 2, a - 1 if a > 1 else a + 4, abs(d[i]), a + abs(d[i])], lo=0)
    return dict(type="mc", prompt="두 점 A(%s), B%s 사이의 거리가 %d일 때, 양수 a의 값은?" % (sA, pt(*B).replace("-", "−"), L), choices=ch, answer=k,
                why="(%s)^2 + %d + %d = %d에서 (%s)^2 = %d, a = %s 또는 a = %s. 양수는 %d." % (shift("a", B[i]), *[(A[j] - B[j]) ** 2 for j in range(3) if j != i], L * L, shift("a", B[i]), d[i] ** 2, n(a), n(other), a),
                topic="두 점 사이의 거리", level="중")


def q6(r):
    c = rpt(r, -5, 5); d = r.choice(DV); P = tuple(a + x for a, x in zip(c, d))
    rad = isqrt(int(n2(d)))
    kind = r.choice(["pass", "std"])
    if kind == "pass":
        ans = rad * rad
        assert n2(sub(P, c)) == ans
        ch, k = mcn(r, ans, [rad, 2 * rad, ans + 1, ans - 1, sum(abs(x) for x in d) ** 2, ans + rad], lo=0)
        return dict(type="mc", prompt="중심이 C%s이고 점 %s%s 지나는 구의 방정식이 (x − a)^2 + (y − b)^2 + (z − c)^2 = k일 때, 상수 k의 값은?" % (pt(*c).replace("-", "−"), pt(*P).replace("-", "−"), eul(P[2])),
                    choices=ch, answer=k, why="k는 반지름의 길이의 제곱이므로 %s = %d." % (sqsum(d), ans), topic="구의 방정식", level="중")
    ans = sum(c) + rad
    ch, k = mcn(r, ans, [sum(c) + rad * rad, -sum(c) + rad, sum(c), sum(c) - rad, ans + 1, ans - 1])
    return dict(type="mc", prompt="구 %s의 중심의 좌표를 (a, b, c), 반지름의 길이를 r라 할 때, a + b + c + r의 값은?" % sph(c, rad * rad), choices=ch, answer=k,
                why="중심 %s, 반지름 %d이므로 a + b + c + r = %s." % (ptx(*c), rad, n(ans)), topic="구의 방정식", level="중")


def q7(r):
    while True:
        c = rpt(r, -5, 5); rad = r.randint(2, 7)
        if sum(v != 0 for v in c) >= 2:
            break
    on_sphere_gen(c, rad * rad)
    ask = r.choice(["r", "sum"])
    if ask == "r":
        ans, tail = rad, "반지름의 길이는?"
        wrong = [rad * rad, rad + 1, rad - 1, 2 * rad, isqrt(int(n2(c))) or rad + 2, rad + 3]
        ch, k = mcn(r, ans, wrong, lo=0)
    else:
        ans, tail = sum(c) + rad, "중심의 좌표를 (a, b, c), 반지름의 길이를 r라 할 때, a + b + c + r의 값은?"
        ch, k = mcn(r, ans, [-sum(c) + rad, sum(c) + rad * rad, 2 * sum(c) + rad, sum(c), ans + 2, ans - 2])
    return dict(type="mc", prompt="구 %s의 %s" % (sph_gen(c, rad * rad), tail), choices=ch, answer=k,
                why="완전제곱식으로 고치면 %s. 중심 %s, 반지름 %d." % (sph(c, rad * rad), ptx(*c), rad), topic="구의 방정식(일반형)", level="중")


def q8(r):
    while True:
        A, B = rpt(r), rpt(r); G = rpt(r, -3, 3)
        C = tuple(3 * g - a - b for g, a, b in zip(G, A, B))
        if all(abs(v) <= 12 for v in C) and tri_ok(A, B, C):
            break
    assert all(F(a + b + c_, 3) == g for a, b, c_, g in zip(A, B, C, G))
    ans = sum(C)
    ch, k = mcn(r, ans, [sum(G), sum(G) * 3, sum(A) + sum(B), ans + 3, ans - 3, -ans if ans else 5, sum(G) - sum(A) - sum(B)])
    return dict(type="mc", prompt="세 점 A%s, B%s, C(a, b, c)를 꼭짓점으로 하는 삼각형 ABC의 무게중심의 좌표가 %s일 때, a + b + c의 값은?"
                % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−"), pt(*G).replace("-", "−")), choices=ch, answer=k,
                why="각 좌표의 평균이 무게중심의 좌표이므로 C = 3G − A − B = %s. a + b + c = %s." % (ptx(*C), n(ans)), topic="삼각형의 무게중심", level="중")


def q9(r):
    while True:
        m, nn = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        t = r.randint(2, 5)
        pl = r.choice(sorted(PL)); i = PL[pl]
        A, B = list(rpt(r, -5, 5)), list(rpt(r, -5, 5))
        sg = r.choice([1, -1])
        A[i] = sg * m * t                                      # 평면에서 A까지 거리 : B까지 거리 = m : n
        a = nn * t                                             # B_i = −sg·a
        B[i] = -sg * a
        if A != B:
            break
    # 검산: m : n 내분점이 그 평면 위
    P = [F(m * B[j] + nn * A[j], m + nn) for j in range(3)]
    assert P[i] == 0
    sB = ", ".join(("a" if sg < 0 else "−a") if j == i else n(B[j]) for j in range(3))
    ch, k = mcn(r, a, [abs(A[i]), F(abs(A[i]) * m, nn), m * t * nn, a + 1, a + 2, a - 1 if a > 1 else a + 3], lo=0)
    return dict(type="mc", prompt="두 점 A%s, B(%s)에 대하여 선분 AB가 %s평면에 의하여 %s 내분될 때, 양수 a의 값은?" % (pt(*A).replace("-", "−"), sB, pl, rat(m, nn)), choices=ch, answer=k,
                why="%s평면 위의 점은 %s좌표가 0이다. 내분점의 %s좌표 [[%d × (%s) + %d × %s/%d]] = 0에서 a = %s." % (pl, "xyz"[i], "xyz"[i], m, "a" if sg < 0 else "−a", nn, par(A[i]), m + nn, n(a)),
                topic="좌표평면에 의한 내분", level="중상")


def q10(r):
    while True:
        c = rpt(r, -5, 5); rad = r.randint(3, 8); pl = r.choice(sorted(PL)); h = abs(c[PL[pl]])
        if 0 < h < rad and sum(v != 0 for v in c) >= 2:
            break
    ans = rad * rad - h * h
    # 검산: 평면 위(그 좌표 = 0)에서 구의 식 → 원의 반지름^2
    i = PL[pl]
    u = [c[j] for j in range(3)]; u[i] = 0; u[(i + 1) % 3] += math.sqrt(ans)
    assert abs(sum((u[j] - c[j]) ** 2 for j in range(3)) - rad * rad) < 1e-9
    gen = r.random() < 0.5
    eq = sph_gen(c, rad * rad) if gen else sph(c, rad * rad)
    ch, k = mcn(r, ans, [rad * rad, h * h, rad * rad + h * h, (rad - h) ** 2, ans + 1, rad * rad - h], lo=0)
    return dict(type="mc", prompt="구 %s%s %s평면과 만나서 생기는 원의 넓이가 kπ일 때, k의 값은?" % (eq, "이" if gen else ga(rad * rad), pl), choices=ch, answer=k,
                why="중심 %s, 반지름 %d. 중심에서 %s평면까지의 거리는 %d이므로 원의 반지름의 길이의 제곱은 %d − %d = %d." % (ptx(*c), rad, pl, h, rad * rad, h * h, ans),
                topic="구와 좌표평면의 교선", level="중상")


def q11(r):
    while True:
        c = rpt(r, -5, 5); pl = r.choice(sorted(PL)); i = PL[pl]
        if c[i] != 0 and sum(v != 0 for v in c) == 3:
            break
    rad = abs(c[i])
    kk = int(n2(c)) - rad * rad                                # 상수항
    on_sphere_gen(c, rad * rad)
    eq = poly([(1, "x^2"), (1, "y^2"), (1, "z^2"), (-2 * c[0], "x"), (-2 * c[1], "y"), (-2 * c[2], "z")]) + " + k = 0"
    ch, k = mcn(r, kk, [int(n2(c)), rad * rad, kk + rad, int(n2(c)) + rad * rad, kk + 1, kk - 1, kk + 2], lo=0)
    return dict(type="mc", prompt="구 %s%s %s평면에 접할 때, 상수 k의 값은?" % (eq, "이" if True else "", pl), choices=ch, answer=k,
                why="완전제곱식으로 고치면 중심 %s, 반지름의 길이의 제곱은 %d − k. %s평면에 접하므로 반지름의 길이는 |%s좌표| = %d. %d − k = %d에서 k = %d."
                    % (ptx(*c), int(n2(c)), pl, "xyz"[i], rad, int(n2(c)), rad * rad, kk), topic="좌표평면에 접하는 구", level="상")


def q12(r):
    while True:
        c = rpt(r, -4, 4); d = r.choice(DV3); rad = r.randint(1, 6)
        L = isqrt(int(n2(d)))
        if L > rad + 1:
            break
    A = tuple(a + x for a, x in zip(c, d))
    ask = r.choice(["prod", "sum", "tan"])
    Mx, mn = L + rad, L - rad
    # 검산: 중심과 A를 잇는 직선 위의 구의 두 점까지 거리
    u = [x / L for x in d]
    far = math.dist(A, [c[i] - rad * u[i] for i in range(3)]); near = math.dist(A, [c[i] + rad * u[i] for i in range(3)])
    assert abs(far - Mx) < 1e-9 and abs(near - mn) < 1e-9
    if ask == "prod":
        ans, tail = Mx * mn, "선분 AP의 길이의 최댓값을 M, 최솟값을 m이라 할 때, Mm의 값은?"
        why = "AC = %d, 반지름 %d이므로 M = %d + %d = %d, m = %d − %d = %d. Mm = %d." % (L, rad, L, rad, Mx, L, rad, mn, ans)
        wrong = [L * L, L * L + rad * rad, Mx + mn, Mx * Mx, L * rad, ans + rad]
    elif ask == "sum":
        ans, tail = Mx + mn, "선분 AP의 길이의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값은?"
        why = "AC = %d, 반지름 %d이므로 M = %d, m = %d. M + m = %d." % (L, rad, Mx, mn, ans)
        wrong = [L, Mx, 2 * rad, L + 2 * rad, ans + 2, ans - 2 if ans > 2 else ans + 4]
    else:
        ans, tail = L * L - rad * rad, "점 A에서 이 구에 그은 접선의 접점을 P라 할 때, %s^2의 값은?" % ov("AP")
        why = "AC = %d이고 접선은 반지름 CP와 수직이므로 AP^2 = AC^2 − CP^2 = %d − %d = %d." % (L, L * L, rad * rad, ans)
        wrong = [L * L, L * L + rad * rad, (L - rad) ** 2, L * L - rad, ans + 1, ans - 1]
    lead = "구 %s 위의 점 P와 점 A%s에 대하여 " % (sph(c, rad * rad), pt(*A).replace("-", "−")) if ask != "tan" else "구 %s%s 구 밖의 점 A%s가 있다. " % (sph(c, rad * rad), wa(rad * rad), pt(*A).replace("-", "−"))
    if ask == "tan":
        lead = "구 %s의 밖에 점 A%s%s 있다. " % (sph(c, rad * rad), pt(*A).replace("-", "−"), ga(A[2]))
    ch, k = mcn(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=lead + tail, choices=ch, answer=k, why="구의 중심을 C라 하면 " + why, topic="구와 점 사이의 거리", level="상")


# ------------------------------------------------------------------ 서답형·서술형
def s13(r):
    while True:
        d = r.choice(DV3); pl = r.choice(sorted(PL)); i = PL[pl]
        tot = abs(d[i])                                        # 평면까지 거리의 합
        if tot < 2:
            continue
        h1 = r.randint(1, tot - 1); h2 = tot - h1
        A = list(rpt(r, -4, 4)); A[i] = h1
        B = [A[j] + d[j] for j in range(3)]; B[i] = h2
        if h1 != h2 or True:
            break
    ans = isqrt(int(n2(d)))
    Bp = list(B); Bp[i] = -h2
    assert n2(sub(A, Bp)) == ans * ans
    # 검산: 평면 위의 점을 촘촘히 훑어 최솟값 (선분 AB′ 과 평면의 교점 근처)
    j1, j2 = [j for j in range(3) if j != i]
    best = 1e9
    for s in range(0, 1001):
        P = [0, 0, 0]; t = s / 1000
        P[j1] = A[j1] + t * (B[j1] - A[j1]); P[j2] = A[j2] + t * (B[j2] - A[j2])
        best = min(best, math.dist(A, P) + math.dist(B, P))
    assert abs(best - ans) < 1e-3 and best >= ans - 1e-9
    return dict(type="short", prompt="두 점 A%s, B%s와 %s평면 위의 점 P에 대하여 %s + %s의 최솟값을 구하시오." % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−"), pl, ov("AP"), ov("BP")) if str(abs(B[2]))[-1] not in "013678" else
                "두 점 A%s, B%s과 %s평면 위의 점 P에 대하여 %s + %s의 최솟값을 구하시오." % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−"), pl, ov("AP"), ov("BP")),
                answer=str(ans), accept=[str(ans)],
                why="A, B는 %s평면에 대하여 같은 쪽에 있다. B를 %s평면에 대하여 대칭이동한 점 B′%s에 대하여 AP + BP = AP + B′P ≥ AB′ = √%d = %d." % (pl, pl, ptx(*Bp), ans * ans, ans),
                topic="대칭점을 이용한 최솟값", level="중상")


def s14(r):
    while True:
        A, B = rpt(r, -4, 4), rpt(r, -4, 4); ax = r.choice("xyz"); i = AXI[ax]
        if A[i] == B[i]:
            continue
        t = F(int(n2(B) - n2(A)), 2 * (B[i] - A[i]))
        if t.denominator == 1 and abs(t) <= 9:
            break
    P = tuple(int(t) if j == i else 0 for j in range(3))
    d2 = n2(sub(A, P))
    assert d2 == n2(sub(B, P))
    dist = S.sqrt(d2)
    Pv = ["0", "0", "0"]; Pv[i] = "t"
    oth = [j for j in range(3) if j != i]
    return dict(type="essay", prompt="두 점 A%s, B%s에서 같은 거리에 있는 %s축 위의 점 P의 좌표와 선분 AP의 길이를 구하시오. (풀이 과정을 쓰시오.)" % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−"), ax),
                answer="P%s, AP = %s" % (ptx(*P), dist.txt()), h=48,
                model="P(%s)라 하면 AP^2 = BP^2에서 %s + %d = %s + %d. 정리하면 %st = %s이므로 t = %s. 따라서 P%s이고 AP^2 = %s에서 AP = %s."
                      % (", ".join(Pv), sqr("t", A[i]), A[oth[0]] ** 2 + A[oth[1]] ** 2, sqr("t", B[i]), B[oth[0]] ** 2 + B[oth[1]] ** 2,
                         co(2 * (B[i] - A[i])), n(int(n2(B) - n2(A))), n(t), ptx(*P), plain(d2), dist.txt()),
                keyPoints=["P(%s)" % ", ".join(Pv), "AP^2 = BP^2", "t = %s" % n(t), "AP = %s" % dist.txt()],
                rubric=[{"text": "%s축 위의 점을 P(%s)로 놓음" % (ax, ", ".join(Pv)), "points": 2},
                        {"text": "AP = BP에서 식을 세워 t = %s, P%s" % (n(t), ptx(*P)), "points": 4},
                        {"text": "선분 AP의 길이 %s" % dist.txt(), "points": 2}],
                topic="같은 거리에 있는 점", level="중상")


def s15(r):
    while True:
        m, nn = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 5), (5, 1)])
        A = rpt(r, -5, 5); k3 = tuple(r.randint(-2, 2) for _ in range(3))
        step = (m + nn) * (2 if (m + nn) % 2 else 1)
        B = tuple(a + step * t for a, t in zip(A, k3))
        if sum(v != 0 for v in k3) >= 2 and all(abs(b) <= 12 for b in B):
            break
    P = tuple(F(m * b + nn * a, m + nn) for a, b in zip(A, B))
    M = tuple(F(a + b, 2) for a, b in zip(A, B))
    r2 = n2(sub(A, M))
    assert all(nn * (p - a) == m * (b - p) for a, b, p in zip(A, B, P)) and r2 == n2(sub(B, M)) and 4 * r2 == n2(sub(A, B))
    assert all(v.denominator == 1 for v in P + M) and r2.denominator == 1
    eqt = "%s + %s + %s = %s" % (sqr("x", M[0]), sqr("y", M[1]), sqr("z", M[2]), plain(r2))
    prompt = ("두 점 A%s, B%s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 선분 AB를 %s 내분하는 점 P의 좌표를 구하시오.\n(2) 선분 AB를 지름으로 하는 구의 방정식을 구하시오."
              % (pt(*A).replace("-", "−"), pt(*B).replace("-", "−"), rat(m, nn)))
    return dict(type="essay", prompt=prompt, answer="(1) P%s (2) %s" % (ptx(*P), eqt), h=60,
                model="(1) P의 x좌표는 [[%d × %s + %d × %s/%d]] = %s이고, y좌표, z좌표도 같은 방법으로 구하면 P%s. (2) 구의 중심은 선분 AB의 중점 %s이고, 반지름의 길이는 중심과 A 사이의 거리이므로 그 제곱은 %s = %s. 따라서 %s."
                      % (m, par(B[0]), nn, par(A[0]), m + nn, n(P[0]), ptx(*P), ptx(*M), sqsum(sub(A, M)), plain(r2), sph(M, r2)),
                keyPoints=["P%s" % ptx(*P), "중심 %s" % ptx(*M), "반지름^2 = %s" % plain(r2), eqt],
                rubric=[{"text": "내분점 공식을 바르게 씀", "points": 2}, {"text": "(1) P%s" % ptx(*P), "points": 2},
                        {"text": "(2) 구의 중심(선분 AB의 중점) %s" % ptx(*M), "points": 2},
                        {"text": "(2) 반지름의 길이의 제곱 %s" % plain(r2), "points": 2},
                        {"text": "(2) 구의 방정식 %s" % eqt, "points": 2}],
                topic="내분점과 구의 방정식", level="상")


def s16(r):
    while True:
        c = rpt(r, -4, 4); rad = r.randint(3, 8)
        pl = r.choice(sorted(PL)); i = PL[pl]; ax = "xyz"[i]      # 평면과 그 평면에 수직인 축
        h = abs(c[i]); oth = [j for j in range(3) if j != i]
        k2 = rad * rad - c[oth[0]] ** 2 - c[oth[1]] ** 2          # 축과 만나는 현의 반의 제곱
        if 0 < h < rad and k2 > 0 and 0 not in c:
            break
    on_sphere_gen(c, rad * rad)
    cr2 = rad * rad - h * h
    chord = S(2) * S.sqrt(k2)
    # 검산: 축 위의 두 교점을 직접
    z1 = c[i] + math.sqrt(k2); pnt = [0, 0, 0]; pnt[i] = z1
    assert abs(math.dist(pnt, c) - rad) < 1e-9
    cc = list(c); cc[i] = 0
    prompt = ("구 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 구의 중심의 좌표와 반지름의 길이를 구하시오.\n(2) 이 구가 %s평면과 만나서 생기는 원의 넓이와, 이 구가 %s축과 만나는 두 점 사이의 거리를 구하시오."
              % (sph_gen(c, rad * rad), pl, ax))
    return dict(type="essay", prompt=prompt, answer="(1) 중심 %s, 반지름 %d (2) 넓이 %dπ, 거리 %s" % (ptx(*c), rad, cr2, chord.txt()), h=72,
                model="(1) 완전제곱식으로 고치면 %s이므로 중심 %s, 반지름 %d. (2) 중심에서 %s평면까지의 거리는 %d이므로 원의 반지름의 길이의 제곱은 %d − %d = %d, 넓이 %dπ. "
                      "%s축 위의 점은 나머지 두 좌표가 0이므로 구의 식에 대입하면 %s = %d − %d − %d = %d. 따라서 두 점의 %s좌표의 차, 곧 두 점 사이의 거리는 %s."
                      % (sph(c, rad * rad), ptx(*c), rad, pl, h, rad * rad, h * h, cr2, cr2, ax, sqr(ax, c[i]), rad * rad, c[oth[0]] ** 2, c[oth[1]] ** 2, k2, ax, chord.txt()),
                keyPoints=[sph(c, rad * rad), "중심 %s, 반지름 %d" % (ptx(*c), rad), "원의 넓이 %dπ" % cr2, "두 점 사이의 거리 %s" % chord.txt()],
                rubric=[{"text": "(1) 완전제곱식 %s 꼴로 변형" % sph(c, rad * rad), "points": 2},
                        {"text": "(1) 중심 %s, 반지름 %d" % (ptx(*c), rad), "points": 3},
                        {"text": "(2) 중심과 %s평면 사이의 거리 %d%s 이용해 원의 반지름의 길이의 제곱 %d" % (pl, h, eul(h), cr2), "points": 3},
                        {"text": "(2) 원의 넓이 %dπ" % cr2, "points": 2},
                        {"text": "(2) %s축 위의 점을 대입하여 두 점 사이의 거리 %s" % (ax, chord.txt()), "points": 4}],
                topic="구와 좌표평면·좌표축", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
