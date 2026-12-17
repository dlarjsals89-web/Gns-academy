#!/usr/bin/env python3
"""대수-08 수학적 귀납법 (s-induct) ② 연산 20회분 — 48문항: 귀납적으로 정의된 수열의 몇째 항 구하기 (Q팀 2026-12-18).
등차·등비형 → 이웃한 세 항 → a_{n+1} = a_{n} + f(n) → a_{n+1} = a_{n}f(n) → a_{n+1} = pa_{n} + q → 피보나치형·주기형 → 응용.
모든 정답은 정의대로 차례로 계산(Fraction)해서 구한다. 같은 종류의 칸은 범위·모양을 나눠 한 장에 같은 문제가 두 번 나오지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import *

META = dict(unit="s-induct", tag="대수-08", title="수학적 귀납법", grade="대수")


def sg(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def P(v):
    return "(−%d)" % -v if v < 0 else str(v)


def run1(a1, step, t):
    """a_{1} 과 a_{n+1} = step(a_{n}, n) 으로 a_{t}"""
    x = F(a1)
    for n in range(1, t):
        x = F(step(x, n))
    return x


def run2(a1, a2, step, t):
    """a_{1}, a_{2} 와 a_{n+2} = step(a_{n}, a_{n+1}, n) 으로 a_{t}"""
    s = [F(a1), F(a2)]
    while len(s) < t:
        n = len(s) - 1
        s.append(F(step(s[n - 1], s[n], n)))
    return s[t - 1]


def out(label, v):
    v = F(v)
    label = label.replace("= -", "= −")
    return dict(label=label, answer=plain(v), accept=([fs(v)] if v.denominator > 1 else []) + ([plain(v).replace("-", "−")] if v < 0 else []))


def g_ap(lo, hi, form):
    def g(r):
        a1, d, t = r.randint(-5, 9), r.choice([x for x in range(-6, 9) if x]), r.randint(lo, hi)
        rule = "a_{n+1} = a_{n} %s" % sg(d) if form == 0 else "a_{n+1} − a_{n} = %d" % d
        return out("a_{1} = %d, %s일 때 a_{%d}" % (a1, rule, t), run1(a1, lambda x, n: x + d, t))
    return g


def g_gp(kind):
    def g(r):
        if kind == 0:
            a1, t = r.randint(1, 5), r.randint(4, 7); q = 2
        elif kind == 1:
            a1, t = r.randint(1, 4), r.randint(3, 5); q = 3
        elif kind == 2:
            a1, t = r.randint(1, 4), r.randint(4, 7); q = -2
        else:
            t = r.randint(3, 6); a1 = 2 ** r.randint(t, 8); q = F(1, 2)
        qs = "[[1/2]]" if q == F(1, 2) else P(q) if q < 0 else str(q)
        return out("a_{1} = %d, a_{n+1} = %sa_{n}일 때 a_{%d}" % (a1, qs, t), run1(a1, lambda x, n: q * x, t))
    return g


def g_three_ap(lo, hi):
    def g(r):
        a1, d, t = r.randint(-5, 9), r.choice([x for x in range(-5, 7) if x]), r.randint(lo, hi)
        a2 = a1 + d
        return out("a_{1} = %d, a_{2} = %d, 2a_{n+1} = a_{n} + a_{n+2}일 때 a_{%d}" % (a1, a2, t), run2(a1, a2, lambda x, y, n: 2 * y - x, t))
    return g


def g_three_gp(kind):
    def g(r):
        q = [2, 3, -2, 2][kind]
        a1 = r.randint(1, 3); t = r.randint(4, 6) if q != 3 else r.randint(3, 5)
        if kind == 3:
            a1 = r.choice([1, 2, 3]) * 16; q = F(1, 2); t = r.randint(3, 6)
        a2 = a1 * q
        return out("a_{1} = %s, a_{2} = %s, (a_{n+1})^2 = a_{n}a_{n+2}일 때 a_{%d}" % (plain(a1), plain(a2) if a2 > 0 else "−%s" % plain(-a2), t),
                   run2(a1, a2, lambda x, y, n: y * y / x, t))
    return g


def g_add(kind):
    def g(r):
        a1 = r.randint(1, 6)
        if kind == 0:
            t = r.randint(4, 6); f, ft = (lambda n: n), "n"
        elif kind == 1:
            t = r.randint(4, 6); f, ft = (lambda n: 2 * n), "2n"
        elif kind == 2:
            t = r.randint(4, 6); f, ft = (lambda n: 2 * n + 1), "2n + 1"
        else:
            t = r.randint(4, 7); f, ft = (lambda n: 2 ** n), "2^n"
        return out("a_{1} = %d, a_{n+1} = a_{n} + %s일 때 a_{%d}" % (a1, ft, t), run1(a1, lambda x, n: x + f(n), t))
    return g


def g_add_big(kind):
    def g(r):
        a1, t = r.randint(1, 9), r.randint(10, 20)
        f, ft = [((lambda n: n), "n"), ((lambda n: 2 * n - 1), "2n − 1"), ((lambda n: 3 * n), "3n"), ((lambda n: n + 1), "n + 1")][kind]
        return out("a_{1} = %d, a_{n+1} − a_{n} = %s일 때 a_{%d}" % (a1, ft, t), run1(a1, lambda x, n: x + f(n), t))
    return g


def g_mul(kind):
    def g(r):
        a1 = r.randint(1, 6)
        if kind == 0:
            t = r.randint(5, 20); f, ft = (lambda n: F(n + 1, n)), "[[n + 1/n]]"
        elif kind == 1:
            t = r.randint(5, 20); f, ft = (lambda n: F(n, n + 1)), "[[n/n + 1]]"
        elif kind == 2:
            t = r.randint(3, 5); f, ft = (lambda n: 2 ** n), "2^n"
        else:
            t = r.randint(4, 10); f, ft = (lambda n: F(n + 2, n)), "[[n + 2/n]]"
        return out("a_{1} = %d, a_{n+1} = %sa_{n}일 때 a_{%d}" % (a1, ft, t), run1(a1, lambda x, n: f(n) * x, t))
    return g


def g_lin(kind):
    def g(r):
        p, q = [(2, 1), (2, -1), (3, -1), (3, 2)][kind]
        a1 = r.randint(1, 4) if q != -1 else r.randint(2, 5)
        t = r.randint(4, 6) if p == 2 else r.randint(4, 5)
        return out("a_{1} = %d, a_{n+1} = %da_{n} %s일 때 a_{%d}" % (a1, p, sg(q), t), run1(a1, lambda x, n: p * x + q, t))
    return g


def g_fib(kind):
    def g(r):
        a1, a2 = r.randint(1, 5), r.randint(1, 6)
        if kind == 0:
            t = r.randint(6, 8); return out("a_{1} = %d, a_{2} = %d, a_{n+2} = a_{n+1} + a_{n}일 때 a_{%d}" % (a1, a2, t), run2(a1, a2, lambda x, y, n: x + y, t))
        if kind == 1:
            t = r.randint(5, 7); return out("a_{1} = %d, a_{2} = %d, a_{n+2} = a_{n+1} + 2a_{n}일 때 a_{%d}" % (a1, a2, t), run2(a1, a2, lambda x, y, n: y + 2 * x, t))
        if kind == 2:
            t = r.randint(20, 40); return out("a_{1} = %d, a_{2} = %d, a_{n+2} = a_{n+1} − a_{n}일 때 a_{%d}" % (a1, a2, t), run2(a1, a2, lambda x, y, n: y - x, t))
        t = r.randint(5, 7); return out("a_{1} = %d, a_{2} = %d, a_{n+2} = 2a_{n+1} + a_{n}일 때 a_{%d}" % (a1, a2, t), run2(a1, a2, lambda x, y, n: 2 * y + x, t))
    return g


def g_per(kind):
    def g(r):
        t = r.randint(20, 60)
        if kind == 0:
            a1 = r.choice([2, 3, -1]); return out("a_{1} = %s, a_{n+1} = [[1/1 − a_{n}]]일 때 a_{%d}" % (str(a1).replace("-", "−"), t), run1(a1, lambda x, n: 1 / (1 - x), t))
        if kind == 1:
            t = r.randint(5, 30); return out("a_{1} = 1, a_{n+1} = [[a_{n}/1 + a_{n}]]일 때 a_{%d}" % t, run1(1, lambda x, n: x / (1 + x), t))
        if kind == 2:
            t = r.randint(5, 30); return out("a_{1} = 1, a_{n+1} = [[a_{n}/1 + 2a_{n}]]일 때 a_{%d}" % t, run1(1, lambda x, n: x / (1 + 2 * x), t))
        a1 = r.randint(2, 6); return out("a_{1} = %d, a_{n+1} = [[1/a_{n}]]일 때 a_{%d}" % (a1, t), run1(a1, lambda x, n: 1 / x, t))
    return g


def g_hard(kind):
    def g(r):
        if kind == 0:
            t = r.randint(5, 30); return out("a_{1} = 1, a_{n+1} = a_{n} + [[1/n(n + 1)]]일 때 a_{%d}" % t, run1(1, lambda x, n: x + F(1, n * (n + 1)), t))
        if kind == 1:
            t = r.randint(5, 8); return out("a_{1} = 1, a_{n+1} = a_{n} + n^2일 때 a_{%d}" % t, run1(1, lambda x, n: x + n * n, t))
        if kind == 2:
            a1, t = r.randint(2, 4), r.randint(5, 7); return out("a_{1} = %d, a_{n+1} = 3a_{n} − 2일 때 a_{%d}" % (a1, t), run1(a1, lambda x, n: 3 * x - 2, t))
        a1, t = r.randint(1, 3), r.randint(4, 6); return out("a_{1} = %d, a_{n+1} = 2a_{n} + 2^n일 때 a_{%d}" % (a1, t), run1(a1, lambda x, n: 2 * x + 2 ** n, t))
    return g


def g_inv(kind):
    """a_{n} = T 가 되는 n (차례로 계산해 처음 만나는 n, 하나뿐인지 확인)"""
    def g(r):
        if kind == 0:
            a1, d = r.randint(1, 9), r.randint(2, 7); st = lambda x, n: x + d; rule = "a_{n+1} = a_{n} + %d" % d; n0 = r.randint(8, 30)
        elif kind == 1:
            a1, q = r.randint(1, 5), r.choice([2, 3]); st = lambda x, n: q * x; rule = "a_{n+1} = %da_{n}" % q; n0 = r.randint(4, 7 if q == 2 else 5)
        elif kind == 2:
            a1 = r.randint(1, 5); st = lambda x, n: x + 2 * n; rule = "a_{n+1} = a_{n} + 2n"; n0 = r.randint(5, 12)
        else:
            a1, d = r.randint(50, 99), r.randint(2, 6); st = lambda x, n: x - d; rule = "a_{n+1} = a_{n} − %d" % d; n0 = r.randint(6, 15)
        seq = [F(a1)]
        for n in range(1, 80):
            seq.append(F(st(seq[-1], n)))
        T = seq[n0 - 1]
        assert [i + 1 for i, v in enumerate(seq) if v == T] == [n0]
        return dict(label="a_{1} = %d, %s일 때 a_{n} = %s인 n" % (a1, rule, plain(T).replace("-", "−")), answer=str(n0), accept=[])
    return g


GENS = ([g_ap(5, 8, 0), g_ap(9, 14, 0), g_ap(15, 25, 1), g_ap(26, 40, 1)] + [g_gp(i) for i in range(4)] +
        [g_three_ap(5, 8), g_three_ap(9, 14), g_three_ap(15, 22), g_three_ap(23, 30)] + [g_three_gp(i) for i in range(4)] + [g_inv(i) for i in range(4)] +
        [g_add(i) for i in range(4)] + [g_add_big(i) for i in range(4)] + [g_mul(i) for i in range(4)] + [g_lin(i) for i in range(4)] +
        [g_fib(i) for i in range(4)] + [g_per(i) for i in range(4)] + [g_hard(i) for i in range(4)])
assert len(GENS) == 48

if __name__ == "__main__":
    run_calc(META, GENS)
