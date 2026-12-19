#!/usr/bin/env python3
"""초6-09 「원의 넓이」(e56-carea) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 새 단원).
범위(2022 개정 초6-2): 원주·원주율의 뜻, 원주와 지름, 원의 넓이 어림하기, 원을 잘라 붙여 넓이 공식 만들기, 원의 넓이, 원의 일부·고리 모양의 넓이.
모든 수치 정답은 Fraction 으로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F
from e56_util import dec
from e_circle import PI, PI3

META = dict(unit="e56-carea", tag="초6-09", title="원의 넓이", grade="초6")
P = " (원주율 3.14)"


def acc(v, u):
    """단위를 붙여 써도 인정: cm, cm^2, cm² (붙여 쓰기·띄어 쓰기 모두). 숫자만 쓴 답은 answer 로 인정된다"""
    us = [u] + ([u.replace("^2", "²")] if "^2" in u else [])
    return [dec(v) + x for x in us] + [dec(v) + " " + x for x in us]


DEF = [("원의 둘레를 ( )(이)라고 합니다.", "원주", []),
       ("원의 지름에 대한 원주의 비율을 ( )(이)라고 합니다.", "원주율", []),
       ("원주율은 3.1415926…과 같이 끝없이 이어지므로 필요에 따라 3, 3.1, ( ) 등으로 어림하여 씁니다.", "3.14", []),
       ("원의 크기가 달라져도 원주율은 ( ).", "같다", ["일정하다", "변하지 않는다", "같습니다", "일정합니다"]),
       ("(원주) = (지름) × ( )", "원주율", ["3.14"]),
       ("(지름) = (원주) ÷ ( )", "원주율", ["3.14"]),
       ("(원주율) = (원주) ÷ ( )", "지름", []),
       ("(원의 넓이) = (반지름) × (반지름) × ( )", "원주율", ["3.14"])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="원주와 원주율의 뜻")


def b2(r):
    d = r.randint(3, 40)
    return dict(prompt="지름이 %d cm인 원의 원주는 ( ) cm입니다.%s" % (d, P), answer=dec(d * PI), accept=acc(d * PI, "cm"), topic="원주(지름)", why="%d × 3.14" % d)


def b3(r):
    n = r.randint(2, 25)
    return dict(prompt="반지름이 %d cm인 원의 원주는 ( ) cm입니다.%s" % (n, P), answer=dec(2 * n * PI), accept=acc(2 * n * PI, "cm"), topic="원주(반지름)", why="%d × 2 × 3.14" % n)


def b4(r):
    d = r.randint(3, 40)
    return dict(prompt="원주가 %s cm인 원의 지름은 ( ) cm입니다.%s" % (dec(d * PI), P), answer=str(d), accept=["%dcm" % d, "%d cm" % d], topic="원주로 지름 구하기",
                why="%s ÷ 3.14 = %d" % (dec(d * PI), d))


def b5(r):
    d = r.randint(2, 30)
    c = d * PI
    return dict(prompt="지름이 %d cm, 원주가 %s cm인 원에서 (원주) ÷ (지름)은 ( )입니다." % (d, dec(c)), answer="3.14", topic="원주율 구하기", why="%s ÷ %d = 3.14" % (dec(c), d))


def b6(r):
    n = r.randint(2, 20)
    return dict(prompt="반지름이 %d cm인 원의 넓이는 ( ) cm^2입니다.%s" % (n, P), answer=dec(n * n * PI), accept=acc(n * n * PI, "cm^2"), topic="원의 넓이(반지름)",
                why="%d × %d × 3.14" % (n, n))


def b7(r):
    n = r.randint(2, 20)
    return dict(prompt="지름이 %d cm인 원의 넓이는 ( ) cm^2입니다.%s" % (2 * n, P), answer=dec(n * n * PI), accept=acc(n * n * PI, "cm^2"), topic="원의 넓이(지름)",
                why="반지름 %d → %d × %d × 3.14" % (n, n, n))


def b8(r):
    n = r.randint(2, 20)
    side = r.choice(["가로", "세로"])
    ans = n * PI if side == "가로" else F(n)
    return dict(prompt="반지름이 %d cm인 원을 한없이 잘게 잘라 이어 붙여 직사각형 모양을 만들면, 직사각형의 %s는 ( ) cm입니다.%s" % (n, side, P if side == "가로" else ""), answer=dec(ans),
                accept=acc(ans, "cm"), topic="원을 잘라 붙여 넓이 구하기", why="가로 = (원주) × [[1/2]] = %s, 세로 = 반지름 = %d" % (dec(n * PI), n))


def b9(r):
    n = r.randint(2, 15)
    inner = r.choice([True, False])
    ans = 2 * n * n if inner else 4 * n * n
    return dict(prompt="반지름이 %d cm인 원의 넓이는 원 %s의 정사각형 넓이 ( ) cm^2보다 %s." % (n, "안" if inner else "밖", "큽니다" if inner else "작습니다"), answer=str(ans),
                accept=acc(ans, "cm^2"), topic="원의 넓이 어림하기",
                why=("원 안 정사각형: 대각선 %d → %d × %d ÷ 2" % (2 * n, 2 * n, 2 * n)) if inner else ("원 밖 정사각형: 한 변 %d → %d × %d" % (2 * n, 2 * n, 2 * n)))


def b10(r):
    k = r.choice([2, 3, 4, 5])
    kind = r.choice(["반지름", "지름"])
    want = r.choice(["원주", "넓이"])
    ans = k if want == "원주" else k * k
    return dict(prompt="원의 %s %d배가 되면 원의 %s ( )배가 됩니다." % (kind + ("이" if kind == "반지름" else "이"), k, want + ("는" if want == "원주" else "는")), answer=str(ans), accept=["%d배" % ans],
                topic="원의 크기와 원주·넓이", why="원주는 %d배, 넓이는 %d × %d = %d배" % (k, k, k, k * k))


def b11(r):
    n = r.randint(2, 20)
    return dict(prompt="반지름이 %d cm인 원의 넓이는 ( ) cm^2입니다. (원주율 3)" % n, answer=str(3 * n * n), accept=acc(3 * n * n, "cm^2"), topic="원의 넓이(원주율 3)", why="%d × %d × 3" % (n, n))


def b12(r):
    n = r.randint(2, 20)
    ans = n * n * PI / 2
    return dict(prompt="반지름이 %d cm인 반원의 넓이는 ( ) cm^2입니다.%s" % (n, P), answer=dec(ans), accept=acc(ans, "cm^2"), topic="반원의 넓이", why="%d × %d × 3.14 ÷ 2" % (n, n))


def b13(r):
    while True:
        a, b = r.randint(3, 15), r.randint(1, 12)
        if b < a:
            break
    ans = (a * a - b * b) * PI
    return dict(prompt="반지름이 %d cm인 원에서 중심이 같고 반지름이 %d cm인 원을 뺀 고리 모양의 넓이는 ( ) cm^2입니다.%s" % (a, b, P), answer=dec(ans), accept=acc(ans, "cm^2"),
                topic="고리 모양의 넓이", why="%d × %d × 3.14 − %d × %d × 3.14" % (a, a, b, b))


def b14(r):
    n = r.randint(2, 20)
    return dict(prompt="넓이가 %s cm^2인 원의 반지름은 ( ) cm입니다.%s" % (dec(n * n * PI), P), answer=str(n), accept=["%dcm" % n, "%d cm" % n], topic="넓이로 반지름 구하기",
                why="%s ÷ 3.14 = %d = %d × %d" % (dec(n * n * PI), n * n, n, n))


def b15(r):
    d = r.choice([30, 40, 50, 60, 70, 80, 100]); k = r.randint(2, 10)
    ans = d * PI * k
    return dict(prompt="지름이 %d cm인 굴렁쇠를 %d바퀴 굴렸을 때 굴렁쇠가 굴러간 거리는 ( ) cm입니다.%s" % (d, k, P), answer=dec(ans), accept=acc(ans, "cm"), topic="원주의 활용",
                why="%d × 3.14 × %d" % (d, k))


# ---------------------------------------------------------------- 서술형 (5점)
def e1(r):
    n = r.randint(3, 12)
    w = n * PI
    return dict(prompt="반지름이 %d cm인 원을 한없이 잘게 잘라 이어 붙이면 직사각형에 가까워집니다. 이 직사각형의 가로와 세로를 이용하여 원의 넓이를 구하는 방법을 설명하고, 넓이를 구하시오.%s" % (n, P),
                model="직사각형의 가로는 원주의 [[1/2]]이므로 %d × 2 × 3.14 ÷ 2 = %s (cm), 세로는 반지름 %d cm이다. 넓이 = 가로 × 세로 = %s × %d = %s (cm^2). 즉 (원의 넓이) = (반지름) × (반지름) × (원주율)." % (
                    n, dec(w), n, dec(w), n, dec(w * n)),
                keyPoints=["가로 = 원주의 1/2 = %s cm" % dec(w), "세로 = 반지름 %d cm" % n, "넓이 %s cm^2" % dec(w * n)],
                rubric=[{"text": "가로가 원주의 [[1/2]](%s cm)임을 설명" % dec(w), "points": 2}, {"text": "세로가 반지름(%d cm)임을 설명" % n, "points": 1}, {"text": "넓이 %s cm^2" % dec(w * n), "points": 2}])


def e2(r):
    d1, d2 = sorted(r.sample(range(3, 30), 2))
    return dict(prompt="지름이 %d cm인 원의 원주는 %s cm이고, 지름이 %d cm인 원의 원주는 %s cm입니다. 두 원에서 각각 (원주) ÷ (지름)을 구하고, 이것으로 알 수 있는 점을 쓰시오." % (d1, dec(d1 * PI), d2, dec(d2 * PI)),
                model="%s ÷ %d = 3.14, %s ÷ %d = 3.14. 원의 크기와 관계없이 (원주) ÷ (지름)의 값, 곧 원주율은 약 3.14로 일정하다." % (dec(d1 * PI), d1, dec(d2 * PI), d2),
                keyPoints=["두 값 모두 3.14", "원주율은 원의 크기와 관계없이 일정"],
                rubric=[{"text": "두 원의 (원주) ÷ (지름)을 각각 3.14로 구함", "points": 2}, {"text": "원주율은 원의 크기와 관계없이 일정하다는 점", "points": 3}])


def e3(r):
    n = r.randint(3, 12)
    a, b = 2 * n * n, 4 * n * n
    return dict(prompt="반지름이 %d cm인 원의 넓이를 원 안의 정사각형과 원 밖의 정사각형을 이용하여 어림하는 방법을 설명하시오." % n,
                model="원 안의 정사각형은 대각선이 지름 %d cm인 마름모 모양이므로 넓이는 %d × %d ÷ 2 = %d (cm^2), 원 밖의 정사각형은 한 변이 %d cm이므로 %d × %d = %d (cm^2). "
                      "따라서 원의 넓이는 %d cm^2보다 크고 %d cm^2보다 작다." % (2 * n, 2 * n, 2 * n, a, 2 * n, 2 * n, 2 * n, b, a, b),
                keyPoints=["원 안 정사각형 %d cm^2" % a, "원 밖 정사각형 %d cm^2" % b, "%d < 원의 넓이 < %d" % (a, b)],
                rubric=[{"text": "원 안의 정사각형 넓이 %d cm^2" % a, "points": 2}, {"text": "원 밖의 정사각형 넓이 %d cm^2" % b, "points": 2},
                        {"text": "원의 넓이가 그 사이(%d cm^2보다 크고 %d cm^2보다 작음)라고 씀" % (a, b), "points": 1}])


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
