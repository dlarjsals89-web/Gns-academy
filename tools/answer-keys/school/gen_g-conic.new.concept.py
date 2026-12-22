#!/usr/bin/env python3
"""기하-04 「이차곡선과 직선」(g-conic, 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하-2팀, 2026-12-22).
범위: 이차곡선과 직선의 위치 관계(판별식), 접선의 방정식(기울기가 주어진 접선·곡선 위의 점에서의 접선) — 포물선·타원·쌍곡선.
초점·준선·점근선 '자체'를 묻는 문항은 앞 단원(g-parab, g-ellipse, g-hyper)이라 넣지 않는다.
정답은 모두 Fraction 으로 계산하고, 접선은 직선을 대입한 이차방정식의 판별식(meet)으로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F, fs, plain
from g2_lib import GC, S, poly, pt, eul, wa, ga, ro, num, acc, sg, lineq, linetxt

META = dict(unit="g-conic", tag="기하-04", title="이차곡선과 직선", grade="기하·미적분2")
ell, hyp = GC.ell, GC.hyp


def meet(conic, m, n):
    """직선 y = mx + n 과 이차곡선의 교점: (개수, 접하는가). conic = ('p', k): y^2 = kx / ('e', A, B) / ('h', A, B)"""
    m, n = F(m), F(n)
    if conic[0] == "p":
        a2, a1, a0 = m * m, 2 * m * n - conic[1], n * n
    else:
        s = 1 if conic[0] == "e" else -1
        A, B = conic[1], conic[2]
        a2, a1, a0 = F(1, A) + s * m * m / B, 2 * s * m * n / B, s * n * n / B - 1
    if a2 == 0:
        return (1 if a1 != 0 else 0), False
    D = a1 * a1 - 4 * a2 * a0
    return (2 if D > 0 else 1 if D == 0 else 0), D == 0


def on(conic, x, y):
    x, y = F(x), F(y)
    if conic[0] == "p":
        return y * y == conic[1] * x
    return x * x / conic[1] + (1 if conic[0] == "e" else -1) * y * y / conic[2] == 1


def cname(conic):
    if conic[0] == "p":
        return "포물선 y^2 = %sx" % ("" if conic[1] == 1 else "−" if conic[1] == -1 else sg(conic[1]))
    return ("타원 " + ell(conic[1], conic[2])) if conic[0] == "e" else ("쌍곡선 " + hyp(conic[1], conic[2]))


ELL_S = [c for c in GC.SLOPE_CANDS if c[0] == "e"]
HYP_S = [c for c in GC.SLOPE_CANDS if c[0] == "h"]
HYP_PTS = [(A, B, x, y) for A in range(2, 41) for B in range(2, 41) for x in range(1, 10) for y in range(1, 10) if x * x * B - y * y * A == A * B]
SL = [1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)]

# ------------------------------------------------------------------ 빈칸
INTRO = "이차곡선과 직선의 식을 연립한 이차방정식의 판별식 D에 대하여 "
DEF = [(INTRO + "D > 0이면 서로 다른 ( ) 점에서 만난다.", "두", ["2", "두 개", "2개"]),
       (INTRO + "D ( ) 0이면 접한다.", "=", ["＝", "등호"]),
       (INTRO + "D ( ) 0이면 만나지 않는다.", "<", ["＜"]),
       (INTRO + "D ( ) 0이면 두 점에서 만난다.", ">", ["＞"]),
       (INTRO + "D = 0일 때 이 직선을 ( )이라 한다.", "접선", []),
       ("이차곡선과 직선이 접할 때, 그 만나는 점을 ( )이라 한다.", "접점", []),
       (INTRO + "D < 0이면 곡선과 직선은 ( ).", "만나지 않는다", ["만나지 않는다.", "만나지 않음", "안 만난다"])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="위치 관계와 판별식", wide=False)


ONPT = [("포물선 y^2 = 4px 위의 점 (x_{1}, y_{1})에서의 접선: y_{1}y = 2p(x + ( ))", "x₁", ["x1", "x_{1}"]),
        ("포물선 y^2 = 4px 위의 점 (x_{1}, y_{1})에서의 접선: y_{1}y = ( )(x + x_{1})", "2p", []),
        ("포물선 x^2 = 4py 위의 점 (x_{1}, y_{1})에서의 접선: x_{1}x = 2p(y + ( ))", "y₁", ["y1", "y_{1}"]),
        ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1 위의 점 (x_{1}, y_{1})에서의 접선: [[x_{1}x/a^2]] + [[y_{1}y/b^2]] = ( )", "1", []),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1 위의 점 (x_{1}, y_{1})에서의 접선: [[x_{1}x/a^2]] − [[y_{1}y/b^2]] = ( )", "1", []),
        ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = −1 위의 점 (x_{1}, y_{1})에서의 접선: [[x_{1}x/a^2]] − [[y_{1}y/b^2]] = ( )", "−1", ["-1"])]


def b2(r):
    p, a, ac = r.choice(ONPT)
    return dict(prompt=p, answer=a, accept=ac, topic="곡선 위의 점에서의 접선 공식")


SLOPEF = [("포물선 y^2 = 4px에 접하고 기울기가 m (m ≠ 0)인 직선: y = mx + ( )", "p/m", ["[[p/m]]"]),
          ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1의 기울기가 m인 접선: y = mx ± √{k}, k = a^2m^2 + ( )", "b^2", ["b²"]),
          ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1의 기울기가 m인 접선: y = mx ± √{k}, k = a^2m^2 − ( )", "b^2", ["b²"]),
          ("타원 [[x^2/a^2]] + [[y^2/b^2]] = 1의 기울기가 m인 접선: y = mx ± √{k}, k = ( )m^2 + b^2", "a^2", ["a²"]),
          ("쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1에 기울기가 m인 접선이 있으려면 a^2m^2 − b^2 ( ) 0", ">", ["＞"])]


def b3(r):
    p, a, ac = r.choice(SLOPEF)
    return dict(prompt=p, answer=a, accept=ac, topic="기울기가 주어진 접선 공식")


def par_pm(r):
    p = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    m = r.choice(SL)
    return p, F(m)


def b4(r):
    p, m = par_pm(r)
    n = F(p) / m
    c = ("p", 4 * p)
    assert meet(c, m, n) == (1, True)
    return dict(prompt="%s에 접하고 기울기가 %s인 직선의 y절편은 ( )이다." % (cname(c), sg(m)), answer=num(n), accept=acc(n),
                topic="포물선의 접선(기울기)", why="y = mx + p/m, p = %s" % num(p))


def par_point(r):
    p = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    s = r.choice([-3, -2, -1, 1, 2, 3])
    return p, p * s * s, 2 * p * s


def b5(r):
    p, x1, y1 = par_point(r)
    c = ("p", 4 * p)
    m = F(2 * p, y1)
    assert on(c, x1, y1) and meet(c, m, y1 - m * x1) == (1, True)
    return dict(prompt="%s 위의 점 %s에서의 접선의 기울기는 ( )이다." % (cname(c), pt(x1, y1)), answer=num(m), accept=acc(m),
                topic="포물선 위의 점에서의 접선", why="y₁y = 2p(x + x₁) → 기울기 2p/y₁")


def b6(r):
    p, x1, y1 = par_point(r)
    c = ("p", 4 * p)
    m = F(2 * p, y1)
    n = y1 - m * x1
    assert meet(c, m, n) == (1, True)
    if r.random() < 0.5:
        ans = -n / m
        assert ans == -x1
        return dict(prompt="%s 위의 점 %s에서의 접선의 x절편은 ( )이다." % (cname(c), pt(x1, y1)), answer=num(ans), accept=acc(ans),
                    topic="포물선의 접선의 x절편", why="접선 y₁y = 2p(x + x₁)에 y = 0 → x = −x₁")
    assert n == F(y1, 2)
    return dict(prompt="%s 위의 점 %s에서의 접선의 y절편은 ( )이다." % (cname(c), pt(x1, y1)), answer=num(n), accept=acc(n),
                topic="포물선의 접선의 y절편", why="접선 y₁y = 2p(x + x₁)에 x = 0 → y = 2px₁/y₁ = y₁/2")


def b7(r):
    _, A, B, m, s = r.choice(ELL_S)
    c = ("e", A, B)
    assert meet(c, m, s) == (1, True) and meet(c, m, -s) == (1, True)
    return dict(prompt="타원 %s에 접하고 기울기가 %s인 직선의 방정식은 y = %s ± ( )이다." % (ell(A, B), sg(m), poly([(m, "x")])), answer=str(s), accept=["±%d" % s],
                topic="타원의 접선(기울기)", why="√(a^2m^2 + b^2) = √(%s + %d) = %d" % (plain(A * F(m) ** 2), B, s))


def ell_point(r):
    A, B, x1, y1 = r.choice(GC.ELL_PTS)
    return A, B, x1 * r.choice([1, -1]), y1 * r.choice([1, -1])


def b8(r):
    A, B, x1, y1 = ell_point(r)
    c = ("e", A, B)
    m, n = F(-B * x1, A * y1), F(B, y1)
    assert on(c, x1, y1) and meet(c, m, n) == (1, True)
    if r.random() < 0.5:
        ans = -n / m
        assert ans == F(A, x1)
        return dict(prompt="타원 %s 위의 점 %s에서의 접선의 x절편은 ( )이다." % (ell(A, B), pt(x1, y1)), answer=num(ans), accept=acc(ans),
                    topic="타원 위의 점에서의 접선", why="x₁x/a^2 + y₁y/b^2 = 1에 y = 0 → x = a^2/x₁")
    return dict(prompt="타원 %s 위의 점 %s에서의 접선의 y절편은 ( )이다." % (ell(A, B), pt(x1, y1)), answer=num(n), accept=acc(n),
                topic="타원 위의 점에서의 접선", why="x₁x/a^2 + y₁y/b^2 = 1에 x = 0 → y = b^2/y₁")


def b9(r):
    A, B, x1, y1 = ell_point(r)
    m = F(-B * x1, A * y1)
    assert meet(("e", A, B), m, y1 - m * x1) == (1, True)
    return dict(prompt="타원 %s 위의 점 %s에서의 접선의 기울기는 ( )이다." % (ell(A, B), pt(x1, y1)), answer=num(m), accept=acc(m),
                topic="타원의 접선의 기울기", why="접선 x₁x/a^2 + y₁y/b^2 = 1의 기울기 −b^2x₁/(a^2y₁)")


def b10(r):
    _, A, B, m, s = r.choice(HYP_S)
    c = ("h", A, B)
    assert meet(c, m, s) == (1, True) and meet(c, m, -s) == (1, True)
    return dict(prompt="쌍곡선 %s에 접하고 기울기가 %s인 직선의 방정식은 y = %s ± ( )이다." % (hyp(A, B), sg(m), poly([(m, "x")])), answer=str(s), accept=["±%d" % s],
                topic="쌍곡선의 접선(기울기)", why="√(a^2m^2 − b^2) = √(%s − %d) = %d" % (plain(A * F(m) ** 2), B, s))


def hyp_point(r):
    A, B, x1, y1 = r.choice(HYP_PTS)
    return A, B, x1 * r.choice([1, -1]), y1 * r.choice([1, -1])


def b11(r):
    A, B, x1, y1 = hyp_point(r)
    c = ("h", A, B)
    m, n = F(B * x1, A * y1), F(-B, y1)
    assert on(c, x1, y1) and meet(c, m, n) == (1, True) and y1 == m * x1 + n
    k = r.randrange(3)
    if k == 0:
        ans = -n / m
        assert ans == F(A, x1)
        return dict(prompt="쌍곡선 %s 위의 점 %s에서의 접선의 x절편은 ( )이다." % (hyp(A, B), pt(x1, y1)), answer=num(ans), accept=acc(ans),
                    topic="쌍곡선 위의 점에서의 접선", why="x₁x/a^2 − y₁y/b^2 = 1에 y = 0 → x = a^2/x₁")
    if k == 1:
        return dict(prompt="쌍곡선 %s 위의 점 %s에서의 접선의 y절편은 ( )이다." % (hyp(A, B), pt(x1, y1)), answer=num(n), accept=acc(n),
                    topic="쌍곡선 위의 점에서의 접선", why="x₁x/a^2 − y₁y/b^2 = 1에 x = 0 → y = −b^2/y₁")
    return dict(prompt="쌍곡선 %s 위의 점 %s에서의 접선의 기울기는 ( )이다." % (hyp(A, B), pt(x1, y1)), answer=num(m), accept=acc(m),
                topic="쌍곡선의 접선의 기울기", why="기울기 b^2x₁/(a^2y₁)")


def b12(r):
    want = r.choice([0, 1, 2])
    while True:
        kind = r.choice("peh")
        if kind == "p":
            p, m = par_pm(r)
            c, n0 = ("p", 4 * p), F(p) / m
        else:
            _, A, B, m, s = r.choice(ELL_S if kind == "e" else HYP_S)
            c, n0 = (kind, A, B), F(s * r.choice([1, -1]))
        n = n0 + (0 if want == 1 else r.choice([-3, -2, -1, 1, 2, 3]))
        cnt, tan = meet(c, m, n)
        if cnt == want and (want != 1 or tan) and n.denominator == 1:
            break
    return dict(prompt="%s%s 직선 %s%s 만나는 점의 개수는 ( )이다." % (cname(c), wa(1 if c[0] != "p" else "x"), lineq(m, n), ga(n if n != 0 else "x")),
                answer=str(cnt), accept=["%d개" % cnt], topic="교점의 개수(판별식)", why="대입한 이차방정식의 판별식의 부호로 판단")


def b13(r):
    p = r.randint(1, 6)
    m = r.choice([1, 2, 3, F(1, 2)])
    b = F(p) / m
    c = ("p", 4 * p)
    assert meet(c, m, b)[1] and meet(c, m, b - 1)[0] == 2 and meet(c, m, b + 1)[0] == 0
    if r.random() < 0.5:
        return dict(prompt="%s%s 직선 %s + k가 두 점에서 만나면 k < ( )이다." % (cname(c), wa("x"), lineq(m, 0)),
                    answer=num(b), accept=acc(b), topic="위치 관계(범위)", why="D > 0 ⇔ k < p/m = %s" % num(b))
    return dict(prompt="%s%s 직선 %s + k가 만나지 않으면 k > ( )이다." % (cname(c), wa("x"), lineq(m, 0)),
                answer=num(b), accept=acc(b), topic="위치 관계(범위)", why="D < 0 ⇔ k > p/m = %s" % num(b))


FACT = [("타원에 접하고 기울기가 m인 직선은 모두 ( )개이다.", "2", ["두", "2개"]),
        ("포물선 y^2 = 4px에 접하고 기울기가 m (m ≠ 0)인 직선은 ( )개이다.", "1", ["한", "1개"]),
        ("타원 밖의 한 점에서 타원에 그을 수 있는 접선은 ( )개이다.", "2", ["두", "2개"]),
        ("타원 위의 한 점에서 타원에 그을 수 있는 접선은 ( )개이다.", "1", ["한", "1개"]),
        ("포물선 y^2 = 4px와 x축에 평행한 직선은 ( )개의 점에서 만난다.", "1", ["한", "1개"]),
        ("쌍곡선의 점근선과 평행한(점근선이 아닌) 직선은 쌍곡선과 ( )개의 점에서 만난다.", "1", ["한", "1개"])]
assert meet(("p", 8), 0, 3) == (1, False) and meet(("h", 4, 9), F(3, 2), 1) == (1, False) and meet(("h", 4, 9), F(3, 2), 0)[0] == 0


def b14(r):
    p, a, ac = r.choice(FACT)
    return dict(prompt=p, answer=a, accept=ac, topic="접선의 개수")


def b15(r):
    p, m = par_pm(r)
    x0, y0 = F(p) / (m * m), 2 * F(p) / m
    c = ("p", 4 * p)
    assert on(c, x0, y0) and y0 == m * x0 + F(p) / m and meet(c, m, F(p) / m) == (1, True)
    if r.random() < 0.5:
        return dict(prompt="%s에 접하고 기울기가 %s인 직선의 접점의 x좌표는 ( )이다." % (cname(c), sg(m)), answer=num(x0), accept=acc(x0),
                    topic="접점의 좌표", why="접점 (p/m^2, 2p/m)")
    return dict(prompt="%s에 접하고 기울기가 %s인 직선의 접점의 y좌표는 ( )이다." % (cname(c), sg(m)), answer=num(y0), accept=acc(y0),
                topic="접점의 좌표", why="접점 (p/m^2, 2p/m)")


# ------------------------------------------------------------------ 서술형
def e1(r):
    _, A, B, m, s = r.choice([c for c in ELL_S if c[3] in (1, -1, 2, -2)])
    c = ("e", A, B)
    m = int(m)
    a2, a1 = B + A * m * m, 2 * A * m            # (B + Am^2)x^2 + 2Amk x + A(k^2 − B) = 0
    assert a2 == s * s
    for k in range(-s - 3, s + 4):               # 판별식 D/4 = AB(s^2 − k^2) 의 부호와 실제 교점 개수 비교
        d4 = A * B * (s * s - k * k)
        assert F(a1 * k, 2) ** 2 - a2 * A * (k * k - B) == d4
        assert meet(c, m, k)[0] == (2 if d4 > 0 else 1 if d4 == 0 else 0)
    quad = "%s + %d(k^2 − %d) = 0" % (poly([(a2, "x^2"), (a1, "kx")]), A, B)
    return dict(prompt="타원 %s%s 직선 %s + k의 위치 관계를 판별식을 이용하여 실수 k의 값(범위)에 따라 설명하시오." % (ell(A, B), wa(1), lineq(m, 0)),
                model="직선의 식을 타원의 식에 대입하여 정리하면 %s. 이 이차방정식의 판별식을 D라 하면 [[D/4]] = %d(%d − k^2). "
                      "D > 0, 즉 −%d < k < %d이면 서로 다른 두 점에서 만나고, D = 0, 즉 k = ±%d이면 접하고, D < 0, 즉 k < −%d 또는 k > %d이면 만나지 않는다."
                      % (quad, A * B, s * s, s, s, s, s, s),
                keyPoints=["대입한 이차방정식 %s" % quad, "D/4 = %d(%d − k^2)" % (A * B, s * s), "−%d < k < %d: 두 점" % (s, s), "k = ±%d: 접한다" % s, "k < −%d, k > %d: 만나지 않는다" % (s, s)],
                rubric=[{"text": "직선의 식을 대입하여 x에 대한 이차방정식 %s 을 세움" % quad, "points": 1},
                        {"text": "판별식 D/4 = %d(%d − k^2) (또는 같은 부호의 식)을 구함" % (A * B, s * s), "points": 2},
                        {"text": "−%d < k < %d이면 두 점에서 만나고, k = ±%d이면 접하고, k < −%d 또는 k > %d이면 만나지 않음을 모두 씀 (한 경우 틀리면 1점)" % (s, s, s, s, s), "points": 2}], h=55)


def e2(r):
    while True:
        p, x1, y1 = par_point(r)
        if p > 0:
            break
    c = ("p", 4 * p)
    m = F(2 * p, y1)
    n = y1 - m * x1
    assert meet(c, m, n) == (1, True) and -n / m == -x1
    return dict(prompt="포물선 y^2 = 4px 위의 점 (x_{1}, y_{1})에서의 접선의 방정식을 쓰고, 이를 이용하여 %s 위의 점 %s에서의 접선의 방정식과 그 접선의 x절편을 구하시오." % (cname(c), pt(x1, y1)),
                model="포물선 y^2 = 4px 위의 점 (x_{1}, y_{1})에서의 접선의 방정식은 y_{1}y = 2p(x + x_{1})이다. p = %d, x_{1} = %d, y_{1} = %s%s 대입하면 %sy = %d(x + %d), 즉 %s. y = 0을 대입하면 x절편은 %s."
                      % (p, x1, sg(y1), eul(y1), poly([(y1, "")]), 2 * p, x1, lineq(m, n), sg(-x1)),
                keyPoints=["y₁y = 2p(x + x₁)", linetxt(m, n), "x절편 %s" % num(-x1)],
                rubric=[{"text": "접선의 방정식 y₁y = 2p(x + x₁)을 씀", "points": 2},
                        {"text": "p = %d%s 점의 좌표를 대입하여 접선의 방정식 %s (같은 식이면 인정)" % (p, wa(p), linetxt(m, n)), "points": 2},
                        {"text": "x절편 %s" % num(-x1), "points": 1}], h=55)


def e3(r):
    A, B, m, s = r.choice([c for c in GC.HT_CANDS if c[3].denominator == 1 and c[2] in (1, 2)])
    m, s = int(m), int(s)
    c = ("h", A, B)
    assert meet(c, m, s) == (1, True) and meet(c, m, -s) == (1, True) and A * m * m - B == s * s
    q = r.choice([x for x in range(-9, 10) if abs(x) != s])
    return dict(prompt="쌍곡선 %s에 접하고 직선 %s에 평행한 직선의 방정식을 모두 구하시오. (접선의 공식 또는 판별식을 어떻게 썼는지 설명할 것)" % (hyp(A, B), lineq(m, q)),
                model="평행한 직선은 기울기가 같으므로 접선의 기울기는 %d이다. 쌍곡선 [[x^2/a^2]] − [[y^2/b^2]] = 1에 접하고 기울기가 m인 직선은 y = mx ± √{a^2m^2 − b^2}이므로 "
                      "a^2 = %d, b^2 = %d, m = %d%s 대입하면 √{%d − %d} = %d. 따라서 %s, %s. (y = %s + n을 대입한 이차방정식의 판별식 D = 0에서 n^2 = %d%s 구해도 된다.)"
                      % (m, A, B, m, eul(m), A * m * m, B, s, lineq(m, s), lineq(m, -s), poly([(m, "x")]), s * s, eul(s * s)),
                keyPoints=["기울기 %d" % m, "n^2 = a^2m^2 − b^2 = %d" % (s * s), linetxt(m, s), linetxt(m, -s)],
                rubric=[{"text": "평행하므로 접선의 기울기가 %d임을 씀" % m, "points": 1},
                        {"text": "접선 공식 y = mx ± √(a^2m^2 − b^2) 또는 판별식 D = 0으로 n^2 = %d%s 구함" % (s * s, eul(s * s)), "points": 2},
                        {"text": "두 접선 %s, %s (하나만 쓰면 1점)" % (linetxt(m, s), linetxt(m, -s)), "points": 2}], h=55)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
