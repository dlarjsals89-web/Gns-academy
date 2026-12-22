#!/usr/bin/env python3
"""미적2-02 「급수」(c2-series) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2팀, 2026-12-22).
범위(2022 개정 미적분Ⅱ): 급수의 뜻과 부분합, 급수의 수렴·발산, 급수와 일반항 사이의 관계, 급수의 성질, 등비급수의 수렴 조건과 합, 순환소수.
정답은 Fraction 으로 계산하고 부분합(직접 덧셈)으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from stage_common import run_concept
from c2ser_lib import *

META = dict(unit="c2-series", tag="미적2-02", title="급수", grade="기하·미적분2")
RS = geo_pair()


def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="수열 {a_{n}}의 각 항을 덧셈 기호로 연결한 식 a_{1} + a_{2} + a_{3} + ⋯ 을 ( )라 한다.", answer="급수", accept=["무한급수"], topic="급수의 뜻")
    if k == 1:
        return dict(prompt="급수에서 첫째항부터 제n항까지의 합 S_{n}을 이 급수의 제n항까지의 ( )이라 한다.", answer="부분합", accept=[], topic="부분합")
    return dict(prompt="급수 %sa_{n}의 합은 부분합 S_{n}에 대하여 %s( )의 값이다. (기호로)" % (SUM, LIMN), answer="S_n", accept=["S_{n}", "Sn", "Sₙ"], topic="급수의 합")


def f2(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="급수의 부분합의 수열 {S_{n}}이 S에 수렴할 때, S를 이 급수의 ( )이라 한다.", answer="합", accept=["급수의 합"], topic="급수의 수렴")
    if k == 1:
        return dict(prompt="급수의 부분합의 수열 {S_{n}}이 발산하면 이 급수는 ( )한다고 한다.", answer="발산", accept=[], topic="급수의 발산")
    return dict(prompt="급수의 부분합의 수열 {S_{n}}이 수렴하면 이 급수는 ( )한다고 한다.", answer="수렴", accept=[], topic="급수의 수렴")


def f3(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="급수 %sa_{n}이 수렴하면 %sa_{n} = ( )이다." % (SUM, LIMN), answer="0", accept=[], topic="급수와 일반항")
    if k == 1:
        return dict(prompt="%sa_{n} ≠ 0이면 급수 %sa_{n}은 ( )한다." % (LIMN, SUM), answer="발산", accept=[], topic="급수와 일반항")
    return dict(prompt="'%sa_{n} = 0이면 급수 %sa_{n}은 수렴한다.'는 ( )이다. (참, 거짓)" % (LIMN, SUM), answer="거짓", accept=["×", "X", "x"], topic="급수와 일반항",
                why="반례: a_{n} = √{n + 1} − √{n}은 0으로 수렴하지만 부분합 √{n + 1} − 1은 발산한다.")


def f4(r):
    a, c = r.choice([1, 2, 3, 4, 5, 6]), r.choice([1, 2, 3, 4])
    b, d = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([1, 2, 3, 5])
    ans = F(a, c)
    assert abs(float(F(a * 10 ** 7 + b, c * 10 ** 7 + d)) - float(ans)) < 1e-5
    return dict(prompt="부분합이 S_{n} = [[%s/%s]]인 급수 %sa_{n}의 합은 ( )이다." % (ln_(a, b), ln_(c, d), SUM),
                answer=plain(ans), accept=racc(ans), topic="부분합과 급수의 합")


def f5(r):
    c, q = r.choice([1, 1, 2, 3, 4, 6]), r.choice([0, 0, 1, 2, 3])
    s, SN = tele(c, 1, q, 1)
    if r.random() < 0.5:
        return dict(prompt="급수 %s%s의 합은 ( )이다." % (SUM, tele_txt(c, 1, q, 1)), answer=plain(s), accept=racc(s), topic="부분분수로 구하는 급수의 합",
                    why="[[1/AB]] = [[1/B − A]]([[1/A]] − [[1/B]])로 나누면 부분합이 정리된다.")
    # 부분합의 꼴: S_n = c(1/(q+1) − 1/(n+q+1))
    assert SN(5) == c * (F(1, q + 1) - F(1, 5 + q + 1))
    return dict(prompt="급수 %s%s의 부분합이 S_{n} = %s − [[%d/A]]일 때, A = ( )이다." % (SUM, tele_txt(c, 1, q, 1), fs(F(c, q + 1)), c),
                answer=ln_(1, q + 1), accept=[ln_(1, q + 1).replace(" ", ""), "%d + n" % (q + 1), "%d+n" % (q + 1)], topic="부분분수와 부분합")


def f6(r):
    c, p, q, k = r.choice([(1, 1, 0, 2), (2, 1, 0, 2), (1, 2, -1, 1), (2, 2, -1, 1), (1, 1, 1, 2), (1, 3, -2, 1), (3, 3, -2, 1), (4, 1, 0, 2), (1, 1, 0, 3), (3, 1, 0, 3), (1, 2, 0, 1), (4, 2, 0, 1), (2, 1, 1, 2), (3, 1, 0, 2), (1, 1, 2, 2), (6, 1, 0, 3), (2, 1, 2, 2), (8, 2, 0, 1), (5, 2, -1, 1), (6, 3, -2, 1), (1, 2, 1, 1), (3, 2, 1, 1)])
    s, SN = tele(c, p, q, k)
    return dict(prompt="급수 %s%s의 합은 ( )이다." % (SUM, tele_txt(c, p, q, k)), answer=plain(s), accept=racc(s), topic="부분분수로 구하는 급수의 합")


def f7(r):
    c = r.choice([1, 2, 3, 4, 5, -1, -2])
    p, q = r.choice([1, 2, 3, 4]), r.choice([-3, -1, 0, 1, 2, 5])
    k = r.randrange(2)
    if k == 0:
        inner = "a_{n} %s %d" % (M if c > 0 else "+", abs(c))
        lim_a = F(c)
    else:
        m = r.choice([2, 3])
        inner = "%da_{n} %s %d" % (m, M if c > 0 else "+", abs(c) * m)
        lim_a = F(c)
    ans = p * lim_a + q
    tgt = ("%sa_{n}" % ("" if p == 1 else p)) + ("" if q == 0 else (" %s %d" % ("+" if q > 0 else M, abs(q))))
    tgt = "(%s)" % tgt if q else tgt
    return dict(prompt="급수 %s(%s)%s 수렴할 때, %s%s = ( )이다." % (SUM, inner, jo(inner, "이", "가"), LIMN, tgt), answer=plain(ans), accept=racc(ans), topic="급수와 일반항",
                why="급수가 수렴하면 일반항의 극한이 0이므로 lim a_{n} = %s." % N(lim_a))


def f8(r):
    A, B = r.choice([2, 3, 4, 5, 6, -2]), r.choice([1, 3, 5, 7, -1, -3])
    p, q = r.choice([1, 2, 3, 4]), r.choice([-3, -2, -1, 2, 3])
    ans = p * A + q * B
    tgt = "%sa_{n} %s %sb_{n}" % ("" if p == 1 else p, "+" if q > 0 else M, "" if abs(q) == 1 else abs(q))
    return dict(prompt="%sa_{n} = %s, %sb_{n} = %s일 때, %s(%s) = ( )이다." % (SUM, N(A), SUM, N(B), SUM, tgt), answer=str(ans), accept=[N(ans)], topic="급수의 성질")


def f9(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="등비급수 %sar^(n−1) (a ≠ 0)은 ( )일 때 수렴한다. (r의 범위)" % SUM, answer="-1 < r < 1",
                    accept=["|r| < 1", "|r|<1", "−1 < r < 1", "-1<r<1", "−1<r<1"], wide=True, topic="등비급수의 수렴 조건")
    if k == 1:
        return dict(prompt="등비급수 %sar^(n−1)은 |r| < 1일 때 수렴하고, 합은 ( )이다." % SUM, answer="a/(1-r)",
                    accept=["[[a/1 − r]]", "a/(1−r)", "a/(1 - r)", "[[a/1-r]]"], wide=True, topic="등비급수의 합")
    return dict(prompt="등비급수 %sar^(n−1) (a ≠ 0)은 |r| ≥ 1일 때 ( )한다." % SUM, answer="발산", accept=[], topic="등비급수의 수렴 조건")


def f10(r):
    a, rt = r.choice([1, 2, 3, 4, 5, 6, 8, 9, 10, 12]), r.choice(RS)
    s = geo(a, rt)
    return dict(prompt="첫째항이 %d, 공비가 %s인 등비급수의 합은 ( )이다." % (a, N(rt)), answer=plain(s), accept=racc(s), topic="등비급수의 합")


def f11(r):
    c = r.choice([1, 1, 2, 3, 4, 5])
    rt = r.choice([x for x in RS])
    s = geo(c * rt, rt)
    return dict(prompt="%s%s%s = ( )이다." % (SUM, "" if c == 1 else "%d × " % c, pw(rt)), answer=plain(s), accept=racc(s), topic="등비급수의 합",
                why="첫째항 %s, 공비 %s인 등비급수." % (N(c * rt), N(rt)))


def f12(r):
    a, b, c = r.choice([(1, 2, 3), (1, 2, 4), (2, 3, 4), (1, 3, 4), (2, 3, 5), (1, 2, 5), (2, 3, 6), (1, 3, 5), (3, 4, 5), (1, 2, 6), (1, 4, 5), (2, 4, 5), (1, 3, 6), (3, 4, 6), (2, 5, 6), (1, 5, 6), (2, 3, 7), (3, 5, 7)])
    sgn_ = r.choice([1, -1])
    s = geo(F(a, c), F(a, c)) + sgn_ * geo(F(b, c), F(b, c))
    chk = psum(lambda n: (a ** n + sgn_ * b ** n) / c ** n, 600)
    assert abs(chk - float(s)) < 1e-9
    num = "%s %s %d^n" % ("1" if a == 1 else "%d^n" % a, "+" if sgn_ > 0 else M, b)
    return dict(prompt="%s[[%s/%d^n]] = ( )이다." % (SUM, num, c), answer=plain(s), accept=racc(s), topic="등비급수의 합",
                why="두 등비급수 ∑(%s)^n, ∑(%s)^n으로 나누어 계산한다." % (plain(F(a, c)), plain(F(b, c))))


def f13(r):
    a, b = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([2, 3, 4, 5])
    lo, hi = a - b, a + b
    cnt = sum(1 for x in range(-50, 51) if abs(F(x - a, b)) < 1)
    assert cnt == 2 * b - 1
    ratio = "[[%s/%d]]" % (poly([(1, 1), (-a, 0)]), b)
    if r.random() < 0.5:
        return dict(prompt="%s(%s)^n이 수렴하는 x의 값의 범위는 %s < x < ( )이다." % (SUM, ratio, N(lo)), answer=str(hi), accept=[N(hi)], topic="등비급수의 수렴 조건",
                    why="−1 < %s < 1" % ratio)
    return dict(prompt="%s(%s)^n이 수렴하도록 하는 정수 x의 개수는 ( )이다." % (SUM, ratio), answer=str(cnt), accept=["%d개" % cnt], topic="등비급수의 수렴 조건",
                why="−1 < %s < 1에서 %s < x < %s" % (ratio, N(lo), N(hi)))


def f14(r):
    k = r.randrange(3)
    if k == 0:
        d = r.choice("12345678")
        txt, v = rec(d)
    elif k == 1:
        d = r.choice(["12", "27", "36", "45", "18", "63", "54", "81", "15", "24", "07", "21"])
        txt, v = rec(d)
    else:
        pre, d = r.choice("1234567"), r.choice("12345678")
        txt, v = rec(d, pre)
    return dict(prompt="순환소수 %s%s 기약분수로 나타내면 ( )이다." % (txt, "을" if d[-1] in "013678" else "를"),
                answer=plain(v), accept=[fs(v)], topic="순환소수와 등비급수")


def f15(r):
    while True:
        a, rt = r.choice([1, 2, 3, 4, 5, 6, 8]), r.choice(RS)
        s = geo(a, rt)
        if s.denominator <= 9:
            break
    if r.random() < 0.5:
        assert 1 - F(a) / s == rt
        return dict(prompt="첫째항이 %d인 등비급수의 합이 %s일 때, 공비는 ( )이다." % (a, fs(s)), answer=plain(rt), accept=racc(rt), topic="등비급수의 합",
                    why="[[%d/1 − r]] = %s" % (a, fs(s)))
    assert s * (1 - rt) == a
    return dict(prompt="공비가 %s인 등비급수의 합이 %s일 때, 첫째항은 ( )이다." % (N(rt), fs(s)), answer=str(a), accept=[], topic="등비급수의 합", why="a = S(1 − r)")


# ------------------------------------------------------------------ 서술형
def e1(r):
    c, p, q, k = r.choice([(1, 1, 0, 1), (2, 1, 0, 1), (1, 1, 1, 1), (3, 1, 1, 1), (1, 2, -1, 1), (2, 2, -1, 1), (1, 1, 2, 1), (4, 2, -1, 1), (1, 3, -2, 1), (3, 3, -2, 1), (2, 1, 2, 1), (6, 1, 1, 1),
                           (5, 1, 0, 1), (1, 2, 1, 1), (2, 2, 1, 1), (6, 3, -2, 1)])
    s, SN = tele(c, p, q, k)
    A, B = fac(p, q), fac(p, q + p)
    co_ = F(c, p)
    lead = "" if co_ == 1 else fs(co_)
    first = fs(F(1, p + q))
    sn = "%s(%s − [[1/%s]])" % (lead, first, ln_(p, q + p)) if lead else "%s − [[1/%s]]" % (first, ln_(p, q + p))
    assert SN(9) == co_ * (F(1, p + q) - F(1, 9 * p + q + p))
    part = "%s([[1/%s]] − [[1/%s]])" % (lead, ln_(p, q), ln_(p, q + p)) if lead else "[[1/%s]] − [[1/%s]]" % (ln_(p, q), ln_(p, q + p))
    return dict(prompt="급수 %s%s의 제n항까지의 부분합 S_{n}을 구하고, 이 급수의 합을 구하시오." % (SUM, tele_txt(c, p, q, k)),
                model="일반항을 부분분수로 나누면 [[%d/%s%s]] = %s. 차례로 더하면 가운데 항이 모두 없어지므로 S_{n} = %s. 따라서 급수의 합은 %sS_{n} = %s." % (c, A, B, part, sn, LIMN, fs(s)),
                keyPoints=["부분분수 %s" % part, "S_{n} = %s" % sn, "합 %s" % fs(s)],
                rubric=[{"text": "일반항을 %s로 나눔" % part, "points": 2}, {"text": "부분합 S_{n} = %s (같은 식이면 인정)" % sn, "points": 2}, {"text": "급수의 합 %s" % fs(s), "points": 1}])


def e2(r):
    if r.random() < 0.6:
        a, c = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, 4, 5])
        b, d = r.choice([-1, 1, 2, 3]), r.choice([1, 2, 3, 5])
        L = F(a, c)
        t = "[[%s/%s]]" % (ln_(a, b), ln_(c, d))
        return dict(prompt="급수 %s%s이 발산함을 보이시오." % (SUM, t),
                    model="일반항 a_{n} = %s에 대하여 %sa_{n} = %s ≠ 0이다. 급수가 수렴하면 일반항의 극한이 0이어야 하므로(대우: 일반항의 극한이 0이 아니면 급수는 발산), 이 급수는 발산한다." % (t, LIMN, fs(L)),
                    keyPoints=["lim a_{n} = %s" % fs(L), "0이 아니므로 발산"],
                    rubric=[{"text": "일반항의 극한이 %s임을 구함" % fs(L), "points": 2},
                            {"text": "'일반항의 극한이 0이 아니면 급수는 발산한다'를 근거로 씀", "points": 2}, {"text": "발산한다고 결론을 씀", "points": 1}], h=50)
    k = r.choice([1, 2, 3, 4, 5, 6])
    t = "(√{n + %d} − √{n%s})" % (k, "" if k == 1 else " + %d" % (k - 1))
    first = "1" if k == 1 else "√{%d}" % k
    import math
    # 검산: 부분합 = √(n+k) − √k
    assert abs(math.fsum(math.sqrt(n + k) - math.sqrt(n + k - 1) for n in range(1, 501)) - (math.sqrt(500 + k) - math.sqrt(k))) < 1e-9
    return dict(prompt="급수 %s%s의 제n항까지의 부분합 S_{n}을 구하고, 이 급수의 수렴, 발산을 조사하시오." % (SUM, t),
                model="차례로 더하면 가운데 항이 모두 없어지므로 S_{n} = √{n + %d} − %s. %sS_{n} = ∞이므로 이 급수는 발산한다. (일반항의 극한은 0이지만 급수는 발산한다.)" % (k, first, LIMN),
                keyPoints=["S_{n} = √{n + %d} − %s" % (k, first), "lim S_{n} = ∞", "발산"],
                rubric=[{"text": "부분합 S_{n} = √{n + %d} − %s" % (k, first), "points": 3}, {"text": "부분합의 극한이 ∞(발산)임을 밝힘", "points": 1}, {"text": "급수가 발산한다고 결론을 씀", "points": 1}], h=50)


def e3(r):
    if r.random() < 0.55:
        a, b = r.choice([-2, -1, 1, 2, 3]), r.choice([2, 3, 4])
        lo, hi = a - b, a + b
        rho = r.choice([F(1, 2), F(1, 3), F(-1, 2), F(2, 3), F(-1, 3), F(1, 4)])
        x0 = a + b * rho
        s = geo(rho, rho)
        ratio = "[[%s/%d]]" % (poly([(1, 1), (-a, 0)]), b)
        return dict(prompt="등비급수 %s(%s)^n이 수렴하도록 하는 x의 값의 범위를 구하고, x = %s일 때 이 급수의 합을 구하시오." % (SUM, ratio, N(x0)),
                    model="첫째항과 공비가 모두 %s인 등비급수이므로 −1 < %s < 1, 곧 %s < x < %s일 때 수렴한다. x = %s이면 공비(첫째항)가 %s이므로 합은 %s ÷ (1 − %s) = %s." % (ratio, ratio, N(lo), N(hi), N(x0), N(rho), par(N(rho)), par(N(rho)), N(s)),
                    keyPoints=["−1 < 공비 < 1", "%s < x < %s" % (N(lo), N(hi)), "합 %s" % N(s)],
                    rubric=[{"text": "수렴 조건 −1 < %s < 1을 세움" % ratio, "points": 1}, {"text": "%s < x < %s" % (N(lo), N(hi)), "points": 2}, {"text": "x = %s일 때 합 %s" % (N(x0), N(s)), "points": 2}])
    d = r.choice(["12", "27", "36", "45", "18", "63", "54", "81", "15", "24", "3", "6", "7", "4"])
    txt, v = rec(d)
    n = len(d)
    a0 = F(int(d), 10 ** n)
    assert geo(a0, F(1, 10 ** n)) == v
    a0s = "[[%d/%d]]" % (int(d), 10 ** n)
    return dict(prompt="순환소수 %s%s 등비급수의 합으로 나타내고, 이를 이용하여 기약분수로 나타내시오." % (txt, "을" if d[-1] in "013678" else "를"),
                model="%s = [[%s/%d]] + [[%s/%d^2]] + [[%s/%d^3]] + ⋯ 는 첫째항이 %s, 공비가 %s인 등비급수이다. 공비의 절댓값이 1보다 작으므로 합은 %s ÷ (1 − %s) = %s." % (
                    txt, int(d), 10 ** n, int(d), 10 ** n, int(d), 10 ** n, a0s, fs(F(1, 10 ** n)), a0s, fs(F(1, 10 ** n)), fs(v)),
                keyPoints=["첫째항 %s, 공비 %s" % (a0s, fs(F(1, 10 ** n))), "합 a/(1 − r)", fs(v)],
                rubric=[{"text": "첫째항 %s, 공비 %s인 등비급수로 나타냄" % (a0s, fs(F(1, 10 ** n))), "points": 2}, {"text": "등비급수의 합 공식 [[a/1 − r]]에 바르게 대입함", "points": 1}, {"text": "기약분수 %s" % fs(v), "points": 2}])


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
