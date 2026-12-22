#!/usr/bin/env python3
"""확통-08 연속확률분포와 정규분포 (p-normal) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 확통팀, 2026-12-22).
범위: 연속확률변수·확률밀도함수의 성질, 정규분포 N(m, σ^2)의 성질, 표준화, 표준정규분포의 확률(문항에 값 제시), 이항분포와 정규분포의 관계.
확률은 표의 값(만분율)으로 계산하고 오차함수 참값과 맞는지 assert. 빈칸 문장은 한 줄에 들어가게 짧게 쓴다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from math import isqrt
from stage_common import run_concept, F, fs, plain
from pst_lib import jo, BAT, facc, TB, INF, pz, check_pz, d4, zs

_spec = importlib.util.spec_from_file_location("pnormal3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_p-normal.py"))
P3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P3)
BIN, nprob, zcalc, ztxt, zsg, xval, dnum, integ, X_ = P3.BIN, P3.nprob, P3.zcalc, P3.ztxt, P3.zsg, P3.xval, P3.dnum, P3.integ, P3.X_
import sympy as sp

META = dict(unit="p-normal", tag="확통-08", title="연속확률분포와 정규분포", grade="확률과 통계")


def fr(v):
    return dict(answer=plain(v), accept=facc(v))


def dec(v):
    """만분율 → 0.xxxx 정답과 허용 표기"""
    s = d4(v)
    return dict(answer=s, accept=[s, s[1:], s.rstrip("0")])


def num(v, extra=()):
    s = dnum(v)
    return dict(answer=s, accept=list(dict.fromkeys([s, s.replace("-", "−")] + list(extra))))


def b1(r):
    p, a, ac = r.choice([
        ("어떤 범위의 모든 실수 값을 가지는 확률변수를 ( )확률변수라 한다.", "연속", ["연속확률변수"]),
        ("연속확률변수 X의 확률을 넓이로 나타내는 함수 f(x)를 ( )라 한다.", "확률밀도함수", ["확률 밀도 함수", "확률밀도 함수"]),
        ("평균 0, 분산 1인 정규분포 N(0, 1)을 ( )라 한다.", "표준정규분포", ["표준 정규분포", "표준 정규 분포"]),
        ("X를 Z = (X − m)/σ로 바꾸는 것을 ( )라 한다.", "표준화", ["표준화한다"]),
        ("종 모양의 곡선으로 나타나는 연속확률분포 N(m, σ^2)을 ( )라 한다.", "정규분포", ["정규 분포"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="용어")


def b2(r):
    p, a, ac = r.choice([
        ("확률밀도함수의 그래프와 x축 사이의 전체 넓이는 ( )이다.", "1", []),
        ("연속확률변수 X에 대하여 P(X = a) = ( )", "0", []),
        ("확률밀도함수 f(x)의 값은 항상 ( ) 이상이다.", "0", []),
        ("P(a ≤ X ≤ b)는 f(x)의 그래프와 x축 사이의 ( )와 같다.", "넓이", []),
        ("연속확률변수에서 P(a ≤ X ≤ b)와 P(a < X < b)의 값은 서로 ( ).", "같다", ["같음", "같"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="확률밀도함수의 성질")


def b3(r):
    a = r.choice([2, 3, 4, 5, 6, 8, 10])
    assert integ(sp.Rational(1, a), 0, a) == 1
    return dict(prompt="확률밀도함수가 f(x) = k (0 ≤ x ≤ %d)일 때, k = ( )" % a, topic="확률밀도함수(상수)", why="%d × k = 1" % a, **fr(F(1, a)))


def b4(r):
    a = r.choice([4, 5, 6, 8, 10])
    c, d = sorted(r.sample(range(0, a + 1), 2))
    if (c, d) == (0, a):
        c = 1
    v = integ(sp.Rational(1, a), c, d)
    assert v == F(d - c, a)
    return dict(prompt="f(x) = [[1/%d]] (0 ≤ x ≤ %d)일 때, P(%d ≤ X ≤ %d) = ( )" % (a, a, c, d), topic="넓이로 확률 구하기", why="%d × 1/%d" % (d - c, a), **fr(v))


def b5(r):
    a = r.choice([2, 3, 4, 5, 6])
    k = F(2, a * a)
    assert integ(sp.Rational(2, a * a) * X_, 0, a) == 1
    if r.random() < 0.5 or a < 2:
        return dict(prompt="확률밀도함수가 f(x) = kx (0 ≤ x ≤ %d)일 때, k = ( )" % a, topic="확률밀도함수(일차)", why="1/2 × %d × %dk = 1" % (a, a), **fr(k))
    c = r.randint(1, a - 1)
    v = integ(sp.Rational(2, a * a) * X_, 0, c)
    assert v == F(c * c, a * a)
    return dict(prompt="f(x) = %sx (0 ≤ x ≤ %d)일 때, P(X ≤ %d) = ( )" % (fs(k) if k != 1 else "", a, c), topic="확률밀도함수(일차)", why="1/2 × %d × %s" % (c, plain(k * c)), **fr(v))


def b6(r):
    m = r.choice([10, 20, 30, 50, 60, 100]); s = r.choice([2, 3, 4, 5, 6, 10])
    k = r.choice(["기호", "표준편차", "분산", "평균"])
    if k == "기호":
        return dict(prompt="평균 m, 표준편차 σ인 정규분포를 N(m, ( ))로 나타낸다.", answer="σ^2", accept=["σ²", "σ^(2)"], topic="정규분포의 기호")
    if k == "표준편차":
        return dict(prompt="정규분포 N(%d, %d)의 표준편차는 ( )" % (m, s * s), topic="정규분포의 기호 읽기", why="√{%d}" % (s * s), **num(s))
    if k == "분산":
        return dict(prompt="정규분포 N(%d, %d^2)의 분산은 ( )" % (m, s), topic="정규분포의 기호 읽기", **num(s * s))
    return dict(prompt="정규분포 N(%d, %d^2)의 평균은 ( )" % (m, s), topic="정규분포의 기호 읽기", **num(m))


def b7(r):
    m = r.choice([20, 30, 40, 50, 60, 100]); s = r.choice([2, 4, 5, 10])
    k = r.choice(["축", "절반", "대칭", "축수"])
    if k == "축":
        return dict(prompt="N(m, σ^2)의 곡선은 직선 x = ( )에 대하여 대칭이다.", answer="m", accept=[], topic="정규분포 곡선의 대칭성")
    if k == "절반":
        return dict(prompt="X가 N(%d, %d^2)을 따를 때, P(X ≥ %d) = ( )" % (m, s, m), answer="0.5", accept=["0.5", ".5", "1/2", "[[1/2]]"], topic="정규분포 곡선의 대칭성")
    if k == "축수":
        return dict(prompt="N(%d, %d^2)의 곡선은 직선 x = ( )에 대하여 대칭이다." % (m, s), topic="정규분포 곡선의 대칭성", **num(m))
    d = r.randint(1, 9)
    return dict(prompt="X가 N(%d, %d^2)을 따를 때, P(X ≤ %d) = P(X ≥ ( ))" % (m, s, m - d), topic="정규분포 곡선의 대칭성", why="%d에 대하여 대칭" % m, **num(m + d))


def b8(r):
    p, a, ac = r.choice([
        ("m이 일정할 때 σ가 커지면 곡선의 가운데 높이는 ( )진다.", "낮아", ["낮", "낮아진다"]),
        ("m이 일정할 때 σ가 작아지면 곡선의 가운데 높이는 ( )진다.", "높아", ["높", "높아진다"]),
        ("σ가 일정할 때 m이 커지면 곡선은 ( )쪽으로 평행이동한다.", "오른", ["오른쪽", "우"]),
        ("σ가 일정할 때 m이 달라져도 곡선의 ( )은 변하지 않는다.", "모양", ["모양과 크기", "형태"]),
        ("정규분포 곡선과 x축 사이의 넓이는 ( )이다.", "1", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="정규분포 곡선의 모양")


def b9(r):
    p, a, ac = r.choice([
        ("X가 N(m, σ^2)을 따를 때, Z = (X − ( ))/σ는 N(0, 1)을 따른다.", "m", []),
        ("X가 N(m, σ^2)을 따를 때, Z = (X − m)/( )는 N(0, 1)을 따른다.", "σ", ["시그마"]),
        ("표준정규분포는 N(( ), 1)이다.", "0", []),
        ("표준정규분포는 N(0, ( ))이다.", "1", ["1^2"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="표준화")


def b10(r):
    while True:
        m = r.choice([20, 30, 40, 50, 60, 70, 100]); s = r.choice([2, 4, 5, 6, 8, 10])
        z = F(r.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6]), 2)
        if (z * s).denominator == 1:
            break
    x = xval(m, s, z)
    return dict(prompt="X가 N(%d, %d^2)을 따를 때, X = %d을 표준화한 값은 Z = ( )".replace("%d을 표준화", "%d%s 표준화") % (m, s, x, "을" if BAT[str(x)[-1]] else "를"),
                topic="표준화 계산", why="(%d − %d) ÷ %d" % (x, m, s), **num(z))


def b11(r):
    while True:
        m = r.choice([20, 30, 40, 50, 60, 70, 100]); s = r.choice([2, 4, 5, 6, 8, 10])
        z = F(r.choice([-4, -3, -2, 2, 3, 4, 5]), 2)
        if (z * s).denominator == 1:
            break
    x = xval(m, s, z)
    sign = r.choice(["≤", "≥"])
    return dict(prompt="X가 N(%d, %d^2)을 따를 때, P(X %s %d) = P(Z %s ( ))" % (m, s, sign, x, sign), topic="표준화하여 확률 나타내기", why="(%d − %d) ÷ %d" % (x, m, s), **num(z))


def b12(r):
    z = r.choice([F(1), F(3, 2), F(2), F(5, 2), F(1, 2)])
    t = TB[z]
    k = r.choice(["ge", "le", "neg"])
    if k == "ge":
        v = nprob(z, INF); q = "P(Z ≥ %s)" % zs(z)
    elif k == "le":
        v = nprob(-INF, z); q = "P(Z ≤ %s)" % zs(z)
    else:
        v = nprob(-INF, -z); q = "P(Z ≤ −%s)" % zs(z)
    return dict(prompt="P(0 ≤ Z ≤ %s) = %s일 때, %s = ( )" % (zs(z), d4(t), q), topic="표준정규분포의 확률", why=zcalc(*((z, INF) if k == "ge" else (-INF, z) if k == "le" else (-INF, -z))), **dec(v))


def b13(r):
    z = r.choice([F(1), F(3, 2), F(2), F(5, 2), F(1, 2)])
    t = TB[z]
    k = r.choice(["sym", "neg0"])
    if k == "sym":
        v = nprob(-z, z); q = "P(−%s ≤ Z ≤ %s)" % (zs(z), zs(z)); why = "2 × %s" % d4(t)
    else:
        v = nprob(-z, F(0)); q = "P(−%s ≤ Z ≤ 0)" % zs(z); why = "대칭이므로 %s" % d4(t)
    return dict(prompt="P(0 ≤ Z ≤ %s) = %s일 때, %s = ( )" % (zs(z), d4(t), q), topic="표준정규분포의 대칭성", why=why, **dec(v))


def b14(r):
    while True:
        m = r.choice([30, 40, 50, 60, 70, 100]); s = r.choice([2, 4, 6, 8, 10])
        z = r.choice([F(1), F(3, 2), F(2), F(1, 2)])
        if (z * s).denominator == 1:
            break
    k = r.choice(["le", "ge", "mid"])
    if k == "le":
        v = nprob(-INF, z); q = "P(X ≤ %d)" % xval(m, s, z)
    elif k == "ge":
        v = nprob(z, INF); q = "P(X ≥ %d)" % xval(m, s, z)
    else:
        v = nprob(F(0), z); q = "P(%d ≤ X ≤ %d)" % (m, xval(m, s, z))
    return dict(prompt="X가 N(%d, %d^2), P(0 ≤ Z ≤ %s) = %s일 때, %s = ( )" % (m, s, zs(z), d4(TB[z]), q), topic="정규분포의 확률", **dec(v))


def b15(r):
    n, p = r.choice(BIN)
    mean = int(n * p); sd = isqrt(int(n * p * (1 - p)))
    assert sd * sd == n * p * (1 - p)
    k = r.choice(["평균", "표준편차", "분산"])
    if k == "평균":
        return dict(prompt="B(%d, %s)는 근사적으로 N(( ), %d^2)을 따른다." % (n, fs(p), sd), topic="이항분포와 정규분포", why="np = %d" % mean, **num(mean))
    if k == "표준편차":
        return dict(prompt="B(%d, %s)는 근사적으로 N(%d, ( )^2)을 따른다." % (n, fs(p), mean), topic="이항분포와 정규분포", why="npq = %d" % (sd * sd), **num(sd))
    return dict(prompt="X가 B(%d, %s)를 따를 때, V(X) = ( )" % (n, fs(p)), topic="이항분포의 분산", why="npq", **num(sd * sd))


# ------------------------------------------------------------------ 서술형
def e1(r):
    a = r.choice([2, 3, 4, 5, 6])
    k = F(2, a * a)
    c = r.randint(1, a - 1)
    side = r.choice(["le", "ge"])
    f = sp.Rational(2, a * a) * X_
    assert integ(f, 0, a) == 1
    v = integ(f, 0, c) if side == "le" else integ(f, c, a)
    assert v == (F(c * c, a * a) if side == "le" else 1 - F(c * c, a * a))
    q = "P(X ≤ %d)" % c if side == "le" else "P(X ≥ %d)" % c
    tail = ("x = %d까지의 삼각형의 넓이 [[1/2]] × %d × %s = %s" % (c, c, plain(k * c), plain(F(c * c, a * a)))) + ("" if side == "le" else "을(를) 1에서 빼면 %s" % plain(v))
    tail = tail.replace("을(를)", "을" if BAT[plain(F(c * c, a * a))[-1]] else "를")
    return dict(prompt="연속확률변수 X의 확률밀도함수가 f(x) = kx (0 ≤ x ≤ %d)일 때, 상수 k의 값과 %s의 값을 구하시오. (넓이를 이용한 과정을 쓰시오.)" % (a, q),
                model="그래프와 x축 사이의 넓이가 1이므로 [[1/2]] × %d × %dk = 1, k = %s. %s %s." % (a, a, plain(k), jo(q, "은", "는"), tail),
                keyPoints=["전체 넓이 1", "k = %s" % plain(k), "%s = %s" % (q, plain(v))],
                rubric=[{"text": "전체 넓이가 1임을 이용한 식 [[1/2]] × %d × %dk = 1" % (a, a), "points": 2}, {"text": "k = %s" % plain(k), "points": 1},
                        {"text": "%s = %s" % (q, plain(v)), "points": 2}], h=58)


def e2(r):
    while True:
        m = r.choice([40, 50, 60, 70, 100, 150]); s = r.choice([2, 4, 5, 6, 8, 10])
        z1, z2 = sorted(r.sample([F(-2), F(-1), F(1), F(2)], 2))
        if not (z1 > 0 or z2 < 0) or r.random() < 0.3:
            break
    v = nprob(z1, z2)
    a, b = xval(m, s, z1), xval(m, s, z2)
    return dict(prompt="확률변수 X가 정규분포 N(%d, %d^2)을 따를 때, P(%d ≤ X ≤ %d)의 값을 구하시오. (단, P(0 ≤ Z ≤ 1) = 0.3413, P(0 ≤ Z ≤ 2) = 0.4772이고, 표준화 과정을 쓰시오.)" % (m, s, a, b),
                model="Z = [[X − %d/%d]]로 놓으면 Z는 N(0, 1)을 따른다. P(%d ≤ X ≤ %d) = %s = %s = %s." % (m, s, a, b, ztxt(z1, z2), zcalc(z1, z2), d4(v)),
                keyPoints=["Z = (X − %d)/%d" % (m, s), ztxt(z1, z2), d4(v)],
                rubric=[{"text": "Z = %s 표준화함" % jo("(X − %d)/%d" % (m, s), "으로", "로"), "points": 1},
                        {"text": "%s로 나타냄" % ztxt(z1, z2), "points": 2}, {"text": "답 %s" % d4(v), "points": 2}], h=58)


def e3(r):
    while True:
        n, p = r.choice(BIN)
        mean = int(n * p); sd = isqrt(int(n * p * (1 - p)))
        z = r.choice([F(1), F(2), F(-1), F(-2)])
        x = xval(mean, sd, z)
        if 0 <= x <= n:
            break
    side = r.choice(["ge", "le"])
    v = nprob(z, INF) if side == "ge" else nprob(-INF, z)
    q = "P(X ≥ %d)" % x if side == "ge" else "P(X ≤ %d)" % x
    zr = (z, INF) if side == "ge" else (-INF, z)
    return dict(prompt="확률변수 X가 이항분포 B(%d, %s)를 따를 때, X의 평균과 표준편차를 구하고 %s의 값을 구하시오. (단, P(0 ≤ Z ≤ 1) = 0.3413, P(0 ≤ Z ≤ 2) = 0.4772)" % (n, fs(p), q),
                model="E(X) = %d × %s = %d, V(X) = %d × %s × %s = %d이므로 σ(X) = %d. n이 충분히 크므로 X는 근사적으로 N(%d, %d^2)을 따른다. %s = %s = %s = %s."
                      % (n, plain(p), mean, n, plain(p), plain(1 - p), sd * sd, sd, mean, sd, q, ztxt(*zr), zcalc(*zr), d4(v)),
                keyPoints=["평균 %d, 표준편차 %d" % (mean, sd), "N(%d, %d^2)" % (mean, sd), d4(v)],
                rubric=[{"text": "평균 %d, 표준편차 %d" % (mean, sd), "points": 2}, {"text": "근사적으로 N(%d, %d^2)을 따름을 이용해 %s로 표준화" % (mean, sd, ztxt(*zr)), "points": 2},
                        {"text": "답 %s" % d4(v), "points": 1}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
