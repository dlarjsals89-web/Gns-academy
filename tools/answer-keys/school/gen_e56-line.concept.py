#!/usr/bin/env python3
"""초6-08 「여러 가지 그래프」(e56-line) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 맞춤 새로 만듦).
범위(2022 개정 초6-1): 그림그래프(큰 그림·작은 그림, 어림값으로 나타내기), 띠그래프, 원그래프, 백분율 구하기, 비율그래프 해석.
모든 수치 정답은 코드로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F
from e56_util import dec, jo
from e_ratiograph import parts, NICE_N

META = dict(unit="e56-line", tag="초6-08", title="여러 가지 그래프", grade="초6")
NAMES = [["사과", "포도", "귤", "배", "딸기"], ["축구", "야구", "농구", "수영", "배구"], ["미국", "일본", "영국", "호주", "캐나다"], ["강아지", "고양이", "토끼", "햄스터", "앵무새"],
         ["걷기", "버스", "자전거", "자동차", "지하철"]]

DEF = [("전체에 대한 각 부분의 비율을 띠 모양에 나타낸 그래프를 ( )(이)라고 합니다.", "띠그래프", []),
       ("전체에 대한 각 부분의 비율을 원 모양에 나타낸 그래프를 ( )(이)라고 합니다.", "원그래프", []),
       ("띠그래프와 원그래프처럼 전체에 대한 각 부분의 비율을 나타낸 그래프를 ( )(이)라고 합니다.", "비율그래프", ["비율 그래프"]),
       ("조사한 수를 그림으로 나타낸 그래프를 ( )(이)라고 합니다.", "그림그래프", []),
       ("띠그래프나 원그래프를 그릴 때에는 먼저 각 항목의 ( )을(를) 구합니다.", "백분율", ["비율"]),
       ("띠그래프에서 길이가 길수록, 원그래프에서 넓이가 넓을수록 차지하는 비율이 ( ).", "크다", ["큽니다", "높다"])]


def b1(r):
    p, a, acc = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=acc, topic="그래프의 뜻")


def b2(r):
    nm = r.sample(r.choice(NAMES), 4)
    p = parts(r, 4)
    i = r.randrange(4)
    s = ", ".join("%s %s" % (n, "( )%" if j == i else "%d%%" % x) for j, (n, x) in enumerate(zip(nm, p)))
    return dict(prompt="띠그래프에서 각 항목의 비율이 %s입니다." % s, answer=str(p[i]), accept=["%d%%" % p[i]], topic="백분율의 합 100",
                why="100 − %d = %d" % (100 - p[i], p[i]))


def b3(r):
    N = r.choice(NICE_N); p = r.choice(range(5, 60, 5)); c = N * p // 100
    return dict(prompt="조사한 학생 %d명 중에서 %d명이 축구를 좋아한다고 답했습니다. 축구를 좋아하는 학생은 전체의 ( )%%입니다." % (N, c), answer=str(p), accept=["%d%%" % p],
                topic="백분율 구하기", why="%d ÷ %d × 100 = %d" % (c, N, p))


def b4(r):
    N = r.choice([n for n in NICE_N if n >= 100]); p = r.choice(range(5, 60, 5))
    return dict(prompt="학생 %d명을 조사하여 나타낸 원그래프에서 '버스'가 %d%%를 차지하면 버스를 타는 학생은 ( )명입니다." % (N, p), answer=str(N * p // 100), accept=["%d명" % (N * p // 100)],
                topic="비율로 수 구하기", why="%d × [[%d/100]] = %d" % (N, p, N * p // 100))


def b5(r):
    L = r.choice([10, 15, 20, 25, 30, 40]); p = r.choice(range(10, 60, 5))
    v = F(L * p, 100)
    return dict(prompt="전체 길이가 %d cm인 띠그래프에서 %d%%를 차지하는 항목의 길이는 ( ) cm입니다." % (L, p), answer=dec(v), accept=[dec(v) + "cm", dec(v) + " cm"],
                topic="띠그래프의 길이", why="%d × [[%d/100]] = %s" % (L, p, dec(v)))


def b6(r):
    b = r.choice([5, 10, 15]); t = r.choice([2, 3, 4])
    if b * t > 60:
        t = 2
    nm = r.sample(r.choice(NAMES), 2)
    return dict(prompt="원그래프에서 %s %d%%, %s %d%%를 차지합니다. %s 학생 수는 %s 학생 수의 ( )배입니다." % (jo(nm[0], "이", "가"), b * t, jo(nm[1], "이", "가"), b, jo(nm[0], "을", "를") + " 고른", jo(nm[1], "을", "를") + " 고른", ),
                answer=str(t), accept=["%d배" % t], topic="비율 비교", why="%d ÷ %d = %d" % (b * t, b, t))


def b7(r):
    a, b = r.randint(1, 6), r.randint(1, 9)
    U = r.choice([1000, 10000])
    return dict(prompt="그림그래프에서 큰 그림이 %d t, 작은 그림이 %d t을 나타낼 때, 큰 그림 %d개와 작은 그림 %d개는 ( ) t입니다." % (U, U // 10, a, b), answer=str(a * U + b * U // 10),
                accept=["%dt" % (a * U + b * U // 10), "%d t" % (a * U + b * U // 10)], topic="그림그래프 읽기", why="%d × %d + %d × %d" % (U, a, U // 10, b))


def b8(r):
    while True:
        v = r.randint(1050, 9949)
        if v % 100 not in (0, 50):
            break
    rd = (v + 50) // 100 * 100
    return dict(prompt="그림그래프로 나타내려고 %d t을 반올림하여 백의 자리까지 나타내면 ( ) t입니다." % v, answer=str(rd), accept=["%dt" % rd, "%d t" % rd], topic="어림값으로 나타내기",
                why="십의 자리 숫자가 %d이므로 %s" % (v // 10 % 10, "올림" if v % 100 >= 50 else "버림"))


def b9(r):
    while True:
        v = r.randint(11, 59) * 100
        if v % 1000:
            break
    big = r.choice([True, False])
    ans = v // 1000 if big else (v % 1000) // 100
    return dict(prompt="큰 그림이 1000 t, 작은 그림이 100 t을 나타내는 그림그래프로 %d t을 나타낼 때 %s 그림은 ( )개 그립니다." % (v, "큰" if big else "작은"), answer=str(ans),
                accept=["%d개" % ans], topic="그림그래프로 나타내기", why="%d = 1000 × %d + 100 × %d" % (v, v // 1000, (v % 1000) // 100))


SIT = [("한 달 용돈을 쓴 곳별 금액의 비율", "띠그래프", ["원그래프", "비율그래프"]), ("우리 반 학생들의 혈액형별 비율", "원그래프", ["띠그래프", "비율그래프"]),
       ("학교 땅을 쓰임새별로 나눈 넓이의 비율", "띠그래프", ["원그래프", "비율그래프"]), ("하루 동안 운동장 기온의 변화", "꺾은선그래프", []),
       ("월별 내 키의 변화", "꺾은선그래프", []), ("우리나라 권역별 쌀 생산량", "그림그래프", [])]


def b10(r):
    s, a, acc = r.choice(SIT)
    q = "'%s'%s 나타내기에 알맞은 그래프는 ( )입니다." % (s, jo(s, "을", "를")[len(s):])
    return dict(prompt=q + (" (그림그래프, 꺾은선그래프, 띠그래프 중에서)" if a != "원그래프" else " (그림그래프, 꺾은선그래프, 원그래프 중에서)"), answer=a, accept=acc, topic="알맞은 그래프")


def b11(r):
    N = r.choice([200, 300, 400, 500, 600])
    while True:
        p, q = r.choice(range(10, 55, 5)), r.choice([10, 20, 25, 40, 50, 60])
        if (N * p * q) % 10000 == 0:
            break
    return dict(prompt="학생 %d명 중 %d%%가 운동을 좋아하고, 운동을 좋아하는 학생 중 %d%%가 축구를 좋아합니다. 축구를 좋아하는 학생은 ( )명입니다." % (N, p, q), answer=str(N * p * q // 10000),
                accept=["%d명" % (N * p * q // 10000)], topic="비율의 비율", why="%d × [[%d/100]] × [[%d/100]]" % (N, p, q))


def b12(r):
    nm = r.sample(r.choice(NAMES), 4)
    p = parts(r, 4)
    i, j = sorted(r.sample(range(4), 2))
    s = ", ".join("%s %d%%" % (n, x) for n, x in zip(nm, p))
    return dict(prompt="원그래프에서 %s입니다. %s %s 합하면 전체의 ( )%%입니다." % (s, jo(nm[i], "과", "와"), jo(nm[j], "을", "를")), answer=str(p[i] + p[j]), accept=["%d%%" % (p[i] + p[j])],
                topic="비율의 합", why="%d + %d" % (p[i], p[j]))


def b13(r):
    p, d = r.choice([(10, 10), (20, 5), (25, 4), (50, 2), (5, 20)])
    return dict(prompt="원그래프에서 %d%%를 차지하는 부분은 전체의 ( )분의 1입니다." % p, answer=str(d), topic="백분율과 분수", why="%d%% = [[%d/100]] = [[1/%d]]" % (p, p, d))


def b14(r):
    p = r.choice(range(10, 55, 5)); N = r.choice([n for n in NICE_N if n * p % 100 == 0])
    c = N * p // 100
    return dict(prompt="띠그래프에서 '자전거'가 %d%%를 차지하고 자전거로 등교하는 학생이 %d명이면, 조사한 학생은 모두 ( )명입니다." % (p, c), answer=str(N), accept=["%d명" % N],
                topic="전체의 수 구하기", why="%d ÷ [[%d/100]] = %d" % (c, p, N))


def b15(r):
    nm = r.sample(r.choice(NAMES), 4)
    p = parts(r, 4)
    big = r.choice([True, False])
    k = p.index(max(p)) if big else p.index(min(p))
    s = ", ".join("%s %d%%" % (n, x) for n, x in zip(nm, p))
    return dict(prompt="띠그래프에서 %s입니다. 띠그래프에서 길이가 가장 %s 부분은 ( )입니다." % (s, "긴" if big else "짧은"), answer=nm[k], topic="띠그래프 읽기",
                why="비율이 가장 %s 항목" % ("큰" if big else "작은"))


# ---------------------------------------------------------------- 서술형 (5점)
def e1(r):
    a = r.choice(["공통점", "차이점"])
    if a == "공통점":
        return dict(prompt="띠그래프와 원그래프의 공통점을 두 가지 쓰시오.",
                    model="① 둘 다 전체에 대한 각 부분의 비율을 나타낸다. ② 각 항목의 백분율을 모두 더하면 100 %이다. (③ 각 항목이 전체의 몇 %인지, 항목끼리의 비율을 한눈에 비교할 수 있다.)",
                    keyPoints=["전체에 대한 각 부분의 비율을 나타냄", "백분율의 합계가 100 %", "비율을 한눈에 비교"],
                    rubric=[{"text": "전체에 대한 각 부분의 비율을 나타낸다(또는 비율을 한눈에 비교할 수 있다)", "points": 3}, {"text": "백분율의 합계가 100 %이다 등 옳은 공통점 한 가지 더", "points": 2}])
    return dict(prompt="띠그래프와 원그래프의 차이점을 쓰고, 그림그래프와 비교하여 비율그래프의 좋은 점을 한 가지 쓰시오.",
                model="띠그래프는 비율을 띠(직사각형) 모양에, 원그래프는 원 모양에 나타낸다. 그림그래프는 수량을 그림의 크기와 수로 나타내지만, 비율그래프는 각 항목이 전체의 몇 %인지 한눈에 알 수 있다.",
                keyPoints=["띠 모양 / 원 모양", "전체에 대한 비율을 한눈에 앎"],
                rubric=[{"text": "띠그래프는 띠 모양, 원그래프는 원 모양에 나타낸다는 차이", "points": 3}, {"text": "비율그래프는 각 항목이 전체에서 차지하는 비율을 한눈에 알 수 있다는 좋은 점", "points": 2}])


E2T = ["좋아하는 과일", "좋아하는 운동", "가고 싶은 나라", "좋아하는 동물", "등교 방법"]


def e2(r):
    ti = r.randrange(len(NAMES))
    nm = r.sample(NAMES[ti], 4)
    topic = E2T[ti]
    N = r.choice([40, 50, 80, 100, 200, 400])
    while True:
        p = parts(r, 4)
        if all(N * x % 100 == 0 for x in p):
            break
    c = [N * x // 100 for x in p]
    data = ", ".join("%s %d명" % (n, x) for n, x in zip(nm, c))
    return dict(prompt="학생 %d명의 %s 조사했더니 %s이었습니다. 띠그래프로 나타내기 위해 각 항목의 백분율을 구하는 방법을 설명하고, 백분율을 모두 구하시오." % (N, jo(topic, "을", "를"), data),
                model="(항목의 수) ÷ (전체 수) × 100으로 구한다. %s. 합계가 100 %%인지 확인한다." % ", ".join("%s %d ÷ %d × 100 = %d %%" % (n, x, N, q) for n, x, q in zip(nm, c, p)),
                keyPoints=["(항목 수) ÷ (전체) × 100", ", ".join("%s %d %%" % (n, q) for n, q in zip(nm, p))],
                rubric=[{"text": "(항목의 수) ÷ (전체 수) × 100으로 구한다고 설명", "points": 2}, {"text": "백분율을 모두 바르게 구함(2개 이상 맞으면 1점): %s" % ", ".join("%s %d %%" % (n, q) for n, q in zip(nm, p)), "points": 3}])


def e3(r):
    while True:
        N1, N2 = sorted(r.sample([100, 200, 300, 400, 500], 2))
        p1 = r.choice(range(20, 55, 5)); p2 = r.choice(range(10, p1, 5))
        c1, c2 = N1 * p1 // 100, N2 * p2 // 100
        if c2 > c1:
            break
    nm = r.choice(["축구", "피아노", "독서", "수영"])
    return dict(prompt="%s 좋아하는 학생의 비율이 작년에는 %d%%, 올해는 %d%%입니다. 조사한 학생이 작년에 %d명, 올해 %d명일 때, '올해는 %s 좋아하는 학생 수가 줄었다.'는 말이 옳은지 판단하고 까닭을 쓰시오." % (
        jo(nm, "을", "를"), p1, p2, N1, N2, jo(nm, "을", "를")),
                model="옳지 않다. 작년은 %d × [[%d/100]] = %d (명), 올해는 %d × [[%d/100]] = %d (명)이므로 학생 수는 %d명 늘었다. 전체 수가 다르면 비율만으로 수를 비교할 수 없다." % (N1, p1, c1, N2, p2, c2, c2 - c1),
                keyPoints=["옳지 않다", "작년 %d명, 올해 %d명" % (c1, c2), "전체 수가 다르면 비율만으로 비교할 수 없음"],
                rubric=[{"text": "옳지 않다고 판단", "points": 1}, {"text": "작년 %d명, 올해 %d명을 구함" % (c1, c2), "points": 2}, {"text": "전체 수가 다르면 비율만으로 수를 비교할 수 없다는 까닭", "points": 2}])


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
