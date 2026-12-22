#!/usr/bin/env python3
"""초4-13 「평면도형의 이동」(e34-move) ③ 응용·심화 — 학교 시험형 20회분 (2층 초등팀, 2026-12-22 새 소단원).
범위(2022 개정 초4-1): 점의 이동, 평면도형 밀기·뒤집기·돌리기, 여러 번 움직이기, 규칙적인 무늬.
그림은 모눈 칸 좌표로 그리고, 정답은 같은 좌표를 e_el_lib.ap(칸 이동 + 좌표 회전식 검산)로 옮겨 계산한다.
도형은 8가지 이동 결과가 모두 다른 비대칭 모양만 쓴다(보기가 겹치지 않게)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import jo, smc, ess, ess2, svg, txt
from e_el_lib import (mc2, make_even, ap, seq, which, OPN, rand_shape, shapes_fig, shape_g, GA, KO, card_move, card_svg, points_grid_svg)

META = dict(unit="e34-move", tag="초4-13", title="평면도형의 이동", grade="초4")
N = 3
ROT = {("시계", 90): "R90", ("시계", 180): "R180", ("시계", 270): "R270", ("시계 반대", 90): "R270", ("시계 반대", 180): "R180", ("시계 반대", 270): "R90"}
INV = {"I": "I", "LR": "LR", "UD": "UD", "R90": "R270", "R270": "R90", "R180": "R180"}
FULL = frozenset({(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (1, 0)})
assert len({ap(FULL, o, 3) for o in OPN}) == 8


def same_op(ops):
    return which(FULL, seq(FULL, ops, 3), 3)


def pick(r, sh, res, first_label="처음 도형", extra=()):
    """정답 모양 res + 다른 이동 결과 4개 → (그림, 보기, 정답 번호). 보기 모양 5개는 모두 다르다."""
    others = [ap(sh, o, N) for o in OPN]
    others = [o for o in dict.fromkeys(others) if o != res]
    r.shuffle(others)
    cands = [res] + others[:4]
    r.shuffle(cands)
    assert len(set(cands)) == 5 and cands.count(res) == 1
    return shapes_fig(sh if first_label else None, cands, N, first_label=first_label or ""), list(GA), str(cands.index(res) + 1), cands


# 보기 한 줄에 들어가게 짧게(25자 안쪽) 쓴다 — 길면 인쇄 화면에서 잘린다
TRUE1 = [("도형을 밀어도 모양은 변하지 않습니다.", None),
         ("도형을 밀면 도형의 위치가 바뀝니다.", None),
         ("오른쪽, 왼쪽으로 뒤집은 모양은 서로 같습니다.", None),
         ("위쪽으로 뒤집으면 위와 아래가 서로 바뀝니다.", None),
         ("같은 방향으로 2번 뒤집으면 처음과 같습니다.", (["LR", "LR"], "I")),
         ("90°만큼 4번 돌리면 처음 모양과 같습니다.", (["R90"] * 4, "I")),
         ("180°만큼은 어느 방향으로 돌려도 같습니다.", (["R270", "R270"], "R180")),
         ("360°만큼 돌리면 처음 모양과 같습니다.", (["R180", "R180"], "I")),
         ("뒤집거나 돌려도 크기는 변하지 않습니다.", None)]
FALSE1 = [("도형을 밀면 도형의 모양이 바뀝니다.", None),
          ("오른쪽으로 뒤집으면 위와 아래가 바뀝니다.", None),
          ("90°만큼 2번 돌리면 항상 처음과 같습니다.", (["R90"] * 2, "I")),
          ("같은 방향으로 3번 뒤집으면 항상 처음과 같습니다.", (["UD"] * 3, "I")),
          ("도형을 뒤집으면 크기가 달라집니다.", None),
          ("도형을 돌리면 크기가 달라집니다.", None),
          ("위쪽, 오른쪽으로 뒤집은 모양은 항상 같습니다.", ("UD", "LR"))]
assert max(len(t) for t, _ in TRUE1 + FALSE1) <= 28
for _t, _c in TRUE1:
    if _c:
        assert same_op(_c[0]) == _c[1]
for _t, _c in FALSE1:
    if _c:
        assert (same_op(_c[0]) if isinstance(_c[0], list) else _c[0]) != _c[1]


def q1(r):
    bad = r.choice(FALSE1)[0]
    ch, a = smc(r, bad, [t for t, _ in r.sample(TRUE1, 4)])
    return dict(type="mc", prompt="평면도형의 이동에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=a, why="옳지 않은 것: " + bad, topic="밀기·뒤집기·돌리기의 뜻", level="하")


DIRS = {"오른쪽": (1, 0), "왼쪽": (-1, 0), "위쪽": (0, 1), "아래쪽": (0, -1)}
OPP = {"오른쪽": "왼쪽", "왼쪽": "오른쪽", "위쪽": "아래쪽", "아래쪽": "위쪽"}


def far(pts):
    return all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) >= 2 for a, b in itertools.combinations(pts, 2))


def q2(r):
    P, Q = 6, 10
    while True:
        x, y = r.randint(1, Q - 1), r.randint(1, P - 1)
        h, v = r.choice(["오른쪽", "왼쪽"]), r.choice(["위쪽", "아래쪽"])
        a, b = r.randint(2, 6), r.randint(1, 4)
        if a == b:
            continue
        tx, ty = x + DIRS[h][0] * a, y + DIRS[v][1] * b
        cand = [(x - DIRS[h][0] * a, ty), (tx, y - DIRS[v][1] * b), (x + DIRS[h][0] * b, y + DIRS[v][1] * a), (tx, y), (x, ty),
                (tx + 1, ty + 2), (tx - 2, ty), (tx, ty - 2), (tx + 2, ty + 1)]
        cand = [c for c in dict.fromkeys(cand) if 0 < c[0] < Q and 0 <= c[1] <= P - 1 and c != (tx, ty) and c != (x, y)]
        if not (0 < tx < Q and 0 <= ty <= P - 1):
            continue
        r.shuffle(cand)
        got = None
        for comb4 in itertools.combinations(cand, 4):
            if far([(x, y), (tx, ty)] + list(comb4)):
                got = list(comb4); break
        if got:
            break
    five = got + [(tx, ty)]
    r.shuffle(five)
    names = KO[1:6]
    pts = {"ㄱ": (x, y)}
    pts.update({names[i]: five[i] for i in range(5)})
    ans = five.index((tx, ty))
    # 검산: 한 칸씩 걸어가서 도착한 자리의 점 이름
    cx, cy = x, y
    for _ in range(a):
        cx += DIRS[h][0]
    for _ in range(b):
        cy += DIRS[v][1]
    assert [k for k, p in pts.items() if p == (cx, cy)] == [names[ans]]
    return dict(type="mc", prompt="점 ㄱ을 %s으로 %d칸, %s으로 %d칸 이동하면 어느 점의 위치에 옵니까?" % (h, a, v, b), figure=points_grid_svg(pts, P, Q),
                choices=["점 " + n for n in names], answer=str(ans + 1), why="%s으로 %d칸, %s으로 %d칸 가면 점 %s." % (h, a, v, b, names[ans]), topic="점의 이동", level="하")


def q3(r):
    sh = rand_shape(r, N)
    d = r.choice(list(DIRS)); a = r.randint(4, 12)
    fig, ch, an, _ = pick(r, sh, sh)
    return dict(type="mc", prompt="처음 도형을 %s으로 %d cm 밀었을 때의 모양은?" % (d, a), figure=fig, choices=ch, answer=an,
                why="밀면 모양과 크기는 변하지 않고 위치만 바뀐다 → 처음 도형과 같은 모양.", topic="밀기", level="하")


def q4(r):
    sh = rand_shape(r, N)
    d = r.choice(["오른쪽", "왼쪽"])
    res = ap(sh, "LR", N)
    fig, ch, an, _ = pick(r, sh, res)
    return dict(type="mc", prompt="처음 도형을 %s으로 뒤집었을 때의 모양은?" % d, figure=fig, choices=ch, answer=an,
                why="%s으로 뒤집으면 왼쪽과 오른쪽이 서로 바뀐다." % d, topic="왼쪽·오른쪽으로 뒤집기", level="하")


def q5(r):
    sh = rand_shape(r, N)
    d = r.choice(["위쪽", "아래쪽"])
    res = ap(sh, "UD", N)
    fig, ch, an, _ = pick(r, sh, res)
    return dict(type="mc", prompt="처음 도형을 %s으로 뒤집었을 때의 모양은?" % d, figure=fig, choices=ch, answer=an,
                why="%s으로 뒤집으면 위쪽과 아래쪽이 서로 바뀐다." % d, topic="위쪽·아래쪽으로 뒤집기", level="중하")


def q6(r):
    sh = rand_shape(r, N)
    way, deg = r.choice(list(ROT))
    res = ap(sh, ROT[(way, deg)], N)
    fig, ch, an, _ = pick(r, sh, res)
    return dict(type="mc", prompt="처음 도형을 %s 방향으로 %d°만큼 돌렸을 때의 모양은?" % (way, deg), figure=fig, choices=ch, answer=an,
                why="%s 방향으로 %d°만큼 돌리면 위쪽 부분이 %s으로 간다." % (way, deg, {"R90": "오른쪽", "R180": "아래쪽", "R270": "왼쪽"}[ROT[(way, deg)]]), topic="돌리기", level="중하")


DESC = [("시계 반대 방향으로 90°만큼 돌리기", ["R270"]), ("시계 반대 방향으로 270°만큼 돌리기", ["R90"]), ("시계 방향으로 90°만큼 3번 돌리기", ["R90"] * 3),
        ("시계 방향으로 180°만큼 2번 돌리기", ["R180"] * 2), ("위쪽으로 뒤집은 다음 오른쪽으로 뒤집기", ["UD", "LR"]), ("오른쪽으로 2번 뒤집기", ["LR"] * 2),
        ("오른쪽으로 3번 뒤집기", ["LR"] * 3), ("아래쪽으로 뒤집기", ["UD"]), ("왼쪽으로 뒤집기", ["LR"]), ("시계 방향으로 90°만큼 5번 돌리기", ["R90"] * 5),
        ("시계 반대 방향으로 180°만큼 돌리기", ["R180"]), ("시계 방향으로 90°만큼 2번 돌리기", ["R90"] * 2), ("위쪽으로 3번 뒤집기", ["UD"] * 3),
        ("시계 방향으로 90°만큼 7번 돌리기", ["R90"] * 7), ("왼쪽으로 뒤집은 다음 아래쪽으로 뒤집기", ["LR", "UD"]), ("시계 방향으로 360°만큼 돌리기", [])]
TARGET = [("시계 방향으로 270°만큼 돌리기", "R270"), ("시계 방향으로 180°만큼 돌리기", "R180"), ("시계 방향으로 90°만큼 돌리기", "R90"),
          ("오른쪽으로 뒤집기", "LR"), ("위쪽으로 뒤집기", "UD")]


def q7(r):
    t, op = r.choice(TARGET)
    res = {d: (same_op(o) if o else "I") for d, o in DESC}
    same = [d for d in res if res[d] == op]
    diff = [d for d in res if res[d] != op]
    good = r.choice(same)
    ch, a = smc(r, good, r.sample(diff, 4))
    assert sum(1 for c in ch if res[c] == op) == 1
    return dict(type="mc", prompt="어떤 도형을 '%s' 한 모양과 항상 같은 모양이 되는 것은?" % t, choices=ch, answer=a,
                why="%s = %s." % (good, t), topic="같은 결과가 되는 이동", level="중")


def q8(r):
    while True:
        moves = [(r.choice(["오른쪽", "왼쪽"]), r.randint(2, 8)), (r.choice(["위쪽", "아래쪽"]), r.randint(2, 8)), (r.choice(["오른쪽", "왼쪽"]), r.randint(2, 8))]
        if moves[0][0] == moves[2][0]:
            continue
        dx = sum(DIRS[d][0] * k for d, k in moves); dy = sum(DIRS[d][1] * k for d, k in moves)
        if dx and dy and abs(dx) != abs(dy):
            break
    say = lambda x, y: "%s으로 %d칸, %s으로 %d칸" % ("오른쪽" if x > 0 else "왼쪽", abs(x), "위쪽" if y > 0 else "아래쪽", abs(y))
    ans = say(-dx, -dy)
    wrong = [say(dx, dy), say(-dx, dy), say(dx, -dy), say(-dy if dy else 1, -dx), say(-(abs(moves[0][1]) + abs(moves[2][1])) * (1 if dx > 0 else -1), -dy)]
    ch, a = smc(r, ans, [w for w in dict.fromkeys(wrong) if w != ans])
    return dict(type="mc", prompt="점을 %s 이동하였습니다. 이 점을 처음 위치로 돌아가게 하려면 어떻게 이동해야 합니까?" % ", ".join("%s으로 %d칸" % m for m in moves), choices=ch, answer=a,
                why="지금 위치는 처음 위치에서 %s 간 곳이므로 반대로 %s 이동한다." % (say(dx, dy), ans), topic="점의 이동", level="중")


def rand_card(r, op, k=3):
    ok = {"R180": "02568 9".replace(" ", ""), "LR": "0258", "UD": "0258"}[op]
    while True:
        num = "".join(r.choice(ok) for _ in range(k))
        res = card_move(num, op)
        if res and num[0] != "0" and res[0] != "0" and res != num and len(set(num)) >= 2:
            return num, res


def q9(r):
    while True:
        num, res = rand_card(r, "R180")
        alts = {card_move(num, "LR"), card_move(num, "UD"), num[::-1], num, str(int(num) + 3), str(int(res) + 10), str(abs(int(res) - 100) + 1)}
        alts = [int(a) for a in alts if a and a != res and a[0] != "0"]
        if len(set(alts)) >= 4:
            break
    ch, a = mc(r, int(res), alts)
    return dict(type="mc", prompt="디지털 숫자로 쓴 수 카드를 시계 방향으로 180°만큼 돌렸을 때 만들어지는 수는?", figure=card_svg([num]), choices=ch, answer=a,
                why="180°만큼 돌리면 위아래와 왼쪽·오른쪽이 모두 바뀐다: %s → %s." % (num, res), topic="수 카드 돌리기", level="중")


FL = {"오른쪽": "LR", "왼쪽": "LR", "위쪽": "UD", "아래쪽": "UD"}


def q10(r):
    sh = rand_shape(r, N)
    d = r.choice(list(FL)); way, deg = r.choice([k for k in ROT if k[1] != 180])
    first_flip = r.random() < .5
    ops = [FL[d], ROT[(way, deg)]] if first_flip else [ROT[(way, deg)], FL[d]]
    res = seq(sh, ops, N)
    fig, ch, an, _ = pick(r, sh, res)
    p = ("처음 도형을 %s으로 뒤집은 다음 %s 방향으로 %d°만큼 돌렸을 때의 모양은?" % (d, way, deg)) if first_flip else (
        "처음 도형을 %s 방향으로 %d°만큼 돌린 다음 %s으로 뒤집었을 때의 모양은?" % (way, deg, d))
    return dict(type="mc", prompt=p, figure=fig, choices=ch, answer=an, why="차례대로 한 번씩 움직인다(순서를 바꾸면 다른 모양이 될 수 있다).", topic="뒤집고 돌리기", level="중상")


def q11(r):
    after = rand_shape(r, N)
    kind = r.choice(["rot", "rot", "flip"])
    if kind == "rot":
        way, deg = r.choice([k for k in ROT if k[1] != 180]); op = ROT[(way, deg)]
        said = "%s 방향으로 %d°만큼 돌렸더니" % (way, deg)
        back = "%s 방향으로 %d°만큼 돌리면" % ("시계 반대" if way == "시계" else "시계", deg)
    else:
        d = r.choice(list(FL)); op = FL[d]
        said = "%s으로 뒤집었더니" % d
        back = "%s으로 다시 뒤집으면" % d
    before = ap(after, INV[op], N)
    assert ap(before, op, N) == after
    fig, ch, an, _ = pick(r, after, before, first_label="움직인 도형")
    return dict(type="mc", prompt="어떤 도형을 %s '움직인 도형'과 같이 되었습니다. 움직이기 전의 도형은?" % said, figure=fig, choices=ch, answer=an,
                why="거꾸로 생각한다: 움직인 도형을 %s 처음 도형이 된다." % back, topic="움직이기 전의 도형", level="상")


def q12(r):
    sh = rand_shape(r, N)
    while True:
        d = r.choice(list(FL)); n = r.randint(3, 9); m = r.randint(5, 11); way = r.choice(["시계", "시계 반대"])
        if m % 4:
            break
    ops = [FL[d]] * n + [ROT[(way, 90)]] * m
    res = seq(sh, ops, N)
    # 검산: 뒤집기는 2번마다, 돌리기는 4번마다 처음으로 → 나머지 횟수만
    assert res == seq(sh, [FL[d]] * (n % 2) + [ROT[(way, 90)]] * (m % 4), N)
    fig, ch, an, _ = pick(r, sh, res)
    return dict(type="mc", prompt="처음 도형을 %s으로 %d번 뒤집은 다음 %s 방향으로 90°만큼 %d번 돌렸을 때의 모양은?" % (d, n, way, m), figure=fig, choices=ch, answer=an,
                why="뒤집기 %d번은 %d번과 같고, 90° 돌리기 %d번은 %d번(%d°)과 같다." % (n, n % 2, m, m % 4, 90 * (m % 4)), topic="여러 번 움직이기", level="상")


def s13(r):
    op = r.choice(["UD", "LR", "R180"])
    num, res = rand_card(r, op)
    ask = r.choice(["합", "차"])
    ans = int(num) + int(res) if ask == "합" else abs(int(num) - int(res))
    how = {"UD": "위쪽으로 뒤집었을 때", "LR": "오른쪽으로 뒤집었을 때", "R180": "시계 방향으로 180°만큼 돌렸을 때"}[op]
    return dict(type="short", prompt="디지털 숫자로 쓴 수 카드를 %s 만들어지는 수와 처음 수의 %s 구하시오." % (how, jo(ask, "을", "를")), figure=card_svg([num], u=5.5),
                answer=str(ans), accept=[str(ans)], why="%s → %s, %s %d." % (num, res, ask, ans), topic="수 카드 움직이기", level="중상")


def s14(r):
    P, Q = 5, 9
    k = r.choice([1, 2, 3])
    while True:
        x1, y1, x2, y2 = r.randint(1, Q - 1), r.randint(1, P - 1), r.randint(1, Q - 1), r.randint(1, P - 1)
        if abs(x1 - x2) >= 2 and abs(y1 - y2) >= 1 and abs(x1 - x2) != abs(y1 - y2):
            break
    h = "오른쪽" if x2 > x1 else "왼쪽"; v = "위쪽" if y2 > y1 else "아래쪽"
    a, b = abs(x2 - x1), abs(y2 - y1)
    assert (x1 + DIRS[h][0] * a, y1 + DIRS[v][1] * b) == (x2, y2)
    dist = (a + b) * k
    return dict(type="essay", prompt="한 칸의 길이가 %d cm인 모눈 위에 두 점 ㄱ, ㄴ이 있습니다. 점 ㄱ을 모눈 선을 따라 점 ㄴ의 위치로 가장 짧게 이동하려고 합니다. 어느 쪽으로 몇 칸씩 이동해야 하는지 쓰고, 점이 움직인 거리는 몇 cm인지 구하시오. (풀이 과정을 쓰시오.)" % k,
                figure=points_grid_svg({"ㄱ": (x1, y1), "ㄴ": (x2, y2)}, P, Q, s=13),
                answer="%s으로 %d칸, %s으로 %d칸, %d cm" % (h, a, v, b, dist),
                model="점 ㄴ은 점 ㄱ에서 %s으로 %d칸, %s으로 %d칸 간 곳에 있다. 움직인 칸 수는 %d + %d = %d(칸)이고 한 칸이 %d cm이므로 %d × %d = %d (cm)." % (h, a, v, b, a, b, a + b, k, a + b, k, dist),
                keyPoints=["%s으로 %d칸" % (h, a), "%s으로 %d칸" % (v, b), "%d cm" % dist],
                rubric=[{"text": "%s으로 %d칸" % (h, a), "points": 2}, {"text": "%s으로 %d칸 (순서는 바뀌어도 됨)" % (v, b), "points": 2},
                        {"text": "움직인 칸 수 %d칸에 한 칸의 길이 %d cm를 곱하는 식" % (a + b, k), "points": 2}, {"text": "움직인 거리 %d cm" % dist, "points": 2}],
                h=30, topic="점의 이동과 거리", level="중상")


def s15(r):
    while True:
        num, res = rand_card(r, "R180")
        if "6" in num or "9" in num:
            break
    ask = r.choice(["합", "차"])
    ans = int(num) + int(res) if ask == "합" else abs(int(num) - int(res))
    it = ess2("디지털 숫자로 쓴 수 카드를 시계 방향으로 180°만큼 돌렸습니다. 다음 물음에 답하시오.", "돌렸을 때 만들어지는 수를 구하시오.",
              "(1)에서 구한 수와 처음 수의 %s 구하시오." % jo(ask, "을", "를"),
              "(1) %s (2) %d" % (res, ans),
              "(1) 180°만큼 돌리면 숫자의 순서가 거꾸로 되고 6은 9로, 9는 6으로 바뀌며 0, 2, 5, 8은 그대로이다. %s → %s. (2) %s %s %s = %d." % (
                  num, res, max(num, res, key=int), "+" if ask == "합" else "−", min(num, res, key=int), ans),
              [("(1) 180°만큼 돌리면 위아래와 왼쪽·오른쪽이 모두 바뀜(숫자 순서가 거꾸로 됨)을 이용", 2), ("(1) 만들어지는 수 %s" % res, 4), ("(2) %s 구하는 식" % jo(ask, "을", "를"), 1), ("(2) %d" % ans, 3)],
              h=56, topic="수 카드 돌리기", level="상")
    it["figure"] = card_svg([num])
    return it


def s16(r):
    sh = rand_shape(r, N)
    way = r.choice(["시계", "시계 반대"]); op = ROT[(way, 90)]
    n = r.randint(14, 50)
    tiles = [seq(sh, [op] * k, N) for k in range(4)]
    assert len(set(tiles)) == 4 and seq(sh, [op] * 4, N) == sh
    target = seq(sh, [op] * (n - 1), N)
    kth = tiles.index(target) + 1
    assert kth == (n - 1) % 4 + 1
    s = 15; gap = 22
    body = "".join(shape_g(t, N, 6 + i * (N * s + gap), 4, s, "%d번째" % (i + 1)) for i, t in enumerate(tiles))
    body += txt(6 + 4 * (N * s + gap) + 6, 4 + N * s / 2 + 4, "…", "start")
    fig = svg(6 + 4 * (N * s + gap) + 24, N * s + 24, body)
    it = ess2("일정한 규칙으로 모양을 움직여 가며 차례로 놓아 무늬를 만들고 있습니다. 다음 물음에 답하시오.", "모양을 움직이는 규칙을 쓰시오.",
              "%d번째에 놓이는 모양은 1번째부터 4번째까지 중에서 몇 번째 모양과 같은지 구하시오." % n,
              "(1) %s 방향으로 90°만큼씩 돌리는 규칙 (2) %d번째" % (way, kth),
              "(1) 앞의 모양을 %s 방향으로 90°만큼 돌리면 다음 모양이 된다. (2) 90°만큼 4번 돌리면 처음 모양이 되므로 모양이 4개마다 되풀이된다. %d ÷ 4 = %d … %d이므로 %d번째 모양은 %d번째 모양과 같다." % (
                  way, n, n // 4, n % 4, n, kth),
              [("(1) %s 방향으로 90°만큼씩 돌리는 규칙 (%s 방향으로 270°만큼씩도 인정)" % (way, "시계 반대" if way == "시계" else "시계"), 5),
               ("(2) 모양이 4개마다 되풀이됨을 설명", 3), ("(2) %d ÷ 4 의 나머지(%d)를 이용" % (n, n % 4), 3), ("(2) %d번째" % kth, 3)],
              h=64, topic="규칙적인 무늬", level="최상")
    it["figure"] = fig
    return it


if __name__ == "__main__":
    even, _pos = make_even()
    run(META, [even(f) for f in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
    print("  정답 번호 분포 ①~⑤:", _pos)
