#!/usr/bin/env python3
"""중1-12 「자료의 정리와 해석」(m1-stat) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 2022 개정 맞춤).
범위: 대푯값(평균·중앙값·최빈값 — 2022 개정에서 중1로 옴), 줄기와 잎 그림, 도수분포표, 히스토그램, 도수분포다각형, 상대도수.
계급값·도수분포표의 평균은 교육과정에서 빠졌으므로 다루지 않는다. 모든 정답은 코드로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F, plain

META = dict(unit="m1-stat", tag="중1-12", title="자료의 정리와 해석", grade="중1")


def dec(x):
    """유한소수 표기: 1/4 → 0.25, 15/2 → 7.5"""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    for k in range(1, 6):
        if (x * 10 ** k).denominator == 1:
            return ("%." + str(k) + "f") % float(x)
    raise AssertionError(("유한소수가 아님", x))


def acc(x):
    x = F(x)
    out = [dec(x)]
    if x.denominator > 1:
        out.append(plain(x))
    return out


def mean(xs):
    return F(sum(xs), len(xs))


def median(xs):
    s = sorted(xs); n = len(s)
    return F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)


def modes(xs):
    c = {x: xs.count(x) for x in xs}
    m = max(c.values())
    return sorted(x for x in c if c[x] == m), m


def josa(n, pair):
    """숫자 뒤 조사: 0·1·3·6·7·8 은 받침 있음"""
    s = str(n)
    bat = s[-1] in "013678"
    return s + (pair[0] if bat else pair[1])


def shown(xs):
    return ", ".join(map(str, xs))


# ------------------------------------------------------------------ 빈칸
DEF1 = [("자료를 수량으로 나타낸 것을 ( )이라 한다.", "변량", []),
        ("변량을 일정한 간격으로 나눈 구간을 ( )이라 한다.", "계급", []),
        ("각 계급에 속하는 자료의 개수를 그 계급의 ( )라 한다.", "도수", []),
        ("구간의 너비, 즉 계급의 양 끝 값의 차를 ( )라 한다.", "계급의 크기", ["계급의크기"]),
        ("자료를 몇 개의 계급으로 나누고 각 계급의 도수를 조사하여 나타낸 표를 ( )라 한다.", "도수분포표", []),
        ("줄기와 잎 그림에서 세로선의 왼쪽에 있는 수를 ( ), 오른쪽에 있는 수를 잎이라 한다.", "줄기", [])]


def b1(r):
    p, a, ac = r.choice(DEF1)
    return dict(prompt=p, answer=a, accept=ac, topic="용어의 뜻")


DEF2 = [("자료 전체의 중심적인 경향이나 특징을 하나의 수로 나타낸 값을 그 자료의 ( )이라 한다.", "대푯값", []),
        ("변량을 작은 값부터 크기순으로 나열하였을 때 한가운데에 있는 값을 ( )이라 한다.", "중앙값", []),
        ("자료에서 가장 많이 나타나는 값을 ( )이라 한다.", "최빈값", []),
        ("(평균) = [[(변량의 총합)/( )]]", "변량의 개수", ["변량의개수", "자료의 개수", "자료의개수"]),
        ("자료에 매우 크거나 매우 작은 값(극단적인 값)이 있으면 ( )보다 중앙값이 대푯값으로 더 적절하다.", "평균", []),
        ("좋아하는 운동 종목처럼 수로 나타낼 수 없는 자료의 대푯값으로는 ( )이 적절하다.", "최빈값", []),
        ("변량의 개수가 짝수이면 중앙값은 한가운데에 있는 두 값의 ( )이다.", "평균", [])]


def b2(r):
    p, a, ac = r.choice(DEF2)
    return dict(prompt=p, answer=a, accept=ac, topic="대푯값의 뜻")


def b3(r):
    while True:
        n = r.choice([4, 5, 6])
        xs = [r.randint(2, 20) for _ in range(n)]
        m = mean(xs)
        if (m * 10).denominator == 1:
            break
    return dict(prompt="자료 %s의 평균은 ( )이다." % shown(xs), answer=dec(m), accept=acc(m), topic="평균",
                why="(%s) ÷ %d = %s" % (" + ".join(map(str, xs)), n, dec(m)))


def b4(r):
    n = r.choice([5, 7, 9])
    xs = r.sample(range(1, 40), n)
    md = median(xs)
    return dict(prompt="자료 %s의 중앙값은 ( )이다." % shown(xs), answer=dec(md), accept=acc(md), topic="중앙값(홀수 개)",
                why="크기순: %s" % shown(sorted(xs)))


def b5(r):
    n = r.choice([6, 8])
    xs = r.sample(range(1, 40), n)
    md = median(xs)
    return dict(prompt="자료 %s의 중앙값은 ( )이다." % shown(xs), answer=dec(md), accept=acc(md), topic="중앙값(짝수 개)",
                why="크기순: %s" % shown(sorted(xs)))


def b6(r):
    while True:
        xs = [r.randint(1, 10) for _ in range(r.choice([7, 8, 9]))]
        mo, c = modes(xs)
        if len(mo) == 1 and c >= 2:
            break
    return dict(prompt="자료 %s의 최빈값은 ( )이다." % shown(xs), answer=str(mo[0]), accept=[], topic="최빈값")


def b7(r):
    while True:
        n = r.choice([4, 5, 6])
        m = r.randint(6, 15)
        base = [r.randint(2, 20) for _ in range(n - 1)]
        x = m * n - sum(base)
        if 1 <= x <= 30:
            break
    assert [t for t in range(200) if F(sum(base) + t, n) == m] == [x]
    return dict(prompt="자료 %s, x의 평균이 %d일 때, x = ( )이다." % (shown(base), m), answer=str(x), accept=[], topic="평균과 미지수",
                why="%d × %d − %d = %d" % (m, n, sum(base), x))


def b8(r):
    st = r.randint(1, 8)
    leaves = sorted(r.sample(range(10), r.randint(3, 5)))
    kind = r.choice(["val", "cnt"])
    if kind == "val":
        k = r.randrange(len(leaves))
        vals = ["( )" if i == k else str(10 * st + l) for i, l in enumerate(leaves)]
        return dict(prompt="줄기와 잎 그림에서 줄기가 %d인 잎이 %s일 때, 이 줄기에 해당하는 자료는 %s이다." % (st, ", ".join(map(str, leaves)), ", ".join(vals)),
                    answer=str(10 * st + leaves[k]), accept=[], topic="줄기와 잎 그림")
    return dict(prompt="줄기와 잎 그림에서 줄기가 %d인 잎이 %s일 때, 줄기 %d에 해당하는 자료의 개수는 ( )이다." % (st, ", ".join(map(str, leaves)), st),
                answer=str(len(leaves)), accept=["%d개" % len(leaves)], topic="줄기와 잎 그림")


def b9(r):
    w = r.choice([2, 5, 10, 20])
    a = w * r.randint(0, 8)
    if r.random() < 0.5:
        return dict(prompt="도수분포표에서 계급이 %d 이상 %d 미만일 때, 계급의 크기는 ( )이다." % (a, a + w), answer=str(w), accept=[], topic="계급의 크기")
    return dict(prompt="계급의 크기가 %d인 도수분포표에서 %d 이상 ( ) 미만인 계급이 있다." % (w, a), answer=str(a + w), accept=[], topic="계급의 크기")


def b10(r):
    n = r.choice([4, 5])
    fr = [r.randint(1, 12) for _ in range(n)]
    N = sum(fr)
    i = r.randrange(n)
    cells = ["A" if j == i else str(f) for j, f in enumerate(fr)]
    return dict(prompt="도수분포표에서 각 계급의 도수가 차례로 %s이고 도수의 총합이 %d이면 A = ( )이다." % (", ".join(cells), N),
                answer=str(fr[i]), accept=["%d명" % fr[i]], topic="도수분포표",
                why="%d − (%s) = %d" % (N, " + ".join(str(f) for j, f in enumerate(fr) if j != i), fr[i]))


def b11(r):
    w = r.choice([2, 4, 5, 10])
    N = r.randint(12, 40)
    kind = r.choice(["area", "poly", "same"])
    if kind == "same":
        p, a = r.choice([("도수분포다각형은 히스토그램의 양 끝에 도수가 ( )인 계급을 하나씩 추가하여 그린다.", "0"),
                         ("히스토그램에서 각 직사각형의 가로의 길이는 ( )와 같다.", "계급의 크기"),
                         ("히스토그램에서 각 직사각형의 넓이는 각 계급의 ( )에 정비례한다.", "도수")])
        return dict(prompt=p, answer=a, accept=[a.replace(" ", "")] if " " in a else [], topic="히스토그램과 도수분포다각형")
    what = "히스토그램에서 모든 직사각형의 넓이의 합" if kind == "area" else "도수분포다각형과 가로축으로 둘러싸인 부분의 넓이"
    return dict(prompt="계급의 크기가 %d, 도수의 총합이 %d인 자료를 나타낼 때, %s%s ( )이다." % (w, N, what, "은" if what.endswith("합") else "는"), answer=str(w * N), accept=[],
                topic="히스토그램의 넓이", why="%d × %d" % (w, N))


def b12(r):
    p, a, ac = r.choice([("(어떤 계급의 상대도수) = [[(그 계급의 도수)/( )]]", "도수의 총합", ["도수의총합"]),
                         ("상대도수의 총합은 항상 ( )이다.", "1", []),
                         ("(어떤 계급의 도수) = (도수의 총합) × ( )", "그 계급의 상대도수", ["상대도수", "그계급의상대도수"]),
                         ("도수의 총합이 다른 두 집단의 분포를 비교할 때에는 각 계급의 도수보다 ( )를 비교하는 것이 편리하다.", "상대도수", [])])
    return dict(prompt=p, answer=a, accept=ac, topic="상대도수의 뜻")


def b13(r):
    N = r.choice([20, 25, 40, 50])
    f = r.randint(1, N // 2)
    rf = F(f, N)
    return dict(prompt="도수의 총합이 %d인 자료에서 도수가 %d인 계급의 상대도수는 ( )이다." % (N, f), answer=dec(rf), accept=acc(rf), topic="상대도수 구하기",
                why="%d ÷ %d = %s" % (f, N, dec(rf)))


def b14(r):
    N = r.choice([20, 25, 40, 50])
    f = r.randint(1, N // 2)
    rf = F(f, N)
    if r.random() < 0.5:
        return dict(prompt="도수의 총합이 %d이고 어떤 계급의 상대도수가 %s일 때, 그 계급의 도수는 ( )이다." % (N, dec(rf)), answer=str(f), accept=[], topic="상대도수와 도수",
                    why="%d × %s = %d" % (N, dec(rf), f))
    return dict(prompt="어떤 계급의 도수가 %d이고 상대도수가 %s일 때, 도수의 총합은 ( )이다." % (f, dec(rf)), answer=str(N), accept=[], topic="상대도수와 도수의 총합",
                why="%d ÷ %s = %d" % (f, dec(rf), N))


def b15(r):
    while True:
        v = sorted(r.sample(range(2, 30), 5))
        M2 = r.randint(2 * v[1], 2 * v[2])      # 2 × 중앙값
        x2 = M2 - v[2]
        if v[1] <= x2 <= v[2]:
            break
    x, M = x2, F(M2, 2)
    assert [t for t in range(v[1], v[2] + 1) if F(t + v[2], 2) == M] == [x]
    return dict(prompt="작은 값부터 크기순으로 나열한 자료 %d, %d, x, %d, %d, %d의 중앙값이 %s일 때, x = ( )이다." % (v[0], v[1], v[2], v[3], v[4], dec(M)),
                answer=str(x), accept=[], topic="중앙값과 미지수", why="(x + %d) ÷ 2 = %s" % (v[2], dec(M)))


# ------------------------------------------------------------------ 서술형
def e1(r):
    """극단적인 값이 있는 자료: 평균·중앙값을 구하고 대푯값으로 알맞은 것을 고르기"""
    while True:
        n = r.choice([5, 6, 7])
        xs = [r.randint(3, 12) for _ in range(n - 1)] + [r.randint(60, 120)]
        m, md = mean(xs), median(xs)
        if (m * 10).denominator == 1 and m > md + 5:
            break
    r.shuffle(xs)
    what = r.choice([("학생 %d명이 하루 동안 받은 문자 메시지의 수" % n, "개"), ("학생 %d명이 일주일 동안 푼 수학 문제의 수" % n, "개"), ("가게 %d곳의 하루 손님의 수" % n, "명")])
    return dict(prompt="다음은 %s를 조사한 자료이다. 평균과 중앙값을 각각 구하고, 이 자료의 대푯값으로 평균과 중앙값 중 어느 것이 더 적절한지 이유와 함께 쓰시오.\n%s (단위: %s)" % (
        what[0], shown(xs), what[1]),
                model="평균은 (%s) ÷ %d = %s(%s). 크기순으로 나열하면 %s이므로 중앙값은 %s(%s). %d처럼 극단적인 값이 있어 평균이 커지므로 대푯값으로는 중앙값이 더 적절하다." % (
                    " + ".join(map(str, xs)), n, dec(m), what[1], shown(sorted(xs)), dec(md), what[1], max(xs)),
                keyPoints=["평균 %s" % dec(m), "중앙값 %s" % dec(md), "극단적인 값 %d → 중앙값" % max(xs)],
                rubric=[{"text": "평균 %s%s" % (dec(m), what[1]), "points": 2}, {"text": "중앙값 %s%s" % (dec(md), what[1]), "points": 1},
                        {"text": "극단적인 값(%d)이 있어 중앙값이 더 적절하다고 이유와 함께 씀" % max(xs), "points": 2}])


def e2(r):
    """도수의 총합이 다른 두 집단: 상대도수로 비교"""
    while True:
        N1, N2 = r.sample([20, 25, 40, 50], 2)
        f1, f2 = r.randint(3, N1 // 2), r.randint(3, N2 // 2)
        r1, r2 = F(f1, N1), F(f2, N2)
        if r1 != r2 and (f1 - f2) * (r1 - r2) < 0:          # 도수로 비교한 결과와 상대도수로 비교한 결과가 반대인 경우
            break
    big = "A" if r1 > r2 else "B"
    return dict(prompt="A반 학생 %d명 중 %d명, B반 학생 %d명 중 %d명이 하루에 1시간 이상 운동한다. 하루에 1시간 이상 운동하는 학생의 비율은 어느 반이 더 높은지 상대도수를 이용하여 설명하시오." % (N1, f1, N2, f2),
                model="A반의 상대도수는 %d ÷ %d = %s, B반의 상대도수는 %d ÷ %d = %s. 도수의 총합이 다르므로 도수가 아닌 상대도수로 비교해야 하며, %s반의 비율이 더 높다." % (
                    f1, N1, dec(r1), f2, N2, dec(r2), big),
                keyPoints=["A반 %s" % dec(r1), "B반 %s" % dec(r2), "%s반" % big],
                rubric=[{"text": "A반의 상대도수 %s" % dec(r1), "points": 2}, {"text": "B반의 상대도수 %s" % dec(r2), "points": 2},
                        {"text": "상대도수를 비교하여 %s반이 더 높다고 씀" % big, "points": 1}])


def e3(r):
    """도수분포표의 빈칸 + 백분율"""
    while True:
        N = r.choice([20, 25, 40, 50])
        fr = [r.randint(1, N // 3) for _ in range(4)]
        A = N - sum(fr)
        if A < 1:
            continue
        i = r.randrange(5)
        fr.insert(i, A)
        j = r.randint(2, 3)
        up = sum(fr[j:])
        p = F(100 * up, N)
        if p.denominator == 1:
            break
    w, s0 = r.choice([(10, 0), (5, 10), (10, 40)])
    edges = [s0 + w * k for k in range(6)]
    cells = ["A" if k == i else str(f) for k, f in enumerate(fr)]
    rows = ", ".join("%d분 이상 %d분 미만: %s명" % (edges[k], edges[k + 1], cells[k]) for k in range(5))
    p = F(100 * up, N)
    return dict(prompt="어느 반 학생 %d명의 통학 시간을 조사하여 도수분포표로 나타내었더니 각 계급의 도수가 다음과 같았다. A의 값을 구하고, 통학 시간이 %d분 이상인 학생은 전체의 몇 %%인지 구하시오.\n%s" % (N, edges[j], rows),
                model="A = %d − (%s) = %d. %d분 이상인 학생은 %s = %d(명)이므로 [[%d/%d]] × 100 = %d(%%)." % (
                    N, " + ".join(str(f) for k, f in enumerate(fr) if k != i), A, edges[j], " + ".join(map(str, fr[j:])), up, up, N, p),
                keyPoints=["A = %d" % A, "%d명" % up, "%d%%" % p],
                rubric=[{"text": "도수의 총합을 이용해 A = %d" % A, "points": 2}, {"text": "%d분 이상인 학생 %d명" % (edges[j], up), "points": 1},
                        {"text": "[[%d/%d]] × 100 = %d%%" % (up, N, p), "points": 2}], h=70)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
