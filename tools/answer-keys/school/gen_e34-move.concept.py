#!/usr/bin/env python3
"""초4-13 「평면도형의 이동」(e34-move) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 초등팀, 2026-12-22 새 소단원).
범위(2022 개정 초4-1): 점의 이동(위치와 방향), 평면도형 밀기·뒤집기·돌리기, 규칙적인 무늬.
① 개념 시험지는 그림을 넣을 수 없어 글로만 묻는다(그림 문제는 ③ 응용). 방향·각도 답은 e_el_lib 의 칸 이동(ap)으로 계산하고 좌표 회전식으로 검산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from e56_util import jo
from e_el_lib import ap, seq, OPN

META = dict(unit="e34-move", tag="초4-13", title="평면도형의 이동", grade="초4")
POS = {(0, 1): "위쪽", (1, 2): "오른쪽", (2, 1): "아래쪽", (1, 0): "왼쪽"}
POSR = {v: k for k, v in POS.items()}
ROT = {("시계", 90): "R90", ("시계", 180): "R180", ("시계", 270): "R270", ("시계 반대", 90): "R270", ("시계 반대", 180): "R180", ("시계 반대", 270): "R90"}
FULL = frozenset({(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (1, 0)})     # 비대칭 모양(검산용)
assert len({ap(FULL, o, 3) for o in OPN}) == 8


def where(part, op):
    """3×3 모눈에서 '위쪽·오른쪽·아래쪽·왼쪽' 부분이 이동 뒤 어디로 가는지."""
    (p,) = ap(frozenset({POSR[part]}), op, 3)
    return POS[p]


def same_op(ops):
    """이동을 차례로 한 결과와 같은 한 번의 이동(비대칭 모양으로 판정)."""
    res = seq(FULL, ops, 3)
    hit = [o for o in OPN if ap(FULL, o, 3) == res]
    assert len(hit) == 1
    return hit[0]


def b1(r):
    d = r.choice(["오른쪽", "왼쪽", "위쪽", "아래쪽"]); a = r.randint(2, 12)
    p, ans, ac = r.choice([("도형을 %s으로 %d cm 밀면 도형의 모양과 크기는 변하지 않고 ( )만 바뀝니다." % (d, a), "위치", ["자리"]),
                           ("도형을 %s으로 %d cm 밀어도 도형의 ( )과 크기는 변하지 않습니다." % (d, a), "모양", []),
                           ("도형을 %s으로 %d cm 밀어도 도형의 모양과 ( )는 변하지 않고 위치만 바뀝니다." % (d, a), "크기", [])])
    return dict(prompt=p, answer=ans, accept=ac, topic="밀기")


def _flip_item(r, dirs, parts, op, topic, pair):
    d = r.choice(dirs); part = r.choice(parts)
    n = r.choice([1, 1, 1, 2, 3, 4, 5])
    (pos,) = seq(frozenset({POSR[part]}), [op] * n, 3)
    ans = POS[pos]
    assert ans == (where(part, op) if n % 2 else part)
    return dict(prompt="도형을 %s으로 %s뒤집으면 도형의 %s 부분은 ( )으로 갑니다." % (d, "" if n == 1 else "%d번 " % n, part), answer=ans, accept=[ans[:-1]], topic=topic,
                why="한 번 뒤집을 때마다 %s이 서로 바뀐다. %d번 뒤집으면 %s 부분 → %s." % (pair, n, part, ans))


def b2(r): return _flip_item(r, ["오른쪽", "왼쪽"], ["왼쪽", "오른쪽"], "LR", "왼쪽·오른쪽으로 뒤집기", "왼쪽과 오른쪽")
def b3(r): return _flip_item(r, ["위쪽", "아래쪽"], ["위쪽", "아래쪽"], "UD", "위쪽·아래쪽으로 뒤집기", "위쪽과 아래쪽")


def b4(r):
    d = r.choice(["오른쪽", "왼쪽", "위쪽", "아래쪽"]); n = r.randint(3, 12)
    op = "LR" if d in ("오른쪽", "왼쪽") else "UD"
    res = same_op([op] * n)
    ans = {"I": 0, op: 1}[res]
    assert ans == n % 2
    return dict(prompt="도형을 %s으로 %d번 뒤집은 모양은 ( )번 뒤집은 모양과 같습니다. (0 또는 1)" % (d, n), answer=str(ans), accept=["%d번" % ans],
                topic="같은 방향으로 여러 번 뒤집기", why="같은 방향으로 2번 뒤집으면 처음 모양 → %d번은 %d번과 같다." % (n, ans))


def b5(r):
    way, deg = r.choice(list(ROT))
    part = r.choice(list(POSR))
    ans = where(part, ROT[(way, deg)])
    return dict(prompt="도형을 %s 방향으로 %d°만큼 돌리면 도형의 %s 부분은 ( )으로 갑니다." % (way, deg, part), answer=ans, accept=[ans[:-1]], topic="돌리기",
                why="시계 방향으로 90°만큼 돌릴 때마다 위쪽 → 오른쪽 → 아래쪽 → 왼쪽 → 위쪽 차례로 옮겨 간다. %s 부분 → %s." % (part, ans))


def b6(r):
    way, deg = r.choice([k for k in ROT if k[1] != 180] + [("시계", 180)])
    other = "시계 반대" if way == "시계" else "시계"
    ans = [d for d in (90, 180, 270) if ROT[(other, d)] == ROT[(way, deg)]]
    assert ans == [360 - deg]
    return dict(prompt="%s 방향으로 %d° 돌린 모양은 %s 방향으로 ( )° 돌린 모양과 같습니다." % (way, deg, other), answer=str(ans[0]), accept=["%d°" % ans[0], "%d도" % ans[0]],
                topic="시계 방향과 시계 반대 방향", why="%d° + %d° = 360° (한 바퀴)." % (deg, ans[0]))


def b7(r):
    while True:
        n = r.randint(2, 19)
        if n % 4:
            break
    res = same_op(["R90"] * n)
    ans = {"R90": 90, "R180": 180, "R270": 270}[res]
    assert ans == 90 * n % 360
    return dict(prompt="시계 방향으로 90°씩 %d번 돌리면 ( )° 돌린 모양과 같습니다. (360°보다 작게)" % n, answer=str(ans),
                accept=["%d°" % ans, "%d도" % ans], topic="여러 번 돌리기", why="90° × %d = %d°, 360°만큼 돌리면 처음과 같으므로 %d°." % (n, 90 * n, ans))


def b8(r):
    ax = r.choice([("오른쪽", "왼쪽"), ("위쪽", "아래쪽")])
    a, b = r.sample(range(2, 12), 2)
    d1, d2 = ax if r.random() < .5 else ax[::-1]
    ans = abs(a - b); final = d1 if a > b else d2
    return dict(prompt="점을 %s으로 %d칸, %s으로 %d칸 옮기면 처음보다 %s으로 ( )칸 간 곳입니다." % (d1, a, d2, b, final), answer=str(ans), accept=["%d칸" % ans],
                topic="점의 이동", why="%d − %d = %d칸." % (max(a, b), min(a, b), ans))


def b9(r):
    k = r.choice([2, 3, 4, 5]); a = r.randint(3, 9); d = r.choice(["오른쪽", "왼쪽", "위쪽", "아래쪽"])
    return dict(prompt="모눈 한 칸이 %d cm일 때 점을 %s으로 %d칸 이동하면 점은 ( ) cm 움직입니다." % (k, d, a), answer=str(k * a), accept=["%dcm" % (k * a), "%d cm" % (k * a)],
                topic="점이 움직인 거리", why="%d × %d = %d (cm)." % (k, a, k * a))


def b10(r):
    pairs = [("오른쪽", "왼쪽", "LR"), ("왼쪽", "오른쪽", "LR"), ("위쪽", "아래쪽", "UD"), ("아래쪽", "위쪽", "UD")]
    a, b, op = r.choice(pairs)
    return dict(prompt="도형을 %s으로 뒤집은 모양은 ( )으로 뒤집은 모양과 같습니다. (%s 말고)" % (a, a), answer=b, accept=[b[:-1]], topic="뒤집기 방향",
                why="%s으로 뒤집어도, %s으로 뒤집어도 같은 모양이 된다." % (a, b))


def b11(r):
    f1 = r.choice([("위쪽", "UD"), ("아래쪽", "UD")]); f2 = r.choice([("오른쪽", "LR"), ("왼쪽", "LR")])
    order = [f1, f2] if r.random() < .5 else [f2, f1]
    res = same_op([o for _, o in order])
    assert res == "R180"
    return dict(prompt="%s으로 뒤집고 %s으로 뒤집은 모양은 ( )°만큼 돌린 모양과 같습니다." % (order[0][0], order[1][0]), answer="180", accept=["180°", "180도"],
                topic="뒤집기와 돌리기", why="위아래와 왼쪽·오른쪽이 모두 바뀌므로 180°만큼 돌린 것과 같다.")


def b12(r):
    way = r.choice(["시계", "시계 반대"])
    k = r.choice([1, 2, 4])
    deg = 360 // k
    res = same_op([ROT[(way, deg)] if deg != 360 else "I"] * k) if deg != 360 else "I"
    assert res == "I"
    p = {1: "도형을 %s 방향으로 ( )°만큼 돌리면 한 바퀴 돌아 처음 모양이 됩니다." % way,
         2: "%s 방향으로 180°씩 적어도 ( )번 돌려야 다시 처음 모양이 됩니다." % way,
         4: "%s 방향으로 90°씩 적어도 ( )번 돌려야 다시 처음 모양이 됩니다." % way}[k]
    ans = {1: "360", 2: "2", 4: "4"}[k]
    return dict(prompt=p, answer=ans, accept=[ans + ("°" if k == 1 else "번")], topic="한 바퀴 돌리기", why="360°만큼 돌리면 처음 모양과 같다.")


def b13(r):
    v = r.choice(["위쪽", "아래쪽"]); h = r.choice(["오른쪽", "왼쪽"])
    a, b = r.randint(2, 9), r.randint(2, 9)
    opp = {"위쪽": "아래쪽", "아래쪽": "위쪽", "오른쪽": "왼쪽", "왼쪽": "오른쪽"}
    ask_h = r.random() < .5
    if ask_h:
        p = "점을 %s으로 %d칸, %s으로 %d칸 이동하였습니다. 처음 위치로 돌아가려면 %s으로 %d칸, ( )으로 %d칸 갑니다." % (v, a, h, b, opp[v], a, b)
        ans = opp[h]
    else:
        p = "점을 %s으로 %d칸, %s으로 %d칸 이동하였습니다. 처음 위치로 돌아가려면 %s으로 %d칸, ( )으로 %d칸 갑니다." % (h, b, v, a, opp[h], b, a)
        ans = opp[v]
    return dict(prompt=p, answer=ans, accept=[ans[:-1]], topic="처음 위치로 돌아가기", why="왔던 방향과 반대 방향으로 같은 칸 수만큼 이동한다.")


def b14(r):
    a, b = r.randint(2, 15), r.randint(2, 15)
    h = r.choice(["오른쪽", "왼쪽"]); v = r.choice(["위쪽", "아래쪽"])
    return dict(prompt="점이 %s으로 %d cm, %s으로 %d cm 가면 움직인 거리는 모두 ( ) cm입니다." % (h, a, v, b), answer=str(a + b),
                accept=["%dcm" % (a + b), "%d cm" % (a + b)], topic="점이 움직인 거리", why="%d + %d = %d (cm)." % (a, b, a + b))


def b15(r):
    step = r.choice([90, 180]); per = 360 // step
    n = r.randint(per + 2, 30)
    # 1번째 = 처음 모양, k번째 = step° 를 (k−1)번 돌린 모양
    res = same_op([{90: "R90", 180: "R180"}[step]] * (n - 1))
    first = [k for k in range(1, per + 1) if same_op([{90: "R90", 180: "R180"}[step]] * (k - 1)) == res]
    assert first == [(n - 1) % per + 1]
    return dict(prompt="모양을 시계 방향으로 %d°씩 돌려 가며 차례로 놓았습니다. %d번째 모양은 %s 중에서 ( )번째 모양과 같습니다." % (step, n, "1번째부터 4번째까지" if per == 4 else "1번째와 2번째"),
                answer=str(first[0]), accept=["%d번째" % first[0]], topic="규칙적인 무늬", why="%d개마다 같은 모양이 되풀이된다. %d ÷ %d 의 나머지가 %d → %d번째와 같다." % (per, n, per, n % per, first[0]))


# ---------------------------------------------------------------- 서술형 (5점)
def e1(r):
    a = r.randint(3, 9)
    d = r.choice(["오른쪽", "왼쪽", "위쪽", "아래쪽"])
    return dict(prompt="도형을 %s으로 %d cm 밀었을 때와 %s으로 뒤집었을 때, 도형이 어떻게 달라지는지 각각 설명하시오." % (d, a, d),
                model="밀면 모양과 크기는 그대로이고 위치만 %s으로 %d cm 옮겨진다. %s으로 뒤집으면 크기는 그대로이지만 도형의 %s이 서로 바뀐 모양이 된다." % (
                    d, a, d, "왼쪽과 오른쪽" if d in ("오른쪽", "왼쪽") else "위쪽과 아래쪽"),
                keyPoints=["밀기: 모양·크기 그대로, 위치만 바뀜", "뒤집기: %s이 서로 바뀜" % ("왼쪽과 오른쪽" if d in ("오른쪽", "왼쪽") else "위쪽과 아래쪽")],
                rubric=[{"text": "밀기 — 모양과 크기는 변하지 않고 위치만 바뀐다", "points": 2},
                        {"text": "뒤집기 — %s이 서로 바뀐다" % ("왼쪽과 오른쪽" if d in ("오른쪽", "왼쪽") else "위쪽과 아래쪽"), "points": 3}])


def e2(r):
    n = r.choice([5, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18, 19])
    res = same_op(["R90"] * n)
    deg = {"I": 0, "R90": 90, "R180": 180, "R270": 270}[res]
    assert deg == 90 * n % 360 and deg != 0
    return dict(prompt="도형을 시계 방향으로 90°만큼 %d번 돌린 모양은 시계 방향으로 몇 도만큼 한 번 돌린 모양과 같은지 구하고, 그 까닭을 설명하시오." % n,
                model="90°만큼 4번 돌리면 360°가 되어 처음 모양과 같다. %d번 = 4번 × %d + %d번이므로 90°만큼 %d번 돌린 것과 같고, 이것은 시계 방향으로 %d°만큼 돌린 모양이다." % (
                    n, n // 4, n % 4, n % 4, deg),
                keyPoints=["4번 돌리면(360°) 처음 모양", "%d번은 %d번과 같음" % (n, n % 4), "%d°" % deg],
                rubric=[{"text": "90°만큼 4번(360°) 돌리면 처음 모양과 같다는 설명", "points": 2}, {"text": "%d번은 %d번 돌린 것과 같다" % (n, n % 4), "points": 1}, {"text": "%d°" % deg, "points": 2}])


def e3(r):
    k = r.choice([1, 2])
    a, b = r.randint(2, 7), r.randint(2, 7)
    h = r.choice(["오른쪽", "왼쪽"]); v = r.choice(["위쪽", "아래쪽"])
    opp = {"위쪽": "아래쪽", "아래쪽": "위쪽", "오른쪽": "왼쪽", "왼쪽": "오른쪽"}
    dist = (a + b) * k
    return dict(prompt="한 칸의 길이가 %d cm인 모눈 위에서 점 ㄱ을 %s으로 %d칸, %s으로 %d칸 이동하였더니 점 ㄴ의 위치에 왔습니다. 점이 움직인 거리는 모두 몇 cm인지 구하고, 점 ㄴ에서 점 ㄱ의 위치로 돌아가는 방법을 설명하시오." % (k, h, a, v, b),
                model="움직인 칸 수는 %d + %d = %d(칸)이므로 %d × %d = %d (cm). 돌아가려면 왔던 방향과 반대로 %s으로 %d칸, %s으로 %d칸 이동한다." % (a, b, a + b, a + b, k, dist, opp[v], b, opp[h], a),
                keyPoints=["%d cm" % dist, "%s으로 %d칸" % (opp[v], b), "%s으로 %d칸" % (opp[h], a)],
                h=54, rubric=[{"text": "움직인 거리 %d cm" % dist, "points": 2}, {"text": "%s으로 %d칸 (순서는 바뀌어도 됨)" % (opp[h], a), "points": 1},
                        {"text": "%s으로 %d칸" % (opp[v], b), "points": 1}, {"text": "반대 방향으로 같은 칸 수만큼 이동한다는 설명", "points": 1}])

LONG_OK = ("b13", "b15")


def _short(fs, long_ok=()):
    """빈칸 문항은 한 줄에 들어가야 1쪽에 15문항이 다 들어간다(두 줄 문항은 2개까지). long_ok 에 든 문항만 두 줄 허용.
    너비 어림: 한글 1, 빈칸 0.3, 숫자·기호 0.58, 답 칸 3.5 → 41 이 한 줄 (인쇄 화면으로 잰 값)."""
    wd = lambda t: sum(1.0 if ord(c) > 0x2E80 else 0.3 if c == " " else 0.58 for c in t.replace("( )", "######"))

    def wrap(f):
        def g(r):
            it = f(r)
            assert f.__name__ in long_ok or wd(it["prompt"]) <= 40.5, (f.__name__, wd(it["prompt"]), it["prompt"])
            return it
        g.__name__ = f.__name__
        return g
    return [wrap(f) for f in fs]


if __name__ == "__main__":
    run_concept(META, _short([b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], LONG_OK), [e1, e2, e3])
