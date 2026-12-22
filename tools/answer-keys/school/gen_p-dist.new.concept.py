#!/usr/bin/env python3
"""확통-07 이산확률분포와 이항분포 (p-dist, 2022 개정 소단원 — 좁아진 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회.
범위: 확률변수·이산확률변수·확률질량함수·확률분포, 평균(기댓값)·분산·표준편차, E(aX+b)·V(aX+b)·σ(aX+b), 이항분포 B(n, p)와 그 평균·분산.
범위 밖(다음 단원): 연속확률변수·확률밀도함수·정규분포 — 쓰지 않는다.
정답은 모두 Fraction·전수 조사로 계산하고 다른 방법으로 한 번 더 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools
from math import comb, isqrt
from stage_common import run_concept, F, fs, plain

META = dict(unit="p-dist", tag="확통-07", title="이산확률분포와 이항분포", grade="확률과 통계")
PS = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5)]


def dacc(x):
    x = F(x)
    if x.denominator == 1:
        return []
    out = [fs(x)]
    dd = x.denominator
    while dd % 2 == 0:
        dd //= 2
    while dd % 5 == 0:
        dd //= 5
    if dd == 1:
        out.append(("%.6f" % float(x)).rstrip("0"))
    return out


def fr(x):
    return dict(answer=plain(x), accept=dacc(x))


def stats(xs, ps):
    assert sum(ps) == 1 and all(p > 0 for p in ps)
    e = sum(x * p for x, p in zip(xs, ps))
    e2 = sum(x * x * p for x, p in zip(xs, ps))
    return e, e2, e2 - e * e


def table3(r, n=3):
    """값 n개짜리 확률분포 (xs, ps)"""
    xs = r.choice([[0, 1, 2], [1, 2, 3], [-1, 0, 1], [0, 2, 4], [1, 3, 5], [2, 4, 6]] if n == 3 else [[0, 1, 2, 3], [1, 2, 3, 4], [-1, 0, 1, 2], [0, 2, 4, 6]])
    d = r.choice([4, 5, 6, 8, 10])
    cut = sorted(r.sample(range(1, d), n - 1))
    cs = [b - a for a, b in zip([0] + cut, cut + [d])]
    return xs, [F(c, d) for c in cs]


def short(xs, ps):
    return "X의 값 %s에 대한 확률이 차례로 %s" % (", ".join(str(x).replace("-", "−") for x in xs), ", ".join(fs(p) for p in ps))


def show(xs, ps):
    return "X가 가지는 값 %s에 대한 확률이 차례로 %s" % (", ".join(str(x).replace("-", "−") for x in xs), ", ".join(fs(p) for p in ps))


def sg(n):
    """식 속의 정수: 음수는 − 기호"""
    return str(n).replace("-", "−")


def lin(a, b):
    """aX + b 표기"""
    t = ("" if a == 1 else "−" if a == -1 else sg(a)) + "X"
    return t + (" + %d" % b if b > 0 else " − %d" % -b if b < 0 else "")


def binom_brute(n, p):
    """성공/실패 열 2^n 개를 모두 세어 성공 횟수의 분포를 구함"""
    ps = [F(0)] * (n + 1)
    for seq in itertools.product((0, 1), repeat=n):
        k = sum(seq)
        ps[k] += p ** k * (1 - p) ** (n - k)
    return ps


# ------------------------------------------------------------------ 빈칸
TERM = [("표본공간의 각 원소에 실수를 하나씩 대응시킨 것을 ( )라 한다.", "확률변수", ["확률 변수"]),
        ("확률변수가 가지는 값을 하나하나 셀 수 있을 때, 그 확률변수를 ( )라 한다.", "이산확률변수", ["이산 확률변수", "이산 확률 변수"]),
        ("X가 가지는 값과 그 값을 가질 확률의 대응 관계를 X의 ( )라 한다.", "확률분포", ["확률 분포"]),
        ("X의 각 값 x에 확률 P(X = x)를 대응시키는 함수를 X의 ( )라 한다.", "확률질량함수", ["확률 질량 함수", "확률질량 함수"]),
        ("n번의 독립시행에서 어떤 사건이 일어나는 횟수 X의 확률분포를 ( )라 한다.", "이항분포", ["이항 분포", "이항분포 B(n, p)"])]


def b1(r):
    p, a, ac = r.choice(TERM)
    return dict(prompt=p, answer=a, accept=ac, topic="용어")


PROP = [("이산확률변수 X가 가지는 모든 값에 대한 확률의 합은 ( )이다.", "1", []),
        ("이산확률변수 X에 대하여 확률 P(X = x)의 값은 0 이상 ( ) 이하이다.", "1", []),
        ("시행 횟수가 n, 사건의 확률이 p인 이항분포를 기호로 ( )와 같이 나타낸다.", "B(n, p)", ["B(n,p)"]),
        ("확률변수 X의 평균 E(X)를 X의 ( )이라고도 한다.", "기댓값", ["기대값", "기대 값"])]


def b2(r):
    p, a, ac = r.choice(PROP)
    return dict(prompt=p, answer=a, accept=ac, topic="확률분포의 성질과 기호")


FORM = [("V(X) = E(X^2) − ( )", "{E(X)}^2", ["E(X)^2", "(E(X))^2", "{E(X)}²", "(E(X))²", "E(X)²", "m^2", "m²"]),
        ("σ(X) = √{( )}", "V(X)", []),
        ("E(aX + b) = ( ) + b (단, a, b는 상수)", "aE(X)", ["a E(X)", "a×E(X)", "a × E(X)"]),
        ("V(aX + b) = ( ) × V(X) (단, a, b는 상수)", "a^2", ["a²"]),
        ("σ(aX + b) = ( ) × σ(X) (단, a, b는 상수)", "|a|", ["｜a｜", "∣a∣"])]


def b3(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="평균·분산·표준편차의 공식")


def b4(r):
    xs, ps = table3(r)
    i = r.randrange(len(xs))
    shown = ", ".join("a" if t == i else fs(p) for t, p in enumerate(ps))
    ans = ps[i]
    assert ans == 1 - sum(p for t, p in enumerate(ps) if t != i)
    return dict(prompt="X의 값 %s에 대한 확률이 차례로 %s일 때, a = ( )" % (", ".join(sg(x) for x in xs), shown),
                topic="확률의 합은 1", why="1 − (나머지 확률의 합)", **fr(ans))


def b5(r):
    n = r.randint(3, 5)
    c = r.randint(0, 2)
    xs = list(range(1, n + 1))
    S = sum(x + c for x in xs)
    ps = [F(x + c, S) for x in xs]
    assert sum(ps) == 1
    m = r.randint(2, n)
    if r.random() < .5:
        ans, txt = sum(p for x, p in zip(xs, ps) if x >= m), "P(X ≥ %d)" % m
    else:
        m = min(m, n - 1)
        ans, txt = sum(p for x, p in zip(xs, ps) if x <= m), "P(X ≤ %d)" % m
    num = "x" if c == 0 else "x + %d" % c
    return dict(prompt="P(X = x) = [[%s/%d]] (x = %s)일 때, %s = ( )" % (num, S, ", ".join(map(str, xs)), txt),
                topic="확률질량함수로 확률 구하기", **fr(ans))


def b6(r):
    xs, ps = table3(r)
    e, e2, v = stats(xs, ps)
    return dict(prompt="%s일 때, E(X) = ( )" % short(xs, ps), topic="평균(기댓값)",
                why=" + ".join("%s × %s" % (("(%s)" % sg(x)) if x < 0 else x, plain(p)) for x, p in zip(xs, ps)), **fr(e))


def b7(r):
    xs, ps = table3(r)
    e, e2, v = stats(xs, ps)
    return dict(prompt="%s일 때, E(X^2) = ( )" % short(xs, ps), topic="E(X^2)",
                why=" + ".join("%d × %s" % (x * x, plain(p)) for x, p in zip(xs, ps)), **fr(e2))


def b8(r):
    m = r.randint(-4, 6)
    v = r.randint(1, 12)
    e2 = v + m * m
    return dict(prompt="E(X) = %s, E(X^2) = %d일 때, V(X) = ( )" % (sg(m), e2), answer=str(v), accept=[], topic="분산", why="%d − %d" % (e2, m * m))


def b9(r):
    s = r.choice([F(n) for n in range(2, 13)] + [F(1, 2), F(3, 2), F(2, 3), F(5, 2), F(4, 3), F(1, 3), F(3, 4), F(5, 3), F(7, 2), F(2, 5), F(3, 5)])
    v = s * s
    assert isqrt(v.numerator) ** 2 == v.numerator and isqrt(v.denominator) ** 2 == v.denominator
    return dict(prompt="V(X) = %s일 때, σ(X) = ( )" % fs(v), topic="표준편차", why="√{%s}" % plain(v), **fr(s))


def ab(r):
    return r.choice([2, 3, 4, 5, -2, -3, -1]), r.choice([-5, -3, -2, -1, 1, 2, 3, 4, 7])


def b10(r):
    a, b = ab(r)
    m = r.choice([F(n) for n in range(-3, 9) if n != 0] + [F(1, 2), F(3, 2), F(5, 2), F(1, 3), F(2, 3)])
    ans = a * m + b
    return dict(prompt="E(X) = %s일 때, E(%s) = ( )" % (sg(fs(m)), lin(a, b)), topic="E(aX + b)", why="%s × %s %s %d" % (sg(a), ("(%s)" % sg(plain(m))) if m < 0 else plain(m), "+" if b > 0 else "−", abs(b)),
                answer=plain(ans), accept=dacc(ans) + ([sg(plain(ans))] if ans < 0 else []))


def b11(r):
    a, b = ab(r)
    v = r.choice([F(n) for n in range(1, 10)] + [F(1, 2), F(3, 4), F(5, 4), F(2, 3), F(1, 4)])
    ans = a * a * v
    return dict(prompt="V(X) = %s일 때, V(%s) = ( )" % (fs(v), lin(a, b)), topic="V(aX + b)", why="%d × %s" % (a * a, plain(v)), **fr(ans))


def b12(r):
    a, b = ab(r)
    s = r.choice([F(n) for n in range(1, 8)] + [F(1, 2), F(3, 2), F(2, 3)])
    ans = abs(a) * s
    return dict(prompt="σ(X) = %s일 때, σ(%s) = ( )" % (fs(s), lin(a, b)), topic="σ(aX + b)", why="|%s| × %s" % (sg(a), plain(s)), **fr(ans))


DIE = [("3의 배수의 눈", F(1, 3)), ("홀수의 눈", F(1, 2)), ("6의 약수의 눈", F(2, 3)), ("5 이상의 눈", F(1, 3)), ("1의 눈", F(1, 6)), ("소수의 눈", F(1, 2))]


def b13(r):
    kind = r.randrange(4)
    if kind == 0:
        return dict(prompt="확률변수 X가 이항분포 B(n, p)를 따를 때, E(X) = ( )", answer="np", accept=["n×p", "n × p", "pn"], topic="이항분포의 평균(공식)")
    if kind == 1:
        return dict(prompt="확률변수 X가 이항분포 B(n, p)를 따를 때, V(X) = ( ) (단, q = 1 − p)", answer="npq", accept=["np(1−p)", "np(1-p)", "np(1 − p)", "n×p×q"],
                    topic="이항분포의 분산(공식)")
    name, p = r.choice(DIE)
    n = r.randint(5, 60)
    if kind == 2:
        return dict(prompt="주사위를 %d번 던질 때 %s이 나오는 횟수 X는 B(%d, ( ))을 따른다." % (n, name, n), topic="이항분포 알아보기", **fr(p))
    return dict(prompt="주사위를 %d번 던질 때 %s이 나오는 횟수 X는 B(( ), %s)을 따른다." % (n, name, fs(p)), answer=str(n), accept=[], topic="이항분포 알아보기")


def b14(r):
    while True:
        p = r.choice(PS)
        n = r.randint(4, 100)
        if (n * p).denominator == 1 and (n * p * (1 - p)).denominator <= 9:
            break
    if n <= 10:      # 작은 n 은 열을 모두 세어 검산
        e, e2, v = stats(list(range(n + 1)), binom_brute(n, p))
    else:
        e, e2, v = stats(list(range(n + 1)), [comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)])
    assert e == n * p and v == n * p * (1 - p)
    if r.random() < .5:
        return dict(prompt="확률변수 X가 이항분포 B(%d, %s)을 따를 때, E(X) = ( )" % (n, fs(p)), topic="이항분포의 평균", why="%d × %s" % (n, plain(p)), **fr(e))
    return dict(prompt="확률변수 X가 이항분포 B(%d, %s)을 따를 때, V(X) = ( )" % (n, fs(p)), topic="이항분포의 분산",
                why="%d × %s × %s" % (n, plain(p), plain(1 - p)), **fr(v))


def b15(r):
    if r.random() < .5:
        while True:
            p = r.choice(PS)
            n = r.randint(4, 150)
            v = n * p * (1 - p)
            if v.denominator == 1 and isqrt(v.numerator) ** 2 == v.numerator:
                break
        s = isqrt(v.numerator)
        assert F(s) ** 2 == n * p * (1 - p)
        return dict(prompt="확률변수 X가 이항분포 B(%d, %s)을 따를 때, σ(X) = ( )" % (n, fs(p)), answer=str(s), accept=[], topic="이항분포의 표준편차",
                    why="√{%d × %s × %s} = √{%d}" % (n, plain(p), plain(1 - p), v))
    n = r.choice([3, 4])
    p = r.choice([F(1, 2), F(1, 3), F(2, 3)])
    k = r.randint(0, n)
    ans = binom_brute(n, p)[k]
    assert ans == comb(n, k) * p ** k * (1 - p) ** (n - k)
    return dict(prompt="확률변수 X가 이항분포 B(%d, %s)을 따를 때, P(X = %d) = ( )" % (n, fs(p), k), topic="이항분포의 확률",
                why="%dC%d × (%s)^%d × (%s)^%d" % (n, k, plain(p), k, plain(1 - p), n - k), **fr(ans))


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        xs, ps = table3(r, 4)
        e, e2, v = stats(xs, ps)
        if v.denominator <= 64 and len(set(ps)) >= 2:
            break
    # 검산: 분산의 정의 E((X − m)^2)
    assert v == sum((x - e) ** 2 * p for x, p in zip(xs, ps))
    sq = ("(%s)^2" % sg(plain(e))) if (e < 0 or e.denominator != 1) else "%s^2" % plain(e)
    return dict(prompt="이산확률변수 %s이다. E(X)와 V(X)를 각각 구하시오." % show(xs, ps),
                model="E(X) = %s = %s. E(X^2) = %s = %s. V(X) = E(X^2) − {E(X)}^2 = %s − %s = %s."
                      % (" + ".join("%s × %s" % (("(%s)" % sg(x)) if x < 0 else x, plain(p)) for x, p in zip(xs, ps)), plain(e),
                         " + ".join("%d × %s" % (x * x, plain(p)) for x, p in zip(xs, ps)), plain(e2), plain(e2), sq, plain(v)),
                keyPoints=["E(X) = %s" % plain(e), "E(X^2) = %s" % plain(e2), "V(X) = %s" % plain(v)],
                rubric=[{"text": "E(X) = %s" % plain(e), "points": 2}, {"text": "E(X^2) = %s (또는 편차 제곱의 평균을 바르게 세움)" % plain(e2), "points": 1},
                        {"text": "V(X) = %s" % plain(v), "points": 2}], h=54)


def e2(r):
    a, b = ab(r)
    m = r.randint(2, 12)
    s = r.randint(2, 6)
    v = s * s
    ey, vy, sy = a * m + b, a * a * v, abs(a) * s
    assert sy * sy == vy
    return dict(prompt="확률변수 X에 대하여 E(X) = %d, V(X) = %d이다. 확률변수 Y = %s에 대하여 E(Y), V(Y), σ(Y)를 각각 구하고, 이 식의 상수항이 분산에 영향을 주지 않는 이유를 쓰시오."
                       % (m, v, lin(a, b)),
                model="E(Y) = %s × %d %s %d = %s. V(Y) = %s^2 × %d = %d. σ(Y) = √{%d} = %d (= |%s| × %d). 모든 값에 같은 수를 더하거나 빼면 평균도 그만큼 옮겨져 편차(값 − 평균)가 변하지 않으므로 분산은 변하지 않는다."
                      % (sg(a), m, "+" if b > 0 else "−", abs(b), sg(ey), ("(%s)" % sg(a)) if a < 0 else a, v, vy, vy, sy, sg(a), s),
                keyPoints=["E(Y) = %s" % sg(ey), "V(Y) = %d" % vy, "σ(Y) = %d" % sy, "편차가 변하지 않음"],
                rubric=[{"text": "E(Y) = %s" % sg(ey), "points": 1}, {"text": "V(Y) = a^2 V(X) = %d" % vy, "points": 2}, {"text": "σ(Y) = %d" % sy, "points": 1},
                        {"text": "같은 수를 더하거나 빼도 편차(값 − 평균)가 변하지 않기 때문이라고 설명함", "points": 1}], h=54)


def e3(r):
    while True:
        name, p = r.choice(DIE)
        n = r.randint(6, 200)
        e, v = n * p, n * p * (1 - p)
        if e.denominator == 1 and v.denominator == 1 and isqrt(v.numerator) ** 2 == v.numerator:
            break
    s = isqrt(v.numerator)
    # 검산: 확률질량함수에서 직접
    e_, e2_, v_ = stats(list(range(n + 1)), [comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)])
    assert (e_, v_) == (e, v) and s * s == v
    return dict(prompt="한 개의 주사위를 %d번 던질 때, %s이 나오는 횟수를 확률변수 X라 하자. X가 따르는 확률분포를 기호로 나타내고, X의 평균, 분산, 표준편차를 각각 구하시오." % (n, name),
                model="한 번 던질 때 %s이 나올 확률은 %s이고 매번의 시행은 서로 독립이므로 X는 이항분포 B(%d, %s)을 따른다. E(X) = %d × %s = %d, V(X) = %d × %s × %s = %d, σ(X) = √{%d} = %d."
                      % (name, plain(p), n, plain(p), n, plain(p), e, n, plain(p), plain(1 - p), v, v, s),
                keyPoints=["B(%d, %s)" % (n, plain(p)), "E(X) = %d" % e, "V(X) = %d" % v, "σ(X) = %d" % s],
                rubric=[{"text": "X는 이항분포 B(%d, %s)을 따름" % (n, plain(p)), "points": 1}, {"text": "E(X) = np = %d" % e, "points": 2},
                        {"text": "V(X) = npq = %d" % v, "points": 1}, {"text": "σ(X) = %d" % s, "points": 1}], h=54)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
