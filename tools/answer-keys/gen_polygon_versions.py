#!/usr/bin/env python3
"""초4 「다각형」(e34-polygon) 회차 시험지 생성기 — ① 개념 · ③ 활용, 각 1~20회.

· 한 회차 = A4 양면 1장(2쪽). 개념: 빈칸 11문항×1점 + 서술형 3문항×5점 = 26점.
  활용: 10문항(3점 7개 + 4점 3개) = 33점, 25분.  (도형 단원이라 ② 연산은 없다)
· 수치는 모두 공식으로 계산해 넣는다(정답을 손으로 적지 않는다).
· 출력: out/polygon-keys.json (정답표 · 서버 gns_exam_keys), out/polygon-sheets.json (인쇄용 · 정답 없음 · gns_exam_sheets)
        그리고 1회 내용을 사이트 기본 정답표(data/*.json)에 넣을 때 쓰는 out/polygon-base.json

  python3 tools/answer-keys/gen_polygon_versions.py [출력폴더]
"""
import json, math, random, sys, os, copy

UNIT, GRADE, TAG, TITLE, UNIT_NO = "e34-polygon", "e4", "초4-17", "다각형", 17
NAME = {3: "삼각형", 4: "사각형", 5: "오각형", 6: "육각형", 7: "칠각형", 8: "팔각형", 9: "구각형", 10: "십각형"}
REG = {n: "정" + NAME[n] for n in NAME}
HIDE = ["answer", "accept", "why", "model", "keyPoints", "rubric"]


def diag(n): return n * (n - 3) // 2


