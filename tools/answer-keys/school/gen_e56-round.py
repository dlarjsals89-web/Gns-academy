#!/usr/bin/env python3
"""초6-07 원기둥·원뿔·구 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5). 원주율은 3.14."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

META = dict(unit="e56-round", tag="초6-07", title="원기둥·원뿔·구", grade="초6")
PI = F(314, 100)
PIT = "(원주율: 3.14)"
TRIP = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (15, 20, 25)]


def cone_svg(rr, h, l, show):
    """밑면 반지름 rr, 높이 h, 모선 l 원뿔(길이 비율 그대로) — show: 보이는 길이 라벨 목록.
    글자가 선과 겹치지 않게 높이는 오른쪽 바깥 치수선, 반지름은 밑면 아래 치수선에 적는다."""
    s = min(130.0 / (2 * rr), 96.0 / h)
    R, H = rr * s, h * s
    cx, base = 46 + R, 10 + H
    ry = max(5, min(R * 0.26, 14))
    thin = lambda x1, y1, x2, y2: '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.6"/>' % (x1, y1, x2, y2)
    # 밑면: 뒤쪽 반은 점선, 앞쪽 반은 실선
    body = '<path d="M%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f" fill="none" stroke="#000" stroke-dasharray="3,2"/>' % (cx - R, base, R, ry, cx + R, base)
    body += '<path d="M%.1f %.1f A%.1f %.1f 0 0 0 %.1f %.1f" fill="none" stroke="#000"/>' % (cx - R, base, R, ry, cx + R, base)
    body += ln(cx - R, base, cx, base - H) + ln(cx + R, base, cx, base - H)
    body += ln(cx, base - H, cx, base, dash=True) + ln(cx, base, cx + R, base, dash=True)
    wid = cx + R + 10
    if "h" in show:
        x = cx + R + 12
        body += thin(x, base - H, x, base) + thin(x - 3, base - H, x + 3, base - H) + thin(x - 3, base, x + 3, base)
        body += txt(x + 5, base - H / 2 + 4, "%d cm" % h, "start")
        wid = x + 44
    hgt = base + ry + 6
    if "r" in show:
        y = base + ry + 7
        body += thin(cx, y, cx + R, y) + thin(cx, y - 3, cx, y + 3) + thin(cx + R, y - 3, cx + R, y + 3)
        body += txt(cx + R / 2, y + 13, "%d cm" % rr)
        hgt = y + 18
    if "l" in show:
        body += txt(cx - R / 2 - 6, base - H / 2, "%d cm" % l, "end")
    return svg(int(wid), int(hgt), body)


def q1(r):
    T = ["원기둥의 두 밑면은 서로 평행하고 합동입니다.", "원기둥의 옆면은 굽은 면입니다.", "원기둥의 밑면은 원입니다.", "원기둥에는 꼭짓점이 없습니다.",
         "원기둥의 두 밑면 사이의 거리가 높이입니다.", "원기둥의 전개도에서 옆면은 직사각형입니다."]
    Fs = ["원기둥의 밑면은 1개입니다.", "원기둥의 옆면은 평평한 면입니다.", "원기둥에는 꼭짓점이 2개 있습니다.", "원기둥의 두 밑면은 서로 수직입니다.",
          "원기둥의 전개도에서 옆면은 삼각형입니다."]
    bad = r.choice(Fs)
    ch, k = smc(r, bad, r.sample(T, 4))
    return dict(type="mc", prompt="원기둥에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=k, why="옳지 않은 것: " + bad, topic="원기둥의 성질", level="하")


def q2(r):
    a, b, c = r.choice(TRIP)
    rr, h = (a, b) if r.random() < .5 else (b, a)
    if 2 * rr > 3 * h or h > 3 * 2 * rr:
        rr, h = min(a, b), max(a, b)
    ask = r.choice(["모선의 길이", "높이", "밑면의 지름"])
    ans = {"모선의 길이": c, "높이": h, "밑면의 지름": 2 * rr}[ask]
    ch, k = mc(r, ans, [c, h, rr, 2 * rr, 2 * c, c + rr], lo=0)
    return dict(type="mc", prompt="다음 원뿔에서 %s 몇 cm입니까?" % jo(ask, "은", "는"), figure=cone_svg(rr, h, c, "hrl"), choices=ch, answer=k,
                why="원뿔의 꼭짓점과 밑면의 원 위의 한 점을 이은 선분이 모선(%d cm), 꼭짓점에서 밑면에 수직인 선분이 높이(%d cm), 밑면의 반지름 %d cm" % (c, h, rr),
                topic="원뿔의 모선·높이·반지름", level="하")


def q3(r):
    rr = r.randint(2, 15)
    kind = r.choice(["넓이", "둘레"])
    if kind == "넓이":
        ans = rr * rr * PI; wrong = [2 * rr * PI, rr * PI, 4 * rr * rr * PI, rr * rr * 3, (2 * rr) ** 2 * PI]
        why = "가장 큰 단면은 반지름 %d cm인 원: %d × %d × 3.14 = %s (cm^2)" % (rr, rr, rr, dec(ans))
        unit = "cm^2"
    else:
        ans = 2 * rr * PI; wrong = [rr * PI, rr * rr * PI, 4 * rr * PI, 2 * rr * 3, ans + 1]
        why = "가장 큰 단면은 반지름 %d cm인 원: %d × 3.14 = %s (cm)" % (rr, 2 * rr, dec(ans))
        unit = "cm"
    ch, k = mc(r, ans, wrong, fmt=dec, lo=0)
    return dict(type="mc", prompt="반지름이 %d cm인 구를 평면으로 잘랐을 때 생기는 단면 중 가장 큰 원의 %s 몇 %s입니까? %s" % (rr, jo(kind, "은", "는"), unit, PIT),
                choices=ch, answer=k, why=why, topic="구의 단면", level="하")


def q4(r):
    kind = r.choice(["직사각형", "직각삼각형"])
    if kind == "직사각형":
        a, b = r.sample(range(2, 15), 2)
        ask = r.choice(["밑면의 지름", "높이"])
        ans = 2 * a if ask == "밑면의 지름" else b
        prompt = "가로 %d cm, 세로 %d cm인 직사각형의 세로를 기준으로 한 바퀴 돌려 만든 입체도형의 %s 몇 cm입니까?" % (a, b, jo(ask, "은", "는"))
        wrong = [a, b, 2 * b, 2 * a, a + b]
        why = "원기둥이 되고, 밑면의 반지름은 가로 %d cm, 높이는 세로 %d cm. %s %d cm" % (a, b, ask, ans)
    else:
        a, b, c = r.choice(TRIP)
        ask = r.choice(["밑면의 지름", "높이", "모선의 길이"])
        ans = {"밑면의 지름": 2 * b, "높이": a, "모선의 길이": c}[ask]
        prompt = "세 변의 길이가 %d cm, %d cm, %d cm인 직각삼각형에서 길이가 %d cm인 변을 기준으로 한 바퀴 돌려 원뿔을 만들었습니다. 이 원뿔의 %s 몇 cm입니까?" % (a, b, c, a, jo(ask, "은", "는"))
        wrong = [a, b, c, 2 * a, 2 * b, 2 * c]
        why = "높이 %d cm, 밑면의 반지름 %d cm, 모선 %d cm. %s %d cm" % (a, b, c, ask, ans)
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why, topic="돌려 만든 입체도형", level="하")


def q5(r):
    rr = r.randint(2, 15); h = r.randint(3, 20)
    ask = r.choice(["가로", "세로"])
    ans = 2 * rr * PI if ask == "가로" else F(h)
    wrong = [rr * PI, rr * rr * PI, F(h), 2 * rr * PI, F(2 * rr), 4 * rr * PI]
    ch, k = mc(r, ans, wrong, fmt=dec, lo=0)
    return dict(type="mc", prompt="밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥의 전개도를 그렸습니다. 전개도에서 옆면(직사각형)의 %s 몇 cm입니까? %s" % (rr, h, jo(ask, "은", "는"), PIT),
                choices=ch, answer=k, why="옆면의 가로는 밑면의 둘레 %d × 3.14 = %s (cm), 세로는 원기둥의 높이 %d cm" % (2 * rr, dec(2 * rr * PI), h), topic="원기둥의 전개도", level="중")


def q6(r):
    rr = r.randint(2, 12); h = r.randint(3, 20)
    ans = 2 * rr * PI * h
    ch, k = mc(r, ans, [rr * PI * h, rr * rr * PI * h, 2 * rr * PI + h, ans + 2 * rr * rr * PI, 2 * rr * h], fmt=dec, lo=0)
    return dict(type="mc", prompt="밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥의 전개도에서 옆면의 넓이는 몇 cm^2입니까? %s" % (rr, h, PIT), choices=ch, answer=k,
                why="옆면은 가로 %s cm, 세로 %d cm인 직사각형: %s × %d = %s (cm^2)" % (dec(2 * rr * PI), h, dec(2 * rr * PI), h, dec(ans)), topic="원기둥 전개도의 옆면", level="중")


BT = ["원기둥과 원뿔의 밑면은 모두 원입니다.", "구에는 꼭짓점이 없습니다.", "원뿔의 꼭짓점은 1개입니다.", "원기둥에는 꼭짓점이 없습니다.",
      "구를 어느 방향에서 보아도 모양은 원입니다.", "원뿔의 모선은 무수히 많습니다.", "원기둥의 밑면은 2개입니다.", "구의 중심에서 구의 겉면까지의 거리는 모두 같습니다."]
BF = ["원뿔의 모선은 1개뿐입니다.", "원기둥의 옆면은 평평한 면입니다.", "구에는 꼭짓점이 1개 있습니다.", "원뿔의 밑면은 2개입니다.", "원뿔의 높이는 모선의 길이보다 깁니다.",
      "원기둥을 위에서 본 모양은 직사각형입니다.", "구의 반지름은 1개뿐입니다."]


def q7(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(BT, 3), r.sample(BF, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="원기둥, 원뿔, 구에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?", box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1), why="옳은 것: " + (key or "없음"), topic="원기둥·원뿔·구의 비교", level="중")


def q8(r):
    a, b, c = r.choice(TRIP)
    axis, other = (a, b) if r.random() < .5 else (b, a)
    kind = r.choice(["둘레", "넓이"])
    if kind == "둘레":
        ans = 2 * c + 2 * other; wrong = [c + 2 * other, 2 * c + other, a + b + c, 2 * (a + b + c), ans + 2]
        why = "앞에서 본 모양은 두 변이 %d cm, 밑변이 %d cm인 이등변삼각형: %d + %d + %d = %d (cm)" % (c, 2 * other, c, c, 2 * other, ans); unit = "cm"
    else:
        ans = 2 * other * axis // 2; wrong = [other * axis // 2 if (other * axis) % 2 == 0 else ans + 1, 2 * other * axis, c * other, ans + axis]
        why = "앞에서 본 모양은 밑변 %d cm, 높이 %d cm인 삼각형: %d × %d ÷ 2 = %d (cm^2)" % (2 * other, axis, 2 * other, axis, ans); unit = "cm^2"
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="세 변의 길이가 %d cm, %d cm, %d cm인 직각삼각형에서 길이가 %d cm인 변을 기준으로 한 바퀴 돌려 원뿔을 만들었습니다. 이 원뿔을 앞에서 본 모양의 %s 몇 %s입니까?" % (a, b, c, axis, jo(kind, "은", "는"), unit),
                choices=ch, answer=k, why=why, topic="원뿔을 앞에서 본 모양", level="중")


def q9(r):
    while True:
        rr = r.randint(2, 12); h = r.randint(3, 20)
        S = 2 * rr * PI * h
        if is_fin(S, 2):
            break
    ans = rr
    assert S / (2 * PI * h) == rr
    ch, k = mc(r, ans, [2 * rr, rr + 1, rr - 1 if rr > 1 else rr + 2, h, rr * 2 + 1], lo=0)
    return dict(type="mc", prompt="원기둥의 전개도에서 옆면의 넓이가 %s cm^2이고, 원기둥의 높이가 %d cm입니다. 이 원기둥의 밑면의 반지름은 몇 cm입니까? %s" % (dec(S), h, PIT),
                choices=ch, answer=k, why="옆면의 가로(밑면의 둘레) = %s ÷ %d = %s, 지름 = %s ÷ 3.14 = %d, 반지름 %d cm" % (dec(S), h, dec(S / h), dec(S / h), 2 * rr, rr), topic="전개도로 반지름 구하기", level="상")


def q10(r):
    rr = r.randint(2, 15); n = r.randint(2, 12)
    ans = 2 * rr * PI * n
    ch, k = mc(r, ans, [rr * PI * n, 2 * rr * PI, rr * rr * PI * n, ans + 2 * rr * PI, 2 * rr * n], fmt=dec, lo=0)
    return dict(type="mc", prompt="밑면의 반지름이 %d cm인 원기둥 모양의 통을 바닥에 눕혀 똑바로 %d바퀴 굴렸습니다. 통이 굴러간 거리는 몇 cm입니까? %s" % (rr, n, PIT),
                choices=ch, answer=k, why="한 바퀴에 밑면의 둘레 %d × 3.14 = %s (cm)만큼 굴러가므로 %s × %d = %s (cm)" % (2 * rr, dec(2 * rr * PI), dec(2 * rr * PI), n, dec(ans)), topic="원기둥 굴리기", level="상")


def q11(r):
    d = r.randint(3, 20)
    P = 4 * d
    ask = r.choice(["밑면의 둘레", "옆면의 넓이"])
    if ask == "밑면의 둘레":
        ans = d * PI; wrong = [d * PI * 2, F(d * d) * PI / 4, P * PI, d * PI / 2, F(4 * d)]
        unit = "cm"
        why = "앞에서 본 모양이 정사각형이므로 지름 = 높이 = %d ÷ 4 = %d (cm). 밑면의 둘레 %d × 3.14 = %s (cm)" % (P, d, d, dec(ans))
    else:
        ans = d * PI * d; wrong = [d * PI, d * d * PI / 4, 2 * d * PI * d, F(d * d), d * d * PI / 2]
        unit = "cm^2"
        why = "지름 = 높이 = %d cm. 옆면은 가로 %s cm, 세로 %d cm: %s (cm^2)" % (d, dec(d * PI), d, dec(ans))
    ch, k = mc(r, ans, wrong, fmt=dec, lo=0)
    return dict(type="mc", prompt="원기둥을 앞에서 본 모양은 둘레가 %d cm인 정사각형입니다. 이 원기둥의 %s 몇 %s입니까? %s" % (P, jo(ask, "은", "는"), unit, PIT),
                choices=ch, answer=k, why=why, topic="원기둥을 앞에서 본 모양", level="상")


def q12(r):
    while True:
        l = r.randint(5, 20); d = r.randint(2, 2 * l - 1)
        P = 2 * l + d
        if d < 2 * l and d != l:
            break
    ans = d * PI
    ch, k = mc(r, ans, [F(P) * PI, F(P - l) * PI, d * PI / 2, d * d * PI / 4, F(2 * d) * PI], fmt=dec, lo=0)
    return dict(type="mc", prompt="모선의 길이가 %d cm인 원뿔을 앞에서 본 모양은 둘레가 %d cm인 이등변삼각형입니다. 이 원뿔의 밑면의 둘레는 몇 cm입니까? %s" % (l, P, PIT),
                choices=ch, answer=k, why="앞에서 본 이등변삼각형의 밑변이 밑면의 지름: %d − %d × 2 = %d (cm). 둘레 %d × 3.14 = %s (cm)" % (P, l, d, d, dec(ans)), topic="원뿔을 앞에서 본 모양", level="상")


def s13(r):
    rr = r.randint(2, 15); h = r.randint(3, 25)
    ans = 2 * (2 * rr * PI + h)
    return dict(type="short", prompt="밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥의 전개도에서 옆면의 둘레는 몇 cm인지 구하시오. %s" % (rr, h, PIT),
                answer=dec(ans), accept=[dec(ans) + " cm", dec(ans) + "cm"], unit="cm", why="옆면의 가로 %s cm, 세로 %d cm: (%s + %d) × 2 = %s (cm)" % (dec(2 * rr * PI), h, dec(2 * rr * PI), h, dec(ans)),
                topic="원기둥 전개도의 옆면", level="중")


def s14(r):
    rr = r.randint(2, 12); h = r.randint(3, 20)
    C = 2 * rr * PI; S = C * h
    prompt = "원기둥의 전개도에서 옆면의 가로는 %s cm이고, 옆면의 넓이는 %s cm^2입니다. 이 원기둥의 밑면의 반지름과 높이를 각각 구하시오. %s" % (dec(C), dec(S), PIT)
    model = "옆면의 가로는 밑면의 둘레이므로 지름은 %s ÷ 3.14 = %d (cm), 반지름은 %d cm. 옆면의 세로가 원기둥의 높이이므로 %s ÷ %s = %d (cm)." % (dec(C), 2 * rr, rr, dec(S), dec(C), h)
    return ess(prompt, "반지름 %d cm, 높이 %d cm" % (rr, h), model, [("옆면의 가로가 밑면의 둘레임을 이용해 지름 %d cm" % (2 * rr), 2), ("반지름 %d cm" % rr, 2),
                                                                     ("높이 %s ÷ %s = %d cm" % (dec(S), dec(C), h), 4)], h=46, topic="원기둥의 전개도", level="중상")


def s15(r):
    a, b = r.sample(range(2, 15), 2)
    S = 2 * a * PI * b
    head = "가로 %d cm, 세로 %d cm인 직사각형의 세로를 기준으로 한 바퀴 돌려 입체도형을 만들었습니다. 다음 물음에 답하시오. %s" % (a, b, PIT)
    p1 = "만든 입체도형의 이름과 밑면의 반지름, 높이를 쓰시오."
    p2 = "이 입체도형의 전개도에서 옆면의 넓이를 구하시오."
    model = "(1) 원기둥, 밑면의 반지름은 가로 %d cm, 높이는 세로 %d cm. (2) 옆면의 가로는 밑면의 둘레 %d × 3.14 = %s (cm), 세로는 %d cm이므로 %s × %d = %s (cm^2)." % (
        a, b, 2 * a, dec(2 * a * PI), b, dec(2 * a * PI), b, dec(S))
    return ess2(head, p1, p2, "(1) 원기둥, 반지름 %d cm, 높이 %d cm (2) %s cm^2" % (a, b, dec(S)), model,
                [("(1) 원기둥", 2), ("(1) 반지름 %d cm, 높이 %d cm" % (a, b), 2), ("(2) 옆면의 가로 %s cm" % dec(2 * a * PI), 3), ("(2) 옆면의 넓이 %s cm^2" % dec(S), 3)],
                h=58, topic="돌려 만든 원기둥", level="상")


def s16(r):
    while True:
        rr = r.randint(2, 8); h = r.randint(10, 30)
        per = 2 * rr * PI * h
        A = r.choice(range(1000, 20001, 500))
        q = A / per
        need = -(-q.numerator // q.denominator)
        if q.denominator > 1 and 2 <= need <= 40:
            break
    assert per * (need - 1) < A <= per * need
    head = "밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥 모양의 페인트 롤러가 있습니다. 롤러의 옆면으로만 칠하고, 칠한 부분은 겹치지 않는다고 할 때 다음 물음에 답하시오. %s" % (rr, h, PIT)
    p1 = "롤러를 한 바퀴 굴렸을 때 칠해지는 부분의 넓이를 구하시오."
    p2 = "넓이가 %d cm^2인 벽을 빈틈없이 모두 칠하려면 롤러를 적어도 몇 바퀴 굴려야 하는지 구하시오." % A
    model = ("(1) 한 바퀴에 칠해지는 부분은 원기둥 전개도의 옆면과 같으므로 %d × 3.14 × %d = %s (cm^2). "
             "(2) %d ÷ %s = %s… 이므로 %d바퀴로는 %s cm^2밖에 칠하지 못한다. 따라서 적어도 %d바퀴 굴려야 한다."
             % (2 * rr, h, dec(per), A, dec(per), dec(F(int(q * 100), 100)), need - 1, dec(per * (need - 1)), need))
    return ess2(head, p1, p2, "(1) %s cm^2 (2) %d바퀴" % (dec(per), need), model,
                [("(1) 옆면의 넓이로 식 %d × 3.14 × %d" % (2 * rr, h), 3), ("(1) %s cm^2" % dec(per), 3),
                 ("(2) 나눗셈 %d ÷ %s 하고 몫을 올려야 함을 앎" % (A, jo(dec(per), "을", "를")), 4), ("(2) %d바퀴" % need, 4)], h=72, topic="원기둥 롤러의 활용", level="최상")


# ---- 정답 번호 쏠림 막기 (2라운드 교차 검토에서 넣음; common.py 는 그대로) ----
# ① 수 보기: 오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 정답이 ①~⑤ 어디에나 놓일 수 있게 한다(앞의 실수 유형 오답이 먼저 쓰인다).
# ② 문항을 다시 뽑아(같은 r) 단원 전체에서 ①~⑤ 가 고르게 나오게 한다.
_mc_common = mc


def mc(r, ans, wrong, **kw):
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0]
    return _mc_common(r, ans, wrong, **kw)


_POS = [0] * 5


def _even(f):
    def g(r):
        for _try in range(200):
            it = f(r)
            if it.get("type") != "mc":
                return it
            a = int(it["answer"]) - 1
            if _POS[a] <= min(_POS) + 1:
                break
        _POS[a] += 1
        return it
    g.__name__ = f.__name__
    return g


if __name__ == "__main__":
    run(META, [_even(f) for f in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
