#!/usr/bin/env python3
"""초4-16 「막대그래프와 꺾은선그래프」(e34-graph) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 맞춤 새로 만듦).
범위(2022 개정 초4): 막대그래프(4-1) — 뜻, 눈금 한 칸의 크기, 막대 길이와 수량, 다시 그리기 / 꺾은선그래프(4-2) — 뜻, 변화 읽기, 물결선, 중간값 예상.
그림그래프는 초3 내용이라 넣지 않는다. 모든 수치 정답은 코드로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F
from e56_util import dec

META = dict(unit="e34-graph", tag="초4-16", title="막대그래프와 꺾은선그래프", grade="초4")
ITEMS = [("과일", ["사과", "배", "귤", "포도", "감"]), ("운동", ["축구", "야구", "농구", "피구", "수영"]), ("반", ["1반", "2반", "3반", "4반", "5반"]),
         ("동물", ["강아지", "고양이", "토끼", "햄스터", "앵무새"])]


def b1(r):
    k = r.choice([1, 2, 4, 5, 10, 20]); c = r.choice([2, 5, 10]) if k < 20 else 5
    return dict(prompt="막대그래프에서 세로 눈금 %d칸이 %d명을 나타내면 눈금 한 칸은 ( )명입니다." % (c, c * k), answer=str(k), accept=["%d명" % k], topic="눈금 한 칸의 크기",
                why="%d ÷ %d = %d" % (c * k, c, k))


def b2(r):
    k = r.choice([2, 4, 5, 10]); n = r.randint(3, 12)
    return dict(prompt="세로 눈금 한 칸이 %d명인 막대그래프에서 %d칸인 막대는 ( )명을 나타냅니다." % (k, n), answer=str(k * n), accept=["%d명" % (k * n)], topic="막대 읽기",
                why="%d × %d = %d" % (k, n, k * n))


def b3(r):
    k = r.choice([2, 4, 5, 10]); n = r.randint(3, 14)
    return dict(prompt="세로 눈금 한 칸을 %d명으로 할 때 %d명은 막대를 ( )칸으로 그립니다." % (k, k * n), answer=str(n), accept=["%d칸" % n], topic="막대 그리기",
                why="%d ÷ %d = %d" % (k * n, k, n))


BAR_DEF = [("조사한 자료의 수량을 막대 모양으로 나타낸 그래프를 ( )(이)라고 합니다.", "막대그래프", []),
           ("막대그래프에서 막대의 길이는 각 항목의 ( )을(를) 나타냅니다.", "수량", ["양", "수"]),
           ("막대그래프는 항목별 수량의 많고 적음을 한눈에 ( )하기 쉽습니다.", "비교", []),
           ("막대그래프를 그릴 때 눈금 한 칸의 크기는 가장 ( ) 수량까지 나타낼 수 있도록 정합니다.", "큰", ["많은"]),
           ("막대그래프에서 막대가 가장 긴 항목은 수량이 가장 ( ) 항목입니다.", "많은", ["큰"]),
           ("막대그래프에서 막대가 가장 짧은 항목은 수량이 가장 ( ) 항목입니다.", "적은", ["작은"]),
           ("막대그래프를 읽을 때는 먼저 눈금 한 칸이 나타내는 ( )을(를) 확인합니다.", "크기", ["수", "값", "수량"])]


def b4(r):
    p, a, acc = r.choice(BAR_DEF)
    return dict(prompt=p, answer=a, accept=acc, topic="막대그래프의 뜻과 특징")


def b5(r):
    k = r.choice([2, 5, 10]); a, b = sorted(r.sample(range(2, 13), 2), reverse=True)
    return dict(prompt="세로 눈금 한 칸이 %d명인 막대그래프에서 %d칸인 막대와 %d칸인 막대가 나타내는 수의 차는 ( )명입니다." % (k, a, b), answer=str(k * (a - b)),
                accept=["%d명" % (k * (a - b))], topic="막대의 차", why="(%d − %d) × %d" % (a, b, k))


def b6(r):
    kind, names = r.choice(ITEMS)
    x, y = r.sample(names, 2)
    b = r.randint(2, 5); t = r.choice([2, 3, 4])
    if b * t > 15:
        t = 2
    return dict(prompt="%s별 학생 수를 나타낸 막대그래프에서 %s의 막대는 %d칸, %s의 막대는 %d칸입니다. %s의 막대가 나타내는 수는 %s의 막대가 나타내는 수의 ( )배입니다." % (kind, x, b * t, y, b, x, y), answer=str(t),
                accept=["%d배" % t], topic="막대의 배", why="%d ÷ %d = %d" % (b * t, b, t))


def b7(r):
    while True:
        k1, k2 = r.sample([1, 2, 4, 5, 10], 2)
        n = r.randint(2, 15)
        v = k1 * n
        if v % k2 == 0 and 2 <= v // k2 <= 30:
            break
    return dict(prompt="세로 눈금 한 칸이 %d명인 막대그래프에서 %d칸인 막대를 눈금 한 칸이 %d명인 막대그래프로 다시 그리면 ( )칸이 됩니다." % (k1, n, k2), answer=str(v // k2),
                accept=["%d칸" % (v // k2)], topic="막대그래프 다시 그리기", why="%d × %d = %d(명), %d ÷ %d = %d" % (k1, n, v, v, k2, v // k2))


LINE_DEF = [("연속적으로 변화하는 양을 점으로 찍고, 그 점들을 선분으로 이어 그린 그래프를 ( )(이)라고 합니다.", "꺾은선그래프", []),
            ("꺾은선그래프에서 선분이 많이 기울어질수록 변화가 ( ).", "크다", ["큽니다", "많다", "큰"]),
            ("꺾은선그래프를 그릴 때 필요 없는 부분을 줄여서 나타내기 위해 쓰는 선을 ( )(이)라고 합니다.", "물결선", ["물결 선"]),
            ("꺾은선그래프는 시간에 따라 ( )하는 양을 나타내기에 알맞습니다.", "변화", ["변"]),
            ("꺾은선그래프에서 선분이 오른쪽 아래로 내려가면 값이 ( ) 것입니다.", "줄어든", ["감소한", "작아진", "낮아진", "줄어"]),
            ("꺾은선그래프에서 선분이 오른쪽 위로 올라가면 값이 ( ) 것입니다.", "늘어난", ["증가한", "커진", "높아진", "늘어"]),
            ("꺾은선그래프에서 선분이 평평하면(기울어지지 않으면) 값의 변화가 ( ).", "없다", ["없습니다", "없음"])]


def b8(r):
    p, a, acc = r.choice(LINE_DEF)
    return dict(prompt=p, answer=a, accept=acc, topic="꺾은선그래프의 뜻과 특징")


def b9(r):
    tot, unit = r.choice([(1, "cm"), (2, "cm"), (5, "kg"), (10, "명"), (1, "°C"), (50, "명"), (20, "개"), (5, "cm"), (10, "kg"), (100, "명"), (2, "°C"), (1, "kg")])
    v = F(tot, 5)
    sp = "" if unit in ("명", "개") else " "
    return dict(prompt="꺾은선그래프에서 세로 눈금 5칸이 %d%s%s일 때 눈금 한 칸은 ( )%s%s입니다." % (tot, sp, unit, sp, unit), answer=dec(v), accept=[dec(v) + unit, dec(v) + " " + unit],
                topic="세로 눈금 읽기", why="%d ÷ 5 = %s" % (tot, dec(v)))


def b10(r):
    a = F(r.randint(20, 60), 2); d = F(r.randint(1, 12), 2)
    h = r.randint(9, 15)
    hs = lambda x: "오전 %d시" % x if x < 12 else ("낮 12시" if x == 12 else "오후 %d시" % (x - 12))
    up = r.random() < 0.6
    b = a + d if up else a - d
    return dict(prompt="기온을 나타낸 꺾은선그래프에서 %s의 기온은 %s °C, %s의 기온은 %s °C입니다. 1시간 동안 기온이 ( ) °C %s습니다." % (hs(h), dec(a), hs(h + 1), dec(b), "올랐" if up else "내렸"),
                answer=dec(d), accept=[dec(d) + "°C", dec(d) + " °C"], topic="변화의 크기", why="|%s − %s| = %s" % (dec(b), dec(a), dec(d)))


def b11(r):
    a = r.randint(10, 25); d = 2 * r.randint(1, 4) * r.choice([1, -1])
    h = r.randint(9, 11)
    hs = lambda x: "오전 %d시" % x if x < 12 else "낮 12시"
    return dict(prompt="%s의 기온이 %d °C, %s의 기온이 %d °C일 때, 꺾은선그래프로 %s 30분의 기온을 예상하면 약 ( ) °C입니다." % (hs(h), a, hs(h + 1), a + d, hs(h)),
                answer=str(a + d // 2), accept=["%d°C" % (a + d // 2), "약 %d" % (a + d // 2)], topic="중간값 예상", why="(%d + %d) ÷ 2 = %d" % (a, a + d, a + d // 2))


def b12(r):
    base = r.choice([10, 20, 30, 40, 50, 100]); k = r.choice([1, 2, 5]) if base < 100 else r.choice([2, 5, 10]); n = r.randint(3, 9)
    return dict(prompt="물결선을 넣은 꺾은선그래프에서 물결선 바로 위의 첫 눈금이 %d이고 세로 눈금 한 칸이 %d이면, 첫 눈금에서 %d칸 위의 눈금은 ( )입니다." % (base, k, n),
                answer=str(base + k * n), topic="물결선과 눈금", why="%d + %d × %d" % (base, k, n))


SIT = [("우리 반 학생들이 좋아하는 과일별 학생 수", "막대그래프"), ("마을별 자전거 수", "막대그래프"), ("반별 안경을 쓴 학생 수", "막대그래프"), ("나라별 금메달 수", "막대그래프"),
       ("종류별 책의 수", "막대그래프"), ("월별 내 키의 변화", "꺾은선그래프"), ("하루 동안 운동장 기온의 변화", "꺾은선그래프"), ("연도별 우리 마을 인구의 변화", "꺾은선그래프"),
       ("일주일 동안 강아지 무게의 변화", "꺾은선그래프"), ("시간에 따른 물의 온도 변화", "꺾은선그래프")]


def b13(r):
    s, a = r.choice(SIT)
    return dict(prompt="'%s'를 나타내기에 막대그래프와 꺾은선그래프 중에서 더 알맞은 그래프는 ( )입니다." % s, answer=a, topic="알맞은 그래프 고르기",
                why="항목별 수량 비교 → 막대그래프, 시간에 따른 변화 → 꺾은선그래프")


def b14(r):
    kind, names = r.choice(ITEMS)
    nm = r.sample(names, 4)
    v = [r.randint(3, 15) for _ in range(4)]
    i = r.randrange(4)
    T = sum(v)
    shown = ", ".join("%s %s" % (n, ("( )명" if j == i else "%d명" % x)) for j, (n, x) in enumerate(zip(nm, v)))
    return dict(prompt="막대그래프로 나타내려고 조사한 표의 내용입니다. %s이고 합계는 %d명입니다. 빈칸에 알맞은 수는 ( )입니다." % (shown.replace("( )명", "□명"), T),
                answer=str(v[i]), accept=["%d명" % v[i]], topic="표 정리하기", why="%d − %d = %d" % (T, T - v[i], v[i]))


def b15(r):
    k = r.choice([2, 5, 10]); a = r.randint(3, 9)
    up = r.choice([True, False])
    d = r.randint(1, a - 1)
    b = a + d if up else a - d
    return dict(prompt="세로 눈금 한 칸이 %d명인 꺾은선그래프에서 3월의 점은 %d칸, 4월의 점은 %d칸에 찍혀 있습니다. 3월에서 4월 사이에 ( )명 %s습니다." % (k, a, b, "늘었" if up else "줄었"),
                answer=str(k * d), accept=["%d명" % (k * d)], topic="꺾은선그래프 읽기", why="%d칸 × %d = %d" % (d, k, k * d))


# ---------------------------------------------------------------- 서술형 (5점)
def e1(r):
    a, b = r.sample(SIT[:5], 1)[0][0], r.sample(SIT[5:], 1)[0][0]
    return dict(prompt="'%s'와 '%s'를 그래프로 나타내려고 합니다. 각각 막대그래프와 꺾은선그래프 중 어느 그래프로 나타내는 것이 더 알맞은지 쓰고, 그 까닭을 설명하시오." % (a, b),
                model="'%s'는 막대그래프가 알맞다. 항목별 수량의 많고 적음을 막대의 길이로 한눈에 비교할 수 있기 때문이다. '%s'는 꺾은선그래프가 알맞다. 시간에 따라 변하는 모양과 정도를 선분의 기울기로 알 수 있기 때문이다." % (a, b),
                keyPoints=["%s → 막대그래프" % a, "%s → 꺾은선그래프" % b, "까닭(항목별 비교 / 시간에 따른 변화)"],
                rubric=[{"text": "'%s'는 막대그래프, '%s'는 꺾은선그래프라고 바르게 고름" % (a, b), "points": 1},
                        {"text": "막대그래프는 항목별 수량의 많고 적음을 비교하기에 알맞다는 까닭", "points": 2}, {"text": "꺾은선그래프는 시간에 따른 변화를 나타내기에 알맞다는 까닭", "points": 2}])


def e2(r):
    kind, names = r.choice([t for t in ITEMS if t[0] != "반"])
    nm = r.sample(names, 4)
    k = r.choice([2, 5])
    while True:
        v = [k * r.randint(2, 9) for _ in range(4)]
        if v.count(max(v)) == 1:
            break
    data = ", ".join("%s %d명" % (n, x) for n, x in zip(nm, v))
    top = nm[v.index(max(v))]
    cells = ", ".join("%s %d칸" % (n, x // k) for n, x in zip(nm, v))
    return dict(prompt="좋아하는 %s 조사했더니 %s이었습니다. 세로 눈금 한 칸을 %d명으로 하여 막대그래프를 그릴 때 각 막대를 몇 칸으로 그려야 하는지 쓰고, 가장 많은 학생이 좋아하는 %s 무엇인지 쓰시오." % (
        kind + "을", data, k, kind + "은"),
                model="각 수를 %d로 나누면 %s. 가장 많은 학생이 좋아하는 %s 막대가 가장 긴 %s다." % (k, cells, kind + "은", top + ("이" if (ord(top[-1]) - 0xAC00) % 28 else "")),
                keyPoints=[cells, "가장 많은 것: %s" % top],
                rubric=[{"text": "각 수를 눈금 한 칸의 크기(%d명)로 나누어 칸 수를 구함: %s" % (k, cells), "points": 3}, {"text": "가장 많은 것: %s" % top, "points": 2}])


def e3(r):
    while True:
        h0 = r.randint(9, 11)
        v = [r.randint(12, 26)]
        for _ in range(4):
            v.append(v[-1] + r.randint(-3, 4))
        d = [v[i + 1] - v[i] for i in range(4)]
        if max(d) > 0 and d.count(max(d)) == 1:
            break
    hs = lambda x: "%d시" % (x if x <= 12 else x - 12)
    j = d.index(max(d))
    data = ", ".join("%s %d °C" % (hs(h0 + i), x) for i, x in enumerate(v))
    return dict(prompt="어느 날 기온을 1시간마다 재었더니 %s이었습니다. 이것을 꺾은선그래프로 나타낼 때, 기온이 가장 많이 오른 때는 언제이고 몇 °C 올랐는지 그래프의 모양과 관련지어 설명하시오." % data,
                model="1시간마다 기온의 변화는 %s이다. 가장 많이 오른 때는 %s~%s로 %d °C 올랐고, 꺾은선그래프에서 이 부분의 선분이 오른쪽 위로 가장 많이 기울어져 있다." % (
                    ", ".join("%s~%s %s" % (hs(h0 + i), hs(h0 + i + 1), ("%d °C 오름" % x) if x > 0 else ("%d °C 내림" % -x) if x < 0 else "변화 없음") for i, x in enumerate(d)), hs(h0 + j), hs(h0 + j + 1), max(d)),
                keyPoints=["%s~%s" % (hs(h0 + j), hs(h0 + j + 1)), "%d °C" % max(d), "선분이 가장 많이 기울어짐"],
                rubric=[{"text": "가장 많이 오른 때 %s~%s" % (hs(h0 + j), hs(h0 + j + 1)), "points": 2}, {"text": "%d °C 오름" % max(d), "points": 1},
                        {"text": "그 부분의 선분이 오른쪽 위로 가장 많이 기울어져 있다고 설명", "points": 2}])


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