# ---------------------------------------------------------------- ① 개념 빈칸
def blanks(r):
    """(topic, prompt, answer, accept, why) 11개 — 앞 3개는 뜻(빈칸 위치만 바뀜), 나머지는 고르게 섞는다."""
    core = [
        r.choice([
            ("다각형의 뜻", "선분으로만 둘러싸인 도형을 ( )이라고 합니다.", "다각형", [], "선분으로만 둘러싸인 도형이 다각형."),
            ("다각형의 뜻", "다각형은 ( )으로만 둘러싸인 도형입니다.", "선분", ["곧은 선"], "굽은 선이 있으면 다각형이 아니다."),
        ]),
        r.choice([
            ("정다각형의 뜻", "변의 길이가 모두 같고 각의 크기가 모두 같은 다각형을 ( )이라고 합니다.", "정다각형", [], "두 조건을 모두 만족해야 정다각형."),
            ("정다각형의 뜻", "정다각형은 변의 길이가 모두 같고 ( )의 크기가 모두 같은 다각형입니다.", "각", [], "변의 길이와 각의 크기가 모두 같아야 한다."),
            ("정다각형의 뜻", "정다각형은 ( )의 길이가 모두 같고 각의 크기가 모두 같은 다각형입니다.", "변", [], "변의 길이와 각의 크기가 모두 같아야 한다."),
        ]),
        r.choice([
            ("대각선의 뜻", "다각형에서 서로 이웃하지 않는 두 꼭짓점을 이은 선분을 ( )이라고 합니다.", "대각선", [], "이웃하지 않는 두 꼭짓점을 이은 선분."),
            ("대각선의 뜻", "대각선은 다각형에서 서로 이웃하지 않는 두 ( )을 이은 선분입니다.", "꼭짓점", [], "이웃한 두 꼭짓점을 이으면 변이 된다."),
        ]),
    ]
    pool = []
    n = r.choice([5, 6, 7, 8, 9, 10])
    pool.append(("다각형의 이름", "변이 %d개인 다각형을 ( )이라고 합니다." % n, NAME[n], [], "변의 수에 따라 이름을 붙인다."))
    n = r.choice([5, 6, 7, 8, 9, 10])
    pool.append(("꼭짓점의 수", "%s의 꼭짓점은 ( )개입니다." % NAME[n], str(n), [], "다각형은 변의 수와 꼭짓점의 수가 같다."))
    n = r.choice([5, 6, 7, 8])
    pool.append(("정다각형의 변", "%s의 변은 ( )개이고 길이가 모두 같습니다." % REG[n], str(n), [], "%s은 변이 %d개." % (REG[n], n)))
    n = r.choice([5, 6, 7, 8, 9])
    pool.append(("한 꼭짓점의 대각선", "%s의 한 꼭짓점에서 그을 수 있는 대각선은 ( )개입니다." % NAME[n], str(n - 3), [],
                 "자기 자신과 이웃한 두 꼭짓점을 빼면 %d-3 = %d개." % (n, n - 3)))
    n = r.choice([4, 5, 6, 7, 8])
    pool.append(("대각선의 수", "%s에 그을 수 있는 대각선은 모두 ( )개입니다." % NAME[n], str(diag(n)), [],
                 "한 꼭짓점에서 %d개씩 %d꼭짓점, 두 번씩 세었으므로 %d×%d÷2 = %d개." % (n - 3, n, n, n - 3, diag(n))))
    pool.append(r.choice([
        ("삼각형의 대각선", "삼각형에 그을 수 있는 대각선은 ( )개입니다.", "0", ["없다", "없습니다"], "세 꼭짓점이 모두 서로 이웃한다."),
        ("대각선이 없는 다각형", "대각선을 그을 수 없는 다각형은 ( )입니다.", "삼각형", [], "삼각형은 모든 꼭짓점이 서로 이웃한다."),
        ("변이 가장 적은 다각형", "변의 수가 가장 적은 다각형은 ( )입니다.", "삼각형", [], "선분 3개가 있어야 둘러쌀 수 있다."),
    ]))
    n, a = r.choice([5, 6, 7, 8, 9]), r.choice([3, 4, 5, 6, 7, 8, 9, 11, 12])
    pool.append(("정다각형의 둘레", "한 변의 길이가 %d cm인 %s의 둘레는 ( ) cm입니다." % (a, REG[n]), str(n * a), [], "%d×%d = %d." % (a, n, n * a)))
    n, a = r.choice([3, 5, 6, 8, 9]), r.choice([4, 6, 7, 8, 9, 12, 13])
    pool.append(("정다각형의 한 변", "둘레가 %d cm인 %s의 한 변의 길이는 ( ) cm입니다." % (n * a, REG[n]), str(a), [], "%d÷%d = %d." % (n * a, n, a)))
    pool.append(r.choice([
        ("직사각형의 대각선", "직사각형의 두 대각선의 길이는 서로 ( ).", "같습니다", ["같다", "같음", "같아요"], "직사각형·정사각형은 두 대각선의 길이가 같다."),
        ("마름모의 대각선", "마름모의 두 대각선은 서로 ( )으로 만납니다.", "수직", ["직각", "90도"], "마름모·정사각형은 두 대각선이 수직으로 만난다."),
        ("정사각형의 대각선", "두 대각선의 길이가 같고 서로 수직으로 만나는 사각형은 ( )입니다.", "정사각형", [], "직사각형의 성질과 마름모의 성질을 모두 가진다."),
    ]))
    pool.append(r.choice([
        ("다각형이 아닌 도형", "원은 굽은 선으로 둘러싸여 있으므로 다각형이 ( ).", "아닙니다", ["아니다", "아님", "아니에요"], "선분으로만 둘러싸여야 다각형."),
        ("정다각형인 사각형", "사각형 중에서 정다각형인 것은 ( )입니다.", "정사각형", [], "네 변의 길이와 네 각의 크기가 모두 같다."),
        ("정다각형인 삼각형", "삼각형 중에서 정다각형인 것은 ( )입니다.", "정삼각형", [], "세 변의 길이와 세 각의 크기가 모두 같다."),
    ]))
    n = r.choice([5, 6, 7, 8])
    pool.append(("삼각형으로 나누기", "%s의 한 꼭짓점에서 대각선을 모두 그으면 삼각형 ( )개로 나누어집니다." % NAME[n], str(n - 2), [],
                 "대각선 %d개가 삼각형 %d개를 만든다." % (n - 3, n - 2)))
    pool.append(r.choice([
        ("모양 만들기", "정삼각형 6개를 변끼리 이어 붙여 만들 수 있는 정다각형은 ( )입니다.", "정육각형", [], "한 점에 60도짜리 각 6개가 모인다."),
        ("사각형의 대각선", "사각형의 한 꼭짓점에서 그을 수 있는 대각선은 ( )개입니다.", "1", [], "4-3 = 1개."),
    ]))
    r.shuffle(pool)
    out = core + pool[:8]
    r.shuffle(out)
    return out


