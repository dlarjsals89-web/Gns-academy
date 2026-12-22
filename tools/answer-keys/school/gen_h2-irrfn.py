#!/usr/bin/env python3
"""공수2-09 「무리함수」(h2-irrfn, 3차 — 새 단원) ③ 응용·심화 학교 시험형 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분
(2층 문제 검수팀 공통2-함수팀, 2026-12-23).
범위: 무리식의 계산(실수 조건·분모의 유리화), 무리함수의 그래프·정의역·치역·평행이동·대칭이동·최대·최소, 무리함수의 그래프와 직선의 위치 관계, 역함수.
앞 단원(유리함수·함수·도형의 이동) 지식은 쓰되 유리함수 자체를 묻는 문항은 넣지 않는다.
옛 gen_h2-ratfn.py 의 무리함수 문항(q3·q6·q8·q11·s13·s15)을 그대로 옮기고 나머지를 새로 만들었다.
모든 정답은 코드로 계산하고, 대입·전수 조사(교점 개수 직접 세기, 사분면 부호표)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2fn_lib import *

META = dict(unit="h2-irrfn", tag="공수2-09", title="무리함수", grade="공통수학2")


# ------------------------------------------------------------------ 옛 생성기에서 옮긴 문항
def q3(r):
    while True:
        a = r.choice([1, 2, 3, 4]); p = r.randint(-3, 3); q = r.randint(-3, 3)
        m = r.choice([1, 2, 3, 4, 6])
        if (m * m) % a == 0:
            break
    k = p + m * m // a
    v = q + m
    b, c = -a * p, q
    f = lambda x: math.isqrt(a * x + b) + c
    assert a * k + b == m * m and f(k) == v
    ans = a + b + c
    ch, an = mc(r, ans, [a - b + c, a + b - c, -a * p - q + a, a * p + q + a, ans + 1, ans - 2])
    return dict(type="mc", prompt="무리함수 y = √{ax + b} + c의 정의역이 {x | x ≥ %s}, 치역이 {y | y ≥ %s}이고, 그래프가 점 (%s, %s)를 지날 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (num(p), num(q), num(k), num(v)),
                choices=ch, answer=an, why="c = %d, ax + b ≥ 0에서 −[[b/a]] = %d. 점 대입: √{a(%s)} = %d에서 a = %d, b = %d." % (c, p, num(k - p), m, a, b),
                topic="무리함수의 정의역과 치역", level="하")



def q6(r):
    while True:
        m = r.randint(-3, 3); n = r.randint(-3, 3)
        a = r.choice([1, 2, 3, 4, 5, 6, 8, 9])
        u = m + r.randint(1, 5)
        if (a * (u - m)) != math.isqrt(a * (u - m)) ** 2:
            continue
        v = math.isqrt(a * (u - m)) + n
        if m != 0 and n != 0:
            break
    # √{a(x−m)} + n 이 (u, v) 지남 → a = (v−n)^2/(u−m)
    assert F((v - n) ** 2, u - m) == a
    wrong = [F((v + n) ** 2, u - m), F((v - n) ** 2, u + m) if u + m != 0 else a + 2, F(v - n, u - m), F((v - n) ** 2, u) if u != 0 else a + 3, a + 1, a * 2]
    wrong = [int(w) if F(w).denominator == 1 else F(w) for w in wrong]
    ch, an = mc(r, a, wrong, lo=0)
    return dict(type="mc", prompt="무리함수 y = √{ax}의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 점 (%s, %s)를 지날 때, 상수 a의 값은?" % (num(m), num(n), num(u), num(v)),
                choices=ch, answer=an, why="y = √{a(x %s %d)} %s %d에 (%s, %s)를 대입하면 √{%sa} = %d, a = %d." % ("−" if m >= 0 else "+", abs(m), "+" if n >= 0 else "−", abs(n), num(u), num(v), "" if u - m == 1 else u - m, v - n, a),
                topic="무리함수의 평행이동", level="중")



def q8(r):
    p = r.choice([x for x in range(-5, 6) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
    # f(x) = √{x − p} + q (x ≥ p) 의 역함수 y = (x − q)^2 + p (x ≥ q) = x^2 + αx + β
    al, be, ga = -2 * q, q * q + p, q
    for t in range(0, 6):
        y = t + q
        xx = p + t * t
        assert y ** 2 + al * y + be == xx and y >= ga
    ans = al + be + ga
    ch, an = mc(r, ans, [2 * q + q * q + p + q, -2 * q + q * q - p + q, -2 * q + q * q + p + p, ans + 1, ans - 2, al + be])
    return dict(type="mc", prompt="함수 y = √{%s} %s의 역함수가 y = x^2 + ax + b (x ≥ c)일 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (xp(p), ("+ %d" % q) if q > 0 else "%s %d" % (M, -q)),
                choices=ch, answer=an, why="y = √{%s} %s에서 x = (y %s %d)^2 %s %d, 치역 y ≥ %s. 역함수 y = %s (x ≥ %s). a = %d, b = %d, c = %d." % (
                    xp(p), ("+ %d" % q) if q > 0 else "%s %d" % (M, -q), "−" if q > 0 else "+", abs(q), "+" if p > 0 else "−", abs(p), num(q), pf([(1, "x^2"), (al, "x"), (be, "")]), num(q), al, be, ga),
                topic="무리함수의 역함수", level="중")



def q11(r):
    while True:
        a = r.choice([1, 2, 4, 8]); p = r.randint(-3, 3)
        if a // 4 - 2 * p != 0 or True:
            break
    al, be = F(-p), F(a, 4) - p
    ans = al + be
    # 검산: k 를 여러 값으로 바꿔 가며 √{a(x−p)} = x + k 의 실근 개수를 직접 센다(t = √{a(x−p)} ≥ 0 의 이차방정식)
    def cnt(k):
        D = a * a - 4 * a * (p + k)
        if D < 0:
            return 0
        sd = math.sqrt(float(D))
        ts = {round((a - sd) / 2, 12), round((a + sd) / 2, 12)}
        return sum(1 for t in ts if t >= -1e-12)
    for i in range(-200, 200):
        k = F(i, 16)
        assert (cnt(k) == 2) == (al <= k < be), (a, p, k)
    # 그래프 직접 점검: 몇 개의 k 에서 x 격자 부호 변화로 교점 개수 확인
    for k in (al + F(1, 32), be - F(1, 64), be + F(1, 8), al - F(1, 4)):
        h = lambda x: math.sqrt(a * (x - p)) - (x + float(k))
        xs = [p + i / 4000 for i in range(0, 4000 * (a + 6))]
        sg = [h(x) > 0 for x in xs]
        ch_ = sum(1 for i in range(len(sg) - 1) if sg[i] != sg[i + 1]) + (1 if abs(h(p)) < 1e-12 else 0)
        assert (ch_ == 2) == (al <= k < be), (a, p, k, ch_)
    ch, an = mc(r, ans, [be, be - al, ans + F(1, 4), ans - F(1, 4), F(a, 4), -ans])
    return dict(type="mc", prompt="무리함수 y = √{%s}의 그래프와 직선 y = x + k가 서로 다른 두 점에서 만나도록 하는 실수 k의 값의 범위가 α ≤ k < β일 때, α + β의 값은?" % pf([(a, "x"), (-a * p, "")]),
                choices=ch, answer=an, why="직선이 시작점 (%s, 0)을 지날 때 k = %s, 접할 때 k = %s. α = %s, β = %s." % (num(p), num(al), num(be), num(al), num(be)),
                topic="무리함수의 그래프와 직선의 위치 관계 · 모의고사 변형", level="상")



def s13(r):
    s0 = r.choice([1, 1, 4, 9])
    m = r.choice([x for x in range(3, 12) if x * x > s0 + 3])
    n = m * m - 1
    tot = sum(1 / (math.sqrt(x) + math.sqrt(x + 1)) for x in range(s0, n + 1))
    ans = m - isqrt(s0)
    assert abs(tot - ans) < 1e-9
    return dict(type="short", prompt="자연수 x에 대하여 f(x)는 √{x} + √{x + 1}의 역수이다. f(%d) + f(%d) + f(%d) + ⋯ + f(%d)의 값을 구하시오." % (s0, s0 + 1, s0 + 2, n),
                answer=str(ans), accept=[str(ans)], why="분모를 유리화하면 f(x) = √{x + 1} − √{x}이므로 합은 √{%d} − √{%d} = %d." % (n + 1, s0, ans),
                topic="무리식의 계산(분모의 유리화)", level="중")



def s15(r):
    n = r.randint(1, 6); p = r.choice([x for x in range(-4, 5) if x != 0])
    f = lambda x: math.sqrt(n * (x - p)) + p
    fi_expr = "[[1/%d]](x %s %d)^2 %s %d" % (n, "−" if p > 0 else "+", abs(p), "+" if p > 0 else "−", abs(p)) if n > 1 else "(x %s %d)^2 %s %d" % ("−" if p > 0 else "+", abs(p), "+" if p > 0 else "−", abs(p))
    fi = lambda y: F((y - p) ** 2, n) + p
    for t in range(0, 6):
        y = F(t) + p
        assert abs(f(float(fi(y))) - float(y)) < 1e-9
    # 교점: x = p, p + n
    P1, P2 = (p, p), (p + n, p + n)
    assert abs(f(P2[0]) - P2[1]) < 1e-12 and abs(f(P1[0]) - P1[1]) < 1e-12
    sx = sum(1 for i in range(0, 4000 * (n + 3)) if abs(f(p + i / 4000) - (p + i / 4000)) < 1e-9)
    assert sx == 2
    dist = "%d√{2}" % n if n > 1 else "√{2}"
    root = pf([(n, "x"), (-n * p, "")])
    prompt = ("함수 f(x) = √{%s} %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 역함수 f^(−1)(x)를 구하시오. (정의역도 함께 쓰시오.)\n(2) 두 함수 y = f(x), y = f^(−1)(x)의 그래프의 두 교점 사이의 거리를 구하시오.") % (root, ("+ %d" % p) if p > 0 else "%s %d" % (M, -p))
    model = ("(1) f의 치역은 {y | y ≥ %s}. y = √{%s} %s에서 (y %s %d)^2 = %s, x = %s. x와 y를 바꾸면 f^(−1)(x) = %s (x ≥ %s). "
             "(2) f는 증가함수이므로 교점은 직선 y = x 위에 있다. √{%s} = x %s %d에서 %s = t (t ≥ 0)로 놓으면 %st = t^2, t = 0 또는 %d. 교점 (%s, %s), (%s, %s), 거리 %s.") % (
        num(p), root, ("+ %d" % p) if p > 0 else "%s %d" % (M, -p), "−" if p > 0 else "+", abs(p), root, fi_expr.replace("x", "y"), fi_expr, num(p),
        root, "−" if p > 0 else "+", abs(p), xp(p), "" if n == 1 else n, n, num(p), num(p), num(p + n), num(p + n), dist)
    return dict(type="essay", prompt=prompt, answer="(1) f^(−1)(x) = %s (x ≥ %s) (2) %s" % (fi_expr, num(p), dist), h=58, model=model,
                keyPoints=["(1) %s" % fi_expr, "정의역 x ≥ %s" % num(p), "교점은 y = x 위", "(2) %s" % dist],
                rubric=[{"text": "y = f(x)를 x에 대하여 풀고 x와 y를 바꾸어 f^(−1)(x) = %s를 구함" % fi_expr, "points": 3},
                        {"text": "역함수의 정의역 x ≥ %s (f의 치역)" % num(p), "points": 2},
                        {"text": "f가 증가함수이므로 교점이 직선 y = x 위에 있음을 이용", "points": 2},
                        {"text": "교점 (%s, %s), (%s, %s)와 거리 %s" % (num(p), num(p), num(p + n), num(p + n), dist), "points": 3}],
                topic="무리함수와 역함수의 그래프", level="상")



# ------------------------------------------------------------------ 새 문항 (3차)
def fn_txt(s, al, p, q):
    """y = s√{al(x − p)} + q 를 √{ax + b} 꼴로 적기"""
    return "%s%s%s" % ("" if s > 0 else M, sqax(al, -al * p), plus(q))


def irr_pick(r, big=3):
    """끝점에서 근호 안이 제곱수가 되는 범위: (s, al, p, q, x1, x2, t(x1), t(x2)) — t = √{al(x − p)}"""
    al = r.choice([1, -1, 2, -2, 3, -3, 4, -4])
    g = {1: 1, 2: 2, 3: 3, 4: 2}[abs(al)]
    j1, j2 = sorted(r.sample(range(0, big + 1), 2))
    t1, t2 = g * j1, g * j2
    p = r.randint(-4, 4); q = r.randint(-4, 4); s = r.choice([1, -1])
    xa, xb = p + t1 * t1 // al, p + t2 * t2 // al
    assert al * (xa - p) == t1 * t1 and al * (xb - p) == t2 * t2
    if xa < xb:
        return s, al, p, q, xa, xb, t1, t2
    return s, al, p, q, xb, xa, t2, t1


def quads_irr(s, al, p, q):
    """y = s√{al(x − p)} + q 가 지나는 사분면 — t = √{al(x − p)} ≥ 0 로 놓고 x = p + t^2/al, y = q + st 의 부호가 바뀌는 t 사이마다 판정"""
    crit = [0.0]
    if -p * al > 0:
        crit.append(math.sqrt(-p * al))
    if -q * s > 0:
        crit.append(float(-q * s))
    crit = sorted(set(crit))
    tests = [(crit[i] + crit[i + 1]) / 2 for i in range(len(crit) - 1)] + [crit[-1] + 1.0]
    Q = set()
    for t in tests:
        x, y = p + t * t / al, q + s * t
        assert abs(x) > 1e-9 and abs(y) > 1e-9
        Q.add(quad_of(x, y))
    Q2 = set()
    for i in range(1, 4001):
        t = F(i, 97)
        x, y = p + t * t / al, q + s * t
        if x != 0 and y != 0:
            Q2.add(quad_of(x, y))
    assert Q == Q2, (s, al, p, q, Q, Q2)
    return Q


def i_real(r):
    a = r.randint(-5, 5); b = a + r.randint(3, 9)
    kind = r.randrange(3)
    if kind == 0:
        expr = "√{%s} + √{%s}" % (pf([(1, "x"), (-a, "")]), pf([(-1, "x"), (b, "")]))
        ok = lambda x: x - a >= 0 and b - x >= 0
        cond = "%s ≥ 0, %s ≥ 0" % (pf([(1, "x"), (-a, "")]), pf([(-1, "x"), (b, "")]))
        rng = "%s ≤ x ≤ %s" % (num(a), num(b))
    elif kind == 1:
        expr = "√{%s} + [[1/√{%s}]]" % (pf([(1, "x"), (-a, "")]), pf([(-1, "x"), (b, "")]))
        ok = lambda x: x - a >= 0 and b - x > 0
        cond = "%s ≥ 0, %s > 0" % (pf([(1, "x"), (-a, "")]), pf([(-1, "x"), (b, "")]))
        rng = "%s ≤ x < %s" % (num(a), num(b))
    else:
        expr = "[[√{%s}/√{%s}]]" % (pf([(-1, "x"), (b, "")]), pf([(1, "x"), (-a, "")]))
        ok = lambda x: b - x >= 0 and x - a > 0
        cond = "%s ≥ 0, %s > 0" % (pf([(-1, "x"), (b, "")]), pf([(1, "x"), (-a, "")]))
        rng = "%s < x ≤ %s" % (num(a), num(b))
    ans = sum(1 for x in range(-40, 41) if ok(x))
    assert ans == (b - a + 1 if kind == 0 else b - a)
    ch, an = mc(r, ans, [b - a - 1, b - a, b - a + 1, b - a + 2, b - a - 2], lo=0)
    return dict(type="mc", prompt="무리식 %s의 값이 실수가 되도록 하는 정수 x의 개수는?" % expr, choices=ch, answer=an,
                why="근호 안의 식의 값이 0 이상이고 분모는 0이 아니어야 하므로 %s. 따라서 %s이고 정수 x는 %d개." % (cond, rng, ans),
                topic="무리식의 값이 실수가 될 조건", level="하")


def i_ratl(r):
    if r.random() < 0.5:
        d = r.choice([1, 2])
        while True:
            b = r.choice([2, 3, 5, 6, 7, 10, 11])
            a = b + d
            if isqrt(a) ** 2 != a and isqrt(b) ** 2 != b and (2 * (a + b)) % d == 0:
                break
        ans = 2 * (a + b) // d
        x, y = math.sqrt(a) + math.sqrt(b), math.sqrt(a) - math.sqrt(b)
        assert abs(y / x + x / y - ans) < 1e-9
        ch, an = mc(r, ans, [a + b, 2 * a, 2 * b, a - b, 4 * (a + b), ans + 2, ans - 2], lo=0)
        return dict(type="mc", prompt="x = √{%d} + √{%d}, y = √{%d} − √{%d}일 때, [[y/x]] + [[x/y]]의 값은?" % (a, b, a, b), choices=ch, answer=an,
                    why="[[y/x]] + [[x/y]] = [[x^2 + y^2/xy]]. x^2 + y^2 = 2(%d + %d) = %d, xy = %d − %d = %d이므로 값은 %d." % (a, b, 2 * (a + b), a, b, a - b, ans),
                    topic="무리식의 계산", level="하")
    while True:
        m = r.choice([2, 3, 4, 5, 6, 7]); c = r.choice([1, 2, 3])
        if (2 * m) % c == 0:
            break
    x0 = m * m - c
    ans = 2 * m // c
    val = 1 / (math.sqrt(x0 + c) + math.sqrt(x0)) + 1 / (math.sqrt(x0 + c) - math.sqrt(x0))
    assert abs(val - ans) < 1e-9
    ch, an = mc(r, ans, [m, 2 * m, 2 * m * c, m * m, ans + 1, ans - 1, ans + 2], lo=0)
    A_, B_ = "√{%s}" % pf([(1, "x"), (c, "")]), "√{x}"
    tot = "2%s" % A_ if c == 1 else A_ if c == 2 else "[[2%s/%d]]" % (A_, c)
    return dict(type="mc", prompt="x = %d일 때, [[1/%s + %s]] + [[1/%s − %s]]의 값은?" % (x0, A_, B_, A_, B_), choices=ch, answer=an,
                why="분모를 유리화하면 [[1/%s + %s]] = [[%s − %s/%d]], [[1/%s − %s]] = [[%s + %s/%d]]이므로 두 식의 합은 %s. x = %d을 대입하면 %s = %d이므로 구하는 값은 %d." % (
                    A_, B_, A_, B_, c, A_, B_, A_, B_, c, tot, x0, A_, m, ans),
                topic="무리식의 계산(분모의 유리화)", level="하")


def i_refl(r):
    k = r.choice([1, 2, 3, 4, 5, 6]) * r.choice([1, 1, -1])
    p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
    kind = r.choice(["x축", "y축", "원점"])
    s = -1 if kind in ("x축", "원점") else 1
    a = k if kind == "x축" else -k
    b, c = -a * p, q
    # 검산: 원래 그래프 위의 점 (t^2/k, |t|) 을 대칭이동·평행이동한 점이 y = s√{ax + b} + c 위에 있는지
    for t in (F(0), F(1), F(3, 2), F(5)):
        x0, y0 = t * t / k, t
        x1, y1 = (x0, -y0) if kind == "x축" else (-x0, y0) if kind == "y축" else (-x0, -y0)
        x2, y2 = x1 + p, y1 + q
        assert a * x2 + b == (y2 - c) ** 2 and s * (y2 - c) >= 0
    ans = a + b + c
    ch, an = mc(r, ans, [-a + (a * p) + c, a - b + c, a + b - c, -a - b + c, k - k * p + q, ans + 1, ans - 1])
    return dict(type="mc", prompt="함수 y = %s의 그래프를 %s에 대하여 대칭이동한 후 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프의 식이 y = %s√{ax + b} + c일 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (
                    sqax(k, 0), kind, num(p), num(q), "" if s > 0 else M),
                choices=ch, answer=an,
                why="%s에 대하여 대칭이동하면 y = %s%s. 평행이동하면 y = %s√{%s(%s)}%s = %s%s%s이므로 a = %s, b = %s, c = %s." % (
                    kind, "" if s > 0 else M, sqax(a, 0), "" if s > 0 else M, "" if a == 1 else M if a == -1 else num(a), xp(p), plus(q),
                    "" if s > 0 else M, sqax(a, b), plus(q), num(a), num(b), num(c)),
                topic="무리함수의 그래프의 대칭이동과 평행이동", level="중")


def i_maxmin(r):
    while True:
        s, al, p, q, x1, x2, ta, tb = irr_pick(r)
        if q != 0:
            break
    f = lambda x: q + s * math.sqrt(al * (x - p))
    va, vb = q + s * ta, q + s * tb
    Mx, mn = max(va, vb), min(va, vb)
    vals = [f(x1 + (x2 - x1) * i / 400) for i in range(401)]
    assert abs(max(vals) - Mx) < 1e-9 and abs(min(vals) - mn) < 1e-9
    kind = r.choice(["최댓값", "최솟값", "합"])
    ans = Mx if kind == "최댓값" else mn if kind == "최솟값" else Mx + mn
    wrong = ([mn if kind == "최댓값" else Mx, q, Mx - mn, ans + 1, ans - 1, ans + 2, ans - 2] if kind != "합" else [Mx - mn, Mx, mn, 2 * q, ans + 1, ans - 1, ans + 2])
    ch, an = mc(r, ans, wrong)
    qtxt = "최댓값은?" if kind == "최댓값" else "최솟값은?" if kind == "최솟값" else "최댓값과 최솟값의 합은?"
    return dict(type="mc", prompt="%s ≤ x ≤ %s에서 함수 y = %s의 %s" % (num(x1), num(x2), fn_txt(s, al, p, q), qtxt), choices=ch, answer=an,
                why="이 함수는 x의 값이 증가할 때 y의 값이 %s하므로 x = %s일 때 y = %s, x = %s일 때 y = %s. 최댓값 %s, 최솟값 %s." % (
                    "증가" if s * al > 0 else "감소", num(x1), num(va), num(x2), num(vb), num(Mx), num(mn)),
                topic="무리함수의 최대·최소", level="중")


def i_quad(r):
    while True:
        s = r.choice([1, -1]); al = r.choice([1, -1, 2, -2, 3, -3, 4])
        p = r.choice([x for x in range(-5, 6) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
        Q = quads_irr(s, al, p, q)
        if len(Q) >= 2 or r.random() < 0.3:
            break
    name = lambda S: "제" + ", ".join(str(x) for x in sorted(S)) + "사분면"
    pool = []
    import itertools as _it
    for n_ in (1, 2, 3):
        for S in _it.combinations([1, 2, 3, 4], n_):
            if set(S) != Q and (len(set(S) & Q) >= 1):
                pool.append(set(S))
    r.shuffle(pool)
    pool.sort(key=lambda S: -len(S & Q) + abs(len(S) - len(Q)))
    ch, an = mc_pos(r, name(Q), [name(S) for S in pool[:4]])
    xs = ("그래프는 점 (%s, %s)에서 시작하여 %s %s로 뻗는다." % (num(p), num(q), "오른쪽" if al > 0 else "왼쪽", "위" if s > 0 else "아래"))
    extra = []
    if -p * al > 0:
        y0 = q + s * math.sqrt(-p * al)
        ysq = isqrt(-p * al)
        ytxt = (num(q + s * ysq) if ysq * ysq == -p * al else "%s%s√{%d}" % ((num(q) + " ") if q else "", "+ " if s > 0 else M + " ", -p * al))
        extra.append("x = 0일 때 y = %s (%s)" % (ytxt, "양수" if y0 > 0 else "음수"))
    if -q * s > 0:
        xi = F(q * q, al) + p
        extra.append("y = 0일 때 x = %s (%s)" % (nfs(xi), "양수" if xi > 0 else "음수" if xi < 0 else "0"))
    return dict(type="mc", prompt="함수 y = %s의 그래프가 지나는 사분면을 모두 나타낸 것은?" % fn_txt(s, al, p, q), choices=ch, answer=an,
                why="y = %s√{%s}%s. %s %s따라서 %s을 지난다." % ("" if s > 0 else M, xp(p) if al == 1 else "%s(%s)" % (M if al == -1 else num(al), xp(p)), plus(q), xs,
                                                           ("".join(e + ". " for e in extra)), name(Q)),
                topic="무리함수의 그래프와 사분면", level="중")


def i_bogi(r):
    while True:
        s = r.choice([1, -1]); al = r.choice([1, -1, 2, -2, 3, -3, 4, -4])
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
        if p != q:
            break
    g = {1: 1, 2: 2, 3: 3, 4: 2}[abs(al)]
    t0 = g * r.choice([1, 2])
    px, py = p + t0 * t0 // al, q + s * t0          # 그래프 위의 점
    assert al * (px - p) == t0 * t0
    dom = "≥" if al > 0 else "≤"; ran = "≥" if s > 0 else "≤"
    flip = {"≥": "≤", "≤": "≥"}
    base = lambda ss, aa: "%s%s" % ("" if ss > 0 else M, sqax(aa, 0))
    st = [("정의역은 {x | x %s %s}이다." % (dom, num(p)), True),
          ("정의역은 {x | x %s %s}이다." % (flip[dom], num(p)), False),
          ("정의역은 {x | x %s %s}이다." % (dom, num(-p)), False),
          ("치역은 {y | y %s %s}이다." % (ran, num(q)), True),
          ("치역은 {y | y %s %s}이다." % (flip[ran], num(q)), False),
          ("그래프는 함수 y = %s의 그래프를 평행이동한 것이다." % base(s, al), True),
          ("그래프는 함수 y = %s의 그래프를 평행이동한 것이다." % base(s, -al), False),
          ("그래프는 함수 y = %s의 그래프를 평행이동한 것이다." % base(-s, al), False),
          ("x의 값이 증가하면 y의 값도 증가한다.", s * al > 0),
          ("x의 값이 증가하면 y의 값은 감소한다.", s * al < 0),
          ("그래프는 점 (%s, %s)를 지난다." % (num(px), num(py)), True),
          ("그래프는 점 (%s, %s)를 지난다." % (num(px), num(q - s * t0)), False)]
    key_of = lambda t: "정의역" if "정의역" in t else "치역" if "치역" in t else "평행" if "평행이동" in t else "증감" if "증가하면" in t else "점"
    for _ in range(3000):
        pick = r.sample(st, 3)
        truth = tuple(v for _, v in pick)
        if any(truth) and len({key_of(t) for t, _ in pick}) == 3:
            break
    else:
        raise AssertionError("보기 고르기 실패")
    # 참·거짓 독립 검산: 그래프 위의 점들을 직접 만들어 정의역·치역·증감·지나는 점을 다시 확인
    pts = sorted((p + F(i, 7) ** 2 / al, q + s * F(i, 7)) for i in range(0, 60))
    assert all((x >= p) if dom == "≥" else (x <= p) for x, _ in pts) and all((y >= q) if ran == "≥" else (y <= q) for _, y in pts)
    assert all(((pts[i + 1][1] > pts[i][1]) == (s * al > 0)) for i in range(len(pts) - 1))
    assert al * (px - p) >= 0 and (py - q) * s >= 0 and (py - q) ** 2 == al * (px - p)
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, an = pick_sets(r, key, SETS)
    return dict(type="mc", prompt="함수 y = %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % fn_txt(s, al, p, q),
                box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(pick)]}, choices=opts, answer=an,
                why="y = %s√{%s}%s이므로 y = %s의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 것이다. 정의역 {x | x %s %s}, 치역 {y | y %s %s}이고 x의 값이 증가하면 y의 값은 %s한다. 따라서 %s 옳은 것은 %s." % (
                    "" if s > 0 else M, xp(p) if al == 1 else "%s(%s)" % (M if al == -1 else num(al), xp(p)), plus(q), base(s, al), num(p), num(q), dom, num(p), ran, num(q),
                    "증가" if s * al > 0 else "감소", ", ".join("%s은 %s" % ("ㄱㄴㄷ"[i], "옳고" if t else "옳지 않고") for i, t in enumerate(truth)) + ",", key),
                topic="무리함수의 그래프의 성질", level="중")


def i_inter(r):
    """y = √{a(x − p)} 와 직선 y = x − e 의 교점 — 제곱해서 생기는 가짜 근을 버려야 한다"""
    while True:
        a = r.choice([1, 2, 3, 4]); p = r.randint(-4, 4)
        t0 = r.choice([t for t in range(a + 1, 9) if (t * t) % a == 0 and t * t // a <= 16])
        x0 = p + t0 * t0 // a
        e = x0 - t0
        x1 = 2 * e + a - x0
        if e != 0 and x1 != x0:
            break
    # 제곱한 이차방정식 (x − e)^2 = a(x − p) 의 두 근
    assert (x0 - e) ** 2 == a * (x0 - p) and (x1 - e) ** 2 == a * (x1 - p) and x1 - e < 0
    # 교점이 하나뿐임을 직접 확인
    h = lambda x: math.sqrt(a * (x - p)) - (x - e)
    xs = [p + i / 500 for i in range(0, 500 * (x0 - p + 6))]
    sg = [h(x) > 1e-12 for x in xs]
    assert sum(1 for i in range(len(sg) - 1) if sg[i] != sg[i + 1]) == 1
    kind = r.choice(["α + β", "αβ"])
    val = lambda X, Y: X + Y if kind == "α + β" else X * Y
    ans = val(x0, t0)
    ch, an = mc(r, ans, [val(x1, x1 - e), val(x1, e - x1), val(x0, x0 + e), x0, t0, ans + 1, ans - 1, ans + 2])
    line = pf([(1, "x"), (-e, "")])
    return dict(type="mc", prompt="무리함수 y = %s의 그래프와 직선 y = %s의 교점의 좌표를 (α, β)라 할 때, %s의 값은?" % (sqax(a, -a * p), line, kind), choices=ch, answer=an,
                why="%s = %s의 양변을 제곱하여 정리하면 (%s)(%s) = 0. x = %s일 때는 %s < 0이므로 맞지 않는다. 따라서 x = %s, y = %s이고 교점은 (%s, %s)." % (
                    sqax(a, -a * p), line, xp(x0), xp(x1), num(x1), line, num(x0), num(t0), num(x0), num(t0)),
                topic="무리함수의 그래프와 직선의 교점", level="중상")


def i_seg(r):
    """y = √{ax} (a > 0) 의 그래프가 선분 AB 와 만나도록 하는 a 의 범위"""
    pts = [(u, v) for u in range(1, 9) for v in range(1, 7) if (v * v) % u == 0]
    while True:
        A, B = r.sample(pts, 2)
        aA, aB = A[1] ** 2 // A[0], B[1] ** 2 // B[0]
        if aA == aB or A[0] == B[0] or A[1] == B[1]:
            continue
        lo_, hi_ = min(aA, aB), max(aA, aB)
        du, dv = B[0] - A[0], B[1] - A[1]
        # 독립 검산: 선분 위의 점 (u1 + t du, v1 + t dv) (0 ≤ t ≤ 1) 이 y^2 = ax 를 만족하는 t 가 있는지 a 를 촘촘히 바꿔 가며 확인
        ok = True
        for i in range(1, 1400):
            a = F(i, 24)
            got = has_root(dv * dv, 2 * A[1] * dv - a * du, A[1] ** 2 - a * A[0], 0, 1)
            if got != (lo_ <= a <= hi_):
                ok = False
                break
        if ok and hi_ <= 36:
            break
    kind = r.choice(["합", "곱", "차"])
    ans = lo_ + hi_ if kind == "합" else lo_ * hi_ if kind == "곱" else hi_ - lo_
    wrong = [lo_, hi_, lo_ + hi_, lo_ * hi_, hi_ - lo_, ans + 1, ans - 1, ans + 2, ans + 3]
    ch, an = mc(r, ans, [w for w in wrong if w != ans], lo=0)
    qt = {"합": "M + m", "곱": "Mm", "차": "M − m"}[kind]
    return dict(type="mc", prompt="두 점 A(%d, %d), B(%d, %d)에 대하여 무리함수 y = √{ax}의 그래프가 선분 AB와 만나도록 하는 양수 a의 최댓값을 M, 최솟값을 m이라 할 때, %s의 값은?" % (A[0], A[1], B[0], B[1], qt),
                choices=ch, answer=an,
                why="그래프가 점 A를 지날 때 %d = √{%sa}에서 a = %d, 점 B를 지날 때 %d = √{%sa}에서 a = %d. a의 값이 커질수록 그래프는 x축에서 멀어지므로(위쪽으로 올라가므로) %d ≤ a ≤ %d일 때 선분 AB와 만난다. M = %d, m = %d." % (
                    A[1], "" if A[0] == 1 else A[0], aA, B[1], "" if B[0] == 1 else B[0], aB, lo_, hi_, hi_, lo_),
                topic="무리함수의 그래프와 선분 · 모의고사 변형", level="상")


def n14(r):
    while True:
        s, al, p, q, x1, x2, ta, tb = irr_pick(r, big=4)
        if q != 0 and p != 0 and abs(al) > 0 and min(ta, tb) > 0:
            break
    a, b = -al * p, q
    va, vb = q + s * ta, q + s * tb
    Mx, mn = max(va, vb), min(va, vb)
    xM, xm_ = (x1, x2) if va > vb else (x2, x1)
    f = lambda x: q + s * math.sqrt(al * (x - p))
    vals = [f(x1 + (x2 - x1) * i / 400) for i in range(401)]
    assert abs(max(vals) - Mx) < 1e-9 and abs(min(vals) - mn) < 1e-9 and abs(f(xM) - Mx) < 1e-9
    # b 가 하나로 정해지는지: 최댓값 조건을 만족하는 b 를 전수 조사
    assert [bb for bb in range(-30, 31) if bb + max(s * ta, s * tb) == Mx] == [b]
    dom = "≥" if al > 0 else "≤"
    alx = pf([(al, "x")])
    head = "%s√{%s + a} + b" % ("" if s > 0 else M, alx)
    inc = s * al > 0
    prompt = "함수 f(x) = %s의 정의역이 {x | x %s %s}이고, %s ≤ x ≤ %s에서 f(x)의 최댓값이 %s일 때, 상수 a, b의 값과 이 범위에서 f(x)의 최솟값을 구하시오. (풀이 과정을 쓰시오.)" % (
        head, dom, num(p), num(x1), num(x2), num(Mx))
    tM = math.isqrt(al * (xM - p))
    bnd = "−a" if al == 1 else "a" if al == -1 else nfs(F(-1, al)) + "a"
    step = ("a = %s" % num(a)) if al == -1 else "%s = %s, a = %s" % (bnd, num(p), num(a))
    model = ("%s + a ≥ 0에서 x %s %s이므로 %s. f(x) = %s√{%s} + b는 x의 값이 증가할 때 f(x)의 값이 %s하므로 x = %s에서 최댓값을 갖는다. "
             "f(%s) = %s√{%d} + b = %s에서 b = %s. 최솟값은 f(%s) = %s√{%d} %s = %s.") % (
        alx, dom, bnd, step, "" if s > 0 else M, pf([(al, "x"), (a, "")]), "증가" if inc else "감소", num(xM),
        num(xM), "" if s > 0 else M, tM * tM, num(Mx), num(b), num(xm_), "" if s > 0 else M, al * (xm_ - p), ("+ %d" % b) if b > 0 else "%s %d" % (M, -b), num(mn))
    return dict(type="essay", prompt=prompt, answer="a = %s, b = %s, 최솟값 %s" % (num(a), num(b), num(mn)), h=50, model=model,
                keyPoints=["정의역에서 a = %s" % num(a), "%s함수 → x = %s에서 최대" % ("증가" if inc else "감소", num(xM)), "b = %s" % num(b), "최솟값 %s" % num(mn)],
                rubric=[{"text": "정의역 조건에서 a = %s" % num(a), "points": 3},
                        {"text": "함수의 증가·감소를 판단하여 x = %s에서 최댓값을 가짐을 알고 b = %s" % (num(xM), num(b)), "points": 3},
                        {"text": "최솟값 f(%s) = %s" % (num(xm_), num(mn)), "points": 2}],
                topic="무리함수의 정의역과 최대·최소", level="중상")


def n16(r):
    """y = √{a(x − p)} 와 정점 (x0, 0) 을 지나는 직선 y = m(x − x0) 의 위치 관계"""
    ra = r.choice([1, 1, 2, 3]); a = ra * ra
    w = r.choice([1, 2, 3]); d = w * w
    p = r.randint(-3, 5); x0 = p - d
    mt = F(ra, 2 * w)
    tx, ty = p + d, ra * w
    assert a * (tx - p) == ty * ty and mt * (tx - x0) == ty
    # 접함 확인: m^2 t^2 − a t + a d = 0 (t = x − x0) 의 판별식 a^2 − 4 m^2 a d = 0
    assert a * a - 4 * mt * mt * a * d == 0

    def cnt(m):
        """교점 개수를 직접 센다: x ≥ p 에서 √{a(x − p)} = m(x − x0)"""
        m = F(m)
        if m < 0:
            return 0
        if m == 0:
            return 1
        D = a * a - 4 * m * m * a * d
        if D < 0:
            return 0
        if D == 0:
            return 1
        sd = math.sqrt(float(D))
        ts = [(a - sd) / (2 * float(m * m)), (a + sd) / (2 * float(m * m))]
        return sum(1 for t in ts if t >= d - 1e-9)
    for i in range(-40, 200):
        m = F(i, 60) * mt * 2
        exp = 2 if 0 < m < mt else 1 if (m == 0 or m == mt) else 0
        assert cnt(m) == exp, (m, cnt(m), exp)
        if i % 13 == 0 and m != mt and m != 0:
            hh = lambda x: math.sqrt(a * (x - p)) - float(m) * (x - x0)
            xs = [p + j / 300 for j in range(0, 300 * 400)]
            sg = [hh(x) > 0 for x in xs]
            chg = sum(1 for j in range(len(sg) - 1) if sg[j] != sg[j + 1])
            assert chg == exp or (exp == 2 and chg >= 1 and float(m) < 0.02), (m, chg, exp)
    curve = sqax(a, -a * p)
    line = "y = m(%s)" % xp(x0) if x0 != 0 else "y = mx"
    prompt = ("무리함수 y = %s의 그래프와 직선 %s에 대하여 다음 물음에 답하시오. (단, m은 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 그래프와 직선이 접할 때, m의 값과 접점의 좌표를 구하시오.\n"
              "(2) 그래프와 직선이 서로 다른 두 점에서 만나도록 하는 m의 값의 범위를 구하시오.") % (curve, line)
    var = "t" if x0 != 0 else "x"
    inner = pf([(a, var), (-a * d, "")])
    quad = "m^2%s^2 − %s%s + %d = 0" % (var, "" if a == 1 else a, var, a * d)
    sub = ("%s = t로 놓으면 %s = t − %d이다. " % (xp(x0), xp(p), d)) if x0 != 0 else ""
    # 치환한 식 검산: a(x − p) = a(t − d), 판별식 a^2 − 4 a d m^2
    assert all(a * (xx - p) == a * ((xx - x0) - d) for xx in (3, 7, -2))
    model = ("직선 %s는 m의 값에 관계없이 점 (%s, 0)을 지난다. "
             "(1) %s√{%s} = m%s의 양변을 제곱하여 정리하면 %s. 접하려면 판별식 %d − %dm^2 = 0에서 m^2 = [[%d/%d]]. 접할 때 m > 0이므로 m = %s. "
             "이때 %s = %s이므로 접점의 x좌표는 %s, y좌표는 %s, 즉 접점은 (%s, %s). "
             "(2) m = 0일 때 직선은 x축이고 그래프와 한 점 (%s, 0)에서만 만난다. 직선의 기울기가 0보다 크고 접할 때의 기울기보다 작으면 서로 다른 두 점에서 만나므로 0 < m < %s.") % (
        line, num(x0), sub, inner, var, quad, a * a, 4 * a * d, F(a, 4 * d).numerator, F(a, 4 * d).denominator, nfs(mt),
        var, num(2 * d), num(tx), num(ty), num(tx), num(ty), num(p), nfs(mt))
    return dict(type="essay", prompt=prompt, answer="(1) m = %s, 접점 (%s, %s) (2) 0 < m < %s" % (num(mt), num(tx), num(ty), num(mt)), h=74, model=model,
                keyPoints=["직선은 점 (%s, 0)을 지남" % num(x0), "제곱하여 이차방정식, 판별식 = 0", "(1) m = %s, 접점 (%s, %s)" % (num(mt), num(tx), num(ty)), "(2) 0 < m < %s" % num(mt)],
                rubric=[{"text": "두 식을 같게 놓고 제곱하여 x에 대한 이차방정식으로 정리", "points": 3},
                        {"text": "접할 조건을 판별식 = 0으로 세움", "points": 3},
                        {"text": "(1) m = %s (m > 0)" % num(mt), "points": 2},
                        {"text": "(1) 접점 (%s, %s)" % (num(tx), num(ty)), "points": 2},
                        {"text": "(2) 직선이 x축일 때(m = 0)와 접할 때 사이임을 밝히고 0 < m < %s" % num(mt), "points": 4}],
                topic="무리함수의 그래프와 직선의 위치 관계", level="최상")


GEN = [i_real, i_ratl, q3, q6, i_refl, i_maxmin, i_quad, i_bogi, q8, i_inter, q11, i_seg, s13, n14, s15, n16]
if __name__ == "__main__":
    run(META, [J(g) for g in GEN])
