#!/usr/bin/env python3
"""기하-09 벡터와 도형의 방정식(g-veceq) — ③ 응용 학교 시험형 20회분 (2층 기하팀, 2026-12-22).
범위(평면벡터): 직선의 벡터방정식(한 점과 방향벡터 · 두 점 · 한 점과 법선벡터), 두 직선이 이루는 각·평행·수직, 원의 벡터방정식(|p − c| = r, (p − a)·(p − b) = 0).
공간의 직선·평면의 방정식은 교육과정 밖이므로 넣지 않는다. 벡터의 성분·내적(g-dot)은 앞 단원이라 쓴다.
벡터는 vec{p}, vec{AB} 로 쓴다. 정답은 Fraction/정확한 무리수(S)로 계산하고 좌표를 대입해 다시 확인(assert)한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_lib import *
META = dict(unit="g-veceq", tag="기하-09", title="벡터와 도형의 방정식", grade="기하·미적분2")

p_, a_, b_, c_, u_, n_ = "vec{p}", "vec{a}", "vec{b}", "vec{c}", "vec{u}", "vec{n}"
PY = [(3, 4), (4, 3), (-3, 4), (3, -4), (-4, 3), (4, -3), (5, 12), (12, 5), (-5, 12), (6, 8), (8, 6), (-6, 8), (8, -6), (-4, -3), (-3, -4)]
DIRS = [(l, m) for l in (1, 2, 3, 4, 5) for m in (-5, -4, -3, -2, 2, 3, 4, 5, 1) if gcd(l, abs(m)) == 1 and (l, m) != (1, 1)]


def V(s):
    return "vec{%s}" % s


def vc(v):
    return "(" + ", ".join(n(x) for x in v) + ")"


def Pn(p):
    return pt(*p).replace("-", "−")


def nzv(r, lo=-5, hi=5, both=False):
    while True:
        v = (r.randint(lo, hi), r.randint(lo, hi))
        if v != (0, 0) and (not both or 0 not in v):
            return v


def frac_part(var, x0, d):
    """(x − x0)/d 표기. d = 1 이면 분수 없이"""
    top = shift(var, x0)
    if d == 1:
        return top
    if d == -1:
        return "−(%s)" % top if x0 != 0 else "−" + top
    return "[[%s/%s]]" % (top, n(d) if d > 0 else "−%d" % -d)


def sym(A, u):
    """대칭형 (x − x1)/l = (y − y1)/m"""
    return "%s = %s" % (frac_part("x", A[0], u[0]), frac_part("y", A[1], u[1]))


def symt(A, u):
    return "(%s)/%s = (%s)/%s" % (shift("x", A[0]), n(u[0]), shift("y", A[1]), n(u[1]))


def par_eq(A, u):
    """(x, y) = (x1, y1) + t(l, m)"""
    return "(x, y) = %s + t%s" % (vc(A), vc(u))


def on_line(A, u, P):
    return (P[0] - A[0]) * u[1] - (P[1] - A[1]) * u[0] == 0


def gen_line(nv, A):
    """법선벡터 nv, 점 A → ax + by + c = 0 의 (a, b, c)"""
    return nv[0], nv[1], -(nv[0] * A[0] + nv[1] * A[1])


def nform(nv, A):
    """a(x − x1) + b(y − y1) 표기 (계수 1·좌표 0 정리)"""
    def t(c, var, x0):
        body = shift(var, x0)
        return (co(abs(c)) + ("(%s)" % body if x0 != 0 else body))
    return "%s%s %s %s" % ("−" if nv[0] < 0 else "", t(nv[0], "x", A[0]), "+" if nv[1] > 0 else "−", t(nv[1], "y", A[1]))


def line_txt(a, b, c):
    return poly([(a, "x"), (b, "y"), (c, "")]) + " = 0"


# ------------------------------------------------------------------ 선택형
def q1(r):
    A = nzv(r, -5, 5); u = r.choice(DIRS); t = r.choice([-3, -2, 2, 3, 4])
    Q = (A[0] + t * u[0], A[1] + t * u[1])
    assert on_line(A, u, Q)
    hide = r.randrange(2)
    ans = Q[hide]
    Qs = "(a, %s)" % n(Q[1]) if hide == 0 else "(%s, a)" % n(Q[0])
    wrongQ = (A[0] + t * u[1], A[1] + t * u[0])
    ch, k = mcn(r, ans, [wrongQ[hide], A[hide] - t * u[hide], ans + 1, ans - 1, ans + 2, t * u[hide]], lo=-200)
    return dict(type="mc", prompt="점 A%s%s 지나고 방향벡터가 %s = %s인 직선이 점 %s%s 지날 때, a의 값은?" % (Pn(A), eul(A[1]), u_, vc(u), Qs, "를" if hide == 1 else eul(Q[1])), choices=ch, answer=k,
                why="직선 위의 점은 %s 꼴이다. %s = %s에서 t = %s이므로 a = %s." % (par_eq(A, u), "y" if hide == 0 else "x", n(Q[1 - hide]), n(t), n(ans)),
                topic="방향벡터와 직선", level="하")


def q2(r):
    while True:
        A = nzv(r, -5, 5); u = r.choice(DIRS); s = r.choice([-2, -1, 1, 2, 3]); m = r.choice([-2, 2, 3, -3, 1])
        B = (A[0] + s * u[0], A[1] + s * u[1])
        d = (m * u[0], m * u[1])
        if max(map(abs, B)) <= 12 and d != (B[0] - A[0], B[1] - A[1]):
            break
    assert on_line(A, d, B)
    hide = r.randrange(2)
    ans = d[hide]
    ds = "(k, %s)" % n(d[1]) if hide == 0 else "(%s, k)" % n(d[0])
    perp = F(-d[1 - hide] * (B[1 - hide] - A[1 - hide]), (B[hide] - A[hide])) if B[hide] != A[hide] else F(ans + 3)
    ch, k = mcn(r, ans, [-ans, perp if perp.denominator == 1 else ans + 4, ans + 1, ans - 1, ans + 2, B[hide] - A[hide]], lo=-200)
    return dict(type="mc", prompt="두 점 A%s, B%s%s 지나는 직선의 방향벡터가 %s일 때, 실수 k의 값은?" % (Pn(A), Pn(B), eul(B[1]), ds), choices=ch, answer=k,
                why="%s = %s이고 방향벡터는 이것과 평행하므로 %s = %s × %s. k = %s." % (V("AB"), vc((B[0] - A[0], B[1] - A[1])), ds, n(F(m, s)), vc((B[0] - A[0], B[1] - A[1])), n(ans)),
                topic="두 점을 지나는 직선", level="하")


def q3(r):
    while True:
        A = nzv(r, -5, 5); nv = nzv(r, -5, 5, True)
        a, b, c = gen_line(nv, A)
        if gcd(abs(nv[0]), abs(nv[1])) == 1 and c != 0 and nv[0] > 0:
            break
    assert a * A[0] + b * A[1] + c == 0
    ch, k = mcn(r, c, [-c, nv[0] * A[1] + nv[1] * A[0], -(nv[0] * A[1] + nv[1] * A[0]), c + 1, c - 1, c + 2], lo=-200)
    return dict(type="mc", prompt="점 A%s%s 지나고 법선벡터가 %s = %s인 직선의 방정식이 %s + c = 0일 때, 상수 c의 값은?" % (Pn(A), eul(A[1]), n_, vc(nv), poly([(a, "x"), (b, "y")])), choices=ch, answer=k,
                why="직선 위의 점 P(x, y)에 대하여 %s · %s = 0이므로 %s = 0. 정리하면 %s." % (n_, V("AP"), nform(nv, A), line_txt(a, b, c)),
                topic="법선벡터와 직선", level="하")


def two_dirs(r, perp):
    """방향벡터 u, v — perp 이면 수직, 아니면 평행. v의 한 성분을 k로 숨긴다"""
    while True:
        u = r.choice(DIRS); m = r.choice([-3, -2, 2, 3, -1])
        v = (-m * u[1], m * u[0]) if perp else (m * u[0], m * u[1])
        if max(map(abs, v)) <= 12 and abs(v[0]) != 1 and abs(v[1]) != 1:
            return u, v


def q4(r):
    u, v = two_dirs(r, False)
    A, B = nzv(r, -5, 5), nzv(r, -5, 5)
    hide = r.randrange(2)
    ans = v[hide]
    assert u[0] * v[1] - u[1] * v[0] == 0
    vk = ("k", n(v[1])) if hide == 0 else (n(v[0]), "k")
    l2 = "[[%s/%s]] = [[%s/%s]]" % (shift("x", B[0]), vk[0], shift("y", B[1]), vk[1])
    pk = F(-u[1 - hide] * v[1 - hide], u[hide])
    ch, k = mcn(r, ans, [-ans, pk if pk.denominator == 1 else ans + 3, ans + 1, ans - 1, ans + 2, u[hide]], lo=-200)
    return dict(type="mc", prompt="두 직선 %s, %s%s 서로 평행할 때, 상수 k의 값은?" % (sym(A, u), l2, "가" if hide == 1 else ga(v[1])), choices=ch, answer=k,
                why="두 직선의 방향벡터가 각각 %s, (%s, %s)이고 서로 평행하므로 성분의 비가 같다. k = %s." % (vc(u), vk[0], vk[1], n(ans)), topic="두 직선의 평행", level="중")


def q5(r):
    u, v = two_dirs(r, True)
    A, B = nzv(r, -5, 5), nzv(r, -5, 5)
    hide = r.randrange(2)
    ans = v[hide]
    assert dot(u, v) == 0
    vk = ("k", n(v[1])) if hide == 0 else (n(v[0]), "k")
    l2 = "[[%s/%s]] = [[%s/%s]]" % (shift("x", B[0]), vk[0], shift("y", B[1]), vk[1])
    pk = F(u[hide] * v[1 - hide], u[1 - hide])
    ch, k = mcn(r, ans, [-ans, pk if pk.denominator == 1 else ans + 3, ans + 1, ans - 1, ans + 2, u[hide]], lo=-200)
    return dict(type="mc", prompt="두 직선 %s, %s%s 서로 수직일 때, 상수 k의 값은?" % (sym(A, u), l2, "가" if hide == 1 else ga(v[1])), choices=ch, answer=k,
                why="두 직선의 방향벡터가 각각 %s, (%s, %s)이고 내적이 0이므로 %s = 0. k = %s."
                    % (vc(u), vk[0], vk[1], poly([(u[hide], "k"), (u[1 - hide] * v[1 - hide], "")]), n(ans)), topic="두 직선의 수직", level="중")


def q6(r):
    while True:
        u, v = r.sample(PY, 2)
        lu, lv = isqrt(int(dot(u, u))), isqrt(int(dot(v, v)))
        cs = F(abs(int(dot(u, v))), lu * lv)
        g1, g2 = gcd(abs(u[0]), abs(u[1])), gcd(abs(v[0]), abs(v[1]))
        if 0 < cs < 1 and g1 == 1 and g2 == 1:
            break
    A, B = nzv(r, -5, 5), nzv(r, -5, 5)
    th = abs(math.atan2(u[1], u[0]) - math.atan2(v[1], v[0])) % math.pi
    th = min(th, math.pi - th)
    assert abs(math.cos(th) - float(cs)) < 1e-9
    ch, k = mc(r, cs, [F(abs(u[0] * v[1] - u[1] * v[0]), lu * lv), F(abs(int(dot(u, v))), lu * lu) if abs(int(dot(u, v))) < lu * lu else F(1, 2), F(3, 5), F(4, 5), F(5, 13), F(12, 13), F(7, 25), F(24, 25), F(16, 65), F(33, 65), F(56, 65), F(63, 65)], lo=0, hi=F(99, 100))
    return dict(type="mc", prompt="두 직선 %s, %s%s 이루는 예각의 크기를 θ라 할 때, cos θ의 값은?" % (sym(A, u), sym(B, v), ga(v[1])), choices=ch, answer=k,
                why="방향벡터는 %s = %s, %s = %s. cos θ = |%s · %s| ÷ (|%s||%s|) = %d ÷ (%d × %d) = %s."
                    % (V("u₁"), vc(u), V("u₂"), vc(v), V("u₁"), V("u₂"), V("u₁"), V("u₂"), abs(int(dot(u, v))), lu, lv, n(cs)), topic="두 직선이 이루는 각", level="중")


def q7(r):
    while True:
        C = nzv(r, -5, 5); rad = r.randint(2, 7)
        if 0 not in C:
            break
    D = C[0] ** 2 + C[1] ** 2 - rad * rad
    ask = r.choice(["area", "coef"])
    for t in (0.4, 2.2, 4.1):
        x, y = C[0] + rad * math.cos(t), C[1] + rad * math.sin(t)
        assert abs(x * x + y * y - 2 * C[0] * x - 2 * C[1] * y + D) < 1e-9
    head = "점 C%s의 위치벡터를 %s, 점 P의 위치벡터를 %s라 하자. |%s − %s| = %d를 만족시키는 점 P가 나타내는 도형" % (Pn(C), c_, p_, p_, c_, rad)
    head = head.replace("= %d를" % rad, "= %d%s" % (rad, eul(rad)))
    if ask == "area":
        ans = rad * rad
        ch, k = mcn(r, ans, [rad, 2 * rad, 4 * rad * rad, ans + 1, C[0] ** 2 + C[1] ** 2, ans - 1], lo=0)
        return dict(type="mc", prompt=head + "의 넓이가 kπ일 때, k의 값은?", choices=ch, answer=k,
                    why="|%s| = %d이므로 점 P는 중심이 C이고 반지름의 길이가 %d인 원 위에 있다. 넓이 %dπ." % (V("CP"), rad, rad, ans), topic="원의 벡터방정식", level="중")
    ans = -2 * C[0] - 2 * C[1] + D
    ch, k = mcn(r, ans, [2 * C[0] + 2 * C[1] + D, -2 * C[0] - 2 * C[1] - D, -C[0] - C[1] + D, ans + 2, ans - 2, D], lo=-300)
    return dict(type="mc", prompt=head + "의 방정식이 x^2 + y^2 + ax + by + c = 0일 때, a + b + c의 값은? (단, a, b, c는 상수이다.)", choices=ch, answer=k,
                why="중심 %s, 반지름 %d인 원이므로 %s + %s = %d. 전개하면 %s = 0. a + b + c = %s."
                    % (vc(C), rad, sqr("x", C[0]), sqr("y", C[1]), rad * rad, poly([(1, "x^2"), (1, "y^2"), (-2 * C[0], "x"), (-2 * C[1], "y"), (D, "")]), n(ans)), topic="원의 벡터방정식", level="중")


def q8(r):
    while True:
        A, B = nzv(r, -6, 6), nzv(r, -6, 6)
        d2 = (A[0] - B[0]) ** 2 + (A[1] - B[1]) ** 2
        if d2 >= 4 and A != B and d2 % 2 == 0 and 0 not in (A[0] - B[0], A[1] - B[1]):
            break
    ans = F(d2, 4)
    M = (F(A[0] + B[0], 2), F(A[1] + B[1], 2))
    # 검산: 원 위의 점 P = M + r(cos, sin) 에서 (P − A)·(P − B) = 0
    rr = math.sqrt(ans)
    for t in (0.5, 1.9, 3.3):
        x, y = float(M[0]) + rr * math.cos(t), float(M[1]) + rr * math.sin(t)
        assert abs((x - A[0]) * (x - B[0]) + (y - A[1]) * (y - B[1])) < 1e-9
    ans = int(ans) if ans.denominator == 1 else ans
    ch, k = mcn(r, ans, [F(d2), F(d2, 2), F(d2, 4) + 1, F(d2, 8), F(d2, 4) - 1 if d2 > 4 else F(d2) + 1, F(isqrt(d2)) if isqrt(d2) ** 2 == d2 else F(d2, 4) + 2], lo=0)
    return dict(type="mc", prompt="두 점 A%s, B%s의 위치벡터를 각각 %s, %s라 하자. 위치벡터가 %s인 점 P가 (%s − %s) · (%s − %s) = 0을 만족시킬 때, 점 P가 나타내는 도형의 넓이는 kπ이다. k의 값은?"
                % (Pn(A), Pn(B), a_, b_, p_, p_, a_, p_, b_), choices=ch, answer=k,
                why="%s ⊥ %s이므로 점 P는 선분 AB를 지름으로 하는 원 위에 있다. AB^2 = %d이므로 반지름의 길이의 제곱은 %s. k = %s." % (V("AP"), V("BP"), d2, n(F(d2, 4)), n(F(d2, 4))),
                topic="지름의 양 끝이 주어진 원", level="중")


def q9(r):
    while True:
        A = nzv(r, -5, 5); u = r.choice(DIRS); t = r.choice([-3, -2, -1, 1, 2, 3])
        X = (A[0] + t * u[0], A[1] + t * u[1])                  # 교점
        nv = nzv(r, -3, 3, True)
        a, b, c = gen_line(nv, X)
        if dot(nv, u) != 0 and gcd(abs(a), abs(b)) == 1 and a > 0 and max(map(abs, X)) <= 12 and c != 0:
            break
    den = a * u[0] + b * u[1]
    tt = F(-(a * A[0] + b * A[1] + c), den)
    assert tt == t and a * X[0] + b * X[1] + c == 0
    ans = X[0] + X[1]
    ch, k = mcn(r, ans, [X[0] - X[1], A[0] + A[1], ans + 1, ans - 1, ans + 2, t, -ans if ans else 6], lo=-200)
    return dict(type="mc", prompt="직선 %s%s 직선 %s의 교점의 좌표를 (p, q)라 할 때, p + q의 값은?" % (par_eq(A, u), wa(u[1]), line_txt(a, b, c)), choices=ch, answer=k,
                why="x = %s, y = %s를 대입하면 %s = 0, t = %s. 교점 %s이므로 p + q = %s."
                    % (poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")]), poly([(den, "t"), (a * A[0] + b * A[1] + c, "")]), n(t), vc(X), n(ans)),
                topic="직선의 벡터방정식과 교점", level="중상")


def q10(r):
    while True:
        A = nzv(r, -5, 5); d = nzv(r, -3, 3, True)
        B = (A[0] + 2 * d[0], A[1] + 2 * d[1])                  # 중점 M = A + d
        M = (A[0] + d[0], A[1] + d[1])
        s = r.choice([-2, -1, 1, 2, 3])
        Q = (M[0] - s * d[1], M[1] + s * d[0])                  # 수직이등분선 위의 점
        if max(map(abs, B + Q)) <= 12:
            break
    assert (Q[0] - A[0]) ** 2 + (Q[1] - A[1]) ** 2 == (Q[0] - B[0]) ** 2 + (Q[1] - B[1]) ** 2
    hide = r.randrange(2)
    ans = Q[hide]
    Qs = "(k, %s)" % n(Q[1]) if hide == 0 else "(%s, k)" % n(Q[0])
    wrong_on_AB = F((Q[1 - hide] - A[1 - hide]) * d[hide], d[1 - hide]) + A[hide]
    ch, k = mcn(r, ans, [wrong_on_AB if wrong_on_AB.denominator == 1 else ans + 3, M[hide], -ans if ans else 5, ans + 1, ans - 1, ans + 2], lo=-200)
    a, b, c = gen_line(d, M)
    return dict(type="mc", prompt="두 점 A%s, B%s의 위치벡터를 각각 %s, %s라 하자. |%s − %s| = |%s − %s|를 만족시키는 %s를 위치벡터로 하는 점 P가 나타내는 도형이 점 %s%s 지날 때, k의 값은?"
                % (Pn(A), Pn(B), a_, b_, p_, a_, p_, b_, p_, Qs, "를" if hide == 1 else eul(Q[1])), choices=ch, answer=k,
                why="AP = BP이므로 점 P가 나타내는 도형은 선분 AB의 수직이등분선이다. 선분 AB의 중점은 %s이고 법선벡터는 %s = %s이므로 %s. 점을 대입하면 k = %s."
                    % (vc(M), V("AB"), vc((2 * d[0], 2 * d[1])), line_txt(a, b, c), n(ans)), topic="벡터방정식이 나타내는 도형", level="중상")


def q11(r):
    while True:
        u = r.choice(DIRS); H = nzv(r, -4, 4); w = r.choice([-3, -2, -1, 1, 2, 3]); t0 = r.choice([-2, -1, 1, 2])
        A = (H[0] - t0 * u[0], H[1] - t0 * u[1])                # 직선이 지나는 점
        Q = (H[0] - w * u[1], H[1] + w * u[0])
        if max(map(abs, A + Q)) <= 12:
            break
    assert on_line(A, u, H) and dot((H[0] - Q[0], H[1] - Q[1]), u) == 0
    ans = H[0] + H[1]
    ch, k = mcn(r, ans, [Q[0] + Q[1], A[0] + A[1], H[0] - H[1], ans + 1, ans - 1, ans + 2], lo=-200)
    return dict(type="mc", prompt="점 Q%s에서 직선 %s에 내린 수선의 발의 좌표를 (p, q)라 할 때, p + q의 값은?" % (Pn(Q), par_eq(A, u)), choices=ch, answer=k,
                why="수선의 발을 H(%s, %s)라 하면 %s = (%s, %s)는 방향벡터 %s에 수직이므로 내적이 0. %s = 0에서 t = %s, H%s."
                    % (poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")]), V("QH"), poly([(A[0] - Q[0], ""), (u[0], "t")]), poly([(A[1] - Q[1], ""), (u[1], "t")]), vc(u),
                       poly([(int(dot(u, u)), "t"), (int(dot((A[0] - Q[0], A[1] - Q[1]), u)), "")]), n(t0), vc(H)), topic="수선의 발", level="상")


def q12(r):
    while True:
        M = nzv(r, -4, 4); d = r.choice(PY); e = r.choice(PY)
        g = gcd(abs(d[0]), abs(d[1]))
        A, B = (M[0] + d[0], M[1] + d[1]), (M[0] - d[0], M[1] - d[1])
        Q = (M[0] + e[0], M[1] + e[1])
        rad, L = isqrt(int(dot(d, d))), isqrt(int(dot(e, e)))
        if L != rad and max(map(abs, A + B + Q)) <= 16 and rad <= 5:
            break
    ask = r.choice(["max", "min"])
    ans = L + rad if ask == "max" else abs(L - rad)
    vals = [math.hypot(M[0] + rad * math.cos(t) - Q[0], M[1] + rad * math.sin(t) - Q[1]) for t in [i * math.pi / 3600 for i in range(7200)]]
    assert abs((max(vals) if ask == "max" else min(vals)) - ans) < 1e-4
    ch, k = mcn(r, ans, [L, L + 2 * rad, abs(L - rad) if ask == "max" else L + rad, rad, ans + 1, ans - 1 if ans > 1 else ans + 3], lo=0)
    return dict(type="mc", prompt="두 점 A%s, B%s의 위치벡터를 각각 %s, %s라 하자. (%s − %s) · (%s − %s) = 0을 만족시키는 %s를 위치벡터로 하는 점 P와 점 Q%s 사이의 거리의 %s은?"
                % (Pn(A), Pn(B), a_, b_, p_, a_, p_, b_, p_, Pn(Q), "최댓값" if ask == "max" else "최솟값"), choices=ch, answer=k,
                why="점 P는 선분 AB를 지름으로 하는 원 위에 있다. 중심 M%s, 반지름 %d, QM = %d이므로 %s은 %d %s %d = %d." % (vc(M), rad, L, "최댓값" if ask == "max" else "최솟값", max(L, rad), "+" if ask == "max" else "−", min(L, rad), ans)
                    if ask == "max" else
                    "점 P는 선분 AB를 지름으로 하는 원 위에 있다. 중심 M%s, 반지름 %d, QM = %d이므로 최솟값은 |%d − %d| = %d." % (vc(M), rad, L, L, rad, ans),
                topic="원의 벡터방정식과 거리", level="상")


# ------------------------------------------------------------------ 서답형·서술형
def s13(r):
    while True:
        u = r.choice(DIRS); A = nzv(r, -5, 5); B = nzv(r, -5, 5)
        xi = F(u[0] * A[0] + u[1] * A[1], u[0])                 # 수직인 직선 u·(P − A) = 0 의 x절편
        if xi.denominator == 1 and xi != 0 and A[1] != 0 and abs(u[1]) != 1:
            break
    assert dot(u, (xi - A[0], 0 - A[1])) == 0
    return dict(type="short", prompt="점 A%s%s 지나고 직선 %s에 수직인 직선의 x절편을 구하시오." % (Pn(A), eul(A[1]), sym(B, u)), answer=n(xi), accept=acc(xi),
                why="주어진 직선의 방향벡터가 %s이고, 이것이 구하는 직선의 법선벡터이므로 %s = 0. y = 0을 대입하면 x = %s."
                    % (vc(u), nform(u, A), n(xi)), topic="법선벡터와 직선", level="중상")


def s14(r):
    while True:
        A = nzv(r, -5, 5); u = r.choice([d for d in DIRS if abs(d[1]) != 1 and d[0] != 1]); s = r.choice([-2, -1, 1, 2]); t = r.choice([-3, 3, 2, -2, 4])
        B = (A[0] + s * u[0], A[1] + s * u[1]); Q = (A[0] + t * u[0], A[1] + t * u[1])
        if max(map(abs, B + Q)) <= 14 and t != s and 0 not in A:
            break
    AB = (B[0] - A[0], B[1] - A[1])
    assert on_line(A, AB, Q)
    eqt = "(%s)/%s = (%s)/%s" % (shift("x", A[0]), n(AB[0]), shift("y", A[1]), n(AB[1]))
    eq = "[[%s/%s]] = [[%s/%s]]" % (shift("x", A[0]), n(AB[0]), shift("y", A[1]), n(AB[1]))
    return dict(type="essay", prompt="두 점 A%s, B%s%s 지나는 직선의 방정식을 방향벡터를 이용하여 구하고, 이 직선이 점 (k, %s)%s 지날 때 k의 값을 구하시오. (풀이 과정을 쓰시오.)" % (Pn(A), Pn(B), eul(B[1]), n(Q[1]), eul(Q[1])),
                answer="%s (같은 직선이면 정답), k = %s" % (eqt, n(Q[0])), h=48,
                model="방향벡터는 %s = %s이므로 직선의 방정식은 %s. 점의 y좌표 %s%s 대입하면 [[%s/%s]] = %s이므로 k = %s."
                      % (V("AB"), vc(AB), eq, n(Q[1]), eul(Q[1]), shift("k", A[0]), n(AB[0]), n(F(Q[1] - A[1], AB[1])), n(Q[0])),
                keyPoints=["방향벡터 %s" % vc(AB), eqt, "k = %s" % n(Q[0])],
                rubric=[{"text": "방향벡터 %s = %s (또는 이것의 실수배)" % (V("AB"), vc(AB)), "points": 2},
                        {"text": "직선의 방정식 %s (같은 직선을 나타내는 식이면 인정)" % eqt, "points": 3},
                        {"text": "k = %s" % n(Q[0]), "points": 3}],
                topic="두 점을 지나는 직선의 방정식", level="중상")


def s15(r):
    while True:
        M = r.choice([p for p in PY if abs(p[0]) <= 8]); d = r.choice([p for p in PY if abs(p[0]) <= 4])
        A, B = (M[0] + d[0], M[1] + d[1]), (M[0] - d[0], M[1] - d[1])
        L, rad = isqrt(int(dot(M, M))), 5
        if L != rad and max(map(abs, A + B)) <= 13:
            break
    Mx, mn = L + rad, abs(L - rad)
    vals = [math.hypot(M[0] + rad * math.cos(t), M[1] + rad * math.sin(t)) for t in [i * math.pi / 3600 for i in range(7200)]]
    assert abs(max(vals) - Mx) < 1e-4 and abs(min(vals) - mn) < 1e-4
    for t in (0.5, 1.9, 3.3):
        x, y = M[0] + rad * math.cos(t), M[1] + rad * math.sin(t)
        assert abs((x - A[0]) * (x - B[0]) + (y - A[1]) * (y - B[1])) < 1e-9
    eqt = "%s + %s = %d" % (sqr("x", M[0]), sqr("y", M[1]), rad * rad)
    prompt = ("두 점 A%s, B%s의 위치벡터를 각각 %s, %s라 하고, 위치벡터가 %s인 점 P가 (%s − %s) · (%s − %s) = 0을 만족시킨다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 점 P가 나타내는 도형의 방정식을 구하시오.\n(2) |%s|의 최댓값과 최솟값을 구하시오." % (Pn(A), Pn(B), a_, b_, p_, p_, a_, p_, b_, p_))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) 최댓값 %d, 최솟값 %d" % (eqt, Mx, mn), h=60,
                model="(1) %s · %s = 0이므로 AP ⊥ BP(또는 P가 A, B와 일치)이고, 점 P는 선분 AB를 지름으로 하는 원 위에 있다. 중심은 AB의 중점 %s, 반지름은 ½AB = %d이므로 %s. "
                      "(2) |%s|는 원점 O와 P 사이의 거리이다. 원점과 중심 사이의 거리가 %d이므로 최댓값 %d + %d = %d, 최솟값 |%d − %d| = %d."
                      % (V("AP"), V("BP"), vc(M), rad, eqt, p_, L, L, rad, Mx, L, rad, mn),
                keyPoints=["AB를 지름으로 하는 원", "중심 %s, 반지름 %d" % (vc(M), rad), eqt, "최댓값 %d, 최솟값 %d" % (Mx, mn)],
                rubric=[{"text": "점 P가 선분 AB를 지름으로 하는 원 위에 있음을 설명(또는 성분으로 전개)", "points": 3},
                        {"text": "(1) 원의 방정식 %s" % eqt, "points": 3},
                        {"text": "(2) 원점과 중심 사이의 거리 %d" % L, "points": 2},
                        {"text": "(2) 최댓값 %d, 최솟값 %d" % (Mx, mn), "points": 2}],
                topic="원의 벡터방정식", level="상")


def s16(r):
    while True:
        u = r.choice([d for d in DIRS if d[0] <= 3 and abs(d[1]) <= 3]); H = nzv(r, -4, 4); w = r.choice([-3, -2, -1, 1, 2, 3]); t0 = r.choice([-2, -1, 1, 2, 3])
        A = (H[0] - t0 * u[0], H[1] - t0 * u[1])
        Q = (H[0] - w * u[1], H[1] + w * u[0]); Q2 = (2 * H[0] - Q[0], 2 * H[1] - Q[1])
        if max(map(abs, A + Q + Q2)) <= 12:
            break
    assert on_line(A, u, H) and dot((H[0] - Q[0], H[1] - Q[1]), u) == 0
    dist = S(abs(w)) * S.sqrt(int(dot(u, u)))
    assert dist.sq() == (H[0] - Q[0]) ** 2 + (H[1] - Q[1]) ** 2
    assert (Q2[0] - A[0]) ** 2 + (Q2[1] - A[1]) ** 2 == (Q[0] - A[0]) ** 2 + (Q[1] - A[1]) ** 2       # 대칭점은 직선 위의 점에서 같은 거리
    prompt = ("점 A%s%s 지나고 방향벡터가 %s = %s인 직선 l과 점 Q%s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 점 Q에서 직선 l에 내린 수선의 발 H의 좌표를 구하시오.\n(2) 점 Q와 직선 l 사이의 거리와, 점 Q를 직선 l에 대하여 대칭이동한 점의 좌표를 구하시오." % (Pn(A), eul(A[1]), u_, vc(u), Pn(Q)))
    return dict(type="essay", prompt=prompt, answer="(1) H%s (2) 거리 %s, 대칭점 %s" % (vc(H), dist.txt(), vc(Q2)), h=72,
                model="(1) 직선 l 위의 점을 H(%s, %s)라 하면 %s = (%s, %s). %s ⊥ %s이므로 %s · %s = 0, 즉 %s = 0에서 t = %s. 따라서 H%s. "
                      "(2) 거리는 |%s| = √(%s^2 + %s^2) = %s. 대칭점을 Q′이라 하면 H가 선분 QQ′의 중점이므로 Q′ = 2H − Q = %s."
                      % (poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")]), V("QH"), poly([(A[0] - Q[0], ""), (u[0], "t")]), poly([(A[1] - Q[1], ""), (u[1], "t")]),
                         V("QH"), u_, V("QH"), u_, poly([(int(dot(u, u)), "t"), (int(dot((A[0] - Q[0], A[1] - Q[1]), u)), "")]), n(t0), vc(H),
                         V("QH"), par(H[0] - Q[0]), par(H[1] - Q[1]), dist.txt(), vc(Q2)),
                keyPoints=["H(%s, %s)" % (poly([(A[0], ""), (u[0], "t")]), poly([(A[1], ""), (u[1], "t")])), "QH · u = 0", "H%s" % vc(H), "거리 %s" % dist.txt(), "대칭점 %s" % vc(Q2)],
                rubric=[{"text": "직선 l 위의 점을 매개변수 t로 나타냄", "points": 2},
                        {"text": "%s · %s = 0의 식을 세워 t = %s" % (V("QH"), u_, n(t0)), "points": 4},
                        {"text": "(1) H%s" % vc(H), "points": 2},
                        {"text": "(2) 점 Q와 직선 l 사이의 거리 %s" % dist.txt(), "points": 3},
                        {"text": "(2) 대칭점 %s" % vc(Q2), "points": 3}],
                topic="수선의 발과 대칭점", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