# ---------------------------------------------------------------- ① 개념 서술형
def essays(r):
    n1 = r.choice([5, 6, 7, 8])
    n2, a2 = r.choice([5, 6, 8]), r.choice([6, 7, 9, 12])
    n3 = r.choice([5, 6, 7, 8])
    q = r.choice(["마름모", "직사각형"])
    why_not = {"마름모": "마름모는 네 변의 길이는 모두 같지만 네 각의 크기가 모두 같지는 않으므로",
               "직사각형": "직사각형은 네 각의 크기는 모두 같지만 네 변의 길이가 모두 같지는 않으므로"}[q]
    pool = [
        dict(topic="다각형의 뜻과 구분", prompt="다각형의 뜻을 쓰고, 원이 다각형이 아닌 까닭을 설명하시오.",
             model="다각형은 선분으로만 둘러싸인 도형입니다. 원은 선분이 아니라 굽은 선으로 둘러싸여 있으므로 다각형이 아닙니다.",
             keyPoints=["선분으로만 둘러싸인 도형", "원은 굽은 선", "그래서 다각형이 아님"],
             rubric=[("다각형의 뜻을 바르게 씀", 2), ("원이 굽은 선으로 되어 있음을 밝힘", 2), ("뜻과 연결해 결론을 씀", 1)]),
        dict(topic="정다각형의 조건", prompt="정다각형이 되기 위한 조건 두 가지를 쓰고, %s가 정다각형이 아닌 까닭을 설명하시오." % q if q == "마름모" else
             "정다각형이 되기 위한 조건 두 가지를 쓰고, %s이 정다각형이 아닌 까닭을 설명하시오." % q,
             model="정다각형은 변의 길이가 모두 같고 각의 크기가 모두 같은 다각형입니다. %s 정다각형이 아닙니다." % why_not,
             keyPoints=["변의 길이가 모두 같다", "각의 크기가 모두 같다", "%s: 한 조건만 만족" % q],
             rubric=[("변의 길이 조건을 씀", 2), ("각의 크기 조건을 씀", 2), ("%s에서 빠진 조건을 밝힘" % q, 1)]),
        dict(topic="대각선의 수 구하기", prompt="대각선의 뜻을 쓰고, %s에 그을 수 있는 대각선이 모두 몇 개인지 구하는 방법을 설명하시오." % NAME[n1],
             model="대각선은 서로 이웃하지 않는 두 꼭짓점을 이은 선분입니다. %s의 한 꼭짓점에서 그을 수 있는 대각선은 %d개이고 꼭짓점이 %d개이므로 %d×%d = %d개인데, 같은 대각선을 두 번씩 세었으므로 %d÷2 = %d개입니다."
             % (NAME[n1], n1 - 3, n1, n1 - 3, n1, (n1 - 3) * n1, (n1 - 3) * n1, diag(n1)),
             keyPoints=["이웃하지 않는 두 꼭짓점을 이은 선분", "한 꼭짓점에서 %d개" % (n1 - 3), "모두 %d개" % diag(n1)],
             rubric=[("대각선의 뜻을 바르게 씀", 2), ("한 꼭짓점에서 긋는 수와 두 번 세는 것을 설명함", 2), ("답 %d개를 구함" % diag(n1), 1)]),
        dict(topic="삼각형의 대각선", prompt="삼각형에는 대각선을 그을 수 없는 까닭을 대각선의 뜻을 이용하여 설명하시오.",
             model="대각선은 서로 이웃하지 않는 두 꼭짓점을 이은 선분입니다. 삼각형은 꼭짓점이 3개이고 세 꼭짓점이 모두 서로 이웃하므로 이웃하지 않는 꼭짓점이 없어 대각선을 그을 수 없습니다.",
             keyPoints=["대각선의 뜻", "삼각형의 세 꼭짓점은 모두 서로 이웃", "그래서 그을 수 없음"],
             rubric=[("대각선의 뜻을 바르게 씀", 2), ("세 꼭짓점이 모두 이웃함을 밝힘", 2), ("결론을 씀", 1)]),
        dict(topic="사각형의 대각선 성질", prompt="직사각형과 마름모의 대각선의 성질을 각각 한 가지씩 쓰고, 두 성질을 모두 가진 사각형의 이름을 쓰시오.",
             model="직사각형은 두 대각선의 길이가 같습니다. 마름모는 두 대각선이 서로 수직으로 만납니다. 두 성질을 모두 가진 사각형은 정사각형입니다.",
             keyPoints=["직사각형: 두 대각선의 길이가 같다", "마름모: 두 대각선이 수직으로 만난다", "정사각형"],
             rubric=[("직사각형의 대각선 성질을 씀", 2), ("마름모의 대각선 성질을 씀", 2), ("정사각형이라고 씀", 1)]),
        dict(topic="정다각형의 한 변 구하기", prompt="둘레가 %d cm인 %s의 한 변의 길이를 구하는 과정을 쓰고 답을 구하시오." % (n2 * a2, REG[n2]),
             model="%s은 변이 %d개이고 길이가 모두 같습니다. 그래서 한 변의 길이는 둘레를 변의 수로 나눈 %d÷%d = %d(cm)입니다." % (REG[n2], n2, n2 * a2, n2, a2),
             keyPoints=["변이 %d개이고 길이가 모두 같다" % n2, "%d÷%d" % (n2 * a2, n2), "%d cm" % a2],
             rubric=[("정다각형은 변의 길이가 모두 같음을 이용함", 2), ("나눗셈식을 바르게 세움", 2), ("답 %d cm를 구함" % a2, 1)]),
        dict(topic="삼각형으로 나누기", prompt="%s의 한 꼭짓점에서 대각선을 모두 그으면 삼각형 몇 개로 나누어지는지 쓰고, 그 까닭을 설명하시오." % NAME[n3],
             model="%s의 한 꼭짓점에서 그을 수 있는 대각선은 자기 자신과 이웃한 두 꼭짓점을 뺀 %d개입니다. 대각선 %d개를 그으면 삼각형이 %d개 생깁니다." % (NAME[n3], n3 - 3, n3 - 3, n3 - 2),
             keyPoints=["한 꼭짓점에서 대각선 %d개" % (n3 - 3), "삼각형 %d개" % (n3 - 2)],
             rubric=[("한 꼭짓점에서 그을 수 있는 대각선의 수를 구함", 2), ("그 까닭(자신과 이웃한 꼭짓점 제외)을 설명함", 2), ("삼각형 %d개라고 답함" % (n3 - 2), 1)]),
    ]
    r.shuffle(pool)
    out = []
    for e in pool[:3]:
        assert sum(p for _, p in e["rubric"]) == 5
        out.append(dict(type="essay", topic=e["topic"], points=5.0, prompt=e["prompt"], model=e["model"], keyPoints=e["keyPoints"],
                        rubric=[{"text": t, "points": float(p)} for t, p in e["rubric"]], lines=4))
    return out


