#!/usr/bin/env python3
"""확통-08 연속확률분포와 정규분포 (p-normal) — ③ 응용·심화 학교 시험형 20회 (2층 확통팀, 2026-12-22).
범위(2022 개정 확률과 통계): 연속확률변수와 확률밀도함수(넓이로 확률 구하기), 정규분포 N(m, σ^2)의 성질, 표준화, 표준정규분포표로 확률 구하기,
정규분포의 활용, 이항분포와 정규분포의 관계. (표본평균·추정은 내지 않는다. 적분 기호는 쓰지 않고 도형의 넓이로 푼다.)
표준정규분포표는 표를 쓰는 문항마다 함께 싣는다. 확률은 표의 값(만분율 정수)으로 계산하고, 오차함수(math.erf)로 구한 참값과 0.0001 안에서 맞는지 assert.
확률밀도함수 문항은 넓이 공식으로 구하고 sympy 적분으로 다시 assert."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pst_lib import *
import sympy as sp

META = dict(unit="p-normal", tag="확통-08", title="연속확률분포와 정규분포", grade="확률과 통계")
X_ = sp.Symbol("x")
ZALL = [F(k, 2) for k in range(-6, 7) if k != 0]          # ±0.5 … ±3
ZMAIN = [z for z in ZALL if abs(z) in (F(1), F(3, 2), F(2), F(5, 2), F(1, 2))]
CTX = [("어느 고등학교 학생들의 키", "이 학교 학생 중에서 임의로 택한 한 명의 키", "키", "cm", [160, 165, 170, 172], [4, 5, 6, 8], "명", "학생"),
       ("어느 시험 응시자들의 점수", "응시자 중에서 임의로 택한 한 명의 점수", "점수", "점", [60, 65, 70, 72], [4, 6, 8, 10], "명", "응시자"),
       ("어느 공장에서 생산하는 과자 한 봉지의 무게", "이 공장에서 생산한 과자 중에서 임의로 택한 한 봉지의 무게", "무게", "g", [200, 250, 300, 500], [4, 6, 10, 12], "봉지", "과자"),
       ("어느 농장에서 수확한 사과의 무게", "이 농장에서 수확한 사과 중에서 임의로 택한 한 개의 무게", "무게", "g", [300, 320, 350], [10, 12, 20], "개", "사과"),
       ("어느 농장에서 생산한 달걀의 무게", "이 농장에서 생산한 달걀 중에서 임의로 택한 한 개의 무게", "무게", "g", [50, 52, 60], [2, 4], "개", "달걀"),
       ("어느 건전지의 수명", "이 건전지 중에서 임의로 택한 한 개의 수명", "수명", "시간", [100, 120, 150, 200], [4, 6, 10, 12], "개", "건전지")]


def U(u):
    return " " + u if u.isascii() else u


def integ(expr, a, b):
    return F(str(sp.integrate(expr, (X_, a, b))))


def zrange(r, kind=None):
    """(z1, z2) — kind: 'two'(양쪽), 'ge', 'le'"""
    kind = kind or r.choice(["two", "two", "ge", "le"])
    if kind == "two":
        while True:
            z1, z2 = sorted(r.sample(ZMAIN, 2))
            if not (z1 > 0 or z2 < 0) or r.random() < 0.35:
                return z1, z2
    if kind == "ge":
        return r.choice(ZMAIN), INF
    return -INF, r.choice(ZMAIN)


def ptxt(v, lo, hi, var="X"):
    if hi is None:
        return "P(%s ≥ %s)" % (var, v(lo))
    if lo is None:
        return "P(%s ≤ %s)" % (var, v(hi))
    return "P(%s ≤ %s ≤ %s)" % (v(lo), var, v(hi))


def ztxt(z1, z2):
    if z2 == INF:
        return "P(Z ≥ %s)" % zsg(z1)
    if z1 == -INF:
        return "P(Z ≤ %s)" % zsg(z2)
    return "P(%s ≤ Z ≤ %s)" % (zsg(z1), zsg(z2))


def zsg(z):
    return ("−" if z < 0 else "") + zs(abs(z))


def zcalc(z1, z2):
    """표로 계산하는 과정 문장: 0.5 − 0.3413 / 0.3413 + 0.4772 …"""
    if z2 == INF:
        return ("0.5 − %s" % d4(TB[z1])) if z1 > 0 else ("0.5 + %s" % d4(TB[-z1]))
    if z1 == -INF:
        return ("0.5 + %s" % d4(TB[z2])) if z2 > 0 else ("0.5 − %s" % d4(TB[-z2]))
    if z1 < 0 < z2:
        return "%s + %s" % (d4(TB[-z1]), d4(TB[z2]))
    a, b = sorted([abs(z1), abs(z2)])
    return "%s − %s" % (d4(TB[b]), d4(TB[a]))


def nprob(z1, z2):
    v = pz(z1, z2)
    check_pz(z1, z2, v)
    return v


def xval(m, s, z):
    v = m + z * s
    assert v.denominator == 1
    return int(v)


def dnum(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else ("%g" % float(v))


# ------------------------------------------------------------------ 선택형
def q1(r):
    a = r.choice([2, 3, 4, 5, 6, 8, 10])
    kind = r.choice(["k", "구간", "구간", "이상"])
    f = sp.Rational(1, a)
    assert integ(f, 0, a) == 1
    if kind == "k":
        ans = F(1, a); q = "상수 k의 값은?"
        why = "전체 넓이가 1이므로 %d × k = 1, k = %s." % (a, plain(ans))
        wrong = [F(2, a), F(1, 2 * a), F(1, a * a), F(a, 2) if a > 2 else F(1, 3), F(1, a + 1), F(1, a - 1) if a > 2 else F(3, 4)]
    elif kind == "구간":
        c, d = sorted(r.sample(range(0, a + 1), 2))
        if (c, d) == (0, a):
            c = 1
        ans = F(d - c, a); assert ans == integ(f, c, d)
        q = "P(%d ≤ X ≤ %d)의 값은?" % (c, d)
        why = "k = %s이고 구하는 확률은 가로 %d, 세로 %s인 직사각형의 넓이 %s." % (plain(F(1, a)), d - c, plain(F(1, a)), plain(ans))
        wrong = [F(d, a), F(c, a) if c else F(1, 2 * a), F(d - c, a + 1), F(d - c, 2 * a), 1 - ans, F(d - c + 1, a + 1)]
    else:
        c = r.randint(1, a - 1)
        ans = F(a - c, a); assert ans == integ(f, c, a)
        q = "P(X ≥ %d)의 값은?" % c
        why = "k = %s이고 구하는 확률은 가로 %d, 세로 %s인 직사각형의 넓이 %s." % (plain(F(1, a)), a - c, plain(F(1, a)), plain(ans))
        wrong = [F(c, a), F(a - c, a + 1), F(a - c, 2 * a), F(1, a), F(c, 2 * a), F(a - c + 1, a + 1)]
    ch, an = mcq(r, ans, wrong, lo=0, hi=F(3, 2) if kind == "k" else 1)
    return dict(type="mc", prompt="연속확률변수 X의 확률밀도함수가 f(x) = k (0 ≤ x ≤ %d)일 때, %s (단, k는 상수이다.)" % (a, q), choices=ch, answer=an, why=why,
                topic="확률밀도함수(상수함수)", level="하")


def q2(r):
    a = r.choice([2, 3, 4, 5, 6])
    inc = r.random() < 0.6
    k = F(2, a * a)
    f = sp.Rational(2, a * a) * (X_ if inc else (a - X_))
    assert integ(f, 0, a) == 1
    fx = "kx" if inc else "k(%d − x)" % a
    kind = r.choice(["k", "le", "ge", "mid"])
    if kind == "k":
        ans = k; q = "상수 k의 값은?"
        why = "그래프와 x축으로 둘러싸인 삼각형의 넓이가 1이므로 [[1/2]] × %d × %dk = 1, k = %s." % (a, a, plain(k))
        wrong = [F(1, a), F(1, a * a), F(2, a), F(4, a * a), F(1, 2 * a), F(a, 2) if a > 2 else F(1, 3)]
        hi = 3
    else:
        if kind == "le":
            c = r.randint(1, a - 1); lo_, hi_ = 0, c; q = "P(X ≤ %d)의 값은?" % c
        elif kind == "ge":
            c = r.randint(1, a - 1); lo_, hi_ = c, a; q = "P(X ≥ %d)의 값은?" % c
        else:
            if a < 3:
                a = 4; k = F(2, 16); f = sp.Rational(2, 16) * (X_ if inc else (a - X_)); fx = "kx" if inc else "k(%d − x)" % a
            lo_, hi_ = sorted(r.sample(range(1, a), 2)); q = "P(%d ≤ X ≤ %d)의 값은?" % (lo_, hi_)
        ans = integ(f, lo_, hi_)
        # 넓이 공식(사다리꼴)으로 검산
        h1 = k * (lo_ if inc else a - lo_); h2 = k * (hi_ if inc else a - hi_)
        assert ans == (h1 + h2) * (hi_ - lo_) / 2
        if h1 == 0 or h2 == 0:
            why = "삼각형의 넓이가 1이므로 k = %s. 구하는 확률은 x = %d에서 x = %d까지의 삼각형의 넓이 [[1/2]] × %d × %s = %s." % (plain(k), lo_, hi_, hi_ - lo_, plain(max(h1, h2)), plain(ans))
        else:
            why = "삼각형의 넓이가 1이므로 k = %s. 구하는 확률은 x = %d에서 x = %d까지의 사다리꼴의 넓이 [[1/2]] × (%s + %s) × %d = %s." % (plain(k), lo_, hi_, plain(h1), plain(h2), hi_ - lo_, plain(ans))
        wrong = [1 - ans, F(hi_ - lo_, a), F(hi_, a) if hi_ < a else F(lo_, a), ans / 2, F(hi_ * hi_, a * a) if hi_ < a else F(lo_ * lo_, a * a), F(1, a)]
        hi = 1
    ch, an = mcq(r, ans, wrong, lo=0, hi=hi)
    return dict(type="mc", prompt="연속확률변수 X의 확률밀도함수가 f(x) = %s (0 ≤ x ≤ %d)일 때, %s (단, k는 상수이다.)" % (fx, a, q), choices=ch, answer=an, why=why,
                topic="확률밀도함수(일차함수)", level="하")


def q3(r):
    m = r.choice([10, 20, 30, 40, 50, 60, 100])
    s = r.choice([2, 3, 4, 5, 6, 10])
    kind = r.choice(["m", "대칭a", "확률"])
    if kind == "m":
        d = r.randint(1, 9)
        a, b = m - d, m + d
        prompt = "확률변수 X가 정규분포 N(m, %d^2)을 따르고 P(X ≤ %d) = P(X ≥ %d)일 때, m의 값은?" % (s, a, b)
        ans = m; assert F(a + b, 2) == m
        why = "정규분포 곡선은 직선 x = m에 대하여 대칭이므로 m = (%d + %d) ÷ 2 = %d." % (a, b, m)
        wrong = [a, b, b - a, m + 1, m - 1, m + s, m - s, a + b]
        ch, an = mcq(r, ans, wrong, lo=0, step=1)
    elif kind == "대칭a":
        d = r.randint(2, 9)
        a = m - d
        prompt = "확률변수 X가 정규분포 N(%d, %d^2)을 따르고 P(X ≤ %d) = P(X ≥ a)일 때, 상수 a의 값은?" % (m, s, a)
        ans = m + d; assert F(a + ans, 2) == m
        why = "직선 x = %d에 대하여 대칭이므로 (%d + a) ÷ 2 = %d, a = %d." % (m, a, m, ans)
        wrong = [m, m + d + s, m + d - s, 2 * m, m + 2 * d, m + d + 1, m + d - 1, a + s]
        ch, an = mcq(r, ans, wrong, lo=0, step=1)
    else:
        z = r.choice([F(1), F(3, 2), F(2), F(1, 2)])
        p = TB[z]
        if (z * s).denominator != 1:
            s = 4
        c = int(z * s)
        t = r.choice(["ge_low", "le_high", "ge_high", "between"])
        if t == "ge_low":
            q, ans, zz = "P(X ≥ %d)" % (m - c), 5000 + p, (-z, INF)
        elif t == "le_high":
            q, ans, zz = "P(X ≤ %d)" % (m + c), 5000 + p, (-INF, z)
        elif t == "ge_high":
            q, ans, zz = "P(X ≥ %d)" % (m + c), 5000 - p, (z, INF)
        else:
            q, ans, zz = "P(%d ≤ X ≤ %d)" % (m - c, m + c), 2 * p, (-z, z)
        assert ans == nprob(*zz)
        prompt = "확률변수 X가 정규분포 N(%d, %d^2)을 따르고 P(%d ≤ X ≤ %d) = %s일 때, %s의 값은?" % (m, s, m, m + c, d4(p), q)
        why = "곡선이 직선 x = %d에 대하여 대칭이고 P(X ≥ %d) = 0.5이므로 %s = %s." % (m, m, q, d4(ans))
        ch, an = mcz(r, ans, [5000 + p, 5000 - p, 2 * p, p, 10000 - 2 * p, 5000 - p // 2])
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="정규분포 곡선의 대칭성", level="하")


def q4(r):
    while True:
        m = r.choice([20, 30, 40, 50, 60, 70, 100])
        s = r.choice([2, 4, 5, 6, 8, 10])
        kind = r.choice(["k", "합", "값"])
        z1 = r.choice([z for z in ZALL if (z * s).denominator == 1])
        if kind == "k":
            a = xval(m, s, z1)
            sign = r.choice(["≤", "≥"])
            prompt = "확률변수 X가 정규분포 N(%d, %d^2)을 따르고 확률변수 Z가 표준정규분포 N(0, 1)을 따를 때, P(X %s %d) = P(Z %s k)를 만족시키는 상수 k의 값은?" % (m, s, sign, a, sign)
            ans = z1
            why = "Z = [[X − %d/%d]]로 표준화하면 k = [[%d − %d/%d]] = %s." % (m, s, a, m, s, dnum(ans).replace("-", "−"))
            wrong = [-z1, F(a - m), F(a, s), z1 + 1, z1 - 1, z1 * 2, z1 / 2, F(a - m, s * s)]
        elif kind == "합":
            z2 = r.choice([z for z in ZALL if (z * s).denominator == 1 and z > z1] or [None])
            if z2 is None:
                continue
            a, b = xval(m, s, z1), xval(m, s, z2)
            prompt = "확률변수 X가 정규분포 N(%d, %d^2)을 따르고 확률변수 Z가 표준정규분포 N(0, 1)을 따를 때, P(%d ≤ X ≤ %d) = P(a ≤ Z ≤ b)를 만족시키는 두 상수 a, b에 대하여 a + b의 값은?" % (m, s, a, b)
            ans = z1 + z2
            why = "a = [[%d − %d/%d]] = %s, b = [[%d − %d/%d]] = %s이므로 a + b = %s." % (a, m, s, dnum(z1).replace("-", "−"), b, m, s, dnum(z2).replace("-", "−"), dnum(ans).replace("-", "−"))
            wrong = [z2 - z1, z1 - z2, -ans, ans + 1, ans - 1, F(a + b, s), z1 * z2, ans + F(1, 2), ans - F(1, 2)]
        else:
            # 거꾸로: Z = k 에 대응하는 X 의 값
            a = xval(m, s, z1)
            prompt = "확률변수 X가 정규분포 N(%d, %d^2)을 따르고 Z = [[X − %d/%d]]일 때, Z = %s에 대응하는 X의 값은?" % (m, s, m, s, dnum(z1))
            ans = a
            why = "[[X − %d/%d]] = %s에서 X = %d + %s × %d = %d." % (m, s, dnum(z1).replace("-", "−"), m, ("(%s)" % dnum(z1).replace("-", "−")) if z1 < 0 else dnum(z1), s, a)
            wrong = [xval(m, s, -z1), m + int(z1 * 2) if (z1 * 2).denominator == 1 else m + 1, a + s, a - s, m, a + 1, a - 1, a + 2]
        break
    if isinstance(ans, F) and ans.denominator == 1:
        ans = int(ans)
    ch, an = mcq(r, ans, [w for w in wrong], fmt=dnum, step=F(1, 2) if not isinstance(ans, int) or kind != "값" else None)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="정규분포의 표준화", level="하")


def tab_item(r, kind=None):
    while True:
        m = r.choice([30, 40, 50, 60, 70, 80, 100, 120, 150, 170])
        s = r.choice([2, 4, 6, 8, 10, 12])
        z1, z2 = zrange(r, kind)
        ok = all(abs(z) == INF or (z * s).denominator == 1 for z in (z1, z2))
        if ok:
            return m, s, z1, z2


def q5(r):
    m, s, z1, z2 = tab_item(r, "two")
    a, b = xval(m, s, z1), xval(m, s, z2)
    ans = nprob(z1, z2)
    ch, an = mcz(r, ans, zwrong(z1, z2, ans))
    return dict(type="mc", prompt="확률변수 X가 정규분포 N(%d, %d^2)을 따를 때, 아래 표준정규분포표를 이용하여 구한 P(%d ≤ X ≤ %d)의 값은?" % (m, s, a, b),
                table=ztable([z1, z2]), choices=ch, answer=an,
                why="Z = [[X − %d/%d]]로 표준화하면 %s = %s = %s." % (m, s, ztxt(z1, z2), zcalc(z1, z2), d4(ans)), topic="표준정규분포표로 확률 구하기", level="중")


def q6(r):
    m, s, z1, z2 = tab_item(r, r.choice(["ge", "le"]))
    q = "P(X ≥ %d)" % xval(m, s, z1) if z2 == INF else "P(X ≤ %d)" % xval(m, s, z2)
    ans = nprob(z1, z2)
    ch, an = mcz(r, ans, zwrong(z1, z2, ans))
    return dict(type="mc", prompt="확률변수 X가 정규분포 N(%d, %d^2)을 따를 때, 아래 표준정규분포표를 이용하여 구한 %s의 값은?" % (m, s, q),
                table=ztable([z1, z2]), choices=ch, answer=an,
                why="Z = [[X − %d/%d]]로 표준화하면 %s = %s = %s." % (m, s, ztxt(z1, z2), zcalc(z1, z2), d4(ans)), topic="표준정규분포표로 확률 구하기(한쪽)", level="중")


def q7(r):
    for _ in range(500):
        m1, m2 = r.sample([40, 50, 60, 70, 80], 2)
        s1, s2 = r.sample([2, 4, 5, 8, 10], 2)
        truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
        # ㄱ: 대칭·평균
        t = r.choice(["half", "sym", "axis"])
        if t == "half":
            v = "0.5" if truth[0] else r.choice(["0.25", "1", "0.3413"])
            st1, tr1 = "P(X ≤ %d) = %s" % (m1, v), v == "0.5"
        elif t == "sym":
            d = r.randint(2, 9)
            other = m1 + d if truth[0] else m1 + d + r.choice([1, 2, -1])
            st1, tr1 = "P(X ≤ %d) = P(X ≥ %d)" % (m1 - d, other), (m1 - d + other == 2 * m1)
        else:
            ax = m2 if truth[0] else m1
            st1, tr1 = "Y의 확률밀도함수의 그래프는 직선 x = %d에 대하여 대칭이다." % ax, ax == m2
        # ㄴ: 표준화하여 같은 확률
        z = r.choice([F(1), F(2), F(-1), F(1, 2), F(-2), F(3, 2)])
        if (z * s1).denominator != 1 or (z * s2).denominator != 1:
            continue
        a = xval(m1, s1, z)
        b = xval(m2, s2, z) if truth[1] else xval(m2, s2, z) + r.choice([s2, -s2, 1, -1, 2])
        st2, tr2 = "P(X ≥ %d) = P(Y ≥ %d)" % (a, b), F(a - m1, s1) == F(b - m2, s2)
        # ㄷ: 곡선의 모양(σ) 또는 확률 크기 비교
        t3 = r.choice(["shape", "cmp"])
        if t3 == "shape":
            high = "Y" if s2 < s1 else "X"
            say = high if truth[2] else ("X" if high == "Y" else "Y")
            low = "X" if say == "Y" else "Y"
            st3, tr3 = "%s의 확률밀도함수의 그래프가 %s의 것보다 가운데 부분이 더 높고 폭이 좁다." % (say, low), say == high
        else:
            c = r.randint(2, 9)
            zx, zy = F(c, s1), F(c, s2)       # P(X ≥ m1 + c) vs P(Y ≥ m2 + c): z 가 작을수록 확률이 크다
            real = ">" if zx < zy else "<"
            sign = real if truth[2] else (">" if real == "<" else "<")
            st3, tr3 = "P(X ≥ %d) %s P(Y ≥ %d)" % (m1 + c, sign, m2 + c), sign == real
            # 오차함수로 검산
            px, py = pz_true(zx, INF), pz_true(zy, INF)
            assert (px > py) == (real == ">")
        if (tr1, tr2, tr3) == tuple(bool(x) for x in truth):
            break
    else:
        raise AssertionError("q7")
    box, opts, an, key = bogi(r, [(st1, tr1), (st2, tr2), (st3, tr3)])
    return dict(type="mc", prompt="두 확률변수 X, Y가 각각 정규분포 N(%d, %d^2), N(%d, %d^2)을 따를 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (m1, s1, m2, s2),
                box=box, choices=opts, answer=an,
                why="정규분포 곡선은 x = m에 대하여 대칭이고 σ가 작을수록 가운데가 높고 폭이 좁다. 확률은 Z = (X − m)/σ로 표준화하여 비교한다. ㄱ %s, ㄴ %s, ㄷ %s. 옳은 것: %s." % ("참" if tr1 else "거짓", "참" if tr2 else "거짓", "참" if tr3 else "거짓", key),
                topic="정규분포의 성질", level="중")


def q8(r):
    c = r.choice(CTX)
    while True:
        m, s = r.choice(c[4]), r.choice(c[5])
        z1, z2 = zrange(r, r.choice(["ge", "le", "two"]))
        if all(abs(z) == INF or (z * s).denominator == 1 for z in (z1, z2)):
            break
    ans = nprob(z1, z2)
    u = U(c[3])
    if z2 == INF:
        rng = "%d%s 이상" % (xval(m, s, z1), u)
    elif z1 == -INF:
        rng = "%d%s 이하" % (xval(m, s, z2), u)
    else:
        rng = "%d%s 이상 %d%s 이하" % (xval(m, s, z1), u, xval(m, s, z2), u)
    kind = r.choice(["확률", "인원", "퍼센트"])
    if kind == "확률":
        q = "%s %s일 확률을 아래 표준정규분포표를 이용하여 구한 것은?" % (jo(c[1], "이", "가"), rng)
        ch, an = mcz(r, ans, zwrong(z1, z2, ans))
        tail = "%s." % d4(ans)
    elif kind == "인원":
        N = 10000
        q = "%s %d%s 중에서 %s %s인 것은 몇 %s인지 아래 표준정규분포표를 이용하여 구한 것은?" % (c[7], N, c[6], jo(c[2], "이", "가"), rng, c[6])
        ws = zwrong(z1, z2, ans)
        ch, an = mcq(r, ans, ws, lo=0, hi=10000, step=100)
        tail = "%s이므로 %d × %s = %d(%s)." % (d4(ans), N, d4(ans), ans, c[6])
    else:
        q = "%s %s인 것은 전체의 몇 %%인지 아래 표준정규분포표를 이용하여 구한 것은?" % (jo(c[2], "이", "가"), rng)
        pc = lambda v: ("%.2f" % (v / 100)).rstrip("0").rstrip(".")
        ws = [w for w in zwrong(z1, z2, ans)]
        t_ch, an = mcz(r, ans, ws)
        ch = [pc(int(round(float(x) * 10000))) for x in t_ch]
        assert len(set(ch)) == 5
        tail = "%s이므로 %s %%." % (d4(ans), pc(ans))
    return dict(type="mc", prompt="%s 평균이 %d%s, 표준편차가 %d%s인 정규분포를 따른다고 한다. %s" % (jo(c[0], "은", "는"), m, u, s, u, q),
                table=ztable([z1, z2]), choices=ch, answer=an,
                why="%s X라 하면 X는 N(%d, %d^2)을 따른다. %s = %s = %s" % (jo(c[2], "을", "를"), m, s, ztxt(z1, z2), zcalc(z1, z2), tail), topic="정규분포의 활용", level="중")


def q9(r):
    c = r.choice(CTX)
    while True:
        m, s = r.choice(c[4]), r.choice(c[5])
        z = r.choice([F(1), F(3, 2), F(2), F(5, 2), F(1, 2)])
        if (z * s).denominator == 1:
            break
    top = r.random() < 0.6
    p = 5000 - TB[z]
    check_pz(z, INF, p)
    pct = ("%.2f" % (p / 100)).rstrip("0").rstrip(".")
    u = U(c[3])
    if top:
        k = xval(m, s, z)
        q = "%s 상위 %s %% 이내에 속하려면 %s 최소 몇 %s 이상이어야 하는가?" % (jo(c[2], "이", "가"), pct, jo(c[2], "은", "는"), c[3])
        why = "P(X ≥ k) = %s = 0.5 − %s에서 [[k − %d/%d]] = %s, k = %d." % (d4(p), d4(TB[z]), m, s, zs(z), k)
        wrong = [xval(m, s, -z), k + s, k - s, m + s, m, k + 2 * s, k - 2 * s]
    else:
        k = xval(m, s, -z)
        q = "%s 하위 %s %% 이내에 속하려면 %s 최대 몇 %s 이하이어야 하는가?" % (jo(c[2], "이", "가"), pct, jo(c[2], "은", "는"), c[3])
        why = "P(X ≤ k) = %s = 0.5 − %s에서 [[k − %d/%d]] = −%s, k = %d." % (d4(p), d4(TB[z]), m, s, zs(z), k)
        wrong = [xval(m, s, z), k + s, k - s, m - s, m, k - 2 * s, k + 2 * s]
    ch, an = mcq(r, k, wrong, lo=0, step=s)
    return dict(type="mc", prompt="%s 평균이 %d%s, 표준편차가 %d%s인 정규분포를 따른다고 한다. 아래 표준정규분포표를 이용할 때, %s" % (jo(c[0], "은", "는"), m, u, s, u, q),
                table=ztable([z]), choices=ch, answer=an, why=why, topic="정규분포의 활용(경계값 구하기)", level="중상")


def q10(r):
    while True:
        m1, m2 = r.sample([40, 50, 60, 70, 80, 100], 2)
        s1, s2 = r.sample([2, 3, 4, 5, 6, 8, 10], 2)
        z = r.choice([F(k, 2) for k in range(-6, 7) if k != 0])
        if (z * s1).denominator != 1 or (z * s2).denominator != 1:
            continue
        a = xval(m1, s1, z)
        kind = r.choice(["leGe", "same", "m구하기"])
        if kind == "leGe":
            ans = xval(m2, s2, -z)
            prompt = "두 확률변수 X, Y가 각각 정규분포 N(%d, %d^2), N(%d, %d^2)을 따른다. P(X ≤ %d) = P(Y ≥ k)일 때, 상수 k의 값은?" % (m1, s1, m2, s2, a)
            why = "P(Z ≤ [[%d − %d/%d]]) = P(Z ≥ [[k − %d/%d]])이므로 [[k − %d/%d]] = %s, k = %d." % (a, m1, s1, m2, s2, m2, s2, dnum(-z).replace("-", "−"), ans)
            assert F(a - m1, s1) == -F(ans - m2, s2)
            wrong = [xval(m2, s2, z), m2 + (a - m1), m2 - (a - m1), ans + s2, ans - s2, m2, a]
        elif kind == "same":
            ans = xval(m2, s2, z)
            prompt = "두 확률변수 X, Y가 각각 정규분포 N(%d, %d^2), N(%d, %d^2)을 따른다. P(X ≥ %d) = P(Y ≥ k)일 때, 상수 k의 값은?" % (m1, s1, m2, s2, a)
            why = "[[%d − %d/%d]] = [[k − %d/%d]]이므로 [[k − %d/%d]] = %s, k = %d." % (a, m1, s1, m2, s2, m2, s2, dnum(z).replace("-", "−"), ans)
            assert F(a - m1, s1) == F(ans - m2, s2)
            wrong = [xval(m2, s2, -z), m2 + (a - m1), m2 - (a - m1), ans + s2, ans - s2, m2, a]
        else:
            b = xval(m2, s2, -z)
            ans = m2
            prompt = "두 확률변수 X, Y가 각각 정규분포 N(%d, %d^2), N(m, %d^2)을 따른다. P(X ≤ %d) = P(Y ≥ %d)일 때, 상수 m의 값은?" % (m1, s1, s2, a, b)
            why = "[[%d − %d/%d]] = −[[%d − m/%d]]이므로 %d − m = %s, m = %d." % (a, m1, s1, b, s2, b, dnum(-z * s2).replace("-", "−"), ans)
            assert F(a - m1, s1) == -F(b - ans, s2)
            wrong = [b - (a - m1), b + (a - m1), 2 * b - m2 if 2 * b - m2 > 0 else m2 + s2, m2 + s2, m2 - s2, m1, b]
        if ans > 0 and ans != a:
            break
    ch, an = mcq(r, ans, wrong, lo=0, step=1 if s2 < 4 else 2)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="두 정규분포의 표준화 비교", level="중상")


BIN = [(100, F(1, 2)), (400, F(1, 5)), (150, F(3, 5)), (180, F(1, 6)), (72, F(1, 3)), (192, F(1, 4)), (100, F(1, 5)), (450, F(1, 3)), (64, F(1, 2)), (400, F(1, 2)), (225, F(1, 5)),
       (600, F(2, 5)), (162, F(1, 3)), (144, F(1, 2)), (288, F(1, 3)), (432, F(1, 4)), (300, F(1, 4)), (720, F(1, 6)), (196, F(1, 2)), (256, F(1, 2)), (150, F(2, 5)), (48, F(1, 4))]


BIN = [(n, p) for n, p in BIN if (n * p).denominator == 1 and (n * p * (1 - p)).denominator == 1 and isqrt(int(n * p * (1 - p))) ** 2 == n * p * (1 - p)]
assert len(BIN) >= 18


def bin_case(r):
    while True:
        n, p = r.choice(BIN)
        mean, var = n * p, n * p * (1 - p)
        sd = isqrt(int(var))
        assert var.denominator == 1 and sd * sd == var and mean.denominator == 1
        if n * p >= 5 and n * (1 - p) >= 5:
            return n, p, int(mean), sd


def q11(r):
    while True:
        n, p, mean, sd = bin_case(r)
        z1, z2 = zrange(r)
        if all(abs(z) == INF or (z * sd).denominator == 1 for z in (z1, z2)):
            lo_ = None if z1 == -INF else xval(mean, sd, z1)
            hi_ = None if z2 == INF else xval(mean, sd, z2)
            if (lo_ is None or 0 <= lo_ <= n) and (hi_ is None or 0 <= hi_ <= n):
                break
    ans = nprob(z1, z2)
    q = ptxt(str, lo_, hi_)
    ch, an = mcz(r, ans, zwrong(z1, z2, ans))
    return dict(type="mc", prompt="확률변수 X가 이항분포 B(%d, %s)를 따를 때, 아래 표준정규분포표를 이용하여 구한 %s의 값은?" % (n, fs(p), q),
                table=ztable([z1, z2]), choices=ch, answer=an,
                why="E(X) = %d × %s = %d, V(X) = %d × %s × %s = %d = %d^2. n이 충분히 크므로 X는 근사적으로 N(%d, %d^2)을 따른다. %s = %s = %s." % (
                    n, plain(p), mean, n, plain(p), plain(1 - p), sd * sd, sd, mean, sd, ztxt(z1, z2), zcalc(z1, z2), d4(ans)),
                topic="이항분포와 정규분포의 관계", level="상")


def q12(r):
    while True:
        m = r.choice([20, 30, 40, 50, 60, 100])
        s = r.choice([2, 4, 6, 8, 10])
        d = r.choice([1, 2, 3, 5, 7])
        a, b = m - d, m + d
        z0 = r.choice([F(-2), F(-1), F(1), F(2), F(3, 2), F(-3, 2)])
        if (z0 * s).denominator != 1:
            continue
        c = xval(m, s, z0)
        if c in (a, b):
            continue
        pc = nprob(-INF, z0) if z0 < 0 or r.random() < 0.5 else None
        given = ("P(X ≤ %d) = %s" % (c, d4(nprob(-INF, z0)))) if pc is not None else ("P(X ≥ %d) = %s" % (c, d4(nprob(z0, INF))))
        kind = r.choice(["확률", "sigma"])
        # σ 가 하나뿐인지: 주어진 확률과 표의 값이 맞는 z 는 z0 하나
        tgt = nprob(-INF, z0)
        assert [z for z in ZALL if pz(-INF, z) == tgt] == [z0]
        if kind == "sigma":
            ans = s
            prompt = "확률변수 X가 정규분포 N(m, σ^2)을 따르고 X의 확률밀도함수 f(x)가 %s 만족시킨다. %s일 때, 아래 표준정규분포표를 이용하여 구한 σ의 값은?" % (jo("f(%d) = f(%d)" % (a, b), "을", "를"), given)
            why = "f(%d) = f(%d)에서 m = %d. %s에서 [[%d − %d/σ]] = %s이므로 σ = %d." % (a, b, m, given, c, m, zsg(z0), s)
            wrong = [s * 2, s // 2, abs(c - m), s + 1, s - 1, s + 2, d, 2 * d]
            ch, an = mcq(r, ans, wrong, lo=0, step=1)
            tb = ztable([z0])
        else:
            za, zb = sorted(r.sample([F(-2), F(-1), F(1), F(2), F(-3, 2), F(3, 2), F(5, 2), F(-5, 2), F(1, 2), F(-1, 2)], 2))
            if (za * s).denominator != 1 or (zb * s).denominator != 1 or xval(m, s, za) <= 0:
                continue
            lo_, hi_ = xval(m, s, za), xval(m, s, zb)
            ans = nprob(za, zb)
            prompt = "확률변수 X가 정규분포 N(m, σ^2)을 따르고 X의 확률밀도함수 f(x)가 %s 만족시킨다. %s일 때, 아래 표준정규분포표를 이용하여 구한 P(%d ≤ X ≤ %d)의 값은?" % (jo("f(%d) = f(%d)" % (a, b), "을", "를"), given, lo_, hi_)
            why = "f(%d) = f(%d)에서 m = %d. %s에서 [[%d − %d/σ]] = %s, σ = %d. 구하는 확률은 %s = %s = %s." % (a, b, m, given, c, m, zsg(z0), s, ztxt(za, zb), zcalc(za, zb), d4(ans))
            ch, an = mcz(r, ans, zwrong(za, zb, ans))
            tb = ztable([z0, za, zb])
        break
    return dict(type="mc", prompt=prompt, table=tb, choices=ch, answer=an, why=why, topic="정규분포(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        b = r.choice([1, 2, 3, 4, 5])
        k = F(1, b * b)                      # f(x) = kx (0 ≤ x ≤ b), k(2b − x) (b ≤ x ≤ 2b): 넓이 b·(kb) = 1
        f = sp.Piecewise((sp.Rational(1, b * b) * X_, X_ <= b), (sp.Rational(1, b * b) * (2 * b - X_), True))
        assert integ(f, 0, 2 * b) == 1
        lo_, hi_ = sorted(r.sample([F(i, 2) for i in range(0, 4 * b + 1)], 2))
        if lo_.denominator != 1 and hi_.denominator != 1 and r.random() < 0.7:
            continue
        ans = integ(f, lo_, hi_)
        # 넓이로 검산: F(t) = P(X ≤ t)
        cdf = lambda t: k * t * t / 2 if t <= b else 1 - k * (2 * b - t) ** 2 / 2
        assert ans == cdf(hi_) - cdf(lo_)
        if 0 < ans < 1 and ans.denominator <= 60 and (lo_, hi_) != (0, 2 * b) and not (lo_ == 0 and hi_ == b) and not (lo_ == b and hi_ == 2 * b):
            break
    q = "P(%s ≤ X ≤ %s)" % (fs(lo_), fs(hi_)) if lo_ > 0 and hi_ < 2 * b else ("P(X ≤ %s)" % fs(hi_) if lo_ == 0 else "P(X ≥ %s)" % fs(lo_))
    fxt = "0 ≤ x ≤ %d에서 f(x) = kx, %d ≤ x ≤ %d에서 f(x) = k(%d − x)" % (b, b, 2 * b, 2 * b)
    return dict(type="short", prompt="연속확률변수 X가 갖는 값의 범위는 0 ≤ X ≤ %d이고, X의 확률밀도함수 f(x)는 %s이다. %s의 값을 구하시오. (단, k는 상수이다.)" % (2 * b, fxt, q),
                answer=plain(ans), accept=facc(ans),
                why="그래프는 밑변 %d, 높이 %s인 삼각형이고 넓이가 1이므로 k = %s. 구하는 확률은 x = %s부터 x = %s까지의 넓이 %s." % (2 * b, "k" if b == 1 else "%dk" % b, plain(k), plain(lo_), plain(hi_), plain(ans)),
                topic="확률밀도함수(삼각형 모양)", level="중")


def s14(r):
    c = r.choice(CTX)
    while True:
        m, s = r.choice(c[4]), r.choice(c[5])
        z = r.choice([F(1), F(3, 2), F(2), F(5, 2), F(1, 2)])
        if (z * s).denominator == 1:
            break
    side = r.choice(["ge", "le"])
    p = 5000 - TB[z]
    check_pz(z, INF, p)
    k = xval(m, s, z) if side == "ge" else xval(m, s, -z)
    u = U(c[3])
    cond = "P(X ≥ k) = %s" % d4(p) if side == "ge" else "P(X ≤ k) = %s" % d4(p)
    zz = zs(z) if side == "ge" else "−" + zs(z)
    prompt = ("확률변수 X가 정규분포 N(%d, %d^2)을 따를 때, 아래 표준정규분포표를 이용하여 %s%s 만족시키는 상수 k의 값을 구하시오. (풀이 과정을 쓰시오.)"
              % (m, s, cond, "을" if BAT[d4(p)[-1]] else "를"))
    return dict(type="essay", prompt=prompt, table=ztable([z]), h=44, answer=str(k),
                model="Z = [[X − %d/%d]]는 N(0, 1)을 따른다. %s에서 P(Z %s [[k − %d/%d]]) = 0.5 − %s이고 표에서 P(0 ≤ Z ≤ %s) = %s이므로 [[k − %d/%d]] = %s. 따라서 k = %d + %s × %d = %d."
                      % (m, s, cond, "≥" if side == "ge" else "≤", m, s, d4(TB[z]), zs(z), d4(TB[z]), m, s, zz, m, zz if side == "ge" else "(%s)" % zz, s, k),
                keyPoints=["표준화 Z = (X − %d)/%d" % (m, s), "(k − %d)/%d = %s" % (m, s, zz), "k = %d" % k],
                rubric=[{"text": "Z = %s 표준화하여 P(Z %s (k − %d)/%d) = %s로 나타냄" % (jo("(X − %d)/%d" % (m, s), "으로", "로"), "≥" if side == "ge" else "≤", m, s, d4(p)), "points": 3},
                        {"text": "%s = 0.5 − %s임을 이용하여 (k − %d)/%d = %s" % (d4(p), d4(TB[z]), m, s, zz), "points": 3},
                        {"text": "k = %d" % k, "points": 2}],
                topic="표준정규분포표로 경계값 구하기", level="중상")


def s15(r):
    c = r.choice(CTX)
    while True:
        m, s = r.choice(c[4]), r.choice(c[5])
        z1, z2 = zrange(r, r.choice(["two", "ge", "le"]))
        zt = r.choice([F(1), F(3, 2), F(2), F(5, 2)])
        zs_ = [z for z in (z1, z2) if abs(z) != INF]
        if all((z * s).denominator == 1 for z in zs_ + [zt]) and zt not in [abs(z) for z in zs_] and len({abs(z) for z in zs_} | {zt}) <= 3:
            break
    ans1 = nprob(z1, z2)
    top = 5000 - TB[zt]
    k = xval(m, s, zt)
    pct = ("%.2f" % (top / 100)).rstrip("0").rstrip(".")
    u = U(c[3])
    if z2 == INF:
        rng = "%d%s 이상" % (xval(m, s, z1), u)
    elif z1 == -INF:
        rng = "%d%s 이하" % (xval(m, s, z2), u)
    else:
        rng = "%d%s 이상 %d%s 이하" % (xval(m, s, z1), u, xval(m, s, z2), u)
    prompt = ("%s 평균이 %d%s, 표준편차가 %d%s인 정규분포를 따른다고 한다. 아래 표준정규분포표를 이용하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s %s일 확률을 구하시오.\n(2) %s 상위 %s %% 이내에 속하려면 %s 최소 몇 %s 이상이어야 하는지 구하시오.") % (
        jo(c[0], "은", "는"), m, u, s, u, jo(c[1], "이", "가"), rng, jo(c[2], "이", "가"), pct, jo(c[2], "은", "는"), c[3])
    return dict(type="essay", prompt=prompt, h=56, table=ztable(zs_ + [zt]), answer="(1) %s (2) %d%s" % (d4(ans1), k, u),
                model="%s X라 하면 X는 N(%d, %d^2)을 따르고 Z = [[X − %d/%d]]는 N(0, 1)을 따른다. (1) %s = %s = %s. (2) P(X ≥ k) = %s = 0.5 − %s이므로 [[k − %d/%d]] = %s, k = %d."
                      % (jo(c[2], "을", "를"), m, s, m, s, ztxt(z1, z2), zcalc(z1, z2), d4(ans1), d4(top), d4(TB[zt]), m, s, zs(zt), k),
                keyPoints=["표준화 Z = (X − %d)/%d" % (m, s), "(1) %s" % d4(ans1), "(k − %d)/%d = %s" % (m, s, zs(zt)), "(2) %d" % k],
                rubric=[{"text": "(1) 표준화하여 %s로 나타냄" % ztxt(z1, z2), "points": 3}, {"text": "(1) %s" % d4(ans1), "points": 2},
                        {"text": "(2) P(Z ≥ (k − %d)/%d) = %s에서 (k − %d)/%d = %s" % (m, s, d4(top), m, s, zs(zt)), "points": 3},
                        {"text": "(2) %d%s" % (k, u), "points": 2}],
                topic="정규분포의 활용", level="상")


def s16(r):
    ctxs = [("한 개의 주사위를 %d번 던질 때, 1의 눈이 나오는 횟수", F(1, 6), "주사위를 한 번 던질 때 1의 눈이 나올 확률"),
            ("한 개의 동전을 %d번 던질 때, 앞면이 나오는 횟수", F(1, 2), "동전을 한 번 던질 때 앞면이 나올 확률"),
            ("한 개의 주사위를 %d번 던질 때, 3의 배수의 눈이 나오는 횟수", F(1, 3), "주사위를 한 번 던질 때 3의 배수의 눈이 나올 확률"),
            ("오지선다형 문제 %d개에 임의로 답을 하나씩 고를 때, 맞힌 문제의 개수", F(1, 5), "한 문제를 맞힐 확률"),
            ("사지선다형 문제 %d개에 임의로 답을 하나씩 고를 때, 맞힌 문제의 개수", F(1, 4), "한 문제를 맞힐 확률"),
            ("발아율이 60 %%인 씨앗 %d개를 심을 때, 싹이 트는 씨앗의 개수", F(3, 5), "씨앗 한 개가 싹이 틀 확률"),
            ("자유투 성공률이 40 %%인 선수가 자유투를 %d번 던질 때, 성공하는 횟수", F(2, 5), "자유투를 한 번 던져 성공할 확률")]
    while True:
        txt, p, ptx = r.choice(ctxs)
        cands = [(n, pp) for n, pp in BIN if pp == p]
        if not cands:
            continue
        n, _ = r.choice(cands)
        mean, var = n * p, n * p * (1 - p)
        sd = isqrt(int(var))
        assert sd * sd == var
        mean = int(mean)
        z1, z2 = zrange(r)
        if all(abs(z) == INF or (z * sd).denominator == 1 for z in (z1, z2)):
            lo_ = None if z1 == -INF else xval(mean, sd, z1)
            hi_ = None if z2 == INF else xval(mean, sd, z2)
            if (lo_ is None or 0 <= lo_ <= n) and (hi_ is None or 0 <= hi_ <= n):
                break
    ans2 = nprob(z1, z2)
    q = ptxt(str, lo_, hi_)
    prompt = ("%s X라 하자. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) X의 평균과 표준편차를 각각 구하시오.\n(2) 아래 표준정규분포표를 이용하여 %s의 값을 구하시오."
              % (jo(txt % n, "을", "를"), q))
    return dict(type="essay", prompt=prompt, table=ztable([z1, z2]), h=62, answer="(1) 평균 %d, 표준편차 %d (2) %s" % (mean, sd, d4(ans2)),
                model=("%s은 %s이므로 X는 이항분포 B(%d, %s)를 따른다. (1) E(X) = %d × %s = %d, V(X) = %d × %s × %s = %d이므로 σ(X) = %d. "
                       "(2) n = %s 충분히 크므로 X는 근사적으로 정규분포 N(%d, %d^2)을 따른다. Z = [[X − %d/%d]]로 표준화하면 %s = %s = %s = %s.") % (
                    ptx, plain(p), n, plain(p), n, plain(p), mean, n, plain(p), plain(1 - p), sd * sd, sd, jo(n, "은", "는"), mean, sd, mean, sd, q, ztxt(z1, z2), zcalc(z1, z2), d4(ans2)),
                keyPoints=["B(%d, %s)" % (n, plain(p)), "평균 %d, 표준편차 %d" % (mean, sd), "N(%d, %d^2)으로 근사" % (mean, sd), "(2) %s" % d4(ans2)],
                rubric=[{"text": "X가 이항분포 B(%d, %s)를 따름을 밝힘" % (n, plain(p)), "points": 2},
                        {"text": "(1) 평균 %d, 표준편차 %d" % (mean, sd), "points": 4},
                        {"text": "(2) X가 근사적으로 N(%d, %d^2)을 따름을 이용하여 %s로 표준화" % (mean, sd, ztxt(z1, z2)), "points": 4},
                        {"text": "(2) %s" % d4(ans2), "points": 4}],
                topic="이항분포와 정규분포의 관계(활용)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
