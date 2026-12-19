#!/usr/bin/env python3
"""중3-07 「통계적 문제해결」(m3-stat) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 2022 개정 맞춤).
범위: 산포도(편차·분산·표준편차), 사분위수·사분위범위·상자그림(2022 개정에서 새로 들어옴), 산점도와 상관관계.
대푯값(평균·중앙값·최빈값)은 2022 개정에서 중1로 갔으므로 따로 묻지 않는다(평균은 편차·분산 계산에만 쓴다).
사분위수는 '중앙값을 기준으로 자료를 반으로 나누어 각 부분의 중앙값'으로 구하며, 교과서마다 처리가 다른 홀수 개 자료는 쓰지 않는다.
모든 정답은 Fraction 으로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import isqrt
from stage_common import run_concept, F, plain

META = dict(unit="m3-stat", tag="중3-07", title="통계적 문제해결", grade="중3")


def ds(x):
    """소수 표기: 7.5, 12, −0.4"""
    x = F(x)
    k = 0
    while (x * 10 ** k).denominator != 1:
        k += 1
        assert k < 6, x
    n = int(abs(x) * 10 ** k)
    s = str(n).rjust(k + 1, "0")
    s = s if k == 0 else s[:-k] + "." + s[-k:]
    return ("-" if x < 0 else "") + s


def acc(x):
    x = F(x)
    out = [ds(x)]
    if x.denominator > 1:
        out.append(plain(x))
    if x < 0:
        out.append("−" + ds(-x))
    return list(dict.fromkeys(out))


def mean(xs):
    return F(sum(xs), len(xs))


def var(xs):
    m = mean(xs)
    return sum((F(x) - m) ** 2 for x in xs) / len(xs)


def median(xs):
    s = sorted(xs); n = len(s)
    return F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)


def quartiles(xs):
    s = sorted(xs); n = len(s)
    assert n % 2 == 0
    return median(s[:n // 2]), median(s), median(s[n // 2:])


def surd(N):
    k, m = 1, N
    for p in range(2, isqrt(N) + 1):
        while m % (p * p) == 0:
            m //= p * p; k *= p
    if m == 1:
        return str(k)
    return ("" if k == 1 else str(k)) + "√{%d}" % m


def surd_plain(N):
    return surd(N).replace("√{", "√").replace("}", "")


def sh(xs):
    return ", ".join(map(str, xs))


def data_mean_int(r, n, lo=2, hi=20):
    while True:
        xs = [r.randint(lo, hi) for _ in range(n)]
        if sum(xs) % n == 0 and len(set(xs)) >= 3:
            return xs


# ------------------------------------------------------------------ 빈칸
DEF = [("자료가 흩어져 있는 정도를 하나의 수로 나타낸 값을 ( )라 한다.", "산포도", []),
       ("(편차) = (변량) − ( )", "평균", []),
       ("편차의 총합은 항상 ( )이다.", "0", []),
       ("편차의 제곱의 평균을 ( )이라 한다.", "분산", []),
       ("분산의 음이 아닌 제곱근을 ( )라 한다.", "표준편차", []),
       ("표준편차가 작을수록 변량들이 평균 가까이에 ( ) 있다.", "모여", ["모여있다", "모여 있다"])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="산포도의 뜻")


def b2(r):
    m = r.randint(50, 90)
    x = m + r.choice([v for v in range(-12, 13) if v])
    return dict(prompt="평균이 %d점인 자료에서 변량 %d점의 편차는 ( )점이다." % (m, x), answer=ds(x - m), accept=acc(x - m), topic="편차")


def b3(r):
    n = r.choice([4, 5])
    while True:
        d = [r.randint(-5, 5) for _ in range(n - 1)]
        last = -sum(d)
        if -6 <= last <= 6 and len(set(d + [last])) >= 3:
            break
    i = r.randrange(n)
    full = d + [last]
    shown = ["x" if j == i else str(v).replace("-", "−") for j, v in enumerate(full)]
    return dict(prompt="%d개의 변량의 편차가 각각 %s일 때, x = ( )이다." % (n, ", ".join(shown)), answer=ds(full[i]), accept=acc(full[i]), topic="편차의 합",
                why="편차의 합은 0")


def b4(r):
    xs = data_mean_int(r, r.choice([4, 5]))
    m = mean(xs)
    d = [x - m for x in xs]
    k = r.randrange(len(xs))
    return dict(prompt="자료 %s의 평균은 %s이므로 변량 %d의 편차는 ( )이다." % (sh(xs), ds(m), xs[k]), answer=ds(d[k]), accept=acc(d[k]), topic="편차")


def b5(r):
    while True:
        xs = data_mean_int(r, r.choice([4, 5]), 2, 14)
        v = var(xs)
        if (v * 10).denominator == 1:
            break
    return dict(prompt="자료 %s의 분산은 ( )이다." % sh(xs), answer=ds(v), accept=acc(v), topic="분산", why="평균 %s" % ds(mean(xs)))


def b6(r):
    if r.random() < 0.5:
        V = r.choice([1, 4, 9, 16, 25, 2, 3, 5, 8, 12, 18, 20])
        return dict(prompt="분산이 %d인 자료의 표준편차는 ( )이다." % V, answer=surd_plain(V), accept=[surd(V)], topic="표준편차")
    while True:
        xs = data_mean_int(r, r.choice([4, 5]), 2, 14)
        v = var(xs)
        if v.denominator == 1 and v > 0 and isqrt(int(v)) ** 2 == v:
            break
    return dict(prompt="자료 %s의 표준편차는 ( )이다." % sh(xs), answer=str(isqrt(int(v))), accept=[], topic="표준편차", why="분산 %s" % ds(v))


QDEF = [("자료를 작은 값부터 크기순으로 나열하여 4등분하는 위치에 있는 값을 ( )라 한다.", "사분위수", []),
        ("제2사분위수는 ( )과 같다.", "중앙값", []),
        ("(사분위범위) = (제3사분위수) − ( )", "제1사분위수", ["Q1"]),
        ("(범위) = (최댓값) − ( )", "최솟값", []),
        ("자료의 최솟값, 제1사분위수, 중앙값, 제3사분위수, 최댓값을 이용하여 자료의 분포를 나타낸 그림을 ( )이라 한다.", "상자그림", [])]


def b7(r):
    p, a, ac = r.choice(QDEF)
    return dict(prompt=p, answer=a, accept=ac, topic="사분위수와 상자그림의 뜻")


def b8(r):
    n = r.choice([8, 10])
    xs = sorted(r.sample(range(1, 40), n))
    Q1, M, Q3 = quartiles(xs)
    shown = xs[:]; r.shuffle(shown)
    which = r.choice(["제1사분위수", "제3사분위수"])
    ans = Q1 if which == "제1사분위수" else Q3
    return dict(prompt="자료 %s의 %s는 ( )이다." % (sh(shown), which), answer=ds(ans), accept=acc(ans), topic="사분위수 구하기",
                why="크기순: %s, 중앙값 %s" % (sh(xs), ds(M)))


def b9(r):
    n = r.choice([8, 10])
    xs = sorted(r.sample(range(1, 40), n))
    Q1, M, Q3 = quartiles(xs)
    return dict(prompt="작은 값부터 크기순으로 나열한 자료 %s의 사분위범위는 ( )이다." % sh(xs), answer=ds(Q3 - Q1), accept=acc(Q3 - Q1), topic="사분위범위",
                why="Q1 = %s, Q3 = %s" % (ds(Q1), ds(Q3)))


def b10(r):
    v = sorted(r.sample(range(40, 101, 5), 5))
    if r.random() < 0.5:
        return dict(prompt="어떤 자료의 최솟값, 제1사분위수, 중앙값, 제3사분위수, 최댓값이 차례로 %s일 때, 사분위범위는 ( )이다." % sh(v), answer=str(v[3] - v[1]), accept=[], topic="사분위범위")
    return dict(prompt="어떤 자료의 최솟값, 제1사분위수, 중앙값, 제3사분위수, 최댓값이 차례로 %s일 때, 범위는 ( )이다." % sh(v), answer=str(v[4] - v[0]), accept=[], topic="범위")


BOX = [("상자그림에서 상자의 양 끝은 제1사분위수와 ( )를 나타낸다.", "제3사분위수", ["Q3"]),
       ("상자그림에서 상자 안의 세로선은 ( )을 나타낸다.", "중앙값", []),
       ("상자그림에서 상자 양쪽에 그은 선분의 끝은 최솟값과 ( )을 나타낸다.", "최댓값", []),
       ("상자그림에서 상자의 가로 길이는 ( )와 같다.", "사분위범위", []),
       ("상자그림에서 상자 안에는 전체 자료의 약 ( )%가 들어 있다.", "50", ["50%"])]


def b11(r):
    p, a, ac = r.choice(BOX)
    return dict(prompt=p, answer=a, accept=ac, topic="상자그림")


def b12(r):
    while True:
        a_, b_ = r.sample([F(12, 10), F(15, 10), F(2), F(25, 10), F(3), F(35, 10), F(4)], 2)
        if a_ != b_:
            break
    m = r.randint(65, 80)
    good = "A" if a_ < b_ else "B"
    return dict(prompt="A반과 B반의 수학 성적의 평균은 모두 %d점이고 표준편차는 각각 %s점, %s점일 때, 성적이 더 고른 반은 ( )반이다." % (m, ds(a_), ds(b_)),
                answer=good, accept=["%s반" % good], topic="표준편차와 자료의 비교")


SC = [("두 변량 x, y의 순서쌍 (x, y)를 좌표평면 위에 점으로 나타낸 그래프를 ( )라 한다.", "산점도", []),
      ("두 변량 중 한쪽이 커질 때 다른 쪽도 대체로 커지는 관계를 ( ) 상관관계라 한다.", "양의", ["양"]),
      ("두 변량 중 한쪽이 커질 때 다른 쪽은 대체로 작아지는 관계를 ( ) 상관관계라 한다.", "음의", ["음"]),
      ("산점도에서 점들이 한 직선에 가까이 모여 있을수록 상관관계가 ( )고 한다.", "강하다", ["강하", "강"])]


def b13(r):
    p, a, ac = r.choice(SC)
    return dict(prompt=p, answer=a, accept=ac, topic="산점도와 상관관계의 뜻")


COR = [("여름철 하루 최고 기온과 아이스크림 판매량", "양"), ("자동차가 달린 거리와 사용한 연료의 양", "양"), ("사람의 키와 발의 길이", "양"),
       ("산의 높이와 그곳의 기온", "음"), ("겨울철 하루 평균 기온과 난방비", "음"), ("물건의 가격과 그 물건의 판매량", "음"),
       ("키와 수학 성적", "없"), ("시력과 몸무게", "없"), ("머리카락의 길이와 영어 성적", "없")]


def b14(r):
    t, k = r.choice(COR)
    ans = {"양": "양의 상관관계", "음": "음의 상관관계", "없": "상관관계가 없다"}[k]
    accs = {"양": ["양", "양의"], "음": ["음", "음의"], "없": ["없다", "상관관계가 없음", "없음"]}[k]
    return dict(prompt="%s 사이에는 ( ). (양의 상관관계, 음의 상관관계, 상관관계가 없다 중 하나)" % t, answer=ans, accept=accs, topic="상관관계 판단", wide=True)


def b15(r):
    n = r.choice([4, 5])
    while True:
        d = [r.randint(-4, 4) for _ in range(n - 1)]
        last = -sum(d)
        if -5 <= last <= 5:
            full = d + [last]
            V = F(sum(x * x for x in full), n)
            if V.denominator == 1 and V > 0:
                break
    return dict(prompt="%d개의 변량의 편차가 각각 %s일 때, 분산은 ( )이다." % (n, ", ".join(str(x).replace("-", "−") for x in full)), answer=ds(V), accept=acc(V), topic="편차로 분산 구하기",
                why="(%s) ÷ %d" % (" + ".join("%d" % (x * x) for x in full), n))


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        n = 5
        xs = data_mean_int(r, n, 2, 16)
        v = var(xs)
        if v.denominator == 1 and v > 0:
            break
    m = mean(xs)
    d = [x - m for x in xs]
    return dict(prompt="다음 자료의 분산과 표준편차를 구하시오.\n%s" % sh(xs),
                model="평균은 (%s) ÷ %d = %s. 편차는 %s이므로 분산은 (%s) ÷ %d = %s, 표준편차는 %s." % (
                    " + ".join(map(str, xs)), n, ds(m), ", ".join(ds(x) for x in d), " + ".join(ds(x * x) for x in d), n, ds(v), surd(int(v))),
                keyPoints=["평균 %s" % ds(m), "분산 %s" % ds(v), "표준편차 %s" % surd_plain(int(v))],
                rubric=[{"text": "평균 %s과 각 변량의 편차를 구함" % ds(m), "points": 2}, {"text": "분산 %s" % ds(v), "points": 2},
                        {"text": "표준편차 %s" % surd_plain(int(v)), "points": 1}])


def e2(r):
    n = r.choice([8, 10])
    xs = sorted(r.sample(range(1, 40), n))
    Q1, M, Q3 = quartiles(xs)
    shown = xs[:]; r.shuffle(shown)
    return dict(prompt="다음 자료의 최솟값, 제1사분위수, 중앙값, 제3사분위수, 최댓값을 각각 구하고, 사분위범위를 구하시오.\n%s" % sh(shown),
                model="크기순으로 나열하면 %s. 최솟값 %d, 최댓값 %d. 중앙값은 %s이고, 아래쪽 절반 %s의 중앙값이 제1사분위수 %s, 위쪽 절반 %s의 중앙값이 제3사분위수 %s. 사분위범위는 %s − %s = %s." % (
                    sh(xs), xs[0], xs[-1], ds(M), sh(xs[:n // 2]), ds(Q1), sh(xs[n // 2:]), ds(Q3), ds(Q3), ds(Q1), ds(Q3 - Q1)),
                keyPoints=["최솟값 %d, 최댓값 %d" % (xs[0], xs[-1]), "Q1 %s, 중앙값 %s, Q3 %s" % (ds(Q1), ds(M), ds(Q3)), "사분위범위 %s" % ds(Q3 - Q1)],
                rubric=[{"text": "최솟값 %d, 최댓값 %d" % (xs[0], xs[-1]), "points": 1},
                        {"text": "중앙값 %s, 제1사분위수 %s, 제3사분위수 %s (각 1점)" % (ds(M), ds(Q1), ds(Q3)), "points": 3},
                        {"text": "사분위범위 %s" % ds(Q3 - Q1), "points": 1}], h=70)


def e3(r):
    while True:
        m = r.randint(5, 12)
        A = [m + d for d in r.choice([(-1, 1, -1, 1), (-2, 0, 0, 2), (-1, 0, 0, 1), (-2, 2, -1, 1)])]
        B = [m + d for d in r.choice([(-4, 4, -2, 2), (-3, 3, -3, 3), (-5, 1, 1, 3), (-4, 0, 1, 3)])]
        va, vb = var(A), var(B)
        if mean(A) == mean(B) == m and va != vb and (va * 10).denominator == 1 and (vb * 10).denominator == 1:
            break
    r.shuffle(A); r.shuffle(B)
    good = "A" if va < vb else "B"
    return dict(prompt="다음은 두 모둠 A, B 학생들이 1주일 동안 읽은 책의 수를 조사한 것이다. 두 모둠의 평균이 같음을 보이고, 분산을 각각 구하여 어느 모둠의 자료가 더 고르게 분포되어 있는지 설명하시오.\nA 모둠: %s (권)\nB 모둠: %s (권)" % (sh(A), sh(B)),
                model="평균은 A: %s ÷ 4 = %d, B: %s ÷ 4 = %d이므로 같다. 분산은 A: %s, B: %s. 분산(표준편차)이 작을수록 자료가 평균 가까이에 모여 있으므로 %s 모둠이 더 고르다." % (
                    sum(A), m, sum(B), m, ds(va), ds(vb), good),
                keyPoints=["평균 %d로 같음" % m, "A 분산 %s, B 분산 %s" % (ds(va), ds(vb)), "%s 모둠" % good],
                rubric=[{"text": "두 모둠의 평균이 모두 %d임을 보임" % m, "points": 1}, {"text": "A 모둠의 분산 %s" % ds(va), "points": 1},
                        {"text": "B 모둠의 분산 %s" % ds(vb), "points": 1},
                        {"text": "분산이 작은 %s 모둠이 더 고르다고 이유와 함께 씀" % good, "points": 2}])


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