# ---------------------------------------------------------------- ③ 활용
def poly_svg(n):
    """정n각형 그림 (답 없이 모양만)."""
    cx, cy, rad = 60, 56, 46
    pts = []
    for k in range(n):
        ang = -math.pi / 2 + 2 * math.pi * k / n
        pts.append("%.1f,%.1f" % (cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 112" width="34mm" height="32mm" role="img" aria-label="다각형 그림">'
            '<polygon points="%s" fill="#eef7f6" stroke="#15595a" stroke-width="2" stroke-linejoin="round"/></svg>' % " ".join(pts))


def mc(r, topic, prompt, right, wrongs, why):
    ch = [right] + r.sample(wrongs, 4)
    r.shuffle(ch)
    return dict(type="mc", topic=topic, prompt=prompt, choices=ch, answer=str(ch.index(right) + 1), why=why)


def app_items(r):
    normal, hard = [], []
    n = r.choice([5, 6, 7, 8])
    normal.append(dict(type="app", topic="다각형의 이름", prompt="그림과 같은 다각형의 이름을 쓰시오. (변의 길이와 각의 크기가 모두 같습니다.)",
                       figure=poly_svg(n), answer=REG[n], accept=[NAME[n]], why="변이 %d개이고 변의 길이·각의 크기가 모두 같다." % n))
    n, a = r.choice([5, 6, 7, 8, 9]), r.choice([4, 6, 7, 8, 9, 12, 13, 15])
    normal.append(dict(type="app", topic="정다각형의 둘레", prompt="한 변의 길이가 %d cm인 %s의 둘레는 몇 cm입니까?" % (a, REG[n]),
                       answer=str(n * a), unit="cm", why="%d×%d = %d(cm)." % (a, n, n * a)))
    n, a = r.choice([5, 6, 8, 9]), r.choice([6, 7, 8, 9, 11, 12, 14])
    normal.append(dict(type="app", topic="정다각형의 한 변", prompt="길이가 %d cm인 끈을 남김없이 사용하여 %s을 한 개 만들었습니다. 이 %s의 한 변의 길이는 몇 cm입니까?" % (n * a, REG[n], REG[n]),
                       answer=str(a), unit="cm", why="%d÷%d = %d(cm)." % (n * a, n, a)))
    n = r.choice([5, 6, 7, 8, 9])
    normal.append(dict(type="app", topic="대각선의 수", prompt="%s에 그을 수 있는 대각선은 모두 몇 개입니까?" % NAME[n],
                       answer=str(diag(n)), unit="개", why="%d×%d÷2 = %d(개)." % (n, n - 3, diag(n))))
    n = r.choice([6, 7, 8, 9, 10])
    normal.append(dict(type="app", topic="변과 꼭짓점의 수", prompt="%s의 변의 수와 꼭짓점의 수의 합은 몇 개입니까?" % NAME[n],
                       answer=str(2 * n), unit="개", why="변 %d개 + 꼭짓점 %d개 = %d개." % (n, n, 2 * n)))
    d = r.choice([9, 10, 12, 13, 15, 17, 18, 25])
    normal.append(dict(type="app", topic="직사각형의 대각선", prompt="직사각형에서 한 대각선의 길이가 %d cm입니다. 이 직사각형의 두 대각선의 길이의 합은 몇 cm입니까?" % d,
                       answer=str(2 * d), unit="cm", why="직사각형은 두 대각선의 길이가 같으므로 %d×2 = %d(cm)." % (d, 2 * d)))
    a = r.choice([3, 4, 5, 6, 7, 8, 9])
    normal.append(dict(type="app", topic="모양 만들기", prompt="한 변의 길이가 %d cm인 정삼각형 6개를 변끼리 이어 붙여 정육각형을 한 개 만들었습니다. 이 정육각형의 둘레는 몇 cm입니까?" % a,
                       answer=str(6 * a), unit="cm", why="정육각형의 한 변은 %d cm이므로 %d×6 = %d(cm)." % (a, a, 6 * a)))
    k = r.choice([2, 3, 4, 5, 6])
    normal.append(dict(type="app", topic="한 꼭짓점의 대각선", prompt="한 꼭짓점에서 그을 수 있는 대각선이 %d개인 다각형의 변은 몇 개입니까?" % k,
                       answer=str(k + 3), unit="개", why="한 꼭짓점에서 (변의 수-3)개를 그을 수 있으므로 %d+3 = %d(개)." % (k, k + 3)))
    normal.append(r.choice([
        mc(r, "다각형 찾기", "다음 중 다각형이 아닌 것은 어느 것입니까?", "원",
           ["삼각형", "사다리꼴", "오각형", "정팔각형", "마름모", "육각형", "직사각형"], "원은 굽은 선으로 둘러싸여 있다."),
        mc(r, "대각선의 성질", "다음 중 두 대각선의 길이가 항상 같은 사각형은 어느 것입니까?", "직사각형",
           ["마름모", "평행사변형", "사다리꼴", "네 변의 길이가 모두 다른 사각형", "한 각만 직각인 사각형"], "직사각형과 정사각형은 두 대각선의 길이가 같다."),
        mc(r, "대각선의 성질", "다음 중 두 대각선이 항상 수직으로 만나는 사각형은 어느 것입니까?", "마름모",
           ["직사각형", "평행사변형", "사다리꼴", "네 변의 길이가 모두 다른 사각형", "한 각만 직각인 사각형"], "마름모와 정사각형은 두 대각선이 수직으로 만난다."),
        mc(r, "정다각형 찾기", "다음 중 정다각형인 것은 어느 것입니까?", "정사각형",
           ["마름모", "직사각형", "평행사변형", "사다리꼴", "직각삼각형", "이등변삼각형"], "변의 길이와 각의 크기가 모두 같아야 한다."),
    ]))
    normal.append(r.choice([
        mc(r, "대각선이 없는 도형", "다음 중 대각선을 그을 수 없는 도형은 어느 것입니까?", "삼각형",
           ["사각형", "오각형", "육각형", "칠각형", "팔각형"], "삼각형은 세 꼭짓점이 모두 서로 이웃한다."),
        mc(r, "대각선의 수 비교", "다음 중 대각선의 수가 가장 많은 다각형은 어느 것입니까?", "팔각형",
           ["사각형", "오각형", "육각형", "칠각형", "삼각형"], "변이 많을수록 대각선이 많다. 팔각형은 20개."),
    ]))

    n, a = r.choice([5, 6, 8]), r.choice([6, 7, 8, 9, 12])
    rest = r.choice([3, 4, 5, 7, 9, 11])
    hard.append(dict(type="app", topic="철사로 정다각형 만들기", prompt="길이가 %d cm인 철사로 한 변의 길이가 %d cm인 %s을 한 개 만들었습니다. 남은 철사는 몇 cm입니까?" % (n * a + rest, a, REG[n]),
                     answer=str(rest), unit="cm", why="%d-%d×%d = %d(cm)." % (n * a + rest, a, n, rest)))
    n1, n2 = r.choice([(6, 5), (7, 5), (8, 6), (7, 6), (8, 5), (9, 7), (6, 4), (8, 7)])
    hard.append(dict(type="app", topic="대각선 수의 차", prompt="%s과 %s에 각각 그을 수 있는 대각선 수의 차는 몇 개입니까?" % (NAME[n1], NAME[n2]),
                     answer=str(diag(n1) - diag(n2)), unit="개", why="%s %d개, %s %d개 → 차 %d개." % (NAME[n1], diag(n1), NAME[n2], diag(n2), diag(n1) - diag(n2))))
    n = r.choice([5, 6, 8])
    if r.random() < .5:
        hard.append(dict(type="app", topic="정다각형의 각의 합", prompt="%s은 한 꼭짓점에서 대각선을 모두 그으면 삼각형 %d개로 나누어집니다. %s의 모든 각의 크기의 합은 몇 도입니까?" % (REG[n], n - 2, REG[n]),
                         answer=str(180 * (n - 2)), unit="도", why="180×%d = %d(도)." % (n - 2, 180 * (n - 2))))
    else:
        hard.append(dict(type="app", topic="정다각형의 한 각", prompt="%s의 모든 각의 크기의 합은 %d도입니다. %s의 한 각의 크기는 몇 도입니까?" % (REG[n], 180 * (n - 2), REG[n]),
                         answer=str(180 * (n - 2) // n), unit="도", why="%d÷%d = %d(도)." % (180 * (n - 2), n, 180 * (n - 2) // n)))
    m, k, a = r.choice([(3, 6, 8), (3, 6, 12), (3, 6, 10), (4, 8, 6), (4, 8, 10), (6, 3, 7), (6, 4, 6), (5, 10, 8), (8, 4, 9), (6, 9, 6), (3, 9, 12), (4, 6, 9)])
    assert (m * a) % k == 0
    hard.append(dict(type="app", topic="둘레가 같은 정다각형", prompt="한 변의 길이가 %d cm인 %s과 둘레가 같은 %s이 있습니다. 이 %s의 한 변의 길이는 몇 cm입니까?" % (a, REG[m], REG[k], REG[k]),
                     answer=str(m * a // k), unit="cm", why="둘레 %d×%d = %d(cm), %d÷%d = %d(cm)." % (a, m, m * a, m * a, k, m * a // k)))
    n = r.choice([4, 5, 6, 7, 8])
    hard.append(dict(type="app", topic="대각선의 수로 이름 찾기", prompt="그을 수 있는 대각선이 모두 %d개인 다각형의 이름을 쓰시오." % diag(n),
                     answer=NAME[n], why="%s: %d×%d÷2 = %d(개)." % (NAME[n], n, n - 3, diag(n))))
    n, a = r.choice([5, 6, 8]), r.choice([4, 5, 6, 7, 9])
    hard.append(dict(type="app", topic="붙여 만든 도형의 둘레", prompt="한 변의 길이가 %d cm인 %s 2개를 한 변끼리 꼭 맞게 이어 붙였습니다. 이어 붙여 만든 도형의 둘레는 몇 cm입니까?" % (a, REG[n]),
                     answer=str((2 * n - 2) * a), unit="cm", why="맞닿은 변 2개가 빠지므로 (%d×2-2)×%d = %d(cm)." % (n, a, (2 * n - 2) * a)))
    r.shuffle(normal); r.shuffle(hard)
    nm, hd = normal[:7], hard[:3]
    order = [nm[0], nm[1], hd[0], nm[2], nm[3], nm[4], hd[1], nm[5], nm[6], hd[2]]
    for it in order:
        it["points"] = 4.0 if it in hd else 3.0
        it["src"] = "교과서·학교 시험"
    assert sum(it["points"] for it in order) == 33
    return order


def fields(it, no, keys):
    o = {"no": no}
    for k in keys:
        if k in it and it[k] not in (None, [], ""): o[k] = it[k]
    return o


def build(ver):
    r = random.Random(20261208 + ver * 7919)
    bl, es, ap = blanks(r), essays(r), app_items(r)
    A = [dict(no=i + 1, type="blank", topic=t, points=1.0, prompt=p, answer=a, **({"accept": acc} if acc else {}), why=w) for i, (t, p, a, acc, w) in enumerate(bl)]
    B = [dict(no=i + 1, **e) for i, e in enumerate(es)]
    common = dict(unit=UNIT, version=ver, grade=GRADE, tag=TAG, title=TITLE)
    concept = dict(code="%s-01-v%02d" % (UNIT, ver), stage="concept", label="%s %s ① 개념 · 제 %02d회" % (TAG, TITLE, ver), points=26.0, **common,
                   pages=[{"label": "1쪽 · 개념 빈칸 11문항", "parts": [{"id": "A", "name": "개념 빈칸", "kind": "blank", "items": A}]},
                          {"label": "2쪽 · 백지·서술형·논술", "parts": [{"id": "B", "name": "백지·서술형·논술", "kind": "essay", "items": B}]}])
    keys = ["type", "topic", "points", "src", "prompt", "figure", "choices", "answer", "unit", "accept", "why"]
    P = [fields(it, i + 1, keys) for i, it in enumerate(ap)]
    app = dict(code="%s-03-v%02d" % (UNIT, ver), stage="app", label="%s %s ③ 학교·모의고사 · 제 %02d회" % (TAG, TITLE, ver), points=33.0, minutes=25, **common,
               pages=[{"label": "1쪽 · ③ 활용 1–5번", "parts": [{"id": "A", "name": "활용", "kind": "app", "items": P[:5]}]},
                      {"label": "2쪽 · ③ 활용 6–10번", "parts": [{"id": "A", "name": "활용", "kind": "app", "items": P[5:]}]}])
    return concept, app


def strip(o):
    return json.loads(json.dumps(o), object_hook=lambda d: {k: v for k, v in d.items() if k not in HIDE})


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    keys = []
    for v in range(1, 21):
        keys.extend(build(v))
    # 검수: 번호·배점·정답 누락, 회차끼리 같은 시험지가 없는지
    seen = set()
    for k in keys:
        its = [it for p in k["pages"] for pt in p["parts"] for it in pt["items"]]
        assert abs(sum(it["points"] for it in its) - k["points"]) < 1e-9, k["code"]
        for it in its:
            assert it.get("prompt"), k["code"]
            assert it["type"] == "essay" or str(it.get("answer", "")) != "", (k["code"], it)
            if it["type"] == "blank": assert it["prompt"].count("( )") == 1, it["prompt"]
            if it["type"] == "mc": assert len(set(it["choices"])) == 5 and 1 <= int(it["answer"]) <= 5
        prompts = [it["prompt"] for it in its]
        assert len(set(prompts)) == len(prompts), ("같은 문항이 한 시험지에 두 번", k["code"])
        sig = json.dumps(prompts, ensure_ascii=False)
        assert sig not in seen, ("회차가 겹침", k["code"]); seen.add(sig)
    sheets = [strip(k) for k in keys]
    assert not any(h in json.dumps(sheets) for h in ['"answer"', '"why"', '"model"', '"rubric"'])
    json.dump(keys, open(os.path.join(out, "polygon-keys.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(sheets, open(os.path.join(out, "polygon-sheets.json"), "w", encoding="utf-8"), ensure_ascii=False)
    # 사이트 기본 정답표(회차를 고르지 않았을 때)용 — 1회 내용을 기존 단원과 같은 모양으로
    c, a = copy.deepcopy(keys[0]), copy.deepcopy(keys[1])
    for p in a["pages"]:
        p["label"] = p["label"].replace("③", "②")
        for pt in p["parts"]:
            for it in pt["items"]: it.pop("src", None)
    base = {"code": UNIT, "grade": GRADE, "gradeLabel": "초4", "unitNo": UNIT_NO, "tag": TAG, "title": TITLE, "stage": 2, "noCalc": True, "subtitle": "",
            "notes": ["개념: 빈칸 11문항 × 1점 + 논술 3문항 × 5점 = 26점. 통과 기준(안) 21점(80%).",
                      "논술은 요소별 부분점수. 값은 맞고 까닭이 없으면 절반까지만 준다.",
                      "활용·추론: 10문항, 배점 합 33점(문항당 3~4점). 답 상자와 답안 줄을 함께 본다.",
                      "정다각형은 변의 길이와 각의 크기, 두 조건을 모두 쓰게 한다.",
                      "대각선의 수는 한 꼭짓점에서 긋는 수 × 꼭짓점 수 ÷ 2 로 설명하게 한다."],
            "stages": {"concept": {"code": UNIT + "-01", "label": "① 개념", "points": 26.0, "pages": c["pages"]},
                       "app": {"code": UNIT + "-02", "label": "② 활용", "minutes": 25, "points": 33.0, "pages": a["pages"]}}}
    json.dump(base, open(os.path.join(out, "polygon-base.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("회차 시험지", len(keys), "개 · 문항", sum(len(pt["items"]) for k in keys for p in k["pages"] for pt in p["parts"]))


if __name__ == "__main__":
    main()
