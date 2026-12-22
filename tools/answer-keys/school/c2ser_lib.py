"""급수(c2-series) ①②③ 공용: 망원급수·등비급수·순환소수 계산과 표기 — 미적2팀(2026-12-22). 모든 값은 Fraction, 부분합으로 검산."""
from fractions import Fraction as F
from c2sub_lib import *  # noqa: F401,F403
from c2sub_lib import poly, N, M, Q, geo


def ln_(p, q):
    """pn + q 표기"""
    return poly([(p, 1), (q, 0)], "n")


def fac(p, q):
    s = ln_(p, q)
    return s if q == 0 else "(%s)" % s


def tele(c, p, q, k):
    """∑_{n≥1} c/((pn+q)(pn+q+pk)) 의 합(Fraction)과 부분합 함수. 부분분수 → 망원. 직접 더한 부분합과 정확히 비교."""
    def SN(n):
        return F(c, p * k) * (sum(F(1, p * j + q) for j in range(1, k + 1)) - sum(F(1, p * (n + j) + q) for j in range(1, k + 1)))
    direct = F(0)
    for n in range(1, 41):
        direct += F(c, (p * n + q) * (p * n + q + p * k))
        if n in (1, 2, 7, 40):
            assert direct == SN(n), (c, p, q, k, n)
    s = F(c, p * k) * sum(F(1, p * j + q) for j in range(1, k + 1))
    return s, SN


def tele_txt(c, p, q, k):
    return "[[%d/%s%s]]" % (c, fac(p, q), fac(p, q + p * k))


def rec(digits, pre=""):
    """순환소수 0.pre(digits 반복) → (표기, Fraction). 표기는 순환마디 양 끝 숫자 위에 점."""
    n, m = len(digits), len(pre)
    val_ = F(int(pre or "0"), 10 ** m) + F(int(digits), (10 ** n - 1) * 10 ** m)
    dot = "\u0307"
    if n == 1:
        d = digits + dot
    else:
        d = digits[0] + dot + digits[1:-1] + digits[-1] + dot
    # 검산: 소수 전개
    approx = float("0." + pre + digits * 12)
    assert abs(approx - float(val_)) < 1e-9
    return "0." + pre + d, val_


def geo_pair():
    return [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(2, 5), F(-2, 3), F(3, 5), F(1, 5), F(-1, 4)]
