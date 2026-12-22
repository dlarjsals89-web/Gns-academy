#!/usr/bin/env python3
"""미적2-02 「급수」(c2-series) ② 연산 — 48문항, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
12유형 × 4문항: 부분합의 극한 · 부분분수 급수(이웃한 두 수) · 부분분수 급수(간격 2 이상) · 급수와 일반항 · 등비급수의 합(첫째항·공비) ·
∑c·r^n · 두 등비급수의 합 · 수렴 조건(정수의 개수) · 순환소수 · 합에서 공비·첫째항 · 수렴·발산 판정 · 짝수째·제곱 등비급수.
정답은 Fraction 으로 계산하고 부분합(직접 덧셈)으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from stage_common import run_calc
from c2ser_lib import *

META = dict(unit="c2-series", tag="미적2-02", title="급수", grade="기하·미적분2")
RS = geo_pair()


def A(x):
    return dict(answer=plain(x), accept=racc(x))


@fresh
def d1(r):
    a, c = r.choice([1, 2, 3, 4, 5, 6, 7]), r.choice([1, 2, 3, 4, 5])
    b, d = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([1, 2, 3, 5])
    if r.random() < 0.5:
        ans = F(a, c)
        assert abs(float(F(a * 10 ** 7 + b, c * 10 ** 7 + d)) - float(ans)) < 1e-5
        return dict(label="부분합이 S_{n} = [[%s/%s]]인 급수의 합" % (ln_(a, b), ln_(c, d)), **A(ans))
    ans = F(a, c)
    n = 10 ** 8
    assert abs(float(F(a * n * n + b, c * n * n + d * n)) - float(ans)) < 1e-5
    return dict(label="부분합이 S_{n} = [[%s/%s]]인 급수의 합" % (poly([(a, 2), (b, 0)], "n"), poly([(c, 2), (d, 1)], "n")), **A(ans))


@fresh
def d2(r):
    c, q = r.choice([1, 1, 2, 3, 4, 5, 6]), r.choice([0, 0, 1, 2, 3, 4])
    s, _ = tele(c, 1, q, 1)
    return dict(label="%s%s" % (SUM, tele_txt(c, 1, q, 1)), **A(s))


@fresh
def d3(r):
    c, p, q, k = r.choice([(1, 1, 0, 2), (2, 1, 0, 2), (1, 2, -1, 1), (2, 2, -1, 1), (1, 1, 1, 2), (1, 3, -2, 1), (3, 3, -2, 1), (4, 1, 0, 2), (1, 1, 0, 3), (3, 1, 0, 3), (1, 2, 0, 1), (4, 2, 0, 1),
                           (2, 1, 1, 2), (3, 1, 0, 2), (1, 1, 2, 2), (6, 1, 0, 3), (2, 1, 2, 2), (8, 2, 0, 1), (5, 2, -1, 1), (6, 3, -2, 1), (1, 2, 1, 1), (3, 2, 1, 1), (4, 2, 1, 1), (2, 2, 1, 1)])
    s, _ = tele(c, p, q, k)
    return dict(label="%s%s" % (SUM, tele_txt(c, p, q, k)), **A(s))


@fresh
def d4(r):
    c = r.choice([1, 2, 3, 4, 5, -1, -2, -3])
    m = r.choice([1, 1, 2, 3])
    p, q = r.choice([1, 2, 3, 4, -1, -2]), r.choice([-3, -1, 1, 2, 5])
    inner = "%sa_{n} %s %d" % ("" if m == 1 else m, M if c > 0 else "+", abs(c) * m)
    ans = p * c + q
    tgt = "%sa_{n} %s %d" % ({1: "", -1: M}.get(p, N(p)), "+" if q > 0 else M, abs(q))
    return dict(label="%s(%s)%s 수렴할 때, %s(%s)의 값" % (SUM, inner, jo(str(abs(c) * m), "이", "가"), LIMN, tgt), **A(ans))


@fresh
def d5(r):
    a, rt = r.choice([1, 2, 3, 4, 5, 6, 8, 9, 10, 12, -2, -3, -6]), r.choice(RS)
    return dict(label="첫째항이 %s, 공비가 %s인 등비급수의 합" % (N(a), N(rt)), **A(geo(a, rt)))


@fresh
def d6(r):
    c, rt = r.choice([1, 1, 2, 3, 4, 5, 6]), r.choice(RS)
    k = r.randrange(3)
    if k == 0:
        return dict(label="%s%s%s" % (SUM, "" if c == 1 else "%d × " % c, pw(rt)), **A(geo(c * rt, rt)))
    if k == 1:
        return dict(label="%s%s%s" % (SUM, "" if c == 1 else "%d × " % c, pw(rt, "n−1")), **A(geo(c, rt)))
    return dict(label="%s%s%s" % (SUM, "" if c == 1 else "%d × " % c, pw(rt, "n+1")), **A(geo(c * rt * rt, rt)))


TRI = [(1, 2, 3), (1, 2, 4), (2, 3, 4), (1, 3, 4), (2, 3, 5), (1, 2, 5), (2, 3, 6), (1, 3, 5), (3, 4, 5), (1, 2, 6), (1, 4, 5), (2, 4, 5), (1, 3, 6), (3, 4, 6), (2, 5, 6), (1, 5, 6), (2, 3, 7), (3, 5, 7)]


@fresh
def d7(r):
    a, b, c = r.choice(TRI)
    sg_ = r.choice([1, -1])
    s = geo(F(a, c), F(a, c)) + sg_ * geo(F(b, c), F(b, c))
    assert abs(psum(lambda n: (a ** n + sg_ * b ** n) / c ** n, 700) - float(s)) < 1e-9
    num = "%s %s %d^n" % ("1" if a == 1 else "%d^n" % a, "+" if sg_ > 0 else M, b)
    return dict(label="%s[[%s/%d^n]]" % (SUM, num, c), **A(s))


@fresh
def d8(r):
    a, b = r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5]), r.choice([2, 3, 4, 5, 6])
    k = r.randrange(3)
    if k == 0:
        cnt = sum(1 for x in range(-60, 61) if abs(F(x - a, b)) < 1)
        assert cnt == 2 * b - 1
        return dict(label="%s([[%s/%d]])^n이 수렴하도록 하는 정수 x의 개수" % (SUM, poly([(1, 1), (-a, 0)]), b), answer=str(cnt), accept=["%d개" % cnt])
    if k == 1:
        # 공비 (2x − a)/b : −b < 2x − a < b
        cnt = sum(1 for x in range(-60, 61) if abs(F(2 * x - a, b)) < 1)
        return dict(label="%s([[%s/%d]])^n이 수렴하도록 하는 정수 x의 개수" % (SUM, poly([(2, 1), (-a, 0)]), b), answer=str(cnt), accept=["%d개" % cnt])
    # 첫째항 x, 공비 (x−a)/b : x = 0 이거나 |공비| < 1
    cnt = sum(1 for x in range(-60, 61) if x == 0 or abs(F(x - a, b)) < 1)
    return dict(label="%sx([[%s/%d]])^(n−1)이 수렴하도록 하는 정수 x의 개수" % (SUM, poly([(1, 1), (-a, 0)]), b), answer=str(cnt), accept=["%d개" % cnt])


@fresh
def d9(r):
    k = r.randrange(3)
    if k == 0:
        txt, v = rec(r.choice("12345678"))
    elif k == 1:
        txt, v = rec(r.choice(["12", "27", "36", "45", "18", "63", "54", "81", "15", "24", "07", "21", "03", "72", "09", "42"]))
    else:
        txt, v = rec(r.choice("12345678"), r.choice("123456789"))
    return dict(label="순환소수 %s (기약분수로)" % txt, answer=plain(v), accept=[fs(v)])


@fresh
def d10(r):
    while True:
        a, rt = r.choice([1, 2, 3, 4, 5, 6, 8, 9, 10]), r.choice(RS)
        s = geo(a, rt)
        if s.denominator <= 9:
            break
    if r.random() < 0.5:
        assert 1 - F(a) / s == rt
        return dict(label="첫째항이 %d이고 합이 %s인 등비급수의 공비" % (a, fs(s)), **A(rt))
    return dict(label="공비가 %s이고 합이 %s인 등비급수의 첫째항" % (N(rt), fs(s)), **A(a))


@fresh
def d11(r):
    """수렴하면 합, 발산하면 '발산'"""
    k = r.randrange(4)
    tail = " (수렴하면 합, 발산하면 '발산')"
    if k == 0:
        a, c = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 5])
        b, d = r.choice([-1, 1, 2, 3]), r.choice([1, 2, 3])
        assert F(a, c) != 0
        return dict(label="%s[[%s/%s]]%s" % (SUM, ln_(a, b), ln_(c, d), tail), answer="발산", accept=[])
    if k == 1:
        rt = r.choice([F(3, 2), F(-3, 2), F(4, 3), F(2), F(-2), F(5, 4), F(-1), F(1), F(5, 3)])
        c = r.choice([1, 2, 3])
        assert abs(rt) >= 1
        return dict(label="%s%s%s%s" % (SUM, "" if c == 1 else "%d × " % c, pw(rt), tail), answer="발산", accept=[])
    if k == 2:
        rt = r.choice(RS)
        c = r.choice([1, 2, 3, 5])
        return dict(label="%s%s%s%s" % (SUM, "" if c == 1 else "%d × " % c, pw(rt), tail), **A(geo(c * rt, rt)))
    c, q = r.choice([1, 2, 3, 4]), r.choice([0, 1, 2])
    s, _ = tele(c, 1, q, 1)
    return dict(label="%s%s%s" % (SUM, tele_txt(c, 1, q, 1), tail), **A(s))


@fresh
def d12(r):
    a, rt = r.choice([1, 2, 3, 4, 6]), r.choice(RS)
    k = r.randrange(3)
    head = "첫째항이 %d, 공비가 %s인 등비수열 {a_{n}}에 대하여 " % (a, N(rt))
    if k == 0:
        s = geo(a * rt, rt * rt)
        assert abs(psum(lambda n: float(a) * float(rt) ** (2 * n - 1), 400) - float(s)) < 1e-9
        return dict(label=head + "%sa_{2n}" % SUM, **A(s))
    if k == 1:
        s = geo(a * a, rt * rt)
        assert abs(psum(lambda n: (float(a) * float(rt) ** (n - 1)) ** 2, 400) - float(s)) < 1e-9
        return dict(label=head + "%sa_{n}^2" % SUM, **A(s))
    s = geo(a, rt * rt)
    assert abs(psum(lambda n: float(a) * float(rt) ** (2 * n - 2), 400) - float(s)) < 1e-9
    return dict(label=head + "%sa_{2n−1}" % SUM, **A(s))


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
