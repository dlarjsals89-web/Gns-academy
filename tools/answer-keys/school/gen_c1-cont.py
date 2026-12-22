#!/usr/bin/env python3
"""미적1-02 「함수의 연속」(c1-cont) ③ 응용·심화 — 학교 시험형 20회분 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위: 연속의 뜻, 연속이 되도록 하는 상수, 연속함수의 성질(합·곱·절댓값), 최대·최소 정리, 사잇값 정리. 미분은 쓰지 않는다.
정답은 Fraction 으로 계산하고 sympy 극한·방정식 풀이, 전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *

META = dict(unit="c1-cont", tag="미적1-02", title="함수의 연속", grade="미적분1")


def q1(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-5, 6) if x != p and x != 0])
        if p + q != 0 and abs(p - q) != abs(p + q):
            break
    num = mul(P(-p, 1), P(-q, 1)); ans = p - q
    assert sp.limit(sx(num) / (SX - p), SX, p) == ans
    ch, a = mc(r, ans, [p + q, q - p, 2 * p, -q, p * q, ev(num, 0)])
    return dict(type="mc", prompt="함수 f(x)가 x ≠ %s일 때 f(x) = [[%s/%s]]이고 x = %s에서 연속일 때, f(%s)의 값은?" % (nn(p), pstr(num), lin("x", p), nn(p), nn(p)),
                choices=ch, answer=a, why="f(%s) = lim(x→%s) [[(%s)(%s)/%s]] = lim(x→%s) (%s) = %s." % (nn(p), nn(p), lin("x", p), lin("x", q), lin("x", p), nn(p), lin("x", q), nn(ans)),
                topic="연속이 되도록 하는 함숫값", level="하")


def q2(r):
    while True:
        p = r.randint(-2, 3); m = r.choice([1, 2, 3, -1, -2])
        g = P(r.randint(-4, 4), r.randint(-3, 3), r.choice([1, 1, -1]))
        k = ev(g, p) - m * p
        if k != 0 and p != 0:
            break
    assert sp.limit(sx(P(k, m)), SX, p, "-") == sx(g).subs(SX, p)
    ch, a = mc(r, int(k), [int(ev(g, p) + m * p), int(ev(g, p)), int(-k), int(ev(g, 0) - m * p), int(k + 2 * m)])
    return dict(type="mc", prompt="함수 f(x)가 x < %s일 때 f(x) = %s + a, x ≥ %s일 때 f(x) = %s이다. f(x)가 모든 실수 x에서 연속일 때, 상수 a의 값은?" % (nn(p), pstr(P(0, m)), nn(p), pstr(g)),
                choices=ch, answer=a, why="x = %s에서 연속이면 되므로 좌극한 %s = f(%s) = %s. a = %s." % (nn(p), lc((m * p, ""), (1, "a")), nn(p), nn(ev(g, p)), nn(k)),
                topic="구간별로 정의된 함수의 연속", level="하")


def q3(r):
    while True:
        p, q = sorted(r.sample(range(-6, 7), 2))
        if p + q != 0 and p * q != 0 and p * q != p + q:
            break
    den = mul(P(-p, 1), P(-q, 1))
    c = r.choice([x for x in range(-4, 5) if x not in (-p, -q)])
    top = lin("x", -c)
    assert sorted(sp.solve(sx(den), SX)) == [p, q]
    summ = r.random() < 0.5
    ans = p + q if summ else p * q
    ch, a = mc(r, ans, [p * q if summ else p + q, -ans, -(p + q), c, ans - c, ans + 1])
    return dict(type="mc", prompt="함수 f(x) = [[%s/%s]]%s 불연속인 모든 x의 값의 %s은?" % (top, pstr(den), "이" if c != 0 else "가", "합" if summ else "곱"), choices=ch, answer=a,
                why="분모가 0이 되는 x에서 함숫값이 정의되지 않는다. %s = (%s)(%s) = 0에서 x = %s, %s이므로 %s은 %s." % (pstr(den), lin("x", p), lin("x", q), nn(p), nn(q), "합" if summ else "곱", nn(ans)),
                topic="불연속인 점", level="하")


def q4(r):
    p = r.choice([1, 2, 3, 4, -1, -2, -3]); v = r.choice([x for x in range(-5, 6) if x not in (0, 1)])
    ans = 2 * p * v
    assert sp.limit((SX ** 2 - p * p) / (SX - p), SX, p) * v == ans
    ch, a = mc(r, ans, [p * v, -ans, 2 * p + v, v, p * p * v, 2 * v])
    return dict(type="mc", prompt="함수 f(x)가 x = %s에서 연속이고 f(%s) = %s일 때, lim(x→%s) [[(x^2 − %d)f(x)/%s]]의 값은?" % (nn(p), nn(p), nn(v), nn(p), p * p, lin("x", p)),
                choices=ch, answer=a, why="[[x^2 − %d/%s]] = %s이고 f(x)가 x = %s에서 연속이므로 극한값은 %s × f(%s) = %s." % (p * p, lin("x", p), lin("x", -p), nn(p), nn(2 * p), nn(p), nn(ans)),
                topic="연속함수의 극한", level="중하")


def q5(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-5, 6) if x not in (p, 0)])
        if p + q != 0:
            break
    g = mul(P(-p, 1), P(-q, 1)); A = g[1]; fp = p - q
    ans = int(A + fp)
    assert ans == -2 * q and sp.limit(sx(g) / (SX - p), SX, p) == fp
    ch, a = mc(r, ans, [int(A - fp), int(fp), int(A), -ans, int(A * fp), ans + 2])
    return dict(type="mc", prompt="모든 실수 x에서 연속인 함수 f(x)가 (%s)f(x) = x^2 + ax %s %s 만족시킬 때, a + f(%s)의 값은? (단, a는 상수이다.)" % (lin("x", p), "+" if g[0] > 0 else "−", jo(str(abs(g[0])), "를", "을"), nn(p)),
                choices=ch, answer=a, why="x = %s 대입하면 %s = 0에서 a = %s. f(%s) = lim(x→%s) [[(%s)(%s)/%s]] = %s. 따라서 a + f(%s) = %s." % (jo(nn(p), "를", "을"), lc((p * p + g[0], ""), (p, "a")), nn(A), nn(p), nn(p), lin("x", p), lin("x", q), lin("x", p), nn(fp), nn(p), nn(ans)),
                topic="(x − a)f(x) 꼴과 연속", level="중")


def quad_ext(f, lo, hi):
    v = -f[1] / (2 * f[2])
    xs = [F(lo), F(hi)] + ([v] if lo < v < hi else [])
    vals = [ev(f, x) for x in xs]
    grid = [ev(f, F(lo) + (F(hi) - F(lo)) * F(i, 240)) for i in range(241)]
    assert max(grid) == max(vals) and min(grid) == min(vals)
    return max(vals), min(vals)


def q6(r):
    while True:
        p = r.randint(-2, 3); s = r.choice([1, -1, 2])
        f = sc(add(mul(P(-p, 1), P(-p, 1)), P(r.randint(-4, 4))), s)
        lo = p - r.randint(1, 3); hi = p + r.randint(1, 3)
        if hi - p != p - lo:
            break
    M, m = quad_ext(f, lo, hi)
    ans = int(M + m)
    ch, a = mc(r, ans, [int(ev(f, lo) + ev(f, hi)), int(M - m), int(M), int(m), int(2 * M), int(2 * m)])
    return dict(type="mc", prompt="닫힌구간 [%s, %s]에서 함수 f(x) = %s의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값은?" % (nn(lo), nn(hi), pstr(f)), choices=ch, answer=a,
                why="f(x) = %s이고 f(%s) = %s, f(%s) = %s, f(%s) = %s이므로 M = %s, m = %s. M + m = %s." % (
                    ("%s(%s)^2%s" % ("" if s == 1 else "−" if s == -1 else "2", lin("x", p), "" if ev(f, p) == 0 else " %s %d" % ("+" if ev(f, p) > 0 else "−", abs(ev(f, p))))),
                    nn(lo), nn(ev(f, lo)), nn(p), nn(ev(f, p)), nn(hi), nn(ev(f, hi)), nn(M), nn(m), nn(ans)),
                topic="최대·최소 정리", level="중")


def inc_cubic(r):
    while True:
        b = r.randint(1, 4); c = r.randint(-30, 30)
        f = P(c, b, 0, 1)
        ns = [n for n in range(-6, 6) if ev(f, n) * ev(f, n + 1) < 0]
        if len(ns) == 1:
            n = ns[0]
            assert n < sp.nsolve(sx(f), SX, n + 0.5) < n + 1 and len(sp.real_roots(sx(f))) == 1
            return f, n


def q7(r):
    f, n = inc_cubic(r)
    iv = ["(%s, %s)" % (nn(k), nn(k + 1)) for k in range(n - 4, n + 5)]
    ch, a = str_opts(r, "(%s, %s)" % (nn(n), nn(n + 1)), iv)
    return dict(type="mc", prompt="방정식 %s = 0은 오직 하나의 실근을 갖는다. 다음 중 이 실근이 존재하는 구간은?" % pstr(f), choices=ch, answer=a,
                why="f(x) = %s 하면 f(x)는 연속함수이고 f(%s) = %s, f(%s) = %s 부호가 다르다. 사잇값 정리에 의하여 실근은 (%s, %s)에 있다." % (jo(pstr(f), "라", "이라"), nn(n), nn(ev(f, n)), nn(n + 1), jo(nn(ev(f, n + 1)), "로", "으로"), nn(n), nn(n + 1)),
                topic="사잇값 정리", level="중")


def q8(r):
    while True:
        a_ = r.choice([1, 2, 3, -1, -2])
        c = r.randint(1, 4); d = r.choice([0, 1, -1, 2])
        pool = [
            ("f(x) = |%s|" % lin("x", a_), True),
            ("f(x) = [[x^2 − %d/%s]]" % (a_ * a_, lin("x", a_)), False),
            ("f(x) = [[1/%s]]" % lin("x", a_), False),
            ("f(x) = [[x^2 − %d/%s]] (x ≠ %s), f(%s) = %s" % (a_ * a_, lin("x", a_), nn(a_), nn(a_), nn(2 * a_ + d)), d == 0),
            ("f(x) = [[|%s|/%s]] (x ≠ %s), f(%s) = 1" % (lin("x", a_), lin("x", a_), nn(a_), nn(a_)), False),
            ("f(x) = %s (x < %s), f(x) = %s (x ≥ %s)" % (pstr(P(c, 1)), nn(a_), pstr(P(a_ + c + d - (a_ * a_), 0, 1)), nn(a_)), d == 0),
            ("f(x) = [[x/x^2 + %d]]" % c, True),
            ("f(x) = (%s)|%s|" % (lin("x", c), lin("x", a_)), True),
        ]
        pick = r.sample(pool, 3)
        key = ", ".join(n for n, (t, ok) in zip("ㄱㄴㄷ", pick) if ok)
        if key and len({t for t, _ in pick}) == 3 and sum(1 for t, _ in pick if "(x ≠" in t or "(x <" in t) <= 2:
            break
    # 검산: sympy 로 좌·우극한과 함숫값 비교
    for t, ok in pick:
        if t.startswith("f(x) = |"):
            e = sp.Abs(SX - a_); val = e.subs(SX, a_)
        elif "(x ≠" in t and "|" not in t:
            e = (SX ** 2 - a_ * a_) / (SX - a_); val = 2 * a_ + d
        elif "(x ≠" in t:
            e = None
        elif "(x <" in t:
            assert ok == (a_ + c == a_ * a_ + (a_ + c + d - a_ * a_))
            continue
        elif t.startswith("f(x) = [[x/"):
            e = SX / (SX ** 2 + c); val = e.subs(SX, a_)
        elif t.startswith("f(x) = ("):
            e = (SX - c) * sp.Abs(SX - a_); val = 0
        else:
            assert not ok
            continue
        if e is None:
            assert not ok and sp.limit(sp.Abs(SX - a_) / (SX - a_), SX, a_, "-") == -1
        else:
            assert ok == (sp.limit(e, SX, a_, "-") == sp.limit(e, SX, a_, "+") == val)
    ch, a = bogi_opts(r, key)
    lines = ["%s. %s" % (n, t) for n, (t, ok) in zip("ㄱㄴㄷ", pick)]
    why = " ".join("%s: %s." % (n, "연속" if ok else "불연속") for n, (t, ok) in zip("ㄱㄴㄷ", pick))
    return dict(type="mc", prompt="<보기>의 함수 중 x = %s에서 연속인 것만을 있는 대로 고른 것은?" % nn(a_), box={"title": "보기", "lines": lines}, choices=ch, answer=a,
                why=why + " x = %s에서 함숫값이 정의되고, 극한값이 존재하며, 두 값이 같은지 확인한다." % nn(a_), topic="연속의 판정", level="중")


def q9(r):
    while True:
        p = r.choice([x for x in range(-3, 4) if x != 0]); q = r.choice([x for x in range(-5, 6) if x not in (p, 0)])
        num = mul(P(-p, 1), P(-q, 1)); A, B = int(num[1]), int(num[0]); k = p - q
        if A != 0 and A + B != A * B and A + B != 0:
            break
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([p * p + a_ * p + b_, 2 * p + a_ - k], [a_, b_])
    assert sol[a_] == A and sol[b_] == B
    ans = A + B
    ch, a = mc(r, ans, [A - B, B - A, A * B, -ans, A, B, k + A])
    return dict(type="mc", prompt="함수 f(x)가 x ≠ %s일 때 f(x) = [[x^2 + ax + b/%s]], f(%s) = %s이다. f(x)가 x = %s에서 연속일 때, a + b의 값은? (단, a, b는 상수이다.)" % (nn(p), lin("x", p), nn(p), nn(k), nn(p)),
                choices=ch, answer=a, why="(분모) → 0이므로 (분자) → 0: %s = 0. 분자는 (%s)(%s)이므로 극한값 %s = %s에서 a = %s, b = %s. a + b = %s." % (
                    lc((p * p, ""), (p, "a"), (1, "b")), lin("x", p), lc((1, "x"), (1, "a"), (p, "")), lc((2 * p, ""), (1, "a")), nn(k), nn(A), nn(B), nn(ans)),
                topic="연속이 되도록 하는 두 상수", level="중상")


def q10(r):
    while True:
        p = r.randint(-2, 3); c = r.randint(-6, 8); m = r.choice([1, 2, -1])
        Rv = p * p - c
        if Rv != 0 and abs(Rv) <= 9:
            break
    # 좌극한 mp + a, 우극한·함숫값 Rv → |mp + a| = |Rv|
    sols = sorted({Rv - m * p, -Rv - m * p})
    brute = [a for a in range(-60, 61) if abs(m * p + a) == abs(Rv)]
    assert brute == sols and len(sols) == 2
    summ = r.random() < 0.5
    ans = sols[0] + sols[1] if summ else sols[0] * sols[1]
    ch, a = mc(r, ans, [sols[0], sols[1], -ans, sols[0] * sols[1] if summ else sols[0] + sols[1], 2 * Rv, ans + 2, ans - 1])
    return dict(type="mc", prompt="함수 f(x)가 x < %s일 때 f(x) = %s + a, x ≥ %s일 때 f(x) = %s이다. 함수 |f(x)|가 모든 실수 x에서 연속이 되도록 하는 모든 상수 a의 값의 %s은?" % (
        nn(p), pstr(P(0, m)), nn(p), pstr(P(-c, 0, 1)), "합" if summ else "곱"), choices=ch, answer=a,
        why="|f(x)|가 x = %s에서 연속이려면 |%s| = |%s|. 따라서 a = %s 또는 a = %s이고, %s은 %s." % (
            nn(p), lc((m * p, ""), (1, "a")), nn(Rv), nn(sols[0]), nn(sols[1]), "합" if summ else "곱", nn(ans)),
        topic="절댓값 함수의 연속", level="중상")


def q11(r):
    while True:
        n = r.choice([4, 5, 5, 6])
        vals = [r.choice([-4, -3, -2, -1, 1, 2, 3, 4]) for _ in range(n + 1)]
        cnt = sum(1 for i in range(n) if vals[i] * vals[i + 1] < 0)
        if 2 <= cnt <= 5 and cnt < n:
            break
    assert cnt == sum(1 for i in range(n) if (vals[i] > 0) != (vals[i + 1] > 0))
    ch, a = mc(r, cnt, [1, 2, 3, 4, 5, 6], lo=0, fill=False)
    given = ", ".join("f(%d) = %s" % (i, nn(v)) for i, v in enumerate(vals))
    return dict(type="mc", prompt="모든 실수 x에서 연속인 함수 f(x)에 대하여 %s이다. 방정식 f(x) = 0이 열린구간 (0, %d)에서 적어도 n개의 실근을 가질 때, n의 최댓값은?" % (given, n),
                choices=ch, answer=a, why="이웃한 두 함숫값의 부호가 다른 구간마다 사잇값 정리에 의하여 실근이 적어도 하나씩 있다. 부호가 바뀌는 구간은 %s의 %d개이다." % (
                    ", ".join("(%d, %d)" % (i, i + 1) for i in range(n) if vals[i] * vals[i + 1] < 0), cnt), topic="사잇값 정리와 실근의 개수", level="중상")


def q12(r):
    while True:
        m = r.choice([1, 2, 3]); T = m + r.choice([1, 2, 3])
        c1, c2 = r.randint(-6, 8), r.randint(-6, 8)
        b = F(c1 - c2 - T * T, T); A = (m * m + b * m + c2 - c1) / m
        if b.denominator == 1 and A.denominator == 1 and A != 0 and b != 0 and c1 != 0 and A + b != A * b:
            break
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([a_ * m + c1 - (m * m + b_ * m + c2), T * T + b_ * T + c2 - c1], [a_, b_])
    assert sol[a_] == A and sol[b_] == b
    ans = int(A + b)
    ch, a = mc(r, ans, [int(A - b), int(b - A), int(A), int(b), -ans, int(A * b)])
    g1 = lc((1, "ax"), (c1, "")); g2 = "x^2 + bx" + (" %s %d" % ("+" if c2 > 0 else "−", abs(c2)) if c2 else "")
    return dict(type="mc", prompt="함수 f(x)는 0 ≤ x < %d일 때 f(x) = %s, %d ≤ x ≤ %d일 때 f(x) = %s이고, 모든 실수 x에 대하여 f(x + %d) = f(x)를 만족시킨다. f(x)가 모든 실수 x에서 연속일 때, a + b의 값은? (단, a, b는 상수이다.)" % (
        m, g1, m, T, g2, T), choices=ch, answer=a,
        why="x = %d에서 연속: %s = %s. 또 f(%d) = f(0)이어야 하므로 %s = %s. 두 식에서 b = %s, a = %s이므로 a + b = %s." % (
            m, lc((m, "a"), (c1, "")), lc((m * m + c2, ""), (m, "b")), T, lc((T * T + c2, ""), (T, "b")), nn(c1), nn(b), nn(A), nn(ans)),
        topic="주기를 갖는 함수의 연속", level="상")


def s13(r):
    while True:
        p = r.choice([-2, -1, 0, 1]); q = p + r.choice([1, 2, 3])
        m = r.choice([1, 2, 3, -1]); n = r.randint(-4, 5)
        b = m * q + n - q * q
        A = p * p + b + p
        if A != 0 and b != 0 and A + b != 0:
            break
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([-p + a_ - (p * p + b_), q * q + b_ - (m * q + n)], [a_, b_])
    assert sol[a_] == A and sol[b_] == b
    ans = A + b
    return dict(type="short", prompt="함수 f(x)는 x < %s일 때 f(x) = −x + a, %s ≤ x < %s일 때 f(x) = x^2 + b, x ≥ %s일 때 f(x) = %s이다. f(x)가 모든 실수 x에서 연속일 때, a + b의 값을 구하시오. (단, a, b는 상수이다.)" % (
        nn(p), nn(p), nn(q), nn(q), pstr(P(n, m))), answer=plain(ans), accept=acc(ans),
        why="x = %s에서 연속: %s = %s이므로 b = %s. x = %s에서 연속: %s = %s이므로 a = %s. a + b = %s." % (
            nn(q), lc((q * q, ""), (1, "b")), nn(m * q + n), nn(b), nn(p), lc((-p, ""), (1, "a")), lc((p * p, ""), (1, "b")), nn(A), nn(ans)),
        topic="세 구간으로 정의된 함수의 연속", level="중")


def s14(r):
    p = r.randint(-3, 5); b0 = r.choice([1, 2, 3, 4])
    A = b0 * b0 - p
    c = F(1, 2 * b0)
    assert sp.limit((sp.sqrt(SX + A) - b0) / (SX - p), SX, p) == sp.Rational(1, 2 * b0)
    # 다른 b 로는 연속이 될 수 없음(분자 → 0 이어야 하고 극한값 1/(2b) = c)
    for bb in range(1, 12):
        assert (F(1, 2 * bb) == c) == (bb == b0)
    prompt = ("함수 f(x)가 x ≠ %s일 때 f(x) = [[√{x + a} − b/%s]], f(%s) = %s이다. f(x)가 x = %s에서 연속일 때, 상수 a, b의 값을 구하시오. (풀이 과정을 쓰시오.)"
              % (nn(p), lin("x", p), nn(p), fs(c), nn(p)))
    root = "√{%s}" % lc((p, ""), (1, "a"))
    model = ("x = %s에서 연속이므로 lim(x→%s) f(x) = %s.\nx → %s일 때 (분모) → 0이고 극한값이 존재하므로 (분자) → 0, 즉 %s = b … ①\n"
             "①을 대입하고 분자를 유리화하면 f(x) = [[1/√{x + a} + b]]이므로 극한값은 [[1/2b]] = %s, b = %d.\n①에서 %s = %d, a = %s."
             % (nn(p), nn(p), fs(c), nn(p), root, fs(c), b0, lc((p, ""), (1, "a")), b0 * b0, nn(A)))
    return dict(type="essay", prompt=prompt, answer="a = %s, b = %d" % (plain(A), b0), model=model, h=46,
                keyPoints=["(분자) → 0: %s = b" % root, "유리화", "b = %d" % b0, "a = %s" % nn(A)],
                rubric=[{"text": "연속 조건 lim(x→%s) f(x) = f(%s) 이용" % (nn(p), nn(p)), "points": 1},
                        {"text": "(분모) → 0이므로 (분자) → 0: %s = b" % root, "points": 2},
                        {"text": "분자를 유리화하여 극한값 [[1/2b]] = %s" % fs(c), "points": 3},
                        {"text": "a = %s, b = %d" % (nn(A), b0), "points": 2}],
                topic="무리식을 포함한 함수의 연속", level="중상")


def s15(r):
    while True:
        p = r.choice([-2, -1, 0, 1]); q = p + r.choice([1, 2, 3])
        c1, c2, c3 = r.randint(-4, 5), r.randint(-4, 6), r.randint(-4, 5)
        L1, R1 = p + c1, -p + c2            # x = p 에서 좌극한, 우극한
        L2, R2 = -q + c2, q + c3            # x = q
        if L1 != R1 and L2 != R2 and p + q != 0 and p * q != 0 and c1 != 0 and c3 != 0 and c2 != 0:
            break
    A, B = -(p + q), p * q
    g = P(B, A, 1)
    # 검산: g(p) = g(q) = 0 이어야만 f·g 가 연속. 이차식 x^2 + ax + b 전수 조사
    found = [(a, b) for a in range(-12, 13) for b in range(-20, 21) if L1 * (p * p + a * p + b) == R1 * (p * p + a * p + b) and L2 * (q * q + a * q + b) == R2 * (q * q + a * q + b)]
    assert found == [(A, B)]
    f1, f2, f3 = pstr(P(c1, 1)), pstr(P(c2, -1)), pstr(P(c3, 1))
    prompt = ("함수 f(x)는 x < %s일 때 f(x) = %s, %s ≤ x < %s일 때 f(x) = %s, x ≥ %s일 때 f(x) = %s이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) x = %s에서 f(x)의 좌극한과 우극한을 각각 구하고, f(x)가 x = %s에서 연속인지 불연속인지 말하시오.\n"
              "(2) 함수 g(x) = x^2 + ax + b에 대하여 함수 f(x)g(x)가 모든 실수 x에서 연속일 때, 상수 a, b의 값을 구하시오."
              % (nn(p), f1, nn(p), nn(q), f2, nn(q), f3, nn(p), nn(p)))
    model = ("(1) lim(x→%s−) f(x) = %s, lim(x→%s+) f(x) = %s. 좌극한과 우극한이 다르므로 극한값이 존재하지 않아 불연속이다.\n"
             "(2) f(x)는 x = %s, x = %s에서만 불연속이다(x = %s에서 좌극한 %s, 우극한 %s). g(x)는 연속함수이므로 f(x)g(x)가 x = %s에서 연속이려면 %s × g(%s) = %s × g(%s), 즉 g(%s) = 0. 같은 방법으로 g(%s) = 0.\n"
             "따라서 g(x) = (%s)(%s) = %s이고 a = %s, b = %s."
             % (nn(p), nn(L1), nn(p), nn(R1), nn(p), nn(q), nn(q), nn(L2), nn(R2), nn(p), num(L1), nn(p), num(R1), nn(p), nn(p), nn(q), lin("x", p), lin("x", q), pstr(g), nn(A), nn(B)))
    return dict(type="essay", prompt=prompt, answer="(1) 좌극한 %s, 우극한 %s, 불연속 (2) a = %s, b = %s" % (plain(L1), plain(R1), plain(A), plain(B)), model=model, h=56,
                keyPoints=["좌극한 %s, 우극한 %s" % (nn(L1), nn(R1)), "g(%s) = 0, g(%s) = 0" % (nn(p), nn(q)), "a = %s, b = %s" % (nn(A), nn(B))],
                rubric=[{"text": "(1) 좌극한 %s, 우극한 %s" % (nn(L1), nn(R1)), "points": 2}, {"text": "(1) 극한값이 존재하지 않으므로 불연속", "points": 2},
                        {"text": "(2) x = %s에서 연속이려면 g(%s) = 0" % (nn(p), nn(p)), "points": 2}, {"text": "(2) x = %s에서 연속이려면 g(%s) = 0" % (nn(q), nn(q)), "points": 2},
                        {"text": "(2) a = %s, b = %s" % (nn(A), nn(B)), "points": 2}],
                topic="두 함수의 곱의 연속", level="상")


def s16(r):
    while True:
        a0, b0 = r.randint(-3, 3), r.randint(-3, 4); rad = r.choice([1, 2, 3, 4])
        lo, hi = b0 - rad, b0 + rad
        k = r.choice([x for x in range(-3, 7) if x not in (lo, hi)])
        if lo * hi != 0 and lo + hi != 0:
            break
    g = mul(P(-lo, 1), P(-hi, 1)); ans = ev(g, k)

    def cnt(t):            # 원 (x − a0)^2 + (y − b0)^2 = rad^2 과 직선 y = t 의 교점의 개수
        d = rad * rad - (F(t) - b0) ** 2
        return 2 if d > 0 else 1 if d == 0 else 0
    e = F(1, 1000)
    for t0 in (lo, hi):
        assert cnt(t0) == 1 and {cnt(t0 - e), cnt(t0 + e)} == {0, 2}
        for gg in (g, add(g, P(1))):             # g(t0) = 0 일 때만 곱이 연속
            vals = {cnt(t0 - e) * ev(gg, t0), cnt(t0) * ev(gg, t0), cnt(t0 + e) * ev(gg, t0)}
            assert (len(vals) == 1) == (gg is g)
    assert all(cnt(F(lo) + F(i, 7)) == 2 for i in range(1, 14 * rad)) and cnt(lo - 1) == 0 and cnt(hi + 1) == 0
    circ = "(%s)^2 + (%s)^2 = %d" % (lin("x", a0), lin("y", b0), rad * rad)
    circ = circ.replace("(x)^2", "x^2").replace("(y)^2", "y^2")
    prompt = ("실수 t에 대하여 원 %s 직선 y = t가 만나는 점의 개수를 f(t)라 하자. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 함수 f(t)를 t의 값의 범위에 따라 구하고, f(t)가 불연속인 t의 값을 모두 구하시오.\n"
              "(2) 최고차항의 계수가 1인 이차함수 g(t)에 대하여 함수 f(t)g(t)가 모든 실수 t에서 연속일 때, g(%s)의 값을 구하시오." % (jo(circ, "와", "과"), nn(k)))
    model = ("(1) 원의 중심 (%s, %s)과 직선 y = t 사이의 거리는 |%s|이고 반지름의 길이는 %d이다.\n"
             "%s < t < %s이면 f(t) = 2, t = %s 또는 t = %s이면 f(t) = 1, t < %s 또는 t > %s이면 f(t) = 0.\n"
             "t = %s에서 좌극한 0, 우극한 2이고 t = %s에서 좌극한 2, 우극한 0이므로 f(t)는 t = %s, t = %s에서 불연속이다.\n"
             "(2) f(t)g(t)가 t = %s에서 연속이려면 0 × g(%s) = 2 × g(%s) = 1 × g(%s)이어야 하므로 g(%s) = 0. 같은 방법으로 g(%s) = 0.\n"
             "g(t) = (%s)(%s)이므로 g(%s) = %s."
             % (nn(a0), nn(b0), lin("t", b0), rad, nn(lo), nn(hi), nn(lo), nn(hi), nn(lo), nn(hi), nn(lo), nn(hi), nn(lo), nn(hi),
                nn(lo), nn(lo), nn(lo), nn(lo), nn(lo), nn(hi), lin("t", lo), lin("t", hi), nn(k), nn(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) 불연속인 t = %s, %s (2) %s" % (plain(lo), plain(hi), plain(ans)), model=model, h=62,
                keyPoints=["f(t) = 2, 1, 0으로 나눔", "t = %s, %s에서 불연속" % (nn(lo), nn(hi)), "g(%s) = g(%s) = 0" % (nn(lo), nn(hi)), "g(%s) = %s" % (nn(k), nn(ans))],
                rubric=[{"text": "(1) %s < t < %s일 때 f(t) = 2, t = %s, %s일 때 f(t) = 1, 그 밖에는 f(t) = 0" % (nn(lo), nn(hi), nn(lo), nn(hi)), "points": 4},
                        {"text": "(1) 불연속인 t의 값 %s, %s" % (nn(lo), nn(hi)), "points": 2},
                        {"text": "(2) t = %s, t = %s에서 연속일 조건 g(%s) = 0, g(%s) = 0" % (nn(lo), nn(hi), nn(lo), nn(hi)), "points": 4},
                        {"text": "(2) g(t) = (%s)(%s)" % (lin("t", lo), lin("t", hi)), "points": 2},
                        {"text": "(2) g(%s) = %s" % (nn(k), nn(ans)), "points": 2}],
                topic="교점의 개수로 정의된 함수의 연속", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
