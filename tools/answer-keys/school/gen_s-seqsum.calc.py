#!/usr/bin/env python3
"""대수-07 여러 가지 수열 (s-seqsum) ② 연산 20회분 — 48문항, 쉬운 것 → 어려운 것 (Q팀 2026-12-18).
∑ 계산 · 거듭제곱의 합 · 등비 꼴 합 · 아래끝이 1이 아닌 합 · 분수 꼴 · 무리식 꼴 · 계차수열 · S_n 과 a_n.
같은 종류가 이어지는 칸은 상한 범위를 서로 겹치지 않게 나눠 한 장에 같은 문제가 두 번 나오지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import *

META = dict(unit="s-seqsum", tag="대수-07", title="여러 가지 수열", grade="대수")


def SIG(hi, v="k", lo=1):
    return "∑_{%s=%s}^{%s}" % (v, lo, hi)


def sg(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def lin(a, b, x="k"):
    return ("%s" % x if a == 1 else "%d%s" % (a, x)) + ("" if b == 0 else " " + sg(b))


def out(label, v):
    v = F(v)
    return dict(label=label, answer=plain(v), accept=[fs(v)] if v.denominator > 1 else [])


S = lambda lo, hi, f: sum(F(f(k)) for k in range(lo, hi + 1))


def g_const(lo, hi):
    def g(r):
        m, c = r.randint(lo, hi), r.randint(2, 9)
        return out("%s %d" % (SIG(m), c), S(1, m, lambda k: c))
    return g


def g_k(lo, hi):
    def g(r):
        m = r.randint(lo, hi)
        return out("%s k" % SIG(m), S(1, m, lambda k: k))
    return g


def g_lin(lo, hi):
    def g(r):
        m, a, b = r.randint(lo, hi), r.randint(2, 5), r.choice([x for x in range(-6, 7) if x])
        return out("%s (%s)" % (SIG(m), lin(a, b)), S(1, m, lambda k: a * k + b))
    return g


def g_sq(lo, hi):
    def g(r):
        m = r.randint(lo, hi)
        return out("%s k^2" % SIG(m), S(1, m, lambda k: k * k))
    return g


def g_cube(lo, hi):
    def g(r):
        m = r.randint(lo, hi)
        return out("%s k^3" % SIG(m), S(1, m, lambda k: k ** 3))
    return g


def g_quad(kind):
    def g(r):
        m, a, b = r.randint(5, 12), r.randint(1, 4), r.randint(1, 4)
        if kind == 0:
            return out("%s k(k + %d)" % (SIG(m), a), S(1, m, lambda k: k * (k + a)))
        if kind == 1:
            return out("%s (k + %d)(k − %d)" % (SIG(m), a, b), S(1, m, lambda k: (k + a) * (k - b)))
        if kind == 2:
            return out("%s (k + %d)^2" % (SIG(m), a), S(1, m, lambda k: (k + a) ** 2))
        return out("%s (2k^2 − %sk)" % (SIG(m), "" if a == 1 else a), S(1, m, lambda k: 2 * k * k - a * k))
    return g


def g_geo(kind):
    def g(r):
        if kind == 0:
            m = r.randint(3, 10); return out("%s 2^k" % SIG(m), S(1, m, lambda k: 2 ** k))
        if kind == 1:
            m = r.randint(2, 6); return out("%s 3^k" % SIG(m), S(1, m, lambda k: 3 ** k))
        if kind == 2:
            m = r.randint(3, 9); return out("%s 2^(k−1)" % SIG(m), S(1, m, lambda k: 2 ** (k - 1)))
        m = r.randint(3, 8); return out("%s (2^k + k)" % SIG(m), S(1, m, lambda k: 2 ** k + k))
    return g


def g_low(kind):
    def g(r):
        L = r.randint(3, 8); U = L + r.randint(4, 12)
        if kind == 0:
            return out("%s k" % SIG(U, "k", L), S(L, U, lambda k: k))
        if kind == 1:
            return out("%s k^2" % SIG(U, "k", L), S(L, U, lambda k: k * k))
        if kind == 2:
            return out("%s (2k − 1)" % SIG(U, "k", L), S(L, U, lambda k: 2 * k - 1))
        c = r.randint(2, 9)
        return out("%s %d" % (SIG(U, "k", L), c), S(L, U, lambda k: c))
    return g


def g_frac(kind):
    def g(r):
        m = r.randint(5, 30)
        if kind == 0:
            return out("%s [[1/k(k + 1)]]" % SIG(m), S(1, m, lambda k: F(1, k * (k + 1))))
        if kind == 1:
            return out("%s [[1/(k + 1)(k + 2)]]" % SIG(m), S(1, m, lambda k: F(1, (k + 1) * (k + 2))))
        if kind == 2:
            return out("%s [[1/(2k − 1)(2k + 1)]]" % SIG(m), S(1, m, lambda k: F(1, (2 * k - 1) * (2 * k + 1))))
        m = r.randint(4, 10)
        return out("%s [[1/k(k + 2)]]" % SIG(m), S(1, m, lambda k: F(1, k * (k + 2))))
    return g


def rt_sum(f, n):
    """무리식 합을 실수로 계산해 정수/반정수로 확인"""
    s = sum(f(k) for k in range(1, n + 1))
    v = F(round(s * 2), 2)
    assert abs(float(v) - s) < 1e-9
    return v


def g_root(kind):
    def g(r):
        if kind == 0:
            s = r.randint(3, 12); N = s * s - 1
            return out("%s [[1/√{k} + √{k + 1}]]" % SIG(N), rt_sum(lambda k: 1 / (k ** .5 + (k + 1) ** .5), N))
        if kind == 1:
            s = r.randint(3, 10); N = s * s - 4
            return out("%s [[1/√{k + 3} + √{k + 4}]]" % SIG(N), rt_sum(lambda k: 1 / ((k + 3) ** .5 + (k + 4) ** .5), N))
        if kind == 2:
            s = r.randint(3, 12); N = s * s - 1
            return out("%s (√{k + 1} − √{k})" % SIG(N), rt_sum(lambda k: (k + 1) ** .5 - k ** .5, N))
        s = r.choice([3, 5, 7, 9, 11]); N = (s * s - 1) // 2
        return out("%s [[1/√{2k − 1} + √{2k + 1}]]" % SIG(N), rt_sum(lambda k: 1 / ((2 * k - 1) ** .5 + (2 * k + 1) ** .5), N))
    return g


def g_diff(kind):
    def g(r):
        a1, t = r.randint(1, 9), r.randint(6, 12)
        if kind == 0:
            p, q = r.randint(1, 3), r.randint(0, 4); b = lambda n: p * n + q; bt = lin(p, q, "n")
        elif kind == 1:
            p, q = r.randint(2, 4), r.randint(-3, 0); b = lambda n: p * n + q; bt = lin(p, q, "n")
        elif kind == 2:
            b = lambda n: 2 ** n; bt = "2^n"; t = r.randint(5, 9)
        else:
            c = r.randint(1, 3); b = lambda n: 3 * n * n if c == 3 else n * n + c; bt = "3n^2" if c == 3 else "n^2 + %d" % c; t = r.randint(5, 8)
        x = a1
        for n in range(1, t):
            x += b(n)
        return out("계차수열이 b_{n} = %s, a_{1} = %d일 때 a_{%d}" % (bt, a1, t), x)
    return g


def g_last(kind):
    def g(r):
        if kind == 0:
            p, t = r.randint(1, 6), r.randint(5, 15)
            Sf = lambda n: n * n + p * n
            return out("S_{n} = n^2 + %sn일 때 a_{%d}" % ("" if p == 1 else p, t), Sf(t) - Sf(t - 1))
        if kind == 1:
            c, t = r.randint(1, 5), r.randint(4, 8)
            Sf = lambda n: 2 ** n - c
            return out("S_{n} = 2^n − %d일 때 a_{%d}" % (c, t), Sf(t) - Sf(t - 1))
        if kind == 2:
            m = r.randint(4, 10)
            return out("%s (%s j)" % (SIG(m), SIG("k", "j")), sum(F(j) for k in range(1, m + 1) for j in range(1, k + 1)))
        m = r.randint(4, 15)
        return out("%s (−1)^k k" % SIG(2 * m), S(1, 2 * m, lambda k: (-1) ** k * k))
    return g


GENS = ([g_const(5, 9), g_const(10, 14), g_const(15, 19), g_const(20, 25)] +
        [g_k(5, 10), g_k(11, 20), g_k(21, 30), g_k(31, 50)] +
        [g_lin(4, 7), g_lin(8, 11), g_lin(12, 15), g_lin(16, 20)] +
        [g_sq(4, 6), g_sq(7, 9), g_sq(10, 12), g_sq(13, 20)] +
        [g_cube(3, 5), g_cube(6, 8), g_cube(9, 11), g_cube(12, 15)] +
        [g_quad(i) for i in range(4)] + [g_geo(i) for i in range(4)] + [g_low(i) for i in range(4)] +
        [g_frac(i) for i in range(4)] + [g_root(i) for i in range(4)] + [g_diff(i) for i in range(4)] + [g_last(i) for i in range(4)])
assert len(GENS) == 48

if __name__ == "__main__":
    run_calc(META, GENS)
