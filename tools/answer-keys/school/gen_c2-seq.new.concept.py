#!/usr/bin/env python3
"""미적2-01 「수열의 극한」(c2-seq) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적2-2팀, 2026-12-22).
새 범위(2022 개정 미적분Ⅱ): 수열의 수렴·발산, 수열의 극한의 성질(대소 관계 포함), 등비수열의 극한. 급수는 넣지 않는다.
정답은 Fraction 으로 계산하고 큰 n 대입으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decimal import Decimal, getcontext
from stage_common import run_concept
from c2new_lib import F, fs, plain, M, LIM, facc, NF, parF, cn, josa, poly, sg, near

META = dict(unit="c2-seq", tag="미적2-01", title="수열의 극한", grade="기하·미적분2")
getcontext().prec = 60
BIG = 10 ** 9


def pn(cs):
    return poly(cs, "n")


def dsqrt(v):
    return Decimal(v).sqrt()


def dnear(v, ans, eps="1e-9"):
    ans = F(ans)
    assert abs(Decimal(v) - Decimal(ans.numerator) / Decimal(ans.denominator)) < Decimal(eps), (v, ans)


# ------------------------------------------------------------------ 빈칸
def b1(r):
    # ※ 빈칸 15줄이 한 쪽에 들어가려면 문장이 한 줄이어야 한다(두 줄 문장은 한 장에 2개까지) → 문장을 짧게 쓴다.
    k = r.randrange(6)
    if k == 0:
        return dict(prompt="수열 {a_{n}}의 값이 일정한 수 α에 한없이 가까워지면 {a_{n}}은 α에 ( )한다고 한다.", answer="수렴", topic="수열의 수렴")
    if k == 1:
        return dict(prompt="수열 {a_{n}}이 α에 수렴할 때, α를 이 수열의 ( )이라 한다.", answer="극한값", accept=["극한 값", "극한"], topic="극한값")
    if k == 2:
        return dict(prompt="수열 {a_{n}}이 수렴하지 않을 때, 이 수열은 ( )한다고 한다.", answer="발산", topic="수열의 발산")
    if k == 3:
        return dict(prompt="수렴하지도 않고 양·음의 무한대로 발산하지도 않는 수열은 ( )한다고 한다.", answer="진동", topic="진동")
    if k == 4:
        return dict(prompt="a_{n}의 값이 한없이 커지면 수열 {a_{n}}은 ( )의 무한대로 발산한다고 한다.", answer="양", accept=["양의", "+"], topic="양의 무한대로 발산")
    return dict(prompt="a_{n} < 0이고 |a_{n}|이 한없이 커지면 수열 {a_{n}}은 ( )의 무한대로 발산한다고 한다.", answer="음", accept=["음의", "−", "-"], topic="음의 무한대로 발산")


def b2(r):
    """수렴·발산 판정 — 낱말로 답한다"""
    k = r.randrange(6)
    c = r.choice([2, 3, 4, 5])
    if k == 0:
        seq, ans = "a_{n} = %s" % pn([(c, 1), (-r.randint(1, 5), 0)]), "양"
    elif k == 1:
        seq, ans = "a_{n} = %s" % pn([(-1, 2), (c, 0)]), "음"
    elif k == 2:
        seq, ans = "a_{n} = (−1)^n", "진동"
    elif k == 3:
        seq, ans = "a_{n} = (−%d)^n" % c, "진동"
    elif k == 4:
        seq, ans = "a_{n} = %d^n" % c, "양"
    else:
        seq, ans = "a_{n} = %d − n^2" % c, "음"
    if ans == "진동":
        return dict(prompt="일반항이 %s인 수열은 수렴, 진동 중 ( )한다." % seq, answer=ans, accept=[], topic="발산의 종류")
    return dict(prompt="일반항이 %s인 수열은 ( )의 무한대로 발산한다. (양, 음 중 하나)" % seq, answer=ans, accept=[ans + "의", "+" if ans == "양" else "−"], topic="발산의 종류")


def b3(r):
    k = r.randrange(3)
    c = r.choice([2, 3, 4, 5, 7, -2, -3])
    if k == 0:
        p = r.choice([1, 2, 3])
        ans = F(c)
        assert near(c + F(1, BIG ** p), ans)
        return dict(prompt="%s(%s + [[1/%s]]) = ( )" % (LIM, NF(c), "n" if p == 1 else "n^%d" % p), answer=plain(ans), accept=facc(ans), topic="기본 극한")
    if k == 1:
        d = r.choice([1, 2, 3, 5])
        ans = F(c)
        assert near(c - F(d, BIG), ans)
        return dict(prompt="%s(%s %s [[%d/n]]) = ( )" % (LIM, NF(c), M, d), answer=plain(ans), accept=facc(ans), topic="기본 극한")
    d = r.choice([2, 3, 4, 5])
    assert near(F(abs(c), BIG + d), 0)
    return dict(prompt="%s[[%d/n + %d]] = ( )" % (LIM, abs(c), d), answer="0", topic="기본 극한")


def b4(r):
    al, be = r.choice([1, 2, 3, 4, 5, -1, -2]), r.choice([1, 2, 3, -1, -2, -3, 4])
    p, q = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, -1, -2, -3])
    ans = F(p * al + q * be)
    e = F(1, BIG)
    assert near(p * (al + e) + q * (be - e), ans, 1e-6)
    expr = "%sa_{n}%s" % ("" if p == 1 else p, sg(q, cn(abs(q), "b_{n}")))
    return dict(prompt="%sa_{n} = %s, %sb_{n} = %s일 때, %s(%s) = ( )" % (LIM, NF(al), LIM, NF(be), LIM, expr), answer=plain(ans), accept=facc(ans), topic="극한의 성질(합·차·실수배)")


def b5(r):
    while True:
        al, be = r.choice([1, 2, 3, 4, 6, -1, -2, -4]), r.choice([1, 2, 3, 4, -1, -2, -3])
        k = r.randrange(2)
        if k == 0:
            ans, expr = F(al * be), "a_{n}b_{n}"
            chk = lambda a, b: a * b
        else:
            ans, expr = F(al, be), "[[a_{n}/b_{n}]]"
            chk = lambda a, b: a / b
        if ans.denominator <= 4:
            break
    e = F(1, BIG)
    assert near(chk(al + e, be + e), ans, 1e-6)
    return dict(prompt="%sa_{n} = %s, %sb_{n} = %s일 때, %s%s = ( )" % (LIM, NF(al), LIM, NF(be), LIM, expr), answer=plain(ans), accept=facc(ans), topic="극한의 성질(곱·몫)")


def b6(r):
    while True:
        a, b, c, d = r.randint(1, 9), r.choice([1, 2, 3, 4, 5, -1, -2, -3]), r.randint(2, 7), r.choice([1, 2, 3, 4, -1, -2])
        deg = r.choice([1, 2])
        ans = F(a, c)
        if ans.denominator > 1:
            break
    n = BIG
    assert near(F(a * n ** deg + b, c * n ** deg + d), ans, 1e-6)
    return dict(prompt="%s[[%s/%s]] = ( )" % (LIM, pn([(a, deg), (b, 0)]), pn([(c, deg), (d, 0)])), answer=plain(ans), accept=facc(ans), topic="∞/∞ 꼴(차수가 같을 때)")


def b7(r):
    k = r.randrange(3)
    a, b, c, d = r.randint(1, 6), r.randint(1, 5), r.randint(1, 5), r.randint(1, 6)
    n = BIG
    if k == 0:
        assert near(F(a * n + b, c * n * n + d), 0, 1e-6)
        return dict(prompt="%s[[%s/%s]] = ( )" % (LIM, pn([(a, 1), (b, 0)]), pn([(c, 2), (d, 0)])), answer="0", topic="∞/∞ 꼴(분모의 차수가 클 때)")
    if k == 1:
        return dict(prompt="분자·분모가 다항식인 ∞/∞ 꼴에서 두 차수가 같으면 극한값은 최고차항의 ( )의 비이다.", answer="계수", topic="∞/∞ 꼴")
    return dict(prompt="분자·분모가 다항식인 ∞/∞ 꼴에서 분모의 차수가 더 크면 극한값은 ( )이다.", answer="0", topic="∞/∞ 꼴")


def b8(r):
    """근호가 있는 ∞/∞ 꼴"""
    while True:
        a, b = r.randint(1, 8), r.choice([1, 2, 3, -1, -2])
        c, d = r.choice([1, 2, 3]), r.randint(1, 9)
        e = r.choice([0, 1, 2])
        ans = F(a, c + e)
        if True:
            break
    n = Decimal(10) ** 14
    dnear((a * n + b) / (dsqrt(c * c * n * n + d) + e * n), ans, "1e-9")
    den = "√{%s}" % pn([(c * c, 2), (d, 0)]) + (" + %s" % cn(e, "n") if e else "")
    return dict(prompt="%s[[%s/%s]] = ( )" % (LIM, pn([(a, 1), (b, 0)]), den), answer=plain(ans), accept=facc(ans), topic="근호가 있는 ∞/∞ 꼴")


def b9(r):
    k = r.randrange(2)
    n = Decimal(10) ** 14
    if k == 0:
        a = r.randint(1, 12)
        ans = F(a, 2)
        dnear(dsqrt(n * n + a * n) - n, ans)
        return dict(prompt="%s(√{n^2 + %s} %s n) = ( )" % (LIM, cn(a, "n"), M), answer=plain(ans), accept=facc(ans), topic="∞ − ∞ 꼴(유리화)")
    c = r.choice([2, 3])
    a = r.randint(1, 12)
    ans = F(a, 2 * c)
    dnear(dsqrt(c * c * n * n + a * n) - c * n, ans)
    return dict(prompt="%s(√{%dn^2 + %s} %s %dn) = ( )" % (LIM, c * c, cn(a, "n"), M, c), answer=plain(ans), accept=facc(ans), topic="∞ − ∞ 꼴(유리화)")


def b10(r):
    k = r.randrange(7)
    if k == 4:
        return dict(prompt="등비수열 {r^n}이 수렴하도록 하는 실수 r의 값의 범위는 ( ) < r ≤ 1이다.", answer="-1", accept=["−1"], topic="등비수열의 수렴 조건")
    if k == 5:
        return dict(prompt="등비수열 {r^n}은 r > 1이면 ( )의 무한대로 발산한다. (양, 음 중 하나)", answer="양", accept=["양의", "+"], topic="등비수열의 극한")
    if k == 6:
        c = r.choice([2, 3, 4, 5])
        return dict(prompt="%s([[1/%d]])^n = ( )" % (LIM, c), answer="0", topic="등비수열의 극한")
    if k == 0:
        return dict(prompt="등비수열 {r^n}이 수렴하도록 하는 실수 r의 값의 범위는 −1 < r ≤ ( )이다.", answer="1", topic="등비수열의 수렴 조건")
    if k == 1:
        return dict(prompt="등비수열 {r^n}에서 −1 < r < 1이면 %sr^n = ( )이다." % LIM, answer="0", topic="등비수열의 극한")
    if k == 2:
        return dict(prompt="등비수열 {r^n}에서 r = 1이면 %sr^n = ( )이다." % LIM, answer="1", topic="등비수열의 극한")
    return dict(prompt="등비수열 {r^n}은 r ≤ −1이면 수렴, 진동 중 ( )한다.", answer="진동", topic="등비수열의 극한")


def b11(r):
    p = r.choice([3, 4, 5, 6, 7])
    q = r.choice([x for x in range(2, p)])
    c, d = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3])
    k = r.randrange(2)
    n = 400
    if k == 0:
        ans = F(c * p, d)
        v = F(c * p ** (n + 1) + q ** n, d * p ** n - q ** n)
        expr = "[[%s%d^(n+1) + %d^n/%s%d^n %s %d^n]]" % ("" if c == 1 else "%d×" % c, p, q, "" if d == 1 else "%d×" % d, p, M, q)
    else:
        ans = F(c, d * q)
        v = F(c * q ** n + 1, d * q ** (n + 1) + 3)
        expr = "[[%s%d^n + 1/%s%d^(n+1) + 3]]" % ("" if c == 1 else "%d×" % c, q, "" if d == 1 else "%d×" % d, q)
    assert abs(v - ans) < F(1, 10 ** 20)
    return dict(prompt="%s%s = ( )" % (LIM, expr), answer=plain(ans), accept=facc(ans), topic="등비수열의 극한 계산")


def b12(r):
    a, b = r.choice([1, 2, 3, 4, 5, -1, -2, -3]), r.choice([2, 3, 4, 5])
    hi = a + b      # −1 < (x − a)/b ≤ 1  ⇔  a − b < x ≤ a + b
    xs = [F(k, 4) for k in range(-200, 201) if -1 < (F(k, 4) - a) / b <= 1]
    assert min(xs) == a - b + F(1, 4) and max(xs) == hi
    num = poly([(1, 1), (-a, 0)], "x")
    return dict(prompt="등비수열 {([[%s/%d]])^n}이 수렴하는 실수 x의 값의 범위는 %s < x ≤ ( )이다." % (num, b, NF(a - b)), answer=str(hi), accept=facc(hi), topic="등비수열의 수렴 조건")


def b13(r):
    k = r.randrange(2)
    if k == 0:
        return dict(prompt="모든 n에 대하여 a_{n} ≤ c_{n} ≤ b_{n}이고 %sa_{n} = %sb_{n} = α이면 %sc_{n} = ( )이다." % (LIM, LIM, LIM),
                    answer="α", accept=["알파"], topic="수열의 극한의 대소 관계")
    p = r.choice([2, 3, 4, 5, 6])
    lo, hi = r.randint(1, 5), r.randint(1, 5)
    n = BIG
    assert near(F(p * n - lo, n), p, 1e-6) and near(F(p * n + hi, n), p, 1e-6)
    return dict(prompt="모든 자연수 n에 대하여 [[%s/n]] < a_{n} < [[%s/n]]이면 %sa_{n} = ( )이다." % (pn([(p, 1), (-lo, 0)]), pn([(p, 1), (hi, 0)]), LIM),
                answer=str(p), topic="수열의 극한의 대소 관계")


def b14(r):
    while True:
        p, q, L = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3, 4, -1, -2, -3]), r.choice([1, 2, 3, 5, 7, 8, -1, -3])
        ans = F(L - q, p)
        if ans != 0:
            break
    assert p * ans + q == L
    expr = "%sa_{n}%s" % (p, sg(q, str(abs(q))))
    return dict(prompt="수렴하는 수열 {a_{n}}에 대하여 %s(%s) = %s일 때, %sa_{n} = ( )이다." % (LIM, expr, NF(L), LIM), answer=plain(ans), accept=facc(ans), topic="극한의 성질의 활용")


def b15(r):
    """r의 범위에 따른 극한"""
    k = r.randrange(3)
    c = r.choice([1, 2, 3, 4])
    def f(x, n=600):
        x = F(x)
        return x ** n / (c + x ** n)
    if k == 0:
        assert abs(f(F(1, 2))) < F(1, 10 ** 30) and abs(f(F(-2, 3))) < F(1, 10 ** 30)
        cond, ans = "|r| < 1", F(0)
    elif k == 1:
        ans = F(1, c + 1)
        assert f(1) == ans
        cond = "r = 1"
    else:
        assert abs(f(2) - 1) < F(1, 10 ** 30) and abs(f(F(7, 2)) - 1) < F(1, 10 ** 30)
        cond, ans = "r > 1", F(1)
    return dict(prompt="%s일 때, %s[[r^n/%d + r^n]] = ( )이다." % (cond, LIM, c), answer=plain(ans), accept=facc(ans), topic="r의 범위에 따른 극한")


# ------------------------------------------------------------------ 서술형
def e1(r):
    a, b = r.randint(2, 12), r.choice([1, 2, 3, 4, 5])
    ans = F(a, 2)
    n = Decimal(10) ** 14
    dnear(dsqrt(n * n + a * n + b) - n, ans)
    root = "√{n^2 + %s + %d}" % (cn(a, "n"), b)
    return dict(prompt="%s(%s %s n)의 값을 구하시오. (풀이 과정을 쓰시오.)" % (LIM, root, M),
                model="분모를 1로 보고 분자를 유리화하면 %s %s n = [[%s + %d/%s + n]]. 분자·분모를 n으로 나누면 분자는 %d + [[%d/n]] → %d, 분모는 √{1 + [[%d/n]] + [[%d/n^2]]} + 1 → 2이므로 극한값은 %s."
                % (root, M, cn(a, "n"), b, root, a, b, a, a, b, plain(ans)),
                keyPoints=["분자의 유리화", "n으로 나누기", "답 %s" % plain(ans)],
                rubric=[{"text": "분자를 유리화하여 [[%s + %d/%s + n]]으로 고침" % (cn(a, "n"), b, root), "points": 2},
                        {"text": "분자·분모를 n으로 나눔", "points": 1}, {"text": "답 %s" % plain(ans), "points": 2}], h=58)


def e2(r):
    while True:
        a, b = r.choice([1, 3, 5, -1, -3, 7]), r.choice([3, 5, 7])
        # −1 < (2x − a)/b ≤ 1 ⇔ (a − b)/2 < x ≤ (a + b)/2
        lo, hi = F(a - b, 2), F(a + b, 2)
        xs = [x for x in range(-60, 61) if -1 < F(2 * x - a, b) <= 1]
        if len(xs) >= 2:
            break
    assert xs == [x for x in range(-60, 61) if lo < x <= hi]
    num = poly([(2, 1), (-a, 0)], "x")
    return dict(prompt="등비수열 {([[%s/%d]])^n}이 수렴하도록 하는 정수 x의 개수를 구하시오. (풀이 과정을 쓰시오.)" % (num, b),
                model="공비가 [[%s/%d]]이므로 수렴 조건은 −1 < [[%s/%d]] ≤ 1. 각 변에 %d%s 곱하면 −%d < %s ≤ %d, 따라서 %s < x ≤ %s. 정수 x는 %s의 %d개."
                % (num, b, num, b, b, josa(b), b, num, b, NF(lo), NF(hi), ", ".join(NF(x) for x in xs), len(xs)),
                keyPoints=["−1 < 공비 ≤ 1", "%s < x ≤ %s" % (plain(lo), plain(hi)), "%d개" % len(xs)],
                rubric=[{"text": "등비수열의 수렴 조건 −1 < (공비) ≤ 1을 씀", "points": 2},
                        {"text": "x의 값의 범위 %s < x ≤ %s" % (NF(lo), NF(hi)), "points": 2}, {"text": "정수 x의 개수 %d" % len(xs), "points": 1}], h=58)


def e3(r):
    p = r.choice([3, 4, 5, 6])
    q = r.choice([x for x in range(2, p)])
    c, d = r.choice([1, 2, 3]), r.choice([1, 2, 3, -1, -2])
    ans = F(c * p)
    n = 400
    v = F(c * p ** (n + 1) + d * q ** n, p ** n + q ** (n + 1))
    assert abs(v - ans) < F(1, 10 ** 20)
    top = "%s%d^(n+1)%s" % ("" if c == 1 else "%d×" % c, p, sg(d, ("" if abs(d) == 1 else "%d×" % abs(d)) + "%d^n" % q))
    expr = "[[%s/%d^n + %d^(n+1)]]" % (top, p, q)
    return dict(prompt="%s%s의 값을 구하시오. (풀이 과정을 쓰시오.)" % (LIM, expr),
                model="밑의 절댓값이 가장 큰 %d^n으로 분자·분모를 나누면 분자는 %d%s([[%d/%d]])^n, 분모는 1 + %d×([[%d/%d]])^n이 된다. |[[%d/%d]]| < 1이므로 ([[%d/%d]])^n → 0이고, 극한값은 %d."
                % (p, c * p, sg(d, ("" if abs(d) == 1 else "%d×" % abs(d))), q, p, q, q, p, q, p, q, p, c * p),
                keyPoints=["%d^n으로 나누기" % p, "(%d/%d)^n → 0" % (q, p), "답 %d" % (c * p)],
                rubric=[{"text": "분자·분모를 %d^n으로 나눔" % p, "points": 2}, {"text": "([[%d/%d]])^n → 0임을 이용함" % (q, p), "points": 1}, {"text": "답 %d" % (c * p), "points": 2}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
